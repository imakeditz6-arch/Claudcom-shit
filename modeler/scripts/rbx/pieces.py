"""Building pieces. In a wall frame the front is y=0 and looks at -y; x = 0 is the middle, z = 0 the floor."""
import math
import numpy as np
from bk import Kit, A, unit
W_, CR = 'paint:white', 'paint:cream'
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def arched(w, h, rise=None, n=12):
    """opening with a round top; h = full height"""
    rise = w / 2 if rise is None else rise; R = (w * w / 4 + rise * rise) / (2 * rise); a = math.asin(min(1, w / 2 / R)); a = math.pi - a if rise > w / 2 else a; return [(-w / 2, 0), (w / 2, 0)] + [(R * math.sin(a - 2 * a * i / n), h - R + R * math.cos(a - 2 * a * i / n)) for i in range(n + 1)]
def cords(p, q, sag, n=12): p, q = A(p, float), A(q, float); return [p + (q - p) * t - A([0, 0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n + 1)]
CASE = [(-.016, -.06), (-.016, .09), (.05, .13), (.24, .13), (.29, .20), (.36, .20), (.39, .15), (.39, -.06)]
CROWN = [(-.05, 0), (.10, 0), (.14, .10), (.20, .16), (.34, .24), (.44, .30), (.48, .40), (.60, .42), (.60, .62), (-.05, .62)]
STONEC = [(-.05, 0), (.16, 0), (.20, .08), (.20, .20), (.38, .34), (.46, .50), (.62, .52), (.64, .60), (.64, .80), (.58, .86), (-.05, .86)]
scale = lambda P, k, q=None: [(x * k, y * (q or k)) for x, y in P]


# -------------------------------------------------------------------- walls and openings
class Op:
    def __init__(s, x, z, hole, draw): s.x, s.z, s.hole, s.draw = x, z, hole, draw
def siding(b, L, H, col, skip=(), gable=0, e=.56):
    """wooden boards over a wall; skip = list of (x0, z0, x1, z1)"""
    n = round((H + gable) / e); e = (H + gable) / n; m = f'paint:{col}' if ':' not in col else col
    for i in range(n):
        z = i * e; hw = L / 2 if z + e * .5 <= H or not gable else L / 2 * (1 - (z + e * .5 - H) / gable); S = [(-hw, hw)]
        for x0, z0, x1, z1 in skip:
            if z + e > z0 and z < z1: S = [q for a, c in S for q in ((a, min(c, x0)), (max(a, x1), c)) if q[1] - q[0] > .06]
        for a, c in S: tl = lambda v, zz: v if not gable or zz <= H else math.copysign(min(abs(v), L / 2 * (1 - (zz - H) / gable)), v); b.add(m, [(tl(a, z), -.13, z), (tl(c, z), -.13, z), (tl(c, z + e), -.035, z + e), (tl(a, z + e), -.035, z + e), (tl(a, z), 0, z), (tl(c, z), 0, z)], [(0, 1, 2, 3), (4, 5, 1, 0)], [(0, -1, .1)] * 4 + [(0, -.4, -1)] * 2)
def wall(b, L, H, mat, ops=(), t=.7, inn='plaster_room', gable=0, side=None, skin=None):
    o = rect(-L / 2, 0, L / 2, H) if not gable else [(-L / 2, 0), (L / 2, 0), (L / 2, H), (0, H + gable), (-L / 2, H)]
    b.plate(o, t, mat, [[(x + q.x, z + q.z) for x, z in q.hole] for q in ops], side, inn)
    if skin: siding(b, L, H, skin, [(q.x + min(p[0] for p in q.hole) - .1, q.z + min(p[1] for p in q.hole) - .1, q.x + max(p[0] for p in q.hole) + .1, q.z + max(p[1] for p in q.hole) + .1) for q in ops], gable)
    for q in ops:
        with b.at(q.x, 0, q.z): q.draw(b)
def four(b, w, d, H, mat, front=(), back=(), left=(), right=(), t=.7, gx=0, gy=0, inn='plaster_room', skin=None):
    """four walls of a house. gx: gable height on the left and right walls, gy: gable height on front and back"""
    with b.at(0, -d / 2, 0): wall(b, w, H, mat, front, t, inn, gy, None, skin)
    with b.at(0, d / 2, 0, rz=180): wall(b, w, H, mat, back, t, inn, gy, None, skin)
    with b.at(-w / 2 - .03, 0, 0, rz=-90): wall(b, d - .06, H, mat, left, t, inn, gx, None, skin)
    with b.at(w / 2 + .03, 0, 0, rz=90): wall(b, d - .06, H, mat, right, t, inn, gx, None, skin)
def pane(b, w, h, y, mat='glass', x=0, z=0): b.add(mat, [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)] + [(x - w / 2, y + .05, z), (x + w / 2, y + .05, z), (x + w / 2, y + .05, z + h), (x - w / 2, y + .05, z + h)], [(0, 1, 2, 3), (7, 6, 5, 4)], [(0, -1, 0)] * 4 + [(0, 1, 0)] * 4)
def curtain(b, w, h, y, col, open_=.55, z=0, tie=True):
    for s in (-1, 1):
        def f(u, v, s=s): e = open_ * (1 - (.42 * math.exp(-((v - .42) / .22) ** 2) if tie else 0)); X = w / 2 - u * (w / 2) * (1 - open_ + (open_ - e) * -1 + .10) ; return (s * X, y + .10 * math.sin(u * 22 + s) * (.5 + .5 * v), z + v * h)
        b.sheet(f, 12, 6, col, both=False, look=(0, -1, 0))
def sash(b, w, h, col, nx=2, nz=2, y=.20, bar=.09, f=.17, mid=False, glass=True, mat=None):
    """window leaf: frame, bars and glass"""
    m = mat or col; b.box(-w / 2 + f / 2, y + .1, 0, f, .22, h, m); b.box(w / 2 - f / 2, y + .1, 0, f, .22, h, m); b.box(0, y + .1, 0, w - 2 * f, .22, f, m); b.box(0, y + .1, h - f, w - 2 * f, .22, f, m)
    for i in range(1, nx): b.box(-w / 2 + w * i / nx, y + .1, f, bar, .14, h - 2 * f, m, .025)
    for i in range(1, nz): b.box(0, y + .1 - (.06 if mid and i * 2 == nz else 0), h * i / nz - bar / 2, w - 2 * f, .14 if not (mid and i * 2 == nz) else .24, bar * (1.7 if mid and i * 2 == nz else 1), m, .025)
    if glass: pane(b, w - f, h - f, y + .13, z=f / 2)
def shutter(b, x, w, h, col, z=0):
    with b.at(x, -.02, z):
        [b.box(s * (w / 2 - .11), -.10, 0, .22, .2, h, col) for s in (-1, 1)]; [b.box(0, -.10, q, w - .4, .18, .22, col) for q in (0, h / 2 - .11, h - .22)]; n = max(3, int(h / 2 / .30))
        for k in (0, 1):
            for i in range(n):
                with b.at(0, -.08, .22 + k * (h / 2 - .11) + (i + .5) * (h / 2 - .33) / n, rx=-38): b.box(0, 0, -.03, w - .4, .26, .06, col, .02)
