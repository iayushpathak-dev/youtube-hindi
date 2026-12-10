"""EP01: Har Indian Ghar Ka AC Remote. Run: python3 ep01_ac_remote/render.py [--stills]"""
import sys, os, json, math, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from engine import FPS
import soundfile as sf

EP = os.path.dirname(os.path.abspath(__file__))
SC = json.load(open(f'{EP}/script.json'))
LINES = {l['id']: l for l in SC['lines']}
ENV = {}
for lid in LINES:
    ENV[lid] = envelope(f'{EP}/audio/{lid}.wav')

# shot: (name, line, pre, post)
SHOTS = [('hook', 'l01', 0.0, 0.3), ('heat', 'l02', 0.1, 0.25), ('beg', 'l03', 0.05, 0.15), ('angry', 'l04', 0.05, 0.4),
         ('whisper', 'l05', 0.2, 0.3), ('double', 'l05b', 0.0, 0.35), ('night_on', 'l06', 0.3, 0.15), ('proud', 'l07', 0.05, 0.4), ('card', 'l08', 0.1, 0.55),
         ('frozen', 'l09', 0.1, 0.3), ('reach', 'l10', 0.05, 0.15), ('snap', 'l11', 0.0, 0.5), ('end', 'l12', 0.3, 1.4)]
TL = []; t0 = 0.0
for name, lid, pre, post in SHOTS:
    d = ENV[lid][1]; dur = pre + d + post
    TL.append(dict(name=name, line=lid, start=t0, lstart=t0 + pre, ldur=d, dur=dur)); t0 += dur
TOTAL = t0


# ------------------------------------------------------------------ sets
def ac_unit(ctx, x, y, disp, t, on=0.0, frost=0.0, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -210, -70, 420, 140, 30); fs(ctx, hexc('#fbfbf8'))
    ctx.move_to(-190, 40); ctx.line_to(190, 40); ctx.set_source_rgba(*INK); ctx.set_line_width(6); ctx.stroke()
    rrect(ctx, 95, -40, 90, 50, 10); fs(ctx, hexc('#1d2b36'), 5)
    col = hexc('#7cf2ff') if disp != 'OFF' else hexc('#ff6b6b')
    txt(ctx, disp, 140, -15, 34, col, stroke=0)
    if on > 0:
        for i in range(4):
            ph = (t * 1.2 + i / 4) % 1
            ctx.save(); ctx.translate(-120 + i * 80, 80 + ph * 220)
            ctx.move_to(-20, 0)
            for k in range(1, 7): ctx.line_to(-20 + k * 7, (8 if k % 2 else -8))
            ctx.set_source_rgba(0.55, 0.85, 1, on * (1 - ph)); ctx.set_line_width(7); ctx.stroke(); ctx.restore()
    if frost > 0:
        for i in range(9):
            ln = (30 + (i * 37) % 60) * frost
            ctx.move_to(-180 + i * 45 - 14, 68); ctx.line_to(-180 + i * 45, 68 + ln); ctx.line_to(-180 + i * 45 + 14, 68); ctx.close_path()
            fs(ctx, (0.85, 0.96, 1, 1), 5)
        rrect(ctx, -212, -78, 424, 26, 13); fs(ctx, (0.92, 0.98, 1, frost), 5)
    ctx.restore()


def thermo(ctx, x, y, val, t, hot=True):
    ctx.save(); ctx.translate(x, y)
    rrect(ctx, -40, -230, 80, 330, 40); fs(ctx, (1, 1, 1, 1))
    ell(ctx, 0, 120, 62, 62); fs(ctx, hexc('#e63946') if hot else hexc('#4cc9f0'))
    f = max(0.05, min(1, val / 50))
    rrect(ctx, -18, 100 - 300 * f, 36, 300 * f + 20, 18); ctx.set_source_rgba(*(hexc('#e63946') if hot else hexc('#4cc9f0'))); ctx.fill()
    txt(ctx, f'{int(round(val))}°', 0, -300, 96, hexc('#ffd23f') if hot else hexc('#bde0fe'), stroke=16)
    ctx.restore()


