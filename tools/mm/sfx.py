"""Mode Mittar original sound kit: synthesized SFX and music beds.

Every sound here is generated from oscillators and noise by this file.
No samples, no third-party recordings, so there is no licence to track.

    python tools/mm.py sfx            # (re)build audio/sfx_kit and audio/music_kit
    python tools/mm.py sfx --list     # list the cue names usable in episode.json
"""

from __future__ import annotations

import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parents[2]
SFX_DIR = ROOT / "audio" / "sfx_kit"
MUSIC_DIR = ROOT / "audio" / "music_kit"
RNG = np.random.default_rng(7)


# ---------------------------------------------------------------- primitives
def t_axis(dur: float) -> np.ndarray:
    return np.arange(int(SR * dur)) / SR


def env_adsr(n: int, a=0.005, d=0.05, s=0.6, r=0.1) -> np.ndarray:
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([
        np.linspace(0, 1, max(a_n, 1)),
        np.linspace(1, s, max(d_n, 1)),
        np.full(s_n, s),
        np.linspace(s, 0, max(r_n, 1)),
    ])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def env_exp(n: int, decay: float) -> np.ndarray:
    return np.exp(-np.arange(n) / (decay * SR))


def sweep(f0: float, f1: float, dur: float, kind="sine", curve="exp") -> np.ndarray:
    n = int(SR * dur)
    if curve == "exp":
        f = f0 * (f1 / f0) ** np.linspace(0, 1, n)
    else:
        f = np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == "square":
        return np.sign(np.sin(ph)) * 0.6
    if kind == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    if kind == "tri":
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1.0) - 1) - 1
    return np.sin(ph)


def tone(freq: float, dur: float, kind="sine", harmonics=(1.0,)) -> np.ndarray:
    t = t_axis(dur)
    out = np.zeros_like(t)
    for i, amp in enumerate(harmonics, start=1):
        out += amp * np.sin(2 * np.pi * freq * i * t)
    if kind == "square":
        out = np.sign(np.sin(2 * np.pi * freq * t)) * 0.5
    return out


def noise(dur: float) -> np.ndarray:
    return RNG.standard_normal(int(SR * dur))


