"""Cloth painter. Every garment is painted as colour + height; light and shadow are calculated from the height,
so seams, pockets, collars, folds and knit look real.

Units: 1 = 64 pixels of the Roblox template (torso front = 2 x 2, arm and leg sides = 1 x 2).
u runs around the block (0 = middle of the front, + = the character's left hand side as seen by the viewer on the right),
v runs down from the top (0..2).
"""
import math, os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import splev, splprep

PPU = 320
M = .30             # extra border around each canvas, so nothing breaks at the back seam
FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts') + '/'


def rgb(c):
    """'#rrggbb' or (r, g, b) -> 0..1"""
    if isinstance(c, str): c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], 'f') / 255
    c = np.array(c, 'f'); return c / 255 if c.max() > 1.001 else c


def mix(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t
def dark(c, t): return (lambda U, V: c(U, V) * (1 - t) + rgb((12, 10, 22)) * t) if callable(c) else mix(c, (12, 10, 22), t)
def lite(c, t): return (lambda U, V: c(U, V) * (1 - t) + rgb((255, 252, 246)) * t) if callable(c) else mix(c, (255, 252, 246), t)
def blur(a, s): return a if s < .3 else cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT)
def shift(a, dy, dx=0):
    """move a picture down / right without wrapping around"""
    return cv2.warpAffine(a, np.array([[1, 0, dx], [0, 1, dy]], 'f'), (a.shape[1], a.shape[0]), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def curve(P, n=40, closed=False):
    """soft curve through points"""
    P = np.array(P, float)
    if len(P) < 3: return np.linspace(P[0], P[1], n)
    if closed: P = np.vstack([P, P[:1]])
    tck, _ = splprep(P.T, s=0, k=min(3, len(P) - 1), per=closed); return np.array(splev(np.linspace(0, 1, n), tck)).T


def noise(shape, scale, seed, octaves=3, ax=1.0, ay=1.0):
    """smooth noise, about -1..1; ax/ay stretch it"""
    r = np.random.default_rng(seed); out = np.zeros(shape, 'f'); amp = 1
    for o in range(octaves):
        s = scale / 2 ** o; h, w = max(3, int(shape[0] / (s * ay)) + 3), max(3, int(shape[1] / (s * ax)) + 3)
        g = r.normal(0, 1, (h, w)).astype('f'); out += amp * cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC); amp *= .5
    return out / 1.6


