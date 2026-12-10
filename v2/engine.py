"""Mode Mittar v2 engine: flat 2D characters drawn in code with cairo.
Everything here is original: shapes, characters, backgrounds, sound effects, music.
W x H = 1080 x 1920, 30 fps."""
import math, random, subprocess, os
import numpy as np
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
INK = (0.13, 0.09, 0.07)
LW = 9


def hexc(h, a=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def back_out(t):
    t = max(0.0, min(1.0, t)); c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def ell(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()


def px(ctx, v):
    """Line width that looks the same on screen at any zoom (v = design units at scale 1 -> ~0.75 px each)."""
    sc = math.hypot(*ctx.user_to_device_distance(1, 0)) or 1
    return v * 0.75 / sc


def fs(ctx, fill, lw=LW, ink=INK):
    ctx.set_source_rgba(*fill); ctx.fill_preserve()
    if lw:
        ctx.set_source_rgba(*ink); ctx.set_line_width(px(ctx, lw)); ctx.stroke()
    else:
        ctx.new_path()


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def limb(ctx, p, a1, l1, a2, l2, col, w, sleeve=None):
    """Two-segment rounded limb with a mitten hand. a=0 points down, a=90 points right. Returns hand point, angle."""
    d = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)))
    e = (p[0] + d(a1)[0] * l1, p[1] + d(a1)[1] * l1)
    h = (e[0] + d(a1 + a2)[0] * l2, e[1] + d(a1 + a2)[1] * l2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    o = px(ctx, LW) * 2
    for width, c in ((w + o, INK), (w, col)):
        ctx.move_to(*p); ctx.line_to(*e); ctx.line_to(*h)
        ctx.set_source_rgba(*c); ctx.set_line_width(width); ctx.stroke()
    if sleeve:
        m = (p[0] + d(a1)[0] * l1 * 0.42, p[1] + d(a1)[1] * l1 * 0.42)
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        for width, c in ((w * 1.3 + o, INK), (w * 1.3, sleeve)):
            ctx.move_to(*p); ctx.line_to(*m)
            ctx.set_source_rgba(*c); ctx.set_line_width(width); ctx.stroke()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # mitten hand pointing along forearm
    ang = a1 + a2
    ctx.save(); ctx.translate(*h); ctx.rotate(math.radians(-ang))
    r = w * 0.62
    ell(ctx, 0, r * 0.35, r, r * 1.15); fs(ctx, col)
    ell(ctx, r * 0.85, -r * 0.05, r * 0.38, r * 0.55); fs(ctx, col)
    ctx.restore()
    return h, ang


def remote(ctx, x, y, ang, s=1.0, glow=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(-ang)); ctx.scale(s, s)
    if glow > 0:
        g = cairo.RadialGradient(0, 40, 10, 0, 40, 260)
        g.add_color_stop_rgba(0, 1, 0.93, 0.5, 0.75 * glow); g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
        ctx.set_source(g); ctx.arc(0, 40, 260, 0, 6.3); ctx.fill()
    rrect(ctx, -34, -10, 68, 190, 26); fs(ctx, hexc('#f4f1ea'))
    rrect(ctx, -20, 10, 40, 30, 8); fs(ctx, hexc('#7fd3e6'), 5)
    for i, c in enumerate(['#e5484d', '#3d3d3d', '#3d3d3d', '#3d3d3d']):
        ell(ctx, -12 + (i % 2) * 24, 70 + (i // 2) * 34, 9, 9); fs(ctx, hexc(c), 4)
    ctx.restore()


# ------------------------------------------------------------------ characters
def eye(ctx, x, y, r, st, side, t):
    kind = st.get('eyes', 'open'); blink = st.get('blink', 0.0)
    look = st.get('look', (0, 0))
    if kind == 'closed' or blink > 0.85:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*INK); ctx.set_line_width(px(ctx, 8))
        ctx.arc(x, y - r * 0.2, r * 0.8, math.radians(20), math.radians(160)); ctx.stroke(); return
    ry = r * (1 - blink)
    if kind == 'sleepy': ry *= 0.45
    if kind == 'angry': ry *= 0.8
    wide = 1.25 if kind == 'wide' else 1.0
    ell(ctx, x, y, r * wide, ry * wide); fs(ctx, (1, 1, 1, 1), 6)
    pr = r * (0.42 if kind != 'wide' else 0.3)
    if kind == 'angry': ctx.set_source_rgba(*INK)
    ctx.save(); ell(ctx, x, y, r * wide, ry * wide); ctx.clip()
    ex, ey = x + look[0] * r * 0.4, y + look[1] * r * 0.4
    ell(ctx, ex, ey, pr, pr); ctx.set_source_rgba(0.12, 0.08, 0.06, 1); ctx.fill()
    ell(ctx, ex - pr * 0.35, ey - pr * 0.35, pr * 0.32, pr * 0.32); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    if kind == 'sparkle':
        ell(ctx, ex + pr * 0.4, ey + pr * 0.3, pr * 0.18, pr * 0.18); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.restore()
    if kind == 'angry':  # heavy lid
        ctx.save(); ell(ctx, x, y, r * 1.02, ry * 1.02); ctx.clip()
        ctx.move_to(x - r * 1.2, y - ry * (0.95 if side < 0 else -0.1)); ctx.line_to(x + r * 1.2, y - ry * (-0.1 if side < 0 else 0.95))
        ctx.line_to(x + r * 1.2, y - ry * 2); ctx.line_to(x - r * 1.2, y - ry * 2); ctx.close_path()
        ctx.set_source_rgba(*st.get('skin', hexc('#c98b5e'))); ctx.fill(); ctx.restore()
        ell(ctx, x, y, r, ry); ctx.set_source_rgba(*INK); ctx.set_line_width(px(ctx, 6)); ctx.stroke()


def brow(ctx, x, y, w, ang, side, thick=14):
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(-ang * side))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*INK); ctx.set_line_width(thick * 0.85)
    ctx.move_to(-w / 2, 0); ctx.curve_to(-w / 4, -8, w / 4, -8, w / 2, 0); ctx.stroke(); ctx.restore()


