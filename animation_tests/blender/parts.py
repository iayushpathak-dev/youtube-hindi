"""Export Mode Mittar classic characters as separate rig parts (PNG + pivots) for Blender.
Every part is drawn with the classic look (thick ink, flat colour + one cel shade) at high res.
Coordinates in parts.json are in output pixels; Blender converts with PX metres per pixel.
"""
import json, os, math
from PIL import Image
import classic as C
from classic import Pen, blob, limb, bez, shade_of, INK, CAST

OUT = "/mnt/user-data/outputs/mm/parts"
K = 2.0          # output pixels per design unit
SS = 4           # supersample for drawing
os.makedirs(OUT, exist_ok=True)
DB = {"chars": {}, "PX": 0.004}

def render(name, size, draw, pivot):
    """size/pivot in design units. draw(P, ox, oy) draws with origin offset."""
    w, h = size
    P = Pen((int(w * K * SS), int(h * K * SS)), K * SS)
    draw(P)
    im = P.im.resize((int(w * K), int(h * K)), Image.LANCZOS)
    path = os.path.join(OUT, name + ".png"); im.save(path)
    return {"file": name + ".png", "w": im.width, "h": im.height, "pivot": [pivot[0] * K, pivot[1] * K]}

def capsule(P, x, y0, y1, w0, w1, col):
    pts = limb((x, y0), (x, y1), 0, w0, w1)
    P.shape(pts, col, shade_of(col))
    P.shape(blob(x, y0, w0 / 2, w0 / 2), col, outline=False)
    P.line(bez((x - w0 / 2, y0), (x - w0 / 2, y0 - w0 * 0.6), (x + w0 / 2, y0 - w0 * 0.6), (x + w0 / 2, y0)), C.Pen((1, 1), 1).lw and 5.5)
    P.shape(blob(x, y1, w1 / 2, w1 / 2), col, shade_of(col))

def export_char(name, exprs):
    c = CAST[name]; skin = c["skin"] + (255,); top = c["top"] + (255,)
    sleeve = skin if name == "mummy" else top
    d = {"parts": {}}
    hr = 118 if name != "bablu" else 112
    # head variants: canvas 300x320, neck pivot at (150, 300)
    for e in exprs + ["blink"]:
        for m in range(5):
            if e == "blink" and m > 0: break
            def dr(P, e=e, m=m):
                C.draw_head_into(P, name, 150, 300 - hr * 0.82 - 10, hr, "normal" if e == "blink" else e, m, e == "blink")
            d["parts"][f"head_{e}_{m}"] = render(f"{name}_head_{e}_{m}", (300, 330), dr, (150, 300))
    # torso: canvas 220x200, hip pivot at (110, 180); neck at (110, 30)
    bw = 150 if name != "mummy" else 160; bh = 150
    def tor(P):
        cx, hip = 110, 180
        P.shape([(cx - 18, 10), (cx + 18, 10), (cx + 18, 50), (cx - 18, 50)], skin, shade_of(skin))   # neck
        P.shape(blob(cx, hip - bh * 0.45, bw / 2, bh * 0.62, squish=0.22), top, shade_of(top))
        sh_y = hip - bh * 0.92
        if name == "bablu":
            P.shape([(cx - 34, sh_y + 10), (cx + 34, sh_y + 10), (cx + 18, sh_y + 60), (cx - 18, sh_y + 60)], c["top2"] + (255,), outline=False)
            P.dot(cx, sh_y + 72, 16, (255, 215, 40, 255)); P.line(blob(cx, sh_y + 72, 16, 16), 4)
        if name == "mittar":
            P.shape(blob(cx, sh_y + 30, 38, 22), c["top2"] + (255,))
            for k in range(3): P.dot(cx, sh_y + 62 + k * 26, 6, INK)
        if name == "mummy":
            P.shape([(cx + 20, sh_y - 6), (cx + bw * 0.5, sh_y + 6), (cx - bw * 0.25, hip + 10), (cx - bw * 0.55, hip - 10)], c["top2"] + (255,), shade_of(c["top2"]))
    d["parts"]["torso"] = render(f"{name}_torso", (220, 225), tor, (110, 180))
    d["neck"] = [0, (180 - 50) * K]
    d["shoulder"] = [bw * 0.42 * K, (180 - (180 - bh * 0.92) - 26) * K]
    d["hip"] = [32 * K, 8 * K]
    # arm parts: upper (pivot top), lower (pivot top), hand (pivot centre)
    d["parts"]["upper_arm"] = render(f"{name}_uarm", (60, 116), lambda P: capsule(P, 30, 20, 88, 40, 36, sleeve), (30, 20))
    d["parts"]["lower_arm"] = render(f"{name}_larm", (60, 106), lambda P: capsule(P, 30, 18, 78, 36, 30, sleeve if name != "mummy" else skin), (30, 18))
    def hand(P):
        P.shape(blob(40, 40, 23, 23), skin, shade_of(skin)); P.line([(36, 32), (22, 24)], 4)
        if name == "mummy":
            for k in range(3): P.line([(17, 6 + k * 7), (63, 6 + k * 7)], 4.5, (255, 200, 40, 255) if k % 2 == 0 else (230, 40, 90, 255))
    d["parts"]["hand"] = render(f"{name}_hand", (80, 80), hand, (40, 14))
    d["upper_len"] = 68 * K; d["lower_len"] = 60 * K
    if name == "mummy":
        def skirt(P):
            P.shape([(40, 10), (180, 10), (208, 160), (12, 160)], top, shade_of(top))
            P.shape([(12, 134), (208, 134), (210, 160), (10, 160)], c["top2"] + (255,))
            for sx in (-1, 1): P.shape(blob(110 + sx * 42, 166, 30, 14), c["shoe"] + (255,), shade_of(c["shoe"] + (255,), 0.85))
        d["parts"]["skirt"] = render(f"{name}_skirt", (220, 190), skirt, (110, 20))
    else:
        d["parts"]["upper_leg"] = render(f"{name}_uleg", (70, 112), lambda P: capsule(P, 35, 16, 80, 52, 48, c["pants"] + (255,)), (35, 16))
        d["parts"]["lower_leg"] = render(f"{name}_lleg", (70, 100), lambda P: capsule(P, 35, 14, 70, 48, 44, c["pants"] + (255,)), (35, 14))
        def shoe(P):
            P.shape(blob(52, 28, 40, 22, squish=0.15), c["shoe"] + (255,), shade_of(c["shoe"] + (255,), 0.85))
        d["parts"]["shoe"] = render(f"{name}_shoe", (110, 60), shoe, (40, 12))
        d["upper_leg_len"] = 64 * K; d["lower_leg_len"] = 56 * K
    DB["chars"][name] = d

