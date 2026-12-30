"""Blender modeling kit for the buildings. Units are studs, x = right, y = away from the street, z = up; the front looks at -y.
Every piece is a real closed mesh with soft edges. Pieces with the same material become one MeshPart (never above 19,000 triangles)."""
import difflib
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import nob, bpy
import numpy as np
from contextlib import contextmanager
from mathutils import Matrix as Mx, Vector as Vc
from mathutils.geometry import tessellate_polygon
import tex
HERE = os.path.dirname(os.path.abspath(__file__)); TD = nob.CACHE + '/textures/'
SIZE = dict(cobble=8, thatch=7, cookie=8, choco=5, checker=8, asphalt=8, panels=12, brick=8, plaster=12, tile=8, wood=5, planks=8, pavement=8, stone=8, ashlar=8, grass=14, dirt=12, sandy=14, gravel=8, water=22, field=8, road=12, sidewalk=8, plaza=8, snowy=14)      # studs that one texture covers
A = np.array; unit = lambda v: A(v, float) / (np.linalg.norm(v) + 1e-12)
class _Neon(dict):
    def __missing__(s, k):
        if k[:1] == '#' and len(k) == 7: return k       # own colour: neon:#3affb0
        raise KeyError(k)
NEON = _Neon(pink='#ff4fa3', cyan='#38d9ff', purple='#a04bff', green='#4dff7c', red='#ff3b30', orange='#ff7a12', yellow='#ffd53d', blue='#3b7bff', white='#fff6e6', ice='#a8e4ff')
AX = {0: (1, 2), 1: (0, 2), 2: (0, 1)}


def checkmat(m):
    """a wrong material name gives a list with the right names"""
    if m in _GOOD: return
    k, _, r = m.partition(':'); near = lambda L: ', '.join(difflib.get_close_matches(m, L, 6, .4)) or ', '.join(sorted(L)[:12])
    if k in ('neon', 'gem'):
        if r in NEON or (r[:1] == '#' and len(r) == 7) or (k == 'gem' and r in ('glass', 'mist')): _GOOD.add(m); return
        raise ValueError(f'"{m}" is not a material. {k}: colours: ' + ' '.join(NEON))
    if r:
        c = m if k != 'roof' or r.count(':') else m + ':0'
        if c in tex.CELL: _GOOD.add(m); return
        L = sorted({(x.rsplit(':', 1)[0] if x.startswith('roof:') else x) for x in tex.CELL}); same = [x for x in L if x.startswith(k + ':')]
        raise ValueError(f'"{m}" is not a material. ' + (f'{k}: colours: ' + ' '.join(x.split(':', 1)[1] for x in same) if same else 'Kinds with a colour: ' + ' '.join(sorted({x.split(':')[0] for x in L})) + ' neon gem'))
    if m in ('glass', 'glow', 'lamp', 'mirror', 'tint') or m in ALLM(): _GOOD.add(m); return
    raise ValueError(f'"{m}" is not a material. Close names: {near(ALLM())}. Colours are written like paint:red, cloth:navy, metal:iron. All names: references/materials.md')
_GOOD = set()
def ALLM(): import tex_map; return [x for x in list(tex.ALL) + list(tex_map.MAPT) if x != 'palette']


