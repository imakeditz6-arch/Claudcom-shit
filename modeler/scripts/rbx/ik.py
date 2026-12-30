"""Item kit: swords, weapons and adventure items. Same shapes as the building kit, but every item gets its own baked texture set
(color, normal, roughness, metalness) made from steel, leather, gold, wood ... with worn edges and soft dirt in the corners.
z = up (blades point up), x = width, the front looks at -y. The hand holds the item at (0, 0, 0)."""
import bpy, math, os, sys, time, random
import numpy as np
from mathutils import Vector as Vc
from mathutils.geometry import delaunay_2d_cdt
import shapely.geometry as sg, shapely.affinity as sa, shapely.ops as so
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bk
A, unit = np.array, bk.unit; HERE = os.path.dirname(os.path.abspath(__file__)); cs, sn = math.cos, math.sin; rad = math.radians; pi = math.pi
bk.NEON.update(glass='#e4f6ff', mist='#8a55ff', lava='#ff4a0a', navy='#2540ff', gold='#ffb52e', magenta='#ff3df0', lime='#b6ff3d', teal='#2ff0c8', violet='#7a4dff', emerald='#1fd66b', ruby='#ff1f3d', sapphire='#1f6bff', amber='#ff9d1f', rose='#ff7ab8')
C = dict(brown='#5b3217', tan='#a8713f', black='#17171c', red='#8f1420', blue='#1d3a8a', green='#1f5a34', purple='#4a2280', white='#e8e4da', navy='#141f45', crimson='#6d0f1c', teal='#0f5c66', grey='#565a63', cream='#e9d9b4', orange='#c4581a', pink='#e87fae', sky='#5aa9e0', yellow='#e0a81e', oak='#a9713a', walnut='#5e3820', dark='#33211a', honey='#c98d47', birch='#d8b98a', ash='#8f8372', slate='#3c4150', gold='#d49a2a', hot='#d8202c', lime='#7cc23a', mint='#8fdcc0', choco='#4a2816', bark='#4b3626', royal='#2a3fb8', violet='#7a3fd0', snow='#f4f6fa', ink='#0c0d12', rose='#c0506a', sand='#c9a56b', moss='#5d7a35', ice='#a9dcf2')
METAL = dict(steel=('#aeb6c2', '#f2f6fb', .30), edge=('#dfe5ec', '#ffffff', .17), dsteel=('#4b515e', '#aab2c0', .36), bsteel=('#3b3d47', '#a9afbf', .30), gold=('#f0b23c', '#ffe9a3', .24), rgold=('#dd8650', '#ffd2ac', .26), silver=('#cfd4dc', '#ffffff', .20), bronze=('#8f5a28', '#e0a866', .36), iron=('#3f434b', '#8b929e', .48), copper=('#b4592c', '#f5a878', .32), red=('#8e1722', '#ff7b72', .28), blue=('#1f4fa8', '#9cc6ff', .26), purple=('#4b2391', '#c3a0ff', .28), teal=('#167078', '#9ff0ec', .28), green=('#1f7a45', '#a8f5c0', .28), rust=('#7a4527', '#c98a55', .62), white=('#e6ebf2', '#ffffff', .22), rose=('#d58aa8', '#ffe0ee', .24))
hx = lambda h: (*[(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)], 1)


# ================================================================== the kit
def autosmooth(P, F, sharp=32):
    """normals from the faces, with crisp edges where the angle is sharp"""
    P = A(P, float); fn, at = [], {}
    for i, f in enumerate(F):
        q = P[list(f)]; c = q - q.mean(0); n = np.cross(c, np.roll(c, -1, 0)).sum(0); fn.append(n)
        for v in f: at.setdefault(v, []).append(i)
    fu = [unit(n) for n in fn]; co = cs(rad(sharp)); P2, N2, F2, ix = [], [], [], {}
    for i, f in enumerate(F):
        g = []
        for v in f:
            n = unit(sum(fn[j] for j in at[v] if fu[i] @ fu[j] > co)); k = (v, *np.round(n, 2))
            if k not in ix: ix[k] = len(P2); P2.append(P[v]); N2.append(n)
            g.append(ix[k])
        F2.append(tuple(g))
    return A(P2), F2, A(N2)


