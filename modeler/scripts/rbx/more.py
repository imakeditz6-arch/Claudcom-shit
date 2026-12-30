"""extra pieces for the second pack: round walls, cone roofs, battlements, timber, torches, rocks, plants, props"""
import math
import numpy as np
from mathutils import Vector as Vc
from mathutils.geometry import tessellate_polygon
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from pieces import *
from goods import *
sn, cs, rad = math.sin, math.cos, math.radians
def ring(r, n, a0=0, z=0): return [(r * cs(rad(a0) + 2 * math.pi * i / n), r * sn(rad(a0) + 2 * math.pi * i / n), z) for i in range(n)]
def pol(deg, r, z=0):
    """point on a circle; 0 degrees = front (-y), + goes to the right"""
    return (r * sn(rad(deg)), -r * cs(rad(deg)), z)


# ---------------------------------------------------------------- round walls and roofs
def rwall(b, r, H, mat, ops=(), t=.8, r1=None, n=40, inn='plaster_room', jamb='stone_white', seam=180, jw=.42):
    """round wall with real holes. op.x = degrees from the front; r1 = radius at the top"""
    r1 = r if r1 is None else r1; R = lambda z: r + (r1 - r) * z / H; L = math.pi * r; hs = []
    for q in ops: rz = R(q.z + max(p[1] for p in q.hole) / 2); k = r / rz; hs.append(Polygon([(rad(q.x) * r + p[0] * k, q.z + p[1]) for p in q.hole]))
    U = unary_union(hs) if hs else None; P = [[], []]; F = []; N = [[], []]; UV = []; sl = (r - r1) / H
    s0 = rad(seam) * r - 2 * L
    for i in range(n):
        x0, x1 = s0 + 2 * L * i / n, s0 + 2 * L * (i + 1) / n; g = sbox(x0, 0, x1, H); hh = U
        if U is not None: g = g.difference(U)
        if g.is_empty: continue
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            if q.geom_type != 'Polygon' or q.area < 1e-4: continue
            L_ = [list(q.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in q.interiors]; fl = [p for k in L_ for p in k]; o = len(UV)
            for a in tessellate_polygon([[Vc((*p, 0)) for p in k] for k in L_]):
                p0, p1, p2 = (fl[k] for k in a)
                if abs((p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])) > 1e-7: F.append(tuple(o + k for k in a))
            for s, z in fl:
                a = s / r; u = A([sn(a), -cs(a), 0]); UV.append((s, z)); P[0].append(u * R(z) + (0, 0, z)); P[1].append(u * (R(z) - t) + (0, 0, z)); N[0].append(unit(u + (0, 0, sl))); N[1].append(-u)
    b.add(mat, P[0], F, N[0], UV); b.add(inn, P[1], F, N[1], UV)
    for z, s in ((0, -1), (H, 1)): m = n; Q = [u for a in range(m + 1) for u in ((R(z) * sn(2 * math.pi * a / m), -R(z) * cs(2 * math.pi * a / m), z), ((R(z) - t) * sn(2 * math.pi * a / m), -(R(z) - t) * cs(2 * math.pi * a / m), z))]; b.add(mat, Q, [(2 * a, 2 * a + 1, 2 * a + 3, 2 * a + 2) for a in range(m)], [(0, 0, s)] * len(Q))
    for q in ops:
        hz = max(p[1] for p in q.hole) / 2; rr = R(q.z + hz)
        with b.at(0, 0, 0, rz=q.x):
            with b.at(0, -rr, q.z + hz, rx=-math.degrees(math.atan2(r - r1, H))):
                with b.at(0, 0, -hz):
                    w = max(p[0] for p in q.hole) * 2; e = w * w / 8 / rr
                    if jamb: Pp = [(px, 0, pz) for px, pz in q.hole]; Pp = [Pp[1]] + Pp[2:] + [Pp[0]]; b.sweep([(-.10, -t - .1), (-.10, .20), (-.02, .28), (jw - .06, .28), (jw, .20), (jw, -e - .12)], Pp, (0, -1, 0), jamb)
                    with b.at(0, max(0, e - .05), 0): q.draw(b)