def win(x, z, w, h, col=W_, nx=2, nz=2, cur=None, lit=False, dark=False, sill='stone_white', top=None, shut=None, box=None, round_=False, case=True, mid=True, rise=None, casek=1.0, sashc=None, topm=None, open_=.55):
    """window. top: None, 'stone', 'hood', 'brick:<texture>'; shut: shutter colour; box: flower list"""
    hole = rect(-w / 2, 0, w / 2, h) if not round_ else arched(w, h, rise)
    def draw(b):
        sc = sashc or col; H = h if not round_ else h - (w / 2 if rise is None else rise)
        if case: P = [(px, 0, pz) for px, pz in hole]; b.sweep(scale(CASE, casek, 1), P, (0, -1, 0), col, closed=True) if round_ or not sill else b.sweep(scale(CASE, casek, 1), [P[1], P[2], P[3], P[0]], (0, -1, 0), col)
        sash(b, w, H, sc, nx, nz, mid=mid and not round_)
        if round_:
            P = [(px, .30, pz) for px, pz in hole[2:]]; b.sweep([(-.17, -.1), (-.17, .12), (0, .12), (0, -.1)], P, (0, -1, 0), sc); R = w / 2; q = [(px, pz) for px, pz in hole[2:]]; b.add('glass', [(px, .33, pz) for px, pz in q], [tuple(range(len(q)))], [(0, -1, 0)] * len(q))
            for i in range(1, nx + 1): a = math.pi * i / (nx + 1); (b.beam((0, .30, H), (math.cos(a) * R * .97, .30, H + math.sin(a) * (h - H) * .97), .09, .12, sc, .02, up=(0, 1, 0)))
        if sill: b.box(0, -.16, -.228, w + 1.05 * casek, .85, .26, sill, .06); b.box(0, -.05, -.40, w + .7, .4, .16, sill, .04)
        if top == 'stone': b.box(0, -.06, h + .02, w + 1.1, .40, .62, topm or 'stone_white', .06); b.box(0, -.16, h - .02, .56, .42, .78, topm or 'stone_white', .07)
        if top == 'hood':
            b.sweep(scale(CROWN, .85), [(-w / 2 - .45, .1, h + .36), (-w / 2 - .45, -.12, h + .36), (w / 2 + .45, -.12, h + .36), (w / 2 + .45, .1, h + .36)][::1], (0, 0, 1), topm or col); b.box(0, 0, h + .34, w + .9, .3, .55, topm or col)
            for s in (-1, 1): b.box(s * (w / 2 + .22), -.20, h - .02, .26, .34, .42, topm or col, .06)
        if top and top.startswith('fan'):       # stones or bricks that stand around an arch
            m = topm or 'stone_white'; n = 9; P = hole[2:]; c = A([0, h - w / 2 if rise is None else h - (w * w / 4 + rise * rise) / (2 * rise)]); a0, a1 = [math.atan2(P[i][1] - c[1], P[i][0] - c[0]) for i in (0, -1)]; R = math.dist(P[0], c) + .06
            for i in range(n): u, v = a0 + (a1 - a0) * (i + .06) / n, a0 + (a1 - a0) * (i + .94) / n; k = .74 if i != n // 2 else 1.0; b.M.append(b.M[-1] @ np.array([[1, 0, 0, 0], [0, 1, 0, -.12 - (.08 if i == n // 2 else 0)], [0, 0, 1, 0], [0, 0, 0, 1.]])); b.soft([(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for r, t in ((R, u), (R + k, u), (R + k, v), (R, v))], .3, m); b.M.pop()
        if shut: [shutter(b, s * (w / 2 + .42 * casek + w * .27), w * .52, h, shut) for s in (-1, 1)]
        if cur: curtain(b, w - .2, H - .15, .72, cur, open_, .08); b.tube([(-w / 2, .72, H - .06), (w / 2, .72, H - .06)], .05, 'metal:brass', 6)
        if lit: pane(b, w + .1, h + (.05 if not round_ else -.2), 1.0 if cur else .62, 'glow')
        elif dark: pane(b, w + .2, h + .1, 1.1, 'paint:slate', z=-.05)
        if box:
            with b.at(0, -.62, -.62): flowerbox(b, w + .5, box)
    return Op(x, z, hole, draw)
def panel(b, x, z, w, h, col, y=0):
    """raised door panel"""
    P = [(x - w / 2, y, z), (x - w / 2, y, z + h), (x + w / 2, y, z + h), (x + w / 2, y, z)]; b.sweep([(0, 0), (0, .02), (-.05, .06), (-.10, -.05), (-.10, -.08), (0, -.08)], P, (0, -1, 0), col, closed=True); b.box(x, y + .07, z + .10, w - .2, .10, h - .2, col, .03) if min(w, h) > .4 else None; b.box(x, y - .005, z + .22, w - .44, .11, h - .44, col, .045) if min(w, h) > .6 else None
def knob(b, x, z, y=0, mat='metal:brass', kind='knob'):
    if kind == 'bar': b.tube([(x, y - .02, z - .7), (x, y - .26, z - .7), (x, y - .26, z + .7), (x, y - .02, z + .7)], .06, mat, 8); return
    with b.at(x, y, z, rx=90): b.lathe([(0, 0), (.16, 0), (.16, .03), (.05, .06), (.05, .16), (.13, .22), (.15, .30), (.10, .37), (0, .38)], mat, n=14)
def oneof(v, L, what='name'):
    if v not in L: raise ValueError(f'"{v}" is not a {what}. Use one of: ' + ' '.join(map(str, L)))
def leaf(b, w, h, col, style='panel', side=1, inn=None, glassm='glass'):
    """door leaf, hinge on the left (side=1) or right; stands from 0 to w"""
    y = -.02; t = .26; x = side * w / 2; f = .42
    if style == 'panel' or style == 'half':
        b.box(x - w / 2 + f / 2, y + t / 2, 0, f, t, h, col); b.box(x + w / 2 - f / 2, y + t / 2, 0, f, t, h, col); R = [0, h * .30, h * .62, h] if style == 'panel' else [0, h * .42, h]; [b.box(x, y + t / 2, max(0, min(h - f, z - f / 2 if 0 < z < h else z)), w - 2 * f, t, f, col) for z in R]
        for i in range(len(R) - 1):
            z0 = R[i] + (f if i == 0 else f / 2); z1 = R[i + 1] - (f if i == len(R) - 2 else f / 2)
            if style == 'half' and i == 1: pw = w - 2 * f; pane(b, pw, z1 - z0, y + .12, glassm, x, z0); [b.box(x, y + t / 2, z0 + (z1 - z0) * q / 3 - .05, pw, .16, .10, col, .025) for q in (1, 2)]; b.box(x, y + t / 2, z0, .10, .16, z1 - z0, col, .025); continue
            cw = (w - 2 * f - .3) / 2; [panel(b, x + s * (cw / 2 + .15), z0, cw, z1 - z0, col, y + .10) for s in (-1, 1)]; b.box(x, y + t / 2, z0, .3, t, z1 - z0, col); b.box(x, y + .20, z0, w - 2 * f, .08, z1 - z0, col, .01)
    elif style == 'shop':
        f = .34; b.box(x - w / 2 + f / 2, y + t / 2, 0, f, t, h, col); b.box(x + w / 2 - f / 2, y + t / 2, 0, f, t, h, col); b.box(x, y + t / 2, 0, w - 2 * f, t, 1.5, col); panel(b, x, .25, w - 2 * f - .3, 1.05, col, y + .02); b.box(x, y + t / 2, h - f, w - 2 * f, t, f, col); pane(b, w - 2 * f, h - f - 1.5, y + .12, glassm, x, 1.5); b.box(x, y + t / 2, 1.5 + (h - f - 1.5) * .66, w - 2 * f, .16, .12, col, .03)
    elif style == 'lattice':        # wooden sliding door with paper
        f = .3; b.box(x - w / 2 + f / 2, y + t / 2, 0, f, t, h, col); b.box(x + w / 2 - f / 2, y + t / 2, 0, f, t, h, col); [b.box(x, y + t / 2, z, w - 2 * f, t, f, col) for z in (0, h * .28, h - f)]; b.box(x, y + .16, f, w - 2 * f, .1, h * .28 - f, col, .02); n = 9; [b.box(x - w / 2 + f + (w - 2 * f) * (i + .5) / n, y + .08, h * .28 + f, .11, .12, h * .72 - 2 * f, col, .025) for i in range(n)]; pane(b, w - 2 * f, h * .72 - 2 * f, y + .20, 'glow', x, h * .28 + f)
    elif style == 'plank':
        n = 5; [b.box(x - w / 2 + (i + .5) * w / n, y + t / 2, 0, w / n - .03, t, h, col, .05) for i in range(n)]; [b.beam((x - w / 2 + .1, y - .06, z), (x + w / 2 - .1, y - .06, z), .1, .22, 'metal:iron', .02, up=(0, 0, 1)) for z in (h * .16, h * .82)]
    elif style == 'glass':          # cafe door: slim frame all around, high glass, long handle
        f = .36; [b.box(x + q * (w / 2 - f / 2), y + t / 2, 0, f, t, h, col) for q in (-1, 1)]; [b.box(x, y + t / 2, z, w - 2 * f, t, hh, col) for z, hh in ((0, .75), (h - f, f), (h * .62, .16))]; pane(b, w - 2 * f, h - f - .75, y + .12, glassm, x, .75)
    else: oneof(style, ('panel', 'half', 'glass', 'shop', 'plank', 'lattice'), 'door style')
    if style != 'lattice': knob(b, x + side * (w / 2 - .24), h * .44 if style not in ('shop', 'glass') else h * .46, y, kind='bar' if style in ('shop', 'glass') else 'knob')
