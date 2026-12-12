"""Thumbnails in the house style: speed-line background, 1-2 big expressive poses, huge Devanagari hook text.
usage: python3 thumbs.py   -> thumbs/<slug>.jpg (long: 1280x720, shorts: 1080x1920 cover)"""
import os, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONT = os.path.join(os.path.dirname(__file__), "fonts", "Baloo2[wght].ttf")
INK = (29, 26, 43)

def font(size):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_name("ExtraBold")
    except Exception: pass
    return f

def speed(W, H, cols, cy=0.45):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); cx, cy = W // 2, int(H * cy); R = 4000
    for k in range(40):
        a = k / 40 * 2 * math.pi; a2 = a + math.pi / 40
        d.polygon([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R), (cx + math.cos(a2) * R, cy + math.sin(a2) * R)], fill=cols[k % 2])
    return im

def pose(name, height):
    im = Image.open(os.path.join(ROOT, "cut", name + ".png")).convert("RGBA")
    k = height / im.height; im = im.resize((int(im.width * k), int(height)), Image.LANCZOS)
    # thick white sticker outline so the character pops off the background
    a = im.split()[3]; out = a.filter(ImageFilter.MaxFilter(15))
    st = Image.new("RGBA", im.size, (255, 255, 255, 0)); st.putalpha(out)
    base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.alpha_composite(st); base.alpha_composite(im)
    return base

def text(d, xy, s, size, fill, anchor="mm", stroke=None, rot=0, canvas=None):
    maxw = (canvas.width if canvas is not None else 1080) * 0.92
    while size > 30 and font(size).getlength(s) + 2 * max(6, size // 9) > maxw: size -= 4
    f = font(size); sw = stroke or max(6, size // 9)
    if rot and canvas is not None:
        b = f.getbbox(s, stroke_width=sw); t = Image.new("RGBA", (b[2] - b[0] + 40, b[3] - b[1] + 40), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((20 - b[0], 20 - b[1]), s, font=f, fill=fill, stroke_width=sw, stroke_fill=INK)
        t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
        canvas.alpha_composite(t, (int(xy[0] - t.width / 2), int(xy[1] - t.height / 2))); return
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=INK, anchor=anchor)

def make(slug, long, chars, line1, line2=None, cols=((230, 50, 40), (255, 150, 30)), tag=None):
    W, H = (1280, 720) if long else (1080, 1920)
    im = speed(W, H, cols, 0.5 if long else 0.42).convert("RGBA"); d = ImageDraw.Draw(im)
    for name, x, by, h in chars:                      # x, bottom y, height as fractions of W/H
        if not long: h, by = h * 1.32, 1.16          # shorts: fill the frame, faces in the middle
        p = pose(name, H * h); im.alpha_composite(p, (int(W * x - p.width / 2), int(H * by - p.height)))
    d = ImageDraw.Draw(im)
    if long:
        text(d, (W * 0.5, H * 0.14), line1, 128, (255, 230, 60), rot=-3, canvas=im)
        if line2: text(d, (W * 0.5, H * 0.90), line2, 74, (255, 255, 255), rot=2, canvas=im)
    else:
        text(d, (W * 0.5, H * 0.09), line1, 170, (255, 230, 60), rot=-4, canvas=im)
        if line2: text(d, (W * 0.5, H * 0.19), line2, 110, (255, 255, 255), rot=3, canvas=im)
    if tag:
        d = ImageDraw.Draw(im); f = font(44 if long else 60); s = tag
        b = f.getbbox(s); pad = 18; x0, y0 = (W - (b[2] - b[0]) - 2 * pad - 24, 24) if long else (W - (b[2] - b[0]) - 2 * pad - 30, H * 0.30)
        d.rounded_rectangle((x0, y0, x0 + b[2] - b[0] + 2 * pad, y0 + b[3] - b[1] + 2 * pad + 10), 16, fill=(230, 30, 40), outline=INK, width=5)
        d.text((x0 + pad - b[0], y0 + pad - b[1]), s, font=f, fill="white")
    os.makedirs(os.path.join(ROOT, "thumbs"), exist_ok=True)
    im.convert("RGB").save(os.path.join(ROOT, "thumbs", slug + ".jpg"), quality=92)

if __name__ == "__main__":
    make("long01_bas_5_minute", True, [("mummy_shout", 0.74, 1.04, 0.95), ("bablu_shock", 0.27, 1.06, 0.92)], "बस 5 मिनट", "2019 से चल रहा है...", tag="MUMMY vs BABLU")
    make("short01_result", False, [("bablu_shock", 0.24, 1.0, 0.50), ("mummy_chappal", 0.72, 1.0, 0.62)], "रिज़ल्ट: 35%", "बेटा...?", cols=((40, 90, 220), (90, 170, 255)))
    make("short02_remote", False, [("papa_angry", 0.50, 1.0, 0.70)], "रिमोट कहाँ है?!", "पापा vs दादी", cols=((230, 50, 40), (255, 150, 30)))
    make("short03_sharma_aunty", False, [("sharma_haww", 0.66, 1.0, 0.64), ("bablu_happy", 0.28, 1.0, 0.52)], "हाऊऊ!", "नौकरी नहीं लगी?!", cols=((150, 40, 200), (255, 90, 170)))
    make("short04_mehmaan", False, [("mummy_shout", 0.62, 1.0, 0.66), ("papa_scared", 0.25, 1.0, 0.56)], "मेहमान आ गए!", "सब छुपाओ!!", cols=((230, 50, 40), (255, 150, 30)))
    make("short05_dadi_whatsapp", False, [("dadi_phone", 0.50, 1.0, 0.66)], "सूरज नहीं", "निकलेगा?! 😱".replace(" 😱", ""), cols=((40, 160, 90), (120, 220, 120)))
    make("short06_charger", False, [("bablu_cry", 0.32, 1.0, 0.58), ("mummy_chappal", 0.70, 1.0, 0.64)], "चार्जर कहाँ?!", "मम्मी आ रही है...", cols=((40, 90, 220), (90, 170, 255)))
    make("short07_kuch_nahi_bolungi", False, [("mummy_hips", 0.64, 1.0, 0.66), ("bablu_cry", 0.27, 1.0, 0.52)], "कुछ नहीं बोलूँगी", "(45 मिनट बाद...)", cols=((150, 40, 200), (255, 90, 170)))
    print("ok")