def cone(b, prof, col, kind='shingle', e=.85, w=1.05, soffit='wood_dark', x=0, y=0, z=0, trim=None, tip=True):
    """round roof; prof = (radius, height) points from the edge to the tip"""
    prof = A(prof, float); seg = np.linalg.norm(np.diff(prof, axis=0), axis=1); run = np.r_[0, np.cumsum(seg)]; T = run[-1]; at = lambda s: A([np.interp(s, run, prof[:, 0]), np.interp(s, run, prof[:, 1])]); nr = max(3, round(T / e)); r_ = b.r
    with b.at(x, y, z):
        b.lathe([(max(0, p[0] - .06), p[1] - .02) for p in prof], f'roof:{col}:0', n=36, sharp=60); b.lathe([(0, prof[0][1] - .06), (prof[0][0] - .04, prof[0][1] - .06), (prof[0][0] - .02, prof[0][1] + .05)], soffit, n=36)
        for j in range(nr):
            s0, s1 = T * j / nr - (.08 if j else .10), min(T, T * (j + 1) / nr + .12); a, c = at(max(0, s0)), at(s1); a = a + (a - at(max(0, s0) + .1)) * (1 if j == 0 else 0); n = max(5, round(2 * math.pi * a[0] / w)); off = r_.random() * 6.28; tn = unit(c - a); no = A([tn[1], -tn[0]]); no = no if no[0] > 0 or no[1] > 0 else -no
            for i in range(n):
                g = .012 / max(a[0], .3); a0, a1 = off + 2 * math.pi * i / n + g, off + 2 * math.pi * (i + 1) / n - g; q = r_.uniform(-.015, .03); d = r_.uniform(-.05, .05) if kind == 'shingle' else 0; am = (a0 + a1) / 2; u = lambda t: A([cs(t), sn(t), 0]); NN = unit(u(am) * no[0] + A([0, 0, no[1]])); k = 1 / cs((a1 - a0) / 2)
                pt = lambda t, p, h: u(t) * (p[0] + no[0] * h) + A([0, 0, p[1] + no[1] * h]); aa = a + (a - c) / np.linalg.norm(a - c) * d
                if kind == 'round':      # fish-scale pieces
                    m = 5; low = [pt(a0 + (a1 - a0) * v, a + (c - a) * .34 * (abs(2 * v - 1) ** 2.2), .17 + q) for v in np.linspace(0, 1, m)]; up = [pt(a1, c, .04), pt(a0, c, .04)]; P = low + up; N = [NN] * len(P); lo2 = [p - NN * .14 for p in low]; o = len(P); V = P + low + lo2; es = -unit(u(am) * tn[0] + A([0, 0, tn[1]])); N += [unit(es + NN * .2)] * (2 * m); F = [tuple(range(len(P)))] + [(o + k_, o + k_ + 1, o + m + k_ + 1, o + m + k_) for k_ in range(m - 1)]; b.add(f'roof:{col}', V, F, N, [(v, .02) for v in np.linspace(0, 1, m)] + [(1, 1), (0, 1)] + [(v, 0) for v in np.linspace(0, 1, m)] * 2, fit=False); continue
                P = [pt(a0, aa, .15 + q), pt(a1, aa, .15 + q), pt(a1, c, .035), pt(a0, c, .035)]; D = [P[0] - NN * .13, P[1] - NN * .13]; F = [(0, 1, 2, 3)]; N = [NN] * 4; UV = [(0, 0), (1, 0), (1, 1), (0, 1)]; V = list(P); es = -unit(u(am) * tn[0] + A([0, 0, tn[1]])); ex = np.cross(u(am), (0, 0, 1)) * -1
                for ids, nn in (((D[0], D[1], P[1], P[0]), es), ((D[1], P[2], P[1]), ex), ((D[0], P[0], P[3]), -ex)): o = len(V); V += ids; F.append(tuple(range(o, o + len(ids)))); N += [unit(nn + NN * .2)] * len(ids); UV += [(.1, 0), (.9, 0), (.9, .25), (.1, .25)][:len(ids)]
                b.add(f'roof:{col}', V, F, N, UV, fit=False)
        if trim: b.tube(ring(prof[0][0] + .04, 40, 0, prof[0][1] - .02), .13, trim, 6, closed=True)
        if tip: b.lathe([(.42, -.35), (.30, .05), (.16, .25), (.30, .5), (.30, .62), (.10, .85), (.06, 1.9), (0, 2.05)], 'metal:gold', 0, 0, prof[-1][1], 14)
def pyramid(b, w, z, h, col, kind='shingle', ov=.9, trim='wood_dark', flare=.0):
    """square roof, all four sides meet at one point"""
    return hip(b, w, w, z, h, ov, kind, col, trim, gut=False)