N_ = [0]
def door(x, w=4.2, h=7.7, col='paint:navy', frame=W_, style='panel', side=1, transom=0, open_=0, double=False, sill='stone', top=None, case=True, z=0, back=None, topm=None, round_=False, num=None):
    """door hole with frame; every leaf is its own part with the pivot on the hinge"""
    H = h + (transom + .18 if transom else 0); hole = rect(-w / 2, 0, w / 2, H) if not round_ else arched(w, H)
    def draw(b):
        P = [(px, 0, pz) for px, pz in hole]
        if case: b.sweep(CASE, [P[1], P[2], P[3], P[0]] if not round_ else [P[1]] + P[2:] + [P[0]], (0, -1, 0), frame); b.sweep([(-.14, -.55), (-.14, .02), (0, .02), (0, -.55)], [P[1], P[2], P[3], P[0]] if not round_ else [P[1]] + P[2:] + [P[0]], (0, -1, 0), frame)
        b.box(0, .1, -.02, w + .3, .9, .14, sill, .04); g = .14 if case else 0; L = w - 2 * g; hh = h - g - .12; N_[0] += 1; k = N_[0]
        if round_: hh = H - w / 2 - .1
        for i, s in enumerate((1, -1) if double else (side,)):
            lw = L / 2 if double else L
            with b.at(-s * L / 2, .16, .12, rz=-s * (open_ if not isinstance(open_, tuple) else open_[i]), part=f'Door{k}' + ('LR'[i] if double else '')): leaf(b, lw - .02, hh, col, style, s)
        if transom:
            with b.at(0, 0, h + .02): b.box(0, .3, -.05, L, .5, .2, frame); sz = transom; sash(b, L, sz, frame, 4 if double else 3, 1, y=.16, f=.10)
        if round_:
            q = [(px * .97, pz) for px, pz in hole[2:]]; b.box(0, .3, hh + .12, L, .3, .16, frame); b.add('glass', [(px, .30, pz) for px, pz in q], [tuple(range(len(q)))], [(0, -1, 0)] * len(q)); [b.beam((0, .28, hh + .2), (math.cos(a) * w * .46, .28, H - w / 2 + math.sin(a) * w * .46), .1, .12, frame, .02, up=(0, 1, 0)) for a in [math.pi * i / 5 for i in range(1, 5)]]
        if back: pane(b, w + .2, H + .1, 1.0, back)
        if top == 'hood':
            b.sweep(CROWN, [(-w / 2 - .5, .1, H + .75), (-w / 2 - .5, -.2, H + .75), (w / 2 + .5, -.2, H + .75), (w / 2 + .5, .1, H + .75)], (0, 0, 1), topm or frame); b.box(0, 0, H + .3, w + 1.0, .36, .55, topm or frame)
        if num: b.text(num, w / 2 + 1.0, -.02, h * .66, .55, 'metal:brass', .08, 'FredokaOne')
    return Op(x, z, hole, draw)


# -------------------------------------------------------------------- roofs
def tiles(b, o, ex, es, L, H, kind, col, clip=None, exp=None, wid=None):
    """overlapping roof pieces. o = lower left corner, ex = along the edge, es = up the slope"""
    oneof(kind, ('shingle', 'kawara'), 'roof kind')
    o, ex, es = A(o, float), unit(ex), unit(es); n = unit(np.cross(ex, es)); n = n if n[2] > 0 else -n; lim = clip or (lambda v: (0, L)); r = b.r
    if kind == 'kawara':
        w0, e0 = wid or 1.02, exp or 1.05; nr = max(1, round(H / e0)); e0 = H / nr; nc = max(1, round(L / w0)); w0 = L / nc; us = np.linspace(0, 1, 7); prof = .17 * (.5 + .5 * np.cos(2 * np.pi * (us - .82))) ** 1.7 + .02
        for j in range(nr):
            v0, v1 = j * e0 - .10, min((j + 1) * e0 + .16, H); a, c = lim(j * e0), lim(min((j + 1) * e0, H))
            for i in range(nc):
                u = (i + us) * w0
                if u[-1] < min(a[0], c[0]) + .05 or u[0] > max(a[1], c[1]) - .05: continue
                lo, hi = np.clip(u, *a), np.clip(u, *c); q = r.uniform(-.012, .02); P0 = [o + ex * x + es * v0 + n * (.17 + p + q) for x, p in zip(lo, prof)]; P1 = [o + ex * x + es * v1 + n * (.03 + p) for x, p in zip(hi, prof)]; P2 = [p - n * .15 for p in P0]; sl = np.gradient(prof, us * w0); N = [unit(n - ex * s) for s in sl]; m = len(us)
                flip = np.dot(np.cross(ex, es), n) < 0; F = [(k, k + 1, m + k + 1, m + k) for k in range(m - 1)]; F2 = [(2 * m + k, 2 * m + k + 1, 3 * m + k + 1, 3 * m + k) for k in range(m - 1)]; UV = [(t, 1) for t in us] + [(t, 0) for t in us] + [(t, .92) for t in us] + [(t, 1) for t in us]; UV = [(x, 1 - y) for x, y in UV]
                b.add(f'roof:{col}', P0 + P1 + P2 + P0, F if not flip else [f[::-1] for f in F], N + N + [-es + n * .3] * (2 * m), UV, fit=False); b.add(f'roof:{col}', P2 + P0, [(k, k + 1, m + k + 1, m + k) if not flip else (m + k, m + k + 1, k + 1, k) for k in range(m - 1)], [-es + n * .25] * (2 * m), [(t, 0) for t in us] + [(t, .2) for t in us], fit=False)
    else:
        e0 = exp or .82; nr = max(1, round(H / e0)); e0 = H / nr
        for j in range(nr):
            v0, v1 = j * e0 - .08, min((j + 1) * e0 + .12, H); a, c = lim(j * e0), lim(min((j + 1) * e0, H)); x = min(a[0], c[0]) - r.uniform(0, .8)
            while x < max(a[1], c[1]) - .02:
                w = (wid or 1.05) * r.uniform(.72, 1.25); x0, x1 = x + .015, x + w - .015; x += w; l0, l1 = np.clip([x0, x1], *a); u0, u1 = np.clip([x0, x1], *c)
                if l1 - l0 < .04 and u1 - u0 < .04: continue
                q = r.uniform(-.015, .03); d = r.uniform(-.05, .05); t = .15 + q; P = [o + ex * l0 + es * (v0 + d) + n * t, o + ex * l1 + es * (v0 + d) + n * (t + r.uniform(-.015, .015)), o + ex * u1 + es * v1 + n * .03, o + ex * u0 + es * v1 + n * .03]; D = [P[0] - n * .13, P[1] - n * .13]; F = [(0, 1, 2, 3)]; N = [n] * 4; UV = [(0, 0), (1, 0), (1, 1), (0, 1)]; V = list(P)
                for ids, nn in (((D[0], D[1], P[1], P[0]), -es), ((D[1], P[2], P[1]), ex), ((D[0], P[0], P[3]), -ex)): k = len(V); V += ids; F.append(tuple(range(k, k + len(ids)))); N += [unit(nn + n * .2)] * len(ids); UV += [(.1, 0), (.9, 0), (.9, .25), (.1, .25)][:len(ids)]
                b.add(f'roof:{col}', V, F if np.dot(np.cross(ex, es), n) > 0 else [f[::-1] for f in F], N, UV, fit=False)
