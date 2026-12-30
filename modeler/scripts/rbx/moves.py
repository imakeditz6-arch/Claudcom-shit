"""moves.py: idle, walk, attack, roar, hurt and defeat animations for monsters, plus helpers for cloth, wings and metal"""
from ck import *
from mathutils import Matrix as Mx, Vector as Vc
lerp = lambda a, b, t: A(a, float) * (1 - t) + A(b, float) * t
def mx(p, s): return (p[0] * s, p[1], p[2])
def strand(c, path, w, th, col, bone, up=(1, 0, 0), n=10, k=6, rough=.55, neon=None, tip=.02, fat=.35):
    """one soft lock: oval tube that starts slim, gets full and ends in a tip"""
    q = spline(path, k); m = len(q); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; t = np.linspace(0, 1, m); pr = np.where(t < fat, .45 + .55 * np.sin(t / fat * pi / 2), np.cos((t - fat) / (1 - fat) * pi / 2) ** .8); pr = np.maximum(pr, tip); P, N, F = [], [], []
    U = np.zeros_like(q); u = A(up, float)
    for i in range(m): u = u - (u @ T[i]) * T[i]; u = unit(u); U[i] = u
    for i in range(m):
        v = np.cross(T[i], U[i])
        for j in range(n): a = 2 * pi * j / n; P.append(q[i] + U[i] * cs(a) * w * pr[i] + v * sn(a) * th * pr[i]); N.append(unit(U[i] * cs(a) / w + v * sn(a) / th))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]
    L = np.cumsum(np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1)]); L /= L[-1]
    if isinstance(col, (list, tuple)):
        from scipy.spatial import cKDTree; o, kk = c.tf[-1]; tr = cKDTree(q); a, b = rgb(col[0]), rgb(col[1]); col = lambda Q, tr=tr, a=a, b=b: a + (b - a) * smooth(L[tr.query(Q)[1]], .25, .95)[:, None]
    c.hard(P, bk.turn(A(P), A(N), F), N, col, bone, rough, neon)
def feather(c, p, d, up, L, w, c0, c1, bone, bend=.12, nu=7, c2=None, th=.022, cup=.12, pt=.75, side=0.):
    """one feather: p = root, d = direction, up = flat side"""
    p, d = A(p, float), unit(d); up = unit(A(up, float) - (A(up) @ d) * d); s = np.cross(up, d); a, b = rgb(c0), rgb(c1); e = rgb(c2) if c2 else None
    def fn(u, v): t = .06 + .94 * u; pr = (t / .45) ** .6 if t < .45 else max(.10, (1 - ((t - .45) / .55) ** 2.4)) ** pt; x = 2 * v - 1; return p + d * L * u * (1 - .10 * x * x * (u > .85)) + s * (x * w * pr + side * L * u * u) - up * (bend * L * u * u + cup * w * x * x * pr)
    def col(Q):
        q = Q - p; t = q @ d / L; x = (q @ s - side * L * t * t) / w; k = a + (b - a) * smooth(t, .25, .95)[:, None]
        if e is not None: k = k + (e - k) * smooth(t, .78, .86)[:, None]
        r = 1 - .45 * (np.abs(x) < .07) * (t < .92) + 0; return k * (r * (.93 + .07 * np.sin((t * L * 1.0 + np.abs(x) * .22) * 70)))[:, None]
    c.wing(fn, nu, 2, col, bone, th, .6)
def batwing(c, s, sh, el, wr, tips, body, arm, skin, skin2, r=(.24, .17, .11), sc=.20, claw='#efe3c4', par='chest', thumb=True):
    """leather wing: arm, long fingers and a thin skin between them"""
    nm = 'L' if s > 0 else 'R'; sh, el, wr = [mx(p, s) for p in (sh, el, wr)]; tips = [mx(p, s) for p in tips]; body = [mx(p, s) for p in body]; b1, b2, b3 = c.bone(f'wing_{nm}1', sh, el, par), c.bone(f'wing_{nm}2', el, wr, f'wing_{nm}1'), c.bone(f'wing_{nm}3', wr, tips[0], f'wing_{nm}2')
    c.cap(sh, el, r[0], r[1], arm, b1, .18); c.cap(el, wr, r[1], r[2], arm, b2, .06); c.ell(wr, r[2] * 1.35, arm, b3, .08); wr_, el_ = A(wr, float), A(el, float)
    fing = lambda a, b, h: [tuple(a), tuple(lerp(a, b, .5) + A((0, 0, h))), tuple(b)]
    for i, t in enumerate(tips): c.horn(fing(wr, t, .28 - .05 * i), .085, .018, arm, [b2, b3] if i > 1 else b3, 9)
    ribs = [(wr, t, .28 - .05 * i) for i, t in enumerate(tips)] + [(lerp(wr, el, .75), body[0], .10), (lerp(el, sh, .45), body[1], .06)]
    def fn(u, v):
        f = min(u * (len(ribs) - 1), len(ribs) - 1 - 1e-6); k = int(f); t = f - k; q = []
        for S, T, h in (ribs[k], ribs[k + 1]): e = v; q.append(lerp(S, T, e) + A((0, 0, h * 4 * e * (1 - e))))
        w = 1 - sc * sn(pi * t) * v; z = lerp(q[0], q[1], t); o = lerp(ribs[k][0], ribs[k + 1][0], t); return o + (z - o) * w - A((0, 0, .16 * sn(pi * t) * sn(pi * min(v, 1) * .8)))
    a, b = rgb(skin), rgb(skin2); c.wing(fn, (len(ribs) - 1) * 7, 9, lambda Q: (a + (b - a) * smooth(np.linalg.norm(Q - wr_, axis=1), .6, 3.6)[:, None]) * (.86 + .28 * noise(Q, 1.1, 3))[:, None], [b1, b2, b3], .035, .55)
    if thumb: c.horn([wr, tuple(wr_ + (.02 * s, -.18, .22)), tuple(wr_ + (.10 * s, -.42, .24))], .075, .01, claw, b2, 9)
def both(*fs):
    def f(t): D = {}; [D.update(g(t)) for g in fs]; return D
    return f
def ring(c, r, n, z=0, ph=0): return [(c[0] + r * cs(2 * pi * i / n + ph), c[1] + r * sn(2 * pi * i / n + ph), c[2] + z) for i in range(n)]
def arc(c, pts, r, col, bone, n=6, rough=.5): c.kit(lambda b: b.tube([tuple(p) for p in pts], r, 'x', n), col, bone, rough)
def onsurf(c, p, d, off=0.):
    """walk along d until the skin is reached; returns the point"""
    p, d = A(p, float), unit(d)
    for _ in range(40): p = p + d * float(c.dist(p[None])[0]) * -1.0 if False else p - 0 * d; break
    lo, hi = 0.0, 0.0; t = 0.
    while c.dist((p + d * t)[None])[0] < 0 and t < 8: t += .04
    a, b = max(t - .04, 0), t
    for _ in range(14): m = (a + b) / 2; a, b = (m, b) if c.dist((p + d * m)[None])[0] < 0 else (a, m)
    return p + d * (b + off)
def keys(*K):
    """poses at times 0..1; everything between is eased. A bone that is missing in a pose is at rest"""
    B = {b for _, d in K for b in d}; pad = lambda q: np.r_[A(q, float), np.zeros(6 - len(q))]
    def f(t):
        i = 0
        while i < len(K) - 2 and t > K[i + 1][0]: i += 1
        (a, p), (b, q) = K[i], K[i + 1]; u = min(max((t - a) / (b - a + 1e-9), 0), 1); u = u * u * (3 - 2 * u); z = (0,) * 6; return {n: tuple(pad(p.get(n, z)) * (1 - u) + pad(q.get(n, z)) * u) for n in B}
    return f
def plus(*fs):
    def f(t):
        D = {}
        for g in fs:
            for b, q in g(t).items(): D[b] = tuple(np.r_[A(D[b], float), np.zeros(6 - len(D[b]))] + np.r_[A(q, float), np.zeros(6 - len(q))]) if b in D else q
        return D
    return f
def swing(k=1., arm='R', step=.5):        # weapon from behind the head to the front
    o = 'L' if arm == 'R' else 'R'; s = 1 if arm == 'R' else -1
    a = {'chest': (-10 * k, 0, -30 * s * k), 'head': (6, 0, 22 * s * k), f'arm_{arm}_up': (-168, 0, -8 * s), f'arm_{arm}_low': (-48, 0, 0), f'arm_{o}_up': (-34, 0, 0), f'arm_{o}_low': (-30, 0, 0), 'root': (0, 0, 0, 0, step * .3, .05), f'leg_{arm}_up': (10, 0, 0), f'leg_{o}_up': (-22, 0, 0), f'leg_{o}_low': (24, 0, 0)}
    b = {'chest': (26 * k, 0, 32 * s * k), 'head': (-10, 0, -20 * s * k), f'arm_{arm}_up': (-52, 0, 24 * s), f'arm_{arm}_low': (-6, 0, 0), f'arm_{o}_up': (30, 0, 0), f'arm_{o}_low': (-30, 0, 0), 'root': (4, 0, 0, 0, -step, -.12), f'leg_{arm}_up': (26, 0, 0), f'leg_{o}_up': (-26, 0, 0), f'leg_{o}_low': (12, 0, 0)}
    c_ = {n: tuple(x * (1.12 if 'arm' not in n else 1.) for x in q) for n, q in b.items()}; c_[f'arm_{arm}_up'] = (-26, 0, 40 * s); return keys((0, {}), (.34, a), (.44, a), (.56, b), (.70, c_), (1, {}))
def slam(k=1., reach=-58, dip=-.25):       # both arms up, then down on the ground
    U = lambda x, e, o: {f'{p}_{n}_{q}': v for n, s in (('L', 1), ('R', -1)) for p, q, v in (('arm', 'up', (x, 0, -s * o)), ('arm', 'low', (e, 0, 0)))}
    L = lambda a, b: {**{f'leg_{n}_up': (a, 0, 0) for n in 'LR'}, **{f'leg_{n}_low': (b, 0, 0) for n in 'LR'}, **{f'foot_{n}': (-a - b, 0, 0) for n in 'LR'}}
    return keys((0, {}), (.36, {'chest': (-16 * k, 0, 0), 'head': (-6, 0, 0), 'root': (0, 0, 0, 0, .05, .06), **U(-170, -28, 6)}), (.46, {'chest': (-18 * k, 0, 0), 'head': (-6, 0, 0), 'root': (0, 0, 0, 0, .05, .10), **U(-172, -34, 6)}), (.58, {'chest': (38 * k, 0, 0), 'head': (-24, 0, 0), 'root': (0, 0, 0, 0, -.1, dip), **U(reach, -6, 10), **L(-24, 40)}), (.72, {'chest': (41 * k, 0, 0), 'head': (-26, 0, 0), 'root': (0, 0, 0, 0, -.1, dip * 1.1), **U(reach + 4, -10, 12), **L(-26, 43)}), (1, {}))
