# Hindi character voice workflow

## Is Chatterbox viable for free Hindi character voices?

### Takeaway

Chatterbox can run locally without a hosted inference fee, but it is now retired research. Treat it as an optional experiment; the stable free baseline is original voice recording and editing.

### Cited Findings

- The upstream README says Chatterbox was retired in August 2026 and is no longer maintained; the archived code remains under MIT with no support or updates. It documents a 10-second reference clip for voice-conditioned generation. ([Chatterbox README](https://github.com/resemble-ai/chatterbox/blob/master/README.md))
- The Hindi single-language checkpoint is marked MIT, supports Hindi, and lists a checkpoint size of 2,143,990,224 bytes (about 2.14 GB), before dependencies and caches. The model card's example uses an audio prompt to change speaker voice. ([Hindi model card](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-hi/blob/main/README.md))
- The general model card lists Hindi among 23 supported languages and says generated audio includes a Perth neural watermark. ([Chatterbox model card](https://huggingface.co/ResembleAI/chatterbox))

### Inferences

- Use Chatterbox only if the user's existing local setup works; pin the environment because the upstream project will not provide fixes. Download/storage is material, and official sources reviewed do not give a reliable minimum GPU/VRAM requirement for the Hindi checkpoint.
- The user has confirmed in this conversation that the supplied reference WAVs are their own or otherwise cleared for cloning. They may be used as prompts on that basis; keep the resulting character voices original and do not present them as affiliated with GPT, Gemini, Claude, or another real creator/entity.

### Gaps

- Minimum RAM, VRAM, and CPU inference speed for the Hindi checkpoint are not specified in the official model card.
- The user's pasted generation script uses an API shape that may differ from current README examples; compatibility was not tested in this repo.

## What free voice workflow is most reliable?

### Takeaway

Record original performances first, then edit them in Audacity. A consenting performer can voice all three characters using distinct pace, pitch range, pauses, and delivery; compare the same audition lines before assigning voices.

### Cited Findings

- Audacity is free, open source, and available on Windows, macOS, and Linux; its manual permits personal, commercial, and educational use of the application under the GPL. ([Audacity FAQ](https://manual.audacityteam.org/man/faq_about_audacity.html))
- The official FAQ lists microphone recording, track editing, volume mixing, noise reduction, EQ, tempo adjustment, and common audio-format export; it links beginner tutorials for recording through export. ([Audacity FAQ](https://www.audacityteam.org/faq/))

### Inferences

- Audition each voice on the same short lines (neutral, excited, annoyed, whisper, punchline). Keep the original WAVs, edit selected takes in Audacity, and save voice direction cards for consistency.
- Temporary delivery ideas for the trio: Bablu speaks quickly and dramatically; Guddu is measured and dry; Bholu is earnest and literal. Treat these as draft directions, not locked character facts.

### Gaps

- The user's microphone, recording space, and audio setup are unknown, so recording quality cannot be assessed remotely.

## What rights and YouTube rules apply?

### Takeaway

Use the user's own voice, a consenting performer, or a clearly original synthetic voice. Do not clone a recognizable person or creator without permission.

### Cited Findings

- YouTube's impersonation policy expressly includes AI copying of a person's voice or likeness to mislead viewers into thinking the person owns or authorizes the content. ([YouTube impersonation policy](https://support.google.com/youtube/answer/2801947?hl=en))

### Inferences

- The MIT model license does not itself grant permission to clone a reference speaker; the user's explicit confirmation supplies the needed permission for these particular reference WAVs.
- Clearly fictional character voices should be designed to sound original. Check YouTube's AI disclosure setting against the final content and current policy when uploading.

### Gaps

- The user has cleared the reference WAVs for cloning; no independent provenance documentation was provided, so retain that confirmation in project notes.
