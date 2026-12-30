"""All the painting: skin and clothes, drawn as flat pictures around each block (own designs)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import splev, splprep

SKIN = dict(light=(247, 214, 184), tan=(226, 178, 138), brown=(168, 116, 82), deep=(108, 72, 54))
IVORY, NAVY, CREAM, WHITE, RED, INK, CHAR, GOLD, SHOE = (240, 229, 222), (73, 94, 112), (232, 211, 160), (246, 243, 242), (188, 30, 42), (28, 24, 28), (52, 48, 53), (214, 172, 92), (44, 32, 32)


def spline(P, n=60, closed=False):
    P = np.array(P, float); P = np.vstack([P, P[:1]]) if closed else P; tck, _ = splprep(P.T, s=0, k=min(3, len(P) - 1), per=closed); return np.array(splev(np.linspace(0, 1, n), tck)).T


class Card:
    """a picture with stud coordinates: x to the right, y up. Drawn at double size for clean edges"""
    def __init__(s, x0, y0, x1, y1, ppu, base=(0, 0, 0, 0)):
        s.x0, s.y0, s.x1, s.y1, s.k = x0, y0, x1, y1, ppu * 2; s.im = Image.new('RGBA', (int((x1 - x0) * s.k), int((y1 - y0) * s.k)), tuple(base) if len(base) == 4 else (*base, 255))
    def pt(s, P, o=(0, 0)): return [((x - s.x0) * s.k - o[0], (s.y1 - y) * s.k - o[1]) for x, y in P]
    def layer(s, fn, P, grow, blur=0, alpha=1.0, clip=None):
        """draw one stroke, only inside its own small window (fast)"""
        q = np.array(s.pt(P)); g = (grow + 3.2 * blur) * s.k + 3; lo = np.floor(q.min(0) - g).astype(int).clip(0, s.im.size); hi = np.ceil(q.max(0) + g).astype(int).clip(0, s.im.size)
        if (hi <= lo).any(): return s
        M = Image.new('L', tuple(int(v) for v in hi - lo), 0); c = fn(ImageDraw.Draw(M), lo)
        if clip is not None: K = Image.new('L', M.size, 0); ImageDraw.Draw(K).polygon(s.pt(clip, lo), fill=255); K = np.array(K, 'f') / 255
        if blur: M = M.filter(ImageFilter.GaussianBlur(blur * s.k))
        A = np.array(M, 'f') * alpha
        if clip is not None: A *= K
        L = Image.new('RGBA', M.size, (*c, 0)); L.putalpha(Image.fromarray(A.clip(0, 255).astype('uint8'))); s.im.alpha_composite(L, (int(lo[0]), int(lo[1]))); return s
    def mask(s, P): m = Image.new('L', s.im.size, 0); ImageDraw.Draw(m).polygon(s.pt(P), fill=255); return np.array(m, float) / 255
    def poly(s, P, c, blur=0, alpha=1.0, clip=None): return s.layer(lambda d, o: d.polygon(s.pt(P, o), fill=255) or c, P, 0, blur, alpha, clip)
    def line(s, P, w, c, blur=0, alpha=1.0, clip=None, taper=False):
        P = np.array(P, float); n = len(P); w2 = w * s.k / 2
        def f(d, o):
            q = s.pt(P, o)
            for i in range(n):
                r = w2 * ((np.sin(np.pi * i / (n - 1)) ** .6 * .92 + .08) if taper else 1); x, y = q[i]; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
                if i: d.line([q[i - 1], q[i]], fill=255, width=max(1, int(2 * r)))
            return c
        return s.layer(f, P, w / 2, blur, alpha, clip)
    def oval(s, x, y, a, b, c, blur=0, alpha=1.0, clip=None): return s.layer(lambda d, o: d.ellipse((*s.pt([(x - a, y + b)], o)[0], *s.pt([(x + a, y - b)], o)[0]), fill=255) or c, [(x - a, y - b), (x + a, y + b)], 0, blur, alpha, clip)
    def rect(s, x0, y0, x1, y1, c, blur=0, alpha=1.0): return s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, blur, alpha)
    def ramp(s, y0, y1, c, a0, a1, clip=None):
        """soft vertical shade"""
        h, w = s.im.size[1], s.im.size[0]; y = s.y1 - (np.arange(h) + .5) / s.k; t = np.clip((y - y0) / (y1 - y0), 0, 1); a = np.zeros((h, w, 4)); a[..., :3] = c; a[..., 3] = 255 * (a0 + (a1 - a0) * t)[:, None]
        if clip is not None: a[..., 3] *= s.mask(clip)
        s.im = Image.alpha_composite(s.im, Image.fromarray(a.astype('uint8'), 'RGBA')); return s
    def done(s): return np.array(s.im.resize((s.im.size[0] // 2, s.im.size[1] // 2), Image.LANCZOS), 'f') / 255


# ---------------------------------------------------------------- cloth helpers
class Wrap:
    """the four sides of a block in one strip: back, right side, front, left side (as seen from outside)"""
    def __init__(s, a, b, z0, z1, base, ppu=300): s.a, s.b, s.z0, s.z1 = a, b, z0, z1; s.P = 4 * (a + b); s.C = Card(0, z0, s.P, z1, ppu, base); s.off = dict(back=a, right=2 * a + b, front=3 * a + 2 * b, left=4 * a + 3 * b)
    def at(s, side, P): return [(x + s.off[side], z) for x, z in P]
    def edges(s, dark, light, w=.035):
        """hand-painted look: darker near the block edges with a thin light rim on the edge"""
        for x in (0, 2 * s.a, 2 * s.a + 2 * s.b, 4 * s.a + 2 * s.b, s.P): s.C.rect(x - w * 1.8, s.z0, x + w * 1.8, s.z1, dark, w * .9, .30); s.C.rect(x - .010, s.z0, x + .010, s.z1, light, .005, .55)
    def folds(s, seed, n, z0, z1, dark, light, L=.42, alpha=.34, slope=.5):
        g = np.random.default_rng(seed)
        for i in range(n):
            x, z = g.uniform(0, s.P), g.uniform(z0, z1); l = L * g.uniform(.45, 1); m = slope * g.choice((-1, 1)) * g.uniform(.4, 1); c = g.uniform(-.06, .06); Q = spline([(x - l / 2, z - m * l / 2), (x, z + c), (x + l / 2, z + m * l / 2)], 30)
            for o in (-s.P, 0, s.P):
                if Q[:, 0].max() + o < -.1 or Q[:, 0].min() + o > s.P + .1: continue
                s.C.line(Q + (o, -.022), .085, dark, .030, alpha * .75, taper=True); s.C.line(Q + (o, 0), .026, dark, .009, alpha, taper=True); s.C.line(Q + (o, .036), .050, light, .020, alpha * .8, taper=True)
    def done(s): return s.C.done()


def dk(c, f=.55): return tuple(int(v * f) for v in c)
def lt(c, f=.35): return tuple(int(v + (255 - v) * f) for v in c)


def tone(W, c, seed, folds=10, z0=None, z1=None, alpha=.30, slope=.45, L=.42): W.folds(seed, folds, W.z0 if z0 is None else z0, W.z1 if z1 is None else z1, dk(c, .45), lt(c, .28), L, alpha, slope)


def torso(D, kind, girl):
    T = D['torso']; a, b = T[0][1], T[0][2]; z0, z1 = D['low'], D['top']; W = Wrap(a, b, z0, z1, WHITE); C = W.C; f = lambda P: W.at('front', [(x * a, z1 + z * (z1 - z0)) for x, z in P]); bk = lambda P: W.at('back', [(x * a, z1 + z * (z1 - z0)) for x, z in P]); H = z1 - z0
    if kind == 'basic':
        c = (222, 208, 240) if girl else WHITE; C.rect(0, z0, W.P, z1, c); tone(W, c, 5 + girl, 13, alpha=.22); C.ramp(z0, z0 + H * .5, dk(c, .5), .22, 0)
        for s in ('front', 'back'): C.line(spline(W.at(s, [(-.36 * a, z1 + .02), (-.22 * a, z1 - .10 * (1.4 if s == 'front' else .7)), (0, z1 - .15 * (1.4 if s == 'front' else .7)), (.22 * a, z1 - .10 * (1.4 if s == 'front' else .7)), (.36 * a, z1 + .02)])), .050, dk(c, .80)); 
        Q = W.at('front', [(-.36 * a, z1 + .03), (-.22 * a, z1 - .13), (0, z1 - .195), (.22 * a, z1 - .13), (.36 * a, z1 + .03)]); C.poly(spline(Q), (0, 0, 0)); s = np.array(C.im); m = np.array(Card(0, z0, W.P, z1, 300).poly(spline(Q), (255, 0, 0)).im)[..., 3] > 127; s[m] = 0; C.im = Image.fromarray(s, 'RGBA')
        st = [(.075 * (1 if i % 2 == 0 else .44) * np.sin(i * np.pi / 5), .075 * (1 if i % 2 == 0 else .44) * np.cos(i * np.pi / 5)) for i in range(10)]; C.poly(W.at('front', [(x + .52 * a, y + z1 - .30 * H) for x, y in st]), (150, 118, 200) if girl else CHAR)
        C.rect(0, z0 + .16 * H, W.P, z0 + .185 * H, dk(c, .72), .004, .8); C.rect(0, z0, W.P, z0 + .125 * H, CHAR); C.rect(0, z0 + .10 * H, W.P, z0 + .135 * H, (10, 8, 12), .012, .75); W.edges(dk(c, .55), lt(c, .6)); return W.done()
    BL, TR = (IVORY, (176, 62, 66)) if girl else (NAVY, None)
    # school uniform: blazer over a cream vest (boy) or a dark pinafore (girl)
    C.rect(0, z0, W.P, z1, BL); tone(W, BL, 11 + girl, 15, alpha=.36); C.ramp(z0, z1, dk(BL, .5), .22, 0); C.line(bk([(0, -.02), (0, -1)]), .012, dk(BL, .5), .002, .8)
    inner = [(-.36, .02), (-.44, -.30), (-.40, -.55), (-.47, -1.0), (.47, -1.0), (.40, -.55), (.44, -.30), (.36, .02)]; mid = CHAR if girl else CREAM; cl = f(inner)
    C.poly([(x - W.off['front'], y) and (W.off['front'] + (x - W.off['front']) * 1.10, y) for x, y in cl], (18, 20, 28), .018, .75); C.poly(cl, mid)
    for x, l in ((-.24, .30), (.20, .36), (-.10, .24), (.30, .22), (-.32, .2)): C.line(spline(f([(x, -.50 - l * .1), (x * .8, -.50 - l * .6), (x * 1.1, -.55 - l)])), .050, dk(mid, .60), .016, .42, cl, True); C.line(spline(f([(x + .03, -.50 - l * .1), (x * .8 + .03, -.50 - l * .6), (x * 1.1 + .03, -.55 - l)])), .025, lt(mid, .4), .010, .40, cl, True)
    vee = f([(-.36, .02), (-.30, -.10), (0, -.52 if not girl else -.40), (.30, -.10), (.36, .02)]); C.poly(vee, dk(mid, .45), .012, .7, cl); C.poly(vee, WHITE); C.line(vee, .014, dk(mid, .55)); C.poly(f([(-.12, .02), (0, -.13), (.12, .02)]), (214, 206, 214), .01, .9)
    if not girl:
        tie = f([(-.055, -.105), (.055, -.105), (.115, -.40), (0, -.52), (-.115, -.40)]); C.poly(tie, dk(RED, .3), .016, .6); C.poly(tie, RED); C.poly(f([(.01, -.12), (.055, -.105), (.115, -.40), (.03, -.47)]), dk(RED, .62), .012, .75, tie); C.line(f([(-.035, -.16), (-.07, -.38)]), .016, lt(RED, .35), .006, .6, taper=True)
        for s in (1, -1): C.poly(f([(.02 * s, -.02), (.30 * s, -.08), (.23 * s, -.20), (.05 * s, -.10)]), (120, 110, 126), .012, .55); C.poly(f([(0, .02), (.33 * s, .02), (.31 * s, -.085), (.20 * s, -.165), (.03 * s, -.055)]), WHITE); C.line(f([(.31 * s, -.085), (.20 * s, -.165), (.03 * s, -.055)]), .012, (150, 138, 150))
        kn = f([(-.075, -.035), (.075, -.035), (.055, -.115), (-.055, -.115)]); C.poly(kn, dk(RED, .85)); C.line(kn + kn[:1], .010, dk(RED, .45))
    for z in ((-.60, -.70, -.80, -.90) if not girl else ()): x, y = f([(0, z)])[0]; C.oval(x, y, .034, .034, (40, 26, 22)); C.oval(x - .008, y + .010, .012, .010, (150, 120, 100))
    if not girl: C.line(f([(0, -.52), (0, -1)]), .012, dk(CREAM, .55), .002, .9); C.line(f([(-.015, -.52), (-.015, -1)]), .012, lt(CREAM, .5), .003, .6)
    else:
        for x in (-.20, .20):
            for z in (-.62, -.76): p, y = f([(x, z)])[0]; C.oval(p + .006, y - .008, .040, .040, (12, 10, 14), .008, .7); C.oval(p, y, .034, .034, GOLD); C.oval(p, y, .020, .020, dk(GOLD, .75)); C.oval(p - .010, y + .010, .010, .010, (255, 240, 200))
    for s in (1, -1):       # lapels, pockets, buttons
        lap = f([(.34 * s, .02), (.52 * s, .02), (.66 * s, -.17), (.55 * s, -.20), (.60 * s, -.25), (.42 * s, -.50), (.43 * s, -.30)]); C.poly(lap, (14, 18, 26), .020, .65); C.poly(lap, lt(BL, .12)); C.line(lap + lap[:1], .012, dk(BL, .48))
        if girl: C.line(f([(.66 * s, -.17), (.55 * s, -.20), (.60 * s, -.25), (.42 * s, -.50)]), .026, TR)
        C.line(f([(.44 * s, -.50), (.49 * s, -1)]), .012, lt(BL, .30), .004, .7); pk = f([(.60 * s, -.70), (.92 * s, -.68), (.92 * s, -.755), (.60 * s, -.775)]); C.poly(pk, (14, 18, 26), .012, .6); C.poly(pk, lt(BL, .06)); C.line(pk + pk[:1], .010, dk(BL, .5)); x, y = f([(.52 * s, -.60)])[0]; C.oval(x, y, .026, .026, dk(BL, .35) if not girl else TR)
    C.line(bk([(-.40, .0), (-.25, -.045), (.25, -.045), (.40, .0)]), .040, dk(BL, .72)); lo = z0 + (.055 if not girl else .22) * H; C.rect(0, z0, W.P, lo, CHAR if girl else (40, 36, 38)); C.rect(0, lo - .03, W.P, lo + .012, (8, 8, 12), .012, .8); W.edges(dk(BL, .45), lt(BL, .45)); return W.done()


def arm(D, kind, girl, side):
    a, b = D['arm']; z0, z1 = D['hand'], D['top']; H = z1 - z0; W = Wrap(a, b, z0, z1, (0, 0, 0, 0)); C = W.C; seed = 31 + 2 * girl + side
    if kind == 'basic':
        c = (222, 208, 240) if girl else WHITE; z = z1 - .40 * H; C.rect(0, z - .06, W.P, z, (90, 40, 34), .030, .34); C.rect(0, z, W.P, z1, c); W.folds(seed, 7, z + .1, z1, dk(c, .5), lt(c, .3), .36, .24, .5); C.rect(0, z + .045, W.P, z + .058, dk(c, .62), .002, .8); C.rect(0, z, W.P, z + .012, dk(c, .6), .004, .9)
    else:
        z = z0 + (.165 if not girl else .20) * H; c = IVORY if girl else NAVY; C.rect(0, z - .10, W.P, z, (90, 40, 34), .026, .30); C.rect(0, z - .055, W.P, z + .02, WHITE); C.rect(0, z, W.P, z1, c); W.folds(seed, 13, z + .1, z1, dk(c, .42), lt(c, .28), .46, .36, .55); C.ramp(z0, z1, dk(c, .5), .28, 0, [(0, z), (W.P, z), (W.P, z1), (0, z1)]); C.rect(0, z, W.P, z + .014, dk(c, .45), .003, .9)
        if girl: C.rect(0, z + .155, W.P, z + .180, (176, 62, 66))
        side_x = W.off['left' if side == 0 else 'right']; [C.oval(side_x + b * .55, z + .10 + i * .085, .022, .022, GOLD if girl else dk(c, .35)) for i in range(2 if not girl else 0)]
    x = W.off['front']
    for s in ('front', 'back'):     # four finger lines near the bottom edge
        for q in (-.5, 0, .5): C.line(W.at(s, [(q * a, z0), (q * a, z0 + .055 * H)]), .012, (150, 84, 66), .004, .42, taper=True)
    if kind != 'basic': C.im = Image.alpha_composite(C.im, edge_layer(W, z))
    else: C.im = Image.alpha_composite(C.im, edge_layer(W, z1 - .40 * H))
    return W.done()


def edge_layer(W, zc):
    """edge shading only on cloth (above zc)"""
    K = Wrap(W.a, W.b, W.z0, W.z1, (0, 0, 0, 0)); K.edges((20, 22, 32), (255, 255, 255)); a = np.array(K.C.im, float); h = a.shape[0]; y = W.z1 - (np.arange(h) + .5) / K.C.k; a[y < zc, :, 3] *= .35; a[..., 3] *= .75; return Image.fromarray(a.astype('uint8'), 'RGBA')


def leg(D, kind, girl, side):
    a, b = D['leg']; z0, z1 = D['floor'], D['low']; H = z1 - z0; W = Wrap(a, b, z0, z1, (0, 0, 0, 0)); C = W.C; seed = 51 + 2 * girl + side
    if kind == 'basic': c = CHAR; z = z1 - (.42 if girl else .50) * H; C.rect(0, z - .07, W.P, z, (90, 40, 34), .034, .36); C.rect(0, z, W.P, z1, c); W.folds(seed, 7, z + .1, z1, dk(c, .3), lt(c, .16), .40, .34, .5); C.rect(0, z + .045, W.P, z + .058, lt(c, .3), .002, .7); zc = z
    elif girl:
        z = D['sock'] - .01; c = WHITE; C.rect(0, z, W.P, z + .07, (90, 40, 34), .030, .30); C.rect(0, z0, W.P, z, c); W.folds(seed, 8, z0 + .35, z, (150, 140, 170), (255, 255, 255), .34, .30, .35); C.ramp(z0, z, (150, 140, 175), .34, 0, [(0, z0), (W.P, z0), (W.P, z), (0, z)]); zc = z0
        top = z0 + .15 * H; X = np.linspace(0, W.P, 200); fx = lambda x: top - .075 * np.exp(-((x - W.off['front']) / (a * .62)) ** 4) + 0 * x; C.poly([(0, z0)] + [(x, fx(x)) for x in X] + [(W.P, z0)], (30, 26, 30)); C.line([(x, fx(x)) for x in X], .012, (96, 88, 96)); C.rect(0, z0, W.P, z0 + .045, (14, 12, 14)); C.line(W.at('front', [(-.62 * a, z0 + .145), (.62 * a, z0 + .145)]), .034, (30, 26, 30)); C.oval(W.off['front'], z0 + .145, .026, .026, GOLD)
        for s in ('front',): C.line(spline(W.at(s, [(-.5 * a, z0 + .085), (0, z0 + .10), (.5 * a, z0 + .085)])), .022, (120, 112, 122), .010, .6, taper=True)
    else:
        c = (41, 37, 40); C.rect(0, z0, W.P, z1, c); W.folds(seed, 15, z0 + .3, z1, (8, 6, 10), (72, 66, 72), .52, .42, .7); C.line(W.at('front', [(.10 * a, z1), (.06 * a, z0 + .16 * H)]), .016, (84, 76, 82), .010, .45); C.line(W.at('back', [(0, z1), (0, z0 + .16 * H)]), .014, (14, 12, 16), .004, .8); zc = z0
        t = z0 + .125 * H; C.rect(0, t, W.P, t + .05, (4, 4, 8), .020, .8); C.rect(0, z0, W.P, t, (66, 42, 36)); C.ramp(z0, t, (24, 14, 14), .75, 0, [(0, z0), (W.P, z0), (W.P, t), (0, t)]); C.rect(0, z0, W.P, z0 + .055, (22, 16, 18)); C.line(spline(W.at('front', [(-.6 * a, z0 + .15), (0, z0 + .175), (.6 * a, z0 + .15)])), .030, (150, 104, 84), .014, .55, taper=True)
    C.im = Image.alpha_composite(C.im, edge_layer(W, zc)); return W.done()


def sample(img, x0, y0, x1, y1, X, Y):
    """bilinear read of a picture at stud coordinates"""
    h, w = img.shape[:2]; u = np.clip((X - x0) / (x1 - x0) * w - .5, 0, w - 1.001); v = np.clip((y1 - Y) / (y1 - y0) * h - .5, 0, h - 1.001); i, j = u.astype(int), v.astype(int); fu, fv = (u - i)[..., None], (v - j)[..., None]
    p = img.copy() if img.dtype != np.float32 else img; A, B_, C_, D_ = [np.concatenate([q[..., :3] * q[..., 3:], q[..., 3:]], -1) for q in (p[j, i], p[j, i + 1], p[j + 1, i], p[j + 1, i + 1])]; o = (A * (1 - fu) + B_ * fu) * (1 - fv) + (C_ * (1 - fu) + D_ * fu) * fv; al = o[..., 3:]; return np.concatenate([np.where(al > 1e-4, o[..., :3] / np.maximum(al, 1e-4), 0), al], -1)


def wrap_u(X, Y, N, a, b, cx):
    """position around a block -> x in its strip picture"""
    x, y = np.clip((X - cx) / a, -1, 1) * a, np.clip(Y / b, -1, 1) * b; nx, ny = np.abs(N[:, 0]), np.abs(N[:, 1]); fb = ny / 1.0 >= nx; near = np.abs(N[:, 2]) > .9; fb = np.where(near, np.abs(Y) / b >= np.abs(X - cx) / a, fb); front = (N[:, 1] < 0) if not np.any(near) else np.where(near, Y < 0, N[:, 1] < 0); right = np.where(near, X < cx, N[:, 0] < 0)
    return np.where(fb, np.where(front, 3 * a + 2 * b + x, a - x), np.where(right, 2 * a + b - y, 4 * a + 3 * b + y))
