"""kingdoms.py: the pieces of the kingdoms. Fire, ice, desert, snow and green land.
Castles, temples, walls and houses are the finished pieces of ancient_world.py and war_camp.py in other materials (recolor), snow and sand are laid on top (dress).
Everything else here is natural: caves, lava, frozen lakes, crystals, trees, waterfalls"""
from contextlib import contextmanager
from lands import *
from ancient_world import *
from ancient_world import ftree, crown, bowl
import ancient_world as AW, war_camp as WC
from war_camp import pole
def _tex(name, size):
    def d(f): tex.ALL[name] = lambda: f(name); bk.SIZE.setdefault(name.split('_')[0], size); return f
    return d
def plates(seed, k, wob=26):
    """distance to the cracks between plates, and a number per plate"""
    N, J, I = tex.N, tex.J, tex.I; q = np.random.default_rng(seed); wx, wy = tex.noise(N, 2.7, seed + 1) * wob, tex.noise(N, 2.7, seed + 2) * wob; p = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + q.uniform(.1, .9, (k * k, 2))) * N / k; d1 = np.full((N, N), 1e9); d2 = d1.copy(); w = np.zeros((N, N), int)
    for i, (x, y) in enumerate(p): d = np.hypot((J + wx - x + N / 2) % N - N / 2, (I + wy - y + N / 2) % N - N / 2); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); w = np.where(n, i, w); d1 = np.minimum(d1, d)
    return d2 - d1, q.uniform(-1, 1, k * k)[w]
@_tex('basalt', 16)
def _basalt(nm): e, r = plates(801, 7); f, g = tex.noise(tex.N, 2.0, 803), tex.noise(tex.N, 1.0, 804); t = tex.ss(3, 16, e); col = C3('#3a3236') * (1 + .16 * r + .14 * f + .09 * g)[..., None] * (.45 + .55 * t)[..., None]; tex.save(nm, col, .8 * t + .25 * f + .06 * g, 6, .86)
@_tex('lavacrack', 18)
def _lavacrack(nm): e, r = plates(811, 6, 34); f, g = tex.noise(tex.N, 2.0, 813), tex.noise(tex.N, 1.0, 814); m = .5 + .5 * tex.noise(tex.N, 2.9, 815); w = 3 + 15 * tex.ss(.35, .8, m); hot = np.exp(-(e / w) ** 2); glow = np.exp(-(e / (w * 3.6)) ** 2) * tex.ss(.2, .7, m); col = C3('#322a2d') * (1 + .16 * r + .14 * f + .09 * g)[..., None]; col = col * (1 - .7 * glow[..., None]) + C3('#a62a08') * .7 * glow[..., None]; col = col * (1 - hot[..., None]) + (C3('#ff6a10') * (1 - hot[..., None] ** 3) + C3('#ffd458') * hot[..., None] ** 3) * hot[..., None]; tex.save(nm, col, tex.ss(2, 18, e) * .9 + .22 * f, 6, .85)
@_tex('ice_smooth', 18)
def _ice(nm): e, r = plates(821, 5, 60); e2, _ = plates(822, 11, 40); f, g = tex.noise(tex.N, 2.6, 823), tex.noise(tex.N, 1.2, 824); a = np.exp(-(e / 3.2) ** 2) + .45 * np.exp(-(e2 / 2.0) ** 2) * (f > -.1); s = np.exp(-(e / 26) ** 2) * .3; t = (.5 + .35 * f + .12 * r)[..., None]; col = C3('#7fc4ea') * (1 - t) + C3('#c9ecfb') * t; k = np.clip(a * .75 + s, 0, 1)[..., None]; col = col * (1 - k) + k * C3('#f6fdff') + .02 * g[..., None]; tex.save(nm, col, .12 * f - .3 * a, 3, np.clip(.16 + .3 * k[..., 0], 0, 1))
@_tex('sandy_desert', 20)
def _sand(nm): N, J, I = tex.N, tex.J, tex.I; f, g, s = tex.noise(N, 2.8, 831), tex.noise(N, 3.2, 832), tex.noise(N, .4, 833); w = np.sin(2 * np.pi * (I / N * 15) + 5.5 * g + 1.3 * f); w = np.sign(w) * np.abs(w) ** .8; col = C3('#e6c083') * (1 + .06 * w + .06 * f + .035 * s)[..., None]; tex.save(nm, col, .3 * w + .1 * f + .04 * s, 3.0, .95)
@_tex('sandstone_pink', 8)
def _pink(nm): tex.ashlar(nm, ['#c98a68', '#d59a78', '#bd7d5d', '#dba587'], '#8f5a41', 840)
# ---------------------------------------------------------------- one finished piece in other materials
FIRE = {'ashlar*': 'ashlar_dark', 'stone_white': 'stone_dark', 'stone*': 'basalt', 'plaster*': 'plaster_dark', 'relief*': 'relief_grey', 'glaze_blue': 'lavacrack', 'pavement': 'basalt', 'cobble*': 'cobble_dark', 'mosaic': 'lavacrack', 'roof:*': 'roof:red', 'cloth:*': 'cloth:crimson', 'leaf:*': 'paint:ink', 'wood_*': 'wood_black', 'planks*': 'planks_black', 'gem:*': 'gem:#ff5a10', 'neon:orange': 'neon:#ff6a00', 'neon:yellow': 'neon:#ffb300', 'thatch': 'planks_black', 'grass*': 'basalt'}
ICE = {'ashlar*': 'ashlar_ice', 'stone_white': 'snowy', 'stone*': 'ice_smooth', 'plaster*': 'plaster_ice', 'relief*': 'ashlar_ice', 'glaze_blue': 'ice_smooth', 'pavement': 'ice_smooth', 'cobble*': 'ice_smooth', 'mosaic': 'ice_smooth', 'roof:*': 'roof:ice', 'cloth:*': 'cloth:royal', 'leaf:*': 'paint:snow', 'metal:gold': 'metal:chrome', 'gem:*': 'gem:cyan', 'neon:orange': 'neon:cyan', 'neon:yellow': 'neon:white', 'wood_*': 'wood_white', 'planks*': 'ice_smooth'}
NORTH = {'ashlar*': 'ashlar', 'stone_white': 'stone', 'plaster*': 'plaster_grey', 'relief*': 'relief_grey', 'glaze_blue': 'ashlar_dark', 'roof:*': 'roof:slate', 'cloth:*': 'cloth:navy', 'leaf:leaf': 'leaf:dleaf', 'leaf:grassy': 'leaf:dleaf', 'grass*': 'snowy', 'mosaic': 'cobble_dark'}
SANDY = {'ashlar*': 'ashlar_sand', 'stone_white': 'plaster_sand', 'stone*': 'ashlar_sand', 'cobble*': 'ashlar_sand', 'plaster*': 'plaster_sand', 'roof:*': 'roof:clay', 'cloth:navy': 'cloth:teal', 'cloth:royal': 'cloth:teal', 'pavement': 'ashlar_sand', 'leaf:*': 'leaf:grassy', 'grass*': 'sandy_desert', 'dirt': 'sandy_desert'}
ROSE = {'ashlar*': 'sandstone_pink', 'stone_white': 'plaster_peach', 'stone*': 'sandstone_pink', 'plaster*': 'plaster_peach', 'roof:*': 'roof:rosy', 'cloth:*': 'cloth:orange', 'cobble*': 'sandstone_pink', 'pavement': 'ashlar_sand'}
@contextmanager
def recolor(b, M):
    """everything that is built inside gets the materials of the table. 'roof:*' means every roof"""
    old = b.add; star = [(k[:-1], v) for k, v in M.items() if k.endswith('*')]
    def new(mat, *a, **k):
        q = mat.rsplit(':', 1)[0] if mat.count(':') > 1 else mat; return old(M.get(q) or next((v for s, v in star if q.startswith(s)), mat), *a, **k)
    b.add = new
    try: yield b
    finally: del b.add