def claws(k=1.):                           # left claw, then right claw
    def side(a, u):
        s = 1 if a == 'R' else -1; o = 'L' if a == 'R' else 'R'; hi = {'chest': (0, 0, -32 * s * k), 'head': (0, 0, 24 * s * k), f'arm_{a}_up': (-120, 0, -34 * s), f'arm_{a}_low': (-46, 0, 0), f'arm_{o}_up': (10, 0, 0), f'arm_{o}_low': (-30, 0, 0), 'root': (0, 0, 0, 0, .1, 0)}
        lo = {'chest': (18 * k, 0, 34 * s * k), 'head': (-10, 0, -24 * s * k), f'arm_{a}_up': (-62, 0, 46 * s), f'arm_{a}_low': (-10, 0, 0), f'arm_{o}_up': (18, 0, 0), f'arm_{o}_low': (-40, 0, 0), 'root': (3, 0, 0, 0, -.45, -.05), f'leg_{a}_up': (18, 0, 0), f'leg_{o}_up': (-20, 0, 0)}; return hi if u else lo
    return keys((0, {}), (.22, side('R', 1)), (.36, side('R', 0)), (.52, side('L', 1)), (.68, side('L', 0)), (.76, side('L', 0)), (1, {}))
def hurt(k=1.): return keys((0, {}), (.22, {'chest': (-20 * k, 6, 12), 'head': (-20 * k, 0, 10), 'root': (-5 * k, 0, 0, 0, .4 * k, 0), 'arm_L_up': (-26, -34, 0), 'arm_R_up': (-26, 34, 0), 'arm_L_low': (-40, 0, 0), 'arm_R_low': (-40, 0, 0), 'leg_L_up': (14, 0, 0), 'leg_R_up': (-10, 0, 0)}), (.45, {'chest': (10 * k, 0, 0), 'head': (14 * k, 0, 0), 'arm_L_up': (-10, 0, 0), 'arm_R_up': (-10, 0, 0), 'root': (0, 0, 0, 0, .25 * k, 0)}), (1, {}))
def fall(thick=.6): return keys((0, {}), (.18, {'chest': (14, 0, 10), 'head': (22, 0, 8), 'root': (0, 0, 0, 0, 0, -.1), 'leg_L_up': (-24, 0, 0), 'leg_L_low': (44, 0, 0), 'leg_R_up': (-20, 0, 0), 'leg_R_low': (40, 0, 0)}), (.40, {'chest': (-14, 0, 0), 'head': (-16, 0, 0), 'root': (-34, 0, 0, 0, .1, .0), 'arm_L_up': (-70, -20, 0), 'arm_R_up': (-70, 20, 0), 'leg_L_up': (-12, 0, 0), 'leg_R_up': (-8, 0, 0)}), (.66, {'root': (-88, 0, 0, 0, .3, thick), 'arm_L_up': (-10, -62, 0), 'arm_R_up': (-10, 62, 0), 'head': (8, 0, 14), 'leg_L_up': (-2, -8, 0), 'leg_R_up': (-2, 8, 0)}), (.74, {'root': (-84, 0, 0, 0, .3, thick + .1), 'arm_L_up': (-16, -58, 0), 'arm_R_up': (-16, 58, 0), 'head': (4, 0, 18), 'leg_L_up': (-6, -8, 0), 'leg_R_up': (-6, 8, 0)}), (.84, {'root': (-88, 0, 0, 0, .3, thick), 'arm_L_up': (-6, -62, 0), 'arm_R_up': (-6, 62, 0), 'head': (6, 0, 24), 'leg_L_up': (-2, -8, 0), 'leg_R_up': (-2, 8, 0)}), (1, {'root': (-88, 0, 0, 0, .3, thick), 'arm_L_up': (-6, -62, 0), 'arm_R_up': (-6, 62, 0), 'head': (6, 0, 24), 'leg_L_up': (-2, -8, 0), 'leg_R_up': (-2, 8, 0)}))
def acts(c, idle, walk, attack, hit=None, end=None, fr=(72, 28, 42, 21, 48), more=None):
    n = c.name; c.act = {f'{n}_Idle': (fr[0], idle), f'{n}_Walk': (fr[1], walk), f'{n}_Attack': (fr[2], attack), f'{n}_Hurt': (fr[3], hit or hurt()), f'{n}_Defeat': (fr[4], end or fall())}; [c.act.__setitem__(f'{n}_{k}', v) for k, v in (more or {}).items()]
def flat(b, P, F):
    """crisp faces: every face gets its own corners"""
    P = A(P, float); Q, N, G_ = [], [], []; mid = P.mean(0)
    for f in F:
        n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); n = n if np.linalg.norm(n) > 1e-12 or len(f) < 4 else np.cross(P[f[2]] - P[f[0]], P[f[3]] - P[f[0]]); n = unit(n); G_.append(tuple(range(len(Q), len(Q) + len(f)))); Q += [P[i] for i in f]; N += [n] * len(f)
    b.add('x', Q, G_, N)
def loft(b, rows, cap=True):
    """rows of points (same number each) joined to one closed body with crisp edges"""
    k = len(rows[0]); P = [p for r in rows for p in r]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]; F += [tuple(range(k))[::-1], tuple((len(rows) - 1) * k + j for j in range(k))] if cap else []
    Q = A(P); v = sum(np.dot(Q[f[0]], np.cross(Q[f[i]], Q[f[i + 1]])) for f in F for i in range(1, len(f) - 1)); flat(b, P, [f[::-1] for f in F] if v < 0 else F)
def steel(b, z0, z1, w, th=.07, tip=.18, bend=0., n=16, waist=0., notch=()):
    """blade along z with a middle edge"""
    R = []
    for i in range(n + 1):
        t = i / n; z = z0 + (z1 - z0) * t; k = 1 if t < 1 - tip else max(.02, 1 - ((t - 1 + tip) / tip) ** 1.35); W = w * k * (1 - waist * sn(pi * min(t / (1 - tip), 1))) * (.86 if i in notch else 1); x = bend * t * t; R.append([(x + W, 0, z), (x, -th * (.4 + .6 * k), z), (x - W, 0, z), (x, th * (.4 + .6 * k), z)])
    loft(b, R)
def axe_head(b, z, r, h, th=.08, s=1, dy=0):
    """curved axe blade to the side s, middle at height z"""
    R = []
    for t in np.linspace(0, 1, 9): x = s * (.08 + (r - .08) * t); H = h * (.30 + .70 * t ** 1.7) * (1 - .10 * (t > .95)); T = th * (1 - t ** 3) + .008; R.append([(x + (0 if a not in (-1, 1) else -s * .12 * t), dy + T * q, z + H * a) for a, q in ((-1, 1), (-.5, 1), (0, 1), (.5, 1), (1, 1), (1, -1), (.5, -1), (0, -1), (-.5, -1), (-1, -1))])
    for i in range(len(R)):
        t = i / 8
        for j, a in enumerate((-1, -.5, 0, .5, 1, 1, .5, 0, -.5, -1)): x, y, zz = R[i][j]; R[i][j] = (x + s * .16 * r * t * (1 - a * a), y, zz)
    loft(b, R)
def put(b, x=0, y=0, z=0, rz=0, rx=0, ry=0):
    """moves everything that this piece draws after it"""
    b.M.append(b.M[-1] @ A(Mx.Translation((x, y, z)) @ Mx.Rotation(rad(rz), 4, "Z") @ Mx.Rotation(rad(rx), 4, "X") @ Mx.Rotation(rad(ry), 4, "Y"))); b.part.append("x"); return b
def cloth(c, pts, w0, w1, col, dark, bone, nx=4, nz=8, rag=.10, seed=1, wave=.05, across=(1, 0, 0), t=.04):
    """hanging strip with a ragged end; pts = middle line from top to bottom"""
    q = spline(pts, 4); R = random.Random(seed); ac = A(across, float); ln = len(q) - 1; e = [R.uniform(-rag, rag) for _ in range(nx + 2)]; no = unit(np.cross(ac, q[-1] - q[0]))
    def fn(u, v): f = min(u * ln, ln - 1e-6); i = int(f); p = lerp(q[i], q[i + 1], f - i); x = 2 * v - 1; k = min(int(v * nx), nx - 1); return p + ac * x * (w0 + (w1 - w0) * u) / 2 + unit(q[-1] - q[-2]) * lerp(e[k], e[k + 1], v * nx - k) * u ** 3 * 1.6 + no * wave * sn(x * 5 + u * 3) * u
    a, b = rgb(col), rgb(dark or col); z0, z1 = q[0], q[-1]; c.wing(fn, nz, nx * 2, lambda P: (a + (b - a) * smooth(np.linalg.norm(P - z0, axis=1) / (np.linalg.norm(z1 - z0) + 1e-6), .1, 1.0)[:, None]) * (.90 + .20 * noise(P, 3, 3, (3, 3, .4)))[:, None], bone, t, .85)
def bandlines(ax, w, col, seed=0, tilt=(.35, .2, 0), lw=.09, m=None):
    """paint: wrapped cloth stripes. ax = direction along the limb"""
    ax, tl, k = A(ax, float), A(tilt, float), rgb(col)
    def f(P, N, C): s = (P @ ax + (P @ tl) * np.sin(P @ ax * 1.7 + seed) + .10 * noise(P, 1.3, 2)) / w; i = np.floor(s); d = np.minimum(s - i, 1 + i - s); v = .84 + .26 * ((np.sin(i * 12.9898 + seed) * 43758.5453) % 1); q = 1 - smooth(d, lw * .35, lw); q = q * (1 if m is None else m(P)); v = v if m is None else 1 + (v - 1) * m(P); return C * v[:, None] + (k - C * v[:, None]) * (q * .8)[:, None]
    return f
def cracks(f, w, col, thr=1., m=None):
    """paint: glowing cracks between plates"""
    from scipy.spatial import cKDTree
    R = np.random.default_rng(3); L = 14.; G_ = (np.stack(np.meshgrid(*[np.arange(-L, L, f)] * 3, indexing='ij'), -1).reshape(-1, 3) + R.random((int(np.ceil(2 * L / f)) ** 3, 3)) * f * .9); tr = cKDTree(G_); k = rgb(col)
    def g(P, N, C): Q = P + .16 * f * np.stack([noise(P + 3 * i, 2.2 / f, 2) - .5 for i in range(3)], 1) * 2; d, _ = tr.query(Q, 2); e = d[:, 1] - d[:, 0]; q = (1 - smooth(e, w * .45, w)) * (1 if m is None else m(P)); h = (1 - smooth(e, w * .2, w * 4)) * (1 if m is None else m(P)) * .30; C = C + (k * .55 - C) * h[:, None]; return C + (k - C) * q[:, None]
    return g
