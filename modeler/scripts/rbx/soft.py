"""soft.py: writes .glb files and draws pictures with numpy only (used when Blender is not there)"""
import json, struct, io, os, math
import numpy as np
from PIL import Image
import nob, tex, bk
FLAT = {'Glass': ((.30, .46, .55), .1, 0, .25), 'Mirror': ((.75, .85, .92), .05, .9, 1), 'Tint': ((.030, .045, .070), .1, 0, 1), 'Glow_Window': ((1, .80, .50), .5, 0, 1), 'Glow_Lamp': ((1, .88, .66), .5, 0, 1)}
def mat(grp):
    """(texture name or None, colour, rough, metal, alpha, glow)"""
    if grp in FLAT: c, r, m, a = FLAT[grp]; return None, c, r, m, a, 'Glow' in grp
    k = grp.split('_')
    if k[0] in ('Neon', 'Gem'): c = tuple((int(bk.NEON[k[1].lower()][i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)); return None, c, .3, 0, 1 if k[0] == 'Neon' else .75, k[0] == 'Neon'
    f = 'palette' if grp in ('Paint', 'Metal', 'Roof', 'Leaves') else grp; tex.need(f); return f, (1, 1, 1), 1, 1 if os.path.exists(f'{tex.D}/{f}_metal.jpg') else 0, 1, False
def tri(m):
    """triangles with their own corners: positions, normals, uv"""
    I = np.array([(f[0], f[i], f[i + 1]) for f in m['F'] for i in range(1, len(f) - 1)]); return I, m['P'][I] + m['at'], m['N'][I], m['UV'][I]
def glb(meshes, path, name, tsize=512):
    B, V, Ac, Im, Tx, Ma, Me, No, seen = bytearray(), [], [], [], [], [], [], [], {}
    def view(b, target=None):
        while len(B) % 4: B.append(0)
        V.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **({'target': target} if target else {}))); B.extend(b); return len(V) - 1
    def acc(a, ct, ty, target, **k): Ac.append(dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=ty, **k)); return len(Ac) - 1
    def image(im, q=90): f = io.BytesIO(); im.convert('RGB').resize((tsize, tsize), Image.LANCZOS).save(f, 'JPEG', quality=q); Im.append(dict(bufferView=view(f.getvalue()), mimeType='image/jpeg')); Tx.append(dict(source=len(Im) - 1, sampler=0)); return dict(index=len(Tx) - 1)
    def material(grp):
        t, c, r, m, a, gl = mat(grp); key = t or grp
        if key in seen: return seen[key]
        p = dict(baseColorFactor=[*map(float, c), float(a)], roughnessFactor=float(r), metallicFactor=float(m)); d = dict(name='Palette' if t == 'palette' else grp, pbrMetallicRoughness=p)
        if t:
            o = lambda s: Image.open(f'{tex.D}/{t}_{s}.jpg'); p['baseColorTexture'] = image(o('color')); ro = o('rough').convert('L'); me = o('metal').convert('L').resize(ro.size) if m else Image.new('L', ro.size, 0); p['metallicRoughnessTexture'] = image(Image.merge('RGB', (ro, ro, me)))
            if os.path.exists(f'{tex.D}/{t}_normal.jpg'): d['normalTexture'] = image(o('normal'))
        if a < 1: d['alphaMode'] = 'BLEND'
        if gl: d['emissiveFactor'] = [*map(float, c)]
        Ma.append(d); seen[key] = len(Ma) - 1; return seen[key]
    for m in meshes:
        I = np.array([(f[0], f[i], f[i + 1]) for f in m['F'] for i in range(1, len(f) - 1)]); use, inv = np.unique(I, return_inverse=True); y = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4')
        P, N = y(m['P'][use]), y(m['N'][use]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; U = m['UV'][use].astype('<f4').copy(); U[:, 1] = 1 - U[:, 1]
        at = dict(POSITION=acc(P, 5126, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=acc(N, 5126, 'VEC3', 34962), TEXCOORD_0=acc(U, 5126, 'VEC2', 34962)); ix = acc(inv.reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963); Me.append(dict(name=m['name'], primitives=[dict(attributes=at, indices=ix, material=material(m['mat']))])); a = m['at']; No.append(dict(name=m['name'], mesh=len(Me) - 1, translation=[float(a[0]), float(a[2]), float(-a[1])]))
    while len(B) % 4: B.append(0)
    J = dict(asset=dict(version='2.0', generator='roblox-modeler'), scene=0, scenes=[dict(name=name, nodes=list(range(len(No))))], nodes=No, meshes=Me, materials=Ma, accessors=Ac, bufferViews=V, buffers=[dict(byteLength=len(B))], images=Im, textures=Tx, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
    if not Im: [J.pop(k) for k in ('images', 'textures', 'samplers')]
    j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
# ------------------------------------------------------------------ pictures
def raster(S, W, H):
    """S: (n, 3, 3) corners in pixels + depth (bigger = nearer). gives triangle number and corner weights per pixel"""
    Z = np.full(W * H, -np.inf); T = np.full(W * H, -1); BW = np.zeros((W * H, 3), 'f4'); lo = np.clip(np.floor(S[..., :2].min(1)).astype(int), 0, (W - 1, H - 1)); hi = np.clip(np.ceil(S[..., :2].max(1)).astype(int), 0, (W - 1, H - 1)); a, b, c = S[:, 0], S[:, 1], S[:, 2]; ar = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    ok = (np.abs(ar) > 1e-9) & (S[..., 0].max(1) > 0) & (S[..., 0].min(1) < W) & (S[..., 1].max(1) > 0) & (S[..., 1].min(1) < H); big = (hi - lo).max(1) + 1; ed = [0, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 4096]
    for e0, e1 in zip(ed, ed[1:]):
        L = np.nonzero(ok & (big > e0) & (big <= e1))[0]; n = max(1, 6_000_000 // (e1 * e1))
        for q in range(0, len(L), n):
            t = L[q:q + n]; ww = min(e1, W); hh = min(e1, H); X = lo[t, 0][:, None] + np.tile(np.arange(ww), hh)[None]; Y = lo[t, 1][:, None] + np.repeat(np.arange(hh), ww)[None]; m = (X <= hi[t, 0][:, None]) & (Y <= hi[t, 1][:, None]); r, k = np.nonzero(m); x, y = X[r, k] + .5, Y[r, k] + .5; i = t[r]
            w1 = ((x - a[i, 0]) * (c[i, 1] - a[i, 1]) - (y - a[i, 1]) * (c[i, 0] - a[i, 0])) / ar[i]; w2 = ((b[i, 0] - a[i, 0]) * (y - a[i, 1]) - (b[i, 1] - a[i, 1]) * (x - a[i, 0])) / ar[i]; w0 = 1 - w1 - w2; g = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6); i, w0, w1, w2 = i[g], w0[g], w1[g], w2[g]; p = Y[r, k][g] * W + X[r, k][g]; z = w0 * a[i, 2] + w1 * b[i, 2] + w2 * c[i, 2]
            o = np.lexsort((z, p)); p, z, i = p[o], z[o], i[o]; last = np.r_[p[1:] != p[:-1], True] if len(p) else np.zeros(0, bool); o = o[last]; p, z, i = p[last], z[last], i[last]; g = z > Z[p]; p = p[g]; Z[p] = z[g]; T[p] = i[g]; BW[p] = np.stack([w0[o][g], w1[o][g], w2[o][g]], 1)
    return Z, T, BW
def draw(meshes, view, W, H, focus=None, sun=(-.50, -.62, .72)):
    G = [tri(m) for m in meshes]; P = np.concatenate([g[1] for g in G]); N = np.concatenate([g[2] for g in G]); U = np.concatenate([g[3] for g in G]); M = np.concatenate([np.full(len(g[1]), i) for i, g in enumerate(G)]); mats = [mat(m['mat']) for m in meshes]; q = P.reshape(-1, 3) if focus is None else focus; clear = np.array([m[4] < .9 for m in mats])
    R = max(60, np.abs(q[:, :2]).max() * 3); g_ = np.linspace(-R, R, 33); fl = np.array([[(x0, y0, -.03), (x1, y0, -.03), (x1, y1, -.03)] if q else [(x0, y0, -.03), (x1, y1, -.03), (x0, y1, -.03)] for x0, x1 in zip(g_[:-1], g_[1:]) for y0, y1 in zip(g_[:-1], g_[1:]) for q in (0, 1)], float); nf = len(fl); P = np.concatenate([P, fl]); N = np.concatenate([N, np.tile([0, 0, 1.], (nf, 3, 1))]); U = np.concatenate([U, np.zeros((nf, 3, 2))]); M = np.r_[M, np.full(nf, -1)]
    az, el = math.radians(view[0]), math.radians(view[1]); D = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); r = np.array([math.cos(az), math.sin(az), 0]); u = np.cross(D, r); u = u if u[2] > 0 else -u; f = 2.9; v = np.stack([q @ r, q @ u, q @ D], 1); mx, my = (v[:, 0].max() + v[:, 0].min()) / 2, (v[:, 1].max() + v[:, 1].min()) / 2; fx, fy = (f, f * W / H) if W >= H else (f * H / W, f); d = max((np.abs(v[:, 0] - mx) * 1.06 * fx + v[:, 2]).max(), (np.abs(v[:, 1] - my) * 1.06 * fy + v[:, 2]).max())
    SS = 2; w, h = W * SS, H * SS; vis = ~np.r_[clear[M[:-nf]], np.zeros(nf, bool)]; idx = np.nonzero(vis)[0]; C = np.stack([P[idx] @ r - mx, P[idx] @ u - my, d - P[idx] @ D], -1); near = (C[..., 2] > .5).all(1); idx, C = idx[near], C[near]; iz = 1 / C[..., 2]; Sx = np.stack([(C[..., 0] * iz * fx * .5 + .5) * w, (.5 - C[..., 1] * iz * fy * .5) * h, iz], -1); Z, T, B = raster(Sx, w, h)
    hit = T >= 0; t = idx[T[hit]]; b = B[hit] * iz[T[hit]]; b /= b.sum(1, keepdims=True); X = (P[t] * b[..., None]).sum(1); Nn = (N[t] * b[..., None]).sum(1); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9; Uu = (U[t] * b[..., None]).sum(1); mm = M[t]; col = np.zeros((len(t), 3)); gl = np.zeros(len(t), bool); met = np.zeros(len(t))
    for i, m in enumerate(mats):
        k = mm == i
        if not k.any(): continue
        if m[0]:
            I = np.asarray(Image.open(f'{tex.D}/{m[0]}_color.jpg'), 'f4') / 255; hh_, ww_ = I.shape[:2]; a = Uu[k]; col[k] = I[((1 - a[:, 1] % 1) * hh_).astype(int) % hh_, (a[:, 0] % 1 * ww_).astype(int) % ww_] ** 2.2
            if m[3]: Q = np.asarray(Image.open(f'{tex.D}/{m[0]}_metal.jpg').convert('L'), 'f4') / 255; met[k] = Q[((1 - a[:, 1] % 1) * Q.shape[0]).astype(int) % Q.shape[0], (a[:, 0] % 1 * Q.shape[1]).astype(int) % Q.shape[1]]
        else: col[k] = m[1]; gl[k] = m[5]
    k = mm == -1; col[k] = (.30, .30, .31)
    s = np.array(sun) / np.linalg.norm(sun); s1 = np.cross(s, (0, 0, 1.)); s1 /= np.linalg.norm(s1); s2 = np.cross(s, s1); lo = np.array([(q @ a).min() for a in (s1, s2)]); hi = np.array([(q @ a).max() for a in (s1, s2)]); n = 1100; sc = n / (hi - lo).max(); toS = lambda A_: np.stack([(A_ @ s1 - lo[0]) * sc, (A_ @ s2 - lo[1]) * sc, A_ @ s], -1); sz, _, _ = raster(toS(P[:-2][vis[:-2]]), n, n)
    e = toS(X + Nn * .06); sh = np.zeros(len(X))
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)): ix, iy = np.floor(e[:, 0] + dx).astype(int), np.floor(e[:, 1] + dy).astype(int); inn = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n); z = np.where(inn, sz[np.clip(iy, 0, n - 1) * n + np.clip(ix, 0, n - 1)], -np.inf); sh += (z > e[:, 2] + .08) / 5
    dif = np.clip(Nn @ s, 0, 1) * (1 - sh); sky = .5 + .5 * Nn[:, 2]; hv = s + D; hv /= np.linalg.norm(hv); sp = np.clip(Nn @ hv, 0, 1) ** 40 * (1 - sh); L = col * (dif[:, None] * (3.0, 2.8, 2.45) + (sky[:, None] * (.42, .55, .75) + (1 - sky[:, None]) * (.30, .27, .24)) * .95) * (1 - .35 * met)[:, None] + (sp * (.05 + .8 * met))[:, None] * np.where(met[:, None] > .3, col * 2, 1.); L[gl] = col[gl] * 1.6
    im = np.zeros((h * w, 3)); yy = np.repeat(np.linspace(0, 1, h), w)[:, None]; im[:] = np.array([.25, .50, .85]) * (1 - yy) + np.array([.80, .88, .95]) * yy; im[hit] = L / (1 + .28 * L); im = np.clip(im, 0, 1) ** (1 / 2.2)
    zb = np.where(hit, 1 / np.maximum(Z, 1e-9), 1e4).reshape(h, w); ao = np.zeros((h, w))       # soft dark in the corners
    for k, (dx, dy) in enumerate(((5, 0), (-5, 0), (0, 5), (0, -5), (9, 9), (-9, 9), (9, -9), (-9, -9))): z2 = np.roll(zb, (dy, dx), (0, 1)); dz = zb - z2; ao += ((dz > .05) & (dz < 2.0)) * (1 - dz / 2.0) / 8
    im *= (1 - .45 * ao.reshape(-1, 1)); im = im.reshape(h, w, 3)
    if clear.any():       # glass on top
        idx = np.nonzero(~vis)[0]; C = np.stack([P[idx] @ r - mx, P[idx] @ u - my, d - P[idx] @ D], -1); iz = 1 / C[..., 2]; Z2, T2, _ = raster(np.stack([(C[..., 0] * iz * fx * .5 + .5) * w, (.5 - C[..., 1] * iz * fy * .5) * h, iz], -1), w, h); g = (T2 >= 0) & (Z2 > Z); a = np.array([m[4] for m in mats])[M[idx[T2[g]]]][:, None]; c = np.array([m[1] for m in mats])[M[idx[T2[g]]]] ** (1 / 2.2); F = im.reshape(-1, 3); F[g] = F[g] * (1 - a) + c * a + .06; im = F.reshape(h, w, 3)
    return (np.clip(im.reshape(H, SS, W, SS, 3).mean((1, 3)), 0, 1) * 255).astype('uint8')
