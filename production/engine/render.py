"""Mode Mittar renderer (the house animation format, v4).

Static character art (Gemini poses, cut-outs + real drawn open-mouth variants) animated in code:
lip-sync from the dialogue stem, breathing / bob / sway, pose swaps per line, hard cuts between
close / wide / studio / card shots, punch effects (shake, burst + speed lines, zoom, splash, sparkle,
thought bubble, comic text), no subtitles.

usage: python3 render.py <slug> video [out.mp4]
       python3 render.py <slug> still t1,t2,... out.jpg
"""
import sys, os, json, math, functools, subprocess
import numpy as np, cv2
import scipy.io.wavfile as wavfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FPS = 24
FONT = os.path.join(os.path.dirname(__file__), "fonts", "Baloo2[wght].ttf")
INK = (29, 26, 43)
POSES = json.load(open(os.path.join(os.path.dirname(__file__), "poses.json")))
# relative standing height of each character (wide shots) and close-up scale
REL = {"mittar": 1.00, "bablu": 0.86, "mummy": 0.90, "papa": 0.96, "dadi": 0.80, "sharma": 0.92, "guddu": 1.02}
BG_FILES = {"bedroom": "bedroom", "living": "living", "kitchen": "kitchen"}

slug = sys.argv[1]
TL = json.load(open(os.path.join(ROOT, "build", slug, "timeline.json")))
LONG = TL["meta"].get("format") == "long"
W, H = (1920, 1080) if LONG else (1080, 1920)
U = min(W, H) / 1080.0                   # text/effect unit
EV, SC, DUR = TL["events"], TL["scenes"], TL["duration"]

# ------------------------------------------------------------------ lip-sync envelope
_sr, _d = wavfile.read(os.path.join(ROOT, "build", slug, "dlg.wav")); _d = _d.astype(np.float32) / 32768
_hop = _sr // FPS
ENV = np.array([np.sqrt(np.mean(_d[i * _hop:(i + 1) * _hop] ** 2)) if i * _hop < len(_d) else 0 for i in range(int(DUR * FPS) + 2)], np.float32)
for e in EV:
    if e["kind"] == "line":
        a, b = int(e["start"] * FPS), int(e["end"] * FPS) + 1
        e["_max"] = float(ENV[a:b].max()) + 1e-6

def mouth_level(e, t):
    if e is None or e["kind"] != "line" or not (e["start"] <= t <= e["end"] + 0.04): return 0
    fi = int(round(t * FPS)); best = 0
    tags = e["tags"].lower(); loud = any(k in tags for k in ("scream", "shout", "panick"))
    for k in range(4):                                   # 4-frame max-hold so mouths don't flicker shut mid-word
        j = max(0, fi - k); v = ENV[min(j, len(ENV) - 1)] / e["_max"]
        lv = 0 if v < 0.14 else 1 if v < 0.42 else 2 if v < 0.75 else 3
        if not loud: lv = min(lv, 2)
        if "whisper" in tags: lv = min(lv, 1)
        best = max(best, lv)
    return best

# ------------------------------------------------------------------ sprites + mouths
@functools.lru_cache(maxsize=None)
def sprite(name):
    return np.array(Image.open(os.path.join(ROOT, "cut", name + ".png")).convert("RGBA"))

def has(name): return os.path.exists(os.path.join(ROOT, "cut", name + ".png"))