def living(ctx, t, heat=0.0):
    ctx.set_source_rgba(*hexc('#f3d9a4')); ctx.paint()
    ctx.rectangle(-1500, 1250, W + 3000, H); ctx.set_source_rgba(*hexc('#b07b4f')); ctx.fill()
    for i in range(8):
        ctx.move_to(0, 1290 + i * 90 + i * i * 6); ctx.line_to(W, 1290 + i * 90 + i * i * 6)
        ctx.set_source_rgba(0, 0, 0, 0.08); ctx.set_line_width(5); ctx.stroke()
    ctx.rectangle(0, 1235, W, 22); fs(ctx, hexc('#8c5a35'), 0)
    # window
    rrect(ctx, 60, 330, 360, 420, 20); fs(ctx, hexc('#8ecae6'))
    ctx.save(); rrect(ctx, 60, 330, 360, 420, 20); ctx.clip()
    rays(ctx, 240, 460, t, (1, 0.85, 0.35), 12, 400, 0.25 + 0.2 * heat)
    ell(ctx, 240, 460, 70, 70); fs(ctx, hexc('#ffb703'), 0)
    ctx.restore()
    ctx.set_source_rgba(*INK); ctx.set_line_width(9)
    ctx.move_to(240, 330); ctx.line_to(240, 750); ctx.move_to(60, 540); ctx.line_to(420, 540); ctx.stroke()
    rrect(ctx, 60, 330, 360, 420, 20); ctx.stroke()
    # curtains
    for sx in (40, 400):
        ctx.move_to(sx, 300); ctx.curve_to(sx + 30, 500, sx - 10, 650, sx + 20, 790); ctx.line_to(sx + 50, 790)
        ctx.curve_to(sx + 30, 600, sx + 60, 450, sx + 50, 300); ctx.close_path(); fs(ctx, hexc('#e07a5f'), 7)
    # photo frame + clock
    rrect(ctx, 520, 560, 150, 180, 10); fs(ctx, hexc('#8c5a35')); rrect(ctx, 540, 580, 110, 140, 6); fs(ctx, hexc('#a8dadc'), 5)
    ell(ctx, 595, 640, 26, 26); fs(ctx, hexc('#c98b5e'), 4)
    ell(ctx, 880, 640, 70, 70); fs(ctx, (1, 1, 1, 1))
    for a, l in ((t * 0.5, 45), (t * 6, 58)):
        ctx.move_to(880, 640); ctx.line_to(880 + math.sin(a) * l, 640 - math.cos(a) * l); ctx.set_line_width(7); ctx.set_source_rgba(*INK); ctx.stroke()


def sofa_back(ctx):
    rrect(ctx, 170, 880, 740, 260, 50); fs(ctx, hexc('#9d4d63'))


def sofa_front(ctx):
    rrect(ctx, 150, 1080, 780, 170, 40); fs(ctx, hexc('#b55d75'))
    for sx in (120, 860):
        rrect(ctx, sx, 990, 100, 270, 40); fs(ctx, hexc('#9d4d63'))
    ctx.rectangle(190, 1250, 40, 30); fs(ctx, hexc('#5a3a22'), 6); ctx.rectangle(850, 1250, 40, 30); fs(ctx, hexc('#5a3a22'), 6)


def bedroom(ctx, t, cold=0.0):
    ctx.set_source_rgba(*hexc('#2f3e66')); ctx.paint()
    ctx.rectangle(-1500, 1300, W + 3000, H); ctx.set_source_rgba(*hexc('#3a2f4a')); ctx.fill()
    rrect(ctx, 70, 380, 300, 340, 20); fs(ctx, hexc('#14213d'))
    ell(ctx, 260, 470, 50, 50); fs(ctx, hexc('#fff3b0'), 0); ell(ctx, 240, 455, 50, 50); fs(ctx, hexc('#14213d'), 0)
    rnd = random.Random(5)
    for i in range(10):
        x, y = rnd.uniform(90, 350), rnd.uniform(400, 700)
        ell(ctx, x, y, 4 + 2 * math.sin(t * 3 + i), 4 + 2 * math.sin(t * 3 + i)); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    ctx.set_source_rgba(*INK); ctx.set_line_width(9); rrect(ctx, 70, 380, 300, 340, 20); ctx.stroke()
    ctx.move_to(220, 380); ctx.line_to(220, 720); ctx.stroke()
    # headboard
    rrect(ctx, 250, 760, 540, 440, 50); fs(ctx, hexc('#6d4c41'))
    for px in (235, 805): rrect(ctx, px - 25, 700, 50, 560, 22); fs(ctx, hexc('#5d4037'))
    for i in range(3): ell(ctx, 410 + i * 110, 830, 26, 26); fs(ctx, hexc('#8d6e63'), 6)


