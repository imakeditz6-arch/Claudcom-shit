"""Paint the blocks, build the 15 parts and the joints in Blender, export for Roblox."""
import math, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks as K, paint as Q


def raster(B, pos, k, size):
    """for every texture pixel: which face group, which 3D point and which direction"""
    P = np.zeros((size, size, 3), 'f'); N = np.zeros((size, size, 3), 'f'); G = np.full((size, size), -1, 'i2'); names = []; e = .75
    for part, p, n, uv, isl, grp in B.F:
        if isl < 0: continue        # the head has its own plain texture
        if grp not in names: names.append(grp)
        g = names.index(grp); d = B.isl[isl][2] * k; t = (uv * d + pos[isl]) * size
        for tri in ((0, 1, 2), (0, 2, 3))[:len(p) - 2]:
            a, b, c = t[list(tri)]; den = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(den) < 1e-9: continue
            lo = np.floor(np.min([a, b, c], 0) - 1).astype(int).clip(0, size - 1); hi = np.ceil(np.max([a, b, c], 0) + 1).astype(int).clip(0, size); X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
            w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / den; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / den; w0 = 1 - w1 - w2; L = max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)); m = e * L / abs(den); ok = (w0 > -m) & (w1 > -m) & (w2 > -m)
            if not ok.any(): continue
            j, i = np.nonzero(ok); W = np.stack([w0[ok], w1[ok], w2[ok]], 1); inside = W.min(1) >= -1e-6; j += lo[1]; i += lo[0]; W = np.clip(W, 0, 1); W /= W.sum(1, keepdims=True); put = inside | (G[j, i] < 0); j, i, W = j[put], i[put], W[put]
            P[j, i] = W @ p[list(tri)]; N[j, i] = W @ n[list(tri)]; G[j, i] = g
    return P, N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9), G, names


def over(dst, src): a = src[..., 3:]; return np.concatenate([src[..., :3] * a + dst[..., :3] * (1 - a), a + dst[..., 3:] * (1 - a)], -1)


def flat(c, n, a=1.0): return np.tile(np.array([*(np.array(c) / 255), a], 'f'), (n, 1))


def bake(D, B, kind, size=2048):
    """returns the cloth and face layer (transparent where skin shows)"""
    girl = D['name'] == 'Girl'; k, pos = K.pack(B); P, N, G, names = raster(B, pos, k, size); T = np.zeros((size, size, 4), 'f'); 
    TO = Q.torso(D, kind, girl); AR = [Q.arm(D, kind, girl, s) for s in (0, 1)]; LE = [Q.leg(D, kind, girl, s) for s in (0, 1)]
    for g, name in enumerate(names):
        m = G == g; X, Y, Z = P[m].T; n = N[m]; c = np.zeros((m.sum(), 4), 'f'); red = np.array([120, 46, 36]) / 255
        if name == 'torso':
            t = np.array(D['torso'])[::-1]; a, b = np.interp(Z, t[:, 0], t[:, 1]), np.interp(Z, t[:, 0], t[:, 2]); A, Bb = D['torso'][0][1:]; u = Q.wrap_u(X * A / a, Y * Bb / b, n, A, Bb, 0); c = Q.sample(TO, 0, D['low'], 4 * (A + Bb), D['top'], u, Z).astype('f')
            under = np.zeros_like(c); under[:, :3] = red; under[:, 3] = .28 * np.clip((Z - D['top'] + .16) / .16, 0, 1); c = over(under, c); s = np.zeros_like(c); s[:, 3] = .34 * (n[:, 2] > .8) * np.clip(1 - (np.abs(X) - .30) / .40, 0, 1); c = over(c, s)
        elif name.endswith('arm') or name.endswith('leg'):
            side = 0 if name.startswith('Left') else 1; W, (a, b), cx, z0, z1 = (AR[side], D['arm'], D['arm_x'], D['hand'], D['top']) if name.endswith('arm') else (LE[side], D['leg'], D['leg_x'], D['floor'], D['low']); cx *= 1 - 2 * side; base = np.zeros_like(c); base[:, :3] = red
            if name.endswith('arm'): base[:, 3] = .13 * np.clip((z0 + .12 - Z) / .12, 0, 1)
            c = over(base, Q.sample(W, 0, z0, 4 * (a + b), z1, Q.wrap_u(X, Y, n, a, b, cx), Z).astype('f'))
            if name.endswith('leg') and kind == 'school' and girl:      # dark shorts under the skirt
                f = np.clip((Z - (D['low'] - .30)) / .012, 0, 1); q = flat(Q.INK, len(X)); q[:, 3] = f; c = over(c, q)
        elif name == 'skirt':
            c = flat(Q.CHAR, len(X)); f = np.clip((D['waist'] - Z) / (D['waist'] - D['low'] + .42 * D['k']), 0, 1); h = ((np.arctan2(Y, X) - np.pi / 2) / (2 * np.pi) * 15) % 1; s = np.interp(h, [0, .10, .25, .42, .55, .64, .74, .86, 1], [.62, .98, 1.38, 1.22, 1.06, .74, .40, .44, .62])
            c[:, :3] *= (1 + (s - 1) * np.clip(f * 2.2, .25, 1))[:, None] * (1.02 - .16 * (1 - f))[:, None]; band = f < .17; c[band, :3] *= .86; c[np.abs(f - .17) < .012, :3] *= .45; ln = np.abs(f - .915) < .012; c[ln, :3] = np.array(Q.WHITE) / 255 * np.clip(s[ln], .5, 1)[:, None] * .92
        elif name in ('cuff', 'sock', 'white'):
            c = flat(Q.WHITE, len(X)); s = np.clip(-n[:, 2], 0, 1) * .25
            if name == 'cuff': zz = Z - D['wrist']; c[np.abs(zz - .105) < .010, :3] = np.array(Q.GOLD) / 255; s += .18 * (zz < .02)
            if name == 'white': s = .30 * np.clip((D['top'] - .10 - Z) / .12, 0, 1) + .12 * (n[:, 1] > -.55)
            c[:, :3] *= (1 - s)[:, None] * np.array([1, .985, 1.0])
        elif name == 'bow':
            c = flat(Q.RED, len(X)); z = (Z - (D['top'] - .235 * D['k'])) / D['k']; r = np.abs(X) / D['k']; s = 1 - .45 * np.exp(-((r - .06) / .035) ** 2) * (r > .055) - .22 * np.clip(-n[:, 1] < .6, 0, 1); s *= 1 + .30 * np.exp(-((r - .17) / .05) ** 2) * (z > -.02); s *= 1 - .20 * (z < -.13) * np.clip((-z - .13) / .1, 0, 1); line = (np.abs(z - .55 * (r - .06) * .5) < .006) & (r > .07) & (r < .19) & (z > -.1); s *= 1 - .35 * line; c[:, :3] = np.clip(c[:, :3] * s[:, None], 0, 1)
            tail = z < -.02; e = tail & (np.abs(r - (.052 + (-z) * .27)) < .007); c[e, :3] = np.array(Q.lt(Q.RED, .6)) / 255
        T[m] = c
    # soft cloth grain, then fill the gaps between islands
    g = np.random.default_rng(1).normal(0, 1, (size, size)); g = gaussian_filter(g, .8) * .55 + gaussian_filter(g, 6) * 5; cl = T[..., 3] > .95; T[..., :3] = np.where(cl[..., None], np.clip(T[..., :3] * (1 + .030 * g[..., None]), 0, 1), T[..., :3])
    i = distance_transform_edt(G < 0, return_distances=False, return_indices=True); T = T[i[0], i[1]]; return T, (k, pos)


