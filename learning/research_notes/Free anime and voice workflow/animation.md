# Free desktop 2D animation workflow

## Which free tools fit an original Hindi animated Short?

### Takeaway

Start with **Krita for character sheets/storyboards, Pencil2D for simple hand-drawn motion, and Kdenlive for editing**. Move to OpenToonz only if scenes need a more production-oriented animation timeline; keep Blender Grease Pencil optional for later camera or cut-out experiments.

### Cited Findings

- Krita includes frame-by-frame raster animation, timeline and onion skin. Its manual warns frames stay in memory, recommends planning short clips and suggests 12 fps for beginners; it says to use a separate video editor for animatics and final audio/video assembly because Krita lacks extensive montage functions. [Krita animation manual](https://docs.krita.org/en/user_manual/animation.html)
- Krita says artists own artwork made in Krita and may use it commercially. [Krita license](https://krita.org/en/about/license/)
- Pencil2D is free, open source and supports Windows, macOS and Linux, with bitmap and vector drawing for traditional animation. Its download page lists stable v0.7.2, updated March 13, 2026. [Pencil2D about](https://www.pencil2d.org/about) · [Downloads](https://www.pencil2d.org/download/)
- OpenToonz supports raster/vector images, Xsheet and timeline interfaces, and node compositing. It explicitly permits both commercial and non-commercial projects, but its production tooling has more concepts to learn. [OpenToonz official overview](https://opentoonz.github.io/e/index)
- Kdenlive's project settings allow custom dimensions, aspect ratio including 9:16, and frame rate; vertical profiles adjust layout and safe areas. Its official download page offers Windows builds (Windows 10 or newer). [Kdenlive project settings](https://docs.kdenlive.org/en/project_and_asset_management/project_settings.html) · [Downloads](https://kdenlive.org/en/download/)

### Inferences

- For the first short, Pencil2D should be simpler than OpenToonz or Blender. Reuse original character drawings with held poses, mouth swaps, eye/hand changes and short reactions rather than drawing every frame.
- Draw art/poses in Krita, animate a few scene files in Pencil2D at 12 fps, then assemble scenes, dialogue, captions and SFX in a 1080×1920/30 fps Kdenlive project. The 30 fps delivery profile is a practical recommendation, not a platform requirement.
- Blender Grease Pencil offers frame-by-frame drawing, transforms and cut-out/deformation animation, but its 2D-in-3D interface makes it a later option rather than the beginner default. [Blender Grease Pencil manual](https://docs.blender.org/manual/en/5.0/grease_pencil/animation/introduction.html)

### Gaps

- Hardware and drawing-tablet availability are unknown; test a 5-second portrait scene before building a full Short. Krita can consume substantial RAM and Kdenlive recommends more memory for HD projects.
- Software licenses do not clear outside fonts, brushes, audio, plugins or artwork. Keep those original or check and record their individual licenses.

## What is the no-AI-video production path?

### Takeaway

Use a small hand-drawn scene pipeline: script, storyboard, dialogue recording, limited animation, vertical edit. This stays fully local and avoids text-to-video or generated motion footage.

### Cited Findings

- Krita's manual recommends planning with a script/outline, storyboard and animatic, and dividing animation into short clips; it specifically points users to video editors for animatics and final composition. [Krita animation manual](https://docs.krita.org/en/user_manual/animation.html)
- Kdenlive's current manual supports vertical 9:16 project profiles and adapts its edit layout and safe areas to portrait framing. [Kdenlive project settings](https://docs.kdenlive.org/en/project_and_asset_management/project_settings.html)
- Pencil2D's export guide notes its movie export relies on FFmpeg and recommends using a separate editor to combine animation and multiple audio clips when needed. [Pencil2D export guide](https://www.pencil2d.org/doc/video-export-troubleshooting-guide)

### Inferences

- First pass for each Short: record dialogue; create one vertical storyboard; draw neutral, talking, shocked and payoff poses for Bablu, Guddu and Bholu; animate only the moves needed for the joke; finish captions and SFX in Kdenlive.
- Keep each shot's editable project and rendered scene beside the Short's content folder so later edits do not depend on app caches or another working directory.

### Gaps

- Exact export codec support depends on the installed FFmpeg/Kdenlive build. Verify sync and playback with a brief test render before production.

## What does “free” cover?

### Takeaway

The listed tools are free to use for making original channel art and video, including commercial output according to the relevant official pages. Free software does not make third-party assets or voice references automatically cleared.

### Cited Findings

- Krita permits commercial use of an artist's own artwork. [Krita license](https://krita.org/en/about/license/)
- OpenToonz permits free commercial and non-commercial projects. [OpenToonz official overview](https://opentoonz.github.io/e/index)
- Kdenlive is free and GPL-licensed; official Windows builds are available. [Kdenlive introduction](https://docs.kdenlive.org/en/getting_started/introduction.html) · [Downloads](https://kdenlive.org/en/download/)

### Inferences

- Local drawing, animation and editing avoid per-generation charges and keep editable sources in the repo.
- Human-recorded original performances remain the safest free starting voice path. The user later confirmed the supplied `papa/gpt/claude/gemini` reference WAVs are their own or cleared for cloning; they can be used for this project's audition tests.

### Gaps

- This note does not clear any particular font, sound, brush, add-on, character design or voice recording. Record evidence and attribution for outside assets before publishing.