def ridge(b, p, q, kind, col, r=.34, ends=True):
    """caps on the ridge"""
    p, q = A(p, float), A(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; n = max(1, round(L / 1.25)); side = unit(np.cross(d, (0, 0, 1))); up = np.cross(side, d); th = np.linspace(-.15, math.pi + .15, 9)
    for i in range(n):
        a, c = p + d * (L * i / n - .06), p + d * (L * (i + 1) / n + .08); P, N, UV = [], [], []
        for e, rr in ((a, r * 1.10), (c, r * .96)): P += [e + side * math.cos(t) * rr + up * math.sin(t) * rr for t in th]; N += [side * math.cos(t) + up * math.sin(t) for t in th]; UV += [(t / math.pi * .9 + .05, 0 if e is a else 1) for t in th]
        m = len(th); F = [(k, m + k, m + k + 1, k + 1) for k in range(m - 1)]; b.solid(f'roof:{col}', P, F, N, [(np.clip(x, 0, 1), y) for x, y in UV], fit=False)
        P = [a + side * math.cos(t) * r * 1.10 + up * math.sin(t) * r * 1.10 for t in th]; P = P + [a + side * math.cos(t) * r * .8 + up * math.sin(t) * r * .8 for t in th]; F = [(k, k + 1, m + k + 1, m + k) for k in range(m - 1)]; F = F if np.dot(np.cross(P[1] - P[0], P[m] - P[0]), -d) > 0 else [f[::-1] for f in F]; b.add(f'roof:{col}', P, F, [-d] * (2 * m), None)
    if ends:
        for e, s in ((p, -1), (q, 1)): c = e + d * s * .02; P = [c + side * math.cos(t) * r * 1.02 + up * math.sin(t) * r * 1.02 for t in th]; f = tuple(range(len(th))); f = f if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), d * s) > 0 else f[::-1]; b.add(f'roof:{col}', P, [f], [d * s] * len(P))
def gutter(b, p, q, mat='paint:white', down=()):
    """half round gutter from p to q with down pipes (list of 0..1, ground height)"""
    p, q = A(p, float), A(q, float); d = unit(q - p); out = np.cross(d, (0, 0, 1)); G = [(.17 * math.cos(t), .17 * math.sin(t)) for t in np.linspace(0, -math.pi, 7)]; G += [(.13 * math.cos(t), .13 * math.sin(t)) for t in np.linspace(-math.pi, 0, 7)]; b.sweep(G, [p, q], (0, 0, 1), mat, sharp=40)
    for t, z in down: a = p + (q - p) * t; b.tube([a - (0, 0, .1), a - (0, 0, .5), a - (0, 0, .7), (a[0], a[1], z)], .13, mat, 8)
def gable(b, L, D, z, rise, ov=1.2, kind='shingle', col='slate', trim=W_, soffit=None, eave=None, cap=.34, gut=True, rafters=False, th=.34, sidesw=(1, 1)):
    """roof with the ridge along x over a house L wide and D deep"""
    k = D / 2; sl = math.hypot(k, rise); c, s = k / sl, rise / sl; e = ov if eave is None else eave; W = L + 2 * ov; T = sl + e; so = soffit or trim
    for q in (-1, 1):
        if not sidesw[0 if q < 0 else 1]: continue
        o = A([-W / 2, q * (k + e * c), z - e * s]); es = A([0, -q * c, s]); n = A([0, q * s, c]); m = o + A([W / 2, 0, 0]) + es * T / 2 + n * th / 2; b.beam(m - A([W / 2 - .06, 0, 0]), m + A([W / 2 - .06, 0, 0]), T - .06, th, so, .04, up=n); tiles(b, o + n * (th - .02) + (0, 0, 0), (1, 0, 0), es, W, T, kind, col)
        b.beam(o + A([.05, 0, 0]) + n * .02 - es * .06, o + A([W - .05, 0, 0]) + n * .02 - es * .06, .16, .62, trim, .04)
        for x in (-W / 2, W / 2): b.beam(o * (0, 1, 1) + A([x, 0, 0]) + n * (th / 2 - .10), o * (0, 1, 1) + A([x, 0, 0]) + es * T + n * (th / 2 - .10), .20, .74, trim, .05, up=n)
        if gut: gutter(b, o + A([.1, q * .22, .12]), o + A([W - .1, q * .22, .12]), trim)
        if rafters:
            for i in range(int(W / 1.5) + 1): x = -W / 2 + .5 + i * (W - 1) / int(W / 1.5); b.beam(A([x, *o[1:]]) - n * .16 + es * .05, A([x, *o[1:]]) - n * .16 + es * (e + .2), .22, .30, so, .03, up=n)
    if sidesw == (1, 1): ridge(b, (-W / 2 - .05, 0, z + rise + th * .9 + .02), (W / 2 + .05, 0, z + rise + th * .9 + .02), kind, col, cap)
def hip(b, L, D, z, rise, ov=1.2, kind='shingle', col='slate', trim=W_, cap=.30, gut=True, th=.3, brackets=0):
    """roof with four sides"""
    X, Y = L / 2 + ov, D / 2 + ov; k = min(X, Y); rx, ry = X - k, Y - k; R = rise * (k / (min(L, D) / 2)); z0 = z - R * ov / k * 1.0; top = z0 + R + th
    b.sweep([(-ov - .1, -.28), (.02, -.28), (.02, .30), (-.2, .34), (-ov - .1, .1)], [(-X, -Y, z0), (X, -Y, z0), (X, Y, z0), (-X, Y, z0)], (0, 0, 1), trim, closed=True); b.box(0, 0, z0 - .22, 2 * X - .4, 2 * Y - .4, .3, trim)
    for a, (hw, dep, rl) in ((0, (X, Y, rx)), (180, (X, Y, rx)), (90, (Y, X, ry)), (-90, (Y, X, ry))):
        with b.at(0, 0, 0, rz=a): sl = math.hypot(k, R); es = A([0, k / sl, R / sl]); o = A([-hw, -dep, z0 + th * .55]); tiles(b, o + unit((0, -R, k)) * .02, (1, 0, 0), es, 2 * hw, sl, kind, col, lambda v, hw=hw, rl=rl, sl=sl: ((hw - rl) * v / sl, 2 * hw - (hw - rl) * v / sl)); P = [(-hw, -dep, z0 + th * .5), (hw, -dep, z0 + th * .5), (rl, -dep + k, z0 + R + th * .5), (-rl, -dep + k, z0 + R + th * .5)]; P = P if rl > .01 else P[:3]; b.add(f'roof:{col}:0', P, [tuple(range(len(P)))], [unit((0, -R, k))] * len(P)); gutter(b, (-hw + .1, -dep - .14, z0 + .22), (hw - .1, -dep - .14, z0 + .22), trim) if gut else None
    for sx in (-1, 1):
        for sy in (-1, 1): ridge(b, (sx * X, sy * Y, z0 + th * .75), (sx * rx, sy * ry, top - .02), kind, col, cap, True)
    if rx > .3: ridge(b, (-rx - .1, 0, top + .05), (rx + .1, 0, top + .05), kind, col, cap * 1.15)
    elif ry > .3: ridge(b, (0, -ry - .1, top + .05), (0, ry + .1, top + .05), kind, col, cap * 1.15)
    if brackets:
        for a, hw, dep in ((0, X, Y), (180, X, Y), (90, Y, X), (-90, Y, X)):
            with b.at(0, 0, 0, rz=a): n = int(2 * hw / brackets); [b.box(-hw + ov + .3 + i * (2 * hw - 2 * ov - .6) / n, -dep + ov / 2 + .1, z0 - .70, .30, ov - .1, .5, trim, .08) for i in range(n + 1)]
    return top
