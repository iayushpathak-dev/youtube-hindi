"""Mode Mittar audio builder: script (.mms) + per-line TTS mp3s -> timeline.json + dialogue stem + final mix.

usage: python3 build_audio.py <slug>
reads   scripts/<slug>.mms, audio/lines/<line_id>.mp3, sfx/*.wav, music/*.wav
writes  build/<slug>/timeline.json, dlg.wav, mix.wav (loudness-normalised to -14 LUFS, true peak -1 dB)
"""
import sys, os, json, subprocess, numpy as np, scipy.io.wavfile as wavfile
from scipy.signal import butter, sosfilt, lfilter
sys.path.insert(0, os.path.dirname(__file__))
from mms import parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SR = 48000

# ---- format constants (keep identical across all videos: see FORMAT_CHECKLIST.md) ----
SPEED = {"short": 1.12, "long": 1.10}   # dialogue tempo-up (pitch kept), owner: "thoda speed badha"
GAP = 0.07            # silence between lines (fast NYT-like pacing)
GAP_SAME = 0.04       # same speaker continues
GAP_PUNCH = 0.02      # next line is a punch (burst/shake) -> lands almost immediately
GAP_SCENE = 0.20      # extra pause at a scene change
BEAT_SCALE = 0.85     # BEAT durations are shortened by this factor
HEAD = 0.05            # speech starts immediately (hook)
TAIL = 1.2            # after the last line
MUSIC_RMS = -25.0     # music bed level (dBFS RMS) before ducking
DUCK_DB = -9.0        # music under speech
SFX_RMS = {"default": -22, "sting": -21, "drama_hit": -19, "crickets": -31, "sitcom_laugh": -26, "phone_ring": -25,
           "audience_gasp": -26, "clock_tick": -27, "heartbeat": -25, "record_scratch": -19, "crowd": -26, "snore": -25,
           "kitchen_sizzle": -33, "room_tone": -40, "notification": -25, "door_bell": -23, "shehnai": -25, "sparkle": -27,
           "whoosh": -24, "zoom_whoosh_a": -22, "chase_run": -26, "angry_steps": -25, "bangles": -26, "ghost_wooo": -26,
           "drumroll": -24, "dadi_entry": -24, "mummy_danger": -23, "tvserial_sting": -20, "outro_tada": -21, "cartoon_cry": -25, "cartoon_laugh": -27, "subscribe_bell": -22, "ding_pop": -25, "splash": -20, "cooker": -24, "tv_on": -26, "tv_off": -23, "car_horn": -22, "alarm": -24}
MUSIC_FILES = {"playful": "playful_long", "sneaky": "sneaky_long", "calm": "calm_story", "chase": "chase_panic"}

def load_wav(p):
    sr, x = wavfile.read(p)
    x = x.astype(np.float32) / (32768.0 if x.dtype == np.int16 else 1.0)
    if x.ndim > 1: x = x.mean(axis=1)
    assert sr == SR, (p, sr)
    return x

def load_mp3(p, tempo=1.0):
    af = ["-af", f"atempo={tempo}"] if abs(tempo - 1) > 1e-3 else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def trim(x, thr_db=-42, pad=0.03):
    k = int(0.01 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same"))
    idx = np.where(e > 10 ** (thr_db / 20))[0]
    if len(idx) == 0: return x
    a, b = max(0, idx[0] - int(pad * SR)), min(len(x), idx[-1] + int(pad * SR))
    return x[a:b]

def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)

def fade(x, fi=0.003, fo=0.05):
    x = x.copy()
    if fi: n = min(len(x), int(fi * SR)); x[:n] *= np.linspace(0, 1, n)
    if fo: n = min(len(x), int(fo * SR)); x[-n:] *= np.linspace(1, 0, n)
    return x

def put(buf, x, t):
    i = int(t * SR)
    if i >= len(buf): return
    e = min(len(buf), i + len(x)); buf[i:e] += x[:e - i]

def phone_fx(x):
    sos = butter(4, [320, 3300], btype="band", fs=SR, output="sos")
    y = sosfilt(sos, x) * 1.8
    return np.tanh(y * 1.4) / 1.4

def sfx_clip(name):
    for d in ("sfx", "music"):
        p = os.path.join(ROOT, d, name + ".wav")
        if os.path.exists(p): return load_wav(p)
    print("  !! missing sfx", name); return None