def variant(name, of, M, top=None, depth=.6, extra=None, doc='', steep=None, **kw):
    f0 = PIECES[of]
    def f(b):
        with recolor(b, M): f0(b, **kw)
        if top: b.lights, L = [], b.lights; dress(b, top, depth, steep or (.38 if of == 'Castle' else .62)); b.lights = L
        if extra: extra(b)
    f.__name__ = name; f.__doc__ = doc or f'{of} in other materials' + (f' with {top} on top' if top else ''); f.made_of = of; globals()[name] = ready(**f0.opt)(f); return f
HOT, WARM = 'neon:#ff6a00', 'neon:#ffb300'
def blaze(b, x, y, z, h=3.0, n=6, seed=1, hot=HOT, warm=WARM):
    """fire with bent tongues"""
    r = random.Random(seed * 77 + int(x * 13 + y * 7))
    for i in range(n):
        a = i * 2.4 + r.random(); q = h * (.02 if i == 0 else .15) ; l = h * (1 if i == 0 else r.uniform(.45, .82)); w = l * (.15 if i == 0 else .13); s = r.choice((-1, 1)) * l * .10; ca, sa = cs(a), sn(a); P = [(x + ca * (q + o) - sa * k * s, y + sa * (q + o) + ca * k * s, z + l * t) for t, o, k in ((-.04, 0, 0), (.14, .06 * l, .5), (.36, .08 * l, 1), (.60, .03 * l, .2), (.82, -.02 * l, -.7), (1, 0, .3))]
        b.tube(P, [w * .5, w * 1.0, w * .95, w * .58, w * .26, .01], hot, 7)
        if i < 3: c = A((x, y, z)); d = unit(A((-.5, -1, .15))); b.tube([c + (A(p) - c) * .62 + d * w * .55 for p in P], [w * .3, w * .7, w * .62, w * .36, w * .15, .01], warm, 6)
def fires(L, k=2.2, mat=('#ff4d00', '#ffa400')):
    def e(b):
        for x, y, z in L: blaze(b, x, y, z, k * 1.7, 8); b.light(x, y, z + 2, 2.4, 26, (1, .5, .16))
    return e
# ---------------------------------------------------------------- natural pieces
def crystals(b, L, mat='gem:ice', core='neon:ice', seed=1):
    """six-sided crystals: x, y, z, height, radius, lean angle, lean"""
    r = random.Random(seed)
    for i, (x, y, z, h, R, a, t) in enumerate(L):
        d = unit(A([cs(a) * t, sn(a) * t, 1])); u = unit(np.cross(d, (0.3, .9, .1))); v = np.cross(d, u); o = A([x, y, z]); ph = r.random() * 2; ring = lambda k, s: [o + d * h * k + (u * cs(q) + v * sn(q)) * R * s for q in ph + np.arange(6) * math.pi / 3]; q = [ring(-.08, .62), ring(.16, 1.), ring(.70, .86)]; tip = o + d * h + (u * r.uniform(-.2, .2) + v * r.uniform(-.2, .2)) * R; P, F, Nn = [], [], []
        def face(*p): n = unit(np.cross(p[1] - p[0], p[2] - p[0])); n = n if n @ (sum(p) / len(p) - o - d * h * .4) > 0 else -n; k = len(P); P.extend(p); F.append(tuple(range(k, k + len(p)))); Nn.extend([n] * len(p))
        for j in range(6): [face(q[c][j], q[c][(j + 1) % 6], q[c + 1][(j + 1) % 6], q[c + 1][j]) for c in (0, 1)]; face(q[2][j], q[2][(j + 1) % 6], tip)
        b.add(mat, P, F, Nn); core and i % 2 == 0 and b.tube([o, o + d * h * .8], [R * .34, R * .05], core, 6)
def cluster(seed, n=11, R=4.2, H=9, x=0, y=0):
    r = random.Random(seed); L = [(x, y, 0, H, H * .15, r.uniform(0, 6), .06)]
    for i in range(n): a = i * 2.4 + r.uniform(-.3, .3); q = R * r.uniform(.30, 1); h = H * r.uniform(.28, .72) * (1.25 - q / R * .6); L.append((x + cs(a) * q, y + sn(a) * q, 0, h, h * r.uniform(.13, .18), a, .18 + .5 * q / R))
    return L
def ground_patch(b, R, mat, seed=1, z=.06, sy=.8, n=64, rim=None, wob=.16):
    """flat place with a natural edge"""
    q = np.random.default_rng(seed).uniform(0, 6.3, 4); a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = R * (1 + wob * (.5 * np.sin(2 * a + q[0]) + .35 * np.sin(3 * a + q[1]) + .3 * np.sin(5 * a + q[2]) + .15 * np.sin(9 * a + q[3]))); P = np.stack([r * np.cos(a), r * np.sin(a) * sy, 0 * a + z], 1); C = np.vstack([P, [[0, 0, z]]]); b.add(mat, C, [(i, (i + 1) % n, n) for i in range(n)], [(0, 0, 1)] * (n + 1))
    return P
def bank(b, P, mat='basalt', k=1.0, seed=1, every=1, sizes=(1.0, 2.2)):
    r = random.Random(seed)
    for i in range(0, len(P), every): x, y = P[i][:2]; s = k * r.uniform(*sizes); rock(b, x + r.uniform(-.4, .4), y + r.uniform(-.4, .4), .1, s * 1.15, s, s * r.uniform(.45, .85), mat, seed * 31 + i, 10, 7, .3)
def crust(b, fn, n, seed=1, mat='basalt', s=(1.0, 2.4), z=.16):
    """dark plates that swim on the lava"""
    r = random.Random(seed)
    for i in range(n): x, y = fn(r); q = r.uniform(*s); m = 8; a = np.linspace(0, 2 * np.pi, m, endpoint=False) + r.random(); R = [q * r.uniform(.62, 1.05) for _ in a]; b.add(mat, [(x + R[j] * .86 * cs(a[j]), y + R[j] * .7 * sn(a[j]), z + .22) for j in range(m)] + [(x + R[j] * cs(a[j]), y + R[j] * .82 * sn(a[j]), z - .12) for j in range(m)], [tuple(range(m))] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)], [(0, 0, 1)] * m + [unit((cs(q_), sn(q_), .5)) for q_ in a])