def export_props():
    def phone(P):
        P.shape([(10, 6), (50, 6), (50, 80), (10, 80)], (40, 40, 55, 255))
        P.shape([(16, 12), (44, 12), (44, 72), (16, 72)], (120, 220, 255, 255), outline=False)
    DB["phone"] = render("prop_phone", (60, 90), phone, (30, 70))
    def watch(P):
        P.shape([(8, 14), (52, 14), (52, 30), (8, 30)], (250, 210, 60, 255)); P.dot(30, 22, 5, INK)
    DB["watch"] = render("prop_watch", (60, 44), watch, (30, 22))

def export_bg():
    import numpy as np
    full = C.bedroom_bg(1080, 1920, 2)
    Image.fromarray(full.astype("uint8")).save(os.path.join(OUT, "bg_room.png"))
    DB["bg"] = {"file": "bg_room.png", "w": 1080, "h": 1920}
    # foreground plant (parallax layer)
    def plant(P):
        for k, (dx, dy, rr) in enumerate([(0, 0, 60), (-50, 30, 48), (52, 26, 50), (-20, -50, 45), (30, -40, 44)]):
            P.shape(blob(120 + dx, 120 + dy, rr, rr * 0.8), (70, 170, 90, 255), (50, 140, 70, 255))
        P.shape([(80, 190), (160, 190), (148, 280), (92, 280)], (220, 110, 60, 255), (190, 90, 50, 255))
    DB["fg_plant"] = render("fg_plant", (240, 300), plant, (120, 280))

export_char("bablu", ["lazy", "shock", "scared", "normal"])
export_char("mummy", ["angry", "sly", "normal"])
export_props(); export_bg()
def shadow(P):
    pass
import numpy as _np
yy, xx = _np.mgrid[0:60, 0:240]
a = _np.clip(1 - (((xx - 120) / 120.0) ** 2 + ((yy - 30) / 30.0) ** 2), 0, 1) ** 1.5 * 110
sh = _np.zeros((60, 240, 4), _np.uint8); sh[..., 3] = a.astype(_np.uint8)
Image.fromarray(sh).save(os.path.join(OUT, "shadow.png")); DB["shadow"] = {"file": "shadow.png", "w": 240, "h": 60, "pivot": [120, 30]}
json.dump(DB, open(os.path.join(OUT, "parts.json"), "w"), indent=1)
print(len(os.listdir(OUT)), "files")
