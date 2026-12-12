"""Mode Mittar animation test renderer (styles B and C) over the trial 02 audio.

B = "flat" : original flat-2D cartoon, bold outlines, big expressive faces, hard cuts,
             zoom punches, shake, speed lines (NOT YOUR TYPE-inspired craft, own designs).
C = "comic": motion-comic panels, speech bubbles, halftone paper, big SFX lettering.

Usage: python3 toon.py flat|comic [--still t1,t2,...]
"""
import sys, math, json, subprocess, functools
import numpy as np, cv2
import scipy.io.wavfile as wavfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 720, 1280, 24
SS = 3                      # supersampling for sprites
FONT = "/home/claude/work/anim/mainrepo/branding/fonts/Baloo2[wght].ttf"
DLG = "/home/claude/work/trial/dlg.wav"
MIX = "/home/claude/work/trial/mix2.wav"
DUR = 47.64
INK = (29, 26, 43)

def font(size, weight="ExtraBold"):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

# ------------------------------------------------------------------ script / timing
LINES = [  # who, start, end, text, expression
 ("narrator", 0.00, 10.04, "देखो... हर इंडियन घर में एक जादुई शब्द होता है। \"बस पाँच मिनट।\" और ये पाँच मिनट... कभी ख़त्म नहीं होते।", "smug"),
 ("mummy",   10.44, 12.84, "बबलू! खाना ठंडा हो रहा है!", "angry"),
 ("bablu",   13.13, 15.31, "आया मम्मी... बस पाँच मिनट!", "lazy"),
 ("narrator",15.84, 16.90, "दो घंटे बाद।", "normal"),
 ("mummy",   17.23, 19.95, "पाँच मिनट बोला था! पाँच! घड़ी देख ज़रा!", "angry"),
 ("bablu",   20.23, 24.53, "मम्मी... मेरी घड़ी में तो अभी चार ही मिनट हुए हैं।", "scared"),
 ("mummy",   24.95, 25.81, "अच्छा बेटा? ज़रा दिखा घड़ी।", "sly"),
 ("bablu",   26.05, 26.39, "नहीं!", "shock"),
 ("mummy",   26.59, 27.08, "दिखा!", "angry"),
 ("bablu",   27.31, 27.74, "नहीं!", "shock"),
 ("mummy",   27.86, 29.20, "दिखा!!", "angry"),
 ("bablu",   29.53, 32.27, "मम्मी... घड़ी का सेल... निकाल दिया था।", "scared"),
 ("narrator",33.44, 37.19, "और उस दिन बबलू को पता चला... चप्पल में सेल नहीं होता।", "smug"),
 ("bablu",   37.44, 39.06, "मम्मीईईई!", "shock"),
 ("narrator",39.27, 41.34, "चलती रहती है।", "happy"),
]
NAMES = {"narrator": "MITTAR", "bablu": "BABLU", "mummy": "MUMMY"}
NAME_COL = {"narrator": (64, 196, 180), "bablu": (226, 59, 59), "mummy": (236, 92, 150)}
SCREAMS = {10, 13}          # line indexes where the mouth goes wide

def active_line(t):
    for i, l in enumerate(LINES):
        if l[1] <= t < l[2] + 0.05: return i
    return None

def last_line(t):
    j = 0
    for i, l in enumerate(LINES):
        if l[1] <= t: j = i
    return j

# mouth envelope per frame from the dialogue stem
def envelope():
    sr, x = wavfile.read(DLG); x = x.astype(np.float32) / 32768
    hop = sr // FPS; n = int(DUR * FPS) + 2
    e = np.zeros(n, np.float32)
    for i in range(n):
        s = x[i * hop:(i + 1) * hop]
        if len(s): e[i] = np.sqrt(np.mean(s ** 2))
    e = e / (np.percentile(e[e > 0], 95) + 1e-9)
    return np.clip(e, 0, 1.5)
ENV = envelope()

LINE_MAX = [float(ENV[int(a * FPS):int(b * FPS) + 1].max()) for _, a, b, _, _ in LINES]

def mouth_at(fi, who, t):
    return max(_mouth_raw(max(0, fi - k), who, t) for k in range(4))

def _mouth_raw(fi, who, t):
    i = active_line(t)
    if i is None or LINES[i][0] != who: return 0
    v = ENV[min(fi, len(ENV) - 1)] / (LINE_MAX[i] + 1e-6)
    if i in SCREAMS: return 3 if v > 0.25 else 2 if v > 0.08 else 0
    if i == 11: return 1 if v > 0.2 else 0          # whisper: small mouth
    return 0 if v < 0.15 else 1 if v < 0.45 else 2

# ------------------------------------------------------------------ character art (procedural, original)
SKIN = {"narrator": (198, 140, 98), "bablu": (214, 160, 116), "mummy": (206, 150, 108)}

def _ell(d, cx, cy, rx, ry, fill, w=7):
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=INK, width=w)

