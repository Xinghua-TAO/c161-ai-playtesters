# AI Agents as Playtesters

Stats C161/C261 (Fall 2026) bonus project. Can an LLM agent stand in for human A/B testers
when we judge two versions of a mini-game?

For each of four web games we made **one** design change. An AI agent and six human players
each rated the original and the modified version on the same three 1–10 scales.

| Game | Design element changed | Original → modified |
|---|---|---|
| Water Sort | Visual feedback | The selected tube now rises higher, grows a little, and gets a yellow border and glow. |
| Gem Match | Reward / move budget | 20 moves per board → **30 moves**. |
| 2048 | Instructions | The one-line "How to play" becomes a step-by-step explanation with a worked example. |
| Retroban (Sokoban) | Interface contrast | The title bar (level set, move counter, level number) goes from 30 % opacity to fully opaque. |

Each game's folder has a README with the details: the upstream source and commit, and exactly
what changed. Run `diff -r games/<game>/original games/<game>/modified` to see the whole change.

## Repository layout

```
games/<game>/original/    unmodified upstream game (plus the storage-prefix script, see below)
games/<game>/modified/    the same game with the one design change
games/<game>/README.md    upstream source and commit, license, what changed
config/site.json          neutral URL code for every version
tools/make_assignment.py  random assignments (seed 161) -> data/assignment.csv, data/ai_run_order.csv
tools/build_site.py       builds the playtest website (_site/), deployed to GitHub Pages
tools/extract_chatgpt_logs.py  ChatGPT export -> agent/chatgpt_logs/*.md + data/ai_scores.csv
agent/PROMPT.md           the exact prompt given to the AI playtester
agent/RUNBOOK.md          how each AI trial was run
agent/chatgpt_logs/       full conversation logs, one per AI trial
data/assignment.csv       which version each participant played first, per game
data/ai_run_order.csv     the 40 AI trials in the order they were run
data/raw_human/P0x.csv    each participant's ratings as exported from their rating page
data/human_scores.csv     all human ratings, labelled (participant IDs only)
data/ai_scores.csv        all AI ratings, labelled by game, version and trial
analysis/analyze.py       tables and figures for the report
analysis/results.md, analysis/figures/
```

## Playtest website

GitHub Pages: <https://xinghua-tao.github.io/c161-ai-playtesters/>

- `v/<game>/<code>/`: each game version. The 4-character code doesn't say whether it is the
  original or the modified version (the mapping is in `config/site.json`), so neither the
  players nor the AI agent can tell from the URL.
- `play/P01.html` … `play/P06.html`: one page per participant. It lists the four games in
  order, each game's two versions in that participant's assigned order, and the rating questions.

## Procedure

**Ratings** (identical wording for humans and AI, see `QUESTIONS` in `tools/build_site.py`
and `agent/PROMPT.md`). Each is a 1–10 score, and the total is out of 30:

1. Engagement: how engaging the version was.
2. Functionality (pros & cons): how well the version works, weighing its pros and cons.
3. Willingness to continue: how willing the player is to keep playing.

**Humans.** Six friends and family members of the author. None of them had played these
games or similar ones before. Each played on a computer through their own rating page, and each
played both versions of all four games, about 3 minutes per version, and rated each version
right after playing it. For each game, 3 participants were randomly assigned to play the
original first and the other 3 the modified version first (`data/assignment.csv`, seed 161).
Participants are identified only as P01–P06 in this repository.

**AI.** **ChatGPT Work**, OpenAI's agent in ChatGPT, with the model **GPT-6.2 Sol** at the **Light** power
setting (the default shown in the Work chat box; the same for every trial). It plays the game in its own cloud
browser with mouse and keyboard. That makes 4 games × 2 versions × 5 independent trials = 40 trials (41 kept:
Retroban original has 6, see `agent/DEVIATIONS.md`). Each trial was
a new chat with ChatGPT memory turned off ("Enable memory" off) and no custom instructions,
so no gameplay or rating carried over. Each trial's URL also carries its own session ID (`?s=`), so it starts with clean saved
game data. This matters because the ChatGPT Work cloud browser keeps website data between chats.
Trials ran in a shuffled order (`data/ai_run_order.csv`). Reruns and other deviations are logged in
`agent/DEVIATIONS.md`. The prompt is in
`agent/PROMPT.md`, and the full logs are in `agent/chatgpt_logs/`.

**Independence of agents.** The game modifications were made with **Claude Code (Claude Opus 5.5)**.
The A/B testing agent is **ChatGPT Work with GPT-6.2 Sol** (OpenAI), a different system. It was told nothing
about the modifications.

## Reproducing

Requirements: Python 3.9+ with `pandas`, `numpy`, `scipy` and `matplotlib` (only the analysis
needs these; building the site needs only the standard library).

```bash
# 1. (already done, output committed) random assignments, seed 161
python3 tools/make_assignment.py

# 2. build and serve the playtest site locally
python3 tools/build_site.py
python3 -m http.server -d _site 8000      # open http://localhost:8000/play/P01.html

# 3. AI trials: follow agent/RUNBOOK.md (ChatGPT Work, GPT-6.2 Sol, Light; prompts in agent/TRIAL_PROMPTS.md).
#    Record each trial from the copied answer (writes agent/chatgpt_logs/ and data/ai_scores.csv):
python3 tools/record_trial.py <session_id> response.txt
#    (or, if the ChatGPT data export is available: tools/extract_chatgpt_logs.py conversations.json --model ...)

# 4. human ratings: put each participant's exported CSV in data/raw_human/P0x.csv

# 5. tables and figures
python3 analysis/analyze.py               # -> data/human_scores.csv, analysis/results.md, analysis/figures/
```

No API keys are used or stored in this repository.

## Credits and licenses

All four games are MIT-licensed. Their license files are kept next to the copied code:
Water Sort by [mashukui/web-games](https://github.com/mashukui/web-games), Gem Match by
[gamelabz/html5-game-match-3](https://github.com/gamelabz/html5-game-match-3), 2048 by
[Hanazar-Games/2048-Original](https://github.com/Hanazar-Games/2048-Original) (based on Gabriele
Cirulli's 2048), and Retroban by [607011/Retroban](https://github.com/607011/Retroban) (Oliver Lau).
