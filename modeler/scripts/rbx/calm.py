"""no flicker: when two different surfaces lie in exactly the same place, the smaller piece is lifted by .02 studs.
The result is remembered in collection/calm, so every later build of the same house is quick."""
import os, json, hashlib, numpy as np
import nob; D = nob.CACHE + '/calm'
def sign(s): h = hashlib.md5(); [h.update(np.round(np.asarray(p, float), 3).tobytes()) for g in s.g.values() for p in g[0]]; return h.hexdigest()[:12]
def look(s, bk):
    from mathutils.bvhtree import BVHTree; from mathutils import Vector as V
    P, F, key, who, size, off = [], [], [], [], [], 0
    for k, G in s.g.items():
        if k[1] == 'Leaves': continue
        p, nn, uv = np.vstack(G[0]), np.vstack(G[2]), np.vstack(G[3]); f = bk.turn(p, nn, G[1]); pal = k[1] in ('Paint', 'Metal', 'Roof'); st = np.cumsum([0] + [len(q) for q in G[0]]); b0 = len(size)
        size += [((k[0], k[1]), i, float(np.prod(np.sort(np.ptp(q, axis=0) + .01)[1:]))) for i, q in enumerate(G[0])]; first = np.array([q[0] for q in f]); who += (np.searchsorted(st, first, 'right') - 1 + b0).tolist(); P.append(p); F += [tuple(i + off for i in q) for q in f]; key += [(k[1], *((np.floor(uv[list(q)].mean(0) * 16)).astype(int).tolist() if pal else (0, 0))) for q in f]; off += len(p)
    if not P: return {}, size, 0
    P = np.vstack(P); T = BVHTree.FromPolygons(P.tolist(), F); r = np.random.default_rng(1); mv = {}; tot = 0
    for i, f in enumerate(F):
        q = P[list(f)]; c = q.mean(0); x = np.cross(q - c, np.roll(q, -1, 0) - c).sum(0); a = np.linalg.norm(x) / 2
        if a < .05: continue
        nr = x / (2 * a); nv = V(nr); m = min(10, 1 + int(a * 2)); t1 = nv.orthogonal().normalized(); t2 = nv.cross(t1)
        for _ in range(m):
            p = V(r.dirichlet(np.ones(len(f)) * .8) @ q); done = False
            for co, no, j, d in T.find_nearest_range(p, .004):
                if j != i and who[i] != who[j] and no.dot(nv) > .995:
                    if any((lambda z: z[0] is None or z[3] > 3.2)(T.ray_cast(p + nv * .012, (nv + t1 * np.cos(w) + t2 * np.sin(w)).normalized(), 60)) for w in np.arange(8) * .785 + .39):
                        u, v = who[i], who[j]; k = min((size[u][2], u), (size[v][2], v))[1]; L = mv.setdefault(k, [])
                        if not any(np.dot(nr, z) > .9 for z in L): L.append(nr)
                        tot += a / m / 2; done = True; break
    return mv, size, tot
def push(P, L, d):
    """one side: the whole piece moves; two opposite sides: the piece gets a hair thicker"""
    P = np.asarray(P, float); o = np.zeros_like(P); L = [np.asarray(n) for n in L]
    for n in L:
        if any(np.dot(n, m) < -.9 for m in L): h = P @ n; o += ((h > (h.max() + h.min()) / 2)[:, None] * n) * d
        elif np.abs(n[2]) > .7 or len(L) < 4: o += n * d
    return P + o
def calm(s, bk, rounds=4):
    os.makedirs(D, exist_ok=True); f = f'{D}/{s.name}.json'; h = sign(s)
    if os.path.exists(f):
        j = json.load(open(f))
        if j['sign'] == h:
            for a, b, i, L, d in j['moves']: s.g[(a, b)][0][i] = push(s.g[(a, b)][0][i], L, d)
            return
    M = []; T = []
    for q in range(rounds):
        mv, size, tot = look(s, bk); T.append(round(float(tot), 1))
        if not mv: break
        for k, v in mv.items(): (a, b), i, _ = size[k]; L = [[round(float(x), 4) for x in n] for n in v]; dd = round(.02 * (1 + .35 * q), 4); s.g[(a, b)][0][i] = push(s.g[(a, b)][0][i], L, dd); M.append((a, b, i, L, dd))
    json.dump(dict(sign=h, moves=M, flicker=T), open(f, 'w'))
