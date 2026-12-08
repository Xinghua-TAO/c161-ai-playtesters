# AI playtester prompt (ChatGPT Work)

The A/B testing agent is **ChatGPT Work** (OpenAI's agent in ChatGPT, which replaced the older
"agent mode"): it opens the game in its own cloud browser and plays it with mouse and keyboard. It is independent of the agent that made the game
modifications (Claude Code, Claude Opus 5.5), so the tester knows nothing about what was changed.

Each trial uses **one new chat** for **one version** of one game. Copy the prompt below and
replace `{SESSION_ID}` and `{URL}` with that trial's row from
[`data/ai_run_order.csv`](../data/ai_run_order.csv). The URL uses a neutral code, so it does
not say whether the version is the original or the modified one.

---

```text
Playtest session ID: {SESSION_ID}

You are an independent playtester for a small browser game. Your ratings must come from your own gameplay, not from reading about the game.

1. Open this page in your browser: {URL}
2. Actually play the game yourself for about 3-5 minutes of play (at least 30 moves or actions). If a level or a game ends, start the next level or a new game and keep playing. Use the game's own controls and on-screen instructions.
3. Do not look at the page source, do not search the web for this game, and do not visit any other website.
4. When you have finished playing, report:
   - What you did: roughly how many moves or actions, how far you got, and anything notable that happened.
   - Functionality pros and cons: what worked well, and what was confusing, hard to use or broken.
   - Three ratings from 1 to 10:
     (i) Engagement - How engaging did you find this game? (1 = not at all engaging, 10 = extremely engaging)
     (ii) Functionality - Weighing its functionality pros and cons (controls, clarity, anything that felt broken or confusing), how well does it work? (1 = very poorly, 10 = excellently)
     (iii) Willingness to continue - How willing are you to continue playing? (1 = not at all, 10 = very willing)
5. End your answer with exactly this line, with numbers only:
SCORES: engagement=<1-10>; functionality=<1-10>; continue=<1-10>
```

---

The three questions use the same wording as the questions on the human participants' rating
pages (`tools/build_site.py`, `QUESTIONS`).

If the agent stops to ask a question, reply only with:
`Please continue playing as instructed, then give your report and the SCORES line.`
Give no other hints.