@ready(view=(-24, 26))
def Lava_River(b):
    """40 long along x; put several in a row (it starts and ends at the same place)"""
    f = lambda x: 3.0 * math.sin(x / 40 * 2 * math.pi); w = lambda x: 5.2 + .8 * math.cos(x / 40 * 4 * math.pi); X = np.linspace(-20, 20, 41); P = []
    for x in X: P += [(x, f(x) - w(x), .08), (x, f(x) + w(x), .08)]
    b.add('neon:#ff6a00', P, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(40)], [(0, 0, 1)] * len(P)); r = b.r
    for k in range(5): q = r.uniform(-.6, .6); p = r.uniform(0, 6); x0 = r.uniform(-19, 4); L = np.linspace(x0, x0 + 15, 16); b.sheet(lambda u, v: (x0 + 15 * u, f(x0 + 15 * u) + q * w(x0) + .5 * math.sin(5 * u + p) + (v - .5) * 1.1 * math.sin(math.pi * u), .13), 16, 1, 'neon:#ffb300', t=.01)
    crust(b, lambda r: (lambda x: (x, f(x) + r.uniform(-.85, .85) * w(x)))(r.uniform(-18, 18)), 44, 3)
    for s in (-1, 1): b.sheet(lambda u, v: (-20 + 40 * u, f(-20 + 40 * u) + s * (w(-20 + 40 * u) - .6 + 5.2 * v), 1.25 * math.sin(math.pi * min(1, v * 1.15 + .10)) * (1 + .3 * math.sin(u * 25 + s)) - .1), 40, 6, 'basalt', t=.02); bank(b, [(x, f(x) + s * (w(x) + .5)) for x in X], 'basalt', .72, 5 + s, 1)
    [b.light(x, f(x), 3, 2.2, 24, (1, .42, .10)) for x in (-12, 0, 12)]
@ready(view=(-24, 30))
def Lava_Lake(b):
    P = ground_patch(b, 19, 'neon:#ff6a00', 4, .10); r0 = lambda r: (lambda a, q: (q * cs(a), q * sn(a) * .8))(r.uniform(0, 6.3), 16 * r.random() ** .5); crust(b, r0, 90, 5, s=(1.0, 3.0)); ground_patch(b, 23.5, 'basalt', 4, .03); bank(b, P * 1.05, 'basalt', 1.05, 6, 1); [ground_patch_at(b, *r0(b.r), b.r.uniform(1, 2.2)) for _ in range(9)]; [b.light(x, y, 4, 3, 30, (1, .42, .10)) for x, y in ((-8, 0), (8, 2))]
def ground_patch_at(b, x, y, R, mat='neon:#ffb300', z=.14):
    with b.at(x, y, 0): ground_patch(b, R, mat, int(R * 99), z, .6, 20)
def bare(b, h=15, seed=3, bark='wood_black', tips=None, k=1.0):
    """tree without leaves, thick bent branches"""
    r = random.Random(seed); out = []
    def grow(p, d, L, R, lv):
        P = [p]
        for i in range(5): d = unit(d + A([r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(-.02, .20)])); P.append(P[-1] + d * L / 5)
        b.tube(P, list(np.linspace(R, R * .55 if lv else .03, 6)), bark, max(5, 10 - 2 * (3 - lv)))
        if lv:
            n = 3 if lv > 1 else 2
            for i in range(n): a = r.uniform(0, 6.3); s = P[-1 - (i % 2) * (lv < 3)]; grow(s, unit(d * .75 + A([cs(a), sn(a), .25]) * r.uniform(.6, 1.0)), L * r.uniform(.55, .74), R * .52, lv - 1)
        else: out.append(P[-1])
    grow(A([0, 0, -.2]), A([.06, .02, 1.]), h * .42, h * .055 * k, 3); [b.tube([(0, 0, .9), (h * .09 * cs(a), h * .09 * sn(a), .3), (h * .18 * cs(a), h * .18 * sn(a), -.15)], [h * .034, h * .026, h * .006], bark, 7) for a in np.arange(5) * 1.2566 + r.random()]; return out
@ready(view=(24, 8))
def Burnt_Tree(b): bare(b, 16, 5)
@ready(view=(24, 8))
def Burning_Tree(b):
    T = bare(b, 17, 9); [blaze(b, p[0] * f, p[1] * f, p[2] * (.60 + .40 * f) - .8, 2.6 + (i % 3) * .6, 5, i) for i, p in enumerate(T) for f in ((1, .72) if i % 2 else (1,))]; [blaze(b, 1.2 * cs(a), 1.2 * sn(a), .1, 3.2, 5, i) for i, a in enumerate((0, 2.1, 4.2))]; b.light(0, 0, 11, 4, 34, (1, .5, .16)); [rock(b, x, y, .1, .7, .6, .4, 'basalt', i + 3, 9, 6) for i, (x, y) in enumerate(((2.4, -1.2), (-2.2, 1.6)))]
@ready(view=(-26, 14))
def Fire_Rocks(b):
    c = Clay((-11, -9, -2), (11, 9, 17), .42); [c.crag((x, y, h * .45), (w, w * .8, h * .62), 40 + i, 12, .5, .06) for i, (x, y, w, h) in enumerate(((0, 1, 4.6, 15), (-5.4, -.6, 3.4, 9), (5.2, -1, 3.6, 10.5), (1.6, -5, 2.8, 5), (-2, 5, 3.4, 7)))]; c.done(b, 'lavacrack', .18); crystals(b, [(-1.6, -4.8, 0, 5.2, .75, -1.9, .5), (-3.2, -4.6, 0, 3.6, .55, -2.4, .7), (3.9, -4.6, 0, 4.2, .6, -1.0, .6)], 'gem:#ff5a10', 'neon:#ffb300', 2); b.light(0, -6, 3, 2, 20, (1, .45, .12))
