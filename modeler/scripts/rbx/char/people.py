"""people.py : finished characters in one file: body with outfit, hair and face (15 parts, R15 joints, same height).
The hair is part of the Head, so nothing has to be put together by hand."""
import sys, os, glob, math, numpy as np, bpy, bmesh
import blocks as K, build as W, out as O, designs as DD, story_wear, fun_wear, cv2, re, hats
import nob, time
def panels_(n):
    """paints a piece of clothing the first time, then keeps it"""
    p = nob.CACHE + '/char/panels_' + n + '.npz'; os.makedirs(nob.CACHE + '/char', exist_ok=True)
    if n not in DD.ALL: raise KeyError(f'there is no clothing "{n}". There are: ' + ' '.join(DD.ALL))
    if not os.path.exists(p): d = DD.ALL[n]['f']().done(); np.savez(p, sole=np.array(tuple(d['sole'])), **{k: ((v * 255 + .5).astype('uint8')) for k, v in d.items() if isinstance(v, np.ndarray)})
    z = np.load(p); d = {k: z[k].astype('f') / 255 for k in z.files if k != 'sole'}; d['sole'] = tuple(int(x) for x in z['sole']); d['kind'] = DD.ALL[n]['kind']; d['skirt'] = None; return d
def tone_(a, m):
    """colour version of a piece of clothing: h = turn the colour (degrees), s = strength, v = brightness"""
    a = np.asarray(a, 'f')
    if a.ndim != 3: return tone_(a.reshape(1, -1, a.shape[-1]), m).reshape(a.shape)
    c = cv2.cvtColor(np.clip(a[..., :3], 0, 1).copy(), cv2.COLOR_RGB2HSV); c[..., 0] = (c[..., 0] + m.get('h', 0)) % 360; c[..., 1] = np.clip(c[..., 1] * m.get('s', 1), 0, 1); c[..., 2] = np.clip(c[..., 2] * m.get('v', 1), 0, 1); o = a.copy(); o[..., :3] = cv2.cvtColor(c, cv2.COLOR_HSV2RGB) * np.array(m.get('mul', (1, 1, 1)), 'f'); return o
def mods(n):
    b, _, m = n.partition('@'); m, _, x = m.partition('#'); d = {k: float(v) for k, v in re.findall(r'([hsv])(-?[\d.]+)', m)}
    if x: d['mul'] = tuple(int(x[k:k + 2], 16) / 255 for k in (0, 2, 4))
    return b, d
def panels(n):
    b, m = mods(n); d = panels_(b)
    if m: d = {k: (tone_(v, m) if isinstance(v, np.ndarray) and v.ndim == 3 else v) for k, v in d.items()}; d['sole'] = tuple(int(x) for x in tone_(np.array(d['sole'], 'f')[None, None] / 255, m)[0, 0] * 255)
    return d
def skirt_(n):
    b, m = mods(n)
    if b not in DD.SKIRT: DD.ALL[b]['f']()
    k = dict(DD.SKIRT[b])
    if m:
        g = lambda c: tone_(np.array(c, 'f')[None, None] / (255 if np.max(c) > 1.01 else 1), m)[0, 0] * (255 if np.max(c) > 1.01 else 1); co = k['col']; k['col'] = (lambda U, V: tone_(co(U, V), m)) if callable(co) else g(co); hxs = lambda c: '#%02x%02x%02x' % tuple(int(x) for x in tone_(np.array([[hx(c)]], 'f') / 255, m)[0, 0] * 255) if isinstance(c, str) else (c if callable(c) else g(c)); k['band'] = hxs(k['band']); k['lines'] = [(a, z, hxs(c)) for a, z, c in k['lines']]
    return k
from PIL import Image
from mathutils import Vector as V, Quaternion as Qn, Matrix as Mx
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces') + '/'
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c
def ramp(c):
    c = np.array(c, float); s0 = .5 * c * .34 + .5 * (c / 255) ** 2 * 180; s1 = .5 * c * .60 + .5 * (c / 255) ** 1.5 * 230; s3 = np.minimum(c * 1.25 + 14, c + (255 - c) * .35); s4 = np.minimum(c * 1.6 + 55, c + (255 - c) * .72); return np.array([s0, s1, c, s3, s4]) / 255