class Item(bk.Kit):
    def __init__(s, name, seed=1): super().__init__(name, seed); s.m = {}; s.pics = {}
    def add(s, mat, P, F, N, UV=None, fit=True):
        if mat.split(':')[0] in ('neon', 'gem'): return super().add(mat, P, F, N, UV, fit)
        P, N = A(P, float), A(N, float); M = s.M[-1]; W = P @ M[:3, :3].T + M[:3, 3]; W = s.warp(W) if s.warp else W; L = np.linalg.inv(M[:3, :3]).T; Q = N @ L.T; Q /= np.linalg.norm(Q, axis=1, keepdims=True) + 1e-12
        if np.linalg.det(M[:3, :3]) < 0: F = [f[::-1] for f in F]
        F = bk.turn(W, Q, F); g = s.m.setdefault((s.part[-1], mat), [[], [], [], 0]); o = g[3]; g[0].append(W); g[1] += [tuple(int(i) + o for i in f) for f in F]; g[2].append(Q); g[3] += len(P)
    hard = False
    def tube(s, path, r, mat, n=8, closed=False, cap=True):
        """short paths become soft curves; thin strings and s.hard keep their corners"""
        R = r if np.ndim(r) else [r] * len(path)
        if not closed and not s.hard and 3 <= len(path) <= 9 and max(R) >= .02:
            Q = A(path, float); k = 5; m = len(Q); o = []
            for i in range(m - 1):
                p0, p1, p2, p3 = Q[max(i - 1, 0)], Q[i], Q[i + 1], Q[min(i + 2, m - 1)]
                for j in range(k): t = j / k; o.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            path = [tuple(p) for p in o + [Q[-1]]]; r = list(np.interp(np.linspace(0, m - 1, len(path)), range(m), R))
        super().tube(path, r, mat, n, closed, cap)
    def mesh(s, mat, P, F, sharp=32): P2, F2, N2 = autosmooth(P, F, sharp); s.add(mat, P2, F2, N2)
    # ---------------------------------------------------------------- shapes for weapons
    def blade(s, z0, z1, w, c=None, th=.07, mats=('steel', 'edge'), kind='double', full=(.34, .22, .0, .72), n=44, bev=.60, y=0, gmat=None, ease=1.0):
        """w(t), c(t) = half width and middle line, th = half thickness (number or function); full = groove (depth, half width, from, to)"""
        c = c or (lambda t: 0); T = th if callable(th) else (lambda t: th); ts = np.linspace(0, 1, n) ** ease; z = lambda t: z0 + (z1 - z0) * t; fd, fw, f0, f1 = full or (0, .2, 0, 1); rows = []; cen = A([[c(t), z(t)] for t in ts]); d = np.gradient(cen, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); d[-1] = d[-2] if n > 2 else d[-1]
        for i, t in enumerate(ts):
            W, h = max(w(t), .003), T(t); g = fd * max(0, min(1, (t - f0) / .02 + (f0 <= 0))) * max(0, min(1, (f1 - t) / .05)); x = A([d[i][1], -d[i][0]])
            if kind == 'double': pr = [(-1, 0), (-bev, .72), (-fw - .10, 1.0), (-fw, 1 - g), (0, 1 - g * 1.12), (fw, 1 - g), (fw + .10, 1.0), (bev, .72), (1, 0)]
            else: pr = [(-1, .0), (-1, .62), (-.88, .82), (-.62, .92 - g * 0), (-.52, .94 - g), (-.30, .94 - g), (-.20, .99), (bev - .12, .60), (1, 0)]
            up = [(cen[i][0] + x[0] * W * a, -h * b, cen[i][1] + x[1] * W * a) for a, b in pr]; dn = [(p[0], -p[1], p[2]) for p in up[1:-1][::-1]]; rows.append(up + dn)
        k = len(rows[0]); P = A([p for r in rows for p in r]) + (0, y, 0); F = {0: [], 1: [], 2: []}; m = k // 2
        for i in range(n - 1):
            for j in range(k):
                q = j if j < m else k - 1 - j; kd = (1 if q in (0, 7) else 2 if q in (2, 3, 4, 5) and gmat and f0 <= ts[i] <= f1 else 0) if kind == 'double' else (1 if q == 7 else 0); a, b = i * k + j, i * k + (j + 1) % k; F[kd].append((a, b, b + k, a + k))
        F[0] += [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]
        P2, F2, N2 = autosmooth(P, sum(F.values(), []), 14); o = 0; s_ = []
        for kd in (0, 1, 2):
            m_ = len(F[kd]); s_.append(F2[o:o + m_]); o += m_
        [s.add((mats[0], mats[1], gmat)[kd], P2, ff, N2) for kd, ff in enumerate(s_) if ff]
    @staticmethod
    def thick_tips(v, dist, keep, bd):
        """a triangle with all three corners on the sharp border would be thin as paper: it gets a middle point"""
        L = []; v, dist = v.tolist(), dist.tolist()
        for t in keep:
            if max(dist[i] for i in t) > 1e-6: L.append(t); continue
            c = [sum(v[i][q] for i in t) / 3 for q in (0, 1)]; k = len(v); v.append(c); dist.append(bd.distance(sg.Point(c))); L += [(t[0], t[1], k), (t[1], t[2], k), (t[2], t[0], k)]
        return A(v), A(dist), L
    def relief(s, poly, prof, mat, y=0, rings=(.02, .05, .1), sharp=30, two=True, emat=None, tol=.002, zmap=None):
        """flat outline (shapely, x-z) with a rounded or sharpened border: prof(distance to the border) = half thickness"""
        for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
            if g.is_empty or g.area < 1e-5: continue
            g = sg.polygon.orient(g.simplify(tol)); g = g.segmentize(.16) if s.warp else g; rings = [q for a, c in zip((0, *rings), rings) for q in (np.linspace(a, c, 1 + max(1, math.ceil((c - a) / .075)))[1:] if c - a > .10 else [c])]; V, E, D = [], [], []; ring0 = []
            def put(r, dist):
                p = [q[:2] for q in list(r.coords)[:-1]]
                if len(p) < 3: return
                o = len(V); V.extend(p); D.extend([dist] * len(p)); E.extend((o + i, o + (i + 1) % len(p)) for i in range(len(p)))
                if dist == 0: ring0.append((o, len(p)))
            [put(r, 0) for r in (g.exterior, *g.interiors)]
            for d in rings:
                q = g.buffer(-d, join_style=1, quad_segs=3).simplify(tol * 1.5); q = q.segmentize(.2) if s.warp else q
                for h in (q.geoms if hasattr(q, 'geoms') else [q]):
                    if not h.is_empty: [put(r, d) for r in (h.exterior, *h.interiors)]
            v, e, f, ov, oe, of = delaunay_2d_cdt([Vc(p) for p in V], E, [], 0, 1e-6); v = A([list(p) for p in v]); dist = A([D[o[0]] if o else None for o in ov], object); bd = g.boundary; dist = A([bd.distance(sg.Point(p)) if q is None else q for p, q in zip(v, dist)], float); keep = [t for t in f if g.contains(sg.Point(v[list(t)].mean(0)))]; v, dist, keep = (v, dist, keep) if prof(0) > 1e-4 else Item.thick_tips(v, dist, keep, bd); n = len(v); h = A([prof(x) for x in dist]); h = h if zmap is None else h * A([zmap(*p) for p in v]); fr = np.stack([v[:, 0], y - h, v[:, 1]], 1); bk_ = np.stack([v[:, 0], y + (h if two else 0 * h), v[:, 1]], 1); P = np.vstack([fr, bk_]); F1, F2 = [], []
            for t in keep: a = v[list(t)]; t = t if (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]) - (a[1][1] - a[0][1]) * (a[2][0] - a[0][0]) > 0 else t[::-1]; (F2 if emat and min(dist[list(t)]) < rings[0] * .5 else F1).append(tuple(t)); (F2 if emat and min(dist[list(t)]) < rings[0] * .5 else F1).append(tuple(i + n for i in t[::-1]))
            if prof(0) > 1e-4:
                rep = {o: i for i, os_ in enumerate(ov) for o in os_}
                for o, m in ring0:
                    for i in range(m): a, b = rep[o + i], rep[o + (i + 1) % m]; F1.append((b, a, a + n, b + n) if a != b else (a, a, a))
                F1 = [q for q in F1 if len(set(q)) > 2]
            else:       # knife edge: front and back share the border
                m_ = {i + n: i for i in range(n) if dist[i] < 1e-6}; F1, F2 = [[tuple(m_.get(i, i) for i in q) for q in L] for L in (F1, F2)]
            P2, G, N2 = autosmooth(P, F1 + F2, sharp); s.add(mat, P2, G[:len(F1)], N2); [s.add(emat, P2, G[len(F1):], N2) for _ in (0,) if F2]
    def coil(s, z0, z1, r, turns, mat, wr=.05, k=1.0, sy=1.0, n=14, hand=1, ph=0, taper=None, flat=1.0):
        """cord wound around a grip"""
        m = max(8, int(turns * n)); t = np.linspace(0, 1, m); R = (lambda q: r) if taper is None else taper; s.tube([(R(q) * cs(hand * 2 * pi * turns * q + ph), R(q) * sy * sn(hand * 2 * pi * turns * q + ph), z0 + (z1 - z0) * q) for q in t], wr, mat, 6)
    def grip(s, z0, z1, r, mat='leather:brown', sy=.82, turns=9, bulge=.10, wr=None):
        """leather grip: soft belly shape with a wound strap"""
        f = lambda q: r * (1 + bulge * sn(pi * q)); s.lathe([(0, z0)] + [(f(q) * .97, z0 + (z1 - z0) * q) for q in np.linspace(0, 1, 12)] + [(0, z1)], mat, n=20, sy=sy, sharp=70); wr = wr or (z1 - z0) / turns * .34; s.coil(z0 + wr, z1 - wr, r, turns, mat, wr, sy=sy, taper=lambda q: f(q) - wr * .45)
    def ito(s, z0, z1, a, b_, mat, core='leather:white', nx=8, band=.10):
        """Japanese diamond wrap over a pale core"""
        s.lathe([(0, z0), (a * .93, z0), (a * .93, z1), (0, z1)], core, n=24, sy=b_ / a); L = z1 - z0
        for h in (1, -1):
            for ph in (0, pi):
                m = nx * 12 + 1; R = [];
                for i in range(m):
                    t = i / (m - 1); q = h * pi * nx * t + ph; lift = 1.0 + .10 * (1 if (sn(q * 2) * h > 0) else 0) + .05 * abs(cs(q)); R.append((a * lift * cs(q), b_ * lift * sn(q), z0 + band / 2 + (L - band) * t))
                R = A(R); T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); o = A([[p[0] / a ** 2, p[1] / b_ ** 2, 0] for p in R]); o /= np.linalg.norm(o, axis=1, keepdims=True); u = np.cross(T, o); w, t_ = band / 2, .020; P = []
                for i in range(m): P += [R[i] + u[i] * w * x + o[i] * t_ * y for x, y in ((-1, 0), (-.7, 1), (0, 1.15), (.7, 1), (1, 0), (0, -.8))]
                F = [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(m - 1) for j in range(6)] + [tuple(range(6)), tuple(range((m - 1) * 6, m * 6))[::-1]]; q = A(P); n0 = A([q[f[0]] for f in F[:6]]); s.solidmesh(mat, P, F, 50)
    def solidmesh(s, mat, P, F, sharp=32):
        """closed mesh of unknown direction: turned outside, then shaded"""
        P = A(P, float); v = sum(np.dot(P[f[0]], np.cross(P[f[i]], P[f[i + 1]])) for f in F for i in range(1, len(f) - 1)); s.mesh(mat, P, [f[::-1] for f in F] if v < 0 else F, sharp)
    def gemcut(s, x, y, z, r, mat, n=8, h=.55, ax='y', sz=1.0, back=.3):
        """cut stone that looks to the front (ax='y') or up (ax='z')"""
        P = [(0, 0, h * r)] ; R1, R2 = r * .58, r
        P += [(R1 * cs(2 * pi * (i + .5) / n), R1 * sn(2 * pi * (i + .5) / n), h * r) for i in range(n)] + [(R2 * cs(2 * pi * i / n), R2 * sn(2 * pi * i / n), h * r * .35) for i in range(n)] + [(R2 * cs(2 * pi * i / n), R2 * sn(2 * pi * i / n), 0) for i in range(n)] + [(0, 0, -back * r)]
        a, b_, c = lambda i: 1 + i % n, lambda i: 1 + n + i % n, lambda i: 1 + 2 * n + i % n; F = [(0, a(i), a(i + 1)) for i in range(n)] + [(a(i), b_(i), b_(i + 1)) for i in range(n)] + [(a(i), b_(i + 1), a(i + 1)) for i in range(n)] + [(b_(i), c(i), c(i + 1), b_(i + 1)) for i in range(n)] + [(c(i), 1 + 3 * n, c(i + 1)) for i in range(n)]
        P = A(P); P = np.stack([P[:, 0], -P[:, 2], P[:, 1] * sz], 1) if ax == 'y' else P * (1, sz, 1); s.solidmesh(mat, P + (x, y, z), F, 5)
    def crys(s, p, d, L, r, mat, n=6, tip=.35, base=.75):
        """crystal from p towards d"""
        p, d = A(p, float), unit(d); u = unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))); v = np.cross(d, u); ring = lambda q, R: [p + d * q + (u * cs(2 * pi * i / n + .3) + v * sn(2 * pi * i / n + .3)) * R for i in range(n)]; P = [p] + ring(0, r * base) + ring(L * (1 - tip), r) + [p + d * L]; F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i) for i in range(n)] + [(1 + n + i, 1 + n + (i + 1) % n, 1 + 2 * n) for i in range(n)]; s.solidmesh(mat, P, F, 5)
    def horn(s, path, r0, r1, mat, n=12, ring=0, sy=1.0, pw=1.0):
        """tapered curved horn or claw; ring > 0 adds ridges"""
        m = len(path); t = np.linspace(0, 1, m); s.tube(path, [(r0 + (r1 - r0) * q ** pw) * (1 + (ring and .10 * abs(sn(q * ring * pi)))) for q in t], mat, n)
    def rune(s, x, y, z, h, i, mat, w=.03, flip=1):
        """glowing rune number i, made of small bars"""
        R = [[(0, 0, 0, 1), (0, 1, .5, .7), (0, .6, .5, .3)], [(0, 0, 0, 1), (.5, 0, .5, 1), (0, .6, .5, .4)], [(.25, 0, .25, 1), (0, .75, .25, 1), (.25, 1, .5, .75)], [(0, 0, .5, .5), (.5, .5, 0, 1), (0, .5, .5, .5)], [(0, 0, 0, 1), (0, 1, .5, .6), (.5, .6, 0, .4), (0, .4, .5, 0)], [(.25, 0, .25, 1), (0, .3, .5, .7)], [(0, .5, .25, 1), (.25, 1, .5, .5), (.5, .5, .25, 0), (.25, 0, 0, .5)], [(0, 0, 0, 1), (.5, 0, .5, 1), (0, 1, .5, .5), (0, .5, .5, 1)]][i % 8]
        for a, b_, c, d in R: s.beam((x + (a - .25) * h, y, z + b_ * h), (x + (c - .25) * h, y, z + d * h), .03, w, mat, .004, up=(0, 0, 1), ext=w * .3) if False else s._bar((x + (a - .25) * h, z + b_ * h), (x + (c - .25) * h, z + d * h), y, w, mat)
    def _bar(s, p, q, y, w, mat, t=.03):
        p, q = A(p), A(q); d = unit(q - p); n = A([-d[1], d[0]]) * w / 2; p, q = p - d * w * .4, q + d * w * .4; o = [p - n, q - n, q + n, p + n]; s.M.append(s.M[-1] @ A([[1, 0, 0, 0], [0, 1, 0, y - t / 2], [0, 0, 1, 0], [0, 0, 0, 1.]])); s.plate([tuple(a) for a in o], t, mat); s.M.pop()
    # ---------------------------------------------------------------- to Blender, with baked textures
    def tris(s): return {**{k: sum(len(f) - 2 for f in g[1]) for k, g in s.m.items()}, **super().tris()}
    def finish(s, size=1024, bake=True, out=None, smp=12, limit=19000):
        obs = []
        for part in dict.fromkeys(k[0] for k in s.m): obs += s._body(part, size, bake, out, smp)
        for (part, grp), g in s.g.items():
            o = mesh_ob(f'{s.name}__{grp}' if part == 'House' else f'{s.name}__{part}_{grp}', np.vstack(g[0]), bk.turn(np.vstack(g[0]), np.vstack(g[2]), g[1]), np.vstack(g[2])); o.data.materials.append(bk.material(grp)); o.data.uv_layers.new(name='UVMap'); obs.append(o)
        return obs
    def _body(s, part, size, bake, out, smp):
        P, F, N, I = [], [], [], []; o = 0; mats = []
        for (pt, mat), g in s.m.items():
            if pt != part: continue
            if mat not in mats: mats.append(mat)
            p, n = np.vstack(g[0]), np.vstack(g[2]); key = np.round(p, 5); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); ln = []
            for f in g[1]:
                w = [int(inv[i]) for i in f]; q = [(a, b) for j, (a, b) in enumerate(zip(w, f)) if a != w[j - 1]]
                if len({a for a, _ in q}) < 3: continue
                F.append(tuple(a + o for a, _ in q)); N += [n[b] for _, b in q]; I.append(mats.index(mat))
            P.append(u); o += len(u)
        nm = s.name + '__' + ('Body' if part == 'House' else part); ob = mesh_ob(nm, np.vstack(P), F, None, N); me = ob.data; [me.materials.append(proc(m, s)) for m in mats]; me.polygons.foreach_set('material_index', I[:len(me.polygons)]); unwrap(ob, size)
        if bake: bake_all(ob, size, out, nm, smp)
        return [ob]


