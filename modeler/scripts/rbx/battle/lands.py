"""lands.py: big natural land for battle scenes (mountains, volcano, dunes, canyon, ice peaks) with water-worn shapes and one painted picture each,
and dress(b, 'snow') which lays soft snow, sand or ash on top of any finished piece. Looks: green, snow, ice, fire, desert"""
import math, os, random
import numpy as np, cv2
from scipy import ndimage as nd
from ancient_world import ready, PIECES, Clay, bush
from base import *
import bk, tex
bk.SIZE['land'] = 1
C3 = lambda s: A([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def cloud(n, beta, seed): return tex.noise(n, beta, seed)
def ridged(n, seed, f0=3, det=6, sharp=1.0):
    """mountain ridges: several layers of folded noise"""
    q = np.random.default_rng(seed); z = np.zeros((n, n), 'f8'); w = 1.; a = 1.; tot = 0; f = f0
    for i in range(det):
        k = int(f) + 3; g = q.uniform(-1, 1, (k, k)); y, x = np.mgrid[0:n, 0:n] / n * f + q.uniform(0, 1.5, (2, 1, 1)); m = 1 - np.abs(nd.map_coordinates(g, [y % (k - 1), x % (k - 1)], order=3, mode='reflect')) * 1.55; m = np.clip(m, 0, 1) ** (1.6 * sharp); z += a * m * w; tot += a; w = np.clip(m * 1.5, .15, 1); a *= .5; f *= 2
    return z / tot
def erode(Z, drops=60000, steps=56, seed=1, k=1.0):
    """rain runs down and cuts valleys. Gives the new heights and where the water ran"""
    n = len(Z); Z = Z.astype('f8').copy() * n * .32; q = np.random.default_rng(seed); W = np.zeros((n, n)); B = 2500
    for _ in range(max(1, drops // B)):
        p = q.uniform(1, n - 2.01, (B, 2)); d = np.zeros((B, 2)); v = np.ones(B); w = np.ones(B); s = np.zeros(B); on = np.ones(B, bool); D = np.zeros((n, n))
        for _ in range(steps):
            i = p.astype(int); f = p - i; a, b, c, e = Z[i[:, 0], i[:, 1]], Z[i[:, 0], i[:, 1] + 1], Z[i[:, 0] + 1, i[:, 1]], Z[i[:, 0] + 1, i[:, 1] + 1]; gy = (c - a) * (1 - f[:, 1]) + (e - b) * f[:, 1]; gx = (b - a) * (1 - f[:, 0]) + (e - c) * f[:, 0]; h = (a * (1 - f[:, 1]) + b * f[:, 1]) * (1 - f[:, 0]) + (c * (1 - f[:, 1]) + e * f[:, 1]) * f[:, 0]
            d = d * .08 - np.stack([gy, gx], 1) * .92; l = np.linalg.norm(d, axis=1) + 1e-9; d /= l[:, None]; p2 = p + d * on[:, None]; ok = (p2 > 1).all(1) & (p2 < n - 2.01).all(1); on &= ok; p2 = np.where(ok[:, None], p2, p); j = p2.astype(int); g = p2 - j
            h2 = (Z[j[:, 0], j[:, 1]] * (1 - g[:, 1]) + Z[j[:, 0], j[:, 1] + 1] * g[:, 1]) * (1 - g[:, 0]) + (Z[j[:, 0] + 1, j[:, 1]] * (1 - g[:, 1]) + Z[j[:, 0] + 1, j[:, 1] + 1] * g[:, 1]) * g[:, 0]; dh = h2 - h; cap = np.maximum(-dh, .01) * v * w * 4; up = (dh > 0) | (s > cap); put = np.where(up, np.where(dh > 0, np.minimum(dh, s), (s - cap) * .25), -np.minimum((cap - s) * .22 * k, np.maximum(-dh, 0) * .6)) * on; s -= put
            for oy in (0, 1):
                for ox in (0, 1): np.add.at(D, (i[:, 0] + oy, i[:, 1] + ox), put * np.abs(1 - oy - f[:, 0]) * np.abs(1 - ox - f[:, 1]))
            np.add.at(W, (i[:, 0], i[:, 1]), w * on); v = np.sqrt(np.maximum(v * v - dh * 4, .05)); v = np.minimum(v, 4); w *= .985; p = p2
        Z += np.clip(nd.gaussian_filter(D, 1.7), -.35, .35)
    Z = nd.gaussian_filter(nd.median_filter(Z, 3), .75); return Z / (n * .32), nd.gaussian_filter(np.log1p(W), .8)
def shape(kind, n=384, seed=1):
    """heights 0 .. 1 on a square, 0 at the border; also lava/water lines"""
    g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g, g); an = np.arctan2(Y, X); r = np.hypot(X, Y) * (1 + .12 * np.sin(3 * an + seed) + .07 * np.sin(5 * an + 2 * seed)); edge = 1 - sm(.72, .99, r); q = np.random.default_rng(seed)
    if kind == 'sharp': p2 = [np.hypot(X - .42 * math.cos(seed * 2.3 + i * 2.2), Y - .36 * math.sin(seed * 2.3 + i * 2.2)) for i in range(3)]; Z = np.maximum.reduce([np.clip(1 - r * 1.06, 0, 1) ** 1.05, *[(.72 - .1 * i) * np.clip(1 - p / .56, 0, 1) for i, p in enumerate(p2)]]); Z = Z * (.52 + .85 * ridged(n, seed)) + .06 * ridged(n, seed + 4, 7, 4) * edge
    elif kind == 'wide': Z = np.clip(1 - (np.abs(Y) * 1.25) ** 1.25, 0, 1) * np.clip(1.08 - np.abs(X) ** 2.2, 0, 1) * edge; Z = Z * (.30 + 1.0 * ridged(n, seed, 4))
    elif kind == 'low': Z = np.clip(1 - r, 0, 1) ** .8 * (.45 + .60 * ridged(n, seed, 3, 5, .7)) + .05 * cloud(n, 3, seed) * edge
    elif kind == 'volcano': Z = np.clip(1 - r, 0, 1) ** 1.55 * 1.25; Z = Z * (.80 + .34 * ridged(n, seed, 4)); rim = .17; Z = np.where(r < rim * 1.7, Z, Z); top = np.median(Z[np.abs(r - rim) < .02]); Z = np.minimum(Z, top * (1 + .10 * cloud(n, 2.6, seed + 2))); Z = Z - top * .34 * (1 - sm(rim * .45, rim * 1.05, r))
    elif kind == 'mesa':
        f = .5 + .5 * cloud(n, 2.9, seed); Z = (1 - r) * 1.15 + (f - .5) * 1.25; z = np.zeros_like(Z)
        for t, a in ((.12, .10), (.27, .30), (.42, .26), (.62, .34)): z += a * sm(t, t + .05, Z + .03 * cloud(n, 2.6, seed + 3)) + a * .12 * sm(t - .12, t, Z)
        Z = z * edge + .015 * cloud(n, 2.2, seed + 5) * edge
    elif kind == 'dunes':
        w = X * 1.5 + .34 * cloud(n, 3.6, seed) + .22 * Y; k = (w * 1.7) % 1; Z = np.where(k < .74, sm(0, .74, k) ** 1.1, 1 - ((k - .74) / .26)) ; Z = nd.gaussian_filter(Z, 2.4) * (.62 + .38 * cloud(n, 3.8, seed + 2)) * edge
    W = np.zeros((n, n))
    if kind in ('sharp', 'wide', 'low', 'volcano'): Z = Z / Z.max(); Z, W = erode(Z, {'sharp': 90000, 'wide': 90000, 'low': 60000, 'volcano': 60000}[kind], seed=seed, k={'volcano': .7}.get(kind, 1))
    elif kind == 'mesa': Z, W = erode(Z / Z.max(), 7500, 24, seed, .2)
    Z = Z * (1 - sm(.70, .99, np.hypot(X, Y))); return Z / Z.max(), W / (W.max() + 1e-9)
LOOK = dict(    # rock dark, rock light, layer colour, flat ground, second flat, top
    green=('#5d5a57', '#99938a', '#7b7469', '#4f8a33', '#6fa544', '#f4f8ff'), snow=('#4a4f5b', '#868d9b', '#666d7b', '#eef4fc', '#dfeaf8', '#ffffff'), ice=('#4f9cc9', '#b9e4f6', '#76bfe2', '#e9f7ff', '#d3eefb', '#ffffff'),
    fire=('#211c1f', '#4a4043', '#352c30', '#2c2528', '#3b3033', '#57494a'), dune=('#cf9a5c', '#e6bd82', '#dcae70', '#e3bd7d', '#ecca90', '#efcf98'), desert=('#a8582f', '#e0a566', '#c47a42', '#e3bd7d', '#ecca90', '#efcf98'))
def paint(name, Z, W, H, S, look, seed=1, lava=None, res=1536):
    """one picture for the whole land: rock on steep places, grass, snow or sand on flat places, dark valleys"""
    n = len(Z); up = lambda a, o=cv2.INTER_CUBIC: cv2.resize(a.astype('f4'), (res, res), interpolation=o); z = up(Z) * H; d = cloud(res, 1.7, seed + 1) * .5 + cloud(res, 1.1, seed + 2) * .22; fine = cloud(res, 2.2, seed + 3); big = cloud(res, 3.0, seed + 4); st = S / res; gy, gx = np.gradient(nd.gaussian_filter(z, 1.0), st); slope = np.hypot(gx, gy)
    rd, rl, ly, f1, f2, tp = map(C3, LOOK[look]); lay = .5 + .5 * np.sin(z * 1.9 + 3.0 * big + fine * .8) if look in ('desert', 'dune') else .5 + .5 * np.interp(z + 7 * big + 2.5 * fine, np.arange(-40, 240) * 1.7, np.random.default_rng(seed + 9).normal(size=280) * .8); t = np.clip(.45 + .55 * d + .25 * fine, 0, 1)[..., None]; col = rd * (1 - t) + rl * t; lk = (.55 if look == 'desert' else .30) * sm(.35, .8, lay)[..., None]; col = col * (1 - lk) + ly * lk; w = up(W)
    m = 1 - sm(*{'green': (.55, .95), 'snow': (1.15, 1.9), 'ice': (.8, 1.5), 'fire': (.45, .9), 'desert': (.55, .95), 'dune': (.5, .9)}[look], slope + .22 * d + .12 * big); ft = np.clip(.5 + .5 * fine + .3 * d, 0, 1)[..., None]; flat = f1 * (1 - ft) + f2 * ft; m = m[..., None]
    if look == 'green': line = sm(.50, .74, z / H + .10 * big + .05 * fine)[..., None]; m = m * (1 - line); top = (1 - sm(1.1, 1.9, slope + .25 * d))[..., None] * sm(.58, .72, z / H + .08 * big)[..., None]
    else: top = 0 * m
    col = col * (1 - m) + flat * m; col = col * (1 - top) + tp * top
    cav = np.clip((z - nd.gaussian_filter(z, 14)) / (S * .012), -1, 1); c2 = np.clip((z - nd.gaussian_filter(z, 4)) / (S * .004), -1, 1); k = 1 + .22 * cav + .14 * c2 - .10 * w; k = 1 + (k - 1) * (.55 if look in ('snow', 'ice') else 1); col = col * k[..., None]; low = np.clip(-cav, 0, 1)[..., None] * m
    if look in ('snow', 'ice'): col = col * (1 - .25 * low) + C3('#8fb6e6') * .25 * low
    if look == 'fire': ash = sm(.2, .9, big + .4 * fine)[..., None] * m * .35; col = col * (1 - ash) + C3('#6b5f5e') * ash
    if lava is not None: L = nd.gaussian_filter(up(lava), 1.2); hot = np.clip(nd.gaussian_filter(L, 12) * 1.7 + nd.gaussian_filter(L, 34) * .8, 0, 1)[..., None]; col = col * (1 - hot * .75) + C3('#c23a0c') * hot * .75; L = L[..., None]; col = col * (1 - L) + C3('#ff8a1c') * L
    hh = .35 * d + .20 * cloud(res, .8, seed + 7) + .3 * lay * (1 - m[..., 0]); tex.save(name, col, hh * (1 - .75 * np.maximum(m, top)[..., 0]), 3.2, {'ice': .30, 'snow': .75, 'fire': .8}.get(look, .92))
def strata(name='strata', cols=('#b5562f', '#cf7a45', '#e2a468', '#c4683a', '#edbd84', '#a94c2a', '#d98d55'), seed=700):
    """canyon wall: rock layers with worn edges"""
    N, J, I = tex.N, tex.J, tex.I; q = np.random.default_rng(seed); wob = 16 * tex.noise(N, 3.2, seed, 1, 1) + 4 * tex.noise(N, 2.0, seed + 1); y = (I + wob) % N; ed = np.sort(q.uniform(0, N, 17)); ed = np.append(ed, ed[0] + N); k = np.searchsorted(ed, np.where(y < ed[0], y + N, y)) - 1; lo, hi = ed[k], ed[k + 1]; t = (np.where(y < ed[0], y + N, y) - lo) / (hi - lo); ci = q.integers(0, len(cols), 17); dp = q.uniform(.2, 1, 17)
    f, g, v = tex.noise(N, 2.1, seed + 2), tex.noise(N, 1.2, seed + 3), tex.noise(N, 2.0, seed + 4, .25, 1.6); pal = A([C3(c) for c in cols]); col = pal[ci[k]] * (1 + .10 * f + .07 * g + .10 * v)[..., None]; e = np.minimum(t, 1 - t) * (hi - lo); h = dp[k] * tex.ss(0, 9, e) + .22 * f + .12 * v; col *= (.66 + .34 * tex.ss(0, 10, (1 - t) * (hi - lo)))[..., None] * (1 + .10 * tex.ss(12, 0, t * (hi - lo)))[..., None]; tex.save(name, col, nd.gaussian_filter(h, 1.2, mode='wrap'), 7, .9)
tex.ALL['strata'] = strata; bk.SIZE['strata'] = 34
tex.ALL['strata_grey'] = lambda: strata('strata_grey', ('#7b7a7d', '#8d8b8c', '#6d6c72', '#9a9794', '#77757a', '#858388'), 720)
tex.ALL['strata_dark'] = lambda: strata('strata_dark', ('#38323a', '#453d42', '#2f2a31', '#4d4448', '#3b3439'), 740)
def cut(P, F, v, t=.5):
    """the part of triangles where v > t, with smooth edges"""
    out, idx, key = list(P), [], {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in key: s = (t - v[a]) / (v[b] - v[a]); key[k] = len(out); out.append(P[a] + (P[b] - P[a]) * s)
        return key[k]
    for f in F:
        g = [v[i] > t for i in f]
        if all(g): idx.append(tuple(f)); continue
        if not any(g): continue
        poly = []
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            if g[i]: poly.append(a)
            if g[i] != g[(i + 1) % 3]: poly.append(mid(a, b))
        idx.append(tuple(poly))
    u = sorted({i for f in idx for i in f}); m = {q: i for i, q in enumerate(u)}; return A([out[i] for i in u]).reshape(-1, 3), [tuple(m[i] for i in f) for f in idx]
def flow(Z, p, seed=1, steps=900):
    """lava runs down from a point"""
    n = len(Z); G = nd.gaussian_filter(Z, 2.2); gy, gx = np.gradient(G); q = np.random.default_rng(seed); p = A(p, float); d = A([0., 0.]); P = [p.copy()]
    for i in range(steps):
        j = p.astype(int)
        if not (3 < j[0] < n - 4 and 3 < j[1] < n - 4) or Z[j[0], j[1]] < .012: break
        s = A([gy[j[0], j[1]], gx[j[0], j[1]]]); s = -s / (np.linalg.norm(s) + 1e-9); d = d * .72 + s * .28 + q.normal(0, .03, 2); d /= np.linalg.norm(d) + 1e-9; p = p + d; P.append(p.copy())
    return A(P)
def land(b, name, kind, look, S, H, seed=1, n=165, sq=1.0):
    """S = width in studs, H = height"""
    Z, W = shape(kind, seed=seed); N0 = len(Z); lava = None
    if look == 'fire':
        lava = np.zeros((N0, N0), 'f4'); g = np.linspace(-1, 1, N0); X, Y = np.meshgrid(g, g); c = N0 / 2
        if kind == 'volcano': lava = np.where(np.hypot(X, Y) < .105 + .010 * np.sin(6 * np.arctan2(Y, X)), 1., 0).astype('f4'); starts = [(c + math.sin(a) * N0 * .105, c + math.cos(a) * N0 * .105) for a in (-1.35, -2.25, .6, 2.3)]; low = np.median(Z[np.hypot(X, Y) < .09]); Z = np.where(np.hypot(X, Y) < .115, np.maximum(low, np.minimum(Z, low * 1.02)), Z)
        else: starts = [tuple(A(np.unravel_index(np.argsort(np.where(np.abs(np.hypot(X, Y) - .28) < .1, Z, 0).ravel())[-1 - i * 700], Z.shape), float)) for i in range(3)]
        for i, s in enumerate(starts):
            P = flow(Z, s, seed + i)
            for j in range(len(P) - 1): u = j / max(1, len(P) - 1); cv2.line(lava, tuple(int(v * 16) for v in P[j][::-1]), tuple(int(v * 16) for v in P[j + 1][::-1]), 1., int(3 + 3.5 * u + 1.2 * math.sin(j * .11 + i)), cv2.LINE_AA, 4)
        Z = Z - .010 * nd.gaussian_filter(lava, 1.5)
    nm = f'land_{name}'.lower()
    if not os.path.exists(f'{tex.D}/{nm}_rough.jpg'): paint(nm, Z, W, H, S, look, seed, lava)
    tex.ALL.setdefault(nm, lambda: None); g = np.linspace(0, N0 - 1, n); z = nd.map_coordinates(nd.gaussian_filter(Z, N0 / n * .62), np.meshgrid(g, g, indexing='ij'), order=1) * H; u = np.linspace(0, 1, n); U, V = np.meshgrid(u, u); P = np.stack([(U - .5) * S, (V - .5) * S * sq, z - .25], -1); gy, gx = np.gradient(z, S / (n - 1)); Nn = np.stack([-gx, -gy / sq, np.ones_like(z)], -1); Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True); UV = np.stack([U, 1 - V], -1)
    i, j = np.mgrid[0:n - 1, 0:n - 1]; q = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1).reshape(-1, 4); zz = z.ravel()[q]; q = q[zz.max(1) > .30]; flip = np.abs(z.ravel()[q[:, 0]] - z.ravel()[q[:, 2]]) > np.abs(z.ravel()[q[:, 1]] - z.ravel()[q[:, 3]]); F = np.vstack([np.where(flip[:, None], q[:, [0, 1, 3]], q[:, [0, 1, 2]]), np.where(flip[:, None], q[:, [1, 2, 3]], q[:, [0, 2, 3]])])
    if kind == 'mesa':
        Q = P.reshape(-1, 3); e = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); st = np.abs(e[:, 2]) < .62 * np.linalg.norm(e, axis=1); G = F[st]; F = F[~st]; u, iv = np.unique(G, return_inverse=True); b.add('strata', Q[u], [tuple(map(int, f)) for f in iv.reshape(-1, 3)], Nn.reshape(-1, 3)[u])
    use, inv = np.unique(F, return_inverse=True); b.add(nm, P.reshape(-1, 3)[use], [tuple(map(int, f)) for f in inv.reshape(-1, 3)], Nn.reshape(-1, 3)[use], UV.reshape(-1, 2)[use])
    if lava is not None:
        lv = nd.map_coordinates(nd.gaussian_filter(lava, 1.0), np.meshgrid(g, g, indexing='ij'), order=1).ravel(); f = F[lv[F].max(1) > .4]
        if len(f): Q, G = cut(P.reshape(-1, 3) + (0, 0, S * .0022), [tuple(map(int, t)) for t in f], lv, .42); b.add('neon:#ff6a00', Q, G, A([[0, 0, 1.]] * len(Q)))
    return Z
# ---------------------------------------------------------------- a soft layer on top of anything
def dress(b, what='snow', depth=.55, steep=.62, cell=None, ground=False):
    """lays snow, sand or ash on every place of the piece that looks up. Call it last"""
    mat = {'snow': 'snowy', 'sand': 'sandy_desert' if 'sandy_desert' in bk.ALLM() else 'sandy', 'ash': 'asphalt'}.get(what, what); T, Tn = [], []
    for (pt, gr), g in b.g.items():
        P, Nn = np.vstack(g[0]), np.vstack(g[2])
        if gr.startswith(('Neon', 'Glow')): continue
        for f in g[1]:
            for i in range(1, len(f) - 1): T.append((P[f[0]], P[f[i]], P[f[i + 1]]))
    T = A(T); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); e = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(e, axis=1) + 1e-12; nz = np.abs(e[:, 2]) / ar; c = cell or max(.34, math.sqrt((hi[0] - lo[0]) * (hi[1] - lo[1]) / 15000)); nx, ny = int((hi[0] - lo[0]) / c) + 5, int((hi[1] - lo[1]) / c) + 5; o = lo[:2] - 2 * c; Z = np.full((ny, nx), -1e6); S = np.zeros((ny, nx))
    for t, s, a in zip(T, nz, ar):
        if s < .03: continue
        q = (t[:, :2] - o) / c; x0, y0 = np.ceil(q.min(0) - 1e-6).astype(int); x1, y1 = np.floor(q.max(0) + 1e-6).astype(int)
        if x1 < x0 or y1 < y0: continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        u = ((q[1, 1] - q[2, 1]) * (xx - q[2, 0]) + (q[2, 0] - q[1, 0]) * (yy - q[2, 1])) / d; v = ((q[2, 1] - q[0, 1]) * (xx - q[2, 0]) + (q[0, 0] - q[2, 0]) * (yy - q[2, 1])) / d; w = 1 - u - v; ok = (u > -.02) & (v > -.02) & (w > -.02); z = u * t[0, 2] + v * t[1, 2] + w * t[2, 2]; A0 = Z[yy, xx]; k = ok & (z > A0); Z[yy[k], xx[k]] = z[k]; S[yy[k], xx[k]] = s
    good = (S > steep) & (Z > (-1 if ground else lo[2] + .5)); jump = np.zeros_like(good)
    for ax in (0, 1):
        for s in (-1, 1): jump |= np.abs(np.roll(Z, s, ax) - Z) > c * 1.75 + .16
    good &= ~nd.binary_opening(jump, iterations=1) if False else good; lab = np.zeros_like(Z, int); inside = good & ~jump; dist = nd.distance_transform_edt(inside) * c; zs = np.where(good, Z, 0); w = nd.gaussian_filter(good.astype(float), 1.1) + 1e-9; soft = nd.gaussian_filter(zs, 1.1) / w; soft = np.where(np.abs(soft - Z) < .5, soft, Z); r = np.random.default_rng(3); bump = nd.gaussian_filter(r.normal(size=Z.shape), 2.4); bump /= np.abs(bump).max() + 1e-9
    big = nd.binary_dilation(nd.binary_opening(inside, np.ones((2, 2))), iterations=2) & good; th = depth * np.sqrt(np.clip(dist / (depth * 2.0), 0, 1)) * (1 + .35 * bump); H = np.where(dist > 0, soft + th, Z - .03) + .012; gy, gx = np.gradient(np.where(good, H, soft), c); V = np.stack([o[0] + np.arange(nx)[None].repeat(ny, 0) * c, o[1] + np.arange(ny)[:, None].repeat(nx, 1) * c, H], -1); Nn = np.stack([-gx, -gy, np.ones_like(H)], -1); Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
    i, j = np.mgrid[0:ny - 1, 0:nx - 1]; q = np.stack([i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j], -1).reshape(-1, 4); ok = big.ravel()[q].all(1); zz = H.ravel()[q]; ok &= np.ptp(zz, axis=1) < c * 2.2 + depth; q = q[ok]
    if not len(q): return 0
    use, inv = np.unique(q, return_inverse=True); M = b.M; b.M = [np.eye(4)]; W = b.warp; b.__dict__['warp'] = None; b.add(mat, V.reshape(-1, 3)[use], [tuple(map(int, f)) for f in inv.reshape(-1, 4)], Nn.reshape(-1, 3)[use]); b.M = M; b.__dict__.pop('warp', None) if W is None else b.__dict__.__setitem__('warp', W); return len(q) * 2
