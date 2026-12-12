# Animation v3: Gemini character art + Claude's animation (13 Dec 2026)

The pipeline the owner asked for after rejecting the code-drawn looks: "sab tuje he karna hai".

1. **Art (stills only, original designs):** Claude writes prompts and runs them in the owner's Gemini (Nano Banana 3) through the built-in browser. Assets: `characters_v3/lineup_01.png` (Mittar, Bablu, Mummy), `lineup_02.png` (Papa, Dadi, Sharma Aunty), `bholu_01.png`, pose sheets in `characters_v3/sheets/`, background `backgrounds_v3/bedroom.png`. Repo rule kept: static art only, no AI video.
2. **Cut-outs:** `cutout.py` removes the white background (border flood fill) and splits each sheet into poses → `characters_v3/cutouts/*.png` (14 poses).
3. **Animation:** `anim3.py`. Per pose it stores the mouth centre, mouth width and eye positions. Lip-sync either paints an open mouth over closed-mouth poses or stretches the mouth on open-mouth poses; it also adds blinks, breathing, head bob, sway, squash/stretch, overshoot pops, camera moves and shake, a depth-blurred background on close-ups, speed lines, impact burst, stars, a freeze-frame with the narrator walking in, a spinning chappal, word-by-word Devanagari captions and the outro. 1080x1920, 24 fps.
4. **Audio:** `mix_v3.py` → `trial02_mix_v3.mp3` (ElevenLabs voices + 33 ElevenLabs SFX + 3 music cues).

Output: `Mode Mittar v3 Bas paanch minute.mp4` (47.6 s). Owner verdict: pending.

To add a pose: generate it in Gemini in the same chat ("same exact character/style"), cut it out with `cutout.py`, then add its mouth/eye coordinates to `POSE` in `anim3.py` (read them off a gridded crop).

## v4 (13 Dec 2026): owner feedback "gol muh hatao, subtitles hatao"
- Subtitles off (`SUBTITLES = False` in `anim3.py`). The big comic texts (दिखा!!, ठप्प!!, चप्पल!!) stay.
- The painted oval mouth is gone. For every closed-mouth pose, Gemini edited the same sheet so only the mouth is open (`characters_v3/sheets_mouth_open/`). `mouthswap.py` cuts that figure, aligns it to the original (SIFT + RANSAC), and pastes in only a feathered mouth patch (eyes protected) → `cutouts/<pose>_open.png`. Lip-sync now swaps between real drawn closed and open mouths, plus a slight squash/stretch for syllable size.
- Output: `Mode Mittar v4 Bas paanch minute.mp4`.
