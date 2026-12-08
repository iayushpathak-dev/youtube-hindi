"""Render the spoken Mode Mittar samosa intro with original manual animation."""

from __future__ import annotations

import math
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
ASSETS = OUT / "publishing" / "assets"
W, H, FPS = 720, 1280, 30
DURATION = 29.0
FONT_PATH = r"C:\Windows\Fonts\Nirmala.ttc"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
NAVY = (6, 12, 36)
WHITE = (248, 247, 239)
CYAN = (69, 196, 255)
YELLOW = (255, 190, 53)
RED = (244, 78, 69)
BLUE = (79, 166, 252)


# Voice stems are generated from the user's cleared character references.
LINES = [
    (0.35, 2.65, "bholu", "ये समोसा किसका है?"),
    (2.90, 5.55, "bablu", "तीनों का। बराबर बाँटना।"),
    (5.85, 8.85, "guddu", "बराबर मतलब पहले तौलेंगे।"),
    (9.10, 11.65, "bholu", "मैंने बस क्वालिटी चेक की है।"),
    (13.85, 15.45, "guddu", "समोसा कहाँ है?"),
    (15.85, 19.10, "bholu", "क्वालिटी पास। क्वांटिटी... गायब।"),
    (19.60, 21.35, "bablu", "और हमारा हिस्सा?"),
    (21.85, 24.60, "bholu", "अगले समोसे में पक्का."),
]

MOUTH = {
    "bablu": (555, 282),
    "guddu": (366, 372),
    "bholu": (520, 265),
}


def fnt(size: int, bold: bool = False):
    path = FONT_BOLD if bold else FONT_PATH
    return ImageFont.truetype(path, size)


