"""groundkit.py: whole battle scenes. A scene = ground (hills, roads, river, lakes) + a list of finished pieces that are used many times.
Sizes in studs, z = up, a building looks to -y (rz = 0). M.put(name, x, y, rz, z, size)   M.scatter(names, how many, area)   M.road(points, width)
Every piece is built once and kept in the cache folder. need('Castle Pine_Tree ...') builds many pieces at the same time."""
import sys, os, json, math, random, subprocess; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (H, H + '/..') if p not in sys.path]
import nob, bpy, numpy as np, bk, shapely, shapely.ops as so
from shapely.geometry import Polygon, LineString, Point, box as rbox, MultiPolygon
from mathutils import Matrix, geometry, Vector as V
A = np.array; LIB = nob.CACHE + '/pieces/'; os.makedirs(LIB, exist_ok=True); cs, sn, rad = math.cos, math.sin, math.radians
def polys(g): return [] if g is None or g.is_empty else [g] if g.geom_type == 'Polygon' else [q for p in getattr(g, 'geoms', []) for q in polys(p)]
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
safe = lambda n: n.replace(':', '_')
def need(names):
    """builds the pieces that are not in the cache yet, some at the same time"""
    import base; own = os.environ.get('RBX_OWN', ''); new = os.path.getmtime(own) if own else 0; old = lambda n: not os.path.exists(f'{LIB}{safe(n)}.json') or n.split(':')[0] in base.BUILD and os.path.getmtime(f'{LIB}{safe(n)}.json') < new       # own pieces are built again when the file has changed
    L = [n for n in dict.fromkeys(names.split() if isinstance(names, str) else names) if old(n)]
    if not L: return
    print('building pieces:', ' '.join(L), flush=True); k = max(1, min(4, os.cpu_count() or 1, len(L))); J = [subprocess.Popen([sys.executable, H + '/save_piece.py', *L[i::k]], env=dict(os.environ, OMP_NUM_THREADS='1'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(k)]
    for j in J: o = j.communicate()[0]; [print('  ' + l) for l in o.split('\n') if l.startswith(('!!', 'ok'))]
    bad = [n for n in L if old(n)]
    if bad: raise ValueError('these pieces could not be built: ' + ' '.join(bad))
class Map:
    def __init__(s, name, x0, y0, x1, y1, seed=5): s.name, s.b = name, (x0, y0, x1, y1); s.L = []; s.r = random.Random(seed); s.roads = Polygon(); s.walk = Polygon(); s.plazas = []; s.marks = []; s.river = None; s.ponds = []; s.info = {}; s.free = []; s.lines = []; s.decks = []; s.hill = lambda x, y: 0 * x; s.grass = 'grass'; s.extra = []; s.people = []; s.zw = -4.6
    # ------------------------------------------------------------ pieces
    def box(s, n):
        if n not in s.info: need([n]); s.info[n] = json.load(open(f'{LIB}{safe(n)}.json'))
        return s.info[n]
    def put(s, n, x, y, rz=0, z=0, k=1.0, keep=True):
        s.box(n); s.info[safe(n)] = s.info[n]; s.L.append([safe(n)] + [round(float(v), 3) for v in (x, y, z, rz % 360, k)]); keep and s.free.append(s.foot(s.L[-1])); return s
    def foot(s, q, m=0):
        """outline on the ground"""
        n, x, y, z, rz, k = q; i = s.box(n); (a, b, _), (c, d, _) = i['lo'], i['hi']; t = rad(rz); return Polygon([(x + k * (u * cs(t) - v * sn(t)), y + k * (u * sn(t) + v * cs(t))) for u, v in ((a - m, b - m), (c + m, b - m), (c + m, d + m), (a - m, d + m))])
    def row(s, side, line, start, names, gap=1.0, z=0, back=None, flip=1):
        """buildings next to each other, all fronts on a line. side = where they look to: 'S' (y = line), 'N', 'E' (x = line), 'W'. returns the end"""
        rz = dict(S=0, N=180, E=90, W=-90)[side]; u = start
        for n in names:
            if not isinstance(n, str): u += n * flip; continue
            i = s.box(n); w = i['hi'][0] - i['lo'][0]; mid = (i['hi'][0] + i['lo'][0]) / 2; c = u + flip * w / 2; f = -i['lo'][1]
            if side == 'S': s.put(n, c - mid, line + f, rz, z)
            elif side == 'N': s.put(n, c + mid, line - f, rz, z)
            elif side == 'E': s.put(n, line - f, c - mid, rz, z)
            else: s.put(n, line + f, c + mid, rz, z)
            u += flip * (w + gap)
        return u
    def clear(s, x, y, r, extra=()): p = Point(x, y).buffer(r); return not (s.roads.intersects(p) or s.walk.intersects(p) or any(q.intersects(p) for q in s.free) or any(q[0].intersects(p) for q in s.plazas) or any(q[0].intersects(p) for q in s.decks) or (s.river is not None and s.river[0].buffer(4).intersects(p)) or any(q.buffer(3).intersects(p) for q in s.ponds) or any(q.intersects(p) for q in extra))
    def scatter(s, names, n, area, r=5, tries=30, k=(.85, 1.2), hillz=True, extra=()):
        """random pieces on free grass; area = shapely polygon or function (random) -> x, y"""
        m = 0; L = polys(area) if not callable(area) else None; bb = area.bounds if L is not None else None
        for _ in range(n * tries):
            if m >= n: break
            x, y = (s.r.uniform(bb[0], bb[2]), s.r.uniform(bb[1], bb[3])) if L is not None else area(s.r)
            if L is not None and not area.contains(Point(x, y)): continue
            nm = s.r.choice(names); i = s.box(nm); q = max(r, .32 * max(i['hi'][0] - i['lo'][0], i['hi'][1] - i['lo'][1])) if r > 2 else r
            if s.clear(x, y, q, extra): s.put(nm, x, y, s.r.uniform(0, 360), float(s.height(A([x]), A([y]))[0]) - (.1 if hillz else 0) if hillz else 0, s.r.uniform(*k), keep=False); s.free.append(Point(x, y).buffer(q * .8)); m += 1
        return m
    # ------------------------------------------------------------ ground
    def road(s, P, w=26, side=11, dash=True, mat='road', corner=6):
        g = LineString(P); s.lines.append((P, w, side, dash, mat, corner)); s.roads = s.roads.union(g.buffer(w / 2, cap_style='flat', join_style='round' if len(P) > 2 else 'mitre')); s.walk = s.walk.union(g.buffer(w / 2 + side, cap_style='flat', join_style='round' if len(P) > 2 else 'mitre')) if side else s.walk
    def close(s, r=7): s.roads = s.roads.buffer(r, join_style='round').buffer(-r, join_style='round'); s.walk = s.walk.buffer(r * .6).buffer(-r * .6).difference(s.roads)       # round corners at crossings
    def cross(s, x, y, w, rz=0, d=7):
        """zebra crossing, w = road width"""
        n = max(3, int(w / 3.4)); c, q = cs(rad(rz)), sn(rad(rz))
        for i in range(n): u = -w / 2 + (i + .5) * w / n; P = [(u + a, v) for a, v in ((-.85, -d / 2), (.85, -d / 2), (.85, d / 2), (-.85, d / 2))]; s.marks.append((Polygon([(x + a * c - v * q, y + a * q + v * c) for a, v in P]), 'paint:snow'))
    def height(s, x, y):
        z = s.hill(x, y)
        if s.river is not None: d = shapely.distance(s.river[1], shapely.points(x, y)); w, dep = s.river[2], s.river[3]; z = z * smooth((d - w * .7) / 30) - dep * (1 - smooth((d - w * .30) / (w * .30)))
        for p in s.ponds: d = shapely.distance(p, shapely.points(x, y)); inn = shapely.distance(p.exterior, shapely.points(x, y)) * (d == 0); z = np.where(d > 0, z * smooth(d / 20), -3.0 * smooth(inn / 9))
        return z
    def mesh(s, name, mat, P, F, N=None, uv=None):
        P = A(P, float); q = bpy.data.meshes.new(name); q.from_pydata(P.tolist(), [], [tuple(map(int, f)) for f in F]); base = mat.split(':')[0]; grp = {'paint': 'Paint', 'metal': 'Metal'}.get(base, mat); glow = base in ('neon', 'gem'); grp = f"{base.title()}_{mat.split(':', 1)[1].title()}" if glow else grp; name = f'{name}_{grp}' if glow else name
        u = q.uv_layers.new(name='UVMap'); ix = np.concatenate([A(f) for f in F]) if len(F) else A([], int)
        if grp in ('Paint', 'Metal'): uu = np.tile(bk.cell(mat) if hasattr(bk, 'cell') else (0, 0), (len(P), 1)) if False else pal_uv(mat, len(P))
        elif glow: uu = np.zeros((len(P), 2))
        else: z = bk.SIZE[mat.split('_')[0]]; uu = P[:, :2] / z if uv is None else A(uv) / z
        u.data.foreach_set('uv', uu[ix].astype('f').ravel()); q.materials.append(bk.material(grp)); o = bpy.data.objects.new(f'{s.name}_Ground__{name}', q); s.col.objects.link(o)
        if N is not None: q.polygons.foreach_set('use_smooth', [True] * len(F)); q.normals_split_custom_set(A(N)[ix].tolist())
        return o
    def flat(s, name, g, z, mat, side=None, down=.6, cell=64):
        """flat area with straight edges (side = material of the edge)"""
        P, F, SP, SF, SU = [], [], [], [], []
        x0, y0, x1, y1 = g.bounds; parts = []
        for i in range(int(math.floor(x0 / cell)), int(math.ceil(x1 / cell))):
            for j in range(int(math.floor(y0 / cell)), int(math.ceil(y1 / cell))): parts += polys(g.intersection(rbox(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)))
        for p in parts:
            if p.area < .02: continue
            R_ = [list(p.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in p.interiors]; pts = [q for r in R_ for q in r]; T = geometry.tessellate_polygon([[V((*q, 0)) for q in r] for r in R_]); o = len(P); P += [(*q, z) for q in pts]
            for t in T: a, b, c = (A(pts[k]) for k in t); cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); abs(cr) > 1e-6 and F.append(tuple(o + k for k in (t if cr > 0 else t[::-1])))
        F and s.mesh(name, mat, P, F, [(0, 0, 1)] * len(P))
        if side:
            for p in polys(g):
                for r in [p.exterior] + list(p.interiors):
                    C = A(r.coords); ccw = r.is_ccw; L = 0
                    for a, b in zip(C, C[1:]):
                        d = b - a; l = np.linalg.norm(d)
                        if l < 1e-6: continue
                        n = A([d[1], -d[0]]) / l * (1 if ccw == (r is p.exterior) or True else -1); n = n if (ccw if r is p.exterior else not ccw) or False else n; o = len(SP); m = (a + b) / 2 + n * .01; n = -n if p.contains(Point(m)) else n
                        SP += [(*a, z), (*b, z), (*b, z - down), (*a, z - down)]; SU += [(L, z), (L + l, z), (L + l, z - down), (L, z - down)]; L += l; nn = np.cross((*d, 0), (0, 0, -1.)); f = (o, o + 1, o + 2, o + 3); SF.append((f if nn[0] * n[0] + nn[1] * n[1] > 0 else f[::-1], (*n, 0)))
            SF and s.mesh(name + '_Edge', side, SP, [f for f, _ in SF], [n for _, n in SF for _ in range(4)], SU)
    def terrain(s, cell=9.0, tiles=(6, 5)):
        x0, y0, x1, y1 = s.b; nx, ny = (round((b - a) / t / cell) * t for a, b, t in ((x0, x1, tiles[0]), (y0, y1, tiles[1]))); X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)); Z = s.height(X.ravel(), Y.ravel()).reshape(X.shape)
        gy, gx = np.gradient(Z, Y[:, 0], X[0]); N = np.dstack([-gx, -gy, np.ones_like(Z)]); N /= np.linalg.norm(N, axis=2, keepdims=True); hole = so.unary_union([p for p, *_ in s.decks]) if s.decks else None
        for i in range(tiles[0]):
            for j in range(tiles[1]):
                a, b = slice(j * ny // tiles[1], (j + 1) * ny // tiles[1] + 1), slice(i * nx // tiles[0], (i + 1) * nx // tiles[0] + 1); P = np.dstack([X, Y, Z])[a, b]; h, w = P.shape[:2]; I = np.arange(h * w).reshape(h, w); s.mesh(f'Grass_{i + 1}_{j + 1}', s.grass, P.reshape(-1, 3), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), N[a, b].reshape(-1, 3))
    def trail(s, P, w, mat, step=4.0, up=.14):
        """path that follows the hills"""
        s.trails = getattr(s, 'trails', []); s.trails.append((P, w, mat, step, up)); s.walk = s.walk.union(LineString(P).buffer(w / 2 + 1))
    def _trails(s):
        for i, (P, w, mat, step, up) in enumerate(getattr(s, 'trails', [])):
            L = LineString(P); n = max(2, int(L.length / step)); m = max(2, int(w / 3)); Q = []
            for a in range(n + 1): d = L.length * a / n; c, e = A(L.interpolate(max(0, d - .5)).coords[0]), A(L.interpolate(min(L.length, d + .5)).coords[0]); t = (e - c) / (np.linalg.norm(e - c) + 1e-9); mid = A(L.interpolate(d).coords[0]); Q += [mid + A([-t[1], t[0]]) * w * (.5 - j / m) * (1 + .05 * math.sin(a * 1.3 + j)) for j in range(m + 1)]
            Q = A(Q); z = s.height(Q[:, 0], Q[:, 1]) + up; z += .10 * np.tile(np.where((np.arange(m + 1) % m) == 0, -1.6, 0), n + 1); F = [(a * (m + 1) + j + 1, a * (m + 1) + j, (a + 1) * (m + 1) + j, (a + 1) * (m + 1) + j + 1) for a in range(n) for j in range(m)]; s.mesh(f'Trail_{i + 1}', mat, np.c_[Q, z], [f[::-1] for f in F], [(0, 0, 1)] * len(Q))
    def on(s, n, x, y, rz=0, k=1.0, dz=0, keep=True): return s.put(n, x, y, rz, float(s.height(A([x]), A([y]))[0]) + dz, k, keep)
    def ground(s, z_road=.12, z_walk=.42, water='water', zw=None, walk='sidewalk', curb='stone_white'):
        s.col = bpy.data.collections.new(s.name + '_Ground'); bpy.context.scene.collection.children.link(s.col); s.terrain(); deck = so.unary_union([p for p, *_ in s.decks]) if s.decks else Polygon(); riv = s.river[0] if s.river is not None else Polygon(); R_, W = s.roads.difference(deck), (Polygon() if getattr(s, 'trails', None) else s.walk).difference(s.roads).difference(deck)
        byroad = {}
        for P, w, sd, dash, mat, c in s.lines: byroad.setdefault(mat, []).append(LineString(P).buffer(w / 2 + 8, cap_style='flat'))
        if len(byroad) == 1: mat = next(iter(byroad)); s.flat('Road', R_, z_road, mat, curb if mat == 'road' else mat, .5)
        else:
            left = R_
            for mat in byroad: g = left.intersection(so.unary_union(byroad[mat])); g.is_empty or s.flat('Road_' + mat.title(), g, z_road, mat, curb if mat == 'road' else mat, .5); left = left.difference(so.unary_union(byroad[mat]).buffer(.01))
        pl = so.unary_union([p for p, *_ in s.plazas]) if s.plazas else Polygon(); W = W.difference(pl)
        if not W.is_empty: s.flat('Sidewalk', W.buffer(-.01), z_walk, walk, curb, .6); e = W.difference(W.buffer(-.7)).intersection(s.roads.buffer(1.0)); e.is_empty or s.flat('Curb', e, z_walk + .03, curb)
        # areas that touch and have the same material become one, others are cut where they overlap (no faces in the same place)
        grp, used = {}, Polygon()
        for p, mat, z, edge in s.plazas: grp.setdefault((mat, z, edge), []).append(p)
        for i, ((mat, z, edge), L_) in enumerate(sorted(grp.items(), key=lambda q: -q[0][1])): p = so.unary_union(L_).difference(s.roads).difference(used); used = used.union(p.buffer(.005)); p.is_empty or s.flat(f'Square_{i + 1}', p, z, mat, edge or curb, z + .4)
        # dashed lines
        zeb = [q[0].buffer(3.2) for q in s.marks]
        for i, (P, w, sd, dash, mat, c) in enumerate(s.lines):
            if not dash: continue
            g = LineString(P); L = g.length; o = [LineString(q[0]).buffer(q[1] / 2 + 9, cap_style='flat') for k, q in enumerate(s.lines) if k != i and q[1] > 12]; t = 3
            while t < L - 6:
                a, b = g.interpolate(t), g.interpolate(t + 5); m = LineString([a, b])
                if not any(q.intersects(m) for q in o) and not any(q.intersects(m) for q in zeb) : s.marks.append((m.buffer(.32, cap_style='flat'), 'paint:sun' if w > 30 else 'paint:snow'))
                t += 11
        by = {}
        for p, m in s.marks: by.setdefault(m, []).append(p)
        for m, L in by.items(): s.flat('Marks_' + m.split(':')[1].title(), so.unary_union(L).difference(deck), z_road + .035, m)
        if not riv.is_empty: s.flat('River', riv, s.zw if zw is None else zw, water)
        for i, p in enumerate(s.ponds): s.flat(f'Pond_{i + 1}', p.buffer(1.5), -.45, water)
        s._trails()
        for f in s.extra: f(s)
        return s.col
    # ------------------------------------------------------------ into Blender
    def build(s, only=None):
        s.ground(water=getattr(s, 'water', 'water')); C = {}
        for n in sorted({q[0] for q in s.L}):
            with bpy.data.libraries.load(f'{LIB}{n}.blend', link=False) as (a, b): b.collections = [n]
            C[n] = b.collections[0]; merge_materials()
        s.top = bpy.data.collections.new(s.name); bpy.context.scene.collection.children.link(s.top)
        for i, (n, x, y, z, rz, k) in enumerate(s.L): o = bpy.data.objects.new(f'{n}_{i + 1}', None); o.instance_type = 'COLLECTION'; o.instance_collection = C[n]; o.location = (x, y, z); o.rotation_euler = (0, 0, rad(rz)); o.scale = (k,) * 3; o.empty_display_size = .1; s.top.objects.link(o)
        check_pictures(); return C
    def lights(s, k=1100, near=None, r=140, most=60):
        """lamps of the pieces, only those near the camera target (fast)"""
        L = []
        for n, x, y, z, rz, q in s.L:
            for a, b, c, e, rr, col in s.info[n].get('lights', []): t = rad(rz); p = (x + q * (a * cs(t) - b * sn(t)), y + q * (a * sn(t) + b * cs(t)), z + q * c); near is not None and math.dist(p[:2], near[:2]) > r or L.append((p, e, rr, col))
        near is not None and L.sort(key=lambda l: math.dist(l[0], near))
        for p, e, rr, col in L[:most]: l = bpy.data.lights.new('p', 'POINT'); l.energy = e * k * (rr / 14) ** 2; l.color = col; l.shadow_soft_size = .6; o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); o.location = p
    def tris(s): return sum(s.info[q[0]]['tri'] for q in s.L), sum(s.info[n]['tri'] for n in {q[0] for q in s.L})
    def save(s): pass
