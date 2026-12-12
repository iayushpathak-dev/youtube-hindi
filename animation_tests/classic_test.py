"""8-second smooth-motion test of the classic look (trial 02 audio 17.0-25.0 s):
Mummy storms in (walk cycle), wags her finger with bangles, Bablu flinches (anticipation, squash & stretch),
nervous laugh with sweat, hides the watch hand behind his back, Mummy turns sly. Poses are keyframed and
eased (with overshoot) so the motion is smooth, not puppet-snappy."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import classic as C
import toon as T

W, H, FPS = 720, 1280, 24
T0, T1 = 17.0, 25.3

def ease_io(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def back(x, s=1.4): x = max(0, min(1, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1

def interp(keys, t, fn=ease_io):
    """keys: [(time, value or tuple)] -> eased interpolation."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= t <= b:
            k = fn((t - a) / (b - a))
            if isinstance(va, tuple): return tuple(x + (y - x) * k for x, y in zip(va, vb))
            return va + (vb - va) * k
    return keys[-1][1]

BG = C.bedroom_bg()

def mummy_pose(t):
    walking = t < 17.9
    ph = (t - 17.0) * 2 * math.pi * 2.2
    x = interp([(17.0, 650.0), (17.9, 530.0)], t)
    bob = -abs(math.sin(ph)) * 16 if walking else 0
    if walking:
        la = (-60 + 25 * math.sin(ph), 110); ra = (60 - 25 * math.sin(ph), 110)
    elif t < 20.15:
        wag = math.sin((t - 17.9) * 2 * math.pi * 3.0)
        la = (-120 + 14 * wag, -60 - 18 * abs(wag)); ra = interp([(17.9, (60.0, 110.0)), (18.2, (80.0, 30.0))], t, back)
    elif t < 24.85:
        la = interp([(20.15, (-120.0, -60.0)), (20.5, (-55.0, 60.0))], t); ra = interp([(20.15, (80.0, 30.0)), (20.5, (55.0, 60.0))], t)  # hands on hips
    else:
        la = interp([(24.85, (-55.0, 60.0)), (25.15, (-115.0, -10.0))], t, back); ra = (55.0, 60.0)                                      # palm out: "dikha"
    tilt = 6 * math.sin(t * 2.0) + (8 if t > 24.85 else 0)
    sq = 1.0 + (0.03 * math.sin(ph * 2) if walking else 0)
    expr = "sly" if t > 24.85 else "angry"
    return x, dict(la=la, ra=ra, lab=-25, rab=20, tilt=tilt, sq=sq, bob=bob), expr

def bablu_pose(t):
    # flinch at 17.9: anticipation down, then jump/stretch, settle with overshoot
    jump = 0.0; sq = 1.0
    if 17.82 < t < 18.5:
        u = (t - 17.82) / 0.68
        if u < 0.15: sq = 1 - 0.12 * (u / 0.15)                        # anticipation squash
        elif u < 0.55: sq = 1.12; jump = math.sin((u - 0.15) / 0.4 * math.pi) * 70   # stretch + jump
        else: sq = 1 - 0.08 * math.sin((u - 0.55) / 0.45 * math.pi)    # landing squash
    if t < 17.9:
        ra = (30.0, -70.0); la = (-60.0, 110.0); prop = "phone"; expr = "lazy"
    elif t < 20.1:
        ra = interp([(17.9, (30.0, -70.0)), (18.1, (80.0, -110.0))], t, back); la = interp([(17.9, (-60.0, 110.0)), (18.1, (-85.0, -100.0))], t, back); prop = "phone"; expr = "shock"
    else:
        ra = interp([(20.1, (80.0, -110.0)), (20.5, (-30.0, 95.0))], t)     # watch hand goes behind
        la = interp([(20.1, (-85.0, -100.0)), (20.45, (-40.0, 30.0))], t, back)
        la = (la[0] + 6 * math.sin(t * 9), la[1])                            # nervous fidget
        prop = None; expr = "scared"
    tilt = -6 * math.sin(t * 3) if t > 20.1 else -4
    return 190, dict(la=la, ra=ra, lab=15, rab=-15, tilt=tilt, sq=sq, bob=-jump, rprop=prop), expr

def frame(t):
    fi = int(round(t * FPS))
    f = BG.copy()
    bx, bp, be = bablu_pose(t); mx, mp, me = mummy_pose(t)
    bm = T.mouth_at(fi, "bablu", t); mm = T.mouth_at(fi, "mummy", t)
    blink_b = (t % 3.3) < 0.1 and be in ("lazy", "scared"); blink_m = ((t + 1.1) % 3.9) < 0.1
    b = C.draw_character("bablu", bp, be, min(4, bm + (1 if bm >= 2 else 0)), s=2, blink=blink_b)
    m = C.draw_character("mummy", mp, me, min(4, mm + (1 if mm >= 2 else 0)), s=2, blink=blink_m)
    def put(im, x, y, sc):
        im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
        T.pil_over(f, im, x - im.width / 2, y - im.height)
    walking_behind = t < 17.6
    if walking_behind: put(m, mx, 1180, 1.05); put(b, bx, 1235, 1.15)
    else: put(b, bx, 1235, 1.15); put(m, mx, 1285, 1.2)
    if 17.9 < t < 20.15: T.anger_marks(f, mx + 120, 520, t)
    if t > 20.3:   # sweat drops, more and more
        n = 1 + int((t - 20.3) * 1.3)
        for k in range(n):
            yy = (t * 140 + k * 53) % 160
            im = Image.new("RGBA", (34, 48), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((4, 10, 30, 44), fill=(120, 200, 255), outline=(34, 26, 30), width=4)
            T.pil_over(f, im, bx + 70 + (k % 3) * 16, 560 + yy)
    # camera: slow push + focus on the speaker
    z = interp([(17.0, 1.0), (17.9, 1.06), (20.1, 1.1), (20.3, 1.18), (24.8, 1.24), (25.0, 1.14)], t)
    fx = interp([(17.0, 430.0), (17.9, 390.0), (20.1, 400.0), (20.35, 250.0), (24.8, 260.0), (25.05, 470.0)], t)
    fy = 760.0
    sh = 9 * max(0, 1 - (t - 17.85) / 0.5) if t > 17.85 else 0
    M = np.float32([[z, 0, W / 2 - z * fx + sh * math.sin(t * 90)], [0, z, H / 2 - z * fy + sh * math.cos(t * 70)]])
    import cv2
    f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    T.draw_caption(f, t, 1020)
    return f

if __name__ == "__main__":
    if sys.argv[1] == "still":
        ts = [float(x) for x in sys.argv[2].split(",")]
        tiles = [Image.fromarray(np.clip(frame(t), 0, 255).astype("uint8")).resize((240, 427)) for t in ts]
        c = Image.new("RGB", (240 * len(ts), 427)); [c.paste(im, (i * 240, 0)) for i, im in enumerate(tiles)]; c.save("classic_test_sheet.jpg")
    else:
        out = sys.argv[2]; n = int((T1 - T0) * FPS)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-ss", str(T0), "-t", str(T1 - T0), "-i", "/home/claude/work/trial/Mode Mittar trial 02 real SFX and music.mp3",
                              "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(np.clip(frame(T0 + i / FPS), 0, 255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
