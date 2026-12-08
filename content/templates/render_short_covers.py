"""Compose starter 9:16 cover art from the project's approved character cutouts.

Run from the repository root with Python/Pillow. Output stays in each episode's
publishing/assets folder; text and props can be adjusted after the edit exists.
"""

from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H = 1080, 1920
FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def background(accent):
    top = np.array([4, 9, 34], dtype=np.float32)
    bottom = np.array([10, 30, 83], dtype=np.float32)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    row = top[None, None, :] * (1 - t) + bottom[None, None, :] * t
    arr = np.broadcast_to(row, (H, W, 3)).copy().astype(np.uint8)
    im = Image.fromarray(arr, "RGB").convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((140, 390, 960, 1430), fill=(*accent, 78))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(150)))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((38, 40, W-38, H-40), radius=48, outline=(*accent, 150), width=5)
    for i in range(14):
        x = 70 + i * 73
        d.ellipse((x, 108, x+9, 117), fill=(*accent, 160))
        d.ellipse((x, H-118, x+9, H-109), fill=(255, 180, 69, 150))
    return im


def fit_text(text, max_width, initial, bold=True):
    size = initial
    while size > 30:
        ft = font(size, bold)
        box = ft.getbbox(text, stroke_width=3)
        if box[2]-box[0] <= max_width:
            return ft
        size -= 2
    return font(size, bold)


