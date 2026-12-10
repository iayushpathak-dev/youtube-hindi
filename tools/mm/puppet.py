"""Flat-2D cut-out puppet rig for the Mode Mittar cast (prototype, 2026-12-10).

Why this exists: the creator's reference edit had "real" character animation, and our cast
couldn't do it because each character is one still 3D image. Each puppet here is drawn in code from
parts: head, hair, eyes with pupils and lids, brows, 5 mouth visemes, torso, two 2-segment arms and two
legs. The renderer can then animate every frame:
- lip-sync visemes from the audio loudness
- blinks
- gaze
- head tilt and bob
- arm gestures
- walk cycles

The designs are our own: Bablu keeps his red jacket, orange headband and spiky hair, in a flat 2D look.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from PIL import Image, ImageDraw

INK = (14, 14, 18)
SS = 2  # supersampling factor for smooth outlines
OUT = 7  # outline width (px at 1x for a 1500-px figure)
_O = [OUT * SS]  # current outline width in supersampled px, set per figure


@dataclass
class Design:
    skin: tuple = (236, 186, 140)
    hair: tuple = (22, 20, 26)
    hair_style: str = "spiky"
    band: tuple | None = (255, 128, 30)
    shirt: tuple = (250, 250, 250)
    jacket: tuple | None = (214, 40, 46)
    sleeve: tuple = (214, 40, 46)
    pants: tuple = (62, 64, 74)
    shoes: tuple = (220, 40, 40)
    glasses: bool = False
    moustache: bool = False
    head_w: float = 1.0
    body_w: float = 1.0


DESIGNS = {
    "bablu": Design(),
    "guddu": Design(hair_style="neat", band=None, shirt=(92, 120, 200), jacket=None, sleeve=(92, 120, 200),
                    pants=(54, 56, 66), shoes=(240, 240, 240), glasses=True),
    "bholu": Design(hair_style="messy", band=None, shirt=(36, 170, 160), jacket=(250, 200, 40), sleeve=(250, 200, 40),
                    pants=(70, 72, 82), shoes=(250, 200, 40), head_w=1.06, body_w=1.12),
}


@dataclass
class Pose:
    viseme: int = 0          # 0 closed, 1 small o, 2 mid open, 3 wide open, 4 teeth grin
    blink: float = 0.0       # 0 open .. 1 shut
    gaze: tuple = (0.0, 0.0) # pupils offset -1..1
    head_tilt: float = 0.0   # degrees
    head_dy: float = 0.0     # px (1x scale of a 1500-px figure)
    brow: str = "neutral"    # neutral | angry | sad | up
    arm_l: tuple = (12, 8)   # (shoulder deg, elbow deg); 0 = hanging down, +ve = forward/up towards screen-left
    arm_r: tuple = (-12, -8)
    walk: float | None = None  # walk-cycle phase (radians) or None when standing
    lean: float = 0.0        # body lean degrees
    eyes: str = "normal"     # normal | squint | wide


def _cap(d, p1, p2, w, fill):
    """Thick rounded limb with an ink outline."""
    for width, col in ((w + 2 * _O[0], INK), (w, fill)):
        d.line([p1, p2], fill=col, width=int(width))
        r = width / 2
        for (x, y) in (p1, p2):
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def _limb(d, root, a1, a2, l1, l2, w, fill, end_fill, end_r):
    x0, y0 = root
    t1 = math.radians(a1)
    x1, y1 = x0 - math.sin(t1) * l1, y0 + math.cos(t1) * l1
    t2 = math.radians(a1 + a2)
    x2, y2 = x1 - math.sin(t2) * l2, y1 + math.cos(t2) * l2
    _cap(d, (x0, y0), (x1, y1), w, fill)
    _cap(d, (x1, y1), (x2, y2), w * 0.92, fill)
    r = end_r
    o = _O[0]
    d.ellipse((x2 - r - o, y2 - r - o, x2 + r + o, y2 + r + o), fill=INK)
    d.ellipse((x2 - r, y2 - r, x2 + r, y2 + r), fill=end_fill)
    return x2, y2


def _head(design: Design, pose: Pose, s: float) -> Image.Image:
    """Head on its own layer (so it can tilt). Neck pivot at bottom-centre."""
    hw, hh = int(330 * s * design.head_w), int(360 * s)
    pad = int(140 * s)
    im = Image.new("RGBA", (hw + 2 * pad, hh + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, top = im.width / 2, pad
    o = _O[0]
    # hair back
    if design.hair_style == "spiky":
        spikes = []
        n = 9
        for i in range(n + 1):
            a = math.pi + math.pi * i / n
            r = hw * (0.62 if i % 2 else 0.5)
            spikes.append((cx + math.cos(a) * r, top + hh * 0.42 + math.sin(a) * r * 1.05))
        d.polygon(spikes, fill=INK)
        inner = [(cx + (x - cx) * 0.93, top + hh * 0.42 + (y - top - hh * 0.42) * 0.93) for x, y in spikes]
        d.polygon(inner, fill=design.hair)
    # face
    d.ellipse((cx - hw / 2 - o, top - o, cx + hw / 2 + o, top + hh + o), fill=INK)
    d.ellipse((cx - hw / 2, top, cx + hw / 2, top + hh), fill=design.skin)
    # ears
    for sx in (-1, 1):
        ex = cx + sx * hw * 0.5
        d.ellipse((ex - 34 * s - o, top + hh * 0.48 - 44 * s - o, ex + 34 * s + o, top + hh * 0.48 + 44 * s + o), fill=INK)
        d.ellipse((ex - 34 * s, top + hh * 0.48 - 44 * s, ex + 34 * s, top + hh * 0.48 + 44 * s), fill=design.skin)
    d.ellipse((cx - hw / 2, top, cx + hw / 2, top + hh), fill=design.skin)
    # hair front
    if design.hair_style == "spiky":
        d.chord((cx - hw / 2 - o, top - hh * 0.08 - o, cx + hw / 2 + o, top + hh * 0.62 + o), 180, 360, fill=INK)
        d.chord((cx - hw / 2, top - hh * 0.08, cx + hw / 2, top + hh * 0.62), 180, 360, fill=design.hair)
        for i in range(5):
            x = cx - hw * 0.36 + i * hw * 0.18
            d.polygon([(x - 26 * s, top + hh * 0.2), (x + 26 * s, top + hh * 0.2), (x + 8 * s, top + hh * 0.3)], fill=design.hair)
    elif design.hair_style == "neat":
        d.chord((cx - hw / 2 - o, top - hh * 0.06 - o, cx + hw / 2 + o, top + hh * 0.56 + o), 180, 360, fill=INK)
        d.chord((cx - hw / 2, top - hh * 0.06, cx + hw / 2, top + hh * 0.56), 180, 360, fill=design.hair)
        d.polygon([(cx - hw * 0.1, top + hh * 0.05), (cx + hw * 0.5, top + hh * 0.12), (cx + hw * 0.48, top + hh * 0.3)], fill=design.hair)
    else:  # messy
        for i in range(7):
            a = math.pi * (1.05 + i * 0.13)
            x, y = cx + math.cos(a) * hw * 0.52, top + hh * 0.36 + math.sin(a) * hh * 0.42
            d.ellipse((x - 62 * s - o, y - 52 * s - o, x + 62 * s + o, y + 52 * s + o), fill=INK)
        for i in range(7):
            a = math.pi * (1.05 + i * 0.13)
            x, y = cx + math.cos(a) * hw * 0.52, top + hh * 0.36 + math.sin(a) * hh * 0.42
            d.ellipse((x - 62 * s, y - 52 * s, x + 62 * s, y + 52 * s), fill=design.hair)
    if design.band:
        y = top + hh * 0.2
        bw_ = hw * 0.44
        d.rounded_rectangle((cx - bw_ - o, y - 20 * s - o, cx + bw_ + o, y + 20 * s + o), int(18 * s), fill=INK)
        d.rounded_rectangle((cx - bw_, y - 20 * s, cx + bw_, y + 20 * s), int(18 * s), fill=design.band)
    # eyes
    ey = top + hh * 0.54
    er = 54 * s * (1.15 if pose.eyes == "wide" else 1.0)
    for sx in (-1, 1):
        ex = cx + sx * hw * 0.2
        d.ellipse((ex - er - o, ey - er * 1.1 - o, ex + er + o, ey + er * 1.1 + o), fill=INK)
        d.ellipse((ex - er, ey - er * 1.1, ex + er, ey + er * 1.1), fill=(255, 255, 255))
        px, py = ex + pose.gaze[0] * er * 0.42, ey + pose.gaze[1] * er * 0.42
        pr = er * 0.42
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK)
        d.ellipse((px - pr * 0.45, py - pr * 0.55, px - pr * 0.05, py - pr * 0.15), fill=(255, 255, 255))
        if pose.blink >= 0.5 or pose.eyes == "squint":
            # closed (blink) = lid line; squint = happy upturned arc
            d.ellipse((ex - er - o, ey - er * 1.1 - o, ex + er + o, ey + er * 1.1 + o), fill=design.skin)
            if pose.eyes == "squint" and pose.blink < 0.5:
                d.arc((ex - er * 0.85, ey - er * 0.5, ex + er * 0.85, ey + er * 0.9), 200, 340, fill=INK, width=int(o * 1.4))
            else:
                d.arc((ex - er * 0.9, ey - er * 0.9, ex + er * 0.9, ey + er * 0.35), 20, 160, fill=INK, width=int(o * 1.4))
        if design.glasses:
            d.ellipse((ex - er * 1.3, ey - er * 1.35, ex + er * 1.3, ey + er * 1.35), outline=INK, width=int(o * 1.3))
    if design.glasses:
        d.line((cx - hw * 0.2 + er * 1.3, ey, cx + hw * 0.2 - er * 1.3, ey), fill=INK, width=int(o * 1.3))
    # brows
    by = ey - er * 1.45
    for sx in (-1, 1):
        ex = cx + sx * hw * 0.2
        inner, outer = (ex - sx * er * 0.9, by), (ex + sx * er * 0.9, by)
        if pose.brow == "angry":
            inner = (inner[0], by + 26 * s)
            outer = (outer[0], by - 14 * s)
        elif pose.brow == "sad":
            inner = (inner[0], by - 22 * s)
            outer = (outer[0], by + 12 * s)
        elif pose.brow == "up":
            inner, outer = (inner[0], by - 30 * s), (outer[0], by - 30 * s)
        d.line([inner, outer], fill=INK, width=int(20 * s))
    # nose
    d.arc((cx - 22 * s, ey + er * 0.7, cx + 22 * s, ey + er * 1.3), 20, 160, fill=INK, width=int(o))
    # mouth
    my, mw = top + hh * 0.8, hw * 0.3
    v = pose.viseme
    red, tongue = (130, 24, 36), (232, 96, 108)
    if v == 0:
        d.arc((cx - mw * 0.6, my - 40 * s, cx + mw * 0.6, my + 22 * s), 20, 160, fill=INK, width=int(o * 1.3))
    elif v == 1:
        d.ellipse((cx - 26 * s - o, my - 30 * s - o, cx + 26 * s + o, my + 30 * s + o), fill=INK)
        d.ellipse((cx - 26 * s, my - 30 * s, cx + 26 * s, my + 30 * s), fill=red)
    elif v in (2, 3):
        h = 44 * s if v == 2 else 78 * s
        w_ = mw * (0.8 if v == 2 else 1.0)
        d.chord((cx - w_ - o, my - h * 0.55 - o, cx + w_ + o, my + h + o), 0, 180, fill=INK)
        d.chord((cx - w_, my - h * 0.55, cx + w_, my + h), 0, 180, fill=red)
        d.ellipse((cx - w_ * 0.5, my + h * 0.35, cx + w_ * 0.5, my + h * 0.95), fill=tongue)
        d.rectangle((cx - w_ * 0.75, my - 4 * s, cx + w_ * 0.75, my + 12 * s), fill=(255, 255, 255))
    else:  # 4 teeth grin
        d.chord((cx - mw - o, my - 30 * s - o, cx + mw + o, my + 56 * s + o), 0, 180, fill=INK)
        d.chord((cx - mw, my - 30 * s, cx + mw, my + 56 * s), 0, 180, fill=(255, 255, 255))
        d.line((cx - mw * 0.95, my + 4 * s, cx + mw * 0.95, my + 4 * s), fill=INK, width=int(o * 0.8))
    if design.moustache:
        d.ellipse((cx - mw, my - 46 * s, cx + mw, my - 18 * s), fill=INK)
    return im


def draw_puppet(name: str, pose: Pose, height: int = 1500) -> tuple[Image.Image, tuple[int, int]]:
    """Returns (RGBA image, (foot_x, foot_y)) at the given figure height."""
    design = DESIGNS[name]
    s = SS * height / 1500
    _O[0] = max(4, OUT * s)
    hs = s * 1.5  # big cartoon head
    Wc, Hc = int(1100 * s), int(1700 * s)
    im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fx, fy = Wc / 2, Hc - 60 * s
    bob = 0.0
    legs = ((6, 0), (-6, 0))
    if pose.walk is not None:
        ph = pose.walk
        bob = -abs(math.sin(ph)) * 22 * s
        legs = ((28 * math.sin(ph), max(0, 30 * math.sin(ph + 1.2))), (-28 * math.sin(ph), max(0, 30 * math.sin(-ph + 1.2))))
    hip = (fx, fy - 520 * s + bob)
    bw = 300 * s * design.body_w
    # legs
    for i, (a1, a2) in enumerate(legs):
        root = (hip[0] + (-1 if i == 0 else 1) * bw * 0.22, hip[1])
        tx, ty = _limb(d, root, a1, a2, 240 * s, 240 * s, 112 * s, design.pants, design.pants, 1)
        # shoe
        sx = tx + (-1 if i == 0 else 1) * 18 * s
        d.rounded_rectangle((sx - 82 * s - _O[0], ty - 26 * s - _O[0], sx + 82 * s + _O[0], ty + 50 * s + _O[0]), int(40 * s), fill=INK)
        d.rounded_rectangle((sx - 82 * s, ty - 26 * s, sx + 82 * s, ty + 50 * s), int(40 * s), fill=design.shoes)
    # torso
    top = hip[1] - 430 * s
    o = _O[0]
    torso = [(fx - bw * 0.42, top), (fx + bw * 0.42, top), (fx + bw * 0.5, hip[1] + 40 * s), (fx - bw * 0.5, hip[1] + 40 * s)]
    d.polygon([(x + (o if x > fx else -o), y + (o if y > top else -o)) for x, y in torso], fill=INK)
    d.polygon(torso, fill=design.shirt)
    if design.jacket:
        for sgn in (-1, 1):
            panel = [(fx + sgn * bw * 0.42, top), (fx + sgn * bw * 0.1, top), (fx + sgn * bw * 0.16, hip[1] + 40 * s), (fx + sgn * bw * 0.5, hip[1] + 40 * s)]
            d.polygon(panel, fill=design.jacket, outline=INK, width=int(o * 0.8))
    # arms (screen-left arm = character's right)
    sh_y = top + 60 * s
    hand_r = 46 * s
    hands = []
    for i, (a1, a2) in enumerate((pose.arm_l, pose.arm_r)):
        root = (fx + (-1 if i == 0 else 1) * bw * 0.48, sh_y)
        hands.append(_limb(d, root, a1, a2, 210 * s, 200 * s, 90 * s, design.sleeve, design.skin, hand_r))
    # neck + head
    neck_y = top + 10 * s
    d.rectangle((fx - 44 * s, neck_y - 60 * s, fx + 44 * s, neck_y + 10 * s), fill=design.skin, outline=INK, width=int(o))
    head = _head(design, pose, hs)
    if abs(pose.head_tilt) > 0.1:
        head = head.rotate(pose.head_tilt, resample=Image.BICUBIC, center=(head.width / 2, head.height - 140 * hs))
    hx = int(fx - head.width / 2)
    hy = int(neck_y - head.height + 140 * hs + 40 * hs + pose.head_dy * s)
    im.alpha_composite(head, (hx, hy))
    if abs(pose.lean) > 0.1:
        im = im.rotate(pose.lean, resample=Image.BICUBIC, center=(fx, fy))
    out = im.resize((Wc // SS, Hc // SS), Image.LANCZOS)
    return out, (int(fx / SS), int(fy / SS))
