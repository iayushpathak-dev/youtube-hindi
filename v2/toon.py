"""Cartoon voice layer (Indian TV-cartoon dubbing feel, own voices): each character gets a pitch + formant shift
and pace, lines get pitch bends on key words, and emotion fx. Input audio_raw/*.wav (Chatterbox) -> audio/*.wav."""
import json, sys, subprocess, numpy as np, soundfile as sf, librosa

ep = sys.argv[1]; only = sys.argv[2:]
S = json.load(open(f"{ep}/script.json")); SR = 48000
# who: (asetrate factor = pitch+formant, atempo after, extra eq)
CHAR = {"N": (1.05, 1.04, "equalizer=f=3000:t=q:w=1:g=3"),
        "K": (1.38, 0.88, "equalizer=f=2500:t=q:w=1:g=2"),
        "P": (0.84, 1.12, "bass=g=4,equalizer=f=1200:t=q:w=1.5:g=4")}
FX = {"whisper": "highpass=f=600,volume=0.6", "shiver": "vibrato=f=9:d=0.35,tremolo=f=11:d=0.3",
      "shout": "acompressor=threshold=0.15:ratio=5:attack=3,alimiter=limit=0.95",
      "epic": "aecho=0.8:0.6:45:0.12", "beg": "", "normal": "", "proud": ""}
# pitch bends per line: list of (start_frac, end_frac, semitones_from, semitones_to)
BEND = {"beg": [(0.55, 1.0, 0, 3.5)], "shout": [(0.0, 0.25, 2, 0)], "proud": [(0.0, 0.2, -2, 0)]}


def ffx(y, sr, af, out_sr=SR):
    open('/tmp/_t.raw', 'wb').write(y.astype(np.float32).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '/tmp/_t.raw', '-af', af,
                    '-f', 'f32le', '-ar', str(out_sr), '-ac', '1', '/tmp/_t.out'], check=True)
    return np.frombuffer(open('/tmp/_t.out', 'rb').read(), dtype=np.float32).copy()


def bend(y, sr, a, b, s0, s1, hop=0.08):
    """Smooth pitch glide between fractions a..b of the clip (overlap-add of shifted chunks)."""
    n = len(y); i0, i1 = int(a * n), int(b * n)
    if i1 - i0 < sr * 0.1: return y
    out = y.copy(); seg = y[i0:i1]; h = int(hop * sr); win = h * 2
    acc = np.zeros(len(seg) + win); wsum = np.zeros(len(seg) + win); wnd = np.hanning(win)
    for st in range(0, len(seg), h):
        ch = seg[st:st + win]
        if len(ch) < 64: break
        f = st / max(1, len(seg) - 1); semis = s0 + (s1 - s0) * f
        sh = librosa.effects.pitch_shift(np.pad(ch, (0, win - len(ch))), sr=sr, n_steps=semis)
        acc[st:st + win] += sh * wnd; wsum[st:st + win] += wnd
    res = acc[:len(seg)] / np.maximum(wsum[:len(seg)], 1e-3)
    fade = min(int(0.03 * sr), len(res) // 4)
    res[:fade] = res[:fade] * np.linspace(0, 1, fade) + seg[:fade] * np.linspace(1, 0, fade)
    out[i0:i1] = res
    return out


for ln in S["lines"]:
    if only and ln["id"] not in only: continue
    y, sr = sf.read(f"{ep}/audio_raw/{ln['id']}.wav")
    for b in BEND.get(ln["fx"], []) + [tuple(x) for x in ln.get("bend", [])]:
        y = bend(y.astype(np.float32), sr, *b)
    rate, tempo, eq = CHAR[ln["who"]]
    af = f"silenceremove=stop_periods=-1:stop_duration=0.4:stop_threshold=-40dB,asetrate={int(sr * rate)},aresample={SR},atempo={tempo},{eq}"
    if FX.get(ln["fx"]): af += "," + FX[ln["fx"]]
    z = ffx(y, sr, af)
    z = z / (np.abs(z).max() + 1e-6) * (0.95 if ln["fx"] == "shout" else 0.55 if ln["fx"] == "whisper" else 0.85)
    sf.write(f"{ep}/audio/{ln['id']}.wav", z, SR); print(ln["id"], ln["who"], round(len(z) / SR, 2))
