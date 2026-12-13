"""Channel branding in the house style: YouTube banner, profile picture, Facebook cover.
usage: python3 branding.py  -> branding/*.png"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from thumbs import speed, pose, font, INK, ROOT
from PIL import Image, ImageDraw

OUT = os.path.join(ROOT, "branding"); os.makedirs(OUT, exist_ok=True)
CAST = [("sharma_haww", 0.92), ("papa_angry", 0.96), ("mummy_chappal", 0.90), ("mittar_laugh", 1.0), ("bablu_happy", 0.86), ("dadi_savage", 0.80)]

def fit_text(d, xy, s, size, fill, maxw, anchor="mm"):
    while size > 20 and font(size).getlength(s) + 2 * max(6, size // 9) > maxw: size -= 4
    d.text(xy, s, font=font(size), fill=fill, stroke_width=max(6, size // 9), stroke_fill=INK, anchor=anchor)

def bg(W, H, cols, cy=0.5):
    base = Image.new("RGBA", (W, H), cols[1] + (255,))
    base.alpha_composite(speed(W, H, cols, cy).convert("RGBA").point(lambda v: v))   # stripes over a solid base
    # speed() leaves black gaps: fill them with the base colour
    px = base.load()
    return base

def stripes(W, H, c1, c2, cy=0.5):
    import math
    im = Image.new("RGBA", (W, H), c2 + (255,)); d = ImageDraw.Draw(im); cx, cy = W / 2, H * cy; R = 4000
    for k in range(0, 48, 2):
        a = k / 48 * 2 * math.pi; a2 = (k + 1) / 48 * 2 * math.pi
        d.polygon([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R), (cx + math.cos(a2) * R, cy + math.sin(a2) * R)], fill=c1 + (255,))
    return im

def banner(W, H, safe_w, safe_h, name, title_size, sub_size):
    im = stripes(W, H, (255, 170, 40), (255, 205, 70))
    cx, cy = W / 2, H / 2
    ch = safe_h * 0.95; left, right = CAST[:3], CAST[3:]
    for side, group in ((-1, left), (1, right)):          # 3 characters each side of the title, all inside the safe area
        for k, (p, r) in enumerate(group):
            sp = pose(p, ch * r)
            off = safe_w * (0.25 + 0.10 * (2 - k)) if side == -1 else safe_w * (0.25 + 0.10 * k)
            x = cx + side * off
            im.alpha_composite(sp, (int(x - sp.width / 2), int(cy + safe_h / 2 - sp.height)))
    d = ImageDraw.Draw(im)
    fit_text(d, (cx, cy - safe_h * 0.14), "MODE", title_size, (255, 255, 255), safe_w * 0.30)
    fit_text(d, (cx, cy + safe_h * 0.10), "MITTAR", title_size, (255, 255, 255), safe_w * 0.30)
    fit_text(d, (cx, cy + safe_h * 0.36), "हर इंडियन घर की कॉमेडी", sub_size, (255, 236, 90), safe_w * 0.30)
    im.convert("RGB").save(os.path.join(OUT, name), quality=95)

def profile(S, name):
    im = stripes(S, S, (230, 60, 40), (255, 150, 30))
    m = pose("mittar_laugh", S * 2.1)                 # big face crop: head fills the circle
    im.alpha_composite(m, (int(S / 2 - m.width / 2), int(S * 0.06)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((S * 0.12, S * 0.74, S * 0.88, S * 0.93), int(S * 0.08), fill=(255, 220, 60), outline=INK, width=int(S * 0.012))
    fit_text(d, (S / 2, S * 0.835), "MODE MITTAR", int(S * 0.12), (255, 255, 255), S * 0.70)
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse((0, 0, S, S), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0)); out.paste(im, (0, 0), mask)
    out.save(os.path.join(OUT, name))
    im.convert("RGB").save(os.path.join(OUT, name.replace(".png", "_square.jpg")), quality=95)

if __name__ == "__main__":
    banner(2560, 1440, 1546, 423, "youtube_banner_2560x1440.jpg", 150, 80)
    banner(1640, 624, 1500, 520, "facebook_cover_1640x624.jpg", 150, 80)
    profile(800, "profile_800.png")
    print("ok")
