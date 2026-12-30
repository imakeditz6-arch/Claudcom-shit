"""ground textures for the cities and towns (repeat without a seam)"""
from tex import *
def grass(name, a, b, c, seed=201, dry=None):
    """thousands of small blades, light tips on dark ground"""
    q = np.random.default_rng(seed); col = hx(a) * np.ones((N, N, 1)); h = np.zeros((N, N)); f, g = noise(N, 2.6, seed), noise(N, 2.0, seed + 1); pal = np.array([hx(a), hx(b), hx(c)])
    for layer in range(5):
        n = 5200; x, y, an, L = q.uniform(0, N, n), q.uniform(0, N, n), q.uniform(-1.0, 1.0, n) + np.pi * (q.random(n) < .5) * 0, q.uniform(10, 26, n); shade = .52 + .13 * layer; k = q.integers(0, 3, n); tn = q.uniform(.86, 1.14, n)
        for s in np.linspace(0, 1, 22):
            px = x + np.sin(an) * L * s + 5 * np.sin(an * 2) * s * s; py = y - np.cos(an) * L * s; wd = 1.5 * (1 - s) + .35
            for o in np.arange(-1, 1.01, 1.):
                if abs(o) > wd: continue
                ix, iy = (px + o).astype(int) % N, py.astype(int) % N; col[iy, ix] = pal[k] * (shade * tn * (.74 + .42 * s))[:, None]; h[iy, ix] = .2 * layer + .5 * s
    col = gaussian_filter(col, (.6, .6, 0), mode='wrap'); col *= (1 + .10 * f + .07 * g)[..., None]
    if dry: m = ss(.25, .9, f)[..., None] * .45; col = col * (1 - m) + hx(dry) * (.8 + .3 * h[..., None]) * m
    save(name, col, gaussian_filter(h, 1.0, mode='wrap'), 2.2, .92)
def ground(name, C, stones=0, sc=None, seed=221, nk=5, rough=.93, wave=0):
    f, g, s, t = noise(N, 2.2, seed), noise(N, 2.9, seed + 1), noise(N, 1.0, seed + 2), noise(N, 1.6, seed + 3); h = .35 * f + .22 * t + .06 * s; col = hx(C) * (1 + .09 * f + .10 * g + .06 * t + .045 * s)[..., None]
    if wave: w = np.sin(2 * np.pi * (I / N * 9) + 1.3 * noise(N, 3.4, seed + 5) * 3); h = h + wave * w; col *= (1 + .05 * w)[..., None]
    q = np.random.default_rng(seed)
    for _ in range(stones):
        x, y, r, e, a = q.uniform(0, N), q.uniform(0, N), q.uniform(4, 17) ** 1.0, q.uniform(.6, 1), q.uniform(0, 3.2); R = int(r * 1.8) + 3; ix = np.arange(int(x) - R, int(x) + R) % N; iy = np.arange(int(y) - R, int(y) + R) % N; X, Y = np.meshgrid(np.arange(-R, R) - x % 1, np.arange(-R, R) - y % 1); u, v = X * np.cos(a) + Y * np.sin(a), (-X * np.sin(a) + Y * np.cos(a)) / e; d = np.hypot(u, v) / r + .08 * np.sin(5 * np.arctan2(v, u) + x); m = ss(1.06, .92, d); dome = np.sqrt(np.clip(1 - d * d, 0, 1)); G = np.ix_(iy, ix); c = hx(sc[q.integers(len(sc))]) * q.uniform(.86, 1.12); sh = ss(1.5, 1.0, np.hypot(u - 2, v - 2) / r) * (1 - m); col[G] = col[G] * (1 - .35 * sh[..., None]); col[G] = col[G] * (1 - m[..., None]) + c * (.72 + .36 * dome)[..., None] * m[..., None]; h[G] = np.where(m > .5, .3 + .9 * dome * min(1, r / 9), h[G])
    save(name, col, gaussian_filter(h, .9, mode='wrap'), nk, rough)
