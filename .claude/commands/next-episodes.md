---
description: Run the 2-agent Mode Mittar pipeline (Analyst → Writer) and produce the next batch of episodes.
argument-hint: "[how many episodes, default 7] [optional focus, e.g. 'bhoot series' or 'long-form']"
---

Run the Mode Mittar content pipeline. Arguments: $ARGUMENTS

1. Launch the **mm-analyst** agent. Tell it today's date, the requested batch size (default 7) and any focus from the arguments. Wait for the brief path.
2. Read the brief yourself. If it has no long-form item for the coming week, or it repeats a past premise, send it back to mm-analyst once with that note.
3. Launch the **mm-writer** agent with the brief path. Wait for its table.
4. Reply to the creator in Hinglish with: the scoreboard line (ahead/behind on subs + watch hours), the episode table, and what they need to do (record/approve voices, render, upload). Do not upload anything.