def shade(lo, hi, k=.35): return lambda P, N, C: C * (1 - k * (1 - smooth(P[:, 2], lo, hi)))[:, None]
def fcs(ac): return ac.layers[0].strips[0].channelbags[0].fcurves
def use(ao, ac): ao.animation_data.action = ac; ao.animation_data.action_slot = ao.animation_data.action_suitable_slots[0]
def low(sc, q=1.):
    dg = bpy.context.evaluated_depsgraph_get(); Z = []
    for o in sc.objects:
        if o.type == 'MESH': e = o.evaluated_get(dg); v = np.empty(len(e.data.vertices) * 3, 'f4'); e.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m = A(e.matrix_world); Z.append(v @ m[2, :3] + m[2, 3])
    return float(np.percentile(np.concatenate(Z), q))
def settle(ao, ac, sc, a=.35):
    """lifts or lowers the end of the fall until the body touches the floor"""
    use(ao, ac); e = int(ac.frame_range[1]); root = ao.pose.bones['root']; done = []
    for k in range(3):
        sc.frame_set(e - 1); sc.frame_set(e); z = low(sc, 1.5); done.append(round(z, 2)); d = root.bone.matrix_local.to_3x3().inverted() @ Vc((0, 0, .03 - z))
        if abs(z - .03) < .02: break
        for i in range(3):
            fc = next(f for f in fcs(ac) if f.data_path == 'pose.bones["root"].location' and f.array_index == i)
            for p in fc.keyframe_points: t = (p.co.x - 1) / (e - 1); w = float(smooth(t, a, .70)) * d[i]; p.co.y += w; p.handle_left.y += w; p.handle_right.y += w
            fc.update()
    return done
def ground(ao, ac, sc):
    """feet never go through the floor: the body is lifted where it is needed (soft in time)"""
    use(ao, ac); root = ao.pose.bones['root']; Bi = root.bone.matrix_local.to_3x3().inverted(); F = [next((f for f in fcs(ac) if f.data_path == 'pose.bones["root"].location' and f.array_index == i), None) for i in range(3)]
    if None in F: return None
    X = [k.co.x for k in F[0].keyframe_points]; up = []
    for x in X: sc.frame_set(int(x)); up.append(max(0., -.02 - low(sc, .6)))
    u = A(up); m = u.max(); n = len(u); k = A([max(u[max(0, i - 1):i + 2]) for i in range(n)]); k = np.convolve(np.pad(k, 1, 'edge'), [.25, .5, .25], 'valid'); k = np.maximum(k, u); loop = 'Walk' in ac.name or 'Idle' in ac.name; k[-1] = k[0] = max(k[0], k[-1]) if loop else 0
    for i in range(3):
        for p, w in zip(F[i].keyframe_points, k): d = (Bi @ Vc((0, 0, float(w))))[i]; p.co.y += d; p.handle_left.y += d; p.handle_right.y += d
        F[i].update()
    return round(float(m), 2)
W = lambda i, a, b=0: {f'wing_L{i}': (b, -a, 0), f'wing_R{i}': (b, a, 0)}      # wings: + is up
S = lambda t, n=1, p=0.: sn(2 * pi * (n * t + p)); C = lambda t, n=1, p=0.: cs(2 * pi * (n * t + p)); LR = (('L', 1), ('R', -1))
_p6 = lambda q: np.r_[A(q, float), np.zeros(6 - len(q))]
def add(D, b, q): D[b] = tuple(_p6(D.get(b, (0,))) + _p6(q))
def tail(c, n, a, t, sp=1, lift=0.): return {f'tail{i + 1}': (lift + a * .25 * S(t, sp, -.1 * i), 0, a * (.5 + .35 * i) * S(t, sp, -.09 * i)) for i in range(n)}
def jit(t, a, k=9): return a * (S(t, k) + .6 * S(t, k * 1.7, .2))
def env(t, a, b, c_, d): return float(smooth(t, a, b) * (1 - smooth(t, c_, d)))
def feet(D, chain, foot, extra=0.):
    """the foot stays flat: it turns back what the leg turned"""
    D[foot] = (-sum(D.get(b, (0,))[0] for b in chain) + extra, 0, 0)
def rex(c):
    def idle(t): return {'root': (0, 0, 0, 0, 0, -.03 + .03 * S(t)), 'chest': (1.2 * S(t), 0, 1.5 * S(t, 1, .1)), 'neck1': (-2 * S(t, 1, .05), 0, 5 * S(t, 1, .15)), 'neck2': (-1.5 * S(t, 1, .1), 0, 5 * S(t, 1, .1)), 'head': (2 * S(t, 2), 3 * S(t, 1, .3), 5 * S(t)), 'jaw': (-9 + 4 * S(t, 1, .2), 0, 0), 'arm_L_up': (4 * S(t, 2), 0, 0), 'arm_R_up': (4 * S(t, 2, .3), 0, 0), 'arm_L_low': (6 * S(t, 2, .1), 0, 0), 'arm_R_low': (6 * S(t, 2, .4), 0, 0), **tail(c, 4, 7, t)}
    def walk(t):
        D = {'root': (0, 2.5 * S(t), 0, .10 * S(t), 0, .10 * (.5 - .5 * C(t, 2)) - .06), 'hips': (0, 0, 3 * S(t)), 'chest': (1.5 * S(t, 2), 0, -4 * S(t)), 'neck1': (-3 * S(t, 2, .1), 0, 2 * S(t)), 'neck2': (-2 * S(t, 2, .15), 0, 2 * S(t)), 'head': (4 * S(t, 2, .2), 0, 1.5 * S(t)), 'jaw': (-12 + 3 * S(t, 2), 0, 0), 'arm_L_low': (8 * S(t, 2), 0, 0), 'arm_R_low': (8 * S(t, 2, .5), 0, 0), **tail(c, 4, 8, t, 1)}
        for n, s in LR: w, l = S(t) * s, max(0, C(t) * s); D[f'leg_{n}_up'] = (-19 * w - 7 * l, 0, 0); D[f'leg_{n}_low'] = (24 * l + 3, 0, 0); D[f'shank_{n}'] = (-20 * l - 3, 0, 0); feet(D, (f'leg_{n}_up', f'leg_{n}_low', f'shank_{n}'), f'foot_{n}', 20 * l)
        return D
    lean = lambda a: {**{f'leg_{n}_up': (a, 0, 0) for n in 'LR'}, **{f'foot_{n}': (-a, 0, 0) for n in 'LR'}}
    a0 = {'root': (-5, 0, 0, 0, .45, -.05), 'chest': (-8, 0, 0), 'neck1': (-16, 0, 14), 'neck2': (-10, 0, 6), 'head': (6, 6, 6), 'jaw': (10, 0, 0), 'tail1': (6, 0, 0), 'tail2': (5, 0, 0), **lean(9)}; a1 = {'root': (9, 0, 0, 0, -1.0, -.18), 'chest': (10, 0, 0), 'neck1': (26, 0, -6), 'neck2': (16, 0, -4), 'head': (-24, -4, -4), 'jaw': (22, 0, 0), 'tail1': (-10, 0, 0), 'tail2': (-8, 0, 0), **lean(-14)}; a2 = {**a1, 'jaw': (-20, 0, 0), 'neck1': (32, 0, -4), 'head': (-20, 0, 0)}; sh = lambda k: {**a2, 'neck2': (12, 0, 16 * k), 'head': (-22, 14 * k, 22 * k), 'chest': (8, 0, 6 * k)}
    attack = keys((0, {}), (.26, a0), (.36, a0), (.47, a1), (.53, a2), (.61, sh(1)), (.69, sh(-1)), (.76, sh(.7)), (.84, sh(0)), (1, {}))
    def roar(t): e = env(t, .05, .30, .78, 1.); j = jit(t, e); return {'root': (-3 * e, 0, 0, 0, .2 * e, 0), 'chest': (6 * e, 0, .5 * j), 'neck1': (10 * e, 0, 4 * e * S(t, 1.5)), 'neck2': (4 * e, 0, 1.0 * j), 'head': (-20 * e + .7 * j, 1.0 * j, 5 * e * S(t, 1.5)), 'jaw': (17 * e + .8 * j, 0, 0), 'arm_L_up': (-24 * e, 0, -14 * e), 'arm_R_up': (-24 * e, 0, 14 * e), 'tail1': (8 * e, 0, 0), 'tail2': (5 * e, 0, 5 * e * S(t, 2)), 'tail3': (4 * e, 0, 8 * e * S(t, 2, -.1)), **{k: tuple(A(v) * e) for k, v in lean(3).items()}}
    hu = keys((0, {}), (.24, {'root': (-4, 6, 8, .2, .5, 0), 'chest': (-6, 0, 10), 'neck1': (-14, 0, 18), 'neck2': (-8, 0, 12), 'head': (-14, 14, 14), 'jaw': (14, 0, 0), **lean(8)}), (.52, {'root': (3, 0, 0, 0, .3, -.1), 'neck1': (12, 0, -6), 'head': (10, 0, 0), 'jaw': (-10, 0, 0)}), (1, {}))
    dn = {'root': (0, 82, 0, -2.2, 0, 1.4), 'chest': (0, 0, 8), 'neck1': (4, 8, 10), 'neck2': (6, 10, 8), 'head': (4, 10, 0), 'jaw': (4, 0, 0), 'leg_L_up': (-10, 6, 0), 'leg_R_up': (14, -4, 0), 'leg_L_low': (16, 0, 0), 'leg_R_low': (12, 0, 0), 'foot_L': (30, 0, 0), 'foot_R': (26, 0, 0), 'tail1': (0, 4, -6), 'tail2': (0, 5, -8), 'tail3': (0, 6, -8)}
    end = keys((0, {}), (.16, {'neck1': (-18, 0, 10), 'head': (-20, 0, 10), 'jaw': (16, 0, 0), 'root': (-4, -4, 0, 0, .2, 0)}), (.38, {'root': (6, 14, 0, -.3, 0, -.5), 'chest': (8, 0, 0), 'neck1': (20, 0, 0), 'neck2': (12, 0, 6), 'head': (14, 0, 0), 'leg_L_up': (-16, 0, 0), 'leg_R_up': (-16, 0, 0), 'leg_L_low': (30, 0, 0), 'leg_R_low': (30, 0, 0), 'shank_L': (-24, 0, 0), 'shank_R': (-24, 0, 0), 'foot_L': (10, 0, 0), 'foot_R': (10, 0, 0)}), (.66, dn), (.72, {**dn, 'head': (0, 0, 0), 'neck2': (4, 4, 6)}), (.80, dn), (1, dn))
    return dict(Idle=(96, idle), Walk=(44, walk), Attack=(56, attack), Roar=(84, roar), Hurt=(26, hu), Defeat=(66, end))