def arcb(b, r0, r1, z, h, a0, a1, mat, n=4, r=.05):
    """block that follows a circle, angles in degrees from the front"""
    th = [rad(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; u = [A([sn(t), -cs(t), 0]) for t in th]; Z = lambda v: A([0, 0, v])
    P, N, F = [], [], []
    def quad(p, q, nn): o = len(P); P.extend(p + q); N.extend(nn); k = len(p); F.extend([(o + i, o + i + 1, o + k + i + 1, o + k + i) for i in range(k - 1)])
    f = [v * r1 for v in u]; i_ = [v * r0 for v in u]
    quad([p + Z(z) for p in f], [p + Z(z + h - r) for p in f], u + u); quad([p + Z(z + h - r) for p in f], [v * (r1 - r) + Z(z + h) for v in u], [unit(v + A([0, 0, 1])) for v in u] * 2); quad([v * (r1 - r) + Z(z + h) for v in u], [p + Z(z + h) for p in i_], [A([0, 0, 1.])] * (2 * n + 2)); quad([p + Z(z) for p in i_], [p + Z(z + h) for p in i_], [-v for v in u] * 2); quad([p + Z(z) for p in f], [p + Z(z) for p in i_], [A([0, 0, -1.])] * (2 * n + 2))
    for k, s in ((0, -1), (n, 1)): nn = A([cs(th[k]), sn(th[k]), 0]) * s; o = len(P); P.extend([i_[k] + Z(z), f[k] + Z(z), f[k] + Z(z + h - r), u[k] * (r1 - r) + Z(z + h), i_[k] + Z(z + h)]); N.extend([nn] * 5); F.append(tuple(range(o, o + 5)))
    b.add(mat, P, F, N)
def rmerlons(b, r, z, mat, t=.9, h=1.7, base=1.5, n=None, cope='stone', corb=True, out=.6):
    """battlement ring of a round tower"""
    R = r + out; n = n or max(6, round(2 * math.pi * R / 3.0)); q = 360 / n
    b.lathe([(R, z), (R + .10, z + .06), (R + .10, z + .34), (R, z + .4), (R, z + base), (R - t, z + base), (R - t, z - .3), (r - t, z - .3)], mat, n=48); 
    if corb: [arcb(b, r - .3, R - .05, z - .9, .95, q / 2 * i - q * .13, q / 2 * i + q * .13, mat, 2) for i in range(2 * n)]
    for i in range(n): arcb(b, R - t, R, z + base - .02, h, q * i - q * .30, q * i + q * .30, mat); arcb(b, R - t - .12, R + .12, z + base + h - .04, .26, q * i - q * .335, q * i + q * .335, cope)
def merlons(b, p, q, z, mat, t=.9, h=1.7, base=1.5, cope='stone', gap=3.0, ends=True):
    """battlement on a straight wall, p and q = (x, y) of the outside edge"""
    p, q = A([*p, z], float), A([*q, z], float); L = np.linalg.norm(q - p); d = (q - p) / L; a = math.degrees(math.atan2(d[1], d[0])); n = max(1, round(L / gap)); g = L / n
    with b.at(*p, rz=a):
        b.box(L / 2, t / 2, 0, L, t, base, mat, .04); b.box(L / 2, t / 2 - .1, 0, L, t + .2, .34, cope, .05)
        for i in range(n + 1 if ends else n): x = i * g if ends else (i + .5) * g; w = g * .56; x0, x1 = max(0, x - w / 2), min(L, x + w / 2); b.box((x0 + x1) / 2, t / 2, base - .02, x1 - x0, t, h, mat, .05); b.box((x0 + x1) / 2, t / 2, base + h - .04, x1 - x0 + .24, t + .24, .26, cope, .06)
def corbels(b, L, z, mat, d=.6, gap=1.3):
    n = int(L / gap); [b.box(-L / 2 + (i + .5) * L / n, -d / 2, z - .75, gap * .5, d, .8, mat, .08) for i in range(n)]


# ---------------------------------------------------------------- light, cloth, small props
def flame(b, x, y, z, k=1.0, c=('orange', 'yellow')):
    r = b.r
    for i in range(4):
        a = i * 2.2 + r.random(); q = .13 * k if i else 0; h = (.95 if not i else .60) * k; b.lathe([(0, 0), (.16 * k, .10 * h), (.20 * k, .28 * h), (.13 * k, .60 * h), (.05 * k, .86 * h), (0, h)], f'neon:{c[0]}', x + q * cs(a), y + q * sn(a), z, 10)
    b.lathe([(0, 0), (.13 * k, .1 * k), (.14 * k, .2 * k), (.05 * k, .45 * k), (0, .55 * k)], f'neon:{c[1]}', x, y - .10 * k, z + .02, 10)
def torch(b, x, z, y=0, k=1.0, on=True, c=('orange', 'yellow')):
    """torch on a wall"""
    with b.at(x, y, z, k=k):
        b.box(0, -.06, -.3, .34, .14, .9, 'metal:iron', .04); b.beam((0, -.1, 0), (0, -.62, .10), .12, .12, 'metal:iron', .03); b.beam((0, -.45, -.75), (0, -.78, .62), .20, .20, 'wood_walnut', .05)
        with b.at(0, -.80, .62, rx=13): b.lathe([(.12, 0), (.30, .35), (.30, .45), (.24, .45), (.10, .15)], 'metal:iron', n=12); b.lathe([(0, .3), (.22, .32), (.2, .5), (0, .55)], 'paint:cocoa', n=10)
        if on: flame(b, 0, -.92, 1.06, 1.05, c); b.light(0, -1.3, 1.6, 1.3, 14)
def banner(b, x, z, w, h, c1='crimson', c2='amber', y=0, em='star', cut=True):
    """long cloth banner with a gold rod; z = top"""
    with b.at(x, y, z):
        b.tube([(-w / 2 - .3, -.32, 0), (w / 2 + .3, -.32, 0)], .09, 'metal:gold', 8); [(b.ball(s * (w / 2 + .35), -.32, 0, .15, .15, .15, 'metal:gold', 10, 6), b.beam((s * w * .36, 0, .1), (s * w * .36, -.34, .1), .08, .10, 'metal:iron', .02)) for s in (-1, 1)]
        wave = lambda u, v: -.32 - .10 * sn(v * 7 + u * 2) * v - .06 * sn(u * 9)
        lowp = lambda u: h - (0 if not cut else (.5 - abs(u - .5)) * w * .55)
        for (u0, u1, c, d) in ((0, .14, c2, 0), (.14, .86, c1, 0), (.86, 1, c2, 0)): b.sheet(lambda u, v: ((-w / 2 + (u0 + (u1 - u0) * u) * w), wave(u0 + (u1 - u0) * u, v), -v * lowp(u0 + (u1 - u0) * u)), 2 if c == c2 else 8, 14, f'cloth:{c}', t=.06, look=(0, -1, 0))
        if em:
            with b.at(0, -.47, -h * .42, rx=-2):
                if em == 'star': star_(b, 0, 0, 0, w * .27, f'cloth:{c2}', .05, .45)
                elif em == 'crown': q = w * .27; b.soft([(-q, -q * .5), (q, -q * .5), (q * 1.15, q * .7), (q * .5, q * .1), (0, q * .95), (-q * .5, q * .1), (-q * 1.15, q * .7)], .06, f'cloth:{c2}', .02)
                elif em == 'moon': q = w * .27; b.soft([(q * cs(t), q * sn(t)) for t in np.linspace(-1.9, 1.9, 16)][::1] + [(q * .42 + q * .78 * cs(t) - q * .1, q * .78 * sn(t)) for t in np.linspace(1.75, -1.75, 14)] if False else [(-q * cs(t), q * sn(t)) for t in np.linspace(-1.35, 1.35, 16)] + [(-q * .22 - (q * .0) + -q * .28 * cs(t), q * .97 * sn(t)) for t in np.linspace(1.35, -1.35, 12)], .06, f'cloth:{c2}', .02)
                elif em == 'cross': q = w * .10; r = w * .28; b.soft([(-q, -r), (q, -r), (q, -q), (r, -q), (r, q), (q, q), (q, r), (-q, r), (-q, q), (-r, q), (-r, -q), (-q, -q)], .06, f'cloth:{c2}', .02)
def flagpole(b, x, y, z, h, c='crimson', w=3.4, fh=2.0, c2=None, side=1):
    b.lathe([(.16, 0), (.12, .2), (.09, h), (.18, h + .06), (.20, h + .22), (0, h + .42)], 'metal:gold' if h < 9 else 'metal:steel', x, y, z, 10); f = lambda u, v: (x + side * (.1 + u * w), y + .26 * sn(u * 7) * (u + .15), z + h - .3 - v * fh - .22 * u)
    if c2: [b.sheet(lambda u, v, i=i: f(u, (i + v) / 3), 12, 2, f'cloth:{(c, c2, c)[i]}', t=.05) for i in range(3)]
    else: b.sheet(f, 14, 5, f'cloth:{c}', t=.05)
def pennant(b, x, y, z, h=2.6, w=2.6, c='crimson'):
    b.lathe([(.07, 0), (.05, h), (0, h + .1)], 'metal:gold', x, y, z, 8); b.sheet(lambda u, v: (x + .05 + u * w, y + .2 * sn(u * 6) * u, z + h - .15 - (.5 + (v - .5) * (1 - u * .94)) * 1.2), 10, 3, f'cloth:{c}', t=.05)
def barrel(b, x, y, z=0, r=.95, h=2.5, lying=0, mat='wood_oak', hoop='metal:iron', rz=0):
    def d():
        n = 14
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n + .012, 2 * math.pi * (i + 1) / n - .012; Z = np.linspace(0, h, 6); R = [r * (.82 + .18 * sn(math.pi * v / h)) for v in Z]; P, N, F, UV = [], [], [], []
            for v, q in zip(Z, R): P += [(q * cs(a0), q * sn(a0), v), (q * cs(a1), q * sn(a1), v)]; am = (a0 + a1) / 2; N += [(cs(am), sn(am), (v / h - .5) * .7)] * 2; UV += [(v, i * .5), (v, i * .5 + .4)]
            b.add(mat, P, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(5)], N, UV)
        for v in (.10, .34, .68, .92): q = r * (.82 + .18 * sn(math.pi * v)); b.lathe([(q - .03, -.12), (q + .035, -.12), (q + .035, .12), (q - .03, .12)], hoop, 0, 0, h * v, 20)
        for v, s in ((.07, -1), (h - .07, 1)): b.lathe([(0, v), (r * .84, v)] if s < 0 else [(r * .84, v), (0, v)], mat, n=16)
        b.lathe([(r * .80, h - .2), (r * .80, h), (r * .84, h)][::-1], mat, n=16)
    if lying:
        with b.at(x, y, z + r, rz=rz, rx=90):
            with b.at(0, 0, -h / 2): d()
    else:
        with b.at(x, y, z, rz=rz): d()
def crate(b, x, y, z=0, s=2.0, rz=0, mat='wood_oak', f='wood_walnut'):
    with b.at(x, y, z, rz=rz):
        b.box(0, 0, .05, s - .14, s - .14, s - .1, mat, .02); w = .30
        for q in (-1, 1):
            for p in (-1, 1): b.box(q * (s / 2 - w / 2), p * (s / 2 - w / 2), 0, w, w, s, f, .05)
        for a in (0, 90, 180, 270):
            with b.at(0, 0, 0, rz=a): [b.box(0, -s / 2 + .07, v, s - 2 * w, .16, w, f, .04) for v in (0, s - w)]; b.beam((-s / 2 + w, -s / 2 + .08, w), (s / 2 - w, -s / 2 + .08, s - w), .12, w * .9, f, .03, up=(0, -1, 0)); [b.box(0, -s / 2 + .08, v, s - 2 * w, .03, .04, 'paint:cocoa', .005) for v in (s * .36, s * .64)]
def sack(b, x, y, z=0, k=1.0, col='tan', open_=None):
    b.lathe([(0, 0), (.62, .02), (.78, .25), (.80, .65), (.66, 1.15), (.34, 1.42), (.26, 1.52), (.42, 1.80), (.30, 1.78), (.14, 1.55), (0, 1.5)] if not open_ else [(0, 0), (.62, .02), (.78, .25), (.80, .65), (.72, 1.1), (.80, 1.22), (.74, 1.30), (.62, 1.18), (0, 1.12)], f'cloth:{col}', x, y, z, 14) if k == 1 else [b.M.append(b.M[-1] @ np.diag([k, k, k, 1.])), sack(b, x / k, y / k, z / k, 1.0, col, open_), b.M.pop()]
    if open_ and k == 1: [b.ball(x + .5 * math.sqrt(i / 12) * cs(i * 2.4), y + .5 * math.sqrt(i / 12) * sn(i * 2.4), z + 1.2 + .1 * (1 - i / 12), .17, .17, .15, open_, 8, 5) for i in range(12)]
    elif k == 1: b.tube(ring(.29, 10, 0, z + 1.5) if x == y == 0 else [(p[0] + x, p[1] + y, p[2]) for p in ring(.29, 10, 0, z + 1.5)], .06, 'paint:brown', 6, closed=True)
def rock(b, x, y, z, rx, ry, rz, mat='stone_dark', seed=1, n=16, m=10, rough=.22, flat=True):
    """natural stone: a ball pushed in and out"""
    q = np.random.default_rng(seed); D = q.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; c = q.uniform(.62, .92, 9); ph = q.uniform(0, 6, (4, 3)); fr = q.uniform(1.2, 3.6, (4, 3)); P = []
    for i in range(m + 1):
        for j in range(n + 1):
            a, t = math.pi * i / m, 2 * math.pi * (j % n) / n; u = A([sn(a) * cs(t), sn(a) * sn(t), -cs(a)]); s = 1.0
            for d, k in zip(D, c):
                v = u @ d
                if v * s > k: s = k / v
            s *= 1 + rough * .35 * sum(sn(u @ f * 2 + p[0]) for f, p in zip(fr, ph)) / 4; P.append(u * s)
    G = A(P).reshape(m + 1, n + 1, 3) * (rx, ry, rz); du = np.roll(G[:, :-1], -1, 1) - np.roll(G[:, :-1], 1, 1); du = np.concatenate([du, du[:, :1]], 1); dv = np.gradient(G, axis=0); N = np.cross(du, dv); N[0], N[-1] = (0, 0, -1), (0, 0, 1); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; P = G.reshape(-1, 3); N = N.reshape(-1, 3); N = np.where(((N * P).sum(1) < 0)[:, None], -N, N); F = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(m) for j in range(n)]; F = [(f[0], f[2], f[3]) if f[0] < n + 1 else f[:3][:2] + (f[3],) if f[0] >= (m - 1) * (n + 1) else f for f in F]; b.solid(mat, P + (x, y, z), F, N)