def make_background() -> Image.Image:
    top = np.array([5, 10, 31], dtype=np.float32)
    bottom = np.array([13, 40, 83], dtype=np.float32)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    rows = top[None, None, :] * (1 - t) + bottom[None, None, :] * t
    arr = np.broadcast_to(rows, (H, W, 3)).astype(np.uint8).copy()
    bg = Image.fromarray(arr, "RGB").convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((120, 140, 720, 900), fill=(44, 122, 231, 74))
    gd.ellipse((-210, 500, 440, 1230), fill=(234, 88, 48, 46))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(105)))
    d = ImageDraw.Draw(bg, "RGBA")
    # Original cartoon creator-room set: neon frame, softbox, couch, and studio table.
    d.rounded_rectangle((22, 24, W-22, H-22), radius=36, outline=(69, 196, 255, 125), width=3)
    d.rounded_rectangle((45, 45, W-45, 126), radius=26, fill=(4, 9, 28, 208), outline=(69, 196, 255, 150), width=2)
    d.text((W//2, 85), "MODE MITTAR  •  TEEN YAAR", font=fnt(27, True), fill=WHITE, anchor="mm")
    # Ring light and phone on the left side of the set.
    d.ellipse((55, 210, 226, 381), outline=(93, 224, 255, 160), width=13)
    d.ellipse((78, 233, 203, 358), outline=(255, 249, 222, 180), width=3)
    d.line((140, 380, 140, 520), fill=(150, 188, 224, 190), width=8)
    d.line((105, 520, 176, 520), fill=(150, 188, 224, 190), width=8)
    d.rounded_rectangle((222, 283, 264, 364), radius=9, fill=(9, 16, 38, 255), outline=(180, 219, 255, 230), width=3)
    d.rounded_rectangle((229, 294, 257, 346), radius=4, fill=(38, 114, 183, 255))
    # Original studio poster: one samosa, three friends.
    d.rounded_rectangle((490, 190, 666, 401), radius=18, fill=(8, 15, 42, 220), outline=(255, 185, 65, 200), width=3)
    d.text((578, 229), "SAMPLE", font=fnt(25, True), fill=(255, 213, 122, 255), anchor="mm")
    d.text((578, 279), "1 SAMOSA", font=fnt(26, True), fill=WHITE, anchor="mm")
    d.line((520, 309, 635, 309), fill=(255, 255, 255, 160), width=2)
    d.text((578, 344), "3 DOST", font=fnt(22, True), fill=(157, 219, 255, 255), anchor="mm")
    # Stage floor.
    d.rectangle((26, 1050, W-26, H-25), fill=(7, 14, 31, 210))
    d.line((28, 1051, W-28, 1051), fill=(74, 196, 255, 125), width=4)
    for x in (120, 360, 600):
        d.ellipse((x-92, 1035, x+92, 1085), fill=(0, 0, 0, 74))
    return bg


def patch_mouth(base: Image.Image, source: Image.Image, center: tuple[int, int]) -> Image.Image:
    x, y = center
    left, top, right, bottom = x-94, y-62, x+94, y+62
    patch = source.crop((left, top, right, bottom))
    mask = Image.new("L", patch.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((7, 8, patch.width-7, patch.height-8), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(12))
    result = base.copy()
    result.paste(patch, (left, top), mask)
    return result


@lru_cache(maxsize=32)
def sprite(name: str, height: int, speaking: bool) -> Image.Image:
    root = ROOT / "characters" / "enhanced_v1"
    base = Image.open(root / f"{name}_3d_anime.png").convert("RGBA")
    pose_file = {
        "bablu": root / "bablu_mouth_closed.png",
        "guddu": root / "guddu_mouth_open.png",
        "bholu": root / "bholu_mouth_closed.png",
    }[name]
    alternate = Image.open(pose_file).convert("RGBA")
    center = MOUTH[name]
    if name == "guddu":
        # Guddu's base image is closed-mouth; use the generated open pose to talk.
        if speaking:
            base = patch_mouth(base, alternate, center)
    else:
        # Bablu and Bholu's base faces are open; close them while listening.
        if not speaking:
            base = patch_mouth(base, alternate, center)
    alpha = base.getchannel("A")
    trim = alpha.point(lambda a: 255 if a > 10 else 0).getbbox()
    base = base.crop(trim)
    width = max(1, round(base.width * height / base.height))
    return base.resize((width, height), Image.Resampling.LANCZOS)


def wrap_lines(text: str, ft, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if current and ft.getlength(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or [""]


def draw_caption(canvas: Image.Image, segment, t: float):
    start, end, who, text = segment
    accent = {"bablu": RED, "guddu": BLUE, "bholu": YELLOW}[who]
    d = ImageDraw.Draw(canvas, "RGBA")
    # Caption card snaps in and eases out at the line boundaries.
    edge = min(1.0, max(0.0, (t-start)/0.12), max(0.0, (end-t)/0.12))
    yshift = int((1-edge)*13)
    x0, y0, x1, y1 = 34, 970+yshift, W-34, 1178+yshift
    d.rounded_rectangle((x0+5, y0+7, x1+5, y1+7), radius=28, fill=(0, 0, 0, 115))
    d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(4, 9, 28, 229), outline=(*accent, 242), width=4)
    label = {"bablu": "BABLU", "guddu": "GUDDU", "bholu": "BHOLU"}[who]
    d.rounded_rectangle((58, y0-31, 184, y0+19), radius=18, fill=(*accent, 255))
    d.text((121, y0-6), label, font=fnt(22, True), fill=(4, 9, 25, 255), anchor="mm")
    ft = fnt(38)
    lines = wrap_lines(text, ft, 590)
    if len(lines) > 2:
        ft = fnt(33)
        lines = wrap_lines(text, ft, 590)
    line_h = 58
    total_h = len(lines) * line_h
    y = (y0+y1)//2 - total_h//2 + 7
    for line in lines:
        d.text((W//2, y), line, font=ft, fill=WHITE, anchor="mm", stroke_width=1, stroke_fill=(4, 9, 28, 255))
        y += line_h


def draw_plate(d: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0, eaten: bool = False):
    d.ellipse((x, y, x+205*scale, y+68*scale), fill=(237,244,255,255), outline=(101,180,230,255), width=4)
    if not eaten:
        cx, cy = x+102*scale, y+32*scale
        d.polygon([(cx-35*scale,cy+18*scale),(cx+36*scale,cy+17*scale),(cx+2*scale,cy-36*scale)], fill=(239,155,55,255), outline=(255,228,174,255))
        d.line((cx-17*scale,cy+10*scale,cx+3*scale,cy-22*scale), fill=(205,113,35,255), width=3)
    else:
        d.ellipse((x+67*scale,y+19*scale,x+137*scale,y+42*scale), outline=(188,203,219,180), width=2)


def draw_character(canvas: Image.Image, name: str, cx: int, top: int, height: int, t: float, talking: bool, seed: int):
    bounce = round(5*math.sin(t*7.1+seed))
    im = sprite(name, height, talking)
    x = round(cx-im.width/2 + 3*math.sin(t*1.4+seed))
    canvas.alpha_composite(im, (x, top+bounce))


def render_frame(t: float, bg: Image.Image) -> Image.Image:
    frame = bg.copy()
    active = next((line for line in LINES if line[0] <= t < line[1]), None)
    speaker = active[2] if active else None
    if t < 25.0 and speaker:
        if speaker == "bablu":
            placements = [("bablu", 305, 276, 950, 1), ("guddu", 135, 540, 550, 2), ("bholu", 600, 535, 565, 3)]
        elif speaker == "guddu":
            placements = [("bablu", 140, 542, 545, 1), ("guddu", 365, 268, 955, 2), ("bholu", 600, 542, 545, 3)]
        else:
            placements = [("bablu", 145, 543, 545, 1), ("guddu", 340, 542, 545, 2), ("bholu", 510, 280, 950, 3)]
    else:
        placements = [("bablu", 155, 518, 620, 1), ("guddu", 360, 475, 690, 2), ("bholu", 565, 518, 620, 3)]

    # Slight zoom/pan pulses keep the hand-made cutout staging alive.
    zoom = 1.0 + 0.012*math.sin(t*1.9)
    for name, cx, top, height, seed in placements:
        if speaker == name and active:
            progress = (t-active[0])/(active[1]-active[0])
            cadence = ((t-active[0])*(3.3 + 0.25*seed)) % 1.0
            talking = cadence < 0.62 and progress < 0.97
            height = round(height*zoom)
        else:
            talking = False
        draw_character(frame, name, cx, top, height, t, talking, seed)

    d = ImageDraw.Draw(frame, "RGBA")
    if 0.0 <= t < 25.1:
        # The sample samosa vanishes on the bite beat; keep the empty plate visible.
        draw_plate(d, 257, 862, 1.0, eaten=t >= 11.75)
        if t < 2.8:
            d.rounded_rectangle((224, 803, 495, 852), radius=16, fill=(255,247,216,245), outline=(255,190,53,255), width=3)
            d.text((359, 827), "तीनों के लिए", font=fnt(24,True), fill=(22,28,47,255), anchor="mm")
        if 11.75 <= t <= 13.75 and speaker is None:
            d.text((W//2, 722), "...", font=fnt(76,True), fill=WHITE, anchor="mm")
    # Captions follow the spoken Hindi. Pauses between cards keep the lines readable.
    if active:
        draw_caption(frame, active, t)
    # End card and final visual button.
    if 25.1 <= t:
        alpha = min(1.0, (t-25.1)/0.25)
        d.rounded_rectangle((80, 130, W-80, 264), radius=34, fill=(4, 9, 28, int(225*alpha)), outline=(84, 203, 255, int(240*alpha)), width=4)
        d.text((W//2, 173), "MODE MITTAR", font=fnt(53, True), fill=(255,255,255,int(255*alpha)), anchor="mm", stroke_width=2, stroke_fill=(5,11,35,int(255*alpha)))
        d.text((W//2, 222), "TEEN YAAR. ROZ NAYA SCENE.", font=fnt(22, True), fill=(255,204,97,int(255*alpha)), anchor="mm")
        d.rounded_rectangle((203, 312, 517, 375), radius=27, fill=(255,255,255,int(235*alpha)), outline=(255,196,58,int(245*alpha)), width=3)
        d.text((W//2, 344), "QUALITY PASS?", font=fnt(25,True), fill=(7,14,39,int(255*alpha)), anchor="mm")
    return frame.convert("RGB")


def render_video(video_path: Path):
    bg = make_background()
    temp = OUT / "out" / "short_002_picture_only.mp4"
    temp.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "-",
        "-an", "-vf", "scale=1080:1920:flags=lanczos,setsar=1", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temp),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    total = round(DURATION*FPS)
    for i in range(total):
        frame = render_frame(i/FPS, bg)
        proc.stdin.write(frame.tobytes())
        if i and i % 150 == 0:
            print(f"Rendered {i}/{total} frames")
    proc.stdin.close()
    result = proc.wait()
    if result != 0:
        raise RuntimeError(f"FFmpeg video encode failed with exit code {result}")

    audio_root = ROOT/"voice"/"auditions"/"2026-12-08"
    audio_lines = [
        ("short_002_bholu_01.mp3", 0.35, 1.0),
        ("short_002_bablu_01.mp3", 2.90, 1.0),
        ("short_002_guddu_01.mp3", 5.85, 1.0),
        ("short_002_bholu_02.mp3", 9.10, 1.0),
        ("short_002_guddu_02.mp3", 13.85, 1.0),
        ("short_002_bholu_03.mp3", 15.85, 1.0),
        ("short_002_bablu_02.mp3", 19.60, 1.0),
        ("short_002_bholu_04.mp3", 21.85, 1.0),
    ]
    sound_root = ROOT/"audio"/"sound_ids"/"v1"
    cues = [
        (sound_root/"bholu_intro_v1.wav", 0.08, 0.20),
        (sound_root/"bablu_intro_v1.wav", 2.63, 0.17),
        (sound_root/"guddu_intro_v1.wav", 5.58, 0.18),
        (sound_root/"bholu_intro_v1.wav", 8.85, 0.15),
        (sound_root/"samosa_bite_v1.wav", 11.55, 0.55),
        (sound_root/"guddu_intro_v1.wav", 13.60, 0.10),
        (sound_root/"punchline_pop_v1.wav", 19.25, 0.16),
        (sound_root/"bholu_intro_v1.wav", 21.60, 0.13),
    ]
    inputs = ["-i", str(temp)]
    for path, _, _ in audio_lines:
        inputs += ["-i", str(audio_root/path)]
    for audio, _, _ in cues:
        inputs += ["-i", str(audio)]
    filters = []
    labels = []
    for i, (_, delay, volume) in enumerate(audio_lines, start=1):
        ms = round(delay*1000)
        filters.append(f"[{i}:a]volume={volume},adelay={ms}|{ms}[v{i}]")
        labels.append(f"[v{i}]")
    for j, (_, delay, volume) in enumerate(cues, start=1+len(audio_lines)):
        ms = round(delay*1000)
        filters.append(f"[{j}:a]volume={volume},adelay={ms}|{ms}[s{j}]")
        labels.append(f"[s{j}]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=longest:normalize=0,apad,atrim=0:{DURATION},loudnorm=I=-16:TP=-1.5:LRA=10[aout]")
    mix = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
        "-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[aout]",
        "-t", str(DURATION), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(video_path),
    ]
    subprocess.run(mix, check=True)
    print(video_path)


if __name__ == "__main__":
    render_video(OUT/"mode_mittar_intro_v3_voice_review.mp4")
