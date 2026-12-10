"""All sound made here: synthesized SFX and a Karplus-Strong pluck music bed. Mixed with the voice lines."""
import json, os, sys, numpy as np, soundfile as sf
EP = os.path.dirname(os.path.abspath(__file__)); SR = 48000
TL = json.load(open(f'{EP}/timeline.json')); TOTAL = TL[-1]['start'] + TL[-1]['dur']
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(7)

def pluck(freq, dur, amp=0.3, damp=0.996):
    n = int(dur * SR); p = int(SR / freq); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = damp * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out * amp

def tone(f0, f1, dur, amp=0.5, kind='sin'):
    t = np.arange(int(dur * SR)) / SR; f = np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) if kind == 'sin' else np.sign(np.sin(ph)) * 0.5
    return w * amp

def env(x, a=0.005, r=None):
    n = len(x); e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    r = r or len(x) / SR; nr = min(n, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return x * e

def noise(dur, amp=0.3): return rng.uniform(-1, 1, int(dur * SR)) * amp

def lp(x, a):  # one-pole low-pass
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y

def put(track, x, t, g=1.0):
    i = int(t * SR); j = min(len(track), i + len(x)); track[i:j] += x[:j - i] * g

def add(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o

# --- sfx
SFX = {
 'whoosh': env(lp(noise(0.35, 0.6), 0.15) * np.sin(np.linspace(0, np.pi, int(0.35 * SR))), 0.01),
 'boom': add(env(tone(110, 38, 0.9, 0.9), 0.003), env(lp(noise(0.3, 0.6), 0.05), 0.002, 0.3)),
 'thud': add(env(tone(160, 60, 0.35, 0.8), 0.002), env(lp(noise(0.12, 0.5), 0.2), 0.001, 0.12)),
 'chime': sum(env(tone(f, f, 1.0, 0.18), 0.002, 1.0) * (0.7 ** k) for k, f in enumerate([1568, 2093, 2637, 3136])),
 'beep': np.concatenate([env(tone(2200, 2200, 0.09, 0.35), 0.002), np.zeros(int(0.06 * SR)), env(tone(2200, 2200, 0.09, 0.35), 0.002)]),
 'tick': env(tone(3000, 2000, 0.02, 0.4), 0.001),
 'wind': lp(noise(3.0, 0.5), 0.03) * (0.6 + 0.4 * np.sin(np.linspace(0, 9, int(3.0 * SR)))),
 'chatter': np.concatenate([env(lp(noise(0.03, 0.8), 0.5), 0.001) for _ in range(1)] + [np.zeros(int(0.04 * SR))]),
 'scratch': env(tone(900, 200, 0.25, 0.3, 'sq') * lp(noise(0.25, 1.0), 0.6), 0.002),
 'pop': env(tone(500, 1200, 0.08, 0.5), 0.001),
 'boing': env(np.sin(2 * np.pi * np.cumsum(180 + 120 * np.sin(np.linspace(0, 60, int(0.7 * SR))) * np.exp(-np.linspace(0, 4, int(0.7 * SR)))) / SR) * 0.6, 0.002),
 'slide_down': env(tone(1400, 300, 0.6, 0.35), 0.01),
 'slide_up': env(tone(300, 1500, 0.4, 0.35), 0.01),
 'cricket': np.concatenate([env(tone(4400, 4400, 0.025, 0.12) * (np.sin(np.linspace(0, 40, int(0.025 * SR))) > 0), 0.001) for _ in range(1)]),
}
sfx = np.zeros(N)
S = {s['name']: s for s in TL}
for s in TL[1:]: put(sfx, SFX['whoosh'], s['start'] - 0.12, 0.35)
h = S['hook']; put(sfx, SFX['chime'], 0.05, 0.8); put(sfx, SFX['thud'], h['lstart'] + h['ldur'] * (0.7 + 0.77 / 2.6) - 0.05, 0.9)
put(sfx, SFX['boom'], S['angry']['start'], 0.9)
n = S['night_on']
for k in range(int(n['dur'] / 0.5)):
    for j in range(3): put(sfx, SFX['cricket'], n['start'] + k * 0.5 + j * 0.06, 0.6)
put(sfx, SFX['beep'], n['lstart'] + n['ldur'] * 0.62, 0.8)
put(sfx, SFX['chime'], S['proud']['lstart'] + S['proud']['ldur'] * 0.2, 0.5)
c = S['card']
for k in range(int(c['dur'] / 0.07)): put(sfx, SFX['tick'], c['start'] + k * 0.07, 0.5)
f = S['frozen']; put(sfx, SFX['wind'], f['start'], 0.35)
for k in range(int(f['dur'] / 0.075)): put(sfx, SFX['chatter'], f['start'] + k * 0.075, 0.25)
put(sfx, SFX['wind'][:int(S['reach']['dur'] * SR)], S['reach']['start'], 0.25)
put(sfx, SFX['boom'], S['snap']['start'], 1.0); put(sfx, SFX['scratch'], S['snap']['start'] + 0.02, 0.6)
put(sfx, SFX['pop'], S['end']['start'] + 0.05, 0.6)
put(sfx, SFX['boing'], S['double']['start'] + 0.02, 0.9); put(sfx, SFX['slide_up'], S['double']['start'] + 0.05, 0.5)
put(sfx, SFX['slide_down'], S['heat']['lstart'] + S['heat']['ldur'] * 0.6, 0.6)
# dramatic sting (dun dun DUN) on the hook reveal and on the threat
def sting(t0, g=0.8):
    for k, (f, d) in enumerate(((146.8, 0.18), (138.6, 0.18), (110.0, 0.8))):
        x = add(env(tone(f, f, d, 0.5), 0.003), env(tone(f * 2, f * 2, d, 0.25), 0.003), env(tone(f * 3, f * 3, d, 0.12), 0.003))
        put(sfx, x, t0 + k * 0.22, g)
sting(S['hook']['lstart'] + S['hook']['ldur'] * 0.62)
sting(S['snap']['lstart'] + S['snap']['ldur'] * 0.45, 0.7)

# --- music: I V vi IV in C, bouncy plucks
mus = np.zeros(N)
CH = [[261.6, 329.6, 392.0], [196.0, 246.9, 293.7], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6]]
def bed(t0, t1, bpm, vol, night=False):
    beat = 60 / bpm; t = t0; k = 0
    cache = {}
    while t < t1:
        ch = CH[(k // 8) % 4]; f = ch[k % 3] * (1 if night else 2) if k % 2 == 0 else ch[(k + 1) % 3] * (1 if night else 2)
        key = (round(f, 1), night)
        if key not in cache: cache[key] = pluck(f, beat * (2 if night else 1.2), 0.25, 0.994 if night else 0.99)
        put(mus, cache[key], t, vol)
        if k % 4 == 0:
            bk = ('b', ch[0])
            if bk not in cache: cache[bk] = env(tone(ch[0] / 2, ch[0] / 2, beat * 1.6, 0.35), 0.01)
            put(mus, cache[bk], t, vol)
        if not night and k % 2 == 1:
            put(mus, env(lp(noise(0.05, 0.3), 0.7), 0.001), t, vol * 0.5)
        t += beat / 2 * (2 if night else 1); k += 1
bed(0, S['angry']['start'], 112, 0.5)
bed(S['double']['start'] + 0.3, S['night_on']['start'], 112, 0.4)
bed(S['night_on']['start'], S['snap']['start'], 80, 0.4, night=True)
bed(S['end']['start'] + 0.3, TOTAL, 112, 0.5)

# --- voices
vox = np.zeros(N)
lines = {l['id']: l for l in json.load(open(f'{EP}/script.json'))['lines']}
for s in TL:
    x, sr = sf.read(f"{EP}/audio/{s['line']}.wav"); assert sr == SR
    put(vox, x, s['lstart'], 1.0)
# duck music under voice
ve = np.abs(vox); w = int(0.15 * SR); k = np.ones(w) / w
ve = np.convolve(ve, k, 'same'); duck = 1 - 0.65 * np.clip(ve / (ve.max() * 0.15), 0, 1)
mix = vox * 1.0 + sfx * 0.7 + mus * 0.32 * duck
mix = mix[:int(TOTAL * SR)]
fade = int(0.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
sf.write(f'{EP}/build/mix.wav', np.stack([mix, mix], 1), SR)
print('mix ok', round(len(mix) / SR, 2))