def shed(b, L, D, z, drop, kind='shingle', col='slate', trim=W_, ov=.4, th=.26, ceil=True):
    """porch roof that leans on a wall at y=0 and goes to y=-D"""
    sl = math.hypot(D, drop); es = A([0, D / sl, drop / sl]); n = A([0, -drop / sl, D / sl]); o = A([-L / 2 - ov, -D, z - drop]); W = L + 2 * ov; m = o + A([W / 2, 0, 0]) + es * sl / 2 + n * th / 2; b.beam(m - A([W / 2 - .05, 0, 0]), m + A([W / 2 - .05, 0, 0]), sl, th, trim, .03, up=n); tiles(b, o + n * (th - .02), (1, 0, 0), es, W, sl, kind, col); b.beam(o + A([0, -.05, .02]), o + A([W, -.05, .02]), .16, .56, trim, .04); gutter(b, o + A([.05, -.28, .16]), o + A([W - .05, -.28, .16]), trim)
    for x in (-W / 2, W / 2): b.beam(o * (0, 1, 1) + A([x, 0, 0]) + n * .05, o * (0, 1, 1) + A([x, 0, 0]) + es * sl + n * .05, .18, .60, trim, .04, up=n)
def cornice(b, w, d, z, mat='stone_white', prof=STONEC, k=1.0, dent=0): 
    b.sweep(scale(prof, k), [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)], (0, 0, 1), mat, closed=True)
    if dent:
        for a, l, q in ((0, w, d), (180, w, d), (90, d, w), (-90, d, w)):
            with b.at(0, 0, 0, rz=a): n = int(l / dent); [b.box(-l / 2 + (i + .5) * l / n, -q / 2 - .10, z - .34, dent * .52, .34, .36, mat, .04) for i in range(n)]
def band(b, w, d, z, h=.5, out=.16, mat='stone_white'): b.sweep([(-.1, 0), (out, 0), (out + .05, .06), (out + .05, h - .06), (out, h), (-.1, h)], [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)], (0, 0, 1), mat, closed=True, sharp=50)
def quoins(b, w, d, z0, z1, mat='stone_white', big=1.5, small=1.0, h=.86):
    n = max(1, round((z1 - z0) / h)); h = (z1 - z0) / n
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(n): p, q = (big, small) if i % 2 else (small, big); b.box(sx * (w / 2 - p / 2 + .10), sy * (d / 2 - q / 2 + .10), z0 + i * h + .02, p, q, h - .05, mat, .06)
def parapet(b, w, d, z, h, mat, cope='stone_white', t=.7, floor='stone_dark'):
    b.box(0, 0, z - .1, w - .1, d - .1, .3, floor, .02); [b.box(0, s * (d / 2 - t / 2), z, w, t, h, mat, .02) for s in (-1, 1)]; [b.box(s * (w / 2 - t / 2), 0, z, t, d - 2 * t, h, mat, .02) for s in (-1, 1)]; b.sweep([(-t - .12, 0), (.14, 0), (.18, .06), (.18, .26), (.10, .34), (-t - .08, .34), (-t - .12, .28)], [(-w / 2, -d / 2, z + h), (w / 2, -d / 2, z + h), (w / 2, d / 2, z + h), (-w / 2, d / 2, z + h)], (0, 0, 1), cope, closed=True)
def chimney(b, x, y, z, h, w=2.4, mat='brick_red', pots=2, snow=False):
    with b.at(x, y, z): b.box(0, 0, 0, w, w * .8, h, mat, .03); b.box(0, 0, h - .5, w + .3, w * .8 + .3, .4, mat, .04); b.box(0, 0, h - .1, w + .5, w * .8 + .5, .3, 'stone', .06); [b.lathe([(.34, 0), (.34, .1), (.27, .2), (.25, .8), (.33, .86), (.33, 1.0), (.22, 1.0), (.22, .5)], 'roof:clay:2', (i - (pots - 1) / 2) * w * .42, 0, h + .18, 14) for i in range(pots)]


# -------------------------------------------------------------------- outside details
def steps(b, w, n, h, run=.95, mat='stone', y=0, cheek=None):
    """stairs that come out of the wall at y and go to -y; h = full height"""
    for i in range(n): b.box(0, y - run * (n - i) / 2, h * i / n, w, run * (n - i), h / n + .001, mat, .06)
    if cheek: [b.box(s * (w / 2 + .4), y - run * n / 2, 0, .8, run * n + .3, h + .35, cheek, .06) for s in (-1, 1)]
def column(b, x, y, z, h, r=.42, mat=W_, square=False, flutes=False):
    if square: b.box(x, y, z, r * 2, r * 2, h, mat, .05); b.box(x, y, z, r * 2.6, r * 2.6, .7, mat, .06); b.box(x, y, z + h - .35, r * 2.7, r * 2.7, .35, mat, .06); b.box(x, y, z + h - .85, r * 2.3, r * 2.3, .14, mat, .04); return
    b.box(x, y, z, r * 3.0, r * 3.0, .32, mat, .05); b.lathe([(r * 1.4, .32), (r * 1.45, .45), (r * 1.38, .58), (r * 1.12, .66), (r * 1.15, .78), (r, .9), (r * 1.0, h * .4), (r * .84, h - .95), (r * .98, h - .9), (r * .98, h - .8), (r * .84, h - .74), (r * .86, h - .58), (r * 1.25, h - .36), (r * 1.3, h - .3)], mat, x, y, z, 22); b.box(x, y, z + h - .32, r * 3.0, r * 3.0, .32, mat, .05)
def rail(b, p, q, h=2.6, mat=W_, kind='turned', gap=.62, post=True):
    """railing from p to q (floor points)"""
    p, q = A(p, float), A(q, float); L = np.linalg.norm(q - p); n = max(1, int(L / gap)); up = A([0, 0, 1.]); m = 'metal:iron' if kind == 'iron' else mat
    if kind == 'iron': b.beam(p + up * h, q + up * h, .24, .14, m, .05); b.beam(p + up * .3, q + up * .3, .12, .10, m, .03); b.beam(p + up * (h - .45), q + up * (h - .45), .10, .08, m, .02); [b.beam(p + (q - p) * i / n + up * .3, p + (q - p) * i / n + up * h, .10, .10, m, .02) for i in range(n + 1)]
    elif kind == 'bars': b.beam(p + up * h, q + up * h, .30, .22, m, .06); b.beam(p + up * h * .52, q + up * h * .52, .16, .16, m, .03); b.beam(p + up * .3, q + up * .3, .20, .16, m, .03); [b.beam(p + (q - p) * (i + .5) / n + up * .3, p + (q - p) * (i + .5) / n + up * h, .15, .15, m, .001) for i in range(n)]
    else: b.beam(p + up * h, q + up * h, .34, .22, m, .07); b.beam(p + up * .35, q + up * .35, .24, .18, m, .04); [(lambda c: b.lathe([(.09, .44), (.09, .6), (.13, .75), (.15, 1.0), (.09, 1.5), (.07, h - .7), (.11, h - .5), (.09, h - .4), (.09, h - .12)], m, c[0], c[1], c[2], 8))(p + (q - p) * (i + .5) / n) for i in range(n)]
    if post: [(b.box(c[0], c[1], c[2], .5, .5, h + .35, m, .06), b.box(c[0], c[1], c[2] + h + .35, .64, .64, .14, m, .05)) for c in (p, q)] if kind != 'iron' else [b.beam(c, c + up * (h + .1), .2, .2, m, .04) for c in (p, q)]
def rails(b, pts, h=2.6, mat=W_, kind='turned', gap=.62):
    """railing along several points, one post per corner"""
    [rail(b, p, q, h, mat, kind, gap, False) for p, q in zip(pts[:-1], pts[1:])]; m = 'metal:iron' if kind == 'iron' else mat
    for c in pts: (b.box(c[0], c[1], c[2], .5, .5, h + .35, m, .06), b.box(c[0], c[1], c[2] + h + .35, .64, .64, .14, m, .05)) if kind != 'iron' else b.box(c[0], c[1], c[2], .22, .22, h + .1, m, .04)
