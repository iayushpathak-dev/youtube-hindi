"""Chatterbox multilingual (MIT, ResembleAI/chatterbox) Hindi voices with emotion exaggeration.
Character timbre comes from reference clips in voices/ (made from the Piper rohan voice, pitched per character)."""
import json, sys, subprocess, re, numpy as np, soundfile as sf, torch
torch.set_num_threads(2)
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
ep = sys.argv[1]; only = sys.argv[2:]
S = json.load(open(f"{ep}/script.json"))
REF = {"N": "voices/ref_narrator.wav", "K": "voices/ref_kid.wav", "P": "voices/ref_papa.wav"}
EXG = {"normal": 0.65, "beg": 1.05, "shout": 1.25, "whisper": 0.45, "proud": 0.85, "shiver": 0.9}
CFG = {"normal": 0.4, "beg": 0.35, "shout": 0.3, "whisper": 0.45, "proud": 0.3, "shiver": 0.3}
POST = {"whisper": "highpass=f=500,volume=0.55", "shiver": "vibrato=f=9:d=0.3,tremolo=f=11:d=0.3",
        "shout": "acompressor=threshold=0.2:ratio=4,alimiter=limit=0.95"}
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
for ln in S["lines"]:
    if only and ln["id"] not in only: continue
    text = ln.get("say") or " ".join(p[0] for p in ln["parts"]).replace("ऽ", "")
    torch.manual_seed(ln.get("seed", 7))
    w = m.generate(text, language_id='hi', audio_prompt_path=REF[ln["who"]], exaggeration=EXG[ln["fx"]],
                   cfg_weight=CFG[ln["fx"]], temperature=0.8).squeeze().numpy()
    idx = np.where(np.abs(w) > 0.01)[0]; w = w[max(0, idx[0] - 240): idx[-1] + 2400]
    w = w / (np.abs(w).max() + 1e-6) * 0.85
    raw = f"/tmp/{ln['id']}_cb.wav"; sf.write(raw, w, m.sr)
    af = "aresample=48000" + ("," + POST[ln["fx"]] if ln["fx"] in POST else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ac", "1", f"{ep}/audio/{ln['id']}.wav"], check=True)
    print(ln["id"], round(len(w) / m.sr, 2), flush=True)
