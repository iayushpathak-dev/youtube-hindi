"""Cut-out rig on top of our existing 3D character art (2026-12-10).

Creator decision: keep the 3D look, but give it the movement of the 2D test ("3D mm movement 2d jaisa").
The pictures stay the same; the code cuts them into moving parts:
- head on its own layer, so it can tilt and bob (pivot at the neck)
- 5 mouth shapes, built from the closed and open mouth art
- blinks (lid painted over the eye)
- one gesture forearm that rotates about the elbow
- whole-body squash and stretch, and a walk bob/sway (the legs are baked into the art)
Measured points: characters/rig/rig_points.md.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "characters" / "enhanced_v1"


@dataclass
class RigSpec:
    closed: str
    opened: str
    mouth_c: tuple        # centre of the open mouth
    mouth_r: tuple        # half-size (x, y) of the open-mouth patch
    eyes: list            # [(cx, cy, rx, ry, tilt_deg)]
    neck: tuple           # head pivot
    head_cut: float       # y of the head/body split
    head_x: tuple         # x range that belongs to the head layer
    arm_box: tuple        # (x0, y0, x1, y1) of the gesture forearm+hand
    elbow: tuple          # forearm pivot
    neck_ext: tuple = None  # (x0, x1, y1): the neck strip below head_cut that moves with the head, so the seam is below the chin


SPECS = {
    "bablu": RigSpec("bablu_mouth_closed", "bablu_3d_anime", (533, 266), (46, 30),
                     [(474, 226, 25, 15, -8), (555, 198, 22, 18, -20)], (522, 334), 292, (310, 640),
                     (60, 250, 318, 560), (300, 530), (458, 590, 336)),
    "guddu": RigSpec("guddu_3d_anime", "guddu_mouth_open", (336, 320), (52, 28),
                     [(268, 249, 27, 11, -6), (357, 219, 22, 15, -14)], (328, 392), 345, (150, 520),
                     (606, 490, 733, 800), (612, 792), (268, 388, 394)),
    # measured 2026-12-10 on bholu_*.png (1024x1536): eyes, smile, chin at ~y285, thumbs-up forearm
    "bholu": RigSpec("bholu_mouth_closed", "bholu_3d_anime", (490, 238), (36, 24),
                     [(430, 201, 19, 12, -8), (492, 164, 16, 11, -15)], (468, 300), 280, (330, 590),
                     (600, 390, 770, 610), (715, 595), (440, 500, 300)),
}

# viseme -> (x scale, y scale) of the open-mouth patch; 0 = closed art
VISEMES = {1: (0.62, 0.45), 2: (0.85, 0.75), 3: (1.0, 1.08), 4: (0.55, 0.95)}


@dataclass
class RigPose:
    viseme: int = 0
    blink: bool = False
    head_tilt: float = 0.0   # degrees, +ve = counter-clockwise
    head_dy: float = 0.0     # px at native art size
    arm: float = 0.0         # forearm rotation, degrees
    squash: float = 0.0      # -1 stretch .. +1 squash
    sway: float = 0.0        # whole-body rotation about the feet, degrees


def _load(name):
    return Image.open(ART / f"{name}.png").convert("RGBA")


def _ellipse_mask(size, box, blur):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse(box, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m


@lru_cache(maxsize=None)
def _base(name):
    sp = SPECS[name]
    closed, opened = _load(sp.closed), _load(sp.opened)
    cx, cy = sp.mouth_c
    rx, ry = sp.mouth_r
    patch = opened.crop((cx - rx, cy - ry, cx + rx, cy + ry))
    return closed, patch


@lru_cache(maxsize=None)
def _blurred(name):
    return _base(name)[0].filter(ImageFilter.GaussianBlur(9))


@lru_cache(maxsize=64)
def face(name, viseme, blink):
    """Full-size art with the mouth shape and eyelids applied."""
    sp = SPECS[name]
    closed, patch = _base(name)
    im = closed.copy()
    if viseme:
        sx, sy = VISEMES[viseme]
        w, h = max(4, int(patch.width * sx)), max(4, int(patch.height * sy))
        p = patch.resize((w, h), Image.LANCZOS)
        # hide the closed lips under the new mouth with a blurred copy of the same face (keeps the shading)
        cx, cy = sp.mouth_c
        cover = _blurred(name)
        ex, ey = max(w / 2 + 10, sp.mouth_r[0] * 0.9), max(h / 2 + 8, sp.mouth_r[1] * 0.6)
        im = Image.composite(cover, im, _ellipse_mask(closed.size, (cx - ex, cy - ey, cx + ex, cy + ey), 7))
        x0, y0 = int(cx - w / 2), int(cy - h / 2 + (h - patch.height) * 0.15)
        m = _ellipse_mask((w, h), (2, 2, w - 2, h - 2), max(2, min(w, h) // 10))
        im.paste(p, (x0, y0), m)
    if blink:
        d = ImageDraw.Draw(im)
        for (ex, ey, erx, ery, tilt) in sp.eyes:
            skin = closed.getpixel((ex, int(ey + ery + 9)))
            lid = Image.new("RGBA", (erx * 4, ery * 4 + 8), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lid)
            lx, ly = lid.width / 2, lid.height / 2
            ld.ellipse((lx - erx * 1.35, ly - ery * 1.7, lx + erx * 1.35, ly + ery * 1.6), fill=skin)
            ld.arc((lx - erx * 1.1, ly - ery * 1.6, lx + erx * 1.1, ly + ery * 0.9), 20, 160, fill=(25, 18, 16, 255), width=max(3, ery // 4))
            lid = lid.filter(ImageFilter.GaussianBlur(1.6)).rotate(-tilt, resample=Image.BICUBIC)
            im.alpha_composite(lid, (int(ex - lid.width / 2), int(ey - lid.height / 2)))
    return im


@lru_cache(maxsize=None)
def _masks(name):
    sp = SPECS[name]
    closed, _ = _base(name)
    W, H = closed.size
    head = Image.new("L", (W, H), 0)
    hd = ImageDraw.Draw(head)
    hd.rectangle((sp.head_x[0], 0, sp.head_x[1], sp.head_cut), fill=255)
    if sp.neck_ext:
        hd.rectangle((sp.neck_ext[0], sp.head_cut - 2, sp.neck_ext[1], sp.neck_ext[2]), fill=255)
    # soft masks cut the moving layers; the body keeps everything except a shrunken hard core,
    # so where the soft edge is, the body is still fully opaque underneath (no see-through seam)
    head_core = head.filter(ImageFilter.MinFilter(17))
    head = head.filter(ImageFilter.GaussianBlur(6))
    arm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(arm).rectangle(sp.arm_box, fill=255)
    arm_core = arm.filter(ImageFilter.MinFilter(9))
    arm = arm.filter(ImageFilter.GaussianBlur(3))
    return head, arm, head_core, arm_core


def figure(name, pose: RigPose) -> Image.Image:
    """Full-size RGBA figure (same canvas as the source art) for this pose."""
    sp = SPECS[name]
    src = face(name, pose.viseme, pose.blink)
    head_m, arm_m, head_core, arm_core = _masks(name)
    W, H = src.size
    src_a = np.asarray(src.getchannel("A"), np.float32)

    def layer(mask):
        # keep the colours, only scale alpha (Image.composite would darken the feathered edge)
        im = src.copy()
        im.putalpha(Image.fromarray((src_a * np.asarray(mask, np.float32) / 255).astype(np.uint8)))
        return im

    head = layer(head_m)
    arm = layer(arm_m)
    rest = src.copy()
    rest.putalpha(Image.fromarray((np.asarray(src.getchannel("A"), np.float32)
                                   * (1 - np.asarray(head_core, np.float32) / 255)
                                   * (1 - np.asarray(arm_core, np.float32) / 255)).astype(np.uint8)))
    out = rest
    if abs(pose.arm) > 0.1:
        arm = arm.rotate(pose.arm, resample=Image.BICUBIC, center=sp.elbow)
    out.alpha_composite(arm)
    if abs(pose.head_tilt) > 0.1:
        head = head.rotate(pose.head_tilt, resample=Image.BICUBIC, center=sp.neck)
    out.alpha_composite(head, (0, int(pose.head_dy)))
    if pose.squash:
        k = pose.squash * 0.07
        nw, nh = int(W * (1 + k)), int(H * (1 - k))
        sq = out.resize((nw, nh), Image.LANCZOS)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.alpha_composite(sq.crop((max(0, (nw - W) // 2), 0, max(0, (nw - W) // 2) + min(W, nw), nh)),
                            (max(0, (W - nw) // 2), H - nh))
    if abs(pose.sway) > 0.1:
        out = out.rotate(pose.sway, resample=Image.BICUBIC, center=(W / 2, H - 20))
    return out
