# Editing and export workflow

## Free editor and vertical setup

### Takeaway
Use Kdenlive as the main editor for this workflow: it can place still-image animation, dialogue, captions, and SFX on one timeline. Shotcut is a workable alternative.

### Cited Findings
- Kdenlive is GPL free software, offers Windows installers/standalone builds, and supports Windows 10 or newer. ([Kdenlive installation](https://docs.kdenlive.org/en/getting_started/installation.html))
- Project Settings define dimensions, aspect ratio, frame rate, and scan mode; Kdenlive's layout and safe areas adapt to vertical profiles. ([Kdenlive Project Settings](https://docs.kdenlive.org/en/project_and_asset_management/project_settings.html))
- Kdenlive can import a numbered still-image sequence with a chosen frame duration, including a short duration for animation. ([Kdenlive Image Sequence](https://docs.kdenlive.org/en/project_and_asset_management/project_bin/image_sequence.html))
- Shotcut is free/open-source for Windows, and its manual includes Vertical HD 30/60 fps modes. Set the mode at project start: changing later can be risky and will not automatically reposition text or picture-in-picture elements. ([Shotcut download](https://shotcut.org/download/); [Shotcut Video Mode manual](https://shotcut.org/stockmedia/Shotcut%20User%20Guide.pdf#page=95))

### Inferences
- Recommended house profile: 1080×1920, 30 fps, progressive. This is a practical 9:16 production choice, not a stated YouTube requirement.
- For limited animation, use transparent PNG poses/mouth swaps and short image sequences only where motion needs frame-by-frame drawing; lay voice, reaction holds, captions, and SFX on Kdenlive's timeline.

### Gaps
- User hardware specs are unknown; playback/render speed may vary. The Kdenlive docs recommend proxy/preview features for lower-spec machines. ([Kdenlive installation](https://docs.kdenlive.org/en/getting_started/installation.html))

## Audio coordination and Shorts export

### Takeaway
Prepare dialogue as WAV, sync animation to it, and render an MP4 H.264/AAC. YouTube currently accepts square or vertical Shorts up to 3 minutes.

### Cited Findings
- YouTube's upload guidance says a Short must be square or vertical and up to 3 minutes. ([YouTube Help](https://support.google.com/youtube/answer/12779649?hl=en))
- Kdenlive includes MP4-H.264/AAC rendering and describes that preset as broadly compatible. ([Kdenlive Exporting](https://docs.kdenlive.org/en/exporting.html))
- Audacity is free, open-source desktop software for Windows 10/11; it can record with a microphone, edit/mix, reduce noise, and export WAV/MP3. ([Audacity FAQ](https://www.audacityteam.org/faq/))

### Inferences
- Practical order: record and clean speech in Audacity → export WAV → sync character poses and mouth swaps in Kdenlive → add original/cleared SFX and captions → export MP4-H.264/AAC → watch the whole file once before upload.
- Keep the Kdenlive project and source PNG/WAV assets together under `content/shorts/short-001/` for easy revisions.

### Gaps
- YouTube's cited Shorts guidance does not prescribe a specific resolution, frame rate, bitrate, or H.264 profile; 1080×1920/30 fps is our recommended house setting, not a platform rule.
