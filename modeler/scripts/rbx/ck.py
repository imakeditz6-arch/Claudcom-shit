"""Creature kit. A creature is sculpted from soft shapes that melt together (distance fields), turned into one smooth mesh,
painted per pixel, and gets real bones with weights, so it can walk, fly and look around. 1 unit = 1 stud. Front looks to -y, z = up."""
import bpy, math, os, sys, time, random
import numpy as np
from mathutils import Vector as Vc, Matrix as Mx
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import bk; from ik import mesh_ob, unwrap, G, hx
A = lambda *a, **k: np.array(*a, **k); cs, sn, rad, pi = math.cos, math.sin, math.radians, math.pi
unit = lambda v: A(v, float) / (np.linalg.norm(v) + 1e-12)
def rgb(h): return A([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2 if isinstance(h, str) else A(h, float)
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
_lat = np.random.default_rng(5).random((32, 32, 32)).astype('f4')
def noise(P, f=1.0, det=3, st=(1, 1, 1)):
    """soft 3D noise 0..1"""
    from scipy.ndimage import map_coordinates as mc
    v = np.zeros(len(P)); a = 1.0; t = 0; P = P * A(st)
    for i in range(det): v += a * mc(_lat, ((P * f * 2 ** i + 7.3 * i) % 32).T, order=1, mode='grid-wrap'); t += a; a *= .5
    return v / t
def rotm(rx=0, ry=0, rz=0): return A(Mx.Rotation(rad(rz), 3, 'Z') @ Mx.Rotation(rad(ry), 3, 'Y') @ Mx.Rotation(rad(rx), 3, 'X'))


# ------------------------------------------------------------------ distance functions
def d_ell(P, c, r, R):
    q = P - c; q = q if R is None else q @ R; a = np.sqrt(((q / r) ** 2).sum(-1)); b = np.sqrt(((q / (r * r)) ** 2).sum(-1)) + 1e-9; return a * (a - 1) / b
def d_cone(P, a, b, r1, r2, flat):
    """round cone from a to b; flat = (axis, factor) squeezes it"""
    ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1 / l2; pa = P - a
    if flat is not None: u, f = flat; w = pa @ u; w0 = (ba @ u); t = (pa @ ba) * il2; pa = pa + (w - np.clip(t, 0, 1) * w0)[..., None] * u * (1 / f - 1)
    y = pa @ ba; z = y - l2; x = pa * l2 - ba * y[..., None]; x2 = (x * x).sum(-1); y2 = y * y * l2; z2 = z * z * l2; k = np.sign(rr) * rr * rr * x2; a2 = max(a2, 1e-6)
    d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1; m1 = np.sign(z) * a2 * z2 > k; m2 = ~m1 & (np.sign(y) * a2 * y2 < k); d = np.where(m1, np.sqrt(np.maximum(x2 + z2, 0)) * il2 - r2, d); d = np.where(m2, np.sqrt(np.maximum(x2 + y2, 0)) * il2 - r1, d); return d * (flat[1] ** .5 if flat is not None else 1)
def d_box(P, c, h, r, R): q = P - c; q = q if R is None else q @ R; q = np.abs(q) - (h - r); return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25


class Creature:
    def __init__(s, name, look='fur', seed=1): s.name, s.look, s.pr, s.hd, s.bones, s.paint, s.r, s.act, s.neon = name, look, [], [], {}, [], random.Random(seed), {}, []; s.tris = 13000; s.res = 190; s.tf = [(np.zeros(3), 1.0)]
    def bone(s, n, a, b, parent=None): s.bones[n] = (s.T(a), s.T(b), parent); return n
    def T(s, p): o, k = s.tf[-1]; return A(p, float) * k + o
    def at(s, pivot, k=1.0, move=(0, 0, 0)):
        """everything inside gets k times bigger around the pivot"""
        import contextlib
        @contextlib.contextmanager
        def cm(): o, q = s.tf[-1]; p = A(pivot, float); s.tf.append(((p * (1 - k) + A(move, float)) * q + o, q * k)); yield s; s.tf.pop()
        return cm()
    def P(s, *fs):
        """paint patterns, written in the same coordinates as the shapes around them"""
        o, k = s.tf[-1]; s.paint += [(lambda P, N, C, f=f: f((P - o) / k, N, C)) for f in fs]
    def cw(s, col): o, k = s.tf[-1]; return (lambda P, f=col: f((P - o) / k)) if callable(col) else col
    # soft shapes -----------------------------------------------------
    def ell(s, c, r, col, bone, k=.15, rot=None, sub=False): q = s.tf[-1][1]; c = s.T(c); k = k * q; r = (A(r, float) if np.ndim(r) else A([r] * 3, float)) * q; R = rotm(*rot) if rot else None; col = s.cw(col); s.pr.append(dict(f=lambda P, c=A(c, float), r=r, R=R: d_ell(P, c, r, R), lo=A(c) - max(r), hi=A(c) + max(r), col=col, bone=bone, k=k, sub=sub))
    def box(s, c, h, r, col, bone, k=.1, rot=None, sub=False): q = s.tf[-1][1]; c = s.T(c); k = k * q; r = r * q; h = A(h, float) * q; col = s.cw(col); R = rotm(*rot) if rot else None; L = np.linalg.norm(h); s.pr.append(dict(f=lambda P, c=A(c, float), h=h, r=r, R=R: d_box(P, c, h, r, R), lo=A(c) - L, hi=A(c) + L, col=col, bone=bone, k=k, sub=sub))
    def cap(s, a, b, ra, rb, col, bone, k=.12, flat=None, sub=False):
        q = s.tf[-1][1]; a, b = s.T(a), s.T(b); ra, rb, k = ra * q, rb * q, k * q; col = s.cw(col); L = np.linalg.norm(b - a)
        if L <= abs(ra - rb) * 1.02: b = a + unit(b - a) * abs(ra - rb) * 1.03
        flat = (unit(flat[0]), flat[1]) if flat else None; m = max(ra, rb) * (max(1, flat[1]) if flat else 1); s.pr.append(dict(f=lambda P, a=a, b=b: d_cone(P, a, b, ra, rb, flat), lo=np.minimum(a, b) - m, hi=np.maximum(a, b) + m, col=col, bone=bone, k=k, sub=sub))
    def chain(s, pts, rs, col, bones, k=.12, flat=None):
        n = len(pts) - 1; cl = col if isinstance(col, list) else [col] * n; bn = bones if isinstance(bones, list) else [bones] * n
        for i in range(n): s.cap(pts[i], pts[i + 1], rs[i], rs[i + 1], cl[min(i, len(cl) - 1)], bn[min(i, len(bn) - 1)], k if i == 0 else max(.02, min(rs[i], rs[i + 1]) * .5), flat)
    def tuft(s, p, d, L, r, col, bone, k=.06, bend=(0, 0, -.25), flat=None): p, d = A(p, float), unit(d); m = p + d * L * .5; e = m + unit(d + A(bend)) * L * .5; s.cap(p, m, r, r * .62, col, bone, k, flat); s.cap(m, e, r * .62, r * .10, col, bone, .03, flat)
    # hard pieces: own small meshes that stay crisp -------------------
    def hard(s, P, F, N, col, bone, rough=.4, neon=None, sharp=None): o, k = s.tf[-1]; col = s.cw(col); s.hd.append(dict(P=A(P, float) * k + o, F=F, N=A(N, float), col=col, bone=bone, rough=rough, neon=neon))
    def kit(s, fn, col, bone, rough=.4, neon=None):
        """use the shape helpers of the building kit"""
        b = bk.Kit('x', 1); keep = b.add; out = []; b.add = lambda mat, P, F, N, UV=None, fit=True: out.append((A(P, float) @ b.M[-1][:3, :3].T + b.M[-1][:3, 3], F, A(N, float) @ np.linalg.inv(b.M[-1][:3, :3]))); fn(b)
        for P, F, N in out: s.hard(P, bk.turn(P, N, F), N, col, bone, rough, neon)
    def ball(s, c, r, col, bone, rough=.3, n=20, m=14, neon=None, rot=None):
        r = A(r, float) if np.ndim(r) else A([r] * 3, float); R = rotm(*rot) if rot else np.eye(3); P, N = [], []
        for j in range(m + 1):
            for i in range(n): a, e = 2 * pi * i / n, -pi / 2 + pi * j / m; u = A((cs(a) * cs(e), sn(a) * cs(e), sn(e))); P.append(A(c) + R @ (u * r)); N.append(R @ unit(u / r))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; F = [tuple(q for k_, q in enumerate(f) if not (q // n in (0, m) and q % n != 0 and False)) for f in F]; s.hard(P, F, N, col, bone, rough, neon)
    def horn(s, path, r0, r1, col, bone, n=12, ring=0, rough=.4, pw=1.0, neon=None, flat=None):
        q = spline(path, 6); m = len(q); t = np.linspace(0, 1, m); R = [(r0 + (r1 - r0) * u ** pw) * (1 + (ring and .10 * abs(sn(u * ring * pi)))) for u in t]; s.kit(lambda b: b.tube([tuple(p) for p in q], R, 'x', n), col, bone, rough, neon)
    def eye(s, c, d, rx, rz, iris='#3fa7ff', bone='head', dark='#0b1a33', slit=False, depth=.45, white='#ffffff', glow=False, up=(0, 0, 1), look=(0, 0)):
        """glossy eye: c = centre, d = where it looks"""
        d = unit(d); u = unit(np.cross(up, d)); v = np.cross(d, u); R = np.stack([u, d, v], 1); n, m = 26, 16; P, N = [], []
        for j in range(m + 1):
            for i in range(n): a, e = 2 * pi * i / n, -pi / 2 + pi * j / m; w = A((cs(a) * cs(e), sn(e), sn(a) * cs(e))); P.append(A(c) + R @ (w * (rx, min(rx, rz) * depth, rz))); N.append(R @ unit(w / (rx, min(rx, rz) * depth, rz)))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; ci, cd, cw = rgb(iris), rgb(dark), rgb(white); c0 = A(c, float); mx = 1 if c0[0] >= 0 else -1
        def col(Q):
            q = (Q - c0) @ R; x, y = q[:, 0] / rx - look[0], q[:, 2] / rz - look[1]; r = np.hypot(x, y * (rz / rx) ** .35); o = np.repeat(cw[None] * .97, len(Q), 0); a = smooth(y, -.55, .45)[:, None]; ir = ci * (1.25 - .95 * a) + cd * .55 * a; ir = np.minimum(ir, 1); px = x * (3.2 if slit else 1); pr = np.hypot(px, y * .92); t = lambda e0, e1, z: smooth(z, e0, e1)[:, None]
            o = o + (cd - o) * (1 - t(.80, .84, r)); o = o + (ir - o) * (1 - t(.70, .75, r)); o = o + (cd * .5 - o) * (1 - t(.36, .41, pr if slit else r)); sh = smooth(q[:, 2] / rz, .55, .95)[:, None]; o = o * (1 - .45 * sh)
            for hx_, hy, hr in ((-.24 * mx * 0 - .24, .30, .20), (.24, -.30, .10)): o = o + (1 - o) * (1 - t(hr * .9, hr * 1.1, np.hypot(x - hx_, (y - hy) * (rz / rx) ** .35)))
            return o
        s.hard(P, F, N, col if not glow else iris, bone, .06, 'x' if False else None)
    def wing(s, fn, nu, nv, col, bones, t=.03, rough=.6):
        """thin skin: fn(u, v) -> point; both sides"""
        P = A([[fn(u, v) for v in np.linspace(0, 1, nv + 1)] for u in np.linspace(0, 1, nu + 1)], float); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; w = nv + 1; F = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(nu) for j in range(nv)]; P0, N0 = P.reshape(-1, 3), N.reshape(-1, 3); m = len(P0); ed = [i * w for i in range(nu)] + [nu * w + j for j in range(nv)] + [i * w + nv for i in range(nu, 0, -1)] + [j for j in range(nv, 0, -1)]
        s.hard(np.vstack([P0 + N0 * t / 2, P0 - N0 * t / 2]), F + [tuple(i + m for i in f[::-1]) for f in F] + [(a, a + m, b + m, b)[::1] for a, b in zip(ed, ed[1:] + ed[:1])], np.vstack([N0, -N0]), col, bones, rough)
    # ---------------------------------------------------------------- evaluate
    def dist(s, P, each=False):
        D = np.full(len(P), 1e3); E = []
        for q in s.pr:
            d = q['f'](P)
            if q['sub']: D = -smin(-D, d, q['k']) if False else np.maximum(D, -d) + np.maximum(q['k'] - np.abs(D + d), 0) ** 2 / q['k'] * .25
            else: D = smin(D, d, q['k'])
            E.append(d)
        return (D, A(E)) if each else D
    def surface(s):
        from skimage.measure import marching_cubes
        lo, hi = np.min([q['lo'] for q in s.pr if not q['sub']], 0) - .12, np.max([q['hi'] for q in s.pr if not q['sub']], 0) + .12; h = float((hi - lo).max() / s.res); n = np.ceil((hi - lo) / h).astype(int) + 1; D = np.full(n, 9., 'f4'); ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]
        for q in s.pr:
            m = max(q['k'], .02) + 3 * h; a = np.maximum(((q['lo'] - m - lo) / h).astype(int), 0); b = np.minimum(np.ceil((q['hi'] + m - lo) / h).astype(int) + 1, n)
            if (b <= a).any(): continue
            g = np.stack(np.meshgrid(*[ax[i][a[i]:b[i]] for i in range(3)], indexing='ij'), -1); d = q['f'](g.reshape(-1, 3)).reshape(g.shape[:3]).astype('f4'); sl = tuple(slice(a[i], b[i]) for i in range(3)); o = D[sl]; D[sl] = np.maximum(o, -d) + np.maximum(q['k'] - np.abs(o + d), 0) ** 2 / q['k'] * .25 if q['sub'] else smin(o, d, q['k'])
        v, f, _, _ = marching_cubes(D, 0, spacing=(h,) * 3); return v + lo, f
    def grad(s, P, e=.012): return np.stack([s.dist(P + d) - s.dist(P - d) for d in np.eye(3) * e], 1)
    def base(s, P, N=None, soft=.05):
        """skin colour at points: soft mix of the nearest shapes, then the painted patterns"""
        out = np.zeros((len(P), 3)); I = [i for i, q in enumerate(s.pr) if not q['sub']]
        for a in range(0, len(P), 60000):
            p = P[a:a + 60000]; E = A([s.pr[i]['f'](p) for i in I]); w = np.exp(-(E - E.min(0)) / soft); w /= w.sum(0); c = np.zeros((len(p), 3))
            for j, i in enumerate(I): q = s.pr[i]['col']; c += w[j][:, None] * (q(p) if callable(q) else rgb(q))
            out[a:a + 60000] = c
        for f in s.paint: r = f(P, N, out); out = r if r is not None else out
        return out
    def weights(s, P, soft=.10):
        I = [i for i, q in enumerate(s.pr) if not q['sub']]; E = A([s.pr[i]['f'](P) for i in I]); w = np.exp(-(E - E.min(0)) / soft); B = {}
        for j, i in enumerate(I): b = s.pr[i]['bone']; B[b] = B.get(b, 0) + w[j]
        return B
    def seg(s, P, bones):
        """weights by distance to bones"""
        B = {}
        for b in bones: a, c, _ = s.bones[b]; d = c - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); B[b] = 1 / (np.linalg.norm(P - a - t[:, None] * d, axis=1) + .04) ** 4
        return B
    # ---------------------------------------------------------------- to Blender
    def build(s, out, size=1024):
        t0 = time.time(); v, f = s.surface(); me = bpy.data.meshes.new('hi'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f)) * 3); me.update(calc_edges=True); o = bpy.data.objects.new('hi', me); bpy.context.scene.collection.objects.link(o)
        nh = sum(sum(len(q) - 2 for q in h['F']) for h in s.hd if not h['neon']); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, max(3000, s.tris - (0 if getattr(s, 'two', 0) else nh)) / len(f)); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); P = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', P); P = P.reshape(-1, 3); F = [tuple(p.vertices) for p in e.polygons]; o.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.context.view_layer.update()
        for _ in range(2): g = s.grad(P); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; P = P - g * np.clip(s.dist(P), -.03, .03)[:, None]
        g = s.grad(P); N = g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9); n0 = len(P); W = [s.skin(P) if hasattr(s, 'skin') else s.weights(P)]; PP, FF, NN, mi, off = [P], list(F), [N], [0] * len(F), n0; hs = [h for h in s.hd if not h['neon']]
        for i, h in enumerate(hs): PP.append(h['P']); NN.append(h['N']); FF += [tuple(a + off for a in q) for q in h['F']]; mi += [i + 1] * len(h['F']); off += len(h['P']); W.append(s.seg(h['P'], h['bone']) if isinstance(h['bone'], list) else {h['bone']: np.ones(len(h['P']))})
        ob = s.make(s.name + '_Body', PP, FF, NN, W); ob['pid'] = 1; s.nf = len(F); me = ob.data; at = me.attributes.new('pid', 'INT', 'FACE'); mi2 = s._mi(mi, FF); at.data.foreach_set('value', mi2); t1 = time.time(); unwrap(ob, size); s.bake(ob, hs, size, out); obs = [ob]
        for k in dict.fromkeys(h['neon'] for h in s.hd if h['neon']):
            L = [h for h in s.hd if h['neon'] == k]; PP, FF, NN, W, off = [], [], [], [], 0
            for h in L: PP.append(h['P']); NN.append(h['N']); FF += [tuple(a + off for a in q) for q in h['F']]; off += len(h['P']); W.append({h['bone']: np.ones(len(h['P']))} if not isinstance(h['bone'], list) else s.seg(h['P'], h['bone']))
            q = s.make(f'{s.name}_Glow_{k}', PP, FF, NN, W); q.data.uv_layers.new(name='UVMap'); q.data.materials.append(bk.material('Neon_' + k.title())); obs.append(q)
        if hasattr(s, 'extra'): obs += s.extra(out)
        s.rig(obs); obs = s.halves(obs) if getattr(s, 'two', 0) else obs; getattr(s, 'big', 1) != 1 and s.enlarge(obs, s.big); print('   ', s.name, 'mesh', f'{t1 - t0:.0f}s', 'bake', f'{time.time() - t1:.0f}s', [sum(len(p.vertices) - 2 for p in q.data.polygons) for q in obs], flush=True); return obs
    def halves(s, obs):
        """big creature: soft body and hard pieces become two objects (each under 20,000 triangles), same picture"""
        import bmesh; a = obs[0]; T = [len(p.vertices) - 2 for p in a.data.polygons]; pid = [d.value for d in a.data.attributes['pid'].data]; cut = [s.nf]; n = 0; last = s.nf
        for i in range(s.nf, len(T)):       # whole pieces only, never more than 19,000 triangles in one object
            if i > s.nf and pid[i] != pid[i - 1]: last = i
            n += T[i]
            if n > 19000 and last > cut[-1]: cut.append(last); n = sum(T[last:i + 1])
        cut.append(len(T)); parts = [(a, 0, s.nf)]
        for k in range(len(cut) - 1): b = a.copy(); b.data = a.data.copy(); b.name = b.data.name = s.name + '_Armour' + (str(k + 1) if k else ''); bpy.context.scene.collection.objects.link(b); parts.append((b, cut[k], cut[k + 1]))
        for q, i0, i1 in parts:
            keep = lambda i: i0 <= i < i1
            me = q.data; nv = len(me.vertices); N = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); ok = [i for i in range(len(me.polygons)) if keep(i)]; lo = [l for i in ok for l in me.polygons[i].loop_indices]; N = N[lo]; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); st = set(ok); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in st], context='FACES'); bm.to_mesh(me); bm.free(); assert len(me.loops) == len(N); me.normals_split_custom_set([tuple(n) for n in N])
        return [q for q, _, _ in parts] + obs[1:]
    def enlarge(s, obs, K):
        """makes the finished creature K times bigger: points, bones and moves"""
        for q in obs: v = np.empty(len(q.data.vertices) * 3, 'f4'); q.data.vertices.foreach_get('co', v); q.data.vertices.foreach_set('co', v * K); q.data.update()
        vl = bpy.context.view_layer; [q.select_set(False) for q in vl.objects]; vl.objects.active = s.ao; s.ao.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); L = [(e, e.head * K, e.tail * K) for e in s.ao.data.edit_bones]
        for e, a, b in L: e.head, e.tail = a, b
        bpy.ops.object.mode_set(mode='OBJECT')
        for ac in bpy.data.actions:
            for ly in ac.layers:
                for sp in ly.strips:
                    for cb in sp.channelbags:
                        for fc in cb.fcurves:
                            if fc.data_path.endswith('.location'):
                                for k in fc.keyframe_points: k.co.y *= K; k.handle_left.y *= K; k.handle_right.y *= K
    def _mi(s, mi, FF): return [m for m, f in zip(mi, FF) if len(set(f)) > 2]
    def make(s, name, PP, FF, NN, W):
        P, N = np.vstack(PP), np.vstack(NN); FF = [f for f in FF if len(set(f)) > 2]; FF = [tuple(dict.fromkeys(f)) for f in FF]; ob = mesh_ob(name, P, FF, N); used = np.unique(np.concatenate([A(f) for f in FF])); re = np.full(len(P), -1); re[used] = np.arange(len(used)); names = list(s.bones); T = np.zeros((len(P), len(names))); o = 0
        for p, w in zip(PP, W):
            for b, x in w.items(): T[o:o + len(p), names.index(b)] += x
            o += len(p)
        ix = np.argsort(-T, axis=1)[:, 4:]; np.put_along_axis(T, ix, 0, 1); T /= T.sum(1, keepdims=True) + 1e-12; T[T < .02] = 0; T /= T.sum(1, keepdims=True) + 1e-12
        for j, b in enumerate(names):
            I = np.nonzero(T[:, j])[0]
            if not len(I): continue
            g = ob.vertex_groups.new(name=b)
            for i in I:
                if re[i] >= 0: g.add([int(re[i])], float(T[i, j]), 'REPLACE')
        return ob
    def rig(s, obs):
        ar = bpy.data.armatures.new(s.name + '_Bones'); ao = bpy.data.objects.new(s.name, ar); bpy.context.scene.collection.objects.link(ao); vl = bpy.context.view_layer; [q.select_set(False) for q in vl.objects]; vl.objects.active = ao; ao.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
        for n, (a, b, p) in s.bones.items(): e = ar.edit_bones.new(n); e.head, e.tail = Vc(a), Vc(b); e.roll = 0
        for n, (a, b, p) in s.bones.items():
            if p: ar.edit_bones[n].parent = ar.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        for q in obs: q.parent = ao; m = q.modifiers.new('Armature', 'ARMATURE'); m.object = ao
        s.ao = ao; tst = [f(t) for _, f in s.act.values() for t in (.1, .3, .5, .7, .9)]; ub = {b for D in tst for b in D}; ul = {b for D in tst for b, q in D.items() if len(q) > 3}
        def full(f):      # every move sets every bone that any move uses, so nothing stays from the move before
            def g(t): D = f(t); return {b: (lambda q: tuple(q) + (0,) * ((6 if b in ul else 3) - len(q)))(D.get(b, (0, 0, 0))) for b in ub}
            return g
        [s.action(n, a[0], full(a[1])) for n, a in s.act.items()]
        if ao.animation_data: ao.animation_data.action = bpy.data.actions.get(f'{s.name}_Idle') if False else None
        for pb in ao.pose.bones: pb.matrix_basis = Mx()
    def action(s, name, frames, fn, step=3):
        """fn(t 0..1) -> {bone: (rx, ry, rz[, dx, dy, dz])}: turns around the world axes through the bone head"""
        ao = s.ao; ad = ao.animation_data or ao.animation_data_create(); ac = bpy.data.actions.new(name); ad.action = ac; ac.use_fake_user = True
        for pb in ao.pose.bones: pb.rotation_mode = 'QUATERNION'
        for fr in range(0, frames + 1, step):
            D = fn(fr / frames)
            for b, q in D.items():
                pb = ao.pose.bones[b]; B = pb.bone.matrix_local.to_3x3(); Rw = Mx.Rotation(rad(q[2]), 3, 'Z') @ Mx.Rotation(rad(q[1]), 3, 'Y') @ Mx.Rotation(rad(q[0]), 3, 'X'); pb.rotation_quaternion = (B.inverted() @ Rw @ B).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=fr + 1)
                if len(q) > 3: pb.location = B.inverted() @ Vc(q[3:6]); pb.keyframe_insert('location', frame=fr + 1)
        tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, ac); tr.mute = True; ad.action = None
    # ---------------------------------------------------------------- painting per pixel
    def bake(s, ob, hs, size, out):
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.bake.margin = 0; vl = bpy.context.view_layer; [q.select_set(False) for q in vl.objects]; ob.select_set(True); vl.objects.active = ob; os.makedirs(out, exist_ok=True)
        m = bpy.data.materials.new('bake'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = G(nt); em = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs[0]); t = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = t; ob.data.materials.append(m); geo = nt.nodes.new('ShaderNodeNewGeometry'); ao = g.n('AmbientOcclusion', 1, samples=12, iDistance=.55); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'pid'
        def run(sock, smp, kind='EMIT', fl=True, size=size):
            im = bpy.data.images.new('b', size, size, alpha=True, float_buffer=fl); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0); t.image = im; sc.cycles.samples = smp
            if sock is not None: nt.links.new(sock, em.inputs[0])
            bpy.ops.object.bake(type=kind, margin=0 if kind == 'EMIT' else 8); a = np.empty(size * size * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(size, size, 4)
        sh = g.n('VectorMath', operation='MULTIPLY_ADD', i0=geo.outputs['Position'], i1=(.02, .02, .02), i2=(.5, .5, .5)); p = run(sh, 1); mask = p[..., 3] > .5; P = (p[..., :3][mask] - .5) / .02; nn = g.n('VectorMath', operation='MULTIPLY_ADD', i0=geo.outputs['Normal'], i1=(.5, .5, .5), i2=(.5, .5, .5)); N = run(nn, 1)[..., :3][mask] * 2 - 1; pid = np.rint(run(at.outputs['Fac'], 1)[..., 0][mask]).astype(int); oc = run(ao, 8, size=min(size, 1024)); from scipy.ndimage import distance_transform_edt as edt; import cv2; ix = edt(oc[..., 3] < .5, return_distances=False, return_indices=True); oc = cv2.resize(cv2.GaussianBlur(oc[..., 0][ix[0], ix[1]], (0, 0), 1.0), (size, size), interpolation=cv2.INTER_LINEAR)[mask]
        C = np.zeros((len(P), 3)); R = np.full(len(P), .75); b = pid == 0; C[b] = s.base(P[b].astype(float), N[b]); R[b] = getattr(s, 'rough', .72)
        for i, h in enumerate(hs):
            q = pid == i + 1
            if q.any(): c = h['col']; C[q] = c(P[q].astype(float)) if callable(c) else rgb(c); R[q] = h['rough']
        k = smooth(oc, .15, .95)[:, None]; C = C * (.60 + .40 * k); C = np.clip(C, 0, 1); img = np.zeros((size, size, 3)); img[mask] = C ** (1 / 2.2); ro = np.full((size, size), .7); ro[mask] = R; ix = edt(~mask, return_distances=False, return_indices=True); img = img[ix[0], ix[1]]; ro = ro[ix[0], ix[1]]
        # small bumps: fur strokes, scales, stone or plain skin (only on the soft body)
        v = g.n('TexCoord', 3); fur = g.noise(v, 9, 4, (1, .28, .45), .4); fine = g.noise(v, 22, 5); vor = g.voro(v, getattr(s, 'scale', 5.5), feat='F1'); vo2 = g.voro(v, getattr(s, 'scale', 5.5), feat='DISTANCE_TO_EDGE'); hgt, st = {'fur': (g.math('ADD', fur, g.math('MULTIPLY', fine, .25)), .48), 'scale': (g.math('SUBTRACT', g.ramp(vo2, 0, .10), g.math('MULTIPLY', vor, .5)), .34), 'stone': (g.math('ADD', g.noise(v, 3, 6), g.math('MULTIPLY', g.ramp(g.voro(v, 1.6, feat='DISTANCE_TO_EDGE'), 0, .05), .35)), .55), 'bark': (g.noise(v, 5, 6, (1, 1, .18), .8), .75), 'feather': (g.math('ADD', g.noise(v, 7, 3, (1, .5, .35), .2), g.math('MULTIPLY', fine, .15)), .22), 'skin': (fine, .06)}[s.look]; on = g.math('LESS_THAN', at.outputs['Fac'], .5); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(g.n('Bump', iHeight=hgt, iStrength=g.math('MULTIPLY', on, st), iDistance=.06), bs.inputs['Normal']); nt.links.new(bs.outputs[0], o.inputs[0]); nm = run(None, 4, 'NORMAL', False)[..., :3]
        from PIL import Image; sv = lambda a, tag: Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype('u1')).save(f'{out}/{ob.name}_{tag}.jpg', quality=93, subsampling=0); sv(img, 'color'); sv(np.repeat(ro[..., None], 3, 2), 'rough'); sv(nm, 'normal'); ob.data.materials.clear(); bpy.data.materials.remove(m); q = bpy.data.materials.new('M_' + s.name); q.use_nodes = True; nt = q.node_tree; bs = nt.nodes['Principled BSDF']
        def tex(tag, c): x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f'{out}/{ob.name}_{tag}.jpg'); x.image.colorspace_settings.name = c; return x.outputs[0]
        nt.links.new(tex('color', 'sRGB'), bs.inputs['Base Color']); nt.links.new(tex('rough', 'Non-Color'), bs.inputs['Roughness']); u = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('normal', 'Non-Color'), u.inputs['Color']); nt.links.new(u.outputs[0], bs.inputs['Normal']); ob.data.materials.append(q); ob.data.attributes.remove(ob.data.attributes['pid'])