def pal_uv(mat, n):
    t = bk.Kit('uv', 1); t.box(0, 0, 0, 1, 1, 1, mat, .001); g = next(iter(t.g.values())); u = np.vstack(g[3]).mean(0); return np.tile(u, (n, 1))
def check_pictures():
    """stops when a picture of a piece is gone (it would be purple). The piece is thrown out of the cache, so the next run builds it again"""
    lost = [i.name for i in bpy.data.images if i.filepath and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    if not lost: return
    mats = {m.name for m in bpy.data.materials if m.node_tree and any(n.type == 'TEX_IMAGE' and n.image and n.image.name in lost for n in m.node_tree.nodes)}; bad = sorted({c.name for c in bpy.data.collections for o in c.all_objects if o.type == 'MESH' and any(q.material and q.material.name in mats for q in o.material_slots)})
    for n in bad: os.path.exists(f'{LIB}{n}.json') and os.remove(f'{LIB}{n}.json')
    raise ValueError('pictures are gone, run it again: ' + ' '.join(bad or lost))
def merge_materials():
    """one material for all pieces that have the same one"""
    D = bpy.data.materials
    for m in list(D):
        b = m.name.rsplit('.', 1)
        if len(b) == 2 and b[1].isdigit() and b[0] in D: m.user_remap(D[b[0]]); D.remove(m)
    for im in list(bpy.data.images):
        b = im.name.rsplit('.', 1)
        if len(b) == 2 and b[1].isdigit() and b[0] in bpy.data.images and bpy.data.images[b[0]].filepath == im.filepath: im.user_remap(bpy.data.images[b[0]]); bpy.data.images.remove(im)
def noise2(seed, k=6, f0=.004):
    r = np.random.default_rng(seed); W = [(r.uniform(.6, 1.6) * f0 * 1.6 ** i, r.uniform(0, 6.3), r.uniform(0, 6.3), .6 ** i) for i in range(k)]
    def f(x, y): return sum(a * np.sin(x * w * 6.28 * math.cos(t) + y * w * 6.28 * math.sin(t) + p) for w, t, p, a in W)
    return f
