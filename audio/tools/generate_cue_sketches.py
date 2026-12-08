"""Generate original, provisional Mode Mittar cue sketches with simple synthesis."""

from pathlib import Path

import numpy as np
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
SR = 48_000
BPM = 112
BEAT = 60 / BPM


def midi_to_hz(note: int) -> float:
    return 440.0 * (2 ** ((note - 69) / 12))


def soft_clip(signal: np.ndarray) -> np.ndarray:
    return np.tanh(signal * 1.3) / np.tanh(1.3)


def envelope(length: int, attack: float, decay: float, sustain: float, release: float) -> np.ndarray:
    t = np.arange(length) / SR
    total = length / SR
    env = np.ones(length) * sustain
    a = max(1, int(attack * SR))
    d = max(1, int(decay * SR))
    r = max(1, int(release * SR))
    env[:a] = np.linspace(0.0, 1.0, a, endpoint=False)
    end_decay = min(length, a + d)
    env[a:end_decay] = np.linspace(1.0, sustain, end_decay - a, endpoint=False)
    if r < length:
        env[-r:] *= np.linspace(1.0, 0.0, r)
    return env * np.minimum(1.0, total / max(0.01, attack + decay + release))


def synth_note(note: int, duration: float, voice: str, velocity: float = 0.7) -> np.ndarray:
    length = max(1, int(duration * SR))
    t = np.arange(length) / SR
    f = midi_to_hz(note)
    if voice == "brass":
        phase = 2 * np.pi * f * t
        raw = 0.52 * np.sin(phase) + 0.25 * np.sin(2 * phase) + 0.12 * np.sin(3 * phase)
        raw += 0.06 * np.sin(4 * phase)
        env = envelope(length, 0.025, 0.08, 0.72, min(0.16, duration * 0.3))
    elif voice == "pluck":
        phase = 2 * np.pi * f * t
        raw = 0.68 * np.sin(phase) + 0.20 * np.sin(2.01 * phase) + 0.08 * np.sin(3.98 * phase)
        env = np.exp(-t * 5.2) * np.minimum(1.0, t / 0.006)
    elif voice == "mallet":
        bent = f * (1.0 + 0.012 * np.exp(-t * 15.0))
        phase = 2 * np.pi * np.cumsum(bent) / SR
        raw = 0.70 * np.sin(phase) + 0.20 * np.sin(2.0 * phase) + 0.08 * np.sin(3.0 * phase)
        env = np.exp(-t * 3.9) * np.minimum(1.0, t / 0.005)
    elif voice == "bass":
        phase = 2 * np.pi * f * t
        raw = 0.75 * np.sin(phase) + 0.16 * np.sin(2 * phase)
        env = np.exp(-t * 3.0) * np.minimum(1.0, t / 0.004)
    else:
        raise ValueError(voice)
    return soft_clip(raw * env * velocity)


def place(track: np.ndarray, sound: np.ndarray, start: float) -> None:
    offset = int(start * SR)
    end = min(len(track), offset + len(sound))
    if end > offset:
        track[offset:end] += sound[: end - offset]


def normalize(track: np.ndarray, peak: float = 0.82) -> np.ndarray:
    maximum = float(np.max(np.abs(track))) or 1.0
    return (track * (peak / maximum)).astype(np.float32)


def stereo(track: np.ndarray, pan: float = 0.0) -> np.ndarray:
    left = track * np.sqrt((1 - pan) / 2)
    right = track * np.sqrt((1 + pan) / 2)
    return np.column_stack([left, right])


def render_motif(name: str, voice: str, notes: list[tuple[float, int, float]], pan: float = 0.0) -> np.ndarray:
    length = int(4.5 * SR)
    track = np.zeros(length, dtype=np.float64)
    for beat, note, duration in notes:
        place(track, synth_note(note, duration, voice), beat * BEAT)
    # A low, soft root note gives each sketch a musical bed without masking dialogue.
    root = notes[0][1] - 12
    for beat in (0.0, 2.0):
        place(track, synth_note(root, 0.32, "bass", 0.23), beat * BEAT)
    mono = normalize(track)
    sf.write(ROOT / "motifs" / f"{name}_motif_sketch_v0.wav", stereo(mono, pan), SR, subtype="PCM_16")
    return mono


