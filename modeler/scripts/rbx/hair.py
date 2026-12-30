"""hair.py: make hair from locks (hairkit.py) and pull it close to the head (slim.py). Clean strands, painted shine, one mesh under 4000 triangles"""
import os, time, math, shutil, inspect
import bpy, numpy as np
from PIL import Image
import hairkit, styles, slim, nob
from styles import *
HAIRS = {}; STYLES = {n: f for n, f in styles.NAMES.items()} if hasattr(styles, 'NAMES') else {}
STYLES.update({n: f for n, f in vars(styles).items() if inspect.isfunction(f) and f.__module__ == 'styles' and not inspect.signature(f).parameters and n not in ('C2',)})
def hair(slim=True):
    """@hair() over a function without arguments that calls start(...) and then the lock functions"""
    def d(f): HAIRS[f.__name__] = f; return f
    return d
def file(n, design=None, out=None):
    """ready hair FBX; made the first time it is needed"""
    d = out or nob.CACHE + '/hair'; p = f'{d}/{n}.fbx'
    if out is None and os.path.exists(p): return p
    f = design or HAIRS.get(n) or STYLES.get(n)
    if f is None: raise KeyError(f'there is no hair "{n}". Ready hairs: ' + ' '.join(sorted(k for k in STYLES if k[0].islower())))
    os.makedirs(d, exist_ok=True); raw = d + '/raw_' + n; keep = bpy.data.filepath; hairkit.build(n, f, raw); slim.main(n, raw, d); shutil.rmtree(raw, ignore_errors=True); return p
def build_hair(name, f):
    import rbx; O = rbx.OPT; Q = O['Q']; t = time.time(); d = f'{O["OUT"]}/{name}'; os.makedirs(d, exist_ok=True); p = file(name, f, d); W = 380 if Q else 480; o = next(o for o in bpy.data.objects if o.type == 'MESH'); n = sum(len(p.vertices) - 2 for p in o.data.polygons); e = np.ptp([v.co[:] for v in o.data.vertices], 0); print(f'{name}: size {e[0]:.2f} wide, {e[1]:.2f} deep, {e[2]:.2f} high (the head is 1.2 wide), {n} triangles' + ('' if n < 4000 else '  WARNING: hair for the Roblox Marketplace must stay under 4000'))
    [o.data.transform(o.matrix_world), o.matrix_world.identity()]; h = hairkit.headobj(); sc = bpy.context.scene; import scene; scene.engine(sc, W, W, 10 if Q else 24); I = []; dummy = bpy.data.objects.new('none', None)
    if sc.world is None: sc.world = bpy.data.worlds.new('w')
    for v in ('front', 'threequarter', 'side', 'back'): hairkit.render(o, dummy, 'hd', [v], f'{d}/tmp', W, 10 if Q else 24); q = f'{d}/tmp_{v}.png'; I.append(Image.open(q).convert('RGB')); os.remove(q)
    S = Image.new('RGB', (2 * W, 2 * W)); [S.paste(a, ((i % 2) * W, (i // 2) * W)) for i, a in enumerate(I)]; S.save(f'{d}/{name}.png'); print(f'  file: {name}.fbx {os.path.getsize(p) / 1e6:.1f} MB (texture inside)\n  picture: {d}/{name}.png   {time.time() - t:.0f} s', flush=True)
