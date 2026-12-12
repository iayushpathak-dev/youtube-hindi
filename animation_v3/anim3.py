"""Mode Mittar v3 renderer: Gemini-made character art (static poses) animated in code.
Limited-animation craft like big YouTube cartoon channels: pose swaps on story beats, lip-sync (drawn mouths or
stretched open mouths), blinks, breathing, head bob, squash/stretch, overshoot pops, camera moves, depth blur,
speed lines, impact bursts, word-by-word captions.  Audio: trial 02 v3 mix (ElevenLabs voices + SFX + music)."""
import math, json, sys, os, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/work/anim")
import toon as T

W, H, FPS = 1080, 1920, 24
DUR = 47.64
CUT = "/home/claude/work/v3/cut"
AUDIO = "/home/claude/work/trial/mix3.mp3"

# pose metadata: mouth centre (x,y), mouth width, open-mouth flag (talk by stretching), eyes [(x,y)], eye radius
POSE = {
 "mittar_neutral": dict(m=(252, 270), mw=70, open=False, eyes=[(222, 195), (302, 195)], er=17),
 "mittar_talk":    dict(m=(264, 272), mw=70, open=False, eyes=[(222, 195), (302, 195)], er=17),
 "mittar_point":   dict(m=(285, 278), mw=66, open=False, eyes=[(254, 198), (344, 198)], er=17),
 "mittar_laugh":   dict(m=(206, 272), mw=110, mh=50, open=True, eyes=[], er=0),
 "bablu_lazy":     dict(m=(311, 299), mw=46, open=False, eyes=[(276, 232), (369, 230)], er=20),
 "bablu_shock":    dict(m=(408, 354), mw=95, mh=80, open=True, eyes=[(356, 220), (448, 218)], er=24),
 "bablu_nervous":  dict(m=(346, 313), mw=120, open=False, eyes=[(300, 227), (389, 223)], er=20),
 "bablu_whisper":  dict(m=(311, 307), mw=55, open=False, eyes=[(294, 220), (386, 215)], er=21),
 "bablu_cry":      dict(m=(267, 307), mw=110, mh=105, open=True, eyes=[], er=0),
 "mummy_hips":     dict(m=(264, 236), mw=52, open=False, eyes=[(227, 161), (316, 161)], er=19),
 "mummy_shout":    dict(m=(305, 242), mw=78, mh=70, open=True, eyes=[(255, 159), (334, 159)], er=19),
 "mummy_sly":      dict(m=(358, 221), mw=62, open=False, eyes=[(315, 143), (414, 146)], er=18),
 "mummy_chappal":  dict(m=(253, 337), mw=56, open=False, eyes=[(222, 275), (303, 275)], er=18),
 "mummy_smug":     dict(m=(213, 211), mw=60, open=False, eyes=[], er=0),
}

@functools.lru_cache(maxsize=None)
def sprite(name):
    return np.array(Image.open(f"{CUT}/{name}.png").convert("RGBA"))