@ready(view=(-24, 34))
def Cracked_Ground(b):
    """burnt ground with glowing cracks, 34 wide"""
    P = ground_patch(b, 18, 'lavacrack', 8, .05, .9); r = b.r; bank(b, P[::3], 'basalt', .6, 9)
    for i in range(7):
        a = i * .9 + r.uniform(-.2, .2); p = A([cs(a), sn(a) * .8]) * 2; L = [p]
        for j in range(8): a += r.uniform(-.55, .55); p = p + A([cs(a), sn(a)]) * 1.8; L.append(p)
        L = A(L); d = np.gradient(L, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; w = .34 * np.sin(np.linspace(.5, math.pi, 9))[:, None]; Q = np.vstack([L + nn * w, L - nn * w]); b.add('neon:#ff6a00', np.c_[Q, np.full(18, .09)], [(j, j + 1, j + 10, j + 9) for j in range(8)], [(0, 0, 1)] * 18)
    b.light(0, 0, 3, 2.4, 26, (1, .42, .10))
def cave(b, mat, top=None, inside=None, seed=1, floor='basalt'):
    """rock hill, 46 wide, with a cave: the mouth looks to -y, 12 wide, 11 high, 26 deep"""
    c = Clay((-26, -19, -2.5), (26, 21, 31), .62); [c.crag((x, y, h * .42), (w, d, h * .66), seed * 10 + i, 14, .6, .08) for i, (x, y, w, d, h) in enumerate(((0, 4, 17, 15, 27), (-14, 3, 11, 12, 19), (14, 5, 11, 12, 21), (-8, -8, 7, 7, 11), (10, -8, 7, 7, 10), (0, 12, 20, 9, 18)))]
    c.egg((0, 2, 4.2), (9.5, 11.0, 8.6), .6, True); c.rod((0, -20, 4.0), (0, 0, 4.2), 6.4, 6.0, .6, True); c.block((0, -6, -2.6), (5.6, 16, 3.0), .3, .3, True); c.done(b, mat, .22)
    P = [(x, y) for y in np.linspace(-15, 12, 10) for x in np.linspace(-9, 9, 7)]; b.box(0, -1, -.05, 18, 25, .14, floor, .02)
    if top: L, b.lights = b.lights, []; dress(b, top, .8); b.lights = L
    inside and inside(b)
def _lava_in(b):
    with b.at(0, 3, .12): ground_patch(b, 5.2, 'neon:#ff6a00', 5, .06, .9, 30); crust(b, lambda r: (r.uniform(-3.4, 3.4), r.uniform(-3, 3)), 7, 3, s=(.6, 1.2))
    [b.tube([(x, y, z + .5), (x + .1, y, z - l * .6), (x, y, z - l)], [.6, .34, .02], 'basalt', 7) for x, y, z, l in ((-4, -2, 11.4, 3), (3, 1, 12.2, 3.6), (0, 5, 12.0, 4), (-2, 8, 10.6, 2.6), (5, 5, 10.6, 2.6))]; crystals(b, [(-7, 5, .1, 4, .6, 2.6, .4), (7, 4, .1, 4.6, .7, .5, .4)], 'gem:#ff5a10', 'neon:#ffb300'); b.light(0, 2, 4, 4, 28, (1, .42, .10))
def _ice_in(mat='gem:ice'):
    def f(b): crystals(b, [(-7, 4, .1, 5.4, .8, 2.6, .4), (-6, 7, .1, 3.8, .6, 2.2, .6), (7, 3, .1, 6, .9, .4, .4), (6, 7.4, .1, 4, .6, .9, .5), (0, 10, .1, 6.6, 1.0, 1.5, .2)], mat, 'neon:ice', 4); ice_spikes(b, -5.2, 5.2, -11.6, 10.6, 13, 3.0, mat, 5); b.light(0, 4, 5, 3, 26, (.45, .8, 1))
    return f
@ready(view=(-24, 12))
def Lava_Cave(b): cave(b, 'strata_dark', None, _lava_in, 3)
@ready(view=(-24, 12))
def Ice_Cave(b): cave(b, 'ice_smooth', 'snow', _ice_in(), 5, 'ice_smooth')
@ready(view=(-24, 12))
def Snow_Cave(b): cave(b, 'strata_grey', 'snow', _ice_in(), 7, 'snowy')
@ready(view=(-24, 12))
def Desert_Cave(b): cave(b, 'strata', 'sand', lambda b: ([torch(b, x, 5.5, -9 + 0, 1.2) for x in ()], [amphora(b, x, y, .1, 1.5, i) for i, (x, y) in enumerate(((-6, 5), (-4.6, 7.4), (5.6, 6)))], bowl(b, 0, 7.5, .1, 1.1, 3.2)), 4, 'sandy_desert')
@ready(view=(-24, 12))
def Forest_Cave(b): cave(b, 'strata_grey', 'grass_deep', lambda b: ([bush(b, x, y, .6, 1.8, 1.6, 1.3, 60) for x, y in ((-9, -14), (9.6, -13.6))], b.light(0, 2, 5, 1.6, 22)), 6, 'dirt')
@ready(view=(-26, 12))
def Ice_Crystals(b): crystals(b, cluster(3, 12, 4.6, 11), 'gem:ice', 'neon:ice', 1); ground_patch(b, 6.4, 'snowy', 3, .08, .9, 40); b.light(0, -3, 4, 2, 20, (.45, .8, 1))
@ready(view=(-26, 12))
def Fire_Crystals(b): crystals(b, cluster(5, 12, 4.6, 10), 'gem:#ff5a10', 'neon:#ffb300', 1); ground_patch(b, 6.4, 'lavacrack', 3, .08, .9, 40); b.light(0, -3, 4, 2, 20, (1, .5, .15))
@ready(view=(-26, 10))
def Ice_Spire(b): crystals(b, [(0, 0, 0, 34, 3.6, 0, .02), (3.6, 1.4, 0, 22, 2.6, .4, .12), (-3.2, 2.0, 0, 18, 2.3, 2.6, .16), (1.4, -3.4, 0, 15, 2.0, -1.2, .18), (-2.8, -2.6, 0, 11, 1.7, -2.4, .3), (5.4, -2.2, 0, 9, 1.4, -.4, .4)], 'ice_smooth', None, 6); crystals(b, cluster(8, 10, 8, 6)[1:], 'gem:ice', 'neon:ice', 2); ground_patch(b, 9.5, 'snowy', 5, .08, .9, 40)
@ready(view=(-24, 28))
def Frozen_Lake(b):
    P = ground_patch(b, 24, 'ice_smooth', 6, .07); r = b.r; b.sheet(lambda u, v: (lambda a, q: (P[int(a) % 64][0] * q, P[int(a) % 64][1] * q, .05 + .9 * math.sin(math.pi * min(1, v * 1.05 + .06)) * (1 + .3 * math.sin(a * .8))))(u * 64, .965 + .20 * v), 64, 6, 'snowy', t=.02); bank(b, P[::4] * 1.06, 'stone_dark', .8, 7); crystals(b, cluster(9, 6, 2.6, 5, 17, 9), 'gem:ice', 'neon:ice'); [b.box(x, y, .06, 3.0 * k, .9 * k, .10, 'snowy', .05) for x, y, k in ((-8, 3, 2), (5, -6, 1.6), (9, 5, 1.3))]
@ready(view=(-24, 26))
def Frozen_River(b):
    """40 long along x; put several in a row"""
    f = lambda x: 3.0 * math.sin(x / 40 * 2 * math.pi); X = np.linspace(-20, 20, 41); P = [q for x in X for q in ((x, f(x) - 6, .07), (x, f(x) + 6, .07))]; b.add('ice_smooth', P, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(40)], [(0, 0, 1)] * len(P))
    for s in (-1, 1): b.sheet(lambda u, v: (-20 + 40 * u, f(-20 + 40 * u) + s * (5.2 + 5.4 * v), 1.2 * math.sin(math.pi * min(1, v * 1.1 + .08)) * (1 + .25 * math.sin(u * 25.13 + s)) - .06), 40, 7, 'snowy', t=.02); bank(b, [(x, f(x) + s * 6.0) for x in X[2::5]], 'stone_dark', .8, 5 + s)
