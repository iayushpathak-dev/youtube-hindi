"""Mode Mittar 'classic Indian TV cartoon' look: thick outlines, bright flat colours with one cel-shadow
tone, round chubby proportions (head ~ 40% of height), big shiny eyes, mitten hands, big shoes.
Characters are built from bezier shapes with bendable limbs, so they can be animated smoothly.
"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

INK = (34, 26, 30, 255)

def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out

def blob(cx, cy, rx, ry, k=0.55, squish=0.0, n=20):
    """Smooth closed blob (ellipse made of 4 beziers); squish>0 makes the bottom wider (pear)."""
    rb = rx * (1 + squish); rt = rx * (1 - squish * 0.5)
    pts = []
    pts += bez((cx, cy - ry), (cx + rt * k, cy - ry), (cx + rt, cy - ry * k), (cx + rt, cy), n)
    pts += bez((cx + rt, cy), (cx + rb, cy + ry * k), (cx + rb * k, cy + ry), (cx, cy + ry), n)
    pts += bez((cx, cy + ry), (cx - rb * k, cy + ry), (cx - rb, cy + ry * k), (cx - rt, cy), n)
    pts += bez((cx - rt, cy), (cx - rt, cy - ry * k), (cx - rt * k, cy - ry), (cx, cy - ry), n)
    return pts

class Pen:
    """Draws filled shapes with a thick ink outline and an optional cel shadow (offset mask)."""
    def __init__(self, size, s):
        self.s = s; self.im = Image.new("RGBA", size, (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
        self.lw = int(5.5 * s)
    def P(self, pts): return [(x * self.s, y * self.s) for x, y in pts]
    def shape(self, pts, fill, shade=None, sdx=-0.10, sdy=-0.06, outline=True, lw=None):
        P = self.P(pts); lw = self.lw if lw is None else int(lw * self.s)
        self.d.polygon(P, fill=fill)
        if shade:
            xs = [p[0] for p in P]; ys = [p[1] for p in P]; w = max(xs) - min(xs); h = max(ys) - min(ys)
            x0, y0 = int(min(xs)) - 2, int(min(ys)) - 2; x1, y1 = int(max(xs)) + 3, int(max(ys)) + 3
            bw, bh = x1 - x0, y1 - y0
            m1 = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m1).polygon([(x - x0, y - y0) for x, y in P], fill=255)
            m2 = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m2).polygon([(x - x0 - sdx * w, y - y0 - sdy * h) for x, y in P], fill=255)
            m = ImageChops.subtract(m1, m2)
            self.im.paste(Image.new("RGBA", (bw, bh), shade), (x0, y0), m)
        if outline and lw > 0:
            self.d.line(P + [P[0], P[1]], fill=INK, width=lw, joint="curve")
    def line(self, pts, w, col=INK):
        P = self.P(pts); self.d.line(P, fill=col, width=int(w * self.s), joint="curve")
        r = w * self.s / 2
        for x, y in (P[0], P[-1]): self.d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    def dot(self, x, y, r, col):
        self.d.ellipse(((x - r) * self.s, (y - r) * self.s, (x + r) * self.s, (y + r) * self.s), fill=col)
    def ell(self, x, y, rx, ry, fill, outline=True, lw=None):
        self.shape(blob(x, y, rx, ry), fill, outline=outline, lw=lw)

def limb(a, b, bend, w0, w1, n=20):
    """Tapered bent tube from a to b; bend = sideways offset of the middle (elbow/knee)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / L, dx / L
    c = (mx + nx * bend, my + ny * bend)
    spine = bez(a, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), ((c[0] + b[0]) / 2, (c[1] + b[1]) / 2), b, n)
    left, right = [], []
    for i in range(len(spine)):
        p = spine[i]; q = spine[min(i + 1, len(spine) - 1)] if i < len(spine) - 1 else spine[i - 1]
        tx, ty = (q[0] - p[0], q[1] - p[1]) if i < len(spine) - 1 else (p[0] - q[0], p[1] - q[1])
        tl = math.hypot(tx, ty) + 1e-6; ox, oy = -ty / tl, tx / tl
        w = (w0 + (w1 - w0) * i / (len(spine) - 1)) / 2
        left.append((p[0] + ox * w, p[1] + oy * w)); right.append((p[0] - ox * w, p[1] - oy * w))
    return left + right[::-1]

def shade_of(c, k=0.78): return tuple(int(v * k) for v in c[:3]) + (255,)

