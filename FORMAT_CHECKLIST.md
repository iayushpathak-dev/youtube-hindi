# Mode Mittar: FORMAT CHECKLIST (read this first, every agent, every video)

The owner chose this format on 13 Dec 2026 ("same format used in every video"). Don't invent a new style.
Change the format only when the owner asks, and then update this file in the same commit.

## 0. Before you start
- [ ] Read this file, `AGENTS.md`, `characters_v3/CAST.md` and `production/README.md`.
- [ ] Owner talks in Hinglish → reply in short Hinglish.
- [ ] Repo rules still hold: original characters only; no AI-generated **video** (AI still art is OK); learn style from NOT YOUR TYPE, never copy its lines/scenes; no abuse/punching down; don't upload/publish or spend paid credits without a clear request.
- [ ] Owner's own voice recordings are private: never commit them.

## 1. Script (production/scripts/<slug>.mms)
- [ ] Shorts: 35–60 s, 12–18 lines. Long: 4.5–6 min, 80+ lines, sketches tied together by the narrator plus a running gag and a callback ending.
- [ ] **Hook in the first 2 seconds:** line 1 is a scream/shout/threat or a shocking question, with `shake`/`burst`/`zoom` and a hit SFX. No intro, no logo first.
- [ ] Line 2 = Mittar (narrator) states the relatable "type" in one fast sentence (studio shot).
- [ ] Escalate every 3–4 lines; a scream/punch roughly every 15–20 s; twist before the end; Mittar's punchline closes. Shorts end on a line that loops/invites a share ("gyaarah logon ko bhejo"); long video ends with the outro CTA plus a comment question.
- [ ] Format of each line: `NAME:pose [emotion, tags] Text {fx}`. Text is Roman Hinglish (it goes to TTS). Big on-screen words in `text=`/`card=`/`bubble=` use Devanagari.
- [ ] Every pose used must exist in `production/cut/` (`ls production/cut`). New pose → see §3.
- [ ] Parse check: `python3 production/engine/mms.py production/scripts/<slug>.mms`

### .mms quick reference
```
TITLE: ... | SLUG: ... | FORMAT: short|long
SCENE <bedroom|living|kitchen> | name=pose@x ... | music=<playful|sneaky|calm|chase|none>
NAME[:pose] [tags] Spoken text {fx}
BEAT <seconds> {fx}
fx: wide close vo studio shake burst speed zoom splash sparkle phone listener=name[:pose]
    text="…" card="…" bubble="…" sfx=a,b outro
```
Shot rules (automatic): MITTAR → studio (purple-tinted blurred room) unless `vo` (then the room in a wide shot);
other speakers → close-up unless `wide`; `phone` → close-up of the listener plus a "(फ़ोन पर)" tag; `card` → full-screen text card.

## 2. Audio (fixed)
- [ ] Voices: ElevenLabs `eleven_v3`, stability 0.5, one TTS call per line (`production/engine/mms.py` VOICES has the ids):
  MITTAR = MM Narrator, BABLU = MM Bablu, MUMMY = MM Mummy, PAPA = MM Papa, DADI = MM Dadi, SHARMA = MM Sharma Aunty, GUDDU = MM Guddu.
  A new character gets a designed voice (`/v1/text-to-voice/design`, model `eleven_ttv_v3`); add it to VOICES and CAST.md.
- [ ] TTS runs in the owner's browser (API key `mode-mittar-claude`, kept only in the ElevenLabs tab's sessionStorage, never in git or chat). Push the job list to the repo, fetch it from raw.githubusercontent in a tab on `elevenlabs.io/robots.txt`, generate sequentially, then pack everything into ONE `.bin` download (4-byte header length + JSON index + bytes). Unpack with `production/engine/unpack.py`.
- [ ] Pacing constants live in `build_audio.py` (gap 0.12 s, punch gap 0.04 s, scene gap 0.30 s). Don't change them per video.
- [ ] SFX on almost every punch, from `production/sfx/` (missing ones: generate with `/v1/sound-generation` and add them to the library). Music bed per scene from `production/music/` (playful / sneaky / calm / chase), ducked −9 dB under speech; `music_outro` on the outro.
- [ ] Final mix: loudnorm −14 LUFS, true peak −1 dB (done by `build_audio.py`).

## 3. Art (fixed style)
- [ ] All art = Gemini (owner's account, chat "Mode Mittar Lineup") in the established style: bold outlines, flat bright colours, simple cel shading. Prompts start with "Same exact art style, line weight, colouring and proportions…".
- [ ] Pose sheets: landscape 16:9, white background, figures **well separated**, light floor shadow, no text. Cut with `engine/cutsheet.py`.
- [ ] Every closed-mouth pose needs a real drawn open-mouth variant: ask Gemini to edit the same sheet "change ONLY the mouth… open as if saying 'aa'", then run `engine/mouthopen.py` (aligns it, pastes only the mouth, writes `<pose>_open.png` and its mouth position into `poses.json`). **Never paint mouths in code** (owner rejected the round painted mouth).
- [ ] Open-mouth poses (shouting/laughing) get `open: true` plus mouth centre/size in `poses.json`; they talk by stretching the drawn mouth.
- [ ] Backgrounds: portrait 9:16 for shorts (`bg/<name>.png`), landscape 16:9 for long videos (`bg/<name>_wide.png`), same room in both.

## 4. Animation (fixed: `production/engine/render.py`)
- [ ] Shorts 1080×1920, long videos 1920×1080, 24 fps, H.264 CRF 19, AAC 192k.
- [ ] **No subtitles.** Only big comic words (`text=`, `card=`, `bubble=`).
- [ ] Lip-sync from the dialogue stem, 4-frame hold; breathing, bob, sway; blinks where eye positions are known.
- [ ] Hard cuts between shots (NYT-style), punch effects from fx tags only.
- [ ] Outro: orange gradient, trio of characters, "MODE MITTAR" + "LIKE • SUBSCRIBE • SHARE".

## 5. Build + QA (every video)
```
python3 production/engine/build_audio.py <slug>
python3 production/engine/render.py <slug> still 0.5,3,8,15,25 /tmp/check.jpg   # look at it
python3 production/engine/render.py <slug> video
```
- [ ] Look at stills of the first 3 s (is the hook strong?), every scene change, every punch and the outro.
- [ ] Check duration (shorts ≤ 60 s) and loudness; listen if you can, or at least check that no line is clipped or missing.
- [ ] Deliver: send the MP4 to the owner, copy it to `~/Downloads/ModeMittar/` on their PC, and commit everything except big temporary files.
- [ ] Update `production/README.md` (episode list + status) and this checklist if anything changed.

## 6. YouTube metadata (in `production/metadata/<slug>.md`)
- [ ] Title ≤ 60 chars, emoji + hook words; Shorts get `#shorts`.
- [ ] Description: 2 lines of hook, credits ("Mode Mittar, original animated comedy"), 5–8 hashtags.
- [ ] Thumbnail idea for long videos (big face + 3-word Devanagari text).