def water(name, a, b, foam=None, seed=241):
    f, g = noise(N, 2.6, seed), noise(N, 3.2, seed + 1); wx, wy = noise(N, 3.0, seed + 2) * 60, noise(N, 3.0, seed + 3) * 60; k = 7; q = np.random.default_rng(seed); p = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + q.uniform(0, 1, (k * k, 2))) / k * N; d1 = np.full((N, N), 1e9); d2 = d1.copy()
    for x, y in p: d = np.hypot((J + wx - x + N / 2) % N - N / 2, (I + wy - y + N / 2) % N - N / 2); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    e = d2 - d1; line = np.exp(-(e / 7) ** 2); soft = np.exp(-(e / 30) ** 2); t = (.5 + .5 * g)[..., None]; col = hx(a) * (1 - t) + hx(b) * t; col = col * (1 + .10 * soft + .06 * f)[..., None]; col = col + (hx(foam or '#d8fbff') - col) * (line * .34)[..., None]; h = .5 * noise(N, 3.2, seed + 6) + .28 * noise(N, 2.6, seed + 7); save(name, col, gaussian_filter(h, 2, mode='wrap'), 9, .10)
def furrows(name, C, seed=261):
    f, s, t = noise(N, 2.0, seed), noise(N, 1.0, seed + 1), noise(N, 1.6, seed + 2); w = np.sin(2 * np.pi * (I / N * 4) + .35 * noise(N, 2.8, seed + 3)); h = .6 * w + .28 * f + .20 * t + .05 * s; col = hx(C) * (.86 + .24 * w + .12 * f + .08 * t + .05 * s)[..., None]; save(name, col, gaussian_filter(h, 1.2, mode='wrap'), 9, .95)
def tar(name, C, seed=271):
    """road: tiny stones, dark patches, soft wheel shine"""
    s, f, g = noise(N, .3, seed), noise(N, 2.7, seed + 1), noise(N, 1.2, seed + 2); sp = (noise(N, .2, seed + 3) > .62); col = hx(C) * (1 + .13 * s + .07 * f + .05 * g + .35 * gaussian_filter(sp * 1., .7, mode='wrap'))[..., None]; save(name, col, gaussian_filter(s, .8, mode='wrap'), 2.6, .84 - .08 * f)
def grid(name, C, joint, n=4, seed=281, rough=.8, bond=False):
    w = N / n; r = (I // w).astype(int); X = (J + (r % 2) * w / 2 * bond) % N; c = (X // w).astype(int) % n; u, v = X % w, I % w; e = np.minimum(np.minimum(u, w - u), np.minimum(v, w - v)) - 2.4; q = np.random.default_rng(seed); m = ss(-1.4, 1.6, e); f, g, s = noise(N, 1.4, seed), noise(N, 2.6, seed + 1), noise(N, .6, seed + 2); col = hx(C) * (q.uniform(.93, 1.06, (n, n))[r, c] * (1 + .045 * f + .05 * g + .03 * s))[..., None]; sp = gaussian_filter((noise(N, 1.0, seed + 4) > .8) * 1., .9, mode='wrap'); col *= (1 - .12 * sp)[..., None]; col = hx(joint) * (1 - m[..., None]) + col * m[..., None]; save(name, col, gaussian_filter(m + .06 * f, .8, mode='wrap'), 5, rough + .04 * f)
MAPT = dict(grass=lambda: grass('grass', '#5f9a35', '#79b344', '#4b852c'), grass_dry=lambda: grass('grass_dry', '#93a04a', '#b0b35c', '#7c8a3c', 205, '#c9b26a'), grass_deep=lambda: grass('grass_deep', '#3f7f3a', '#559a48', '#2f6a30', 209), dirt=lambda: ground('dirt', '#a27a50', 46, ['#8d7358', '#b49a78', '#9a9088']), sandy=lambda: ground('sandy', '#ecd6a2', 0, None, 225, 4, .95, .30), sandy_red=lambda: ground('sandy_red', '#d9a96b', 14, ['#b98a55', '#c99a62'], 227, 4, .95, .16), gravel=lambda: ground('gravel', '#a7a199', 900, ['#b9b3aa', '#8d8880', '#cfc9be', '#7d7a76', '#a69a88'], 229, 6), water=lambda: water('water', '#1d7fb0', '#2fa3c9'), water_sea=lambda: water('water_sea', '#1487a8', '#34c0c6', '#f2ffff', 245), field=lambda: furrows('field', '#7a5232'), road=lambda: tar('road', '#4c4f56'), sidewalk=lambda: grid('sidewalk', '#c9c4bd', '#8f8a85', 4), plaza=lambda: grid('plaza', '#d9cdbb', '#a08f7c', 3, 285, .7, True), snowy=lambda: ground('snowy', '#f2f6fb', 0, None, 231, 3, .7, .05))
