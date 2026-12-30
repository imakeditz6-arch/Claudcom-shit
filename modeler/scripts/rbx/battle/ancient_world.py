"""ancient_world.py: finished pieces for ancient and medieval scenes: walls, gate, temples, ruins, castle, village, bridges, trees, rocks.
Every function draws one piece, fronts look at -y. Use the names with S.put('Ancient_Gate', x, y, rz), or call one inside your own @building: Ancient_Gate(b)"""
import os, sys, math, random
import numpy as np
from base import *
from more import *
from mathutils import Matrix as _M, Matrix as Mx
from skimage.measure import marching_cubes
import tex_anc
PIECES = {}
def ready(**o):
    def d(f): PIECES[f.__name__] = f; f.opt = o; return f
    return d
SA, SL, SM, RE, GB, GD = 'ashlar_sand', 'ashlar_light', 'plaster_sand', 'relief_sand', 'glaze_blue', 'metal:gold'
class Clay:
    def __init__(s, lo, hi, v=.3): s.v = v; s.lo = A(lo, float); n = np.ceil((A(hi, float) - s.lo) / v).astype(int) + 1; s.X, s.Y, s.Z = np.meshgrid(*(s.lo[i] + np.arange(n[i]) * v for i in range(3)), indexing='ij'); s.d = np.full(s.X.shape, 1e3)
    def put(s, q, k=.3, cut=False):
        if cut: a, b = s.d, -q; h = np.clip(.5 - .5 * (b - a) / k, 0, 1); s.d = a * h + b * (1 - h) + k * h * (1 - h) if False else np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
        else: s.d = np.minimum(s.d, q) - np.maximum(k - np.abs(s.d - q), 0) ** 2 / (4 * k)
        return s
    def loc(s, c, rz=0, rx=0, ry=0):
        x, y, z = s.X - c[0], s.Y - c[1], s.Z - c[2]; a = -rad(rz); x, y = x * cs(a) - y * sn(a), x * sn(a) + y * cs(a); a = -rad(rx); y, z = y * cs(a) - z * sn(a), y * sn(a) + z * cs(a); a = -rad(ry); x, z = x * cs(a) + z * sn(a), -x * sn(a) + z * cs(a); return x, y, z
    def egg(s, c, r, k=.3, cut=False, **t): x, y, z = s.loc(c, **t); q = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-9; g = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-9; return s.put(q * (q - 1) / g, k, cut)
    def rod(s, p, q, r0, r1=None, k=.3, cut=False):
        r1 = r0 if r1 is None else r1; p, q = A(p, float), A(q, float); d = q - p; x, y, z = s.X - p[0], s.Y - p[1], s.Z - p[2]; t = np.clip((x * d[0] + y * d[1] + z * d[2]) / max(1e-9, d @ d), 0, 1); return s.put(np.sqrt((x - d[0] * t) ** 2 + (y - d[1] * t) ** 2 + (z - d[2] * t) ** 2) - (r0 + (r1 - r0) * t), k, cut)
    def rods(s, P, R, k=.3): [s.rod(P[i], P[i + 1], R[i], R[i + 1], k) for i in range(len(P) - 1)]; return s
    def block(s, c, h, r=.2, k=.2, cut=False, taper=0, **t):
        x, y, z = s.loc(c, **t); f = 1 - taper * np.clip((z + h[2]) / (2 * h[2]), 0, 1); q = [np.abs(x) - h[0] * f + r, np.abs(y) - h[1] * f + r, np.abs(z) - h[2] + r]; return s.put(np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r, k, cut)
    def crag(s, c, r, seed=1, n=13, k=.14, soft=.10, cut=False):
        """natural rock with broken flat faces"""
        q = np.random.default_rng(seed); D = q.normal(size=(n * 6, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; L = [D[0]]
        for d in D[1:]:
            if len(L) < n and max(d @ e for e in L) < .62: L.append(d)
        x, y, z = (s.X - c[0]) / r[0], (s.Y - c[1]) / r[1], (s.Z - c[2]) / r[2]; m = np.full(x.shape, -9.); kk = soft
        for d in L: b = x * d[0] + y * d[1] + z * d[2] - q.uniform(.68, .92); m = np.maximum(m, b) + np.maximum(kk - np.abs(m - b), 0) ** 2 / (4 * kk)
        return s.put(m * min(r), k, cut)
    def sym(s, fn): fn(1); fn(-1); return s
    def done(s, b, mat, wear=.0, seed=1):
        d = s.d
        if wear: r = np.random.default_rng(seed); W = [(r.normal(size=3) * f, r.uniform(0, 6.3), a) for f, a in ((.5, 1), (.9, .7), (1.7, .5), (2.6, .35)) for _ in range(3)]; d = d + wear * sum(a * np.sin(s.X * w[0] + s.Y * w[1] + s.Z * w[2] + p) for w, p, a in W) / 3
        d = np.pad(d, 1, constant_values=9.); V, F, N, _ = marching_cubes(d.astype('f4'), 0, spacing=(s.v,) * 3, gradient_direction='ascent'); V = V + s.lo - s.v; e = V[F]; fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); ok = np.linalg.norm(fn, axis=1) > 1e-7; F, fn = F[ok], fn[ok]
        if (fn * N[F].sum(1)).sum() < 0: F = F[:, ::-1]; fn = -fn
        ax = np.abs(fn).argmax(1); key = np.stack([F.ravel(), np.repeat(ax, 3)], 1); u, inv = np.unique(key, axis=0, return_inverse=True); P = V[u[:, 0]]; UV = np.where((u[:, 1] == 0)[:, None], P[:, [1, 2]], np.where((u[:, 1] == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]])); b.add(mat, P, inv.reshape(-1, 3).tolist(), N[u[:, 0]], UV if ':' not in mat else None); return len(F)
def crown(b, L, y, z, m=SA, gap=3.4, t=1.2, k=1.0, base=1.6):
    """stepped battlement along x, outside looks to -y; y = outer face"""
    n = max(1, round(L / gap)); g = L / n; b.box(0, y + t / 2, z, L, t, base, m, .05); b.box(0, y + t / 2 - .08, z, L, t + .16, .34, 'stone_white', .05)
    for i in range(n): x = -L / 2 + (i + .5) * g; b.box(x, y + t / 2, z + base - .02, g * .74, t, .8 * k, m, .06); b.box(x, y + t / 2, z + base + .76 * k, g * .48, t, .8 * k, m, .06); b.box(x, y + t / 2, z + base + 1.52 * k, g * .24, t, .7 * k, m, .05)