def draw_head(char, expr, mouth, R=150):
    """Return RGBA head image (size 2.6R x 2.8R) drawn at SS and downsampled."""
    r = R * SS; w = 7 * SS
    S = (int(2.7 * r), int(2.9 * r)); im = Image.new("RGBA", S, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = S[0] // 2, int(S[1] * 0.56)
    skin = SKIN[char]
    if char == "mummy":   # bun behind head
        _ell(d, cx + int(0.55 * r), cy - int(0.85 * r), int(0.38 * r), int(0.36 * r), (34, 28, 36), w)
    _ell(d, cx - int(0.98 * r), cy + int(0.05 * r), int(0.17 * r), int(0.24 * r), skin, w)   # ears
    _ell(d, cx + int(0.98 * r), cy + int(0.05 * r), int(0.17 * r), int(0.24 * r), skin, w)
    d.ellipse((cx - r, cy - int(1.02 * r), cx + r, cy + int(1.08 * r)), fill=skin, outline=INK, width=w)
    # hair
    if char == "bablu":
        pts = [(cx - int(1.06 * r), cy - int(0.1 * r))]
        lens = [1.05, 1.42, 1.12, 1.5, 1.18, 1.55, 1.2, 1.48, 1.1, 1.38, 1.04]
        for k, L in enumerate(lens):
            a = math.pi * (1.02 - k / (len(lens) - 1) * 1.04)
            rr = r * L * (1.0 if k % 2 else 0.92)
            pts.append((cx + int(math.cos(a) * rr), cy - int(0.2 * r) - int(math.sin(a) * rr * 0.9)))
        pts.append((cx + int(1.06 * r), cy - int(0.1 * r)))
        d.polygon(pts, fill=(26, 22, 30), outline=INK, width=w)
        d.rounded_rectangle((cx - int(1.02 * r), cy - int(0.52 * r), cx + int(1.02 * r), cy - int(0.30 * r)), radius=int(0.08 * r), fill=(245, 120, 30), outline=INK, width=w)
    elif char == "narrator":
        d.pieslice((cx - int(1.04 * r), cy - int(1.25 * r), cx + int(1.04 * r), cy + int(0.55 * r)), 180, 360, fill=(250, 200, 40), outline=INK, width=w)
        d.rounded_rectangle((cx - int(1.08 * r), cy - int(0.50 * r), cx + int(1.08 * r), cy - int(0.28 * r)), radius=int(0.1 * r), fill=(235, 170, 20), outline=INK, width=w)
        _ell(d, cx, cy - int(1.22 * r), int(0.16 * r), int(0.16 * r), (250, 90, 70), w)   # pom-pom
    else:  # mummy
        d.chord((cx - int(1.03 * r), cy - int(1.06 * r), cx + int(1.03 * r), cy + int(0.4 * r)), 180, 360, fill=(34, 28, 36), outline=INK, width=w)
        d.line((cx, cy - int(1.04 * r), cx, cy - int(0.34 * r)), fill=(214, 40, 60), width=int(w * 1.4))    # sindoor parting
        _ell(d, cx, cy - int(0.18 * r), int(0.07 * r), int(0.07 * r), (214, 30, 50), w // 2)               # bindi
    # eyes
    ex, ey, er = int(0.38 * r), cy + int(0.05 * r), int(0.2 * r)
    for sgn in (-1, 1):
        x0 = cx + sgn * ex
        if expr == "happy":
            d.arc((x0 - er, ey - er // 2, x0 + er, ey + er), 200, 340, fill=INK, width=int(w * 1.3))
            continue
        ry = {"shock": 1.35, "scared": 1.25, "lazy": 0.55, "sly": 0.6, "angry": 0.85}.get(expr, 1.0)
        rx = 1.25 if expr == "shock" else 1.0
        d.ellipse((x0 - int(er * rx), ey - int(er * ry), x0 + int(er * rx), ey + int(er * ry)), fill="white", outline=INK, width=w)
        pr = int(er * (0.28 if expr in ("shock", "scared") else 0.5))
        px = x0 + (int(0.25 * er) if expr == "sly" else 0)
        d.ellipse((px - pr, ey - pr, px + pr, ey + pr), fill=INK)
        if expr in ("lazy", "sly", "angry"):   # heavy upper lid
            d.chord((x0 - int(er * 1.05), ey - int(er * 1.05), x0 + int(er * 1.05), ey + int(er * 0.15 if expr != "angry" else er * -0.15)), 180, 360, fill=skin, outline=INK, width=w)
        if char == "narrator":
            d.ellipse((x0 - int(er * 1.6), ey - int(er * 1.5), x0 + int(er * 1.6), ey + int(er * 1.5)), outline=INK, width=int(w * 1.1))
    if char == "narrator":
        d.line((cx - ex + int(er * 1.6), ey, cx + ex - int(er * 1.6), ey), fill=INK, width=w)
    # brows
    by = ey - int(er * 1.9)
    for sgn in (-1, 1):
        x0 = cx + sgn * ex
        if expr == "angry":   d.line((x0 - sgn * int(er * 1.2), by - int(er * .4), x0 + sgn * int(er * 1.0), by + int(er * .55)), fill=INK, width=int(w * 2.2))
        elif expr in ("shock",): d.arc((x0 - er, by - int(er * 1.4), x0 + er, by), 200, 340, fill=INK, width=int(w * 2))
        elif expr == "scared": d.line((x0 - sgn * int(er * 1.1), by + int(er * .2), x0 + sgn * int(er * 1.0), by - int(er * .5)), fill=INK, width=int(w * 2))
        elif expr == "sly" and sgn == 1: d.line((x0 - er, by - int(er * .6), x0 + er, by - int(er * .2)), fill=INK, width=int(w * 2))
        else: d.line((x0 - er, by, x0 + er, by - int(er * .15)), fill=INK, width=int(w * 2))
    # nose
    d.arc((cx - int(0.1 * r), cy + int(0.2 * r), cx + int(0.1 * r), cy + int(0.42 * r)), 300, 120, fill=INK, width=w)
    # mouth
    my = cy + int(0.62 * r)
    if mouth == 0:
        if expr in ("happy", "smug", "sly", "lazy"):
            d.arc((cx - int(0.3 * r), my - int(0.22 * r), cx + int(0.3 * r), my + int(0.12 * r)), 20, 160, fill=INK, width=int(w * 1.2))
        elif expr in ("angry",): d.arc((cx - int(0.25 * r), my, cx + int(0.25 * r), my + int(0.3 * r)), 200, 340, fill=INK, width=int(w * 1.2))
        elif expr in ("scared", "shock"): d.line((cx - int(0.22 * r), my + int(0.05 * r), cx - int(0.07 * r), my - int(0.04 * r), cx + int(0.07 * r), my + int(0.05 * r), cx + int(0.22 * r), my - int(0.04 * r)), fill=INK, width=int(w * 1.1))
        else: d.line((cx - int(0.2 * r), my, cx + int(0.2 * r), my), fill=INK, width=int(w * 1.2))
    else:
        mw, mh = [(0, 0), (0.22, 0.12), (0.3, 0.22), (0.38, 0.4)][mouth]
        box = (cx - int(mw * r), my - int(mh * r * 0.6), cx + int(mw * r), my + int(mh * r))
        d.ellipse(box, fill=(70, 18, 30), outline=INK, width=w)
        if mouth >= 2:
            d.chord((box[0] + w, box[1] + w, box[2] - w, box[1] + int((box[3] - box[1]) * 0.45)), 180, 360, fill="white")
            d.ellipse((cx - int(mw * r * 0.55), box[3] - int(mh * r * 0.6), cx + int(mw * r * 0.55), box[3] - w), fill=(226, 92, 100))
    if expr == "scared" or (expr == "shock" and char == "bablu"):
        dx, dy = cx + int(1.0 * r), cy - int(0.55 * r)   # sweat drop
        d.polygon([(dx, dy - int(.22 * r)), (dx - int(.11 * r), dy + int(.05 * r)), (dx + int(.11 * r), dy + int(.05 * r))], fill=(120, 200, 255), outline=INK)
        _ell(d, dx, dy + int(.07 * r), int(.11 * r), int(.11 * r), (120, 200, 255), w // 2)
    if char == "mummy" and expr == "angry":
        for sgn in (-1, 1):   # anger vein-ish blush
            _ell(d, cx + sgn * int(0.62 * r), cy + int(0.45 * r), int(0.14 * r), int(0.08 * r), (240, 110, 110), 0)
    out = im.resize((S[0] // SS, S[1] // SS), Image.LANCZOS)
    return out

def draw_body(char, pose="idle", R=150):
    r = R * SS; w = 7 * SS
    M = int(1.9 * r)
    S = (int(5.0 * r), int(3.6 * r) + M); im = Image.new("RGBA", S, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, top = S[0] // 2, M + int(0.15 * r)
    col = {"narrator": (40, 170, 160), "bablu": (210, 45, 50), "mummy": (40, 150, 90)}[char]
    skin = SKIN[char]
    # neck
    d.rectangle((cx - int(.22 * r), M - int(.2 * r), cx + int(.22 * r), top + int(.3 * r)), fill=skin, outline=INK, width=w)
    torso = (cx - int(1.15 * r), top + int(.15 * r), cx + int(1.15 * r), S[1] + r)
    d.rounded_rectangle(torso, radius=int(.55 * r), fill=col, outline=INK, width=w)
    if char == "bablu":
        d.polygon([(cx - int(.35 * r), torso[1]), (cx + int(.35 * r), torso[1]), (cx + int(.25 * r), S[1]), (cx - int(.25 * r), S[1])], fill=(245, 245, 245), outline=INK)
    elif char == "narrator":
        d.arc((cx - int(.5 * r), torso[1] - int(.2 * r), cx + int(.5 * r), torso[1] + int(.5 * r)), 0, 180, fill=INK, width=w)
        d.line((cx - int(.2 * r), torso[1] + int(.3 * r), cx - int(.25 * r), torso[1] + int(.9 * r)), fill=(240, 240, 240), width=int(w * 1.2))
        d.line((cx + int(.2 * r), torso[1] + int(.3 * r), cx + int(.25 * r), torso[1] + int(.9 * r)), fill=(240, 240, 240), width=int(w * 1.2))
    else:  # saree pallu
        d.polygon([(cx + int(.3 * r), torso[1]), (cx + int(1.0 * r), torso[1] + int(.2 * r)), (cx - int(.6 * r), S[1]), (cx - int(1.15 * r), S[1]), (cx - int(1.15 * r), S[1] - int(.6 * r))], fill=(230, 80, 140), outline=INK)
    # arms
    def arm(x0, y0, x1, y1):
        d.line((x0, y0, x1, y1), fill=INK, width=int(.42 * r) + 2 * w)
        d.line((x0, y0, x1, y1), fill=col if char != "mummy" else skin, width=int(.42 * r))
        _ell(d, x1, y1, int(.2 * r), int(.2 * r), skin, w)
    sh = torso[1] + int(.35 * r)
    L0, R0 = cx - int(1.0 * r), cx + int(1.0 * r)
    if pose == "idle":
        arm(L0, sh, L0 - int(.25 * r), S[1] - int(.1 * r)); arm(R0, sh, R0 + int(.25 * r), S[1] - int(.1 * r))
    elif pose == "point":
        arm(L0, sh, L0 - int(.25 * r), S[1] - int(.1 * r)); arm(R0, sh, R0 + int(1.2 * r), sh - int(.6 * r))
    elif pose == "hands_up":
        arm(L0, sh, L0 - int(.7 * r), sh - int(1.2 * r)); arm(R0, sh, R0 + int(.7 * r), sh - int(1.2 * r))
    elif pose == "phone":
        arm(L0, sh, L0 - int(.25 * r), S[1] - int(.1 * r)); arm(R0, sh, R0 + int(.55 * r), sh - int(.55 * r))
        px, py = R0 + int(.55 * r), sh - int(.55 * r)
        d.rounded_rectangle((px - int(.3 * r), py - int(.95 * r), px + int(.3 * r), py + int(.05 * r)), radius=int(.08 * r), fill=(40, 40, 50), outline=INK, width=w)
        d.rounded_rectangle((px - int(.24 * r), py - int(.89 * r), px + int(.24 * r), py - int(.01 * r)), radius=int(.05 * r), fill=(140, 220, 255))
        _ell(d, px, py, int(.2 * r), int(.2 * r), skin, w)
    elif pose == "throw":
        arm(L0, sh, L0 - int(.25 * r), S[1] - int(.1 * r)); arm(R0, sh, R0 + int(.5 * r), sh - int(1.3 * r))
        d.ellipse((R0 + int(.25 * r), sh - int(1.75 * r), R0 + int(.85 * r), sh - int(1.15 * r)), fill=(60, 120, 230), outline=INK, width=w)  # chappal
    return im.resize((S[0] // SS, S[1] // SS), Image.LANCZOS), M // SS

@functools.lru_cache(maxsize=None)
def character(char, expr, mouth, pose="idle", R=150):
    head = draw_head(char, expr, mouth, R); body, m = draw_body(char, pose, int(R * 0.7))
    by = int(head.height * 0.86) - m; top = max(0, -by)
    Wc = max(head.width, body.width); Hc = top + by + body.height
    im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    im.alpha_composite(body, ((Wc - body.width) // 2, top + by))
    im.alpha_composite(head, ((Wc - head.width) // 2, top))
    return np.array(im)

# ------------------------------------------------------------------ compositing helpers
def over(dst, src, x, y, scale=1.0, angle=0.0):
    """Alpha-composite RGBA numpy src onto RGB float dst, anchored at its bottom-centre (x, y)."""
    h, w = src.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h), angle, scale)
    M[0, 2] += x - w / 2; M[1, 2] += y - h
    warped = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4].astype(np.float32) / 255
    dst[:] = dst * (1 - a) + warped[..., :3].astype(np.float32) * a

def pil_over(dst, im, x, y):
    arr = np.array(im); h, w = arr.shape[:2]
    x0, y0 = int(x), int(y); x1, y1 = min(W, x0 + w), min(H, y0 + h)
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H: return
    sx, sy = max(0, -x0), max(0, -y0); x0, y0 = max(0, x0), max(0, y0)
    a = arr[sy:sy + y1 - y0, sx:sx + x1 - x0, 3:4].astype(np.float32) / 255
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + arr[sy:sy + y1 - y0, sx:sx + x1 - x0, :3] * a

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

@functools.lru_cache(maxsize=None)
def text_img(text, size, fill=(255, 255, 255), stroke=6, stroke_fill=INK, weight="ExtraBold"):
    f = font(size, weight); b = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def wrap_words(words, f, maxw):
    lines, cur = [], []
    for wd in words:
        test = " ".join(cur + [wd])
        if cur and f.getlength(test) > maxw: lines.append(cur); cur = [wd]
        else: cur.append(wd)
    if cur: lines.append(cur)
    return lines

@functools.lru_cache(maxsize=None)
def caption_img(i, k, size=46, maxw=640):
    """Caption for line i with word k highlighted (word-by-word karaoke)."""
    who, a, b, text, _ = LINES[i]
    words = text.split(); f = font(size)
    rows = wrap_words(words, f, maxw)
    lh = int(size * 1.35); hgt = lh * len(rows) + 70
    im = Image.new("RGBA", (W, hgt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # speaker pill
    nf = font(26); name = NAMES[who]; nw = nf.getlength(name) + 30
    d.rounded_rectangle(((W - nw) / 2, 0, (W + nw) / 2, 40), radius=20, fill=NAME_COL[who], outline=INK, width=3)
    d.text((W / 2, 20), name, font=nf, fill="white", anchor="mm")
    idx = 0
    for r, row in enumerate(rows):
        line = " ".join(row); x = (W - f.getlength(line)) / 2; y = 56 + r * lh
        for wd in row:
            col = (255, 214, 64) if idx == k else (255, 255, 255)
            d.text((x, y), wd, font=f, fill=col, stroke_width=6, stroke_fill=INK)
            x += f.getlength(wd + " "); idx += 1
    return im

def word_index(i, t):
    who, a, b, text, _ = LINES[i]
    words = text.split(); lens = np.array([len(w) + 2 for w in words], float)
    cum = np.cumsum(lens) / lens.sum()
    p = (t - a) / max(0.01, b - a)
    return int(min(len(words) - 1, np.searchsorted(cum, p)))

def draw_caption(frame, t, y=1000):
    i = active_line(t)
    if i is None:
        j = last_line(t)
        if t - LINES[j][2] < 0.35: i = j
        else: return
    k = word_index(i, t)
    pil_over(frame, caption_img(i, k), 0, y)

def shake_frame(frame, amp, t):
    if amp <= 0: return frame
    dx = amp * math.sin(t * 91.0) ; dy = amp * math.cos(t * 77.0)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(frame, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def zoom_frame(frame, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3: return frame
    M = cv2.getRotationMatrix2D((cx, cy), 0, z)
    return cv2.warpAffine(frame, M, (W, H), borderMode=cv2.BORDER_REFLECT)

# ------------------------------------------------------------------ backgrounds
def _bg(draw_fn):
    im = Image.new("RGB", (W * 2, H * 2)); d = ImageDraw.Draw(im); draw_fn(d, 2)
    return np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32)

def _grad(d, s, top, bot):
    for y in range(H * s):
        k = y / (H * s); c = tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3))
        d.line((0, y, W * s, y), fill=c)

@functools.lru_cache(maxsize=None)
def BG(name):
    def studio(d, s):
        _grad(d, s, (60, 40, 110), (24, 18, 50))
        for y in range(0, H * s, 60 * s):
            for x in range((y // (60 * s)) % 2 * 30 * s, W * s, 60 * s):
                d.ellipse((x - 4 * s, y - 4 * s, x + 4 * s, y + 4 * s), fill=(90, 70, 150))
        d.rounded_rectangle((60 * s, 120 * s, 330 * s, 200 * s), radius=20 * s, fill=(255, 210, 60), outline=INK, width=6 * s)
        d.text((195 * s, 160 * s), "MODE MITTAR", font=font(40 * s), fill=INK, anchor="mm")
        d.rectangle((470 * s, 300 * s, 680 * s, 316 * s), fill=(120, 80, 50), outline=INK, width=4 * s)
        for i, c in enumerate([(230, 80, 80), (80, 180, 230), (250, 200, 60)]):
            d.rectangle(((490 + i * 55) * s, 220 * s, (530 + i * 55) * s, 300 * s), fill=c, outline=INK, width=4 * s)
    def room(d, s):
        _grad(d, s, (150, 200, 235), (120, 170, 215))
        d.rectangle((70 * s, 160 * s, 330 * s, 460 * s), fill=(40, 50, 100), outline=INK, width=8 * s)
        d.line((200 * s, 160 * s, 200 * s, 460 * s), fill=INK, width=6 * s); d.ellipse((250 * s, 200 * s, 300 * s, 250 * s), fill=(250, 240, 180))
        d.rectangle((430 * s, 180 * s, 640 * s, 430 * s), fill=(250, 130, 40), outline=INK, width=6 * s)
        d.text((535 * s, 300 * s), "NO\nPADHAI", font=font(52 * s), fill=INK, anchor="mm", align="center")
        d.rectangle((0, 900 * s, W * s, H * s), fill=(110, 75, 55))
        d.rounded_rectangle((-40 * s, 820 * s, (W + 40) * s, 1000 * s), radius=40 * s, fill=(70, 110, 200), outline=INK, width=8 * s)
        d.rounded_rectangle((40 * s, 780 * s, 260 * s, 860 * s), radius=30 * s, fill=(245, 245, 245), outline=INK, width=6 * s)
    def kitchen(d, s):
        _grad(d, s, (255, 222, 150), (240, 190, 110))
        d.rectangle((420 * s, 150 * s, 720 * s, 1000 * s), fill=(150, 95, 60), outline=INK, width=10 * s)
        d.rectangle((450 * s, 180 * s, 720 * s, 1000 * s), fill=(90, 60, 45))
        d.rectangle((40 * s, 300 * s, 380 * s, 320 * s), fill=(200, 200, 210), outline=INK, width=4 * s)
        for i in range(5):
            x = (60 + i * 64) * s; d.ellipse((x, 230 * s, x + 54 * s, 300 * s), fill=(210, 215, 225), outline=INK, width=4 * s)
        d.rectangle((0, 1000 * s, W * s, H * s), fill=(200, 160, 120))
        for x in range(0, W * s, 90 * s): d.line((x, 1000 * s, x, H * s), fill=(170, 130, 95), width=3 * s)
    def speed(d, s):
        d.rectangle((0, 0, W * s, H * s), fill=(255, 210, 60))
        cx, cy = W * s // 2, int(H * s * 0.38)
        for k in range(48):
            a = k / 48 * 2 * math.pi; a2 = a + math.pi / 48
            R = 2000 * s
            d.polygon([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R), (cx + math.cos(a2) * R, cy + math.sin(a2) * R)], fill=(230, 50, 40) if k % 2 else (255, 150, 30))
    def card(d, s):
        _grad(d, s, (20, 20, 40), (50, 20, 60))
    def outro(d, s):
        _grad(d, s, (255, 200, 60), (250, 120, 60))
        for y in range(0, H * s, 80 * s):
            d.line((0, y, W * s, y + 200 * s), fill=(255, 215, 110), width=20 * s)
    return _bg(dict(studio=studio, room=room, kitchen=kitchen, speed=speed, card=card, outro=outro)[name])

# ------------------------------------------------------------------ effects
def burst(frame, cx, cy, r, col=(255, 240, 80), text=None, size=90, rot=-8):
    n = 14; pts = []
    for k in range(n * 2):
        a = k / (n * 2) * 2 * math.pi; rr = r if k % 2 == 0 else r * 0.62
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon(pts, fill=col, outline=INK, width=6)
    pil_over(frame, im, 0, 0)
    if text:
        ti = text_img(text, size, (230, 40, 40), 8).rotate(rot, expand=True, resample=Image.BICUBIC)
        pil_over(frame, ti, cx - ti.width / 2, cy - ti.height / 2)

def chappal_img(scale=1.0):
    im = Image.new("RGBA", (220, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 15, 210, 105), fill=(60, 120, 230), outline=INK, width=6)
    d.line((70, 35, 120, 60, 70, 85), fill=(250, 250, 250), width=10)
    return im.resize((int(220 * scale), int(120 * scale)), Image.LANCZOS)

def vignette(frame, k):
    yy, xx = np.mgrid[0:H, 0:W]
    m = ((xx - W / 2) / (W / 1.4)) ** 2 + ((yy - H / 2) / (H / 1.4)) ** 2
    frame *= (1 - k * np.clip(m, 0, 1))[..., None]

def anger_marks(frame, cx, cy, t):
    im = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a in range(4):
        x0, y0 = 100 + 45 * math.cos(a * math.pi / 2 + .78), 100 + 45 * math.sin(a * math.pi / 2 + .78)
        d.arc((x0 - 30, y0 - 30, x0 + 30, y0 + 30), a * 90 + 200, a * 90 + 320, fill=(230, 30, 30), width=12)
    s = 1 + 0.12 * math.sin(t * 20)
    im = im.resize((int(200 * s), int(200 * s)))
    pil_over(frame, im, cx - im.width / 2, cy - im.height / 2)

# ------------------------------------------------------------------ style B: flat cartoon
SHOTS = [
 (0.0, 10.24, "narr"), (10.24, 13.0, "mummy_door"), (13.0, 15.4, "bablu_bed"), (15.4, 17.1, "card"),
 (17.1, 20.1, "mummy_close"), (20.1, 24.85, "bablu_close"), (24.85, 25.98, "mummy_sly"),
 (25.98, 26.5, "bablu_punch"), (26.5, 27.2, "mummy_punch"), (27.2, 27.8, "bablu_punch"), (27.8, 29.4, "mummy_scream"),
 (29.4, 32.3, "bablu_whisper"), (32.3, 33.4, "freeze"), (33.4, 36.9, "narr2"), (36.9, 37.42, "throw"),
 (37.42, 39.15, "hit"), (39.15, 41.3, "narr_laugh"), (41.3, 99, "outro")]

def shot_at(t):
    for a, b, n in SHOTS:
        if a <= t < b: return a, b, n
    return SHOTS[-1]

def expr_for(who, t, default):
    i = active_line(t)
    if i is not None and LINES[i][0] == who: return LINES[i][4]
    return default

def put_char(frame, who, expr, mouth, pose, x, y, scale, t, angle=0, talk_bob=True):
    spr = character(who, expr, mouth, pose)
    bob = 6 * math.sin(t * 2 * math.pi * 0.7) + (-5 if (talk_bob and mouth) else 0)
    over(frame, spr, x, y + bob, scale, angle)

def frame_flat(t, fi):
    a, b, name = shot_at(t); u = t - a
    if name == "freeze":
        f = frame_flat(32.28, int(32.28 * FPS)); g = f.mean(axis=2, keepdims=True); f = np.repeat(g, 3, axis=2) * 0.9
        pil_over(f, text_img("...", 160 + int(10 * math.sin(u * 8)), (255, 255, 255), 10), W / 2 - 110, 380)
        return f
    zoom, shake = 1.0, 0.0
    m = lambda who: mouth_at(fi, who, t)
    if name in ("narr", "narr2", "narr_laugh"):
        f = BG("studio").copy()
        ex = "happy" if name == "narr_laugh" else expr_for("narrator", t, "smug")
        put_char(f, "narrator", ex, m("narrator"), "idle", W / 2, H + 120, 1.45, t, angle=2 * math.sin(t * 1.3))
        zoom = 1.08 - 0.08 * ease(u / 0.25)
        if name == "narr" and 2.6 < t < 5.4:
            pil_over(f, text_img("\"बस पाँच मिनट\"", 70, (255, 214, 64), 8), 110, 240 - 12 * ease((t - 2.6) / .2))
        if name == "narr2" and t > 35.55:
            zoom = 1.18 - 0.1 * ease((t - 35.55) / 0.2)
            pil_over(f, text_img("चप्पल!!", 110, (255, 80, 80), 9), 170, 230)
        if name == "narr_laugh": shake = 3
    elif name == "mummy_door":
        f = BG("kitchen").copy()
        put_char(f, "mummy", expr_for("mummy", t, "angry"), m("mummy"), "point", 330, H - 120, 1.15, t)
        shake = 10 * max(0, 1 - u / 0.5)
    elif name == "bablu_bed":
        f = BG("room").copy()
        jit = 3 * math.sin(t * 120) if t < 13.9 else 0
        put_char(f, "bablu", expr_for("bablu", t, "lazy"), m("bablu"), "phone", W / 2 + jit, H - 80, 1.25, t, angle=-4)
        zoom = 1.06 - 0.06 * ease(u / 0.3)
    elif name == "card":
        f = BG("card").copy()
        cx, cy, R = W / 2, 560, 170
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(250, 250, 240), outline=INK, width=12)
        for k in range(12):
            aa = k / 12 * 2 * math.pi; d.line((cx + math.cos(aa) * R * .82, cy + math.sin(aa) * R * .82, cx + math.cos(aa) * R * .92, cy + math.sin(aa) * R * .92), fill=INK, width=8)
        ang = u * 14
        d.line((cx, cy, cx + math.cos(ang) * R * .75, cy + math.sin(ang) * R * .75), fill=INK, width=10)
        d.line((cx, cy, cx + math.cos(ang / 12) * R * .5, cy + math.sin(ang / 12) * R * .5), fill=(230, 50, 50), width=14)
        pil_over(f, im, 0, 0)
        ti = text_img("2 घंटे बाद...", 96, (255, 214, 64), 9); pil_over(f, ti, W / 2 - ti.width / 2, 820 - 40 * (1 - ease(u / .3)))
        zoom = 1.15 - 0.15 * ease(u / 0.3)
    elif name in ("mummy_close", "mummy_sly", "mummy_punch", "mummy_scream"):
        f = BG("speed" if name == "mummy_scream" else "kitchen").copy()
        ex = expr_for("mummy", t, "sly" if name == "mummy_sly" else "angry")
        pose = "point" if name in ("mummy_close", "mummy_scream") else "idle"
        put_char(f, "mummy", ex, m("mummy"), pose, W / 2, H + 170, 1.5 if name != "mummy_scream" else 1.62, t)
        if name == "mummy_close":
            shake = 8 * max(0, 1 - u / 0.4); anger_marks(f, 560, 330, t)
        if name == "mummy_sly": zoom = 1.0 + 0.06 * ease(u / 1.1)
        if name == "mummy_punch": zoom = 1.25 - 0.18 * ease(u / 0.15)
        if name == "mummy_scream":
            zoom = 1.3 - 0.2 * ease(u / 0.15); shake = 14 * max(0.2, 1 - u / 1.2)
            pil_over(f, text_img("दिखा!!", 150, (255, 255, 255), 12), 150, 120)
    elif name in ("bablu_close", "bablu_punch", "bablu_whisper"):
        f = BG("room").copy()
        ex = expr_for("bablu", t, "scared" if name != "bablu_punch" else "shock")
        put_char(f, "bablu", ex, m("bablu"), "idle", W / 2, H + 170, 1.5, t)
        if name == "bablu_close": zoom = 1.0 + 0.08 * ease(u / 4.5)
        if name == "bablu_punch": zoom = 1.25 - 0.18 * ease(u / 0.15)
        if name == "bablu_whisper": vignette(f, 0.55); zoom = 1.05 + 0.05 * ease(u / 2.8)
    elif name == "throw":
        f = BG("room").copy()
        put_char(f, "mummy", "angry", 0, "throw", 170, H - 60, 0.95, t)
        put_char(f, "bablu", "shock", 0, "idle", 560, H - 60, 0.95, t)
        p = ease(u / 0.52); x = 230 + (520 - 230) * p; y = 360 - 160 * math.sin(math.pi * p) + 120 * p
        ci = chappal_img(0.9).rotate(-u * 1400, expand=True, resample=Image.BICUBIC)
        for k in range(3):
            pil_over(f, text_img("—", 60, (255, 255, 255), 0), x - 90 - k * 30, y + 20 + k * 10)
        pil_over(f, ci, x - ci.width / 2, y - ci.height / 2)
    elif name == "hit":
        f = BG("speed").copy()
        if u < 0.5: burst(f, W / 2, 420, 330 * ease(u / 0.12))
        put_char(f, "bablu", "shock", max(m("bablu"), 2 if u < 0.2 else 0), "hands_up", W / 2, H + 170, 1.5, t, angle=6 * math.sin(u * 30) * max(0, 1 - u))
        if u < 0.7:
            ti = text_img("ठप्प!!", 130, (230, 40, 40), 9).rotate(-8, expand=True, resample=Image.BICUBIC); pil_over(f, ti, W / 2 - ti.width / 2, 150)
        ci = chappal_img(1.1).rotate(25, expand=True, resample=Image.BICUBIC); pil_over(f, ci, 430, 470)
        shake = 18 * max(0, 1 - u / 0.8)
        for k in range(2):  # tears
            yy = (u * 600 + k * 180) % 300
            im = Image.new("RGBA", (40, 60), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((5, 10, 35, 55), fill=(120, 200, 255), outline=INK, width=3)
            pil_over(f, im, 250 + k * 190, 560 + yy)
    else:  # outro
        f = BG("outro").copy()
        for k, (who, ex, pose) in enumerate([("narrator", "happy", "idle"), ("bablu", "scared", "idle"), ("mummy", "sly", "idle")]):
            put_char(f, who, ex, 0, pose, 140 + k * 220, H - 30 - 30 * abs(math.sin(t * 3 + k)), 0.62, t)
        s = 1 + 0.06 * math.sin(u * 6)
        ti = text_img("MODE MITTAR", int(110 * s), (255, 255, 255), 10); pil_over(f, ti, W / 2 - ti.width / 2, 260)
        t2 = text_img("चलती रहती है...", 64, (255, 214, 64), 8); pil_over(f, t2, W / 2 - t2.width / 2, 420)
        if u < 0.4: f *= (0.4 + 1.5 * u)
    f = zoom_frame(f, zoom)
    if name not in ("card", "outro", "freeze"): draw_caption(f, t, 1010)
    f = shake_frame(f, shake, t)
    if t < 2.2 and name == "narr":
        ti = text_img("हर इंडियन घर में...", 60, (255, 255, 255), 8); pil_over(f, ti, W / 2 - ti.width / 2, 240)
    return f

# ------------------------------------------------------------------ render driver
def render(style, out):
    fn = frame_flat if style == "flat" else frame_comic
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/home/claude/work/trial/Mode Mittar trial 02 real SFX and music.mp3",
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(n):
        f = fn(fi / FPS, fi)
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        if fi % 240 == 0: print(style, fi, "/", n, flush=True)
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])

# ------------------------------------------------------------------ style C: motion comic
PAPER = (246, 238, 220)
PANEL_COL = {"narrator": (255, 226, 120), "mummy": (255, 190, 170), "bablu": (170, 210, 250)}

@functools.lru_cache(maxsize=None)
def halftone(w, h, col, dot=(0, 0, 0), step=14, rmax=3.2, grad=True):
    im = Image.new("RGB", (w * 2, h * 2), col); d = ImageDraw.Draw(im)
    for y in range(0, h * 2, step):
        for x in range((y // step) % 2 * step // 2, w * 2, step):
            k = (x / (w * 2) + y / (h * 2)) / 2 if grad else 0.5
            r = rmax * (0.3 + k)
            dc = tuple(int(col[i] * 0.82) for i in range(3))
            d.ellipse((x - r, y - r, x + r, y + r), fill=dc)
    return np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)

@functools.lru_cache(maxsize=None)
def paper():
    f = np.zeros((H, W, 3), np.float32); f[:] = PAPER
    rng = np.random.default_rng(3); f += rng.normal(0, 4, (H, W, 1))
    return f

PANEL_W, PANEL_H, GUT = 660, 360, 24
SLOTS = [70, 70 + PANEL_H + GUT, 70 + 2 * (PANEL_H + GUT)]

def bubble(text, who, k_words, maxw=330, size=38, jagged=False):
    words = text.split(); shown = " ".join(words[:k_words + 1])
    f = font(size); rows = wrap_words(words, f, maxw)       # layout from full text so the bubble doesn't resize
    lh = int(size * 1.3); bw = int(max(f.getlength(" ".join(r)) for r in rows)) + 50; bh = lh * len(rows) + 40
    im = Image.new("RGBA", (bw + 40, bh + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if who == "narrator":
        d.rectangle((4, 4, bw + 4, bh), fill=(255, 230, 90), outline=INK, width=5)
    elif jagged:
        cx, cy = (bw + 40) / 2, bh / 2 + 4; pts = []
        for i in range(28):
            a = i / 28 * 2 * math.pi; rr = 1.0 if i % 2 == 0 else 0.86
            pts.append((cx + math.cos(a) * (bw / 2 + 14) * rr, cy + math.sin(a) * (bh / 2 + 12) * rr))
        d.polygon(pts, fill="white", outline=INK, width=6)
    else:
        d.ellipse((4, 4, bw + 30, bh + 4), fill="white", outline=INK, width=5)
        d.polygon([(bw * 0.25, bh - 6), (bw * 0.12, bh + 44), (bw * 0.42, bh - 2)], fill="white", outline=INK)
        d.line((bw * 0.25, bh - 2, bw * 0.12, bh + 44, bw * 0.42, bh - 2), fill=INK, width=5)
    idx = 0
    for r, row in enumerate(rows):
        line = " ".join(row); x = (bw + (30 if who != "narrator" else 8) - f.getlength(line)) / 2; y = 22 + r * lh
        for wd in row:
            if idx <= k_words: d.text((x, y), wd, font=f, fill=INK)
            x += f.getlength(wd + " "); idx += 1
    return im

COMIC_PANELS = [  # (start, kind, line index)
 (0.0, "narr", 0), (10.3, "mummy", 1), (13.0, "bablu", 2), (15.5, "card", 3), (17.1, "mummy", 4), (20.1, "bablu", 5),
 (24.85, "mummy", 6), (25.98, "bablu", 7), (26.5, "mummy", 8), (27.2, "bablu", 9), (27.8, "scream", 10), (29.4, "bablu", 11),
 (33.3, "narr", 12), (36.9, "throw", None), (37.42, "hit", 13), (39.15, "narr", 14), (41.3, "outro", None)]
POSE = {1: "point", 2: "phone", 4: "point", 10: "point", 13: "hands_up"}

def panel_img(kind, li, t, fi, u):
    pw, ph = PANEL_W, PANEL_H
    if kind == "card":
        f = np.zeros((ph, pw, 3), np.float32); f[:] = (25, 22, 40)
        ti = text_img("2 घंटे बाद...", 84, (255, 214, 64), 8); _paste(f, ti, (pw - ti.width) / 2, (ph - ti.height) / 2)
        return f
    who = {"narr": "narrator", "mummy": "mummy", "bablu": "bablu", "scream": "mummy", "hit": "bablu"}.get(kind, "bablu")
    if kind in ("scream", "hit"):
        f = np.ascontiguousarray(cv2.resize(BG("speed"), (pw, int(H * pw / W)))[200:200 + ph]).astype(np.float32)
    elif kind == "throw":
        f = halftone(pw, ph, (200, 230, 210)).copy()
    else:
        f = halftone(pw, ph, PANEL_COL[who]).copy()
    if kind == "throw":
        _over_local(f, character("mummy", "angry", 0, "throw"), 150, ph + 40, 0.62)
        _over_local(f, character("bablu", "shock", 0, "idle"), 520, ph + 40, 0.62)
        p = ease(u / 0.52); x = 200 + 300 * p; y = 90 - 50 * math.sin(math.pi * p) + 60 * p
        ci = chappal_img(0.6).rotate(-u * 1400, expand=True); _paste(f, ci, x - ci.width / 2, y - ci.height / 2)
        _paste(f, text_img("स्वूऊश!", 56, (255, 255, 255), 7).rotate(8, expand=True), 220, 20)
        return f
    if kind == "outro":
        return f
    ex = LINES[li][4] if active_line(t) == li else ({"bablu": "scared", "mummy": "angry", "narrator": "smug"}[who])
    mo = mouth_at(fi, who, t)
    if kind == "hit": mo = max(mo, 2 if u < 0.25 else 0)
    side = 170 if who != "narrator" else 500
    _over_local(f, character(who, ex, mo, POSE.get(li, "idle")), side, ph + 175 + 6 * math.sin(t * 4), 0.82)
    if kind == "hit":
        ci = chappal_img(0.7).rotate(25, expand=True); _paste(f, ci, 200, 120)
    # bubble
    k = word_index(li, t) if t >= LINES[li][1] else -1
    if t > LINES[li][2]: k = 99
    b = bubble(LINES[li][3], who, k, jagged=kind in ("scream", "hit"), maxw=300 if who != "narrator" else 380)
    bx = pw - b.width - 14 if who != "narrator" else 14
    _paste(f, b, bx, 18)
    return f

def _paste(f, im, x, y):
    arr = np.array(im); h, w = arr.shape[:2]; H2, W2 = f.shape[:2]
    x0, y0 = int(x), int(y); x1, y1 = min(W2, x0 + w), min(H2, y0 + h)
    if x1 <= 0 or y1 <= 0 or x0 >= W2 or y0 >= H2: return
    sx, sy = max(0, -x0), max(0, -y0); x0, y0 = max(0, x0), max(0, y0)
    a = arr[sy:sy + y1 - y0, sx:sx + x1 - x0, 3:4].astype(np.float32) / 255
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + arr[sy:sy + y1 - y0, sx:sx + x1 - x0, :3] * a

def _over_local(f, src, x, y, scale):
    h, w = src.shape[:2]; H2, W2 = f.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h), 0, scale); M[0, 2] += x - w / 2; M[1, 2] += y - h
    warped = cv2.warpAffine(src, M, (W2, H2), borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4].astype(np.float32) / 255
    f[:] = f * (1 - a) + warped[..., :3] * a

SFX_WORDS = [(27.84, 1.0, "धड़ाम!", (230, 40, 40), 130, -10, 0.2), (32.28, 1.1, "SCRRRATCH!", (255, 255, 255), 96, 6, 0.55),
             (32.6, 0.8, "झीं.. झीं..", (90, 150, 90), 54, 0, 0.62), (35.55, 1.3, "डन डन डन!", (120, 40, 160), 90, -6, 0.15),
             (37.38, 1.0, "ठप्प!!", (230, 40, 40), 150, 8, 0.72), (39.15, 2.0, "वा वा वाऽऽ", (60, 90, 200), 70, -4, 0.2),
             (13.0, 0.9, "बज़्ज़ बज़्ज़", (40, 40, 40), 48, 4, 0.42)]

def frame_comic(t, fi):
    f = paper().copy()
    if t >= 41.3:   # outro page
        u = t - 41.3
        f[:] = (255, 214, 64); f = f * 0.98
        ti = text_img("MODE MITTAR", int(110 * (1 + 0.05 * math.sin(u * 6))), (255, 255, 255), 10); pil_over(f, ti, W / 2 - ti.width / 2, 300)
        t2 = text_img("चलती रहती है...", 64, (230, 40, 40), 8); pil_over(f, t2, W / 2 - t2.width / 2, 460)
        for k, (who, ex) in enumerate([("narrator", "happy"), ("bablu", "scared"), ("mummy", "sly")]):
            over(f, character(who, ex, 0, "idle"), 140 + k * 220, H - 40 - 25 * abs(math.sin(t * 3 + k)), 0.6)
        return f
    started = [p for p in COMIC_PANELS if p[0] <= t]
    vis = started[-3:]
    n_new = len(started) - 1
    for j, (st, kind, li) in enumerate(vis):
        u = t - st
        slot = j
        newest_u = t - vis[-1][0]; mv = ease(newest_u / 0.3)
        if j == len(vis) - 1:
            x = 30 + W * (1 - ease(u / 0.25)); y = SLOTS[slot]
        else:
            x = 30; y = SLOTS[slot] + ((PANEL_H + GUT) * (1 - mv) if len(started) > 3 else 0)
        img = panel_img(kind, li, t, fi, u)
        rot = {"scream": -2.5, "hit": 2.5}.get(kind, 0)
        # border
        bord = np.zeros((PANEL_H + 16, PANEL_W + 16, 3), np.float32); bord[:] = INK; bord[8:-8, 8:-8] = img
        if j < len(vis) - 1: bord = bord * 0.86 + 255 * 0.14 * 0.0    # older panels slightly dimmer
        if rot:
            M = cv2.getRotationMatrix2D(((PANEL_W + 16) / 2, (PANEL_H + 16) / 2), rot, 1.0)
            rgba = np.dstack([bord, np.full(bord.shape[:2], 255, np.float32)])
            rgba = cv2.warpAffine(rgba, M, (PANEL_W + 16, PANEL_H + 16), borderValue=(0, 0, 0, 0))
        else:
            rgba = np.dstack([bord, np.full(bord.shape[:2], 255, np.float32)])
        x0, y0 = int(x) - 8, int(y) - 8
        x1, y1 = min(W, x0 + rgba.shape[1]), min(H, y0 + rgba.shape[0])
        if x1 > max(0, x0) and y1 > max(0, y0):
            sx, sy = max(0, -x0), max(0, -y0); xx0, yy0 = max(0, x0), max(0, y0)
            part = rgba[sy:sy + y1 - yy0, sx:sx + x1 - xx0]; a = part[..., 3:4] / 255
            f[yy0:y1, xx0:x1] = f[yy0:y1, xx0:x1] * (1 - a) + part[..., :3] * a
    # big SFX lettering over the page
    for st, d, word, col, size, rot, ypos in SFX_WORDS:
        if st <= t < st + d:
            u = t - st; s = 0.6 + 0.5 * ease(u / 0.12)
            ti = text_img(word, int(size * s), col, 9).rotate(rot, expand=True, resample=Image.BICUBIC)
            pil_over(f, ti, W / 2 - ti.width / 2, H * ypos)
    shake = 0
    if 27.84 <= t < 28.6: shake = 10 * (1 - (t - 27.84) / 0.76)
    if 37.38 <= t < 38.2: shake = 14 * (1 - (t - 37.38) / 0.82)
    return shake_frame(f, shake, t)
