# Mode Mittar v2 (fresh pipeline, Dec 2026)

Everything in this folder is new and self-made: characters are drawn in code (cairo), all sound effects and
music are synthesized in code, and voices come from the open-source Kokoro-82M model (Apache-2.0).
Nothing from the older v1 pipeline (characters, voices, renders) is used.

Format: "Har Indian ___" relatable family comedy, 30-40 s Shorts, narrator + short character punch lines,
flat 2D look, word-by-word Hinglish captions.

## Make an episode
```bash
pip install --break-system-packages kokoro-onnx soundfile cairocffi opencv-python-headless
# model files (not stored in git, ~350 MB) from github.com/thewh1teagle/kokoro-onnx releases, tag model-files-v1.0:
#   kokoro-v1.0.onnx, voices-v1.0.bin  -> put in $KOKORO_DIR (default /home/claude/models)
python3 tts.py ep01_ac_remote                 # voice lines from script.json (Devanagari text)
python3 ep01_ac_remote/render.py --stills     # check one still per shot first
python3 ep01_ac_remote/audio.py               # sfx + music + voices mix (needs timeline.json from render.py)
python3 ep01_ac_remote/render.py              # full render -> build/video_only.mp4
ffmpeg -i build/video_only.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -shortest EPxx.mp4
```

## Files
- `engine.py` characters (Papa, Kid), expressions, mouth sync from audio, captions, fx, encoder
- `tts.py` voices: N = narrator (hm_omega), K = kid (hm_omega pitched up), P = Papa (hm_psi pitched down); emotion via fx per line
- `epXX_*/script.json` lines; `render.py` shots; `audio.py` sound; `publish.md` title/description/pinned comment

## Episodes
| # | Topic | File | Status |
|---|-------|------|--------|
| 01 | Har Indian Papa aur AC ka Remote | ep01_ac_remote/EP01_AC_Remote.mp4 (38.8 s) | made 10 Dec 2026, not uploaded |