def draw_mouth(arr, p, level):
    """Closed-mouth pose: paint an open mouth (levels 1-3) over the drawn mouth."""
    if level <= 0: return arr
    a = arr.copy(); mx, my = p["m"]; mw = p["mw"]
    w = int(mw * (0.42 + 0.12 * level)); h = int(mw * (0.16 + 0.17 * level))
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    box = (mx - w // 2, my - h // 3, mx + w // 2, my + h * 2 // 3)
    d.ellipse(box, fill=(95, 28, 38, 255), outline=(60, 28, 24, 255), width=max(3, mw // 20))
    if level >= 2:
        d.chord((box[0] + 4, box[1] + 3, box[2] - 4, box[1] + (box[3] - box[1]) // 2), 180, 360, fill=(250, 248, 240, 255))
        d.ellipse((mx - w // 4, box[3] - h // 3, mx + w // 4, box[3] - 4), fill=(225, 100, 110, 255))
    return np.array(im)

def stretch_mouth(arr, p, s):
    """Open-mouth pose: talk by stretching the mouth region vertically (s ~ 0.7..1.15)."""
    if abs(s - 1) < 0.02: return arr
    mx, my = p["m"]; rx, ry = int(p["mw"] * 0.75), int(p.get("mh", p["mw"] * 0.8) * 0.85)
    x0, y0, x1, y1 = mx - rx, my - ry, mx + rx, my + ry
    patch = arr[y0:y1, x0:x1]
    hh, ww = patch.shape[:2]
    top = int(hh * 0.25)
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    srcy = np.where(yy > top, top + (yy - top) / s, yy)
    m = (((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2)
    wgt = np.clip(1.4 - m, 0, 1)
    srcy = yy + (srcy - yy) * wgt
    out = cv2.remap(patch, xx, srcy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = arr.copy(); a[y0:y1, x0:x1] = out; return a

def blink(arr, p):
    a = arr.copy(); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for (ex, ey) in p["eyes"]:
        r = p["er"]; sx, sy = ex, min(a.shape[0] - 1, ey + int(r * 2.2))
        skin = tuple(int(v) for v in a[sy, sx, :3]) + (255,)
        d.ellipse((ex - r * 1.25, ey - r * 1.05, ex + r * 1.25, ey + r * 1.05), fill=skin)
        d.arc((ex - r * 1.1, ey - r * 0.9, ex + r * 1.1, ey + r * 0.6), 20, 160, fill=(50, 30, 25, 255), width=max(3, r // 5))
    return np.array(im)

def char_frame(name, mouth, do_blink):
    p = POSE[name]; a = sprite(name)
    if p["open"]:
        a = stretch_mouth(a, p, [0.72, 0.88, 1.02, 1.14][min(mouth, 3)])
    elif mouth > 0 and os.path.exists(f"{CUT}/{name}_open.png"):
        # real drawn open mouth (Gemini edit of the same art, aligned + feathered by mouthswap.py)
        a = stretch_mouth(sprite(name + "_open"), dict(p, mh=p["mw"] * 0.7), [1.0, 0.80, 0.94, 1.06][min(mouth, 3)])
    if do_blink and p["eyes"]: a = blink(a, p)
    return a

def deform(a, t, breathe=1.0, bob=0.0, sway=0.0, sq=1.0):
    """Secondary motion: breathing, head bob (upper body shifts more than feet), sway (shear), squash."""
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = 1 - yy / h                        # 1 at the head, 0 at the feet
    sy = (1 + 0.012 * math.sin(t * 2.4) * breathe) * sq
    srcy = h - (h - yy) / sy - bob * k ** 2
    srcx = xx - sway * k ** 1.6 - (xx - w / 2) * ((1 / max(0.6, sq) ** 0.5) - 1) * 0  # keep width
    if abs(sq - 1) > 0.01: srcx = w / 2 + (xx - w / 2) * (sq ** 0.5)
    return cv2.remap(a, srcx.astype(np.float32), srcy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def place(f, a, cx, by, height, angle=0.0, alpha=1.0):
    """Composite RGBA a so its bottom-centre lands on (cx, by), scaled to the given pixel height."""
    s = height / a.shape[0]
    M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0]), angle, s)
    M[0, 2] += cx - a.shape[1] / 2; M[1, 2] += by - a.shape[0]
    wa = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    al = wa[..., 3:4].astype(np.float32) / 255 * alpha
    f *= (1 - al); f += wa[..., :3].astype(np.float32) * al

def po(f, im, x, y):
    arr = np.array(im); h, w = arr.shape[:2]
    x0, y0 = int(x), int(y); x1, y1 = min(W, x0 + w), min(H, y0 + h)
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H: return
    sx, sy = max(0, -x0), max(0, -y0); x0, y0 = max(0, x0), max(0, y0)
    a = arr[sy:sy + y1 - y0, sx:sx + x1 - x0, 3:4].astype(np.float32) / 255
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + arr[sy:sy + y1 - y0, sx:sx + x1 - x0, :3] * a

def anger(f, cx, cy, t):
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a in range(4):
        x0, y0 = 150 + 66 * math.cos(a * math.pi / 2 + .78), 150 + 66 * math.sin(a * math.pi / 2 + .78)
        d.arc((x0 - 45, y0 - 45, x0 + 45, y0 + 45), a * 90 + 200, a * 90 + 320, fill=(230, 30, 30), width=18)
    s = 1 + 0.12 * math.sin(t * 20); im = im.resize((int(300 * s), int(300 * s)))
    po(f, im, cx - im.width / 2, cy - im.height / 2)

# ------------------------------------------------------------------ backgrounds
@functools.lru_cache(maxsize=None)
def bg(kind):
    if kind in ("room", "room_blur"):
        im = np.array(Image.open("/home/claude/work/v3/bg_bedroom.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)
        if kind == "room_blur":
            small = cv2.resize(im, (W // 4, H // 4)); small = cv2.GaussianBlur(small, (0, 0), 3.0); im = cv2.resize(small, (W, H)) * 0.92
        return im
    if kind == "speed":
        a = T.BG("speed"); return cv2.resize(a, (W, H))
    if kind == "studio":
        im = bg("room_blur").copy(); im = im * 0.55 + np.array([60, 30, 90], np.float32) * 0.45; return im
    if kind == "outro":
        a = T.BG("outro"); return cv2.resize(a, (W, H))

def cam(f, z, fx, fy, t, shake=0.0, drift=1.0):
    dx = drift * 6 * math.sin(t * 0.9) + shake * math.sin(t * 91); dy = drift * 5 * math.sin(t * 1.3 + 1) + shake * math.cos(t * 73)
    M = np.float32([[z, 0, W / 2 - z * fx + dx], [0, z, H / 2 - z * fy + dy]])
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(u, d=0.22):   # overshoot pop-in scale
    x = max(0, min(1, u / d)); return 1 + 0.12 * math.sin(x * math.pi) * (1 - x) - 0.0

def mouth(fi, who, t):
    m = T.mouth_at(int(round(t * 24)), {"mittar": "narrator"}.get(who, who), t)
    return m

def blinking(t, ph):
    return ((t + ph) % 3.6) < 0.11

# ------------------------------------------------------------------ text helpers (720-based toon helpers, scaled 1.5x)
@functools.lru_cache(maxsize=None)
def big_text(s, size, col):
    im = T.text_img(s, size, col, 9)
    return im

def put_text(f, s, size, col, cx, y, rot=0, scale=1.0):
    im = big_text(s, size, col)
    if scale != 1 or rot:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
        if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    po(f, im, cx - im.width / 2, y)

@functools.lru_cache(maxsize=None)
def caption_layer(i, k):
    im = T.caption_img(i, k, size=46, maxw=640)
    return im.resize((int(im.width * 1.5), int(im.height * 1.5)), Image.BICUBIC)

SUBTITLES = False

def caption(f, t):
    if not SUBTITLES: return
    i = T.active_line(t)
    if i is None:
        j = T.last_line(t)
        if t - T.LINES[j][2] < 0.35: i = j
        else: return
    po(f, caption_layer(i, T.word_index(i, t)), 0, 1520)

def burst(f, cx, cy, r):
    n = 14; pts = []
    for k in range(n * 2):
        a = k / (n * 2) * 2 * math.pi; rr = r if k % 2 == 0 else r * 0.62
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(im).polygon(pts, fill=(255, 240, 80, 255), outline=(30, 26, 40, 255), width=8)
    po(f, im, 0, 0)

@functools.lru_cache(maxsize=None)
def chappal():
    a = sprite("mummy_chappal")[0:260, 0:260].copy()
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    blue = (b > r + 25) & (b > g - 10) | ((r + g + b) < 160)      # chappal body + its dark outline
    blue = cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(blue)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m = (lab == k)
    m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (a[..., 3] > 0)
    a[..., 3] = np.where(m, a[..., 3], 0); return a

# ------------------------------------------------------------------ the scene
def frame(t):
    fi = int(round(t * FPS))
    def C(name, who, ph=0.0, **kw):
        a = char_frame(name, mouth(fi, who, t), blinking(t, ph))
        return deform(a, t, **kw)
    sh = 0.0
    # 0-10.24 Mittar intro
    if t < 10.24:
        f = bg("studio").copy()
        pose = "mittar_point" if 2.6 < t < 5.2 else "mittar_talk"
        a = C(pose, "mittar", 0.3, bob=6 * math.sin(t * 3.1), sway=8 * math.sin(t * 1.2))
        place(f, a, 540, 2150, 1900 * (pop(t - 2.6) if 2.6 < t < 2.9 else 1))
        if 2.6 < t < 5.4: put_text(f, "\"बस पाँच मिनट\"", 110, (255, 214, 64), 540, 260, -4, pop(t - 2.6))
        if t < 2.2: put_text(f, "हर इंडियन घर में...", 92, (255, 255, 255), 540, 260)
        f = cam(f, 1.05 + 0.04 * ease(t / 10), 540, 900, t); caption(f, t); return f
    # 10.24-15.4 bedroom wide: mummy at the door shouting, bablu on his phone
    if t < 15.4:
        f = bg("room").copy()
        mz = "mummy_shout" if t < 13.0 else "mummy_hips"
        place(f, C(mz, "mummy", 1.1, bob=8 * math.sin(t * 7) if t < 13 else 0), 860, 1480, 900)
        place(f, C("bablu_lazy", "bablu", 0.0, sway=-4 * math.sin(t * 1.5), bob=3 * math.sin(t * 9) if 12.95 < t < 13.9 else 0), 330, 1760, 1050)
        if t < 13.0: z, fx, fy = 1.15 + 0.1 * ease((t - 10.24) / 2.6), 800, 1000
        else: z, fx, fy = 1.45 + 0.08 * ease((t - 13) / 2.4), 330, 1150
        if t < 10.7: sh = 10 * (1 - (t - 10.24) / 0.46)
        f = cam(f, z, fx, fy, t, sh); caption(f, t); return f
    # 15.4-17.1 time skip: zoom into the wall clock
    if t < 17.1:
        f = bg("room").copy(); u = t - 15.4
        z = 1 + 2.6 * ease(u / 0.5); f = cam(f, z, 593, 621, t, 0, 0)
        f *= 0.75
        put_text(f, "2 घंटे बाद...", 120, (255, 214, 64), 540, 1100 - 60 * (1 - ease(u / 0.3)), 0, pop(u))
        return f
    # 17.1-20.1 mummy storms in, finger pointing; bablu flinches
    if t < 20.1:
        f = bg("room").copy(); u = t - 17.1
        jump = math.sin(min(1, max(0, (t - 17.85) / 0.45)) * math.pi) * 60 if 17.85 < t < 18.3 else 0
        bpose = "bablu_shock" if t > 17.85 else "bablu_lazy"
        place(f, C(bpose, "bablu", 0.0), 300, 1760 - jump, 1050)
        mx = 1080 - 340 * ease(u / 0.6)
        place(f, C("mummy_shout", "mummy", 1.1, bob=10 * math.sin(t * 9), sway=10 * math.sin(t * 11)), mx, 1900, 1350)
        if t > 17.85: sh = 9 * max(0, 1 - (t - 17.85) / 0.5)
        f = cam(f, 1.2, 560, 1100, t, sh)
        if t > 17.9: anger(f, 930, 560, t)
        caption(f, t); return f
    # 20.1-24.85 bablu nervous close-up, sweat
    if t < 24.85:
        f = bg("room_blur").copy(); u = t - 20.1
        place(f, C("bablu_nervous", "bablu", 0.2, sway=6 * math.sin(t * 8), bob=4 * math.sin(t * 16)), 540, 2250, 2050)
        f = cam(f, 1.0 + 0.08 * ease(u / 4.7), 540, 900, t); caption(f, t); return f
    # 24.85-25.98 mummy sly palm
    if t < 25.98:
        f = bg("room_blur").copy(); u = t - 24.85
        place(f, C("mummy_sly", "mummy", 0.6, bob=4 * math.sin(t * 3)), 560, 2300, 2050 * pop(u, 0.3))
        f = cam(f, 1.0 + 0.06 * ease(u / 1.1), 560, 880, t); caption(f, t); return f
    # 25.98-29.4 dikha / nahi ping-pong, ends in the scream
    if t < 29.4:
        beats = [(25.98, "bablu_whisper", "bablu"), (26.5, "mummy_sly", "mummy"), (27.2, "bablu_shock", "bablu"), (27.8, "mummy_shout", "mummy")]
        st, pose, who = [b for b in beats if b[0] <= t][-1]; u = t - st
        scream = st >= 27.8
        f = bg("speed" if scream else "room_blur").copy()
        place(f, C(pose, who, 0.4, sway=12 * math.sin(t * 13) if scream else 0), 540, 2300, 2050)
        z = (1.32 - 0.24 * ease(u / 0.14)) if not scream else (1.38 - 0.28 * ease(u / 0.18))
        if scream: sh = 16 * max(0.25, 1 - u / 1.2); put_text(f, "दिखा!!", 190, (255, 255, 255), 540, 150, -6, pop(u))
        f = cam(f, z, 540, 820, t, sh, 2); caption(f, t); return f
    # 29.4-32.3 whisper: bablu shrinks, darker
    if t < 32.3:
        f = bg("room_blur").copy(); u = t - 29.4
        place(f, C("bablu_whisper", "bablu", 0.0, sq=1 - 0.06 * ease(u / 2.8)), 540, 2250, 2050 * (1 - 0.1 * ease(u / 2.8)))
        yy, xx = np.ogrid[0:H, 0:W]; m = ((xx - W / 2) / (W / 1.3)) ** 2 + ((yy - H / 2.3) / (H / 1.3)) ** 2
        f *= (1 - 0.6 * np.clip(m, 0, 1))[..., None]
        f = cam(f, 1.04 + 0.08 * ease(u / 2.8), 540, 900, t); caption(f, t); return f
    # 32.3-36.9 freeze-frame; mittar walks in and explains; mummy picks up the chappal in colour
    if t < 36.9:
        base = frame(32.28); g = base.mean(axis=2, keepdims=True); f = np.repeat(g, 3, axis=2) * 0.8 + 25
        u = t - 32.3
        if t < 33.4:
            put_text(f, "...", 220, (255, 255, 255), 540, 600, 0, 1 + 0.05 * math.sin(u * 8))
        else:
            walk = ease((t - 33.3) / 0.6)
            x = -300 + 600 * walk
            pose = "mittar_point" if t > 35.4 else "mittar_talk"
            place(f, C(pose, "mittar", 0.3, bob=10 * abs(math.sin(t * 9)) if t < 33.9 else 4 * math.sin(t * 3)), x, 2050, 1500)
            if t > 35.55:
                v = t - 35.55
                place(f, C("mummy_chappal", "mummy", 1.0, bob=6 * math.sin(t * 4)), 820, 1950, 1350 * pop(v, 0.3))
                put_text(f, "चप्पल!!", 140, (255, 80, 80), 760, 230, 6, pop(v))
        z = 1.0 + (0.12 * (1 - ease((t - 35.55) / 0.2)) if t > 35.55 else 0)
        f = cam(f, z, 540, 960, t, 0, 0.6); caption(f, t); return f
    # 36.9-37.42 the throw
    if t < 37.42:
        f = bg("room").copy(); u = t - 36.9
        place(f, C("bablu_shock", "bablu", 0.0), 300, 1760, 1050)
        place(f, C("mummy_smug", "mummy", 1.0), 830, 1880, 1300)
        p = ease(u / 0.52); x = 760 - 470 * p; y = 650 - 220 * math.sin(math.pi * p) + 150 * p
        ch = Image.fromarray(chappal()).rotate(u * 1400, expand=True, resample=Image.BICUBIC)
        ch = ch.resize((int(ch.width * 1.1), int(ch.height * 1.1)))
        po(f, ch, x - ch.width / 2, y - ch.height / 2)
        f = cam(f, 1.1, 560, 1100, t); caption(f, t); return f
    # 37.42-39.15 hit + cry
    if t < 39.15:
        f = bg("speed").copy(); u = t - 37.42
        if u < 0.45: burst(f, 520, 700, 520 * ease(u / 0.12))
        place(f, C("bablu_cry", "bablu", 0.0, sway=14 * math.sin(u * 30) * max(0, 1 - u), sq=1 - 0.08 * math.sin(min(1, u / 0.25) * math.pi)), 540, 2250, 2050)
        if u < 0.8: put_text(f, "ठप्प!!", 190, (230, 40, 40), 540, 120, -8, pop(u))
        for k in range(5):
            a = u * 7 + k * 2 * math.pi / 5
            st = Image.new("RGBA", (70, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
            d.polygon([(35 + math.cos(-math.pi / 2 + j * math.pi / 5) * (32 if j % 2 == 0 else 13), 35 + math.sin(-math.pi / 2 + j * math.pi / 5) * (32 if j % 2 == 0 else 13)) for j in range(10)], fill=(255, 230, 60), outline=(30, 26, 40), width=4)
            po(f, st, 540 + math.cos(a) * 300 - 35, 520 + math.sin(a) * 70)
        sh = 20 * max(0, 1 - u / 0.8)
        f = cam(f, 1.0, 540, 900, t, sh); caption(f, t); return f
    # 39.15-41.3 mittar laughs, mummy smug behind
    if t < 41.3:
        f = bg("room_blur").copy()
        place(f, C("mummy_smug", "mummy", 1.0), 860, 1700, 1000)
        place(f, C("mittar_laugh", "mittar", 0.0, bob=10 * math.sin(t * 12), sway=6 * math.sin(t * 9)), 470, 2150, 1850)
        f = cam(f, 1.02, 540, 960, t, 3); caption(f, t); return f
    # outro
    f = bg("outro").copy(); u = t - 41.3
    for k, (n, x, hh) in enumerate([("mittar_laugh", 220, 760), ("bablu_cry", 540, 640), ("mummy_smug", 860, 720)]):
        place(f, deform(sprite(n), t), x, 1880 - 30 * abs(math.sin(t * 3 + k)), hh * pop(u - k * 0.15, 0.3) if u > k * 0.15 else 1)
    put_text(f, "MODE MITTAR", int(150 * (1 + 0.05 * math.sin(u * 6))), (255, 255, 255), 540, 330)
    put_text(f, "चलती रहती है...", 90, (255, 214, 64), 540, 560)
    if u < 0.4: f *= (0.4 + 1.5 * u)
    return f

def render(out, t0=0.0, t1=DUR):
    n = int((t1 - t0) * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-ss", str(t0), "-t", str(t1 - t0), "-i", AUDIO, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(np.clip(frame(t0 + i / FPS), 0, 255).astype(np.uint8).tobytes())
        if i % 120 == 0: print(i, "/", n, flush=True)
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "still":
        ts = [float(x) for x in sys.argv[2].split(",")]
        tiles = [Image.fromarray(np.clip(frame(t), 0, 255).astype("uint8")).resize((270, 480)) for t in ts]
        c = Image.new("RGB", (270 * len(ts), 480)); [c.paste(im, (i * 270, 0)) for i, im in enumerate(tiles)]; c.save(sys.argv[3])
    else:
        render(sys.argv[2])