def recolor(a, col):
    """dark hair texture -> new hair colour, white clips and streaks stay white"""
    if col is None: return a
    L = a @ np.array([.3, .59, .11]); hair = L < .42; q = np.percentile(L[hair & (L > .02)], (3, 25, 60, 90, 99.3)); q = np.maximum.accumulate(q + np.arange(5) * 1e-4); t = np.interp(L, [0, *q], [0, .25, 1.05, 2.0, 2.9, 3.9]); R = ramp(hx(col)); R = np.vstack([R, R[-1:]]); i = np.clip(t, 0, 3.999).astype(int); f = (np.clip(t, 0, 3.999) - i)[..., None]; out = R[i] * (1 - f) + R[i + 1] * f; k = np.clip((L - .42) / .10, 0, 1)[..., None]; return np.clip(out * (1 - k) + a * k, 0, 1)
def layer(n, eyes):
    for p in (f'{FD}{eyes}/{n}.png', f'{FD}shared/{n}.png'):
        if os.path.exists(p): return Image.open(p).convert('RGBA').resize((1024, 1024))
    raise FileNotFoundError(n)
def face(tone, eyes, mood, blush=True, brow=None):
    im = Image.new('RGBA', (1024, 1024), (*O.SKIN[tone], 255)); L = (['Extra_Blush'] if blush else []) + ['Brows_Normal' if not any(q.startswith('Brows') for q in mood.split('+')) else None] + mood.split('+')
    for l in L:
        if not l or l == 'Brows_None': continue
        s = layer(l, eyes)
        if l == 'Extra_Blush' and tone in ('brown', 'deep'): z = np.array(s); z[..., 3] = (z[..., 3] * .55).astype('uint8'); s = Image.fromarray(z, 'RGBA')
        im.alpha_composite(s)
    return im.convert('RGB')