def giant(c, attack, goat=False, arm=22, amp=20, creep=0., tails=0, wings=0, heavy=1., jaw0=-14, more=None, back=True, fr=(90, 44, 48), club=0., rock=False):
    hold = {'arm_R_up': (-club, 0, 0)} if club else {}
    def wing(t, up, a=5, sp=1): return {k: v for n, s in LR for k, v in ((f'wing_{n}1', (0, -s * (up + a * S(t, sp)), 0)), (f'wing_{n}2', (0, -s * a * .6 * S(t, sp, -.1), 0)))} if wings else {}
    cr = lambda k=1.: {'chest': (creep * k, 0, 0), 'neck': (-creep * .5 * k, 0, 0), 'head': (-creep * .4 * k, 0, 0)} if creep else {}
    def idle(t):
        D = {'root': (0, 0, 0, 0, 0, -.02 + .015 * S(t)), 'spine': (1.0 * S(t), 0, 0), 'chest': (1.8 * S(t, 1, -.05), 0, 2 * S(t, 1, .2)), 'neck': (-1.5 * S(t, 1, -.1), 0, 4 * S(t, 1, .1)), 'head': (2 * S(t, 2, .1), 3 * S(t, 1, .4), 6 * S(t)), 'jaw': (jaw0 + 4 * S(t), 0, 0), **tail(c, tails, 9, t), **wing(t, 4)}
        for n, s in LR: D[f'arm_{n}_up'] = (2 * S(t, 1, .1), -s * (2 + 2 * S(t)), 0); D[f'arm_{n}_low'] = (-5 - 3 * S(t, 1, .1), 0, 0); D[f'fingers_{n}'] = (0, 0, 0) if n == 'R' and (club or rock) else (0, s * (6 + 9 * S(t, 2, .1 * s)), 0)
        for b, q in cr().items(): add(D, b, q)
        for b, q in hold.items(): add(D, b, q)
        return D
    def walk(t):
        D = {'root': (0, 3 * heavy * S(t), 0, .07 * heavy * S(t), 0, .10 * (.5 - .5 * C(t, 2)) - .07), 'hips': (2, -2 * S(t), 6 * S(t)), 'spine': (2, 0, -3 * S(t)), 'chest': (3 + 1.5 * S(t, 2), 3 * S(t), -7 * S(t)), 'neck': (-2, 0, 4 * S(t)), 'head': (-2 + 2.5 * S(t, 2, .1), -4 * S(t), 5 * S(t)), 'jaw': (jaw0 + 3 * S(t, 2), 0, 0), **tail(c, tails, 10, t), **wing(t, 2, 4, 2)}
        for n, s in LR:
            w, l = S(t) * s, max(0, C(t) * s); D[f'leg_{n}_up'] = (-amp * w - 8 * l, 0, 0)
            if goat: D[f'leg_{n}_low'] = (26 * l + 3, 0, 0); D[f'shank_{n}'] = (-20 * l - 3, 0, 0); feet(D, (f'leg_{n}_up', f'leg_{n}_low', f'shank_{n}'), f'foot_{n}', 18 * l)
            else: D[f'leg_{n}_low'] = (34 * l + 5, 0, 0); feet(D, (f'leg_{n}_up', f'leg_{n}_low'), f'foot_{n}', 14 * l)
            k = .35 if (n == 'R' and club) else 1; D[f'arm_{n}_up'] = (arm * w * k, -s * 3, 0); D[f'arm_{n}_low'] = (-10 - arm * .35 * w * k, 0, 0); D[f'fingers_{n}'] = (0, 0, 0) if n == 'R' and (club or rock) else (0, s * 8, 0)
        for b, q in cr().items(): add(D, b, q)
        for b, q in hold.items(): add(D, b, q)
        return D
    def roar(t):
        e = env(t, .06, .30, .78, 1.); j = jit(t, e); D = {'root': (0, 0, 0, 0, .05 * e, -.10 * e), 'spine': (-5 * e, 0, 0), 'chest': (-12 * e, 0, .8 * j), 'neck': (-8 * e, 0, 5 * e * S(t, 1.5)), 'head': (-16 * e + .8 * j, 1.2 * j, 5 * e * S(t, 1.5)), 'jaw': (12 * e + .8 * j, 0, 0), **tail(c, tails, 14, t, 2), **wing(t, 24 * e, 5 * e, 2)}
        for n, s in LR: D[f'arm_{n}_up'] = (-14 * e + .8 * j, -s * 42 * e, 0); D[f'arm_{n}_low'] = (-46 * e, 0, 0); D[f'hand_{n}'] = (-12 * e, 0, 0); D[f'fingers_{n}'] = (0, 0, 0) if n == 'R' and (club or rock) else (0, -s * 14 * e, 0); D[f'leg_{n}_up'] = (-8 * e, -s * 5 * e, 0); D[f'leg_{n}_low'] = (14 * e, 0, 0); feet(D, (f'leg_{n}_up', f'leg_{n}_low'), f'foot_{n}')
        return D
    hu = keys((0, {}), (.24, {'root': (-4, 0, 0, 0, .35, 0), 'spine': (-8, 0, 8), 'chest': (-14, 5, 14), 'neck': (-8, 0, 0), 'head': (-14, 6, 14), 'jaw': (6, 0, 0), 'arm_L_up': (-24, -30, 0), 'arm_R_up': (-20, 26, 0), 'arm_L_low': (-44, 0, 0), 'arm_R_low': (-36, 0, 0), 'leg_L_up': (12, 0, 0), 'leg_R_up': (-12, 0, 0), 'foot_L': (-8, 0, 0), 'foot_R': (14, 0, 0), 'wing_L1': (0, -16, 0), 'wing_R1': (0, 16, 0)}), (.5, {'chest': (12, 0, 0), 'head': (12, 0, 0), 'arm_L_up': (-10, 0, 0), 'arm_R_up': (-10, 0, 0), 'root': (0, 0, 0, 0, .2, -.05)}), (1, {}))
    kn = {'root': (4, 0, 0, 0, 0, -.62), 'spine': (8, 0, 0), 'chest': (14, 0, 6), 'neck': (10, 0, 0), 'head': (14, 0, 8), 'leg_L_up': (-52, 0, 0), 'leg_R_up': (-46, 0, 0), 'leg_L_low': (92, 0, 0), 'leg_R_low': (84, 0, 0), 'shank_L': (-46, 0, 0), 'shank_R': (-46, 0, 0), 'foot_L': (4 if goat else -30, 0, 0), 'foot_R': (4 if goat else -30, 0, 0), 'arm_L_up': (-14, -10, 0), 'arm_R_up': (-14, 10, 0), 'arm_L_low': (-24, 0, 0), 'arm_R_low': (-24, 0, 0)}
    if back: dn = {'root': (-86, 0, 0, 0, .3, .5), 'arm_L_up': (-8, -56, 0), 'arm_R_up': (-8, 40 if club else 56, 0), 'arm_L_low': (-14, 0, 0), 'head': (10, 0, 22), 'jaw': (8, 0, 0), 'leg_L_up': (-6, -9, 0), 'leg_R_up': (2, 8, 0), 'leg_L_low': (12, 0, 0), 'fingers_L': (0, 10, 0)}
    else: dn = {'root': (84, 0, 0, 0, -.6, .5), 'spine': (-2, 0, 0), 'chest': (-4, 0, 0), 'neck': (-10, 0, 0), 'head': (-12, 0, 52), 'jaw': (4, 0, 0), 'arm_L_up': (8, -34, 0), 'arm_R_up': (10, 44, 0), 'arm_L_low': (4, 0, 0), 'arm_R_low': (6, 0, 0), 'leg_L_up': (4, -8, 0), 'leg_R_up': (-4, 8, 0), 'leg_L_low': (8, 0, 0), 'foot_L': (46, 0, 0), 'foot_R': (46, 0, 0), 'shank_L': (10, 0, 0), 'shank_R': (10, 0, 0), 'wing_L1': (0, 26, 0), 'wing_R1': (0, -26, 0), 'wing_L2': (0, 14, 0), 'wing_R2': (0, -14, 0)}
    bz = {**dn, 'root': (dn['root'][0] * .955, 0, 0, 0, dn['root'][4], .58)}; end = keys((0, {}), (.12, {'chest': (-12, 0, 6), 'head': (-16, 0, 8), 'jaw': (8, 0, 0), 'arm_L_up': (-16, -16, 0), 'arm_R_up': (-16, 16, 0)}), (.36, kn), (.46, kn), (.70, dn), (.76, bz), (.83, dn), (1, dn))
    d = dict(Idle=(fr[0], idle), Walk=(fr[1], walk), Attack=(fr[2], attack), Roar=(80, roar), Hurt=(24, hu), Defeat=(70, end)); d.update(more or {}); return d
def openj(f, a=.30, b=.62, k=8): return plus(f, lambda t: {'jaw': (k * env(t, .05, a, b, .9), 0, 0)})
def pounce(k=1.):     # both claws, jump forward
    U = lambda x, e, o, f: {q: v for n, s in LR for q, v in ((f'arm_{n}_up', (x, 0, -s * o)), (f'arm_{n}_low', (e, 0, 0)), (f'fingers_{n}', (0, s * f, 0)))}; L = lambda a, b, d: {q: v for n in 'LR' for q, v in ((f'leg_{n}_up', (a, 0, 0)), (f'leg_{n}_low', (b, 0, 0)), (f'shank_{n}', (d, 0, 0)), (f'foot_{n}', (-a - b - d, 0, 0)))}
    a = {'root': (6, 0, 0, 0, .3, -.42), 'spine': (10, 0, 0), 'chest': (14, 0, 0), 'neck': (-14, 0, 0), 'head': (-14, 0, 0), 'jaw': (4, 0, 0), **U(36, -60, 0, -10), **L(-30, 52, -40)}; b = {'root': (14, 0, 0, 0, -.9, .75), 'chest': (-10, 0, 0), 'head': (-10, 0, 0), 'jaw': (14, 0, 0), **U(-140, -30, 18, -20), **L(20, 16, -10)}; d = {'root': (8, 0, 0, 0, -1.6, -.30), 'spine': (12, 0, 0), 'chest': (26, 0, 0), 'neck': (-10, 0, 0), 'head': (-16, 0, 0), 'jaw': (-10, 0, 0), **U(-44, -14, -14, 24), **L(-28, 44, -32)}
    return keys((0, {}), (.24, a), (.32, a), (.46, b), (.58, d), (.70, d), (1, {}))
QL = (('arm_L', 0.), ('arm_R', .5), ('leg_L', .5), ('leg_R', 0.))
def quad(D, t, amp, knee, side=0.):
    for n, p in QL:
        w, l = S(t, 1, p), max(0, C(t, 1, p)); a = n[0] == 'a'; s = 1 if n[-1] == 'L' else -1; f = ('hand_' if a else 'foot_') + n[-1]
        if side: D[n + '_up'] = (0, -s * 16 * l, -s * side * w); D[n + '_low'] = (0, -s * 10 * l, 0); D[f] = (0, s * 20 * l, s * side * .7 * w)
        else: D[n + '_up'] = (-amp * w - 6 * l, 0, 0); D[n + '_low'] = ((-knee if a else knee) * l, 0, 0); D[f] = (-(D[n + '_up'][0] + D[n + '_low'][0]) * .8 + (30 if a else 10) * l, 0, 0)
    return D
