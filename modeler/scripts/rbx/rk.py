"""Real kit: realistic monsters. Same soft shapes as ck.py, but the skin is built like in a film sculpt:
big forms -> fine sculpt strokes (veins, folds, eyelids) -> scales / hide / wrinkles as height -> colour made from height, folds and dirt. All per pixel."""
from ck import *
import ck, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates as mc, distance_transform_edt as edt
F4 = 'f4'
_lt = [np.random.default_rng(50 + i).random((32, 32, 32)).astype(F4) for i in range(4)]
def vn(P, f=1.0, seed=0, st=None):
    """smooth value noise 0..1 (no visible grid in the bumps)"""
    Q = (P if st is None else P * A(st, F4)).astype(F4) * f + 11.7 * seed; i = np.floor(Q); t = Q - i; t = t * t * t * (t * (t * 6 - 15) + 10); return mc(_lt[seed % 4], ((i + t) % 32).T, order=1, mode='grid-wrap', output=F4)
def fbm(P, f=1.0, det=4, seed=0, st=None, gain=.5):
    v = 0; a = 1.; t = 0
    for i in range(det): v = v + a * vn(P, f * 2.03 ** i, seed + i, st); t += a; a *= gain
    return v / t
def ridge(P, f=1.0, det=3, seed=0, st=None): return sum((.55 ** i) * (1 - np.abs(2 * vn(P, f * 2.03 ** i, seed + i, st) - 1)) for i in range(det)) / sum(.55 ** i for i in range(det))
def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t)).astype(F4)
def mix(a, b, t): t = np.asarray(t, F4); t = t[:, None] if np.ndim(a) == 2 or np.ndim(b) == 2 or (np.ndim(a) == 1 and len(a) == 3) else t; return a + (b - a) * t
def srgb(h): return rgb(h).astype(F4)


