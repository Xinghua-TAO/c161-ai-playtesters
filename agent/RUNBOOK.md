# Running the 40 AI trials

## Before the first trial

1. In ChatGPT (chatgpt.com), open **Settings → Personalization**:
   - turn **off** "Enable memory" (under *ChatGPT memory*), so no trial can see an earlier
     chat, game or rating;
   - turn **off** "Reference record history";
   - leave **Custom instructions** empty, so nothing extra is added to the prompt.
   Style and tone settings are left at their defaults.
2. Note the model ChatGPT Work shows in the chat box. For this study it was **GPT-6.2 Sol** at the
   **Light** power setting (the default) in every trial. It goes in the `model` column of
   `data/ai_scores.csv`.

## Each trial (follow `agent/TRIAL_PROMPTS.md`, Run 1 to Run 40)

1. Start a **new chat** and choose **Work** instead of Chat before typing.
2. Paste the prompt from [`PROMPT.md`](PROMPT.md), with this row's `session_id` and `url` filled in.
3. Wait until the agent finishes. If it asks something, send only the fixed reply in `PROMPT.md`.
4. Check that the answer ends with the `SCORES:` line, and that the game started fresh (level 1 or
   a new board). If something went wrong, log it in [`DEVIATIONS.md`](DEVIATIONS.md). Then run the
   trial again in a new chat with the prompt from `python3 tools/make_trial_prompts.py --retry <session_id>`.
   Its session ID and URL end in `-retry`, so it starts with clean saved data. Never rerun a trial
   because of its scores.
5. Copy the chat's **Share** link and keep it with the session ID.

The original and the modified trials are interleaved in a random order (seed 161), so a
change in the agent over the days of testing can't line up with one version.

## Recording each trial

The ChatGPT data export was slow to arrive, so each trial was recorded from the chat itself. The
final response (and any follow-up messages) was copied from ChatGPT, then

```bash
python3 tools/record_trial.py <session_id> response.txt [--followups followups.txt]
```

writes `agent/chatgpt_logs/<session_id>.md` (the exact prompt plus the copied response) and the
trial's row in `data/ai_scores.csv`.

## After the last trial: save the conversation logs (if the export arrives)

1. Go to **Settings → Data controls → Export data**. ChatGPT e-mails a zip that contains `conversations.json`.
2. Run

   ```bash
   python3 tools/extract_chatgpt_logs.py path/to/conversations.json --model "<model shown in ChatGPT>"
   ```

   It finds the chats whose prompt starts with `Playtest session ID:`, then:
   - writes each one to `agent/chatgpt_logs/<session_id>.md`, with every instruction and response;
   - fills `data/ai_scores.csv` with the three ratings parsed from the `SCORES:` line.

   No other chats from the export are copied.