def rocks(b, L, mat='stone_dark'):
    """many stones: L = [(x, y, z, rx, ry, rz), ...] (middle point and half sizes)"""
    [rock(b, *p, mat=mat, seed=i + int(abs(p[0]) * 7)) for i, p in enumerate(L)]
def wheel(b, x, y, z, r, w=.4, sp=10, mat='wood_walnut', rim='metal:iron', rz=0):
    """wagon wheel, stands upright; axle along y"""
    with b.at(x, y, z, rz=rz, rx=90):
        b.lathe([(r * .84, -w / 2), (r * .97, -w / 2), (r * .97, w / 2), (r * .84, w / 2), (r * .84, -w / 2)], mat, n=28); b.lathe([(r * .96, -w * .46), (r, -w * .46), (r, w * .46), (r * .96, w * .46)], rim, n=28); b.lathe([(0, -w * .8), (r * .16, -w * .8), (r * .2, -w * .3), (r * .2, w * .3), (r * .16, w * .8), (0, w * .8)], mat, n=16); [b.beam((r * .15 * cs(a), r * .15 * sn(a), 0), (r * .88 * cs(a), r * .88 * sn(a), 0), .16 * r / 1.5, .2, mat, .03) for a in np.linspace(0, 2 * math.pi, sp, endpoint=False)]
