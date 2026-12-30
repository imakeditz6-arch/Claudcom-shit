"""slim.py NAME [K] : pull a finished hair closer to the head (smaller, lighter look), same strands and texture.
Clips and bows keep their shape and just move with the hair."""
import bpy, sys, os, numpy as np
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); SIDE, TOP, RIGID = .46, .62, .80


def base(d):
    """distance from the head centre to the head surface in direction d (round block sides below, soft dome above)"""
    x, y, z = np.abs(d).T; h = (x ** 2.7 + y ** 2.7) ** (1 / 2.7); return .6 / np.maximum((h ** 4.5 + z ** 4.5) ** (1 / 4.5), 1e-6)


def warp(p, side=SIDE, top=TOP):
    p = np.asarray(p, float); q = p.copy(); up = p[:, 2] > 0; d = p.copy(); d[~up, 2] = 0; r = np.linalg.norm(d, axis=1); u = d / np.maximum(r, 1e-6)[:, None]; b = base(u); k = side + (top - side) * np.clip(u[:, 2], 0, 1) ** 2; n = np.where(r > b, b + k * (r - b), r); q = u * n[:, None]; q[~up, 2] = p[~up, 2]
    low = np.clip((-.50 - p[:, 2]) / .12, 0, 1); s = np.sign(p[:, 1]); far = np.abs(p[:, 1]) > .44; q[:, 1] = np.where(far, s * np.maximum(np.abs(q[:, 1]), .445 * low + np.abs(q[:, 1]) * (1 - low)), q[:, 1]); return q


def main(name, src, out):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{src}/{name}.fbx'); o = next(o for o in bpy.data.objects if o.type == 'MESH'); me = o.data; me.transform(o.matrix_world); o.matrix_world.identity(); n = len(me.vertices)
    P = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float); L = np.array([l.vertex_index for l in me.loops]); CN = np.array([c.vector[:] for c in me.corner_normals]); uv = np.empty(len(L) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    Q = warp(P); e = 1e-4; J = np.stack([(warp(P + e * np.eye(3)[i]) - warp(P - e * np.eye(3)[i])) / (2 * e) for i in range(3)], 2); JT = np.linalg.pinv(J).transpose(0, 2, 1); M = np.einsum('nij,nj->ni', JT[L], CN); bad = ~np.isfinite(M).all(1) | (np.linalg.norm(M, axis=1) < 1e-6); M[bad] = CN[bad]; M /= np.linalg.norm(M, axis=1, keepdims=True)
    # loose pieces and their colour
    par = np.arange(n)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for ed in me.edges:
        a, b = find(ed.vertices[0]), find(ed.vertices[1])
        if a != b: par[a] = b
    root = np.array([find(i) for i in range(n)]); im = next(i for i in bpy.data.images if i.size[0]); w = im.size[0]; px = np.empty(w * w * 4, 'f'); im.pixels.foreach_get(px); px = px.reshape(w, w, 4)[..., :3].mean(2); col = px[(uv[:, 1] * w).astype(int).clip(0, w - 1), (uv[:, 0] * w).astype(int).clip(0, w - 1)]; clip = []
    for g in np.unique(root):
        v = np.nonzero(root == g)[0]; c = col[np.isin(L, v)]; s = np.ptp(P[v], axis=0)
        if np.quantile(c, .7) > .55 and np.linalg.norm(s) < .95: clip.append(v)
    groups = []
    for v in clip:      # pieces of one bow or clip stay together
        lo, hi = P[v].min(0) - .03, P[v].max(0) + .03; hit = [g for g in groups if (g[1] < hi).all() and (g[2] > lo).all()]; new = [np.concatenate([v] + [g[0] for g in hit]), np.min([lo] + [g[1] for g in hit], 0), np.max([hi] + [g[2] for g in hit], 0)]; groups = [g for g in groups if not any(g is h for h in hit)] + [new]
    for v, *_ in groups:
        c = P[v].mean(0); c2 = warp(c[None])[0]; d = c.copy(); d[2] *= .5; d /= np.linalg.norm(d); Q[v] = c2 + d * .035 + (P[v] - c) * RIGID; m = np.isin(L, v); M[m] = CN[m]
    T = np.array([p.vertices[:] for p in me.polygons]); tr = root[T[:, 0]]      # a strand that would fold over keeps its own shape
    for g in np.unique(root):
        f = T[tr == g]; v = np.nonzero(root == g)[0]; vol = lambda A: np.einsum('ij,ij->i', A[f[:, 0]] - A[v].mean(0), np.cross(A[f[:, 1]] - A[v].mean(0), A[f[:, 2]] - A[v].mean(0))).sum()
        if vol(P) > 0 >= vol(Q): Q[v] = warp(P[v].mean(0)[None])[0] + (P[v] - P[v].mean(0)) * .7; m = np.isin(L, v); M[m] = CN[m]; print(name, 'kept the shape of 1 strand')
    if groups == [] and name[0] == 'G': print('note: no light clips found in', name)
    me.vertices.foreach_set('co', Q.astype('f').ravel()); me.update(); me.normals_split_custom_set([tuple(x) for x in M]); os.makedirs(out, exist_ok=True); o.name = name; me.name = name
    im.filepath_raw = f'{out}/{name}_texture.png'; im.file_format = 'PNG'; im.save(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f'{out}/{name}.fbx', use_selection=True, path_mode='COPY', embed_textures=True, axis_forward='Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', bake_anim=False); f = lambda A: np.ptp(A, axis=0).round(2); print(name, 'size', f(P), '->', f(Q), 'tris', len(me.polygons), 'clips', len(groups))