def mesh_ob(name, P, F, N=None, LN=None):
    me = bpy.data.meshes.new(name); use = np.unique(np.concatenate([A(f) for f in F])); re = np.full(len(P), -1); re[use] = np.arange(len(use)); me.from_pydata(P[use].tolist(), [], [tuple(int(re[i]) for i in f) for f in F]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ln = LN if LN is not None else [N[i] for f in F for i in f]
    if len(ln) == len(me.loops): me.normals_split_custom_set([tuple(x) for x in ln])
    else: print('   !! faces lost in', name, len(ln), len(me.loops))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def unwrap(ob, size):
    vl = bpy.context.view_layer; [o.select_set(False) for o in vl.objects]; ob.select_set(True); vl.objects.active = ob; ob.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); T = [time.time()]
    bpy.ops.uv.smart_project(angle_limit=rad(58), island_margin=0, area_weight=.3, correct_aspect=False, scale_to_bounds=False, margin_method='SCALED'); T.append(time.time())
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); T.append(time.time()); bpy.ops.uv.pack_islands(rotate=True, margin=.0025, margin_method='ADD', shape_method='CONCAVE'); T.append(time.time()); bpy.ops.object.mode_set(mode='OBJECT')
    if os.environ.get('TIME'): print('   unwrap', np.round(np.diff(T), 1), len(ob.data.polygons))


