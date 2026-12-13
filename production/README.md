# production/: the Mode Mittar video factory

Everything needed to make a video in the fixed house format. **Rules: `../FORMAT_CHECKLIST.md` (read it first).**

## Folders
| Folder | What |
|---|---|
| `scripts/*.mms` | Episode scripts: dialogue + poses + shots + SFX in one text file |
| `engine/mms.py` | Script parser + voice ids. A line's audio file is `<slug>_<md5(speaker+tts)[:8]>.mp3`, so editing one line only needs that line regenerated |
| `engine/build_audio.py` | Timeline + dialogue stem (×1.12 tempo for shorts, ×1.10 long) + automatic and scripted SFX + music beds + ducking + −14 LUFS |
| `engine/render.py` | Animation (shots, lip-sync, effects incl. `serial` triple zoom). Shorts 1080×1920, long 1920×1080 |
| `engine/qa.py` | Contact sheet: one still per event, look at it before every full render |
| `engine/thumbs.py` | Thumbnails (edit the `make(...)` calls at the bottom for a new video) |
| `engine/cutsheet.py`, `engine/mouthopen.py` | New Gemini pose sheet → cut-outs; Gemini "open mouth" edit → `<pose>_open.png` + `poses.json` |
| `engine/unpack.py` | Unpacks the `.bin` audio batch the browser downloads |
| `engine/poses.json` | Mouth centre/width (+ eyes for blinks) per pose |
| `cut/` | All poses (RGBA) + drawn open mouths |
| `bg/` | bedroom / living / kitchen (portrait; long videos crop the middle to 16:9) |
| `sfx/`, `music/` | Sound library (signature: `dadi_entry`, `mummy_danger`, `tvserial_sting`) |
| `audio/lines/` | All TTS lines generated so far |
| `metadata/<slug>.md` | Title, description (+ chapters), hashtags, pinned comment |
| `thumbs/<slug>.jpg` | Thumbnails |
| `out/` | Final videos |
| `jobs*.json`, `tts_jobs*.json` | TTS/SFX job lists that were sent to the browser (history) |

## Episodes, batch 1 (13 Dec 2026). v3 = v2 + Bablu sleeps in bed + brushing pose + Devanagari re-takes of Mummy/dhoondh lines
| Slug | Format | Length | Hook (first 2 s) | Status |
|---|---|---|---|---|
| long01_bas_5_minute | 16:9 | 5:04 | Mummy: "BABLU! Saade nau baj gaye!" + text | rendered v3 |
| short01_result | 9:16 | 0:44 | Mummy: "Beta... result aa gaya?" | rendered v3 |
| short02_remote | 9:16 | 0:41 | Papa: "TV ka remote kisne chhupaya?!" | rendered v3 |
| short03_sharma_aunty | 9:16 | 0:39 | Sharma: "HAAWW! Naukri nahi lagi?!" | rendered v3 |
| short04_mehmaan | 9:16 | 0:43 | Mummy: "Mehmaan aa rahe hain! SAB CHHUPAO!" | rendered v3 |
| short05_dadi_whatsapp | 9:16 | 0:41 | Dadi: "Kal se sooraj nahi niklega!" | rendered v3 |
| short06_charger | 9:16 | 0:33 | Bablu: "MUMMYYY! Charger nahi mil raha!" | rendered v3 |
| short07_kuch_nahi_bolungi | 9:16 | 0:38 | Mummy: "Main kuch nahi bolungi." (serial zoom) | rendered v3 |

## Make a new episode (step by step)
1. Write `scripts/<slug>.mms` (copy a short as a template). Only poses listed in `characters_v3/CAST.md` / present in `cut/`.
   Check it: `python3 engine/mms.py scripts/<slug>.mms`.
2. List lines without audio:
   ```python
   import sys,glob,json,os; sys.path.insert(0,'engine'); from mms import parse
   jobs=[[i['id'],i['voice'],i['tts']] for p in glob.glob('scripts/*.mms') for i in parse(p)[1] if i['kind']=='line' and not os.path.exists(f"audio/lines/{i['id']}.mp3")]
   json.dump({"tts":jobs,"sfx":{}},open('jobsN.json','w'),ensure_ascii=False)
   ```
   Commit + push it.
3. In the owner's built-in browser: a tab on `https://elevenlabs.io/robots.txt` that has the key in `sessionStorage.mmk` (the owner keeps it there; never copy the key anywhere). Fetch the job file from `raw.githubusercontent.com/iayushpathak-dev/youtube-hindi/<commit>/production/jobsN.json`, call `POST /v1/text-to-speech/{voice}` (model `eleven_v3`, stability 0.5) one line at a time, then pack the results into ONE `.bin` download (4-byte LE header length + JSON `[{n:"lines/<id>",s:size}]` + bytes). The owner clicks Save; stage it from `~/Downloads`; `python3 engine/unpack.py <file>`.
4. `python3 engine/build_audio.py <slug>` → `python3 engine/qa.py <slug> /tmp/qa.jpg` (look at it!) → `python3 engine/render.py <slug> video out/<slug>.mp4`.
5. Thumbnail (`engine/thumbs.py`), `metadata/<slug>.md`, update this table, commit, send the MP4 to the owner and copy it to `~/Downloads/ModeMittar/` on their PC.

## Known limits
- Claude can't hear audio: the 4 newer voices (Papa, Dadi, Sharma Aunty, Guddu) were designed from text descriptions and need the owner's ear.
- Lines voiced before 13 Dec 10:00 are Roman-script takes (only Mummy + "dhoondh" lines were re-done in Devanagari). If the owner reports more "tootla" words, re-take only those lines (Devanagari part of the line → new id → generate just that).
- Guddu has no art yet (phone voice only). Bhootu and Tiwari Sir (in CAST.md) have no art or voice yet.