def ivy(b, P, w=1.0, dens=9, mats=('leaf:leaf', 'leaf:dleaf', 'leaf:leaf'), L=.55, y=-.12):
    """climbing plant on a wall (front at -y): P = line of (x, z) points"""
    P = [A(p, float) for p in P]; r = b.r
    for p, q in zip(P[:-1], P[1:]):
        n = max(2, int(np.linalg.norm(q - p) * dens * w)); b.tube([(p[0], y + .03, p[1]), ((p[0] + q[0]) / 2 + .1, y, (p[1] + q[1]) / 2), (q[0], y + .03, q[1])], .05, 'wood_bark', 5)
        for i in range(n): c = p + (q - p) * r.random(); leaf1(b, (c[0] + r.gauss(0, .36) * w, y - r.uniform(0, .22), c[1] + r.gauss(0, .30) * w), (r.uniform(-1, 1), -.35, r.uniform(-1.3, .35)), (0, -1, .3), L * r.uniform(.7, 1.2), L * .72, r.choice(mats), .22)
def timber(b, L, H, xs=(), zs=(), braces=(), mat='wood_dark', w=.55, y=0, t=.22):
    """wooden beams on a wall: xs upright posts, zs lying beams, braces = (x0, z0, x1, z1)"""
    [b.box(x, y - t / 2 + .02, 0, w, t, H, mat, .05) for x in xs]; [b.box(0, y - t / 2, z, L, t + .06, w, mat, .05) for z in zs]; [b.beam((x0, y - t / 2 + .05, z0), (x1, y - t / 2 + .05, z1), t * .8, w * .8, mat, .04, up=(0, -1, 0)) if False else b.beam((x0, y - t / 2 + .04, z0), (x1, y - t / 2 + .04, z1), w * .8, t * .8, mat, .04, up=(0, -1, 0)) for x0, z0, x1, z1 in braces]
