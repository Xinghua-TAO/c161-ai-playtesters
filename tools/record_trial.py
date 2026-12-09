"""Record one AI trial from text copied out of the ChatGPT Work chat (used when the ChatGPT data
export is not available).

  python3 tools/record_trial.py SESSION_ID response.txt [--followups followups.txt] [--excluded "reason"]

- Writes agent/chatgpt_logs/<SESSION_ID>.md: the exact prompt that was sent (rebuilt from
  agent/PROMPT.md, the same text that was pasted), any follow-up messages, and the agent's final
  response as copied from the ChatGPT interface.
- Adds or replaces the trial's row in data/ai_scores.csv, with the scores parsed from the SCORES line.
  An --excluded run is logged but left out of the analysis (see agent/DEVIATIONS.md).
"""
import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from make_trial_prompts import fill  # noqa: E402

SCORE_RE = re.compile(r"SCORES:\s*engagement\s*=\s*(\d+)\s*;\s*functionality\s*=\s*(\d+)\s*;\s*continue\s*=\s*(\d+)", re.I)
FIELDS = ["game", "version", "trial", "session_id", "run_order", "retry", "excluded", "engagement", "functionality",
          "continue_playing", "total", "model", "date", "log_file", "log_source"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session_id")
    ap.add_argument("response", type=Path, help="text file with the agent's final answer, copied from ChatGPT")
    ap.add_argument("--followups", type=Path, help="text file with any follow-up messages, in order")
    ap.add_argument("--url", help="URL actually sent, if it differs from data/ai_run_order.csv")
    ap.add_argument("--excluded", default="", help="reason, if this run is not used in the analysis")
    ap.add_argument("--model", default="ChatGPT Work (GPT-6.2 Sol, Light)")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--row-id", help="ID for the log file and data row, when it must differ from the session ID "
                    "in the prompt (e.g. a second chat that used the same prompt)")
    ap.add_argument("--trial", help="trial label, if not the planned one (e.g. 'Trial 6')")
    ap.add_argument("--note", default="", help="extra line for the log header")
    a = ap.parse_args()

    base = re.sub(r"-retry\d*$", "", a.session_id)   # -retry, -retry2, ...
    rid = a.row_id or a.session_id
    plan = {r["session_id"]: r for r in csv.DictReader(open(ROOT / "data" / "ai_run_order.csv"))}[base]
    url = a.url or plan["url"].split("?s=")[0] + "?s=" + a.session_id
    response = a.response.read_text().strip()
    s = SCORE_RE.search(response)
    if not s and not a.excluded:
        raise SystemExit("no SCORES line in the response")

    log = [f"# {rid}", "",
           f"- Tool: {a.model}; new chat, memory off, no custom instructions",
           f"- Date: {a.date}",
           "- Source: the prompt below is the exact text that was pasted. The response was copied from the "
           "ChatGPT interface, because the ChatGPT data export was not available in time.",
           *([f"- **Excluded from the analysis:** {a.excluded}"] if a.excluded else []),
           *([f"- Note: {a.note}"] if a.note else []), "",
           "## user", "", fill(a.session_id, url), ""]
    if a.followups:
        log += ["## follow-up messages", "", a.followups.read_text().strip(), ""]
    log += ["## assistant (final response)", "", response, ""]
    (ROOT / "agent" / "chatgpt_logs").mkdir(parents=True, exist_ok=True)
    (ROOT / "agent" / "chatgpt_logs" / f"{rid}.md").write_text("\n".join(log))

    path = ROOT / "data" / "ai_scores.csv"
    rows = list(csv.DictReader(open(path))) if path.exists() else []
    rows = [r for r in rows if r["session_id"] != rid]
    e, f, c = (int(s.group(i)) for i in (1, 2, 3)) if s else ("", "", "")
    rows.append({"game": plan["game"], "version": plan["version"], "trial": a.trial or plan["trial"],
                 "session_id": rid, "run_order": plan["run_order"],
                 "retry": base != a.session_id, "excluded": a.excluded,
                 "engagement": e, "functionality": f, "continue_playing": c,
                 "total": (e + f + c) if s else "", "model": a.model, "date": a.date,
                 "log_file": f"agent/chatgpt_logs/{rid}.md", "log_source": "copied from ChatGPT interface"})
    rows.sort(key=lambda r: (int(r["run_order"]), r["retry"] == "True" or r["retry"] is True))
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"recorded {rid}: " + (f"{e}/{f}/{c} total {e + f + c}" if s else "no scores")
          + (f" [excluded: {a.excluded}]" if a.excluded else ""))


if __name__ == "__main__":
    main()