def on_skin(T, tone):
    """cloth layer over a skin colour"""
    s = np.ones_like(T); s[..., :3] = np.array(Q.SKIN[tone]) / 255; return over(s, T)


def save(T, path, size, alpha=False):
    a = np.clip(T[::-1], 0, 1); im = Image.fromarray((a[..., :4 if alpha else 3] * 255 + .5).astype('uint8'), 'RGBA' if alpha else 'RGB')
    if im.size[0] != size:
        if alpha: p = a.copy(); p[..., :3] *= p[..., 3:]; n = p.shape[0] // size; p = p.reshape(size, n, size, n, 4).mean((1, 3)); p[..., :3] = np.where(p[..., 3:] > 1e-4, p[..., :3] / np.maximum(p[..., 3:], 1e-4), 0); im = Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype('uint8'), 'RGBA')
        else: im = im.resize((size, size), Image.LANCZOS)
    im.save(path)


def material(name, tex):
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex, check_existing=True); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .25; return m


def make(D, B, J, packed, tex, headtex, name):
    """Blender objects: 15 skinned meshes + joints"""
    import bpy
    k, pos = packed; mats = {True: material(name + '_Head_Material', headtex), False: material(name + '_Body_Material', tex)}
    ad = bpy.data.armatures.new(name + '_Rig'); rig = bpy.data.objects.new(name, ad); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for j, c in J.items(): e = ad.edit_bones.new(j); e.head = c; e.tail = (c[0], c[1], c[2] + .25); e.roll = 0; e.use_connect = False
    for j, p in K.PARENT.items(): ad.edit_bones[j].parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); obs = []
    for part in K.PARTS:
        V, ix, faces, uvs, nor, grp = [], {}, [], [], [], []
        for p, P, N, UV, isl, g in B.F:
            if p != part: continue
            f = []; d, o0 = (B.isl[isl][2] * k, pos[isl]) if isl >= 0 else (1.0, (0, 0))
            for q in P:
                key = tuple(np.round(q, 5))
                if key not in ix: ix[key] = len(V); V.append(q); grp.append(g)
                f.append(ix[key])
            keep = [i for i in range(len(f)) if f[i] != f[i - 1]]
            if len(keep) < 3: continue
            faces.append([f[i] for i in keep]); uvs += [tuple(UV[i] * d + o0) for i in keep]; nor += [tuple(N[i]) for i in keep]
        me = bpy.data.meshes.new(part + '_Geo'); me.from_pydata([tuple(v) for v in V], [], faces); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.clip(np.array(uvs, 'f'), 0, 1).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(faces)); me.materials.append(mats[part == 'Head']); me.update(); me.normals_split_custom_set(nor); o = bpy.data.objects.new(part + '_Geo', me); bpy.context.collection.objects.link(o); o.parent = rig
        vg = {n: o.vertex_groups.new(name=n) for n in ([part] if 'skirt' not in grp else [part, 'LeftUpperLeg', 'RightUpperLeg'])}
        for i, (v, g) in enumerate(zip(V, grp)):
            if g != 'skirt': vg[part].add([i], 1, 'REPLACE'); continue
            f = np.clip((D['low'] + .14 - v[2]) / .34, 0, 1) * .92; s = np.clip(.5 + v[0] / .50, 0, 1); s = s * s * (3 - 2 * s); [vg[n].add([i], float(w), 'REPLACE') for n, w in ((part, 1 - f), ('LeftUpperLeg', f * s), ('RightUpperLeg', f * (1 - s))) if w > 1e-3]
        a = o.modifiers.new('Armature', 'ARMATURE'); a.object = rig; obs.append(o)
    return rig, obs


def export(path, rig, obs):
    import bpy
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [rig] + obs]; bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', bake_anim=False, add_leaf_bones=False, use_custom_props=True, mesh_smooth_type='FACE', object_types={'ARMATURE', 'MESH'})