def path_(b, pts, w=3.2, mat='stone', seed=3):
    """stepping stones"""
    r = np.random.default_rng(seed)
    for x, y in pts: n = 9; a = np.linspace(0, 2 * math.pi, n, endpoint=False); k = r.uniform(.8, 1.1, n) * w / 2; b.M.append(b.M[-1] @ np.array([[1, 0, 0, x + r.uniform(-.2, .2)], [0, 0, 1, y], [0, -1, 0, .22], [0, 0, 0, 1.]])); b.soft([(q * cs(t), q * .72 * sn(t)) for q, t in zip(k, a)], .26, mat, .07); b.M.pop()
def pine(b, x, y, z=0, h=13, r=4.2, n=6, snow=False, mats=('leaf:dleaf', 'leaf:dleaf', 'leaf:leaf')):
    R = b.r; b.lathe([(h * .045, 0), (h * .03, h * .3), (h * .008, h * .96)], 'wood_bark', x, y, z, 10)
    for i in range(n):
        q = i / n; zz = z + h * (.17 + .76 * q); rr = r * (1 - q) ** .85 + .25; m = int(20 * (1 - q) + 9)
        for j in range(m):
            a = 2 * math.pi * j / m + R.random() * .3; u = A([cs(a), sn(a), 0]); L = rr * R.uniform(.85, 1.1)
            for k in range(3 if rr > 1.2 else 2): p = A([x, y, zz + h * .06]) + u * L * (.10 + .30 * k) + A([0, 0, -L * .10 * k]); leaf1(b, p, u + A([R.uniform(-.25, .25), R.uniform(-.25, .25), -.34]), (0, 0, 1), L * .46, L * .22, R.choice(mats) if not snow or k == 0 or j % 3 else 'paint:snow', .16)
def tree(b, x, y, z=0, h=13, R=6.5, n=1300, mats=('leaf:leaf', 'leaf:leaf', 'leaf:dleaf'), seed=3, L=.75): cherry(b, x, y, z, h, R, n, mats, L, seed)
def grass(b, L, h=.9, n=9, mats=('leaf:grassy', 'leaf:leaf')):
    r = b.r
    for x, y in L: [leaf1(b, (x + r.gauss(0, .22), y + r.gauss(0, .22), 0), (r.uniform(-.5, .5), r.uniform(-.5, .5), 1), (r.uniform(-1, 1), r.uniform(-1, 1), .1), h * r.uniform(.6, 1.1), .16, r.choice(mats), .3) for _ in range(n)]
def mush(b, x, y, z=0, r=1.0, h=1.4, cap='paint:hotred', dot='paint:white', stem='paint:cream', nd=9, lean=0):
    with b.at(x, y, z, rx=lean):
        b.lathe([(0, 0), (r * .42, 0), (r * .36, h * .2), (r * .28, h * .7), (r * .32, h)], stem, n=18); b.lathe([(r * .30, h * .96), (r * .96, h * .90), (r * 1.0, h * .96), (r * .98, h * 1.0 + r * .10), (r * .84, h + r * .40), (r * .55, h + r * .64), (r * .25, h + r * .74), (0, h + r * .76)], cap, n=28, sharp=60); g = 2.399
        for i in range(nd):
            q = math.sqrt((i + .15) / nd) * .92; a = i * g; e = r * .98 * q; zz = h + r * .76 * math.sqrt(max(0, 1 - q * q)) ** 1.05; nn = unit((cs(a) * q, sn(a) * q, .9 * math.sqrt(max(.02, 1 - q * q)) + .12)); k = r * (.17 if i % 2 else .12) * (1.15 - .4 * q); u = unit(np.cross(nn, (0, 0, 1.01))) if q > .05 else A([1., 0, 0]); w = np.cross(nn, u); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = u, w, nn, A([e * cs(a), e * sn(a), zz]) - nn * k * .18; b.M.append(b.M[-1] @ m); b.lathe([(k, 0), (k * .92, k * .28), (k * .5, k * .46), (0, k * .5)], dot, n=14, sharp=70); b.M.pop()
def crystal(b, x, y, z, h, r, c='gem:cyan', rx=0, rz=0, n=6):
    with b.at(x, y, z, rz=rz, rx=rx): b.lathe([(0, 0), (r * .72, 0), (r, h * .16), (r * .86, h * .72), (0, h)], c, n=n, sharp=5)
