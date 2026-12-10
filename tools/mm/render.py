"""Render a Mode Mittar episode: manual cut-out animation driven by episode.json.

What it does per frame: set → props → characters (lip-sync, idle, emotion moves,
pose swaps) → emotes → impact text / cards → captions → camera (zoom, shake, flash).
Audio: voice lines + SFX + ducked music bed, mixed in numpy, loudness-normalised by ffmpeg.
No AI video anywhere: every frame is composited from our own still artwork.
"""

from __future__ import annotations

import math
import subprocess
import wave
from collections import OrderedDict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from . import art, sfx, rig3d
from .episode import COLORS, LABELS, MAIN_CAST, SR, Timeline, build_timeline, write_publishing, write_srt

ROOT = art.ROOT
W, H = art.W, art.H
CHAR_DIR = ROOT / "characters"

# Mouth centres on the full-size source art (from Short 002's manual rig).
MOUTH = {"bablu": (555, 282), "guddu": (366, 372), "bholu": (520, 265)}
# Which file is the "other" mouth state for each character.
MOUTH_ALT = {
    "bablu": ("enhanced_v1/bablu_3d_anime.png", "enhanced_v1/bablu_mouth_closed.png", "open"),
    "guddu": ("enhanced_v1/guddu_3d_anime.png", "enhanced_v1/guddu_mouth_open.png", "closed"),
    "bholu": ("enhanced_v1/bholu_3d_anime.png", "enhanced_v1/bholu_mouth_closed.png", "open"),
}
POSE_FOR_EMO = {"shock": "shock", "happy": "happy", "angry": "angry", "sad": "sad", "eat": "eating",
                "facepalm": "facepalm", "point": "point", "smug": "happy"}
ORDER = {"bablu": 0, "guddu": 1, "bholu": 2, "bhoot": 3}


def ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


# ---------------------------------------------------------------- character art
def _patch_mouth(base: Image.Image, source: Image.Image, center, strength: float) -> Image.Image:
    x, y = center
    box = (x - 94, y - 62, x + 94, y + 62)
    patch = source.crop(box)
    mask = Image.new("L", patch.size, 0)
    ImageDraw.Draw(mask).ellipse((7, 8, patch.width - 7, patch.height - 8), fill=int(255 * strength))
    mask = mask.filter(ImageFilter.GaussianBlur(12))
    out = base.copy()
    out.paste(patch, box[:2], mask)
    return out


class CharArt:
    """Holds a character's pose images (cropped to a shared box) and head anchor."""

    def __init__(self, name: str):
        self.name = name
        base_f, alt_f, base_state = MOUTH_ALT[name]
        base = Image.open(CHAR_DIR / base_f).convert("RGBA")
        alt = Image.open(CHAR_DIR / alt_f).convert("RGBA")
        if base_state == "open":
            opened, closed = base, alt
        else:
            opened, closed = alt, base
        c = MOUTH[name]
        self.full = {
            ("base", 0.0): _patch_mouth(opened, closed, c, 1.0),
            ("base", 0.5): _patch_mouth(opened, closed, c, 0.55),
            ("base", 1.0): opened,
        }
        for pose_file in sorted((CHAR_DIR / "poses").glob(f"{name}_*.png")) if (CHAR_DIR / "poses").exists() else []:
            pose = pose_file.stem.split("_", 1)[1]
            im = Image.open(pose_file).convert("RGBA")
            if im.size != opened.size:
                im = im.resize(opened.size, Image.Resampling.LANCZOS)
            self.full[(pose, 0.0)] = im
        box = None
        for im in self.full.values():
            b = im.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox()
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        self.box = box
        self.full = {k: v.crop(box) for k, v in self.full.items()}
        self.aspect = (box[2] - box[0]) / (box[3] - box[1])
        a = np.array(self.full[("base", 0.0)].getchannel("A")) > 40
        h = a.shape[0]
        top = a[: int(h * 0.2)]
        ys, xs = np.nonzero(top)
        self.head = (xs.mean() / a.shape[1], (ys.mean() + h * 0.03) / h)  # fraction of cropped image
        self.head_r = 0.085

    def poses(self) -> set[str]:
        return {k[0] for k in self.full}


_ART: dict[str, CharArt] = {}


def char_art(name: str) -> CharArt:
    if name not in _ART:
        _ART[name] = CharArt(name)
    return _ART[name]


class SpriteCache:
    def __init__(self, limit=90):
        self.limit = limit
        self.d: OrderedDict = OrderedDict()

    def get(self, key, make):
        if key in self.d:
            self.d.move_to_end(key)
            return self.d[key]
        v = make()
        self.d[key] = v
        if len(self.d) > self.limit:
            self.d.popitem(last=False)
        return v


SPRITES = SpriteCache()