def lowpass_fast(x: np.ndarray, cutoff: float) -> np.ndarray:
    """FFT brick-ish low-pass for longer buffers."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def bandpass_fast(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X, len(x))


def mix(*parts, offsets=None) -> np.ndarray:
    offsets = offsets or [0.0] * len(parts)
    n = max(int(o * SR) + len(p) for p, o in zip(parts, offsets))
    out = np.zeros(n)
    for p, o in zip(parts, offsets):
        s = int(o * SR)
        out[s:s + len(p)] += p
    return out


def norm(x: np.ndarray, peak=0.89) -> np.ndarray:
    m = np.max(np.abs(x)) or 1.0
    x = x / m * peak
    fade = min(len(x), int(0.004 * SR))
    x[-fade:] *= np.linspace(1, 0, fade)
    return x


def reverb(x: np.ndarray, room=0.25, tail=0.6) -> np.ndarray:
    ir_n = int(tail * SR)
    ir = RNG.standard_normal(ir_n) * env_exp(ir_n, tail / 5)
    ir[0] = 1.0 / room
    y = np.convolve(x, ir * room)[: len(x) + ir_n]
    return y


# ---------------------------------------------------------------- SFX recipes
def whoosh(dur=0.45, lo=300, hi=3000):
    n = noise(dur)
    e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
    return bandpass_fast(n * e, lo, hi)


def whoosh_fast():
    return whoosh(0.22, 600, 5000)


def pop():
    return sweep(900, 220, 0.08) * env_exp(int(0.08 * SR), 0.02)


def boing(f0=180, dur=0.55):
    t = t_axis(dur)
    f = f0 * (1 + 0.6 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5)) * (1 + t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_exp(len(t), 0.18) + 0.3 * np.sin(2 * ph) * env_exp(len(t), 0.1)


def ding(freq=1568, dur=0.9):
    t = t_axis(dur)
    x = sum(a * np.sin(2 * np.pi * freq * m * t) for m, a in [(1, 1), (2.76, 0.4), (5.4, 0.2)])
    return x * env_exp(len(t), 0.22)


def ding_up():
    return mix(ding(1318, 0.5), ding(1760, 0.7), offsets=[0, 0.09])


def dramatic_hit():
    t = t_axis(1.6)
    boom = sweep(90, 38, 1.6) * env_exp(len(t), 0.45)
    brass = sum(sweep(f, f * 0.97, 1.6, "saw") for f in (146.8, 174.6, 220.0)) / 3
    brass = lowpass_fast(brass, 1400) * env_adsr(len(t), 0.01, 0.2, 0.4, 0.9)
    crash = bandpass_fast(noise(1.6), 3000, 12000) * env_exp(len(t), 0.35)
    return 1.0 * boom + 0.5 * brass + 0.25 * crash


def record_scratch():
    parts = []
    for f0, f1, d in [(400, 1800, 0.09), (1800, 300, 0.12), (500, 2200, 0.08)]:
        n = noise(d) * 0.6 + sweep(f0, f1, d, "saw") * 0.6
        parts.append(bandpass_fast(n, 300, 4000) * np.hanning(int(d * SR)))
    return np.concatenate(parts)


def slide_whistle(up=True):
    f0, f1 = (500, 1600) if up else (1600, 400)
    t = t_axis(0.7)
    vib = 1 + 0.01 * np.sin(2 * np.pi * 6 * t)
    f = (f0 * (f1 / f0) ** np.linspace(0, 1, len(t))) * vib
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.05 * noise(0.7)[: len(t)]
    return x * env_adsr(len(t), 0.03, 0.05, 0.8, 0.12)


def bonk():
    return mix(sweep(520, 160, 0.18, "tri") * env_exp(int(0.18 * SR), 0.05),
               bandpass_fast(noise(0.05), 800, 3000) * 0.5)


def slap():
    n = bandpass_fast(noise(0.12), 900, 6000) * env_exp(int(0.12 * SR), 0.02)
    return n + 0.3 * sweep(300, 120, 0.12) * env_exp(int(0.12 * SR), 0.03)


def punch():
    return mix(sweep(140, 45, 0.35) * env_exp(int(0.35 * SR), 0.09),
               bandpass_fast(noise(0.06), 500, 4000) * 0.6)


def footsteps(steps=4, gap=0.32):
    step = bandpass_fast(noise(0.07), 150, 1500) * env_exp(int(0.07 * SR), 0.015)
    return mix(*[step * (0.7 + 0.3 * (i % 2)) for i in range(steps)], offsets=[i * gap for i in range(steps)])


def door_creak(dur=1.1):
    """Stick-slip creak: an irregular pulse train exciting a wooden resonance."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rate = 35 + 70 * np.sin(np.pi * t / dur) ** 2 + 10 * np.sin(2 * np.pi * 3 * t)
    phase = np.cumsum(rate / SR)
    pulses = np.zeros(n)
    idx = np.nonzero(np.diff(np.floor(phase)) > 0)[0]
    pulses[idx] = RNG.uniform(0.6, 1.0, len(idx))
    k = int(0.012 * SR)
    kt = np.arange(k) / SR
    body = np.sin(2 * np.pi * 820 * kt) * np.exp(-kt / 0.004) + 0.5 * np.sin(2 * np.pi * 1630 * kt) * np.exp(-kt / 0.002)
    x = np.convolve(pulses, body)[:n]
    return bandpass_fast(x, 350, 3000) * env_adsr(n, 0.05, 0.1, 0.9, 0.25)


def door_open():
    return mix(door_creak(), bandpass_fast(noise(0.08), 200, 2000) * env_exp(int(0.08 * SR), 0.02) * 0.7, offsets=[0, 0.0])


