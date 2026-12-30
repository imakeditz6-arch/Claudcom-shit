"""hats.py : closed 3D hats, crowns, headphones and glasses that become part of the Head.
Texture: a strip of STRIP pixels under the hair picture (5 colour cells, 2 picture cells)."""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from wear import star, round_star, heart, bolt, moon
STRIP = 192; CW = 116; DW = 192; hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) if isinstance(c, str) else np.array(c, float)
sm = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1)); D2 = math.pi / 180
class Hat:
    def __init__(s): s.V, s.F, s.UV, s.cells, s.dec, s.M, s.clamp = [], [], [], [], [], np.eye(4), None
    def cell(s, col, kind='cloth'):
        k = (col if isinstance(col, str) else tuple(col), kind)
        if k not in s.cells and len(s.cells) >= 5: return min(range(5), key=lambda i: np.abs(hx(s.cells[i][0]) - hx(k[0])).sum())      # only 5 colour places: take the nearest one
        if k not in s.cells: s.cells.append(k)
        return s.cells.index(k)
    def cuv(s, c, u, v): return ((c * CW + 5 + (CW - 10) * u) / 1024, (6 + (STRIP - 12) * v) / 1024)
    def duv(s, i, u, v): return ((5 * CW + 20 + i * (DW + 8) + 4 + (DW - 8) * u) / 1024, (4 + (STRIP - 8) * v) / 1024)
    def grid(s, P, uv, wrap_u=False, wrap_v=False, flip=False):
        """P[i][j] points, uv(i, j) -> texture place"""
        n, m = len(P), len(P[0]); b = len(s.V); [s.V.append(tuple(p)) for r in P for p in r]
        for i in range(n if wrap_u else n - 1):
            for j in range(m if wrap_v else m - 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q; s.F.append([b + (a % n) * m + (c % m) for a, c in q]); s.UV.append([uv(a, c) for a, c in q])
        return b
    def cap_(s, ids, cen, uvc, flip=False):
        c = len(s.V); s.V.append(tuple(cen)); n = len(ids)
        for i in range(n): q = [ids[i], ids[(i + 1) % n], c]; s.F.append(q[::-1] if flip else q); s.UV.append([uvc] * 3)
    def lathe(s, prof, c, n=40, mod=None, cen=None, rep=8, c2=None):
        """closed solid of revolution. prof = [(r, z)...] from the top pole (r = 0) outside down, then inside up to the inner pole"""
        P = []; m = len(prof); L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; L = L / L[-1]
        for i in range(n):
            t = 2 * math.pi * i / n; row = []
            for k, (r, z) in enumerate(prof[1:-1]):
                rr, zz = (r, z) if mod is None else mod(t, r, z, k + 1); x0, y0 = cen(zz) if cen else (0, 0); row.append((x0 + rr * math.sin(t), y0 - rr * math.cos(t), zz))
            P.append(row)
        tri = lambda i: abs((i * rep / n) % 2 - 1); ce = (lambda j: c if c2 is None or not c2(j + 1) else c2(j + 1)[0]); b = s.grid(P, lambda i, j: s.cuv(c, tri(i), 1 - L[j + 1]), wrap_u=True)
        for q, j, f in ((0, 0, False), (-1, m - 3, True)):
            x0, y0 = cen(prof[q][1]) if cen else (0, 0); s.cap_([b + i * (m - 2) + j for i in range(n)], (x0, y0, prof[q][1]), s.cuv(c, .5, 1 if q == 0 else .02), flip=not f)
    def ring(s, prof, c, n=40, mod=None, rep=8):
        """closed band, prof = closed outline (r, z), clockwise from the outer top"""
        P = [[(lambda rz: (rz[0] * math.sin(t), -rz[0] * math.cos(t), rz[1]))((r, z) if mod is None else mod(t, r, z, k)) for k, (r, z) in enumerate(prof)] for t in (2 * math.pi * i / n for i in range(n))]; tri = lambda i: abs((i * rep / n) % 2 - 1); m = len(prof); s.grid(P, lambda i, j: s.cuv(c, tri(i), .95 - .9 * abs(((j / m) * 2) % 2 - 1)), True, True)
    def tube(s, path, r, c, n=8, closed=False, v=(.2, .95), flat=None):
        p = np.array(path, float); m = len(p); T = np.array([(p[(i + 1) % m] - p[i - 1]) if closed else (p[min(i + 1, m - 1)] - p[max(i - 1, 0)]) for i in range(m)]); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; R = []; up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([0, 1., 0])
        for i in range(m):
            a = up - T[i] * (up @ T[i]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(T[i], a); up = a; rr = r[i] if hasattr(r, '__len__') else r; k = flat or 1; R.append([p[i] + rr * (a * math.cos(2 * math.pi * j / n) + b * k * math.sin(2 * math.pi * j / n)) for j in range(n)])
        b0 = s.grid(R, lambda i, j: s.cuv(c, .1 + .8 * abs((i / m * 4) % 2 - 1), v[0] + (v[1] - v[0]) * abs((j / n * 2) % 2 - 1)), wrap_u=closed, wrap_v=True)
        if not closed: s.cap_([b0 + j for j in range(n)], p[0], s.cuv(c, .5, .5), True); s.cap_([b0 + (m - 1) * n + j for j in range(n)], p[-1], s.cuv(c, .5, .5))
    def ball(s, c0, r, c, n=10, m=6, sq=(1, 1, 1), bump=0, seed=1):
        g = np.random.default_rng(seed); P = [[tuple(np.array(c0) + r * (1 + bump * g.uniform(-1, 1)) * np.array([sq[0] * math.sin(math.pi * k / m) * math.sin(2 * math.pi * i / n), -sq[1] * math.sin(math.pi * k / m) * math.cos(2 * math.pi * i / n), sq[2] * math.cos(math.pi * k / m)])) for k in range(1, m)] for i in range(n)]
        b = s.grid(P, lambda i, j: s.cuv(c, abs((i / n * 2) % 2 - 1), 1 - (j + 1) / m), wrap_u=True); s.cap_([b + i * (m - 1) for i in range(n)], np.array(c0) + (0, 0, r * sq[2]), s.cuv(c, .5, 1), False if False else True); s.cap_([b + i * (m - 1) + m - 2 for i in range(n)], np.array(c0) - (0, 0, r * sq[2]), s.cuv(c, .5, 0), False)
    def slab(s, P, N, t, fuv, c):
        """closed thin plate, front picture fuv(u, v), edge and back colour c"""
        P = np.array(P, float); N = np.array(N, float); n, m = P.shape[:2]; f = P + N * t; b0 = s.grid(f, lambda i, j: fuv(i / (n - 1), 1 - j / (m - 1))); e = s.cuv(c, .5, .6); b1 = s.grid(P, lambda i, j: e, flip=True); R = [(i, 0) for i in range(n - 1)] + [(n - 1, j) for j in range(m - 1)] + [(i, m - 1) for i in range(n - 1, 0, -1)] + [(0, j) for j in range(m - 1, 0, -1)]
        for a, b in zip(R, R[1:] + R[:1]): i = lambda q, z: z + q[0] * m + q[1]; s.F.append([i(a, b0), i(a, b1), i(b, b1), i(b, b0)]); s.UV.append([e] * 4)
    def tilt(s, deg, z0): a = -deg * D2; c, q = math.cos(a), math.sin(a); s.M = np.array([[1, 0, 0, 0], [0, c, -q, q * z0], [0, q, c, z0 - c * z0], [0, 0, 0, 1.]])
    def strip(s):
        im = np.full((STRIP, 1024, 3), 60, 'uint8'); g = np.random.default_rng(3)
        for i, (col, kind) in enumerate(s.cells):
            c = hx(col); v = np.linspace(1, 0, STRIP)[:, None, None]; u = np.linspace(0, 1, CW)[None, :, None]; a = c * (.84 + .20 * v) + 255 * .05 * v
            if kind == 'cloth': a = a * (1 + .035 * cv2.GaussianBlur(g.normal(size=(STRIP, CW)), (0, 0), .8)[..., None])
            if kind == 'straw': y, x = np.mgrid[:STRIP, :CW]; a = a * (1 + .13 * np.sin((x + y) * .62)[..., None] * np.sign(np.sin(y * .26))[..., None] + .05 * g.normal(size=(STRIP, CW, 1)))
            if kind == 'knit': y, x = np.mgrid[:STRIP, :CW]; a = a * (1 + .10 * np.sin(y * .9 + np.abs((x % 12) - 6) * .8)[..., None])
            if kind == 'metal': a = c * (.62 + .55 * np.exp(-((v - .72) / .16) ** 2) + .25 * v) + 90 * np.exp(-((v - .74) / .07) ** 2)
            if kind == 'gloss': a = c * (.8 + .3 * v) + 95 * np.exp(-((v - .80) / .07) ** 2)
            if kind == 'lens': d = (v * .8 + u * .6); a = c * (.75 + .6 * v) + 85 * (np.exp(-((d - .95) / .06) ** 2) + .6 * np.exp(-((d - .76) / .025) ** 2))
            im[:, i * CW:(i + 1) * CW] = np.clip(a, 0, 255)
        for i, d in enumerate(s.dec): x = 5 * CW + 20 + i * (DW + 8); im[:, x:x + DW] = d
        return im
    def matrixed(s): V = np.c_[np.array(s.V), np.ones(len(s.V))] @ s.M.T; return V[:, :3]
    def tuck(s, P):
        """push the hair that would stick out of the hat into the hat"""
        if s.clamp is None: return P
        z0, zt, R, soft = s.clamp; Mi = np.linalg.inv(s.M); Q = (np.c_[P, np.ones(len(P))] @ Mi.T)[:, :3]; r = np.hypot(Q[:, 0], Q[:, 1]) + 1e-9; z = Q[:, 2]; lim = np.where(z >= z0, R(np.clip(z, z0, zt)), R(z0) + soft * sm((z0 - z) / .30) + 9 * sm((z0 - z - .30) / .25)); k = np.minimum(1, lim / r); Q[:, 0] *= k; Q[:, 1] *= k; Q[:, 2] = np.where(z > zt, zt + (z - zt) * .02, z); return (np.c_[Q, np.ones(len(Q))] @ s.M.T)[:, :3]
def decal(bg, fn):
    S = 4; im = Image.new('RGB', (DW * S, DW * S), tuple(int(x) for x in hx(bg))); d = ImageDraw.Draw(im); T = lambda P, k=1, dx=0, dy=0: [((.5 + (x * k + dx) / 2) * DW * S, (.5 + (y * k + dy) / 2) * DW * S) for x, y in P]; fn(d, T, S * DW); return np.array(im.resize((DW, DW), Image.LANCZOS))
F_ = lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', int(s))
SH = np.array([(-.70, -.72), (-.36, -.66), (0, -.92), (.36, -.66), (.70, -.72), (.68, .10), (.40, .60), (0, .92), (-.40, .60), (-.68, .10)])
def art(name, bg):
    def f(d, T, n):
        if name == 'star': d.polygon(T(round_star(.86)), '#ffffff')
        elif name == 'gold': d.polygon(T(round_star(.86)), '#ffd23f')
        elif name == 'police': d.polygon(T(SH, 1.06), '#8a651a'); d.polygon(T(SH, .95), '#f2c552'); d.polygon(T(SH, .72), '#2f4a86'); d.polygon(T(star(.46, .45)), '#fff3c8')
        elif name == 'fire': d.polygon(T(SH, 1.06), '#7a4d12'); d.polygon(T(SH, .96), '#f2c552'); d.polygon(T(SH, .80), '#b81f22'); d.text((n / 2, n * .46), 'FIRE', font=F_(n * .20), fill='#fff3c8', anchor='mm')
        elif name == 'pizza': d.polygon(T([(-.62, -.42), (0, -.58), (.62, -.42), (0, .74)]), '#ffd152'); d.line(T([(-.62, -.44), (0, -.60), (.62, -.44)]), '#c97b32', int(n * .09), 'curve'); [d.ellipse([*T([(x - .11, y - .11)])[0], *T([(x + .11, y + .11)])[0]], '#c22a22') for x, y in ((-.22, -.20), (.22, -.24), (.02, .16))]
        elif name == 'bolt': d.polygon(T(bolt(.80)), '#ffd23f')
        elif name == 'heart': d.polygon(T(heart(.72), 1, 0, .06), '#ffffff')
        elif name == 'skull':
            for a in (28, -28): c, q = math.cos(a * D2), math.sin(a * D2); d.line(T([(-.82 * c, .30 - .82 * q), (.82 * c, .30 + .82 * q)]), '#f6f1e6', int(n * .085)); [d.ellipse([*T([(x - .10, y - .10)])[0], *T([(x + .10, y + .10)])[0]], '#f6f1e6') for s_ in (-1, 1) for x, y in ((s_ * .82 * c - .07 * q, .30 + s_ * .82 * q + .07), (s_ * .82 * c + .07 * q, .30 + s_ * .82 * q - .07))]
            d.ellipse([*T([(-.52, -.80)])[0], *T([(.52, .16)])[0]], '#f6f1e6'); d.rounded_rectangle([*T([(-.28, -.05)])[0], *T([(.28, .42)])[0]], n * .05, '#f6f1e6'); [d.ellipse([*T([(s_ * .23 - .15, -.38)])[0], *T([(s_ * .23 + .15, -.06)])[0]], tuple(int(v) for v in hx(bg))) for s_ in (-1, 1)]; d.polygon(T([(0, -.06), (.07, .08), (-.07, .08)]), tuple(int(v) for v in hx(bg))); [d.line(T([(x, .22), (x, .42)]), tuple(int(v) for v in hx(bg)), int(n * .018)) for x in (-.12, 0, .12)]
        elif name == 'wings': d.polygon(T(round_star(.40)), '#ffd23f'); [d.polygon(T([(s_ * .30, -.10), (s_ * .95, -.30), (s_ * .88, -.08), (s_ * .78, .06), (s_ * .62, .16), (s_ * .30, .14)]), '#ffd23f') for s_ in (-1, 1)]
        else: d.text((n / 2, n / 2), name, font=F_(n * (.66 if len(name) < 2 else .40)), fill='#ffffff', anchor='mm')
    return decal(bg, f)
def dome(R, z0, h, n=9, p=2.3, top=0.): t = np.linspace(math.pi / 2, 0, n); return [(R * abs(math.cos(a)) ** (2 / p) if i else 0., z0 + h * math.sin(a) ** (2 / p)) for i, a in enumerate(t)]
def shell_(out, t): i = [(max(0., r - t) if k else 0., z - t if k == 0 or r < t * 2 else z - t * (1 - r / max(q[0] for q in out))) for k, (r, z) in enumerate(out)]; z0 = out[-1][1]; return out + [(out[-1][0] - t * .15, z0 - .012), (out[-1][0] - t, z0)] + i[::-1][1:]
def rprof(out): o = sorted((z, r) for r, z in out); Z, R = zip(*o); return lambda z: np.interp(z, Z, R)
def front(s, rz, z1, z2, w, t, dec, c, n=9, m=7, lift=.006):
    P, N = [], []
    for i in range(n):
        a = w * (2 * i / (n - 1) - 1); P.append([]); N.append([])
        for j in range(m): z = z2 + (z1 - z2) * j / (m - 1); r = float(rz(z)) + lift; q = r / max(.3, float(rz((z1 + z2) / 2))); th = a; dr = float(rz(z + .02) - rz(z - .02)) / .04; k = np.array([math.sin(th), -math.cos(th), -dr]); k /= np.linalg.norm(k); P[-1].append((r * math.sin(th), -r * math.cos(th), z)); N[-1].append(k)
    s.dec.append(dec); i = len(s.dec) - 1; s.slab(P, N, t, lambda u, v: s.duv(i, u, v), c)
def visor(s, R, z0, L, c, half=64, droop=.10, side=.10, t=.030, n=22, m=6):
    up, lo = [], []
    for i in range(n):
        q = 2 * i / (n - 1) - 1; a = q * half * D2; e = max(0., 1 - abs(q) ** 2.6) ** .75 * L + .004; r1, r2 = [], []
        for j in range(m): f = j / (m - 1); r = R - .05 + (e + .05) * f; z = z0 - droop * (f * e / L) ** 1.4 - side * (math.sin(a) ** 2) * f * .9 + .012; r1.append((r * math.sin(a), -r * math.cos(a) , z)); r2.append((r * math.sin(a), -r * math.cos(a), z - t * (1 - .35 * f)))
        up.append(r1); lo.append(r2)
    b0 = s.grid(up, lambda i, j: s.cuv(c, i / (n - 1), .60 + .35 * j / (m - 1)), flip=True); b1 = s.grid(lo, lambda i, j: s.cuv(c, i / (n - 1), .30 - .2 * j / (m - 1))); e = s.cuv(c, .5, .5); Rr = [(i, 0) for i in range(n - 1)] + [(n - 1, j) for j in range(m - 1)] + [(i, m - 1) for i in range(n - 1, 0, -1)] + [(0, j) for j in range(m - 1, 0, -1)]
    for a, b in zip(Rr, Rr[1:] + Rr[:1]): ix = lambda q, z: z + q[0] * m + q[1]; s.F.append([ix(a, b0), ix(b, b0), ix(b, b1), ix(a, b1)]); s.UV.append([e] * 4)
def cap(s, col='#d8352f', col2=None, art_='star', R=.80):
    c, v = s.cell(col), s.cell(col2 or col); z0 = .34; o = dome(R, z0, .60, 10, 2.25); s.tilt(7, z0); s.lathe(shell_(o, .05), c, 40); rz = rprof(o); wh = s.cell('#ffffff' if sum(hx(col)) < 520 else '#5a5560')
    for k in range(6): a = (30 + 60 * k) * D2; s.tube([((float(rz(z)) + .003) * math.sin(a), -(float(rz(z)) + .003) * math.cos(a), z) for z in np.linspace(z0 + .01, z0 + .592, 12)], .0085, c, 5, v=(.0, .25))
    s.ball((0, 0, z0 + .605), .055, v, 10, 5, (1, 1, .5)); visor(s, R, z0 + .01, .46, v); s.ring([(R + .006, z0 + .05), (R + .010, z0 - .005), (R - .03, z0 - .012), (R - .03, z0 + .05)], c, 40)
    if art_: front(s, rz, z0 + .10, z0 + .42, .235, .010, art(art_, col), c)
    s.clamp = (z0 + .01, z0 + .52, lambda z: np.asarray(rz(z)) - .06, .07)
def police(s, col='#26324f', R=.785, badge=True, band='#15161f'):
    c, b, g, k = s.cell(col), s.cell(band), s.cell('#f2c552', 'metal'), s.cell('#121219', 'gloss'); z0 = .32; s.tilt(8, z0); o = [(0, .46), (.30, .455), (.62, .43), (.86, .385), (.965, .33), (.985, .285), (.955, .24), (.86, .19), (R + .005, .15), (R, .0)]; o = [(r, z + z0) for r, z in o]; s.lathe(shell_(o, .05), c, 44); s.ring([(R + .022, z0 + .165), (R + .022, z0 - .005), (R - .03, z0 - .012), (R - .03, z0 + .165)], b, 44); visor(s, R, z0 + .01, .34, k, 60, .13, .12); q = [((R + .040) * math.sin(a), -(R + .040) * math.cos(a), z0 + .035) for a in np.linspace(-60, 60, 22) * D2]; s.tube(q, .020, g, 6); [s.ball(q[i], .038, g, 8, 5) for i in (0, -1)]
    P = [[(x, -(R + .055 + .13 * (z / .36) ** 1.0) - .012 + x * x * .5, z0 + .07 + z) for z in np.linspace(.33, 0, 7)] for x in np.linspace(-.165, .165, 7)]; N = [[(0, -.93, -.36)] * 7] * 7; shield_plate(s, art('police', col), P, N, g) if badge else [s.ball((0, -(R + .055), z0 + .13), .075, g, 10, 6, (1, .5, 1))] + [s.tube([(sd * .07, -(R + .05), z0 + .13), (sd * .20, -(R + .03), z0 + .155), (sd * .34, -(R - .04), z0 + .165)], [.045, .036, .010], g, 6) for sd in (-1, 1)]; s.clamp = (z0 + .01, z0 + .34, lambda z: np.full(np.shape(z), R - .06), .07)
def shield_plate(s, dec, P, N, g, t=.03):
    """plate cut in the shape of the badge"""
    P = np.array(P, float); s.dec.append(dec); i0 = len(s.dec) - 1; from wear import curve; q = np.array(curve(SH * .99, 28, True)); n = len(q); u, v = (q[:, 0] + 1) / 2, (q[:, 1] + 1) / 2; A = lambda a, b: P[0, 0] * (1 - a) * (1 - b) + P[-1, 0] * a * (1 - b) + P[0, -1] * (1 - a) * b + P[-1, -1] * a * b; nn = np.array(N[0][0], float); nn /= np.linalg.norm(nn); f = [A(a, b) + nn * t for a, b in zip(u, v)]; k = [A(a, b) - nn * .03 for a, b in zip(u, v)]; b = len(s.V); s.V += [tuple(x) for x in f] + [tuple(x) for x in k]; fc = len(s.V); s.V += [tuple(A(.5, .5) + nn * (t + .02)), tuple(A(.5, .5) - nn * .03)]; e = s.cuv(g, .5, .7)
    for i in range(n):
        j = (i + 1) % n; s.F += [[b + i, b + j, fc], [b + n + j, b + n + i, fc + 1], [b + j, b + i, b + n + i, b + n + j]]; s.UV += [[s.duv(i0, u[i], 1 - v[i]), s.duv(i0, u[j], 1 - v[j]), s.duv(i0, .5, .5)], [e] * 3, [e] * 4]
def chef(s, col='#fbfaf6', R=.775):
    c = s.cell(col); z0 = .36; s.tilt(5, z0); o = [(0, .86), (.30, .85), (.58, .80), (.82, .70), (.95, .56), (.97, .46), (.90, .36), (R + .02, .285), (R, .26), (R, .0)]; o = [(r, z + z0) for r, z in o]
    def pl(t, r, z, k): f = sm((z - z0 - .27) / .12) * sm(r / .5); return r * (1 + .045 * f * math.cos(13 * t)), z + .03 * f * math.cos(3 * t + 1)
    s.lathe(shell_(o, .05), c, 78, pl); s.ring([(R + .02, z0 + .265), (R + .02, z0 - .005), (R - .03, z0 - .012), (R - .03, z0 + .265)], c, 40); s.ring([(R + .028, z0 + .045), (R + .028, z0 + .015), (R + .01, z0 + .015), (R + .01, z0 + .045)], s.cell('#d63a3a'), 40); s.clamp = (z0 + .01, z0 + .55, lambda z: np.full(np.shape(z), R - .06), .07)
def helmet(s, col='#c9302c', art_='fire', R=.83, back=.36):
    c, g = s.cell(col, 'gloss'), s.cell('#f2c552', 'metal'); z0 = .34; s.tilt(6, z0); o = dome(R, z0, .60, 10, 2.2); s.lathe(shell_(o, .05), c, 44); rz = rprof(o)
    for k in range(4): a = (45 * k) * D2; s.tube([(q * math.sin(a), -q * math.cos(a), z) for q, z in [((float(rz(z)) + .004), z) for z in np.linspace(z0 + .02, z0 + .596, 10)] + [(-(float(rz(z)) + .004), z) for z in np.linspace(z0 + .596, z0 + .02, 10)]], .022, c, 6)
    s.ring([(1, .02), (1.0, -.02), (0, -.03), (0, .02)], c, 44, lambda t, r, z, k: ((R - .04 + r * (.20 + (back - .20) * sm((-math.cos(t) + .1) / 1.1 * .5 + .0 if False else (1 - math.cos(t)) / 2))), z0 + z - r * .13 * (1 - math.cos(t)) / 2 - r * .03)); s.ring([(R + .015, z0 + .10), (R + .015, z0 + .04), (R - .03, z0 + .04), (R - .03, z0 + .10)], g, 44)
    if art_: P = [[(x, -(R + .05) - .02 + (z / .42) * .16, z0 + .08 + z) for z in np.linspace(.42, 0, 5)] for x in np.linspace(-.20, .20, 5)]; shield_plate(s, art(art_, col), P, [[(0, -.93, .36)] * 5] * 5, g)
    s.clamp = (z0 + .01, z0 + .52, lambda z: np.asarray(rz(z)) - .06, .07)
def straw(s, col='#e3bf78', rib='#c23a34', R=.775, kind='straw', side=.20, brim=.55, dip=.07):
    c, r_ = s.cell(col, kind), s.cell(rib); z0 = .36; s.tilt(8, z0); o = [(0, .46), (.18, .465), (.40, .52), (.58, .53), (.69, .47), (.745, .34), (R, .16), (R + .01, .0)]; o = [(r, z + z0) for r, z in o]; s.lathe(shell_(o, .05), c, 48, lambda t, r, z, k: (r, z - .05 * math.cos(t) ** 2 * sm((z - z0 - .3) / .2)), rep=12)
    e = lambda t, f: z0 - .01 + side * f ** 2 * abs(math.sin(t)) ** 2.2 - dip * f * math.cos(t) ** 2; n = 48; m = 6; up = [[(lambda rr, z: (rr * math.sin(t), -rr * math.cos(t), z))(R - .03 + (brim + .04 * math.cos(2 * t)) * f, e(t, f) + .018) for f in np.linspace(0, 1, m)] + [(lambda rr, z: (rr * math.sin(t), -rr * math.cos(t), z))(R - .03 + (brim + .04 * math.cos(2 * t)) * f, e(t, f) - .018) for f in np.linspace(1, 0, m)] for t in (2 * math.pi * i / n for i in range(n))]; s.grid(up, lambda i, j: s.cuv(c, abs((i * 12 / n) % 2 - 1), .35 + .6 * abs(((j / (2 * m)) * 2) % 2 - 1)), True, True, flip=True); s.ring([(R + .012, z0 + .17), (R + .022, z0 + .03), (R - .03, z0 + .02), (R - .03, z0 + .17)], r_, 48); s.clamp = (z0 + .0, z0 + .38, lambda z: np.full(np.shape(z), R - .08), .07)
def beanie(s, col='#3f7d6a', pom=None, R=.80):
    c = s.cell(col, 'knit'); z0 = .30; s.tilt(9, z0); o = dome(R, z0, .70, 11, 2.15); rib = lambda t, r, z, k: (r * (1 + .012 * math.cos(30 * t) * sm(r / .4)), z); s.lathe(shell_(o, .05), c, 60, rib, rep=12); s.ring([(R + .035, z0 + .235), (R + .055, z0 + .20), (R + .055, z0 + .03), (R + .035, z0 - .005), (R - .03, z0 - .01), (R - .03, z0 + .235)], c, 60, lambda t, r, z, k: (r + .010 * math.cos(30 * t) * (k < 4), z), 12); rz = rprof(o)
    if pom: s.ball((0, .0, z0 + .80), .20, s.cell(pom), 16, 10, bump=.09)
    s.clamp = (z0 + .01, z0 + .62, lambda z: np.asarray(rz(z)) - .06, .08)
def witch(s, col='#3a2b52', rib='#8d4fd0', R=.775):
    c, r_, g = s.cell(col), s.cell(rib), s.cell('#f2c552', 'metal'); z0 = .36; s.tilt(8, z0); H = [(0, 1.20), (.05, 1.17), (.12, 1.05), (.20, .90), (.30, .74), (.42, .54), (.56, .34), (.68, .16), (R, .0)]; o = [(r, z + z0) for r, z in H]; b = lambda z: (.34 * sm((z - z0 - .42) / .85) ** 1.2, .16 * sm((z - z0 - .30) / .9)); s.lathe(shell_(o, .05), c, 36, lambda t, r, z, k: (r * (1 + .03 * math.cos(3 * t + z * 9) * sm((z - z0 - .1) / .3)), z), b); n = 48; m = 6; e = lambda t, f: z0 - .01 - .05 * f + .05 * f * math.sin(2 * t + .6); up = [[(lambda rr, z: (rr * math.sin(t), -rr * math.cos(t), z))(R - .03 + .55 * f, e(t, f) + .02) for f in np.linspace(0, 1, m)] + [(lambda rr, z: (rr * math.sin(t), -rr * math.cos(t), z))(R - .03 + .55 * f, e(t, f) - .02) for f in np.linspace(1, 0, m)] for t in (2 * math.pi * i / n for i in range(n))]; s.grid(up, lambda i, j: s.cuv(c, abs((i * 8 / n) % 2 - 1), .35 + .6 * abs(((j / (2 * m)) * 2) % 2 - 1)), True, True, flip=True)
    s.ring([(.715, z0 + .165), (R + .022, z0 + .02), (R - .05, z0 + .01), (.63, z0 + .165)], r_, 40); q = [(x, -.795 + .02 * abs(z / .1), z0 + .09 + z) for x, z in ((-.12, -.085), (.12, -.085), (.12, .085), (-.12, .085))]; q = [(x, y + (z - z0 - .09) * .45, z) for x, y, z in q]; s.tube([tuple(np.array(q[i]) * (1 - f) + np.array(q[(i + 1) % 4]) * f) for i in range(4) for f in (0, .33, .66)], .026, g, 6, closed=True); s.clamp = (z0 + .0, z0 + .30, lambda z: np.interp(z, [z0, z0 + .16, z0 + .34], [R, .68, .56]) - .06, .07)
def crown(s, col='#f2c04a', gem='#d8303c', gem2='#3f7be0', R=.56, z0=.74, h=1.0, n=8):
    g, a, b = s.cell(col, 'metal'), s.cell(gem, 'gloss'), s.cell(gem2, 'gloss'); s.tilt(5, z0); k = n * 6; pk = lambda t: 1 - abs(((t * n / (2 * math.pi)) % 1) * 2 - 1); H = lambda t: z0 + h * (.17 + .20 * pk(t + math.pi / n) ** 1.3); fl = lambda z: R + .10 * (z - z0) / .37; s.ring([(0, 1), (0, .5), (0, 0), (1, 0), (1, .5), (1, 1)], g, k, lambda t, r, z, q: (fl(z0 + (H(t) - z0) * z) - .045 * r, z0 + (H(t) - z0) * z)); [s.ring([(R + d + .022, z + .022), (R + d + .022, z - .022), (R + d - .03, z - .022), (R + d - .03, z + .022)], g, k) for d, z in ((0, z0 + .02), (.035, z0 + .145 * h))]
    for i in range(n): t = 2 * math.pi * i / n; r = fl(H(t)) - .02; s.ball((r * math.sin(t), -r * math.cos(t), H(t) + .02), .042 * h ** .5, g, 8, 5); t2 = t; r2 = R + .03; s.ball((r2 * math.sin(t2), -r2 * math.cos(t2), z0 + .083 * h), .044 * h ** .5, a if i % 2 == 0 else b, 8, 5, (1, 1, 1.15))
def headphones(s, P, col='#24242e', col2='#21e6ff'):
    c, k, d = s.cell(col, 'gloss'), s.cell(col2, 'gloss'), s.cell('#17171d'); b = (abs(P[:, 1]) < .22) & (abs(P[:, 2] - .0) < .24); xr = min(.98, max(.74, float(np.percentile(np.abs(P[b, 0]), 90)) + .02)) if b.any() else .76; q = (abs(P[:, 1]) < .16) & (abs(P[:, 0]) < .5); top = min(1.20, float(P[q, 2].max()) + .03) if q.any() else 1.0
    w = xr + .06; t = np.linspace(-90, 90, 34) * D2; arc = [(w * math.copysign(abs(math.sin(a)) ** .80, math.sin(a)), .02, .02 + (top) * abs(math.cos(a)) ** .80) for a in t]; s.tube(arc, .052, c, 8, flat=1.9); s.tube([(x * .985, y, z - .045) for x, y, z in arc[7:-7]], .040, d, 8, flat=1.7)
    for sd in (-1, 1):
        for r, x0, x1, cc in ((.27, xr - .10, xr + .02, d), (.255, xr + .02, xr + .14, c), (.17, xr + .135, xr + .165, k)):
            n = 24; P_ = [[(sd * x, .02 + rr * math.sin(2 * math.pi * i / n), -.02 + rr * math.cos(2 * math.pi * i / n) * 1.08) for x, rr in ((x0, r * .80), (x0 + (x1 - x0) * .25, r), (x0 + (x1 - x0) * .75, r), (x1, r * .82))] for i in range(n)]; b0 = s.grid(P_, lambda i, j: s.cuv(cc, abs((i / n * 2) % 2 - 1), .3 + .2 * j), wrap_u=True, flip=sd > 0); s.cap_([b0 + i * 4 for i in range(n)], (sd * x0, .02, -.02), s.cuv(cc, .5, .3), sd > 0); s.cap_([b0 + i * 4 + 3 for i in range(n)], (sd * x1, .02, -.02), s.cuv(cc, .5, .8), sd < 0)
def fp(x, z, o=0): y = -(.6 ** 2.1 - min(abs(x), .57) ** 2.1) ** (1 / 2.1); n = np.array([x * .5, -.6, 0]); n /= np.linalg.norm(n); return np.array([x, y, z]) + n * o
def specs(s, col='#1f1d26', lens=None, w=.205, h=.150, p=.62, cx=.247, z0=-.015, r=.017):
    """glasses; lens = colour of dark lenses (sunglasses)"""
    c = s.cell(col, 'gloss'); l = s.cell(lens, 'lens') if lens else None
    for sd in (-1, 1):
        R_ = [(sd * cx + w * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), z0 + h * math.copysign(abs(math.sin(a)) ** p, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; s.tube([fp(x, z, .045) for x, z in R_], r, c, 6, closed=True)
        if lens:
            f = [fp(x, z, .052) for x, z in R_]; k = [fp(x, z, .036) for x, z in R_]; b = len(s.V); n = len(f); s.V += [tuple(q) for q in f + k] + [tuple(fp(sd * cx, z0, .058)), tuple(fp(sd * cx, z0, .036))]; U = lambda i: s.cuv(l, (R_[i][0] - sd * cx) / w / 2 + .5, (R_[i][1] - z0) / h / 2 + .5)
            for i in range(n): j = (i + 1) % n; s.F += [[b + i, b + j, b + 2 * n], [b + n + j, b + n + i, b + 2 * n + 1], [b + j, b + i, b + n + i, b + n + j]]; s.UV += [[U(i), U(j), s.cuv(l, .5, .5)], [s.cuv(l, .5, .2)] * 3, [s.cuv(l, .5, .3)] * 4]
        a = fp(sd * (cx + w), z0 + .05, .045); s.tube([a, (sd * .60, -.42, z0 + .055), (sd * .665, -.20, z0 + .06), (sd * .675, .10, z0 + .06), (sd * .665, .26, z0)], r, c, 6)
    s.tube([fp(-(cx - w) - .01, z0 + .04, .045), fp(0, z0 + .065, .052), fp((cx - w) + .01, z0 + .04, .045)], r * .95, c, 6)
# ---------------------------------------------------------------- more hats
def brim_(s, c, z0, r0, rr, zz, t_=.018, n=48, m=6, rep=8):
    """closed brim: rr(t, f) radius and zz(t, f) height for f = 0 (inside) .. 1 (edge)"""
    k = lambda t, f, d: (rr(t, f) * math.sin(t), -rr(t, f) * math.cos(t), zz(t, f) + d); up = [[k(t, f, t_) for f in np.linspace(0, 1, m)] + [k(t, f, -t_) for f in np.linspace(1, 0, m)] for t in (2 * math.pi * i / n for i in range(n))]; s.grid(up, lambda i, j: s.cuv(c, abs((i * rep / n) % 2 - 1), .35 + .6 * abs(((j / (2 * m)) * 2) % 2 - 1)), True, True, flip=True)
def spline(P, n):
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for x in np.linspace(0, len(P) - 3 - 1e-6, n): i = int(x); f = x - i; a, b, c, d = P[i:i + 4]; o.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(o)
def santa(s, col='#c8202f', trim='#fbf8f2', pom=None, side=1, R=.80):
    c, w = s.cell(col), s.cell(trim); p = s.cell(*pom) if pom else w; z0 = .34; s.tilt(8, z0); q = spline([(0, 0, z0 + .02, R - .01), (0, .0, z0 + .24, .755), (.02, .02, z0 + .46, .62), (.09, .04, z0 + .66, .46), (.25, .06, z0 + .79, .33), (.47, .08, z0 + .80, .235), (.68, .10, z0 + .67, .165), (.82, .11, z0 + .46, .10)], 24); q[:, 0] *= side; s.tube(q[:, :3], q[:, 3], c, 36, v=(.15, .95)); s.ball((side * .85, .11, z0 + .36), .150, p, 14, 9, bump=0 if pom else .07); g = np.random.default_rng(4); nz = g.uniform(-1, 1, (60, 6))
    s.ring([(R + .035, z0 + .215), (R + .085, z0 + .17), (R + .085, z0 + .03), (R + .035, z0 - .015), (R - .03, z0 - .02), (R - .03, z0 + .215)], w, 60, lambda t, r, z, k: (r + (.012 * nz[int(t / (2 * math.pi) * 60 + .5) % 60, k] if k < 4 else 0), z + (.010 * nz[int(t / (2 * math.pi) * 60 + .5) % 60, k - 1] if k < 4 else 0)), 12); s.clamp = (z0 + .01, z0 + .50, lambda z: np.interp(z, [z0, z0 + .24, z0 + .46, z0 + .60], [R - .01, .755, .62, .50]) - .07, .08)
def tophat(s, col='#23202e', rib='#7a3fc0', R=.765):
    c, r_ = s.cell(col), s.cell(rib); z0 = .36; s.tilt(8, z0); o = [(0, .86), (.40, .86), (.74, .855), (.795, .82), (.775, .60), (.745, .35), (R - .005, .12), (R + .005, .0)]; s.lathe(shell_([(r, z + z0) for r, z in o], .05), c, 48); brim_(s, c, z0, R, lambda t, f: R - .03 + .33 * f, lambda t, f: z0 - .005 + .13 * f ** 2 * abs(math.sin(t)) ** 2 - .05 * f * math.cos(t) ** 2, .022); s.ring([(.772, z0 + .20), (R + .026, z0 + .03), (R - .04, z0 + .02), (.70, z0 + .20)], r_, 48); s.clamp = (z0 + .0, z0 + .74, lambda z: np.full(np.shape(z), .74 - .06), .07)
def pirate(s, col='#2a2330', R=.78):
    c, g = s.cell(col), s.cell('#f2c552', 'metal'); z0 = .34; s.tilt(8, z0); o = dome(R, z0, .50, 9, 2.3); s.lathe(shell_(o, .05), c, 40); k = lambda t: abs(math.sin(t)) ** 5; rr = lambda t, f: R - .03 + f * (.13 + .40 * k(t)); zz = lambda t, f: z0 - .01 + f ** .9 * ((.52 + .14 * math.cos(t) ** 8) * (1 - k(t)) + .10 * k(t)); brim_(s, c, z0, R, rr, zz, .022, 64, 7)
    s.tube([(rr(t, 1.0) * math.sin(t), -rr(t, 1.0) * math.cos(t), zz(t, 1.0) + .012) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)], .030, g, 6, closed=True); front(s, lambda z: np.interp(z, [z0, z0 + .62], [R - .03, R + .10]), z0 + .09, z0 + .52, .27, .012, art('skull', col), c, lift=.030); s.clamp = (z0 + .01, z0 + .40, lambda z: np.full(np.shape(z), R - .08), .07)
def patch(s, col='#1b1920', side=1):
    c = s.cell(col); cx, z0 = side * .247, -.02; n = 22; R_ = [(cx + .185 * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), z0 + (.175 if math.sin(a) < 0 else .145) * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; b = len(s.V); s.V += [tuple(fp(x, z, .030)) for x, z in R_] + [tuple(fp(x, z, .004)) for x, z in R_] + [tuple(fp(cx, z0, .062)), tuple(fp(cx, z0, .004))]; U = lambda i: s.cuv(c, .5 + .4 * math.cos(2 * math.pi * i / n), .4 + .3 * math.sin(2 * math.pi * i / n))
    for i in range(n): j = (i + 1) % n; s.F += [[b + i, b + j, b + 2 * n], [b + n + j, b + n + i, b + 2 * n + 1], [b + j, b + i, b + n + i, b + n + j]]; s.UV += [[U(i), U(j), s.cuv(c, .5, .8)], [s.cuv(c, .5, .2)] * 3, [s.cuv(c, .5, .3)] * 4]
    L = [(cx + side * .16, z0 + .06), (cx + side * .25, z0 + .10), (cx + side * .33, z0 + .14)]; s.tube([fp(x, z, .012) for x, z in L[:2]] + [(side * .60, -.24, z0 + .19), (side * .625, .05, z0 + .26)], .020, c, 6); s.tube([fp(cx - side * .15, z0 + .09, .012), fp(cx - side * .28, z0 + .19, .012), fp(-side * .16, z0 + .29, .012), fp(-side * .40, z0 + .37, .012), (-side * .60, -.24, z0 + .42), (-side * .625, .05, z0 + .44)], .020, c, 6)
def knight(s, col='#bcc5d3', plume='#d8303c', R=.80):
    m, g, p = s.cell(col, 'metal'), s.cell('#efbd4a', 'metal'), s.cell(plume); z0 = .30; o = dome(R, z0, .62, 11, 2.15); s.lathe(shell_(o, .05), m, 48); rz = rprof(o); A = np.linspace(58, 302, 40) * D2; Z = np.linspace(z0 + .03, -.52, 8); w = lambda t: R + .004 + .05 * sm((-.25 - t) / .3)
    P = [[(w(z) * math.sin(a), -w(z) * math.cos(a), z) for z in Z] + [((w(z) - .05) * math.sin(a), -(w(z) - .05) * math.cos(a), z) for z in Z[::-1]] for a in A]; k = len(Z) * 2; b0 = s.grid(P, lambda i, j: s.cuv(m, abs((i / 40 * 6) % 2 - 1), .2 + .7 * abs(((j / k) * 2) % 2 - 1)), wrap_v=True, flip=True)
    for e, f in ((0, True), (len(A) - 1, False)):
        for j in range(len(Z) - 1): q = [b0 + e * k + j, b0 + e * k + j + 1, b0 + e * k + k - 2 - j, b0 + e * k + k - 1 - j]; s.F.append(q[::-1] if f else q); s.UV.append([s.cuv(m, .5, .5)] * 4)
    e1 = [((w(z) + .002) * math.sin(A[0]), -(w(z) + .002) * math.cos(A[0]), z) for z in Z]; e2 = [((w(-.52) + .002) * math.sin(a), -(w(-.52) + .002) * math.cos(a), -.52) for a in A[1:-1]]; e3 = [((w(z) + .002) * math.sin(A[-1]), -(w(z) + .002) * math.cos(A[-1]), z) for z in Z[::-1]]; s.tube(e1 + e2 + e3, .026, g, 6); s.ring([(R + .030, z0 + .075), (R + .030, z0 - .01), (R - .03, z0 - .015), (R - .03, z0 + .075)], g, 48)
    B = np.linspace(-62, 62, 24) * D2; V_ = [[((R + .02 + .10 * math.sin(math.pi * f) + .03 * math.cos(a * 1.4) ** 2) * math.sin(a), -(R + .02 + .10 * math.sin(math.pi * f) + .05 * math.cos(a * 1.4) ** 2) * math.cos(a), z0 + .09 + f * (.20 + .13 * math.cos(a * 1.45))) for f in np.linspace(0, 1, 6)] for a in B]; V2 = [[(x * .955, y * .955, z) for x, y, z in r] for r in V_]; k = 12; b0 = s.grid([a + b[::-1] for a, b in zip(V_, V2)], lambda i, j: s.cuv(m, abs((i / 24 * 4) % 2 - 1), .15 + .8 * abs(((j / k) * 2) % 2 - 1)), wrap_v=True)
    for e, f in ((0, True), (len(B) - 1, False)):
        for j in range(5): q = [b0 + e * k + j, b0 + e * k + j + 1, b0 + e * k + k - 2 - j, b0 + e * k + k - 1 - j]; s.F.append(q if f else q[::-1]); s.UV.append([s.cuv(m, .5, .5)] * 4)
    [s.ball((sd * (R + .03), -.03, z0 + .14), .075, g, 10, 6, (.6, 1, 1)) for sd in (-1, 1)]; q = spline([(0, -.18, z0 + .58, .045), (0, -.10, z0 + .78, .105), (0, .10, z0 + .92, .150), (0, .40, z0 + .92, .165), (0, .70, z0 + .74, .150), (0, .90, z0 + .44, .105), (0, .98, z0 + .16, .025)], 22); s.tube(q[:, :3], q[:, 3] * (1 + .10 * np.cos(np.arange(22) * math.pi)), p, 12, v=(.2, .95)); s.clamp = (-.50, z0 + .52, lambda z: np.where(np.asarray(z) < z0, R - .065, np.asarray(rz(np.maximum(z, z0))) - .07), .02)
def grad(s, col='#27346a', tas='#f0c14f', R=.775):
    c, g = s.cell(col), s.cell(tas); z0 = .36; s.tilt(6, z0); s.lathe(shell_([(0, z0 + .47), (.4, z0 + .465), (.70, z0 + .43), (R - .01, z0 + .33), (R + .005, z0)], .05), c, 40); h = .80; zt = z0 + .47; n = 9; W = lambda x: x * h / (math.cos(math.atan(min(abs(x), 1))) ** 0); T = np.linspace(-1, 1, n); rot = lambda x, y: ((x - y) * .7071 * 1.0, (x + y) * .7071); f = [[(*rot(W(x), W(y)), zt + .045 - .03 * max(abs(x), abs(y)) ** 3) for y in T] for x in T]; e = [[(a, b, z - .05) for a, b, z in r] for r in f]; b0 = s.grid(f, lambda i, j: s.cuv(c, i / (n - 1), .5 + .45 * j / (n - 1))); b1 = s.grid(e, lambda i, j: s.cuv(c, i / (n - 1), .15 + .3 * j / (n - 1)), flip=True); R_ = [(i, 0) for i in range(n - 1)] + [(n - 1, j) for j in range(n - 1)] + [(i, n - 1) for i in range(n - 1, 0, -1)] + [(0, j) for j in range(n - 1, 0, -1)]
    for a, b in zip(R_, R_[1:] + R_[:1]): ix = lambda q, z: z + q[0] * n + q[1]; s.F.append([ix(a, b0), ix(a, b1), ix(b, b1), ix(b, b0)]); s.UV.append([s.cuv(c, .5, .6)] * 4)
    s.ball((0, 0, zt + .055), .055, g, 10, 5, (1, 1, .55)); x0, y0 = .62, -.42; s.tube([(0, 0, zt + .065), (x0 * .5, y0 * .5, zt + .062), (x0, y0, zt + .045), (x0 + .10, y0 - .08, zt + .0), (x0 + .115, y0 - .09, zt - .22)], .018, g, 6); s.ball((x0 + .115, y0 - .09, zt - .23), .045, g, 8, 5); s.tube([(x0 + .115, y0 - .09, zt - .24), (x0 + .115, y0 - .09, zt - .34), (x0 + .12, y0 - .092, zt - .46)], [.034, .052, .066], g, 10); s.clamp = (z0 + .0, z0 + .40, lambda z: np.interp(z, [z0, z0 + .30, z0 + .43], [R, R - .01, .66]) - .06, .07)
def pillow(s, O_, base, X, Z, N, d, c, c2=None, k2=.62, dy=0.):
    """soft closed shape from a 2D outline (x, z); X, Z, N = its directions in 3D"""
    O_ = np.array(O_, float); ce = O_.mean(0); X, Z, N, base = (np.array(v, float) for v in (X, Z, N, base)); n = len(O_)
    def one(O2, d, off, c):
        ce = O2.mean(0); L = [(.55, -1.), (.88, -.72), (1., 0), (.88, .72), (.55, 1.)]; P = [[tuple(base + X * (ce[0] + (q[0] - ce[0]) * r) + Z * (ce[1] + (q[1] - ce[1]) * r) + N * (h * d + off)) for r, h in L] for q in O2]; b0 = s.grid(P, lambda i, j: s.cuv(c, abs((i / n * 2) % 2 - 1), .25 + .16 * j), wrap_u=True)
        for j, f in ((0, True), (4, False)): s.cap_([b0 + i * 5 + j for i in range(n)], base + X * ce[0] + Z * ce[1] + N * ((1.06 if j else -1.06) * d + off), s.cuv(c, .5, .9 if j else .3), f)
    one(O_, d, 0, c)
    if c2 is not None: one((O_ - ce) * k2 + ce + (0, dy), d * .5, d * .72, c2)
def spot(P, x, y=0., r=.13): k = (abs(P[:, 0] - x) < r) & (abs(P[:, 1] - y) < r + .03); return float(np.percentile(P[k, 2], 92)) if k.any() else .70
def band_(s, P, c, r=.034, w=None):
    xs = [.0, .25, .45, .60]; top = [spot(P, 0, .02), max(spot(P, .25, .02), spot(P, -.25, .02)), max(spot(P, .45, .02), spot(P, -.45, .02))]; b = (abs(P[:, 1]) < .2) & (abs(P[:, 2] - .1) < .15); xr = min(.95, float(np.percentile(np.abs(P[b, 0]), 88)) + .01) if b.any() else .74; z = max(top) + .01; t = np.linspace(-84, 84, 30) * D2; s.tube([(xr * math.copysign(abs(math.sin(a)) ** .85, math.sin(a)), .03, .08 + (z - .08) * abs(math.cos(a)) ** .72) for a in t], r, c, 8, flat=1.5); return lambda x: .08 + (z - .08) * max(0., 1 - (abs(x) / xr) ** (2 / .85)) ** (.72 / 2)
def ears(s, P, kind='cat', col='#2a2630', col2='#ff9dbb', band=True):
    c, k = s.cell(col), s.cell(col2); zf = band_(s, P, c); from wear import curve
    for sd in (-1, 1):
        if kind == 'cat': O_ = curve([(-.19, 0), (-.155, .20), (-.02, .40), (.03, .40), (.155, .20), (.19, 0), (0, -.05)], 24, True); x, tl, d, dy = .43, 17, .055, -.02
        if kind == 'bunny': O_ = curve([(-.07, -.02), (-.125, .30), (-.115, .62), (0, .82), (.115, .62), (.125, .30), (.07, -.02)], 26, True); x, tl, d, dy = .27, 9, .055, .02
        if kind == 'bear': O_ = [(.19 * math.cos(a), .14 + .19 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; x, tl, d, dy = .47, 28, .075, -.01
        if kind == 'fox': O_ = curve([(-.21, 0), (-.16, .26), (.0, .50), (.16, .26), (.21, 0), (0, -.05)], 24, True); x, tl, d, dy = .44, 14, .055, -.03
        a = tl * D2 * sd; pillow(s, np.array(O_)[:: (1 if sd > 0 else 1)] * (sd, 1) if sd > 0 else (np.array(O_) * (sd, 1))[::-1], (sd * x, .02, zf(x) - .01), (math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)), (0, -1, 0), d, c, k, .62 if kind != 'bunny' else .66, dy)
def horns(s, P, col='#c01f33', col2=None):
    c = s.cell(col, 'gloss'); zf = band_(s, P, s.cell(col2 or '#1f1c26'), .026)
    for sd in (-1, 1): q = spline([(.34, 0, -.05, .098), (.42, -.01, .10, .092), (.52, -.03, .24, .070), (.56, -.06, .38, .044), (.51, -.10, .50, .010)], 12); s.tube([(sd * x, y + .02, zf(.36) + z) for x, y, z, _ in q], q[:, 3], c, 12)
def halo(s, P, col='#ffd964'):
    g = s.cell(col, 'gloss'); z = max(spot(P, 0, .02), spot(P, .3, .02)) + .26; s.tube([(.46 * math.sin(t), .04 - .46 * math.cos(t), z + .05 * math.cos(t + .2) * -1) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .046, g, 10, closed=True)
def antenna(s, P, col='#7be05a', col2='#ffe45c'):
    c, k = s.cell(col), s.cell(col2, 'gloss'); zf = band_(s, P, c, .026)
    for sd in (-1, 1): q = spline([(.22, 0, -.05), (.27, 0, .14), (.36, -.02, .30), (.40, -.04, .46)], 10); s.tube([(sd * x, y + .02, zf(.24) + z) for x, y, z in q], .026, c, 8); s.ball((sd * .405, -.02, zf(.24) + .52), .095, k, 14, 8)
def flowers(s, P, cols=('#f58fb4', '#fdf6ee', '#c9a2f0'), leaf='#5a9e58'):
    v = s.cell(leaf); C_ = [s.cell(c) for c in cols]; y_ = s.cell('#ffd24a'); n = 13; z0 = .47; s.tilt(8, z0)
    def rad(t): d = np.array([math.sin(t), -math.cos(t)]); q = P[:, :2] @ d; k = (q > .2) & (abs(P[:, 0] * d[1] - P[:, 1] * d[0]) < .12) & (abs(P[:, 2] - z0 + .14 * math.cos(t) * .5) < .10); return min(.90, max(.62, float(np.percentile(q[k], 85)))) if k.sum() > 3 else .74
    R_ = [rad(2 * math.pi * i / 40) for i in range(40)]; R_ = [np.mean([R_[(i + j) % 40] for j in range(-3, 4)]) for i in range(40)]; s.tube([((R_[i] + .0) * math.sin(2 * math.pi * i / 40), -(R_[i] + .0) * math.cos(2 * math.pi * i / 40), z0) for i in range(40)], .040, v, 7, closed=True)
    for i in range(n):
        t = 2 * math.pi * i / n; r = R_[int(t / (2 * math.pi) * 40) % 40] + .045; nn = np.array([math.sin(t), -math.cos(t), .25]); nn /= np.linalg.norm(nn); X = np.array([math.cos(t), math.sin(t), 0]); Z = np.cross(nn, X) * -1; Z = Z if Z[2] > 0 else -Z; q = .150 if i % 2 == 0 else .115; O_ = [(q * (.72 + .28 * math.cos(5 * a)) * math.cos(a + i), q * (.72 + .28 * math.cos(5 * a)) * math.sin(a + i)) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)]; b = np.array([r * math.sin(t), -r * math.cos(t), z0 + (.02 if i % 2 else -.01)]); pillow(s, O_, b, X, Z, nn, .032, C_[i % len(C_)]); s.ball(tuple(b + nn * .035), .042, y_, 8, 5)
def bucket(s, col='#7fa8d8', col2=None, R=.79):
    c, d = s.cell(col), s.cell(col2 or col); z0 = .34; s.tilt(8, z0); o = [(0, .56), (.35, .56), (.60, .54), (.685, .47), (.73, .25), (R, .0)]; s.lathe(shell_([(r, z + z0) for r, z in o], .05), c, 44); brim_(s, c, z0, R, lambda t, f: R - .03 + .30 * f, lambda t, f: z0 + .02 - .22 * f ** .9 + .025 * f * math.sin(3 * t), .022); s.tube([((R + .272) * math.sin(t), -(R + .272) * math.cos(t), z0 - .185 + .025 * math.sin(3 * t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .016, d, 6, closed=True); s.ring([(.735, z0 + .24), (R + .010, z0 + .06), (R - .05, z0 + .05), (.67, z0 + .24)], d, 44); s.clamp = (z0 + .0, z0 + .50, lambda z: np.interp(z, [z0, z0 + .25, z0 + .47, z0 + .54], [R, .73, .685, .6]) - .06, .05)
def party(s, P, col='#ff5f8f', col2='#ffd23f'):
    c, d = s.cell(col), s.cell(col2); z0 = max(spot(P, .2, .02), spot(P, -.2, .02)) - .10; z0 = min(z0, .80); s.tilt(4, z0); H = .86; o = [(0, H), (.012, H - .01), (.09, H * .78), (.18, H * .55), (.27, H * .33), (.36, H * .10), (.40, 0)]; s.lathe(shell_([(r, z + z0) for r, z in o], .03), c, 32)
    for k in range(3): v0 = .10 + .26 * k; q = [((lambda f: ((.40 * (1 - f) + .016) * math.sin(a * 2 * math.pi), -(.40 * (1 - f) + .016) * math.cos(a * 2 * math.pi), z0 + H * f))(v0 + .03 * math.sin(a * 2 * math.pi * 3))) for a in np.linspace(0, 1, 30, endpoint=False)]; s.tube(q, .026 - .005 * k, d, 6, closed=True)
    s.ball((0, 0, z0 + H + .03), .115, d, 14, 8, bump=.12); s.clamp = (z0, z0 + .8, lambda z: np.maximum(.02, .40 - (z - z0) / H * .40 - .05), 9)
KINDS = dict(cap=cap, police=police, chef=chef, helmet=helmet, straw=straw, beanie=beanie, witch=witch, crown=crown, specs=specs, headphones=headphones, santa=santa, tophat=tophat, pirate=pirate, patch=patch, knight=knight, grad=grad, ears=ears, horns=horns, halo=halo, antenna=antenna, flowers=flowers, bucket=bucket, party=party)
NEEDS_HAIR = {'headphones', 'ears', 'horns', 'halo', 'antenna', 'flowers', 'party'}
def build(acc, P):
    """acc = [(kind, {options})...], P = hair points; returns hair points, V, F, UV (whole picture 0..1), strip"""
    s = Hat(); VV = []; n0 = 0
    for kind, k in acc:
        s.M = np.eye(4); s.clamp = None; f = KINDS[kind]; f(s, P, **k) if kind in NEEDS_HAIR else f(s, **k); V = s.matrixed(); VV.append(V[n0:]); n0 = len(s.V); P = s.tuck(P)
    return P, np.vstack(VV), s.F, s.UV, s.strip()
