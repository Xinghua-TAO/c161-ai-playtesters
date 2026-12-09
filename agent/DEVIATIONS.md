# Protocol deviations (AI trials)

Everything that did not go exactly as `agent/RUNBOOK.md` describes is logged here, including
reruns. Rule fixed in advance: a run is replaced only for a procedural reason, never because of
its scores. Replaced runs stay in `agent/chatgpt_logs/` and are left out of the analysis.

| Run | Session ID | What happened | What we did |
|---|---|---|---|
| 1 | water-sort-32b1-T1 | Ran before the per-session `?s=` URL parameter existed (URL without `?s=`). It was the first visit to this version in the ChatGPT Work browser, so there was no saved data, and the game started at level 1. | Kept. |
| 2 | (no ID) | The prompt was pasted without its first line (`Playtest session ID: ...`). | Not used. Rerun. |
| 2 | 2048-f82f-T1 | The game opened on the unfinished board from the run above (194 moves, 2,588 points). The ChatGPT Work cloud browser keeps website data between chats, so that run's saved game was restored. The trial did not start from a fresh game. | Not used. Fixed the hosting script: saved data is now kept separately for each `?s=` session ID, and every trial URL carries its own ID. Rerun as `2048-f82f-T1-retry`. |
| 5 | 2048-f82f-T2 | ChatGPT Work's browser session was cancelled after about 60 s (18 moves). The agent declined to rate and wrote `SCORES: engagement=0; functionality=0; continue=0`. | Not used. Rerun as `2048-f82f-T2-retry`. |
| 27 | 2048-cb0c-T4 | The game opened on a saved, unfinished game already at 1,060 points. A saved game under this `?s=` ID can only come from an earlier chat with the same prompt, most likely one cut off by the usage limit (as in Run 29). | Not used. Rerun as `2048-cb0c-T4-retry`. |
| 29 | 2048-cb0c-T5 (1st chat) | The ChatGPT Work usage limit cut the run off. No ratings were given. | Not used. |
| 29 | 2048-cb0c-T5 (2nd chat) | The same prompt was pasted again into a new chat. The game opened on the 1st chat's saved, unfinished game (48 moves, 320 points), because both chats used the same `?s=` session ID. | Not used. Rerun as `2048-cb0c-T5-retry`. From now on, a cut-off run is always rerun with a new `-retry` ID. |
| 30 | water-sort-bd2c-T5 | The agent started at level 6 ("I cleared levels 6–9"). Levels 1–5 had been cleared by an earlier chat with the same prompt and were kept as saved progress under this `?s=` ID. | Not used. Rerun as `water-sort-bd2c-T5-retry`. |
| 39 | retroban-ae0e-T5 | The same prompt was run in two separate chats. Both chats started at level 1 and played the whole session. Retroban keeps no game progress between visits: the level is in the URL `#hash`, and `localStorage` holds only the animation and sound settings. So neither chat inherited the other's game. | **Both kept**, so that no run is picked or dropped by its scores. The first chat (as pasted) is Trial 5 (`retroban-ae0e-T5`) and the second is Trial 6 (`retroban-ae0e-T5-chat2`). Retroban original therefore has 6 AI trials; every other version has 5. |

## Notes (not deviations; kept and analysed as normal)

| Run | Session ID | Note |
|---|---|---|
| 10, 19, 21, 22, 25, 39 (2nd chat) | retroban-ae0e-T2, retroban-ab72-T2, retroban-ae0e-T3, retroban-ab72-T3, retroban-ae0e-T4 | The agent says it "used a route planner based on the visible board" (Run 19: "a route calculation based on the visible boards for levels 1 and 2") to get past level 1 and to check a sequence on level 3, and that it entered every move itself with the arrow keys. The prompt doesn't forbid this: no page source, no web search, no other sites. It is still a way of playing that human testers don't have, so the report discusses it. |
| 6–12 | (account) | The ChatGPT account was upgraded from Free to Plus on 2026-12-08, partway through the trials. Runs 6–10 ended with the Free-plan banner "Upgrade to Plus to continue this task in Work", and Run 12 with the Plus-plan banner "Upgrade to Pro for more of Astra's…". The operator reports that the model shown in the Work chat box, GPT-6.2 Sol at the Light setting, was the same before and after the upgrade. The "Astra" in the Plus banner is an upsell for another model, which was not used. The failed Run 5 (browser session cut off after about 60 s) happened on the Free plan. |
| 21 | retroban-ae0e-T3 | The copied chat shows a "Continue this chat" button between the prompt and the response. The ChatGPT Work usage limit was reached around this time (Run 22 ended with "You're out of Codex and Work usage"). The run went on in the same chat and the same browser session. The operator confirms they typed nothing in this chat apart from the prompt. Kept. |
