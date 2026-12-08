# Per-video publishing pack template

For each new video, copy `youtube.md`, `instagram.md`, `subtitles.srt`, and the `assets/` starter into its `publishing/` folder. Fill every platform-specific field before export. Keep the finished video, script, captions, cover art, and upload copy together under that video's own folder.

## Pack contents

- `youtube.md`: title, description, tags, pinned comment, category/audience notes, and thumbnail instructions.
- `instagram.md`: Reel caption, exactly five hashtags, cover note, accessibility text, and CTA.
- `subtitles.srt`: human-reviewed dialogue captions; sync final timestamps after the voice recording is approved.
- `assets/`: cover image(s), caption style references, and other per-video platform art.
- `captioning.md`: channel-wide burned-in caption and subtitle workflow.

Create one folder per video under `content/shorts/<video-slug>/` or `content/videos/<video-slug>/`. Never reuse another episode's title, description, pinned comment, hashtags, cover, or captions without adapting them.

YouTube upload behavior and specs change, so check the live platform before each upload. Current notes and source links are recorded in each episode's `youtube.md`.

`render_short_covers.py` is a repository-level starter renderer for the current Shorts. It reads original character artwork from the repo root; adapt its episode layout for future covers rather than copying the renderer into the per-video folder.