BROWS = {'neutral': 0, 'angry': 22, 'sad': -18, 'raised': -6, 'smug': 10}


def mouth(ctx, x, y, w, op, kind='talk', mw=1.0):
    """Cartoon mouth. Closed = curve; open = flat-top D shape (teeth on top, tongue at bottom). Never a round O."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if op < 0.12:
        ctx.set_source_rgba(*INK); ctx.set_line_width(px(ctx, 9))
        if kind == 'smile':
            ctx.move_to(x - w * 0.42, y - 6); ctx.curve_to(x - w * 0.15, y + 16, x + w * 0.15, y + 16, x + w * 0.42, y - 6)
        elif kind == 'frown':
            ctx.move_to(x - w * 0.35, y + 8); ctx.curve_to(x - w * 0.1, y - 10, x + w * 0.1, y - 10, x + w * 0.35, y + 8)
        elif kind == 'wavy':
            ctx.move_to(x - w * 0.42, y)
            for i in range(1, 9): ctx.line_to(x - w * 0.42 + w * 0.84 * i / 8, y + (6 if i % 2 else -6))
        else:
            ctx.move_to(x - w * 0.36, y); ctx.curve_to(x - w * 0.1, y + 7, x + w * 0.1, y + 7, x + w * 0.36, y)
        ctx.stroke(); return
    lvl = 0.45 if op < 0.5 else 1.0            # two clean sizes only
    half = w * (0.36 + 0.08 * lvl) * (0.92 + 0.16 * (mw - 0.75) / 0.5)
    h = w * (0.28 + 0.5 * lvl)
    def path():
        ctx.move_to(x - half, y); ctx.line_to(x + half, y)
        ctx.curve_to(x + half, y + h * 0.8, x + half * 0.45, y + h, x, y + h)
        ctx.curve_to(x - half * 0.45, y + h, x - half, y + h * 0.8, x - half, y); ctx.close_path()
    path(); ctx.set_source_rgba(*hexc('#4a1414')); ctx.fill()
    ctx.save(); path(); ctx.clip()
    ctx.rectangle(x - half, y - 2, half * 2, h * 0.2); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ell(ctx, x, y + h, half * 0.7, h * 0.45); ctx.set_source_rgba(*hexc('#e2666b')); ctx.fill()
    ctx.restore()
    path(); ctx.set_source_rgba(*INK); ctx.set_line_width(px(ctx, 8)); ctx.stroke()


def papa(ctx, t, st):
    """Origin = neck base. Height ~ 900 units. st keys: mouth, eyes, brow, blink, arms, lean, sweat, blanket, remote, glow, mouth_kind"""
    skin = hexc('#c98b5e'); st = dict(st); st['skin'] = skin
    breathe = math.sin(t * 2.2) * 0.012
    talk = st.get('mouth', 0)
    ctx.save(); ctx.rotate(math.radians(st.get('lean', 0)))
    if st.get('legs', True):
        ell(ctx, 0, 790, 230, 34); ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()
        for sx in (-1, 1):
            ctx.move_to(sx * 25, 540); ctx.line_to(sx * 150, 540); ctx.line_to(sx * 135, 760); ctx.line_to(sx * 45, 760); ctx.close_path(); fs(ctx, hexc('#3f5f8f'))
            ell(ctx, sx * 95, 775, 85, 26); fs(ctx, hexc('#7a4a2a'))
            ell(ctx, sx * 95, 765, 55, 16); fs(ctx, skin, 5)
    arms = dict(st.get('arms', {'l': (-15, 10), 'r': (15, -10)}))
    g = st.get('gesture', 'l' if st.get('remote') != 'l' else 'r')
    if g and talk > 0.05:
        a1, a2 = arms[g]; arms[g] = (a1 + (12 if g == 'l' else -12) * talk, a2 + 22 * talk * math.sin(t * 9))
    hands = {}
    def draw_arms():
        for side, sx in (('l', -165), ('r', 165)):
            a1, a2 = arms[side]
            (hx, hy), a = limb(ctx, (sx, 70), a1, 190, a2, 170, skin, 62)
            hands[side] = (hx, hy, a)
    if not st.get('arms_front'): draw_arms()
    # body (baniyan + belly)
    ctx.save(); ctx.scale(1, 1 + breathe)
    ctx.move_to(-150, 10); ctx.curve_to(-235, 120, -250, 330, -175, 470)
    ctx.line_to(175, 470); ctx.curve_to(250, 330, 235, 120, 150, 10); ctx.close_path(); fs(ctx, hexc('#f7f5ef'))
    ctx.move_to(-70, 10); ctx.curve_to(-60, 90, 60, 90, 70, 10); ctx.set_source_rgba(*skin); ctx.fill_preserve()
    ctx.set_source_rgba(*INK); ctx.set_line_width(px(ctx, 6)); ctx.stroke()
    ctx.move_to(-175, 470); ctx.line_to(175, 470); ctx.line_to(160, 560); ctx.line_to(-160, 560); ctx.close_path()
    fs(ctx, hexc('#3f5f8f'))
    for i in range(-3, 4):
        ctx.move_to(i * 48, 472); ctx.line_to(i * 46, 558); ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(10); ctx.stroke()
    ctx.restore()
    if st.get('arms_front'): draw_arms()
    rm = st.get('remote')
    if rm:
        hx, hy, a = hands[rm]
        remote(ctx, hx, hy - 20, 180 - a if a > 90 else -a * 0.3, 1.0, st.get('glow', 0))
    if st.get('blanket') is not None and st.get('blanket') is not False:
        by = st['blanket'] if not isinstance(st['blanket'], bool) else 120
        ctx.move_to(-360, by); ctx.curve_to(-200, by - 60, 200, by - 60, 360, by); ctx.line_to(380, 900); ctx.line_to(-380, 900); ctx.close_path()
        fs(ctx, hexc('#d9534f'))
        for i in range(5):
            ctx.move_to(-350, by + 70 + i * 90); ctx.line_to(350, by + 70 + i * 90)
            ctx.set_source_rgba(1, 1, 1, 0.3); ctx.set_line_width(14); ctx.stroke()
    # head
    shiver = st.get('shiver', 0) * math.sin(t * 70) * 6
    ctx.save(); ctx.translate(shiver, -10 + math.sin(t * 2.2) * 3 - talk * 8)
    nod = st.get('nod', 0) + talk * 4 * math.sin(t * 6.5); ctx.rotate(math.radians(nod))
    hy = -175
    ell(ctx, -150, hy + 10, 30, 42); fs(ctx, skin)
    ell(ctx, 150, hy + 10, 30, 42); fs(ctx, skin)
    ell(ctx, 0, hy, 150, 165); fs(ctx, skin)
    # bald shine + side hair
    ell(ctx, -40, hy - 120, 45, 18); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.fill()
    for sx in (-1, 1):
        ctx.move_to(sx * 150, hy - 10); ctx.curve_to(sx * 170, hy - 90, sx * 120, hy - 120, sx * 95, hy - 95)
        ctx.curve_to(sx * 115, hy - 60, sx * 125, hy - 30, sx * 135, hy + 20); ctx.close_path(); fs(ctx, hexc('#3a3330'), 6)
    # eyes + glasses
    for sx in (-1, 1):
        eye(ctx, sx * 58, hy - 15, 30, st, sx, t)
    ctx.set_source_rgba(*INK); ctx.set_line_width(px(ctx, 8))
    for sx in (-1, 1):
        rrect(ctx, sx * 58 - 50, hy - 55, 100, 78, 22); ctx.stroke()
    ctx.move_to(-8, hy - 20); ctx.line_to(8, hy - 20); ctx.stroke()
    b = BROWS[st.get('brow', 'neutral')]
    for sx in (-1, 1):
        brow(ctx, sx * 58, hy - 75 + (6 if b > 0 else 0), 80, b, sx, 16)
    # nose, mustache, mouth
    ell(ctx, 0, hy + 40, 26, 22); fs(ctx, hexc('#b8764c'), 6)
    mouth(ctx, 0, hy + 95, 90, st.get('mouth', 0), st.get('mouth_kind', 'talk'), st.get('mw', 1.0))
    ctx.move_to(0, hy + 60)
    ctx.curve_to(-40, hy + 50, -90, hy + 60, -100, hy + 92); ctx.curve_to(-60, hy + 80, -30, hy + 85, 0, hy + 76)
    ctx.curve_to(30, hy + 85, 60, hy + 80, 100, hy + 92); ctx.curve_to(90, hy + 60, 40, hy + 50, 0, hy + 60)
    fs(ctx, hexc('#2a2422'), 5)
    if st.get('blush'):
        for sx in (-1, 1): ell(ctx, sx * 95, hy + 55, 24, 12); ctx.set_source_rgba(0.9, 0.3, 0.3, 0.35); ctx.fill()
    if st.get('angry_vein'):
        vx, vy = 85, hy - 110
        ctx.set_source_rgba(*hexc('#d62828')); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ctx.move_to(vx + dx * 8, vy + dy * 8); ctx.curve_to(vx + dx * 14, vy + dy * 4, vx + dx * 22, vy + dy * 10, vx + dx * 24, vy + dy * 24); ctx.stroke()
    ctx.restore()
    ctx.restore()


def kid(ctx, t, st):
    skin = hexc('#d9a074'); st = dict(st); st['skin'] = skin
    breathe = math.sin(t * 2.8) * 0.015
    melt = st.get('melt', 0.0); talk = st.get('mouth', 0)
    ctx.save(); ctx.rotate(math.radians(st.get('lean', 0))); ctx.scale(1 + melt * 0.18, 1 - melt * 0.22)
    if st.get('legs', True):
        ell(ctx, 0, 600, 170, 28); ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()
        for sx in (-1, 1):
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for w_, c in ((44 + px(ctx, LW) * 2, INK), (44, skin)):
                ctx.move_to(sx * 55, 400); ctx.line_to(sx * 58, 560); ctx.set_source_rgba(*c); ctx.set_line_width(w_); ctx.stroke()
            rrect(ctx, sx * 58 - 45 + sx * 12, 555, 90, 45, 22); fs(ctx, hexc('#e63946'))
            ctx.rectangle(sx * 58 - 45 + sx * 12, 585, 90, 10); fs(ctx, (1, 1, 1, 1), 4)
    arms = dict(st.get('arms', {'l': (-12, 8), 'r': (12, -8)}))
    g = st.get('gesture', 'r')
    if g and talk > 0.05:
        a1, a2 = arms[g]; arms[g] = (a1 + (-10 if g == 'r' else 10) * talk, a2 + 20 * talk * math.sin(t * 10))
    hands = {}
    def draw_arms():
        for side, sx in (('l', -105), ('r', 105)):
            a1, a2 = arms[side]
            (hx, hy), a = limb(ctx, (sx, 50), a1, 135, a2, 120, skin, 44, sleeve=hexc('#ffc93c'))
            hands[side] = (hx, hy)
    if not st.get('arms_front'): draw_arms()
    ctx.save(); ctx.scale(1, 1 + breathe)
    ctx.move_to(-110, 10); ctx.curve_to(-140, 100, -140, 250, -120, 330); ctx.line_to(120, 330)
    ctx.curve_to(140, 250, 140, 100, 110, 10); ctx.close_path(); fs(ctx, hexc('#ffc93c'))
    ell(ctx, 0, 150, 34, 34); fs(ctx, hexc('#ff6b35'), 6)
    ctx.move_to(-122, 330); ctx.line_to(122, 330); ctx.line_to(118, 420); ctx.line_to(-118, 420); ctx.close_path(); fs(ctx, hexc('#2e86ab'))
    ctx.restore()
    if st.get('arms_front'): draw_arms()
    ctx.save(); ctx.translate(st.get('shiver', 0) * math.sin(t * 75) * 5, -8 + math.sin(t * 2.8) * 3 - talk * 7)
    ctx.rotate(math.radians(st.get('nod', 0) + talk * 4 * math.sin(t * 7)))
    hy = -165
    ell(ctx, -138, hy + 15, 26, 36); fs(ctx, skin); ell(ctx, 138, hy + 15, 26, 36); fs(ctx, skin)
    ell(ctx, 0, hy, 140, 150); fs(ctx, skin)
    # spiky hair
    ctx.move_to(-145, hy - 10)
    pts = [(-150, -110), (-110, -120), (-95, -175), (-50, -140), (-20, -195), (15, -145), (60, -185), (75, -130), (130, -150), (120, -95), (150, -60), (145, -10)]
    for qx, qy in pts: ctx.line_to(qx, hy + qy)
    ctx.curve_to(120, hy - 70, -60, hy - 90, -145, hy - 10); ctx.close_path(); fs(ctx, hexc('#2b2320'), 7)
    for sx in (-1, 1): eye(ctx, sx * 52, hy + 5, 38, st, sx, t)
    b = BROWS[st.get('brow', 'neutral')]
    for sx in (-1, 1): brow(ctx, sx * 52, hy - 55, 62, b, sx, 12)
    ell(ctx, 0, hy + 55, 14, 11); fs(ctx, hexc('#c4855c'), 5)
    mouth(ctx, 0, hy + 92, 80, st.get('mouth', 0), st.get('mouth_kind', 'talk'), st.get('mw', 1.0))
    if st.get('blush'):
        for sx in (-1, 1): ell(ctx, sx * 90, hy + 70, 22, 11); ctx.set_source_rgba(0.95, 0.35, 0.35, 0.4); ctx.fill()
    if st.get('hand_mouth'):
        ell(ctx, 75, hy + 85, 34, 30); fs(ctx, skin)
    ctx.restore(); ctx.restore()


# ------------------------------------------------------------------ fx
def sweat(ctx, x, y, t, n=3, seed=1, scale=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t * 0.9 + rnd.random()) % 1.0
        sx_ = x + rnd.uniform(-120, 120) * scale; sy_ = y + rnd.uniform(-60, 40) * scale + ph * 160 * scale
        a = 1 - ph
        ctx.save(); ctx.translate(sx_, sy_); ctx.scale(scale, scale)
        ctx.move_to(0, -26); ctx.curve_to(16, 0, 16, 18, 0, 18); ctx.curve_to(-16, 18, -16, 0, 0, -26)
        ctx.set_source_rgba(0.55, 0.85, 1, a); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], a); ctx.set_line_width(5); ctx.stroke()
        ctx.restore()


def rays(ctx, x, y, t, col=(1, 0.85, 0.3), n=14, r=1400, a=0.35):
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.35)
    for i in range(n):
        ang = i * 2 * math.pi / n
        ctx.move_to(0, 0); ctx.arc(0, 0, r, ang, ang + math.pi / n); ctx.close_path()
    ctx.set_source_rgba(*col, a); ctx.fill(); ctx.restore()


def snow(ctx, t, seed=3, n=60, area=(0, 0, W, H)):
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.uniform(area[0], area[2]); sp = rnd.uniform(80, 220); r = rnd.uniform(5, 13)
        y = (rnd.uniform(0, area[3]) + t * sp) % area[3] + area[1]
        x = x0 + math.sin(t * 1.5 + i) * 25
        ell(ctx, x, y, r, r); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()


def zzz(ctx, x, y, t):
    for i in range(3):
        ph = (t * 0.6 + i / 3) % 1
        ctx.save(); ctx.translate(x + ph * 120, y - ph * 220); ctx.scale(0.6 + ph, 0.6 + ph)
        txt(ctx, 'Z', 0, 0, 60, (1, 1, 1, 1 - ph), stroke=8)
        ctx.restore()


def txt(ctx, s, x, y, size, col=(1, 1, 1, 1), stroke=14, font='Montserrat', align='c', scol=INK, weight=cairo.FONT_WEIGHT_BOLD):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight); ctx.set_font_size(size)
    xb, yb, w, h, xa, ya = ctx.text_extents(s)
    ox = {'c': -w / 2 - xb, 'l': -xb, 'r': -w - xb}[align]
    ctx.move_to(x + ox, y + h / 2); ctx.text_path(s)
    if stroke:
        ctx.set_source_rgba(*scol[:3], col[3] if len(col) > 3 else 1); ctx.set_line_width(stroke)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*col); ctx.fill()
    return w


def text_w(ctx, s, size, font='Montserrat'):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    return ctx.text_extents(s)[4]


def caption(ctx, cap, prog, y=1360, size=68):
    """Word-by-word caption. Words in CAPS (len>1) or digits are yellow. prog 0..1 within the line."""
    allw = cap.split(); N = len(allw)
    cur_i = min(N - 1, int(prog * N * 1.08))
    # rolling chunks of <= 5 words so a long line never covers the frame
    chunks, st = [], 0
    while st < N:
        en = min(N, st + 5)
        for k in range(st + 2, en):
            if allw[k - 1][-1] in '.!?,': en = k; break
        chunks.append((st, en)); st = en
    c0, c1 = next(c for c in chunks if c[0] <= cur_i < c[1])
    words = allw[c0:c1]; n = len(words)
    prog = (prog * N * 1.08 - c0) / (n * 1.08)
    shown = min(n, int(prog * n * 1.08) + 1)
    lines, cur, cw = [], [], 0
    sp = text_w(ctx, ' ', size) + 12
    for i, w in enumerate(words):
        ww = text_w(ctx, w, size)
        if cur and cw + sp + ww > 900: lines.append(cur); cur, cw = [], 0
        cur.append((i, w, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    lines.append(cur)
    for li, ln in enumerate(lines):
        tot = sum(x[2] for x in ln) + sp * (len(ln) - 1)
        x = W / 2 - tot / 2; yy = y + li * size * 1.25
        for i, w, ww in ln:
            if i < shown:
                core = w.strip('.,!?')
                hot = (core.isupper() and len(core) > 1) or any(ch.isdigit() for ch in core)
                pop = back_out(min(1, (prog * n * 1.08 - i) * 3)) if i == shown - 1 else 1
                ctx.save(); ctx.translate(x + ww / 2, yy); ctx.scale(pop, pop)
                txt(ctx, w, 0, 0, size, hexc('#ffd23f') if hot else (1, 1, 1, 1), stroke=16)
                ctx.restore()
            x += ww + sp


def vignette(ctx, a=0.5, col=(0, 0, 0)):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(1, *col, a)
    ctx.set_source(g); ctx.paint()


# ------------------------------------------------------------------ audio helpers
def envelope(path, fps=FPS):
    import soundfile as sf
    s, sr = sf.read(path)
    if s.ndim > 1: s = s.mean(1)
    hop = sr // fps; n = len(s) // hop + 1
    e = np.array([np.sqrt(np.mean(s[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    z = np.array([np.mean(np.abs(np.diff(np.sign(s[i * hop:(i + 1) * hop])))) if len(s[i * hop:(i + 1) * hop]) > 2 else 0 for i in range(n)])
    e = np.nan_to_num(e); z = np.nan_to_num(z)
    z = np.clip(z / (np.percentile(z, 90) + 1e-6), 0, 1)
    e = e / (np.percentile(e, 95) + 1e-6)
    e = np.clip((e - 0.18) / 0.75, 0, 1)
    # smooth a bit, keep snappy
    out = e.copy()
    for i in range(1, len(e)): out[i] = max(e[i], out[i - 1] * 0.55)
    return out, len(s) / sr, 0.75 + 0.5 * z


class Encoder:
    def __init__(self, path):
        self.tmp = path[:-4] + '.part.mp4'; self.path = path
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                                   '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', self.tmp],
                                  stdin=subprocess.PIPE)

    def write(self, surf):
        surf.flush(); self.p.stdin.write(bytes(surf.get_data()))

    def close(self):
        self.p.stdin.close(); rc = self.p.wait()
        if rc == 0: os.replace(self.tmp, self.path)
        return rc
