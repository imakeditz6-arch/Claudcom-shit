"""dark film-like picture of a monster with a character next to it, so the size is clear"""
import bpy, math, os, numpy as np; from mathutils import Vector as V, Matrix as Mx
def nodes(name): m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links
def person(at, rz):
    """the blocky size character, 5.1 studs tall"""
    import make_person; old = set(bpy.data.objects); make_person.person(at[0], at[1], rz).finish(); return [o for o in bpy.data.objects if o not in old]
def picture(out, view, W, H, smp, k={}, man=True, fog=(.020, .026, .034), zoom=1., focus=None):
    sc = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in sc.objects:
        if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); M = np.array(o.matrix_world); P.append(a @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
    P = np.vstack(P); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; sz = hi - lo; az, el, _ = view; a, e = math.radians(az), math.radians(el); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))      # az < 0 = camera on the left
    r = V((math.cos(a), math.sin(a), 0)); fwd = -d
    if man: s_ = k.get('man', 1); q = np.array(r) * s_; e1 = float((P @ np.array(r)).max() if s_ > 0 else (P @ np.array(r)).min()); x = r * (e1 * k.get('manx', .80) + s_ * 1.0) + d * (float((P @ np.array(d)).max()) * k.get('many', .75) + 1.0); at = V((x.x, x.y, 0)); person(at, az + (-30 if s_ > 0 else 30)); P = np.vstack([P, np.array(at) + [[-2, -2, 0], [2, 2, 5.6]]])
    # camera
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'; u = r.cross(fwd).normalized(); R = np.array([r, u, d]); f = 50 / 36; ctr = np.array(c) if focus is None else np.array(focus); 
    if focus is None:
        q = P @ R.T; best = None
        lo_, hi_ = 1, 4000
        cx, cy = (q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2
        for _ in range(6):
            D = max((np.abs(q[:, 0] - cx) / (f * .5 / .5 * .5) + 0).max(), 1)
            dist = max((np.abs(q[:, 0] - cx) * 2 * f / .92 + q[:, 2]).max(), (np.abs(q[:, 1] - cy) * 2 * f * W / H / .92 + q[:, 2]).max()); z = dist - q[:, 2]; X, Y = (q[:, 0] - cx) / z, (q[:, 1] - cy) / z; cx += (X.max() + X.min()) / 2 * dist * .8; cy += (Y.max() + Y.min()) / 2 * dist * .8
        pos = np.array([cx, cy, dist / zoom]) @ R
    else: dist = k.get('fd', 14) / zoom; pos = ctr + np.array(d) * dist
    cam.matrix_world = Mx(((r.x, u.x, d.x, pos[0]), (r.y, u.y, d.y, pos[1]), (r.z, u.z, d.z, max(pos[2], .6)), (0, 0, 0, 1))); cam.data.clip_end = 5000
    # ground and fog
    bpy.ops.mesh.primitive_grid_add(size=900, x_subdivisions=2, y_subdivisions=2, location=(0, 0, 0)); gd = bpy.context.object; m, n, l = nodes('ground'); gd.data.materials.append(m); bs = n['Principled BSDF']; tc = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .35; no.inputs['Detail'].default_value = 12; no.inputs['Roughness'].default_value = .68; l.new(tc.outputs['Object'], no.inputs['Vector']); cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .32; cr.color_ramp.elements[1].position = .72; cr.color_ramp.elements[0].color = (.006, .005, .004, 1); cr.color_ramp.elements[1].color = (.050, .040, .029, 1); l.new(no.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .9
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .9; l.new(tc.outputs['Object'], vo.inputs['Vector']); mt = n.new('ShaderNodeMath'); mt.operation = 'MULTIPLY_ADD'; l.new(vo.outputs[0], mt.inputs[0]); mt.inputs[1].default_value = -.35; l.new(no.outputs[0], mt.inputs[2]); bu = n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1; bu.inputs['Distance'].default_value = .5; l.new(mt.outputs[0], bu.inputs['Height']); l.new(bu.outputs[0], bs.inputs['Normal'])
    cd = n.new('ShaderNodeCameraData'); mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = dist * .95; mr.inputs['From Max'].default_value = dist * 3.2; mr.interpolation_type = 'SMOOTHSTEP'; l.new(cd.outputs['View Distance'], mr.inputs['Value']); em = n.new('ShaderNodeEmission'); em.inputs[0].default_value = (*fog, 1); em.inputs[1].default_value = 1; mx = n.new('ShaderNodeMixShader'); l.new(mr.outputs[0], mx.inputs[0]); l.new(bs.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n['Material Output'].inputs[0])
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sp.inputs[0]); cr = n.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = 0; E[0].color = (*fog, 1); E[1].position = .55; E[1].color = (.012, .017, .026, 1); q = E.new(.10); q.color = (fog[0] * 1.15, fog[1] * 1.15, fog[2] * 1.15, 1); l.new(sp.outputs[2], cr.inputs[0]); bg = n['Background']; lp = n.new('ShaderNodeLightPath'); mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; l.new(lp.outputs['Is Camera Ray'], mm.inputs[0]); mm.inputs[1].default_value = -3.0; mm.inputs[2].default_value = 4.0; l.new(mm.outputs[0], bg.inputs[1]); l.new(cr.outputs[0], bg.inputs[0])
    # lights: warm key, cold rim from behind, small fill
    S = float(max(sz)); C = V(c)
    def area(p, size, e, col): L = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); L.data.size = size; L.data.energy = e; L.data.color = col; L.location = p; L.rotation_euler = (C - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(L)
    ks = k.get('key', -1); area(C + d * S * 1.0 + r * ks * S * .9 + V((0, 0, S * 1.1)), S * .35, S * S * 105, (1, .86, .68)); area(C - d * S * 1.1 - r * ks * S * .8 + V((0, 0, S * .75)), S * .45, S * S * 190, (.50, .72, 1)); area(C - d * S * .9 + r * ks * S * 1.2 + V((0, 0, S * .5)), S * .4, S * S * 40, (.6, .78, 1)); area(C + d * S * 1.5 - r * ks * S * 1.0 + V((0, 0, S * .15)), S * .9, S * S * 9, (.70, .82, 1))
    sc.render.engine = 'CYCLES'; sc.cycles.samples = smp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = k.get('exp', .55); sc.render.film_transparent = False; sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
