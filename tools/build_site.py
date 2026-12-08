"""Build the static playtest website into _site/ (deployed to GitHub Pages by the workflow).

  _site/v/<game>/<code>/   one copy of each game version, under a neutral code
                           (config/site.json) so the URL does not say which is original
  _site/play/P01.html ...  one page per human participant: the four games in order, the two
                           versions of each game in that participant's assigned order
                           (data/assignment.csv), and the rating questions
  _site/index.html         landing page

Usage:  python3 tools/build_site.py   then e.g.  python3 -m http.server -d _site 8000
"""
import csv
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"

# The same three questions are asked of the human players and the AI agent (agent/PROMPT.md).
QUESTIONS = [
    ("engagement", "Engagement",
     "How engaging did you find this version? (1 = not at all engaging, 10 = extremely engaging)"),
    ("functionality", "Functionality (pros &amp; cons)",
     "Weighing its functionality pros and cons (controls, clarity, anything that felt broken or confusing), "
     "how well does this version work? (1 = very poorly, 10 = excellently)"),
    ("continue_playing", "Willingness to continue",
     "How willing are you to continue playing this version? (1 = not at all, 10 = very willing)"),
]


def build():
    cfg = json.loads((ROOT / "config" / "site.json").read_text())
    games = cfg["games"]
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / ".nojekyll").write_text("")

    # 1. game versions under neutral codes
    for g in games:
        for version, code in g["codes"].items():
            shutil.copytree(ROOT / "games" / g["id"] / version, OUT / "v" / g["id"] / code)
    shutil.copy(ROOT / "games" / "water-sort" / "i18n.js", OUT / "v" / "water-sort" / "i18n.js")

    # 2. participant pages
    rows = list(csv.DictReader(open(ROOT / "data" / "assignment.csv")))
    participants = sorted({r["participant_id"] for r in rows})
    (OUT / "play").mkdir()
    for pid in participants:
        plan = []
        for g in games:
            r = next(x for x in rows if x["participant_id"] == pid and x["game"] == g["id"])
            plan.append({"game": g["id"], "name": g["name"],
                         "versions": [{"pos": 1, "code": r["first_code"], "url": f"../v/{g['id']}/{r['first_code']}/?s={pid}"},
                                      {"pos": 2, "code": r["second_code"], "url": f"../v/{g['id']}/{r['second_code']}/?s={pid}"}]})
        (OUT / "play" / f"{pid}.html").write_text(participant_page(pid, plan))

    links = "\n".join(f'<li><a href="play/{p}.html">{p}</a></li>' for p in participants)
    (OUT / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mini-game playtest</title>
<style>body{{font-family:-apple-system,Segoe UI,Roboto,sans-serif;max-width:640px;margin:40px auto;padding:0 16px;line-height:1.6}}</style>
</head><body>
<h1>Mini-game playtest</h1>
<p>Please open the personal link you were given (for example <code>play/P01.html</code>).</p>
<ul>{links}</ul>
<p style="color:#777;font-size:.9em">Stats C161/C261 bonus project &mdash; AI agents as playtesters.</p>
</body></html>
""")
    print(f"built {OUT} with {len(games) * 2} game versions and {len(participants)} participant pages")


def participant_page(pid, plan):
    q_json = json.dumps([{"key": k, "label": l, "text": t} for k, l, t in QUESTIONS])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Playtest &mdash; {html.escape(pid)}</title>
<style>
 body {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif; max-width: 760px; margin: 28px auto; padding: 0 16px; line-height: 1.55; color: #1d1d1f; }}
 h1 {{ font-size: 1.5em; margin-bottom: 4px; }}
 .steps li {{ margin-bottom: 4px; }}
 .game {{ border: 1px solid #d2d2d7; border-radius: 12px; padding: 14px 16px; margin: 18px 0; }}
 .game h2 {{ font-size: 1.15em; margin: 0 0 8px; }}
 .ver {{ border-top: 1px dashed #d2d2d7; padding-top: 10px; margin-top: 10px; }}
 .ver.locked {{ opacity: .45; pointer-events: none; }}
 .open {{ display: inline-block; background: #0071e3; color: #fff; padding: 7px 16px; border-radius: 8px; text-decoration: none; font-weight: 600; }}
 .q {{ margin: 8px 0; }}
 .q label {{ display: block; font-size: .93em; }}
 .scale {{ display: flex; gap: 4px; flex-wrap: wrap; margin-top: 3px; }}
 .scale button {{ width: 38px; height: 34px; border: 1px solid #b0b0b8; background: #fff; border-radius: 6px; cursor: pointer; font-size: 15px; }}
 .scale button.on {{ background: #0071e3; color: #fff; border-color: #0071e3; }}
 textarea {{ width: 100%; min-height: 44px; font: inherit; font-size: .92em; }}
 .done {{ color: #1a7f37; font-weight: 600; }}
 #finish {{ background: #f5f5f7; border-radius: 12px; padding: 14px 16px; margin: 24px 0 60px; }}
 #out {{ width: 100%; min-height: 120px; font-family: ui-monospace, Menlo, monospace; font-size: 12px; }}
 button.big {{ padding: 8px 16px; font-size: 15px; border-radius: 8px; border: 1px solid #0071e3; background: #0071e3; color: #fff; cursor: pointer; margin-right: 8px; }}
</style></head><body>
<h1>Mini-game playtest</h1>
<p>Participant ID: <strong>{html.escape(pid)}</strong> &nbsp;·&nbsp; about 30&ndash;40 minutes &nbsp;·&nbsp; please use a laptop or desktop browser.</p>
<ol class="steps">
 <li>There are <strong>4 games</strong>, and each game has <strong>two versions</strong>. Go through them from top to bottom.</li>
 <li>Click <strong>Open version</strong>: the game opens in a new tab. <strong>Play it for about 3 minutes</strong> (longer is fine).</li>
 <li>Come back to this tab and answer the three 1&ndash;10 questions for that version <em>before</em> opening the next one.</li>
 <li>Please do not go back to a version after rating it, and do not look the games up online.</li>
 <li>At the end, click <strong>Copy my results</strong> and send the text to the person who invited you.</li>
</ol>
<div id="games"></div>
<div id="finish">
 <strong>When you have rated all 8 versions:</strong><br>
 <button class="big" id="copy">Copy my results</button><button class="big" id="dl">Download as file</button>
 <span id="status"></span>
 <p style="font-size:.9em;margin:8px 0 4px">Your answers (saved in this browser, so reloading the page is safe):</p>
 <textarea id="out" readonly></textarea>
</div>
<script>
const PID = {json.dumps(pid)};
const PLAN = {json.dumps(plan)};
const QS = {q_json};
const KEY = "playtest-results-" + PID;
let state = {{}};
try {{ state = JSON.parse(localStorage.getItem(KEY) || "{{}}"); }} catch (e) {{ state = {{}}; }}
const save = () => {{ localStorage.setItem(KEY, JSON.stringify(state)); render(); }};
const vkey = (g, v) => g.game + "|" + v.pos;
const complete = (g, v) => {{ const s = state[vkey(g, v)] || {{}}; return QS.every(q => s[q.key]); }};

function render() {{
  const root = document.getElementById("games"); root.innerHTML = "";
  PLAN.forEach((g, gi) => {{
    const box = document.createElement("div"); box.className = "game";
    box.innerHTML = `<h2>Game ${{gi + 1}} of 4: ${{g.name}}</h2>`;
    const prevDone = gi === 0 || PLAN[gi - 1].versions.every(v => complete(PLAN[gi - 1], v));
    g.versions.forEach(v => {{
      const s = state[vkey(g, v)] || {{}};
      const unlocked = prevDone && (v.pos === 1 || complete(g, g.versions[0]));
      const div = document.createElement("div"); div.className = "ver" + (unlocked ? "" : " locked");
      div.innerHTML = `<strong>Version ${{v.pos}}</strong> &nbsp; <a class="open" href="${{v.url}}" target="_blank" rel="noopener">Open version ${{v.pos}}</a>
        ${{complete(g, v) ? '<span class="done">&nbsp; ✓ rated</span>' : ''}}`;
      div.querySelector("a").addEventListener("click", () => {{
        const t = state[vkey(g, v)] = state[vkey(g, v)] || {{}};
        if (!t.opened_at) {{ t.opened_at = new Date().toISOString(); save(); }}
      }});
      QS.forEach(q => {{
        const qd = document.createElement("div"); qd.className = "q";
        qd.innerHTML = `<label><strong>${{q.label}}.</strong> ${{q.text}}</label>`;
        const sc = document.createElement("div"); sc.className = "scale";
        for (let n = 1; n <= 10; n++) {{
          const b = document.createElement("button"); b.textContent = n; if (s[q.key] === n) b.className = "on";
          b.addEventListener("click", () => {{
            const t = state[vkey(g, v)] = state[vkey(g, v)] || {{}};
            t[q.key] = n; t.rated_at = new Date().toISOString(); save();
          }});
          sc.appendChild(b);
        }}
        qd.appendChild(sc); div.appendChild(qd);
      }});
      const ta = document.createElement("textarea"); ta.placeholder = "Pros / cons or any comment (optional)";
      ta.value = s.comment || "";
      ta.addEventListener("change", () => {{ const t = state[vkey(g, v)] = state[vkey(g, v)] || {{}}; t.comment = ta.value; save(); }});
      div.appendChild(ta); box.appendChild(div);
    }});
    root.appendChild(box);
  }});
  document.getElementById("out").value = csv();
}}

function csv() {{
  const esc = x => '"' + String(x ?? "").replace(/"/g, '""') + '"';
  const lines = ["participant_id,game,play_position,version_code,engagement,functionality,continue_playing,opened_at,rated_at,comment"];
  PLAN.forEach(g => g.versions.forEach(v => {{
    const s = state[vkey(g, v)] || {{}};
    lines.push([PID, g.game, v.pos, v.code, s.engagement ?? "", s.functionality ?? "", s.continue_playing ?? "",
                s.opened_at ?? "", s.rated_at ?? "", esc(s.comment)].join(","));
  }}));
  return lines.join("\\n");
}}

document.getElementById("copy").addEventListener("click", async () => {{
  const st = document.getElementById("status");
  try {{ await navigator.clipboard.writeText(csv()); st.textContent = " Copied!"; }}
  catch (e) {{ const o = document.getElementById("out"); o.select(); document.execCommand("copy"); st.textContent = " Copied (or select the box below and copy)."; }}
}});
document.getElementById("dl").addEventListener("click", () => {{
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv()], {{ type: "text/csv" }}));
  a.download = PID + "_playtest.csv"; a.click();
}});
render();
</script>
</body></html>
"""


if __name__ == "__main__":
    build()