def bed_front(ctx):
    rrect(ctx, 210, 1160, 620, 70, 26); fs(ctx, hexc('#efe6d8'))
    rrect(ctx, 200, 1210, 640, 420, 26); fs(ctx, hexc('#5d4037'))


def nightstand(ctx, remote_on=True, t=0):
    rrect(ctx, 870, 1110, 190, 220, 16); fs(ctx, hexc('#8d6e63'))
    ctx.move_to(890, 1220); ctx.line_to(1040, 1220); ctx.set_source_rgba(*INK); ctx.set_line_width(6); ctx.stroke()
    if remote_on: remote(ctx, 965, 1085, 90, 0.8)


def cold_tint(ctx, a):
    ctx.set_source_rgba(0.6, 0.85, 1.0, a); ctx.paint()


CUR = {'mw': 1.0, 't': 1.0}


def cam(ctx, fx, fy, z, shake=0.0, t=0.0):
    z *= 1 + 0.045 * (1 - ease(CUR['t'] * 3.2))
    sx = shake * (math.sin(t * 91) * 18 + math.sin(t * 57) * 10); sy = shake * (math.cos(t * 83) * 16)
    ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(z, z); ctx.translate(-fx, -fy)


def at(ctx, x, y, s, fn, t, st):
    st = dict(st); st.setdefault('mw', CUR['mw'])
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); fn(ctx, t, st); ctx.restore()


def blink_at(t, seed):
    rnd = random.Random(seed); bt = 0.6
    while bt < 60:
        if abs(t - bt) < 0.07: return 1.0
        bt += rnd.uniform(2.0, 3.8)
    return 0.0


def stamp(ctx, text, x, y, p, col=hexc('#e63946')):
    if p <= 0: return
    s = 2.6 - 1.6 * back_out(p * 1.3) if p < 0.77 else 1.0
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(-8)); ctx.scale(s, s)
    w = text_w(ctx, text, 70) + 60
    rrect(ctx, -w / 2, -58, w, 116, 18); ctx.set_source_rgba(1, 1, 1, 0.92); ctx.fill_preserve()
    ctx.set_source_rgba(*col); ctx.set_line_width(12); ctx.stroke()
    txt(ctx, text, 0, 0, 70, col, stroke=0); ctx.restore()


# ------------------------------------------------------------------ shots (t = seconds in shot, lp = line progress, m = mouth)
def shot_hook(ctx, t, lp, m, sh):
    z = 1.42 + 0.12 * ease(t / sh['dur'])
    cam(ctx, 560, 830, z)
    living(ctx, t); sofa_back(ctx)
    rays(ctx, 640, 420, t, (1, 0.86, 0.3), 16, 1600, 0.28)
    at(ctx, 770, 900, 0.6, kid, t, {'eyes': 'sparkle', 'brow': 'sad', 'mouth': 0, 'mouth_kind': 'smile', 'look': (-0.8, -0.6), 'lean': -6,
                                       'arms': {'l': (150, -30), 'r': (-150, 30)}, 'blush': 1, 'blink': blink_at(t, 2)})
    at(ctx, 450, 760, 0.82, papa, t, {'eyes': 'open', 'brow': 'smug', 'mouth': 0, 'mouth_kind': 'smile', 'look': (0.5, -0.4),
                                        'arms': {'l': (-25, 15), 'r': (20 + 145 * back_out(min(1, t * 2.6)), 10 + 6 * math.sin(t * 3))}, 'remote': 'r', 'glow': ease(t * 2) * (0.8 + 0.2 * math.sin(t * 5)), 'blink': blink_at(t, 1), 'gesture': None})
    sofa_front(ctx) if False else None
    ctx.identity_matrix()
    stamp(ctx, 'PAPA KI PROPERTY', W / 2, 330, (lp - 0.7) * 2.6)


