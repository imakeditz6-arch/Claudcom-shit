"""scene.py: daylight scene and pictures with Blender's Cycles"""
import bpy, math, os, tempfile, numpy as np
from mathutils import Vector as V
from PIL import Image
import bk
def world(sc, top=(.045, .23, .72), hor=(.80, .88, .95), k=.95, mid=(.36, .62, .92)):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; g, s, r, b, o = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeBackground'), N('ShaderNodeOutputWorld'); L = nt.links.new; L(g.outputs['Generated'], s.inputs[0]); L(s.outputs['Z'], r.inputs[0]); L(r.outputs[0], b.inputs[0]); L(b.outputs[0], o.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*hor, 1); e[1].position = .55; e[1].color = (*top, 1); m = e.new(.14); m.color = (*mid, 1); b.inputs[1].default_value = k
def engine(sc, W, H, smp):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = smp; c.use_denoising = True; c.max_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.use_persistent_data = True
def light(sc, kind, e, loc=(0, 0, 0), rot=(0, 0, 0), col=(1, 1, 1), size=.5): l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; (setattr(l, 'angle', size) if kind == 'SUN' else setattr(l, 'shadow_soft_size', size) if kind == 'POINT' else setattr(l, 'size', size)); o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
def ground(sc, R, mat='pavement', lawn=True):
    def quad(n, r, z, m, t=1.): me = bpy.data.meshes.new(n); me.from_pydata([(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); u.data.foreach_set('uv', [0, 0, t, 0, t, t, 0, t]); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
    g = bpy.data.materials.new('lawn'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.17, .36, .07, 1) if lawn else (.35, .36, .38, 1); b.inputs['Roughness'].default_value = .95; quad('lawn', 2000, -.09, g); lawn and quad('ground', R, -.03, bk.material(mat), 2 * R / 16)
def camera(sc, P, az, el, lens=52, pad=1.05):
    """camera that sees all points"""
    W, H = sc.render.resolution_x, sc.render.resolution_y; az, el = math.radians(az), math.radians(el); D = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); r = np.array([math.cos(az), math.sin(az), 0]); u = np.cross(D, r); u = u if u[2] > 0 else -u; q = np.stack([P @ r, P @ u, P @ D], 1); k = 2 * lens / 36; fx, fy = (k, k * W / H) if W >= H else (k * H / W, k); mx, my = [(q[:, i].max() + q[:, i].min()) / 2 for i in (0, 1)]; d = max((np.abs(q[:, 0] - mx) * pad * fx + q[:, 2]).max(), (np.abs(q[:, 1] - my) * pad * fy + q[:, 2]).max()); p = r * mx + u * my + D * d
    c = sc.camera or bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.camera or sc.collection.objects.link(c); sc.camera = c; c.data.lens = lens; c.data.clip_end = 5000; c.location = V(p); c.rotation_euler = V(-D).to_track_quat('-Z', 'Y').to_euler()
def shot(sc):
    f = tempfile.mktemp('.png'); sc.render.filepath = f; bpy.ops.render.render(write_still=True); a = np.array(Image.open(f).convert('RGB')); os.remove(f); return a
def shots(b, P, VV, W, H, smp, opt):
    sc = bpy.context.scene; engine(sc, W, H, smp); night = opt.get('night'); world(sc, *(((.004, .008, .03), (.03, .04, .10), .8) if night else ())); light(sc, 'SUN', .25 if night else 4., rot=(50, 0, -32), col=(.6, .7, 1) if night else (1, .92, .80), size=.05)
    for x, y, z, e, r, c in getattr(b, 'lights', []): light(sc, 'POINT', e * (1100 if night else 700) * (r / 14) ** 2, (x, y, z), col=c, size=.6)
    ground(sc, 8 * math.ceil((np.abs(P[:, :2]).max() + 9) / 8)); T = []
    for az, el in VV: camera(sc, P, az, el); T.append(shot(sc))
    return T
def clean(extra=()):
    """leave only the model"""
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA') or o in extra or o.name.split('.')[0] in ('lawn', 'ground'): bpy.data.objects.remove(o)