def door_slam():
    return mix(sweep(110, 50, 0.5) * env_exp(int(0.5 * SR), 0.12),
               bandpass_fast(noise(0.25), 200, 3000) * env_exp(int(0.25 * SR), 0.05) * 0.8)


def door_knock():
    knock = sweep(260, 180, 0.09, "tri") * env_exp(int(0.09 * SR), 0.02) + bandpass_fast(noise(0.09), 400, 2500) * 0.25 * env_exp(int(0.09 * SR), 0.01)
    return mix(knock, knock, knock * 1.2, offsets=[0, 0.18, 0.36])


def door_bell():
    return mix(ding(1318, 0.9), ding(1046, 1.2), offsets=[0, 0.35])


def phone_vibrate():
    t = t_axis(0.9)
    buzz = sweep(150, 150, 0.9, "square") * (np.sin(2 * np.pi * 2.2 * t) > 0)
    return lowpass_fast(buzz, 900)


def notification():
    return mix(tone(1319, 0.12, harmonics=(1, 0.3)) * env_exp(int(0.12 * SR), 0.05),
               tone(1976, 0.25, harmonics=(1, 0.3)) * env_exp(int(0.25 * SR), 0.08), offsets=[0, 0.09])


def typing(keys=9):
    key = bandpass_fast(noise(0.03), 1500, 7000) * env_exp(int(0.03 * SR), 0.006)
    offs = np.cumsum(RNG.uniform(0.07, 0.15, keys)) - 0.07
    return mix(*[key * RNG.uniform(0.6, 1.0) for _ in range(keys)], offsets=list(offs))


def kaching():
    bell = mix(ding(2093, 0.8), ding(2637, 0.9), offsets=[0, 0.06])
    drawer = bandpass_fast(noise(0.2), 300, 2500) * env_exp(int(0.2 * SR), 0.05)
    return mix(drawer * 0.6, bell, offsets=[0, 0.08])


def calc_beeps(n=4):
    beep = tone(2600, 0.06, kind="square") * env_adsr(int(0.06 * SR), 0.002, 0.01, 0.9, 0.01)
    return mix(*[beep] * n, offsets=[i * 0.11 for i in range(n)])


def sparkle():
    notes = [2093, 2637, 3136, 4186, 3520]
    return mix(*[ding(f, 0.5) * 0.6 for f in notes], offsets=[i * 0.05 for i in range(len(notes))])


def sweat_drop():
    return sweep(1400, 500, 0.18) * env_exp(int(0.18 * SR), 0.06)


def anger_pulse():
    hit = sweep(160, 90, 0.12, "square") * env_exp(int(0.12 * SR), 0.04)
    return lowpass_fast(mix(hit, hit, hit, offsets=[0, 0.15, 0.3]), 1200)


def shock_sting():
    t = t_axis(0.9)
    chord = sum(sweep(f, f, 0.9, "saw") for f in (392, 466.2, 554.4, 784)) / 4
    stab = lowpass_fast(chord, 3000) * env_adsr(len(t), 0.005, 0.08, 0.35, 0.5)
    return stab + 0.3 * bandpass_fast(noise(0.9), 4000, 12000) * env_exp(len(t), 0.1)


def sad_trombone():
    notes = [(392, 0.38), (370, 0.38), (349, 0.38), (330, 1.1)]
    parts = []
    for f, d in notes:
        t = t_axis(d)
        vib = 1 + (0.03 * np.sin(2 * np.pi * 5.5 * t) if d > 1 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
        parts.append(lowpass_fast(np.tanh(2.2 * x), 1800) * env_adsr(len(t), 0.03, 0.05, 0.85, 0.08))
    return np.concatenate(parts)


def crickets(dur=2.2):
    t = t_axis(dur)
    chirp = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.2) * (np.sin(2 * np.pi * 1.6 * t) > 0.1)
    return chirp * 0.6 + 0.03 * noise(dur)[: len(t)]


def thunder():
    n = lowpass_fast(noise(2.5), 500)
    e = env_exp(len(n), 0.7) * (1 + 0.6 * np.sin(np.linspace(0, 9, len(n))) ** 2)
    return n * e


