"""From painted panels to files: Roblox template (585 x 559) and textures for the blocky boy and girl."""
import os, sys, math
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wear import PPU, Panel, rgb

import nob; HERE = nob.CACHE + '/char/'


class Wear:
    """one piece of clothing: panels T (torso), A (left sleeve), L (left leg). B = own right sleeve or leg, else mirrored"""
    def __init__(s, kind, seed=1):
        s.kind, s.T, s.skirt = kind, Panel(6, seed=seed), None; s.X = Panel(4, seed=seed + 50); s.Y = None; s.X3 = None; s.lab = []; s.late = None; s.sole = (30, 28, 34); s.light = {}
    A = L = property(lambda s: s.X)
    def flipped(s, X):
        import copy
        q = copy.copy(X)
        for n in ('c', 'a', 'z', 'sh', 'sp', 'gl'): setattr(q, n, getattr(X, n)[:, ::-1])
        return q
    def fork(s):
        """keep the leg without the painted skirt, for the body with the real 3D skirt"""
        import copy
        s.X3 = copy.deepcopy(s.X)
    def label(s, txt, u, v, size, col, **k):
        """letters on the arm or leg, readable on both sides"""
        s.lab.append((txt, u, v, size, col, k))
    def done(s):
        """finished pictures: torso, left, right"""
        if s.late: s.fork(); s.late(s.X)
        if s.lab:
            import copy
            s.Y = s.flipped(s.X)
            for n in ('c', 'z', 'sh', 'sp', 'gl', 'a'): setattr(s.Y, n, getattr(s.Y, n).copy())
            for x, u, v, z, c, k in s.lab: s.Y.text(x, -u, v, z, c, **k); s.X.text(x, u, v, z, c, **k)
        d = dict(kind=s.kind, T=s.T.render(**s.light), Lf=s.X.render(**s.light), Rt=(s.Y or s.flipped(s.X)).render(**s.light), sole=s.sole, skirt=s.skirt)
        if s.X3 is not None: d.update(Lf3=s.X3.render(**s.light), Rt3=s.flipped(s.X3).render(**s.light))
        return d


def pre(a): return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
def post(a): return np.dstack([np.where(a[..., 3:] > 1e-3, a[..., :3] / np.maximum(a[..., 3:], 1e-3), 0), a[..., 3]])


def strip(a, u0, u1, w):
    """part of a panel between two places around the block (may cross the back seam)"""
    n = a.shape[1]; i = np.arange(int(round((u0 + w / 2) * PPU)), int(round((u1 + w / 2) * PPU))) % n; return a[:, i]


def topcap(a, w, bw, bd, n=128):
    """top of a block: the cloth runs on over the edge"""
    X, Y = np.meshgrid((np.arange(int(n * bw)) + .5) / n - bw / 2, (np.arange(int(n * bd)) + .5) / n - bd / 2); return samp(a, *cap_uv(X, -Y, bw, bd), w)


def cap_uv(X, Y, bw, bd):
    """X right, Y to the back; returns place on the side cloth"""
    dx, dy = bw / 2 - np.abs(X), bd / 2 - np.abs(Y); fb = dy < dx; fr = Y < 0; u = np.where(fb, np.where(fr, X, bw + bd - X), np.where(X > 0, bw / 2 + bd / 2 + Y, -(bw / 2 + bd / 2 + Y))); return u, np.minimum(dx, dy) * (.9 if bw < 1.5 else .34) + .01


