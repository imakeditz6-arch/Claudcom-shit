"""nob.py: finds Blender. When Blender (bpy) cannot be installed, small stand-ins are used,
so buildings, rooms and props still work: they are saved as .glb and drawn by soft.py."""
import sys, types, math, os
import numpy as np
CACHE = os.environ.get('RBX_CACHE') or os.path.join(os.path.expanduser('~'), '.cache', 'rbx'); os.makedirs(CACHE + '/textures', exist_ok=True); os.makedirs(CACHE + '/calm', exist_ok=True)
FAKE = False
try:
    if os.environ.get('RBX_NO_BLENDER'): raise ImportError
    import bpy, mathutils
except Exception:
    FAKE = True
    class Matrix(np.ndarray):
        def __new__(c, a): return np.asarray(a, float).view(c)
        def __array_finalize__(s, o): pass
        @staticmethod
        def Translation(v): m = np.eye(4); m[:3, 3] = v; return Matrix(m)
        @staticmethod
        def Rotation(a, n, ax): c, s = math.cos(a), math.sin(a); m = np.eye(4); i, j = {'X': (1, 2), 'Y': (2, 0), 'Z': (0, 1)}[ax]; m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return Matrix(m[:n, :n])
        @staticmethod
        def Scale(k, n): m = np.eye(n) * k; m[3, 3] = 1; return Matrix(m)
        @staticmethod
        def Diagonal(v): return Matrix(np.diag(v))
    class Vector(np.ndarray):
        def __new__(c, a): return np.asarray(a, float).view(c)
        def __array_finalize__(s, o): pass
        x = property(lambda s: float(s[0])); y = property(lambda s: float(s[1])); z = property(lambda s: float(s[2])); length = property(lambda s: float(np.linalg.norm(s)))
        def normalized(s): return Vector(np.asarray(s) / (np.linalg.norm(s) + 1e-12))
        def cross(s, o): return Vector(np.cross(np.asarray(s), np.asarray(o)))
        def dot(s, o): return float(np.dot(np.asarray(s), np.asarray(o)))
    def tessellate_polygon(loops):
        """outline + holes -> triangles (indices count through all loops)"""
        L = [np.array([tuple(p)[:3] for p in q], float) for q in loops]; P3 = np.vstack(L); e = np.ptp(P3, 0); ax = np.argsort(e)[1:]; ax.sort(); P = P3[:, ax]; n = np.cumsum([0] + [len(q) for q in L]); ar = lambda ix: .5 * sum(P[ix[i], 0] * P[ix[(i + 1) % len(ix)], 1] - P[ix[(i + 1) % len(ix)], 0] * P[ix[i], 1] for i in range(len(ix)))
        try:      # shapely does this well when it is there
            import shapely; from shapely.geometry import Polygon
            pg = Polygon(P[n[0]:n[1]], [P[n[i]:n[i + 1]] for i in range(1, len(L))]); key = {tuple(np.round(p, 7)): i for i, p in reversed(list(enumerate(P)))}; T = [tuple(key[tuple(np.round(c, 7))] for c in t.exterior.coords[:3]) for t in shapely.constrained_delaunay_triangles(pg).geoms]
            if pg.is_valid and abs(sum(abs((P[b] - P[a])[0] * (P[c] - P[a])[1] - (P[b] - P[a])[1] * (P[c] - P[a])[0]) for a, b, c in T) / 2 - pg.area) < 1e-6 * (1 + pg.area): return [t if ar(t) > 0 else t[::-1] for t in T]
        except Exception: pass
        out = list(range(n[0], n[1])); out = out if ar(out) > 0 else out[::-1]; H = []
        for i in range(1, len(L)): h = list(range(n[i], n[i + 1])); H.append(h if ar(h) < 0 else h[::-1])
        cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        def hit(a, b, c, d):
            if max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0]) or max(a[1], b[1]) < min(c[1], d[1]) or max(c[1], d[1]) < min(a[1], b[1]): return False
            return cr(a, b, c) * cr(a, b, d) < -1e-14 and cr(c, d, a) * cr(c, d, b) < -1e-14
        for h in sorted(H, key=lambda h: -P[h][:, 0].max()):      # join every hole to the outline with the shortest free line
            best = None; rest = [q for q in H if q is not h]; E = [(q[i], q[(i + 1) % len(q)]) for q in [out, h] + rest for i in range(len(q))]
            for d, i, j in sorted((float(((P[a] - P[b]) ** 2).sum()), i, j) for i, a in enumerate(out) for j, b in enumerate(h))[:400]:
                a, b = out[i], h[j]
                if not any(hit(P[a], P[b], P[u], P[v]) for u, v in E if u not in (a, b) and v not in (a, b)): best = (i, j); break
            if best is None: continue
            i, j = best; out = out[:i + 1] + h[j:] + h[:j + 1] + out[i:]
        T = []; ix = out[:]; guard = 0
        while len(ix) > 3 and guard < 20000:
            guard += 1; ok = False
            for i in range(len(ix)):
                a, b, c = ix[i - 1], ix[i], ix[(i + 1) % len(ix)]
                if cr(P[a], P[b], P[c]) <= 1e-13: continue
                q = [ix[k] for k in range(len(ix)) if ix[k] not in (a, b, c) and cr(P[ix[k - 1]], P[ix[k]], P[ix[(k + 1) % len(ix)]]) <= 1e-13]
                if q:
                    Q = P[q]; f = lambda u, v: (v[0] - u[0]) * (Q[:, 1] - u[1]) - (v[1] - u[1]) * (Q[:, 0] - u[0]); far = np.all([np.abs(Q - P[k]).max(1) > 1e-9 for k in (a, b, c)], 0)
                    if (far & (f(P[a], P[b]) >= -1e-12) & (f(P[b], P[c]) >= -1e-12) & (f(P[c], P[a]) >= -1e-12)).any(): continue
                T.append((a, b, c)); ix.pop(i); ok = True; break
            if not ok:
                k = next((i for i in range(len(ix)) if abs(cr(P[ix[i - 1]], P[ix[i]], P[ix[(i + 1) % len(ix)]])) <= 1e-13), 0); ix.pop(k)
        if len(ix) == 3: T.append(tuple(ix))
        return T
    bpy = types.ModuleType('bpy'); mathutils = types.ModuleType('mathutils'); g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = tessellate_polygon; mathutils.Matrix, mathutils.Vector, mathutils.geometry = Matrix, Vector, g; sys.modules.update({'bpy': bpy, 'mathutils': mathutils, 'mathutils.geometry': g})
