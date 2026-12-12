# production/: the Mode Mittar video factory

Everything needed to make a video in the fixed house format (see `../FORMAT_CHECKLIST.md`).

| Folder | What |
|---|---|
| `scripts/*.mms` | Episode scripts (dialogue + poses + shots + SFX in one file) |
| `engine/` | `mms.py` parser · `build_audio.py` timeline + mix · `render.py` animation · `cutsheet.py` / `mouthopen.py` art tools · `unpack.py` browser batch · `qa.py` contact sheet · `poses.json` mouth/eye data · `fonts/` |
| `cut/` | Character poses (RGBA cut-outs) + `<pose>_open.png` drawn open mouths |
| `bg/` | Backgrounds: bedroom, living, kitchen (portrait 9:16; long videos crop them to 16:9) |
| `sfx/`, `music/` | Sound library (ElevenLabs + earlier kits) |
| `metadata/` | YouTube title / description / hashtags per video |
| `audio/lines/` | Per-line TTS mp3s (named `<slug>_<hash>.mp3`, so editing one line only needs that line regenerated) |
| `out/` | Rendered videos |

## Episodes (batch 1, 13 Dec 2026)
| Slug | Format | Length | Status |
|---|---|---|---|
| long01_bas_5_minute | long 16:9 | 5:00 | rendered, owner review pending |
| short01_result | short 9:16 | 0:46 | rendered |
| short02_remote | short | 0:43 | rendered |
| short03_sharma_aunty | short | 0:44 | rendered |
| short04_mehmaan | short | 0:46 | rendered |
| short05_dadi_whatsapp | short | 0:43 | rendered |
| short06_charger | short | 0:37 | rendered |
| short07_kuch_nahi_bolungi | short | 0:43 | rendered |

## Make a new episode
1. Write `scripts/<slug>.mms` (copy a short as a template). Use only poses that exist in `cut/`.
2. Make the TTS job list for lines without audio (see the snippet in FORMAT_CHECKLIST §2), push it, and generate it in the owner's browser; unpack the `.bin` with `engine/unpack.py`.
3. `python3 engine/build_audio.py <slug>` → `python3 engine/qa.py <slug> /tmp/qa.jpg` (look!) → `python3 engine/render.py <slug> video out/<slug>.mp4`.
