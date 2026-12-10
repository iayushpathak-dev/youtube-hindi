"""10-second flat-2D puppet test (Bablu + Guddu, ep014 lines 1-3). Not for upload.
Usage: python tools/mm_tests/puppet_demo.py <out.mp4>"""
import math, random, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mm import art
from mm.puppet import draw_puppet, Pose

ROOT = Path(__file__).resolve().parents[2]
TK = ROOT / "voice/takes/ep014_bhootu_report_card"
FPS, W, H = 30, 1080, 1920
lines = [("bablu", "01_bablu"), ("guddu", "02_guddu"), ("bablu", "03_bablu")]

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

clips, t0, sched = [], 0.25, []
for who, f in lines:
    a = load(TK / f"{f}.mp3"); sched.append((who, t0, t0 + len(a) / 16000, a)); t0 += len(a) / 16000 + 0.15
dur = t0 + 0.6
mix = np.zeros(int(dur * 16000) + 16000, np.float32)
for who, s, e, a in sched:
    i = int(s * 16000); mix[i:i + len(a)] += a

def level(t):
    i = int(t * 16000); w = mix[max(0, i - 400): i + 400]
    return float(np.sqrt((w ** 2).mean())) if len(w) else 0.0

def viseme(t):
    L = level(t)
    if L < 0.02: return 0
    rnd = random.Random(int(t * 15))  # change shape ~every 2 frames
    return rnd.choice([1, 2, 3, 2, 4]) if L > 0.06 else rnd.choice([1, 2])

bg = art.background("room").convert("RGBA")
random.seed(3)
blinks = {n: sorted(random.uniform(0, dur) for _ in range(int(dur / 2.2))) for n in ("bablu", "guddu")}
GEST = {"bablu": [(120, 30), (60, 70), (150, -10)], "guddu": [(40, 90), (100, 40)]}

def pose_for(name, t):
    speaking = next(((s, e) for who, s, e, _ in sched if who == name and s <= t < e), None)
    blink = any(0 <= t - b < 0.12 for b in blinks[name])
    p = Pose(blink=1.0 if blink else 0.0)
    other = "guddu" if name == "bablu" else "bablu"
    p.gaze = (0.8 if name == "bablu" else -0.8, 0)
    if speaking:
        s, e = speaking; k = int((t - s) / 0.7)
        p.viseme = viseme(t)
        p.head_tilt = 6 * math.sin(t * 7) ; p.head_dy = -10 * abs(math.sin(t * 9))
        g = GEST[name][k % len(GEST[name])]
        if name == "bablu": p.arm_l = g
        else: p.arm_r = (-g[0], -g[1])
        p.brow = "up" if k % 2 else ("sad" if name == "bablu" else "neutral")
        p.eyes = "wide" if name == "bablu" and s < 1 else "normal"
    else:
        p.head_tilt = 3 * math.sin(t * 2 + (1 if name == "guddu" else 0))
        if any(who != name and s <= t < e for who, s, e, _ in sched):
            p.eyes = "normal"; p.brow = "up" if int(t) % 3 == 0 else "neutral"
    # walk-in for guddu at the start
    return p

def frame(t):
    im = bg.copy()
    spk = next((who for who, s, e, _ in sched if s <= t < e), None)
    seg = next((i for i, (_, s, e, _) in enumerate(sched) if s <= t < e), -1)
    close = spk is not None and seg % 2 == 0 and (t - sched[seg][1]) < (sched[seg][2] - sched[seg][1]) * 0.6
    if close:
        p = pose_for(spk, t); fig, (fx, fy) = draw_puppet(spk, p, 2300)
        im.alpha_composite(fig, (W // 2 - fx, H + 700 - fy))
    else:
        gx = 760
        if t < 1.0:  # guddu walks in from the right
            gx = int(760 + (1 - t) * 500); pg = pose_for("guddu", t); pg.walk = t * 14
        else:
            pg = pose_for("guddu", t)
        for name, x, p in (("bablu", 330, pose_for("bablu", t)), ("guddu", gx, pg)):
            fig, (fx, fy) = draw_puppet(name, p, 1150)
            im.alpha_composite(fig, (x - fx, 1640 - fy))
    return im.convert("RGB")

out = sys.argv[1]
mix_path = Path(out).with_suffix(".wav")
import wave
with wave.open(str(mix_path), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((np.clip(mix[:int(dur*16000)], -1, 1) * 32767).astype(np.int16).tobytes())
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", str(mix_path), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for i in range(int(dur * FPS)):
    ff.stdin.write(frame(i / FPS).tobytes())
ff.stdin.close(); ff.wait(); print("ok", dur)