def samp(a, U, V, w, h=2.0):
    """soft read of a premultiplied panel"""
    H, W = a.shape[:2]; x = (((U + w / 2) / w) % 1) * W - .5; y = np.clip(V / h, 0, 1) * H - .5; q = np.concatenate([a[:, -2:], a, a[:, :2]], 1).astype('f'); return cv2.remap(q, (x + 2).astype('f'), y.astype('f'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def template(d):
    """585 x 559 Roblox picture"""
    im = np.zeros((559, 585, 4), 'f'); sz = lambda a, w, h: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    def put(a, x, y, w, h, m=1): im[y - m:y + h + m, x - m:x + w + m] = np.pad(sz(a, w, h), ((m, m), (m, m), (0, 0)), 'edge')
    T, A, B = pre(d['T']), pre(d['Lf']), pre(d['Rt'])
    for x, u0, u1, w in ((165, -2, -1, 64), (231, -1, 1, 128), (361, 1, 2, 64), (427, 2, 4, 128)): put(strip(T, u0, u1, 6), x, 74, w, 128)
    put(topcap(T, 6, 2, 1), 231, 8, 128, 64); put(np.tile(np.array([*(rgb(d['skirt']['band']) * .5), 1], 'f') if d.get('skirt') else T[-3, T.shape[1] // 2], (64, 128, 1)) if d['kind'] == 'pants' else strip(T, -1, 1, 6)[-24:-2], 231, 204, 128, 64)
    for a, x0, order, xu in ((B, 19, ((.5, 1.5), (1.5, 2.5), (-1.5, -.5), (-.5, .5)), 217), (A, 308, ((-.5, .5), (.5, 1.5), (1.5, 2.5), (-1.5, -.5)), 308)):
        for i, (u0, u1) in enumerate(order): put(strip(a, u0, u1, 4), x0 + 66 * i, 355, 64, 128)
        put(topcap(a, 4, 1, 1), xu, 289, 64, 64)
        if d['kind'] == 'pants': s = np.ones((64, 64, 4), 'f'); s[..., :3] = np.array(d['sole']) / 255; s[::8, :, :3] *= .75; put(s, xu, 485, 64, 64)
        else: put(a[-30:-2, :PPU], xu, 485, 64, 64)
    return Image.fromarray((np.clip(post(im), 0, 1) * 255 + .5).astype('uint8'), 'RGBA')


# --- the user's own blocky characters ---------------------------------------
_R = {}
def body_map(sex, outfit, size=2048):
    """which cloth place belongs to every texture pixel (calculated once, then stored)"""
    k = (sex, outfit, size)
    if k in _R: return _R[k]
    p = f'{HERE}cache/{sex}_{outfit}_{size}.npz'
    if not os.path.exists(p):
        import blocks as K, build as W; D = {'Boy': K.BOY, 'Girl': K.GIRL}[sex]; B, J = body(D, outfit); kk, pos = K.pack(B); P, N, G, names = W.raster(B, pos, kk, size); os.makedirs(HERE + 'cache', exist_ok=True); np.savez(p + f'.{os.getpid()}.npz', P=P.astype('f'), N=N.astype('f'), G=G, names=names); os.replace(p + f'.{os.getpid()}.npz', p)
    z = np.load(p); _R[k] = {q: z[q] for q in z.files}; return _R[k]


# --- the 3D skirt: sits around the block hips, so no corner of the shirt comes through ---
SK = dict(z=(.215, .115, .10, -.02, -.18, -.45, -.76), a=(.876, .886, .872, .893, .935, 1.02, 1.115), b=(.486, .492, .480, .498, .520, .610, .705), g=(0, 0, .2, .35, .5, .8, 1.0))
def ring01(n=2400, asp=.55, r=.10):
    """soft-cornered rectangle, even steps, from the middle of the front to the viewer's right"""
    P = [(0, -asp)] + [(1 - r + r * math.cos(q), -asp + r + r * math.sin(q)) for q in np.linspace(-math.pi / 2, 0, 24)] + [(1 - r + r * math.cos(q), asp - r + r * math.sin(q)) for q in np.linspace(0, math.pi / 2, 24)]; P += [(-x, y) for x, y in P[::-1]]; P = np.array(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n + 1); return np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]) / asp]
def skirt_t(X, Y, Z):
    """place around the skirt 0..1 and down 0..1"""
    z = np.array(SK['z'])[::-1]; a, b = np.interp(Z, z, SK['a'][::-1]), np.interp(Z, z, SK['b'][::-1]); R = ring01(); an = np.unwrap(np.arctan2(R[:, 1], R[:, 0])); q = (np.arctan2(Y / b, X / a) - an[0]) % (2 * np.pi); return np.interp(q, an - an[0], np.linspace(0, 1, len(R))), np.clip((SK['z'][0] - Z) / (SK['z'][0] - SK['z'][-1]), 0, 1)
def pleated(B, pleats=15, th=.018):
    n = pleats * 4; R = ring01(n)[:-1]; m = len(SK['z']); H = SK['z'][0] - SK['z'][-1]; I = B.island(5.2, H * 1.12, 1.0); J = B.island(5.2, H, .30); V = {}; F = []; per = 5.2
    for i in range(n):
        d = R[(i + 1) % n] - R[i - 1]; d = np.array([d[1], -d[0]]) * (.55, 1); d /= np.linalg.norm(d); fold = (-.004, .070, .058, -.020)[i % 4]
        for k in range(m): q = R[i] * (SK['a'][k], SK['b'][k]) + d * fold * SK['g'][k]; V['o', i, k] = np.array([*q, SK['z'][k]]); V['i', i, k] = np.array([*(q - d * th), SK['z'][k]])
    for i in range(n):
        j = (i + 1) % n; u0, u1 = i / n * per, (i + 1) / n * per; W = lambda k: SK['z'][k] - SK['z'][-1]
        for k in range(m - 1): F.append((['o', i, k + 1], ['o', j, k + 1], ['o', j, k], ['o', i, k], [(u0, W(k + 1)), (u1, W(k + 1)), (u1, W(k)), (u0, W(k))], I)); F.append((['i', i, k], ['i', j, k], ['i', j, k + 1], ['i', i, k + 1], [(u0, W(k)), (u1, W(k)), (u1, W(k + 1)), (u0, W(k + 1))], J))
        F.append((['i', i, m - 1], ['i', j, m - 1], ['o', j, m - 1], ['o', i, m - 1], [(u0, 0), (u1, 0), (u1, .02), (u0, .02)], J)); F.append((['o', i, 0], ['o', j, 0], ['i', j, 0], ['i', i, 0], [(u0, H), (u1, H), (u1, H - .02), (u0, H - .02)], J))
    N = {}
    for *ids, uv, I_ in F:
        p = [V[tuple(q)] for q in ids]; nn = np.cross(p[2] - p[0], p[3] - p[1]); nn /= np.linalg.norm(nn) + 1e-12
        for q in ids: N[tuple(q)] = N.get(tuple(q), 0) + nn
    for *ids, uv, I_ in F:
        p = [V[tuple(q)] for q in ids]; fn = np.cross(p[2] - p[0], p[3] - p[1]); fn /= np.linalg.norm(fn) + 1e-12; B.face('LowerTorso', p, [(lambda w: w / np.linalg.norm(w))(N[tuple(q)] / np.linalg.norm(N[tuple(q)]) * .5 + fn * .5) for q in ids], uv, I_, 'skirt')


def body(D, outfit):
    """the girl can also wear a real 3D skirt"""
    import blocks as K
    B, J = K.body(D, 'basic')
    if outfit == 'skirt': pleated(B)
    return B, J


def block_uv(X, Y, Z, n, a, b, cx, z0, z1):
    """3D place on a block -> place on the panel (units of the template)"""
    x, y = np.clip((X - cx) / a, -1, 1), np.clip(Y / b, -1, 1); nx, ny = np.abs(n[:, 0]), np.abs(n[:, 1]); V = (z1 - Z) / (z1 - z0) * 2; return x, y, nx, ny, V


def dress(top, pants, sex, outfit='basic', size=2048):
    """cloth layer for the body texture; transparent where skin shows"""
    import blocks as K
    D = {'Boy': K.BOY, 'Girl': K.GIRL}[sex]; R = body_map(sex, outfit, size); P, N, G, names = R['P'], R['N'], R['G'], [str(q) for q in R['names']]; out = np.zeros((size, size, 4), 'f')
    over = lambda s, d: s + d * (1 - s[..., 3:])
    for g, name in enumerate(names):
        m = G == g
        if not m.any(): continue
        X, Y, Z = P[m].T; n = N[m]; c = np.zeros((len(X), 4), 'f')
        if name == 'skirt' and pants is not None and pants['skirt'] is not None:
            sk = pants['skirt']; tt, f = skirt_t(X, Y, Z); col = sk['col']((tt * 6 + 3) % 6 - 3, f * 1.05) if callable(sk['col']) else np.tile(sk['col'], (len(X), 1)); h = (tt * 15) % 1; s = np.interp(h, [0, .10, .25, .42, .55, .64, .74, .86, 1], [.70, .95, 1.12, 1.08, 1.0, .74, .62, .60, .70]); lum = np.clip((col.mean(1) - .55) / .3, 0, 1); s = np.where(s < 1, 1 - (1 - s) * (1 - .55 * lum), s); band = f < .108
            for lo, hi, cc in sk.get('lines', ()): q = (f > lo) & (f < hi); col[q] = rgb(cc)
            col[band] = rgb(sk['band']); s = np.where(band, 1.0, 1 + (s - 1) * np.clip(.35 + f, 0, 1)); s[np.abs(f - .115) < .010] *= .62; s *= 1 - .20 * np.exp(-np.clip(f - .12, 0, 1) / .05) * ~band; col = col * s[:, None]
            inner = (n[:, 0] * X + n[:, 1] * Y) < 0; col[inner] *= .45; c = np.c_[np.clip(col, 0, 1), np.ones(len(X))].astype('f')
        elif name == 'torso':
            t = np.array(D['torso'])[::-1]; a, b = np.interp(Z, t[:, 0], t[:, 1]), np.interp(Z, t[:, 0], t[:, 2]); u, v = place(X / a * 1.0, Y / b * .5, n, 1.0, .5, (D['top'] - Z) / (D['top'] - D['low']) * 2)
            for d in (pants, top):
                if d is not None: c = over(samp1(pre(d['T']), u, v, 6), c)
        elif name.endswith('arm') and top is not None or name.endswith('leg') and pants is not None:
            left = name.startswith('Left'); arm = name.endswith('arm'); d = top if arm else pants; a, b = D['arm' if arm else 'leg']; cx = D['arm_x' if arm else 'leg_x'] * (1 if left else -1); z0, z1 = (D['hand'], D['top']) if arm else (D['floor'], D['low']); u, v = place((X - cx) / a * .5, Y / b * .5, n, .5, .5, (z1 - Z) / (z1 - z0) * 2); e = '3' if outfit == 'skirt' and 'Lf3' in d and not arm else ''; c = samp1(pre(d[('Lf' if left else 'Rt') + e]), u, v, 4)
            if not arm: q = n[:, 2] < -.75; q &= Z < z0 + .1; c[q] = np.r_[np.array(d['sole']) / 255, 1]
        out[m] = c
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(G < 0, return_distances=False, return_indices=True); return out[i[0], i[1]]


def place(x, y, n, hw, hd, v):
    """x, y on the block (y to the back), normals -> u, v; the top edge folds over"""
    nx, ny = np.abs(n[:, 0]), np.abs(n[:, 1]); x, y = np.clip(x, -hw, hw), np.clip(y, -hd, hd); fb = ny >= nx; fr = n[:, 1] < 0; ri = n[:, 0] > 0
    u = np.where(fb, np.where(fr, x, 2 * hw + 2 * hd - x), np.where(ri, hw + hd + y, -(hw + hd + y))); cap = np.abs(n[:, 2]) > .75; cu, cv = cap_uv(x, y, 2 * hw, 2 * hd); return np.where(cap & (v < .5), cu, u), np.where(cap & (v < .5), cv, np.clip(v, 0, 2))


def samp1(a, u, v, w):
    q = len(u); k = int(math.ceil(q / 2048)); U = np.zeros(k * 2048, 'f'); V = np.zeros(k * 2048, 'f'); U[:q], V[:q] = u, v; return samp(a, U.reshape(k, 2048), V.reshape(k, 2048), w).reshape(-1, 4)[:q]


SKIN = dict(light=(247, 214, 184), tan=(226, 178, 138), brown=(168, 116, 82), deep=(108, 72, 54), zombie=(158, 190, 132), pale=(238, 226, 226), alien=(140, 206, 190))
def save_skin(layer, path, tone=None, size=2048):
    """tone None: skin stays transparent, so every skin colour works"""
    a = layer[::-1]
    if tone: a = np.dstack([a[..., :3] + np.array(SKIN[tone], 'f') / 255 * (1 - a[..., 3:]), np.ones(a.shape[:2], 'f')])
    else: a = post(a)
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8'), 'RGBA'); im = im.convert('RGB') if tone else im; im = im if im.size[0] == size else im.resize((size, size), Image.LANCZOS); im.save(path)


def soles(): import glob, ast; return {os.path.basename(f)[:-5]: ast.literal_eval(open(f).read()) for f in glob.glob(HERE + 'cache/panels/*.sole')}
