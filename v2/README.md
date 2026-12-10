# Mode Mittar v2 (fresh pipeline, Dec 2026)

Everything in this folder is new and self-made: characters are drawn in code (cairo), all sound effects and
music are synthesized in code, and voices come from the open-source Piper Hindi model **hi_IN-rohan-medium**
(trained on IIT Madras IndicTTS, permissive licence that allows commercial use; file from
github.com/k2-fsa/sherpa-onnx releases, tag tts-models, `vits-piper-hi_IN-rohan-medium.tar.bz2`).
Do NOT use hi_IN-pratham or hi_IN-priyamvada: they are CC BY-NC-SA (non-commercial), which blocks monetization.
Kokoro-82M (Apache-2.0, `tts.py`) is kept as a backup voice engine.
Nothing from the older v1 pipeline (characters, voices, renders) is used.

Format: "Har Indian ___" relatable family comedy, 30-40 s Shorts, narrator + short character punch lines,
flat 2D look, word-by-word Hinglish captions.

## Make an episode
```bash
pip install --break-system-packages kokoro-onnx soundfile cairocffi opencv-python-headless
# model files (not stored in git, ~350 MB) from github.com/thewh1teagle/kokoro-onnx releases, tag model-files-v1.0:
#   kokoro-v1.0.onnx, voices-v1.0.bin  -> put in $KOKORO_DIR (default /home/claude/models)
python3 tts3.py ep01_ac_remote [l01 ..]       # MAIN: Chatterbox multilingual (MIT) Hindi with emotion exaggeration
python3 toon.py ep01_ac_remote                # cartoon voice layer: per-character pitch+formant, pace, pitch bends, fx (audio_raw -> audio)
python3 asr_check.py ep01_ac_remote           # Whisper-small transcribes every line; regenerate any garbled one with a new seed
# needs: pip install chatterbox-tts ; huggingface.co + *.hf.co allowed for model download
python3 ep01_ac_remote/render.py --stills     # check one still per shot first
python3 ep01_ac_remote/audio.py               # sfx + music + voices mix (needs timeline.json from render.py)
python3 ep01_ac_remote/render.py              # full render -> build/video_only.mp4
ffmpeg -i build/video_only.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -shortest EPxx.mp4
```

## Files
- `engine.py` characters (Papa, Kid), expressions, mouth sync from audio, captions, fx, encoder
- `piper.py` + `tts2.py` voices: one base voice (rohan) -> Narrator 1.0, Kid pitched x1.2, Papa pitched x0.8; per-part pitch/pace/gain for comedic delivery, line fx: shout, whisper, shiver (vibrato)
- `tts3.py` main voices: Chatterbox multilingual, timbre from `voices/ref_*.wav` (made from Piper rohan, pitched per character), exaggeration per emotion (shout 1.25, beg 1.05, normal 0.65). Write English words in Devanagari (AC -> एसी) in the `say` field.
- `tts.py` backup Kokoro engine
- `epXX_*/script.json` lines; `render.py` shots; `audio.py` sound; `publish.md` title/description/pinned comment

## Episodes
| # | Topic | File | Status |
|---|-------|------|--------|
| 01 | Har Indian Papa aur AC ka Remote | ep01_ac_remote/EP01_AC_Remote.mp4 (42 s) | v4 cartoon-dub voices + 2 new punches (Hain?!, WiFi password threat), 52.8 s, 10 Dec 2026, not uploaded |

## Learnings
- 10 Dec 2026, creator on EP01 v1: story/context good; animation weak in places; voice should be funnier and more realistic.
  Fixes: Piper real-speaker voice, phrase-level pitch melody, stretched vowels with ऽ (पाऽऽपा), stutter + vibrato for shivering,
  legs/feet (no floating bodies), arms behind body, talk gestures and head bob, mouth width from audio, animated pose changes, camera settle on cuts.
- 10 Dec 2026, creator on EP01 v2: mouth sometimes a round circle, not clean; Piper voice not funny at all.
  Fixes: mouths are now closed curve or flat-top D shape (2 sizes only), screen-constant outlines, mitten hands, short sleeves;
  voices moved to Chatterbox with emotion exaggeration, every line checked with Whisper.
- 10 Dec 2026, creator on EP01 v3: voice still not fun; wants "epic" cartoon voices like Indian TV cartoons (Motu Patlu, Pakdam Pakdai) - learn the style only, no copyright issues.
  Style rules now: exaggerated delivery (Chatterbox exaggeration 1.3-1.7), each character a clearly different cartoon voice (Kid +5.5 semitones fast, Papa -3 semitones heavy, Narrator energetic with slight echo),
  pitch bends on begging/shouting, cartoon SFX on every beat (boing, slide whistle, dun-dun-DUN sting), double-take reaction shots, a silly escalating final threat.
  Never copy any show's voices, catchphrases, music or characters.