def crystals(b, x, y, z, k=1.0, c='gem:cyan', n=7, seed=1):
    r = np.random.default_rng(seed); crystal(b, x, y, z, 2.6 * k, .52 * k, c)
    for i in range(n): a = 360 * i / n + r.uniform(-15, 15); crystal(b, x + .45 * k * cs(rad(a)), y + .45 * k * sn(rad(a)), z, r.uniform(1.0, 2.0) * k, r.uniform(.22, .38) * k, c, rx=r.uniform(22, 46), rz=a + 90)
def ladder(b, p, q, w=1.6, mat='wood_oak', gap=1.0):
    p, q = A(p, float), A(q, float); d = unit(q - p); s = unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))) if abs(d[2]) > .3 else A([1., 0, 0]); s = A([1., 0, 0]) if abs(d[0]) < .5 else s; n = int(np.linalg.norm(q - p) / gap); [b.beam(p + s * k * w / 2, q + s * k * w / 2, .2, .26, mat, .05) for k in (-1, 1)]; [b.tube([p + d * (i + .5) * gap - s * w / 2, p + d * (i + .5) * gap + s * w / 2], .09, mat, 7) for i in range(n)]
def chain(b, p, q, sag=.5, r=.12, mat='metal:iron', L=.42):
    P = cords(p, q, sag, 40); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(3, int(D[-1] / (L * .72)))
    for i in range(n):
        s = (i + .5) / n * D[-1]; c = A([np.interp(s, D, [p_[k] for p_ in P]) for k in range(3)]); e = A([np.interp(min(D[-1], s + .1), D, [p_[k] for p_ in P]) for k in range(3)]) - A([np.interp(max(0, s - .1), D, [p_[k] for p_ in P]) for k in range(3)]); e = unit(e); u = unit(np.cross(e, (0, 0, 1) if abs(e[2]) < .9 else (1, 0, 0))); u = u if i % 2 else np.cross(e, u); b.tube([c + e * L * .5 * cs(t) + u * L * .30 * sn(t) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], r * .5, mat, 5, closed=True)
def neon(b, t, x, y, z, h, c='pink', font='FredokaOne', width=None, back=None):
    """glowing letters"""
    w = b.text(t, x, y - .12, z, h, f'neon:{c}', .12, font, width)
    if back: b.text(t, x, y - .02, z - h * .02, h * 1.04, back, .12, font, width and width * 1.04)
    return w
def ntube(b, P, c='pink', r=.09, closed=False): b.tube(P, r, f'neon:{c}', 7, closed=closed)
def nrect(b, x, z, w, h, y=0, c='pink', r=.09): ntube(b, [(x + px, y - r, z + pz) for px, pz in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))], c, r, True)
def hang_lamp(b, x, y, z, L=1.0, c='metal:iron', k=1.0, e=1.2):
    """old lantern on a chain; z = top"""
    chain(b, (x, y, z), (x, y + .001, z - L), 0, .10, c, .34) if L > .5 else None; b.lathe([(.08 * k, 0), (.42 * k, -.26 * k), (.42 * k, -.34 * k), (.30 * k, -.34 * k)], c, x, y, z - L, 6, sharp=10); b.lathe([(.27 * k, -.33 * k), (.23 * k, -1.0 * k)][::-1], 'lamp', x, y, z - L, 6, sharp=10); b.lathe([(0, -1.14 * k), (.32 * k, -1.12 * k), (.32 * k, -.99 * k), (.2 * k, -.97 * k)], c, x, y, z - L, 6, sharp=10); [b.beam((x + .28 * k * cs(a), y + .28 * k * sn(a), z - L - .32 * k), (x + .26 * k * cs(a), y + .26 * k * sn(a), z - L - 1.0 * k), .05, .05, c, .01) for a in np.arange(6) * math.pi / 3]; b.light(x, y, z - L - .7 * k, e, 13)
def bench(b, x, y, z=0, w=5, rz=0, mat='wood_oak', back=False):
    with b.at(x, y, z, rz=rz):
        [b.box(0, -.35 + i * .48, 1.5, w, .44, .18, mat, .05) for i in range(2)]; [b.box(s * (w / 2 - .5), -.1, 0, .28, .9, 1.5, mat, .05) for s in (-1, 1)]
        if back: [b.beam((s * (w / 2 - .5), .42, 1.5), (s * (w / 2 - .5), .72, 3.2), .24, .2, mat, .04) for s in (-1, 1)]; [b.beam((-w / 2, .52 + i * .14, 2.1 + i * .7), (w / 2, .52 + i * .14, 2.1 + i * .7), .14, .44, mat, .05) for i in range(2)]
def table(b, x, y, z=0, w=4, d=2.4, h=2.4, mat='wood_oak', rz=0):
    with b.at(x, y, z, rz=rz): n = max(2, round(d / .7)); [b.box(0, -d / 2 + (i + .5) * d / n, h - .2, w, d / n - .03, .22, mat, .05) for i in range(n)]; [b.box(s * (w / 2 - .4), q * (d / 2 - .35), 0, .28, .28, h - .2, mat, .05) for s in (-1, 1) for q in (-1, 1)]; [b.box(s * (w / 2 - .4), 0, h - .6, .16, d - .6, .36, mat, .03) for s in (-1, 1)]