class Panel:
    def __init__(s, w, h=2.0, seed=0):
        s.w, s.h_, s.W, s.H = w, h, int(round((w + 2 * M) * PPU)), int(round((h + 2 * M) * PPU)); s.seed = seed; s.rs = np.random.default_rng(seed)
        z = lambda v=0.: np.full((s.H, s.W), v, 'f'); s.c = np.ones((s.H, s.W, 3), 'f') * .5; s.a = z(); s.z = z(); s.sh = z(1.); s.sp = z(); s.mt = z(); s.gl = z()
        s.U, s.V = np.meshgrid(((np.arange(s.W) + .5) / PPU - M - w / 2).astype('f'), ((np.arange(s.H) + .5) / PPU - M).astype('f'))

    # --- masks -------------------------------------------------------------
    def px(s, P): return (np.array(P, float) + (s.w / 2 + M, M)) * PPU

    def wins(s, P, grow):
        """windows of a shape, repeated around the block when it crosses the back seam"""
        P = np.array(P, float); lo, hi = P.min(0) - grow, P.max(0) + grow
        for k in (0, -1, 1):
            d = np.array([k * s.w, 0]); a = np.floor(s.px([lo + d])[0]).astype(int); b = np.ceil(s.px([hi + d])[0]).astype(int); a = a.clip(0, (s.W, s.H)); b = b.clip(0, (s.W, s.H))
            if (b - a > 1).all(): yield d, (slice(a[1], b[1]), slice(a[0], b[0])), a

    def poly(s, P, d, win, a, hole=None):
        q = 3; h, w = win[0].stop - win[0].start, win[1].stop - win[1].start; im = np.zeros((h * q, w * q), 'uint8')
        cv2.fillPoly(im, [np.round((s.px(P + d) - a) * q * 16).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=4)
        if hole is not None: cv2.fillPoly(im, [np.round((s.px(np.array(hole, float) + d) - a) * q * 16).astype(np.int32)], 0, lineType=cv2.LINE_AA, shift=4)
        return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA).astype('f') / 255

    # --- painting ----------------------------------------------------------
    def put(s, win, m, col, t, r, shadow, spec, soft=.0, glow=0., metal=None, flat=False):
        """one piece of cloth on top of the others"""
        inside = cv2.distanceTransform((m > .5).astype('uint8'), cv2.DIST_L2, 5) / PPU if (t or r) else None
        if shadow:
            g = max(1.0, .035 * PPU); big = blur(m, g); sh = shift(big, int(.018 * PPU)); s.sh[win] *= 1 - shadow * sh * (1 - m) * s.a[win]
        base = s.z[win]
        if t:
            under = blur(base, .05 * PPU) if flat else base; s.z[win] = base * (1 - m) + (under + t * smooth(inside / max(r, 1e-4) * .5 + .5 * (m > .5))) * m
        c = col(s.U[win], s.V[win]) if callable(col) else np.broadcast_to(rgb(col), (*m.shape, 3)); k = m[..., None]; s.c[win] = s.c[win] * (1 - k) + c * k; s.a[win] = np.maximum(s.a[win], m); s.sh[win] = s.sh[win] * (1 - m) + m
        s.sp[win] = s.sp[win] * (1 - m) + spec * m; s.gl[win] = s.gl[win] * (1 - m) + glow * m; s.mt[win] *= 1 - m

    def patch(s, P, col, t=.03, r=.025, shadow=.45, spec=0., hole=None, stitch=None, inset=.035, glow=0., flat=True, seam=False, clip=None):
        """a piece of cloth: outline, colour (or pattern function), thickness"""
        P = np.array(P, float)
        if P[:, 0].max() - P[:, 0].min() > s.w:         # goes all the way around: one piece, no line at the back
            win = (slice(0, s.H), slice(0, s.W)); a = np.zeros(2, int); m = np.max([s.poly(P, np.array([k * s.w, 0]), win, a, hole) for k in (0, -1, 1)], 0); s.put(win, m, col, t, r, shadow, spec, glow=glow, flat=flat); return s
        for d, win, a in s.wins(P, .14):
            m = s.poly(P, d, win, a, hole)
            if clip is not None: m = m * s.poly(np.array(clip, float), d, win, a)
            s.put(win, m, col, t, r, shadow, spec, glow=glow, flat=flat)
        if stitch is not None: s.stitch(offset(P, inset), stitch, closed=True)
        return s

    def cloth(s, col, v0=-M, v1=9, tex=None, spec=0.):
        """the main cloth all around the block between two heights"""
        m = np.clip((s.V - v0) * PPU + .5, 0, 1) * np.clip((v1 - s.V) * PPU + .5, 0, 1); s.put((slice(None), slice(None)), m.astype('f'), col, 0, 0, 0, spec); return s

    def band(s, v0, v1, col, t=.03, r=.02, shadow=.4, spec=0., u0=None, u1=None):
        """a strip around the block (hem, cuff, stripe)"""
        u0 = -s.w / 2 - M * .99 if u0 is None else u0; u1 = s.w / 2 + M * .99 if u1 is None else u1; lo = max(0, int((v0 + M - .14) * PPU)); hi = min(s.H, int((v1 + M + .14) * PPU)); x0, x1 = max(0, int((u0 + s.w / 2 + M - .14) * PPU)), min(s.W, int((u1 + s.w / 2 + M + .14) * PPU)); win = (slice(lo, hi), slice(x0, x1)); V, U = s.V[win], s.U[win]
        full = u1 - u0 >= s.w; m = np.clip((V - v0) * PPU + .5, 0, 1) * np.clip((v1 - V) * PPU + .5, 0, 1)
        if not full: m = m * np.clip((U - u0) * PPU + .5, 0, 1) * np.clip((u1 - U) * PPU + .5, 0, 1)
        if full and t:      # no edges at the sides
            ins = np.minimum(V - v0, v1 - V); base = s.z[win]; big = blur(m.astype('f'), .035 * PPU); s.sh[win] *= 1 - shadow * shift(big, int(.018 * PPU)) * (1 - m); s.z[win] = base * (1 - m) + (blur(base, .05 * PPU) + t * smooth(np.clip(ins / r, 0, 1))) * m; s.put(win, m.astype('f'), col, 0, 0, 0, spec)
        else: s.put(win, m.astype('f'), col, t, r, shadow, spec, flat=True)
        return s

    def _dist(s, win, C):
        """distance to a curve: signed distance and place along it"""
        U, V = s.U[win], s.V[win]; best = np.full(U.shape, 1e9, 'f'); sg = np.zeros(U.shape, 'f'); tt = np.zeros(U.shape, 'f'); n = len(C) - 1
        for i in range(n):
            p, q = C[i], C[i + 1]; e = q - p; L = float(e @ e) + 1e-12; k = np.clip(((U - p[0]) * e[0] + (V - p[1]) * e[1]) / L, 0, 1); dx, dy = U - p[0] - k * e[0], V - p[1] - k * e[1]; D = dx * dx + dy * dy; m = D < best; best = np.where(m, D, best); sg = np.where(m, np.sign(e[0] * dy - e[1] * dx), sg); tt = np.where(m, (i + k) / n, tt)
        return np.sqrt(best), sg, tt

    def fold(s, P, w=.05, d=.02, n=12, taper=.5, sharp=2.0, tint=0.):
        """a cloth fold: sharp on one side, soft on the other"""
        C = curve(P, n)
        for o, win, a in s.wins(C, w * 5):
            D, sg, t = s._dist(win, C + o); ww = np.where(sg > 0, w * sharp, w); k = np.exp(-(D / ww) ** 2) * np.sin(np.pi * np.clip(t, 0, 1)) ** taper * np.where((t <= 0) | (t >= 1), np.exp(-(D / w) ** 2), 1); s.z[win] += d * k * (s.a[win] > .5)
            if tint: s.sh[win] *= 1 - tint * np.exp(-((D - w * .9) / (w * .8)) ** 2) * (sg < 0) * np.sin(np.pi * t) ** taper
        return s

    def line(s, P, w=.012, col=None, d=0., alpha=1., n=40, smoothit=True, spec=None, soft=0.):
        """a drawn line: seam groove (d < 0), cord (d > 0) or paint"""
        C = curve(P, n) if smoothit and len(P) > 2 else np.array(P, float)
        for o, win, a in s.wins(C, w * 3 + .02):
            D, _, t = s._dist(win, C + o); k = (np.clip((w / 2 - D) * PPU + .5, 0, 1) if not soft else np.exp(-(D / w) ** 2)).astype('f') * alpha * (s.a[win] > .5)
            if col is not None: s.c[win] = s.c[win] * (1 - k[..., None]) + rgb(col) * k[..., None]
            if d: s.z[win] += d * np.exp(-(D / (w * .6)) ** 2) * alpha
            if spec is not None: s.sp[win] = s.sp[win] * (1 - k) + spec * k
        return s

    def cord(s, P, w, col, t=.03, spec=.1, shadow=.5, n=40, stripes=None):
        """round cord, strap or chain body with a real shadow"""
        C = curve(P, n) if len(P) > 2 else np.array(P, float)
        for o, win, a in s.wins(C, w + .12):
            D, _, q = s._dist(win, C + o); m = np.clip((w / 2 - D) * PPU + .5, 0, 1).astype('f'); sh = shift(blur(m, .02 * PPU), int(.018 * PPU), int(.006 * PPU)); s.sh[win] *= 1 - shadow * sh * (1 - m) * (s.a[win] > .3); base = s.z[win]; s.z[win] = base * (1 - m) + (blur(base, 6) + t * np.sqrt(np.clip(1 - (D / (w / 2)) ** 2, 0, 1))) * m
            c = col(s.U[win], s.V[win]) if callable(col) else np.broadcast_to(rgb(col), (*m.shape, 3))
            if stripes is not None: c = np.where((np.sin(q * stripes[1] * 2 * np.pi) > 0)[..., None], c, rgb(stripes[0]))
            k = m[..., None]; s.c[win] = s.c[win] * (1 - k) + c * k; s.sp[win] = s.sp[win] * (1 - m) + spec * m; s.sh[win] = s.sh[win] * (1 - m) + m; s.a[win] = np.maximum(s.a[win], m)
        return s

    def stitch(s, P, col, dash=.030, gap=.020, w=.009, closed=False, d=.004):
        """sewing thread"""
        P = np.array(P, float); P = np.vstack([P, P[:1]]) if closed else P; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = 0
        at = lambda q: np.array([np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1])])
        while x < L[-1]: a, b = at(x), at(min(x + dash, L[-1])); s.line([a, b], w, col, d=d, smoothit=False); x += dash + gap
        return s

    def dots(s, pts, r, col, t=.03, spec=.35, shadow=.5, holes=0, rim=None):
        """buttons, snaps, studs"""
        for x, y in pts:
            c = [(x + r * math.cos(q), y + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 28, endpoint=False)]; s.patch(c, rim if rim is not None else col, t, r * .5, shadow, spec)
            if rim is not None or holes: s.patch([(x + (p - x) * .72, y + (q - y) * .72) for p, q in c], col, -t * .25, r * .2, 0, spec)
            for k in range(holes): q = 2 * math.pi * (k + .5) / holes; e = r * .28; s.patch([(x + e * math.cos(q) + r * .10 * math.cos(z), y + e * math.sin(q) + r * .10 * math.sin(z)) for z in np.linspace(0, 6.28, 10)], dark(col, .75), 0, 0, 0)
        return s

    def text(s, txt, u, v, size, col, font='LuckiestGuy', edge=None, ew=.02, t=.006, spec=0., arc=0., slant=0., glow=0., track=0.):
        """printed letters; edge = outline colour"""
        q = 2; f = ImageFont.truetype(FONTS + font + '.ttf', int(size * PPU * q)); adv = [f.getlength(c) + track * size * PPU * q for c in txt]; W = int(sum(adv) + size * PPU * q * 1.2); H = int(size * PPU * q * 2.2); im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im); x = (W - sum(adv)) / 2
        for c, w in zip(txt, adv): dr.text((x, H / 2), c, font=f, fill=255, anchor='lm'); x += w
        A = np.array(im, 'f') / 255
        if arc or slant:
            X, Y = np.meshgrid(np.arange(W, dtype='f'), np.arange(H, dtype='f')); k = (X - W / 2) / (W / 2); A = cv2.remap(A, X + slant * (Y - H / 2), Y - arc * PPU * q * (1 - k * k) + arc * PPU * q * .5, cv2.INTER_LINEAR)
        A = cv2.resize(A, (W // q, H // q), interpolation=cv2.INTER_AREA); s.stamp(A, u, v, edge, ew, 0, 0) if edge is not None else None; s.stamp(A, u, v, col, 0, t, spec, glow); return s

    def stamp(s, A, u, v, col, grow=0., t=.006, spec=0., glow=0.):
        """print a grey picture (mask) in one colour, middle at u, v"""
        if grow: g = int(grow * PPU) + 2; A = np.pad(A, g); A = np.clip((grow - cv2.distanceTransform((A < .5).astype('uint8'), cv2.DIST_L2, 5) / PPU) * PPU + .5, 0, 1).astype('f')
        h, w = A.shape
        for k in (0, -1, 1):
            x, y = (s.px([(u + k * s.w, v)])[0] - (w / 2, h / 2)).astype(int); x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, s.W), min(y + h, s.H)
            if x1 - x0 < 2 or y1 - y0 < 2: continue
            win = (slice(y0, y1), slice(x0, x1)); m = A[y0 - y:y1 - y, x0 - x:x1 - x] * (s.a[win] > .5); c = col(s.U[win], s.V[win]) if callable(col) else rgb(col); s.c[win] = s.c[win] * (1 - m[..., None]) + c * m[..., None]; s.z[win] += t * blur(m, 1.2); s.sp[win] = s.sp[win] * (1 - m) + spec * m; s.gl[win] = np.maximum(s.gl[win] * (1 - m), glow * m)
        return s

    def shape(s, P, col, edge=None, ew=.02, t=.006, spec=0., glow=0.):
        """printed shape (flat on the cloth)"""
        P = np.array(P, float)
        if edge is not None: s.shape(offset(P, -ew), edge, None, 0, 0, spec)
        for d, win, a in s.wins(P, .03):
            m = s.poly(P, d, win, a) * (s.a[win] > .5); c = col(s.U[win], s.V[win]) if callable(col) else rgb(col); s.c[win] = s.c[win] * (1 - m[..., None]) + c * m[..., None]; s.z[win] += t * blur(m, 1.2); s.sp[win] = s.sp[win] * (1 - m) + spec * m; s.gl[win] = np.maximum(s.gl[win] * (1 - m), glow * m)
        return s

    # --- cloth surface -----------------------------------------------------
    def bump(s, f, k=1.0, mask=None): m = (s.a > .5) if mask is None else mask * (s.a > .5); s.z += k * f(s.U, s.V) * m; return s

    def region(s, P=None, v0=-9, v1=9):
        """soft mask of an area, for surface effects"""
        if P is None: return ((s.V >= v0) & (s.V <= v1)).astype('f')
        m = np.zeros((s.H, s.W), 'f')
        for d, win, a in s.wins(P, .02): m[win] = np.maximum(m[win], s.poly(np.array(P, float), d, win, a))
        return m

    def wrinkle(s, amp=.012, scale=.35, ax=1.0, ay=1.0, seed=1, mask=None):
        """soft uneven cloth, seamless at the back"""
        n = noise((s.H, s.W), scale * PPU, s.seed * 31 + seed, 3, ax, ay); k = smooth((np.abs(s.U) - (s.w / 2 - .35)) / .35); n2 = np.roll(n, s.W // 2, 1); n = n * (1 - k) + .5 * k * (n + n2); m = (s.a > .5) if mask is None else mask * (s.a > .5); s.z += amp * n * m; return s

    def grain(s, amp=.03, mask=None, fine=.8, seed=3):
        g = blur(np.random.default_rng(s.seed * 17 + seed).normal(0, 1, (s.H, s.W)).astype('f'), fine) * (1 + fine * 1.6); m = 1 if mask is None else mask; s.c *= (1 + amp * g * m)[..., None]; return s

    def rib(s, v0, v1, step=.05, d=.010, u0=None, u1=None, horiz=False):
        """knitted ribs"""
        m = (s.V > v0) & (s.V < v1) & (s.a > .5)
        if u0 is not None: m &= (s.U > u0) & (s.U < u1)
        k = max(1, round(s.w / step)); f = np.abs(np.sin(np.pi * (s.V / step if horiz else (s.U / s.w * k)))) ** .7; s.z += d * f * m; s.sh *= 1 - .22 * (1 - f) * m; return s

    def knit(s, step=.062, d=.010, mask=None):
        """v-shaped stitches"""
        k = max(1, round(s.w / step)); x = s.U / s.w * k; f = np.abs((x % 1) - .5) * 2; y = (s.V / (step * .8) + f * .55) % 1; q = np.sin(np.pi * y) ** .6 * (1 - .75 * np.abs(2 * np.abs(f - .5)) ** 3); m = (s.a > .5) if mask is None else mask * (s.a > .5); s.z += d * q * m; s.sh *= 1 + (.05 - .17 * (1 - q)) * m; return s

    def denim(s, wear=.35, mask=None, seed=5, blotch=None):
        """diagonal weave, thread noise and faded places"""
        m = (s.a > .5).astype('f') if mask is None else mask * (s.a > .5); r = np.random.default_rng(s.seed * 13 + seed).normal(0, 1, (s.H, s.W)).astype('f'); th = cv2.blur(r, (1, 9)) * 2.2 + cv2.blur(r[::-1], (7, 1)) * 1.6; tw = np.sin((s.U + s.V * .9) * 2 * np.pi / .020); f = .035 * th + .040 * tw + .05 * noise((s.H, s.W), .18 * PPU, s.seed + seed, 3)
        if blotch is not None: f = f + wear * blotch(s.U, s.V)
        t = np.clip(f, -1, 1)[..., None]; s.c = np.where(m[..., None] > 0, np.clip(s.c * (1 + np.minimum(t, 0) * 1.2) + (1 - s.c) * np.maximum(t, 0) * .85 * np.array([.86, .95, 1], 'f'), 0, 1), s.c); return s

    # --- light -------------------------------------------------------------
    def render(s, light=(-.42, -.62, .80), power=1.0, ao=1.0, keep=False):
        """colour with light and shadow -> RGBA picture without the border"""
        z = blur(s.z, .7); gy, gx = np.gradient(z * PPU); L = np.array(light) / np.linalg.norm(light); n = 1 / np.sqrt(1 + gx * gx + gy * gy); lam = (-gx * L[0] - gy * L[1] + L[2]) * n; q = lam / L[2]; q = 1 + (q - 1) * .62 * power; q = np.clip(q, .38, 1.42)
        occ = np.clip((blur(z, .045 * PPU) - z) * 9, 0, .45) * ao + np.clip((blur(z, .012 * PPU) - z) * 16, 0, .35) * ao; q = q * (1 - occ) * s.sh; q = np.clip(q, .22, 1.5); lum = np.clip((s.c.mean(-1) - .62) / .3, 0, 1); q = np.where(q < 1, 1 - (1 - q) * (1 - .38 * lum), q)[..., None]
        c = np.clip(s.c, 0, 1); lo = np.minimum(q, 1); tint = np.array([.94, .92, 1.06], 'f'); c = c * lo * (1 - (1 - lo) * (1 - tint)) + (1 - c) * np.clip(q - 1, 0, 1) * (.20 + .55 * c)      # cool shadows, soft highlights
        H = L + np.array([0, 0, 1]); H /= np.linalg.norm(H); sp = np.clip((-gx * H[0] - gy * H[1] + H[2]) * n, 0, 1); hi = s.sp * np.clip(sp ** 26 - H[2] ** 26 * .8, 0, 1) * 1.7 + s.sp * .10 * np.clip(q[..., 0] - .9, 0, 1); c = c + hi[..., None] * (1 - c) * np.array([1, .99, .97], 'f'); g = s.gl[..., None]; c = c * (1 - g) + np.clip(s.c, 0, 1) * g
        e = int(M * PPU); o = np.dstack([np.clip(c, 0, 1), np.clip(s.a, 0, 1)]); return o[0 if keep else e:s.H - e, e:s.W - e]


# --- shapes ----------------------------------------------------------------
def offset(P, d):
    """move an outline inwards (d > 0) or outwards"""
    P = np.array(P, float); A = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)); e0 = P - np.roll(P, 1, 0); e1 = np.roll(P, -1, 0) - P; f = lambda e: np.c_[-e[:, 1], e[:, 0]] / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-9); n = f(e0) + f(e1); L = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.maximum(L, 1e-6); k = np.clip(2 / np.maximum(L, .7), 1, 1.6); return P + n * k * d * (1 if A > 0 else -1)