def sprite(name: str, pose: str, mouth: float, height: int, tint: str | None, angle: int, flip: bool) -> Image.Image:
    height = max(40, int(round(height / 12) * 12))

    def make():
        ca = char_art(name)
        key = (pose, mouth) if (pose, mouth) in ca.full else ((pose, 0.0) if (pose, 0.0) in ca.full else ("base", mouth))
        im = ca.full[key]
        w = max(1, round(im.width * height / im.height))
        im = im.resize((w, height), Image.Resampling.LANCZOS)
        if tint:
            color = {"red": (255, 60, 60), "blue": (80, 120, 255), "green": (90, 220, 120)}[tint]
            layer = Image.new("RGBA", im.size, color + (0,))
            layer.putalpha(im.getchannel("A").point(lambda a: int(a * 0.10)))
            im = im.copy()
            im.alpha_composite(layer)
            if tint == "blue":
                im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.55)).enhance(0.9)
        if flip:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if angle:
            im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        return im

    return SPRITES.get((name, pose, mouth, height, tint, angle, flip), make)


@lru_cache(maxsize=600)
def rig_sprite(name: str, viseme: int, blink: bool, tilt: float, dy: int, arm: int, squash: float,
               height: int, angle: int, flip: bool) -> Image.Image:
    """Clean mode: the 3D art cut into moving parts (tools/mm/rig3d.py), cropped like CharArt."""
    height = max(40, int(round(height / 6) * 6))
    fig = rig3d.figure(name, rig3d.RigPose(viseme=viseme, blink=blink, head_tilt=tilt, head_dy=dy,
                                           arm=arm, squash=squash))
    im = fig.crop(char_art(name).box)
    w = max(1, round(im.width * height / im.height))
    im = im.resize((w, height), Image.Resampling.LANCZOS)
    if flip:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if angle:
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    return im


# per-character rig motion: (speaking head tilt deg, speaking head bob px, arm (centre, swing) speaking, arm idle swing)
RIG_MOTION = {"bablu": (5.0, 9, (-1, 6), 2), "guddu": (4.0, 8, (4, 4), 2), "bholu": (2.0, 3, (0, 0), 0)}


# ---------------------------------------------------------------- layout
@dataclass
class Place:
    cx: float
    foot: float
    height: float


def layout(cast: list[str], shot: str, speaker: str | None, table: bool = False) -> dict[str, Place]:
    res = _layout(cast, shot, speaker)
    if table:
        # behind a table we only see waist-up, so lift everyone so faces clear the table top
        for k, p in res.items():
            if p.height < 1000:
                p.foot -= 330
            elif p.height < 1300:
                p.foot -= 170
            else:
                p.foot -= 40
    return res


def _layout(cast: list[str], shot: str, speaker: str | None) -> dict[str, Place]:
    cast = sorted(cast, key=lambda n: ORDER.get(n, 9))
    on = [c for c in cast]
    if shot.startswith("close:") or shot.startswith("solo:"):
        focus = shot.split(":", 1)[1]
        res = {}
        others = [c for c in on if c != focus]
        if shot.startswith("solo:"):
            return {focus: Place(540, 2120, 1720)}
        for i, o in enumerate(others):
            res[o] = Place(175 if i == 0 else 905, 1890, 780)
        res[focus] = Place(540, 2060, 1600)
        return res
    if shot.startswith("two:"):
        a, b = shot.split(":", 1)[1].split(",")
        return {a: Place(320, 1960, 1250), b: Place(770, 1960, 1250)}
    if shot == "auto" and speaker in on and len(on) > 1:
        return _layout(on, f"close:{speaker}", None)
    n = len(on)
    xs = {1: [540], 2: [320, 770], 3: [190, 540, 890], 4: [150, 400, 680, 930]}.get(n, [540])
    hs = {1: 1500, 2: 1250, 3: 1020, 4: 900}.get(n, 900)
    return {c: Place(x, 1900, hs) for c, x in zip(on, xs)}


@lru_cache(maxsize=32)
def banner_image(text: str, size: int, bg=(255, 255, 255, 245), fg=(18, 18, 18)) -> Image.Image:
    """Persistent rounded label box (top hook banner / bottom sticker), as in the creator's reference edit."""
    f = art.font(size, "ExtraBold")
    box = f.getbbox(text)
    w, h = box[2] - box[0] + 56, box[3] - box[1] + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=bg, outline=(18, 18, 18), width=4)
    d.text((28 - box[0], 15 - box[1]), text, font=f, fill=fg)
    return im


def lerp_place(a: Place, b: Place, u: float) -> Place:
    u = ease(u)
    return Place(a.cx + (b.cx - a.cx) * u, a.foot + (b.foot - a.foot) * u, a.height + (b.height - a.height) * u)