def hay(b, x, y, z=0, w=3.2, d=1.7, h=1.6, rz=0):
    with b.at(x, y, z, rz=rz):
        b.box(0, 0, 0, w, d, h, 'thatch', .16); [b.tube([(q * w, -d / 2 - .02, .04), (q * w, -d / 2 - .02, h - .04), (q * w, -d / 2 + .1, h + .02), (q * w, d / 2 - .1, h + .02), (q * w, d / 2 + .02, h - .04), (q * w, d / 2 + .02, .04)], .04, 'paint:brown', 5) for q in (-.25, .25)]; r = b.r
        for _ in range(46): a = r.choice((0, 1, 2)); p = (r.uniform(-w / 2, w / 2), -d / 2 - .01, r.uniform(.1, h)) if a == 0 else (r.uniform(-w / 2, w / 2), r.uniform(-d / 2, d / 2), h) if a == 1 else (r.choice((-1, 1)) * w / 2, r.uniform(-d / 2, d / 2), r.uniform(.1, h)); leaf1(b, p, (r.uniform(-1, 1), r.uniform(-1, .3), r.uniform(-.3, 1)), (0, -.4, 1), .5, .07, 'leaf:crust', .1)
def fence(b, p, q, h=3.0, mat='wood_oak', gap=5.0, n=2):
    """farm fence"""
    p, q = A(p, float), A(q, float); L = np.linalg.norm(q - p); m = max(1, round(L / gap)); [b.box(*(p + (q - p) * i / m), .5, .5, h + .4, mat, .08) for i in range(m + 1)]; [b.beam(p + (0, 0, h * (.35 + .52 * i / max(1, n - 1))), q + (0, 0, h * (.35 + .52 * i / max(1, n - 1))), .2, .42, mat, .05) for i in range(n)]
def glasswall(b, w, h, nx, nz, col='metal:dark', f=.24, z=0, y=0, base=0, inn=None, d=.4):
    """big shop window wall"""
    b.box(0, y + d / 2, z, w, d, f + base, col, .04); b.box(0, y + d / 2, z + h - f, w, d, f, col, .04); [b.box(-w / 2 + f / 2 + (w - f) * i / nx, y + d / 2, z, f, d, h, col, .04) for i in range(nx + 1)]; [b.box(0, y + d / 2, z + base + (h - base) * i / nz - f * .35, w, d * .7, f * .7, col, .03) for i in range(1, nz)]; pane(b, w - f, h - f - base, y + d / 2, z=z + base + f * .5)
def car_sign(b): pass
def roundwin(b, x, z, r, y=0, frame='wood_dark', glass='glow', bars=2):
    """round window: ring, glass and bars"""
    with b.at(x, y, z, rx=90): b.lathe([(r * .86, -.05), (r * .86, .30), (r * .92, .36), (r * 1.14, .36), (r * 1.2, .28), (r * 1.2, -.05)], frame, n=32); b.lathe([(r * .9, .10), (0, .10)], glass, n=32)
    for i in range(bars): a = math.pi * i / bars + (0 if bars % 2 == 0 else math.pi / 2); b.beam((x - r * .9 * cs(a), y - .18, z - r * .9 * sn(a)), (x + r * .9 * cs(a), y - .18, z + r * .9 * sn(a)), r * .10, .12, frame, .02, up=(0, -1, 0))
def nook(b, x, z, w, h, y=0, round_=True, frame='stone_white', bars='wood_dark', lit=True, nx=2, nz=3, fw=.5, out=.42, rise=None):
    """window that sits on a wall (no hole needed): thick frame, bars, glass"""
    q = arched(w, h, rise) if round_ else rect(-w / 2, 0, w / 2, h); P = [(x + p[0], y, z + p[1]) for p in q]; P = [P[1]] + P[2:] + [P[0]] if round_ else [P[1], P[2], P[3], P[0]]
    b.sweep([(-.06, -.3), (-.06, out * .8), (.03, out), (fw - .08, out), (fw, out * .8), (fw, -.3)], P, (0, -1, 0), frame); b.box(x, y - out * .6, z - .34, w + 2 * fw + .3, out * 1.2 + .5, .36, frame, .07); g = 'glow' if lit else 'paint:slate'; b.add(g, [(p[0], y - .05, p[2]) for p in P], [tuple(range(len(P)))], [(0, -1, 0)] * len(P)); H = h - ((w / 2 if rise is None else rise) if round_ else 0)
    for i in range(1, nx): v = -w / 2 + w * i / nx; zz = h if not round_ else (H + math.sqrt(max(0, (w / 2) ** 2 - v * v)) if rise is None else H + (h - H) * .9); b.box(x + v, y - .12, z, .13, .14, zz, bars, .03)
    [b.box(x, y - .12, z + H * i / nz - .06, w, .13, .12, bars, .03) for i in range(1, nz + (1 if round_ else 0))]
def cloud_smoke(b, x, y, z, n=5, k=1.0, mat='paint:lgrey'): [b.ball(x + .5 * i * k * .7, y + .15 * sn(i * 2) * k, z + i * .95 * k, (.45 + i * .16) * k, (.45 + i * .16) * k, (.42 + i * .13) * k, mat, 14, 9) for i in range(n)]
