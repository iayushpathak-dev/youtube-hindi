"""Episode files: load, build the timeline, write the voice batch, SRT and upload copy.

An episode lives in content/episodes/<id>/episode.json. See tools/README.md for the schema.
"""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EPISODES = ROOT / "content" / "episodes"
SR = 48000

# Where the repo lives on the creator's Windows laptop (used inside the voice batch JSON).
WIN_ROOT = os.environ.get("MM_WIN_ROOT", "D:/practise/youtube-hindi")

MAIN_CAST = ("bablu", "guddu", "bholu")

# Voice settings per speaker for voice/generate_character_voiceovers.py (Chatterbox, Hindi).
VOICES = {
    "bablu": {"char": "bablu", "exaggeration": 0.50, "cfg_weight": 0.35, "speed": 1.00},
    "guddu": {"char": "guddu", "exaggeration": 0.34, "cfg_weight": 0.32, "speed": 0.95},
    "bholu": {"char": "bholu", "exaggeration": 0.44, "cfg_weight": 0.32, "speed": 0.95},
    "mummy": {"char": "gemini_hi", "exaggeration": 0.55, "cfg_weight": 0.28, "speed": 1.00},
    "aunty": {"char": "gemini_in_alt", "exaggeration": 0.55, "cfg_weight": 0.28, "speed": 1.00},
    "papa": {"char": "papa", "exaggeration": 0.40, "cfg_weight": 0.22, "speed": 0.95},
    "bhaiya": {"char": "gpt", "exaggeration": 0.45, "cfg_weight": 0.30, "speed": 1.00},
    "bhoot": {"char": "claude", "exaggeration": 0.62, "cfg_weight": 0.28, "speed": 0.92},
}

# Delivery per line. A beat's "tone" (or, if absent, its "emo") picks one of these and it
# replaces the character's flat default, so an angry line is generated angry and a shocked
# line shocked. Chatterbox: higher exaggeration = more emotion (and faster speech), lower
# cfg_weight = looser, more expressive pacing. Starting values; tune by ear in TONE_NOTES.
TONES = {
    "neutral":   {"exaggeration": 0.50, "cfg_weight": 0.40, "temperature": 0.70, "speed": 1.00},
    "happy":     {"exaggeration": 0.80, "cfg_weight": 0.32, "temperature": 0.80, "speed": 1.03},
    "excited":   {"exaggeration": 0.95, "cfg_weight": 0.28, "temperature": 0.85, "speed": 1.06},
    "angry":     {"exaggeration": 1.00, "cfg_weight": 0.25, "temperature": 0.80, "speed": 1.04},
    "shout":     {"exaggeration": 1.25, "cfg_weight": 0.20, "temperature": 0.85, "speed": 1.06},
    "shock":     {"exaggeration": 1.05, "cfg_weight": 0.25, "temperature": 0.85, "speed": 1.08},
    "scared":    {"exaggeration": 0.95, "cfg_weight": 0.30, "temperature": 0.85, "speed": 1.08},
    "sad":       {"exaggeration": 0.35, "cfg_weight": 0.50, "temperature": 0.65, "speed": 0.90},
    "whisper":   {"exaggeration": 0.30, "cfg_weight": 0.50, "temperature": 0.60, "speed": 0.95, "gain": 0.6},
    "smug":      {"exaggeration": 0.65, "cfg_weight": 0.45, "temperature": 0.75, "speed": 0.94},
    "sarcastic": {"exaggeration": 0.60, "cfg_weight": 0.45, "temperature": 0.75, "speed": 0.92},
    "confused":  {"exaggeration": 0.70, "cfg_weight": 0.35, "temperature": 0.80, "speed": 0.96},
    "tired":     {"exaggeration": 0.30, "cfg_weight": 0.55, "temperature": 0.60, "speed": 0.88},
}
# Visual "emo" names that map to a different tone name.
EMO_TO_TONE = {"cold": "scared", "eat": "happy"}
# How many takes to generate per line; the renderer keeps the most expressive one.
TAKES_PER_LINE = 3


def tone_of(beat: dict) -> str:
    tone = beat.get("tone") or EMO_TO_TONE.get(beat.get("emo", ""), beat.get("emo")) or "neutral"
    return tone if tone in TONES else "neutral"


def voice_settings(who: str, beat: dict) -> dict:
    """Character voice + the line's tone. The character keeps its own offset (Guddu calmer,
    Bhoot wilder) so tones still sound like that character."""
    base = dict(VOICES.get(who, {"char": who}))
    tone = TONES[tone_of(beat)]
    offset = float(base.get("exaggeration", 0.45)) - 0.45
    v = {"char": base["char"]}
    v["exaggeration"] = round(min(1.4, max(0.25, tone["exaggeration"] + offset)), 2)
    v["cfg_weight"] = tone["cfg_weight"]
    v["temperature"] = tone["temperature"]
    v["speed"] = round(float(base.get("speed", 1.0)) * tone["speed"], 3)
    v.update(beat.get("voice", {}))  # per-line manual override still wins
    return v


