"""Create original, royalty-free character sound IDs and gag Foley for Mode Mittar."""
from pathlib import Path
import math, wave
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RATE = 44100
OUT = ROOT / "audio" / "sound_ids" / "v1"

def env(n, attack=0.02, decay=0.18):
    t = np.arange(n) / RATE
    return np.minimum(1, t / max(attack, 1e-3)) * np.exp(-t / max(decay, 1e-3))

def tone(freq, dur, amp=0.25, kind="sine", decay=0.35):
    n = round(RATE * dur); t = np.arange(n) / RATE
    phase = 2 * np.pi * freq * t
    if kind == "brass":
        x = sum(np.sin(phase * k) / k for k in range(1, 6)) * 0.42
    elif kind == "pluck":
        x = np.sin(phase) + .32*np.sin(phase*2.01) + .12*np.sin(phase*3.97)
    else: x = np.sin(phase)
    return (amp * x * env(n, .008, decay)).astype(np.float32)

def mix(parts, duration):
    out = np.zeros(round(RATE*duration), np.float32)
    for x, start, gain in parts:
        i = round(RATE*start); j = min(len(out), i+len(x))
        if j > i: out[i:j] += x[:j-i]*gain
    peak = max(float(np.max(np.abs(out))), 1e-6)
    return np.clip(out * min(1.0, .88/peak), -1, 1)

def write(name, x):
    OUT.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(x, -1, 1)*32767).astype('<i2')
    with wave.open(str(OUT/name), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(pcm.tobytes())

def main():
    # Bablu: confident, slightly over-the-top three-note brass-ish rise.
    write('bablu_intro_v1.wav', mix([(tone(f,.26,.26,'brass',.26),s,1) for f,s in [(392,0),(494,.19),(587,.38)]], 1.0))
    # Guddu: two clipped wood/pluck ticks and a clean check-ding.
    write('guddu_intro_v1.wav', mix([(tone(880,.10,.30,'pluck',.10),0,1),(tone(1175,.10,.28,'pluck',.10),.14,1),(tone(1568,.38,.22,'sine',.33),.31,1)], .9))
    # Bholu: warm springy two-note motif with a soft descending bounce.
    write('bholu_intro_v1.wav', mix([(tone(f,.25,.25,'sine',.22),s,1) for f,s in [(523,0),(659,.15),(440,.31)]], .9))
    # Hand-built bite: filtered crunch noise with a tiny light comic sparkle.
    rng = np.random.default_rng(108)
    n = round(RATE*.42); t = np.arange(n)/RATE
    noise = rng.normal(0,1,n).astype(np.float32)
    kernel = np.ones(5,dtype=np.float32)/5
    crunch = np.convolve(noise,kernel,mode='same') * np.exp(-t*13)
    crunch *= .34 * np.clip(np.sin(np.pi*np.minimum(1,t/.06)),0,1)
    write('samosa_bite_v1.wav', mix([(crunch,0,1),(tone(784,.17,.11,'sine',.15),.24,1)], .65))
    write('punchline_pop_v1.wav', mix([(tone(330,.12,.30,'pluck',.13),0,1),(tone(220,.34,.24,'sine',.29),.08,1)], .65))
    print(f'Wrote original sound IDs to {OUT}')

if __name__ == '__main__': main()