def falls(b, frozen, mat, top):
    """cliff, 44 wide, 30 high, with a waterfall in the middle"""
    c = Clay((-25, -13, -2.5), (25, 13, 34), .66); [c.crag((x, y, h * .5), (w, d, h * .62), 70 + i, 14, .6, .08) for i, (x, y, w, d, h) in enumerate(((-15, 2, 10, 10, 29), (15, 2, 10, 10, 30), (0, 6, 15, 7, 26), (-8, -4, 5, 5, 11), (9, -5, 5, 5, 9)))]; c.block((0, -2, 29), (5.0, 12, 4.6), .6, .8, True); c.done(b, mat, .22); L, b.lights = b.lights, []; dress(b, top, .8); b.lights = L; r = b.r
    if frozen:
        for i in range(44): x = -5.6 + 11.2 * (i + r.random()) / 44; y = -1.4 - r.uniform(0, 1.6); h = 1.0 if i % 5 else r.uniform(.5, .8); z = 25.2; e = z * (1 - h); q = r.uniform(.45, .95); b.tube([(x, y + 2.6, z), (x, y + .3, z - .8), (x + r.uniform(-.2, .2), y - .3, z - (z - e) * .5), (x, y - .5, e)], [q * .8, q, q * .8, q * .9 if e < .5 else .03], 'gem:ice' if i % 3 == 0 else 'ice_smooth', 7)
        [rock(b, x, y, .2, q, q * .8, q * .6, 'ice_smooth', i + 60, 10, 7) for i, (x, y, q) in enumerate(((-5, -4.4, 2.2), (0, -5, 2.6), (5, -4.4, 2.3), (-2.4, -6.4, 1.5), (3, -6.6, 1.4)))]
        with b.at(0, -9.5, 0): P = ground_patch(b, 11.5, 'ice_smooth', 6, .07, .62); bank(b, P[::4], 'stone_dark', .7, 4)
    else:
        for i in range(5): x0 = -4.6 + 2.3 * i; b.sheet(lambda u, v: (x0 + (u - .5) * 3.0 * (1 + .15 * v) + .15 * math.sin(6 * v + i), 3.0 - 4.4 * min(1, v * 6) ** .5 - .5 * v - .25 * math.sin(3.1 * u) - .1 * (i % 2), 25.6 - 25.6 * max(0, v - .06) / .94), 5, 22, 'water', t=.04)
        [b.ball(x, y, z, q, q * .9, q * .7, 'paint:white', 9, 6) for x, y, z, q in ((r.uniform(-6.4, 6.4), r.uniform(-4.4, -2.4), r.uniform(.1, .8), r.uniform(.5, 1.25)) for _ in range(46))]
        with b.at(0, -9.5, 0): P = ground_patch(b, 12, 'water', 6, .07, .66); bank(b, P[::3], 'stone_dark', .75, 4); [bush(b, x, y, .6, 1.6, 1.5, 1.2, 60) for x, y in ((-12, 3), (12, 2))]
@ready(view=(-22, 12))
def Frozen_Waterfall(b): falls(b, True, 'strata_grey', 'snow')
@ready(view=(-22, 12))
def Waterfall(b): falls(b, False, 'strata_grey', 'grass_deep')
@ready(view=(-24, 28))
def Snow_Road(b):
    """road 40 long along x with trodden snow"""
    b.box(0, 0, -.05, 40, 9, .10, 'dirt', .02); [b.sheet(lambda u, v: (-20 + 40 * u, s * (3.4 + 4.6 * v) + .4 * math.sin(u * 25.13 + s) * (1 - v), 1.1 * math.sin(math.pi * min(1, v * 1.1 + .06)) - .05), 40, 6, 'snowy', t=.02) for s in (-1, 1)]; r = b.r; [b.ball(r.uniform(-19, 19), r.uniform(-3, 3), .02, r.uniform(.6, 1.7), r.uniform(.4, .9), .10, 'snowy', 10, 5) for _ in range(22)]; [(b.box(x, s * 5.2, 0, .5, .5, 4.4, 'wood_dark', .08), b.ball(x, s * 5.2, 4.5, .55, .55, .3, 'snowy', 10, 6)) for x in (-15, -5, 5, 15) for s in (-1, 1)]; [b.beam((x, s * 5.2, 3.0), (x + 10, s * 5.2, 3.0), .22, .3, 'wood_oak', .04) for x in (-15, -5, 5) for s in (-1, 1)]
@ready(view=(24, 8))
def Snowy_Pine(b): pine(b, 0, 0, 0, 19, 6.0, 13, True, ('leaf:dleaf', 'leaf:dleaf', 'paint:snow'))
@ready(view=(24, 8))
def Snowy_Tree(b): ftree(b, 14, 5.6, 10, 62, ('paint:snow', 'paint:snow', 'paint:iceb'), 'paint:snow', seed=33)
# ---------------------------------------------------------------- desert
@ready(view=(-30, 14))
def Great_Pyramid(b):
    """smooth pyramid, 110 wide, 72 high, with a golden top"""
    S, H = 110, 72; n = 18
    for i in range(n): w = S * (1 - i / n); h = H / n; b.box(0, 0, i * h, w, w, h + .01, 'ashlar_sand', .10) if i < n - 1 else None
    b.add('metal:gold', [(-3.1, -3.1, H - 4), (3.1, -3.1, H - 4), (3.1, 3.1, H - 4), (-3.1, 3.1, H - 4)], [(0, 1, 2, 3)], [(0, 0, 1)] * 4); q = 3.4; T = (0, 0, H + 1.2)
    for a in range(4): c, s = cs(a * math.pi / 2), sn(a * math.pi / 2); p = [(x * c - y * s, x * s + y * c, H - 4) for x, y in ((-q, -q), (q, -q))]; nn = unit(A([s, -c, .7])); b.add('metal:gold', [*p, T], [(0, 1, 2)], [nn] * 3)
    with b.at(0, -S / 2 - 1, 0): b.box(0, 3, 0, 18, 12, 15, 'ashlar_sand', .15); [b.box(s * 6.4, -3.4, 0, 3.2, 2.2, 13, 'relief_sand', .1) for s in (-1, 1)]; b.box(0, -3.4, 13, 19, 3, 2.4, 'relief_sand', .1); b.box(0, -3.05, 0, 9.4, .3, 12.4, 'paint:ink', .02); AW.disc_sun(b, 0, -5.0, 14.2, 2.2); [bowl(b, s * 12, -5, 0, 1.4, 4.2) for s in (-1, 1)]
def mudhouse(b, w, d, h, two=False, seed=1, cloth='teal'):
    """clay house with a flat roof"""
    m = 'plaster_sand'; r = random.Random(seed); dr = Op(-w * .18, 0, arched(3.6, 6.6), lambda b: None); wn = lambda x, z: Op(x, z, arched(1.9, 2.9), lambda b: ([b.box(q, .1, .1, .14, .14, 2.6, 'wood_dark', .03) for q in (-.45, 0, .45)], b.box(0, .5, -.1, 2.0, .06, 3.1, 'glow', .01)))
    four(b, w, d, h, m, [dr, wn(w * .24, 3.0)], [], [wn(0, 3.0)], [wn(0, 3.0)]); b.box(0, 0, h - .5, w - .4, d - .4, .5, m, .02); b.box(-w * .18, -d / 2 + .5, 0, 3.6, .2, 6.6, 'planks_oak', .03)
    for x0, y0, L, a in ((0, -d / 2 + .3, w, 0), (0, d / 2 - .3, w, 0), (-w / 2 + .3, 0, d - 1.5, 90), (w / 2 - .3, 0, d - 1.5, 90)):
        with b.at(x0, y0, h - .02, rz=a): b.box(0, 0, 0, L + .3, .9, 1.4, m, .12)
    [b.tube([(x, -d / 2 - 1.1, h - 1.1), (x, -d / 2 + .5, h - 1.1)], .22, 'wood_oak', 8) for x in np.linspace(-w / 2 + 1.2, w / 2 - 1.2, int(w / 2.2))]
    if two:
        with b.at(w * .16, d * .10, h): mudhouse(b, w * .62, d * .72, h * .72, False, seed + 1, cloth)
    if h > 6: b.sheet(lambda u, v: (-w * .18 - 3 + 6 * u, -d / 2 - 4.2 * v, 7.9 - 1.5 * v - .35 * math.sin(math.pi * u) * (.3 + v)), 10, 6, 'cloth:' + cloth, t=.06); [b.box(-w * .18 + s * 2.8, -d / 2 - 4.0, 0, .24, .24, 6.5, 'wood_oak', .04) for s in (-1, 1)]