def picket(b, p, q, h=2.7, mat=W_, gap=.58):
    p, q = A(p, float), A(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; a = math.degrees(math.atan2(d[1], d[0])); n = int(L / gap)
    with b.at(*p, rz=a):
        [b.box(L / 2, .12, z, L, .12, .24, mat, .03) for z in (.55, h - .95)]
        for i in range(n): x = (i + .5) * L / n; w = .17; b.M.append(b.M[-1] @ np.array([[1, 0, 0, x], [0, 1, 0, -.06], [0, 0, 1, .12], [0, 0, 0, 1.]])); b.soft([(-w, 0), (w, 0), (w, h - .3), (0, h), (-w, h - .3)], .14, mat, .04); b.M.pop()
        [(b.box(x, .1, 0, .42, .42, h + .2, mat, .05), b.lathe([(.28, 0), (.3, .08), (.12, .18), (.2, .34), (.2, .44), (0, .62)], mat, x, .1, h + .2, 12)) for x in (0, L)]
def awning(b, w, z, d=3.2, drop=1.5, c1='red', c2='white', n=None, curve=0, val=.62, y=0, plain=False, frame=True):
    """striped cloth roof over a shop window, z = height at the wall"""
    n = n or max(5, int(w / 1.1)); n += 1 - n % 2; q = w / n; m = 6
    def pt(v): return (y - d * v, z - drop * v - .16 * math.sin(v * math.pi)) if not curve else (y - d * math.sin(v * math.pi / 2), z - drop * (1 - math.cos(v * math.pi / 2)))
    for i in range(n):
        c = f'cloth:{c1 if i % 2 == 0 or plain else c2}'; x0 = -w / 2 + i * q
        b.sheet(lambda u, v: (x0 + u * q, *pt(v)), 2, m if curve else 5, c, t=.07); ye, ze = pt(1); k = 8; P = [(x0, ze), (x0 + q, ze)] + [(x0 + q / 2 + q / 2 * math.cos(t), ze - val + .02 - val * .55 * math.sin(t)) for t in np.linspace(0, math.pi, k)]; b.M.append(b.M[-1] @ np.array([[1, 0, 0, 0], [0, 1, 0, ye - .03], [0, 0, 1, 0], [0, 0, 0, 1.]])); b.plate(P, .07, c); b.M.pop()
    b.beam((-w / 2 + .1, pt(1)[0] + .12, pt(1)[1] - .10), (w / 2 - .1, pt(1)[0] + .12, pt(1)[1] - .10), .10, .10, 'metal:chrome', .03)
    for s in (-1, 1):       # closed sides
        V = [pt(v) for v in np.linspace(0, 1, 7)]; P = [(s * (w / 2 - .02), *p) for p in V] + [(s * (w / 2 - .02), pt(1)[0], pt(1)[1] - val * .9), (s * (w / 2 - .02), y, pt(1)[1] - val * .9)] if curve else [(s * (w / 2 - .02), *p) for p in V] + [(s * (w / 2 - .02), y, pt(1)[1])]
        k = len(P); F = [(k - 1, i, i + 1) for i in range(k - 2)]; F = [f if np.dot(np.cross(A(P[f[1]]) - P[f[0]], A(P[f[2]]) - P[f[0]]), (s, 0, 0)) > 0 else f[::-1] for f in F]; b.add(f'cloth:{c1}', P, F, [(s, 0, 0)] * k); b.add(f'cloth:{c1}', [(p[0] - s * .06, *p[1:]) for p in P], [f[::-1] for f in F], [(-s, 0, 0)] * k)
        if frame and not curve: b.tube([(s * (w / 2 - .12), y, z - drop - 1.1), (s * (w / 2 - .12), pt(1)[0] + .1, pt(1)[1] - .12)], .06, 'metal:iron', 6)
def board(b, w, h, text, back='paint:cream', ink='paint:crimson', frame='wood_red', y=0, t=.34, font='LuckiestGuy', th=None, lamps=0, star=None):
    """shop sign with a frame and 3D letters, bottom at z=0"""
    b.box(0, y - t / 2, 0, w, t, h, back, .04); P = [(-w / 2, y - t, 0), (-w / 2, y - t, h), (w / 2, y - t, h), (w / 2, y - t, 0)]; b.sweep([(-.06, -t), (.10, -t), (.12, .04), (.06, .12), (-.10, .12), (-.14, .02), (-.14, -.06), (-.06, -.06)], P, (0, -1, 0), frame, closed=True); hh = th or h * .56; b.text(text, 0, y - t, (h - hh) / 2, hh, ink, .15, font, w - (1.0 if not star else 3.4))
    if star: [star_(b, s * (w / 2 - .95), y - t, h / 2, h * .26, star) for s in (-1, 1)]
    for i in range(lamps): spot(b, (i - (lamps - 1) / 2) * w / max(lamps, 1), y - .1, h + .2)
def star_(b, x, y, z, r, mat, t=.14, k=.45): b.M.append(b.M[-1] @ np.array([[1, 0, 0, x], [0, 1, 0, y - t], [0, 0, 1, z], [0, 0, 0, 1.]])); b.soft([(r * (1 if i % 2 == 0 else k) * math.sin(i * math.pi / 5), r * (1 if i % 2 == 0 else k) * math.cos(i * math.pi / 5)) for i in range(10)], t, mat, .04); b.M.pop()
def spot(b, x, y, z): b.tube([(x, y + .1, z - .3), (x, y, z + .3), (x, y - .5, z + .75), (x, y - 1.2, z + .7), (x, y - 1.45, z + .35)], .05, 'metal:iron', 6); b.lathe([(.05, .26), (.12, .24), (.34, 0), (.30, 0), (.10, .18)], 'metal:iron', x, y - 1.45, z + .12, 14); b.ball(x, y - 1.45, z + .14, .14, .14, .12, 'lamp', 10, 6)
def hang_sign(b, x, z, text, back, ink, w=2.6, h=2.0, d=.3, side=1):
    """sign that hangs on an arm, square to the wall"""
    b.beam((x, 0, z), (x, -w - .5, z), .12, .12, 'metal:iron', .03); b.tube([(x, 0, z - 1.0), (x, -.9, z - .75), (x, -1.3, z)], .05, 'metal:iron', 6); b.ball(x, -w - .5, z, .14, .14, .14, 'metal:brass', 10, 6); [b.tube([(x, -y, z), (x, -y, z - .35)], .035, 'metal:iron', 5) for y in (.7, w - .1)]
    for s in (-1, 1):
        with b.at(x + s * d / 2, -.4 - w / 2, z - .35 - h, rz=90 * s): b.soft(rect(-w / 2, 0, w / 2, h), d / 2, back, .05); b.text(text, 0, 0, h * .32, h * .36, ink, .06, 'LuckiestGuy', w - .4)
def wall_lamp(b, x, z, y=0, mat='metal:iron'):
    with b.at(x, y, z): b.box(0, -.05, -.35, .34, .1, .7, mat, .03); b.tube([(0, -.08, 0), (0, -.55, .18), (0, -.72, .05)], .05, mat, 6); b.lathe([(0, .10), (.10, .08), (.36, -.08), (.36, -.14), (.24, -.14), (.18, -.72), (.22, -.76), (.10, -.86), (0, -.90)], mat, 0, -.72, 0, 8, sharp=20); b.lathe([(.27, -.15), (.215, -.70)], 'lamp', 0, -.72, 0, 8, sharp=20)
def lantern(b, x, y, z, r=.62, h=1.3, c1='paint:white', c2='paint:red'):
    n = 9; R = lambda t: r * (.52 + .48 * math.sin(math.pi * t) ** .6)
    for i in range(n): t0, t1 = i / n, (i + 1) / n; b.lathe([(R(t0), h * t0), ((R(t0) + R(t1)) / 2 + .035, h * (t0 + t1) / 2), (R(t1), h * t1)], c2 if i in (2, 3, 6) else 'lamp' if i in (4, 5) else c1, x, y, z - h, 14)
    [b.lathe([(0, 0), (r * .5, 0), (r * .5, .1), (0, .1)], 'paint:black', x, y, z - h * q - .05, 12) for q in (0, 1)]; b.tube([(x, y, z), (x, y, z + .3)], .02, 'paint:black', 4); b.tube([(x, y, z - h), (x, y, z - h - .45)], .03, c2, 5)
def bulbs(b, p, q, n, sag=.6, r=.13, cols=('lamp',)):
    P = cords(p, q, sag, 16); b.tube(P, .025, 'paint:black', 5); P = cords(p, q, sag, n + 1)[1:-1]
    for i, c in enumerate(P): b.lathe([(.05, 0), (.06, -.10), (0, -.10)], 'paint:black', *c, 8); b.ball(c[0], c[1], c[2] - .10 - r, r, r, r * 1.15, cols[i % len(cols)], 8, 6)


# -------------------------------------------------------------------- plants
def leaf1(b, p, d, up, L, w, mat, bend=.25):
    p, d, up = A(p, float), unit(d), A(up, float); s = unit(np.cross(d, up)); n = np.cross(s, d); P = [p, p + d * L * .5 + s * w / 2 + n * L * .06, p + d * L - n * bend * L, p + d * L * .5 - s * w / 2 + n * L * .06]; UV = [(.5, 0), (1, .5), (.5, 1), (0, .5)]; b.add(mat, P + P, [(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4)], [n] * 4 + [-n] * 4, UV + UV, fit=False)
def bush(b, x, y, z, rx, ry, rz, n=90, mat='leaf:leaf', L=.55, core='leaf:dleaf', seed=None):
    """leafy ball"""
    r = b.r; n = int(n * 1.35); L = L * 1.12; b.ball(x, y, z, rx * .74, ry * .74, rz * .74, core, 10, 6); g = math.pi * (3 - math.sqrt(5))
    for i in range(n): h = 1 - 2 * (i + .5) / n; a = i * g + r.uniform(-.2, .2); u = A([math.sqrt(1 - h * h) * math.cos(a), math.sqrt(1 - h * h) * math.sin(a), h]); p = A([x, y, z]) + u * (rx, ry, rz) * r.uniform(.72, .86); d = unit(u + A([r.uniform(-.8, .8), r.uniform(-.8, .8), r.uniform(-.2, .7)])); leaf1(b, p, d, u, L * r.uniform(.8, 1.25), L * .55, mat if not isinstance(mat, (list, tuple)) else r.choice(mat), .2)
def flower(b, x, y, z, r=.22, mat='leaf:petalr', mid='paint:amber', n=6, tilt=None):
    t = tilt or (b.r.uniform(-.4, .4), b.r.uniform(-.8, .1), 1); up = unit(t); s = unit(np.cross(up, (0, 1, .1))); f = np.cross(up, s); c = A([x, y, z])
    for i in range(n): a = 2 * math.pi * i / n; d = s * math.cos(a) + f * math.sin(a); leaf1(b, c + d * r * .15, d + up * .35, up, r, r * .8, mat, -.1)
    b.ball(*(c + up * r * .12), r * .28, r * .28, r * .22, mid, 6, 4)
FL = dict(red='leaf:petalr', yellow='leaf:petaly', white='leaf:petalw', pink='leaf:petalp', violet='leaf:petalv')
def bed(b, w, d, z, cols, dens=5, h=.55, leafk='leaf:leaf'):
    """flowers and leaves in a rectangle around x=0, y=0"""
    r = b.r; n = max(3, int(w * dens))
    for i in range(n): x, y = -w / 2 + (i + r.random()) * w / n, r.uniform(-d / 2, d / 2); [leaf1(b, (x, y, z), (r.uniform(-1, 1), r.uniform(-1, .6), r.uniform(.6, 1.4)), (0, 0, 1), h * r.uniform(.8, 1.2), .26, leafk) for _ in range(3)]; flower(b, x, y, z + h * r.uniform(.7, 1.1), r.uniform(.17, .25), FL[cols[i % len(cols)]]) if i % 2 == 0 else None
def flowerbox(b, w, cols, mat='wood_honey'):
    b.box(0, 0, 0, w, .75, .62, mat, .06); b.box(0, 0, .60, w - .16, .58, .04, 'paint:cocoa', .01); [b.box(s * (w / 2 - .4), .12, -.22, .18, .6, .24, 'metal:iron', .03) for s in (-1, 1)]; b.M.append(b.M[-1] @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, .6], [0, 0, 0, 1.]])); bed(b, w - .3, .45, 0, cols, 4.2, .5); b.M.pop()
