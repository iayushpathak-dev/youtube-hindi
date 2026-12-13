"""Channel watermark (house format): small round Mittar logo + "@ModeMittar", 75% opacity.
Shorts: top-left (above the hook text, clear of the Shorts UI on the right). Long: bottom-right.
usage: python3 watermark.py                 -> branding/watermark_short.png, watermark_long.png
       python3 watermark.py apply in.mp4 out.mp4 short|long   (burn into an already-rendered video, audio copied)"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
from thumbs import font, INK, ROOT
OUT = os.path.join(ROOT, "branding")
POS = {"short": ("24", "18"), "long": ("W-w-34", "H-h-28")}

def make(h, name):
    logo = Image.open(os.path.join(OUT, "profile_800.png")).resize((h, h), Image.LANCZOS)
    f = font(int(h * 0.48)); txt = "@ModeMittar"; sw = max(3, h // 14)
    tw = int(f.getlength(txt)) + 2 * sw
    im = Image.new("RGBA", (h + 12 + tw + 8, h), (0, 0, 0, 0)); im.alpha_composite(logo, (0, 0))
    ImageDraw.Draw(im).text((h + 12, h / 2), txt, font=f, fill="white", anchor="lm", stroke_width=sw, stroke_fill=INK)
    a = im.split()[3].point(lambda v: int(v * 0.75)); im.putalpha(a)
    im.save(os.path.join(OUT, name)); return im

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "apply":
        src, dst, kind = sys.argv[2], sys.argv[3], sys.argv[4]
        wm = os.path.join(OUT, f"watermark_{kind}.png"); x, y = POS[kind]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", wm, "-filter_complex", f"[0:v][1:v]overlay={x}:{y}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst], check=True)
    else:
        make(72, "watermark_short.png"); make(60, "watermark_long.png"); print("ok")
