# Beginner Audio Workflow

## Which free tools fit this channel?

### Takeaway
Use Audacity for recording and cleanup, LMMS for original character motifs and short musical stings, and Kdenlive for the final video timeline and mix. Keep the dialogue dry and understandable first; add music and SFX on separate tracks only where they improve a joke.

### Cited Findings
- Audacity is free, open-source recording and editing software for Windows, macOS, and Linux. Its manual covers editing, noise reduction, compression, normalization, and saving a project for later editing. — [Audacity](https://www.audacityteam.org/); [Audacity basic recording, editing, and exporting](https://manual.audacityteam.org/man/basic_recording_editing_and_exporting.html)
- Audacity recommends aiming for recording peaks around −6 dB and discusses normalizing an edited voice recording to −2 dB peak as one basic workflow; that is a headroom practice, not a platform loudness target. — [Audacity basic recording, editing, and exporting](https://manual.audacityteam.org/man/basic_recording_editing_and_exporting.html)
- Noise reduction can introduce audible distortion or “musical noise” artifacts, especially when the noise is variable or loud. Use it lightly and compare the processed voice with the untouched recording. — [Audacity Noise Reduction manual](https://manual.audacityteam.org/man/noise_reduction.html)
- LMMS is free and open-source. Its Song Editor, piano roll, beat editor, mixer, and included instruments/effects support composing short original motifs without needing external samples. — [LMMS FAQ](https://docs.lmms.io/user-manual/getting-started/faq); [LMMS Song Editor](https://docs.lmms.io/user-manual/production/creating-a-track); [LMMS project features](https://github.com/LMMS/lmms/blob/master/README.md)
- Kdenlive is free and open-source. Its audio mixer provides per-track mute/solo, volume, balance, and effect-stack controls; it includes compressor/expander, limiter, fade, gain, and normalization effects. — [Kdenlive](https://kdenlive.org/en/); [Kdenlive audio mixer](https://docs.kdenlive.org/en/effects_and_filters/audio.html); [Kdenlive audio effects](https://docs.kdenlive.org/en/effects_and_filters/audio_effects/volume_and_dynamics/index.html)
- Audacity's dialogue-plus-music tutorial recommends adjusting the music relative to the narration with envelopes or Auto Duck, and warns that over-compression can make a voice sound unnaturally squashed. — [Audacity narration and music mixing tutorial](https://manual.audacityteam.org/man/tutorial_mixing_a_narration_with_background_music.html)

### Inferences
- Beginner pipeline: record and edit the voice in Audacity; compose reusable 1–3 second character motifs in LMMS; export those as WAV; place dialogue, motifs, motivated Foley, ambience, and optional music on separate Kdenlive tracks.
- For this channel's style, skip automatic door/footstep sounds. Add a door sound only when the entrance, reveal, pause, or punchline depends on hearing it. This is the user's creative direction, not a technical requirement.
- Noise reduction should be a repair step, not a default vocal effect. Keeping the untouched original makes it easy to undo a metallic or muffled result.

### Gaps
- The cast's core comic personalities are not finalized. Motif instruments and rhythms should stay provisional until the character bible is agreed.
- No external audio assets were tested; this note recommends a tool workflow, not a selected SFX pack.

## What formats, loudness, and peaks should we target?

### Takeaway
Use 48 kHz as the common project rate and export the finished Short as stereo MP4 with AAC-LC at 48 kHz. YouTube's upload guidance does not state a target LUFS level; use −1 dBTP as a conservative true-peak ceiling and judge dialogue audibility on a phone before release.

### Cited Findings
- YouTube's recommended upload settings list AAC-LC (or supported alternatives), stereo channels, and 48 kHz sample rate. Its troubleshooting guidance also accepts 44.1 or 48 kHz audio and gives 128–256 kbps for AAC-LC. — [YouTube recommended upload encoding settings](https://support.google.com/youtube/answer/1722171); [YouTube upload troubleshooting](https://support.google.com/youtube/answer/58134)
- Kdenlive's voice-over capture settings support mono or stereo and list 48 kHz as the default sample rate (with 44.1 and 96 kHz also available, depending on the device). — [Kdenlive audio capture settings](https://docs.kdenlive.org/en/getting_started/configure_kdenlive/configuration_capture.html)
- The AES recommends a maximum true-peak level no higher than −1 dBTP at the input of lossy-encoded streams. Its distribution-loudness table includes −18 LUFS for measurable speech/assorted content; this is AES guidance, not a YouTube-mandated target. — [AES TD1008 recommendations](https://aes.org/wp-content/uploads/2026/10/20210924_TD1008_v3.13.pdf)
- YouTube's recommended upload settings specify codecs, channels, and sample rate, but do not prescribe an integrated-LUFS target. — [YouTube recommended upload encoding settings](https://support.google.com/youtube/answer/1722171)
- Audacity's manual distinguishes peak normalization from loudness normalization: matching peak values alone does not necessarily make separate tracks sound equally loud. — [Audacity Amplify and Normalize](https://manual.audacityteam.org/man/amplify_and_normalize.html); [Audacity Loudness Normalization](https://manual.audacityteam.org/man/loudness_normalization.html)

### Inferences
- Record dialogue as mono WAV at 48 kHz; use 24-bit if the recording device supports it, and keep a clean unprocessed source. Keep stereo for music or spatial ambience, then render the final mix to stereo.
- Keep the master at or below −1 dBTP before AAC encoding to leave room for codec overshoots. Do not chase a LUFS number by crushing the dynamics; keep the dialogue clear and compare the upload on a phone.
- Start with AES's −18 LUFS speech guidance only as a reference point for a dialogue-led mix. A short comedy mix contains speech, music, and effects, so check the actual result rather than treating −18 LUFS as a rule.

### Gaps
- YouTube's public upload specification does not provide a fixed loudness-normalization target or a creator-specific LUFS requirement.
- Loudness can vary with dialogue level, music density, and the joke's intended pause. A final target should be checked against the first few Mode Mittar uploads.

## How should source audio and reusable stems be organized?

### Takeaway
Keep an editable project plus separate, clearly named WAV assets for dialogue, each character motif, Foley/SFX, ambience, music, and the final mix. Never overwrite the raw recording; retain reusable cues and episode-specific mixes separately.

### Cited Findings
- Audacity project files retain editable project data, including labels and envelope points; WAV is a lossless export for use in other applications. The manual recommends exporting a safety copy before editing and saving the project for later work. — [Audacity Save Project](https://manual.audacityteam.org/man/file_menu_save_project.html); [Audacity recording and export workflow](https://manual.audacityteam.org/man/basic_recording_editing_and_exporting.html)
- Kdenlive's audio mixer exposes per-track solo, mute, volume, balance, and effect controls, supporting a separate-track mix rather than baking everything together too early. — [Kdenlive Audio Tools](https://docs.kdenlive.org/en/effects_and_filters/audio.html)
- Kdenlive can extract a clip's audio stream as a 48 kHz WAV and add it to the project bin. — [Kdenlive Project Bin](https://docs.kdenlive.org/en/project_and_asset_management/project_bin/project_bin_use.html)

### Inferences
- Suggested repo layout: `audio/recordings/raw/`; `audio/recordings/edited/`; `audio/characters/{bablu,guddu,bholu}/motifs/`; `audio/sfx/foley/`; `audio/music/`; `content/shorts/<episode>/audio/{dialogue,foley,motifs,music,master}/`.
- Naming pattern: `character_or_scene_cue_variant_v01.wav`; keep the LMMS source project (`.mmp`) beside exported motif WAVs, and keep the Audacity project (`.aup3`) beside raw/edited dialogue. Export a final 48 kHz stereo WAV master before video encoding, then let Kdenlive produce the AAC-LC delivery file.
- Mix order: clean dialogue first, add only scene-motivated ambience and Foley, bring in the character cue after the dialogue is intelligible, then audition the punchline with and without the sting. Let the joke's timing—not the presence of an available sound—decide whether a cue stays.
- If third-party audio is ever added, record its URL, license, attribution, and date checked in the project's credits log before using it; otherwise the starter package can remain entirely original.

### Gaps
- The exact repository folder layout and episode stem naming should be confirmed when the first sound-design session begins.
- No audio assets, motifs, or mix presets were created as part of this research note.