@ready(view=(-28, 16))
def Desert_House(b): mudhouse(b, 17, 14, 9.4); [amphora(b, x, y, 0, 1.4, i) for i, (x, y) in enumerate(((4.4, -8.6), (6.0, -8.2), (5.4, -9.8)))]
@ready(view=(-28, 16))
def Desert_House_Tall(b): mudhouse(b, 21, 17, 10, True, 4, 'crimson'); [amphora(b, x, y, 0, 1.5, i + 1) for i, (x, y) in enumerate(((5.4, -10.2), (7.2, -9.8)))]; crate(b, 9.4, -9.8, 0, 2.2, 12)
@ready(view=(-24, 22))
def Oasis(b):
    P = ground_patch(b, 14, 'water', 7, .09); ground_patch(b, 19, 'grass', 7, .03); bank(b, P[::5] * 1.05, 'stone', .8, 8, sizes=(.7, 1.5)); r = b.r
    for x, y, h, sd in ((-13, 7, 15, 3), (-9.6, 10, 12, 8), (13, 7, 16, 5), (14.4, 1.4, 11, 9), (3, 12.6, 14, 4)): AW.palm(b, x, y, 0, h, sd)
    for i in range(38): a = r.uniform(0, 6.3); q = r.uniform(1.02, 1.22); p = P[int(a * 10) % 64] * q; [leaf1(b, (p[0], p[1], 0), (r.uniform(-.7, .7), r.uniform(-.7, .7), 2.0), (0, 1, 0), r.uniform(1.6, 3.0), .2, 'leaf:grassy') for _ in range(4)]
@ready(view=(24, 10))
def Cactus(b):
    def arm(P, R): b.tube(P, R, 'leaf:dleaf', 12); [b.tube([A(p) + (cs(a) * q * .93, sn(a) * q * .93, 0) for p, q in zip(P, R)], .05, 'leaf:leaf', 4) for a in np.arange(9) * .698]
    arm([(0, 0, 0), (0, 0, 4), (0, 0, 9), (0, 0, 10.0), (0, 0, 10.5)], [.95, 1.05, .95, .66, .1]); arm([(.6, 0, 4.2), (2.4, 0, 4.4), (3.0, 0, 5.4), (3.0, 0, 7.8), (3.0, 0, 8.3)], [.5, .58, .6, .5, .08]); arm([(-.6, 0, 5.6), (-2.1, 0, 5.8), (-2.6, 0, 6.6), (-2.6, 0, 8.6), (-2.6, 0, 9.1)], [.45, .5, .52, .44, .08]); b.ball(.2, 0, 10.6, .4, .4, .3, 'paint:pink', 10, 6); rock(b, 1.8, -1.4, .1, .8, .7, .5, 'stone', 4, 9, 6)
def sandheap(b, x, y, R, h, sd=1): b.sheet(lambda u, v: (lambda a, q: (x + R * q * cs(a), y + R * .8 * q * sn(a), h * (1 - q) ** 1.5 * (1 + .2 * math.sin(3 * a + sd)) - .04))(2 * math.pi * u, max(.001, v)), 30, 8, 'sandy_desert', t=.01)
@ready(view=(-24, 14))
def Buried_Temple(b):
    """old temple that sank in the sand"""
    with recolor(b, SANDY), b.at(0, 0, -7.5, rx=-5, ry=4): PIECES['Greek_Temple'](b)
    b.lights = []; dress(b, 'sand', .9); [sandheap(b, x, y, R, h, i) for i, (x, y, R, h) in enumerate(((-17, -10, 20, 7), (18, 6, 22, 9), (2, -20, 19, 3.4), (-6, 18, 20, 6), (20, -16, 14, 4)))]
# ---------------------------------------------------------------- green kingdom: buildings after old Indian temples
def loft(b, out, prof, mat, smooth=False):
    """outline that grows and shrinks on the way up: prof = [(scale, z)]"""
    O = A(out, float); n = len(O); P, F, Nn = [], [], []
    for (s0, z0), (s1, z1) in zip(prof, prof[1:]):
        for i in range(n):
            j = (i + 1) % n; p = [(*O[i] * s0, z0), (*O[j] * s0, z0), (*O[j] * s1, z1), (*O[i] * s1, z1)]; e = np.cross(A(p[1]) - p[0], A(p[3]) - p[0]) if s0 > s1 * .01 else np.cross(A(p[2]) - p[3], A(p[0]) - p[3])
            if np.linalg.norm(e) < 1e-6: continue
            k = len(P); P += p; F.append((k, k + 1, k + 2, k + 3)); Nn += [unit(e)] * 4
    b.add(mat, P, F, Nn); s, z = prof[-1]; s > .02 and b.add(mat, [(*q * s, z) for q in O] + [(0, 0, z)], [(i, (i + 1) % n, n) for i in range(n)], [(0, 0, 1)] * (n + 1))
STAR = [(1, -.36), (1, .36), (.84, .36), (.84, .62), (.62, .62), (.62, .84), (.36, .84), (.36, 1)]; STAR = [p for k in range(4) for p in [(x * [1, 0, -1, 0][k] - y * [0, 1, 0, -1][k], x * [0, 1, 0, -1][k] + y * [1, 0, -1, 0][k]) for x, y in STAR]]
def kalash(b, x, y, z, k=1.0): b.lathe([(0, 0), (.5, 0), (.34, .3), (.9, .9), (.95, 1.3), (.5, 1.8), (.3, 1.95), (.55, 2.1), (.3, 2.3), (.12, 2.7), (0, 3.6)] if k == 1 else [(r * k, h * k) for r, h in ((0, 0), (.5, 0), (.34, .3), (.9, .9), (.95, 1.3), (.5, 1.8), (.3, 1.95), (.55, 2.1), (.3, 2.3), (.12, 2.7), (0, 3.6))], 'metal:gold', x, y, z, 18)
def shikhara(b, R, H, mat, layers=15):
    """tall curved temple tower"""
    pr = [(R, 0)]
    for i in range(layers): t0, t1 = i / layers, (i + 1) / layers; s = lambda t: R * (1 - .66 * t ** 1.75); h = H * (t1 - t0); z = H * t0; pr += [(s(t0) * 1.035, z + .04), (s(t0) * 1.035, z + h * .52), (s(t0) * .955, z + h * .60), (s(t1) * .955, z + h * .97)]
    loft(b, STAR, pr + [(R * .33, H)], mat); r = R * .36; b.lathe([(r * .7, 0), (r * .7, r * .3)], mat, 0, 0, H, 24)
    n = 24; [b.ball(r * .72 * cs(a), r * .72 * sn(a), H + r * .75, r * .30, r * .30, r * .46, mat, 9, 7) for a in np.arange(n) * 2 * math.pi / n]; b.lathe([(0, 0), (r * .8, 0), (r * .8, r * .95), (r * .3, r * 1.25), (0, r * 1.3)], mat, 0, 0, H + r * .3, 24); kalash(b, 0, 0, H + r * 1.55, r * .55)