# ------------------------------------------------------------------ cast design (original)
CAST = {
 "mittar": dict(skin=(232, 172, 120), hair=(40, 28, 30), top=(255, 196, 40), top2=(240, 90, 60), pants=(60, 90, 170), shoe=(250, 250, 250), height=1.0),
 "bablu":  dict(skin=(214, 150, 100), hair=(30, 24, 28), top=(235, 50, 60), top2=(255, 255, 255), pants=(40, 120, 200), shoe=(255, 150, 30), height=0.88),
 "mummy":  dict(skin=(226, 160, 112), hair=(30, 22, 26), top=(150, 40, 150), top2=(255, 190, 40), pants=(150, 40, 150), shoe=(200, 120, 60), height=1.0),
}

def draw_head_into(P, name, hx, hy, r, expr, mouth, blink):
    c = CAST[name]; skin = c['skin'] + (255,)
    if name == "mummy":
        P.ell(hx + 70, hy - 88, 52, 48, c["hair"] + (255,))                     # bun
        for k in range(5): P.dot(hx + 70 + 46 * math.cos(k * 0.7 - 1.2), hy - 88 + 46 * math.sin(k * 0.7 - 1.2), 9, (255, 255, 255, 255))  # gajra
    for sx in (-1, 1): P.ell(hx + sx * r * 0.98, hy + 8, 22, 28, skin)       # ears
    P.shape(blob(hx, hy, r, r * 0.95, squish=0.12), skin, shade_of(skin, 0.86), sdx=-0.06, sdy=-0.03)
    # hair
    hc = c["hair"] + (255,)
    if name == "bablu":
        tuft = bez((hx - r * 0.92, hy - r * 0.45), (hx - r * 0.9, hy - r * 1.25), (hx + r * 0.6, hy - r * 1.35), (hx + r * 0.95, hy - r * 0.5))
        tuft += [(hx + r * 0.5, hy - r * 0.6), (hx + r * 0.2, hy - r * 0.45), (hx - r * 0.1, hy - r * 0.62), (hx - r * 0.45, hy - r * 0.42)]
        P.shape(tuft, hc)
        P.shape(bez((hx - r * 0.1, hy - r * 1.1), (hx - r * 0.05, hy - r * 1.55), (hx + r * 0.35, hy - r * 1.6), (hx + r * 0.25, hy - r * 1.1)) , hc)   # signature cowlick
        P.shape([(hx - r * 0.9, hy - r * 0.78), (hx + r * 0.9, hy - r * 0.78), (hx + r * 0.95, hy - r * 0.62), (hx - r * 0.95, hy - r * 0.62)], (255, 150, 30, 255))   # headband
    elif name == "mittar":
        curls = []
        for k in range(9):
            a = math.pi * (1.05 - k / 8 * 1.1)
            P.ell(hx + math.cos(a) * r * 0.86, hy - r * 0.18 - math.sin(a) * r * 0.86, 30, 30, hc)
        P.shape(blob(hx, hy - r * 0.78, r * 0.85, r * 0.3), hc, outline=False)
    else:
        P.shape(bez((hx - r * 1.0, hy - r * 0.05), (hx - r * 1.05, hy - r * 1.25), (hx + r * 1.05, hy - r * 1.25), (hx + r * 1.0, hy - r * 0.05)) + [(hx + r * 0.7, hy - r * 0.55), (hx, hy - r * 0.72), (hx - r * 0.7, hy - r * 0.55)], hc)
        P.line([(hx, hy - r * 0.98), (hx, hy - r * 0.7)], 7, (220, 30, 50, 255))       # sindoor
        P.dot(hx, hy - r * 0.42, 9, (220, 30, 50, 255))                               # bindi
    # face
    ex, ey = r * 0.36, hy - r * 0.05
    for sx in (-1, 1):
        x0 = hx + sx * ex
        if blink or expr == "happy":
            P.line(bez((x0 - 26, ey + 4), (x0 - 12, ey - 14), (x0 + 12, ey - 14), (x0 + 26, ey + 4)), 7); continue
        ry = {"shock": 40, "scared": 36, "angry": 26, "sly": 20, "lazy": 18}.get(expr, 32); rx = 27 if expr != "shock" else 31
        P.ell(x0, ey, rx, ry, (255, 255, 255, 255), lw=4.5)
        pr = 9 if expr in ("shock", "scared") else 15
        px = x0 + (8 if expr == "sly" else 4 * sx * 0)
        P.dot(px, ey + 3, pr, INK); P.dot(px - pr * 0.35, ey - pr * 0.35, pr * 0.35, (255, 255, 255, 255))
        if expr in ("angry", "sly", "lazy"):
            lid = ey - ry + (ry * (0.75 if expr == "lazy" else 0.6 if expr == "sly" else 0.45))
            P.shape([(x0 - rx - 3, ey - ry - 6), (x0 + rx + 3, ey - ry - 6), (x0 + rx + 3, lid), (x0 - rx - 3, lid)], skin, outline=False)
            P.line([(x0 - rx, lid), (x0 + rx, lid)], 5)
        if name == "mittar":
            P.line(blob(x0, ey, 38, 36), 4.5)
    if name == "mittar" and not (blink or expr == "happy"): P.line([(hx - ex + 38, ey), (hx + ex - 38, ey)], 4.5)
    # brows
    by = ey - 48
    for sx in (-1, 1):
        x0 = hx + sx * ex
        if expr == "angry": P.line([(x0 - sx * 22, by + 12), (x0 + sx * 30, by - 14)], 10)
        elif expr == "shock": P.line(bez((x0 - 26, by - 6), (x0 - 10, by - 22), (x0 + 10, by - 22), (x0 + 26, by - 6)), 9)
        elif expr == "scared": P.line([(x0 - sx * 22, by - 14), (x0 + sx * 26, by + 6)], 9)
        elif expr == "sly" and sx == 1: P.line([(x0 - 24, by - 12), (x0 + 24, by - 2)], 9)
        else: P.line(bez((x0 - 24, by), (x0 - 8, by - 8), (x0 + 8, by - 8), (x0 + 24, by)), 9)
    # nose + cheeks
    P.line(bez((hx - 6, hy + 18), (hx - 14, hy + 34), (hx - 4, hy + 40), (hx + 8, hy + 36)), 5)
    for sx in (-1, 1): P.dot(hx + sx * r * 0.58, hy + r * 0.32, 15, (250, 120, 120, 150))
    if name == "mittar":   # small moustache-free goatee dot for character
        pass
    # mouth (6 shapes)
    my = hy + r * 0.55
    if mouth == 0:
        if expr in ("happy", "smug", "sly", "lazy", "normal"):
            P.line(bez((hx - 30, my - 6), (hx - 12, my + 10), (hx + 12, my + 10), (hx + 30, my - 6)), 6)
        elif expr == "angry": P.line(bez((hx - 26, my + 8), (hx - 10, my - 6), (hx + 10, my - 6), (hx + 26, my + 8)), 6)
        else: P.line([(hx - 22, my + 2), (hx - 8, my - 4), (hx + 8, my + 4), (hx + 22, my - 2)], 5)
    else:
        mw, mh = [(0, 0), (20, 12), (28, 22), (34, 36), (40, 52)][min(mouth, 4)]
        if expr in ("angry", "scared", "shock"):   # shouting / scared: corners pulled down, square-ish
            pts = bez((hx - mw, my + 4), (hx - mw * 0.8, my + mh), (hx + mw * 0.8, my + mh), (hx + mw, my + 4)) + bez((hx + mw, my + 4), (hx + mw * 0.4, my - 12), (hx - mw * 0.4, my - 12), (hx - mw, my + 4))
        else:
            pts = bez((hx - mw, my - 4), (hx - mw * 0.6, my + mh), (hx + mw * 0.6, my + mh), (hx + mw, my - 4)) + bez((hx + mw, my - 4), (hx + mw * 0.3, my - 8), (hx - mw * 0.3, my - 8), (hx - mw, my - 4))
        P.shape(pts, (110, 30, 40, 255), lw=4.5)
        if mouth >= 2:
            P.shape([(hx - mw * 0.7, my - 4), (hx + mw * 0.7, my - 4), (hx + mw * 0.6, my + 6), (hx - mw * 0.6, my + 6)], (255, 255, 255, 255), outline=False)
            P.shape(blob(hx, my + mh * 0.7, mw * 0.5, mh * 0.25), (240, 100, 110, 255), outline=False)