_t = {}
def letters(t, font, dh, here):
    """3D letters without Blender: (points, faces, normals) like bpy text, width x, height y, depth z -.1 .. .1"""
    k = (t, font)
    if k not in _t:
        from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; from shapely.geometry import Polygon; from shapely.ops import unary_union
        S = [Polygon(q[:-1]).buffer(0) for q in TextPath((0, 0), t, size=1, prop=FontProperties(fname=f'{here}/fonts/{font}.ttf')).to_polygons(closed_only=True) if len(q) > 3]; S.sort(key=lambda p: -p.area); sh = None
        for p in S: sh = p if sh is None else sh.difference(p) if sh.contains(p.representative_point()) else sh.union(p)
        P, F, N = [], [], []; V = lambda q: [(x, y, 0) for x, y in q]
        for g_ in getattr(sh, 'geoms', [sh]):
            g_ = g_.simplify(.004); L = [list(g_.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in g_.interiors]; fl = [p for q in L for p in q]
            for f in mathutils.geometry.tessellate_polygon([V(q) for q in L]):
                o = len(P); a = [fl[i] for i in f]; ar = (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]) - (a[1][1] - a[0][1]) * (a[2][0] - a[0][0]); a = a if ar > 0 else a[::-1]; P += [(x, y, .1) for x, y in a]; F.append((o, o + 1, o + 2)); N.append((0, 0, 1))
            for h, q in enumerate(L):
                s = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))); q = q if (s > 0) == (h == 0) else q[::-1]
                for i in range(len(q)): a, b = q[i], q[(i + 1) % len(q)]; o = len(P); d = np.array([b[1] - a[1], -(b[0] - a[0])]); d = d / (np.linalg.norm(d) + 1e-12); P += [(*a, -.1), (*b, -.1), (*b, .1), (*a, .1)]; F.append((o, o + 1, o + 2, o + 3)); N.append((d[0], d[1], 0))
        _t[k] = (np.array(P), F, N)
    return _t[k]