# ================================================================== procedural materials
class G:
    """small helper to write node graphs in one line"""
    def __init__(s, nt): s.t = nt
    def n(s, kind, out=0, **k):
        d = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items():
            if a[0] == 'i' and (a[1].isupper() or a[1].isdigit()):
                q = d.inputs[int(a[1:]) if a[1:].isdigit() else a[1:].replace('_', ' ')]
                if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
                else: q.default_value = v
            else: setattr(d, a, v)
        return d.outputs[out]
    def math(s, op, a, b=0., c=0., clamp=False): return s.n('Math', operation=op, i0=a, i1=b, i2=c, use_clamp=clamp)
    def mix(s, f, a, b, blend='MIX'): d = s.t.nodes.new('ShaderNodeMix'); d.data_type = 'RGBA'; d.blend_type = blend; [(s.t.links.new(v, d.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(d.inputs[i], 'default_value', v)) for i, v in ((0, f), (6, a), (7, b))]; return d.outputs[2]
    def ramp(s, f, a, b): return s.n('MapRange', iValue=f, iFrom_Min=a, iFrom_Max=b, interpolation_type='SMOOTHSTEP')
    def noise(s, v, sc, det=4, st=(1, 1, 1), dist=0): m = s.n('Mapping', iVector=v, iScale=st); return s.n('TexNoise', iVector=m, iScale=sc, iDetail=det, iDistortion=dist)
    def voro(s, v, sc, st=(1, 1, 1), feat='F1', rnd=1.0): m = s.n('Mapping', iVector=v, iScale=st); return s.n('TexVoronoi', iVector=m, iScale=sc, iRandomness=rnd, feature=feat)
def proc(name, kit=None):
    key = 'P_' + name
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = G(nt); kind, _, rest = name.partition(':'); cn, _, dr = rest.partition(':'); v = g.n('TexCoord', 3); ge = nt.nodes.new('ShaderNodeNewGeometry'); bv = g.n('Bevel', samples=6, iRadius=.028); dt = g.n('VectorMath', 1, operation='DOT_PRODUCT', i0=bv, i1=ge.outputs['Normal']); edge = g.ramp(dt, .995, .80); ao = g.n('AmbientOcclusion', 1, samples=8, iDistance=.22); big = g.noise(v, 2.6, 5); fine = g.noise(v, 16, 6); st = {'x': (.10, 1, 1), 'y': (1, .10, 1), '': (1, 1, .10), 'z': (1, 1, .10)}[dr if dr in 'xyz' else '']; bump, hs, met = None, .0, 0.
    if kind in METAL or kind == 'm':
        c, e, r = METAL[cn if kind == 'm' else kind]; c, e = hx(c), hx(e); br = g.noise(v, 46, 5, st); sc = g.ramp(g.noise(v, 30, 2, (1, .9, .06), 1.5), .66, .74); met = 1.0 if kind != 'iron' else .85; dk = tuple(q * .52 for q in c[:3]) + (1,)
        col = g.mix(g.ramp(big, .30, .72), tuple(q * .80 for q in c[:3]) + (1,), c); col = g.mix(g.math('MULTIPLY', br, .28), col, dk); wear = g.math('MULTIPLY', edge, g.ramp(fine, .25, .55)); col = g.mix(g.math('MULTIPLY', wear, .85), col, e); col = g.mix(g.math('MULTIPLY', sc, .35), col, e)
        rough = g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', big, .5), .30), g.math('ADD', r, g.math('MULTIPLY', br, .10))); rough = g.math('SUBTRACT', rough, g.math('MULTIPLY', wear, .10)); bump, hs = g.math('ADD', g.math('MULTIPLY', br, .30), g.math('ADD', g.math('MULTIPLY', sc, -.4), g.math('MULTIPLY', big, .5))), .05
        if kind in ('iron', 'dsteel') : bump, hs = g.math('ADD', g.voro(v, 9, feat='SMOOTH_F1'), g.math('MULTIPLY', fine, .3)), .22
        dirt = tuple(q * .16 for q in c[:3]) + (1,)
    else:
        c = hx(C.get(cn, '#888888') if kind != 'hex' else '#' + cn); li = tuple(min(1, q * 1.7 + .03) for q in c[:3]) + (1,); dk = tuple(q * .45 for q in c[:3]) + (1,); dirt = tuple(q * .22 for q in c[:3]) + (1,)
        if kind == 'leather': cell = g.voro(v, 46, feat='SMOOTH_F1'); col = g.mix(g.ramp(big, .3, .7), dk, c); col = g.mix(g.ramp(fine, .45, .75), col, li); col = g.mix(g.math('MULTIPLY', edge, .55), col, li); rough = g.math('ADD', .56, g.math('MULTIPLY', fine, .22)); bump, hs = g.math('ADD', g.math('MULTIPLY', cell, 1.2), g.math('MULTIPLY', fine, .8)), .28
        elif kind == 'wood': w1 = g.noise(v, 11, 6, st, 1.2); w2 = g.noise(v, 44, 4, tuple(.5 * q if q < 1 else q for q in st)); q = g.math('ADD', g.math('MULTIPLY', w1, .7), g.math('MULTIPLY', w2, .3)); col = g.mix(g.ramp(q, .34, .66), dk, li); col = g.mix(.42, col, c); col = g.mix(g.math('MULTIPLY', edge, .5), col, li); rough = g.math('ADD', .46, g.math('MULTIPLY', q, .25)); bump, hs = q, .30
        elif kind == 'cloth': wx = g.n('TexWave', 1, iVector=v, iScale=16, wave_type='BANDS', bands_direction='X'); wz = g.n('TexWave', 1, iVector=v, iScale=16, wave_type='BANDS', bands_direction='Z'); q = g.math('MULTIPLY', wx, wz); col = g.mix(g.ramp(big, .3, .7), tuple(x * .75 for x in c[:3]) + (1,), c); col = g.mix(g.math('MULTIPLY', q, .25), col, li); rough = .85; bump, hs = q, .20
        elif kind == 'stone': cr = g.ramp(g.voro(v, 2.4, feat='DISTANCE_TO_EDGE'), .05, .0); q = g.math('ADD', big, g.math('MULTIPLY', fine, .6)); col = g.mix(g.ramp(q, .55, 1.05), dk, c); col = g.mix(g.math('MULTIPLY', edge, .7), col, li); col = g.mix(g.math('MULTIPLY', cr, .5), col, dirt); rough = .82; bump, hs = g.math('SUBTRACT', q, g.math('MULTIPLY', cr, .6)), .45
        elif kind == 'bone': w1 = g.noise(v, 14, 6, st, .8); col = g.mix(g.ramp(w1, .35, .7), hx('#b59a6a'), hx('#efe6cf')); col = g.mix(g.math('MULTIPLY', edge, .6), col, hx('#fffbee')); rough = g.math('ADD', .42, g.math('MULTIPLY', w1, .25)); bump, hs = w1, .28; dirt = hx('#4a3218')
        elif kind == 'horn': w1 = g.noise(v, 10, 6, st, .8); col = g.mix(g.ramp(w1, .3, .7), dk, c); col = g.mix(g.math('MULTIPLY', edge, .7), col, li); rough = g.math('ADD', .34, g.math('MULTIPLY', w1, .25)); bump, hs = w1, .25
        elif kind == 'paper': col = g.mix(g.ramp(big, .35, .7), hx('#c79a5a'), hx('#ecd3a0')); col = g.mix(g.math('MULTIPLY', g.ramp(fine, .5, .8), .4), col, hx('#b0834a')); rough = .85; bump, hs = fine, .12; dirt = hx('#6b4520')
        else: col = g.mix(g.ramp(big, .3, .75), tuple(q * .86 for q in c[:3]) + (1,), c); wear = g.math('MULTIPLY', edge, g.ramp(fine, .30, .6)); col = g.mix(g.math('MULTIPLY', wear, .75), col, li); rough = g.math('ADD', .30 if kind == 'lac' else .5, g.math('MULTIPLY', big, .12)); bump, hs = fine, .03
    if kit and name in kit.pics:       # a painted picture on a flat part: x0, z0, w, h in the item, axis
        path, x0, y0, w, h, ax = kit.pics[name]; sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v, sp.inputs[0]); a, b_ = sp.outputs['XYZ'.index(ax[0].upper())], sp.outputs['XYZ'.index(ax[1].upper())]; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path, check_existing=True); im.extension = 'EXTEND'; nt.links.new(g.n('CombineXYZ', iX=g.math('DIVIDE', g.math('SUBTRACT', a, x0), w), iY=g.math('DIVIDE', g.math('SUBTRACT', b_, y0), h)), im.inputs[0]); col = g.mix(im.outputs['Alpha'], col, im.outputs['Color'])
    k = g.ramp(ao, .18, .88); col = g.mix(k, dirt, col); em = nt.nodes.new('ShaderNodeEmission'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); o = nt.nodes.new('ShaderNodeOutputMaterial'); mk = lambda x: x if isinstance(x, bpy.types.NodeSocket) else g.n('Value') if False else x
    for so_, tag in ((col, 'color'), (rough, 'rough'), (met, 'metal')):
        r_ = nt.nodes.new('NodeReroute'); r_.name = tag
        if isinstance(so_, bpy.types.NodeSocket): nt.links.new(so_, r_.inputs[0])
        else: d = nt.nodes.new('ShaderNodeValue'); d.outputs[0].default_value = float(so_); nt.links.new(d.outputs[0], r_.inputs[0])
    nt.links.new(g.n('Bump', iHeight=bump, iStrength=min(1, hs * 2.2), iDistance=.03), bs.inputs['Normal']); em.name, bs.name, o.name = 'EM', 'BS', 'OUT'; return m