def hairfile(h): import hair; return hair.file(h)
def make(q, d, size=1024, keep=True):
    """q = dict(id, body, top, pants, hair, col, tone, eyes, mood); writes textures into d; returns rig and parts"""
    who = 'Boy' if q['body'] == 'Boy' else 'Girl'; D = getattr(K, who.upper()); of = 'skirt' if q['body'] == 'Skirt' else 'basic'; B, J = O.body(D, of); pk = K.pack(B); T, P = panels(q['top']), panels(q['pants']); os.makedirs(d, exist_ok=True)
    if of == 'skirt':
        P['skirt'] = skirt_(q['pants'])
    n = q['id']; body = f'{d}/{n}_body.png'; O.save_skin(O.dress(T, P, who, of, size), body, q['tone'], size); fc = face(q['tone'], q['eyes'], q['mood'], who == 'Girl'); headp = f'{d}/{n}_head.png'
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=hairfile(q['hair'])); h = next(o for o in bpy.data.objects if o not in old and o.type == 'MESH'); me = h.data; me.transform(h.matrix_world); h.parent = None; h.matrix_world.identity(); im = next(x for x in me.materials[0].node_tree.nodes if x.type == 'TEX_IMAGE').image; w = im.size[0]; px = np.empty(w * w * 4, 'f'); im.pixels.foreach_get(px); px = px.reshape(w, w, 4)[::-1, :, :3].astype(float); px = recolor(px, q.get('col')); px = cv2.resize(px, (1024, 1024), interpolation=cv2.INTER_AREA) if w > 1024 else px
    A = np.zeros((1024, 2048, 3), 'uint8'); A[:, :1024] = (px * 255 + .5).clip(0, 255); acc = q.get('acc')
    if acc:
        ST = hats.STRIP; A[:1024 - ST, :1024] = cv2.resize(A[:, :1024], (1024, 1024 - ST), interpolation=cv2.INTER_AREA); uv = me.uv_layers[0].data; a = np.empty(len(uv) * 2, 'f'); uv.foreach_get('uv', a); a[1::2] = a[1::2] * (1 - ST / 1024) + ST / 1024; uv.foreach_set('uv', a); nh = [tuple(c.vector) for c in me.corner_normals]; X = np.array([v.co[:] for v in me.vertices]); X, HV, HF, HU, st = hats.build(acc, X); me.vertices.foreach_set('co', X.astype('f').ravel()); me.update(); me.normals_split_custom_set(nh); A[1024 - ST:, :1024] = st; m2 = bpy.data.meshes.new('hat'); m2.from_pydata([tuple(map(float, v)) for v in HV], [], HF); ul = m2.uv_layers.new(name=me.uv_layers[0].name); ul.data.foreach_set('uv', np.array([c for f in HU for c in f], 'f').ravel()); bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m2); bm.free(); m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons)); m2.set_sharp_from_angle(angle=math.radians(42)); m2.materials.append(me.materials[0]); nm = [tuple(c.vector) for c in me.corner_normals] + [tuple(c.vector) for c in m2.corner_normals]; ho = bpy.data.objects.new('hat', m2); bpy.context.collection.objects.link(ho); bpy.ops.object.select_all(action='DESELECT'); ho.select_set(True); h.select_set(True); bpy.context.view_layer.objects.active = h; bpy.ops.object.join(); me = h.data; me.normals_split_custom_set(nm)
    A[:, 1024:] = np.array(fc); Image.fromarray(A).save(headp)      # left half hair, right half face
    rig, obs = W.make(D, B, J, pk, body, headp, n); hd = next(o for o in obs if o.name.startswith('Head')); zs = [v.co.z for v in hd.data.vertices]; hc = (max(zs) + min(zs)) / 2
    uv = hd.data.uv_layers[0].data; a = np.empty(len(uv) * 2, 'f'); uv.foreach_get('uv', a); a = a.reshape(-1, 2); a = np.clip(a, .002, .998); a[:, 0] = .5 + a[:, 0] / 2; uv.foreach_set('uv', a.ravel())
    lay = me.uv_layers[0]; lay.name = 'UVMap'; uv = lay.data; a = np.empty(len(uv) * 2, 'f'); uv.foreach_get('uv', a); a = a.reshape(-1, 2); a[:, 0] = np.clip(a[:, 0], .001, .999) / 2; uv.foreach_set('uv', a.ravel())
    nor = [tuple(c.vector) for c in hd.data.corner_normals] + [tuple(c.vector) for c in me.corner_normals]; me.transform(Mx.Translation((0, 0, hc))); me.materials.clear(); me.materials.append(hd.data.materials[0]); g = h.vertex_groups.new(name='Head'); g.add(list(range(len(me.vertices))), 1, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); hd.select_set(True); bpy.context.view_layer.objects.active = hd; bpy.ops.object.join(); hd.data.update()
    if len(nor) == len(hd.data.loops): hd.data.normals_split_custom_set(nor)
    else: print('NOTE normals', len(nor), len(hd.data.loops))
    return rig, obs
POSE = {'stand': {'LeftUpperArm': (0, -5, 0), 'RightUpperArm': (0, 5, 0)}, 'arms_up': {'LeftUpperArm': (170, -9, 0), 'RightUpperArm': (170, 9, 0)}, 'wave': {'LeftUpperArm': (0, -5, 0), 'RightUpperArm': (170, 14, 0)}, 'point': {'LeftUpperArm': (0, -5, 0), 'RightUpperArm': (88, 0, 0)}, 'scared': {'LeftUpperArm': (128, 0, 0), 'RightUpperArm': (128, 0, 0)}, 'walk': {'LeftUpperArm': (-28, -3, 0), 'RightUpperArm': (28, 3, 0), 'LeftUpperLeg': (24, 0, 0), 'RightUpperLeg': (-24, 0, 0)}}
def pose(rig, p, x=0, y=0, turn=0):
    if 'fl' not in rig: rig['fl'] = min(v.co.z for o in rig.children if o.type == 'MESH' for v in o.data.vertices)
    bpy.context.view_layer.update()
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0)
    for b, e in (POSE[p] if isinstance(p, str) else p).items(): pb = rig.pose.bones[b]; q = Qn((1, 0, 0), math.radians(-e[0])) @ Qn((0, 1, 0), math.radians(e[1])) @ Qn((0, 0, 1), math.radians(e[2])); M = pb.bone.matrix_local.to_quaternion(); pb.rotation_quaternion = M.inverted() @ q @ M
    rig.matrix_world = Mx.Translation((x, y, -rig['fl'])) @ Mx.Rotation(math.radians(turn), 4, 'Z')