# Post-processing applied when the renderer decodes a voice line (ffmpeg -af).
VOICE_FX = {
    "bhoot": "asetrate=40800,aresample=48000,atempo=1.1765,aecho=0.8:0.55:70:0.3",
    "mummy": "highpass=f=120",
}

# "voice_soft": true on an episode: take the edge off loud/shouted takes (less hiss and
# harshness on top, gentle compression so shouts don't jump out, a little quieter overall)
SOFT_VOICE_FX = ("highshelf=f=4500:g=-4,lowpass=f=10500,"
                 "acompressor=threshold=0.1:ratio=2.5:attack=10:release=160,volume=0.92")

LABELS = {
    "bablu": "BABLU", "guddu": "GUDDU", "bholu": "BHOLU", "bhoot": "भूतू",
    "mummy": "मम्मी", "papa": "पापा", "aunty": "शर्मा आंटी", "bhaiya": "काउंटर वाला भैया",
}
COLORS = {
    "bablu": (226, 59, 59), "guddu": (79, 123, 224), "bholu": (255, 197, 49), "bhoot": (200, 210, 255),
    "mummy": (255, 120, 170), "papa": (150, 150, 160), "aunty": (190, 120, 255), "bhaiya": (60, 200, 140),
}


@dataclass
class Beat:
    index: int
    scene: int
    data: dict
    start: float
    end: float          # end of speech / action
    slot_end: float     # end including the pause after it
    who: str | None = None
    text: str | None = None
    audio: Path | None = None
    samples: np.ndarray | None = None
    envelope: np.ndarray | None = None  # per-frame 0..1 mouth openness
    line_no: int = 0


@dataclass
class Timeline:
    ep: dict
    folder: Path
    beats: list[Beat] = field(default_factory=list)
    duration: float = 0.0
    missing_audio: list[str] = field(default_factory=list)


def load(ep_id: str) -> tuple[dict, Path]:
    folder = EPISODES / ep_id
    path = folder / "episode.json"
    if not path.exists():
        raise FileNotFoundError(f"No episode file at {path}")
    return json.loads(path.read_text(encoding="utf-8")), folder


def take_path(ep: dict, line_no: int, who: str, take: int | None = None) -> Path:
    suffix = f"_t{take}" if take else ""
    return ROOT / "voice" / "takes" / ep["id"] / f"{line_no:02d}_{who}{suffix}.mp3"


def expressiveness(x: np.ndarray, text: str) -> float:
    """Score a take: how much its loudness moves (flat reading scores low), with takes that
    are clearly too short (clipped) or too long (rambling) pushed to the bottom."""
    hop = SR // 50
    n = len(x) // hop
    if n < 5:
        return -1e9
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-6
    db = 20 * np.log10(rms)
    voiced = db[db > db.max() - 30]
    if len(voiced) < 5:
        return -1e9
    score = float(np.std(voiced)) + 0.5 * float(np.percentile(voiced, 95) - np.percentile(voiced, 50))
    ratio = (len(x) / SR) / max(0.3, estimate_seconds(text))
    if ratio < 0.55 or ratio > 1.9:
        score -= 100
    return score


def pick_take(ep: dict, line_no: int, who: str, text: str, fx: str | None) -> tuple[Path | None, np.ndarray | None]:
    """Most expressive _tN take. A plain NN_who.mp3 is only used when no _tN takes exist
    (older episodes); to force your own recording over new takes, set "audio" on the beat."""
    own = take_path(ep, line_no, who)
    best = (None, None, -1e18)
    for k in range(1, 10):
        p = take_path(ep, line_no, who, k)
        if not p.exists():
            continue
        x = trim_silence(decode(p, fx))
        sc = expressiveness(x, text)
        if sc > best[2]:
            best = (p, x, sc)
    if best[0] is None and own.exists():
        return own, trim_silence(decode(own, fx))
    return best[0], best[1]


def estimate_seconds(text: str) -> float:
    """Rough speech length for animatics before the voice exists (calibrated on Short 002 takes)."""
    pauses = text.count("।") + text.count("?") + text.count("!") + 2 * text.count("...")
    return round(0.35 + 0.105 * len(text) + 0.12 * pauses, 2)