# ================================================================== baking
def fill_gaps(im):
    """empty places between the parts get the nearest colour, so thin tips never turn black"""
    from scipy.ndimage import distance_transform_edt as edt; from PIL import Image as Im
    a = np.asarray(im.convert('RGBA')); ix = edt(a[..., 3] < 128, return_distances=False, return_indices=True); return Im.fromarray(a[ix[0], ix[1]][..., :3])
def bake_all(ob, size, out, nm, smp=12):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.bake.margin = 10; sc.render.bake.use_selected_to_active = False; vl = bpy.context.view_layer; [o.select_set(False) for o in vl.objects]; ob.select_set(True); vl.objects.active = ob; mats = list(ob.data.materials); im = {}; os.makedirs(out, exist_ok=True)
    for tag, sp in (('color', smp), ('rough', 5), ('metal', 1), ('normal', 6)):
        i = bpy.data.images.new(f'{nm}_{tag}', size, size, alpha=True); i.generated_color = (0, 0, 0, 0); i.colorspace_settings.name = 'sRGB' if tag == 'color' else 'Non-Color'; im[tag] = i; sc.cycles.samples = sp
        for m in mats:
            nt = m.node_tree; t = nt.nodes.get('TARGET') or nt.nodes.new('ShaderNodeTexImage'); t.name = 'TARGET'; t.image = i; nt.nodes.active = t; o = nt.nodes['OUT']
            if tag == 'normal': nt.links.new(nt.nodes['BS'].outputs[0], o.inputs[0])
            else: nt.links.new(nt.nodes[tag].outputs[0], nt.nodes['EM'].inputs[0]); nt.links.new(nt.nodes['EM'].outputs[0], o.inputs[0])
        bpy.ops.object.bake(type='NORMAL' if tag == 'normal' else 'EMIT', margin=10); i.filepath_raw = f'{out}/{nm}_{tag}.png'; i.file_format = 'PNG'; i.save()
    from PIL import Image as Im
    for tag in im: p = f'{out}/{nm}_{tag}'; fill_gaps(Im.open(p + '.png')).save(p + '.jpg', quality=94, subsampling=0); os.remove(p + '.png')
    set_textures(ob, nm, out)
