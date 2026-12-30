"""save_piece.py NAME ... : builds pieces and keeps them in the cache (used by groundkit.need)"""
import sys, os, json, time, traceback; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..']; os.environ.setdefault('RBX_NO_CALM', '1')
import nob, bpy, numpy as np, bk, importlib, ancient_world as AW, war_camp, lands, kingdoms
if os.path.exists(H + '/riders.py'): import riders
from groundkit import LIB, safe
import base
if os.environ.get('RBX_OWN'): import importlib.util as iu; sys.path.insert(0, H + '/../..'); z = iu.spec_from_file_location('own', os.environ['RBX_OWN']); z.loader.exec_module(iu.module_from_spec(z))
PAL = lambda n: base.BUILD.get(n.split(':')[0]) or AW.PIECES[n.split(':')[0]]
for n in sys.argv[1:]:
    try:
        t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); q = n.split(':')[1:]; k = safe(n); b = bk.Kit(k, sum(map(ord, k))); PAL(n)(b, *q); obs = b.finish(); P = np.vstack([np.vstack(g[0]) for g in b.g.values()]); c = bpy.data.collections.new(k); [c.objects.link(o) for o in obs]
        bpy.data.libraries.write(f'{LIB}{k}.blend', {c}, compress=True); json.dump(dict(lo=[round(float(v), 3) for v in P.min(0)], hi=[round(float(v), 3) for v in P.max(0)], tri=int(sum(b.tris().values())), mesh=len(obs), lights=[[float(v) for v in l[:5]] + [list(map(float, l[5]))] for l in b.lights]), open(f'{LIB}{k}.json', 'w')); print('ok', n, sum(b.tris().values()), f'{time.time() - t:.0f}s', flush=True)
    except Exception as e: q = traceback.extract_tb(e.__traceback__)[-3:]; print('!!', n, repr(e)[:200], [(z.name, z.lineno) for z in q], flush=True)
sys.stdout.flush(); os._exit(0)
