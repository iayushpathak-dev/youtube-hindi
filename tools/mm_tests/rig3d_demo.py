"""8-second test: our 3D art with cut-out movement (Bablu + Guddu, ep014 lines 1-3). Not for upload.
Usage: python tools/mm_tests/rig3d_demo.py <out.mp4>"""
import math, random, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mm import art
from mm.rig3d import figure, RigPose

ROOT = Path(__file__).resolve().parents[2]
TK = ROOT / "voice/takes/ep014_bhootu_report_card"
FPS, W, H = 30, 1080, 1920
lines = [("bablu", "01_bablu"), ("guddu", "02_guddu"), ("bablu", "03_bablu")]

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

t0, sched = 0.9, []
for who, f in lines:
    a = load(TK / f"{f}.mp3"); sched.append((who, t0, t0 + len(a) / 16000, a)); t0 += len(a) / 16000 + 0.15
dur = t0 + 0.5
mix = np.zeros(int(dur * 16000) + 16000, np.float32)
for who, s, e, a in sched:
    i = int(s * 16000); mix[i:i + len(a)] += a

def level(t):
    i = int(t * 16000); w = mix[max(0, i - 400): i + 400]
    return float(np.sqrt((w ** 2).mean())) if len(w) else 0.0

def viseme(t):
    L = level(t)
    if L < 0.02: return 0
    rnd = random.Random(int(t * 14))
    return rnd.choice([2, 3, 2, 4, 1]) if L > 0.06 else rnd.choice([1, 2])

bg = art.background("room").convert("RGBA")
random.seed(5)
blinks = {n: sorted(random.uniform(0, dur) for _ in range(int(dur / 2.0))) for n in ("bablu", "guddu")}

def pose_for(name, t):
    p = RigPose(blink=any(0 <= t - b < 0.12 for b in blinks[name]))
    sp = next(((s, e) for who, s, e, _ in sched if who == name and s <= t < e), None)
    if sp:
        s, e = sp
        p.viseme = viseme(t)
        p.head_tilt = 5 * math.sin((t - s) * 6.5)
        p.head_dy = -7 * abs(math.sin((t - s) * 9))
        p.arm = (22 if name == "bablu" else 14) * math.sin((t - s) * 4.2) - 4
        if name == "bablu" and s < 1.5 and t - s < 0.25:  # shock pop on the first line
            p.squash = -1 + (t - s) * 4
    else:
        p.head_tilt = 2 * math.sin(t * 1.7 + (1.3 if name == "guddu" else 0))
        p.arm = 4 * math.sin(t * 1.3)
        if any(who != name and s <= t < e for who, s, e, _ in sched):
            p.head_tilt += -4 if name == "bablu" else 4  # lean head towards the speaker
    return p

def put(im, name, p, cx, foot, height):
    fig = figure(name, p)
    bb = fig.getchannel("A").getbbox()
    fig = fig.crop((0, 0, fig.width, bb[3]))
    w = round(fig.width * height / fig.height)
    fig = fig.resize((w, height), Image.LANCZOS)
    im.alpha_composite(fig, (int(cx - w / 2), int(foot - height)))

def frame(t):
    im = bg.copy()
    seg = next((i for i, (_, s, e, _) in enumerate(sched) if s <= t < e), -1)
    if seg >= 0 and (t - sched[seg][1]) < (sched[seg][2] - sched[seg][1]) * 0.65 and seg != 1:
        who = sched[seg][0]
        put(im, who, pose_for(who, t), 540, 3250, 3000)  # close-up: waist up
    elif seg == 1 and t - sched[1][1] < 1.2:
        put(im, "guddu", pose_for("guddu", t), 560, 3000, 2750)
    else:
        gx = 770
        pg = pose_for("guddu", t)
        if t < 0.9:  # Guddu walks in: slide + bob + sway (legs are part of the art)
            u = t / 0.9
            gx = int(1350 - 580 * u)
            pg.sway = 4 * math.sin(t * 16); pg.head_dy = -10 * abs(math.sin(t * 16))
        put(im, "bablu", pose_for("bablu", t), 330, 1880, 1250)
        put(im, "guddu", pg, gx, 1880 - (12 * abs(math.sin(t * 16)) if t < 0.9 else 0), 1290)
    return im.convert("RGB")

out = sys.argv[1]
wav = Path(out).with_suffix(".wav")
with wave.open(str(wav), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes((np.clip(mix[:int(dur * 16000)], -1, 1) * 32767).astype(np.int16).tobytes())
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for i in range(int(dur * FPS)):
    ff.stdin.write(frame(i / FPS).tobytes())
ff.stdin.close(); ff.wait(); print("ok", round(dur, 2))
