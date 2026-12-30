"""show.py KIND SHOT T W H SAMPLES OUT : one picture of a battle scene. SHOT = name or number of a camera shot, T = 0..1 inside the shot. KIND = kingdom, or FILE.py:function"""
import sys, os, time, importlib.util; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..']; os.environ.setdefault('RBX_NO_CALM', '1')
from groundkit import *; import battles, scene, bk
def make(k):
    if '.py:' in k: f, n = k.rsplit(':', 1); sys.path.insert(0, H + '/../..'); s = importlib.util.spec_from_file_location('my_scene', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); import hook; return hook.make_map(hook.BATTLES[n])
    return battles.kingdom(k)
def add_people(M):
    """soldiers as copies"""
    if not getattr(M, 'people3', None): return
    P = [(n, x, y, float(M.height(A([x]), A([y]))[0]), a) for n, x, y, a in M.people3] + [(n, x, y, 24.0, a) for n, x, y, a in []]; need(sorted({p[0] for p in P})); C = {}
    for n in sorted({p[0] for p in P}):
        with bpy.data.libraries.load(f'{LIB}{safe(n)}.blend', link=False) as (a, b): b.collections = [safe(n)]
        C[n] = b.collections[0]; merge_materials()
    for i, (n, x, y, z, a) in enumerate(P): o = bpy.data.objects.new(f'P{i}', None); o.instance_type = 'COLLECTION'; o.instance_collection = C[n]; o.location = (x, y, z + .02); o.rotation_euler = (0, 0, rad(a)); M.top.objects.link(o)
def light_up(M, W, Hh, smp):
    K = getattr(M, 'look', battles.SET['green']); sc = bpy.context.scene; scene.engine(sc, W, Hh, smp); t_, h_, k_ = K['sky']; scene.world(sc, t_, h_, k_, tuple(.68 * a + .32 * b for a, b in zip(t_, h_))); c, e, el, az = K['sun']; l = bpy.data.lights.new('Sun', 'SUN'); l.energy = e; l.color = c; l.angle = .02; o = bpy.data.objects.new('Sun', l); sc.collection.objects.link(o); o.rotation_euler = (rad(90 - el), 0, rad(az - 180)); sc.cycles.max_bounces = 4
    for m in bpy.data.materials:
        if m.name.startswith('Neon'): b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Strength'].default_value = .92
    return K
def aim(sc, W, Hh, p, g, lens):
    c = sc.camera or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if not sc.camera: sc.collection.objects.link(c); sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y = W, Hh; c.data.lens = lens; c.data.sensor_fit = 'HORIZONTAL' if W >= Hh else 'VERTICAL'; c.data.clip_end = 4000; c.data.clip_start = .3; c.location = p; c.rotation_euler = (V(g) - V(p)).to_track_quat('-Z', 'Y').to_euler()
if __name__ == '__main__':
    k, shot, T, W, Hh, smp, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), *map(int, sys.argv[4:7]), sys.argv[7]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); M = make(k); M.build(); add_people(M); K = light_up(M, W, Hh, smp); q = next((s for i, s in enumerate(M.shots) if shot in (s[0], str(i))), None); mix = lambda a, b: tuple(u + (v - u) * T for u, v in zip(a, b))
    if ',' in shot: a = [float(v) for v in shot.split(',')]; p, g, ln = a[:3], a[3:6], a[6]
    else: p, g, ln = mix(q[2], q[3]), mix(q[4], q[5]), q[6]
    M.lights(near=g, r=150, k=700, most=14); aim(bpy.context.scene, W, Hh, p, g, ln); bpy.context.scene.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print('picture', out, 'pieces', len(M.L), 'people', len(M.people3), 'triangles', M.tris(), f'{time.time() - t0:.0f} s', flush=True); sys.stdout.flush(); os._exit(0)