def main() -> None:
    (ROOT / "motifs").mkdir(parents=True, exist_ok=True)
    (ROOT / "sfx").mkdir(parents=True, exist_ok=True)
    (ROOT / "previews").mkdir(parents=True, exist_ok=True)

    bablu = render_motif(
        "bablu", "brass",
        [(0.0, 60, 0.22), (0.5, 64, 0.22), (1.0, 67, 0.30), (2.0, 72, 0.40), (3.0, 67, 0.30), (3.5, 72, 0.42)],
        pan=-0.12,
    )
    guddu = render_motif(
        "guddu", "pluck",
        [(0.0, 67, 0.42), (0.75, 64, 0.42), (1.75, 62, 0.48), (2.75, 64, 0.42), (3.5, 62, 0.50)],
        pan=0.0,
    )
    bholu = render_motif(
        "bholu", "mallet",
        [(0.0, 64, 0.34), (0.5, 67, 0.34), (1.0, 72, 0.40), (1.5, 67, 0.34), (2.25, 76, 0.42), (3.0, 72, 0.40), (3.5, 67, 0.35)],
        pan=0.12,
    )

    # Tiny character accents: optional signatures for entrances/reactions, not every action.
    bablu_sfx = np.zeros(int(0.62 * SR), dtype=np.float64)
    place(bablu_sfx, synth_note(48, 0.30, "bass", 0.56), 0.0)
    place(bablu_sfx, synth_note(72, 0.20, "brass", 0.50), 0.06)
    place(bablu_sfx, synth_note(76, 0.25, "brass", 0.45), 0.25)
    sf.write(ROOT / "sfx" / "bablu_signature_sketch_v0.wav", stereo(normalize(bablu_sfx), -0.12), SR, subtype="PCM_16")

    guddu_sfx = np.zeros(int(0.58 * SR), dtype=np.float64)
    place(guddu_sfx, synth_note(79, 0.22, "pluck", 0.46), 0.0)
    place(guddu_sfx, synth_note(74, 0.27, "pluck", 0.38), 0.18)
    sf.write(ROOT / "sfx" / "guddu_signature_sketch_v0.wav", stereo(normalize(guddu_sfx)), SR, subtype="PCM_16")

    bholu_sfx = np.zeros(int(0.72 * SR), dtype=np.float64)
    place(bholu_sfx, synth_note(79, 0.20, "mallet", 0.48), 0.0)
    place(bholu_sfx, synth_note(72, 0.24, "mallet", 0.48), 0.16)
    place(bholu_sfx, synth_note(76, 0.22, "mallet", 0.44), 0.38)
    sf.write(ROOT / "sfx" / "bholu_signature_sketch_v0.wav", stereo(normalize(bholu_sfx), 0.12), SR, subtype="PCM_16")

    # A single original, short descending cue for the reveal/punchline beat.
    sting = np.zeros(int(1.2 * SR), dtype=np.float64)
    place(sting, synth_note(48, 0.28, "bass", 0.64), 0.0)
    place(sting, synth_note(67, 0.25, "pluck", 0.44), 0.16)
    place(sting, synth_note(62, 0.44, "mallet", 0.58), 0.48)
    sting = normalize(sting)
    sf.write(ROOT / "sfx" / "punchline_drop_sketch_v0.wav", stereo(sting), SR, subtype="PCM_16")

    gap = np.zeros(int(0.55 * SR), dtype=np.float32)
    preview = np.concatenate([bablu, gap, guddu, gap, bholu, gap, sting.astype(np.float32)])
    sf.write(ROOT / "previews" / "mode_mittar_sound_identity_sketch_v0.wav", stereo(preview), SR, subtype="PCM_16")


if __name__ == "__main__":
    main()