def batter(b, w, d, h, out, m=SA, z=0, close=True): b.sweep([(-.6, 0), (out, 0), (out * .12, h), (-.6, h)], [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)], (0, 0, 1), m, closed=True)       # sloped foot of a wall
def strip(b, L, z, h, y, m=RE, t=.22, rim='stone_white', e=.3): b.box(0, y - t / 2 + .02, z, L, t, h, m, .02); rim and [b.box(0, y - t / 2 - .06, z + q, L, t + .16, e, rim, .06) for q in (-e, h)]
def arch_stones(b, w, h, y, m='stone_white', n=17, wd=1.3, out=.35, rise=None):
    """ring of wedge stones around an arch"""
    P = arched(w, h, rise, 60)[2:]; L = [P[round(i * 60 / n)] for i in range(n + 1)]; c = (0, h - w / 2 if rise is None else h - (w * w / 4 + rise * rise) / (2 * rise)); o = lambda p, q: (c[0] + (p[0] - c[0]) * (1 + q / math.dist(p, c)), c[1] + (p[1] - c[1]) * (1 + q / math.dist(p, c)))
    for i in range(n): a, e = L[i], L[i + 1]; g = .02; big = wd * (1.35 if i == n // 2 else 1.0 if i % 2 else .86); mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); a, e = mix(a, e, g), mix(a, e, 1 - g); z = [a, e, o(e, big), o(a, big)]; b.M.append(b.M[-1] @ np.array([[1, 0, 0, 0], [0, 1, 0, y - out - (.14 if i == n // 2 else 0)], [0, 0, 1, 0], [0, 0, 0, 1.]])); b.soft(z, out + .3, m, .08); b.M.pop()
    zz = c[1]; [b.box(s * (w / 2 + wd / 2), y - out / 2 + .1, i * zz / max(1, round(zz / 1.8)), wd * (1.0 if i % 2 else .82), out + .2, zz / max(1, round(zz / 1.8)) - .05, m, .08) for s in (-1, 1) for i in range(max(1, round(zz / 1.8)))]
def bowl(b, x, y, z, r=1.3, h=3.4, m=SM, fire=True, k=1.0, e=1.6):
    """fire bowl on a stone foot"""
    b.lathe([(0, 0), (r * .9, 0), (r * .9, .3), (r * .62, .5), (r * .40, h * .3), (r * .36, h * .62), (r * .6, h * .78), (r * 1.05, h * .88), (r * 1.12, h), (r * .95, h), (r * .8, h * .93), (0, h * .92)], m, x, y, z, 28); b.lathe([(r * 1.0, 0), (r * 1.16, .04), (r * 1.16, .22), (r * 1.0, .26)], GD, x, y, z + h * .86, 28)
    if fire: b.lathe([(0, 0), (r * .85, 0), (0, .4)], 'paint:cocoa', x, y, z + h * .92, 14); [flame(b, x + r * .4 * cs(a), y + r * .4 * sn(a), z + h * .93, 1.5 * r * k) for a in (.4, 2.5, 4.6)]; flame(b, x, y, z + h * .94, 2.3 * r * k); b.light(x, y, z + h + 1.6 * r, e, 24, (1, .62, .28))
def disc_sun(b, x, y, z, r, m=GD):
    """gold sun on a wall (looks to -y)"""
    b.M.append(b.M[-1] @ np.array([[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]])); b.soft([(r * .56 * cs(a), r * .56 * sn(a)) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], .3, m, .12); [b.soft([(r * q * cs(a + d), r * q * sn(a + d)) for q, d in ((.62, -.10), (1.0 if i % 2 else .84, 0), (.62, .10))], .22, m, .05) for i, a in enumerate(np.arange(16) * math.pi / 8)]; b.M.pop()
def lion(b, m=SM, gold=True, v=.30, wear=.05, seed=3):
    """lying guardian lion, head to -y, about 9 wide, 19 long, 13 high, on a stone block"""
    b.box(0, 0, 0, 9.6, 20, 1.2, SA, .12); b.box(0, 0, 1.2, 8.8, 19, 1.5, SA, .1); [strip(b, 19 if a % 180 else 8.8, 1.35, 1.1, -(4.4 if a % 180 else 9.5), RE, .14, None) if False else None for a in (0, 90)]
    c = Clay((-4.6, -10.2, 2.4), (4.6, 10.4, 14.6), v); z = 2.7
    c.egg((0, 2.2, z + 3.0), (2.7, 6.4, 3.0), .5).egg((0, -2.6, z + 3.6), (2.75, 3.4, 3.5), 1.0).egg((0, 6.4, z + 2.9), (2.9, 3.0, 2.8), 1.0)
    c.sym(lambda s: (c.egg((s * 2.3, 5.6, z + 2.0), (1.45, 3.1, 2.3), .5), c.rod((s * 2.7, 6.4, z + .75), (s * 2.9, 1.6, z + .65), .85, .72, .4), c.egg((s * 2.9, .9, z + .65), (1.0, 1.25, .72), .3), c.rods([(s * 1.9, -3.0, z + 2.4), (s * 2.0, -4.4, z + 1.0), (s * 2.0, -8.0, z + .85)], [1.35, 1.0, .85], .5), c.egg((s * 2.0, -8.5, z + .75), (1.12, 1.35, .82), .3)))
    c.sym(lambda s: [c.rod((s * 2.0 + t * .52, -8.7, z + .35), (s * 2.0 + t * .52, -8.0, z + 1.25), .10, .06, .12, True) for t in (-1, 0, 1)])
    c.rods([(0, 8.6, z + 2.2), (1.4, 9.6, z + 1.2), (3.4, 8.6, z + .5), (3.9, 6.0, z + .5), (3.9, 4.2, z + .7)], [.5, .42, .38, .36, .55], .2)
    hz = z + 8.0; hy = -4.6                                                         # mane and head
    c.egg((0, hy + 1.6, hz - .6), (3.35, 2.4, 3.7), .5); c.egg((0, hy + .4, hz - 3.4), (2.5, 2.0, 3.0), .8)
    for r_, n, y, ln in ((3.2, 15, hy + .5, 1.5), (2.75, 13, hy - .35, 1.2)):
        for i in range(n): a = 2 * math.pi * (i + .5) / n; p = (sn(a) * r_ * .82, y, hz - .4 + cs(a) * r_ * .95); q = (sn(a) * (r_ + ln * .7), y + .35, hz - .4 + cs(a) * (r_ + ln * .8) - .35); c.rod(p, q, .52, .20, .16)
    c.egg((0, hy - .6, hz + .15), (2.05, 1.8, 2.15), .3); c.egg((0, hy - 2.1, hz - .55), (1.15, 1.25, .95), .35); c.block((0, hy - 2.5, hz - 1.15), (.92, .85, .42), .25, .3); c.rod((0, hy - 1.7, hz + .9), (0, hy - 2.95, hz - .05), .62, .50, .3); c.egg((0, hy - 3.25, hz - .12), (.52, .30, .30), .1)
    c.sym(lambda s: (c.egg((s * 1.05, hy - 2.0, hz + .55), (.55, .40, .34), .12, True), c.egg((s * 1.03, hy - 1.95, hz + .52), (.40, .32, .27), .06), c.rod((s * .45, hy - 2.15, hz + .95), (s * 1.6, hy - 1.7, hz + 1.25), .30, .24, .2), c.egg((s * .5, hy - 2.95, hz - .7), (.62, .55, .42), .2), c.egg((s * 1.75, hy - .2, hz + 2.1), (.62, .38, .75), .2), c.egg((s * 1.72, hy - .55, hz + 2.1), (.36, .26, .46), .1, True)))
    c.rod((-.75, hy - 3.05, hz - 1.02), (.75, hy - 3.05, hz - 1.02), .07, .07, .1, True); c.rod((0, hy - 3.6, hz - .4), (0, hy - 3.4, hz - 1.0), .07, .07, .1, True); c.done(b, m, wear, seed)
    if gold: b.lathe([(2.9, 0), (3.25, .1), (3.3, .9), (2.95, 1.0)], GD, 0, hy + 1.6, z + 3.6, 36, sy=.88) if False else [b.box(0, s_ * 9.52, 1.62, 8.0, .12, .66, GD, .03) for s_ in (-1, 1)]
def rubble(b, x, y, r, n, m=SA, seed=1, k=1.0):
    q = random.Random(seed)
    for i in range(n): a, d = q.uniform(0, 6.3), r * q.random() ** .7; w, e, h = (q.uniform(.8, 2.4) * k for _ in range(3)); b.M.append(b.M[-1] @ np.array(Mx_(x + d * cs(a), y + d * sn(a), h * .10, q.uniform(0, 360), q.uniform(-22, 22), q.uniform(-22, 22)))); b.box(0, 0, 0, w, e, h * .7, m, .12); b.M.pop()
def Mx_(x, y, z, rz, rx, ry): return _M.Translation((x, y, z)) @ _M.Rotation(rad(rz), 4, 'Z') @ _M.Rotation(rad(rx), 4, 'X') @ _M.Rotation(rad(ry), 4, 'Y')
WZ, WD = 24.0, 12.0
def wallbody(b, L, H=WZ, d=WD): b.box(0, 0, 0, L, d, H - .3, SA, .01); b.box(0, 0, H - .3, L, d - .1, .3, 'pavement', .01)
def buttress(b, x, y, top=19.5, fire=False, w=4.6):
    with b.at(x, y): b.box(0, -.9, 0, w, 2.4, top, SA, .1); b.box(0, -1.4, 0, w + .9, 3.4, 5.0, 'ashlar_dark' if False else SA, .15); b.sweep([(0, 0), (.95, 0), (.95, .5), (.1, 2.2), (0, 2.2)], [(-w / 2, -1.2, top - .02), (w / 2, -1.2, top - .02)], (0, 0, 1), 'stone_white'); b.box(0, -.4, top - .02, w - .1, 1.6, 2.1, SA, .05); fire and torch(b, 0, 10.6, -2.1, 1.5)
@ready(view=(-28, 14))
def Ancient_Wall(b):
    """48 studs of wall, 12 deep, the walk on top is 24 high"""
    L = 48; wallbody(b, L)
    for a, y in ((0, -WD / 2), (180, -WD / 2)):
        with b.at(0, 0, 0, rz=a):
            b.sweep([(-.6, 0), (2.2, 0), (.2, 7.5), (-.6, 7.5)], [(-L / 2, y, 0), (L / 2, y, 0)], (0, 0, 1), SA); b.box(0, y - .1, 7.4, L, .7, .5, 'stone_white', .08); strip(b, L, 14.6, 4.6, y); a == 0 and strip(b, L, 20.6, 1.5, y, GB, .2, None)
            [buttress(b, x, y, 19.5, a == 0 and x != 0) for x in (-16, 0, 16)]
    crown(b, L, -WD / 2 - .4, WZ, gap=4.0, t=1.6, k=1.25, base=2.2); b.box(0, WD / 2 - .4, WZ, L, 1.0, 1.7, SA, .06); b.box(0, WD / 2 - .4, WZ + 1.7, L, 1.4, .35, 'stone_white', .08)
    [(b.box(x, -WD / 2 - 1.2, WZ - 1.0, 1.0, 2.6, .8, 'stone_white', .1)) for x in (-20, 20)]; banner(b, -8, 19.8, 4.4, 9.5, 'royal', 'gold', -WD / 2 - .3); banner(b, 8, 19.8, 4.4, 9.5, 'crimson', 'gold', -WD / 2 - .3); rocks(b, [(-21, -9.6, 0, 1.3, 1.0, .9), (4.6, -9.9, 0, .9, .8, .6)], 'stone')
@ready(view=(-28, 14))
def Ancient_Wall_Broken(b):
    """old broken part of the wall, 48 long"""
    q = random.Random(4); L = 48; n = 16; w = L / n; H = [24, 24, 22.5, 21, 21.8, 17.5, 14, 10.5, 7.2, 9.5, 12.5, 16, 19.5, 21.5, 24, 24]
    for i, h in enumerate(H):
        x = -L / 2 + (i + .5) * w; b.box(x, 0, 0, w + (.02), WD, h, SA, .04)
        for j in range(3): b.box(x + q.uniform(-.5, .5), -4 + j * 4 + q.uniform(-.4, .4), h - .1, w * q.uniform(.7, 1.05), 3.4, q.uniform(.5, 1.7) if h < 24 else .1, SA, .1)
    for a in (0, 180):
        with b.at(0, 0, 0, rz=a): y = -WD / 2; b.sweep([(-.6, 0), (2.2, 0), (.35, 7.0), (-.6, 7.0)], [(-L / 2, y, 0), (L / 2, y, 0)], (0, 0, 1), SA); [b.box(sx * 17, y - .1, 14.6, 13.6, .22, 4.6, RE, .02) for sx in (-1, 1)]; [buttress(b, x, y, 19.5 if x < 0 else 15) for x in (-16, 16)]
    for x0 in (-22, 22): crown(b, 4, -WD / 2 - .4, WZ, gap=4.0, t=1.6, k=1.25, base=2.2) if False else None
    rubble(b, 1, -11, 9, 34, seed=3, k=1.35); rubble(b, 1, 11, 8, 22, seed=5, k=1.3); ivy(b, [(-12, -6.6, 1), (-11, -6.4, 8), (-9, -6.3, 14), (-6, -6.2, 17)], 1.6, 9); ivy(b, [(12, -6.6, 1), (10, -6.4, 7), (8, -6.3, 11)], 1.6, 9); [bush(b, x, y, .6, 1.6, 1.3, 1.1, 60, ('leaf:leaf', 'leaf:grassy') if False else 'leaf:leaf', .5) for x, y in ((-9, -12), (11, -11), (6, 12))]
@ready(view=(-32, 16))
def Ancient_Wall_Tower(b):
    """tower of the wall, 24 x 24, with a guard room on the height of the walk"""
    W = 24; b.box(0, 0, 0, W, W, WZ - .1, SA, .08); batter(b, W, W, 9, 2.8)
    for a in (0, 90, 180, 270):
        with b.at(0, 0, 0, rz=a): b.box(0, -W / 2 - .15, 9, W + .7, .8, .55, 'stone_white', .08); strip(b, W, 14.6, 4.6, -W / 2); strip(b, W, 20.6, 1.5, -W / 2, GB, .2, None)
    b.box(0, 0, WZ - .1, W - .2, W - .2, .2, 'pavement', .01); gate = lambda s: Op(0, 0, arched(5.4, 8.6), lambda b: arch_stones(b, 5.4, 8.6, 0, n=9, wd=.8, out=.2)); sl = [slit(x, 3.2, 1.3, 4.6) for x in (-6, 0, 6)]
    with b.at(0, 0, WZ): four(b, W, W, 13, SA, sl, sl, [gate(0)], [gate(0)], 1.6, inn='plaster_sand'); b.box(0, 0, 12.7, W, W, 1.0, SA, .05); [b.beam((-W / 2 + 1, y, 12.2), (W / 2 - 1, y, 12.2), .8, 1.0, 'wood_walnut', .06) for y in (-7, 0, 7)]
    z = WZ + 13.7; b.box(0, 0, z - .1, W - .5, W - .5, .2, 'pavement', .01)
    for a in (0, 90, 180, 270):
        with b.at(0, 0, 0, rz=a): corbels(b, W, z - .3, 'stone_white', 1.0, 2.0) if False else [b.box(-W / 2 + (i + .5) * 2.4, -W / 2 - .5, z - 1.5, 1.1, 1.5, 1.5, 'stone_white', .12) for i in range(10)]; b.box(0, -W / 2 - .3, z - .1, W + 2.4, 1.8, .7, SA, .05); crown(b, W + 2.4, -W / 2 - 1.2, z + .5, gap=3.8, t=1.5, k=1.2, base=2.0)
    bowl(b, 0, 0, z, 2.4, 4.6, e=2.4); banner(b, 0, WZ + 2.4, 6.4, 13, 'crimson', 'gold', -W / 2 - .35)
    with b.at(0, 0, WZ + .1): table(b, 0, 5.0, 0, 6, 3); [bench(b, x, 5.0, 0, 3.0, 90) for x in (-4.4, 4.4)]; barrel(b, -9, 9); barrel(b, -9, 6.6); crate(b, 9, 8.8, 0, 2.6, 12); [torch(b, x, 5.6, W / 2 - 1.6, 1.1) if False else None for x in (-3, 3)]; b.light(0, 0, 9, 1.4, 20); hang_lamp(b, 0, 0, 12.0, 2.2, 'metal:brass', 1.5)
@ready(view=(-26, 13))
def Ancient_Gate(b):
    """giant gate of blue glazed bricks: 76 wide, the arch is 17 wide and 27 high. Walls join left and right"""
    T, TD, TH = 23, 22, 54; X = 26.5
    with b.at(0, -8, 0): b.plate(rect(-15.2, 0, 15.2, 42), 16, GB, [arched(17, 27)], SA, SA); arch_stones(b, 17, 27, 0, 'stone_white', 21, 1.9, .5); arch_stones(b, 17, 27, 0, GD, 21, .36, .62) if False else None; disc_sun(b, 0, -.45, 34.6, 3.6); [strip(b, 30, z, h, -.0, mt, .3) for z, h, mt in ((38.4, 2.6, RE),)]
    with b.at(0, 8, 0, rz=180): arch_stones(b, 17, 27, 0, 'stone_white', 21, 1.9, .5); strip(b, 30, 33, 5.2, 0)
    b.box(0, 0, 41.7, 30, 16, .4, 'pavement', .01); [crown(b, 30, -8.5, 42, gap=3.8, t=1.5, k=1.3, base=2.0)]
    with b.at(0, 0, 0, rz=180): crown(b, 30, -8.5, 42, gap=3.8, t=1.5, k=1.3, base=2.0)
    for s in (-1, 1):
        with b.at(s * X, 0, 0):
            b.box(0, 0, 0, T, TD, TH, SA, .1); batter(b, T, TD, 8, 2.2)
            for a, L, D in ((0, T, TD), (180, T, TD), (90, TD, T), (270, TD, T)):
                with b.at(0, 0, 0, rz=a): y = -D / 2; b.box(0, y - .15, 8, L + .8, .8, .6, 'stone_white', .08); b.box(0, y - .06, 9.0, L - 3.4, .34, 27, GB, .03) if a == 0 else None; strip(b, L, 38.2, 5.5, y); strip(b, L, 45.6, 1.7, y, GB, .2, None); [b.box(-L / 2 + (i + .5) * L / 9, y - .55, TH - 1.8, 1.2, 1.6, 1.7, 'stone_white', .12) for i in range(9)]; b.box(0, y - .35, TH - .1, L + 2.6, 1.9, .8, SA, .05); crown(b, L + 2.6, y - 1.3, TH + .6, gap=3.8, t=1.5, k=1.3, base=2.0)
            for q in (-1, 1): b.box(q * (T / 2 - .9), -TD / 2 - .3, 8.6, 1.8, .9, 28, 'stone_white', .1)
            b.box(0, 0, TH, T + .4, TD + .4, .25, 'pavement', .01); bowl(b, 0, 0, TH + .2, 2.6, 5, e=2.6)
            for j, z in enumerate((12, 19.6, 27.2)):      # gold signs on the blue field
                (disc_sun(b, 0, -TD / 2 - .45, z + 3, 2.5) if j == 1 else [star_(b, x, -TD / 2 - .28, z + 3, 1.3, GD, .16, .42) for x in (-4.6, 0, 4.6)])
            for y in (-1, 1): 
                if y > 0: continue
            [b.box(s2 * (T / 2 + .02), 0, WZ + .0, .5, 6.2, 9.4, 'paint:slate', .02) for s2 in ()]
    for s in (-1, 1):      # open wooden doors, flags, fire, lions
        with b.at(s * 8.2, 7.4, 0, rz=s * 8, part='Door1' if s < 0 else 'Door2'):
            b.box(0, 5.2, .15, .9, 8.2, 19.5, 'wood_walnut', .08); [b.box(-s * .5, 5.2, z, .3, 8.3, .9, GD, .06) for z in (2.4, 7.4, 12.4, 17.4)]; [b.ball(-s * .62, 1.8 + i * 2.2, z + .45, .26, .26, .26, GD, 10, 6) for i in range(4) for z in (2.4, 7.4, 12.4, 17.4)]
        with b.at(s * 14.0, -17.5, 0): lion(b, seed=3)
        bowl(b, s * 24, -16.5, 0, 1.9, 6.4, e=2.2); banner(b, s * 33.6, 35, 4.6, 20, 'crimson', 'gold', -TD / 2 - .5) if False else None
    b.box(0, 0, -.02, 17.2, 30, .3, 'pavement', .02)
@ready(view=(24, 18))
def Ancient_Wall_Stairs(b):
    """stairs along the wall up to the walk (24 high). 44 long; put the back side on the wall"""
    n, H, L, w = 32, WZ, 38, 6.4; e = L / n
    for i in range(n): b.box(-L / 2 + (i + .5) * e + 3, 0, 0, e + .01, w, H * (i + 1) / n, SA, .02); b.box(-L / 2 + (i + .5) * e + 3, 0, H * (i + 1) / n - .02, e + .14, w + .1, .1, 'pavement', .02)
    b.box(L / 2 + 3 + 2.4, 0, 0, 4.8, w, H, SA, .05); b.box(L / 2 + 5.4, 0, H, 4.8, w, .1, 'pavement', .02)
    P = [(-L / 2 + 3, 0), (L / 2 + 3, H), (L / 2 + 7.8, H)]; b.plate([(P[0][0] - .8, 0), (P[0][0] + .4, 0), (P[1][0], H - .8), (P[2][0], H - .8), (P[2][0], H + 2.0), (P[1][0], H + 2.0), (P[0][0] - .8, 2.2)], .9, SA) if False else None
    with b.at(0, -w / 2 - .45, 0): b.plate([(P[0][0] - .9, 0), (P[2][0], 0), (P[2][0], H + 2.2), (P[1][0], H + 2.2), (P[0][0] - .9, 2.6)], .8, SA); b.beam((P[0][0] - 1.0, .4, 2.6), (P[1][0], .4, H + 2.2), 1.2, .4, 'stone_white', .06); b.box((P[1][0] + P[2][0]) / 2, .4, H + 2.0, 5.2, 1.2, .4, 'stone_white', .06); b.box(P[0][0] - .9, .4, 0, 1.8, 1.8, 3.6, 'stone_white', .1); strip(b, 9, 6, 4.6, 0) if False else b.box(14, -.06, 6, 15, .2, 4.6, RE, .02)
@ready(view=(-28, 20))
def Pyramid_Temple(b):
    """step pyramid 104 wide with a temple room on top and four fire bowls"""
    T = [(104, 11), (84, 10), (66, 9), (50, 8)]; z = 0
    for i, (w, h) in enumerate(T):
        b.box(0, 0, z, w, w, h, SA, .1); batter(b, w, w, h * .55, 1.6, z=z)
        for a in range(4):
            with b.at(0, 0, z, rz=a * 90): strip(b, w, h - 4.4, 2.75 if i % 2 == 0 else 2.75, -w / 2, RE if i % 2 == 0 else GB); b.box(0, -w / 2 + .5, h, w, 1.5, .5, 'stone_white', .1); crown(b, w, -w / 2 - .1, h + .1, gap=4.2, t=1.1, k=.8, base=.9) if i else None
        b.box(0, 0, z + h - .02, w - 2, w - 2, .12, 'pavement', .01); z += h
    n = 44; run = 1.12; w = 15; y0 = -25 - n * run                                      # big stairs in front
    for i in range(n): d = -25 - (y0 + i * run); b.box(0, -25 - d / 2 + .5, z * i / n, w, d + 1.0, z / n + .002, 'stone_white' if False else SL, .04)
    for s in (-1, 1):
        with b.at(s * (w / 2 + 1.2), 0, 0): b.M.append(b.M[-1] @ np.array(Mx_(-1.2, 0, 0, 90, 0, 0))); b.plate([(y0 - 2.4, 0), (-24, 0), (-24, z + 1.6), (-26, z + 1.6), (y0 - 2.4, 3.2)], 2.4, SA) if False else None; b.M.pop()
        P = [(y0 - 2.4, 0), (-24, 0), (-24, z + 1.4), (-26.4, z + 1.4), (y0 - 2.4, 3.0)]; b.M.append(b.M[-1] @ np.array(Mx_(s * (w / 2 + 1.2) - 1.2, 0, 0, 90, 0, 0)) @ np.diag([1, -1, 1, 1.])); b.plate(P, 2.4, SA); b.M.pop(); b.beam((s * (w / 2 + 1.2), y0 - 2.4, 3.05), (s * (w / 2 + 1.2), -26.2, z + 1.45), 3.0, .6, 'stone_white', .1)
        with b.at(s * (w / 2 + 7.5), y0 + 1.0, 0): lion(b, seed=7)
        bowl(b, s * 19, -19, z, 1.7, 5, e=2.0); bowl(b, s * 19, 19, z, 1.7, 5, e=1.6)
    with b.at(0, 3, z):                                                                 # temple room
        W, D, H = 30, 26, 15; b.box(0, 0, 0, W + 3, D + 3, .8, 'stone_white', .1)
        with b.at(0, 0, .8):
            b.box(0, 0, 0, W - .4, D - .4, .1, 'mosaic', .01); four(b, W, D, H, SA, [Op(0, 0, arched(9, 12), lambda b: arch_stones(b, 9, 12, 0, 'stone_white', 13, 1.1, .3))], [], [slit(x, 5, 1.4, 5) for x in (-6, 0, 6)], [slit(x, 5, 1.4, 5) for x in (-6, 0, 6)], 1.2, inn='relief_sand')
            for a, L, q in ((0, W, D), (180, W, D), (90, D, W), (270, D, W)):
                with b.at(0, 0, 0, rz=a): strip(b, L, H - 3.4, 2.7, -q / 2, GB); b.box(0, -q / 2 - .4, H - .1, L + 2.4, 1.8, .8, 'stone_white', .1); crown(b, L + 1.6, -q / 2 - .9, H + .6, gap=3.4, t=1.2, k=1.0, base=1.2)
            b.box(0, 0, H - .5, W, D, .6, SA, .02); [column(b, x, y, .1, H - .6, 1.0, 'stone_white') for x in (-9.5, 9.5) for y in (-6.5, 6.5)]
            b.box(0, 7.4, .1, 12, 7, 1.1, 'stone_white', .1); b.box(0, 7.8, 1.2, 9, 5, 1.0, 'stone_white', .1); b.box(0, 7.8, 2.2, 6.6, 2.8, 2.6, RE, .05); b.box(0, 7.8, 4.8, 7.6, 3.6, .5, GD, .1); crystal(b, 0, 7.8, 5.3, 4.2, 1.1, 'gem:cyan'); b.light(0, 6.5, 9, 1.8, 20, (.45, .85, 1)); disc_sun(b, 0, D / 2 - 1.6, 10.6, 2.3) if False else None
            [bowl(b, x, 6.8, .1, 1.1, 3.4) for x in (-7.6, 7.6)]; b.box(0, -3.6, .1, 6, 15, .06, 'cloth:crimson', .01); [amphora(b, x, y, .1, 1.5, i) for i, (x, y) in enumerate(((-12.6, 10.4), (-12.4, 7.6), (12.6, 10.4), (12.5, 7.8)))]
    for s in (-1, 1): banner(b, s * 11.5, z + 12, 4.4, 9, 'crimson', 'gold', -10.6)
AMP = [[(0, 0), (.22, 0), (.26, .06), (.20, .14), (.46, .62), (.56, 1.06), (.50, 1.42), (.24, 1.70), (.19, 2.0), (.29, 2.14), (.24, 2.16), (.14, 2.0), (0, 1.98)], [(0, 0), (.34, 0), (.36, .06), (.62, .5), (.66, .86), (.48, 1.2), (.34, 1.3), (.42, 1.42), (.36, 1.44), (.26, 1.3), (0, 1.28)], [(0, 0), (.30, 0), (.34, .3), (.42, .8), (.34, 1.24), (.18, 1.5), (.18, 1.78), (.26, 1.86), (.2, 1.88), (.1, 1.76), (0, 1.74)]]
def amphora(b, x, y, z=0, k=1.0, kind=0, col=None):
    """clay jar with painted bands and handles"""
    p = AMP[kind % 3]; c = col or ('roof:clay:2', 'paint:sand', 'roof:clay:5', 'paint:tomato')[(kind * 3 + int(abs(x) * 7)) % 4]; h = p[-1][1]; a = kind * 1.3 + x; b.lathe([(r * k, q * k) for r, q in p], c, x, y, z, 22, sharp=60); R = lambda q: np.interp(q, [v[1] for v in p[2:8]], [v[0] for v in p[2:8]])
    for t, c2 in ((.50, 'paint:cream'), (.58, 'paint:dblue')): q = h * t; b.lathe([(R(q) * k, q * k), ((R(q) + .02) * k, (q + .01) * k), ((R(q + .1) + .02) * k, (q + .09) * k), (R(q + .1) * k, (q + .1) * k)], c2, x, y, z, 22)
    if kind % 3 != 1: [b.tube([(x + cs(a + s) * r * k, y + sn(a + s) * r * k, z + q * k) for r, q in ((.20, h * .90), (.44, h * .93), (.56, h * .82), (R(h * .66), h * .66))], .055 * k, c, 7) for s in (0, math.pi)]
@ready(view=(-34, 12))
def Guardian_Lion(b): lion(b)
@ready(view=(-30, 10))
def Ancient_Obelisk(b):
    b.box(0, 0, 0, 15, 15, 1.2, SA, .1); b.box(0, 0, 1.2, 12, 12, 1.2, SA, .1); b.box(0, 0, 2.4, 9, 9, 4.4, 'stone_white', .15); b.box(0, 0, 6.8, 7.6, 7.6, .6, GD, .1); w0, w1, H, z = 3.1, 2.1, 34, 7.4
    for a in range(4):
        with b.at(0, 0, z, rz=a * 90): t = math.atan2(w0 - w1, H); n = (0, -cs(t), sn(t)); b.add(RE, [(-w0, -w0, 0), (w0, -w0, 0), (w1, -w1, H), (-w1, -w1, H)], [(0, 1, 2, 3)], [n] * 4); b.add(GD, [(-w1 - .12, -w1 - .12, H), (w1 + .12, -w1 - .12, H), (0, 0, H + 5.4)], [(0, 1, 2)], [unit((0, -1, .42))] * 3); b.box(0, -w1 - .02, H - .6, w1 * 2 + .3, .3, .7, GD, .06); [b.beam((s * w0, -w0, 0), (s * w1, -w1, H), .34, .34, SM, .06) for s in (1,)]
    [bowl(b, x, y, 0, 1.0, 3.0, e=1.2) for x in (-6.2, 6.2) for y in (-6.2, 6.2)] if False else [b.box(x, y, 1.2, 1.6, 1.6, 2.2, 'stone_white', .1) for x in (-5.1, 5.1) for y in (-5.1, 5.1)]
@ready(view=(-24, 12))
def Old_Columns(b):
    """old columns: two whole ones with a beam, broken ones and stones on the ground"""
    b.box(0, 0, 0, 40, 13, .9, SL, .1); b.box(0, 0, .9, 38, 11, .8, SL, .1); z = 1.7
    for i, h in enumerate((19, 19, 19, 11.5, 6.4, 14)):
        x = -16 + i * 6.4; whole = h == 19; R = 1.45; b.box(x, 0, z, 4.2, 4.2, .7, 'stone_white', .1); m = round(h / 2.7)
        for j in range(m): q = 1 - .16 * j / 7; b.lathe([(0, 0), (R * q * 1.0, 0), (R * q * 1.02, .06), (R * (q - .022), h / m - .06), (R * (q - .03), h / m), (0, h / m)], 'stone_white', x + (0 if whole else b.r.uniform(-.05, .05)), 0, z + .7 + j * h / m, 26); [b.tube([(x + R * q * cs(a) * .995, R * q * sn(a) * .995, z + .8 + j * h / m), (x + R * (q - .022) * cs(a) * .995, R * (q - .022) * sn(a) * .995, z + .6 + (j + 1) * h / m)], .09, 'stone_white', 5) for a in np.arange(14) * 2 * math.pi / 14]
        if whole: b.lathe([(1.2, 0), (1.35, .2), (1.3, .4), (2.0, 1.2), (2.05, 1.4)], 'stone_white', x, 0, z + h + .7, 26); b.box(x, 0, z + h + 2.0, 4.4, 4.4, .7, 'stone_white', .1)
    b.box(-9.6, 0, z + 21.68, 18, 3.6, 2.0, 'stone_white', .15); b.box(-9.6, 0, z + 23.66, 18.8, 4.4, .7, 'stone_white', .12); [strip(b, 17.4, z + 22.7, 1.35, -1.85, RE, .1, None) for _ in (0,) if False]
    for x, y, a in ((9, -6.5, 24), (15, -8, -40)):
        with b.at(x, y, 1.42, rz=a, rx=90): b.lathe([(0, 0), (1.4, 0), (1.42, .06), (1.38, 3.4), (0, 3.4)], 'stone_white', n=26)
    rubble(b, 10, -8, 5, 12, 'stone_white', 6, .9); ivy(b, [(3.2, -1.6, 2), (3.4, -1.5, 7), (3.0, -1.4, 12)], 1.0, 9); grass(b, [(x, y) for x, y in ((-18, -7), (4, -7.5), (18, -7.2), (-6, 7))])
@ready(view=(-26, 11))
def Victory_Arch(b):
    W, H, D = 44, 38, 13
    with b.at(0, -D / 2, 0): b.plate(rect(-W / 2, 0, W / 2, H), D, SA, [arched(14, 24), [(x - 14.8, z) for x, z in arched(6, 14)], [(x + 14.8, z) for x, z in arched(6, 14)]], SA, SA)
    for a in (0, 180):
        with b.at(0, 0, 0, rz=a):
            with b.at(0, -D / 2, 0):
                arch_stones(b, 14, 24, 0, 'stone_white', 17, 1.5, .4)
                for s in (-1, 1):
                    with b.at(s * 14.8, 0, 0): arch_stones(b, 6, 14, 0, 'stone_white', 9, .9, .3); b.box(0, -.12, 17.2, 7.4, .3, 5.5, RE, .03)
                [column(b, x, -1.7, 3.0, 22.4, 1.05, 'stone_white') for x in (-20.3, -9.3, 9.3, 20.3)]; [b.box(x, -1.5, 0, 3.8, 3.6, 3.0, 'stone_white', .1) for x in (-20.3, -9.3, 9.3, 20.3)]
                [b.box(x, -1.5, 25.4, 3.6, 3.4, 1.8, SA, .1) for x in (-20.3, -9.3, 9.3, 20.3)]; b.box(0, -.4, 25.4, W + .6, 1.2, 1.6, 'stone_white', .1); b.box(0, -.9, 27.0, W + 2.2, 2.4, .8, 'stone_white', .1); strip(b, W - 4, 29.4, 5.5, 0); b.box(0, -.6, H - 1.4, W + 1.8, 1.8, 1.4, 'stone_white', .1)
    b.box(0, 0, H, W - 4, D - 1, 2.4, SA, .1); [crown(b, W - 4, -D / 2 + .5, H + 2.4, gap=3.6, t=1.2, k=1, base=.8) for _ in (0,)]; b.box(0, 0, H + 2.3, W - 5, D - 2, .2, 'pavement', .01)
    for s in (-1, 1): bowl(b, s * 15, 1, H + 2.4, 1.7, 4, e=1.8)
    with b.at(0, 1, H + 2.4): b.box(0, 0, 0, 7, 5, 2.2, 'stone_white', .1); disc_sun(b, 0, -.1, 7.2, 4.2); b.box(0, .2, 2.0, 1.2, 1.0, 3.2, GD, .1)
@ready(view=(-24, 12))
def Aqueduct(b):
    """48 long, 34 high; the water runs on top"""
    L = 48; d = 7
    with b.at(0, -d / 2, 0): b.plate(rect(-L / 2, 0, L / 2, 20), d, SA, [[(x + p[0], p[1]) for p in arched(11.4, 17.4)] for x in (-16, 0, 16)], SA, SA)
    with b.at(0, -d / 2 + .8, 20): b.plate(rect(-L / 2, 0, L / 2, 11), d - 1.6, SA, [[(x + p[0], p[1] + .02) for p in arched(5.2, 8.4)] for x in np.arange(-20, 21, 8)], SA, SA)
    for a in (0, 180):
        with b.at(0, 0, 0, rz=a):
            for x in (-16, 0, 16):
                with b.at(x, -d / 2, 0): arch_stones(b, 11.4, 17.4, 0, 'stone_white', 13, 1.2, .25)
            [b.box(x, -d / 2 - .5, 0, 3.2, 1.3, 16, SA, .1) for x in (-24 + 1.6, -8, 8, 24 - 1.6)]; b.box(0, -d / 2 - .1, 19.4, L, 1.0, .9, 'stone_white', .1); b.box(0, -d / 2 + .7, 30.6, L, 1.2, .9, 'stone_white', .1); b.box(0, -d / 2 + 1.0, 31.4, L, 1.0, 2.4, SA, .06); b.box(0, -d / 2 + 1.0, 33.8, L, 1.4, .4, 'stone_white', .08)
            for x in np.arange(-20, 21, 8):
                with b.at(x, -d / 2 + .8, 20): arch_stones(b, 5.2, 8.4, 0, 'stone_white', 7, .7, .15)
    b.box(0, 0, 31.4, L, d - 2.8, 1.5, 'water', .01); ivy(b, [(-8, -4.3, 1), (-7.6, -4.2, 8), (-8.4, -4.2, 15), (-7, -3.8, 20)], 1.2, 9)
@ready(view=(-26, 14))
def Giant_Stone_Head(b):
    """old giant head, half in the ground"""
    v = .5; c = Clay((-9, -9, -1.0), (9, 9, 20), v); z = 9.0; B = c.block
    B((0, .8, z - 2), (6.3, 6.4, 8.6), 3.4, .6, taper=.05); B((0, .4, z + 5.6), (6.9, 6.8, 1.3), .8, .5); c.sym(lambda s: (c.rod((s * 1.2, -5.7, z + 3.0), (s * 5.0, -5.0, z + 3.5), 1.0, .75, .8), c.egg((s * 3.0, -6.1, z + 1.4), (1.9, 1.3, 1.1), .4, True), c.egg((s * 3.0, -5.3, z + 1.35), (1.55, 1.0, .85), .15), c.egg((s * 3.9, -4.6, z - 2.6), (2.2, 1.6, 2.2), 1.4), B((s * 6.5, .6, z - .6), (.8, 1.6, 3.0), .6, .4)))
    c.rod((0, -5.9, z + 2.6), (0, -7.5, z - 1.8), .9, 1.5, .9); c.egg((0, -7.3, z - 2.1), (2.1, 1.1, 1.0), .6); c.egg((0, -6.2, z - 4.8), (2.8, 1.2, .85), .5); c.egg((0, -6.1, z - 6.0), (2.4, 1.15, .75), .35); c.rod((-2.7, -7.3, z - 5.4), (2.7, -7.3, z - 5.4), .22, .22, .3, True); B((0, -4.4, z - 8.4), (3.2, 1.8, 1.7), 1.0, 1.2); c.rod((4.6, -5.6, z + 6), (1.6, -6.4, z + 1.0), .16, .10, .3, True); c.rod((1.6, -6.4, z + 1.0), (2.6, -6.4, z - 3.4), .10, .05, .3, True)
    c.done(b, 'plaster_grey' if False else SM, .22, 9); rubble(b, 0, -9, 7, 16, seed=8); ivy(b, [(-6.6, -4.5, 1), (-6.7, -4.0, 6), (-6.4, -4.2, 11), (-4, -5.8, 15)], 1.5, 10); ivy(b, [(6.8, -3, 14.5), (3, -5.8, 15.6), (-1, -6.4, 15.8)], 1.2, 9); grass(b, [(x, y) for x, y in ((-8, -8), (7.5, -8), (9, 1), (-9, 3), (2, -11))]); [bush(b, x, y, .7, 1.8, 1.4, 1.2, 70, 'leaf:leaf', .5) for x, y in ((8.4, -5.4), (-8.6, -1.5))]
@ready(view=(28, 14))
def Castle(b):
    m = 'ashlar_light'; F = -24; sl = lambda *a: [slit(q, z) for q, z in a]
    b.box(0, 0, -.02, 66, 54, .42, 'cobble', .1); b.box(0, 0, .3, 58, 46, .16, 'pavement', .02)
    # gate house with a real tunnel
    with b.at(0, F - 3, .3):
        b.plate(rect(-8, 0, 8, 19), 8, m, [arched(8.4, 11.6)], m, m); P = [(p[0], 0, p[1]) for p in arched(8.4, 11.6)]
        for y, s in ((0, -1), (8, 1)): b.sweep([(-.1, -.3), (-.1, .30), (0, .42), (1.1, .42), (1.2, .30), (1.2, -.3)], [(p[0], y, p[2]) for p in P[1:] + P[:1]], (0, s, 0), 'stone')
        merlons(b, (-8, 0), (8, 0), 18.9, m); merlons(b, (8, 8), (-8, 8), 18.9, m); b.box(0, 4, 18.8, 16, 7.6, .4, 'stone_dark', .02)
        with b.at(0, 0, 0): corbels(b, 11, 18.9, m, .55); nook(b, -2.6, 13.6, 1.5, 3.2, 0, lit=True); nook(b, 2.6, 13.6, 1.5, 3.2, 0, lit=True)
        with b.at(0, 2.2, 3.4, part='Portcullis'): [b.box(x, 0, -3.3 if False else -.2, .3, .3, 11.0 - abs(x) * .55 if abs(x) < 3 else 9.2 - abs(x) * .3, 'metal:iron', .06) for x in np.linspace(-3.9, 3.9, 9)]; [b.box(0, 0, z, 8.3, .24, .3, 'metal:iron', .05) for z in (.9, 2.7, 4.5, 6.3)]; [b.lathe([(0, -1.0), (.17, -.35), (.17, -.1), (0, -.1)], 'metal:iron', x, 0, -.05, 8) for x in np.linspace(-3.9, 3.9, 9)]
        banner(b, 0, 13.0, .01, .01) if False else None
    with b.at(0, F - 3.3, .3, part='Drawbridge'): [b.box(x, -5.5, 0, .98, 11, .5, 'planks_oak' if i % 2 else 'wood_oak', .06, 1) for i, x in enumerate(np.linspace(-3.6, 3.6, 8))]; [b.box(0, y, .42, 8.2, .8, .16, 'metal:iron', .05) for y in (-1.4, -5.5, -9.6)]
    for s in (-1, 1): chain(b, (s * 4.7, F - 3.4, 11.6), (s * 3.9, F - 13.6, 1.0), .8, .2, L=.7); b.ball(s * 4.7, F - 3.2, 11.6, .4, .4, .4, 'metal:iron', 12, 8)
    for s in (-1, 1): tower(b, s * 11.2, F - 1.5, 5.4, 24, m, sl((0, 7), (0, 15.5), (s * 65, 11), (s * 60, 18)), rh=11, flag='crimson'); torch_y = F - 1.5 - 5.6; torch(b, s * 7.9, 9.0, F - 5.9, 1.3); banner(b, s * 11.2, 14.4, 3.2, 8.2, 'royal', 'amber', F - 7.25, 'crown')
    # curtain walls
    H = 14
    for s in (-1, 1):
        with b.at(s * 22, F, .3): b.box(0, 0, 0, 12.5, 2.6, H, m, .04); b.box(0, 0, -.1, 12.5, 3.6, 2.0, 'cobble', .3); merlons(b, (-6.2, -1.6), (6.2, -1.6), H, m); corbels(b, 12, H, m) if False else [b.box(-5.4 + i * 1.35, -1.45, H - .8, .6, .5, .85, m, .08) for i in range(9)]; nook(b, 0, 6.0, 1.3, 3.6, -1.3); torch(b, 4, 6.6, -1.3)
        with b.at(s * 30, 0, .3, rz=90 * s): b.box(0, 0, 0, 40, 2.6, H, m, .04); b.box(0, 0, -.1, 40, 3.6, 2.0, 'cobble', .3); merlons(b, (-20, -1.6), (20, -1.6), H, m); [b.box(-19.2 + i * 1.35, -1.45, H - .8, .6, .5, .85, m, .08) for i in range(29)]; [nook(b, x, 6.0, 1.3, 3.6, -1.3) for x in (-13, -4.5, 4.5, 13)]
        for y in (F + .5, 22.5): tower(b, s * 29.5, y, 5.0, 20, m, sl((s * 40 if y < 0 else 180 - s * 40, 6), (s * 40 if y < 0 else 180 - s * 40, 13), (s * 95, 10)), rh=9.5, flag='royal')
    with b.at(0, 23, .3, rz=180): b.box(0, 0, 0, 50, 2.6, H, m, .04); b.box(0, 0, -.1, 50, 3.6, 2.0, 'cobble', .3); merlons(b, (-25, -1.6), (25, -1.6), H, m); [nook(b, x, 6.0, 1.3, 3.6, -1.3) for x in (-18, -9, 0, 9, 18)]
    # keep
    w, d = 26, 18; W = lambda xs, z, lit=(): [win(x, z, 2.2, 5.2, 'wood_dark', 2, 2, round_=True, case=False, top='fan', lit=i not in lit, dark=i in lit) for i, x in enumerate(xs)]
    with b.at(0, 7.5, .4):
        b.box(0, 0, -.1, w + 1.4, d + 1.4, 1.5, 'cobble', .2); floors(b, w, d, 1.2, .3, 'planks_dark')
        with b.at(0, 0, 1.4):
            four(b, w, d, 28, m, W((-8.6, 8.6), 3.2) + [door(0, 6, 10, 'wood_walnut', 'stone', 'plank', double=True, round_=True, case=False, back='glow', top=None)] + W((-8.6, -3, 3, 8.6), 15.5, (1,)), W((-8, 0, 8), 15.5), W((-4.6, 4.6), 3.2, (0,)) + W((-4.6, 4.6), 15.5), W((-4.6, 4.6), 3.2) + W((-4.6, 4.6), 15.5, (1,)), .9)
            P = [(p[0], -d / 2, p[1]) for p in arched(6, 10)]; b.sweep([(-.1, -.3), (-.1, .30), (0, .42), (.9, .42), (1.0, .30), (1.0, -.3)], P[1:] + P[:1], (0, -1, 0), 'stone'); quoins(b, w, d, 0, 27.6, 'stone', 1.8, 1.2, 1.2); band(b, w, d, 12.6, .7, .3, 'stone'); steps(b, 9, 3, 1.4, 1.1, 'stone', -d / 2 - .4) if False else None
            merlons(b, (-w / 2 - .5, -d / 2 - .5), (w / 2 + .5, -d / 2 - .5), 27.6, m); merlons(b, (w / 2 + .5, d / 2 + .5), (-w / 2 - .5, d / 2 + .5), 27.6, m); merlons(b, (w / 2 + .5, -d / 2 + .4), (w / 2 + .5, d / 2 - .4), 27.6, m); merlons(b, (-w / 2 - .5, d / 2 - .4), (-w / 2 - .5, -d / 2 + .4), 27.6, m)
            for a, L, q in ((0, w, d), (180, w, d), (90, d, w), (-90, d, w)):
                with b.at(0, -q / 2 if a == 0 else 0, 0) if False else b.at(0, 0, 0, rz=a):
                    with b.at(0, -q / 2, 0): corbels(b, L, 27.7, m, .55)
            b.box(0, 0, 27.4, w, d, .5, 'stone_dark', .02); hip(b, w - 5, d - 5, 28.8, 9, .8, 'shingle', 'navy', 'stone', gut=False)
            for sx in (-1, 1): tower(b, sx * (w / 2), -d / 2, 2.6, 34, m, [slit(sx * 20, 21, .7, 2.4), slit(sx * 20, 28, .7, 2.4)], rh=8, top='roof', base=False, flag='crimson')
            banner(b, -5.8, 13.0 + 1.2, 2.8, 9.0, 'crimson', 'amber', -d / 2 - .1, 'crown') if False else None
        with b.at(0, 0, 0): steps(b, 9, 3, 1.5, 1.1, 'stone', -d / 2 - .6); [torch(b, s * 4.8, 7.6, -d / 2, 1.3) for s in (-1, 1)]; [banner(b, s * 5.8 * 0 + s * 5.9, 26.5, 2.8, 9.5, 'crimson', 'amber', -d / 2 - .05, 'crown') for s in ()]
    tower(b, 8.5, 18.5, 5.2, 42, m, sl((60, 30), (0, 34), (-60, 36), (180, 12), (180, 24)), rh=15, top='merlon', flag='crimson')
    # yard
    for i, (x, y) in enumerate(((-22, -14), (-19.6, -15.5))): barrel(b, x, y, .45)
    crate(b, 21, -14, .45, 2.4, 14); crate(b, 23.6, -14.6, .45, 2.0, -8); crate(b, 21.6, -14.2, 2.85, 1.8, 30); hay(b, -23, 2, .45, rz=90); hay(b, -20.6, 2.4, .45, rz=82); [pot(b, s * 7, -4.2, .45, 1.0, 1.6, 'stone', 'tall') for s in (-1, 1)]
    for s in (-1, 1): ivy(b, [(s * 18, .5), (s * 18.6, 4), (s * 17.8, 7.5), (s * 18.8, 10.5)], 1.6, 14, y=F - 1.5)
@ready(view=(26, 10))
def Knight_Inn(b):
    w, d, H1, H2 = 28, 18, 9.8, 9.0; wd = 'wood_dark'; F = -d / 2
    fw = lambda x, z=2.6, W=3.6, h=4.2, **k: win(x, z, W, h, wd, 3, 3, case=True, casek=.8, sill='wood_dark', mid=False, lit=True, **k)
    b.box(0, 0, -.02, w + 1, d + 1, .72, 'cobble', .15); floors(b, w, d, .6, .1, 'planks_dark')
    with b.at(0, 0, .7):
        four(b, w, d, H1, 'cobble', [door(-2, 4.8, 8.2, 'wood_walnut', wd, 'plank', round_=False, back='glow'), fw(-9.4, 3.0), fw(4.8, 3.0), fw(10, 3.0)], [door(6, col='wood_walnut', frame=wd, style='plank', back='paint:slate'), fw(-6, 3)], [fw(-4, 3), fw(4, 3)], [fw(-4, 3), fw(4, 3)]); b.light(-2, F + 4, 7, 1.5, 16); b.light(8, 2, 7, 1.2, 16)
    # the upper floor hangs over the street
    z1 = .7 + H1; w2, d2 = w + 1.6, d + 2.4; b.box(0, 0, z1 - .1, w2, d2, .7, wd, .06); [b.beam((x, F - 1.0, z1 + .1), (x, F - .05, z1 - 1.8), .42, .5, wd, .08) for x in np.linspace(-13.4, 13.4, 9) if abs(x + 2) > 2.0]; [b.box(x, 0, z1 - .7, .5, d2 + .5, .62, wd, .08) for x in np.linspace(-13.4, 13.4, 9)]
    with b.at(0, 0, z1 + .55):
        X = (-10.6, -3.6, 3.6, 10.6); G = 9.6
        four(b, w2, d2, H2, 'plaster_cream', [fw(x, 2.6, 3.2, 4.2, box=('red', 'yellow') if i in (0, 3) else None) for i, x in enumerate(X)], [fw(x, 2.6, 3.2, 4.2) for x in (-8, 0, 8)], [fw(-4.6, 2.6, 3, 4), fw(4.6, 2.6, 3, 4), fw(0, 10.6, 2.6, 3.6)], [fw(-4.6, 2.6, 3, 4), fw(4.6, 2.6, 3, 4), fw(0, 10.6, 2.6, 3.6)], gx=G)
        for a, L, q, xs, br in ((0, w2, d2, (-14.5, -7.1, 0, 7.1, 14.5), [(-13.9, 6.9, -12.9, 8.6), (13.9, 6.9, 12.9, 8.6)]), (180, w2, d2, (-14.5, -4, 4, 14.5), [(-13.9, .8, -10.4, 8.6), (13.9, .8, 10.4, 8.6)])):
            with b.at(0, 0, 0, rz=a):
                with b.at(0, -q / 2, 0): timber(b, L, H2, xs, (0, 1.6, H2 - .5), br + [(s * x, 0.3, s * (x + 1.6), 1.7) for s in (-1, 1) for x in (1.0, 4.0, 8.2, 11.2)], wd)
        for s in (-1, 1):
            with b.at(s * w2 / 2, 0, 0, rz=90 * s): timber(b, d2, H2, (-d2 / 2 + .3, -1.9, 1.9, d2 / 2 - .3), (0, 1.6, H2 - .5), [(-9.6, .4, -7.2, 1.7), (9.6, .4, 7.2, 1.7), (-9.8, 6.9, -8, 8.6), (9.8, 6.9, 8, 8.6)], wd); b.box(0, -.09, H2, .55, .2, G - .6, wd, .05); [b.beam((q * 2.0, -.09, H2 + .3), (q * 2.0, -.09, H2 + G * .78), .5, .2, wd, .04, up=(0, -1, 0)) for q in (-1, 1)]; b.box(0, -.09, H2 + 4.9, d2 * .46, .2, .5, wd, .04); [b.beam((q * 8.4, -.09, H2 + .3), (q * 5.2, -.09, H2 + 4.0), .5, .2, wd, .04, up=(0, -1, 0)) for q in (-1, 1)]
        gable(b, w2, d2, H2, G, 1.5, 'shingle', 'bark', wd, 'wood_oak', gut=False, rafters=True)
        for x in (-7.2, 7.2): dormer(b, x, -d2 / 2 + 1.2, H2 + 1.4, 4.6, 3.6, 2.8, 6, 'plaster_cream', 'shingle', 'bark', fw(0, .5, 2.4, 2.6), wd)
        with b.at(4.2, 3.6, H2 + 3): b.box(0, 0, 0, 3.2, 3.0, 10.4, 'cobble', .1); b.box(0, 0, 10.2, 3.8, 3.6, .6, 'stone', .1); [b.lathe([(.5, 0), (.5, .15), (.36, .3), (.34, 1.3), (.46, 1.4), (.46, 1.6), (.3, 1.6), (.3, .8)], 'roof:clay:2', x, 0, 10.7, 14) for x in (-.75, .75)]
    # sign, door light, tables, barrels
    with b.at(-2, F - 1.2, z1 + .55): board(b, 8.6, 1.9, 'DRAGON INN', 'wood_walnut', 'paint:sun', 'wood_oak', font='LuckiestGuy')
    b.beam((-6.6, F, 8.0), (-6.6, F - 4.6, 8.0), .3, .36, wd); b.beam((-6.6, F, 6.4), (-6.6, F - 2.0, 7.9), .24, .24, wd); [chain(b, (-6.6, F - y, 7.9), (-6.6, F - y + .001, 7.1), 0, .10, L=.3) for y in (1.6, 4.0)]
    for s in (-1, 1):
        with b.at(-6.6 + s * .16, F - 2.8, 4.9, rz=90 * s): b.soft(arched(3.0, 2.2, .5), .16, 'wood_oak', .05); b.lathe([(0, 0)], 'metal:gold') if False else None; b.soft([(-.5, .45), (.4, .45), (.4, .7), (.72, .8), (.72, 1.35), (.4, 1.45), (.4, 1.7), (-.5, 1.7)], .10, 'metal:gold', .03) if False else [b.M.append(b.M[-1] @ A([[1, 0, 0, 0], [0, 1, 0, -.10], [0, 0, 1, 0], [0, 0, 0, 1.]])), b.soft([(-.5, .4), (.35, .4), (.35, 1.55), (-.5, 1.55)], .10, 'metal:gold', .03), b.soft([(-.6, 1.4), (-.4, 1.8), (-.1, 1.65), (.2, 1.85), (.45, 1.6), (.42, 1.35)], .12, 'paint:white', .04), b.tube([(.35, .03, .65), (.7, .03, .7), (.75, .03, 1.2), (.35, .03, 1.3)], .07, 'metal:gold', 6), b.M.pop()]
    [torch(b, x, 6.3, F, 1.1) for x in (1.4, -5.3)]; hang_lamp(b, 13.6, F - 1.1, z1, .5); hang_lamp(b, -13.4, F - 1.1, z1, .5)
    b.box(-2, F - 1.4, -.02, 7, 2.8, .7, 'stone', .1); steps(b, 6, 2, .5, .9, 'stone', F - 2.6) if False else None
    for x in (6.0, 11.6): table(b, x, F - 4.4, 0, 4.4, 2.4, 2.5); [bench(b, x, F - 4.4 + s * 2.1, 0, 4.2) for s in (-1, 1)]; [(b.lathe([(0, 0), (.26, 0), (.24, .55), (.19, .55), (.19, .1), (0, .1)], 'wood_honey', x + q, F - 4.4 + e, 2.52, 12), b.lathe([(0, .5), (.2, .5), (.24, .62), (.12, .74), (0, .74)], 'paint:white', x + q, F - 4.4 + e, 2.52, 10), b.tube([(x + q + .24, F - 4.4 + e, 2.62), (x + q + .42, F - 4.4 + e, 2.7), (x + q + .42, F - 4.4 + e, 2.9), (x + q + .24, F - 4.4 + e, 3.0)], .04, 'metal:iron', 5)) for q, e in ((-1.2, .4), (.9, -.3))]
    barrel(b, -12.6, F - 1.7, 0); barrel(b, -10.4, F - 1.9, 0); barrel(b, -11.5, F - 2.0, 2.5, .8, 2.0, rz=20); barrel(b, -11.4, F - 4.3, 0, .9, 2.4, 1, rz=80); crate(b, -8.6 + .6, F - 2.0, 0, 1.7, 12); ivy(b, [(14.2, .5), (13.6, 3.5), (14.3, 6.6), (13.8, 9.6)], 1.3, 12, y=F - .2)
@ready(view=(-26, 11))
def Blacksmith(b):
    wd = 'wood_dark'; b.box(0, 0, -.02, 32, 21, .5, 'cobble', .15); b.box(6.5, -1.0, .4, 18, 17.4, .12, 'pavement', .02)
    # house on the left side
    with b.at(-9, 0, .45):
        fw = lambda x, z=2.8, **k: win(x, z, 3.0, 3.8, wd, 2, 3, casek=.8, sill=wd, mid=False, lit=True, **k); four(b, 12.6, 17, 9.6, 'cobble', [door(-2, 4.4, 7.8, 'wood_walnut', wd, 'plank', back='paint:slate'), fw(3)], [fw(-3), fw(3)], [fw(-4), fw(4)], [door(-2, 4.0, 7.6, 'wood_walnut', wd, 'plank', back='paint:slate')], gy=7.2, inn='plaster_room')
        for y, s in ((-8.5, 0), (8.5, 180)):
            with b.at(0, y, 9.6, rz=s): b.plate([(-6.4, .02), (6.4, .02), (0, 7.3)], .12, 'plaster_cream') if False else None; b.plate([(-6.0, .25), (6.0, .25), (0, 6.9)], .02, 'plaster_cream', back='plaster_cream') if False else None; timber(b, 12.6, 6.6, (0,), (-.1,), [(-3, .3, -3, 3.4), (3, .3, 3, 3.4), (-5.6, .3, -.3, 6.2), (5.6, .3, .3, 6.2)], wd)
        with b.at(0, 0, 0, rz=90): gable(b, 17, 12.6, 9.6, 7.2, 1.1, 'shingle', 'bark', wd, 'wood_oak', gut=False, rafters=True)
        b.light(0, -2, 6.5, 1.1, 13)
    # open workshop: posts, beams and roof
    X = (-1.6, 7.0, 15.0); Y = (-8.6, 8.4)
    for x in X:
        for y in Y: b.box(x, y, .45, .95, .95, 9.6, 'wood_oak', .12); b.box(x, y, .45, 1.5, 1.5, .8, 'stone', .1)
        b.box(x, 0, 9.9, .8, 18.6, .9, 'wood_oak', .1)
    for y, z in ((Y[0], 0), (Y[1], 0)): b.box(6.7, y, 9.4, 18.4, .8, .8, 'wood_oak', .1); [b.beam((x + q * .3, y, 7.6), (x + q * 2.1, y, 9.5), .42, .5, 'wood_oak', .08) for x in X for q in (-1, 1) if -1.6 <= x + q * 2 <= 15.6]
    with b.at(6.9, 0, 0): gable(b, 16.4, 18.0, 10.7, 5.6, 1.0, 'shingle', 'straw', wd, 'wood_oak', gut=False, rafters=True)
    for x in (-.9, 14.9): b.plate([(-8.8, 0), (8.8, 0), (0, 5.5)], .3, 'planks_oak') if False else None
    with b.at(15.0, 0, 10.7, rz=90): b.plate([(-9.0, 0), (9.0, 0), (0, 5.6)], .35, 'planks_oak'); timber(b, 18, 5.4, (0,), (-.2,), [(-4.2, .1, -4.2, 2.6), (4.2, .1, 4.2, 2.6)], wd)
    b.box(6.7, 8.5, .45, 16.4, .6, 9.2, 'planks_oak', .03)
    # forge with chimney and glowing coals
    with b.at(9.6, 5.2, .5):
        b.box(0, 0, 0, 7.6, 4.8, 3.0, 'cobble_dark', .15); b.box(0, 0, 2.9, 8.0, 5.2, .5, 'stone_dark', .1); b.box(0, 0, 3.3, 5.6, 3.4, .5, 'cobble_dark', .1); b.box(0, 0, 3.7, 4.8, 2.6, .12, 'neon:orange', .02); r = b.r; [rock(b, r.uniform(-2.2, 2.2), r.uniform(-1.1, 1.1), 3.85, r.uniform(.24, .42), r.uniform(.24, .4), .26, 'stone_dark' if i % 3 else 'neon:orange', i, 8, 6) for i in range(30)]; [flame(b, x, y, 3.8, 1.5) for x, y in ((-1.1, .2), (0, -.1), (1.0, .3))]; b.light(0, -1.5, 5.6, 2.4, 18, (1, .55, .2))
        for s in (-1, 1): b.box(s * 3.3, .9, 3.3, .9, 3.0, 4.0, 'cobble_dark', .1)
        for a, hw, dp in ((0, 4.0, 2.6),): z0, z1, k0, k1 = 7.2, 11.4, (4.0, 2.6), (1.7, 1.5); P = [(sx * k[0], sy * k[1] + (0 if z == z0 else .7), z) for z, k in ((z0, k0), (z1, k1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [b.add('ashlar_dark', [P[i], P[j], P[j + 4], P[i + 4]], [(0, 1, 2, 3)], [unit(np.cross(A(P[j]) - P[i], A(P[i + 4]) - P[i]))] * 4) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]; b.box(0, 0, 6.9, 8.3, 5.5, .5, 'stone_dark', .08)
        b.box(0, .7, 11.0, 3.4, 3.0, 9.0, 'cobble_dark', .1); b.box(0, .7, 19.8, 4.0, 3.6, .6, 'stone_dark', .1); b.box(0, .7, 20.35, 2.4, 2.0, .1, 'neon:orange', .02)
        with b.at(-6.0, .4, 0): b.beam((0, 1.4, 3.6), (0, -1.6, 3.9), 1.6, .24, 'wood_oak'); b.beam((0, 1.4, 1.8), (0, -1.6, 1.7), 1.6, .24, 'wood_oak'); [b.box(0, 1.2 - i * .42, 1.85 + i * .01, 1.5 - (i % 2) * .22, .40, 1.75 + i * .06, 'paint:brown', .12) for i in range(7)]; b.tube([(.6, 1.0, 2.6), (2.6, 1.0, 3.4)], .22, 'metal:iron', 10); [b.box(0, y, 0, 1.0, .4, 1.8, 'wood_oak', .06) for y in (-1.1, 1.0)]
    # anvil on a log
    with b.at(4.6, -3.2, .5):
        b.cyl(0, 0, 0, 1.05, 1.7, 'wood_bark', 18); b.lathe([(1.0, 1.7), (0, 1.72)], 'paint:tan', n=18); [b.lathe([(1.07, z), (1.07, z + .16)], 'metal:iron', n=18) for z in (.3, 1.2)]; b.box(0, 0, 1.7, 1.5, 1.0, .3, 'metal:dark', .06); b.box(0, 0, 1.95, .9, .62, .6, 'metal:dark', .06); b.box(0, 0, 2.5, 2.0, .92, .62, 'metal:steel', .06); b.tube([(-1.0, 0, 2.86), (-1.6, 0, 2.9), (-2.1, 0, 2.98)], [.34, .22, .05], 'metal:steel', 12)
        b.beam((-.7, -.1, 3.19), (.9, .1, 3.19), .26, .12, 'neon:orange', .03); b.beam((.8, -.8, 3.28), (.55, .9, 3.28), .16, .16, 'wood_oak'); b.box(.55, .95, 3.12, .9, .42, .42, 'metal:dark', .06)
    # water barrel, grinding wheel, weapon stand, coal box
    barrel(b, 1.2, -6.6, .5, 1.1, 2.6); b.lathe([(.88, 2.62), (0, 2.62)], 'paint:sky', 1.2, -6.6, .5, 18)
    with b.at(12.0, -4.6, .5): [b.beam((s * .7, q * 1.2, 0), (s * .55, 0, 2.7), .24, .3, 'wood_oak') for s in (-1, 1) for q in (-1, 1)]; [b.M.append(b.M[-1] @ A([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 2.6], [0, 0, 0, 1.]])), b.lathe([(0, -.28), (1.35, -.28), (1.4, -.2), (1.4, .2), (1.35, .28), (0, .28)], 'stone', n=28), b.lathe([(0, -.95), (.12, -.95), (.12, .95), (0, .95)], 'metal:iron', n=10), b.M.pop()]; b.box(0, 0, .3, .9, 2.2, .7, 'wood_oak', .06)
    with b.at(-.2, -9.7 + .6, .45) if False else b.at(-9, -8.6, .5):
        with b.at(5.0, -.5, 0): b.box(0, 0, 0, .001 + 2.2, .6, .3, 'wood_oak') if False else None
    with b.at(-5.2, -10.1, 0):      # swords for sale
        b.box(0, 0, .3, 5.4, 1.4, .36, 'wood_oak', .06); b.box(0, .5, 2.6, 5.4, .24, .36, 'wood_oak', .05); [b.box(s * 2.5, .4, 0, .3, .5, 3.0, 'wood_oak', .05) for s in (-1, 1)]
        for i in range(5): x = -1.9 + i * .95; b.beam((x, -.1, .7), (x, .36, 3.6), .34, .09, 'metal:steel', .03); b.beam((x - .42, .37, 3.62), (x + .42, .37, 3.62), .16, .2, 'metal:gold', .05); b.beam((x, .38, 3.7), (x, .50, 4.4), .17, .17, ('paint:crimson', 'paint:navy', 'paint:brown', 'paint:dgreen', 'paint:purple')[i], .05); b.ball(x, .53, 4.52, .16, .16, .16, 'metal:gold', 10, 6)
    with b.at(14.0, 1.4, .5): b.box(0, 0, 0, 2.4, 3.2, 1.4, 'wood_oak', .06); r = b.r; [rock(b, r.uniform(-.9, .9), r.uniform(-1.2, 1.2), 1.4 + r.uniform(0, .25), .34, .32, .28, 'paint:black', 40 + i, 8, 6) for i in range(22)]
    with b.at(-9, -8.6 - .3, 8.6): board(b, 8.4, 1.5, 'BLACKSMITH', 'wood_walnut', 'paint:sun', 'wood_oak')
    for s, x in ((-1, -7.9), (1, -13.9)): pass
    torch(b, -8.6 - 5.6 + .4, 6.0, -8.6, 1.0); hang_lamp(b, 7.0, -8.2, 9.4, .7); crate(b, -14.0, -10.0, 0, 1.8, 10); barrel(b, -14.2, -12.2 + .3, 0, .8, 2.1); [log(b, (-16.9 + .1, 3 + i * .0, .5 + 0), (-16.8, 3, .5), .1, 'wood_bark') for i in ()]
    for i, (y, z) in enumerate(((2.0, 0), (3.1, 0), (4.2, 0), (2.55, .95), (3.65, .95), (3.1, 1.9))): log(b, (16.3 + .3, y - 2, .55 + z), (16.6 + 3.2 - 3.2, y - 2 + .001, .55 + z), .5, 'wood_bark') if False else b.tube([(15.9, y, .95 + z), (19.4 - 1.2, y, .95 + z)], .52, 'wood_bark', 12)
@ready(view=(26, 9))
def Windmill(b):
    m = 'plaster_white'; wd = 'wood_walnut'; b.lathe([(0, 0), (12, 0), (11.8, .5), (0, .5)], 'cobble', n=48); 
    b.lathe([(0, .4), (9.6, .4), (9.4, 3.2), (9.1, 3.5), (0, 3.5)], 'cobble', n=48) if False else None
    ww = lambda a, z: win(a, z, 2.0, 3.6, W_, 2, 3, round_=True, case=False, sill=None, lit=True)
    with b.at(0, 0, .4):
        rwall(b, 8.8, 9.5, 'cobble', [door(0, 4.6, 8.0, 'paint:dgreen', wd, 'plank', round_=True, case=False, back='paint:slate'), ww(65, 3.4), ww(-65, 3.4), ww(180, 3.4)], .9, 8.2, 44, jamb='stone', seam=130); disc(b, 8, .1, .2, 'planks_oak'); b.light(0, -2, 6, 1.2, 14)
        # gallery
        b.lathe([(7.4, 9.2), (11.0, 9.2), (11.0, 9.7), (7.4, 9.7)], 'planks_oak', n=48); n = 20
        for i in range(n):
            a = 360 * i / n
            with b.at(0, 0, 0, rz=a): b.beam((0, -8.2, 6.6), (0, -10.6, 9.2), .36, .4, wd, .06); b.beam((0, -7.6, 9.0), (0, -10.9, 9.0), .4, .4, wd, .06); b.box(0, -10.7, 9.6, .3, .3, 2.7, W_, .05); b.beam((0, -10.7, 9.8), (0, 0, 0), .1, .1, W_) if False else None
        for z in (10.7, 12.2): b.tube(ring(10.7, 60, 0, z + .0), .14, W_, 8, closed=True)
        rwall(b, 8.1, 17.5, m, [ww(-28, 3.0 + 9.6 * 0 + .2), ww(38, 8.0), ww(-100, 8), ww(150, 5)], .8, 5.6, 44, jamb='wood_walnut', seam=95, jw=.36) if False else None
        with b.at(0, 0, 9.6): rwall(b, 8.05, 17.5, m, [door(30, 3.4, 6.4, 'paint:dgreen', wd, 'plank', round_=True, case=False, back='paint:slate'), ww(-32, 2.0), ww(40, 9.6), ww(-95, 8), ww(150, 5)], .8, 5.6, 44, jamb=wd, seam=95, jw=.36)
        z = 27.0; b.lathe([(5.4, 0), (6.2, .05), (6.3, .5), (6.0, .9), (5.4, .9)], wd, 0, 0, z, 44)
        for i in range(24):
            with b.at(0, 0, z - .8, rz=15 * i): b.box(0, -5.85, 0, .36, .6, .85, wd, .06)
        cone(b, [(6.7, z + .7), (6.3, z + 2.2), (5.2, z + 4.6), (3.4, z + 6.6), (1.5, z + 7.8), (0, z + 8.2)], 'bark', 'shingle', .9, 1.1)
    # cap gable for the axle
    z = 31.2
    with b.at(0, -4.6, z - 2.6): b.box(0, 0, 0, 3.6, 4.6, 4.2, 'planks_dark', .06); [b.box(s * 1.75, -2.2, 0, .3, .3, 4.2, wd) for s in (-1, 1)]
    with b.at(0, -4.4, 0, rz=90): gable(b, 4.8, 3.6, z + 1.6, 1.6, .4, 'shingle', 'bark', wd, gut=False, th=.2, cap=.22, eave=.4)
    with b.at(0, -5.6, z, rx=4):
        b.tube([(0, 1.5, 0), (0, -1.9, 0)], .5, 'metal:iron', 16)
        with b.at(0, -2.2, 0, part='Sails'):
            with b.at(0, 0, 0, rx=90): b.lathe([(0, -.55), (.95, -.55), (1.05, -.45), (1.05, .45), (.95, .55), (.5, .62), (.38, .95), (0, 1.05)], 'metal:iron', n=20)
            L = 16.5
            for q in range(4):
                with b.at(0, 0, 0, ry=90 * q + 28):
                    b.beam((0, 0, .3), (0, 0, L), .56, .46, wd, .07); w = 3.7
                    def P(u, v): return (.35 + u * w, .02 - .55 * u * (1 - .45 * v) + .1, 3.0 + v * (L - 3.4))
                    [b.beam(P(-.18, i / 12), P(1.0, i / 12), .13, .17, 'wood_oak', .03, up=(0, 1, 0)) for i in range(13)]; [b.beam(P(u, 0), P(u, 1), .15, .15, 'wood_oak', .03, up=(0, 1, 0)) for u in (.33, .66, 1.0)]; b.sheet(lambda u, v: A(P(.04 + u * .92, .02 + v * .96)) + (0, -.14 - .16 * sn(math.pi * u) * sn(v * math.pi * 6) ** 2, 0), 6, 36, 'cloth:cream' if q % 2 == 0 else 'cloth:tomato', t=.05)
    with b.at(0, -8.6, 0): b.box(0, -.9, -.02, 6.4, 2.2, .45, 'stone', .08)
    for i, (x, y, o) in enumerate(((5.2, -10.2, 'paint:honey'), (6.9, -9.6, None), (6.0, -11.2 - .4, None), (-6.4, -10.0, None))): sack(b, x, y, .0 if abs(x) > 6.8 else .0, 1, 'tan' if i % 2 else 'sand', o)
    barrel(b, -5.0, -10.3, 0); [grass(b, [(x, y)], 1.1, 12) for x, y in ((-9, -9), (9.6, -8), (11.8, -3.5), (-12.2, -2), (-11, -6))]
    with b.at(-9.4, -10.4, 0, rz=24): wheel(b, 0, 0, 1.9, 1.9, .45); 
    [bed(b, 4.4, 1.1, .1, ('red', 'yellow', 'white')) if False else None]; path_(b, [(0, -12.8), (.8, -14.9), (-.2, -17)])
    for a in range(-150, 151, 12):
        if abs(a) > 50: x, y, _ = pol(a, 12.5); bush(b, x, y, .7, .95, .85, .85, 34, ('leaf:leaf', 'leaf:dleaf'), .5) if a % 24 == 0 else [leaf1(b, (x + b.r.gauss(0, .5), y + b.r.gauss(0, .5), 0), (b.r.uniform(-.3, .3), b.r.uniform(-.3, .3), 1), (0, -1, 0), 1.7, .16, 'leaf:crust', .12) for _ in range(12)]
@ready(view=(22, 24))
def Battle_Arena(b):
    m = 'ashlar_sand'; R = 36; n = 20; st = 'stone'; H1, H2 = 13.0, 11.0; q = 360 / n
    b.lathe([(R + 1.6, 0), (R + 1.6, .8), (R + 1.0, .9), (R + 1.0, 1.5), (R - 3, 1.5)], 'stone', n=80)
    ops1 = [Op(a, 0, arched(5.6, 9.6), lambda b: None) for a in [q * i for i in range(n)]]; ops2 = [Op(a, 1.6, arched(4.6, 7.0), lambda b: None) for a in [q * i for i in range(n)]]
    with b.at(0, 0, 1.0): rwall(b, R, H1, m, ops1, 2.6, n=80, inn=m, jamb='stone', seam=180 - q / 2, jw=.7); b.lathe([(R - .1, H1 - .6), (R + .5, H1 - .4), (R + .8, H1 + .1), (R + .8, H1 + .5), (R - 2.6, H1 + .5)], st, n=80)
    with b.at(0, 0, 1.0 + H1 + .5): rwall(b, R - .3, H2, m, ops2, 2.2, n=80, inn=m, jamb='stone', seam=180 - q / 2, jw=.6); b.lathe([(R - .4, H2 - .6), (R + .3, H2 - .4), (R + .7, H2 + .1), (R + .7, H2 + .6), (R - 2.5, H2 + .6), (R - 2.5, H2 - .2)], st, n=80)
    for i in range(n):
        a = q * (i + .5)
        with b.at(0, 0, 0, rz=a): column(b, 0, -R - .4, 1.4, H1 - 1.0, .72, st); column(b, 0, -R - .3, 1.5 + H1 + .5, H2 - .8, .60, st)
        if i % 5 == 2: [None]
    for i in range(n * 2): arcb(b, R - 2.4, R + .2, 1.0 + H1 + H2 + 1.0, 1.5, 180 / n * i - 2.7, 180 / n * i + 2.7, m, 3)
    # seats inside and the sand floor
    Rs = 20.0; pr = [(Rs, 0), (Rs, 5.0), (Rs + .8, 5.0), (Rs + .8, 4.2)]; k = 8; dx, dz = (R - 3.0 - Rs - .8) / k, (H1 + H2 - 6.4) / k
    for i in range(k): pr += [(Rs + .8 + dx * i + (1.0 if i == 0 else 0), 4.2 + dz * i), (Rs + .8 + dx * (i + .5), 4.2 + dz * i), (Rs + .8 + dx * (i + .5), 4.2 + dz * (i + 1))]
    pr = [pr[0]] + [p for i, p in enumerate(pr[1:]) if p != pr[i]]; pr += [(R - 2.4, 4.2 + dz * k)]; b.lathe(pr[::-1], 'stone_white', 0, 0, 1.0, 72, sharp=10); b.lathe([(Rs + .85, 0), (Rs + 1.9, 3.8), (R - 2.45, 3.8 + dz * k - .3)], 'ashlar_sand', 0, 0, 1.0, 72, sharp=10); b.lathe([(Rs - .08, 0), (Rs - .08, 5.0), (Rs - .04, 5.05), (Rs + .9, 5.05), (Rs + .9, 4.6)][::-1], m, 0, 0, 1.0, 72, sharp=10); disc(b, Rs + 1, .8, .5, 'plaster_sand', 60)
    for a in range(0, 360, 45): [arcb(b, Rs + 1.2 + dx * (i + .0), Rs + 1.4 + dx * (i + .5), 5.2 + dz * i - .2, dz * .55 + .2, a + 22.5 - 2.6, a + 22.5 + 2.6, 'stone', 2) for i in range(k)]
    # gates of the fighters
    for a in (0, 180):
        with b.at(0, 0, 1.0, rz=a):
            with b.at(0, -Rs + .1, 0): b.box(0, 0, 0, 8.4, 1.2, 5.0, st, .1) if False else None
        with b.at(0, 0, 1.3, rz=a):
            y = Rs - .12; P = arched(4.6, 4.6); b.add('paint:black', [(p[0], y - .02, p[1]) for p in P], [tuple(range(len(P)))], [(0, -1, 0)] * len(P)); b.sweep([(-.05, -.3), (-.05, .4), (.6, .4), (.6, -.3)], [(p[0], y, p[1]) for p in P[1:] + P[:1]], (0, -1, 0), st); [b.box(x, y - .15, 0, .2, .2, 4.4 - abs(x) * .7, 'metal:iron', .04) for x in np.linspace(-1.9, 1.9, 7)]; [b.box(0, y - .15, z, 4.4, .16, .2, 'metal:iron', .04) for z in (.9, 2.3)]
    for a in range(0, 360, 60):
        x, yy, _ = pol(a + 30, Rs - .15)
        with b.at(x, yy, 6.0, rz=a + 210): torch(b, 0, -1.4, -.05, 1.1)
    # banners outside, flags on top, royal box
    for i, a in enumerate(range(0, 360, 36)):
        with b.at(0, 0, 0, rz=a + 9): banner(b, 0, 1 + H1 - .8, 2.6, 7.6, ('crimson', 'royal')[i % 2], 'amber', -R - 1.35, ('star', 'crown')[i % 2])
    for a in range(0, 360, 36): x, y, _ = pol(a, R - 1.2); flagpole(b, x, y, 1 + H1 + H2 + 1.1, 8.4, ('crimson', 'amber', 'royal')[a // 36 % 3], 4.2, 2.4)
    with b.at(0, Rs + 6.5, 9.6): b.box(0, 0, 0, 10, 6.6, 1.0, st, .1); [column(b, x, y, 1, 7.0, .4, 'stone_white') for x in (-4.4, 4.4) for y in (-2.8, 2.8)]; [b.box(0, y, .9, 8, .5, 1.4, st, .08) for y in (-2.9,)]; hip(b, 9.4, 6.2, 8.2, 2.6, .8, 'shingle', 'red', 'metal:gold', gut=False); b.box(0, 1.2, 1, 2.2, 1.6, 1.4, 'metal:gold', .12); b.box(0, 1.9, 2.3, 2.2, .4, 3.2, 'metal:gold', .1); b.box(0, 1.1, 2.4, 1.7, 1.3, .3, 'cloth:crimson', .1); [b.ball(s * .95, 1.9, 5.7, .3, .3, .3, 'metal:gold', 12, 8) for s in (-1, 1)]
    r = b.r
    for x, y, a in ((-6, -4, 30), (7.5, 3, -50), (2, 9, 80)):
        with b.at(x, y, 1.3, rz=a): barrel(b, 0, 0, 0, .8, 2.0) if a != 30 else crate(b, 0, 0, 0, 2.2)
    with b.at(0, 0, 1.28): b.lathe([(8.4, 0), (8.4, .10), (7.6, .10), (7.6, 0)], st, n=60)
@ready(view=(28, 12))
def Greek_Temple(b):
    m = 'stone_white'; W, D = 34, 50; b.box(0, 0, -.02, W + 8, D + 8, 1.1, 'ashlar_light', .1); b.box(0, 0, 1.0, W + 5.4, D + 5.4, 1.1, 'ashlar_light', .1); b.box(0, 0, 2.0, W + 2.8, D + 2.8, 1.1, 'ashlar_light', .1); b.box(0, 0, 3.0, W + 1.4, D + 1.4, .16, 'pavement', .02); steps(b, 12, 6, 3.1, .9, 'stone', -D / 2 - .7); Z = 3.1; H = 17
    def fcol(x, y, h, r):
        """fluted column"""
        n = 20; b.box(x, y, Z, r * 2.9, r * 2.9, .5, m, .08); b.lathe([(r * 1.35, .5), (r * 1.4, .7), (r * 1.1, .95), (r * 1.18, 1.1), (r * 1.02, 1.2)], m, x, y, Z, 28); P, N, UV = [], [], []; Zs = [1.15, 3.5, 7, 11, h - 1.7]; N_ = n * 4
        for v in Zs:
            t = (v - 1.15) / (h - 2.85); R = r * (1.0 - .16 * t + .03 * sn(math.pi * t))
            for j in range(N_ + 1): a = 2 * math.pi * j / N_; f = abs(sn(a * n / 2)); P.append((x + cs(a) * R * (1 - .085 * f), y + sn(a) * R * (1 - .085 * f), Z + v)); g = -.085 * n / 2 * cs(a * n / 2) * (1 if sn(a * n / 2) >= 0 else -1) * -1; N.append(unit((cs(a) - sn(a) * g * .9 * -1 * -1, sn(a) + cs(a) * g * .9 * -1 * -1 if False else sn(a) - cs(a) * g * -.9, 0))); UV.append((a * r, v))
        k = N_ + 1; b.add(m, P, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(Zs) - 1) for j in range(N_)], N, UV); b.lathe([(r * .86, h - 1.75), (r * .94, h - 1.6), (r * .86, h - 1.45), (r * .95, h - 1.2), (r * 1.35, h - .7), (r * 1.4, h - .55)], m, x, y, Z, 28); b.box(x, y, Z + h - .6, r * 3.0, r * 3.0, .6, m, .08)
        for s in (-1, 1):
            for q in (-1, 1):       # scrolls
                with b.at(x + s * r * 1.22, y + q * r * 1.25, Z + h - 1.0): b.tube([(0, -.18, 0), (0, .18, 0)], .42 * r, m, 14); b.tube([(0, -.24, 0), (0, .24, 0)], .16 * r, 'metal:gold', 10)
    X = np.linspace(-W / 2 + 1.3, W / 2 - 1.3, 6); Y = np.linspace(-D / 2 + 1.3, D / 2 - 1.3, 9)
    [fcol(x, y, H, 1.1) for x in X for y in (Y[0], Y[-1])]; [fcol(x, y, H, 1.1) for x in (X[0], X[-1]) for y in Y[1:-1]]
    z = Z + H; b.box(0, 0, z, W, D, 1.5, m, .08); b.box(0, 0, z + 1.45, W + .5, D + .5, .34, m, .06); b.box(0, 0, z + 1.75, W - .1, D - .1, 1.9, m, .06)
    for a, L, q in ((0, W, D), (180, W, D), (90, D, W), (-90, D, W)):
        with b.at(0, 0, z + 1.8, rz=a): n = round(L / 2.9); [(b.box(-L / 2 + (i + .5) * L / n, -q / 2 - .02, 0, 1.1, .3, 1.75, m, .04), [b.box(-L / 2 + (i + .5) * L / n + e, -q / 2 - .15, .1, .22, .16, 1.5, 'paint:royal', .03) for e in (-.32, 0, .32)]) for i in range(n)]; [star_(b, -L / 2 + (i + 1) * L / n, -q / 2 - .02, .9, .55, 'metal:gold', .12) for i in range(n - 1)]
    cornice(b, W, D, z + 3.6, m, k=1.5, dent=1.1); zt = z + 4.8
    for s in (0, 180):
        with b.at(0, 0, zt, rz=s):
            with b.at(0, -D / 2 - .1, 0): b.plate([(-W / 2 - .6, 0), (W / 2 + .6, 0), (0, 7.4)], .9, 'plaster_sky'); [b.beam((q * (W / 2 + 1.5), -.35, .1), (q * -.1, -.35, 8.0), 1.3, .8, m, .08, up=(0, -1, 0)) for q in (-1, 1)]; b.box(0, -.35, -.1, W + 3.2, 1.3, .6, m, .08); b.lathe([(0, 0)], m) if False else None
            with b.at(0, -D / 2 - .2, 2.7): b.M.append(b.M[-1] @ A([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]).T if False else b.M[-1]); b.M.pop(); star_(b, 0, 0, 0, 1.0, 'metal:gold', .4, .5); [b.beam((1.5 * cs(t), -.2, 1.5 * sn(t)), (2.2 * cs(t), -.2, 2.2 * sn(t)), .3, .2, 'metal:gold', .05, up=(0, -1, 0)) for t in np.arange(12) * math.pi / 6]; [b.tube([(q * (2.8 + i * 1.15), -.15, -1.7 + .35 * sn(i * 1.7)) for i in range(8)], [.42, .36, .3, .26, .22, .18, .14, .05], 'metal:gold', 8) for q in (-1, 1)]
    with b.at(0, 0, 0, rz=90): gable(b, D + .6, W + 1.8, zt + .3, 7.6, .9, 'kawara', 'clay', m, gut=False, eave=.6)
    for s in (-1, 1): [b.lathe([(.7, 0), (.7, .4), (.3, .7), (.2, 1.1), (.9, 1.9), (1.1, 2.6), (.6, 3.1), (0, 3.3)], 'metal:gold', x, s * (D / 2 + .8), zz, 14) for x, zz in ((-W / 2 - 1.2, zt + .6), (W / 2 + 1.2, zt + .6), (0, zt + 8.4))]
    # inner hall
    with b.at(0, 2, Z): four(b, 22, 34, 16.8, 'ashlar_light', [door(0, 7.4, 11.5, 'metal:gold', 'stone_white', 'panel', double=True, open_=68, top='hood')], t=1.0, inn='plaster_sky'); b.box(0, 0, 0, 21, 33, .2, 'checker_black', .02); b.light(0, -8, 9, 1.6, 20); b.light(0, 6, 9, 1.8, 20)
    with b.at(0, 12, Z + .2): b.box(0, 0, 0, 8, 6, 2.4, 'stone_white', .12); g = 'metal:gold'; b.lathe([(0, 0), (1.9, 0), (1.7, 1.6), (1.35, 3.6), (1.1, 5), (0, 5.1)], g, 0, 0, 2.4, 24, sharp=70); [b.tube([(s * .3, 0, 7.2), (s * 1.2, -.1, 7.0), (s * 1.75, -.3, 5.8), (s * 1.6 if s < 0 else 2.0, -1.0 if s < 0 else -.4, 4.9 if s < 0 else 7.2)], [.5, .42, .36, .26], g, 10) for s in (-1, 1)]; b.lathe([(1.05, 4.8), (1.2, 6.2), (.9, 7.2), (.4, 7.6), (.36, 8.0)], g, 0, 0, 2.4 - 2.4 + 2.2, 20, sharp=70); b.ball(0, -.05, 10.9, .72, .78, .88, g, 18, 12); [b.lathe([(.05, 0), (.13, .2), (0, .8)], g, .74 * cs(a), .74 * sn(a), 11.3, 6) for a in np.arange(12) * .5236]; b.tube([(2.0, -.5, 2.6), (2.0, -.5, 12.6)], .12, g, 8); b.lathe([(0, 0), (.4, .5), (0, 1.8)], g, 2.0, -.5, 12.5, 6)
    for s in (-1, 1):
        with b.at(s * 9.6, -D / 2 - 5.6, 0): b.box(0, 0, 0, 3.0, 3.0, 2.8, m, .12); b.lathe([(.5, 2.8), (.4, 3.4), (.9, 3.7), (2.0, 4.6), (2.1, 5.0), (1.8, 5.0), (.8, 4.1), (0, 4.0)], 'metal:brass', n=28); [flame(b, x, y, 4.3, 2.2) for x, y in ((-.6, .2), (.6, .1), (0, -.4))]; b.light(0, -.6, 6.4, 2.0, 18, (1, .62, .28)); pot(b, s * 4.0, .4, 0, 1.0, 1.8, m, 'tall')
def palm(b, x, y, z=0, h=11, seed=1, n=11, L=5.0):
    r = np.random.default_rng(abs(seed)); lx, ly = r.uniform(-1.4, 1.4), r.uniform(-1.2, .4); P = [(x + lx * t ** 2, y + ly * t ** 2, z + h * t) for t in np.linspace(0, 1, 14)]; b.tube(P, [.62 - .26 * t + (.05 if i % 2 else 0) for i, t in enumerate(np.linspace(0, 1, 14))], 'wood_bark', 12); c = A(P[-1]); [b.lathe([(.60 - .24 * t, 0), (.66 - .24 * t, .16), (.5 - .22 * t, .2)], 'paint:tan', *A(P[int(t * 13)]), 12) for t in np.linspace(.08, .95, 11)]; [b.ball(*(c + (.42 * cs(a), .42 * sn(a), -.5)), .32, .32, .36, 'paint:cocoa', 10, 7) for a in (0, 2.1, 4.2)]
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-.2, .2); u = A([cs(a), sn(a), 0]); el = r.uniform(.15, .75); LL = L * r.uniform(.85, 1.1); Q = [c + u * LL * t + A([0, 0, LL * (el * t - .95 * t * t)]) for t in np.linspace(0, 1, 9)]; b.tube(Q, [.11 - .09 * t for t in np.linspace(0, 1, 9)], 'paint:green', 5); s = np.cross(u, (0, 0, 1))
        for j in range(26): t = .10 + .88 * j / 25; k = min(int(t * 8), 7); p = Q[k] + (Q[k + 1] - Q[k]) * (t * 8 - k); d = unit(Q[k + 1] - Q[k]); w = 1.5 * sn(math.pi * (.12 + .86 * t)) ** .7; [leaf1(b, p, d * .7 + s * q + A([0, 0, -.42]), (0, 0, 1), w, .26, 'leaf:leaf' if (i + j) % 3 else 'leaf:grassy', .12) for q in (-1, 1)]
def puff(b, x, y, z, q, qz, n, mats, L, core, r):
    """thick cloud of leaves: they lie like scales and hang a little"""
    b.ball(x, y, z, q * .80, q * .80, qz * .80, core, 10, 7); g = 2.39996; c = A([x, y, z])
    for i in range(n):
        h = 1 - 1.86 * (i + .5) / n; a = i * g + r.uniform(-.25, .25); u = A([math.sqrt(1 - h * h) * cs(a), math.sqrt(1 - h * h) * sn(a), h]); t = unit(np.cross(u, A([r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)]))); t = unit(t + A([0, 0, -.35])); l = L * r.uniform(.85, 1.3); leaf1(b, c + u * (q, q, qz) * r.uniform(.80, .92) - t * l * .4, t + u * r.uniform(.12, .55), u, l, l * .62, r.choice(mats), .16)
def ftree(b, h=14, R=5.5, n=11, leaves=72, mats=('leaf:leaf', 'leaf:leaf', 'leaf:dleaf', 'leaf:grassy'), core='leaf:dleaf', seed=3, L=1.0, bark='wood_bark', wide=1.0):
    """tree with a bent trunk, branches and thick clouds of leaves"""
    import random; r = random.Random(seed); T = [A([0, 0, -.1])]; d = A([r.uniform(-.12, .12), r.uniform(-.12, .12), 1.])
    for i in range(6): T.append(T[-1] + unit(d) * h * .46 / 6); d = unit(d + A([r.uniform(-.16, .16), r.uniform(-.16, .16), .12]))
    b.tube(T, h * A([.074, .050, .044, .040, .036, .032, .026]), bark, 10); [b.tube([(0, 0, .7), (h * .075 * cs(a), h * .075 * sn(a), .25), (h * .15 * cs(a), h * .15 * sn(a), -.1)], [h * .030, h * .024, h * .008], bark, 6) for a in np.arange(5) * 1.2566 + r.random()]
    top = T[-1]; C = [(top + A([0, 0, h * .26]), R * .56)]; g = 2.39996
    for i in range(n): q = (i + .5) / n; el = math.asin(1 - 1.35 * q); a = i * g + r.uniform(-.2, .2); C.append((top + A([R * .62 * wide * cs(a) * math.cos(el), R * .62 * wide * sn(a) * math.cos(el), h * .15 + R * .56 * math.sin(el)]), R * r.uniform(.36, .48)))
    for c, q in C[1:]:
        if c[2] < top[2] + h * .2: m = (T[-2] + c) / 2 + A([0, 0, -.2]); b.tube([T[-2], m, c], [h * .024, h * .016, h * .008], bark, 6)
    for i, (c, q) in enumerate(C): puff(b, *c, q, q * .84, int(leaves * (2.0 if i == 0 else 1.3)), mats if c[2] > top[2] + h * .1 else mats[:-1] + (core,), L * 1.25, core, r)
@ready(view=(24, 8))
def Big_Oak(b): ftree(b, 22, 10.5, 15, 95, ('leaf:dleaf', 'leaf:leaf', 'leaf:dleaf', 'leaf:leaf'), seed=21, L=1.5, wide=1.15)
@ready(view=(24, 8))
def Autumn_Tree(b): ftree(b, 15, 6.2, 10, 70, ('leaf:autumn', 'leaf:autumn', 'leaf:flame'), 'leaf:crust2', seed=23)
@ready(view=(24, 8))
def Pine_Tree(b): pine(b, 0, 0, 0, 18, 5.4, 7)
@ready(view=(24, 8))
def Small_Pine(b): pine(b, 0, 0, 0, 11, 3.8, 5)
@ready(view=(24, 8))
def Palm_Tree(b): palm(b, 0, 0, 0, 15, 3)
@ready(view=(24, 8))
def Palm_Tree_B(b): palm(b, 0, 0, 0, 12, 8, 10, 4.4)
V1, V2 = dict(view=(24, 14)), dict(view=(30, 18))
def water_(b, r, z, mat='water', n=40): b.lathe([(r, z), (0, z)], mat, n=n)
@ready(**V1)
def Village_Well(b):
    b.lathe([(2.0, 0), (3.0, 0), (2.8, 2.8), (3.0, 2.9), (3.0, 3.3), (1.9, 3.3), (2.0, 2.9), (2.0, 0)], 'cobble', n=28); water_(b, 2.05, 1.8, n=24); [b.box(s * 2.6, 0, 0, .5, .5, 8.6, 'wood_oak', .06) for s in (-1, 1)]; b.tube([(-2.9, 0, 6.6), (2.9, 0, 6.6)], .28, 'wood_walnut', 12); b.tube([(2.9, 0, 6.6), (3.4, 0, 6.6), (3.4, 0, 5.6), (3.9, 0, 5.6)], .1, 'metal:iron', 8); b.tube([(0, 0, 6.6), (0, 0, 3.9)], .06, 'paint:tan', 6); b.lathe([(0, 0), (.55, 0), (.68, 1.1), (.6, 1.1), (.5, .2), (0, .2)], 'wood_honey', 0, 0, 2.9, 18); b.tube([(-.62, 0, 4.0), (0, 0, 4.7), (.62, 0, 4.0)], .05, 'metal:iron', 6); gable(b, 7.4, 5.4, 8.2, 2.6, .5, 'shingle', 'terracotta' if False else 'bark', 'wood_dark', gut=False)
@ready(**V1)
def Wood_Fence(b): fence(b, (-8, 0, 0), (8, 0, 0), 3.2, 'wood_oak', 5.3, 2)
@ready(**V1)
def Hay_Bales(b): [b.lathe([(0, -1.6), (2.2, -1.6), (2.3, -1.4), (2.3, 1.4), (2.2, 1.6), (0, 1.6)], 'thatch', 0, 0, 0, 24) if False else (b.M.append(b.M[-1] @ A(Mx.Translation((x, y, 2.3)) @ Mx.Rotation(rad(90), 4, 'X') if a else Mx.Translation((x, y, 2.3)) @ Mx.Rotation(rad(90), 4, 'Y'))), b.lathe([(0, -1.7), (2.15, -1.7), (2.3, -1.5), (2.3, 1.5), (2.15, 1.7), (0, 1.7)], 'thatch', n=24), [b.lathe([(2.33, q), (2.33, q + .14)], 'paint:walnut', n=24) for q in (-.8, .7)], b.M.pop()) for x, y, a in ((-2.6, 0, 1), (2.6, .6, 0))]; hay(b, 5.8, -1.8, 0, 3.2, 1.7, 1.6, 20)
@ready(**V1)
def Hay_Cart(b): b.box(0, 0, 2.4, 9, 4.6, .3, 'planks_oak', .05); [b.box(0, s * 2.3, 2.6, 9, .2, 1.6, 'planks_oak', .04) for s in (-1, 1)]; b.box(-4.4, 0, 2.6, .2, 4.6, 1.8, 'planks_oak', .04); [wheel(b, 0, s * 2.9, 2.0, 2.0, .4, 10) for s in (-1, 1)] if False else [(b.M.append(b.M[-1] @ A(Mx.Translation((-.6, s * 2.8, 2.0)))), wheel(b, 0, 0, 0, 2.0, .4, 10), b.M.pop()) for s in (-1, 1)]; [b.beam((4.4, s * 1.5, 2.4), (9.4, s * 1.2, 1.2), .3, .3, 'wood_oak') for s in (-1, 1)]; [b.ball(x, y, z, q, q * .8, q * .6, 'thatch', 14, 9) for x, y, z, q in ((-2, 0, 3.7, 2.4), (1.6, .3, 3.6, 2.3), (0, 0, 4.7, 2.2))]
@ready(**V1)
def Sign_Post(b): b.box(0, 0, 0, .5, .5, 8.6, 'wood_oak', .08); b.lathe([(.5, 0), (0, .6)], 'wood_dark', 0, 0, 8.6, 4, a0=45); [(b.M.append(b.M[-1] @ A(Mx.Translation((0, 0, z)) @ Mx.Rotation(rad(a), 4, 'Z'))), b.M.append(b.M[-1] @ A(Mx.Translation((0, -.3, 0)))), b.soft([(-.6, 0), (3.0 * 1, 0), (3.8, .65), (3.0, 1.3), (-.6, 1.3)], .2, 'wood_honey', .05), b.M.pop(), b.text(t, 1.3, -.53, .36, .68, 'paint:cocoa', .06, 'FredokaOne'), b.M.pop()) for z, a, t in ((6.8, 0, 'TOWN'), (5.0, -28, 'FOREST'), (3.2, 24, 'LAKE'))]
@ready(**V2)
def Wood_Bridge(b):
    L, W = 34, 11; f = lambda t: 4.2 * math.sin(math.pi * t); n = 34
    for i in range(n): t = (i + .5) / n; dz = 4.2 * math.pi / L * math.cos(math.pi * t); a = math.atan(dz); b.M.append(b.M[-1] @ A(Mx.Translation((-L / 2 + t * L, 0, f(t) + .3)) @ Mx.Rotation(-a, 4, 'Y'))); b.box(0, 0, 0, L / n + .06, W, .4, 'wood_honey', .05); b.M.pop()
    for s in (-1, 1):
        P = [(-L / 2 + t * L, s * (W / 2 - .3), f(t)) for t in np.linspace(0, 1, 13)]; [b.beam(A(P[i]) + (0, 0, q), A(P[i + 1]) + (0, 0, q), .5 if q == .1 else .36, .7 if q == .1 else .34, 'wood_oak', .05, ext=.1) for i in range(12) for q in (.1, 3.6, 2.2)]; [b.box(p[0], p[1], p[2] - .3, .5, .5, 4.4, 'wood_oak', .07) for p in P[::2]]
    [b.box(x, s * 3.6, -.02, 1.0, 1.0, f((x + L / 2) / L) + .1, 'wood_dark', .08) for x in (-8, 0, 8) for s in (-1, 1)]
@ready(**V2)
def Stone_Bridge(b):
    L, W = 40, 16; f = lambda t: 5.2 * math.sin(math.pi * t); n = 20; T = np.linspace(0, 1, n + 1); arc = [(8.6 * cs(a), 4.6 * sn(a)) for a in np.linspace(math.pi, 0, 15)]; o = [(-L / 2, 0)] + [(-L / 2 + t * L, f(t) + .8) for t in T] + [(L / 2, 0)] + [(x, z) for x, z in arc[::-1]]
    both(b, o, W, 'ashlar', .05)
    for s in (-1, 1):
        for i in range(n): p, q = [(-L / 2 + t * L, s * (W / 2 - .5), f(t) + .8) for t in T[i:i + 2]]; b.beam(A(p) + (0, 0, 1.1), A(q) + (0, 0, 1.1), 1.0, 2.2, 'ashlar_light', .04, ext=.04); b.beam(A(p) + (0, 0, 2.4), A(q) + (0, 0, 2.4), 1.4, .4, 'stone', .06, ext=.05)
        m = 11; [(b.M.append(b.M[-1] @ A(Mx.Translation((0, s * (W / 2 + .06), 0)) @ Mx.Rotation(math.pi / 2 - math.pi * (i + .5) / m, 4, 'Y'))), b.box(0, 0, 8.3 if False else 4.6 + 0, 1.0, .3, 1.2, 'stone', .05), b.M.pop()) for i in range(0)]
        [b.box(x, s * (W / 2 - .5), f((x + L / 2) / L) + .8, 1.7, 1.7, 3.6, 'stone', .1) for x in (-19, 0, 19)]; [b.lathe([(0, 0), (.7, 0), (.5, .3), (.9, 1.0), (.5, 1.7), (0, 1.9)], 'stone', x, s * (W / 2 - .5), f((x + L / 2) / L) + 4.4, 16) for x in (-19, 19)]
@ready(**V1)
def Big_Rock(b): rock(b, 0, 0, 0, 5.4, 4.2, 5.6, 'stone_dark', 3, 18, 12, .26); rock(b, 4.6, -1.8, 0, 2.6, 2.2, 2.4, 'stone_dark', 5); [puff(b, x, y, .6, .9, .7, 34, ('leaf:grassy', 'leaf:leaf'), .7, 'leaf:dleaf', b.r) for x, y in ((-4.6, -2.2), (2.2, -3.8))]
@ready(**V1)
def Rock_Group(b): rocks(b, [(0, 0, 0, 2.2, 1.8, 1.9), (2.6, .8, 0, 1.4, 1.2, 1.1), (-2.2, -.8, 0, 1.2, 1.0, .9), (.9, -2.0, 0, .8, .7, .6)], 'stone')
@ready(**V1)
def Tall_Grass(b): r = b.r; [leaf1(b, (r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6), 0), (r.uniform(-.9, .9), r.uniform(-.9, .9), 1.5), (0, 0, 1), r.uniform(1.0, 2.0), .26, r.choice(('leaf:grassy', 'leaf:leaf')), .35) for _ in range(70)]; [flower(b, r.uniform(-1.4, 1.4), r.uniform(-1.4, 1.4), r.uniform(1.0, 1.6), .26, r.choice(('leaf:petalw', 'leaf:petaly', 'leaf:petalp'))) for _ in range(6)]
def both(b, o, w, mat, r=.14):
    """outline in the x-z plane, w wide along y, soft edges on both sides"""
    with b.at(0, -w / 2, 0): b.soft(o, w / 2, mat, r)
    with b.at(0, w / 2, 0, rz=180): b.soft([(-x, z) for x, z in o], w / 2, mat, r)