def decode(path: Path, fx: str | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if fx:
        cmd += ["-af", fx]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim_silence(x: np.ndarray, thresh: float = 0.02, keep: float = 0.04) -> np.ndarray:
    """Cut dead air at the start/end of a take so the mouth and caption match the real speech."""
    if len(x) == 0:
        return x
    hop = SR // 100
    n = len(x) // hop
    if n == 0:
        return x
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    loud = np.nonzero(rms > thresh * max(1e-9, rms.max()) / 0.25)[0]
    if len(loud) == 0:
        return x
    a = max(0, loud[0] * hop - int(keep * SR))
    z = min(len(x), (loud[-1] + 1) * hop + int(keep * SR))
    return x[a:z]


def mouth_envelope(samples: np.ndarray, fps: int) -> np.ndarray:
    """Per-frame mouth openness 0..1 from loudness, with a short hold so it doesn't flicker."""
    hop = SR // fps
    n = max(1, len(samples) // hop)
    frames = samples[: n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1))
    ref = np.percentile(rms, 92) if np.any(rms > 0) else 1.0
    level = np.clip(rms / (ref + 1e-9), 0, 1.2)
    out = np.zeros(n)
    for i, v in enumerate(level):
        if v < 0.16:
            out[i] = 0.0
        elif v < 0.55:
            out[i] = 0.5
        else:
            out[i] = 1.0
    # hold each mouth shape for at least 3 frames (100 ms) so it reads as speech, not flicker
    held = out.copy()
    hold = 0
    for i in range(1, n):
        if held[i] != held[i - 1] and hold < 3:
            held[i] = held[i - 1]
            hold += 1
        else:
            hold = 1 if held[i] != held[i - 1] else hold + 1
    held[-1] = 0.0
    return held


def build_timeline(ep_id: str, fps: int = 30, need_audio: bool = False) -> Timeline:
    ep, folder = load(ep_id)
    tl = Timeline(ep=ep, folder=folder)
    t = float(ep.get("lead_in", 0.0))
    line_no = 0
    idx = 0
    for s_i, scene in enumerate(ep["scenes"]):
        for b in scene["beats"]:
            who = b.get("who")
            text = b.get("say")
            beat = Beat(index=idx, scene=s_i, data=b, start=t, end=t, slot_end=t)
            if who and text:
                line_no += 1
                beat.who, beat.text, beat.line_no = who, text, line_no
                fx = VOICE_FX.get(who)
                # optional pace-up without pitch change: per-beat "tempo" or episode "voice_tempo"
                tempo = float(b.get("tempo", ep.get("voice_tempo", 1.0)))
                if abs(tempo - 1.0) > 1e-3:
                    fx = f"{fx},atempo={tempo}" if fx else f"atempo={tempo}"
                if ep.get("voice_soft"):
                    fx = f"{fx},{SOFT_VOICE_FX}" if fx else SOFT_VOICE_FX
                if b.get("audio"):
                    audio = Path(b["audio"])
                    if not audio.is_absolute():
                        audio = ROOT / audio
                    samples = trim_silence(decode(audio, fx)) if audio.exists() else None
                else:
                    audio, samples = pick_take(ep, line_no, who, text, fx)
                    audio = audio or take_path(ep, line_no, who)
                if samples is not None:
                    beat.audio = audio
                    beat.samples = samples
                    if "gain" not in b and "gain" in TONES[tone_of(b)]:
                        b["gain"] = TONES[tone_of(b)]["gain"]
                    trim = b.get("trim")  # optional [start, end] seconds to cut silence
                    if trim:
                        beat.samples = beat.samples[int(trim[0] * SR): int(trim[1] * SR) if trim[1] else None]
                    dur = len(beat.samples) / SR
                    beat.envelope = mouth_envelope(beat.samples, fps)
                else:
                    if need_audio:
                        raise FileNotFoundError(f"Missing voice take {audio}")
                    tl.missing_audio.append(str(audio.relative_to(ROOT)))
                    dur = estimate_seconds(text)
                beat.end = t + dur
                # negative pause = the next line cuts in before this one ends (interruptions)
                pause = max(-dur + 0.15, float(b.get("pause", 0.18)))
            elif "card" in b:
                beat.end = t + float(b.get("act", 1.1))
                pause = float(b.get("pause", 0.0))
            else:
                beat.end = t + float(b.get("act", 0.8))
                pause = float(b.get("pause", 0.0))
            beat.slot_end = beat.end + pause
            t = beat.slot_end
            tl.beats.append(beat)
            idx += 1
    tl.duration = round(t + float(ep.get("tail", 0.5)), 3)
    return tl


# ---------------------------------------------------------------- outputs
def voice_batch(ep_id: str) -> Path:
    """Write voice/batches/<id>.json for the Chatterbox generator on the creator's laptop."""
    ep, _ = load(ep_id)
    items = []
    line_no = 0
    for scene in ep["scenes"]:
        for b in scene["beats"]:
            if b.get("who") and b.get("say"):
                line_no += 1
                who = b["who"]
                v = voice_settings(who, b)
                n_takes = int(b.get("takes", ep.get("takes", TAKES_PER_LINE)))
                for k in range(1, n_takes + 1):
                    rel = take_path(ep, line_no, who, k).relative_to(ROOT).as_posix()
                    items.append({"lang": "hi", "text": b["say"], "out": f"{WIN_ROOT}/{rel}", "tone": tone_of(b), **v})
    out = ROOT / "voice" / "batches" / f"{ep_id}.json"
    out.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def _srt_time(s: float) -> str:
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def write_srt(tl: Timeline, path: Path):
    rows = []
    n = 0
    for b in tl.beats:
        if b.text:
            n += 1
            rows.append(f"{n}\n{_srt_time(b.start)} --> {_srt_time(b.end)}\n{b.text}\n")
    path.write_text("\n".join(rows), encoding="utf-8")


def write_publishing(tl: Timeline, path: Path):
    ep = tl.ep
    tags = ep.get("hashtags", ["#modemittar", "#hindicomedy", "#shorts"])
    lines = [
        f"# {ep['id']} — upload pack",
        "",
        f"**Day / slot:** {ep.get('day', '?')} · {ep.get('slot', 'see strategy/30_DAY_PLAN.md')}",
        f"**Series:** {ep.get('series', '')}",
        f"**Length:** {tl.duration:.1f}s",
        "",
        "## YouTube Short",
        "",
        f"**Title:** {ep.get('title', '')}",
        "",
        "**Description:**",
        "",
        "```",
        ep.get("description", ""),
        "",
        "रोज़ नया सीन — subscribe करो 🔔",
        " ".join(tags),
        "```",
        "",
        f"**Tags (comma-separated, paste into the Tags box):** {', '.join(ep.get('tags', []))}",
        "",
        f"**Pinned comment:** {ep.get('pinned_comment', '')}",
        "",
        f"**Related video:** {ep.get('related', 'previous episode of the same series')}",
        "",
        "**Settings:** Not made for kids · Comedy · Language Hindi · Captions: upload `subtitles.srt` · "
        "Altered/synthetic content: not required for clearly animated, non-realistic content (re-check at upload).",
        "",
        "## Instagram Reel",
        "",
        "```",
        f"{ep.get('title', '')}",
        "",
        ep.get("description", ""),
        "",
        "#modemittar #hindicomedy #desicomedy #animation #reels",
        "```",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def script_markdown(ep_id: str) -> Path:
    """Human-readable script (scripts/<id>.md) generated from the episode file."""
    ep, _ = load(ep_id)
    tl = build_timeline(ep_id)
    out = [f"# {ep.get('title', ep_id)}", "",
           f"**Series:** {ep.get('series', '')}  ", f"**Day:** {ep.get('day', '')}  ",
           f"**Estimated length:** {tl.duration:.0f}s (from {'voice takes' if not tl.missing_audio else 'text estimate'})  ",
           f"**Premise:** {ep.get('premise', '')}  ", f"**Payoff:** {ep.get('payoff', '')}  ",
           f"**Hook text:** {ep.get('hook_text', '')}  ", f"**Learning hypothesis:** {ep.get('hypothesis', '')}", "",
           "| Time | Scene / visual | Dialogue / SFX | Edit note |", "|---|---|---|---|"]
    for b in tl.beats:
        d = b.data
        scene = ep["scenes"][b.scene]
        visual = [scene.get("set", "")] if b.index == 0 or tl.beats[b.index - 1].scene != b.scene else []
        if d.get("shot"):
            visual.append(d["shot"])
        if d.get("emo"):
            visual.append(f"{b.who or ''} {d['emo']}".strip())
        if d.get("react"):
            visual.append("react " + ", ".join(f"{k}:{v}" for k, v in d["react"].items()))
        if d.get("prop") or d.get("props"):
            pr = d.get("props") or [d.get("prop")]
            visual.append("prop " + ", ".join(p.get("name", "") + (f" ₹{p['amount']}" if p.get("amount") else "") for p in pr if p))
        if d.get("text"):
            visual.append(f"TEXT «{d['text']}»")
        if d.get("card"):
            visual.append(f"CARD «{d['card']}»")
        talk = f"**{LABELS.get(b.who, b.who)}:** {b.text}" if b.text else ""
        sfx = d.get("sfx", [])
        sfx_s = ", ".join(s if isinstance(s, str) else s[0] for s in sfx)
        if sfx_s:
            talk += f" *SFX: {sfx_s}*"
        note = ", ".join(d.get("fx", [])) + (" · music cut" if d.get("music_cut") else "")
        out.append(f"| {b.start:5.1f} | {' · '.join(visual)} | {talk} | {note} |")
    out += ["", f"**Pinned comment:** {ep.get('pinned_comment', '')}", "",
            "Source of truth: `content/episodes/%s/episode.json`. Regenerate this file with `python tools/mm.py script %s`." % (ep_id, ep_id)]
    path = ROOT / "scripts" / f"{ep_id}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return path