def set_textures(ob, nm, out, ext='jpg'):
    m = bpy.data.materials.get('M_' + nm) or bpy.data.materials.new('M_' + nm); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(tag, cs_): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{out}/{nm}_{tag}.{ext}'); t.image.colorspace_settings.name = cs_; return t.outputs[0]
    nt.links.new(img('color', 'sRGB'), b.inputs['Base Color']); nt.links.new(img('rough', 'Non-Color'), b.inputs['Roughness']); nt.links.new(img('metal', 'Non-Color'), b.inputs['Metallic']); q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('normal', 'Non-Color'), q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal']); ob.data.materials.clear(); ob.data.materials.append(m); ob.data.polygons.foreach_set('material_index', [0] * len(ob.data.polygons)); ob.data.update()


# ================================================================== the picture stage
def stage(sc, W, H, smp, th=1):
    import scene; scene.engine(sc, W, H, smp); sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(os.environ.get('EXP', -.1)); sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); g = G(nt); d = g.n('TexCoord', 0); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(d, sp.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(g.n('MapRange', iValue=sp.outputs[2], iFrom_Min=-1, iFrom_Max=1), r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = .0, 1.; e[0].color, e[1].color = (.20, .19, .21, 1), (.60, .76, 1.0, 1); [setattr(e.new(p), 'color', c) for p, c in ((.44, (.30, .30, .34, 1)), (.52, (.85, .88, .95, 1)), (.70, (.40, .52, .75, 1)))]
    b = nt.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value = 1.05; o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(r.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], o.inputs[0])
def soft_light(sc, p, t, size, e, col=(1, 1, 1), sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = Vc(p); o.rotation_euler = (Vc(t) - Vc(p)).to_track_quat('-Z', 'Y').to_euler(); return o
def lights(sc, c, R):
    """big soft windows left, right and behind, scaled to the item"""
    c = A(c); k = R * R; soft_light(sc, c + A([-1.9, -2.2, 1.6]) * R, c, 1.5 * R, 95 * k, (1, .97, .92), 2.6 * R); soft_light(sc, c + A([2.4, -1.2, .4]) * R, c, .8 * R, 42 * k, (.82, .90, 1), 3 * R); soft_light(sc, c + A([1.4, 2.2, 1.8]) * R, c, 1.4 * R, 90 * k, (1, .95, .88)); soft_light(sc, c + A([-1.8, 1.8, -.4]) * R, c, .6 * R, 36 * k, (.7, .82, 1), 3 * R)