def draw_character(name, pose=None, expr="normal", mouth=0, s=3, canvas=(520, 760), blink=False):
    """pose: dict with arm/leg end points relative to shoulders/hips, head tilt, body squash."""
    c = CAST[name]; P = Pen((canvas[0] * s, canvas[1] * s), s)
    p = dict(la=(-70, 120), ra=(70, 120), lab=12, rab=-12, ll=(-28, 150), rl=(28, 150), llb=0, rlb=0, tilt=0, sq=1.0, bob=0, lprop=None, rprop=None)
    if pose: p.update(pose)
    cx = canvas[0] / 2; ground = canvas[1] - 30
    H = 520 * c["height"]
    hipy = ground - 150 * c["height"] * p["sq"] + p["bob"]
    body_h = 150 * c["height"] * p["sq"]; body_w = 150 if name != "mummy" else 160
    sh_y = hipy - body_h * 0.92
    head_r = 118 if name != "bablu" else 112
    head_c = (cx + p["tilt"] * 1.2, sh_y - head_r * 0.82)
    skin = c["skin"] + (255,)
    # legs / saree
    if name == "mummy":
        P.shape([(cx - 70, hipy - 40), (cx + 70, hipy - 40), (cx + 98, ground - 8), (cx - 98, ground - 8)], c["top"] + (255,), shade_of(c["top"]))
        P.shape([(cx - 98, ground - 34), (cx + 98, ground - 34), (cx + 100, ground - 8), (cx - 100, ground - 8)], c["top2"] + (255,))
        for sx in (-1, 1): P.ell(cx + sx * 42, ground - 4, 30, 14, c["shoe"] + (255,))
    else:
        for side, key, bk in ((-1, "ll", "llb"), (1, "rl", "rlb")):
            a = (cx + side * 32, hipy - 8); e = (a[0] + p[key][0] - side * 0 , a[1] + p[key][1])
            P.shape(limb(a, (cx + p[key][0], hipy + p[key][1]), p[bk], 52, 44), c["pants"] + (255,), shade_of(c["pants"]))
            fx, fy = cx + p[key][0], hipy + p[key][1]
            P.shape(blob(fx + side * 14, fy + 6, 40, 22, squish=0.15), c["shoe"] + (255,), shade_of(c["shoe"], 0.85))
    # back arm (left)
    def arm(side, key, bk, prop):
        sh = (cx + side * (body_w * 0.42), sh_y + 26)
        hand = (sh[0] + p[key][0], sh[1] + p[key][1])
        sleeve = c["top"] + (255,) if name != "mummy" else skin
        P.shape(limb(sh, hand, p[bk], 40, 32), sleeve, shade_of(sleeve))
        if name == "mummy":
            for k in range(3):
                t = 0.78 + k * 0.05; bx, by = sh[0] + (hand[0] - sh[0]) * t, sh[1] + (hand[1] - sh[1]) * t
                P.dot(bx, by, 17 - k, (255, 200, 40, 255) if k % 2 == 0 else (230, 40, 90, 255))
        if prop == "phone":
            P.shape([(hand[0] - 20, hand[1] - 58), (hand[0] + 20, hand[1] - 58), (hand[0] + 20, hand[1] + 10), (hand[0] - 20, hand[1] + 10)], (40, 40, 55, 255))
            P.shape([(hand[0] - 14, hand[1] - 52), (hand[0] + 14, hand[1] - 52), (hand[0] + 14, hand[1] + 2), (hand[0] - 14, hand[1] + 2)], (120, 220, 255, 255), outline=False)
        if prop == "chappal":
            P.shape(blob(hand[0], hand[1] - 30, 24, 46), (60, 120, 230, 255), shade_of((60, 120, 230)))
            P.line([(hand[0] - 12, hand[1] - 50), (hand[0], hand[1] - 34), (hand[0] + 12, hand[1] - 50)], 6, (255, 255, 255, 255))
        P.shape(blob(hand[0], hand[1], 22, 22), skin, shade_of(skin))       # mitten hand
        P.line([(hand[0] - side * 4, hand[1] - 8), (hand[0] - side * 16, hand[1] - 16)], 4)
    arm(-1, "la", "lab", p["lprop"])
    # torso
    top = c["top"] + (255,)
    P.shape(blob(cx, hipy - body_h * 0.45, body_w / 2, body_h * 0.62, squish=0.22), top, shade_of(top))
    if name == "bablu":
        P.shape([(cx - 34, sh_y + 10), (cx + 34, sh_y + 10), (cx + 18, sh_y + 60), (cx - 18, sh_y + 60)], c["top2"] + (255,), outline=False)
        P.dot(cx, sh_y + 72, 16, (255, 215, 40, 255))                        # star badge
    if name == "mittar":
        P.shape(blob(cx, sh_y + 30, 38, 22), c["top2"] + (255,))               # collar band
        for k in range(3): P.dot(cx, sh_y + 62 + k * 26, 6, INK)               # kurta buttons
    if name == "mummy":
        P.shape([(cx + 20, sh_y - 6), (cx + body_w * 0.5, sh_y + 6), (cx - body_w * 0.25, hipy + 10), (cx - body_w * 0.55, hipy - 10)], c["top2"] + (255,), shade_of(c["top2"]))  # pallu
    raised = p["ra"][1] < -20
    if not raised: arm(1, "ra", "rab", p["rprop"])
    hx, hy = head_c; r = head_r
    draw_head_into(P, name, hx, hy, r, expr, mouth, blink)
    _late = (lambda: arm(1, "ra", "rab", p["rprop"])) if raised else None
    if _late: _late()
    return P.im.resize(canvas, Image.LANCZOS)