def dome(b, x, y, z, R, mat, k=1.0): b.lathe([(R * 1.18, 0), (R * 1.22, .25 * k), (R * 1.0, .5 * k), (R * 1.06, R * .35 + .5 * k), (R * .96, R * .75 + .5 * k), (R * .62, R * 1.15 + .5 * k), (R * .22, R * 1.38 + .5 * k), (0, R * 1.46 + .5 * k)], mat, x, y, z, 28, sharp=50); kalash(b, x, y, z + R * 1.4 + .5 * k, R * .24)
def chhatri(b, x, y, z, R, h, mat, m2, n=6):
    """small open pavilion with a dome"""
    b.lathe([(0, 0), (R * 1.25, 0), (R * 1.25, .4), (0, .4)], m2, x, y, z, 28); [column(b, x + R * .95 * cs(a), y + R * .95 * sn(a), z + .4, h, R * .10, mat) for a in np.arange(n) * 2 * math.pi / n]; b.lathe([(0, 0), (R * 1.45, 0), (R * 1.5, .18), (R * 1.15, .5), (0, .5)], m2, x, y, z + .4 + h, 28); dome(b, x, y, z + .8 + h, R * .88, mat)
def steps(b, w, n, y0, h, run, mat, x=0): [b.box(x, y0 - run * (n - i) / 2, 0 if i == 0 else h * i / n - .01, w, run * (n - i), h / n + .01, mat, .05) for i in range(n)]
@ready(view=(-30, 13))
def Stone_Temple(b):
    """temple with a tall curved tower, a pillar hall and stairs, after old Indian temples; 44 deep, 52 high"""
    m, m2 = 'sandstone_pink', 'plaster_peach'; loft(b, [(-17, -26), (17, -26), (17, 20), (-17, 20)], [(1.06, 0), (1.06, 1.2), (1.02, 1.4), (1.02, 3.4), (1.05, 3.6), (1.05, 4.4)], m); [b.box(x, -26.0 * 1.05 - .1, 1.6, 2.2, .3, 1.7, 'relief_sand', .04) for x in np.arange(-15, 16, 3) if abs(x) > 6]; [b.box(s * 17 * 1.045, y, 1.6, .3, 2.2, 1.7, 'relief_sand', .04) for s in (-1, 1) for y in np.arange(-24, 19, 3)]
    with b.at(0, 9, 4.4):
        loft(b, STAR, [(10.2, 0), (10.2, .8), (9.6, 1.0), (9.6, 9.2), (10.4, 9.6), (10.4, 10.4), (9.4, 10.8)], m); [strip(b, 6.6, 5.4, 1.8, -9.62) for _ in (0,)]
        for a in (0, 90, 180, 270):
            with b.at(0, 0, 0, rz=a): b.box(0, -9.7, 1.2, 4.2, .5, 7.2, m2, .08); b.plate([(p[0], p[1] + 1.5) for p in arched(2.8, 5.8)], .2, 'paint:ink') if False else b.box(0, -9.98, 1.4, 2.8, .1, 5.6, 'paint:ink', .02); [column(b, s * 1.9, -10.2, 1.2, 6.2, .32, m2) for s in (-1, 1)]; b.box(0, -10.2, 7.4, 5.0, 1.3, .7, m, .08)
        with b.at(0, 0, 10.8): shikhara(b, 9.6, 27, m); [(b.M.append(b.M[-1] @ A(Mx.Translation((x, y, 0)))), shikhara(b, 3.3, 10.5, m2, 8), b.M.pop()) for x, y in ((0, -8.6), (0, 8.6), (-8.6, 0), (8.6, 0))]
    with b.at(0, -13.5, 4.4):
        [column(b, x, y, 0, 9.0, .72, m2) for x in (-12, -6, 6, 12) for y in (-9.5, -3, 3.5)]; b.box(0, -3, 8.9, 28, 17, 1.0, m, .1); b.box(0, -3, 9.9, 30, 19, .6, m2, .1)
        for i in range(6): b.box(0, -3, 10.5 + i * 1.1, 26 - i * 4.0, 15 - i * 2.2, 1.12, m if i % 2 else m2, .12)
        dome(b, 0, -3, 17.0, 2.4, m); [chhatri(b, x, y, 10.5, 1.7, 2.6, m2, m) for x in (-12.6, 12.6) for y in (-10.2,)]; b.box(0, -3, .02, 7, 18, .06, 'cloth:crimson', .01); [b.lathe([(0, 0), (.5, -.1), (.62, -.7), (.8, -1.0), (0, -1.0)], 'metal:gold', x, -9.5, 7.9, 16) for x in (-3, 0, 3)]; [b.tube([(x, -9.5, 7.9), (x, -9.5, 8.9)], .05, 'metal:gold', 5) for x in (-3, 0, 3)]
        [banner(b, x, 8.2, 2.0, 5.2, 'orange', 'gold', -10.3, 'sun') if False else b.box(x, -10.4, 3.2, 1.9, .08, 5.4, 'cloth:orange', .02) for x in (-9, 9)]
    steps(b, 12, 9, -27, 4.4, .95, m2); [b.box(s * 7.0, -31.2, 0, 2.0, 8.6, 2.6, m, .1) for s in (-1, 1)]; [bowl(b, s * 7.0, -34.6, 2.6, .9, 2.4, m2) for s in (-1, 1)]
