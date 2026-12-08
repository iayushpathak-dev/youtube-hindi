"""Build the episode's original 9:16 covers from the approved cast art."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / "assets"
W,H=1080,1920
FONT=r"C:\Windows\Fonts\arialbd.ttf"

def ft(size): return ImageFont.truetype(FONT,size)
def center_text(d,xy,text,font,fill,stroke=(0,0,0,255),sw=3):
    d.text(xy,text,font=font,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=stroke)

def main():
    top=(4,10,32); bot=(9,31,72)
    im=Image.new('RGB',(W,H))
    d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/(H-1); col=tuple(round(top[i]*(1-t)+bot[i]*t) for i in range(3)); d.line((0,y,W,y),fill=col)
    glow=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse((180,520,1020,1390),fill=(34,84,176,80))
    im=Image.alpha_composite(im.convert('RGBA'),glow.filter(ImageFilter.GaussianBlur(100)))
    d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((35,35,W-35,H-35),radius=50,outline=(255,167,61,230),width=6)
    for x in range(85,W-50,82):
        d.ellipse((x,105,x+10,115),fill=(255,167,61,200)); d.ellipse((x,H-116,x+10,H-106),fill=(255,167,61,200))
    d.rounded_rectangle((116,166,W-116,272),radius=50,fill=(4,10,32,235),outline=(69,196,255,210),width=4)
    center_text(d,(W//2,218),'MODE MITTAR  •  TEEN YAAR',ft(36),(248,247,239,255),sw=1)
    center_text(d,(W//2,412),'QUALITY PASS',ft(104),(250,249,245,255),sw=5)
    center_text(d,(W//2,552),'QUANTITY GAYAB',ft(78),(255,190,53,255),sw=5)
    d.rounded_rectangle((210,625,870,710),radius=30,fill=(5,12,38,220),outline=(70,196,255,190),width=3)
    center_text(d,(W//2,668),'1 SAMOSA  •  3 DOST',ft(38),(195,232,255,255),sw=1)
    # One samosa on a plate, visibly reduced to crumbs as a visual question.
    d.ellipse((408,756,672,834),fill=(245,248,255,255),outline=(74,188,247,255),width=5)
    d.polygon([(524,798),(578,796),(552,752)],fill=(240,158,57,255),outline=(255,228,174,255))
    d.ellipse((545,773,552,780),fill=(117,74,33,255)); d.ellipse((562,790,569,796),fill=(117,74,33,255))
    # Character cutouts are original channel assets, composited with a soft ground shadow.
    base=ROOT/'characters'/'enhanced_v1'
    specs=[('bablu',70,850,720),('guddu',353,905,755),('bholu',675,850,720)]
    for name,x,y,h in specs:
        char=Image.open(base/f'{name}_3d_anime.png').convert('RGBA')
        alpha=char.getchannel('A'); box=alpha.point(lambda a:255 if a>12 else 0).getbbox(); char=char.crop(box)
        nw=round(char.width*h/char.height); char=char.resize((nw,h),Image.Resampling.LANCZOS)
        sh=Image.new('RGBA',char.size,(0,0,0,0)); sh.putalpha(char.getchannel('A').filter(ImageFilter.GaussianBlur(14)))
        sh=Image.new('RGBA',char.size,(0,0,0,0)); sh.putalpha(char.getchannel('A').point(lambda a:round(a*.45)).filter(ImageFilter.GaussianBlur(18)))
        layer=Image.new('RGBA',char.size,(3,7,18,0)); layer.putalpha(sh.getchannel('A'))
        im.alpha_composite(layer,(x+12,y+12)); im.alpha_composite(char,(x,y))
    d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((208,1690,872,1796),radius=44,fill=(4,10,32,235),outline=(255,190,53,240),width=4)
    center_text(d,(W//2,1743),'BHOLU KA QUALITY CHECK!',ft(38),(255,247,227,255),sw=2)
    OUT.mkdir(parents=True,exist_ok=True)
    final=im.convert('RGB')
    final.save(OUT/'youtube_cover.png',optimize=True)
    final.save(OUT/'instagram_cover.png',optimize=True)
    print(OUT/'youtube_cover.png')

if __name__=='__main__': main()
