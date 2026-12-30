"""All textures for the Blender buildings, painted with code. Every texture repeats without a seam.
usage: python tex.py [name ...]"""
import os, sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import nob; D = nob.CACHE + '/textures'
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(n, beta, seed, ax=1.0, ay=1.0):
    """repeating cloud noise, -1..1; ax/ay stretch it"""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(f * ax, f * ay); q = np.sqrt(X * X + Y * Y); q[0, 0] = 1; a = q ** (-beta / 2); a[0, 0] = 0; z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * a).real; return np.clip(z / (z.std() * 2.6), -1, 1)
def normal(h, k):
    """height map to normal map (OpenGL style, like Roblox wants)"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); return np.stack([-dx / l, -dy / l, 1 / l], -1) * .5 + .5
def cavity(h, s=5, k=3.0): return np.clip((h - gaussian_filter(h, s, mode='wrap')) * k, -1, 1)
def save(name, col, h=None, nk=8, rough=.7, metal=None, size=None):
    col = np.clip(col, 0, 1); P = lambda a, n, q=93: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).convert('RGB').save(f'{D}/{name}_{n}.jpg', quality=q, subsampling=0)
    im = Image.fromarray((col * 255 + .5).astype('uint8')); im = im.resize((size, size), Image.LANCZOS) if size else im; im.save(f'{D}/{name}_color.jpg', quality=93, subsampling=0)
    if h is not None: P(normal(h, nk), 'normal', 95)
    r = np.broadcast_to(np.asarray(rough, float), col.shape[:2])[::4, ::4]; P(np.repeat(r[..., None], 3, 2), 'rough')
    if metal is not None: P(np.repeat(metal[::4, ::4, None], 3, 2), 'metal')
N = 1024; J, I = np.meshgrid(np.arange(N) + .5, np.arange(N) + .5)      # J to the right, I down
def bricks(cols, rows, gap, bond=.5, seed=0, wob=1.2, rad=5):
    """brick pattern: id per pixel, distance to the brick edge in pixels, position inside the brick"""
    w, hh = N / cols, N / rows; wx = noise(N, 2.2, seed + 1) * wob; wy = noise(N, 2.2, seed + 2) * wob; Y = (I + wy) % N; r = (Y // hh).astype(int) % rows; X = (J + wx + (r % 2) * bond * w) % N; c = (X // w).astype(int) % cols; u, v = X % w, Y % hh; q = np.random.default_rng(seed); jit = q.uniform(-1, 1, (4, rows, cols)); a = np.minimum(u, w - u) - gap - jit[0, r, c] * 1.2; b = np.minimum(v, hh - v) - gap - jit[1, r, c] * .7
    d = np.where((a < rad) & (b < rad), rad - np.hypot(np.clip(rad - a, 0, None), np.clip(rad - b, 0, None)), np.minimum(a, b)); return r, c, d, u / w, v / hh, jit
def brick(name, C, mortar, seed=1, cols=8, rows=20):
    r, c, d, u, v, jit = bricks(cols, rows, 3.0, .5, seed); q = np.random.default_rng(seed + 9); pick = q.integers(0, len(C), (rows, cols)); base = np.array([hx(x) for x in C])[pick[r, c]]; tone = q.uniform(.86, 1.13, (rows, cols))[r, c]; f, g = noise(N, 1.6, seed + 3), noise(N, 2.6, seed + 4); m = ss(-1.2, 1.6, d); body = ss(0, 8, d)
    h = m * (.72 + .22 * body + .10 * jit[2, r, c] + .05 * (u - .5) * jit[3, r, c]) + .07 * f * m + .05 * f; chip = (noise(N, 1.9, seed + 5) > .60) & (d < 9); h = np.where(chip, h * .72, h); col = base * (tone * (1 + .10 * f + .10 * g))[..., None]; col *= (.80 + .20 * ss(0, 7, d))[..., None]; col = col * (1 + .16 * (cavity(h, 4) * m))[..., None]; col += (.045 * ss(.0, .25, v) * ss(.5, .2, v) * m)[..., None]
    mo = hx(mortar) * (1 + .12 * f + .08 * g)[..., None] * (.72 + .28 * ss(-6, 0, -d * 0 + np.minimum(0, d) * 1.0 + 0))[..., None]; col = mo * (1 - m[..., None]) + col * m[..., None]; save(name, col, gaussian_filter(h, .7, mode='wrap'), 9, .86 - .10 * m + .05 * f)
def plaster(name, C, seed=3):
    a, b = noise(N, 2.4, seed), noise(N, 1.4, seed + 1); s = noise(N, 1.9, seed + 2, 1, 3.4) * .5 + noise(N, 1.9, seed + 3, 3.4, 1) * .5; h = .45 * s + .20 * b + .35 * a; base = hx(C); col = base * (1 + .045 * a + .035 * s + .018 * b)[..., None]; warm = np.array([1.0, .985, .955]); col = col * (1 - (.5 + .5 * a)[..., None] * (1 - warm)); save(name, col, gaussian_filter(h, 1.0, mode='wrap'), 2.2, .88 + .05 * b, size=512)
def glazed(name, C, grout, n=10, seed=5):
    w = N / n; r, c = (I // w).astype(int), (J // w).astype(int); u, v = I % w, J % w; a, b = np.minimum(u, w - u) - 2.6, np.minimum(v, w - v) - 2.6; rad = 6; d = np.where((a < rad) & (b < rad), rad - np.hypot(np.clip(rad - a, 0, None), np.clip(rad - b, 0, None)), np.minimum(a, b)); q = np.random.default_rng(seed); K = np.array([hx(x) for x in C]); pick = K[q.integers(0, len(C), (n, n))][r, c] * q.uniform(.94, 1.05, (n, n))[r, c][..., None]; m = ss(-1, 1.5, d); f = noise(N, 2.2, seed); tx, ty = q.uniform(-1, 1, (2, n, n))
    h = m * (.6 + .4 * ss(0, 9, d)) + .10 * (tx[r, c] * (u / w - .5) + ty[r, c] * (v / w - .5)) * m + .03 * f; col = pick * (1 + .05 * f + .06 * (1 - u / w) - .03)[..., None] * (.90 + .10 * ss(0, 8, d))[..., None]; g = hx(grout) * (1 + .08 * noise(N, 1.2, seed + 1))[..., None]; save(name, g * (1 - m[..., None]) + col * m[..., None], h, 9, .80 - .62 * m + .04 * f)
def grain(seed, knots=5):
    """wood grain running to the right"""
    q = np.random.default_rng(seed); warp = gaussian_filter(noise(N, 3.6, seed, .5, 1), 9, mode='wrap') * 34; Y = I + warp
    for _ in range(knots):
        x, y, s, a = q.uniform(0, N), q.uniform(0, N), q.uniform(14, 30), q.uniform(18, 34) * q.choice((-1, 1)); dx = (J - x + N / 2) % N - N / 2; dy = (I - y + N / 2) % N - N / 2; Y = Y + a * np.exp(-(dx / (s * 3.4)) ** 2 - (dy / s) ** 2) * np.tanh(dy / (s * .4))
    n = 30; line = .5 + .5 * np.sin(2 * np.pi * n * Y / N + 2.6 * gaussian_filter(noise(N, 3.0, seed + 1, .16, 1), (4, 20), mode='wrap')); fine = noise(N, 1.5, seed + 2, .05, 1); big = noise(N, 2.6, seed + 3, .3, 1); return line ** 2.2, fine, big
def wood(name, light, dark, seed=7, rough=.55):
    l, f, b = grain(seed); t = np.clip(.30 * l + .34 * (f * .5 + .5) + .36 * (b * .5 + .5), 0, 1)[..., None]; col = hx(light) * (1 - t) + hx(dark) * t; col *= (1 + .05 * f)[..., None]; h = -.55 * l - .35 * (f * .5 + .5); save(name, col, gaussian_filter(h, .8, mode='wrap'), 2.6, rough + .12 * t[..., 0] + .04 * f)
def planks(name, light, dark, n=8, seed=11, rough=.5, gap=2.2):
    w = N / n; q = np.random.default_rng(seed); r = (I // w).astype(int); sh = q.integers(0, N, n); l, f, b = grain(seed, 9); X = (J + sh[r]).astype(int) % N; Y = ((I + q.integers(0, N, n)[r]).astype(int)) % N; l, f, b = l[Y, X], f[Y, X], b[Y, X]; cut = (J - q.uniform(0, N, n)[r]) % (N / 1); e = np.minimum(np.minimum(I % w, w - I % w), np.minimum(cut, N - cut)) - gap; m = ss(-1, 1.4, e); tone = q.uniform(.80, 1.14, n)[r]; t = np.clip(.28 * l + .34 * (f * .5 + .5) + .38 * (b * .5 + .5), 0, 1)[..., None]
    col = (hx(light) * (1 - t) + hx(dark) * t) * tone[..., None] * (.80 + .20 * ss(0, 6, e))[..., None]; col = hx(dark) * .32 * (1 - m[..., None]) + col * m[..., None]; h = m * (.8 + .2 * ss(0, 6, e)) - .10 * l - .06 * f; save(name, col, gaussian_filter(h, .8, mode='wrap'), 8, .92 - (.92 - rough) * m + .08 * t[..., 0])
def slabs(name, C, joint, n=2, seed=13, rough=.34):
    """big pavement stones like in the video"""
    w = N / n; r, c = (I // w).astype(int), (J // w).astype(int); u, v = I % w, J % w; e = np.minimum(np.minimum(u, w - u), np.minimum(v, w - v)) - 3; q = np.random.default_rng(seed); m = ss(-1, 2, e); f, g = noise(N, 1.3, seed), noise(N, 2.5, seed + 1); col = hx(C) * q.uniform(.93, 1.06, (n, n))[r, c][..., None] * (1 + .05 * f + .09 * g)[..., None] * (.88 + .12 * ss(0, 14, e))[..., None]; sp = noise(N, .4, seed + 2); col *= (1 - .10 * (sp > .62) + .06 * (sp < -.62))[..., None]; h = gaussian_filter(m * (.7 + .3 * ss(0, 12, e)), .8, mode='wrap') + .022 * gaussian_filter(f, 1.5, mode='wrap') + .08 * g; save(name, hx(joint) * (1 + .1 * f)[..., None] * (1 - m[..., None]) + col * m[..., None], h, 7, .85 - (.85 - rough) * m + .14 * g + .05 * f)
def stone(name, C, seed=17, rough=.82):
    f, g, s = noise(N, 1.5, seed), noise(N, 2.6, seed + 1), noise(N, .5, seed + 2); pit = (noise(N, 1.5, seed + 3) > .72) * 1.0; pit = gaussian_filter(pit, 1.2, mode='wrap'); col = hx(C) * (1 + .06 * f + .07 * g + .035 * s - .16 * pit)[..., None]; save(name, col, gaussian_filter(.4 * f + .3 * g - .7 * pit, 1.3, mode='wrap'), 1.7, rough + .06 * f, size=512)
def ashlar(name, C, joint, seed=19, cols=4, rows=8):
    r, c, d, u, v, jit = bricks(cols, rows, 4.0, .5, seed, 2.4, 10); q = np.random.default_rng(seed); f, g = noise(N, 1.5, seed + 3), noise(N, 2.4, seed + 4); m = ss(-1.5, 2.5, d); K = np.array([hx(x) for x in C])[q.integers(0, len(C), (rows, cols))][r, c]; h = m * (.55 + .30 * ss(0, 22, d) + .15 * jit[2, r, c]) + .16 * g * m + .08 * f; col = K * (q.uniform(.88, 1.10, (rows, cols))[r, c] * (1 + .10 * f + .12 * g))[..., None] * (.80 + .20 * ss(0, 14, d))[..., None]; save(name, hx(joint) * (1 + .1 * f)[..., None] * (1 - m[..., None]) + col * m[..., None], gaussian_filter(h, .9, mode='wrap'), 9, .84 + .05 * f)


def cobble(name, C, joint, k=9, seed=71, rough=.8):
    """round stones, big and small, no seam"""
    q = np.random.default_rng(seed); g = np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2); p = (g + .5 + q.uniform(-.34, .34, g.shape) + ((g[:, 1:] % 2) * [[.5, 0]])) % k / k * N; wx, wy = noise(N, 2.4, seed + 1) * 7, noise(N, 2.4, seed + 2) * 7; d1 = np.full((N, N), 1e9); d2 = d1.copy(); idn = np.zeros((N, N), int)
    for i, (x, y) in enumerate(p):
        dx = (J + wx - x + N / 2) % N - N / 2; dy = (I + wy - y + N / 2) % N - N / 2; d = np.hypot(dx * .88, dy * 1.1); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idn = np.where(m, i, idn); d1 = np.where(m, d, d1)
    e = (d2 - d1) / 2 - 4; m = ss(-1, 3, e); f, h_ = noise(N, 1.5, seed + 3), noise(N, 2.5, seed + 4); dome = ss(0, 34, e); K = np.array([hx(x) for x in C])[q.integers(0, len(C), len(p))][idn]; col = K * (q.uniform(.86, 1.12, len(p))[idn] * (1 + .10 * f + .10 * h_))[..., None] * (.70 + .30 * dome)[..., None]; h = m * (.35 + .65 * dome) + .06 * f * m; save(name, hx(joint) * (1 + .12 * f)[..., None] * (1 - m[..., None]) + col * m[..., None], gaussian_filter(h, 1.0, mode='wrap'), 11, rough + .05 * f)
def thatch(name, light, dark, seed=81, rows=4):
    """straw roof: long thin stalks in layers"""
    f = noise(N, 1.0, seed, .035, 1); g = noise(N, 1.6, seed + 1, .08, 1); b = noise(N, 2.4, seed + 2); w = N / rows; ed = gaussian_filter(np.repeat(np.random.default_rng(seed).normal(size=(1, N)), N, 0), (0, 3), mode='wrap') * 26; v = ((I + ed) % w) / w; t = np.clip(.5 + .42 * f + .22 * g + .10 * b, 0, 1)[..., None]; sh = .62 + .38 * ss(0, .30, v); col = (hx(dark) * (1 - t) + hx(light) * t) * sh[..., None] * (1 + .08 * b)[..., None]; h = .5 * v + .42 * f + .2 * g; save(name, col, gaussian_filter(h, .6, mode='wrap'), 5, .92)
def cookie(name, C, dots, seed=91):
    """biscuit with small holes and crumbs"""
    f, g, s = noise(N, 1.4, seed), noise(N, 2.6, seed + 1), noise(N, .4, seed + 2); n = 8; w = N / n; dx, dy = J % w - w / 2, I % w - w / 2; r = np.hypot(dx, dy); hole = 1 - ss(7, 12, r); e = np.minimum(J % (w * 4), w * 4 - J % (w * 4)); e = np.minimum(e, np.minimum(I % (w * 4), w * 4 - I % (w * 4))); gap = 1 - ss(3, 8, e); col = hx(C) * (1 + .10 * g + .06 * f + .05 * s)[..., None]; k = np.maximum(hole, gap)[..., None]; col = col * (1 - .55 * k) + hx(dots) * .25 * k; h = .25 * f + .3 * g - 1.0 * hole - 1.0 * gap; save(name, col, gaussian_filter(h, 1.4, mode='wrap'), 5, .84)
def chocobar(name, C, n=4, seed=95):
    w = N / n; u, v = J % w, I % w; e = np.minimum(np.minimum(u, w - u), np.minimum(v, w - v)); f, g = noise(N, 2.2, seed), noise(N, 1.4, seed + 1); h = ss(2, 40, e); inn = ss(52, 60, e) * .18; col = hx(C) * (.62 + .38 * ss(2, 34, e) + .05 * f)[..., None]; save(name, col, gaussian_filter(h - inn + .02 * g, 1.2, mode='wrap'), 16, .34 + .06 * f)
def checker(name, a, b, n=8, seed=97):
    w = N / n; r, c = (I // w).astype(int), (J // w).astype(int); e = np.minimum(np.minimum(I % w, w - I % w), np.minimum(J % w, w - J % w)); f = noise(N, 2.2, seed); col = np.where(((r + c) % 2 == 0)[..., None], hx(a), hx(b)) * (1 + .04 * f)[..., None]; m = ss(0, 3, e); save(name, col * (.75 + .25 * m)[..., None], m, 3, .22 + .05 * f)
def stripes(name, a, b, n=4, seed=99): w = N / n; m = ss(-1.5, 1.5, (J % w) - w / 2) * ss(-1.5, 1.5, w - J % w); f = noise(N, 2.2, seed); col = hx(a) * (1 - m[..., None]) + hx(b) * m[..., None]; save(name, col * (1 + .04 * f)[..., None], .1 * f, 1, .35)
def panels(name, C, nx=2, ny=2, seed=101, rough=.4):
    """big metal or concrete plates with thin joints and screws"""
    w, h_ = N / nx, N / ny; u, v = J % w, I % h_; e = np.minimum(np.minimum(u, w - u), np.minimum(v, h_ - v)); f, g = noise(N, 2.4, seed), noise(N, 1.5, seed + 1, .1, 1); m = ss(2, 7, e); q = np.random.default_rng(seed); t = q.uniform(.95, 1.04, (ny, nx))[(I // h_).astype(int), (J // w).astype(int)]; col = hx(C) * (t * (1 + .04 * f + .015 * g))[..., None] * (.62 + .38 * m)[..., None]; sc = np.hypot(np.minimum(u, w - u) - 34, np.minimum(v, h_ - v) - 34); s = 1 - ss(8, 11, sc); col *= (1 - .18 * s)[..., None]; save(name, col, m + .4 * s + .02 * f, 5, rough + .05 * f)

# ---- palette: 16 x 16 small painted squares, used by everything that has one plain colour
PAINT = dict(white='#f3f0ea', snow='#f7faff', cream='#f3e4c4', ivory='#ece3d2', sand='#dcc59a', tan='#c49a6c', honey='#d08a3e', brown='#7b4d30', walnut='#5a3524', cocoa='#3e261d', red='#c8322d', crimson='#9d2430', tomato='#e0523a', orange='#ee7a22', amber='#f2a93b', yellow='#f5cb4a', lemon='#f8e27c', mint='#a9d8bd', green='#3f8a55', dgreen='#24573f', teal='#2f7f80', sky='#8fc6e6', blue='#3f7fc0', dblue='#27547f', navy='#1d3352', ink='#22242c', black='#121318', grey='#8e9198', lgrey='#c6c8cc', dgrey='#54575f', slate='#434b5a', pink='#f3a6bf', rose='#e2668f', blush='#f8d3dc', lilac='#c3aede', violet='#7d5bb0', peach='#f5bd96', gold='#d9a441', skinb='#e8c49a', lime='#a4c95a', aqua='#79cfc8', wine='#6d2333', plum='#4d3057', steelb='#6f8fa8', candy='#ff7fb0', royal='#3a49b5', purple='#6a35a8', bone='#e9dfc8', iceb='#bfe8fb', hotred='#e02424', sun='#ffd21f', mud='#5b4a3a')
METAL = dict(steel=('#b9bec6', .32), iron=('#33363d', .48), brass=('#d6a544', .28), copper=('#c4733f', .32), chrome=('#e4e8ee', .12), verdigris=('#6fae9c', .55), rust=('#8a4a2c', .8), gold=('#f2c04c', .22), dark=('#2a2c33', .38))
ROOF = dict(kawara=['#39435a', '#323c52', '#414c64', '#2d364a', '#465069', '#363f55', '#3c475f', '#303a50'], clay=['#b5553a', '#a84c34', '#c26144', '#9c4530', '#bc5c40', '#ad5038', '#c86a4a', '#a2472f'], slate=['#565d68', '#4c535e', '#616874', '#474e59', '#5b626e', '#515863', '#666d79', '#4a515c'], bark=['#6b4a38', '#5f4131', '#775441', '#573b2c', '#705040', '#644636', '#7c5944', '#5b3e2f'], rosy=['#d9799a', '#cd6c8e', '#e287a6', '#c66486', '#dd7f9f', '#d17294', '#e78fad', '#ca688a'], moss=['#5d7a62', '#527058', '#68866d', '#4a664f', '#627f67', '#577459', '#6e8c73', '#4e6b54'], purple=['#5b3f86', '#50367a', '#674a93', '#483070', '#61458d', '#553b80', '#6e519b', '#4c3375'], straw=['#c9a45c', '#bd9750', '#d4b06a', '#b18c46', '#cda962', '#c19b55', '#dab873', '#b6914b'], red=['#b8322e', '#a92b28', '#c53d37', '#9c2623', '#bd3733', '#b02f2c', '#cc4540', '#a42927'], ice=['#a9d9ef', '#9bcfe9', '#b9e3f5', '#8dc4e2', '#b1def2', '#a2d4ec', '#c5eaf8', '#94c9e5'], navy=['#2c4470', '#263c65', '#334d7b', '#21355b', '#304874', '#29406a', '#395584', '#243960'], teal=['#3d7480', '#356a76', '#467e8a', '#2f626d', '#417984', '#396f7a', '#4b8490', '#326570'])
LEAF = dict(leaf=('#2f5f2c', '#7fb04e'), dleaf=('#1f4a2c', '#4f8a48'), sakura=('#f58db6', '#ffd9e8'), sakura2=('#ee6fa2', '#ffb9d3'), autumn=('#c25a1e', '#f0a83c'), petalr=('#b3202c', '#f0616a'), petaly=('#e89a1e', '#fbe07a'), petalw=('#e4dfe8', '#ffffff'), petalp=('#c65b95', '#f7b4d4'), petalv=('#6a4aa8', '#bfa2ea'), crust=('#a8602a', '#edbd72'), crust2=('#8a4a20', '#d99a50'), choco=('#4a2a1c', '#7a4a30'), icing=('#f08fb0', '#ffd6e2'), grassy=('#4d7f34', '#a6cc5e'), flame=('#ff6a1a', '#ffd84a'))
CELL = {}
for _n in PAINT: CELL['paint:' + _n] = len(CELL)
for _n in METAL: CELL['metal:' + _n] = len(CELL)
for _n in LEAF: CELL['leaf:' + _n] = len(CELL)
for _n in ROOF:
    for _i in range(8): CELL[f'roof:{_n}:{_i}'] = len(CELL)
for _n in PAINT: CELL['cloth:' + _n] = len(CELL)
assert len(CELL) <= 256, len(CELL)
def palette():
    n, q = 2048, 128; C = np.full((n, n, 3), .5); R = np.full((n, n), .7); M = np.zeros((n, n)); H = np.zeros((n, n)); y, x = np.mgrid[0:q, 0:q] / q
    for key, i in CELL.items():
        k, name, *v = key.split(':'); r, c = i // 16 * q, i % 16 * q; f, g, e = noise(q, 2.0, i * 3 + 1), noise(q, 1.2, i * 3 + 2, 1, .25), noise(q, .6, i * 3 + 3); m = 0
        if k == 'paint': col = hx(PAINT[name]) * (1 + .030 * f + .022 * g)[..., None]; ro = .58 + .06 * f; h = .10 * g + .05 * f
        elif k == 'metal': col = hx(METAL[name][0]) * (1 + .05 * f + .04 * g)[..., None]; ro = METAL[name][1] + .08 * f; m = 0 if name in ('verdigris', 'rust') else 1; h = .05 * f
        elif k == 'cloth': w = np.sin(x * q * np.pi / 2) * np.sin(y * q * np.pi / 2); col = hx(PAINT[name]) * (1 + .04 * f + .035 * w)[..., None]; ro = .92; h = .22 * w
        elif k == 'leaf': a, b = map(hx, LEAF[name]); t = np.clip(1 - y + .10 * f, 0, 1)[..., None]; col = (a * (1 - t) + b * t) * (1 + .04 * e)[..., None]; col *= (1 - .10 * np.exp(-((x - .5) / .035) ** 2) * (name in ('leaf', 'dleaf', 'grassy')))[..., None]; ro = .72; h = .05 * f
        else: col = hx(ROOF[name][int(v[0])]) * (1 + .10 * f + .05 * e)[..., None] * (.80 + .26 * ss(0, .8, y))[..., None]; ro = (.42 if name in ('kawara', 'clay', 'teal') else .78) + .12 * f; h = .25 * f + .08 * e
        C[r:r + q, c:c + q] = col; R[r:r + q, c:c + q] = ro; M[r:r + q, c:c + q] = m; H[r:r + q, c:c + q] = h
    save('palette', C, None, rough=R, metal=M)
PLASTER = dict(cream='#f1e3cb', white='#f2f0eb', peach='#f0cdb4', pink='#f3cfd8', mint='#cfe3d6', sky='#c9dcea', lemon='#f3e5b4', grey='#c9cbd0', lilac='#d9cfe6', dark='#5b6069', room='#eadfce', concrete='#b4b7ba', night='#39334a', sand='#dfc190', rust='#b86b4c', ice='#cfeaf7')
BRICK = dict(red=(['#a8503a', '#b85f45', '#98452f', '#c06c50', '#8d3f2d'], '#c9bcae'), grey=(['#7d828b', '#8b9099', '#6d727b', '#979ca4', '#747983'], '#c3c5c8'), tan=(['#cf9f76', '#c49169', '#dbb088', '#ba875f', '#d3a67f'], '#e2d5c3'), brown=(['#8a5a42', '#7b4d38', '#986750', '#6f4431', '#8f6049'], '#b9a998'), white=(['#e6e1d8', '#eeeae2', '#dcd6cc', '#f1eee7', '#e0dad0'], '#cfc9be'), rose=(['#cf8576', '#d99385', '#c17767', '#e0a193', '#c98071'], '#eaded4'))
ALL = {**{'plaster_' + k: (lambda k=k, i=i: plaster('plaster_' + k, PLASTER[k], 31 + i)) for i, k in enumerate(PLASTER)}, **{'brick_' + k: (lambda k=k, i=i: brick('brick_' + k, *BRICK[k], seed=60 + 20 * i)) for i, k in enumerate(BRICK)},
    'tile_blue': lambda: glazed('tile_blue', ['#a9cbd9', '#b9d6df', '#d8e3dc', '#c6dce0', '#9cc2d4'], '#e9e6dc'), 'tile_green': lambda: glazed('tile_green', ['#2f7a5c', '#38866a', '#296e52', '#439277'], '#c9d4c6', 10, 6), 'tile_cream': lambda: glazed('tile_cream', ['#efe2c4', '#f4ead2', '#e8d8b6'], '#cdbf9f', 10, 8),
    'wood_honey': lambda: wood('wood_honey', '#dba055', '#a9672c', 7), 'wood_oak': lambda: wood('wood_oak', '#c99a68', '#8f6238', 8), 'wood_walnut': lambda: wood('wood_walnut', '#7d4b30', '#432417', 9, .48), 'wood_red': lambda: wood('wood_red', '#a5402f', '#69231c', 10, .5), 'wood_dark': lambda: wood('wood_dark', '#553629', '#2c1b16', 12, .5),
    'planks_oak': lambda: planks('planks_oak', '#c8925c', '#8a5a34'), 'planks_dark': lambda: planks('planks_dark', '#6a4431', '#38221a', 8, 14), 'planks_honey': lambda: planks('planks_honey', '#dca65f', '#ab6f35', 8, 15),
    'pavement': lambda: slabs('pavement', '#b9aeb0', '#7f7579'), 'stone': lambda: stone('stone', '#c9c4bc'), 'stone_dark': lambda: stone('stone_dark', '#7f8088', 23), 'stone_white': lambda: stone('stone_white', '#ebe7de', 27, .74), 'ashlar': lambda: ashlar('ashlar', ['#9a958e', '#a8a29a', '#8c8781', '#b3ada4'], '#6b665f'), 'ashlar_sand': lambda: ashlar('ashlar_sand', ['#d9bb86', '#e2c695', '#cfae78', '#e8d0a4'], '#a98756', 20), 'ashlar_dark': lambda: ashlar('ashlar_dark', ['#5d6069', '#686c76', '#53565f', '#737781'], '#35373f', 21), 'ashlar_light': lambda: ashlar('ashlar_light', ['#cfcac0', '#dad5cb', '#c3beb4', '#e2ded5'], '#8f8a80', 22), 'ashlar_ice': lambda: ashlar('ashlar_ice', ['#b9e0f4', '#cfebf8', '#a5d3ec', '#def3fb'], '#7db8d8', 23),
    'cobble': lambda: cobble('cobble', ['#8d8a86', '#a19d97', '#7b7976', '#b0aba3', '#96908a'], '#55514c'), 'cobble_dark': lambda: cobble('cobble_dark', ['#54565f', '#62656f', '#484a53', '#6d707b'], '#2a2b31', 9, 72), 'thatch': lambda: thatch('thatch', '#e3bf72', '#8a6430'), 'cookie': lambda: cookie('cookie', '#c98d4e', '#8a5426'), 'choco': lambda: chocobar('choco', '#6b3f28'), 'checker_red': lambda: checker('checker_red', '#d8342e', '#f6f1e8'), 'checker_black': lambda: checker('checker_black', '#24262d', '#f2f1ee'), 'asphalt': lambda: stone('asphalt', '#4d5058', 29, .9), 'panels_white': lambda: panels('panels_white', '#e6e9ec'), 'panels_blue': lambda: panels('panels_blue', '#48698f', 2, 2, 103), 'panels_dark': lambda: panels('panels_dark', '#3a3e48', 2, 2, 105),
    'wood_grey': lambda: wood('wood_grey', '#958d86', '#5b5450', 13, .8), 'wood_black': lambda: wood('wood_black', '#3a3132', '#1a1517', 14, .55), 'wood_white': lambda: wood('wood_white', '#f1ece2', '#d9d0c0', 15, .6), 'wood_bark': lambda: wood('wood_bark', '#7a5a40', '#3d2a1e', 16, .9), 'planks_grey': lambda: planks('planks_grey', '#8c857f', '#4f494a', 8, 16, .8), 'planks_red': lambda: planks('planks_red', '#b5443a', '#74241f', 8, 17, .7), 'planks_black': lambda: planks('planks_black', '#43383a', '#1e181a', 8, 18), 'palette': palette}
def need(n):
    """paints a texture the first time it is used, then keeps it"""
    if os.path.exists(f'{D}/{n}_rough.jpg'): return
    if n not in ALL:
        import tex_map
        if n not in tex_map.MAPT: raise KeyError(f'there is no material "{n}". Materials: ' + ' '.join(sorted(ALL) + sorted(tex_map.MAPT)))
        return tex_map.MAPT[n]()
    ALL[n]()