def ice_spikes(b, x0, x1, y, z, n=9, L=1.6, mat='gem:ice', seed=1):
    r = random.Random(seed)
    for i in range(n): x = x0 + (x1 - x0) * (i + r.uniform(.1, .9)) / n; l = L * r.uniform(.35, 1); b.tube([(x, y, z + .1), (x + r.uniform(-.03, .03), y, z - l * .6), (x, y, z - l)], [.13 * l ** .5, .07 * l ** .5, .004], mat, 6)
SIZES = dict(Mountain_Sharp=('sharp', 230, 128, 3, .8), Mountain_Wide=('wide', 310, 96, 8, .62), Mountain_Low=('low', 190, 58, 13, .72))
def _m(nm):
    kind, S, H, sd, sq = SIZES[nm]
    def f(b, look='green'): land(b, f'{nm}_{look}', kind, look, S, H, sd, sq=sq)
    f.__name__ = nm; f.__doc__ = 'looks: ' + ' '.join(LOOK); return ready(view=(-20, 9))(f)
Mountain_Sharp, Mountain_Wide, Mountain_Low = map(_m, SIZES)
@ready(view=(-20, 16))
def Volcano(b): land(b, 'Volcano', 'volcano', 'fire', 260, 112, 5); b.light(0, 0, 90, 5, 120, (1, .45, .12))
@ready(view=(-22, 14))
def Canyon_Mesa(b): land(b, 'Canyon_Mesa', 'mesa', 'desert', 200, 58, 6, 170)
@ready(view=(-20, 14))
def Sand_Dunes(b): land(b, 'Sand_Dunes', 'dunes', 'dune', 200, 17, 9, 120)
