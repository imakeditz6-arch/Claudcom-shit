"""items.py: swords, weapons, shields, potions, chests ... Every item is baked to its own color, normal, roughness and metal picture.
1 unit = 1 stud. The hand is at (0, 0, 0), blades point up, the front looks at -y."""
from ik import *
import ik
ITEMS = {}
def item(cat='Items', **k):
    def w(f): ITEMS[f.__name__] = (f, dict(cat=cat, **k)); return f
    return w
P_ = sg.Polygon
def spl(pts, n=10, closed=True):
    """smooth line through points; a point (x, z, 1) stays a sharp corner"""
    Q = [A(p[:2], float) for p in pts]; c = [len(p) > 2 and p[2] for p in pts]; m = len(Q); out = []
    for i in range(m if closed else m - 1):
        a, b = Q[i], Q[(i + 1) % m]; L = np.linalg.norm(b - a); pa = Q[i - 1] if (closed or i) else a; nb = Q[(i + 2) % m] if (closed or i + 2 < m) else b
        ta = (b - pa) * L / (np.linalg.norm(b - a) + np.linalg.norm(a - pa) + 1e-9); tb = (nb - a) * L / (np.linalg.norm(b - a) + np.linalg.norm(nb - b) + 1e-9)
        if c[i]: ta = (b - a) if c[(i + 1) % m] else 2 * (b - a) - tb
        if c[(i + 1) % m]: tb = (b - a) if c[i] else 2 * (b - a) - ta
        for k in range(n): t = k / n; out.append((2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * ta + (3 * t * t - 2 * t ** 3) * b + (t ** 3 - t * t) * tb)
    if not closed: out.append(Q[-1])
    return A(out)
def shp(pts, n=10): return P_(spl(pts, n)).buffer(0)
def mir(p): return so.unary_union([p, sa.scale(p, -1, 1, origin=(0, 0))]).buffer(.0005).buffer(-.0005)
def both(half, n=10): return mir(shp(half, n))                    # right half, mirrored
def rot(p, a, o=(0, 0)): return sa.rotate(p, a, origin=o)
def mov(p, x, z): return sa.translate(p, x, z)
def circ(x, z, r, n=32): return sg.Point(x, z).buffer(r, n // 4)
def star(x, z, r, r2, n=5, a=90): return P_([(x + (r2 if i % 2 else r) * cs(rad(a + 180 * i / n)), z + (r2 if i % 2 else r) * sn(rad(a + 180 * i / n))) for i in range(2 * n)])
rnd_ = lambda h, r: (lambda d: h * math.sqrt(max(0, 1 - (1 - min(1, d / r)) ** 2)) + .004)           # round border
bevel = lambda h, r, h0=.02: (lambda d: h0 + (h - h0) * min(1, d / r))                                 # flat border
RR = lambda r, k=4: tuple(r * q for q in (.12, .35, .65, 1.0)[:k])
def ring_(b, mat, z, r, w, sy=1, prof=.5): b.lathe([(r * .8, z - w), (r, z - w * .8), (r + w * prof, z), (r, z + w * .8), (r * .8, z + w)], mat, n=22, sy=sy, sharp=30)
def grip2(b, z0, z1, r=.115, mat='leather:brown', cap='gold', turns=9, sy=.82, **k): b.grip(z0, z1, r, mat, sy, turns, **k); ring_(b, cap, z0 + .02, r * 1.05, .05, sy); ring_(b, cap, z1 - .02, r * 1.05, .05, sy)
def gem_(b, x, z, r, mat, rim='gold', y=.12, n=8, h=.5, sz=1.0, two=True):
    """stone in a metal cup on the front (and the back)"""
    for s in ((-1, 1) if two else (-1,)):
        with b.at(x, s * y, z, 0 if s < 0 else 180): b.gemcut(0, 0, 0, r, mat, n, h, 'y', sz); a = np.linspace(0, 2 * pi, 29)[:-1]; b.tube([(r * 1.10 * cs(q), .0, r * 1.10 * sz * sn(q)) for q in a], r * .20, rim, 7, closed=True)
def disc(b, x, z, r, h, mat, y=0, rim=None): b.relief(circ(x, z, r, 40), rnd_(h, r * .5), mat, y, RR(r * .5), 40); rim and [b.tube([(x + r * cs(q), y + s * h * .3, z + r * sn(q)) for q in np.linspace(0, 2 * pi, 37)[:-1]], h * .3, rim, 6, closed=True) for s in (0,)]
taper = lambda w0, w1, p=1.0, tip=.14: (lambda t: (w0 + (w1 - w0) * t ** p) * (1 if t < 1 - tip else math.sqrt(max(0, 1 - ((t - 1 + tip) / tip) ** 1.7))))
def filig(b, pts, r, mat, poly, h=.13, w=.10, n=8, mirror=True):
    """thin raised curl that lies on the surface of a relief with a round border (poly, h, w)"""
    q = spl(pts, n, False); f = rnd_(h, w); bd = poly.boundary; ins = poly.buffer(-.012); Y = [f(bd.distance(sg.Point(p))) + r * .15 if ins.contains(sg.Point(p)) else 0 for p in q]; q = [(p[0], y, p[1]) for p, y in zip(q, Y) if y]
    [b.tube([(sx * p[0], sy * p[1], p[2]) for p in q], [r * (.45 + .55 * sn(pi * min(1, .15 + .85 * i / (len(q) - 1)))) for i in range(len(q))], mat, 6) for sx in ((1, -1) if mirror else (1,)) for sy in (-1, 1)]
def curve(k, p=2.0): return lambda t: k * t ** p
def kata(b, blade=('steel', 'edge'), wrap='cloth:red', core='leather:white', metal='gold', L=5.2, tsuba=None, k=-.55, gmat=None, tm=None):
    b.blade(.66, L, lambda t: (.165 - .035 * t) * (1 if t < .93 else (1 - ((t - .93) / .07) ** 1.6)), curve(k), th=.052, mats=blade, kind='single', full=(.30, .2, .02, .80), n=52); b.box(0, 0, .56, .36, .13, .22, metal, .03); b.ito(-1.02, .46, .125, .092, wrap, core, nx=6, band=.15); [b.lathe([(0, z), (.14, z), (.15, z + .02), (.15, z + .10), (.14, z + .12), (0, z + .12)], metal, n=24, sy=.76) for z in (.44, -1.12)]; b.lathe([(0, -1.24), (.09, -1.23), (.145, -1.17), (.15, -1.10), (0, -1.10)], metal, n=24, sy=.76)
    t = tsuba or circ(0, 0, .42, 48); t = t.difference(sg.box(-.13, -.06, .13, .06)) if False else t
    with b.at(0, 0, .565, rx=90): b.relief(t, rnd_(.045, .05), tm or metal, 0, RR(.05), 40); tsuba is None and b.tube([(.415 * cs(q), 0, .415 * sn(q)) for q in np.linspace(0, 2 * pi, 49)[:-1]], .045, metal, 8, closed=True)
flw = lambda x, z, r, n=5, d=.5, a=90: P_([(x + r * (1 - d * abs(cs(n * t / 2)) ** 3) * cs(t + rad(a)), z + r * (1 - d * abs(cs(n * t / 2)) ** 3) * sn(t + rad(a))) for t in np.linspace(0, 2 * pi, 90)[:-1]])      # flower outline
def pommel(b, z, r, mat='gold', gem=None): b.lathe([(0, z + r * 1.05), (r * .7, z + r * .95), (r * .62, z + r * .75), (r * .95, z + r * .35), (r, z), (r * .85, z - r * .5), (r * .45, z - r * .85), (0, z - r * .95)], mat, n=24, sharp=50); gem and gem_(b, 0, z, r * .5, gem, mat, y=r * .92)
def shaft(b, z0, z1, r=.085, mat='wood:walnut', cap='iron', wrap=None, wob=0, n=14):
    """long handle: slightly thicker in the middle, with metal ends and a wrapped hand place"""
    q = np.linspace(0, 1, n); b.lathe([(0, z0)] + [(r * (1 + .10 * sn(pi * t * 3) * wob + .06 * sn(pi * t)), z0 + (z1 - z0) * t) for t in q] + [(0, z1)], mat, n=18, sharp=70)
    if cap: b.lathe([(0, z0 - .16), (r * .8, z0 - .13), (r * 1.35, z0 - .02), (r * 1.35, z0 + .16), (r * 1.15, z0 + .20), (0, z0 + .20)], cap, n=20)
    for a, c, m in (wrap or ()): b.lathe([(r * 1.0, a), (r * 1.22, a + .02), (r * 1.22, c - .02), (r * 1.0, c)], m, n=18, sharp=60); b.coil(a + .05, c - .05, r * 1.22, (c - a) / .13, m, .038)
def band(b, z, r, w, mat, sy=1): b.lathe([(r * .9, z - w / 2), (r, z - w / 2 + .012), (r * 1.06, z), (r, z + w / 2 - .012), (r * .9, z + w / 2)], mat, n=22, sharp=40, sy=sy)
def oct_(b, x, z, w, d, h, c, mat, y=0): b.relief(P_([(x - w / 2 + c, z), (x + w / 2 - c, z), (x + w / 2, z + c), (x + w / 2, z + h - c), (x + w / 2 - c, z + h), (x - w / 2 + c, z + h), (x - w / 2, z + h - c), (x - w / 2, z + c)]), bevel(d / 2, c * .8, d / 2 - c * .7), mat, y, (c * .4, c * .8), 25)
AXE = [(.05, 2.62), (.30, 2.66), (.62, 2.90), (.98, 3.28, 1), (1.22, 2.90), (1.30, 2.45), (1.20, 1.95), (.92, 1.52, 1), (.62, 1.98), (.30, 2.22), (.05, 2.26)]
def bow(b, wood, tipm, grip, stringm='paint:cream', deco=None):
    q = spl([(.42, -2.55), (.20, -2.40), (-.10, -1.9), (-.42, -1.1), (-.30, -.42), (-.24, 0), (-.30, .42), (-.42, 1.1), (-.10, 1.9), (.20, 2.40), (.42, 2.55)], 8, False); q = q + (.24, 0); n = len(q); b.tube([(p[0], 0, p[1]) for p in q], [.055 + .075 * sn(pi * i / (n - 1)) ** .8 for i in range(n)], wood, 14); b.lathe([(.10, -.42), (.135, -.36), (.125, 0), (.135, .36), (.10, .42)], grip, n=18, sharp=70); b.coil(-.36, .36, .128, 6, grip, .042); [band(b, s * .42, .15, .10, tipm) for s in (-1, 1)]; [b.horn([(q[i][0], 0, q[i][1]) for i in ((3, 1, 0) if s < 0 else (n - 4, n - 2, n - 1))], .10, .03, tipm, 10) for s in (-1, 1)]
    x = .54; b.tube([(q[2][0] + .04, 0, q[2][1]), (x + .10, 0, -1.9), (x + .10, 0, 1.9), (q[-3][0] + .04, 0, q[-3][1])], .016, stringm, 6); return q
def MT(x, y, z, rz=0): m = np.eye(4); c, s = cs(rad(rz)), sn(rad(rz)); m[:3, :3] = [(c, -s, 0), (s, c, 0), (0, 0, 1)]; m[:3, 3] = x, y, z; return m
def dish(b, poly, mat, h=.30, t=.10, R=1.6):
    """curved shield body: the middle bulges to the front"""
    b.relief(poly, bevel(t / 2, .06, .02), mat, 0, (.03, .06, .25, .5), 40); return
def shield(b, poly, h, R, layers, ctr=(0, 0)):
    """layers = [(polygon, thickness, material, y offset)], everything bulges by h over the radius R"""
    keep = b.warp; b.warp = lambda W: np.c_[W[:, 0], W[:, 1] - h * (1 - np.clip(((W[:, 0] - ctr[0]) ** 2 + (W[:, 2] - ctr[1]) ** 2) / R ** 2, 0, 1.6)), W[:, 2]]; layers(b); b.warp = keep
def straps(b, z=0, w=.46): [b.tube([(x, .02, z + dz), (x * 1.0, .26, z + dz * .7), (x, .26, z - dz * .7), (x, .02, z - dz)], .06, 'leather:brown', 8) for x in (-w, w) for dz in (.30,)]
circle = lambda r, z, n=32, y=1.0, x=0, y0=0: [(x + r * cs(a), y0 + r * y * sn(a), z) for a in np.linspace(0, 2 * pi, n + 1)[:-1]]
def _sp3(pts, n=6):
    from ck import spline
    return [tuple(p) for p in spline(pts, n)]
srad = lambda rs, n=6: list(np.interp(np.linspace(0, len(rs) - 1, (len(rs) - 1) * n + 1), range(len(rs)), rs))
def cork(b, z, r=.13, h=.24): b.lathe([(0, z), (r * .88, z), (r, z + h * .35), (r * 1.12, z + h * .55), (r * 1.12, z + h * .9), (r, z + h), (0, z + h)], 'wood:birch', n=20)
def bottle(b, prof, col, neon, zt, neck, label=None):
    """glass bottle with glowing drink inside"""
    pr = A(prof); b.lathe([(0, pr[0][1] - .02)] + [tuple(p) for p in pr] + [(0, pr[-1][1])], 'gem:' + col, n=32, sharp=70); m = int(len(pr) * .62); b.lathe([(0, pr[0][1] + .05)] + [(p[0] * .86, max(p[1], pr[0][1] + .05)) for p in pr[:m]] + [(0, pr[m - 1][1] + .015)], 'neon:' + neon, n=28, sharp=70); b.lathe([(neck, zt - .07), (neck + .05, zt - .05), (neck + .05, zt + .03), (neck, zt + .05), (neck - .03, zt + .05)], 'gold', n=26); cork(b, zt - .02, neck * .95); b.coil(zt - .30, zt - .16, neck + .015, 3, 'cloth:cream', .022)
def bounds():
    P = np.vstack([A([o.matrix_world @ v.co for v in o.data.vertices]) for o in bpy.data.objects if o.type == 'MESH']); return P
def neon_look(m): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Strength'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .2
def picture(path, view, W, Hh, smp):
    [neon_look(m) for m in bpy.data.materials if m.name.startswith('Neon_')]; sc = bpy.context.scene; stage(sc, W, Hh, smp, int(os.environ.get('TH', 1))); P = bounds(); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; az, el = rad(view[0]), rad(view[1]); d = A([sn(az) * cs(el), -cs(az) * cs(el), sn(el)]); roll = view[2] if len(view) > 2 else 0; cam = bpy.data.cameras.new('c'); cam.type = 'PERSP'; cam.lens = 85; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; q = Vc(-d).to_track_quat('-Z', 'Y'); from mathutils import Quaternion as Q_; q = q @ Q_((0, 0, 1), rad(roll)); R = A(q.to_matrix()); Q = (P - c) @ R; mid = (Q.min(0) + Q.max(0)) / 2; Q -= mid; c = c + R @ mid; asp = W / Hh; tw = 18 / 85 if asp >= 1 else 18 / 85 * asp; th = tw / asp; D = max((np.abs(Q[:, 0]) / tw + Q[:, 2]).max(), (np.abs(Q[:, 1]) / th + Q[:, 2]).max()) * 1.05; co.location = Vc(c + d * D); co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = q; cam.clip_end = 500; lights(sc, c, max(np.ptp(Q[:, 0]), np.ptp(Q[:, 1])) * .62); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def build_item(name, f):
    import rbx, bk; from PIL import Image; O = rbx.OPT; k = ITEMS[name][1]; d = f'{O["OUT"]}/{name}'; os.makedirs(d + '/textures', exist_ok=True); t = time.time(); Q = O['Q']; size = int(O.get('size') or (512 if Q else 1024))
    bpy.ops.wm.read_factory_settings(use_empty=True); b = Item(name, sum(map(ord, name))); f(b); obs = b.finish(size, True, d + '/textures', 6 if Q else 12); P0 = bounds(); T = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs}; e = np.ptp(P0, 0); print(f'{name}: size {e[0]:.2f} wide, {e[1]:.2f} deep, {e[2]:.2f} high (studs, a character is 5), triangles {sum(T.values())}'); [print('  WARNING', n, 'has more than 20000 triangles, Roblox will not import it') for n, v in T.items() if v >= 20000]
    [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m.name.startswith('P_')]; [bpy.data.images.remove(i) for i in list(bpy.data.images) if not i.filepath.endswith('.jpg')]
    if not Q and 'pic' not in O:
        K = dict(path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', add_leaf_bones=False, mesh_smooth_type='FACE', bake_anim=False); bpy.ops.export_scene.fbx(filepath=f'{d}/{name}.fbx', object_types={'MESH'}, **K); bpy.ops.export_scene.gltf(filepath=f'{d}/{name}.glb', export_format='GLB', export_lights=False, export_cameras=False)
        for x in ('fbx', 'glb'): print('  file:', f'{name}.{x} {os.path.getsize(f"{d}/{name}.{x}") / 1e6:.1f} MB')
    v = k.get('view', (24, 8, -28)); V = [v] if Q else [v, (v[0] + 180, v[1], -v[2] if len(v) > 2 else 0)]; I = []; keep = set(bpy.data.objects)
    for w in V:
        p = f'{d}/{name}.png'; picture(p, w, 560 if Q else 720, 560 if Q else 720, 10 if Q else 28); a = Image.open(p).convert('RGBA'); B = Image.new('RGBA', a.size, (232, 236, 242, 255)); B.alpha_composite(a); I.append(B.convert('RGB')); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in keep]
    w, h = I[0].size; S = Image.new('RGB', (w * len(I), h)); [S.paste(a, (w * i, 0)) for i, a in enumerate(I)]; S.save(p); print(f'  picture: {p}   {time.time() - t:.0f} s', flush=True)