def shot_heat(ctx, t, lp, m, sh):
    cam(ctx, 610, 990, 1.3)
    living(ctx, t, heat=1); sofa_back(ctx)
    melt = ease(lp * 1.3)
    at(ctx, 530, 980, 0.66, papa, t, {'legs': False, 'eyes': 'sleepy', 'brow': 'neutral', 'mouth': 0, 'arms': {'l': (-20, 10), 'r': (40, -60)}, 'remote': 'r', 'blink': blink_at(t, 1)})
    sofa_front(ctx)
    at(ctx, 850, 1010, 0.62, kid, t, {'eyes': 'sleepy', 'brow': 'sad', 'mouth': 0.3 + 0.1 * math.sin(t * 6), 'melt': melt * 0.7, 'lean': 8 * melt, 'legs': False,
                                        'arms': {'l': (-30, 10), 'r': (150, 40 + 35 * math.sin(t * 14))}, 'gesture': None})
    sweat(ctx, 850, 820, t, 4, 3, 1.0); sweat(ctx, 530, 760, t, 3, 7, 0.9)
    ctx.identity_matrix()
    ctx.save(); ctx.translate(150, 980); ctx.scale(0.9, 0.9); thermo(ctx, 0, 0, 25 + 20 * ease(lp * 1.6), t); ctx.restore()
    ctx.set_source_rgba(1, 0.55, 0.1, 0.1 + 0.05 * math.sin(t * 4)); ctx.paint()


def shot_beg(ctx, t, lp, m, sh):
    living(ctx, t)
    ctx.identity_matrix(); rays(ctx, W / 2, 700, t, (1, 0.6, 0.75), 18, 1600, 0.3)
    cam(ctx, 540, 700, 1.0)
    at(ctx, 540, 950, 1.35, kid, t, {'eyes': 'sparkle', 'brow': 'sad', 'mouth': m, 'look': (0, -0.3), 'blush': 1, 'nod': 4 * math.sin(t * 5),
                                       'arms': {'l': (160, -45 + 8 * math.sin(t * 14)), 'r': (-160, 45 + 8 * math.sin(t * 14))}, 'blink': 0, 'gesture': None, 'arms_front': True})


def shot_angry(ctx, t, lp, m, sh):
    shake = max(0, 1 - t * 2.2)
    cam(ctx, 540, 760, 1.0, shake, t)
    ctx.set_source_rgba(*hexc('#7a0c0c')); ctx.paint()
    rays(ctx, 540, 600, -t, (1, 0.25, 0.15), 14, 1800, 0.55)
    s = 1.55 + 0.08 * back_out(min(1, t * 4))
    at(ctx, 540, 1020, s, papa, t, {'eyes': 'angry', 'brow': 'angry', 'mouth': m, 'angry_vein': 1, 'look': (0, 0.2), 'nod': 3 * math.sin(t * 9) * m,
                                      'arms': {'l': (-20, 10), 'r': (60 + 50 * back_out(min(1, t * 4)), 70 - 30 * back_out(min(1, t * 4)) + 10 * math.sin(t * 8) * m)}, 'gesture': None, 'arms_front': True})


def shot_whisper(ctx, t, lp, m, sh):
    living(ctx, t)
    ctx.identity_matrix(); ctx.set_source_rgba(0.05, 0.03, 0.08, 0.5); ctx.paint()
    cam(ctx, 540, 760, 1.0)
    at(ctx, 600, 1000, 1.4, kid, t, {'eyes': 'open', 'brow': 'raised', 'mouth': m * 0.6, 'look': (-0.9, 0.1) if t < 0.9 else (0.0, 0.0), 'lean': -5, 'hand_mouth': 1, 'gesture': None, 'arms_front': True,
                                       'arms': {'l': (-15, 10), 'r': (150, 60)}, 'blink': blink_at(t, 4)})
    ctx.identity_matrix(); vignette(ctx, 0.85)


