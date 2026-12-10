"""Chatterbox multilingual (MIT, ResembleAI/chatterbox) Hindi voices with emotion exaggeration.
Character timbre comes from reference clips in voices/ (made from the Piper rohan voice, pitched per character)."""
import json, sys, subprocess, re, numpy as np, soundfile as sf, torch
torch.set_num_threads(2)
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
ep = sys.argv[1]; only = sys.argv[2:]
S = json.load(open(f"{ep}/script.json"))
REF = {"N": "voices/ref_narrator.wav", "K": "voices/ref_narrator.wav", "P": "voices/ref_narrator.wav"}  # one clean base; toon.py gives each character its cartoon voice
EXG = {"normal": 1.0, "beg": 1.5, "shout": 1.7, "whisper": 0.6, "proud": 1.2, "shiver": 1.3, "epic": 1.3}
CFG = {"normal": 0.3, "beg": 0.25, "shout": 0.25, "whisper": 0.4, "proud": 0.25, "shiver": 0.25, "epic": 0.3}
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
    import os; os.makedirs(f"{ep}/audio_raw", exist_ok=True)
    sf.write(f"{ep}/audio_raw/{ln['id']}.wav", w, m.sr)
    print(ln["id"], round(len(w) / m.sr, 2), flush=True)
