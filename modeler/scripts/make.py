"""make.py FILE.py [Name ...] [--quick] [--view=az,el] [--pic] [--out=DIR]
Builds everything in FILE.py: model -> check -> .fbx + .glb -> one preview picture (4 views, with a 5 stud character for size).
--quick = picture only, small and fast (use it while you work)   --pic = no files, only the picture"""
import sys, os, time, json, math, traceback, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/rbx']
a = [x for x in sys.argv[1:] if not x.startswith('--')]; O = {x[2:].split('=')[0]: (x.split('=', 1) + [''])[1] for x in sys.argv[1:] if x.startswith('--')}
if not a: print(__doc__); sys.exit()
if 'quick' in O: os.environ['RBX_NO_CALM'] = '1'
import numpy as np
from PIL import Image, ImageDraw
import nob, rbx, base, bk
from make_person import person
FILE, ONLY, OUT = a[0], a[1:], os.path.abspath(O.get('out') or 'out'); Q = 'quick' in O
def check(b, name):
    """simple rules that catch most mistakes"""
    P = np.vstack([np.vstack(g[0]) for g in b.g.values()]); lo, hi = P.min(0), P.max(0); T = b.tris(); W = []; tot = sum(T.values())
    if hi[2] - lo[2] < .05: W.append('the model is flat')
    if lo[2] < -1.2: W.append(f'something is {-lo[2]:.1f} studs under the ground (z must be 0 or more)')
    if lo[2] > .15: W.append(f'the model floats {lo[2]:.1f} studs over the ground')
    if tot > 250000: W.append(f'{tot} triangles is heavy for a phone game, use fewer leaves and tiles')
    # pieces that touch nothing
    L, tag = [], []
    for (part, grp), g in b.g.items():
        for p in g[0]: L.append((p.min(0), p.max(0))); tag.append(grp)
    A0, A1 = np.array([l[0] for l in L]) - .06, np.array([l[1] for l in L]) + .06; n = len(L); seen = A0[:, 2] < .12; todo = list(np.nonzero(seen)[0])
    while todo: i = todo.pop(); t = ((A0 <= A1[i]) & (A1 >= A0[i])).all(1) & ~seen; seen |= t; todo += list(np.nonzero(t)[0])
    fl = [i for i in np.nonzero(~seen)[0] if not tag[i].startswith(('Leaves', 'Glow', 'Glass'))]
    if len(fl): W.append(f'{len(fl)} pieces float in the air: ' + '; '.join(f'{tag[i]} near x={(L[i][0][0] + L[i][1][0]) / 2:.1f} y={(L[i][0][1] + L[i][1][1]) / 2:.1f} z={(L[i][0][2] + L[i][1][2]) / 2:.1f}' for i in fl[:6]))
    print(f'{name}: size {hi[0] - lo[0]:.1f} wide, {hi[1] - lo[1]:.1f} deep, {hi[2] - lo[2]:.1f} high (studs, a character is 5), {tot} triangles, {len(T)} materials'); [print('  WARNING', w) for w in W]; return P, lo, hi
