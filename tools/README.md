# Production tools

Everything needed to go from a written episode to an upload-ready Short. No AI video: every frame is composited from our own still artwork, procedural sets/props and manual animation rules.

```
content/episodes/<id>/episode.json   ← the episode (script + staging + sound), written by Claude
        │
        ├─ python tools/mm.py voice <id>    → voice/batches/<id>.json  (run on the GPU laptop → voice/takes/<id>/*.mp3)
        ├─ python tools/mm.py render <id>   → content/episodes/<id>/out/<id>.mp4
        │                                     content/episodes/<id>/publish/{cover.jpg, subtitles.srt, upload.md}
        └─ python tools/mm.py script <id>   → scripts/<id>.md (human-readable script table)
```

## Daily routine (≈45 minutes of creator time)

1. `git pull` in `D:\practise\youtube-hindi`.
2. Make the voice lines (PowerShell, from the repo folder):
   ```powershell
   $env:HF_HOME="D:\practise\my-youtube\.venv\hf_cache"
   & "D:\practise\my-youtube\.venv\Scripts\python.exe" voice\generate_character_voiceovers.py --batch-json voice\batches\<id>.json --device cuda
   ```
3. Listen to `voice\takes\<id>\`. If a line sounds flat or wrong, regenerate just that line (edit a copy of the batch file) **or record it yourself** with the same file name (`03_guddu.mp3`). A real performance always beats a flat render.
4. Render: `python tools\mm.py render <id>` (uses the same `.venv` Python; needs `numpy`, `Pillow`, ffmpeg).
5. Watch `content\episodes\<id>\out\<id>.mp4` on the phone. Upload with `publish\upload.md`, `publish\cover.jpg`, `publish\subtitles.srt`.

`python tools/mm.py render <id> --draft` makes a fast 540×960 preview. Without voice takes it times lines from the text, so you can check staging before recording.

## What the renderer does

- **Lip-sync from the audio:** each frame's loudness picks mouth closed / half / open; each shape holds ≥100 ms. Silence at the start/end of a take is trimmed, so the mouth and the caption stop exactly when the voice stops.
- **Acting:** idle breathing, talk bounce, emotion moves (`shock` jump, `angry` shake, `sad` droop, `happy` bounce, `smug` tilt, `confused` wobble, `eat` chew, `cold` shiver). If `characters/poses/<name>_<pose>.png` exists it is swapped in automatically.
- **Emotes:** sweat, anger, sparkle, shock lines, question, exclaim, tears, heart, zzz, idea bulb, money, cold.
- **Camera:** speaker close-up with the others reacting, wide shots, `zoom` punch, `slowzoom`, `shake`, `flash`, `whip`.
- **Sets:** `room, cafe, street, classroom, haunted, kitchen, wedding, gym, park, studio` + an optional foreground table (`"table": "wood" | "steel" | "dhaba"`). Drop a 1080×1920 PNG at `backgrounds/<set>.png` to replace a drawn set.
- **Props:** `samosa, wifi, phone, chai, chappal, rupee, cake, gift, plate, bucket, letter_b, router, camera, dumbbell, shake, popcorn`, the animated **bill** (counts up to each new total) and the **bhoot** (a procedural ghost with its own lip-sync). Drop `props/<name>.png` to override.
- **Text:** hook text + series pill for the first 2.4 s, impact text per beat, full-screen time cards, Devanagari captions with word-by-word highlight and a coloured speaker pill.
- **Sound:** voice lines, SFX cues at offsets, a music bed per scene that ducks under dialogue and cuts on `music_cut` beats; loudness normalised to −14 LUFS.

## episode.json reference

```jsonc
{
 "id": "ep001_free_wifi_bill", "day": 1, "series": "बिल फाड़",
 "title": "...", "hook_text": "फ्री वाई-फाई = ₹1,880 ??", "description": "...", "pinned_comment": "...",
 "cast": ["bablu", "guddu", "bholu"],        // default cast for scenes
 "music": "chill_bounce", "music_volume": 0.22,
 "scenes": [{
   "set": "cafe", "table": "wood", "cast": [...], "music": "...",
   "beats": [
     // a dialogue line: voice file = voice/takes/<id>/<NN>_<who>.mp3 (NN counts lines from 01)
     {"who": "bablu", "say": "भाई! यहाँ फ्री वाई-फाई है!", "emo": "happy", "emote": "sparkle",
      "fx": ["zoom"], "sfx": [["bablu_sting", 0.0, 0.45]], "pause": 0.18,
      "react": {"guddu": "shock"}, "shot": "auto | wide | close:<who> | solo:<who> | two:<a>,<b>",
      "props": [{"name": "wifi", "slot": "center"}], "text": "₹1,840", "music_cut": true},
     // a silent action beat
     {"act": 1.0, "react_all": "shock", "fx": ["shake"], "sfx": ["record_scratch"]},
     // a time card
     {"card": "2 घंटे बाद...", "act": 0.9}
   ]}]
}
```

Speakers: `bablu, guddu, bholu, bhoot` (on screen) and `mummy, papa, aunty, bhaiya` (off-screen, shown with a label). Voice references for each are set in `tools/mm/episode.py` (`VOICES`).

## Voice acting (tones, takes, interruptions)

- **Tone per line:** add `"tone"` to a dialogue beat: `neutral, happy, excited, angry, shout, shock, scared, sad, whisper, smug, sarcastic, confused, tired`. Without it the visual `emo` is used. Each tone sets Chatterbox `exaggeration / cfg_weight / temperature / speed` (`TONES` in `tools/mm/episode.py`); the character keeps its own offset. `"voice": {...}` on a beat still overrides everything.
- **Takes:** `mm.py voice` writes 3 takes per line (`NN_who_t1.mp3` … `_t3`; set `"takes"` on the episode or a beat to change). The renderer keeps the most expressive take (loudness movement) and drops clipped or rambling ones. A file named `NN_who.mp3` (no `_tN`) always wins.
- **Interruptions:** a negative `"pause"` on a line makes the next line start before it ends (e.g. `-0.35`). Both voices play; both mouths move.
- **Write for speaking:** short lines, `!!`, `?!`, `...`, and one-word reactions (`अबे!`, `मम्मी!!`, `हैं?!`) as their own beats.

## Clean style (rigged movement)

Set `"style": "clean"` on an episode (first used on ep004, 10 Dec):
- Bablu, Guddu and Bholu are drawn through `tools/mm/rig3d.py`: head tilt and bob while talking, 5 mouth shapes from the voice, blinks, a small arm gesture, a head turn towards whoever is talking, and squash on shock. Rig points: `characters/rig/rig_points.md`; per-character motion amounts: `RIG_MOTION` in `render.py` (Bholu's thumbs-up arm and Guddu's backward swing stay still, because the art has nothing behind them).
- No red/blue colour flashes, softer shakes, no auto emoji stickers (an explicit `"emote"` still shows), no "(ऑफ़-स्क्रीन)" label, no bottom end sticker.
- Shots glide (0.32 s) instead of hard cuts, slow push-in on every line, no whip blur.
- `"voice_soft": true` takes the edge off loud takes (high-shelf cut, gentle compression).

## Sound kit

`python tools/mm.py sfx --list` lists every cue. All of them are synthesized by `tools/mm/sfx.py` (no samples, no licence needed). Listen to the whole kit in `audio/sfx_kit/_preview_all.mp3` (index: `_preview_index.txt`). To use a better recorded sound, put it in `audio/library/<cue>.wav|mp3` (it overrides the synthesized one) and log its source and licence in `content/assets/credits.md`.

## Files

| File | What it is |
|---|---|
| `tools/mm.py` | CLI |
| `tools/mm/episode.py` | episode loading, timeline, lip envelope, voice batch, SRT, upload copy |
| `tools/mm/render.py` | frame compositor, camera, captions, audio mix, encoder |
| `tools/mm/art.py` | procedural sets, props, table, emotes, bhoot |
| `tools/mm/sfx.py` | original SFX + music beds |
| `tools/write_first_ten.py` | one-off generator used for Days 1–10 (edit the JSON files directly now) |