WG = lambda up, fo=0., f=0.: {q: v for n, s in LR for q, v in ((f'wing_{n}1', (0, -s * up, -s * fo * .5)), (f'wing_{n}2', (0, -s * up * .35, -s * fo)), *[(f'wing_{n}f{i}', (0, -s * f * (1.3 - .2 * i), -s * fo * .25 * i)) for i in range(1, 5)])}
def dragon(c):
    def idle(t): return {'chest': (1.2 * S(t), 0, 0), 'neck1': (-2 * S(t), 0, 4 * S(t, 1, .2)), 'neck2': (-2 * S(t, 1, -.05), 0, 4 * S(t, 1, .15)), 'neck3': (1.5 * S(t), 0, 5 * S(t, 1, .1)), 'neck4': (0, 0, 4 * S(t, 1, .05)), 'head': (3 * S(t, 2), 3 * S(t), 4 * S(t)), 'jaw': (-12 + 4 * S(t), 0, 0), **tail(c, 5, 9, t), **WG(2 + 4 * S(t), 14, 3 * S(t, 1, -.1))}
    def walk(t): return quad({'root': (0, 1.5 * S(t), 0, 0, 0, .06 * (.5 - .5 * C(t, 2)) - .05), 'hips': (0, 0, 4 * S(t)), 'chest': (0, 0, -4 * S(t)), 'neck1': (2 * S(t, 2), 0, 3 * S(t)), 'neck2': (-2 * S(t, 2), 0, 2 * S(t)), 'neck3': (-2 * S(t, 2, .1), 0, 0), 'head': (3 * S(t, 2, .2), 0, -2 * S(t)), 'jaw': (-14, 0, 0), **tail(c, 5, 10, t), **WG(4 + 4 * S(t, 2), 22, 0)}, t, 20, 26)
    a = {'root': (-6, 0, 0, 0, .3, .02), 'chest': (-14, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (-16, 0, 0), 'neck3': (18, 0, 0), 'neck4': (16, 0, 0), 'head': (10, 0, 0), 'jaw': (0, 0, 0), 'arm_L_up': (16, 0, 0), 'arm_R_up': (16, 0, 0), 'hand_L': (4, 0, 0), 'hand_R': (4, 0, 0), **WG(30, 6, 10)}; b = {'root': (3, 0, 0, 0, -.9, -.12), 'chest': (6, 0, 0), 'neck1': (30, 0, 0), 'neck2': (30, 0, 0), 'neck3': (4, 0, 0), 'neck4': (-10, 0, 0), 'head': (-32, 0, 0), 'jaw': (16, 0, 0), 'arm_L_up': (-14, 0, 0), 'arm_R_up': (-14, 0, 0), **WG(-14, 0, -8)}; s_ = lambda k: {**b, 'neck3': (4, 0, 12 * k), 'neck4': (-10, 0, 12 * k), 'head': (-30, 0, 14 * k), 'jaw': (18, 0, 0)}
    at = keys((0, {}), (.24, a), (.34, a), (.44, b), (.54, s_(1)), (.68, s_(-1)), (.78, s_(0)), (1, {}))
    def roar(t): e = env(t, .06, .30, .78, 1.); j = jit(t, e); return {'root': (-3 * e, 0, 0), 'chest': (-8 * e, 0, 0), 'neck1': (-8 * e, 0, 4 * e * S(t, 1.5)), 'neck2': (-6 * e, 0, 0), 'neck3': (6 * e, 0, .6 * j), 'neck4': (2 * e, 0, .8 * j), 'head': (-14 * e + .7 * j, 0, 6 * e * S(t, 1.5)), 'jaw': (14 * e + .7 * j, 0, 0), 'arm_L_up': (9 * e, 0, 0), 'arm_R_up': (9 * e, 0, 0), 'hand_L': (4 * e, 0, 0), 'hand_R': (4 * e, 0, 0), **tail(c, 5, 14 * e, t, 2), **WG(36 * e + 5 * e * S(t, 3), -8 * e, 8 * e)}
    hu = keys((0, {}), (.24, {'root': (-3, 5, 5, .1, .4, 0), 'chest': (-6, 0, 8), 'neck1': (-12, 0, 14), 'neck2': (-10, 0, 14), 'neck3': (-6, 0, 10), 'head': (-14, 10, 12), 'jaw': (10, 0, 0), **WG(20, 0, 8)}), (.5, {'neck1': (10, 0, 0), 'neck2': (8, 0, 0), 'head': (8, 0, 0), 'root': (0, 0, 0, 0, .2, -.05)}), (1, {}))
    dn = {'root': (0, 6, 0, 0, 0, -1.45), 'chest': (4, 0, 0), 'neck1': (44, 0, 12), 'neck2': (34, 0, 12), 'neck3': (2, 0, 14), 'neck4': (-22, 6, 10), 'head': (-42, 14, 10), 'jaw': (-6, 0, 0), 'arm_L_up': (-46, -52, 0), 'arm_R_up': (-46, 52, 0), 'arm_L_low': (6, 10, 0), 'arm_R_low': (6, -10, 0), 'hand_L': (30, 30, 0), 'hand_R': (30, -30, 0), 'leg_L_up': (-34, -44, 0), 'leg_R_up': (-34, 44, 0), 'leg_L_low': (44, 0, 0), 'leg_R_low': (44, 0, 0), 'foot_L': (-6, 30, 0), 'foot_R': (-6, -30, 0), 'tail1': (8, 0, 6), 'tail2': (3, 0, 8), **WG(-15, 10, -3)}
    end = keys((0, {}), (.14, {'neck1': (-14, 0, 0), 'neck2': (-14, 0, 0), 'head': (-18, 0, 8), 'jaw': (12, 0, 0), **WG(26, 0, 8)}), (.42, {**dn, 'root': (0, 4, 0, 0, 0, -1.1), 'neck1': (0, 0, 6), 'neck2': (0, 0, 6), 'neck3': (0, 0, 6), 'neck4': (0, 0, 4), 'head': (-6, 0, 6), **WG(10, 4, 0)}), (.68, dn), (.75, {**dn, 'neck1': (41, 0, 12), 'head': (-38, 12, 10)}), (.82, dn), (1, dn))
    def fly(t): q = S(t); return {'root': (4 - 3 * q, 0, 0, 0, 0, 3.4 - .5 * C(t, 1, .1)), 'chest': (3 * q, 0, 0), 'neck1': (16, 0, 0), 'neck2': (18 - 3 * q, 0, 0), 'neck3': (4, 0, 0), 'neck4': (-8 + 3 * q, 0, 0), 'head': (-22, 0, 0), 'jaw': (-12, 0, 0), 'arm_L_up': (34, 0, 0), 'arm_R_up': (34, 0, 0), 'arm_L_low': (-40, 0, 0), 'arm_R_low': (-40, 0, 0), 'hand_L': (50, 0, 0), 'hand_R': (50, 0, 0), 'leg_L_up': (50, 0, 0), 'leg_R_up': (50, 0, 0), 'leg_L_low': (10, 0, 0), 'leg_R_low': (10, 0, 0), 'foot_L': (40, 0, 0), 'foot_R': (40, 0, 0), **{f'tail{i}': (8 * S(t, 1, -.1 * i) + 6, 0, 0) for i in range(1, 6)}, **{k: v for n, s in LR for k, v in ((f'wing_{n}1', (0, -s * (4 + 40 * C(t)), 0)), (f'wing_{n}2', (0, -s * (6 + 26 * C(t, 1, -.10)), 0)), *[(f'wing_{n}f{i}', (0, -s * 16 * C(t, 1, -.2), 0)) for i in range(1, 5)])}}
    return dict(Idle=(96, idle), Walk=(44, walk), Attack=(60, at), Roar=(84, roar), Hurt=(26, hu), Defeat=(66, end), Fly=(36, fly))
def croc(c):
    def idle(t): return {'chest': (.6 * S(t), 0, 0), 'neck1': (-1.2 * S(t), 0, 3 * S(t, 1, .1)), 'head': (-1.5 * S(t, 1, .1), 2 * S(t), 4 * S(t)), 'jaw': (-9 + 7 * S(t), 0, 0), **tail(c, 4, 7, t)}
    def walk(t): return quad({'root': (0, 1.5 * S(t), 0, 0, 0, .04 * (.5 - .5 * C(t, 2)) - .03), 'hips': (0, 0, 7 * S(t)), 'chest': (0, 0, -7 * S(t)), 'neck1': (0, 0, 5 * S(t)), 'head': (0, 0, 5 * S(t)), 'jaw': (-14, 0, 0), **{f'tail{i}': (0, 0, 12 * S(t, 1, -.12 * i)) for i in range(1, 5)}}, t, 0, 0, 24)
    a = {'root': (-3, 0, 0, 0, .5, -.04), 'neck1': (-10, 0, 12), 'head': (-14, 0, 14), 'jaw': (20, 0, 0), **{f'tail{i}': (0, 0, 10) for i in range(1, 5)}}; b = {'root': (2, 0, 0, 0, -1.3, .10), 'neck1': (-6, 0, -4), 'head': (-10, 0, -4), 'jaw': (22, 0, 0), 'arm_L_up': (0, 0, 24), 'arm_R_up': (0, 0, -24), 'leg_L_up': (0, 0, 26), 'leg_R_up': (0, 0, -26), **{f'tail{i}': (0, 0, -8) for i in range(1, 5)}}; d = {**b, 'jaw': (-17, 0, 0), 'head': (0, 0, 0), 'neck1': (2, 0, 0)}; r = lambda k: {**d, 'chest': (0, 6 * k, 5 * k), 'neck1': (0, 12 * k, 10 * k), 'head': (0, 22 * k, 16 * k), **{f'tail{i}': (0, 0, 12 * k) for i in range(1, 5)}}
    at = keys((0, {}), (.24, a), (.33, a), (.44, b), (.50, d), (.59, r(1)), (.68, r(-1)), (.76, r(.8)), (.84, r(0)), (1, {}))
    def roar(t): e = env(t, .06, .30, .78, 1.); j = jit(t, e, 11); return {'root': (-7 * e, 0, 0, 0, 0, .05 * e), 'neck1': (-10 * e, 0, .5 * j), 'head': (-12 * e + .5 * j, .8 * j, 4 * e * S(t, 1.5)), 'jaw': (18 * e + .8 * j, 0, 0), 'tail1': (7 * e, 0, 5 * e * S(t, 2)), 'tail2': (8 * e, 0, 9 * e * S(t, 2, -.1)), 'tail3': (8 * e, 0, 12 * e * S(t, 2, -.2)), 'tail4': (6 * e, 0, 14 * e * S(t, 2, -.3))}
    hu = keys((0, {}), (.24, {'root': (0, 8, 6, .2, .4, .05), 'neck1': (-6, 0, 12), 'head': (-10, 12, 16), 'jaw': (10, 0, 0), 'tail1': (0, 0, -14), 'tail2': (0, 0, -14)}), (.5, {'head': (4, 0, -6), 'jaw': (-10, 0, 0), 'tail1': (0, 0, 8)}), (1, {}))
    lim = {'arm_L_up': (0, 34, 10), 'arm_R_up': (0, -34, -10), 'leg_L_up': (0, 34, 10), 'leg_R_up': (0, -34, -10), 'arm_L_low': (0, -40, 0), 'arm_R_low': (0, 40, 0), 'leg_L_low': (0, -40, 0), 'leg_R_low': (0, 40, 0)}; dn = {'root': (0, 176, 0, 0, 0, 2.0), 'neck1': (0, 0, 6), 'head': (4, 0, 8), 'jaw': (0, 0, 0), 'tail1': (0, 0, 6), 'tail2': (0, 0, 9), **lim}
    end = keys((0, {}), (.14, {'neck1': (-12, 0, 0), 'head': (-16, 0, 10), 'jaw': (18, 0, 0)}), (.30, {'root': (0, 20, 0, 0, 0, .3), 'head': (4, 0, -8)}), (.52, {'root': (0, 104, 0, 0, 0, 1.6), **lim}), (.68, dn), (.75, {**dn, 'root': (0, 169, 0, 0, 0, 2.05)}), (.83, dn), (1, dn))
    return dict(Idle=(96, idle), Walk=(40, walk), Attack=(56, at), Roar=(80, roar), Hurt=(26, hu), Defeat=(66, end))
def hydra(c):
    J = {1: 'jaw', 2: 'jaw2', 3: 'jaw3', 4: 'jaw4', 5: 'jaw5'}; Hd = {1: 'head', 2: 'head2', 3: 'head3', 4: 'head4', 5: 'head5'}; ph = {1: 0., 2: .37, 3: .62, 4: .18, 5: .81}
    def sway(t, k=1., j0=-10): return {q: v for j in range(1, 6) for q, v in (*[(f'neck{j}{i}', (k * 4 * S(t, 1, ph[j] - .06 * i), 0, k * (4 + i) * S(t, 1, ph[j] + .25 - .06 * i))) for i in range(1, 5)], (Hd[j], (k * 5 * S(t, 2, ph[j]), k * 4 * S(t, 1, ph[j]), k * 7 * S(t, 1, ph[j] + .1))), (J[j], (j0 + 7 * S(t, 2, ph[j]), 0, 0)))}
    def idle(t): return {'chest': (.8 * S(t), 0, 0), **sway(t), **tail(c, 4, 8, t)}
    def walk(t): return quad({'root': (0, 2 * S(t), 0, 0, 0, .06 * (.5 - .5 * C(t, 2)) - .05), 'hips': (0, 0, 4 * S(t)), 'chest': (0, 0, -4 * S(t)), **sway(t, .8), **tail(c, 4, 10, t)}, t, 17, 20)
    order = {2: .10, 5: .22, 1: .36, 4: .50, 3: .60}
    def at(t):
        D = {'root': (3 * env(t, .1, .4, .7, 1), 0, 0, 0, -.35 * env(t, .1, .4, .7, 1), 0)}
        for j, a in order.items():
            u = t - a; b = env(u, 0, .09, .10, .17); f = env(u, .10, .18, .24, .38); s = 0 if j == 1 else (1 if j in (2, 4) else -1); lw = j > 3; D[f'neck{j}1'] = (-12 * b + (14 if lw else 30) * f, 0, s * -8 * f); D[f'neck{j}2'] = (-14 * b + (16 if lw else 34) * f, 0, s * -10 * f); D[f'neck{j}3'] = (12 * b + (4 if lw else 16) * f, 0, s * -10 * f); D[f'neck{j}4'] = (12 * b - (6 if lw else 14) * f, 0, 0); D[Hd[j]] = (6 * b - (22 if lw else 44) * f, 0, 0); D[J[j]] = (14 * env(u, 0, .08, .17, .20) - 18 * env(u, .17, .20, .28, .38), 0, 0)
        return D
    def roar(t):
        D = {}; E = env(t, .06, .30, .78, 1.)
        for j in range(1, 6): e = env(t, .04 + .04 * j, .24 + .04 * j, .74 + .02 * j, 1.); q = jit(t + ph[j], e); D.update({f'neck{j}1': (-6 * e, 0, 0), f'neck{j}2': (-6 * e, 0, 3 * e * S(t, 1.5, ph[j])), f'neck{j}3': (4 * e, 0, .5 * q), f'neck{j}4': (-4 * e, 0, .6 * q), Hd[j]: (-14 * e + .7 * q, .8 * q, 5 * e * S(t, 1.5, ph[j])), J[j]: (13 * e + .7 * q, 0, 0)})
        D['chest'] = (-4 * E, 0, 0); D.update(tail(c, 4, 12 * E, t, 2)); return D
    def hu(t): e = env(t, 0, .22, .3, .95); return {'root': (-3 * e, 3 * e, 0, 0, .35 * e, 0), 'chest': (-4 * e, 0, 4 * e), **{q: v for j in range(1, 6) for q, v in ((f'neck{j}1', (-10 * e, 0, 8 * e)), (f'neck{j}2', (-10 * e, 0, 8 * e * (1 if j % 2 else -1))), (f'neck{j}3', (-6 * e, 0, 0)), (Hd[j], (-10 * e, 8 * e, 0)), (J[j], (9 * e, 0, 0)))}}
    # heads: how each neck lies at the end
    dn = {'root': (0, 0, 0, 0, 0, -.95), 'chest': (3, 0, 0), 'neck11': (52, 0, 6), 'neck12': (52, 0, 8), 'neck13': (24, 0, 10), 'neck14': (-14, 0, 8), 'head': (-34, 10, 6), 'neck21': (44, 0, 14), 'neck22': (42, 0, 14), 'neck23': (26, 0, 8), 'neck24': (-6, 0, 0), 'head2': (-36, -10, 0), 'neck31': (44, 0, -14), 'neck32': (42, 0, -14), 'neck33': (26, 0, -8), 'neck34': (-6, 0, 0), 'head3': (-34, 12, 0), 'neck41': (26, 8, 6), 'neck42': (24, 6, 6), 'neck43': (16, 0, 0), 'neck44': (-4, 0, 0), 'head4': (-22, -10, 0), 'neck51': (24, -8, -6), 'neck52': (24, -6, -6), 'neck53': (18, 0, 0), 'neck54': (-4, 0, 0), 'head5': (-22, 10, 0), **{J[j]: (-8 + 3 * j, 0, 0) for j in range(1, 6)}, 'arm_L_up': (-10, -50, 0), 'arm_R_up': (-10, 50, 0), 'leg_L_up': (-10, -46, 0), 'leg_R_up': (-10, 46, 0), 'arm_L_low': (0, 26, 0), 'arm_R_low': (0, -26, 0), 'leg_L_low': (0, 24, 0), 'leg_R_low': (0, -24, 0), 'hand_L': (0, 24, 0), 'hand_R': (0, -24, 0), 'foot_L': (0, 22, 0), 'foot_R': (0, -22, 0)}
    lag = {'5': 0., '2': .07, '4': .13, '3': .18, '1': .24}
    def end(t):
        D = {}; rr = env(t, 0, .10, .14, .30)
        for b, q in dn.items():
            g = b[4] if b[:4] in ('neck', 'head') and len(b) > 4 else (b[3] if b[:3] == 'jaw' and len(b) > 3 else '1' if b in ('head', 'jaw') else None); a = .12 + (lag[g] if g else .06); u = float(smooth(t, a, a + .36)); bo = sn(pi * min(1, max(0, (t - a - .36) / .10))) * .05; D[b] = tuple(np.r_[A(q, float), np.zeros(6 - len(q))] * (u - bo))
        for j in range(1, 6): add(D, Hd[j], (-14 * rr, 0, 0)); add(D, J[j], (12 * rr, 0, 0)); add(D, f'neck{j}2', (-8 * rr, 0, 0))
        return D
    return dict(Idle=(110, idle), Walk=(52, walk), Attack=(84, at), Roar=(90, roar), Hurt=(28, hu), Defeat=(78, end))
def spider(c):
    LG = [(f'{n}{j + 1}', s, a) for n, s in LR for j, a in enumerate((-58, -20, 18, 56))]
    def lift(s, an, a, yaw=0.): d = Vc((s * cs(rad(an)), sn(rad(an)), 0)); ax = d.cross(Vc((0, 0, 1))); e = (Mx.Rotation(rad(s * yaw), 3, 'Z') @ Mx.Rotation(rad(a), 3, ax)).to_euler('XYZ'); return tuple(math.degrees(v) for v in e)
    def idle(t): return {'root': (.6 * S(t), 0, 0, 0, 0, .04 * S(t)), 'belly': (2.5 * S(t, 1, .1), 0, 2 * S(t)), 'fang_L': (4 * S(t, 3), 0, 0), 'fang_R': (4 * S(t, 3, .4), 0, 0), **{f'feeler_{n}1': (6 * S(t, 2, .3 * s), 0, 5 * S(t, 1, .2 * s)) for n, s in LR}, **{f'feeler_{n}2': (8 * S(t, 3, .3 * s), 0, 0) for n, s in LR}, **{f'leg_{k}_a': lift(s, an, 1.2 * S(t, 1, .13 * i), 0) for i, (k, s, an) in enumerate(LG)}}
    def walk(t):
        D = {'root': (0, 1.2 * S(t), 1.5 * S(t), 0, 0, .05 * S(t, 2)), 'belly': (3 * S(t, 2), 0, 3 * S(t)), **{f'feeler_{n}1': (8 * S(t, 2, .5 * (s > 0)), 0, 0) for n, s in LR}}
        for i, (k, s, an) in enumerate(LG): p = .5 * ((i % 4 + (s > 0)) % 2) + .06 * (i % 4); w, l = S(t, 1, p), max(0, C(t, 1, p)); D[f'leg_{k}_a'] = lift(s, an, 13 * l, 15 * -w); D[f'leg_{k}_b'] = lift(s, an, 8 * l)
        return D
    fr = lambda a, y=0., b=0.: {q: v for n, s in LR for q, v in ((f'leg_{n}1_a', lift(s, -58, a, y)), (f'leg_{n}1_b', lift(s, -58, b)), (f'leg_{n}2_a', lift(s, -20, a * .55, y)), (f'leg_{n}2_b', lift(s, -20, b * .5)))}; bk_ = lambda a: {q: v for n, s in LR for q, v in ((f'leg_{n}3_a', lift(s, 18, a)), (f'leg_{n}4_a', lift(s, 56, a)))}
    fg = lambda a: {'fang_L': (a, 0, 0), 'fang_R': (a, 0, 0), 'feeler_L1': (a * 1.2, 0, 8), 'feeler_R1': (a * 1.2, 0, -8)}; up = {'root': (-26, 0, 0, 0, .5, .45), 'belly': (12, 0, 0), **fr(46, -16, 26), **fg(-34), **bk_(-10)}; hit = {'root': (10, 0, 0, 0, -1.4, .02), 'belly': (-10, 0, 0), **fr(-4, 20, 8), **fg(12), **bk_(6)}
    at = keys((0, {}), (.26, up), (.40, {**up, 'root': (-29, 0, 0, 0, .55, .5)}), (.50, hit), (.60, {**hit, **fg(-10)}), (.66, hit), (1, {}))
    def roar(t): e = env(t, .06, .26, .80, 1.); j = jit(t, e, 12); return {'root': (-20 * e + .3 * j, 0, 0, 0, .4 * e, .35 * e), 'belly': (14 * e + .8 * j, 0, 0), **fr(50 * e + 1.5 * j, -20 * e, 22 * e), **bk_(-8 * e), 'fang_L': (-34 * e + 2 * j, 0, 0), 'fang_R': (-34 * e - 2 * j, 0, 0), 'feeler_L1': (-40 * e, 0, 14 * e), 'feeler_R1': (-40 * e, 0, -14 * e)}
    hu = keys((0, {}), (.24, {'root': (-6, 5, 7, 0, .6, -.35), 'belly': (8, 0, 8), **{f'leg_{k}_a': lift(s, an, 9) for k, s, an in LG}, **fg(-14)}), (.55, {'root': (2, 0, 0, 0, .3, -.1)}), (1, {}))
    cur = lambda a, b, e: {q: v for i, (k, s, an) in enumerate(LG) for q, v in ((f'leg_{k}_a', lift(s, an, a + 5 * (i % 3))), (f'leg_{k}_b', lift(s, an, b - 6 * (i % 2))), (f'leg_{k}_c', lift(s, an, e)))}; dn = {'root': (0, 178, 0, 0, 0, 2.2), 'belly': (-6, 0, 4), **cur(16, -62, -40), **fg(-8)}
    end = keys((0, {}), (.14, {'root': (-10, 6, 0, 0, .3, .2), **fr(24)}), (.30, {'root': (0, 30, 0, .3, 0, 1.0), **cur(10, 0, 0)}), (.52, {'root': (0, 178, 0, 0, 0, 2.6), **cur(0, -10, -8)}), (.60, {'root': (0, 178, 0, 0, 0, 2.2), **cur(4, -16, -8)}), (.82, dn), (.88, {**dn, **cur(14, -56, -34)}), (.94, dn), (1, dn))
    return dict(Idle=(80, idle), Walk=(30, walk), Attack=(48, at), Roar=(72, roar), Hurt=(24, hu), Defeat=(72, end))
def serpent(c):
    N = lambda v: {f'neck{i + 1}': q for i, q in enumerate(v)}
    tg = lambda t, k=1.: {'tongue': (10 * S(t, 6) * k * (S(t, 1.5) > 0), 0, 8 * S(t, 4) * k)}
    def idle(t): return {**N([(1.5 * S(t, 1, -.05 * i), 0, 0) if i < 1 else (1.8 * S(t, 2, -.06 * i), 3.2 * S(t, 1, -.07 * i), 3 * S(t, 1, -.07 * i)) for i in range(6)]), 'head': (3 * S(t, 2), -6 * S(t, 1, -.35), 8 * S(t, 1, -.3)), 'jaw': (-26 + 6 * S(t), 0, 0), **tg(t), 'coil1': (0, 0, 2 * S(t))}
    def walk(t): return {'root': (0, 0, 5 * S(t), .22 * S(t, 1, .25), 0, 0), 'coil1': (0, 0, 7 * S(t)), 'coil2': (0, 0, -5 * S(t, 1, .2)), **N([(4 + 2 * S(t, 2), 5 * S(t, 1, -.08 * i), 6 * S(t, 1, -.08 * i)) for i in range(6)]), 'head': (-22, -12 * S(t, 1, -.4), 8 * S(t, 1, -.3)), 'jaw': (-34, 0, 0), **tg(t)}
    a = {**N([(-3, 0, 0), (-20, 0, 0), (-26, 0, 0), (16, 0, 0), (28, 0, 0), (12, 0, 0)]), 'head': (4, 0, 0), 'jaw': (4, 0, 0)}; b = {**N([(3, 0, 0), (40, 0, 0), (24, 0, 0), (-12, 0, 0), (-30, 0, 0), (-24, 0, 0)]), 'head': (-10, 0, 0), 'jaw': (16, 0, 0), 'root': (0, 0, 0, 0, -.5, 0)}; d = {**N([(4, 0, 0), (48, 0, 0), (28, 0, 0), (-10, 0, 0), (-32, 0, 0), (-24, 0, 0)]), 'head': (-2, 0, 0), 'jaw': (-38, 0, 0), 'root': (0, 0, 0, 0, -.6, 0)}
    at = keys((0, {}), (.26, a), (.40, {**a, 'neck3': (-26, 0, 0)}), (.48, b), (.54, d), (.66, d), (1, {}))
    def roar(t): e = env(t, .06, .28, .80, 1.); j = jit(t, e, 10); return {**N([(-3 * e, 0, 0), (-6 * e, 0, 0), (-8 * e, 0, 5 * e * S(t, 1.5)), (6 * e, 0, 5 * e * S(t, 1.5, -.1)), (8 * e, 0, .4 * j), (0, 0, .5 * j)]), 'head': (-12 * e + .6 * j, 0, 6 * e * S(t, 1.5, -.2)), 'jaw': (12 * e + .6 * j, 0, 0), **tg(t, 2 * e)}
    hu = keys((0, {}), (.24, {**N([(-8, 4, 0), (-12, 8, 0), (-12, 10, 6), (-4, 8, 8), (0, 0, 10), (0, 0, 8)]), 'head': (-14, 10, 12), 'jaw': (8, 0, 0)}), (.55, {**N([(6, 0, 0), (8, -4, 0), (6, -4, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]), 'jaw': (-20, 0, 0)}), (1, {}))
    dn = {**N([(4, 0, 0), (55, 0, 0), (35, 0, 6), (-5, 4, 8), (-30, 4, 8), (-40, 4, 8)]), 'head': (-14, 24, 6), 'jaw': (-14, 0, 0), 'tongue': (16, 0, 10)}; end = keys((0, {}), (.16, {**N([(-8, 0, 0), (-14, 0, 0), (-16, 0, 8), (0, 0, 8), (0, 0, 6), (0, 0, 0)]), 'head': (-20, 0, 10), 'jaw': (12, 0, 0)}), (.36, {**N([(8, -4, 0), (10, -10, 0), (4, -12, 0), (0, -8, 0), (10, 0, 0), (12, 0, 0)]), 'head': (14, 0, -8), 'jaw': (-10, 0, 0)}), (.64, dn), (.71, {**dn, 'neck2': (51, 0, 0), 'head': (-10, 20, 6)}), (.79, dn), (1, dn))
    return dict(Idle=(100, idle), Walk=(56, walk), Attack=(50, at), Roar=(84, roar), Hurt=(26, hu), Defeat=(70, end))
class Cr:
    def __init__(s, ao, n): s.bones = {b.name for b in ao.data.bones}; s.name = n
def Rx(a, ax=(1, 0, 0)):
    ax = unit(A(ax, float)); K_ = A([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); a = rad(a); return np.eye(3) + sn(a) * K_ + (1 - cs(a)) * K_ @ K_
def Re(q): return Rx(q[2], (0, 0, 1)) @ Rx(q[1], (0, 1, 0)) @ Rx(q[0])
QUAD = ('Black_Dragon', 'River_Crocodile', 'Ancient_Hydra')
class Feet:
    """keeps the feet on the ground: bends hip and knee until the ankle is where it should be"""
    def __init__(s, ao, n, K):
        s.n, s.K = n, K; B = ao.data.bones; s.h = {b.name: A(b.head_local, float) for b in B}; s.t = {b.name: A(b.tail_local, float) for b in B}; s.pa = {b.name: b.parent.name if b.parent else None for b in B}; s.order = [b.name for b in B]; s.legs = {}
        s.order.sort(key=lambda b: s.depth(b))
        if n == 'Giant_Spider':
            for i in range(4):
                for sd, g in LR: s.legs[f'{sd}{i + 1}'] = dict(ch=[f'leg_{sd}{i + 1}_{k}' for k in 'abc'], end=None, ph=.25 - (.5 * ((i + (g > 0)) % 2) + .06 * i), front=i < 2)
        else:
            for sd, g in LR:
                if f'foot_{sd}' in B: s.legs[f'leg_{sd}'] = dict(ch=[f'leg_{sd}_up', f'leg_{sd}_low'] + ([f'shank_{sd}'] if f'shank_{sd}' in B else []), end=f'foot_{sd}', ph=(.25 if g > 0 else .75) - (.5 if n in QUAD else 0), front=False)
                if n in QUAD: s.legs[f'arm_{sd}'] = dict(ch=[f'arm_{sd}_up', f'arm_{sd}_low'], end=f'hand_{sd}', ph=.25 if g > 0 else .75, front=True)
        for L in s.legs.values():
            L['V'] = None
            if L['end']:
                V_ = []
                for o in bpy.context.scene.objects:
                    if o.type == 'MESH' and L['end'] in o.vertex_groups: gi = o.vertex_groups[L['end']].index; mw = A(o.matrix_world); V_ += [mw[:3, :3] @ A(v.co) + mw[:3, 3] for v in o.data.vertices if any(g.group == gi and g.weight > .5 for g in v.groups)]
                V_ = A(V_) - s.h[L['end']]; L['V'] = V_[V_[:, 2] < np.percentile(V_[:, 2], 45)]
            a = s.h[L['ch'][0]]; e = s.h[L['end']] if L['end'] else s.t[L['ch'][-1]]; P = [s.h[b] for b in L['ch']] + [e]; d = (e - a) * (1, 1, 0); L.update(rest=e, len=sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1)), hip=a, ax=np.cross(unit(d), (0, 0, 1)) if np.linalg.norm(d) > .5 * abs(a[2] - e[2]) else A((1., 0, 0)), foot=np.linalg.norm(s.t[L['end']] - s.h[L['end']]) if L['end'] else 0)
    def depth(s, b): return 0 if s.pa[b] is None else 1 + s.depth(s.pa[b])
    def fk(s, R, loc):
        W, X = {}, {}
        for b in s.order:
            p = s.pa[b]
            if p is None: W[b] = R[b]; X[b] = s.h[b] + (loc if b == 'root' else 0)
            else: X[b] = X[p] + W[p] @ (s.h[b] - s.h[p]); W[b] = W[p] @ R[b]
        return W, X
    def target(s, L, k, t, f, kind):
        """where the ankle belongs, foot pitch, and how much it is planted"""
        T = L['rest'].copy(); pit = 0.; H_ = L['hip'][2]
        if kind == 'Walk':
            sp = s.n == 'Giant_Spider'; du = .62 if not (s.n in QUAD or sp) else .66; A_ = (.15 if s.n in QUAD else .21) * L['len'] * WK.get(s.n, 1.) if not sp else .34 * s.K; u = (t - L['ph']) % 1; li = (.14 if not sp else .10) * L['len']
            if u < du: T[1] += -A_ + 2 * A_ * u / du; pit = 24 * float(smooth(u / du, .74, 1.)) * (L['foot'] > 0) * (s.n != 'River_Crocodile')
            else: v = (u - du) / (1 - du); T[1] += A_ - 2 * A_ * float(smooth(v, 0, 1)); T[2] += li * sn(pi * v) ** .9; pit = (24 * (1 - v) ** 1.5 - 12 * sn(pi * min(1, v * 1.1)) * v) * (L['foot'] > 0) * (s.n != 'River_Crocodile')
            if L['V'] is not None: lo = lambda p: float(np.percentile(L['V'][:, 1] * sn(rad(p)) + L['V'][:, 2] * cs(rad(p)), 2)); T[2] += max(0., lo(0) - lo(pit))
            return T, pit, 1.
        w = 1.
        if s.n == 'Giant_Spider':
            if kind in ('Roar', 'Attack') and L['front']: w = 1 - (env(t, .06, .22, .82, .98) if kind == 'Roar' else env(t, .05, .22, .44, .52))
            if kind == 'Attack': m = env(t, .42, .52, .74, .96) * 1.1 * s.K; T[1] -= m; T[2] += .22 * s.K * (sn(pi * float(np.clip((t - .42) / .10, 0, 1))) + sn(pi * float(np.clip((t - .74) / .22, 0, 1))) * .6)
            if kind == 'Defeat': w = 1 - float(smooth(t, .02, .16))
            return T, 0., w
        if kind == 'Defeat': w = 1 - float(smooth(t, *((.40, .54) if s.n not in QUAD else (.10, .30))))
        if kind == 'Fly': w = 0.
        if kind == 'Attack':
            a, b, c_, d, st, both_ = STEP.get(s.n, (.44, .56, .78, .97, .55, False))
            if both_ or k == 'leg_L' or s.n in QUAD: q = env(t, a, b, c_, d); T[1] -= st * s.K * q; T[2] += (.10 if not both_ else JUMP.get(s.n, .1)) * L['len'] * (sn(pi * float(np.clip((t - a) / (b - a), 0, 1))) + .7 * sn(pi * float(np.clip((t - c_) / (d - c_), 0, 1))))
        return T, pit, w
    def solve(s, D, t, f, kind, mem, dz=0.):
        R = {b: Re(D.get(b, (0, 0, 0))) for b in s.order}; loc = A((D.get('root', (0,) * 6) + (0,) * 6)[3:6]) * s.K + (0, 0, dz); W, X = s.fk(R, loc); J = {}
        for k, L in s.legs.items():
            T, pit, w = s.target(L, k, t, f, kind)
            if w <= .001: continue
            ch, e = L['ch'], L['end']; end = lambda W_, X_, b=ch[-1]: X_[b] + W_[b] @ ((s.h[e] if e else s.t[b]) - s.h[b]); T = end(W, X) * (1 - w) + T * w; J[k] = (T, pit, w)
        # body comes down when a leg is too short
        dr = 0.
        for k, (T, pit, w) in J.items(): L = s.legs[k]; h = X[L['ch'][0]]; m = .985 * L['len']; q = m * m - (h[0] - T[0]) ** 2 - (h[1] - T[1]) ** 2; dr = max(dr, (h[2] - T[2] - math.sqrt(max(q, .01))) * w)
        if dr > 0: loc = loc - (0, 0, dr); W, X = s.fk(R, loc)
        for k, (T, pit, w) in J.items():
            L = s.legs[k]; ch, e = L['ch'], L['end']; pa = s.pa[ch[0]]; Wp, x0 = W[pa], X[ch[0]]; seg = [s.h[ch[i + 1]] - s.h[ch[i]] for i in range(len(ch) - 1)] + [(s.h[e] if e else s.t[ch[-1]]) - s.h[ch[-1]]]; m = len(ch) + 2
            def go(p):
                Q = Rx(math.degrees(np.linalg.norm(p[:3])), p[:3]) @ R[ch[0]] if np.linalg.norm(p[:3]) > 1e-9 else R[ch[0]]; o = [Q]; w_ = Wp @ Q; x = x0 + w_ @ seg[0]
                for i in range(1, len(ch)): q = Rx(math.degrees(p[2 + i]), L['ax']) @ R[ch[i]]; o.append(q); w_ = w_ @ q; x = x + w_ @ seg[i]
                return x, w_, o
            mu = A([.02, .05, .05] + [.02] * (len(ch) - 1)); p = mem.get(k, np.zeros(m)).copy()
            for it in range(9):
                x, w_, o = go(p); r = np.r_[(x - T) / L['len'], mu * p]; Jc = np.zeros((3 + m, m))
                for i in range(m): p2 = p.copy(); p2[i] += 1e-4; Jc[:3, i] = (go(p2)[0] - x) / L['len'] / 1e-4; Jc[3 + i, i] = mu[i]
                dp = np.linalg.lstsq(Jc, -r, rcond=None)[0]; nm = np.linalg.norm(dp); p += dp * min(1, .5 / (nm + 1e-9))
                if nm < 1e-4: break
            mem[k] = p; x, w_, o = go(p)
            for b, q in zip(ch, o): R[b] = q
            if e: G = Rx(pit); F_ = w_ @ R[e]; q0, q1 = Mx(F_.tolist()).to_quaternion(), Mx(G.tolist()).to_quaternion(); R[e] = w_.T @ A(q0.slerp(q1, w).to_matrix())
        return R, loc
WK = dict(Cave_Troll=.95, Stone_Titan=.9, Mutant_Brute=1.05, Werewolf=1.35, Pale_Stalker=1.1, River_Crocodile=1.5, Tyrant_Rex=1.1)
STEP = dict(Tyrant_Rex=(.36, .47, .84, .98, .6, False), Werewolf=(.33, .57, .72, .97, 1.5, True), Black_Dragon=(.36, .44, .80, .98, .45, False), River_Crocodile=(.35, .44, .84, .99, .8, False), Ancient_Hydra=(.12, .3, .8, .98, .2, False), Stone_Titan=(.44, .56, .76, .97, .3, False), Fire_Demon=(.24, .36, .76, .97, .45, False), Pale_Stalker=(.24, .36, .76, .97, .45, False)); JUMP = dict(Werewolf=.62)
def write(ao, n, k, frames, fn, F_, step=2, off=None):
    name = f'{n}_{k}'; ac = bpy.data.actions.get(name) or bpy.data.actions.new(name); ac.use_fake_user = True; ao.animation_data or ao.animation_data_create(); ao.animation_data.action = ac; P = [(pb, A(pb.bone.matrix_local.to_3x3())) for pb in ao.pose.bones]; mem = {}; last = {}
    for pb, _ in P: pb.rotation_mode = 'QUATERNION'
    miss = set(); fr = list(range(0, frames, step)) + [frames]; lp = k in ('Idle', 'Walk', 'Fly')
    if lp: F_.solve(fn(1 - step / frames), 1 - step / frames, frames, k, mem)
    for i, f in enumerate(fr):
        t = f / frames; D = fn(t % 1 if lp else t); miss |= {b for b in D if b not in ao.pose.bones}; R, loc = F_.solve(D, t % 1 if lp else t, frames, k, mem, 0. if off is None else off[i])
        for pb, B in P:
            r = Mx((B.T @ R[pb.name] @ B).tolist()).to_quaternion()
            if pb.name in last and r.dot(last[pb.name]) < 0: r.negate()
            last[pb.name] = r; pb.rotation_quaternion = r; pb.keyframe_insert('rotation_quaternion', frame=f + 1)
            if pb.name == 'root': pb.location = Vc((B.T @ loc).tolist()); pb.keyframe_insert('location', frame=f + 1)
    ao.animation_data.action = None; return miss, fr
fr0 = lambda f: list(range(0, f, 2)) + [f]
def sink(ao, n, k, fr, sc):
    use(ao, bpy.data.actions[f'{n}_{k}']); up = []
    for f in fr: sc.frame_set(f + 1); up.append(max(0., -.05 - low(sc, .4)))
    ao.animation_data.action = None; u = A(up); m = len(u); q = A([max(u[max(0, i - 2):i + 3]) for i in range(m)]); q = np.convolve(np.pad(q, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); q = np.maximum(q, u)
    if k in ('Idle', 'Walk'): q[-1] = q[0] = max(q[0], q[-1])
    else: q[0] = q[-1] = 0
    return q
MOVES = dict(rex=(rex, 'Tyrant_Rex'), dragon=(dragon, 'Black_Dragon'), croc=(croc, 'River_Crocodile'), hydra=(hydra, 'Ancient_Hydra'), spider=(spider, 'Giant_Spider'), serpent=(serpent, 'Giant_Serpent'))
HIT = dict(claws=lambda: openj(claws(1.)), slam=lambda: openj(slam(1., -52, -.30)), swing=lambda: openj(swing(1.)), pounce=lambda: pounce())
def two_legs(ao, attack='claws', goat=False, heavy=1., club=0.):
    b = [x.name for x in ao.data.bones]; return lambda c: giant(c, HIT[attack](), goat=goat, arm=18, amp=19, heavy=heavy, club=club, tails=sum(x.startswith('tail') for x in b), wings=int('wing_L1' in b), back=False, fr=(90, 46, 50))
def animate(ao, name, K, kind='two', **k):
    """writes every move of a monster on its bones. K = size of the monster (studs per sketch unit)"""
    sc = bpy.context.scene; sc.render.fps = 30; ao.animation_data or ao.animation_data_create(); ao.animation_data.action = None; [ao.animation_data.nla_tracks.remove(t) for t in list(ao.animation_data.nla_tracks)]; [bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
    fn, like = MOVES[kind] if kind in MOVES else (two_legs(ao, **k), 'Werewolf' if k.get('attack') == 'pounce' else 'Cave_Troll'); M = fn(Cr(ao, name)); F_ = Feet(ao, like, K); miss = set()
    for j, (f, g) in M.items():
        ms, fr = write(ao, name, j, f, g, F_); miss |= ms
        if j not in ('Defeat', 'Fly'):
            q = sink(ao, name, j, fr, sc)
            if q.max() > .03: write(ao, name, j, f, g, F_, off=q)
    f, g = M['Defeat']; use(ao, bpy.data.actions[name + '_Defeat']); lw = []; a0, a1 = (.40, .52) if like not in QUAD + ('Giant_Spider',) else (.04, .20)
    for x in fr0(f): sc.frame_set(x + 1); lw.append(low(sc, .5))
    ao.animation_data.action = None; T_ = A(fr0(f)) / f; w = smooth(T_, a0, a1); u = A(lw); u = np.where(u < 0, u, u * (T_ > a0)); q = np.convolve(np.pad(-u, 1, 'edge'), [.25, .5, .25], 'valid') * w + np.maximum(-u, 0) * (1 - w); write(ao, name, 'Defeat', f, g, F_, off=q + .02 * K * np.exp(-((T_ - .76) / .025) ** 2))
    for pb in ao.pose.bones: pb.matrix_basis = Mx()
    return list(M)
