"""Mode Mittar style B v2: rigged characters (head / torso / arms / legs move separately),
both characters in frame reacting to each other, walking, blinking, props in hands,
background life (fan, phone glow), continuous camera moves.  Same trial 02 audio.
"""
import math, functools, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import toon as T
from toon import W, H, FPS, INK, SS, font, text_img, pil_over, ease, LINES, active_line, mouth_at, draw_caption, shake_frame, zoom_frame, chappal_img, burst, vignette, anger_marks

def mix(a, b, k): return a + (b - a) * k
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return ease((t - a) / max(1e-6, b - a))

# ------------------------------------------------------------------ rig parts (drawn once, cached)
R = 150; RB = int(R * 0.7)
CLOTH = {"narrator": (40, 170, 160), "bablu": (210, 45, 50), "mummy": (40, 150, 90)}
PANTS = {"narrator": (50, 70, 120), "bablu": (55, 55, 70), "mummy": (40, 150, 90)}
SHOE = {"narrator": (240, 240, 240), "bablu": (230, 60, 60), "mummy": (200, 150, 90)}

def _rgba(size): im = Image.new("RGBA", size, (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

@functools.lru_cache(maxsize=None)
def torso_img(char):
    r = RB * SS; w = 7 * SS
    im, d = _rgba((int(2.6 * r), int(2.6 * r)))
    cx = im.width // 2; skin = T.SKIN[char]; col = CLOTH[char]
    d.rectangle((cx - int(.22 * r), 0, cx + int(.22 * r), int(.45 * r)), fill=skin, outline=INK, width=w)
    box = (cx - int(1.12 * r), int(.3 * r), cx + int(1.12 * r), int(2.5 * r))
    if char == "mummy":   # blouse + saree skirt start
        d.rounded_rectangle(box, radius=int(.5 * r), fill=col, outline=INK, width=w)
        d.polygon([(cx + int(.3 * r), box[1]), (cx + int(1.0 * r), box[1] + int(.2 * r)), (cx - int(.5 * r), box[3]), (cx - int(1.1 * r), box[3]), (cx - int(1.1 * r), box[3] - int(.6 * r))], fill=(230, 80, 140), outline=INK)
    else:
        d.rounded_rectangle(box, radius=int(.5 * r), fill=col, outline=INK, width=w)
        if char == "bablu":
            d.polygon([(cx - int(.35 * r), box[1]), (cx + int(.35 * r), box[1]), (cx + int(.25 * r), box[3]), (cx - int(.25 * r), box[3])], fill=(245, 245, 245), outline=INK)
        else:
            d.arc((cx - int(.5 * r), box[1] - int(.2 * r), cx + int(.5 * r), box[1] + int(.5 * r)), 0, 180, fill=INK, width=w)
            for sgn in (-1, 1):
                d.line((cx + sgn * int(.2 * r), box[1] + int(.3 * r), cx + sgn * int(.25 * r), box[1] + int(.9 * r)), fill=(240, 240, 240), width=int(w * 1.2))
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)

@functools.lru_cache(maxsize=None)
def arm_img(char, prop=None):
    """Arm hanging straight down from a pivot at top-centre. Returns (img, pivot)."""
    r = RB * SS; w = 7 * SS; L = int(1.35 * r); th = int(.42 * r)
    im, d = _rgba((int(1.6 * r), L + int(1.4 * r)))
    px, py = im.width // 2, int(.3 * r)
    sleeve = CLOTH[char] if char != "mummy" else T.SKIN[char]
    d.line((px, py, px, py + L), fill=INK, width=th + 2 * w); d.line((px, py, px, py + L), fill=sleeve, width=th)
    d.ellipse((px - th // 2 - w, py - th // 2 - w, px + th // 2 + w, py + th // 2 + w), fill=INK)
    d.ellipse((px - th // 2, py - th // 2, px + th // 2, py + th // 2), fill=sleeve)
    if char == "mummy":   # bangles
        for k in range(3): d.line((px - th // 2 - 4, py + L - int(.15 * r) - k * int(.09 * r), px + th // 2 + 4, py + L - int(.15 * r) - k * int(.09 * r)), fill=(240, 200, 40) if k % 2 == 0 else (220, 40, 80), width=int(w * 1.3))
    hy = py + L + int(.08 * r)
    if prop == "phone":
        d.rounded_rectangle((px - int(.3 * r), hy - int(.1 * r), px + int(.3 * r), hy + int(.9 * r)), radius=int(.08 * r), fill=(40, 40, 50), outline=INK, width=w)
        d.rounded_rectangle((px - int(.24 * r), hy - int(.04 * r), px + int(.24 * r), hy + int(.84 * r)), radius=int(.05 * r), fill=(140, 220, 255))
    if prop == "chappal":
        d.ellipse((px - int(.32 * r), hy - int(.1 * r), px + int(.32 * r), hy + int(.95 * r)), fill=(60, 120, 230), outline=INK, width=w)
    if prop == "watch":
        d.rounded_rectangle((px - th // 2 - 6, py + L - int(.32 * r), px + th // 2 + 6, py + L - int(.12 * r)), radius=6, fill=(250, 210, 60), outline=INK, width=w)
    d.ellipse((px - int(.21 * r), hy - int(.21 * r), px + int(.21 * r), hy + int(.21 * r)), fill=T.SKIN[char], outline=INK, width=w)
    out = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    return out, (px // SS, py // SS)

@functools.lru_cache(maxsize=None)
def leg_img(char):
    r = RB * SS; w = 7 * SS; L = int(1.25 * r); th = int(.5 * r)
    im, d = _rgba((int(1.6 * r), L + int(.9 * r)))
    px, py = im.width // 2, int(.25 * r)
    d.line((px, py, px, py + L), fill=INK, width=th + 2 * w); d.line((px, py, px, py + L), fill=PANTS[char], width=th)
    d.rounded_rectangle((px - int(.32 * r), py + L - int(.05 * r), px + int(.5 * r), py + L + int(.3 * r)), radius=int(.15 * r), fill=SHOE[char], outline=INK, width=w)
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS), (px // SS, py // SS)

@functools.lru_cache(maxsize=None)
def skirt_img():
    r = RB * SS; w = 7 * SS
    im, d = _rgba((int(2.8 * r), int(1.9 * r)))
    cx = im.width // 2
    d.polygon([(cx - int(1.05 * r), 0), (cx + int(1.05 * r), 0), (cx + int(1.3 * r), int(1.6 * r)), (cx - int(1.3 * r), int(1.6 * r))], fill=(40, 150, 90), outline=INK)
    d.line((cx - int(1.3 * r), int(1.45 * r), cx + int(1.3 * r), int(1.45 * r)), fill=(230, 80, 140), width=int(.18 * r))
    for sgn in (-1, 1): d.ellipse((cx + sgn * int(.5 * r) - int(.3 * r), int(1.55 * r), cx + sgn * int(.5 * r) + int(.35 * r), int(1.85 * r)), fill=SHOE["mummy"], outline=INK, width=w)
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)

@functools.lru_cache(maxsize=None)
def head_img(char, expr, mouth):
    if expr == "blink":
        return T.draw_head(char, "happy", mouth, R)
    return T.draw_head(char, expr, mouth, R)

def paste_rot(canvas, im, pivot, at, angle):
    """Paste RGBA image so that its `pivot` lands at `at`, rotated by angle (deg, ccw)."""
    if abs(angle) > 0.1:
        big = Image.new("RGBA", (im.width * 2, im.height * 2), (0, 0, 0, 0))
        off = (im.width - pivot[0], im.height - pivot[1]); big.alpha_composite(im, off)
        big = big.rotate(angle, resample=Image.BICUBIC, center=(im.width, im.height))
        canvas.alpha_composite(big, (int(at[0] - im.width), int(at[1] - im.height)))
    else:
        canvas.alpha_composite(im, (int(at[0] - pivot[0]), int(at[1] - pivot[1])))

def rig(char, expr="normal", mouth=0, arm_l=8, arm_r=-8, leg_l=0, leg_r=0, head=0.0, lean=0.0, prop_l=None, prop_r=None, squash=1.0, legs=True, behind_r=False):
    """Assemble a full character. Angles: arms 0 = hanging, + = swing outward/up (left arm ccw = outward).
    Returns RGBA numpy with anchor at bottom-centre (feet)."""
    cw, ch = 900, 1200
    cv = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    hip = (cw // 2, ch - int(1.5 * RB) if legs else ch - 40)
    tor = torso_img(char)
    tx, ty = hip[0], hip[1] - int(2.5 * RB)              # torso top-centre
    sh_l = (tx - int(1.0 * RB), ty + int(.55 * RB)); sh_r = (tx + int(1.0 * RB), ty + int(.55 * RB))
    if legs:
        if char == "mummy":
            sk = skirt_img(); cv.alpha_composite(sk, (hip[0] - sk.width // 2, hip[1] - int(.2 * RB)))
        else:
            lg, lp = leg_img(char)
            paste_rot(cv, lg, lp, (hip[0] - int(.45 * RB), hip[1] - int(.1 * RB)), leg_l)
            paste_rot(cv, lg.transpose(Image.FLIP_LEFT_RIGHT), (lg.width - lp[0], lp[1]), (hip[0] + int(.45 * RB), hip[1] - int(.1 * RB)), leg_r)
    al, ap = arm_img(char, prop_l); ar, arp = arm_img(char, prop_r)
    # arms behind torso when swung back (|angle| small or negative = in front)
    paste_rot(cv, al, ap, sh_l, -arm_l)
    if behind_r: paste_rot(cv, ar, arp, sh_r, arm_r)
    cv.alpha_composite(tor, (tx - tor.width // 2, ty))
    if behind_r: pass
    else: paste_rot(cv, ar, arp, sh_r, arm_r)
    hd = head_img(char, expr, mouth)
    hx, hy = tx, ty + int(.25 * RB)                       # neck point
    paste_rot(cv, hd, (hd.width // 2, int(hd.height * 0.93)), (hx, hy), head)
    arr = np.array(cv)
    if abs(lean) > 0.1 or abs(squash - 1) > 0.01:
        M = cv2.getRotationMatrix2D((cw / 2, ch), lean, 1.0)
        M[1] *= squash; M[1, 2] += ch * (1 - squash)
        M[0] /= max(0.7, squash) ** 0.5
        M[0, 2] += cw / 2 * (1 - 1 / max(0.7, squash) ** 0.5)
        arr = cv2.warpAffine(arr, M, (cw, ch), borderValue=(0, 0, 0, 0))
    return arr

NO_CAP = False

@functools.lru_cache(maxsize=None)
def star_img():
    im = Image.new('RGBA', (48, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(24 + math.cos(-math.pi / 2 + k * math.pi / 5) * (22 if k % 2 == 0 else 9), 24 + math.sin(-math.pi / 2 + k * math.pi / 5) * (22 if k % 2 == 0 else 9)) for k in range(10)]
    d.polygon(pts, fill=(255, 230, 60), outline=INK, width=3); return im

def cap(f, t):
    if not NO_CAP: draw_caption(f, t, 1010)

def blinking(t, seed):
    ph = (t + seed * 1.37) % 3.7
    return ph < 0.12

def expr_of(who, t, default):
    i = active_line(t)
    e = LINES[i][4] if (i is not None and LINES[i][0] == who) else default
    if e in ("normal", "smug", "sly", "angry", "lazy", "scared") and blinking(t, {"narrator": 0, "bablu": 1, "mummy": 2}[who]):
        return "blink"
    return e

def talk(who, t):
    i = active_line(t); return i is not None and LINES[i][0] == who

# ------------------------------------------------------------------ backgrounds with life
@functools.lru_cache(maxsize=None)
def room_wide():
    im = Image.new("RGB", (W * 2, H * 2)); d = ImageDraw.Draw(im); s = 2
    T._grad(d, s, (160, 205, 238), (125, 175, 218))
    d.rectangle((40 * s, 170 * s, 250 * s, 430 * s), fill=(40, 50, 100), outline=INK, width=8 * s)
    d.line((145 * s, 170 * s, 145 * s, 430 * s), fill=INK, width=6 * s); d.ellipse((180 * s, 200 * s, 225 * s, 245 * s), fill=(250, 240, 180))
    d.rectangle((300 * s, 210 * s, 430 * s, 380 * s), fill=(250, 130, 40), outline=INK, width=6 * s)
    d.text((365 * s, 295 * s), "NO\nPADHAI", font=font(36 * s), fill=INK, anchor="mm", align="center")
    d.rectangle((520 * s, 120 * s, 700 * s, 900 * s), fill=(150, 95, 60), outline=INK, width=10 * s)     # door frame
    d.rectangle((540 * s, 140 * s, 700 * s, 900 * s), fill=(95, 62, 45))
    d.rectangle((0, 900 * s, W * s, H * s), fill=(150, 110, 80))
    for x in range(0, W * s, 110 * s): d.line((x, 900 * s, x - 60 * s, H * s), fill=(130, 92, 66), width=3 * s)
    d.rounded_rectangle((-60 * s, 830 * s, 420 * s, 1010 * s), radius=40 * s, fill=(70, 110, 200), outline=INK, width=8 * s)   # bed
    d.rounded_rectangle((-20 * s, 790 * s, 170 * s, 870 * s), radius=30 * s, fill=(245, 245, 245), outline=INK, width=6 * s)
    # wall clock
    d.ellipse((440 * s, 470 * s, 510 * s, 540 * s), fill=(250, 250, 240), outline=INK, width=5 * s)
    return np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32)

def fan(frame, t, cx=360, cy=30, r=150):
    im = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a0 = t * 9.0
    for k in range(3):
        a = a0 + k * 2 * math.pi / 3
        x1, y1 = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.22
        d.line((cx, cy, x1, y1), fill=(240, 240, 245), width=16); d.line((cx, cy, x1, y1), fill=INK, width=3)
    d.ellipse((cx - 22, cy - 14, cx + 22, cy + 14), fill=(230, 230, 235), outline=INK, width=4)
    d.line((cx, 0, cx, cy), fill=INK, width=6)
    pil_over(frame, im, 0, 0)

def wall_clock(frame, t, speed=1.0):
    cx, cy = 475, 505
    a = t * speed * 0.8 - math.pi / 2; b = t * speed * 0.07 - math.pi / 2
    im = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((40, 40, 40 + math.cos(a) * 28, 40 + math.sin(a) * 28), fill=INK, width=3)
    d.line((40, 40, 40 + math.cos(b) * 18, 40 + math.sin(b) * 18), fill=(220, 40, 40), width=4)
    pil_over(frame, im, cx - 40, cy - 40)

def phone_glow(frame, x, y, t):
    k = 0.5 + 0.5 * math.sin(t * 13) * math.sin(t * 5.3)
    yy, xx = np.ogrid[0:H, 0:W]
    m = np.exp(-(((xx - x) / 140.0) ** 2 + ((yy - y) / 140.0) ** 2)) * (0.18 + 0.12 * k)
    frame += m[..., None] * np.array([120, 200, 255], np.float32)

# ------------------------------------------------------------------ camera
class Cam:
    """World = 720x1280 stage; camera = zoom around a focus point, with smooth handheld drift."""
    def __init__(self, z=1.0, fx=W / 2, fy=H / 2): self.z, self.fx, self.fy = z, fx, fy
    def apply(self, f, t, drift=1.0):
        z = self.z; dx = drift * 4 * math.sin(t * 0.9); dy = drift * 3 * math.sin(t * 1.3 + 1)
        M = np.float32([[z, 0, W / 2 - z * self.fx + dx], [0, z, H / 2 - z * self.fy + dy]])
        return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)

def lerp_cam(keys, t):
    """keys: list of (time, z, fx, fy) with ease between."""
    if t <= keys[0][0]: return Cam(*keys[0][1:])
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = ease((t - t0) / max(1e-6, t1 - t0)); return Cam(*[mix(x, y, k) for x, y in zip(a, b)])
    return Cam(*keys[-1][1:])

def place(frame, arr, x, y, s):
    T.over(frame, arr, x, y, s)

# ------------------------------------------------------------------ the scene, beat by beat
def frame_v2(t, fi):
    m = lambda who: mouth_at(fi, who, t)
    sh = 0.0
    # ===== 0 - 10.24  narrator intro (studio, arms gesturing, walks a step)
    if t < 10.24:
        f = T.BG("studio").copy()
        g = math.sin(t * 2.2)
        al = 15 + 25 * max(0, math.sin(t * 1.7)); ar = 10 + 110 * seg(t, 2.6, 2.9) * (1 - seg(t, 4.8, 5.2)) + 20 * max(0, g)
        x = 360 + 40 * math.sin(t * 0.5)
        c = rig("narrator", expr_of("narrator", t, "smug"), m("narrator"), arm_l=al, arm_r=ar, head=4 * math.sin(t * 1.4), lean=2 * math.sin(t * 0.8), legs=True)
        place(f, c, x, H + 10, 1.25)
        if 2.6 < t < 5.4:
            s = 1 + 0.15 * (1 - seg(t, 2.6, 2.8)); ti = text_img("\"बस पाँच मिनट\"", int(70 * s), (255, 214, 64), 8); pil_over(f, ti, W / 2 - ti.width / 2, 250)
        if t < 2.2:
            ti = text_img("हर इंडियन घर में...", 58, (255, 255, 255), 8); pil_over(f, ti, W / 2 - ti.width / 2, 250)
        cam = lerp_cam([(0, 1.12, 360, 700), (1.0, 1.0, 360, 640), (8, 1.05, 360, 600), (10.24, 1.1, 360, 560)], t)
        f = cam.apply(f, t); cap(f, t); return shake_frame(f, sh, t)

    # ===== 10.24 - 25.98  bedroom: Bablu on bed with phone; mummy at the door, then storms in
    if t < 25.98:
        f = room_wide().copy(); fan(f, t); wall_clock(f, t, 30 if 15.4 < t < 17.1 else 1)
        # mummy position: at door until 17.0, walks to bed 17.0-17.9
        walk = seg(t, 16.95, 17.85)
        mx = mix(610, 470, walk); step = math.sin(t * 18) * 14 * (1 if 16.95 < t < 17.85 else 0)
        m_arm_l = 8
        if 10.24 < t < 13.0: m_arm_l = 75 + 10 * math.sin(t * 9)          # pointing / waving
        if 17.85 < t < 20.1: m_arm_l = 65 + 25 * math.sin(t * 11)         # finger wagging
        if 24.85 < t < 25.98: m_arm_l = 60                                 # palm out: "dikha"
        m_arm_r = 30 if 17.85 < t < 20.1 else 8
        mexpr = expr_of("mummy", t, "angry" if t < 24.85 else "sly")
        if 13.0 < t < 16.9: mexpr = "angry"
        ms = 0.9 if t < 17.0 else mix(0.9, 1.05, walk)
        # bablu: sitting on bed, phone in right hand near face, thumb taps
        b_expr = expr_of("bablu", t, "lazy" if t < 17.1 else "scared")
        b_arm_r = 68 + 5 * math.sin(t * 25) if t < 20.1 else 20
        b_arm_l = 10
        b_prop = "phone" if t < 20.1 else None
        hide = seg(t, 20.2, 20.6)
        if t >= 20.1: b_arm_r = mix(20, -25, hide); b_arm_l = 10 + 8 * math.sin(t * 3)  # hide wrist behind back
        jump = 0.0
        if 17.85 < t < 18.3: jump = math.sin((t - 17.85) / 0.45 * math.pi) * 40   # flinch jump
        bsquash = 1 - 0.12 * math.sin(clamp((t - 17.85) / 0.25) * math.pi)
        bc = rig("bablu", b_expr, m("bablu"), arm_l=b_arm_l, arm_r=b_arm_r, prop_r=b_prop if t < 20.1 else "watch", behind_r=t >= 20.3,
                 head=(-8 if t < 17.1 else 6 * math.sin(t * 7) if t > 20.1 else 0), lean=-3 if t < 17.1 else 4, legs=False, squash=bsquash)
        mc = rig("mummy", mexpr, m("mummy"), arm_l=m_arm_l, arm_r=m_arm_r, head=5 * math.sin(t * 2), lean=-4 * walk + (3 * math.sin(t * 9) if 17.85 < t < 20.1 else 0), legs=True)
        if t < 17.0:   # mummy far at the door (behind), bablu front on bed
            place(f, mc, mx, 905 + step, ms * 0.75)
            place(f, bc, 230, 1010 - jump, 1.0)
            if t < 15.4: phone_glow(f, 330, 560, t)
        else:          # mummy now beside the bed, in front
            place(f, bc, 230, 1010 - jump, 1.0)
            place(f, mc, mx, 1240 + step, ms)
            if 17.85 < t < 20.1: anger_marks(f, mx + 110, 470, t)
        if 13.0 < t < 13.9:   # phone buzz rings
            for k in range(3):
                rr = 30 + ((t * 200 + k * 25) % 75)
                im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(im).arc((110 - rr, 110 - rr, 110 + rr, 110 + rr), 300, 60, fill=(255, 255, 255), width=5)
                pil_over(f, im, 330 - 110, 560 - 110)
        if 15.4 < t < 17.1:   # time-skip card overlay
            k = min(seg(t, 15.4, 15.6), 1 - seg(t, 16.85, 17.1))
            f = f * (1 - 0.55 * k)
            ti = text_img("2 घंटे बाद...", 96, (255, 214, 64), 9); pil_over(f, ti, W / 2 - ti.width / 2, 600 - 50 * (1 - k))
        if 20.1 < t < 24.85:   # sweat drops multiply
            n = 1 + int((t - 20.1) * 1.2)
            for k in range(n):
                yy = ((t * 120 + k * 47) % 140)
                im = Image.new("RGBA", (30, 44), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((3, 8, 27, 40), fill=(120, 200, 255), outline=INK, width=3)
                pil_over(f, im, 330 + (k % 3) * 22 - k * 9, 380 + yy)
        cam = lerp_cam([(10.24, 1.15, 560, 640), (12.8, 1.25, 600, 600), (13.05, 1.3, 260, 620), (15.3, 1.38, 260, 600),
                        (15.4, 1.0, 360, 640), (17.0, 1.0, 360, 640), (17.9, 1.1, 380, 700), (20.0, 1.12, 380, 700),
                        (20.2, 1.3, 260, 640), (24.8, 1.4, 260, 620), (24.95, 1.25, 430, 640), (25.98, 1.35, 450, 600)], t)
        if 10.24 < t < 10.7: sh = 10 * (1 - (t - 10.24) / 0.46)
        if 17.85 < t < 18.4: sh = 9
        f = cam.apply(f, t)
        if not (15.4 < t < 17.1): cap(f, t)
        return shake_frame(f, sh, t)

    # ===== 25.98 - 29.4  tug of war over the wrist (dikha / nahi)
    if t < 29.4:
        scream = t >= 27.8
        f = (T.BG("speed").copy() if scream else room_wide().copy())
        if not scream: fan(f, t)
        beat = [25.98, 26.5, 27.2, 27.8]; k = sum(t >= b for b in beat)
        pull = (1 if k % 2 == 0 else -1)               # bablu pulls on his lines, mummy on hers
        pull_amt = pull * 22 * (0.5 + 0.5 * math.cos((t - beat[k - 1]) * 14))
        bc = rig("bablu", expr_of("bablu", t, "shock"), m("bablu"), arm_l=10, arm_r=78, prop_r="watch", lean=8 + pull_amt * 0.4, legs=True, head=-6)
        mc = rig("mummy", expr_of("mummy", t, "angry"), m("mummy"), arm_l=80 if not scream else 70, arm_r=10 if not scream else 60, lean=-8 + pull_amt * 0.4, legs=True, head=5)
        bx = 220 + pull_amt; mx = 500 + pull_amt
        place(f, bc, bx, 1180, 0.95); place(f, mc, mx, 1180, 1.0)
        # rubber-stretched arm line between hands
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        hy = 760 + 8 * math.sin(t * 30)
        d.line((bx + 120, hy, mx - 120, hy), fill=INK, width=14); d.line((bx + 120, hy, mx - 120, hy), fill=(250, 210, 60), width=7)
        pil_over(f, im, 0, 0)
        if scream:
            ti = text_img("दिखा!!", 150, (255, 255, 255), 12); pil_over(f, ti, W / 2 - ti.width / 2, 110)
            sh = 14 * max(0.25, 1 - (t - 27.8) / 1.2)
        focus = 260 if k % 2 == 1 else 470
        z = 1.35 - 0.15 * ease((t - beat[k - 1]) / 0.15) if k < 4 else 1.25 - 0.1 * ease((t - 27.8) / 0.2)
        cam = Cam(z, focus if k < 4 else 380, 700)
        f = cam.apply(f, t, 2.0); cap(f, t)
        return shake_frame(f, sh, t)

    # ===== 29.4 - 32.3  whisper: bablu shrinks, mummy towers
    if t < 32.3:
        f = room_wide().copy(); fan(f, t)
        u = t - 29.4
        bc = rig("bablu", expr_of("bablu", t, "scared"), m("bablu"), arm_l=-12, arm_r=-12, legs=True, head=-10, squash=1 - 0.08 * ease(u / 2.8))
        mc = rig("mummy", "angry" if not blinking(t, 2) else "blink", 0, arm_l=-20, arm_r=-20, legs=True, head=0)
        place(f, bc, 300, 1180, 0.95 - 0.12 * ease(u / 2.8))
        mc_dark = mc.copy(); mc_dark[..., :3] = (mc_dark[..., :3] * 0.55).astype(np.uint8)
        place(f, mc_dark, 600, 1330, 1.45)
        vignette(f, 0.55)
        cam = Cam(1.08 + 0.1 * ease(u / 2.8), 330, 640)
        f = cam.apply(f, t); cap(f, t); return f

    # ===== 32.3 - 36.9  freeze-frame; narrator walks in front of the frozen scene and explains
    if t < 36.9:
        global NO_CAP
        NO_CAP = True; base = frame_v2(32.28, int(32.28 * FPS)); NO_CAP = False
        g = base.mean(axis=2, keepdims=True); base = np.repeat(g, 3, axis=2) * 0.85 + 20
        f = base
        u = t - 32.3
        if t < 33.4:
            pil_over(f, text_img("...", 150 + int(8 * math.sin(u * 8)), (255, 255, 255), 10), W / 2 - 100, 380)
        else:
            walk_in = seg(t, 33.3, 33.9)
            x = mix(-200, 230, walk_in); stepping = 33.3 < t < 33.9
            lg = 25 * math.sin(t * 16) if stepping else 0
            point = seg(t, 35.45, 35.7)
            c = rig("narrator", expr_of("narrator", t, "smug"), m("narrator"), arm_l=12, arm_r=10 + 100 * point, leg_l=lg, leg_r=-lg, head=4 * math.sin(t * 1.5), legs=True)
            place(f, c, x, H + 40, 1.05)
            if t > 35.55:
                # mummy unfreezes in colour, bends to grab her chappal
                mc = rig("mummy", "sly", 0, arm_l=10, arm_r=-20 + 170 * seg(t, 35.6, 36.2), prop_r="chappal" if t > 36.2 else None, legs=True, lean=-10 * seg(t, 35.6, 36.0))
                place(f, mc, 600, 1330, 1.45)
                ti = text_img("चप्पल!!", 100, (255, 80, 80), 9); pil_over(f, ti, 300, 200)
        cap(f, t)
        z = 1.0 + (0.12 * (1 - ease((t - 35.55) / 0.2)) if t > 35.55 else 0)
        return Cam(z, 400, 640).apply(f, t, 0.6)

    # ===== 36.9 - 39.15 throw + hit
    if t < 39.15:
        f = room_wide().copy(); fan(f, t)
        u = t - 36.9
        if t < 37.42:
            wind = seg(t, 36.9, 37.15)
            mc = rig("mummy", "angry", 0, arm_l=10, arm_r=mix(160, -50, wind), prop_r="chappal" if wind < 0.6 else None, legs=True, lean=mix(-8, 10, wind))
            bc = rig("bablu", "shock", 0, arm_l=40, arm_r=40, legs=True, leg_l=20 * math.sin(t * 20), leg_r=-20 * math.sin(t * 20))
            place(f, bc, mix(260, 180, seg(t, 36.9, 37.4)), 1180, 0.9); place(f, mc, 560, 1200, 1.0)
            if wind >= 0.6:
                p = seg(t, 37.1, 37.42); x = mix(560, 200, p); y = 520 - 120 * math.sin(math.pi * p)
                ci = chappal_img(0.8).rotate(u * 1500, expand=True, resample=Image.BICUBIC)
                pil_over(f, ci, x - ci.width / 2, y - ci.height / 2)
            cam = Cam(1.05, 380, 700)
        else:
            u2 = t - 37.42
            f = T.BG("speed").copy()
            if u2 < 0.45: burst(f, W / 2, 430, 340 * ease(u2 / 0.12))
            fly = seg(t, 37.42, 37.9)
            bc = rig("bablu", "shock", max(m("bablu"), 2 if u2 < 0.25 else 0), arm_l=150, arm_r=150, legs=True, leg_l=30, leg_r=-30, head=-15 * math.sin(u2 * 25) * max(0, 1 - u2))
            place(f, bc, 360 + 90 * fly, 1240 - 60 * math.sin(fly * math.pi), 1.15)
            ci = chappal_img(1.0).rotate(25, expand=True, resample=Image.BICUBIC); pil_over(f, ci, 430 + 90 * fly, 470)
            for k in range(5):   # stars circling the head
                a = u2 * 7 + k * 2 * math.pi / 5
                pil_over(f, star_img(), 360 + 90 * fly + math.cos(a) * 170 - 24, 420 + math.sin(a) * 40)
            if u2 < 0.75:
                ti = text_img("ठप्प!!", 130, (230, 40, 40), 9).rotate(-8, expand=True, resample=Image.BICUBIC); pil_over(f, ti, W / 2 - ti.width / 2, 130)
            sh = 18 * max(0, 1 - u2 / 0.8)
            cam = Cam(1.0, 360, 640)
        f = cam.apply(f, t); cap(f, t); return shake_frame(f, sh, t)

    # ===== 39.15 - end : narrator laughs while mummy chases bablu behind him, then outro
    f = T.BG("outro" if t >= 41.3 else "studio").copy()
    u = t - 39.15
    run = (t * 260) % 1400 - 340
    lg = 30 * math.sin(t * 18)
    bc = rig("bablu", "scared", 3 if 39.15 < t < 39.6 else 0, arm_l=120, arm_r=120, leg_l=lg, leg_r=-lg, legs=True, lean=-10)
    mc = rig("mummy", "angry", 0, arm_l=20, arm_r=150, prop_r="chappal", legs=True, lean=-8)
    place(f, bc, W + 200 - run, 900 + 10 * abs(math.sin(t * 9)), 0.55)
    place(f, mc, W + 420 - run, 900 + 10 * abs(math.sin(t * 9 + 1)), 0.6)
    if t < 41.3:
        c = rig("narrator", "happy" if not talk("narrator", t) or True else "smug", m("narrator"), arm_l=40 + 20 * math.sin(t * 9), arm_r=40 + 20 * math.sin(t * 9), legs=True, head=6 * math.sin(t * 10))
        place(f, c, 360, H + 30, 1.2)
        cap(f, t)
        sh = 3
    else:
        s = 1 + 0.06 * math.sin(u * 6)
        ti = text_img("MODE MITTAR", int(110 * s), (255, 255, 255), 10); pil_over(f, ti, W / 2 - ti.width / 2, 260)
        t2 = text_img("चलती रहती है...", 64, (255, 214, 64), 8); pil_over(f, t2, W / 2 - t2.width / 2, 420)
        c = rig("narrator", "happy", 0, arm_l=150 * abs(math.sin(t * 4)), arm_r=20, legs=True)
        place(f, c, 360, H + 30, 0.9)
    return shake_frame(Cam(1.0, 360, 640).apply(f, t, 0.5), sh, t)


def render(out, audio):
    n = int(T.DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(np.clip(frame_v2(fi / FPS, fi), 0, 255).astype(np.uint8).tobytes())
        if fi % 240 == 0: print(fi, "/", n, flush=True)
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