class Kit:
    warp = None      # optional function that bends points (world space)
    def __init__(s, name, seed=1): s.name, s.g, s.M, s.part, s.r, s.info, s.lights = name, {}, [np.eye(4)], ['House'], random.Random(seed), {}, []
    # ---------------------------------------------------------------- frames and storage
    @contextmanager
    def at(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, k=1, part=None):
        m = Mx.Translation((x, y, z)) @ Mx.Rotation(math.radians(rz), 4, 'Z') @ Mx.Rotation(math.radians(rx), 4, 'X') @ Mx.Rotation(math.radians(ry), 4, 'Y') @ (Mx.Scale(k, 4) if not isinstance(k, tuple) else Mx.Diagonal((*k, 1)))
        s.M.append(s.M[-1] @ A(m)); s.part.append(part or s.part[-1])
        if part: s.info[part] = s.M[-1][:3, 3].copy()
        try: yield s
        finally: s.M.pop(); s.part.pop()
    def add(s, mat, P, F, N, UV=None, fit=True):
        """P points, F faces (index tuples), N one normal per point. UV in studs (palette colours: any size, it is fitted)"""
        P, N = A(P, float), A(N, float); M = s.M[-1]; W = P @ M[:3, :3].T + M[:3, 3]; W = s.warp(W) if s.warp else W; L = np.linalg.inv(M[:3, :3]).T; Q = N @ L.T; Q /= np.linalg.norm(Q, axis=1, keepdims=True) + 1e-12
        if np.linalg.det(M[:3, :3]) < 0: F = [f[::-1] for f in F]
        checkmat(mat); kind, _, rest = mat.partition(':')
        if kind in ('neon', 'gem'): UV = np.zeros((len(P), 2)); grp = f'{kind.title()}_{rest.title()}'
        elif rest:        # palette
            if kind == 'roof' and rest.count(':') == 0: mat += f':{s.r.randrange(8)}'
            c = tex.CELL[mat]; base = A([c % 16, 15 - c // 16], float)
            if UV is None: ax = np.abs(N).argmax(1); UV = np.stack([P[np.arange(len(P)), [AX[a][0] for a in ax]], P[np.arange(len(P)), [AX[a][1] for a in ax]]], 1); fit = True
            UV = A(UV, float)
            if fit: lo, e = UV.min(0), np.ptp(UV, axis=0) + 1e-9; k = np.minimum(1 / 5, .74 / e); room = .76 - e * k; UV = (UV - lo) * k + .12 + A([s.r.random(), s.r.random()]) * np.maximum(room, 0)
            else: UV = .10 + UV * .80
            UV = (base + UV) / 16; grp = 'Metal' if kind == 'metal' else 'Leaves' if kind == 'leaf' else 'Roof' if kind == 'roof' else 'Paint'
        elif mat in ('glass', 'glow', 'lamp', 'mirror', 'tint'): UV = np.zeros((len(P), 2)) if UV is None else A(UV, float); grp = {'glass': 'Glass', 'glow': 'Glow_Window', 'lamp': 'Glow_Lamp', 'mirror': 'Mirror', 'tint': 'Tint'}[mat]
        else:
            z = SIZE[mat.split('_')[0]]
            if UV is None: ax = np.abs(Q).argmax(1); UV = np.stack([W[np.arange(len(P)), [AX[a][0] for a in ax]], W[np.arange(len(P)), [AX[a][1] for a in ax]]], 1)
            UV = A(UV, float) / z; grp = mat
        g = s.g.setdefault((s.part[-1], grp), [[], [], [], [], 0]); o = g[4]; g[0].append(W); g[1] += [tuple(i + o for i in f) for f in F]; g[2].append(Q); g[3].append(UV); g[4] += len(P)
    def light(s, x, y, z, e=1.0, r=14, col=(1, .82, .58)):
        """warm light; e = strength, r = reach in studs"""
        s.lights.append((*(s.M[-1] @ (x, y, z, 1))[:3], e, r, col))
    def solid(s, mat, P, F, N, UV=None, **k):
        """same as add, but turns the faces outside when they look inside"""
        P, N = A(P, float), A(N, float); F = turn(P, N, F); Q = P - P.mean(0); v = 0
        for f in F: a = Q[f[0]]; v += sum(np.dot(a, np.cross(Q[f[i]], Q[f[i + 1]])) for i in range(1, len(f) - 1))
        if v < 0: F = [f[::-1] for f in F]; N = -N
        s.add(mat, P, F, N, UV, **k)
    # ---------------------------------------------------------------- basic shapes
    def box(s, x, y, z, w, d, h, mat, r=.05, grain=None):
        """soft-edged box: x, y = middle, z = bottom"""
        e = A([w, d, h], float) / 2; c = A([x, y, z + e[2]]); r = min(r, *(e * .45)); P, N, ix = [], [], {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = A([sx, sy, sz])
                    for a in range(3): p = q * (e - r); p[a] = q[a] * e[a]; n = np.zeros(3); n[a] = q[a]; ix[sx, sy, sz, a] = len(P); P.append(p); N.append(n)
        F = []; S2 = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for a in range(3):
            b_, c_ = (a + 1) % 3, (a + 2) % 3
            for q in (-1, 1): f = [ix[tuple(np.eye(3, dtype=int)[a] * q + np.eye(3, dtype=int)[b_] * u + np.eye(3, dtype=int)[c_] * v) + (a,)] for u, v in S2]; F.append(tuple(f if q > 0 else f[::-1]))
            for u in (-1, 1):       # edges that run along axis a
                for v in (-1, 1): k = lambda t, m: ix[tuple(np.eye(3, dtype=int)[a] * t + np.eye(3, dtype=int)[b_] * u + np.eye(3, dtype=int)[c_] * v) + (m,)]; f = (k(-1, b_), k(1, b_), k(1, c_), k(-1, c_)); F.append(f if u * v < 0 else f[::-1])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): f = tuple(ix[sx, sy, sz, a] for a in range(3)); F.append(f if sx * sy * sz > 0 else f[::-1])
        P = A(P); N = A(N); UV = None
        if mat.startswith('wood') or (grain is not None and ':' not in mat):       # wood lines run along the longest side
            g = int(np.argmax(e)) if grain is None else grain; o = [i for i in range(3) if i != g]; ax = np.abs(N).argmax(1); UV = np.stack([P[:, g], np.where(ax == o[0], P[:, o[1]], P[:, o[0]])], 1); endg = ax == g; UV[endg] = P[endg][:, o] * .5; UV += A([s.r.uniform(0, 9), s.r.uniform(0, 9)])
        s.add(mat, P + c, F, N, UV)
    def beam(s, p, q, w, h, mat, r=.04, up=(0, 0, 1), ext=0):
        """soft-edged bar from p to q"""
        p, q = A(p, float), A(q, float); y = unit(q - p); p, q = p - y * ext, q + y * ext; L = np.linalg.norm(q - p); u = A(up, float)
        if abs(np.dot(u, y)) > .98: u = A([0, 1., 0]) if abs(y[1]) < .9 else A([1., 0, 0])
        x = unit(np.cross(y, u)); z = np.cross(x, y); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, (p + q) / 2; s.M.append(s.M[-1] @ m); s.box(0, 0, -h / 2, w, L, h, mat, r); s.M.pop()
    def lathe(s, prof, mat, x=0, y=0, z=0, n=20, sharp=38, a0=0, turn=360, sy=1):
        """turn a (radius, height) line around z"""
        prof = A(prof, float)
        if max(prof[0][0], prof[-1][0]) < 1e-6 and sum(prof[i - 1][0] * prof[i][1] - prof[i][0] * prof[i - 1][1] for i in range(len(prof))) < 0: prof = prof[::-1]      # outside is always outside
        d = np.diff(prof, axis=0); L = np.linalg.norm(d, axis=1); keep = L > 1e-6; P, N, F, UV = [], [], [], []; nn = np.stack([d[:, 1], -d[:, 0]], 1) / (L[:, None] + 1e-12); m = len(d); full = turn >= 360; an = np.radians(a0 + turn * np.arange(n + 1) / n); run = np.r_[0, np.cumsum(L)]; R = max(prof[:, 0].max(), .01)
        def at(i, j):       # normal of segment i at its end j, blended with the neighbour when the edge is soft
            k = i + (1 if j else -1); return unit(nn[i] + nn[k]) if 0 <= k < m and keep[k] and np.dot(nn[i], nn[k]) > math.cos(math.radians(sharp)) else nn[i]
        for i in range(m):
            if not keep[i]: continue
            o = len(P)
            for j in (0, 1):
                q, w = prof[i + j], at(i, j)
                for t, a in enumerate(an): P.append((q[0] * math.cos(a), q[0] * math.sin(a) * sy, q[1])); N.append((w[0] * math.cos(a), w[0] * math.sin(a) / sy, w[1])); UV.append((a * R, run[i + j]))
            for t in range(n):
                a, b, c, e = o + t, o + t + 1, o + n + 2 + t, o + n + 1 + t
                if prof[i][0] < 1e-6: F.append((a, c, e))
                elif prof[i + 1][0] < 1e-6: F.append((a, b, e))
                else: F.append((a, b, c, e))
        s.add(mat, A(P) + (x, y, z), F, N, UV)
    def cyl(s, x, y, z, r, h, mat, n=18, r2=None, ch=.04):
        r2 = r if r2 is None else r2; ch = min(ch, r * .4, r2 * .4, h * .3); s.lathe([(0, 0), (r - ch, 0), (r, ch), (r2, h - ch), (r2 - ch, h), (0, h)], mat, x, y, z, n)
    def ball(s, x, y, z, rx, ry, rz, mat, n=14, m=8):
        P, N, F, UV = [], [], [], []
        for i in range(m + 1):
            for j in range(n + 1): a, b = math.pi * i / m, 2 * math.pi * j / n; u = A([math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), -math.cos(a)]); P.append(u * (rx, ry, rz) + (x, y, z)); N.append(u / (rx, ry, rz)); UV.append((j / n, i / m))
        for i in range(m):
            for j in range(n):
                a, b, c, d = i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j; F.append((a, c, d) if i == 0 else (a, b, d) if i == m - 1 else (a, b, c, d))
        s.add(mat, P, F, N, UV, fit=False)
    def tube(s, path, r, mat, n=8, closed=False, cap=True):
        """round wire or pipe along a path; r may be a list"""
        path = A(path, float); m = len(path); R = np.broadcast_to(r, m); T = [unit((path[(i + 1) % m] if closed or i < m - 1 else path[i]) - (path[i - 1] if closed or i else path[i])) for i in range(m)]; u = unit(np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0))); P, N, UV, F = [], [], [], []; run = 0
        for i in range(m):
            q = u - T[i] * np.dot(u, T[i]); u = unit(q) if i == 0 or np.linalg.norm(q) > .5 else unit(np.cross(w, T[i])); w = np.cross(T[i], u); run += np.linalg.norm(path[i] - path[i - 1]) if i else 0
            for j in range(n + 1): a = 2 * math.pi * j / n; k = u * math.cos(a) + w * math.sin(a); P.append(path[i] + k * R[i]); N.append(k); UV.append((run, j / n * .6))
        for i in range(m if closed else m - 1):
            for j in range(n): a, b = i * (n + 1) + j, ((i + 1) % m) * (n + 1) + j; F.append((a, a + 1, b + 1, b))
        if cap and not closed:
            for i, q in ((0, -1), (m - 1, 1)): o = len(P); P += [P[i * (n + 1) + j] for j in range(n)]; N += [T[i] * q] * n; UV += [UV[i * (n + 1)]] * n; f = tuple(o + j for j in range(n)); F.append(f if q > 0 else f[::-1])
        s.add(mat, P, F, N, UV)
    def sweep(s, prof, path, up, mat, closed=False, sharp=30, cap=True, inner=False):
        """pull a profile (out, up) along a flat path with clean corners: mouldings, frames, gutters"""
        prof = A(prof, float); path = A(path, float); up = unit(up); m, k = len(path), len(prof); c = path.mean(0); d = [unit(path[(i + 1) % m] - path[i]) for i in range(m if closed else m - 1)]; out = [np.cross(q, up) for q in d]
        if closed and sum(np.dot(o, path[i] - c) for i, o in enumerate(out)) < 0: out = [-o for o in out]
        area = sum(prof[i][0] * prof[(i + 1) % k][1] - prof[(i + 1) % k][0] * prof[i][1] for i in range(k)); prof = prof if area > 0 else prof[::-1]; pn = [unit((prof[(i + 1) % k] - prof[i])[::-1] * (1, -1)) for i in range(k)]; C = math.cos(math.radians(sharp)); nor = lambda i, j: unit(pn[i] + pn[(i + (1 if j else -1)) % k]) if np.dot(pn[i], pn[(i + (1 if j else -1)) % k]) > C else pn[i]
        mit = []
        for i in range(m):
            a, b = (out[i - 1], out[i % len(out)]) if closed else (out[max(i - 1, 0)], out[min(i, m - 2)]); mit.append((a + b) / (1 + np.dot(a, b)))
        P, N, UV, F = [], [], [], []; run = 0; per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([prof, prof[:1]]), axis=0), axis=1))]
        for i in range(len(d)):
            j = (i + 1) % m; L = np.linalg.norm(path[j] - path[i])
            for q in range(k):
                o = len(P); a, b = prof[q], prof[(q + 1) % k]; na, nb = nor(q, 0), nor(q, 1)
                for e, mm, rr in ((i, mit[i], run), (j, mit[j], run + L)):
                    for p, w, pp in ((a, na, per[q]), (b, nb, per[q + 1])): P.append(path[e] + mm * p[0] + up * p[1]); N.append(out[i] * w[0] + up * w[1]); UV.append((rr, pp))
                F.append((o, o + 1, o + 3, o + 2))
            run += L
        if cap and not closed:
            tr = tessellate_polygon([[Vc((*p, 0)) for p in prof]])
            for i, q in ((0, -1), (m - 1, 1)): o = len(P); P += [path[i] + mit[i] * p[0] + up * p[1] for p in prof]; N += [d[min(i, m - 2)] * q] * k; UV += [tuple(p) for p in prof]; t = []; [t.append(tuple(o + x for x in f)) for f in tr]; F += [f if np.dot(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]), N[f[0]]) > 0 else f[::-1] for f in t]
        s.solid(mat, P, F, N, UV)
    def plate(s, outline, t, mat, holes=(), side=None, back=None, uvrot=False):
        """flat shape in the x-z plane with thickness: front at y=0 looks at -y, back at y=t. outline and holes are (x, z) lists"""
        L = [list(map(tuple, outline))] + [list(map(tuple, h)) for h in holes]; ar = lambda q: sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))); L = [q if (ar(q) > 0) == (i == 0) else q[::-1] for i, q in enumerate(L)]; fl = [p for q in L for p in q]; tr = tessellate_polygon([[Vc((p[0], p[1], 0)) for p in q] for q in L]); tr = [f if (fl[f[1]][0] - fl[f[0]][0]) * (fl[f[2]][1] - fl[f[0]][1]) - (fl[f[2]][0] - fl[f[0]][0]) * (fl[f[1]][1] - fl[f[0]][1]) > 0 else f[::-1] for f in tr]; n = len(fl)
        s.add(mat, [(x, 0, z) for x, z in fl], [tuple(f) for f in tr], [(0, -1, 0)] * n)
        if back != '': s.add(back or mat, [(x, t, z) for x, z in fl], [tuple(f[::-1]) for f in tr], [(0, 1, 0)] * n)
        P, N, F, UV = [], [], [], []; 
        for q in L:
            run = 0
            for i in range(len(q)):
                a, b = q[i], q[(i + 1) % len(q)]; o = len(P); e = math.dist(a, b); nn = unit((b[1] - a[1], 0, -(b[0] - a[0]))); P += [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], t, b[1]), (a[0], t, a[1])]; N += [nn] * 4; UV += [(run, 0), (run + e, 0), (run + e, t), (run, t)]; F.append((o, o + 1, o + 2, o + 3)); run += e
        if side != '': s.add(side or mat, P, F, N, UV if side else None)
    def soft(s, outline, t, mat, r=.06):
        """like plate, but with a soft front edge"""
        q = A(outline, float); ar = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))); q = q if ar > 0 else q[::-1]; n = len(q); e = [unit(q[(i + 1) % n] - q[i]) for i in range(n)]; no = [A([v[1], -v[0]]) for v in e]; mi = [(no[i - 1] + no[i]) / max(.35, 1 + np.dot(no[i - 1], no[i])) for i in range(n)]; inn = A([q[i] - mi[i] * r for i in range(n)]); tr = tessellate_polygon([[Vc((*p, 0)) for p in inn]]); P = [(x, 0, z) for x, z in inn]; N = [(0, -1, 0)] * n; c2 = lambda a, b: a[0] * b[1] - a[1] * b[0]; F = [tuple(f) if c2(inn[f[1]] - inn[f[0]], inn[f[2]] - inn[f[0]]) > 0 else tuple(f[::-1]) for f in tr]; o = n
        for i in range(n):
            j = (i + 1) % n; w = lambda k: unit(no[i] + (no[k] if np.dot(no[i], no[k]) > .8 else 0)); a, b = w(i - 1), w(j)
            P += [(*q[i][:1], r, q[i][1]), (*q[j][:1], r, q[j][1]), (q[j][0], t, q[j][1]), (q[i][0], t, q[i][1])]; N += [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])]; F += [(o, o + 1, o + 2, o + 3), (i, j, o + 1, o)]; o += 4
        P += [(x, t, z) for x, z in q]; N += [(0, 1, 0)] * n; F += [tuple(o + x for x in f[::-1]) for f in F[:len(tr)]]; s.add(mat, P, F, N)
    def sheet(s, fn, nu, nv, mat, both=True, t=.03, uv=None, look=None):
        """cloth: fn(u, v) with u, v 0..1 gives a point"""
        G = A([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float); du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; ix = lambda j, i: j * (nu + 1) + i; F = [(ix(j, i), ix(j, i + 1), ix(j + 1, i + 1), ix(j + 1, i)) for j in range(nv) for i in range(nu)]; UV = uv or [(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; P = G.reshape(-1, 3); Q = N.reshape(-1, 3); Q = -Q if look is not None and (Q @ A(look, float)).sum() < 0 else Q; s.add(mat, P + Q * t / 2, F, Q, UV)
        if both: s.add(mat, P - Q * t / 2, [f[::-1] for f in F], -Q, UV)
    _txt = {}
    def text(s, t, x, y, z, h, mat, depth=.16, font='LuckiestGuy', width=None, align='CENTER', bevel=.025):
        """real 3D letters; h = height of the capitals, z = bottom line, front at y"""
        key = (t, font, round(depth / h, 3))
        if nob.FAKE: s._txt[key] = nob.letters(t, font, 0, HERE)
        if key not in s._txt:
            c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.font = bpy.data.fonts.load(f'{HERE}/fonts/{font}.ttf', check_existing=True); c.resolution_u = 2; c.extrude = .1; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = A([v.co[:] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; Q = A([p.normal[:] for p in me.polygons]); bpy.data.objects.remove(o); s._txt[key] = (V, F, Q)
        V, F, Q = s._txt[key]; lo, hi = V.min(0), V.max(0); k = h / (hi[1] - lo[1]); kx = min(k, width / (hi[0] - lo[0])) if width else k; P, N, G = [], [], []
        for f, q in zip(F, Q):
            if q[2] < -.5: continue
            o = len(P); P += [((V[i][0] - (lo[0] + hi[0]) / 2) * kx, -(V[i][2] / .1 + 1) / 2 * depth, (V[i][1] - lo[1]) * k) for i in f]; N += [(q[0], -q[2], q[1])] * len(f); G.append(tuple(range(o, o + len(f))))
        W = (hi[0] - lo[0]) * kx; P = A(P) + (x + (0 if align == 'CENTER' else W / 2), y, z); s.add(mat, P, G, N); return W
    # ---------------------------------------------------------------- to Blender
    def tris(s): return {k: sum(len(f) - 2 for f in g[1]) for k, g in s.g.items()}
    def finish(s, limit=19000):
        """one Blender object per part and material, split when it is too big"""
        if not nob.FAKE and not os.environ.get('RBX_NO_CALM'): import calm; calm.calm(s, sys.modules[__name__])
        out = []; col = None if nob.FAKE else bpy.context.scene.collection
        for (part, grp), g in s.g.items():
            P, N, UV = np.vstack(g[0]), np.vstack(g[2]), np.vstack(g[3]); F = g[1]
            if grp != 'pavement': F = [f for f in F if max(P[i][2] for i in f) > -.015]; P[:, 2] = np.maximum(P[:, 2], -.02)      # nothing under the ground
            if not F: continue      # a part that is completely under the ground
            F = turn(P, N, F)
            T = np.cumsum([len(f) - 2 for f in F]); k = max(1, math.ceil(T[-1] / limit)); cut = np.searchsorted(T, T[-1] * np.arange(1, k) / k); piv = s.info.get(part, np.zeros(3))
            for i, ff in enumerate(np.split(np.arange(len(F)), cut)):
                if nob.FAKE: L = [F[q] for q in ff]; nm = (f'{part}_{grp}' if part != 'House' else grp) + (f'_{i + 1}' if k > 1 else ''); out.append(dict(name=f'{s.name}__{nm}', mat=grp, P=P - piv, N=N, UV=UV, F=L, at=piv)); continue
                L = [F[q] for q in ff]; use, inv = np.unique(np.concatenate([A(f) for f in L]), return_inverse=True); at = np.cumsum([0] + [len(f) for f in L]); me = bpy.data.meshes.new('m'); me.from_pydata((P[use] - piv).tolist(), [], [tuple(int(x) for x in inv[at[j]:at[j + 1]]) for j in range(len(L))]); ord_ = np.concatenate([A(f) for f in L]); u = me.uv_layers.new(name='UVMap')
                if len(me.loops) == len(ord_): u.data.foreach_set('uv', UV[ord_].astype('f').ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set(N[ord_].tolist())
                nm = (f'{part}_{grp}' if part != 'House' else grp) + (f'_{i + 1}' if k > 1 else ''); o = bpy.data.objects.new(f'{s.name}__{nm}', me); me.name = o.name; o.location = piv; me.materials.append(material(grp)); col.objects.link(o); out.append(o)
        return out


def turn(P, N, F):
    """make every face look to the side its normals look to"""
    F = list(F); by = {}
    for i, f in enumerate(F): by.setdefault(len(f), []).append(i)
    for n, L in by.items():
        I = A([F[i] for i in L]); Q = P[I]; c = Q - Q.mean(1, keepdims=True); g = np.cross(c, np.roll(c, -1, 1)).sum(1); bad = (g * N[I].sum(1)).sum(1) < 0
        for i, b in zip(L, bad):
            if b: F[i] = F[i][::-1]
    return F


def material(grp):
    """Principled materials with real textures, so Roblox and Blender both read them"""
    pal = grp in ('Paint', 'Metal', 'Roof', 'Leaves'); name = 'Palette' if pal else {'Glow_Window': 'Glow_Window', 'Glow_Lamp': 'Glow_Lamp'}.get(grp, grp)
    if grp in ('Glass', 'Mirror', 'Tint', 'Glow_Window', 'Glow_Lamp'):
        if name in bpy.data.materials: return bpy.data.materials[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = {'Glass': (.30, .46, .55), 'Mirror': (.75, .85, .92), 'Tint': (.030, .045, .070), 'Glow_Window': (1, .80, .50), 'Glow_Lamp': (1, .88, .66)}[grp]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .06 if grp in ('Glass', 'Mirror', 'Tint') else .5
        if grp == 'Glass': b.inputs['Alpha'].default_value = .09
        if 'Glow' in grp: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 1.5 if grp == 'Glow_Window' else 5
        return m
    if name in bpy.data.materials: return bpy.data.materials[name]
    if grp.split('_')[0] in ('Neon', 'Gem'):
        k, c = grp.split('_'); c = [(int(NEON[c.lower()][i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]; m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .5 if k == 'Neon' else .06
        if k == 'Neon': b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 1.35
        else: b.inputs['Alpha'].default_value = {'glass': .22, 'mist': .42}.get(grp.split('_')[1].lower(), .80); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = .18
        return m
    f = 'palette' if pal else grp; tex.need(f); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .4
    def img(kind, cs): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TD}{f}_{kind}.jpg', check_existing=True); t.image.colorspace_settings.name = cs; return t.outputs['Color']
    nt.links.new(img('color', 'sRGB'), b.inputs['Base Color']); nt.links.new(img('rough', 'Non-Color'), b.inputs['Roughness'])
    if os.path.exists(f'{TD}{f}_metal.jpg'): nt.links.new(img('metal', 'Non-Color'), b.inputs['Metallic'])
    if os.path.exists(f'{TD}{f}_normal.jpg'): q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('normal', 'Non-Color'), q.inputs['Color']); nt.links.new(q.outputs['Normal'], b.inputs['Normal'])
    return m
