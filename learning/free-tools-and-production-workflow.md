# Free tools and production workflow

**Research checked:** 2026-12-08  
**Goal:** original Hindi anime-inspired comedy made with free desktop tools, with no AI-generated video.

For the current beginner setup and cited workflow, see [Build Original Hindi Shorts With Simple Hand Drawn Animation](reports/Free%20anime%20and%20voice%20workflow.md).

## Recommended starter setup

| Work | First choice | What it is good for | Limits / notes |
|---|---|---|---|
| Character design and drawing | [Krita](https://krita.org/en/download/) | Free drawing/painting and 2D frame animation; create original model sheets, expressions, poses, and transparent PNGs. | The official docs say Krita is not a full video/audio montage editor. Use it for art and frame sequences, not the whole finishing pipeline. |
| Hand-drawn 2D animation | [Pencil2D](https://www.pencil2d.org/) | Free, open-source, cross-platform tool for straightforward hand-drawn animation and small image sequences. | Best beginner path for limited poses and motion; use it to animate only the moments that need movement. |
| Optional advanced animation | [OpenToonz](https://opentoonz.github.io/e/index) | Free 2D animation with scene timing, compositing, and traditional frame workflows. | More production-oriented and takes time to learn. Upgrade to it if timing/compositing needs grow. |
| Optional camera/3D animation | [Blender Grease Pencil](https://docs.blender.org/manual/en/latest/grease_pencil/introduction.html) | Free/open-source 2D drawing and animation in a 3D scene; useful for camera moves and mixed 2D/3D. | Steeper learning curve. Use only if a shot needs its camera or 3D features. |
| Portrait editing and final assembly | [Kdenlive](https://kdenlive.org/en/download/) | Free video editor for 9:16 project profiles, image sequences, voice, captions, SFX, and MP4 export. | Use it to assemble and finish the Short; keep project settings vertical from the start. |
| Voice recording and cleanup | [Audacity](https://www.audacityteam.org/) | Free recording, trimming, noise-free editing, and level balancing for our own performances. | Record cleanly in a quiet room first; no effect can fully repair a bad recording. |
| Music and SFX, if needed | [YouTube Audio Library](https://support.google.com/youtube/answer/3376882?hl=en) | YouTube provides royalty-free production music and sound effects in Studio. | Check each track's license; some tracks require exact attribution. Store the track name, license, attribution, source, and date checked in `content/assets/credits.md`. We can also make our own simple SFX and start with no background music. |

Software being free does not make every drawing, font, model, sound, or downloaded asset free to reuse. Keep third-party assets out by default. When using one, follow its own license and write down the evidence before publishing.

## Voice recommendation: human first, Chatterbox optional

1. Record an original voice for each character with a phone or computer mic in a quiet room. Audacity is free. Distinct rhythm, pitch, pauses, and delivery can make two voices without imitating any actor or anime character.
2. If a synthetic Hindi voice is still useful, test Chatterbox locally as an experiment. Its official model page lists a Hindi single-language model and an MIT license, but the Chatterbox GitHub README says the project was retired in August 2026 and is no longer maintained. The Hindi model is about 2.1 GB and the page does not list an inference provider. Expect setup/download time and local compute; the tool is free to download, but that does not make hosted compute free or guarantee reliable support.
3. Use only a voice recording you made yourself or have explicit permission to use as a reference. Do not clone a celebrity, voice actor, or another creator. Save final voice files and session notes in `voice/`; do not treat a synthetic result as a real performance.

Sources: [Chatterbox project status and Hindi model references](https://github.com/resemble-ai/chatterbox) · [Hindi model card](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-hi)

## No-AI-video production path

1. **Write:** create an original Hindi situation and a one-line payoff in `scripts/`. Use the reference-video study worksheet in `learning/case_studies/` to describe craft choices without copying any scene.
2. **Design:** create an original character sheet with silhouette, palette, face shapes, outfit, expressions, and poses in `characters/`. Check that it cannot be mistaken for a known franchise character.
3. **Storyboard:** plan the opening image, two or three escalation beats, the payoff, and the last reaction. Plan for 9:16 phone viewing.
4. **Record:** perform the dialogue; keep clean takes and room tone. If the voice needs processing, edit the actual recording in Audacity.
5. **Animate manually:** draw/build poses and mouth shapes in Krita, then sequence only needed motion in Pencil2D. Use Kdenlive for a motion-comic made from held poses and image sequences; move to OpenToonz or Blender Grease Pencil only if a shot needs more advanced scene or camera control. No text-to-video or generated motion footage.
6. **Finish:** sync dialogue first, then add original or license-checked SFX/music. Export a phone-readable file to `content/shorts/` or `content/videos/`.
7. **Learn:** log the upload and its hypothesis in `learning/experiments.md`; compare retention and subscriber conversion against our own channel baseline.

## What to learn from reference Shorts

For each reference, observe and record:

- **Hook:** what conflict or unusual image appears immediately?
- **Premise:** can the viewer understand the situation in one sentence?
- **Character contrast:** what different desires or reactions create friction?
- **Escalation:** what changes every few beats to keep attention?
- **Payoff:** what reversal, visual gag, callback, or final reaction ends the joke?
- **Audience clue:** which everyday Hindi-speaking experience makes the setup feel familiar?
- **Original version:** what different setting, characters, wording, sequence, and punchline can we create from the broad craft lesson?

The prior research report identified a promising pattern in AniMischief's recently popular Shorts: a recurring pair, Indian everyday situations, and exaggerated challenge stakes. That is a hypothesis from channel/video titles and public performance snapshots, not proof that a specific hook or editing decision caused growth. Our own reference breakdowns should watch and describe the actual scene before making more detailed claims.

## Links checked

- [Krita download and license](https://krita.org/en/download/) · [Krita animation documentation](https://docs.krita.org/en/user_manual/animation.html)
- [OpenToonz official site and usage terms](https://opentoonz.github.io/e/index)
- [Pencil2D official download and documentation](https://www.pencil2d.org/download/) · [video export guide](https://www.pencil2d.org/doc/video-export-troubleshooting-guide)
- [Kdenlive official download](https://kdenlive.org/en/download/) · [project settings](https://docs.kdenlive.org/en/project_and_asset_management/project_settings.html) · [exporting](https://docs.kdenlive.org/en/exporting.html)
- [Blender Grease Pencil documentation](https://docs.blender.org/manual/en/latest/grease_pencil/introduction.html) · [Blender license](https://www.blender.org/about/license/)
- [Audacity official site and FAQ](https://www.audacityteam.org/) · [Audacity free/commercial use FAQ](https://manual.audacityteam.org/man/faq_about_audacity.html)
- [YouTube Audio Library guidance](https://support.google.com/youtube/answer/3376882?hl=en)