def build(slug):
    meta, items = parse(os.path.join(ROOT, "scripts", slug + ".mms"))
    out_dir = os.path.join(ROOT, "build", slug); os.makedirs(out_dir, exist_ok=True)
    events, scenes, t, cur_scene, prev = [], [], HEAD, -1, None
    clips = {}
    for k, it in enumerate(items):
        nxt = next((j for j in items[k + 1:] if j["kind"] != "scene"), None)
        if it["kind"] == "scene":
            scenes.append(dict(bg=it["bg"], cast=it["cast"], music=it["music"], start=t)); cur_scene = len(scenes) - 1
            if prev is not None: t += GAP_SCENE
            continue
        if it["kind"] == "beat":
            bd = it["dur"] * BEAT_SCALE
            events.append(dict(kind="beat", start=t, end=t + bd, fx=it["fx"], scene=cur_scene)); t += bd; prev = it; continue
        lp = os.path.join(ROOT, "audio", "lines", it["id"] + ".mp3")          # Devanagari take (preferred)
        if not os.path.exists(lp): lp = os.path.join(ROOT, "audio", "lines", it["id_roman"] + ".mp3")   # older Roman take
        x = trim(load_mp3(lp, SPEED.get(meta.get("format", "short"), 1.1)))
        if it["fx"].get("phone"): x = phone_fx(x)
        clips[it["id"]] = x
        d = len(x) / SR
        ev = dict(kind="line", id=it["id"], who=it["who"], pose=it["pose"], tags=it["tags"], text=it["text"], fx=it["fx"],
                  start=t, end=t + d, scene=cur_scene)
        events.append(ev)
        g = GAP
        if nxt is not None and nxt["kind"] == "line":
            if nxt["who"] == it["who"]: g = GAP_SAME
            if any(nxt["fx"].get(f) for f in ("burst", "shake")): g = GAP_PUNCH
            if it["text"].rstrip().endswith("..."): g = max(g, 0.22)
        t += d + g; prev = it
    # ---- standard Mode Mittar outro (every video): all characters, funny like/share/subscribe ----
    if meta.get("outro", "yes") != "no":
        t += 0.35
        events.append(dict(kind="beat", start=t - 0.35, end=t, fx={"outro_std": True, "sfx": ["outro_tada"]}, scene=cur_scene))
        for k, o in enumerate(json.load(open(os.path.join(os.path.dirname(__file__), "outro.json")))):
            x = trim(load_mp3(os.path.join(ROOT, "audio", "lines", o["id"] + ".mp3"), SPEED.get(meta.get("format", "short"), 1.1)))
            clips[o["id"]] = x; d = len(x) / SR
            sf = ["ding_pop"] + (["subscribe_bell"] if o["who"] in ("PAPA", "SHARMA") else [])
            events.append(dict(kind="line", id=o["id"], who=o["who"], pose=None, tags=o["tags"], text=o["text"],
                               fx={"outro_std": True, "sfx": sf}, start=t, end=t + d, scene=cur_scene))
            t += d + 0.10
    T = t + TAIL
    n = int(T * SR)
    dlg = np.zeros(n, np.float32)
    for ev in events:
        if ev["kind"] == "line": put(dlg, clips[ev["id"]], ev["start"])
    # normalise dialogue to a common level
    dlg *= 10 ** ((-20 - rms_db(dlg[np.abs(dlg) > 1e-4])) / 20)
    out = dlg.copy()
    # ---- automatic SFX layer (house format: something on every punch) ----
    prev_who = None
    for ev in events:
        fx = ev["fx"]; auto = []
        names = list(fx.get("sfx", []))
        if fx.get("serial"):
            names = [n for n in names if n != "sting"]; auto.append(("tvserial_sting", -0.08, -20))
        elif fx.get("zoom") and not names: auto.append(("zoom_whoosh_a", -0.05, -24))
        if ev["kind"] == "line":
            tg = ev["tags"].lower()
            if any(k in tg for k in ("nervous", "scared", "panick")): auto.append(("sweat_drop", 0.25, -30))
            if ev["who"] == "MITTAR" and not fx.get("vo") and prev_who not in (None, "MITTAR"): auto.append(("whoosh_fast", -0.12, -31))
            if fx.get("burst") and "drama_hit" not in names: auto.append(("boing", 0.05, -27))
            if any(k in tg for k in ("cry", "sob")): auto.append(("cartoon_cry", 0.05, -25))
            if "laugh" in tg and "sitcom_laugh" not in names and not fx.get("outro_std"): auto.append(("cartoon_laugh", 0.10, -27))
            prev_who = ev["who"]
        if ev["kind"] == "beat" and fx.get("card") and not names: auto.append(("whoosh", 0.0, -26))
        ev["_sfx"] = names; ev["_auto"] = auto
    for ev in events:
        for name, dt, lvl in ev["_auto"]:
            x = sfx_clip(name)
            if x is None: continue
            x = fade(x[:int(4 * SR)], 0.003, 0.08)
            g = min(10 ** ((lvl - rms_db(x)) / 20), 10 ** (-5 / 20) / (np.abs(x).max() + 1e-9))
            put(out, x * g, max(0.0, ev["start"] + dt))
    # ---- SFX written in the script ----
    for ev in events:
        for name in ev.pop("_sfx"):
            x = sfx_clip(name)
            if x is None: continue
            if name in ("kitchen_sizzle", "room_tone"): x = x[:int(3.0 * SR)]
            if len(x) > 6 * SR: x = x[:int(6 * SR)]
            x = fade(x, 0.003, 0.08)
            tgt = SFX_RMS.get(name, SFX_RMS["default"])
            g = min(10 ** ((tgt - rms_db(x)) / 20), 10 ** (-5 / 20) / (np.abs(x).max() + 1e-9))
            put(out, x * g, max(0.0, ev["start"] - (0.05 if ev["kind"] == "line" else 0.0)))
    # ---- music bus: one cue per scene, continuous while the cue stays the same, looped, cross-faded ----
    mus = np.zeros(n, np.float32)
    runs = []
    for i, s in enumerate(scenes):
        end = scenes[i + 1]["start"] if i + 1 < len(scenes) else T
        if runs and runs[-1][0] == s["music"]: runs[-1][2] = end
        else: runs.append([s["music"], s["start"], end])
    outro_ev = next((e for e in events if e["fx"].get("outro_std") or e["fx"].get("outro")), None)
    for cue, a, b in runs:
        if outro_ev: b = min(b, outro_ev["start"])
        if cue == "none" or b <= a: continue
        src = load_wav(os.path.join(ROOT, "music", MUSIC_FILES.get(cue, cue) + ".wav"))
        L = int((b - a + 0.6) * SR); x = np.tile(src, L // len(src) + 1)[:L]
        x = fade(x, 0.35, 0.6) * 10 ** ((MUSIC_RMS - rms_db(src)) / 20)
        put(mus, x, max(0, a - 0.2))
    if outro_ev:
        x = load_wav(os.path.join(ROOT, "music", "music_outro.wav"))
        need = int((T - outro_ev["start"]) * SR); x = np.tile(x, need // len(x) + 1)[:need]   # loop to cover the whole outro
        put(mus, fade(x, 0.02, 1.0) * 10 ** ((-21 - rms_db(x)) / 20), outro_ev["start"])
    env = np.abs(dlg); k = int(0.06 * SR); env = np.convolve(env, np.ones(k) / k, "same")
    target = np.where(env > 0.01, 10 ** (DUCK_DB / 20), 1.0)
    a = np.exp(-1 / (0.10 * SR)); g = lfilter([1 - a], [1, -a], target).astype(np.float32)
    out += mus * g
    out /= max(1e-6, np.abs(out).max()) / 0.9
    wavfile.write(os.path.join(out_dir, "dlg.wav"), SR, (np.clip(dlg, -1, 1) * 32767).astype(np.int16))
    raw = os.path.join(out_dir, "mix_raw.wav"); wavfile.write(raw, SR, (out * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", str(SR), os.path.join(out_dir, "mix.wav")], check=True)
    os.remove(raw)
    for ev in events: ev.pop("_auto", None)
    json.dump(dict(meta=meta, duration=T, scenes=scenes, events=events), open(os.path.join(out_dir, "timeline.json"), "w"), ensure_ascii=False, indent=1)
    print(slug, f"{T:.1f}s", len(events), "events")

if __name__ == "__main__":
    for s in sys.argv[1:]: build(s)