def center_text(draw, y, text, ft, fill, outline=(3, 7, 28, 255), sw=4):
    draw.text((W//2+5, y+7), text, font=ft, fill=(0, 0, 0, 165), anchor="mm", stroke_width=sw+2, stroke_fill=(0, 0, 0, 170))
    draw.text((W//2, y), text, font=ft, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=outline)


def add_character(canvas, name, xcenter, top, height):
    p = ROOT / "characters" / "enhanced_v1" / f"{name}_3d_anime.png"
    art = Image.open(p).convert("RGBA")
    bbox = art.getchannel("A").getbbox()
    art = art.crop(bbox)
    nw = round(art.width * height / art.height)
    art = art.resize((nw, height), Image.Resampling.LANCZOS)
    # Soft colored rim glow makes the individual cutouts read against the dark set.
    alpha = art.getchannel("A")
    glow = Image.new("RGBA", art.size, (75, 177, 255, 0))
    glow.putalpha(alpha.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(16)).point(lambda a: int(a * 0.42)))
    canvas.alpha_composite(glow, (int(xcenter - nw/2), top))
    canvas.alpha_composite(art, (int(xcenter - nw/2), top))
    return (int(xcenter - nw/2), top, int(xcenter + nw/2), top + height)


def draw_burst(draw, cx, cy, color):
    for i in range(10):
        a = i * math.tau / 10
        r1, r2 = 22, 55
        draw.line((cx+math.cos(a)*r1, cy+math.sin(a)*r1, cx+math.cos(a)*r2, cy+math.sin(a)*r2), fill=(*color, 245), width=8)


def draw_crown(draw, cx, cy, scale=1.0):
    pts = [(cx-105*scale,cy+60*scale),(cx-88*scale,cy-28*scale),(cx-32*scale,cy+18*scale),(cx,cy-82*scale),(cx+38*scale,cy+18*scale),(cx+91*scale,cy-28*scale),(cx+105*scale,cy+60*scale)]
    draw.polygon(pts, fill=(255, 190, 49, 255), outline=(255, 247, 206, 255))
    draw.rounded_rectangle((cx-106*scale,cy+51*scale,cx+106*scale,cy+83*scale), radius=int(7*scale), fill=(255, 142, 35, 255), outline=(255,247,206,255), width=4)


def draw_samosa(draw, cx, cy, scale=1.0):
    pts=[(cx-54*scale,cy+45*scale),(cx+56*scale,cy+40*scale),(cx+3*scale,cy-55*scale)]
    draw.polygon(pts, fill=(255,174,57,255), outline=(255,243,184,255))
    draw.line((cx-34*scale,cy+26*scale,cx+34*scale,cy+23*scale), fill=(197,93,22,255), width=max(2,int(5*scale)))


def draw_ballot(draw, x, y):
    draw.rounded_rectangle((x,y,x+190,y+150), radius=18, fill=(249,247,238,255), outline=(75,191,255,255), width=7)
    draw.rectangle((x+28,y-25,x+162,y+18), fill=(243,247,255,255), outline=(75,191,255,255), width=5)
    draw.text((x+95,y+70), "VOTE", font=font(40,True), fill=(9,20,53,255), anchor="mm")


def render(short, out_dir):
    if short == "short_001_uppercase_ka_chakkar":
        accent=(62,178,255)
        im=background(accent); d=ImageDraw.Draw(im,"RGBA")
        d.rounded_rectangle((156,145,924,224), radius=32, fill=(3,9,33,220), outline=(*accent,190), width=3)
        d.text((540,184), "MODE MITTAR  •  SHORT 01", font=font(31,True), fill=(255,255,255,255), anchor="mm")
        center_text(d,345,"B KO UPPER",fit_text("B KO UPPER",930,122),(255,255,255,255), outline=(7,21,63,255),sw=5)
        center_text(d,500,"KAR DIYA?!",fit_text("KAR DIYA?!",930,128),(255,190,48,255), outline=(8,18,48,255),sw=5)
        center_text(d,620,"Bholu ne phone ke upar rakh diya",fit_text("Bholu ne phone ke upar rakh diya",930,44,False),(231,241,255,255), outline=(6,15,43,255),sw=2)
        draw_burst(d,360,820,(255,187,45))
        add_character(im,"bablu",170,690,980)
        add_character(im,"guddu",535,675,1000)
        add_character(im,"bholu",910,690,980)
        # Keep the prop reveal in the foreground so it remains visible at thumbnail size.
        d=ImageDraw.Draw(im,"RGBA")
        d.rounded_rectangle((48,1010,285,1355), radius=24, fill=(255,199,65,255), outline=(255,247,218,255), width=9)
        d.text((166,1183),"B",font=font(280,True),fill=(15,35,92,255),anchor="mm",stroke_width=2,stroke_fill=(255,247,218,255))
        d.rounded_rectangle((785,1030,1012,1370), radius=42, fill=(8,14,33,255), outline=(225,238,255,255), width=8)
        d.rounded_rectangle((806,1075,991,1318), radius=18, fill=(36,92,160,255))
        d.text((898,1120),"PASSWORD",font=font(18,True),fill=(245,248,255,255),anchor="mm")
        d.rounded_rectangle((826,1160,971,1220),radius=12,fill=(247,249,255,255))
        d.text((898,1190),"••••••",font=font(24,True),fill=(16,29,60,255),anchor="mm")
        d.text((898,1270),"B",font=font(68,True),fill=(255,195,58,255),anchor="mm")
    elif short == "short_002_character_intro":
        accent=(255,151,67)
        im=background(accent); d=ImageDraw.Draw(im,"RGBA")
        d.rounded_rectangle((156,145,924,224), radius=32, fill=(3,9,33,220), outline=(*accent,190), width=3)
        d.text((540,184), "MODE MITTAR  •  PEHLA ELECTION", font=font(29,True), fill=(255,255,255,255), anchor="mm")
        center_text(d,348,"LEADER BHI MAIN",fit_text("LEADER BHI MAIN",920,100),(255,255,255,255),outline=(8,17,43,255),sw=5)
        center_text(d,505,"OPPOSITION BHI MAIN!",fit_text("OPPOSITION BHI MAIN!",920,84),(255,191,64,255),outline=(8,17,43,255),sw=5)
        center_text(d,620,"Bablu ka election. Bholu ki campaign.",fit_text("Bablu ka election. Bholu ki campaign.",920,41,False),(231,241,255,255),outline=(7,14,37,255),sw=2)
        draw_burst(d,744,800,(255,190,54))
        add_character(im,"bablu",175,690,980)
        add_character(im,"guddu",540,675,1000)
        add_character(im,"bholu",910,690,980)
        d=ImageDraw.Draw(im,"RGBA")
        # The crown and signs sit over the art as foreground props so they survive small previews.
        draw_crown(d,190,685,0.52)
        draw_ballot(d,30,1050)
        d.rounded_rectangle((790,1010,1040,1220),radius=24,fill=(6,12,34,245),outline=(255,185,58,255),width=5)
        d.text((915,1057),"VOTE",font=font(31,True),fill=(255,255,255,255),anchor="mm")
        draw_samosa(d,915,1142,0.78)
        d.text((915,1190),"SAMO-SA",font=font(22,True),fill=(255,219,130,255),anchor="mm")
    else:
        raise ValueError(f"No starter cover layout for {short}")

    out_dir.mkdir(parents=True,exist_ok=True)
    for name in ("youtube_cover.png","instagram_cover.png"):
        im.convert("RGB").save(out_dir/name,quality=95,optimize=True)


if __name__ == "__main__":
    for slug in ("short_001_uppercase_ka_chakkar", "short_002_character_intro"):
        render(slug, ROOT/"content"/"shorts"/slug/"publishing"/"assets")