@ready(view=(-26, 13))
def Palace_Gate(b):
    """gate of the green kingdom with domes, 58 wide"""
    m, m2 = 'sandstone_pink', 'plaster_peach'; both(b, [(-13, 0), (-13, 27), (13, 27), (13, 0)] + [(-p[0], p[1]) if False else p for p in arched(11, 17)[::1]][::-1] if False else [(-13, 0), (-13, 27), (13, 27), (13, 0), (5.5, 0)] + [p for p in arched(11, 17)[1:-1]][::1] + [(-5.5, 0)], 9, m, .08) if False else None
    four(b, 26, 9, 27, m, [Op(0, 0, arched(11, 17), lambda b: arch_stones(b, 11, 17, 0, m2, 17, 1.3, .35))], [Op(0, 0, arched(11, 17), lambda b: arch_stones(b, 11, 17, 0, m2, 17, 1.3, .35))], [], []); b.box(0, 0, 26.6, 28, 11, 1.2, m2, .12); [strip(b, 24, 21.6, 2.2, -4.55), strip(b, 24, 24.4, .8, -4.55, 'metal:gold', .12)]; [b.box(s * 9.4, -4.75, 3 + 6 * i, 3.6, .3, 4.6, 'relief_sand', .06) for s in (-1, 1) for i in range(3)]
    for s in (-1, 1):
        b.lathe([(6.6, 0), (6.6, 1.4), (6.0, 1.8), (5.6, 14), (6.4, 14.6), (6.4, 15.6), (5.6, 16), (5.3, 25), (6.6, 26.2), (6.6, 27.4), (0, 27.4)], m, s * 18, 0, 0, 36); chhatri(b, s * 18, 0, 27.4, 4.2, 6.0, m2, m, 8); [torch(b, s * 18 + q, 8, -5.9, 1.4) for q in (0,)]
        with b.at(s * 18, 0, 17): [b.box(0, -5.5 - .1, 0, 2.2, .5, 5.0, m2, .1), b.box(0, -5.8, .5, 1.3, .1, 3.6, 'glow', .02)]
    [chhatri(b, x, 0, 27.8, 2.2, 3.6, m2, m) for x in (-8, 8)]; chhatri(b, 0, 0, 27.8, 3.4, 5.0, m2, m, 8); [b.box(s * 8.2, -5.2, 6.6, 2.6, .1, 9.5, 'cloth:orange', .02) for s in (-1, 1)]
    for s in (-1, 1): b.box(s * 5.0, 6.8, 0, .7, 5.4, 15, 'planks_dark', .06); [b.box(s * 5.0, 6.8, z, .9, 5.5, .6, 'metal:gold', .05) for z in (2.5, 7, 11.5)]
# ---------------------------------------------------------------- finished pieces in the materials of the kingdoms
for n_, o_, M_, t_, d_, e_ in (
    ('Fire_Castle', 'Castle', FIRE, None, 0, fires([(-14, -36, 0), (14, -36, 0)], 2.6)), ('Fire_Temple', 'Greek_Temple', FIRE, None, 0, None), ('Fire_Wall', 'Ancient_Wall', FIRE, None, 0, None), ('Fire_Gate', 'Ancient_Gate', FIRE, None, 0, None), ('Fire_Tower', 'Ancient_Wall_Tower', FIRE, None, 0, None), ('Lava_Bridge', 'Stone_Bridge', FIRE, None, 0, None),
    ('Ice_Castle', 'Castle', ICE, 'snow', .55, None), ('Ice_Temple', 'Greek_Temple', ICE, 'snow', .6, None), ('Ice_Wall', 'Ancient_Wall', ICE, 'snow', .6, None), ('Ice_Gate', 'Ancient_Gate', ICE, 'snow', .6, None), ('Ice_Tower', 'Ancient_Wall_Tower', ICE, 'snow', .6, None), ('Ice_Bridge', 'Stone_Bridge', ICE, 'snow', .4, lambda b: ice_spikes(b, -7, 7, -8.2, 4.6, 12, 2.2)),
    ('Snow_Castle', 'Castle', NORTH, 'snow', .7, None), ('Fortress_Wall', 'Ancient_Wall', NORTH, 'snow', .7, None), ('Fortress_Gate', 'Ancient_Gate', NORTH, 'snow', .7, None), ('Fortress_Tower', 'Ancient_Wall_Tower', NORTH, 'snow', .7, None), ('Snow_House', 'Cottage_Thatch', {}, 'snow', .8, None), ('Snow_House_Tall', 'Cottage_Tall', {}, 'snow', .8, None), ('Snow_House_Long', 'Cottage_Long', NORTH, 'snow', .8, None), ('Snow_Bridge', 'Wood_Bridge', {}, 'snow', .4, None), ('Snow_Rocks', 'Rock_Group', {}, 'snow', .5, None), ('Snowy_Camp_Tent', 'War_Tent', NORTH, 'snow', .4, None),
    ('Desert_Castle', 'Castle', SANDY, None, 0, None), ('Desert_Ruins', 'Old_Columns', SANDY, 'sand', .8, None), ('Desert_Tower_Ruin', 'Ruined_Tower', SANDY, 'sand', .8, None), ('Desert_House_Ruin', 'Ruined_House', SANDY, 'sand', .9, None),
    ('Burnt_Rocks', 'Rock_Group', FIRE, None, 0, None), ('Burnt_Boulder', 'Big_Rock', dict(FIRE, grassy='basalt'), None, 0, None), ('Desert_Rocks', 'Rock_Group', {'stone*': 'sandstone_pink', 'leaf:*': 'leaf:grassy'}, None, 0, None),
    ('Mountain_Castle', 'Castle', {'roof:*': 'roof:moss', 'cloth:*': 'cloth:green'}, None, 0, None), ('Rose_Arena', 'Battle_Arena', ROSE, None, 0, None)):
    variant(n_, o_, M_, t_, d_, e_)
KINGDOMS = dict(
    fire=dict(ground='basalt', sky=((.30, .10, .07), (.95, .42, .16)), pieces='Volcano Mountain_Wide:fire Mountain_Low:fire Lava_River Lava_Lake Cracked_Ground Fire_Rocks Fire_Crystals Burnt_Tree Burning_Tree Lava_Cave Fire_Castle Fire_Temple Fire_Wall Fire_Gate Fire_Tower Lava_Bridge'.split()),
    ice=dict(ground='snowy', sky=((.25, .48, .85), (.80, .92, 1.)), pieces='Mountain_Sharp:ice Mountain_Wide:ice Ice_Castle Ice_Temple Ice_Wall Ice_Gate Ice_Tower Ice_Bridge Ice_Cave Ice_Crystals Ice_Spire Frozen_Lake Frozen_Waterfall Snowy_Tree Snowy_Pine'.split()),
    desert=dict(ground='sandy_desert', sky=((.30, .55, .92), (1., .86, .62)), pieces='Sand_Dunes Canyon_Mesa Great_Pyramid Pyramid_Temple Desert_House Desert_House_Tall Desert_Castle Oasis Palm_Tree Palm_Tree_B Cactus Desert_Cave Desert_Ruins Desert_Tower_Ruin Desert_House_Ruin Buried_Temple Ancient_Obelisk Guardian_Lion'.split()),
    snow=dict(ground='snowy', sky=((.45, .58, .78), (.88, .92, .97)), pieces='Mountain_Sharp:snow Mountain_Wide:snow Mountain_Low:snow Snow_Castle Fortress_Wall Fortress_Gate Fortress_Tower Snow_House Snow_House_Tall Snow_House_Long Snow_Bridge Frozen_River Snow_Road Snow_Cave Snowy_Pine Snowy_Tree Snow_Rocks Snowy_Camp_Tent'.split()),
    green=dict(ground='grass', sky=((.25, .52, .95), (.85, .93, 1.)), pieces='Mountain_Sharp Mountain_Wide Mountain_Low Waterfall Stone_Temple Palace_Gate Forest_Cave Mountain_Castle Rose_Arena Battle_Arena Big_Oak Autumn_Tree Pine_Tree Cottage_Thatch Cottage_Tall Cottage_Long Ruined_House Ruined_Tower Old_Columns Aqueduct Victory_Arch Wood_Bridge Stone_Bridge Cliff'.split()))
