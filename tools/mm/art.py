"""Procedural art for Mode Mittar: sets (backgrounds), props, emotes and the bhoot.

Everything is drawn with Pillow shapes, so it is original and needs no licence.
If a hand-made file exists it wins: `backgrounds/<set>.png` (1080x1920) or
`props/<name>.png` (transparent). Drop better art there any time.
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H = 1080, 1920
FONT_DIR = ROOT / "branding" / "fonts"

NAVY = (14, 20, 54)
ORANGE = (255, 139, 37)
TEAL = (36, 200, 193)
CREAM = (255, 247, 232)
YELLOW = (255, 214, 64)
RED = (226, 59, 59)
BLUE = (79, 123, 224)
INK = (12, 14, 30)


# ---------------------------------------------------------------- fonts
@lru_cache(maxsize=64)
def font(size: int, weight: str = "ExtraBold") -> ImageFont.FreeTypeFont:
    path = FONT_DIR / "Baloo2[wght].ttf"
    f = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


# ---------------------------------------------------------------- helpers
def vgrad(top, bottom, w=W, h=H) -> Image.Image:
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = np.array(top, np.float32)[None, None, :]
    b = np.array(bottom, np.float32)[None, None, :]
    arr = (a * (1 - t) + b * t).astype(np.uint8)
    return Image.fromarray(np.broadcast_to(arr, (h, w, 3)).copy(), "RGB").convert("RGBA")


def glow(img: Image.Image, box, color, blur=90):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=color)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def vignette(img: Image.Image, strength=150):
    w, h = img.size
    y, x = np.ogrid[:h, :w]
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h * 0.45) / (h / 2)) ** 2)
    a = np.clip((d - 0.65) / 0.7, 0, 1) * strength
    v = Image.fromarray(np.dstack([np.zeros((h, w, 3), np.uint8), a.astype(np.uint8)]), "RGBA")
    img.alpha_composite(v)


def finish_set(img: Image.Image, blur=3.0) -> Image.Image:
    """Soften the set so the 3D characters pop (shallow depth-of-field look)."""
    img = img.filter(ImageFilter.GaussianBlur(blur))
    vignette(img)
    return img


def floor(d: ImageDraw.ImageDraw, y, color, line=None):
    d.rectangle((0, y, W, H), fill=color)
    if line:
        d.line((0, y, W, y), fill=line, width=6)


# ---------------------------------------------------------------- sets
def set_room():
    img = vgrad((58, 70, 120), (34, 40, 78))
    d = ImageDraw.Draw(img, "RGBA")
    # window with night city
    d.rounded_rectangle((90, 260, 470, 720), 18, fill=(20, 30, 70), outline=(200, 180, 140), width=14)
    for i in range(14):
        x = 110 + (i * 37) % 340
        d.rectangle((x, 560 - (i * 53) % 220, x + 26, 715), fill=(30, 40, 90))
        for j in range(4):
            d.rectangle((x + 6, 580 - (i * 53) % 220 + j * 34, x + 14, 590 - (i * 53) % 220 + j * 34), fill=(255, 214, 120, 200))
    d.line((280, 260, 280, 720), fill=(200, 180, 140), width=10)
    d.ellipse((380, 300, 440, 360), fill=(255, 250, 220))
    # posters + shelf
    d.rounded_rectangle((640, 250, 900, 560), 10, fill=(255, 139, 37, 230))
    d.text((770, 340), "TEAM", font=font(64), fill=NAVY, anchor="mm")
    d.text((770, 420), "BABLU", font=font(64), fill=CREAM, anchor="mm")
    d.rectangle((600, 640, 1010, 660), fill=(150, 110, 80))
    for k, c in enumerate([(220, 80, 80), (80, 160, 220), (240, 200, 80), (120, 200, 140), (200, 120, 220)]):
        d.rectangle((620 + k * 70, 560, 670 + k * 70, 640), fill=c)
    # bed and floor
    floor(d, 1180, (90, 60, 50), (130, 90, 70))
    d.rounded_rectangle((-40, 1040, 520, 1240), 30, fill=(70, 120, 200))
    d.rounded_rectangle((-40, 990, 220, 1080), 30, fill=(240, 240, 250))
    return finish_set(img)


def set_cafe():
    img = vgrad((96, 60, 40), (50, 30, 26))
    d = ImageDraw.Draw(img, "RGBA")
    glow(img, (100, 100, 1000, 800), (255, 190, 110, 90), 140)
    d = ImageDraw.Draw(img, "RGBA")
    # menu board
    d.rounded_rectangle((120, 200, 960, 700), 24, fill=(30, 36, 32), outline=(160, 110, 60), width=16)
    d.text((540, 270), "मोड कैफ़े", font=font(78), fill=CREAM, anchor="mm")
    items = [("चाय", "₹30"), ("कॉफ़ी", "₹120"), ("समोसा", "₹40"), ("सैंडविच", "₹150"), ("FREE WI-FI*", "")]
    for i, (a, b) in enumerate(items):
        y = 360 + i * 66
        d.text((200, y), a, font=font(50, "SemiBold"), fill=(240, 230, 200), anchor="lm")
        d.text((880, y), b, font=font(50, "SemiBold"), fill=YELLOW, anchor="rm")
    d.text((880, 670), "*शर्तें लागू", font=font(30, "Medium"), fill=(200, 190, 170), anchor="rm")
    # hanging lamps
    for x in (230, 540, 850):
        d.line((x, 0, x, 120), fill=(40, 30, 20), width=5)
        d.pieslice((x - 60, 90, x + 60, 190), 180, 360, fill=(255, 190, 90))
    # counter
    floor(d, 1150, (70, 44, 30), (150, 100, 60))
    d.rectangle((0, 1050, W, 1160), fill=(130, 82, 50))
    d.rectangle((0, 1040, W, 1062), fill=(190, 130, 80))
    return finish_set(img)


def set_street():
    img = vgrad((20, 26, 70), (60, 40, 90))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((780, 150, 900, 270), fill=(255, 248, 220))
    for i, (x, w, h) in enumerate([(0, 260, 700), (240, 220, 820), (440, 300, 650), (720, 360, 760)]):
        d.rectangle((x, 1150 - h, x + w, 1150), fill=(35 + i * 6, 34, 80 + i * 8))
        for r in range(int(h / 90)):
            for c in range(int(w / 70)):
                if (r * 7 + c * 3 + i) % 4:
                    d.rectangle((x + 20 + c * 70, 1150 - h + 30 + r * 90, x + 50 + c * 70, 1150 - h + 70 + r * 90), fill=(255, 205, 110, 210))
    d.rounded_rectangle((470, 520, 800, 620), 14, fill=(255, 60, 120), outline=CREAM, width=6)
    d.text((635, 570), "OPEN 24x7", font=font(54), fill=CREAM, anchor="mm")
    floor(d, 1150, (40, 40, 50), (90, 90, 110))
    for x in range(0, W, 180):
        d.rectangle((x + 30, 1500, x + 130, 1520), fill=(230, 220, 120))
    return finish_set(img)


def set_classroom():
    img = vgrad((214, 200, 170), (180, 160, 130))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((90, 220, 990, 720), fill=(36, 70, 52), outline=(120, 80, 50), width=22)
    d.text((540, 330), "आज का टेस्ट", font=font(72), fill=CREAM, anchor="mm")
    d.text((540, 450), "2 + 2 = ?", font=font(90), fill=(250, 250, 220), anchor="mm")
    d.text((540, 590), "(पढ़ाई ज़रूरी है)", font=font(46, "SemiBold"), fill=(230, 230, 200), anchor="mm")
    d.ellipse((870, 80, 990, 200), fill=CREAM, outline=INK, width=8)
    d.line((930, 140, 930, 100), fill=INK, width=6)
    d.line((930, 140, 960, 150), fill=INK, width=6)
    floor(d, 1150, (150, 110, 80), (110, 80, 60))
    for x in (60, 420, 780):
        d.rectangle((x, 1080, x + 260, 1120), fill=(120, 80, 50))
    return finish_set(img)


def set_haunted():
    img = vgrad((10, 12, 30), (40, 24, 60))
    d = ImageDraw.Draw(img, "RGBA")
    glow(img, (600, 60, 1060, 520), (180, 200, 255, 90), 120)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((740, 140, 920, 320), fill=(235, 240, 255))
    d.ellipse((700, 125, 870, 295), fill=(13, 14, 34))
    # old house silhouette
    d.polygon([(40, 1150), (40, 620), (300, 420), (560, 620), (560, 1150)], fill=(18, 16, 34))
    d.rectangle((420, 470, 480, 600), fill=(18, 16, 34))
    for (x, y) in [(110, 700), (380, 700), (110, 900), (380, 900)]:
        d.rectangle((x, y, x + 90, y + 120), fill=(255, 200, 90, 160))
        d.line((x + 45, y, x + 45, y + 120), fill=(18, 16, 34), width=8)
    d.rectangle((250, 950, 350, 1150), fill=(60, 30, 20))
    # dead tree + cobweb
    d.line((900, 1150, 880, 700), fill=(20, 16, 30), width=40)
    for a, b in [((880, 800), (760, 640)), ((885, 760), (1010, 600)), ((870, 900), (760, 820))]:
        d.line((a, b), fill=(20, 16, 30), width=18)
    for r in range(40, 220, 45):
        d.arc((-r, -r, r, r), 0, 90, fill=(200, 200, 220, 120), width=3)
    for ang in range(0, 91, 18):
        d.line((0, 0, 220 * math.cos(math.radians(ang)), 220 * math.sin(math.radians(ang))), fill=(200, 200, 220, 120), width=3)
    floor(d, 1150, (22, 20, 30), (60, 50, 80))
    img = finish_set(img, 2.0)
    fog = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(fog)
    for i in range(7):
        fd.ellipse((-200 + i * 190, 1050 + (i % 2) * 60, 200 + i * 190, 1260 + (i % 2) * 60), fill=(170, 170, 210, 60))
    img.alpha_composite(fog.filter(ImageFilter.GaussianBlur(40)))
    return img


def set_kitchen():
    img = vgrad((250, 236, 214), (226, 206, 178))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(200, 760, 80):
        for x in range(0, W, 80):
            d.rectangle((x + 2, y + 2, x + 78, y + 78), outline=(210, 200, 190), width=3)
    d.rectangle((640, 200, 1000, 520), fill=(180, 120, 70), outline=(140, 90, 50), width=10)
    d.line((820, 200, 820, 520), fill=(140, 90, 50), width=8)
    d.ellipse((140, 260, 300, 420), fill=CREAM, outline=INK, width=8)
    d.line((220, 340, 220, 290), fill=INK, width=6)
    d.line((220, 340, 255, 360), fill=INK, width=6)
    floor(d, 1150, (160, 120, 90), (120, 90, 70))
    d.rectangle((0, 960, W, 1160), fill=(110, 140, 160))
    d.rectangle((0, 940, W, 975), fill=(200, 200, 205))
    d.rounded_rectangle((120, 860, 360, 950), 20, fill=(70, 70, 80))
    return finish_set(img)


def set_wedding():
    img = vgrad((120, 20, 60), (60, 10, 40))
    d = ImageDraw.Draw(img, "RGBA")
    glow(img, (60, 200, 1020, 900), (255, 170, 80, 110), 160)
    d = ImageDraw.Draw(img, "RGBA")
    for row in range(3):
        y0 = 120 + row * 90
        for x in range(-40, W + 40, 60):
            y = y0 + 30 * math.sin((x + row * 40) / 90)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=[(255, 220, 90), (255, 140, 60), (255, 250, 200)][row])
    for x in (60, 1020):
        for k in range(14):
            d.ellipse((x - 26, 380 + k * 52, x + 26, 432 + k * 52), fill=(255, 160, 40) if k % 2 else (255, 220, 70))
    d.rounded_rectangle((260, 420, 820, 760), 40, fill=(200, 40, 80), outline=(255, 210, 90), width=12)
    d.text((540, 540), "शुभ विवाह", font=font(96), fill=(255, 225, 120), anchor="mm")
    d.text((540, 660), "पप्पू संग पिंकी", font=font(60, "Bold"), fill=CREAM, anchor="mm")
    floor(d, 1150, (110, 20, 40), (255, 190, 80))
    return finish_set(img)


def set_gym():
    img = vgrad((60, 64, 74), (30, 32, 40))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 200, W, 230), fill=(240, 60, 60))
    d.text((540, 380), "NO PAIN", font=font(120), fill=(240, 240, 240, 220), anchor="mm")
    d.text((540, 520), "NO GAIN", font=font(120), fill=(240, 60, 60, 230), anchor="mm")
    for x in (120, 760):
        d.rectangle((x, 760, x + 200, 790), fill=(160, 160, 170))
        d.rectangle((x - 30, 720, x + 10, 830), fill=(30, 30, 30))
        d.rectangle((x + 190, 720, x + 230, 830), fill=(30, 30, 30))
    floor(d, 1150, (40, 40, 46), (240, 60, 60))
    return finish_set(img)


def set_park():
    img = vgrad((140, 210, 255), (200, 235, 255))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((780, 120, 960, 300), fill=(255, 230, 120))
    for cx, cy in [(220, 260), (600, 200)]:
        for dx in (-70, 0, 70):
            d.ellipse((cx + dx - 90, cy - 50, cx + dx + 90, cy + 50), fill=(255, 255, 255, 230))
    for x in (120, 520, 900):
        d.rectangle((x - 22, 640, x + 22, 1150), fill=(110, 70, 40))
        d.ellipse((x - 170, 380, x + 170, 720), fill=(70, 170, 80))
    floor(d, 1100, (90, 180, 90), (70, 150, 70))
    d.rounded_rectangle((330, 1020, 750, 1080), 16, fill=(160, 100, 50))
    return finish_set(img)


def set_studio():
    img = vgrad((5, 10, 31), (13, 40, 83))
    glow(img, (180, 210, 1080, 1350), (44, 122, 231, 80), 150)
    glow(img, (-300, 750, 660, 1850), (234, 88, 48, 50), 150)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((33, 36, W - 33, H - 33), 54, outline=(69, 196, 255, 125), width=5)
    floor(d, 1575, (7, 14, 31, 210), (74, 196, 255, 125))
    return finish_set(img, 1.0)


SETS = {
    "room": set_room, "cafe": set_cafe, "street": set_street, "classroom": set_classroom,
    "haunted": set_haunted, "kitchen": set_kitchen, "wedding": set_wedding, "gym": set_gym,
    "park": set_park, "studio": set_studio,
}


@lru_cache(maxsize=16)
def background(name: str) -> Image.Image:
    custom = ROOT / "backgrounds" / f"{name}.png"
    if custom.exists():
        return Image.open(custom).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    if name not in SETS:
        raise KeyError(f"Unknown set '{name}'. Options: {', '.join(SETS)}")
    return SETS[name]()


# ---------------------------------------------------------------- foreground table
@lru_cache(maxsize=8)
def table_image(style: str = "wood") -> Image.Image:
    """Foreground table the trio stand behind; props rest on its top edge (y = TABLE_TOP)."""
    top, front, edge = {
        "wood": ((176, 116, 70), (128, 80, 46), (210, 150, 96)),
        "steel": ((190, 196, 206), (120, 126, 140), (230, 236, 244)),
        "dhaba": ((60, 130, 170), (40, 90, 120), (120, 190, 220)),
    }.get(style, ((176, 116, 70), (128, 80, 46), (210, 150, 96)))
    th = H - 1150 + 20
    im = Image.new("RGBA", (W, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 40, W, th), fill=front)
    d.polygon([(0, 40), (W, 40), (W - 40, 0), (40, 0)], fill=top)
    d.line((0, 40, W, 40), fill=edge, width=8)
    for x in range(60, W, 180):
        d.line((x, 60, x + 40, th), fill=front[:1] + (front[1] - 14, front[2] - 10), width=3)
    shadow = Image.new("RGBA", (W, th + 40), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((0, 30, W, th + 40), fill=(0, 0, 0, 90))
    out = Image.new("RGBA", (W, th + 40), (0, 0, 0, 0))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(16)), (0, -10))
    out.alpha_composite(im, (0, 20))
    return out


TABLE_Y = 1150  # where the table image is pasted; its top surface is about TABLE_Y + 30


# ---------------------------------------------------------------- props
def _canvas(size=400):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im, "RGBA")


def prop_samosa():
    """A proper golden samosa: shaded pyramid, crimped edge, on a small plate with chutney."""
    im, d = _canvas()
    d.ellipse((20, 300, 380, 385), fill=(236, 242, 250), outline=(150, 190, 225), width=6)
    d.ellipse((290, 318, 350, 352), fill=(60, 150, 60))
    left, right, top, base = (70, 330), (330, 330), (205, 60), (215, 352)
    d.polygon([left, top, base], fill=(214, 128, 38))
    d.polygon([top, right, base], fill=(244, 170, 70))
    d.line([left, top, right], fill=(170, 95, 25), width=6)
    for k in range(9):
        t = k / 8
        x = left[0] + (top[0] - left[0]) * t
        y = left[1] + (top[1] - left[1]) * t
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(232, 150, 55), outline=(170, 95, 25), width=2)
    for k in range(18):
        x, y = 150 + (k * 47) % 150, 180 + (k * 31) % 140
        d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=(255, 214, 140))
    d.arc((150, 120, 260, 230), 200, 280, fill=(255, 235, 190), width=6)
    return im


def prop_wifi():
    im, d = _canvas()
    for i, r in enumerate((180, 125, 70)):
        d.arc((200 - r, 260 - r, 200 + r, 260 + r), 225, 315, fill=TEAL, width=34)
    d.ellipse((175, 235, 225, 285), fill=TEAL)
    return im


def prop_phone():
    im, d = _canvas()
    d.rounded_rectangle((110, 20, 290, 380), 30, fill=(20, 22, 30), outline=(180, 190, 210), width=8)
    d.rounded_rectangle((126, 50, 274, 340), 14, fill=(60, 130, 230))
    d.ellipse((190, 352, 210, 372), fill=(180, 190, 210))
    return im


def prop_chai():
    im, d = _canvas()
    d.polygon([(110, 130), (290, 130), (265, 350), (135, 350)], fill=(240, 240, 245), outline=(180, 180, 190))
    d.rectangle((118, 140, 282, 175), fill=(190, 120, 60))
    for x in (160, 200, 240):
        d.arc((x - 20, 40, x + 20, 120), 200, 340, fill=(240, 240, 255, 200), width=6)
    return im


def prop_chappal():
    im, d = _canvas()
    d.ellipse((110, 30, 290, 380), fill=(60, 120, 220), outline=(30, 60, 140), width=8)
    d.line((140, 140, 200, 200), fill=(250, 250, 250), width=18)
    d.line((260, 140, 200, 200), fill=(250, 250, 250), width=18)
    return im


def prop_rupee():
    im, d = _canvas()
    d.ellipse((50, 50, 350, 350), fill=(255, 205, 60), outline=(200, 140, 20), width=14)
    d.text((200, 205), "₹", font=font(220), fill=(170, 110, 10), anchor="mm")
    return im


def prop_cake():
    im, d = _canvas()
    d.rectangle((80, 200, 320, 350), fill=(250, 200, 220))
    d.rectangle((80, 200, 320, 240), fill=(255, 255, 255))
    for x in (140, 200, 260):
        d.rectangle((x - 6, 130, x + 6, 200), fill=(120, 190, 255))
        d.ellipse((x - 12, 100, x + 12, 135), fill=(255, 190, 60))
    return im


def prop_gift():
    im, d = _canvas()
    d.rectangle((70, 150, 330, 360), fill=(220, 50, 70))
    d.rectangle((185, 150, 215, 360), fill=(255, 215, 80))
    d.rectangle((70, 230, 330, 260), fill=(255, 215, 80))
    d.ellipse((120, 80, 200, 160), outline=(255, 215, 80), width=18)
    d.ellipse((200, 80, 280, 160), outline=(255, 215, 80), width=18)
    return im


def prop_plate():
    im, d = _canvas()
    d.ellipse((30, 170, 370, 290), fill=(237, 244, 255), outline=(101, 180, 230), width=8)
    return im


def prop_bucket():
    im, d = _canvas()
    d.polygon([(90, 140), (310, 140), (280, 360), (120, 360)], fill=(60, 140, 230), outline=(30, 80, 160))
    d.ellipse((90, 120, 310, 170), fill=(150, 220, 255), outline=(30, 80, 160), width=6)
    d.arc((90, 40, 310, 260), 200, 340, fill=(100, 100, 110), width=8)
    return im


def prop_letter_b():
    im, d = _canvas()
    d.rounded_rectangle((40, 20, 360, 380), 20, fill=(200, 160, 110), outline=(140, 100, 60), width=10)
    d.text((200, 210), "B", font=font(330), fill=(90, 60, 30), anchor="mm")
    return im


def prop_router():
    im, d = _canvas()
    d.rounded_rectangle((60, 220, 340, 320), 24, fill=(240, 240, 245), outline=(150, 150, 160), width=6)
    for x in (110, 290):
        d.rectangle((x - 8, 60, x + 8, 230), fill=(60, 60, 70))
    for k in range(4):
        d.ellipse((120 + k * 45, 260, 140 + k * 45, 280), fill=(60, 220, 120))
    return im


def prop_camera():
    im, d = _canvas()
    d.rounded_rectangle((50, 120, 350, 330), 30, fill=(40, 40, 50))
    d.rectangle((140, 90, 260, 130), fill=(40, 40, 50))
    d.ellipse((140, 150, 260, 270), fill=(90, 140, 220), outline=(200, 200, 210), width=12)
    return im


def prop_dumbbell():
    im, d = _canvas()
    d.rectangle((90, 185, 310, 215), fill=(170, 170, 180))
    for x in (60, 290):
        d.rounded_rectangle((x, 120, x + 50, 280), 10, fill=(30, 30, 35))
    return im


def prop_shake():
    im, d = _canvas()
    d.polygon([(130, 80), (270, 80), (250, 370), (150, 370)], fill=(150, 90, 60), outline=(240, 240, 250))
    d.rectangle((120, 60, 280, 90), fill=(240, 240, 250))
    d.line((230, 0, 210, 80), fill=(255, 80, 120), width=12)
    return im


def prop_popcorn():
    im, d = _canvas()
    d.polygon([(100, 150), (300, 150), (270, 380), (130, 380)], fill=(240, 240, 240))
    for x in (130, 175, 225, 270):
        d.rectangle((x - 10, 150, x + 10, 380), fill=(220, 50, 60))
    for k in range(9):
        cx, cy = 120 + (k * 23) % 170, 110 + (k * 37) % 60
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(255, 245, 200))
    return im


PROPS = {
    "samosa": prop_samosa, "wifi": prop_wifi, "phone": prop_phone, "chai": prop_chai, "chappal": prop_chappal,
    "rupee": prop_rupee, "cake": prop_cake, "gift": prop_gift, "plate": prop_plate, "bucket": prop_bucket,
    "letter_b": prop_letter_b, "router": prop_router, "camera": prop_camera, "dumbbell": prop_dumbbell,
    "shake": prop_shake, "popcorn": prop_popcorn,
}


def prop_sign(label: str = "मत छूना!") -> Image.Image:
    """A small handwritten table sign (folded card)."""
    im, d = _canvas()
    d.polygon([(40, 300), (360, 300), (330, 120), (70, 120)], fill=(255, 250, 230), outline=(120, 100, 70))
    f = font(64 if len(label) < 10 else 48, "Bold")
    d.text((200, 212), label, font=f, fill=(200, 40, 40), anchor="mm")
    return im


@lru_cache(maxsize=64)
def prop_image(name: str, size: int, label: str = "") -> Image.Image:
    custom = ROOT / "props" / f"{name}.png"
    if name == "sign":
        im = prop_sign(label or "मत छूना!")
    elif custom.exists():
        im = Image.open(custom).convert("RGBA")
    elif name in PROPS:
        im = PROPS[name]()
    else:
        raise KeyError(f"Unknown prop '{name}'. Options: {', '.join(PROPS)}")
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 120), (0, 0), im.getchannel("A"))
    out = Image.new("RGBA", (im.width + 30, im.height + 30), (0, 0, 0, 0))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)), (14, 18))
    out.alpha_composite(im, (0, 0))
    return out.resize((size, size), Image.Resampling.LANCZOS)


def draw_bill(amount: int, items: list[str], width=560) -> Image.Image:
    """A receipt that grows with the item list; total printed big."""
    rows = max(1, len(items))
    h = 260 + rows * 58 + 150
    im = Image.new("RGBA", (width + 30, h + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((22, 28, width + 22, h + 28), fill=(0, 0, 0, 90))
    d.rectangle((0, 0, width, h), fill=(255, 253, 244))
    zig = [(x, h + (14 if (x // 28) % 2 else 0)) for x in range(0, width + 1, 28)]
    d.polygon([(0, h)] + zig + [(width, h)], fill=(255, 253, 244))
    d.text((width // 2, 60), "बिल", font=font(68), fill=INK, anchor="mm")
    d.line((30, 110, width - 30, 110), fill=(150, 150, 150), width=3)
    y = 150
    for it in items[-8:]:
        d.text((40, y), it, font=font(40, "SemiBold"), fill=(50, 50, 60), anchor="lm")
        y += 58
    d.line((30, y + 10, width - 30, y + 10), fill=(150, 150, 150), width=3)
    d.text((40, y + 75), "TOTAL", font=font(54), fill=INK, anchor="lm")
    d.text((width - 40, y + 75), f"₹{amount:,}", font=font(72), fill=(210, 40, 40), anchor="rm")
    return im


# ---------------------------------------------------------------- emotes
def draw_emote(canvas: Image.Image, kind: str, cx: float, cy: float, r: float, u: float, t: float):
    """Draw an anime emote near a head at (cx, cy) with head radius r. u = 0..1 beat progress."""
    d = ImageDraw.Draw(canvas, "RGBA")
    pop = min(1.0, u * 6)
    s = r * (0.6 + 0.4 * pop)
    if kind == "sweat":
        x, y = cx + r * 0.95, cy - r * 0.2 + (t * 120 % (r * 0.6))
        d.polygon([(x, y - s * 0.45), (x - s * 0.22, y), (x + s * 0.22, y)], fill=(140, 210, 255, 240))
        d.ellipse((x - s * 0.22, y - s * 0.15, x + s * 0.22, y + s * 0.28), fill=(140, 210, 255, 240), outline=(255, 255, 255, 200), width=3)
    elif kind == "anger":
        x, y = cx + r * 0.8, cy - r * 0.9
        k = s * 0.5 * (1 + 0.15 * math.sin(t * 30))
        for ang in (45, 135, 225, 315):
            a = math.radians(ang)
            p1 = (x + math.cos(a) * k * 0.25, y + math.sin(a) * k * 0.25)
            p2 = (x + math.cos(a) * k, y + math.sin(a) * k)
            d.line((p1, p2), fill=(240, 40, 40, 255), width=max(6, int(k * 0.22)))
    elif kind == "sparkle":
        for i, (dx, dy, sz) in enumerate([(-1.1, -0.9, 0.35), (1.1, -1.0, 0.45), (1.3, 0.1, 0.25)]):
            x, y = cx + dx * r, cy + dy * r
            k = s * sz * (0.7 + 0.3 * math.sin(t * 9 + i))
            d.polygon([(x, y - k), (x + k * 0.25, y - k * 0.25), (x + k, y), (x + k * 0.25, y + k * 0.25),
                       (x, y + k), (x - k * 0.25, y + k * 0.25), (x - k, y), (x - k * 0.25, y - k * 0.25)], fill=(255, 236, 120, 255))
    elif kind == "shock":
        for ang in range(200, 341, 28):
            a = math.radians(ang)
            r0, r1 = r * 1.15, r * (1.15 + 0.55 * pop)
            d.line((cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1), fill=(255, 255, 255, 240), width=9)
    elif kind == "question":
        d.text((cx + r * 1.0, cy - r * 1.1), "?", font=font(int(s * 1.6)), fill=(255, 230, 90), anchor="mm", stroke_width=6, stroke_fill=INK)
    elif kind == "exclaim":
        d.text((cx + r * 1.0, cy - r * 1.1), "!", font=font(int(s * 1.7)), fill=(255, 80, 80), anchor="mm", stroke_width=6, stroke_fill=INK)
    elif kind == "tears":
        for side in (-1, 1):
            x = cx + side * r * 0.35
            for k in range(3):
                y = cy + r * 0.1 + ((t * 300 + k * 60) % (r * 1.4))
                d.ellipse((x - 9, y - 12, x + 9, y + 12), fill=(120, 200, 255, 220))
    elif kind == "heart":
        y = cy - r * 1.2 - (t * 40 % 40)
        x = cx + r * 0.9
        k = s * 0.35
        d.ellipse((x - k, y - k, x, y), fill=(255, 80, 120))
        d.ellipse((x, y - k, x + k, y), fill=(255, 80, 120))
        d.polygon([(x - k, y - k * 0.4), (x + k, y - k * 0.4), (x, y + k * 0.9)], fill=(255, 80, 120))
    elif kind == "zzz":
        for i in range(3):
            d.text((cx + r * (0.9 + i * 0.35), cy - r * (0.8 + i * 0.45) - (t * 30 % 20)), "Z", font=font(int(s * (0.6 + i * 0.25))), fill=(220, 230, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
    elif kind == "idea":
        x, y = cx, cy - r * 1.55
        glow_r = s * 0.7 * (1 + 0.1 * math.sin(t * 12))
        d.ellipse((x - glow_r, y - glow_r, x + glow_r, y + glow_r), fill=(255, 240, 140, 120))
        d.ellipse((x - s * 0.35, y - s * 0.4, x + s * 0.35, y + s * 0.25), fill=(255, 230, 90), outline=INK, width=4)
        d.rectangle((x - s * 0.15, y + s * 0.25, x + s * 0.15, y + s * 0.45), fill=(150, 150, 160), outline=INK, width=3)
    elif kind == "money":
        for i in range(3):
            x = cx + (i - 1) * r * 0.9
            y = cy - r * 1.3 - ((t * 160 + i * 50) % (r * 0.8))
            d.text((x, y), "₹", font=font(int(s * 0.8)), fill=(80, 220, 120), anchor="mm", stroke_width=4, stroke_fill=INK)
    elif kind == "halo":
        y = cy - r * 1.25 + 6 * math.sin(t * 4)
        d.ellipse((cx - r * 0.75, y - r * 0.2, cx + r * 0.75, y + r * 0.2), outline=(255, 236, 120, 255), width=max(6, int(r * 0.12)))
    elif kind == "rain":
        y0 = cy - r * 1.9
        for dx, rr in ((-0.6, 0.45), (0, 0.6), (0.6, 0.45)):
            d.ellipse((cx + dx * r - rr * r, y0 - rr * r * 0.7, cx + dx * r + rr * r, y0 + rr * r * 0.7), fill=(110, 120, 140, 240))
        for k in range(7):
            x = cx - r * 0.9 + k * r * 0.3
            yy = y0 + r * 0.4 + ((t * 600 + k * 37) % (r * 1.2))
            d.line((x, yy, x - 6, yy + 22), fill=(140, 190, 255, 230), width=5)
    elif kind == "stars":
        n_on = min(5, int(u * 12) + 1)
        for k in range(5):
            x = cx + (k - 2) * r * 0.62
            y = cy - r * 1.45
            k2 = r * 0.28
            pts = []
            for j in range(10):
                rad = k2 if j % 2 == 0 else k2 * 0.45
                a = math.radians(-90 + j * 36)
                pts.append((x + math.cos(a) * rad, y + math.sin(a) * rad))
            d.polygon(pts, fill=(255, 214, 64, 255) if k < n_on else (90, 90, 110, 200), outline=INK)
    elif kind == "drool":
        x, y = cx + r * 0.15, cy + r * 0.55
        ln = r * 0.5 * min(1.0, u * 3)
        d.line((x, y, x, y + ln), fill=(190, 230, 255, 230), width=7)
        d.ellipse((x - 7, y + ln - 7, x + 7, y + ln + 7), fill=(190, 230, 255, 230))
    elif kind == "cold":
        for i in range(5):
            a = t * 2 + i * 1.25
            x, y = cx + math.cos(a) * r * 1.3, cy + math.sin(a) * r * 0.6 - r * 0.3
            k = s * 0.22
            for ang in (0, 60, 120):
                a2 = math.radians(ang)
                d.line((x - math.cos(a2) * k, y - math.sin(a2) * k, x + math.cos(a2) * k, y + math.sin(a2) * k), fill=(210, 240, 255, 240), width=5)


# ---------------------------------------------------------------- bhoot
def draw_bhoot(height: int, mouth: float, t: float, mood: str = "neutral", style: str = "classic") -> Image.Image:
    """Original white-sheet ghost. mouth 0..1 drives the lip-sync.

    style "bhootu": the recurring haveli ghost Bhootu (handlebar moustache, little orange pagdi);
    mood "spicy" turns him red with steam puffs."""
    w = int(height * 0.72)
    im = Image.new("RGBA", (w, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    body_bottom = height * 0.9
    pts = []
    n = 7
    for i in range(n * 8 + 1):
        x = w * 0.06 + (w * 0.88) * i / (n * 8)
        y = body_bottom + height * 0.05 * math.sin(i / 8 * 2 * math.pi + t * 5)
        pts.append((x, y))
    body = (245, 247, 255, 235)
    if style == "bhootu":
        body = (236, 232, 255, 238)
    if mood == "spicy":
        body = (255, 120, 100, 240)
    d.polygon([(w * 0.06, height * 0.35)] + pts + [(w * 0.94, height * 0.35)], fill=body)
    d.ellipse((w * 0.06, height * 0.02, w * 0.94, height * 0.7), fill=body)
    ey = height * 0.3
    eye_h = height * (0.11 if mood != "shock" else 0.15)
    for ex in (w * 0.36, w * 0.64):
        d.ellipse((ex - w * 0.075, ey - eye_h / 2, ex + w * 0.075, ey + eye_h / 2), fill=INK)
        d.ellipse((ex - w * 0.03, ey - eye_h * 0.35, ex, ey - eye_h * 0.1), fill=(255, 255, 255))
    if mood in ("sad", "angry"):
        for ex, sgn in ((w * 0.36, 1), (w * 0.64, -1)):
            tilt = 1 if mood == "angry" else -1
            d.line((ex - w * 0.09, ey - eye_h * 0.75 - sgn * tilt * 12, ex + w * 0.09, ey - eye_h * 0.75 + sgn * tilt * 12), fill=INK, width=10)
    for ex in (w * 0.26, w * 0.74):
        d.ellipse((ex - w * 0.06, ey + eye_h * 0.6, ex + w * 0.06, ey + eye_h * 0.9), fill=(255, 150, 170, 140))
    mh = height * (0.02 + 0.09 * mouth)
    my = height * 0.46
    d.ellipse((w * 0.5 - w * 0.07, my - mh / 2, w * 0.5 + w * 0.07, my + mh / 2), fill=(40, 20, 40))
    if style == "bhootu":
        # handlebar moustache: two curled lobes over the mouth
        mt = my - height * 0.045
        for sgn in (-1, 1):
            cx = w * 0.5 + sgn * w * 0.12
            d.ellipse((cx - w * 0.13, mt - height * 0.03, cx + w * 0.13, mt + height * 0.035), fill=INK)
            tip = w * 0.5 + sgn * w * 0.27
            d.ellipse((tip - w * 0.05, mt - height * 0.075, tip + w * 0.05, mt - height * 0.005), outline=INK, width=max(6, int(w * 0.03)))
        # small orange pagdi on top
        d.ellipse((w * 0.3, -height * 0.01, w * 0.7, height * 0.11), fill=(255, 139, 37, 255))
        d.ellipse((w * 0.46, height * 0.0, w * 0.54, height * 0.06), fill=(36, 200, 193, 255))
    if mood == "spicy":
        for sgn in (-1, 1):
            for k in range(3):
                ph = (t * 3 + k / 3) % 1
                sx = w * 0.5 + sgn * w * (0.4 + 0.08 * ph)
                sy = height * (0.25 - 0.22 * ph)
                r = w * (0.04 + 0.05 * ph)
                d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(230, 230, 230, int(200 * (1 - ph))))
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    shadow.paste((150, 180, 255, 110), (0, 0), im.getchannel("A"))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(26)))
    out.alpha_composite(im)
    return out