def sheet(T, path, title):
    n = len(T); c = 2 if n > 1 else 1; h, w = T[0].shape[:2]; r = math.ceil(n / c); im = Image.new('RGB', (c * w + (c - 1) * 6, r * h + (r - 1) * 6), 'white')
    for i, t in enumerate(T): im.paste(Image.fromarray(t), ((i % c) * (w + 6), (i // c) * (h + 6)))
    im.save(path, quality=92)
def views(f, b):
    if O.get('view'): az, el = map(float, O['view'].split(',')); return [(az, el)]
    az, el = getattr(f, 'opt', {}).get('view', (28, 12)); inside = getattr(f, 'opt', {}).get('open')
    return [(az, el), (-az, el), (0, 4), (az, 50)] if inside else [(az, el), (-az, el), (180 - az, el + 4), (az, 48)]
def export(name, d, P0):
    """fbx + glb from the Blender scene; both are opened again and compared"""
    import bpy; out = []
    for im in bpy.data.images:       # small copies of the pictures for the game
        p = bpy.path.abspath(im.filepath)
        if p and os.path.exists(p) and '/textures/' in p:
            os.makedirs(nob.CACHE + '/small', exist_ok=True); q = nob.CACHE + '/small/' + os.path.basename(p)
            if not os.path.exists(q): i = Image.open(p); m = 1024 if 'palette' in p else 512; (i.resize((m, m), Image.LANCZOS) if i.size[0] > m else i).save(q, quality=90)
            im.filepath = q; im.reload()
    f, g = f'{d}/{name}.fbx', f'{d}/{name}.glb'; bpy.ops.export_scene.fbx(filepath=f, bake_anim=False, object_types={'MESH', 'ARMATURE'}, path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', add_leaf_bones=False, mesh_smooth_type='FACE'); bpy.ops.export_scene.gltf(filepath=g, export_format='GLB', export_yup=True, export_apply=True, export_lights=False, export_cameras=False, export_animations=False); tr = lambda: sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons); t0 = tr(); bad = max((len(p.data.polygons), p.name) for p in bpy.data.objects if p.type == 'MESH')
    for q, op in ((f, bpy.ops.import_scene.fbx), (g, bpy.ops.import_scene.gltf)):
        bpy.ops.wm.read_factory_settings(use_empty=True); op(filepath=q); bpy.context.view_layer.update(); P = np.vstack([np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]) for o in bpy.data.objects if o.type == 'MESH']); ok = tr() == t0 and np.abs(P.min(0) - P0.min(0)).max() < .1 and np.abs(P.max(0) - P0.max(0)).max() < .1; out.append(f'{os.path.basename(q)} {os.path.getsize(q) / 1e6:.1f} MB {"ok" if ok else "PLEASE CHECK, it came back different"}')
    return out
def build(name, f):
    t = time.time(); d = f'{OUT}/{name}'; os.makedirs(d, exist_ok=True); W, Hh = (520, 400) if Q else (700, 560); smp = 6 if Q else 20
    if not nob.FAKE: import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
    b = bk.Kit(name, sum(map(ord, name))); f(b); P, lo, hi = check(b, name); me = b.finish(); V = views(f, b); V = V[:2] if Q and len(V) > 2 else V; T = []; px = float(hi[0] + 2.6); py = float(lo[1] if not getattr(f, 'opt', {}).get('open') else lo[1] + 2); q = person(px, py, 20)
    if nob.FAKE:
        import soft; pm = q.finish(); F = np.vstack([P, np.vstack([m['P'] for m in pm])]); T = [soft.draw(me + pm, v, W, Hh, F) for v in V]
        if not Q and 'pic' not in O: soft.glb(me, f'{d}/{name}.glb', name); print('  file:', f'{name}.glb {os.path.getsize(f"{d}/{name}.glb") / 1e6:.1f} MB (made without Blender, so there is no .fbx; Roblox opens .glb too)')
    else:
        import scene; n0 = set(bpy.data.objects); q.finish(); pm = [o for o in bpy.data.objects if o not in n0]; F = np.vstack([P, np.vstack([np.vstack(g[0]) for g in q.g.values()])]); T = scene.shots(b, F, V, W, Hh, smp, getattr(f, 'opt', {}))
        if not Q and 'pic' not in O: scene.clean(pm); [print('  file:', x) for x in export(name, d, P)]
    sheet(T, f'{d}/{name}.png', name); print(f'  picture: {d}/{name}.png   {time.time() - t:.0f} s', flush=True)
if __name__ == '__main__':
    s = importlib.util.spec_from_file_location('model_file', FILE); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); R = {}
    for n, f in base.BUILD.items(): R[n] = (build, f)
    for kind in getattr(rbx, 'KINDS', []): R.update({n: (kind[1], f[0] if isinstance(f, tuple) else f) for n, f in kind[0].items()})
    R = {n: v for n, v in R.items() if not ONLY or n in ONLY}
    if not R: print('nothing to build: put @building() (or @item(), @monster(), @character()) over your function'); sys.exit(1)
    rbx.OPT = dict(O, Q=Q, OUT=OUT); bad = 0
    for n, (go, f) in R.items():
        try: go(n, f)
        except Exception as e:
            bad = 1; tb = [q for q in traceback.extract_tb(e.__traceback__)]; mine = [q for q in tb if os.path.abspath(q.filename) == os.path.abspath(FILE)]; q = (mine or tb)[-1]; print(f'{n}: ERROR {type(e).__name__}: {str(e)[:1800]}\n  in {os.path.basename(q.filename)} line {q.lineno}: {(q.line or "")[:200]}'); z = tb[-1]; z is q or print(f'  from {os.path.basename(z.filename)} {z.name}() line {z.lineno}')
    sys.stdout.flush(); os._exit(bad)
