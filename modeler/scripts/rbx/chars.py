"""chars.py: blocky Roblox characters: 15 parts with R15 joints, painted clothes, hair and anime face. All have the same height (5.4 studs with hair)"""
import os, sys, time
import numpy as np
from PIL import Image
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'char'))
import people as PP, build as W, bpy, nob, math, hair as _hair
from mathutils import Vector as V
from designs import ALL as CLOTHES
CHARS = {}
def character(**k):
    """@character() over a function that gives back dict(body='Boy' | 'Girl' | 'Skirt', top=, pants=, hair=, col=, tone=, eyes=, mood=, acc=)"""
    def d(f): CHARS[f.__name__] = f; return f
    return d
def light_box(Wd, H, smp, wide, cz):
    sc = bpy.context.scene; import scene; scene.engine(sc, Wd, H, smp); sc.cycles.max_bounces = 4; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.80, .78, .90, 1); b.inputs[1].default_value = .8; ot = next((x for x in w.node_tree.nodes if x.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0], ot.inputs[0])
    m = bpy.data.materials.new('fl'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.62, .60, .72, 1); q.inputs['Roughness'].default_value = 1; me = bpy.data.meshes.new('fl'); P = [(-90, -90, 0), (90, -90, 0)] + [(s * 90, 9 + 6 * math.sin(t), 6 - 6 * math.cos(t)) for t in [math.pi / 2 * i / 12 for i in range(13)] for s in (-1, 1)] + [(-90, 15, 70), (90, 15, 70)]; me.from_pydata(P, [], [(0, 1, 3, 2)] + [(2 + 2 * i, 3 + 2 * i, 5 + 2 * i, 4 + 2 * i) for i in range(13)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('fl', me))
    c = V((0, 0, cz)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; d = wide * 3; cam.data.lens = 108; cam.data.clip_end = 900; cam.location = c + V((0, -d, d * .07)); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for e, a, rx, rz, col in ((1.9, .35, 46, -28, (1, 1, 1)), (.55, .8, 58, 48, (.85, .88, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.angle = a; l.color = col; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    return sc
def build_character(name, f):
    import rbx; O = rbx.OPT; Q = O['Q']; t = time.time(); d = f'{O["OUT"]}/{name}'; os.makedirs(d, exist_ok=True); q = dict(body='Boy', top='U_Black_Tee', pants='B_Black_Jeans', hair='curtain', tone='light', eyes=None, mood='Eyes_Open+Mouth_Smile', col=None); q.update(f()); q['id'] = name; q['eyes'] = q['eyes'] or ('Boy_Dark_Brown' if q['body'] == 'Boy' else 'G01_Star_Layers')
    _hair.file(q['hair']); bpy.ops.wm.read_factory_settings(use_empty=True); rig, obs = PP.make(q, d + '/textures', 1024); T = [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs]; P = np.vstack([[v.co[:] for v in o.data.vertices] for o in obs]); print(f'{name}: {len(obs)} parts, {sum(T)} triangles, {np.ptp(P[:, 2]):.2f} studs high with hair')
    if not Q and 'pic' not in O: W.export(f'{d}/{name}.fbx', rig, obs); print(f'  file: {name}.fbx {os.path.getsize(f"{d}/{name}.fbx") / 1e6:.1f} MB (R15 joints)')
    Wd, H = (380, 500) if Q else (620, 820); sc = light_box(Wd, H, 8 if Q else 20, 6.3, 2.9); I = []; base = Image.open(f'{d}/textures/{name}_head.png').convert('RGB'); hm = next(o for o in obs if o.name.startswith('Head')).data.materials[0]; tn = next(x for x in hm.node_tree.nodes if x.type == 'TEX_IMAGE')
    for p, turn in ((('stand', -12), ('walk', 150)) if Q else (('stand', -12), ('wave', 25), ('walk', 150))): PP.pose(rig, p, 0, 0, turn); sc.render.filepath = f'{d}/tmp.png'; bpy.ops.render.render(write_still=True); I.append(Image.open(f'{d}/tmp.png').convert('RGB'))
    os.remove(f'{d}/tmp.png'); S = Image.new('RGB', (Wd * len(I), H)); [S.paste(a, (Wd * i, 0)) for i, a in enumerate(I)]; S.save(f'{d}/{name}.png'); print(f'  picture: {d}/{name}.png   {time.time() - t:.0f} s', flush=True)