def ghost_wooo():
    t = t_axis(1.8)
    f = 330 + 120 * np.sin(2 * np.pi * 0.6 * t) + 8 * np.sin(2 * np.pi * 6 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * bandpass_fast(noise(1.8), 600, 2500)[: len(t)]
    return reverb(x * env_adsr(len(t), 0.3, 0.2, 0.8, 0.6), 0.35, 0.9)


def heartbeat(beats=3):
    thump = sweep(70, 40, 0.15) * env_exp(int(0.15 * SR), 0.05)
    one = mix(thump, thump * 0.7, offsets=[0, 0.2])
    return mix(*[one] * beats, offsets=[i * 0.85 for i in range(beats)])


def camera_shutter():
    click = bandpass_fast(noise(0.03), 2000, 9000) * env_exp(int(0.03 * SR), 0.005)
    return mix(click, click * 0.8, offsets=[0, 0.07])


def splash():
    n = bandpass_fast(noise(0.9), 400, 7000)
    return n * env_exp(len(n), 0.22) * (1 + np.sin(np.linspace(0, 40, len(n))) * 0.3)


def shiver():
    t = t_axis(0.8)
    teeth = (np.sin(2 * np.pi * 18 * t) > 0.6) * bandpass_fast(noise(0.8), 2500, 7000)[: len(t)]
    hum = sweep(180, 160, 0.8) * 0.4 * (1 + 0.5 * np.sin(2 * np.pi * 18 * t))
    return (teeth + hum) * env_adsr(len(t), 0.02, 0.1, 0.8, 0.2)


def tick_tock(ticks=4):
    tick = bandpass_fast(noise(0.02), 2000, 6000) * env_exp(int(0.02 * SR), 0.004)
    tock = bandpass_fast(noise(0.02), 800, 2500) * env_exp(int(0.02 * SR), 0.004)
    return mix(*[tick if i % 2 == 0 else tock for i in range(ticks)], offsets=[i * 0.5 for i in range(ticks)])


def printer():
    t = t_axis(1.0)
    motor = bandpass_fast(noise(1.0), 600, 3000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 24 * t) > 0))
    return motor * env_adsr(len(t), 0.02, 0.05, 0.9, 0.1) * 0.7


def coin_drop():
    hits = [ding(f, 0.25) * a for f, a in [(3200, 1), (3400, 0.7), (3100, 0.5), (3300, 0.3)]]
    return mix(*hits, offsets=[0, 0.12, 0.2, 0.25])


def glass_clink():
    return mix(ding(2800, 0.6), ding(3700, 0.5) * 0.5)


def bite():
    crunch = bandpass_fast(noise(0.22), 900, 7000) * env_exp(int(0.22 * SR), 0.05)
    return crunch * (1 + (RNG.random(len(crunch)) > 0.92) * 1.5)


def chappal_throw():
    return mix(whoosh(0.35, 500, 4000), slap() * 1.2, offsets=[0, 0.3])


def drumroll(dur=1.6):
    hit = bandpass_fast(noise(0.04), 300, 5000) * env_exp(int(0.04 * SR), 0.01)
    k = int(dur / 0.045)
    roll = mix(*[hit * (0.4 + 0.6 * i / k) for i in range(k)], offsets=[i * 0.045 for i in range(k)])
    return mix(roll, dramatic_hit() * 0.6, offsets=[0, dur])


def bablu_kaching():
    return kaching()


def guddu_calc():
    return mix(calc_beeps(4), ding(2093, 0.5) * 0.6, offsets=[0, 0.48])


def bholu_boing():
    return boing(240, 0.5)


def bhoot_boo():
    return mix(ghost_wooo() * 0.8, boing(120, 0.6) * 0.6, offsets=[0, 1.1])