def pot(b, x, y, z=0, r=.6, h=1.0, mat='roof:clay:3', kind='bush', cols=('red',), k=1.0):
    b.lathe([(0, 0), (r * .72, 0), (r * .98, h - .26), (r * 1.12, h - .26), (r * 1.12, h), (r * .95, h), (r * .92, h - .12), (0, h - .12)], mat, x, y, z, 18); r_ = b.r
    if kind == 'bush': bush(b, x, y, z + h + r * .75 * k, r * 1.35 * k, r * 1.35 * k, r * 1.2 * k, int(70 * k), L=.5)
    elif kind == 'flower': bush(b, x, y, z + h + r * .30, r * 1.05, r * 1.05, r * .7, 34, L=.45); [flower(b, x + math.cos(a) * r * q, y + math.sin(a) * r * q, z + h + r * (1.12 - q * .55), .24, FL[cols[i % len(cols)]], tilt=(math.cos(a) * q, math.sin(a) * q, 1)) for i, (a, q) in enumerate([(i * 2.4, .25 + .75 * (i / 9) ** .5) for i in range(10)])]
    elif kind == 'tall': [bush(b, x, y, z + h + (.5 + i * .95) * k, (r * 1.25 - i * r * .30) * k, (r * 1.25 - i * r * .30) * k, .72 * k, 44, ('leaf:dleaf', 'leaf:leaf'), .42) for i in range(4)]
    elif kind == 'fern': [leaf1(b, (x, y, z + h - .1), (math.cos(a), math.sin(a), r_.uniform(.7, 1.8)), (0, 0, 1), r * r_.uniform(1.8, 2.6) * k, r * .55, 'leaf:leaf', .45) for a in [i * 2.4 for i in range(22)]]
def cherry(b, x, y, z=0, h=13, R=6.5, n=1500, mats=('leaf:sakura', 'leaf:sakura', 'leaf:sakura2'), L=.62, seed=3):
    """tree with a bent trunk, branches and petals or leaves"""
    import random; r = random.Random(seed); T = [A([x, y, z])]; d = A([r.uniform(-.15, .15), r.uniform(-.15, .15), 1.]); q = 6
    for i in range(q): T.append(T[-1] + unit(d) * h * .44 / q); d = unit(d + A([r.uniform(-.22, .22), r.uniform(-.22, .22), .1]))
    b.tube(T, np.linspace(h * .060, h * .036, q + 1) * (A([1.45] + [1.06] + [1] * (q - 1))), 'wood_dark', 10); tips = []
    def grow(p, d, l, rad, k):
        P = [p]; 
        for i in range(4): d = unit(d + A([r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(-.05, .20)])); P.append(P[-1] + d * l / 4)
        b.tube(P, np.linspace(rad, rad * .5, 5), 'wood_dark', 6 if k else 8)
        if k == 0: tips.append(P[-1]); tips.append(P[2])
        else:
            for a in range(3): e = unit(d + A([math.cos(a * 2.1 + r.random()) * .8, math.sin(a * 2.1 + r.random()) * .8, r.uniform(-.1, .4)])); grow(P[-1 if a else 3], e, l * .72, rad * .55, k - 1)
    for i in range(6): a = i * 2 * math.pi / 6 + r.uniform(-.3, .3); grow(T[-1 - i % 3], unit((math.cos(a), math.sin(a), r.uniform(.35, .9))), h * .28, h * .024, 1)
    c = T[-1] + A([0, 0, h * .18]); C = [A(t) for t in tips]
    for i in range(n):
        p = C[i % len(C)] + A([r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .75)]) * R * .15; u = unit(p - c + A([0, 0, .8])); leaf1(b, p, unit(u + A([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.8, .8)])), u, L * r.uniform(.8, 1.4), L * .75, r.choice(mats), .15)