def shot_double(ctx, t, lp, m, sh):
    z = 1.0 + 0.25 * back_out(min(1, t * 6))
    cam(ctx, 540, 760, z, max(0, 0.6 - t * 2), t)
    ctx.set_source_rgba(*hexc('#ffd166')); ctx.paint()
    rays(ctx, 540, 600, t * 2, (1, 1, 1), 18, 1800, 0.35)
    at(ctx, 540, 1040, 1.5, papa, t, {'eyes': 'wide', 'brow': 'raised', 'mouth': m, 'look': (0.6, 0), 'legs': False, 'gesture': None,
                                      'nod': -8 * back_out(min(1, t * 5)), 'arms': {'l': (-20, 10), 'r': (20, -10)}})
    p = back_out(min(1, max(0, t - 0.1) * 5))
    for i, (ch, x, y, a) in enumerate((('?', 300, 380, -0.3), ('!', 780, 360, 0.25), ('?', 860, 520, 0.35))):
        ctx.save(); ctx.translate(x, y); ctx.rotate(a + 0.1 * math.sin(t * 8 + i)); ctx.scale(p, p)
        txt(ctx, ch, 0, 0, 170, hexc('#e63946'), stroke=22); ctx.restore()


def shot_night_on(ctx, t, lp, m, sh):
    cam(ctx, 570, 800, 1.38 + 0.06 * ease(t / sh['dur']))
    on = ease((lp - 0.62) * 4)
    bedroom(ctx, t)
    ac_unit(ctx, 680, 330, '26°' if on > 0 else 'OFF', t, on)
    rrect(ctx, 340, 700, 360, 190, 70); fs(ctx, hexc('#f1f1f1'))  # pillow
    at(ctx, 520, 940, 0.62, papa, t, {'eyes': 'open', 'brow': 'neutral', 'mouth': 0, 'mouth_kind': 'smile', 'look': (0.6, -0.8), 'blanket': 330, 'legs': False,
                                        'arms': {'l': (-20, 10), 'r': (150, -20)}, 'remote': 'r', 'blink': blink_at(t, 6)})
    bed_front(ctx)


def shot_proud(ctx, t, lp, m, sh):
    cam(ctx, 630, 700, 1.55)
    bedroom(ctx, t)
    ac_unit(ctx, 680, 330, '26°', t, 1.0)
    rrect(ctx, 340, 700, 360, 190, 70); fs(ctx, hexc('#f1f1f1'))
    at(ctx, 520, 940, 0.62, papa, t, {'eyes': 'closed' if lp > 0.5 else 'open', 'brow': 'smug', 'mouth': m, 'mouth_kind': 'smile', 'look': (0.3, -0.3), 'blanket': 330, 'legs': False,
                                        'arms': {'l': (-20, 10), 'r': (165, 20)}, 'nod': -4 * ease(lp)})
    bed_front(ctx)
    if lp > 0.2:
        for i in range(3):
            a = t * 3 + i * 2.1; ell(ctx, 680 + math.cos(a) * 250, 330 + math.sin(a) * 110, 9, 9); ctx.set_source_rgba(1, 1, 0.7, 0.9); ctx.fill()


def shot_card(ctx, t, lp, m, sh):
    ctx.set_source_rgba(*hexc('#14213d')); ctx.paint()
    rays(ctx, 540, 760, t * 3, (0.3, 0.45, 0.8), 16, 1600, 0.35)
    ell(ctx, 540, 760, 230, 230); fs(ctx, (1, 1, 1, 1), 14)
    for i in range(12):
        a = i * math.pi / 6; ctx.move_to(540 + math.sin(a) * 190, 760 - math.cos(a) * 190); ctx.line_to(540 + math.sin(a) * 210, 760 - math.cos(a) * 210)
        ctx.set_source_rgba(*INK); ctx.set_line_width(10); ctx.stroke()
    for a, l, w in ((t * 3, 120, 16), (t * 30, 175, 10)):
        ctx.move_to(540, 760); ctx.line_to(540 + math.sin(a) * l, 760 - math.cos(a) * l); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ell(ctx, 540, 760, 16, 16); fs(ctx, INK, 0)
    p = back_out(min(1, t * 3))
    ctx.save(); ctx.translate(540, 1130); ctx.scale(p, p); txt(ctx, '10 MINUTE BAAD...', 0, 0, 96, hexc('#ffd23f'), stroke=20); ctx.restore()


