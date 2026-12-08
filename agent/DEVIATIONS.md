# Protocol deviations (AI trials)

Everything that did not go exactly as `agent/RUNBOOK.md` describes is logged here, including
reruns. Rule fixed in advance: a run is replaced only for a procedural reason, never because of
its scores. Replaced runs stay in `agent/chatgpt_logs/` and are left out of the analysis.

| Run | Session ID | What happened | What we did |
|---|---|---|---|
| 1 | water-sort-32b1-T1 | Ran before the per-session `?s=` URL parameter existed (URL without `?s=`). It was the first visit to this version in the ChatGPT Work browser, so there was no saved data, and the game started at level 1. | Kept. |
| 2 | (no ID) | The prompt was pasted without its first line (`Playtest session ID: ...`). | Not used. Rerun. |
| 2 | 2048-f82f-T1 | The game opened on the unfinished board from the run above (194 moves, 2,588 points). The ChatGPT Work cloud browser keeps website data between chats, so that run's saved game was restored. The trial did not start from a fresh game. | Not used. Fixed the hosting script: saved data is now kept separately for each `?s=` session ID, and every trial URL carries its own ID. Rerun as `2048-f82f-T1-retry`. |