def clock(b, x, z, r, rim='metal:iron', y=0, h=10, m=9, face='paint:white'):
    """clock face on a wall with 3D hands"""
    with b.at(x, y, z, rx=90): b.lathe([(r * 1.08, 0), (r * 1.08, .22), (r * 1.04, .30), (r * .94, .30), (r * .90, .22), (r * .90, .10)], rim, n=40); b.lathe([(r * .905, .13), (0, .13)], face, n=40)
    for i in range(12): a = i * math.pi / 6; q = r * .76; L = r * (.18 if i % 3 == 0 else .11); u = A([math.sin(a), 0, math.cos(a)]); b.beam(A([x, y - .15, z]) + u * (q - L / 2), A([x, y - .15, z]) + u * (q + L / 2), r * (.075 if i % 3 == 0 else .045), .05, 'paint:black', .01, up=(0, -1, 0))
    for a, L, t, d in (((h % 12 + m / 60) * math.pi / 6, r * .48, r * .085, .20), (m * math.pi / 30, r * .72, r * .055, .25)): u = A([math.sin(a), 0, math.cos(a)]); c = A([x, y - d, z]); b.beam(c - u * r * .14, c + u * L, t, .05, 'paint:black', .012, up=(0, -1, 0))
    with b.at(x, y, z, rx=90): b.lathe([(r * .07, .1), (r * .07, .28), (0, .31)], 'paint:black', n=14)
def dormer(b, x, y, z, w, h, rise, D, mat, kind, col, wn, trim=W_, skin=None, ov=.45):
    """small roof window; y = front, D = how deep it goes into the roof"""
    with b.at(x, y, z):
        wall(b, w, h, mat, [wn], .4, 'plaster_room', rise, skin=skin); [b.box(s * (w / 2 - .2), D / 2 + .05, 0, .4, D, h, mat, .01) for s in (-1, 1)]
        with b.at(0, D / 2, 0, rz=90): gable(b, D - .2, w, h, rise, ov, kind, col, trim, th=.22, cap=.24, gut=False, eave=.4)
def baywin(b, x, z, w, h, d=1.7, col=W_, base='paint:white', roof='metal:verdigris', cur='cloth:cream', nz=2):
    """window that sticks out, with its own little roof"""
    s = d * .75; P = [(-w / 2, 0), (-w / 2 + s, -d), (w / 2 - s, -d), (w / 2, 0)]
    with b.at(x, 0, z):
        for z0, z1, o in ((-.9, 0, .12), (h, h + .7, .12)): b.sweep([(-.2, 0), (o, 0), (o + .05, .06), (o + .05, z1 - z0 - .06), (o, z1 - z0), (-.2, z1 - z0)], [(p[0], p[1], z0) for p in P], (0, 0, 1), base); b.add(base, [(p[0], p[1], z0) for p in P], [(0, 1, 2, 3)], [(0, 0, -1)] * 4); b.add(base, [(p[0], p[1], z1) for p in P], [(0, 1, 2, 3)], [(0, 0, 1)] * 4)
        for p, q in zip(P[:-1], P[1:]):
            L = math.dist(p, q); a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            with b.at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0, rz=a): sash(b, L, h, col, max(1, round(L / 1.5)), nz, y=0, mid=True); curtain(b, L - .3, h - .1, .6, cur, .6, .05) if L > 2.5 else None
        [b.box(p[0], p[1] + .08, 0, .30, .30, h, col, .05) for p in P]; r = 1.3; o = .35; zz = h + .7; B_ = [A([-w / 2 - o, 0, zz]), A([-w / 2 + s - o * .5, -d - o, zz]), A([w / 2 - s + o * .5, -d - o, zz]), A([w / 2 + o, 0, zz])]; T_ = [A([-w / 2 + s * .9, .02, zz + r]), A([w / 2 - s * .9, .02, zz + r])]
        for F in ([B_[0], B_[1], T_[0]], [B_[1], B_[2], T_[1], T_[0]], [B_[2], B_[3], T_[1]]): nn = unit(np.cross(F[1] - F[0], F[-1] - F[0])); nn = nn if nn[2] > 0 else -nn; b.add(roof, [p + nn * .05 for p in F], [tuple(range(len(F)))], [nn] * len(F))
        for a, c in ((B_[1], T_[0]), (B_[2], T_[1]), (B_[0], T_[0]), (B_[3], T_[1]), (B_[0], B_[1]), (B_[1], B_[2]), (B_[2], B_[3]), (T_[0], T_[1])): b.tube([a + (0, 0, .06), c + (0, 0, .06)], .08, roof, 6)
        for i in range(1, 6): u = i / 6; b.tube([B_[1] + (B_[2] - B_[1]) * u + (0, 0, .06), T_[0] + (T_[1] - T_[0]) * u + (0, 0, .06)], .045, roof, 5)
def icicles(b, p, q, n, L=(.4, 1.2)):
    p, q = A(p, float), A(q, float)
    for i in range(n): c = p + (q - p) * (i + b.r.random()) / n; h = b.r.uniform(*L); b.lathe([(0, -h), (.05, -h * .45), (.11, 0), (0, .02)], 'paint:sky' if i % 4 == 0 else 'paint:snow', *c, 7)
def snowcap(b, L, W, t=.55, seed=0, mat='paint:snow'):
    """soft snow blanket L x W, lying in the x-y plane"""
    n, m = max(8, int(L / 1.1)), max(6, int(W / 1.0)); e = lambda u: min(1, 1 - (abs(2 * u - 1)) ** 9)
    b.sheet(lambda u, v: ((u - .5) * L * (1 + .02 * math.sin(v * 17 + seed)), (v - .5) * W + .22 * math.sin(u * 21 + seed) * (abs(2 * v - 1) > .8), t * e(u) ** .5 * e(v) ** .5 * (1 + .22 * math.sin(u * 13 + seed) * math.cos(v * 9)) - .04), n, m, mat, both=False)
def lamp_post(b, x, y, z=0, h=11, side=0):
    """street lamp; side = 0 lantern on top, 1 / -1 arm like in the video"""
    b.lathe([(0, 0), (.55, 0), (.55, .25), (.38, .4), (.34, 1.2), (.22, 1.5), (.16, 1.7), (.13, h)], 'metal:iron', x, y, z, 14)
    if side: b.tube([(x, y, z + h - .4), (x + side * .6, y, z + h + .3), (x + side * 2.6, y, z + h + .45)], .09, 'metal:iron', 8); b.box(x + side * 3.0, y, z + h + .30, 1.7, .6, .24, 'metal:iron', .08); b.box(x + side * 3.0, y, z + h + .25, 1.4, .42, .08, 'lamp', .02); b.light(x + side * 3, y, z + h - .4, 1.6, 20)
    else: b.lathe([(.13, h - .1), (.36, h), (.40, h + .10), (.30, h + .12)], 'metal:iron', x, y, z, 6, sharp=10); b.lathe([(.28, h + .12), (.42, h + 1.1)], 'lamp', x, y, z, 6, sharp=10); b.lathe([(.44, h + 1.08), (.56, h + 1.12), (.20, h + 1.6), (.08, h + 1.7), (.10, h + 1.85), (0, h + 1.95)], 'metal:iron', x, y, z, 6, sharp=10); b.light(x, y, z + h + .6, 1.4, 18)
def cloth_sign(b, w, h, cols, n=5, mat='cloth:navy', text=None, ink='paint:white'):
    """short door curtain in strips"""
    q = w / n; [b.sheet(lambda u, v, i=i: (-w / 2 + (i + .03 + u * .94) * q, -.05 * math.sin(v * 4 + i) * (1 - v), v * h), 3, 4, mat if not cols else f'cloth:{cols[i % len(cols)]}') for i in range(n)]; b.tube([(-w / 2 - .2, 0, h), (w / 2 + .2, 0, h)], .06, 'wood_walnut', 8)
    if text: b.text(text, 0, -.05, h * .30, h * .38, ink, .04, 'LuckiestGuy', w * .8)
