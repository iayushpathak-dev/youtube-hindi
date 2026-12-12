# Animation format tests on trial 02 audio (12 Dec 2026)

Three looks, same 47.6 s audio ("Bas paanch minute", ElevenLabs voices + SFX + music):

| | Style | How it's made |
|---|---|---|
| A | GitHub repo style | main's own renderer (`tools/mm/render.py`, clean style) with the v1 Bablu art. `trial02_repo_style_episode.json`: per-line audio cut from the dialogue stem, pauses solved so every line starts at its original time; mummy and narrator are off-screen speakers (the renderer has no art for them). 1080x1920/30 fps, audio swapped for the trial 02 mix. |
| B | Flat cartoon (NOT YOUR TYPE-inspired craft, own designs) | `toon.py flat`: procedural characters (Mittar, Bablu, Mummy) with 7 expressions and 4 mouth shapes driven by the voice; hard cuts per line, zoom punches, shake, speed-line backgrounds, a freeze-frame on the record scratch, a chappal throw, word-by-word Devanagari captions. 720x1280/24 fps. |
| C | Motion comic (common YouTube comic-dub format) | `toon.py comic`: the same characters inside comic panels that slide in; speech bubbles fill word by word, narrator caption boxes, halftone paper, big SFX lettering (धड़ाम!, SCRRRATCH!, ठप्प!!). |

Line timings come from pitch-based speaker segmentation of the v4 dialogue (see voice/trial01).
Owner verdict: pending.