def bhootu_sting():
    """Bhootu's entrance: a dramatic minor 'haveli organ' stab that wobbles into a silly squeak."""
    stab = mix(*[tone(f, 1.1, "saw", (1.0, 0.5, 0.25)) * env_adsr(int(1.1 * SR), 0.01, 0.3, 0.5, 0.4) for f in (110, 130.8, 164.8, 220)])
    stab = reverb(lowpass_fast(stab, 2200), 0.4, 1.0)
    t = t_axis(0.9)
    f = 520 + 160 * np.sin(2 * np.pi * 7 * t)
    wob = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_adsr(len(t), 0.05, 0.2, 0.7, 0.3) * 0.5
    squeak = sweep(900, 2200, 0.18) * env_exp(int(0.18 * SR), 0.06) * 0.6
    return mix(stab * 0.8, wob, squeak, offsets=[0, 0.7, 1.55])


def bhootu_spicy():
    """Mirchi hits Bhootu: kettle whistle rising + steam hiss."""
    t = t_axis(1.4)
    f = np.linspace(1200, 2600, len(t)) + 40 * np.sin(2 * np.pi * 11 * t)
    whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_adsr(len(t), 0.2, 0.2, 0.8, 0.3) * 0.45
    hiss = bandpass_fast(noise(1.4), 3000, 9000)[: len(t)] * np.linspace(0.2, 0.7, len(t))
    return mix(whistle, hiss * 0.5)


def tension_riser(dur=2.0):
    t = t_axis(dur)
    r = sweep(120, 900, dur, "saw") * 0.3 + bandpass_fast(noise(dur), 1000, 8000)[: len(t)] * np.linspace(0, 0.6, len(t))
    return lowpass_fast(r, 5000) * np.linspace(0.1, 1, len(t))


SFX = {
    "whoosh": whoosh, "whoosh_fast": whoosh_fast, "pop": pop, "boing": boing, "ding": ding, "ding_up": ding_up,
    "dramatic_hit": dramatic_hit, "record_scratch": record_scratch,
    "slide_up": lambda: slide_whistle(True), "slide_down": lambda: slide_whistle(False),
    "bonk": bonk, "slap": slap, "punch": punch, "footsteps": footsteps,
    "door_open": door_open, "door_slam": door_slam, "door_knock": door_knock, "door_bell": door_bell,
    "phone_vibrate": phone_vibrate, "notification": notification, "typing": typing, "kaching": kaching,
    "calc_beeps": calc_beeps, "sparkle": sparkle, "sweat_drop": sweat_drop, "anger_pulse": anger_pulse,
    "shock_sting": shock_sting, "sad_trombone": sad_trombone, "crickets": crickets, "thunder": thunder,
    "ghost_wooo": ghost_wooo, "heartbeat": heartbeat, "camera_shutter": camera_shutter, "splash": splash,
    "shiver": shiver, "tick_tock": tick_tock, "printer": printer, "coin_drop": coin_drop,
    "glass_clink": glass_clink, "bite": bite, "chappal_throw": chappal_throw, "drumroll": drumroll,
    "tension_riser": tension_riser,
    # character kits
    "bablu_kaching": bablu_kaching, "guddu_calc": guddu_calc, "bholu_boing": bholu_boing, "bhoot_boo": bhoot_boo,
    "bhootu_sting": bhootu_sting, "bhootu_spicy": bhootu_spicy,
}

# Existing original sound IDs (audio/sound_ids/v1) are exposed under these cue names.
SOUND_ID_ALIASES = {
    "bablu_sting": "audio/sound_ids/v1/bablu_intro_v1.wav",
    "guddu_sting": "audio/sound_ids/v1/guddu_intro_v1.wav",
    "bholu_sting": "audio/sound_ids/v1/bholu_intro_v1.wav",
    "samosa_bite": "audio/sound_ids/v1/samosa_bite_v1.wav",
    "punchline_pop": "audio/sound_ids/v1/punchline_pop_v1.wav",
}