class Real(Creature):
    def __init__(s, name, seed=1):
        super().__init__(name, 'skin', seed); s.res = 380; s.tris = 18500; s._fine = False; s.ss = 1; s.aod = .8; s.dens = None; s.skin_ = None; s.hf = {}; s.axes = {}
    def fine(s):
        """shapes made inside are only sculpt strokes: they go in the skin maps, not in the mesh"""
        import contextlib
        @contextlib.contextmanager
        def cm(): o, s._fine = s._fine, True; n = len(s.pr); yield s; s._fine = o; [q.__setitem__('fine', True) for q in s.pr[n:]]
        return cm()
    def cap(s, a, b, ra, rb, col, bone, k=.12, flat=None, sub=False): super().cap(a, b, ra, rb, col, bone, k, flat, sub); s.pr[-1]['ax'] = unit(s.T(b) - s.T(a)); s.pr[-1]['c'] = (s.T(a) + s.T(b)) / 2
    def ell(s, c, r, col, bone, k=.15, rot=None, sub=False, ax=None):
        super().ell(c, r, col, bone, k, rot, sub); r_ = A(r, float) if np.ndim(r) else A([r] * 3, float); e = np.eye(3)[int(np.argmax(r_))]; e = rotm(*rot) @ e if rot else e; s.pr[-1]['ax'] = unit(ax) if ax is not None else e; s.pr[-1]['c'] = s.T(c)
    def box(s, c, h, r, col, bone, k=.1, rot=None, sub=False): super().box(c, h, r, col, bone, k, rot, sub); e = np.eye(3)[int(np.argmax(h))]; s.pr[-1]['ax'] = rotm(*rot) @ e if rot else e; s.pr[-1]['c'] = s.T(c)
    def full(s, P):
        D = np.full(len(P), 1e3)
        for q in s.pr:
            if q.get('fine'): continue
            d = q['f'](P); D = np.maximum(D, -d) + np.maximum(q['k'] - np.abs(D + d), 0) ** 2 / q['k'] * .25 if q['sub'] else smin(D, d, q['k'])
        return D
    def proj(s, pts, inset=0., it=5):
        """points (own coordinates) moved onto the skin; inset > 0 = a bit inside"""
        o, k = s.tf[-1]; P = A([s.T(p) for p in pts], float)
        for _ in range(it): d = s.full(P) + inset * k; g = np.stack([s.full(P + e) - s.full(P - e) for e in np.eye(3) * .01], 1); P = P - g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9) * d[:, None] * .9
        return [tuple((p - o) / k) for p in P]
    def lay(s, fn, nu, nv, off):
        """sheet that lies on the skin, off = how high above it"""
        G_ = A([[fn(u, v) for v in np.linspace(0, 1, nv + 1)] for u in np.linspace(0, 1, nu + 1)], float); P = A(s.proj(G_.reshape(-1, 3), -off, 7), float).reshape(G_.shape); D = np.linalg.norm(P - G_, axis=2); P = np.where((D > .45)[..., None], G_, P); P[1:-1, 1:-1] = (P[1:-1, 1:-1] * 2 + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 6; return lambda u, v: P[int(round(u * nu)), int(round(v * nv))]
    def stroke(s, pts, rs, bone, col=None, k=.03, inset=None, n=4):
        """sculpt stroke that lies on the skin (fold, vein, wrinkle)"""
        q = spline(pts, n); r = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(np.atleast_1d(rs))), np.atleast_1d(rs)) if np.ndim(rs) else np.full(len(q), rs) * np.sin(np.linspace(.25, pi - .25, len(q))); q0 = A(q, float); q = A(s.proj(q, float(np.mean(r)) * .35 if inset is None else inset), float); g0, g1 = np.linalg.norm(np.diff(q0, axis=0), axis=1), np.linalg.norm(np.diff(q, axis=0), axis=1); n0 = len(s.pr)
        for i in range(len(q) - 1):
            if g1[i] < 1.7 * g0[i] + .02 and g1[i] > 1e-4: s.cap(tuple(q[i]), tuple(q[i + 1]), r[i], r[i + 1], col or s.M, bone, k); s.pr[-1]['fine'] = True
    def both(s, f): [f(q) for q in (-1, 1)]
    def turned(s, pivot, rx=0, ry=0, rz=0):
        """everything made inside is turned around the pivot afterwards"""
        import contextlib
        @contextlib.contextmanager
        def cm():
            n0, n1, nb, np_ = len(s.pr), len(s.hd), set(s.bones), len(s.paint); yield s; R = rotm(rx, ry, rz); p = s.T(pivot); inv = lambda P: (P - p) @ R + p; fw = lambda P: (A(P, float) - p) @ R.T + p; iv = lambda f: (lambda P: f(inv(P))) if callable(f) else f
            for q in s.pr[n0:]:
                c = A([[(q['lo'], q['hi'])[i][0], (q['lo'], q['hi'])[j][1], (q['lo'], q['hi'])[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); c = fw(c); q['lo'], q['hi'] = c.min(0), c.max(0); q['f'] = (lambda P, f=q['f']: f(inv(P))); q['col'] = iv(q['col']); q['ax'] = R @ q['ax']; q['c'] = fw(q['c'])
            for i, h in enumerate(s.hd[n1:]): h['P'] = fw(h['P']); h['N'] = h['N'] @ R.T; h['col'] = iv(h['col']); j = n1 + i; s.hf.__setitem__(j, iv(s.hf[j])) if j in s.hf else None
            for b in s.bones:
                if b not in nb: a, e, q = s.bones[b]; s.bones[b] = (fw(a), fw(e), q)
            s.paint[np_:] = [(lambda P, N, C, f=f: f(inv(P), N @ R, C)) for f in s.paint[np_:]]
        return cm()
    def rock(s, c, h, col, bone, k=.03, seed=0, cuts=22, rot=None, boxy=.35, r=.007, rough=1.):
        """broken stone block with flat faces"""
        q = s.tf[-1][1]; c = A(s.T(c), float); h = A(h, float) * q; g = np.random.default_rng(seed + len(s.pr) * 7); N = g.normal(size=(cuts, 3)); N = np.vstack([N / np.linalg.norm(N, axis=1, keepdims=True), np.eye(3), -np.eye(3)]); N[-6:] += g.normal(size=(6, 3)) * .12; N /= np.linalg.norm(N, axis=1, keepdims=True); d = (boxy * (np.abs(N) @ h) + (1 - boxy) * np.linalg.norm(N * h, axis=1)) * g.uniform(.84, 1.0, len(N)); d[-6:] = (np.abs(N[-6:]) @ h) * g.uniform(.86, 1., 6); R = rotm(*rot) if rot else np.eye(3); N = N @ R.T; r = r * q
        sd_ = int(g.integers(1000)); amp = .10 * min(1., float(np.min(h)) / .30) * q * rough
        def f(P):
            e = (P - c) @ N.T - d; m = e.max(1); o = m + r * np.log(np.exp(np.maximum((e - m[:, None]) / r, -30)).sum(1)); I = np.abs(o) < .3
            if I.any(): X = P[I].astype(F4) / q; n1 = ridge(X, 1.5, 4, sd_, (1, 1, 1.5)); n2 = fbm(X, 3.6, 3, sd_ + 3); t = X[:, 2] * 5.5 + 1.4 * fbm(X, 1.2, 2, sd_ + 5); st = t - np.floor(t); o[I] -= amp * (1.1 * (n1 - .62) + .9 * (n2 - .5) + .34 * (sm(st, 0, .25) - st) * sm(fbm(X, 1.1, 2, 77), .48, .62))
            return o
        L = float(np.linalg.norm(h)) * 1.05 + amp; s.pr.append(dict(f=f, lo=c - L, hi=c + L, col=s.cw(col), bone=bone, k=k * q, sub=False, ax=R @ np.eye(3)[int(np.argmax(h))], c=c))
    # ------------------------------------------------------------ evaluate, only where a shape can matter
    def near(s, P, q, m): return np.nonzero(((P > q['lo'] - m) & (P < q['hi'] + m)).all(1))[0]
    def dist(s, P, each=False, fine=False):
        D = np.full(len(P), 1e3)
        for q in s.pr:
            if q.get('fine') and not fine: continue
            I = s.near(P, q, q['k'] + .16)
            if not len(I): continue
            d = q['f'](P[I]); o = D[I]; D[I] = np.maximum(o, -d) + np.maximum(q['k'] - np.abs(o + d), 0) ** 2 / q['k'] * .25 if q['sub'] else smin(o, d, q['k'])
        return D
    def surface(s): p = s.pr; s.pr = [q for q in p if not q.get('fine')]; r = super().surface(); s.pr = p; return r
    def soft(s, P, soft, fn, w0, fine=False):
        """soft mix of fn(shape, points) over the shapes next to every point"""
        L = [q for q in s.pr if not q['sub'] and (fine or not q.get('fine'))]; M = np.full(len(P), 1e3); K = []
        for q in L: I = s.near(P, q, .45); d = q['f'](P[I]) if len(I) else np.zeros(0); K.append((I, d)); M[I] = np.minimum(M[I], d)
        W = np.zeros(len(P)); out = None
        for q, (I, d) in zip(L, K):
            if not len(I): continue
            w = np.exp(-np.clip((d - M[I]) / soft, 0, 30)); j = w > 2e-3; I, w = I[j], w[j]
            if not len(I): continue
            v = np.asarray(fn(q, P[I]), float); out = np.zeros((len(P),) + v.shape[1:]) if out is None else out; out[I] += w[:, None] * v if v.ndim > 1 else w * v; W[I] += w
        return out / np.maximum(W, 1e-12).reshape((-1,) + (1,) * (out.ndim - 1))
    def base(s, P, N=None, soft=.05):
        out = np.zeros((len(P), 3))
        for a in range(0, len(P), 400000): p = P[a:a + 400000]; out[a:a + 400000] = s.soft(p, soft, lambda q, x: q['col'](x) if callable(q['col']) else np.repeat(rgb(q['col'])[None], len(x), 0), 3, True)
        for f in s.paint: r = f(P, N, out); out = r if r is not None else out
        return out
    def weights(s, P, soft=.10):
        L = [q for q in s.pr if not q['sub'] and not q.get('fine')]; E = A([q['f'](P) for q in L]); w = np.exp(-(E - E.min(0)) / soft); B = {}
        for j, q in enumerate(L): B[q['bone']] = B.get(q['bone'], 0) + w[j]
        return B
    # ------------------------------------------------------------ hard pieces with a real surface
    def tooth(s, path, r, bone, k=1., old=.5, n=9):
        p0, p1 = s.T(path[0]), s.T(path[-1]); d = p1 - p0; q = random.Random(len(s.hd)).random()
        def col(P): t = np.clip(((P - p0) @ d) / (d @ d), 0, 1); a = mix(srgb('#6b4f27'), srgb('#b99a5e'), sm(t, 0, .3)); a = a + (srgb('#e6dcc0') - a) * sm(t, .2, .85)[:, None]; return a * (1 - old * .55 * sm(fbm(P, 5, 3, 1, (1, 1, .4)), .45, .75))[:, None] * (.85 + .25 * q)
        s.horn(path, r, r * .06, col, bone, n, 0, .32, .85); s.hf[len(s.hd) - 1] = lambda P: .004 * fbm(P, 14, 2, 2)
    def claw(s, path, r, bone, c0='#15100c', c1='#5d4d3a', n=10):
        p0, p1 = s.T(path[0]), s.T(path[-1]); d = p1 - p0; L = np.linalg.norm(d); side = unit(np.cross(d, (0, 0, 1.)) + 1e-6)
        col = lambda P: mix(srgb(c0), srgb(c1), .15 + .85 * sm(np.clip(((P - p0) @ d) / (d @ d), 0, 1), .1, 1.0) * fbm(P, 9, 3, 1)) if False else srgb(c0) + (srgb(c1) - srgb(c0)) * (sm(((P - p0) @ d) / (d @ d), .0, 1.1) * (.4 + .9 * fbm(P @ np.stack([side, unit(d), np.cross(side, unit(d))], 1) * A((14, 1.6, 14)), 1, 3, 2)))[:, None]
        s.horn(path, r, r * .05, col, bone, n, 0, .38, .8); s.hf[len(s.hd) - 1] = lambda P: .010 * r * 10 * fbm((P - p0) @ np.stack([side, unit(d), np.cross(side, unit(d))], 1) * A((14, 1.2, 14)) / max(r * 10, .5), 1, 3, 2)
    def rhorn(s, path, r0, bone, c0='#2a211a', c1='#8f7c60', rings=14, n=16, r1=None, pw=.9, tip='#d8c9a6', depth=.05):
        """old horn: grooves along it, rings around it, worn tip"""
        q = spline([s.T(p) for p in path], 8); tr = cKDTree(q); m = len(q) - 1
        def par(P): e, i = tr.query(P); return (i + 0.) / m, e
        def col(P): t, e = par(P); t = t + .5 / m * np.sin(P[:, 0] * 40); a = srgb(c0) + (srgb(c1) - srgb(c0)) * np.clip(.25 + .5 * t + .9 * (fbm(P, 3.5, 4, 1) - .5), 0, 1)[:, None]; a = a + (srgb(tip) - a) * (sm(t, .72, 1.) * .8)[:, None]; g = .5 + .5 * np.sin(t * rings * 2 * pi + 3 * fbm(P, 2, 2, 3)); return a * (.62 + .45 * g * (1 - sm(t, .6, .9)) + .40 * sm(t, .6, .9))[:, None]
        s.horn(path, r0, r1 if r1 is not None else r0 * .05, col, bone, n, 0, .5, pw); s.hf[len(s.hd) - 1] = lambda P: (lambda t: depth * r0 * ((.5 + .5 * np.sin(t * rings * 2 * pi + 3 * fbm(P, 2, 2, 3))) * (1 - sm(t, .6, .95)) + .7 * fbm(P, 6 / max(r0, .1) * .3, 3, 2)))(par(P)[0] + .5 / m * 0)
    def reye(s, c, d, r, bone, iris=('#c98a12', '#5a2a05'), slit=True, white='#3a2a1c', up=(0, 0, 1), n=26, iris_r=.80, glow=None):
        """wet eye with fibres in the iris"""
        c0 = s.T(c); q_ = s.tf[-1][1]; R0 = r * q_; d = unit(d); u = unit(np.cross(up, d)); v = np.cross(d, u); a0, a1, wh = srgb(iris[0]), srgb(iris[1]), srgb(white)
        def col(P):
            q = (P - c0) / R0; x, y, z = q @ u, q @ v, q @ d; rr = np.arccos(np.clip(z / np.linalg.norm(q, axis=1), -1, 1)) / 1.0; an = np.arctan2(y, x); fb = fbm(np.stack([np.cos(an) * 3, np.sin(an) * 3, rr * .8], 1), 3, 3, 1); t = rr / iris_r; o = np.repeat(wh[None], len(P), 0) * (.7 + .6 * fbm(P / R0, 3, 3))[:, None]; ir = a1 + (a0 - a1) * np.clip((1.25 - t) * (.35 + 1.3 * fb), 0, 1.25)[:, None]; ir = ir * (1 - .75 * sm(t, .80, 1.0))[:, None]; o = o + (ir - o) * (1 - sm(t, .97, 1.05))[:, None]
            pr = np.hypot(x * (3.6 if slit else 1.0), y * (.92 if slit else 1.0)) / iris_r; return o + (A((.004, .003, .003)) - o) * (1 - sm(pr, .50 if slit else .36, .58 if slit else .43))[:, None]
        s.ball(c, r, col, bone, .04, n, n // 2 + 3); return c0
    # ------------------------------------------------------------ mesh + picture layout
    def unwrap(s, ob):
        from bpy_extras.mesh_utils import mesh_linked_uv_islands as isl
        vl = bpy.context.view_layer; [o.select_set(False) for o in vl.objects]; ob.select_set(True); vl.objects.active = ob; me = ob.data; me.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=rad(62), island_margin=0, area_weight=.4, correct_aspect=False, scale_to_bounds=False, margin_method='SCALED'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        nolap(me)
        if s.dens:
            uv = np.empty(len(me.loops) * 2, F4); L = me.uv_layers[0].uv; L.foreach_get('vector', uv); uv = uv.reshape(-1, 2); C = np.empty(len(me.polygons) * 3, F4); me.polygons.foreach_get('center', C); K = s.dens(C.reshape(-1, 3).astype(float))
            for I in isl(me): lo = np.concatenate([np.arange(me.polygons[i].loop_start, me.polygons[i].loop_start + me.polygons[i].loop_total) for i in I]); c = uv[lo].mean(0); uv[lo] = c + (uv[lo] - c) * float(np.mean(K[list(I)]))
            L.foreach_set('vector', uv.ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=.0022, margin_method='ADD', shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    # ------------------------------------------------------------ the skin
    def cells(s, P, area, rad, seed=1, it=4, st=None):
        """natural scale pattern: cells of any size, rad(P) = half size. gives distance to the edge, to the middle, own number"""
        r = np.random.default_rng(seed); R = np.asarray(rad(P), F4) * np.ones(len(P), F4); w = area / (3.0 * R * R); K = int(w.sum()); K = min(K, 260000); G_ = r.choice(len(P), min(K * 14, len(P)), replace=False) if len(P) > K * 14 else np.arange(len(P)); X = P[r.choice(len(P), K, replace=K > len(P), p=w / w.sum())].astype(float); Q = P[G_].astype(float); wq = 1 / (R[G_] ** 2 * 1.) * area[G_]
        for _ in range(it): i = cKDTree(X).query(Q, workers=3)[1]; W = np.bincount(i, wq, K); X = np.stack([np.where(W > 0, np.bincount(i, wq * Q[:, a], K) / np.maximum(W, 1e-12), X[:, a]) for a in range(3)], 1)
        t = cKDTree(X); d, i = t.query(P.astype(float), k=2, workers=3); c0, c1 = X[i[:, 0]], X[i[:, 1]]; e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(c1 - c0, axis=1) + 1e-9); rn = r.random((K, 3)).astype(F4); return dict(e=(e / R).astype(F4), d=(d[:, 0] / R).astype(F4), R=R, rnd=rn[i[:, 0]], c=c0, id=i[:, 0])
    def folds(s, P, f=6., det=3, across=.22, seed=0, soft=.12):
        """wrinkles that run around arms, legs and neck"""
        def g(q, X): a = q['ax']; u = unit(np.cross(a, (.31, .52, .8))); v = np.cross(a, u); Y = (X - q['c']) @ np.stack([a, u * across, v * across], 1) + q['c'] * .37; Y = Y + .10 * (fbm(X, 1.6, 2, 3)[:, None] - .5); return ridge(Y, f, det, seed)
        out = np.zeros(len(P), F4)
        for a in range(0, len(P), 500000): out[a:a + 500000] = s.soft(P[a:a + 500000], soft, g, 1)
        return out
    def bake(s, ob, hs, size, out):
        t0 = time.time(); S = size * s.ss; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.bake.margin = 0; vl = bpy.context.view_layer; [q.select_set(False) for q in vl.objects]; ob.select_set(True); vl.objects.active = ob; os.makedirs(out, exist_ok=True)
        m = bpy.data.materials.new('bake'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = G(nt); em = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs[0]); t = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = t; ob.data.materials.append(m); geo = nt.nodes.new('ShaderNodeNewGeometry'); ao = g.n('AmbientOcclusion', 1, samples=16, iDistance=s.aod); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'pid'
        def run(sock, smp, kind='EMIT', fl=True, size=size):
            im = bpy.data.images.new('b', size, size, alpha=True, float_buffer=fl); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0); t.image = im; nt.nodes.active = t; sc.cycles.samples = smp
            if sock is not None: nt.links.new(sock, em.inputs[0])
            bpy.ops.object.bake(type=kind, margin=0 if kind == 'EMIT' else 8); a = np.empty(size * size * 4, F4); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(size, size, 4)
        sh = g.n('VectorMath', operation='MULTIPLY_ADD', i0=geo.outputs['Position'], i1=(.02, .02, .02), i2=(.5, .5, .5)); p = run(sh, 1, size=S); mask = p[..., 3] > .5; PI = (p[..., :3] - .5) / .02; del p; nn = g.n('VectorMath', operation='MULTIPLY_ADD', i0=geo.outputs['Normal'], i1=(.5, .5, .5), i2=(.5, .5, .5)); NI = run(nn, 1, size=S)[..., :3] * 2 - 1; pid = np.rint(run(at.outputs['Fac'], 1, size=S)[..., 0]).astype(np.int32); oc = run(ao, 12, size=1024)
        ix = edt(oc[..., 3] < .5, return_distances=False, return_indices=True); oc = cv2.resize(cv2.GaussianBlur(oc[..., 0][ix[0], ix[1]], (0, 0), 1.0), (S, S), interpolation=cv2.INTER_LINEAR); t1 = time.time()
        # surface step sizes, one-sided at the border of an island
        def du(I, ax):
            f = np.roll(I, -1, ax) - I; mf = mask & np.roll(mask, -1, ax); b = I - np.roll(I, 1, ax); mb = mask & np.roll(mask, 1, ax); far = lambda D: (np.abs(D).sum(-1) < s.jump) if D.ndim == 3 else True
            if I.ndim == 3: s._m = getattr(s, '_m', {}); s._m[ax] = (mf & far(f), mb & far(b))
            mf, mb = s._m[ax]; k = np.maximum(mf.astype(F4) + mb, 1); e = (lambda q: q[..., None]) if I.ndim == 3 else (lambda q: q); return (f * e(mf) + b * e(mb)) / e(k)
        s.jump = .4; Tu, Tv = du(PI, 1), du(PI, 0); ar = np.linalg.norm(np.cross(Tu, Tv), axis=-1)[mask].astype(F4); ar = np.minimum(ar, np.percentile(ar, 99.5))
        P, N, pd = PI[mask].astype(F4), NI[mask], pid[mask]; b = pd == 0; H = np.zeros(len(P), F4); C = np.zeros((len(P), 3), F4); R = np.full(len(P), .7, F4); Mt = np.zeros(len(P), F4)
        # big forms at 1024: true normal of the sculpt, folds and ridges
        q = max(1, S // 1024); ms = mask[q // 2::q, q // 2::q] & (pid[q // 2::q, q // 2::q] == 0); Ps = PI[q // 2::q, q // 2::q][ms].astype(float); e1, e2 = .016, .07; d0 = s.dist(Ps, fine=True); D1 = [(s.dist(Ps + a, fine=True), s.dist(Ps - a, fine=True)) for a in np.eye(3) * e1]; Ns = np.stack([a - b_ for a, b_ in D1], 1); Ns /= np.linalg.norm(Ns, axis=1, keepdims=True) + 1e-9; cv1 = (sum(a + b_ for a, b_ in D1) - 6 * d0) / e1; cv2_ = (sum(s.dist(Ps + a, fine=True) + s.dist(Ps - a, fine=True) for a in np.eye(3) * e2) - 6 * d0) / e2
        def up(v): I = np.zeros(ms.shape + v.shape[1:], F4); I[ms] = v; ix = edt(~ms, return_distances=False, return_indices=True); I = I[ix[0], ix[1]]; return cv2.resize(I, (S, S), interpolation=cv2.INTER_LINEAR)[mask]
        Nm = N.copy(); Nm[b] = up(Ns)[b]; bad = (Nm * N).sum(1) < .2; Nm[bad] = N[bad]; c1, c2 = up(np.clip(cv1, -1.5, 1.5))[b], up(np.clip(cv2_, -1.5, 1.5))[b]; t2 = time.time()
        X = dict(P=P[b], N=Nm[b], area=ar[b], fine=c1, big=c2, ao=oc[mask][b], col=s.base(P[b].astype(float), Nm[b]).astype(F4)); H[b], C[b], R[b] = s.skin_(s, X); t3 = time.time()
        for i, h in enumerate(hs):
            q = pd == i + 1
            if q.any():
                c = h['col']; C[q] = c(P[q].astype(float)) if callable(c) else rgb(c); R[q] = h['rough']; Mt[q] = h.get('metal', 0); f = s.hf.get(next(j for j, z in enumerate(s.hd) if z is h))
                if f: H[q] = f(P[q].astype(float))
        # height -> normals
        HI = np.zeros((S, S), F4); HI[mask] = H; hu, hv = du(HI, 1)[mask], du(HI, 0)[mask]; tu, tv = Tu[mask], Tv[mask]; a, b_, c = (tu * tu).sum(1), (tu * tv).sum(1), (tv * tv).sum(1); dt = a * c - b_ * b_ + 1e-14; gr = tu * ((c * hu - b_ * hv) / dt)[:, None] + tv * ((a * hv - b_ * hu) / dt)[:, None]; ln = np.linalg.norm(gr, axis=1, keepdims=True); gr *= np.minimum(1, 2.2 / (ln + 1e-6)); Nf = Nm - gr; Nf /= np.linalg.norm(Nf, axis=1, keepdims=True) + 1e-9
        k = sm(oc[mask], .10, .95)[:, None]; C = np.clip(C * (.42 + .58 * k), 0, 1); ix = edt(~mask, return_distances=False, return_indices=True)
        def fill(v): I = np.zeros((S, S) + v.shape[1:], F4); I[mask] = v; I = I[ix[0], ix[1]]; return cv2.resize(I, (size, size), interpolation=cv2.INTER_AREA) if S != size else I
        img = fill(C) ** (1 / 2.2); mt_ = fill(np.where(Mt > 0, Mt * np.clip(1.15 - 1.3 * (C.max(1) < .03), 0, 1), 0)) if Mt.any() else None; ro = fill(R + (Mt > 0) * .30 * (fbm(P, 5, 4, 3) - .45)); NO = np.zeros((S, S, 4), F4); NO[..., :3][mask] = Nf * .5 + .5; NO[..., :3] = NO[ix[0], ix[1]][..., :3]; NO[..., 3] = 1; im = bpy.data.images.new('on', S, S, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(NO.ravel()); im.update(); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; nmn = nt.nodes.new('ShaderNodeNormalMap'); nmn.space = 'OBJECT'; nt.links.new(tx.outputs[0], nmn.inputs['Color']); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(nmn.outputs[0], bs.inputs['Normal']); nt.links.new(bs.outputs[0], o.inputs[0]); nm = run(None, 4, 'NORMAL', False)[..., :3]; bpy.data.images.remove(im)
        from PIL import Image; sv = lambda a, tag: Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype('u1')).save(f'{out}/{ob.name}_{tag}.jpg', quality=93, subsampling=0); sv(img, 'color'); sv(np.repeat(ro[..., None], 3, 2), 'rough'); sv(nm, 'normal'); sv(np.repeat(mt_[..., None], 3, 2), 'metal') if mt_ is not None else None; ob.data.materials.clear(); bpy.data.materials.remove(m); q = bpy.data.materials.new('M_' + s.name); q.use_nodes = True; nt = q.node_tree; bs = nt.nodes['Principled BSDF']
        def tex(tag, c): x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f'{out}/{ob.name}_{tag}.jpg'); x.image.colorspace_settings.name = c; return x.outputs[0]
        nt.links.new(tex('color', 'sRGB'), bs.inputs['Base Color']); nt.links.new(tex('rough', 'Non-Color'), bs.inputs['Roughness']); nt.links.new(tex('metal', 'Non-Color'), bs.inputs['Metallic']) if mt_ is not None else None; u = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('normal', 'Non-Color'), u.inputs['Color']); nt.links.new(u.outputs[0], bs.inputs['Normal']); ob.data.materials.append(q); ob.data.attributes.remove(ob.data.attributes['pid']) if not getattr(s, 'two', 0) else None
        print(f'    maps {t1 - t0:.0f}s forms {t2 - t1:.0f}s skin {t3 - t2:.0f}s rest {time.time() - t3:.0f}s  pixels {len(P)}', flush=True)
_old = ck.unwrap
def nolap(me):
    """a skin piece that folds over itself on the texture is cut into pieces that lie side by side"""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands as isl
    uv = np.empty(len(me.loops) * 2, F4); L = me.uv_layers[0].uv; L.foreach_get('vector', uv); uv = uv.reshape(-1, 2).astype(float); ls = np.array([p.loop_start for p in me.polygons]); lt = np.array([p.loop_total for p in me.polygons]); vi = np.array([l.vertex_index for l in me.loops]); off = 10.; cut = 0
    for I in isl(me):
        if len(I) < 12: continue
        lo = [np.arange(ls[i], ls[i] + lt[i]) for i in I]; q = uv[np.concatenate(lo)]; c0 = q.min(0); ed = np.median([np.linalg.norm(uv[l[1]] - uv[l[0]]) for l in lo]) + 1e-12; k = min(7 / ed, 5000 / (np.ptp(q, 0).max() + 1e-12)); W, H_ = (np.ceil(np.ptp(q, 0) * k) + 3).astype(int); cv = np.zeros((H_, W), np.uint8); pix = []
        for l in lo:
            p = (uv[l] - c0) * k + 1; c = p.mean(0); p = c + (p - c) * .72; a = np.floor(p.min(0)).astype(int); b = np.ceil(p.max(0)).astype(int) + 1; m = np.zeros((b[1] - a[1], b[0] - a[0]), np.uint8); cv2.fillConvexPoly(m, np.round(p - a).astype(np.int32), 1); y, x = np.nonzero(m); pix.append((y + a[1], x + a[0]))
        for y, x in pix: np.add.at(cv, (np.minimum(y, H_ - 1), np.minimum(x, W - 1)), 1)
        dbl = [bool((cv[np.minimum(y, H_ - 1), np.minimum(x, W - 1)] > 1).mean() > .34) if len(y) else False for y, x in pix]
        if sum(dbl) < 3: continue
        E = {}      # neighbours over an edge that is joined on the texture
        for j, l in enumerate(lo):
            for a, b in zip(l, np.roll(l, -1)): E.setdefault((min(vi[a], vi[b]), max(vi[a], vi[b])), []).append(j)
        nb = [[] for _ in I]
        for v in E.values():
            if len(v) == 2: nb[v[0]].append(v[1]); nb[v[1]].append(v[0])
        from collections import deque
        px = [(np.minimum(y, H_ - 1), np.minimum(x, W - 1)) for y, x in pix]; left = set(range(len(I))); G_ = []; OC = []
        while left:
            st = max(left, key=lambda j: (not dbl[j], len(px[j][0]))); occ = np.zeros((H_, W), bool); Q = deque([st]); left.discard(st); own = []; tried = {st}; back = []
            while Q:
                j = Q.popleft(); y, x = px[j]
                if own and len(y) and occ[y, x].mean() > .30: back.append(j); continue
                occ[y, x] = True; own.append(j)
                for t in nb[j]:
                    if t in left and t not in tried: left.discard(t); tried.add(t); Q.append(t)
            left |= set(back); G_.append(own); OC.append(occ)
        who = np.zeros(len(I), int)
        for g_, own in enumerate(G_): who[own] = g_
        for _ in range(3):      # crumbs go back to the big piece beside them where there is room
            for g_, own in enumerate(G_):
                if len(own) >= 10: continue
                for j in list(own):
                    y, x = px[j]; best = min(((OC[who[t]][y, x].mean() if len(y) else 0., -len(G_[who[t]]), who[t]) for t in nb[j] if who[t] != g_ and len(G_[who[t]]) >= 10), default=None)
                    if best and best[0] < .62: own.remove(j); who[j] = best[2]; G_[best[2]].append(j); OC[best[2]][y, x] = True
        for g_, own in enumerate(sorted([g for g in G_ if g], key=len, reverse=True)):
            if g_:
                for j in own: uv[lo[j]] += (off, 0)
                off += 10.; cut += 1
    L.foreach_set('vector', uv.astype(F4).ravel()); print('    texture pieces cut because they lay on top of each other:', cut, flush=True); return cut
def _unw(ob, size): s = Real.now; s.unwrap(ob) if s else _old(ob, size)
ck.unwrap = _unw; Real.now = None


# ================================================================== skins: (kit, X) -> height, colour, roughness
def reptile(rad, dark='#1b140d', groove='#0d0906', dome=.45, big=None, var=.35, wr=.5, wmask=None, dirt=('#6b5a42', .9), depth=1.0, rough=(.62, .38), hue=None, plate=None):
    """scales of any size with skin folds between them"""
    def f(s, X):
        P, N, C = X['P'], X['N'], X['col']; c = s.cells(P, X['area'], rad, 3); R_ = c['R']; g = sm(c['e'], .02, .30); d = np.clip(c['d'], 0, 1.3); bump = g * (1 - dome * d * d) * (.75 + .5 * c['rnd'][:, 0]); fd = s.folds(P, 5.0, 3); wm = wmask(P, N) if wmask else np.ones(len(P), F4); fo = sm(fd, .50, .95) * wm; h = depth * R_ * .42 * bump + wr * .035 * fd * wm + .010 * fbm(P, 9, 3, 1) + R_ * .05 * fbm(P, 30, 2, 2)
        t = fbm(P, .55, 4, 2); t2 = fbm(P, 2.2, 4, 1); C = C * (.72 + .56 * t2)[:, None]; k = c['rnd']; C = C * (1 - var / 2 + var * k[:, :1]); C = C * (1 + .12 * (k[:, 1:2] - .5) * A((1.2, .1, -1.2), F4)); C = mix(C, srgb(dark), sm(t, .52, .70) * .55) if hue is None else hue(P, N, C, t, t2, c); C = mix(C, srgb(groove), (1 - g) * .72); C = C * (1 + .30 * sm(1 - d, .3, 1) * g)[:, None]
        cv = X['big'] * .6 + X['fine'] * .5; C = C * (1 - .55 * sm(-cv, .05, .8))[:, None]; C = mix(C, C * 1.35 + A((.02, .016, .01), F4), sm(cv, .25, 1.1) * .55); C = C * (1 - .28 * (1 - fd) * wm)[:, None]
        if dirt: dm = sm(1 - P[:, 2] / dirt[1] + .8 * (fbm(P, 2.5, 4, 3) - .5), .25, 1.0) * .75; C = mix(C, srgb(dirt[0]) * (.5 + .8 * t2)[:, None], dm); h = h + dm * .012 * fbm(P, 12, 3, 0)
        r = rough[0] + (rough[1] - rough[0]) * g * (1 - .6 * d) + .12 * (t2 - .5); return h, C, np.clip(r, .08, 1)
    return f


def hide(pore=.016, groove='#1a0f0b', red='#7a3428', vein='#33434a', wr=1.0, wmask=None, warts=0, dirt=('#2e261c', 1.0), rough=(.62, .42), blot='#241a14', blotk=.5, depth=1., thin=None, moss=None):
    """bare skin of giants: pores, folds at the joints, veins, warts, thin red parts"""
    def f(s, X):
        P, N, C = X['P'], X['N'], X['col']; t = fbm(P, .6, 4, 2); t2 = fbm(P, 2.4, 4, 1); c = s.cells(P, X['area'], lambda P: pore * (.7 + .7 * vn(P, 2.0, 1)), 3, 2); g = sm(c['e'], .0, .38); fd = s.folds(P, 6.5, 3, .20); f2 = ridge(P, 3.2, 4, 2); wm = wmask(P, N) if wmask else .6; cr = sm(fd, .45, .98)
        h = depth * (pore * .50 * g * (.7 + .6 * c['rnd'][:, 0]) + wr * .050 * fd * wm + .016 * f2 + .020 * fbm(P, 6, 3, 1)); w = np.zeros(len(P), F4)
        if warts: r = np.random.default_rng(4); K = P[r.choice(len(P), int(warts), p=X['area'] / X['area'].sum())]; R_ = .018 + .055 * r.random(len(K)) ** 3; d, i = cKDTree(K).query(P, workers=3); w = (1 - sm(d / R_[i], .3, 1.0)) * (d < R_[i]); h = h + w * R_[i] * .8
        C = C * (.62 + .76 * t2)[:, None]; C = mix(C, srgb(blot), sm(t, .50, .68) * blotk); C = mix(C, C * 1.25, sm(c['rnd'][:, 1], .5, 1) * .5); vp = 1 - np.abs(2 * vn(P + .35 * (np.stack([vn(P, 1.6, k) for k in range(3)], 1) - .5), 1.5, 3) - 1); vv = sm(vp, .955, .992) * sm(vn(P, 1.3, 9), .50, .62); C = mix(C, srgb(vein), vv * .45); h = h + vv * .016
        th = sm(X['big'], .15, 1.1) if thin is None else np.clip(thin(P) + .5 * sm(X['big'], .3, 1.1), 0, 1); C = mix(C, C * .45 + srgb(red) * .55, th * .60 * (.5 + t2)); C = mix(C, srgb(groove), np.clip((1 - g) * .35 + (1 - sm(fd, .15, .6)) * wm * .50, 0, .8)); C = mix(C, srgb(red) * .9, w * .4)
        cv = X['big'] * .55 + X['fine'] * .55; C = C * (1 - .68 * sm(-cv, .04, .75))[:, None]; C = mix(C, C * 1.45 + A((.03, .022, .016), F4), sm(cv, .25, 1.2) * .60)
        if dirt: dm = sm(1 - P[:, 2] / dirt[1] + .9 * (fbm(P, 2.2, 4, 3) - .5), .30, 1.1) * .8; C = mix(C, srgb(dirt[0]) * (.5 + .8 * t2)[:, None], dm); h = h + dm * .015 * fbm(P, 11, 3)
        if moss: m = sm(N[:, 2] + 1.0 * (fbm(P, 1.4, 4, 3) - .5), moss[1], moss[1] + .3); C = mix(C, srgb(moss[0]) * (.4 + 1.1 * fbm(P, 9, 3))[:, None], m * .9); h = h + m * .03 * fbm(P, 16, 3, 2)
        return h, C, np.clip(rough[0] + (rough[1] - rough[0]) * g + .2 * (t2 - .5) - .10 * th, .08, 1)
    return f
def mouthwet(base, k=1.0):
    """wraps a skin: parts painted with a flesh colour become wet mouth"""
    def f(s, X):
        h, C, R = base(s, X); P, wet, c0 = X['P'], s._wet, X['col']; m = fbm(P, 7, 4, 1); C = mix(C, c0 * (.5 + .9 * m)[:, None], wet); return h * (1 - wet) + wet * k * (.010 * ridge(P, 5, 3, 1) + .004 * fbm(P, 26, 2)), C, mix(R, .16 + .2 * m, wet)
    return f
def wetpaint(c): c.P(lambda P, N, C: setattr(c, '_wet', sm(C[:, 0] / (C[:, 1] + 1e-4), 3.5, 4.2) * sm(C[:, 0], .024, .036)))


def rag(c, *a, **k):
    """old cloth: weave, dirt, dark ragged end"""
    from moves import cloth
    cloth(c, *a, **k); h = c.hd[-1]; f = h['col']; z0, z1 = h['P'][:, 2].min(), h['P'][:, 2].max()
    def col(P): C = f(P).astype(F4) if callable(f) else np.repeat(srgb(f)[None], len(P), 0); C = C * (.45 + 1.1 * fbm(P, 3, 5, 2))[:, None]; C = mix(C, srgb('#100b07'), sm(fbm(P, 1.6, 4, 5), .48, .70) * .8); return C * (.45 + .55 * sm((P[:, 2] - z0) / (z1 - z0), 0, .35))[:, None]
    h['col'] = col; h['rough'] = .92; c.hf[len(c.hd) - 1] = lambda P: .010 * (vn(P * A((60, 60, 5)), 1, 1) + vn(P * A((5, 5, 60)), 1, 2)) + .040 * ridge(P, 2.2, 3, 4, (1, 1, .35)) + .012 * fbm(P, 14, 3)
def _scatter(c, n, mask, L, flow, lift, droop, seed, res, curl):
    o = c.res; c.res = res; v, F = Creature.surface(c); c.res = o; v = np.asarray(v, float); F = np.asarray(F); r = np.random.default_rng(seed); T = v[F[:, :3]]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) * (1 if F.shape[1] == 3 else 2); m = T.mean(1)
    def nor(P): g = np.stack([c.full(P + e) - c.full(P - e) for e in np.eye(3) * .02], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
    Nf = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); Nf /= np.linalg.norm(Nf, axis=1, keepdims=True) + 1e-9; Nf *= np.sign((Nf[:400] * nor(m[:400])).sum()); wt = ar * np.clip(mask(m, Nf), 0, None); j = r.choice(len(m), min(n * 14, 60000), p=wt / wt.sum()); u = r.random((len(j), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); Q = T[j, 0] + u[:, :1] * (T[j, 1] - T[j, 0]) + u[:, 1:] * (T[j, 2] - T[j, 0]); X = Q[r.choice(len(Q), n, replace=False)]
    for _ in range(4): i = cKDTree(X).query(Q)[1]; W = np.bincount(i, minlength=n); X = np.stack([np.where(W > 0, np.bincount(i, Q[:, a], n) / np.maximum(W, 1), X[:, a]) for a in range(3)], 1)
    X = Q[cKDTree(Q).query(X)[1]]; N = nor(X); B = c.weights(X); nm = list(B); bi = np.argmax(np.stack([B[b] for b in nm]), 0); f = np.asarray(flow(X, N), float) * np.ones((n, 3)); f = f + .35 * r.normal(size=(n, 3)) * curl * 3; t = f - N * (f * N).sum(1, keepdims=True); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; Ln = np.asarray(L(X), float) * np.ones(n) * (.75 + .5 * r.random(n)); d0 = t + N * lift; d0 /= np.linalg.norm(d0, axis=1, keepdims=True); d1 = t + N * lift * .25 + A((0, 0, -droop)); d1 /= np.linalg.norm(d1, axis=1, keepdims=True); side = np.cross(d0, N); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    return X, N, B, nm, bi, t, Ln, d0, d1, side, r
def fur(c, n, mask, L, w, flow, cols=('#0b0908', '#2c2620', '#6d6152'), lift=.35, droop=.25, seed=1, res=130, curl=.10):
    """real 3D hair tufts on the skin. mask(P, N) 0..1 = where, L(P) = length, w = width, flow(P, N) = way it lies"""
    X, N, B, nm, bi, t, Ln, d0, d1, side, r = _scatter(c, n, mask, L, flow, lift, droop, seed, res, curl); ww = w * (.7 + .6 * r.random(n)) * (Ln / (Ln.mean() + 1e-9)) ** .5
    c0 = X - N * .04; c1 = X + d0 * (Ln * .40)[:, None]; c2 = c1 + (d0 * .4 + d1 * .6) * (Ln * .32)[:, None]; c3 = c2 + d1 * (Ln * .28)[:, None] + side * (Ln * curl * r.normal(size=n))[:, None]; up = np.cross(side, d0); up *= np.sign((up * N).sum(1, keepdims=True)); K = []
    for cc, a, h in ((c0, .85, .30), (c1 * .8 + c2 * .2, 1., .45)): K += [cc - side * (ww * a)[:, None], cc + up * (ww * h)[:, None], cc + side * (ww * a)[:, None]]
    V_ = np.stack(K + [c3], 1); NN = np.stack([-side + up * .4, up, side + up * .4] * 2 + [up], 1); fc = [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6), (0, 2, 1)]; a_ = np.cross(V_[:, 1] - V_[:, 0], V_[:, 4] - V_[:, 0]); s_ = (a_ * (up - side)).sum(1) > 0
    ax = np.stack([c0, (c0 + c1) / 2, c1, (c1 + c2) / 2, c2, (c2 + c3) / 2, c3], 1).reshape(-1, 3); tv = np.tile(np.array([0, .18, .36, .53, .70, .85, 1]), n); tid = np.repeat(np.arange(n), 7); tr = cKDTree(ax); rn = r.random(n); k0, k1, k2 = (srgb(q) for q in cols)
    def col(P): e, i = tr.query(P); q = tid[i]; x = ((P - c0[q]) * side[q]).sum(1) / ww[q]; t_ = np.clip(tv[i] + .12 * np.sin(x * 9), 0, 1); st = .70 + .6 * vn(np.stack([x * 5.5, tv[i] * 1.2, rn[q] * 90], 1), 1, 3); a = mix(np.repeat(k0[None], len(P), 0), np.repeat(k1[None], len(P), 0), sm(t_, .0, .55)); a = mix(a, np.repeat(k2[None], len(P), 0), sm(t_, .45, 1.) * (.25 + .75 * rn[q])); return a * (st * (.7 + .6 * rn[q]))[:, None]
    def hf(P): e, i = tr.query(P); q = tid[i]; x = ((P - c0[q]) * side[q]).sum(1) / ww[q]; return .16 * w * vn(np.stack([x * 6.5, tv[i] * .9, rn[q] * 90], 1), 1, 2)
    c.furs = getattr(c, 'furs', []); i0 = len(c.hd); o_, k_ = c.tf[-1]
    for b in range(len(nm)):
        q = np.nonzero(bi == b)[0]
        if len(q): P = V_[q].reshape(-1, 3); F_ = [tuple(z + 7 * a for z in (g if s_[i] else g[::-1])) for a, i in enumerate(q) for g in fc]; c.hd.append(dict(P=P, F=F_, N=NN[q].reshape(-1, 3), col=col, bone=nm[b], rough=.78, neon=None)); c.hf[len(c.hd) - 1] = hf
    c.furpos = (X, N, t); return n * 18
def pelt(flow, cols=('#0b0908', '#2c2620', '#6d6152'), size=1., bare=None, skin='#2a201c'):
    """short lying hair painted and sculpted in the skin. bare(P, N) = naked skin"""
    def f(s, X):
        P, N, C0 = X['P'], X['N'], X['col']; n = len(P); f_ = np.asarray(flow(P, N), F4) * np.ones((n, 3), F4); f_ = f_ + .5 * (np.stack([vn(P, 2.2, k) for k in range(3)], 1) - .5); t = f_ - N * (f_ * N).sum(1, keepdims=True); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-6; sd = np.cross(t, N); h = np.zeros(n, F4); c_ = s.cells(P, X['area'], lambda P: .050 * size, 5, 1); D = P - c_['c'].astype(F4); a, l = (D * sd).sum(1), (D * t).sum(1); rn = c_['rnd'][:, 0]
        st = vn(np.stack([a * 75 / size, l * 5 / size, rn * 60], 1), 1, 1); st2 = vn(np.stack([a * 34 / size + 5, l * 4 / size, rn * 60], 1), 1, 2); e = sm(c_['e'], 0, .35); lay = .5 + l / (.10 * size); h = .014 * size * (.55 * st + .45 * st2) + .012 * size * np.clip(lay, 0, 1.2) * e; tt = fbm(P, .9, 4, 2); v = np.clip(.15 + .45 * st + .35 * (tt - .3) + .25 * lay * (rn - .2), 0, 1); k0, k1, k2 = (srgb(q) for q in cols); C = mix(np.repeat(k0[None], n, 0), np.repeat(k1[None], n, 0), sm(v, .1, .55)); C = mix(C, np.repeat(k2[None], n, 0), sm(v, .55, 1.0) * .7); C = C * (.6 + .8 * tt)[:, None]
        cv = X['big'] * .6 + X['fine'] * .3; C = C * (1 - .5 * sm(-cv, .05, .8))[:, None]; R = .80 - .10 * st
        if bare is not None: b = sm(np.asarray(bare(P, N), F4) + .5 * (fbm(P, 7, 3, 3) - .5), .35, .65); w = fbm(P, 3, 4, 1); c2 = s.cells(P, X['area'], lambda P: .016, 3, 1); g = sm(c2['e'], 0, .4); K = mix(srgb(skin) * (.5 + 1.0 * w)[:, None], srgb('#050403'), (1 - g) * .4); K = K * (1 - .5 * sm(-cv, .05, .8))[:, None]; C = mix(C, K, b); h = mix(h, .008 * g + .02 * ridge(P, 3.5, 3, 1), b); R = mix(R, .42, b)
        return h, C, R
    return f


def hairtex(path, cols, seed=1, W=1024, locks=95, clump=.55, thick=1.0):
    """picture with 8 hair locks (4 x 2) with see-through gaps, dark locks first, light locks last"""
    R = np.random.default_rng(seed); K = 3; cw, ch = W // 4, W // 2; out = np.zeros((W, W, 4), F4); k0, k1, k2 = (np.asarray(srgb(q)) ** (1 / 2.2) for q in cols)
    for q in range(8):
        w, h = cw * K, ch * K; C = np.zeros((h, w, 3), F4); Al = np.zeros((h, w), F4); br = .62 + .76 * q / 7; cl = R.uniform(.2, .8, 5)
        for i in range(locks):
            f = i / locks; x0 = R.uniform(.07, .93); tx = cl[np.argmin(np.abs(cl - x0))]; L_ = 1 - .55 * R.random() ** 2.2 - .25 * abs(x0 - .5); x1 = x0 + (tx - x0) * clump * R.uniform(.5, 1.3) + R.normal() * .05; bow = R.normal() * .06; u = np.linspace(0, 1, 22); xs = (x0 + (x1 - x0) * u ** 1.5 + bow * np.sin(u * pi)) * w; ys = (1 - u * L_ * .985) * (h - 1); lum = br * (.45 + .75 * f) * R.uniform(.75, 1.25); tk = thick * R.uniform(.7, 1.35) * K * 2.4
            for a in range(21):
                c_ = np.clip((k0 + (k1 - k0) * min(1, u[a] * 2.2) + (k2 - k1) * max(0, u[a] - .45) * 1.8 * R.uniform(.9, 1.1)) * lum, 0, 1); p, p2 = (int(xs[a] * 16), int(ys[a] * 16)), (int(xs[a + 1] * 16), int(ys[a + 1] * 16)); t_ = max(1, int(round(tk * (1 - .82 * u[a])))); cv2.line(C, p, p2, tuple(float(v) for v in c_), t_, cv2.LINE_AA, 4); cv2.line(Al, p, p2, 1., t_, cv2.LINE_AA, 4)
        ix = edt(Al < .5, return_distances=False, return_indices=True); C = C[ix[0], ix[1]]; y, x = (q // 4) * ch, (q % 4) * cw; out[y:y + ch, x:x + cw, :3] = cv2.resize(C, (cw, ch), interpolation=cv2.INTER_AREA); out[y:y + ch, x:x + cw, 3] = cv2.resize(Al, (cw, ch), interpolation=cv2.INTER_AREA)
    from PIL import Image; os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(path); return path
def cards(c, n, mask, L, w, flow, cols=('#0b0908', '#2c2620', '#6d6152'), lift=.35, droop=.25, seed=1, res=130, curl=.10, light=lambda P, N: 0., rows=4, **tx):
    """real fur: thin strips with see-through hair locks; goes in its own mesh <name>_Fur"""
    X, N, B, nm, bi, t, Ln, d0, d1, side, r = _scatter(c, n, mask, L, flow, lift, droop, seed, res, curl); ww = w * (.7 + .6 * r.random(n)); tw = r.normal(size=n) * .55; up = np.cross(side, d0); up *= np.sign((up * N).sum(1, keepdims=True)); sd = side * np.cos(tw)[:, None] + up * np.sin(tw)[:, None]; p = X - N * .035; V_, st = [], 1 / (rows - 1); bend = Ln * curl * 1.6 * r.normal(size=n)
    for i in range(rows):
        u = i * st; k = (.80 + .45 * u - .35 * u * u) * ww * .5; V_ += [p - sd * k[:, None], p + sd * k[:, None]]; d = d0 * (1 - u) + d1 * u; d = d / np.linalg.norm(d, axis=1, keepdims=True); p = p + d * (Ln * st)[:, None] + side * (bend * st * (.3 + u))[:, None]
    V_ = np.stack(V_, 1); g = np.clip(r.normal(size=n) * .22 + .5 + np.asarray(light(X, N)) * np.ones(n), 0, .999); q = (g * 8).astype(int); fl = r.random(n) < .5; x0, y0 = (q % 4) / 4, 1 - (q // 4 + 1) / 2; UV = np.zeros((n, rows * 2, 2)); e_ = .004
    for i in range(rows): a, b = x0 + e_, x0 + .25 - e_; UV[:, 2 * i, 0] = np.where(fl, b, a); UV[:, 2 * i + 1, 0] = np.where(fl, a, b); UV[:, 2 * i:2 * i + 2, 1] = (y0 + e_ + i * st * (.5 - 2 * e_))[:, None]
    c.fcards = getattr(c, 'fcards', []); c.fcards.append(dict(V=V_, N=unit(N + d0 * .0 + A((0, 0, .25))) if 0 else N, UV=UV, W={b: np.asarray(B[b]) for b in nm}, cols=cols, tx=tx, seed=seed, rows=rows)); return n * (rows - 1) * 2
def _extra(s, out):
    obs = []
    for i, k in enumerate(getattr(s, 'fcards', [])):
        nm = f'{s.name}_Fur' + (str(i + 1) if i else ''); n, m = k['V'].shape[:2]; R_ = k['rows']; P = k['V'].reshape(-1, 3); F = [(j * m + 2 * a, j * m + 2 * a + 1, j * m + 2 * a + 3, j * m + 2 * a + 2) for j in range(n) for a in range(R_ - 1)]; N = np.repeat(k['N'], m, 0); ob = s.make(nm, [P], F, [N], [{b: np.repeat(w, m) for b, w in k['W'].items()}]); me = ob.data; uv = me.uv_layers.new(name='UVMap'); vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); uv.uv.foreach_set('vector', k['UV'].reshape(-1, 2)[vi].astype(F4).ravel())
        me.normals_split_custom_set([tuple(v) for v in N[vi].astype(float)]); f = hairtex(f'{out}/{nm}_color.png', k['cols'], k['seed'], **k['tx']); q = bpy.data.materials.new('M_' + nm); q.use_nodes = True; nt = q.node_tree; bs = nt.nodes['Principled BSDF']; x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f); nt.links.new(x.outputs[0], bs.inputs['Base Color']); nt.links.new(x.outputs[1], bs.inputs['Alpha']); bs.inputs['Roughness'].default_value = .62; bs.inputs['Specular IOR Level'].default_value = .30; ob.data.materials.append(q); obs.append(ob)
    return obs
Real.extra = _extra


def gold(c, fn, bone, kind='gold', rough=None):
    """old metal: dents, scratches, dirt in the corners"""
    k0, k1, rg = dict(gold=('#3a2408', '#c08a34', .36), bronze=('#241608', '#8a5a2a', .42), iron=('#14110f', '#5c5650', .48), steel=('#1c1b1c', '#8f8d8c', .34))[kind]; n = len(c.hd)
    def col(P): a = fbm(P, 3.2, 5, 2); return mix(np.repeat(srgb(k1)[None], len(P), 0) * (.75 + .5 * fbm(P, 11, 3))[:, None], np.repeat(srgb(k0)[None], len(P), 0), sm(a, .46, .66) * .85)
    c.kit(fn, col, bone, rough or rg)
    for i in range(n, len(c.hd)): c.hd[i]['metal'] = 1.; c.hf[i] = lambda P: .010 * fbm(P, 5, 3, 3) + .004 * ridge(P, 14, 2, 1, (1, 1, .15)) + .003 * fbm(P, 40, 2)
def stone(kind=('#3a3833', '#5d5a50', '#1b1a17'), moss=('#2c3a16', .52), pit=.05, cr=.42, glow=None, k=1., runes=None, lichen='#8a8a6a'):
    """old weathered rock: layers, cracks, holes, lichen and moss"""
    def f(s, X):
        P, N = X['P'], X['N']; n = len(P); a, b, d = (srgb(q) for q in kind); t = fbm(P, .8, 5, 2); t2 = fbm(P, 3.2, 5, 1); Q = P + .18 * (np.stack([vn(P, 1.7, i) for i in range(3)], 1) - .5); st = fbm(Q, 1.6, 5, 4, (.35, .35, 3.0)); c1 = s.cells(Q, X['area'], lambda P: cr * (.6 + .8 * vn(P, .8, 2)), 5, 2); e1 = c1['e'] * c1['R']; w = .006 + .020 * vn(P, 1.1, 8); ck = (1 - sm(e1, w * .3, w)) * sm(vn(P, .9, 5), .30, .50); c2 = s.cells(P, X['area'], lambda P: pit * (.5 + vn(P, 2, 3)), 9, 1); chip = sm(c2['e'], 0, .5) * (.4 + c2['rnd'][:, 0]); hol = sm(fbm(P, 9, 3, 6), .62, .74)
        h = k * (.070 * t2 + .035 * st + .020 * chip * pit / .05 + .012 * fbm(P, 22, 3, 2) - .022 * hol - .075 * ck); C = mix(np.repeat(a[None], n, 0), np.repeat(b[None], n, 0), sm(.6 * t2 + .4 * st, .32, .66)); C = C * (.70 + .6 * t)[:, None] * (.85 + .3 * c1['rnd'][:, :1]); C = mix(C, np.repeat(d[None], n, 0), np.clip(ck * .9 + hol * .6 + .5 * sm(fbm(P, 1.6, 4, 9, (1.6, 1.6, .25)), .52, .70), 0, .92)); cv = X['big'] * .6 + X['fine'] * .5; C = C * (1 - .6 * sm(-cv, .05, .8))[:, None]; C = mix(C, C * 1.6 + .02, sm(cv, .25, 1.2) * .6); C = C * (.55 + .65 * sm(X['ao'], .1, .9))[:, None]
        l = sm(fbm(P, 4.5, 4, 12), .60, .70) * sm(N[:, 2], -.3, .4); C = mix(C, srgb(lichen) * (.5 + .7 * t2)[:, None], l * .55); R = .92 - .1 * t2
        if glow: g = ck * sm(fbm(P, .55, 2, 3), .50, .60); g2 = (1 - sm(e1, 0, .10)) * sm(fbm(P, .55, 2, 3), .50, .60); C = mix(C, srgb(glow), np.clip(g * 1.2 + .22 * g2, 0, 1))
        if runes is not None: m, gl = runes(P, N); h = h - .05 * m; C = mix(C, srgb(gl), np.clip(m, 0, 1))
        if moss: m = sm(N[:, 2] + 1.1 * (fbm(P, 1.3, 5, 3) - .5) + .5 * sm(.8 - X['ao'], 0, .6), moss[1], moss[1] + .25); fz = fbm(P, 24, 3, 2); C = mix(C, srgb(moss[0]) * (.30 + 1.5 * fz * (.5 + t2))[:, None], m * .95); h = h + m * (.05 + .05 * fbm(P, 9, 3) + .03 * fz); R = mix(R, .95, m)
        return h, C, np.clip(R, .1, 1)
    return f