def stretch_mouth(arr, p, s):
    if abs(s - 1) < 0.02 or not p.get("m"): return arr
    mx, my = p["m"]; rx, ry = int(p["mw"] * 0.75), int(p.get("mh", p["mw"] * 0.7) * 0.85)
    x0, y0, x1, y1 = max(0, mx - rx), max(0, my - ry), min(arr.shape[1], mx + rx), min(arr.shape[0], my + ry)
    patch = arr[y0:y1, x0:x1]; hh, ww = patch.shape[:2]
    if hh < 4 or ww < 4: return arr
    top = int(hh * 0.25)
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    srcy = np.where(yy > top, top + (yy - top) / s, yy)
    m = (((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2)
    srcy = yy + (srcy - yy) * np.clip(1.4 - m, 0, 1)
    out = cv2.remap(patch, xx, srcy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = arr.copy(); a[y0:y1, x0:x1] = out; return a

def blink(arr, p):
    if not p.get("eyes"): return arr
    a = arr.copy(); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for (ex, ey) in p["eyes"]:
        r = p["er"]; sx, sy = ex, min(a.shape[0] - 1, ey + int(r * 2.2))
        skin = tuple(int(v) for v in a[sy, sx, :3]) + (255,)
        d.ellipse((ex - r * 1.25, ey - r * 1.05, ex + r * 1.25, ey + r * 1.05), fill=skin)
        d.arc((ex - r * 1.1, ey - r * 0.9, ex + r * 1.1, ey + r * 0.6), 20, 160, fill=(50, 30, 25, 255), width=max(3, r // 5))
    return np.array(im)

def char_img(name, mouth, do_blink):
    p = POSES.get(name, {}); a = sprite(name)
    if mouth > 0:
        if p.get("open"): a = stretch_mouth(a, p, [1.0, 0.80, 0.95, 1.12][mouth])
        elif has(name + "_open"): a = stretch_mouth(sprite(name + "_open"), dict(p, mh=p.get("mw", 60) * 0.7), [1.0, 0.80, 0.94, 1.06][mouth])
    if do_blink: a = blink(a, p)
    return a

def deform(a, t, breathe=1.0, bob=0.0, sway=0.0, sq=1.0):
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = 1 - yy / h
    sy = (1 + 0.012 * math.sin(t * 2.4) * breathe) * sq
    srcy = h - (h - yy) / sy - bob * k ** 2
    srcx = xx - sway * k ** 1.6
    if abs(sq - 1) > 0.01: srcx = w / 2 + (srcx - w / 2) * (sq ** 0.5)
    return cv2.remap(a, srcx.astype(np.float32), srcy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def place(f, a, cx, by, height, angle=0.0, alpha=1.0):
    s = height / a.shape[0]
    M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0]), angle, s)
    M[0, 2] += cx - a.shape[1] / 2; M[1, 2] += by - a.shape[0]
    # warp only the bounding box region for speed
    x0 = int(max(0, cx - a.shape[1] * s / 2 - 40)); x1 = int(min(W, cx + a.shape[1] * s / 2 + 40))
    y0 = int(max(0, by - height - 40)); y1 = int(min(H, by + 40))
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] -= x0; M[1, 2] -= y0
    wa = cv2.warpAffine(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    al = wa[..., 3:4].astype(np.float32) / 255 * alpha
    reg = f[y0:y1, x0:x1]; reg *= (1 - al); reg += wa[..., :3].astype(np.float32) * al

def po(f, im, x, y):
    arr = np.asarray(im); h, w = arr.shape[:2]
    x0, y0 = int(x), int(y); x1, y1 = min(W, x0 + w), min(H, y0 + h)
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H: return
    sx, sy = max(0, -x0), max(0, -y0); x0, y0 = max(0, x0), max(0, y0)
    a = arr[sy:sy + y1 - y0, sx:sx + x1 - x0, 3:4].astype(np.float32) / 255
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + arr[sy:sy + y1 - y0, sx:sx + x1 - x0, :3] * a

# ------------------------------------------------------------------ text
def font(size):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_name("ExtraBold")
    except Exception: pass
    return f

@functools.lru_cache(maxsize=None)
def text_img(text, size, fill=(255, 255, 255), stroke=9, maxw=None):
    f = font(size); lines = [text]
    if maxw:
        words, lines, cur = text.split(), [], ""
        for wd in words:
            if cur and f.getlength(cur + " " + wd) > maxw: lines.append(cur); cur = wd
            else: cur = (cur + " " + wd).strip()
        lines.append(cur)
    boxes = [f.getbbox(l, stroke_width=stroke) for l in lines]
    lh = int(size * 1.15); w = max(b[2] - b[0] for b in boxes) + 16
    im = Image.new("RGBA", (w, lh * len(lines) + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (l, b) in enumerate(zip(lines, boxes)):
        d.text(((w - (b[2] - b[0])) / 2 - b[0], 8 + i * lh - b[1] + (lh - (b[3] - b[1])) / 2 - 4), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK)
    return np.array(im)

def put_text(f, s, size, col, cx, y, rot=0, scale=1.0, maxw=None):
    im = text_img(s, int(size * U), col, int(9 * U), int(maxw * U) if maxw else None)
    if scale != 1 or rot:
        pim = Image.fromarray(im)
        pim = pim.resize((max(1, int(pim.width * scale)), max(1, int(pim.height * scale))), Image.BICUBIC)
        if rot: pim = pim.rotate(rot, expand=True, resample=Image.BICUBIC)
        im = np.array(pim)
    if im.shape[1] > W * 0.94:          # never let big words run off the frame
        k = W * 0.94 / im.shape[1]; pim = Image.fromarray(im); im = np.array(pim.resize((int(pim.width * k), int(pim.height * k)), Image.BICUBIC))
    po(f, im, max(0, cx - im.shape[1] / 2), y)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(u, d=0.22): x = max(0, min(1, u / d)); return 1 + 0.15 * math.sin(x * math.pi) * (1 - x) if u < d else 1.0

# ------------------------------------------------------------------ backgrounds
@functools.lru_cache(maxsize=None)
def bg_img(name, blur=False):
    p = os.path.join(ROOT, "bg", BG_FILES.get(name, name) + ("_wide" if LONG else "") + ".png")
    if not os.path.exists(p): p = os.path.join(ROOT, "bg", BG_FILES.get(name, name) + ".png")   # fallback: crop the portrait one
    if not os.path.exists(p): p = os.path.join(ROOT, "bg", "living.png")
    im = Image.open(p).convert("RGB")
    sc = max(W / im.width, H / im.height); im = im.resize((int(im.width * sc + 0.5), int(im.height * sc + 0.5)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    a = np.array(im.crop((x0, y0, x0 + W, y0 + H))).astype(np.float32)
    if blur:
        s = cv2.resize(a, (W // 4, H // 4)); s = cv2.GaussianBlur(s, (0, 0), 3.2); a = cv2.resize(s, (W, H)) * 0.9
    return a

@functools.lru_cache(maxsize=None)
def studio_bg(name):
    a = bg_img(name, True) * 0.5 + np.array([70, 34, 100], np.float32) * 0.5
    return a

@functools.lru_cache(maxsize=None)
def speed_bg(variant=0):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    cx, cy = W // 2, int(H * 0.38); R = 3000
    cols = [((230, 50, 40), (255, 150, 30)), ((40, 90, 220), (90, 170, 255)), ((150, 40, 200), (255, 90, 170))][variant % 3]
    for k in range(48):
        a = k / 48 * 2 * math.pi; a2 = a + math.pi / 48
        d.polygon([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R), (cx + math.cos(a2) * R, cy + math.sin(a2) * R)], fill=cols[k % 2])
    return np.array(im).astype(np.float32)

@functools.lru_cache(maxsize=None)
def grad_bg(top, bot):
    y = np.linspace(0, 1, H)[:, None, None]
    return (np.array(top, np.float32) * (1 - y) + np.array(bot, np.float32) * y) * np.ones((1, W, 1), np.float32)

# Poses that are drawn INTO a background variant (character lying in bed etc.) instead of as a standing cut-out.
# bg = background with the character painted in (Gemini edit), "<bg>_open" = same with the mouth open; face = face centre in bg pixels
IN_BG = {"bablu_sleep": dict(base="bedroom", bg="bedroom_sleep", face=(0, 0))}
_ib = os.path.join(os.path.dirname(__file__), "in_bg.json")
if os.path.exists(_ib): IN_BG.update(json.load(open(_ib)))

def bg_point(name, bx, by):
    p = os.path.join(ROOT, "bg", name + ".png"); iw, ih = Image.open(p).size
    sc = max(W / iw, H / ih); return bx * sc - (iw * sc - W) / 2, by * sc - (ih * sc - H) / 2

def zzz(f, x, y, t):
    for k in range(3):
        ph = (t * 0.7 + k / 3) % 1.0
        put_text(f, "Z", int((60 + 50 * ph) * (1 if not LONG else 1.2)), (255, 255, 255), x + 60 * U * ph + 40 * U * k, y - 220 * U * ph, -12, 1.0)

HEAD_MARGIN = 0.04   # fraction of H: a character's head top never goes above this after any zoom

def cam_safe(f, z, fx, fy, t, shake=0.0, drift=1.0, top=None):
    """Zoom about (fx, fy) like cam(), but never cut the head: slide the picture down (up to its own top edge),
    and if that is not enough, zoom less. top = the head's y before the zoom."""
    dx = drift * 6 * U * math.sin(t * 0.9) + shake * math.sin(t * 91); dy = drift * 5 * U * math.sin(t * 1.3 + 1) + shake * math.cos(t * 73)
    tx, ty = fx - z * fx + dx, fy - z * fy + dy
    if top is not None:
        m = HEAD_MARGIN * H
        if z * top + ty < m: ty = min(m - z * top, 0.0)            # slide down, but never past the picture's top edge
        if z * top + ty < m and top > m:                           # still cut: zoom less
            z = max(1.0, min(z, (fy - m) / max(1.0, fy - top))); tx, ty = fx - z * fx + dx, min(fy - z * fy + dy, 0.0)
            if z * top + ty < m: ty = min(m - z * top, 0.0)
    if abs(z - 1) < 1e-3 and abs(tx) < 0.5 and abs(ty) < 0.5: return f
    return cv2.warpAffine(f, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

def cam(f, z, fx, fy, t, shake=0.0, drift=1.0):
    dx = drift * 6 * U * math.sin(t * 0.9) + shake * math.sin(t * 91); dy = drift * 5 * U * math.sin(t * 1.3 + 1) + shake * math.cos(t * 73)
    if abs(z - 1) < 1e-3 and abs(dx) < 0.5 and abs(dy) < 0.5: return f
    M = np.float32([[z, 0, fx - z * fx + dx], [0, z, fy - z * fy + dy]])   # zoom about the focus point
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)

# ------------------------------------------------------------------ effects
def burst(f, cx, cy, r, col=(255, 240, 80)):
    n = 14; pts = []
    for k in range(n * 2):
        a = k / (n * 2) * 2 * math.pi; rr = r if k % 2 == 0 else r * 0.62
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(im).polygon(pts, fill=col + (255,), outline=INK + (255,), width=int(8 * U))
    po(f, np.array(im), 0, 0)

def star(size, col=(255, 230, 60)):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size / 2
    d.polygon([(c + math.cos(-math.pi / 2 + j * math.pi / 5) * (c * .92 if j % 2 == 0 else c * .38), c + math.sin(-math.pi / 2 + j * math.pi / 5) * (c * .92 if j % 2 == 0 else c * .38)) for j in range(10)], fill=col, outline=INK, width=max(2, size // 16))
    return np.array(im)

def sparkles(f, cx, cy, spread, t):
    for k in range(7):
        ph = k * 1.7; s = 0.5 + 0.5 * math.sin(t * 7 + ph)
        if s < 0.2: continue
        sz = int((30 + 40 * s) * U)
        x = cx + math.cos(ph * 2.3) * spread * (0.6 + 0.4 * math.sin(ph)); y = cy + math.sin(ph * 1.9) * spread * 0.8
        po(f, star(sz, (255, 255, 200)), x - sz / 2, y - sz / 2)

def splash(f, u):
    if u > 0.9: return
    f += np.array([40, 90, 160], np.float32) * 0.25 * (1 - u / 0.9)
    rng = np.random.default_rng(7)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(70):
        x = rng.uniform(0, W); y0 = rng.uniform(-H * 0.6, H * 0.4); sp = rng.uniform(1.4, 2.4) * H
        y = y0 + sp * u; r = rng.uniform(8, 22) * U
        d.ellipse((x - r * .6, y - r, x + r * .6, y + r), fill=(150, 210, 255, 220), outline=(40, 90, 160, 255), width=max(2, int(3 * U)))
    po(f, np.array(im), 0, 0)

def bubble(f, text, u, cx, cy):
    s = pop(u, 0.3) * min(1, u / 0.12 + 0.01)
    if s <= 0.02: return
    tw = text_img(text, int((64 if not LONG else 84) * U), INK, 0, None); bw, bh = int((tw.shape[1] + 120 * U) * s), int((tw.shape[0] + 110 * U) * s)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), fill=(255, 255, 255, 245), outline=INK + (255,), width=int(7 * U))
    for k, r in enumerate([34, 24, 15]):
        x, y = cx - bw * 0.15 - k * 40 * U, cy + bh / 2 + (30 + k * 46) * U; r = r * U * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 245), outline=INK + (255,), width=int(6 * U))
    po(f, np.array(im), 0, 0)
    if s > 0.6: po(f, tw, cx - tw.shape[1] / 2, cy - tw.shape[0] / 2)

def phone_tag(f, who, u):
    put_text(f, f"{who.title()} (फ़ोन पर)", 64 if not LONG else 80, (120, 255, 200), W / 2, int(H * 0.06), -3, pop(u))

# ------------------------------------------------------------------ cast state per event
STATE = []
cur = {}
for e in EV:
    sc = SC[e["scene"]] if e["scene"] >= 0 else {"cast": {}}
    if e is EV[0] or (STATE and STATE[-1][0] != e["scene"]):
        cur = {k: v["pose"] for k, v in sc["cast"].items()}
    if e["kind"] == "line" and e.get("pose"):
        c = e["who"].lower()
        if c != "mittar": cur[c] = e["pose"]
    STATE.append((e["scene"], dict(cur)))
MITTAR_POSE = []
mp = "mittar_talk"
for e in EV:
    if e["kind"] == "line" and e["who"] == "MITTAR" and e.get("pose"): mp = e["pose"]
    MITTAR_POSE.append(mp)

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2, 0, 1))[..., None].astype(np.float32)
del _yy, _xx

def event_at(t):
    lo = 0
    for i, e in enumerate(EV):
        if e["start"] <= t: lo = i
        else: break
    return lo

def blinking(t, ph): return ((t + ph) % 3.7) < 0.11

PH = {"mittar": 0.3, "bablu": 1.1, "mummy": 2.0, "papa": 0.7, "dadi": 1.6, "sharma": 2.6}

# ------------------------------------------------------------------ shots
def wide(f, i, t, speaker=None, mouth=0, fxs=None):
    scn, poses = STATE[i]
    cast = SC[scn]["cast"] if scn >= 0 else {}
    floor = H * 0.965
    hbase = H * (0.80 if LONG else 0.54)
    for c in sorted(cast, key=lambda c: cast[c]["x"]):
        x = W * (0.12 + 0.76 * cast[c]["x"]) if LONG else W * (0.06 + 0.88 * cast[c]["x"])
        name = poses.get(c, cast[c]["pose"])
        if name in IN_BG: continue                     # painted into the background variant
        talking = c == speaker
        a = char_img(name, mouth if talking else 0, blinking(t, PH.get(c, 0)))
        a = deform(a, t + PH.get(c, 0), bob=(5 * math.sin(t * 9) if talking and mouth else 0), sway=3 * math.sin(t * 1.3 + PH.get(c, 0)))
        place(f, a, x, floor, hbase * REL.get(c, 0.9))

def close(f, c, name, t, mouth, u, e):
    ch = REL.get(c, 0.9) ** 0.35
    if LONG: hh, by, cx = H * 1.30 * ch, H * 1.42, W * 0.5
    else: hh, by, cx = H * 1.06 * ch, H * 1.19, W * 0.5
    sq = 1.0
    if e and e["fx"].get("burst") and u < 0.3: sq = 1 + 0.06 * math.sin(min(1, u / 0.3) * math.pi)
    a = char_img(name, mouth, blinking(t, PH.get(c, 0)))
    a = deform(a, t + PH.get(c, 0), bob=(7 * math.sin(t * 8.5) if mouth else 0), sway=6 * math.sin(t * 1.2 + PH.get(c, 0)), sq=sq)
    place(f, a, cx, by, hh)
    return hh, by

def emotion(f, c, name, hh, by, e, u, t, mouth):
    """Cry -> tears streaming from the eyes; laugh -> bouncing HA HA. Driven by the line's emotion tags."""
    if not e or e["kind"] != "line": return
    tg = e["tags"].lower(); p = POSES.get(name, {}); a = sprite(name); s = hh / a.shape[0]
    X = lambda px: W * 0.5 + (px - a.shape[1] / 2) * s
    Y = lambda py: by - hh + py * s
    if any(k in tg for k in ("cry", "sob")):
        if p.get("eyes"): eyes = [(X(ex), Y(ey + p.get("er", 10))) for ex, ey in p["eyes"]]
        else:
            mx, my = p.get("m", (a.shape[1] / 2, a.shape[0] * 0.2)); mw = p.get("mw", 60)
            eyes = [(X(mx - mw * 0.8), Y(my - mw * 1.0)), (X(mx + mw * 0.8), Y(my - mw * 1.0))]
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for j, (ex, ey) in enumerate(eyes):
            side = -1 if j == 0 else 1
            for k in range(9):                       # a fountain of tears arcing out to each side
                ph = (t * 1.6 + k / 9) % 1.0
                x = ex + side * (40 + 260 * ph) * U; y = ey - 30 * U * math.sin(ph * math.pi) + 420 * U * ph * ph
                r = (10 + 8 * (1 - ph)) * U
                d.ellipse((x - r * 0.7, y - r, x + r * 0.7, y + r), fill=(140, 205, 255, 230), outline=(40, 100, 180, 255), width=max(2, int(3 * U)))
        po(f, np.array(im), 0, 0)
    elif any(k in tg for k in ("laugh",)) and mouth > 0:
        for k, (dx, rot) in enumerate([(-0.30, 10), (0.30, -10)]):
            bounce = abs(math.sin(t * 7 + k)) * 30 * U
            put_text(f, "HA HA", 80, (255, 240, 120), W * (0.5 + dx), Y(p.get("m", (0, a.shape[0] * 0.2))[1]) - 220 * U - bounce, rot, 1.0)

def face_y(name, hh, by):
    p = POSES.get(name, {}); a = sprite(name)
    my = p.get("m", (0, a.shape[0] * 0.2))[1]
    return by - hh + my / a.shape[0] * hh

SERIAL_HITS = (0.0, 0.32, 0.64)          # Indian TV-serial triple zoom, synced to the tvserial_sting SFX
def serial_zoom(u):
    k = sum(1 for h in SERIAL_HITS if u >= h)
    if k == 0: return 1.0, None
    h = SERIAL_HITS[k - 1]; s = min(1, (u - h) / 0.06)
    z = 1.0 + 0.16 * (k - 1) + 0.16 * s
    col = [(255, 40, 40), (40, 120, 255), (255, 220, 40)][k - 1] if u - h < 0.09 else None
    return z, col

def serial_fx(f, u, fxp, fyp, t, top=None):
    z, col = serial_zoom(u)
    f = cam_safe(f, z, fxp, fyp, t, 10 * U if col else 0, 0, top)
    if col is not None: f = f * 0.72 + np.array(col, np.float32) * 0.28
    if u < 1.2:   # dramatic vignette
        f = f * VIG
    return f


OUTRO_CAST = [("sharma", "sharma_haww"), ("papa", "papa_angry"), ("mummy", "mummy_chappal"), ("mittar", "mittar_laugh"), ("bablu", "bablu_happy"), ("dadi", "dadi_savage")]
_outro_ev = [k for k, e in enumerate(EV) if e["fx"].get("outro_std")]
OUTRO_T0 = EV[_outro_ev[0]]["start"] if _outro_ev else 1e9
OUTRO_BTN = {"BABLU": 0, "MUMMY": 1, "PAPA": 3, "SHARMA": 2}     # which button pops on whose line

def button(f, label, x, y, col, u, icon=None):
    s = pop(u, 0.25) * min(1, u / 0.1 + 0.05)
    if s < 0.05: return
    k = 1.45 if not LONG else 1.35
    fsz = int(64 * k * U * s); fo = font(max(8, fsz)); tw = fo.getlength(label)
    bw, bh = tw + 70 * k * U * s + (60 * k * U * s if icon else 0), 108 * k * U * s
    im = Image.new("RGBA", (int(bw + 20), int(bh + 20)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + bw, 10 + bh), int(bh / 2), fill=col + (255,), outline=INK + (255,), width=max(3, int(7 * U * s)))
    tx = 10 + 35 * U * s
    if icon == "bell":
        cx, cy, r = tx + 22 * k * U * s, 10 + bh / 2, 24 * k * U * s
        d.pieslice((cx - r, cy - r * 1.1, cx + r, cy + r * 0.9), 180, 360, fill="white"); d.rectangle((cx - r, cy - r * 0.1, cx + r, cy + r * 0.5), fill="white")
        d.ellipse((cx - 7 * U * s, cy + r * 0.5, cx + 7 * U * s, cy + r * 0.5 + 14 * U * s), fill="white"); tx += 60 * U * s
    d.text((tx + (40 * (k - 1) * U * s if icon else 0), 10 + bh / 2), label, font=fo, fill="white", anchor="lm", stroke_width=max(2, int(4 * U * s)), stroke_fill=INK)
    po(f, np.array(im), x - im.width / 2, y - im.height / 2)

def confetti(f, u):
    rng = np.random.default_rng(3); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cols = [(255, 80, 80), (80, 180, 255), (255, 220, 60), (120, 230, 120), (220, 120, 255)]
    for k in range(90):
        x = rng.uniform(0, W) + 40 * U * math.sin(u * 3 + k); y = rng.uniform(-H, 0) + u * H * rng.uniform(0.35, 0.7)
        if y < -20 or y > H: continue
        a = u * 6 + k; w, h = 14 * U, 26 * U * abs(math.cos(a))
        d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=cols[k % 5] + (255,))
    po(f, np.array(im), 0, 0)

def outro_std(i, t):
    e = EV[i]; u0 = t - OUTRO_T0
    f = grad_bg((255, 196, 60), (245, 110, 60)).copy()
    speaker = e["who"] if e["kind"] == "line" else None
    # portrait: two rows (back: Sharma, Mittar, Papa; front: Mummy, Bablu, Dadi); landscape: one row
    if LONG:
        layout = [(c, pn, W * (0.10 + 0.80 * k / 5), H * 0.99, H * 0.70) for k, (c, pn) in enumerate(OUTRO_CAST)]
    else:
        L = dict(OUTRO_CAST)
        layout = [("sharma", L["sharma"], W * 0.20, H * 0.80, H * 0.44), ("mittar", L["mittar"], W * 0.50, H * 0.78, H * 0.46),
                  ("papa", L["papa"], W * 0.80, H * 0.80, H * 0.44), ("mummy", L["mummy"], W * 0.20, H * 1.02, H * 0.44),
                  ("bablu", L["bablu"], W * 0.52, H * 1.03, H * 0.44), ("dadi", L["dadi"], W * 0.82, H * 1.02, H * 0.44)]
    for k, (c, pn, x, by0, hb) in enumerate(layout):
        appear = max(0.0, u0 - 0.06 * k)
        if appear <= 0: continue
        talking = speaker and speaker.lower() == c
        m = mouth_level(e, t) if talking else 0
        a = deform(char_img(pn, m, blinking(t, PH.get(c, 0))), t + k, bob=(8 * math.sin(t * 9) if m else 0), sway=4 * math.sin(t * 1.5 + k))
        hh = hb * REL.get(c, 0.9) * (pop(appear, 0.3) if appear < 0.3 else 1) * (1.10 if talking else 1.0)
        jump = (40 * U * abs(math.sin((t - e["start"]) * 6)) if talking else 0)
        place(f, a, x, by0 - jump, hh)
    put_text(f, "MODE MITTAR", int(150 * (1 + 0.03 * math.sin(u0 * 5))), (255, 255, 255), W / 2, H * (0.05 if not LONG else 0.04))
    # buttons pop in as each character says their line
    starts = {}
    for k in _outro_ev:
        ev = EV[k]
        if ev["kind"] == "line" and ev["who"] in OUTRO_BTN and ev["who"] not in starts: starts[ev["who"]] = ev["start"]
    by = H * (0.17 if not LONG else 0.27)
    specs = [("LIKE", (60, 130, 240), None), ("SHARE", (40, 170, 90), None), ("SUBSCRIBE", (225, 30, 40), None), ("", (225, 30, 40), "bell")]
    slots = [(W * 0.27, by), (W * 0.70, by), (W * 0.31, by + 190 * U), (W * 0.82, by + 190 * U)] if not LONG else [(W * 0.20, by), (W * 0.40, by), (W * 0.63, by), (W * 0.84, by)]
    who_for = {0: "BABLU", 1: "MUMMY", 2: "SHARMA", 3: "PAPA"}
    for b in range(4):
        st = starts.get(who_for[b])
        if st is None or t < st: continue
        lab, col, ic = specs[b]
        if ic == "bell": lab = "BELL"
        button(f, lab, slots[b][0], slots[b][1], col, t - st, ic)
    confetti(f, u0)
    if u0 < 0.25: f = f * (0.5 + 2 * u0)
    return f

def frame(t):
    i = event_at(t); e = EV[i]; u = t - e["start"]
    fx = e["fx"]; scn = e["scene"]
    bgname = SC[scn]["bg"] if scn >= 0 else "bedroom"
    sleeper = None
    for c, pn in (STATE[i][1].items() if scn >= 0 else []):
        if pn in IN_BG and IN_BG[pn]["base"] == bgname: sleeper = (c, pn)
    sh = 0.0
    if fx.get("shake") and u < 0.7: sh = 24 * U * (1 - u / 0.7)
    # ---- standard outro: all characters + like / share / subscribe ----
    if fx.get("outro_std"):
        return outro_std(i, t)
    # ---- old single outro ----
    if fx.get("outro"):
        f = grad_bg((255, 200, 60), (250, 120, 60)).copy()
        trio = [("mittar_laugh", 0.25, 1.0, "mittar"), ("bablu_happy" if has("bablu_happy") else "bablu_shock", 0.5, 0.86, "bablu"), ("mummy_smug", 0.75, 0.9, "mummy")]
        for k, (n, x, r, c) in enumerate(trio):
            m = mouth_level(e, t) if c == "mittar" else 0
            a = deform(char_img(n, m, False), t + k)
            hh = H * (0.62 if LONG else 0.40) * r * (pop(u - k * 0.15, 0.3) if u > k * 0.15 else 0.01)
            place(f, a, W * x, H * 0.97 - 20 * U * abs(math.sin(t * 3 + k)), hh)
        put_text(f, "MODE MITTAR", int(150 * (1 + 0.04 * math.sin(u * 6))), (255, 255, 255), W / 2, H * 0.08)
        put_text(f, "LIKE • SUBSCRIBE • SHARE", 70, (255, 240, 120), W / 2, H * 0.08 + 190 * U)
        if u < 0.4: f *= (0.4 + 1.5 * u)
        return f
    # ---- full-screen card ----
    if fx.get("card"):
        f = grad_bg((22, 18, 48), (60, 22, 70)).copy()
        put_text(f, fx["card"], 230, (255, 214, 64), W / 2, H * (0.36 if not LONG else 0.30), -3, pop(u, 0.3), maxw=(950 if not LONG else 1600))
        return cam(f, 1.0 + 0.04 * ease(u / 1.5), W / 2, H / 2, t, sh, 0)
    speaker = e["who"].lower() if e["kind"] == "line" else None
    mouth = mouth_level(e, t)
    if sleeper:
        bgname = IN_BG[sleeper[1]]["bg"] + ("_open" if speaker == sleeper[0] and mouth > 0 and os.path.exists(os.path.join(ROOT, "bg", IN_BG[sleeper[1]]["bg"] + "_open.png")) else "")
        if speaker == sleeper[0] and not (fx.get("wide") or fx.get("vo") or fx.get("phone")):
            f = bg_img(bgname).copy()
            fxp, fyp = bg_point(IN_BG[sleeper[1]]["bg"], *IN_BG[sleeper[1]]["face"])
            z = (2.3 if not LONG else 2.0) + 0.04 * math.sin(t * 1.8)       # close-up on the face in bed, slow breathing
            tx, ty = W / 2, H * 0.45
            z = max(z, W / 2 / max(1, fxp), (W / 2) / max(1, W - fxp))   # never show beyond the picture edge
            M = np.float32([[z, 0, tx - z * fxp + sh * math.sin(t * 91)], [0, z, ty - z * fyp]])
            f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
            fxp, fyp = tx, ty
            if fx.get("bubble"): bubble(f, fx["bubble"], u, W * (0.62 if not LONG else 0.72), H * (0.16 if not LONG else 0.25))
            elif mouth == 0: zzz(f, fxp + 120 * U, fyp - 80 * U, t)
            if fx.get("text"): put_text(f, fx["text"], 150, (255, 214, 64), W / 2, H * 0.07, -5, pop(u))
            return f
    # ---- narrator in the studio ----
    if speaker == "mittar" and not fx.get("vo"):
        f = studio_bg(bgname).copy()
        name = MITTAR_POSE[i]
        a = deform(char_img(name, mouth, blinking(t, 0.3)), t, bob=6 * math.sin(t * 3.1) * (1 if mouth else 0.3), sway=8 * math.sin(t * 1.2))
        if LONG: place(f, a, W * 0.30, H * 1.36, H * 1.22 * (pop(u) if u < 0.25 else 1))
        else: place(f, a, W / 2, H * 1.12, H * 0.96 * (pop(u) if u < 0.25 else 1))
        if fx.get("text"):
            if LONG: put_text(f, fx["text"], 230, (255, 214, 64), W * 0.70, H * 0.32, -5, pop(u))
            else: put_text(f, fx["text"], 150, (255, 214, 64), W / 2, H * 0.10, -5, pop(u))
        if fx.get("burst") and u < 0.5: pass
        return cam(f, 1.02 + 0.03 * ease(u / 3), W / 2, H / 2, t, sh)
    # ---- phone: show the listener ----
    if fx.get("phone"):
        lst = fx.get("listener", "bablu"); lc, _, lp = lst.partition(":")
        name = lp or STATE[i][1].get(lc, lc + "_lazy")
        f = bg_img(bgname, True).copy()
        close(f, lc, name, t, 0, u, e)
        phone_tag(f, speaker, u)
        return cam(f, 1.0 + 0.04 * ease(u / 3), W / 2, H * 0.45, t, sh)
    # ---- wide / vo / beat ----
    if fx.get("wide") or fx.get("vo") or e["kind"] == "beat":
        f = bg_img(bgname).copy()
        wide(f, i, t, speaker if speaker != "mittar" else None, mouth, fx)
        if fx.get("splash"): splash(f, u)
        if fx.get("sparkle"): sparkles(f, W / 2, H * 0.45, W * 0.35, t)
        if fx.get("bubble"): bubble(f, fx["bubble"], u, W * 0.62, H * 0.18)
        z = 1.0; fxp, fyp = W / 2, H * 0.6
        if fx.get("serial") and speaker and speaker in SC[scn]["cast"]:
            cx = SC[scn]["cast"][speaker]["x"]; fxp = W * ((0.12 + 0.76 * cx) if LONG else (0.06 + 0.88 * cx)); fyp = H * 0.55
            f = serial_fx(f, u, fxp, fyp, t, H * 0.965 - H * (0.80 if LONG else 0.54) * REL.get(speaker, 0.9))
        else:
            if fx.get("vo"): z = 1.0 + 0.05 * ease(u / 4.0)
            if fx.get("zoom"): z = 1.0 + 0.30 * ease(u / 1.2)
            f = cam(f, z, fxp, fyp, t, sh)
        if fx.get("text"): put_text(f, fx["text"], 150, (255, 214, 64), W / 2, H * 0.08, -5, pop(u))
        return f
    # ---- close-up on the speaker ----
    name = STATE[i][1].get(speaker, e.get("pose") or speaker + "_neutral")
    punch = fx.get("burst") or fx.get("speed")
    f = speed_bg(hash(e["id"]) % 3).copy() if punch else bg_img(bgname, True).copy()
    if fx.get("burst") and u < 0.5:
        burst(f, W / 2, H * (0.30 if not LONG else 0.40), (560 if not LONG else 480) * U * ease(u / 0.12))
    hh, by = close(f, speaker, name, t, mouth, u, e)
    fy = face_y(name, hh, by)
    if fx.get("splash"): splash(f, u)
    if fx.get("sparkle"): sparkles(f, W / 2, fy, W * 0.32, t)
    if fx.get("bubble"): bubble(f, fx["bubble"], u, W * (0.64 if not LONG else 0.75), H * (0.13 if not LONG else 0.25))
    top = by - hh
    emotion(f, speaker, name, hh, by, e, u, t, mouth)
    if fx.get("serial"): f = serial_fx(f, u, W / 2, fy, t, top)
    else:
        z = 1.0 + 0.035 * ease(u / 3.0)
        if fx.get("zoom"): z = 1.0 + 0.22 * ease(u / 1.0)
        f = cam_safe(f, z, W / 2, fy if fx.get("zoom") else H * 0.5, t, sh, 1.0, top)
    if fx.get("text"): put_text(f, fx["text"], 150, (255, 214, 64), W / 2, H * 0.07, -5, pop(u))   # text drawn after the camera so it never zooms off-frame
    return f

def render(out):
    n = int(DUR * FPS)
    audio = os.path.join(ROOT, "build", slug, "mix.wav")
    wm = os.path.join(ROOT, "branding", "watermark_long.png" if LONG else "watermark_short.png")   # channel watermark (house format)
    pos = "W-w-34:H-h-28" if LONG else "24:18"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-i", wm, "-filter_complex", f"[0:v][2:v]overlay={pos}[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(np.clip(frame(k / FPS), 0, 255).astype(np.uint8).tobytes())
        if k % 240 == 0: print(slug, k, "/", n, flush=True)
    p.stdin.close(); p.wait(); print("done", out)

if __name__ == "__main__":
    if sys.argv[2] == "still":
        ts = [float(x) for x in sys.argv[3].split(",")]
        tw = 270 if not LONG else 480; th = 480 if not LONG else 270
        tiles = [Image.fromarray(np.clip(frame(t), 0, 255).astype("uint8")).resize((tw, th)) for t in ts]
        cols = min(len(ts), 8 if not LONG else 4); rows = (len(ts) + cols - 1) // cols
        c = Image.new("RGB", (tw * cols, th * rows)); [c.paste(im, ((k % cols) * tw, (k // cols) * th)) for k, im in enumerate(tiles)]
        c.save(sys.argv[4])
    else:
        render(sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "build", slug, slug + ".mp4"))