def spline(pts, n=6):
    Q = A(pts, float); out = []
    for i in range(len(Q) - 1):
        p0, p1, p2, p3 = Q[max(i - 1, 0)], Q[i], Q[i + 1], Q[min(i + 2, len(Q) - 1)]
        for k in range(n): t = k / n; out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return A(out + [Q[-1]])
grad2 = lambda a, b, c0, c1: (lambda P, a=A(a, float), d=A(b, float) - A(a, float): rgb(c0) + (rgb(c1) - rgb(c0)) * smooth(((P - a) @ d) / (d @ d), 0, 1)[:, None])      # colour runs from a to b
def spot(c, r, col, soft=.35):
    """paint: soft ellipsoid spot"""
    c, r = A(c, float), A(r, float); k = rgb(col)
    def f(P, N, C): w = 1 - smooth(np.sqrt((((P - c) / r) ** 2).sum(1)), 1 - soft, 1 + soft * .3); return C + (k - C) * w[:, None]
    return f
def under(col, a=-.75, b=-.15, m=lambda P: 1.):
    """paint: belly side"""
    k = rgb(col); return lambda P, N, C: C + (k - C) * ((1 - smooth(N[:, 2], a, b)) * m(P))[:, None]
def mottle(f=1.2, amt=.18, st=(1, 1, 1)): return lambda P, N, C: C * (1 - amt + 2 * amt * noise(P, f, 4, st))[:, None]
def furry(amt=.16, f=5.5, st=(1, .22, .5)): return lambda P, N, C: C * (1 - amt + 2 * amt * smooth(noise(P, f, 2, st), .25, .75))[:, None]
def scallop(uv, w, h, R, cols, m=lambda P: 1., rim=.55, dark=.62):
    """paint: rows of round feathers that hang down. uv(P) -> across, up; cols = base, tip"""
    a, b = rgb(cols[0]), rgb(cols[1])
    def f(P, N, C):
        u, v = uv(P); best = np.full(len(P), 9.); idd = np.zeros(len(P)); j0 = np.floor(v / h); done = np.zeros(len(P), bool)
        for dj in (4, 3, 2, 1, 0, -1):
            j = j0 + dj; off = (j % 2) * .5; i = np.rint(u / w - off); d = np.hypot((u - (i + off) * w) / (w * .60), (v - j * h) / R); hit = (d < 1) & (v <= j * h + h * .3) & ~done; best[hit] = d[hit]; idd[hit] = (i * 7.3 + j * 3.1)[hit]; done |= hit
        d = np.clip(best, 0, 1.2); k = a + (b - a) * smooth(d, rim, .92)[:, None]; k = k * (.92 + .16 * ((np.sin(idd * 12.9898) * 43758.5453) % 1))[:, None]; k = k * (1 - (1 - dark) * smooth(d, .90, 1.0))[:, None]; q = np.broadcast_to(np.asarray(m(P), float), (len(P),)); return C + (k - C) * q[:, None]
    return f