# ---------------------------------------------------------------- music beds
def _note(m: int) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def _pluck(freq, dur, bright=4000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(4 * np.pi * freq * t) + 0.2 * np.sin(6 * np.pi * freq * t)
    return lowpass_fast(x * env_exp(n, 0.18), bright)


def _bass(freq, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)) * env_adsr(n, 0.01, 0.1, 0.7, 0.05)


def _kick():
    return sweep(120, 45, 0.25) * env_exp(int(0.25 * SR), 0.07)


def _hat():
    return bandpass_fast(noise(0.05), 6000, 14000) * env_exp(int(0.05 * SR), 0.01) * 0.35


def _dhol_low():
    return mix(sweep(95, 60, 0.3) * env_exp(int(0.3 * SR), 0.08), bandpass_fast(noise(0.05), 100, 800) * 0.3)


def _dhol_high():
    return mix(sweep(420, 300, 0.12, "tri") * env_exp(int(0.12 * SR), 0.03), bandpass_fast(noise(0.04), 1500, 5000) * 0.25)


def _place(buf, part, at):
    s = int(at * SR)
    e = min(len(buf), s + len(part))
    if s < len(buf):
        buf[s:e] += part[: e - s]


def bed(name: str) -> np.ndarray:
    bpm = {"chill_bounce": 100, "sneaky": 92, "spooky": 70, "party_dhol": 112, "dramatic": 80, "sad": 66}[name]
    beat = 60 / bpm
    bars = 8
    buf = np.zeros(int(bars * 4 * beat * SR) + SR)
    if name == "chill_bounce":
        prog = [(60, [64, 67, 72]), (57, [64, 69, 72]), (53, [65, 69, 72]), (55, [62, 67, 71])]
        mel = [72, 74, 76, 79, 76, 74, 72, 69]
        for b in range(bars):
            root, ch = prog[b % 4]
            _place(buf, _bass(_note(root - 24), beat * 1.8) * 0.5, b * 4 * beat)
            _place(buf, _bass(_note(root - 24), beat * 1.8) * 0.4, (b * 4 + 2) * beat)
            for k in range(4):
                _place(buf, _kick() * (0.6 if k % 2 == 0 else 0.0), (b * 4 + k) * beat)
                _place(buf, _hat(), (b * 4 + k + 0.5) * beat)
            for i, m in enumerate(ch):
                _place(buf, _pluck(_note(m), beat * 0.9) * 0.18, (b * 4 + 1 + i * 0.5) * beat)
            _place(buf, _pluck(_note(mel[b]), beat * 1.5, 6000) * 0.22, (b * 4 + 3) * beat)
    elif name == "sneaky":
        line = [45, 48, 50, 51, 52, 51, 50, 48]
        for b in range(bars):
            for k in range(4):
                m = line[(b * 4 + k) % len(line)]
                _place(buf, _pluck(_note(m + 12), beat * 0.4, 2500) * 0.4, (b * 4 + k) * beat)
                _place(buf, _hat() * 0.6, (b * 4 + k + 0.5) * beat)
            if b % 2 == 1:
                _place(buf, _pluck(_note(75), beat * 0.3, 7000) * 0.15, (b * 4 + 3.5) * beat)
    elif name == "spooky":
        dur = len(buf) / SR
        t = t_axis(dur)
        drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 58.3 * t)) * 0.25
        buf[: len(t)] += lowpass_fast(drone + 0.05 * noise(dur)[: len(t)], 400)
        for b in range(bars):
            _place(buf, ding(_note(84 + (b % 3)), 1.6) * 0.12, (b * 4 + 2) * beat)
            if b % 2 == 0:
                _place(buf, _kick() * 0.3, b * 4 * beat)
    elif name == "party_dhol":
        pattern = ["L", "H", "H", "L", "H", "L", "H", "H"]
        for b in range(bars):
            for k, p in enumerate(pattern):
                _place(buf, (_dhol_low() if p == "L" else _dhol_high()) * 0.7, (b * 4 + k * 0.5) * beat)
            _place(buf, _pluck(_note([69, 72, 74, 72][b % 4]), beat * 1.5, 5000) * 0.2, (b * 4) * beat)
            _place(buf, _pluck(_note([76, 74, 72, 74][b % 4]), beat * 1.5, 5000) * 0.18, (b * 4 + 2) * beat)
    elif name == "dramatic":
        for b in range(bars):
            root = [38, 38, 41, 36][b % 4]
            n = int(beat * 4 * SR)
            pad = sum(sweep(_note(m), _note(m), beat * 4, "saw") for m in (root, root + 7, root + 12)) / 3
            _place(buf, lowpass_fast(pad, 900) * env_adsr(n, 0.3, 0.2, 0.8, 0.4) * 0.3, b * 4 * beat)
            for k in range(4):
                _place(buf, _kick() * 0.5, (b * 4 + k) * beat)
    elif name == "sad":
        for b in range(bars):
            root = [57, 53, 60, 55][b % 4]
            n = int(beat * 4 * SR)
            pad = sum(np.sin(2 * np.pi * _note(m) * t_axis(beat * 4)) for m in (root, root + 3, root + 7)) / 3
            _place(buf, pad * env_adsr(n, 0.6, 0.3, 0.8, 0.8) * 0.25, b * 4 * beat)
            _place(buf, _pluck(_note(root + 12), beat * 2, 3000) * 0.2, (b * 4 + 1) * beat)
    loop_len = int(bars * 4 * beat * SR)
    out = buf[:loop_len]
    tail = buf[loop_len: loop_len + SR]
    out[: len(tail)] += tail  # wrap the tail so the loop is seamless
    return out