def shot_frozen(ctx, t, lp, m, sh):
    cam(ctx, 560, 790, 1.4)
    bedroom(ctx, t)
    ac_unit(ctx, 680, 330, '16°', t, 1.0, frost=1.0)
    rrect(ctx, 340, 700, 360, 190, 70); fs(ctx, hexc('#f1f1f1'))
    at(ctx, 520, 960, 0.62, papa, t, {'eyes': 'closed', 'brow': 'sad', 'mouth': m * 0.7, 'mouth_kind': 'wavy', 'blanket': 40, 'legs': False, 'shiver': 1,
                                        'arms': {'l': (-20, 10), 'r': (20, -10)}})
    bed_front(ctx)
    # breath puffs
    for i in range(2):
        ph = (t * 0.8 + i * 0.5) % 1
        ell(ctx, 590 + ph * 90, 860 - ph * 40, 18 + ph * 40, 14 + ph * 30); ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - ph)); ctx.fill()
    ctx.identity_matrix(); cold_tint(ctx, 0.22); snow(ctx, t, 3, 70)
    p = back_out(min(1, max(0, (t - 0.3) * 3)))
    ctx.save(); ctx.translate(250, 330); ctx.scale(p, p); ctx.rotate(-0.12)
    txt(ctx, '16° ?!', 0, 0, 120, hexc('#bde0fe'), stroke=18); txt(ctx, '(PAPA NE KHUD KIYA)', 0, 95, 38, (1, 1, 1, 1), stroke=10); ctx.restore()


def shot_reach(ctx, t, lp, m, sh):
    cam(ctx, 860, 930, 1.18)
    bedroom(ctx, t)
    ac_unit(ctx, 680, 330, '16°', t, 1.0, frost=1.0)
    rrect(ctx, 340, 700, 360, 190, 70); fs(ctx, hexc('#f1f1f1'))
    at(ctx, 520, 960, 0.62, papa, t, {'eyes': 'closed', 'brow': 'neutral', 'mouth': 0, 'mouth_kind': 'wavy', 'blanket': 40, 'legs': False, 'shiver': 0.6,
                                        'arms': {'l': (-20, 10), 'r': (20, -10)}})
    bed_front(ctx)
    nightstand(ctx, True, t)
    reach = ease(lp * 1.4)
    at(ctx, 1140, 980, 0.62, kid, t, {'eyes': 'open', 'brow': 'raised', 'mouth': m, 'look': (-0.5, 0.6), 'lean': -10 * reach, 'shiver': 0.5,
                                       'arms': {'l': (-30 - 70 * reach, -20), 'r': (20, -10)}, 'blink': blink_at(t, 9), 'arms_front': True})
    ctx.identity_matrix(); cold_tint(ctx, 0.2); snow(ctx, t, 4, 50)


def shot_snap(ctx, t, lp, m, sh):
    shake = max(0, 1 - t * 1.8)
    z = 1.0 + 0.9 * back_out(min(1, t * 5))
    cam(ctx, 520, 770, z, shake, t)
    bedroom(ctx, t)
    ctx.identity_matrix(); ctx.set_source_rgba(0.6, 0, 0, 0.55 * min(1, t * 5)); ctx.paint()
    cam(ctx, 520, 770, z, shake, t)
    rrect(ctx, 340, 700, 360, 190, 70); fs(ctx, hexc('#f1f1f1'))
    at(ctx, 520, 960, 0.62, papa, t, {'eyes': 'wide' if t > 0.08 else 'closed', 'brow': 'angry', 'mouth': m, 'angry_vein': 1, 'blanket': 260, 'legs': False,
                                        'arms': {'l': (-20 + 80 * ease(t * 5), 10 + 80 * ease(t * 5)), 'r': (20 - 80 * ease(t * 5), -10 - 80 * ease(t * 5))}, 'remote': 'l' if t > 0.12 else None, 'look': (0.4, 0.1), 'arms_front': True, 'gesture': None})
    bed_front(ctx)
    ctx.identity_matrix(); vignette(ctx, 0.7, (0.3, 0, 0))