def box(x0, y0, x1, y1, r=.0, n=5):
    if not r: return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): out += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return np.array(out)


def turn(P, u, v, k=1.0, deg=0.):
    """place a shape that was drawn around 0,0"""
    a = math.radians(deg); P = np.array(P, float) * k; return np.c_[P[:, 0] * math.cos(a) - P[:, 1] * math.sin(a) + u, P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a) + v]


def star(r=.5, k=.48, n=5): return [(r * (1 if i % 2 == 0 else k) * math.sin(math.pi * i / n), -r * (1 if i % 2 == 0 else k) * math.cos(math.pi * i / n)) for i in range(2 * n)]
def round_star(r=.5): return curve(star(r, .56), 80, True)
def heart(r=.5): t = np.linspace(0, 2 * math.pi, 60, endpoint=False); return np.c_[16 * np.sin(t) ** 3, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) - 2] / 17 * r
def disc(r=.5, n=40, ry=None): return [(r * math.cos(t), (ry or r) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def bolt(r=.5): return np.array([(.12, -1), (-.52, .12), (-.08, .12), (-.22, 1), (.52, -.26), (.06, -.26), (.40, -1)]) * r
def moon(r=.5): a = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(math.radians(50), math.radians(310), 40)]; b = [(r * .42 + r * .80 * math.cos(t), r * .80 * math.sin(t)) for t in np.linspace(math.radians(292), math.radians(68), 34)]; return np.array(a + b)
def flower(r=.5, n=5): return [(r * (.72 + .28 * math.cos(n * t)) * math.cos(t), r * (.72 + .28 * math.cos(n * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 80, endpoint=False)]
def cloud(r=.5): return curve(np.array([(-1, .35), (-.98, .0), (-.62, -.12), (-.42, -.52), (.10, -.58), (.36, -.26), (.80, -.22), (1.0, .10), (.88, .38), (.0, .42)]) * r, 80, True)
def butterfly(r=.5): h = np.array([(0, -.25), (.18, -.62), (.62, -.92), (.98, -.70), (.92, -.22), (.52, .06), (.78, .34), (.70, .74), (.36, .82), (.12, .48), (.04, .15)]); q = curve(h, 60); return np.vstack([q, np.c_[-q[::-1, 0], q[::-1, 1]]]) * r
def flame(h=1.0, w=.5): return curve(np.array([(-.5, 0), (-.46, -.36), (-.60, -.62), (-.24, -.50), (-.20, -.86), (.04, -1.0), (.02, -.62), (.26, -.52), (.36, -.76), (.52, -.40), (.44, 0)]) * (w, h), 70)


# --- patterns: functions of place -> colour ----------------------------------
def plaid(base, lines, step=.5):
    """lines: (position 0..1 in the repeat, width, colour, strength)"""
    B = rgb(base)
    def f(U, V):
        c = np.empty((*U.shape, 3), 'f'); c[:] = B
        for X, g in ((U, 1.0), (V, .92)):
            for p, w, col, a in lines: d = np.abs(((X / step - p + .5) % 1) - .5) * step; m = np.clip((w / 2 - d) * PPU + .5, 0, 1) * a * g; c = c * (1 - m[..., None]) + rgb(col) * m[..., None]
        tw = (np.sin((U + V) * 2 * np.pi / .024) * .5 + .5)[..., None]; return c * (.955 + .075 * tw)
    return f


def stripes(a, b, step=.25, part=.5, horiz=True, off=0.):
    def f(U, V): q = ((V if horiz else U) + off) / step % 1; e = np.clip(np.minimum(q, part - q) * step * PPU + .5, 0, 1)[..., None]; return (rgb(a) * (1 - e) + rgb(b) * e).astype('f')
    return f


def checks(a, b, step=.25):
    def f(U, V): m = np.clip(np.sin(U * np.pi / step) * np.sin(V * np.pi / step) * 30 + .5, 0, 1)[..., None]; return (rgb(a) * (1 - m) + rgb(b) * m).astype('f')
    return f


def blobs(cols, levels, scale=.35, seed=1, w=6.0, oct=2):
    """camouflage, cow spots, tie-dye: noise cut into colours"""
    def f(U, V):
        S = (int((2 + 2 * M) * PPU) + 2, int((w + 2 * M) * PPU) + 2); out = np.empty((*U.shape, 3), 'f'); out[:] = rgb(cols[0])
        for i, (c, lv) in enumerate(zip(cols[1:], levels)):
            n = noise(S, scale * PPU, seed + 7 * i, oct); x = ((U[0] + w / 2 + M) * PPU).astype(int).clip(0, S[1] - 1); y = ((V[:, 0] + M) * PPU).astype(int).clip(0, S[0] - 1); X = np.abs(U) - (w / 2 - .4); k = smooth(X / .4); q = n[np.ix_(y, x)]; r = n[np.ix_(y, (x + S[1] // 2) % S[1])]; q = q * (1 - k) + .5 * k * (q + r); m = np.clip((q - lv) * scale * PPU * .35 + .5, 0, 1)[..., None]; out = out * (1 - m) + rgb(c) * m
        return out
    return f


def fade(a, b, v0=0., v1=2.):
    def f(U, V): t = smooth((V - v0) / (v1 - v0))[..., None]; return (rgb(a) * (1 - t) + rgb(b) * t).astype('f')
    return f
