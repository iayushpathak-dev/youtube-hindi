"""Bake the 8.3 s test animation (trial 02, 17.0-25.3 s) into per-frame rig values for Blender (anim.json).
All motion is designed here (eased keys, overshoot, walk cycle, anticipation/squash, IK arms); Blender only applies it."""
import json, math
import toon as T

FPS = 30; T0, T1 = 17.0, 25.3
U = 0.008                  # metres per design unit (1 design unit = 1 px of the 720-wide layout)
GROUND = 1235              # layout y of the floor line
L1, L2 = 68.0, 60.0        # arm segment lengths (design units)

def ease_io(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def back(x, s=1.5): x = max(0, min(1, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1
def interp(keys, t, fn=ease_io):
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= t <= b:
            k = fn((t - a) / (b - a))
            return tuple(x + (y - x) * k for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * k
    return keys[-1][1]

def ik(dx, dy, bend):
    """hand offset from shoulder (design units, y down) -> (shoulder_rel_deg, elbow_rel_deg); rest = pointing down."""
    tx, ty = dx, -dy
    d = max(abs(L1 - L2) + 1, min(L1 + L2 - 0.5, math.hypot(tx, ty)))
    a = math.atan2(ty, tx)
    e = math.acos(max(-1, min(1, (d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2))))
    phi = math.atan2(L2 * math.sin(e), L1 + L2 * math.cos(e))
    up = a - phi * bend
    return math.degrees(up) + 90, math.degrees(e * bend)

def mummy(t):
    walking = t < 17.9
    ph = (t - 17.0) * 2 * math.pi * 2.2
    x = interp([(17.0, 660.0), (17.9, 540.0)], t)
    bob = abs(math.sin(ph)) * 14 if walking else 0
    if walking:
        la = (-30 + 18 * math.sin(ph), 115); ra = (30 - 18 * math.sin(ph), 115)
    elif t < 20.15:
        wag = math.sin((t - 17.9) * 2 * math.pi * 3.0)
        la = (-115 + 12 * wag, -40 - 16 * abs(wag)); ra = interp([(17.9, (30.0, 115.0)), (18.2, (45.0, 60.0))], t, back)
    elif t < 24.85:
        la = interp([(20.15, (-115.0, -40.0)), (20.55, (-40.0, 60.0))], t); ra = interp([(20.15, (45.0, 60.0)), (20.55, (40.0, 60.0))], t)
    else:
        la = interp([(24.85, (-40.0, 60.0)), (25.15, (-110.0, 0.0))], t, back); ra = (40.0, 60.0)
    sway = (6 * math.sin(ph) if walking else 2 * math.sin(t * 2.0))
    expr = "sly" if t > 24.85 else "angry"
    return dict(x=x, bob=bob, sq=1 + (0.03 * math.sin(ph * 2) if walking else 0.01 * math.sin(t * 3)), tilt=5 * math.sin(t * 2.0) + (8 if t > 24.85 else 0),
                lean=-3 * math.sin(ph) if walking else 0, la=la, ra=ra, expr=expr, sway=sway, legs=(0, 0, 0, 0))

def bablu(t):
    jump = 0.0; sq = 1.0
    if 17.82 < t < 18.55:
        u = (t - 17.82) / 0.73
        if u < 0.15: sq = 1 - 0.13 * (u / 0.15)
        elif u < 0.55: sq = 1.1; jump = math.sin((u - 0.15) / 0.4 * math.pi) * 70
        else: sq = 1 - 0.08 * math.sin((u - 0.55) / 0.45 * math.pi)
    if t < 17.9:
        ra = (25.0, -45.0); la = (-20.0, 110.0); prop = True; expr = "lazy"
    elif t < 20.1:
        ra = interp([(17.9, (25.0, -45.0)), (18.1, (70.0, -95.0))], t, back); la = interp([(17.9, (-20.0, 110.0)), (18.1, (-75.0, -90.0))], t, back); prop = True; expr = "shock"
    else:
        ra = interp([(20.1, (70.0, -95.0)), (20.5, (-25.0, 100.0))], t)
        la = interp([(20.1, (-75.0, -90.0)), (20.45, (-35.0, 25.0))], t, back); la = (la[0] + 6 * math.sin(t * 9), la[1]); prop = False; expr = "scared"
    tilt = -6 * math.sin(t * 3) if t > 20.1 else -4
    knee = 18 * (1 - sq) / 0.13 if sq < 1 else 0
    return dict(x=190.0, bob=jump, sq=sq, tilt=tilt, lean=0, la=la, ra=ra, expr=expr, prop=prop, legs=(knee * 0.6, -knee, -knee * 0.6, knee), behind_r=t > 20.3)

frames = []
n = int(round((T1 - T0) * FPS))
for f in range(n):
    t = T0 + f / FPS; fi24 = int(round(t * 24))
    fr = {"t": t}
    for name, fn, blink_ph, blink_per in (("bablu", bablu, 0.0, 3.3), ("mummy", mummy, 1.1, 3.9)):
        p = fn(t)
        m = T.mouth_at(fi24, name, t)
        m = min(4, m + (1 if m >= 2 else 0))
        expr = p["expr"]
        if m == 0 and ((t + blink_ph) % blink_per) < 0.1: expr = "blink"
        sL, eL = ik(*p["la"], bend=1); sR, eR = ik(*p["ra"], bend=-1)
        fr[name] = dict(x=(p["x"] - 360) * U, z=p["bob"] * U, sq=p["sq"], tilt=p["tilt"], lean=p["lean"],
                        sL=sL, eL=eL, sR=sR, eR=eR, legs=p["legs"], head=f"head_{expr}_{m if expr != 'blink' else 0}",
                        prop=p.get("prop", False), behind_r=p.get("behind_r", False), sway=p.get("sway", 0))
    z = interp([(17.0, 1.45), (17.9, 1.5), (20.1, 1.55), (20.35, 1.75), (24.8, 1.85), (25.0, 1.6)], t)
    fx = interp([(17.0, 470.0), (17.9, 380.0), (20.1, 370.0), (20.35, 230.0), (24.8, 235.0), (25.05, 400.0)], t)
    fy = interp([(17.0, 950.0), (20.2, 950.0), (20.4, 880.0), (24.8, 860.0), (25.05, 930.0)], t)
    sh = 9 * max(0, 1 - (t - 17.85) / 0.5) if t > 17.85 else 0
    fr["cam"] = dict(x=(fx - 360) * U + sh * U * math.sin(t * 90), z=(GROUND - fy) * U + sh * U * math.cos(t * 70), zoom=z)
    frames.append(fr)
json.dump({"fps": FPS, "frames": frames, "U": U}, open("/mnt/user-data/outputs/mm/anim.json", "w"))
print(n, "frames", frames[30]["bablu"])
