"""Pull the AI playtest chats out of a ChatGPT data export.

  python3 tools/extract_chatgpt_logs.py path/to/conversations.json --model "ChatGPT agent (<model>)"

- Keeps only conversations whose first user message contains "Playtest session ID: <id>".
- Writes each one to agent/chatgpt_logs/<session_id>.md (instructions and responses).
- Parses the final "SCORES: engagement=..; functionality=..; continue=.." line and writes
  data/ai_scores.csv, labelled with game / version / trial from data/ai_run_order.csv.
  Retries ("<id>-retry") are kept in the logs and flagged in the CSV.
"""
import argparse
import csv
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SID_RE = re.compile(r"Playtest session ID:\s*([A-Za-z0-9-]+)")
SCORE_RE = re.compile(r"SCORES:\s*engagement\s*=\s*(\d+)\s*;\s*functionality\s*=\s*(\d+)\s*;\s*continue\s*=\s*(\d+)", re.I)


def thread(conv):
    """Messages on the conversation's current branch, oldest first."""
    mapping, node, out = conv.get("mapping", {}), conv.get("current_node"), []
    while node:
        item = mapping.get(node, {})
        msg = item.get("message")
        if msg:
            out.append(msg)
        node = item.get("parent")
    return list(reversed(out))


def text_of(msg):
    content = msg.get("content") or {}
    parts = content.get("parts")
    if parts is None:
        parts = [content.get("text", "")] if content.get("text") else []
    chunks = []
    for p in parts:
        if isinstance(p, str):
            chunks.append(p)
        elif isinstance(p, dict):
            chunks.append(p.get("text") or f"[{p.get('content_type', 'non-text content')}]")
    return "\n".join(c for c in chunks if c).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("export", help="conversations.json from the ChatGPT data export")
    ap.add_argument("--model", default="", help="model name shown in ChatGPT Work")
    args = ap.parse_args()

    plan = {r["session_id"]: r for r in csv.DictReader(open(ROOT / "data" / "ai_run_order.csv"))}
    convs = json.load(open(args.export))
    logdir = ROOT / "agent" / "chatgpt_logs"
    logdir.mkdir(parents=True, exist_ok=True)

    rows = []
    for conv in convs:
        msgs = thread(conv)
        first_user = next((m for m in msgs if (m.get("author") or {}).get("role") == "user"), None)
        if not first_user:
            continue
        m = SID_RE.search(text_of(first_user))
        if not m:
            continue
        sid = m.group(1)
        base_sid = sid[:-len("-retry")] if sid.endswith("-retry") else sid
        lines = [f"# {sid}", "",
                 f"- Conversation title: {conv.get('title', '')}",
                 f"- Created: {dt.datetime.fromtimestamp(conv.get('create_time') or 0, dt.timezone.utc).isoformat()}",
                 ""]
        last_assistant = ""
        for msg in msgs:
            role = (msg.get("author") or {}).get("role", "?")
            body = text_of(msg)
            if not body or role == "system":
                continue
            lines += [f"## {role}", "", body, ""]
            if role == "assistant":
                last_assistant = body
        (logdir / f"{sid}.md").write_text("\n".join(lines))

        s = SCORE_RE.search(last_assistant) or SCORE_RE.search("\n".join(text_of(x) for x in msgs))
        p = plan.get(base_sid, {})
        e, f, c = (int(s.group(i)) for i in (1, 2, 3)) if s else ("", "", "")
        rows.append({"game": p.get("game", ""), "version": p.get("version", ""), "trial": p.get("trial", ""),
                     "session_id": sid, "run_order": p.get("run_order", ""), "retry": sid.endswith("-retry"),
                     "engagement": e, "functionality": f, "continue_playing": c,
                     "total": (e + f + c) if s else "", "model": args.model,
                     "date": dt.datetime.fromtimestamp(conv.get("create_time") or 0, dt.timezone.utc).date().isoformat(),
                     "log_file": f"agent/chatgpt_logs/{sid}.md"})

    rows.sort(key=lambda r: (int(r["run_order"] or 999), r["retry"]))
    fields = ["game", "version", "trial", "session_id", "run_order", "retry", "excluded", "engagement",
              "functionality", "continue_playing", "total", "model", "date", "log_file", "log_source"]
    for r in rows:
        r.setdefault("excluded", "")
        r.setdefault("log_source", "ChatGPT data export")
    with open(ROOT / "data" / "ai_scores.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    missing = sorted(set(plan) - {r["session_id"] for r in rows})
    print(f"saved {len(rows)} playtest chats; {sum(1 for r in rows if r['total'] == '')} without a SCORES line")
    if missing:
        print("not found in the export:", ", ".join(missing))


if __name__ == "__main__":
    main()