def bedroom_bg(W=720, H=1280, s=2):
    """Bright Indian-home bedroom, thick outlines, flat colours + one shade."""
    P = Pen((W * s, H * s), s); P.lw = int(5 * s)
    P.shape([(0, 0), (W, 0), (W, 900), (0, 900)], (255, 214, 150, 255), outline=False)                 # wall
    for x in range(0, W, 60): P.shape([(x, 0), (x + 30, 0), (x + 30, 900), (x, 900)], (255, 205, 138, 255), outline=False)   # wallpaper stripes
    P.shape([(0, 860), (W, 860), (W, 900), (0, 900)], (200, 120, 80, 255))                              # skirting
    P.shape([(0, 900), (W, 900), (W, H), (0, H)], (190, 130, 90, 255), outline=False)                  # floor
    for k in range(8): P.line([(k * 120 - 200, H), (k * 100, 900)], 3, (165, 110, 75, 255))
    # window with grill + curtain
    P.shape([(60, 180), (300, 180), (300, 470), (60, 470)], (120, 200, 250, 255), (100, 175, 230, 255))
    for x in (120, 180, 240): P.line([(x, 180), (x, 470)], 5)
    P.line([(60, 325), (300, 325)], 5)
    P.shape(bez((40, 160), (110, 300), (60, 420), (90, 520)) + [(40, 520)], (240, 70, 90, 255), (200, 50, 70, 255))
    P.shape(bez((320, 160), (250, 300), (300, 420), (270, 520)) + [(320, 520)], (240, 70, 90, 255), (200, 50, 70, 255))
    P.shape([(30, 150), (330, 150), (330, 170), (30, 170)], (140, 90, 60, 255))
    # calendar + clock + shelf
    P.shape([(400, 200), (520, 200), (520, 340), (400, 340)], (255, 255, 255, 255))
    P.shape([(400, 200), (520, 200), (520, 235), (400, 235)], (230, 50, 60, 255))
    for r_ in range(3):
        for c_ in range(4): P.dot(418 + c_ * 28, 262 + r_ * 26, 5, (120, 120, 140, 255))
    P.ell(610, 260, 55, 55, (255, 250, 235, 255)); P.dot(610, 260, 6, INK)
    P.shape([(380, 470), (690, 470), (690, 492), (380, 492)], (150, 95, 60, 255))
    for i, col in enumerate([(60, 160, 230), (250, 190, 40), (90, 190, 110), (230, 80, 80)]):
        P.shape([(395 + i * 40, 390), (428 + i * 40, 390), (428 + i * 40, 470), (395 + i * 40, 470)], col + (255,), shade_of(col))
    P.shape(blob(640, 440, 32, 30), (90, 190, 110, 255), shade_of((90, 190, 110)))     # plant
    P.shape([(620, 440), (660, 440), (652, 472), (628, 472)], (210, 110, 60, 255))
    # bed
    P.shape([(-20, 780), (430, 780), (430, 1000), (-20, 1000)], (150, 90, 60, 255), (120, 70, 45, 255))
    P.shape(bez((-20, 760), (100, 700), (330, 700), (440, 760)) + [(440, 860), (-20, 860)], (80, 140, 230, 255), (60, 110, 200, 255))
    P.shape(blob(90, 735, 85, 40), (255, 255, 255, 255), (225, 225, 235, 255))
    # door on the right
    P.shape([(540, 560), (720, 560), (720, 900), (540, 900)], (170, 100, 60, 255), (140, 80, 45, 255))
    P.dot(565, 740, 9, (250, 210, 60, 255))
    return np.array(P.im.resize((W, H), Image.LANCZOS).convert("RGB")).astype(np.float32)