def shot_end(ctx, t, lp, m, sh):
    ctx.save(); ctx.rectangle(0, 0, W, H / 2); ctx.clip()
    ctx.set_source_rgba(*hexc('#f4a261')); ctx.paint(); rays(ctx, 540, 560, t, (1, 0.85, 0.3), 14, 1200, 0.4)
    ell(ctx, 540, 560, 110, 110); fs(ctx, hexc('#ffb703'))
    txt(ctx, 'BAHAR: 45°', 540, 300, 100, (1, 1, 1, 1), stroke=20)
    ctx.restore()
    ctx.save(); ctx.rectangle(0, H / 2, W, H / 2); ctx.clip()
    ctx.set_source_rgba(*hexc('#4cc9f0')); ctx.paint(); snow(ctx, t, 8, 40, (0, H / 2, W, H / 2))
    txt(ctx, 'ANDAR: 16°', 540, 1050, 90, (1, 1, 1, 1), stroke=20)
    ctx.restore()
    ctx.move_to(0, H / 2); ctx.line_to(W, H / 2); ctx.set_source_rgba(*INK); ctx.set_line_width(14); ctx.stroke()
    at(ctx, 540, 1360, 0.5, papa, t, {'eyes': 'closed', 'brow': 'neutral', 'mouth': 0, 'mouth_kind': 'smile', 'blanket': 330, 'legs': False, 'blush': 1,
                                         'arms': {'l': (60, 90), 'r': (-60, -90)}, 'remote': 'l', 'nod': 6 * math.sin(t * 1.5), 'arms_front': True, 'gesture': None})
    zzz(ctx, 790, 1330, t)


DRAW = {k[5:]: v for k, v in globals().items() if k.startswith('shot_')}
SPEAKER = {'N': None, 'K': 'kid', 'P': 'papa'}


def frame(surf, ctx, T):
    sh = next((s for s in TL if s['start'] <= T < s['start'] + s['dur']), TL[-1])
    t = T - sh['start']; lt = T - sh['lstart']
    lp = max(0.0, min(1.0, lt / sh['ldur']))
    env = ENV[sh['line']][0]; i = int(lt * FPS)
    m = float(env[i]) if 0 <= i < len(env) else 0.0
    if LINES[sh['line']]['who'] == 'N': m = 0.0
    zc = ENV[sh['line']][2]; CUR['mw'] = float(zc[i]) if 0 <= i < len(zc) else 1.0; CUR['t'] = t
    ctx.identity_matrix(); ctx.set_source_rgb(0, 0, 0); ctx.paint()
    ctx.save(); DRAW[sh['name']](ctx, t, lp, m, sh); ctx.restore()
    ctx.identity_matrix()
    if 0 <= lt <= sh['ldur'] + 0.25 and sh['name'] not in ('card',):
        caption(ctx, LINES[sh['line']]['cap'], lp, y=1430 if sh['name'] != 'end' else 1620)


def render(stills=None, out=f'{EP}/build'):
    os.makedirs(out, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    if stills:
        for T in stills:
            frame(surf, ctx, T); surf.write_to_png(f'{out}/still_{T:05.2f}.png')
        return
    parts = []
    for k, sh in enumerate(TL):
        f0 = round(sh['start'] * FPS); f1 = round((sh['start'] + sh['dur']) * FPS)
        p = f'{out}/s{k:02d}.mp4'; parts.append(p)
        enc = Encoder(p)
        for f in range(f0, f1):
            frame(surf, ctx, f / FPS); enc.write(surf)
        assert enc.close() == 0
        print('scene', k, sh['name'], f1 - f0, flush=True)
    with open(f'{out}/list.txt', 'w') as fh:
        for p in parts: fh.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{out}/list.txt', '-c', 'copy', f'{out}/video_only.mp4'], check=True)


if __name__ == '__main__':
    json.dump(TL, open(f'{EP}/timeline.json', 'w'), indent=1)
    print('total', round(TOTAL, 2))
    if '--stills' in sys.argv:
        pts = []
        for s in TL: pts.append(round(s['lstart'] + s['ldur'] * 0.6, 2))
        render(stills=[0.0] + pts)
    else:
        render()