MUSIC = ["chill_bounce", "sneaky", "spooky", "party_dhol", "dramatic", "sad"]


# ---------------------------------------------------------------- IO
def write_wav(path: Path, x: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def build(only: list[str] | None = None):
    for name, fn in SFX.items():
        if only and name not in only:
            continue
        write_wav(SFX_DIR / f"{name}.wav", norm(np.asarray(fn(), dtype=float)))
    for name in MUSIC:
        if only and name not in only:
            continue
        wav = MUSIC_DIR / f"{name}.wav"
        write_wav(wav, norm(bed(name), 0.7))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "160k", str(wav.with_suffix(".mp3"))], check=True)
        wav.unlink()
    if not only:
        build_preview()
    print(f"SFX kit -> {SFX_DIR}  ({len(SFX)} cues)")
    print(f"Music kit -> {MUSIC_DIR}  ({len(MUSIC)} beds)")


def build_preview():
    """One MP3 with every cue in a row + a text index, so a human can audition the kit."""
    parts, lines, at = [], [], 0.0
    gap = np.zeros(int(0.6 * SR))
    for name in SFX:
        x = read_wav(SFX_DIR / f"{name}.wav")
        lines.append(f"{at:6.2f}s  {name}")
        parts += [x, gap]
        at += (len(x) + len(gap)) / SR
    wav = SFX_DIR / "_preview_all.wav"
    write_wav(wav, np.concatenate(parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "128k", str(SFX_DIR / "_preview_all.mp3")], check=True)
    wav.unlink()
    (SFX_DIR / "_preview_index.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32767
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
    return data


def cue_path(name: str) -> Path:
    """Resolve a cue name to a file: library > sound IDs > synthesized kit."""
    for folder in (ROOT / "audio" / "library", SFX_DIR):
        for ext in (".wav", ".mp3", ".ogg"):
            p = folder / f"{name}{ext}"
            if p.exists():
                return p
    if name in SOUND_ID_ALIASES:
        return ROOT / SOUND_ID_ALIASES[name]
    raise FileNotFoundError(f"Unknown SFX cue '{name}'. Run `python tools/mm.py sfx --list`.")


def music_path(name: str) -> Path:
    for folder in (ROOT / "audio" / "library" / "music", MUSIC_DIR):
        for ext in (".wav", ".mp3", ".ogg"):
            p = folder / f"{name}{ext}"
            if p.exists():
                return p
    raise FileNotFoundError(f"Unknown music bed '{name}'.")