# ---------------------------------------------------------------- text
@lru_cache(maxsize=256)
def text_image(text: str, size: int, fill=(255, 214, 64), stroke=10, weight="ExtraBold") -> Image.Image:
    f = art.font(size, weight)
    box = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (box[2] - box[0] + 20, box[3] - box[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - box[0], 10 - box[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=art.INK)
    return im


def paste_center(canvas: Image.Image, im: Image.Image, cx: float, cy: float, scale=1.0, angle=0.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.Resampling.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def wrap(text: str, f, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        cand = w if not cur else cur + " " + w
        if cur and f.getlength(cand) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def draw_caption(canvas: Image.Image, beat, t: float):
    who, text = beat.who, beat.text
    dur = max(0.01, beat.end - beat.start)
    u = (t - beat.start) / dur
    size = 74
    f = art.font(size)
    lines = wrap(text, f, 860)
    if len(lines) > 2:
        size = 62
        f = art.font(size)
        lines = wrap(text, f, 880)
    d = ImageDraw.Draw(canvas, "RGBA")
    accent = COLORS.get(who, (255, 255, 255))
    total_chars = max(1, len(text.replace(" ", "")))
    done_chars = u * total_chars * 1.08
    line_h = int(size * 1.32)
    y0 = 1450 - (len(lines) * line_h) // 2
    # speaker pill
    label = LABELS.get(who, who)
    lf = art.font(40)
    lw = lf.getlength(label) + 44
    pill_y = y0 - 72
    d.rounded_rectangle((540 - lw / 2, pill_y, 540 + lw / 2, pill_y + 58), 29, fill=accent + (255,), outline=art.INK, width=4)
    d.text((540, pill_y + 30), label, font=lf, fill=art.INK, anchor="mm")
    count = 0
    for i, line in enumerate(lines):
        words = line.split()
        widths = [f.getlength(w) for w in words]
        space = f.getlength(" ")
        total = sum(widths) + space * (len(words) - 1)
        x = 540 - total / 2
        y = y0 + i * line_h + line_h // 2
        for w, ww in zip(words, widths):
            lit = count < done_chars
            count += len(w)
            color = (255, 222, 70) if lit else (255, 255, 255)
            d.text((x, y), w, font=f, fill=color, anchor="lm", stroke_width=9, stroke_fill=art.INK)
            x += ww + space


# ---------------------------------------------------------------- renderer
class Renderer:
    def __init__(self, ep_id: str, fps: int = 30, draft: bool = False):
        self.fps = fps
        self.draft = draft
        self.tl: Timeline = build_timeline(ep_id, fps)
        self.ep = self.tl.ep
        self.beats = self.tl.beats
        self.cast_default = self.ep.get("cast", list(MAIN_CAST))
        # "style": "clean" = rigged movement (head, blinks, mouth shapes, arm), no colour flashes,
        # fewer stickers/labels, smooth camera glides instead of hard cuts
        self.clean = self.ep.get("style") == "clean"
        self._scene_state()

    # -- precompute per-beat cast, layout, props
    def _scene_state(self):
        self.beat_layout = []
        self.beat_props = []
        self.beat_hidden = []
        self.beat_alt = []
        hidden: set[str] = set()
        props: dict[str, dict] = {}
        last_amount = 0
        prev_scene = -1
        for b in self.beats:
            scene = self.ep["scenes"][b.scene]
            if b.scene != prev_scene:
                props = {}
                # "hidden": cast members off screen until a later enter_ move
                hidden = set(scene.get("hidden", []))
                prev_scene = b.scene
            for n_, mv in (b.data.get("move") or {}).items():
                if mv.startswith("enter_"):
                    hidden.discard(n_)
            self.beat_hidden.append(set(hidden))
            for n_, mv in (b.data.get("move") or {}).items():
                if mv.startswith(("exit_", "run_")):
                    hidden.add(n_)
            cast = scene.get("cast", self.cast_default)
            d = b.data
            speaker = b.who if b.who in cast else None
            shot = d.get("shot", scene.get("shot", "auto"))
            fast = self.ep.get("edit") == "fast_cuts"
            visible = [c for c in cast if c not in hidden]
            if fast and "shot" not in d and "shot" not in scene and speaker and len(visible) > 1:
                # fast-cut edit (creator reference 2026-12-10): every line is a new shot.
                # Alternate speaker close-up / wide; on long lines cut to a reaction shot of a listener.
                self._shot_n = getattr(self, "_shot_n", 0) + 1
                shot = f"close:{speaker}" if self._shot_n % 3 else "wide"
            self.beat_layout.append(layout(cast, shot, speaker, bool(scene.get("table"))))
            alt = None
            if fast and speaker and (b.end - b.start) > 2.2 and len(visible) > 1 and "shot" not in d:
                listeners = [c for c in visible if c != speaker]
                react = (d.get("react") or {})
                who_r = next((c for c in listeners if c in react), listeners[self._shot_n % len(listeners)] if listeners else None)
                if who_r:
                    alt = (b.start + (b.end - b.start) * 0.62, layout(cast, f"close:{who_r}", None, bool(scene.get("table"))))
            self.beat_alt.append(alt)
            if d.get("clear_props"):
                props = {}
            for p in (d.get("props") or ([d["prop"]] if d.get("prop") else [])):
                p = dict(p)
                slot = p.get("slot", "center")
                if p.get("name") == "bill":
                    p["from"] = last_amount
                    last_amount = p.get("amount", 0)
                p["since"] = b.start
                if p.get("remove"):
                    props.pop(slot, None)
                else:
                    props[slot] = p
            self.beat_props.append(dict(props))
            for slot in [s for s, p in props.items() if p.get("once")]:
                props.pop(slot)

    def beat_at(self, t: float) -> int:
        for i, b in enumerate(self.beats):
            if t < b.slot_end:
                return i
        return len(self.beats) - 1

    # -- characters
    def char_state(self, name, place: Place, i_beat: int, t: float):
        b = self.beats[i_beat]
        d = b.data
        lt = t - b.start
        speaking = b.who == name and b.start <= t < b.end
        # an interrupted line keeps playing under the next one: keep that mouth moving too
        if not speaking and i_beat > 0:
            pb = self.beats[i_beat - 1]
            if pb.who == name and pb.start <= t < pb.end:
                b, lt, speaking = pb, t - pb.start, True
        emo = d.get("emo") if b.who == name else (d.get("react") or {}).get(name)
        if not emo and b.who != name and (d.get("react_all")):
            emo = d["react_all"]
        mouth = 0.0
        if speaking:
            if b.envelope is not None:
                k = min(len(b.envelope) - 1, int(lt * self.fps))
                mouth = b.envelope[k]
            else:
                cyc = (lt * 3.6) % 1.0
                mouth = 1.0 if cyc < 0.4 else (0.5 if cyc < 0.6 else 0.0)
        seed = ORDER.get(name, 5)
        x, y, h = place.cx, place.foot, place.height
        sy = 1.0 + 0.007 * math.sin(2 * math.pi * 0.33 * t + seed)
        angle = 0
        tint = None
        if self.clean:
            sy = 1.0  # breathing as a small rise instead of a size change (no 12-px size steps)
            y -= 4 * math.sin(2 * math.pi * 0.3 * t + seed)
        elif speaking:
            y -= 7 * abs(math.sin(lt * 7.5 + seed))
        if emo == "shock":
            y -= 90 * math.exp(-lt * 6) * math.sin(min(lt * 14, math.pi))
            h *= 1.0 + 0.05 * math.exp(-lt * 5)
        elif emo == "angry":
            if self.clean:
                x += 4 * math.sin(lt * 38) * math.exp(-lt * 2.5)
            else:
                x += 9 * math.sin(lt * 80)
                tint = "red" if (lt * 4) % 1 < 0.5 else None
        elif emo == "sad":
            y += 26
            h *= 0.97
            tint = "blue"
        elif emo == "happy":
            y -= 26 * abs(math.sin(lt * 6.5))
        elif emo == "smug":
            angle = -4
        elif emo == "confused":
            angle = int(round(4 * math.sin(lt * 2.5)))
        elif emo == "eat":
            y -= 6 * abs(math.sin(lt * 12))
        elif emo == "cold":
            x += 4 * math.sin(lt * 60)
            tint = "blue"
        elif emo == "sick":
            tint = "green"
        flip_spin = False
        move = (d.get("move") or {}).get(name)
        if move:
            dur = float(d.get("move_dur", 0.45))
            u = min(1.0, max(0.0, lt / dur))
            side = 1 if move.endswith("right") else -1
            if move.startswith("enter_"):
                x += side * 760 * (1 - ease(u))
                y -= 40 * abs(math.sin(u * math.pi * 3)) * (1 - u)
            elif move.startswith(("exit_", "run_")):
                x += side * 1300 * u ** 1.6
                angle = -side * 9
                y -= 18 * abs(math.sin(lt * 18))
            elif move.startswith("sneak_"):
                x += side * 150 * u
                y -= 10 * abs(math.sin(lt * 9))
            elif move == "jump":
                y -= 190 * math.sin(math.pi * u)
                h *= 1 - 0.07 * math.exp(-max(0.0, lt - dur) * 12) * (lt > dur)
            elif move.startswith("faint"):
                fs = -1 if move.endswith("left") else 1
                # behind a table the feet are hidden, so a big tilt would sink the body out of frame
                tilt = 32 if self.ep["scenes"][b.scene].get("table") else 84
                angle = -fs * int(tilt * ease(u) + 3 * math.sin(lt * 6) * (u >= 1))
                x += fs * h * 0.12 * ease(u)
                y += h * 0.05 * ease(u)
                x = min(max(x, 140), W - 140)
            elif move == "spin":
                flip_spin = int(lt / 0.07) % 2 == 1 and lt < 0.7
                y -= 30 * math.sin(min(1.0, lt / 0.7) * math.pi)
            elif move.startswith("knock"):
                ks = -1 if move.endswith("left") else 1
                x += ks * 110 * math.exp(-lt * 4) * min(1.0, lt * 10)
                angle = -ks * int(12 * math.exp(-lt * 3))
            elif move == "shrink":
                h *= 1 - 0.32 * ease(u)
            elif move == "grow":
                h *= 1 + 0.35 * ease(u)
            elif move == "tremble":
                x += (3 * math.sin(lt * 45)) if self.clean else 6 * math.sin(lt * 95)
            elif move == "float":
                y -= 60 * ease(u) + 12 * math.sin(lt * 4)
            elif move == "lean_in":
                x += (540 - x) * 0.3 * ease(u)
                h *= 1 + 0.1 * ease(u)
        if self.clean:
            tint = None
        self._speaking, self._lt = speaking, lt
        pose = POSE_FOR_EMO.get(emo, "base") if emo else "base"
        if pose not in char_art(name).poses():
            pose = "base"
        self._flip_spin = flip_spin
        return x, y, h * sy, mouth, pose, angle, tint, emo

    def rig_pose(self, name, mouth, emo, t, x, places, b):
        """Rig controls for one frame: (viseme, blink, head tilt, head bob, arm, squash)."""
        seed = ORDER.get(name, 5)
        tilt_amp, bob_amp, (arm_c, arm_sw), arm_idle = RIG_MOTION.get(name, (3.0, 6, (0, 0), 0))
        speaking, lt = self._speaking, self._lt
        viseme = 0
        if speaking and mouth > 0.12:
            pick = (int(lt * 12) * 7 + seed * 3) % 4
            viseme = [3, 2, 4, 3][pick] if mouth > 0.55 else [1, 2, 1, 4][pick]
        blink = ((t + seed * 0.77) % (2.9 + 0.35 * seed)) < 0.11
        if speaking:
            tilt = tilt_amp * math.sin(lt * 5.2 + seed)
            dy = -bob_amp * mouth
            arm = arm_c + arm_sw * math.sin(lt * 3.9 + seed)
        else:
            tilt = 1.2 * math.sin(t * 1.5 + seed)
            dy = 0.0
            arm = arm_c * (arm_sw > 0) + arm_idle * math.sin(t * 1.2 + seed)
            if b.who and b.who != name and b.who in places:  # look towards whoever is talking
                tilt += 2.5 if places[b.who].cx < x else -2.5
        squash = 0.0
        if emo == "shock" and b.who == name and lt < 0.25:
            squash = -1 + lt * 4
        return (viseme, blink, round(tilt * 2) / 2, int(round(dy)), int(round(arm)), round(squash, 1))

    def draw_characters(self, frame: Image.Image, i_beat: int, t: float) -> dict:
        b = self.beats[i_beat]
        target = self.beat_layout[i_beat]
        prev = self.beat_layout[i_beat - 1] if i_beat > 0 and self.beats[i_beat - 1].scene == b.scene else target
        u = (t - b.start) / (0.32 if self.clean else 0.22)
        if self.ep.get("edit") == "fast_cuts":
            if not self.clean:
                u = 1.0  # hard cut, no camera glide
            alt = self.beat_alt[i_beat]
            if alt and t >= alt[0]:
                target = alt[1]
        heads = {}
        order = sorted(target, key=lambda n: (n == b.who, ORDER.get(n, 9)))
        for name in order:
            place = target[name]
            if name in prev:
                place = lerp_place(prev[name], place, u)
            if name in self.beat_hidden[i_beat]:
                continue
            if name == "bhoot":
                heads[name] = self.draw_bhoot(frame, place, i_beat, t)
                continue
            x, y, h, mouth, pose, angle, tint, emo = self.char_state(name, place, i_beat, t)
            flip = bool(self.ep["scenes"][b.scene].get("flip", {}).get(name, False)) ^ self._flip_spin
            if angle and abs(angle) > 30:
                angle = int(round(angle / 3) * 3)
            if self.clean and self.ep.get("rig", True) and name in rig3d.SPECS:
                im = rig_sprite(name, *self.rig_pose(name, mouth, emo, t, x, target, b), int(h), angle, flip)
            else:
                im = sprite(name, pose, mouth, int(h), tint, angle, flip)
            left = int(x - im.width / 2)
            top = int(y - im.height)
            frame.alpha_composite(im, (left, top)) if left >= 0 and top >= 0 else self._paste_clipped(frame, im, left, top)
            ca = char_art(name)
            hx = left + (1 - ca.head[0] if flip else ca.head[0]) * im.width
            hy = top + ca.head[1] * im.height
            heads[name] = (hx, hy, ca.head_r * im.height, emo)
        return heads

    @staticmethod
    def _paste_clipped(frame, im, left, top):
        crop = (max(0, -left), max(0, -top), im.width, im.height)
        if crop[0] >= crop[2] or crop[1] >= crop[3]:
            return  # fully off screen (e.g. mid enter_/exit_ move)
        part = im.crop(crop)
        frame.alpha_composite(part, (max(0, left), max(0, top)))

    def draw_bhoot(self, frame, place: Place, i_beat, t):
        b = self.beats[i_beat]
        lt = t - b.start
        speaking = b.who == "bhoot" and b.start <= t < b.end
        mouth = 0.0
        if speaking:
            if b.envelope is not None:
                mouth = b.envelope[min(len(b.envelope) - 1, int(lt * self.fps))]
            else:
                mouth = 1.0 if (lt * 3.6) % 1 < 0.45 else 0.2
        emo = b.data.get("emo") if b.who == "bhoot" else (b.data.get("react") or {}).get("bhoot", "neutral")
        x = place.cx
        y = place.foot - place.height * 0.18 - 25 * math.sin(t * 2.2)
        scale = 1.0
        if emo == "shock":
            y -= 80 * math.exp(-lt * 6) * math.sin(min(lt * 14, math.pi))
        move = (b.data.get("move") or {}).get("bhoot")
        if move:
            dur = float(b.data.get("move_dur", 0.45))
            u = min(1.0, max(0.0, lt / dur))
            side = 1 if move.endswith("right") else -1
            if move.startswith("enter_"):
                x += side * 900 * (1 - ease(u))
            elif move.startswith(("exit_", "run_")):
                x += side * 1400 * u ** 1.6
            elif move == "jump":
                y -= 240 * math.sin(math.pi * u)
            elif move == "tremble":
                x += 9 * math.sin(lt * 95)
            elif move == "shrink":
                scale = 1 - 0.45 * ease(u)
            elif move == "grow":
                scale = 1 + 0.35 * ease(u)
            elif move == "float":
                y -= 90 * ease(u) + 14 * math.sin(lt * 4)
            elif move.startswith("knock"):
                x += side * 160 * math.exp(-lt * 4) * min(1.0, lt * 10)
                y += 30 * math.exp(-lt * 4) * min(1.0, lt * 10)
        h = int(place.height * 0.82 * scale / 12) * 12
        im = draw_bhoot_cached(h, round(mouth * 2) / 2, round(t * 6) / 6, emo or "neutral", self.ep.get("bhoot_style", "bhootu"))
        left, top = int(x - im.width / 2), int(y - im.height)
        self._paste_clipped(frame, im, left, top)
        return (x, top + im.height * 0.3, im.height * 0.16, emo)

    # -- props, emotes, text
    def draw_props(self, frame, i_beat, t):
        # props sit in FRONT of the characters: "hand" = held/table height, "top" = sky area (bills, signs)
        on_table = art.TABLE_Y + 20  # props rest on the table top
        slots = {"center": (540, on_table - 110, 280), "hand": (540, 1020, 300), "left": (250, on_table - 100, 240),
                 "right": (830, on_table - 100, 240),
                 "top": (540, 600, 300), "bill": (540, 620, 0)}
        for slot, p in self.beat_props[i_beat].items():
            cx, cy, size = slots.get(slot, slots["center"])
            cx, cy = p.get("x", cx), p.get("y", cy)
            size = p.get("size", size)
            age = t - p["since"]
            pop = ease(age / 0.25)
            float_y = 8 * math.sin(t * 2.4)
            if p["name"] == "bill":
                cur = int(p["from"] + (p.get("amount", 0) - p["from"]) * ease(age / 0.6))
                im = art.draw_bill(cur, p.get("items", []))
                scale = (p.get("scale", 0.62)) * (0.6 + 0.4 * pop) * (1 + 0.06 * math.exp(-age * 5))
                cx, cy = p.get("x", 540), p.get("y", 400)
                paste_center(frame, im, cx, cy + float_y, scale, -3)
            else:
                im = art.prop_image(p["name"], size, p.get("label", ""))
                ang = p.get("angle", 0)
                scale = 0.4 + 0.6 * pop
                path = p.get("path")
                if path:
                    pdur = float(path.get("dur", 0.6))
                    pu = min(1.0, max(0.0, (age - float(path.get("delay", 0))) / pdur))
                    tx, ty = path["to"]
                    e = pu if path.get("linear") else ease(pu)
                    x0, y0 = cx, cy
                    cx = x0 + (tx - x0) * e
                    cy = y0 + (ty - y0) * e - float(path.get("arc", 0)) * math.sin(math.pi * pu)
                    ang = ang + float(path.get("spin", 0)) * pu
                    scale = 1.0
                    if pu >= 1.0 and path.get("vanish"):
                        continue
                    float_y = 0
                paste_center(frame, im, cx, cy + float_y, scale, ang)

    def draw_emotes(self, frame, i_beat, t, heads):
        b = self.beats[i_beat]
        u = (t - b.start) / max(0.1, b.slot_end - b.start)
        emotes = dict(b.data.get("emote", {})) if isinstance(b.data.get("emote"), dict) else {}
        if isinstance(b.data.get("emote"), str) and b.who:
            emotes[b.who] = b.data["emote"]
        auto = {} if self.clean else {"shock": "shock", "confused": "question", "angry": "anger", "cold": "cold"}
        for name, (hx, hy, r, emo) in heads.items():
            kind = emotes.get(name) or auto.get(emo or "")
            if kind:
                art.draw_emote(frame, kind, hx, hy, r, u, t)

    def draw_overlays(self, frame, i_beat, t):
        b = self.beats[i_beat]
        d = b.data
        lt = t - b.start
        if t < float(self.ep.get("hook_seconds", 2.4)) and self.ep.get("hook_text"):
            series = self.ep.get("series")
            if series:
                tag = text_image(series, 46, fill=(255, 255, 255), stroke=6)
                pill = Image.new("RGBA", (tag.width + 40, tag.height + 12), (0, 0, 0, 0))
                ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), 30, fill=(226, 59, 59, 235))
                pill.alpha_composite(tag, (20, 6))
                paste_center(frame, pill, 540, 175)
            pulse = 1 + 0.04 * math.sin(t * 9)
            paste_center(frame, text_image(self.ep["hook_text"], int(self.ep.get("hook_size", 128))), 540, 320, pulse * ease(t / 0.18) + 0.001, -2)
        if self.ep.get("hook_banner") and self.ep.get("hook_text") and t >= float(self.ep.get("hook_seconds", 2.4)):
            ban = banner_image(self.ep.get("banner_text", self.ep["hook_text"]), 58)
            paste_center(frame, ban, 540, 150)
        if self.ep.get("end_sticker") and t >= 1.0 and not self.clean:
            st = banner_image(self.ep["end_sticker"], 44, bg=(20, 20, 28, 225), fg=(255, 255, 255))
            paste_center(frame, st, 540, 1835)
        if d.get("text"):
            img = text_image(d["text"], int(d.get("text_size", 120)), tuple(d.get("text_color", (255, 214, 64))))
            scale = 0.3 + 0.7 * ease(lt / 0.16) + 0.08 * math.exp(-lt * 8)
            paste_center(frame, img, 540, d.get("text_y", 330), scale, d.get("text_angle", -3))
        if d.get("card"):
            a = min(1.0, lt / 0.12, max(0.0, (b.end - t) / 0.12))
            ov = Image.new("RGBA", (W, H), (14, 20, 54, int(235 * a)))
            frame.alpha_composite(ov)
            paste_center(frame, text_image(d["card"], 110, fill=(255, 247, 232)), 540, 900, 0.8 + 0.2 * a)
        offscreen = b.who and b.start <= t < b.end and b.who not in self.beat_layout[i_beat] and b.who != "bhoot"
        if offscreen and not self.clean:
            label = f"{LABELS.get(b.who, b.who)} (ऑफ़-स्क्रीन)"
            img = text_image(label, 48, fill=COLORS.get(b.who, (255, 255, 255)), stroke=7)
            wob = 6 * math.sin(t * 20)
            paste_center(frame, img, 540 + wob, 240)
        if b.who and b.start <= t < b.end and not d.get("no_caption"):
            draw_caption(frame, b, t)
        tail_from = self.tl.duration - float(self.ep.get("end_tag_seconds", 0.0))
        if self.ep.get("end_tag") and t >= tail_from:
            paste_center(frame, text_image(self.ep["end_tag"], 84, fill=(255, 247, 232)), 540, 330)

    # -- camera
    def camera(self, frame: Image.Image, i_beat: int, t: float, heads) -> Image.Image:
        b = self.beats[i_beat]
        fx = b.data.get("fx", [])
        lt = t - b.start
        z, sx, sy, flash = 1.0, 0.0, 0.0, 0.0
        focus = (540, 760)
        if b.who in heads:
            focus = heads[b.who][:2]
        if self.clean:
            fx = [f for f in fx if f != "whip"]
            # slow push-in on every line keeps the frame alive without jumps
            z *= 1 + 0.035 * ease(min(1.0, lt / max(1.0, b.slot_end - b.start)))
        if "zoom" in fx:
            z *= 1 + (0.07 if self.clean else 0.14) * ease(lt / (0.2 if self.clean else 0.12)) * (0.75 + 0.25 * math.exp(-lt * 2))
        if "slowzoom" in fx:
            z *= 1 + 0.10 * min(1.0, lt / max(0.5, b.slot_end - b.start))
        if "shake" in fx:
            k = (12 if self.clean else 26) * math.exp(-lt * 4)
            sx, sy = k * math.sin(lt * 63), k * math.cos(lt * 51)
        if "flash" in fx:
            flash = max(0.0, 0.7 - lt * 4)
        if "whip" in fx and lt < 0.25:
            frame = frame.filter(ImageFilter.BoxBlur(int(30 * (1 - lt / 0.25)) + 1))
            sx += 300 * (1 - ease(lt / 0.25))
        if sx or sy:
            z = max(z, 1.06)  # leave room inside the frame for the shake
        if z != 1.0:
            cw, ch = W / z, H / z
            cx = min(max(focus[0] - sx / z, cw / 2), W - cw / 2)
            cy = min(max(focus[1] - sy / z, ch / 2), H - ch / 2)
            box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
            frame = frame.resize((W, H), Image.Resampling.BILINEAR, box=box)
        if flash:
            frame = Image.blend(frame, Image.new(frame.mode, frame.size, (255, 255, 255, 255)), flash)
        if "freeze" in fx:
            frame = ImageEnhance.Contrast(ImageEnhance.Color(frame).enhance(0.15)).enhance(1.15)
        if "spotlight" in fx:
            sxy = b.data.get("spot", [540, 900, 330])
            mask = Image.new("L", (W, H), 200)
            ImageDraw.Draw(mask).ellipse((sxy[0] - sxy[2], sxy[1] - sxy[2], sxy[0] + sxy[2], sxy[1] + sxy[2]), fill=0)
            dark = Image.new("RGBA", (W, H), (0, 0, 10, 255))
            dark.putalpha(mask.filter(ImageFilter.GaussianBlur(40)))
            frame.alpha_composite(dark)
        if "speedlines" in fx:
            frame.alpha_composite(speedlines(int(t * 15), focus))
        return frame

    def frame(self, t: float) -> Image.Image:
        i = self.beat_at(t)
        b = self.beats[i]
        scene = self.ep["scenes"][b.scene]
        frame = art.background(scene.get("set", "studio")).copy()
        heads = self.draw_characters(frame, i, t)
        if scene.get("table"):
            frame.alpha_composite(art.table_image(scene["table"] if isinstance(scene["table"], str) else "wood"), (0, art.TABLE_Y))
        self.draw_props(frame, i, t)
        self.draw_emotes(frame, i, t, heads)
        frame = self.camera(frame, i, t, heads)
        self.draw_overlays(frame, i, t)
        return frame.convert("RGB")

    # -- audio
    def mix_audio(self) -> np.ndarray:
        n = int(self.tl.duration * SR) + SR
        voice = np.zeros(n, np.float32)
        fxbus = np.zeros(n, np.float32)
        for b in self.beats:
            if b.samples is not None:
                s = int(b.start * SR)
                seg = b.samples[: n - s] * float(b.data.get("gain", 1.0))
                voice[s: s + len(seg)] += seg
            for cue in b.data.get("sfx", []):
                if isinstance(cue, str):
                    name, off, vol = cue, 0.0, 0.8
                else:
                    name = cue[0]
                    off = cue[1] if len(cue) > 1 else 0.0
                    vol = cue[2] if len(cue) > 2 else 0.8
                x = load_cue(name)
                s = int((b.start + float(off)) * SR)
                if s < n:
                    seg = x[: n - s] * float(vol)
                    fxbus[s: s + len(seg)] += seg
        music = np.zeros(n, np.float32)
        for s_i, scene in enumerate(self.ep["scenes"]):
            name = scene.get("music", self.ep.get("music"))
            sb = [b for b in self.beats if b.scene == s_i]
            if not name or name == "none" or not sb:
                continue
            bed = load_music(name)
            a, z = int(sb[0].start * SR), int(sb[-1].slot_end * SR)
            if s_i == len(self.ep["scenes"]) - 1:
                z = n
            reps = int(np.ceil((z - a) / len(bed))) + 1
            seg = np.tile(bed, reps)[: z - a]
            fade = min(len(seg), int(0.25 * SR))
            seg[:fade] *= np.linspace(0, 1, fade)
            seg[-fade:] *= np.linspace(1, 0, fade)
            music[a:z] += seg * float(scene.get("music_volume", self.ep.get("music_volume", 0.22)))
        # duck music under dialogue, cut it on music_cut beats
        env = np.abs(voice)
        k = int(0.08 * SR)
        env = np.convolve(env, np.ones(k) / k, mode="same")
        duck = 1 - 0.65 * np.clip(env / 0.05, 0, 1)
        gain = np.convolve(duck, np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
        for b in self.beats:
            if b.data.get("music_cut"):
                gain[int(b.start * SR): int(b.slot_end * SR)] = 0.0
        music *= gain.astype(np.float32)
        out = voice + 0.9 * fxbus + music
        return out[: int(self.tl.duration * SR)]

    # -- output
    def render(self, out_dir: Path | None = None) -> Path:
        out_dir = out_dir or (self.tl.folder / "out")
        out_dir.mkdir(parents=True, exist_ok=True)
        pub = self.tl.folder / "publish"
        pub.mkdir(exist_ok=True)
        ep_id = self.ep["id"]
        video = out_dir / f"{ep_id}{'_draft' if self.draft else ''}.mp4"
        silent = out_dir / "_picture.mp4"
        audio = out_dir / "_mix.wav"
        fps = self.fps
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
        if self.draft:
            cmd += ["-vf", "scale=540:960"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20" if not self.draft else "26", "-pix_fmt", "yuv420p", str(silent)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        total = int(self.tl.duration * fps)
        for f_i in range(total):
            proc.stdin.write(self.frame(f_i / fps).tobytes())
            if f_i % (fps * 5) == 0:
                print(f"  frame {f_i}/{total}", flush=True)
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg video encode failed")
        mix = self.mix_audio()
        with wave.open(str(audio), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", str(video)], check=True)
        silent.unlink()
        audio.unlink()
        # cover + sidecar files
        cover_t = float(self.ep.get("cover_time", 0.6))
        self.frame(min(cover_t, self.tl.duration - 0.1)).save(pub / "cover.jpg", quality=92)
        write_srt(self.tl, pub / "subtitles.srt")
        write_publishing(self.tl, pub / "upload.md")
        return video


@lru_cache(maxsize=32)
def speedlines(seed: int, focus) -> Image.Image:
    """Anime concentration lines aimed at the focus point (changes every 1/15 s)."""
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fx_, fy_ = int(focus[0]), int(focus[1])
    for _ in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(330, 520)
        r1 = 1500
        wdt = rng.uniform(0.006, 0.02)
        p0 = (fx_ + math.cos(a) * r0, fy_ + math.sin(a) * r0)
        p1 = (fx_ + math.cos(a - wdt) * r1, fy_ + math.sin(a - wdt) * r1)
        p2 = (fx_ + math.cos(a + wdt) * r1, fy_ + math.sin(a + wdt) * r1)
        d.polygon([p0, p1, p2], fill=(255, 255, 255, int(rng.uniform(120, 220))))
    return im


@lru_cache(maxsize=64)
def draw_bhoot_cached(h, mouth, t, mood, style="classic"):
    return art.draw_bhoot(h, mouth, t, mood, style)


@lru_cache(maxsize=128)
def load_cue(name: str) -> np.ndarray:
    from .episode import decode
    return decode(sfx.cue_path(name))


@lru_cache(maxsize=16)
def load_music(name: str) -> np.ndarray:
    from .episode import decode
    return decode(sfx.music_path(name))
