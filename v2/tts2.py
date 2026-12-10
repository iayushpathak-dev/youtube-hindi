"""Expressive voices with Piper Hindi models. Each line is split in parts: [text, pitch, length, gain, pause_after].
Pitch per part gives a natural up/down melody (questions up, punchlines louder); line fx adds shout/whisper/shiver."""
import json, sys, subprocess, os, numpy as np, soundfile as sf
import piper
ep = sys.argv[1]; S = json.load(open(f"{ep}/script.json")); SR = 48000
FX = {"normal": "", "beg": "", "proud": "", "shout": ",acompressor=threshold=0.15:ratio=5:attack=5,alimiter=limit=0.95",
      "whisper": ",highpass=f=600,volume=0.5", "shiver": ",vibrato=f=9:d=0.35,tremolo=f=11:d=0.35"}
def ff(x, sr, af):
    open('/tmp/_i.raw', 'wb').write(x.astype(np.float32).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '/tmp/_i.raw', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '/tmp/_o.raw'], check=True)
    return np.frombuffer(open('/tmp/_o.raw', 'rb').read(), dtype=np.float32)
def trim(x, th=0.01):
    idx = np.where(np.abs(x) > th)[0]
    return x[max(0, idx[0] - 200):idx[-1] + 400] if len(idx) else x
for ln in S["lines"]:
    vname, vp = S["voices"][ln["who"]]; out = []
    for text, p, L, g, gap in ln["parts"]:
        pf = vp * p
        a, sr = piper.say(vname, text, length=L * pf, noise=0.75, noise_w=0.95)
        y = trim(ff(a, sr, f"asetrate={int(sr * pf)},aresample={SR}")) * g
        out += [y, np.zeros(int(gap * SR), np.float32)]
    y = np.concatenate(out); y = y / (np.abs(y).max() + 1e-6) * 0.9 * max(p[3] for p in ln["parts"]) / 1.6 if ln["fx"] == "shout" else y / (np.abs(y).max() + 1e-6) * 0.8
    if FX[ln["fx"]]: y = ff(y, SR, "anull" + FX[ln["fx"]])
    sf.write(f"{ep}/audio/{ln['id']}.wav", y, SR); print(ln["id"], round(len(y) / SR, 2))
