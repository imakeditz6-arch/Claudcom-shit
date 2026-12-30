"""textures for the ancient town: carved stone, glazed bricks, mosaic floor, painted wall band (repeat without a seam)"""
from tex import *
import cv2
SH = 8
def _p(P): return np.round(np.array(P) * (1 << SH)).astype(np.int32)
def poly(m, P, v=1.0): cv2.fillPoly(m, [_p(P)], v, cv2.LINE_AA, SH)
def line(m, P, w, v=1.0, closed=False): cv2.polylines(m, [_p(P)], closed, v, w, cv2.LINE_AA, SH)
def circ(m, x, y, r, v=1.0, w=-1): cv2.circle(m, tuple(_p((x, y))), int(r * (1 << SH)), v, w, cv2.LINE_AA, SH)
T = lambda a: (math.cos(a), math.sin(a))
import math
def glyph(m, k, x, y, s):
    """own simple signs, s = half size"""
    g = lambda P: [(x + a * s, y + c * s) for a, c in P]; w = max(3, int(s * .17))
    if k == 0: circ(m, x, y, s * .42); [line(m, [(x + T(a)[0] * s * .58, y + T(a)[1] * s * .58), (x + T(a)[0] * s * .95, y + T(a)[1] * s * .95)], w) for a in np.arange(8) * math.pi / 4]                    # sun
    elif k == 1: [line(m, g([(-.9 + i * .3, q + (.18 if i % 2 else -.18)) for i in range(7)]), w) for q in (-.5, 0, .5)]                                                                        # water
    elif k == 2: line(m, g([(-.95, 0), (-.5, -.42), (0, -.52), (.5, -.42), (.95, 0), (.5, .36), (0, .44), (-.5, .36)]), w, 1, True); circ(m, x, y - .03 * s, s * .27); line(m, g([(-.1, .44), (-.1, .95), (.3, .95)]), w)   # eye
    elif k == 3: poly(m, g([(-.2, -.55), (.12, -.62), (.42, -.44), (.2, -.36), (.3, -.05), (.95, .62), (.3, .52), (0, .62), (-.32, .4), (-.38, 0)])); circ(m, x - .02 * s, y - .56 * s, s * .24); line(m, g([(-.05, .55), (-.05, .95), (.25, .95)]), w)     # bird
    elif k == 4: line(m, [(x + T(a)[0] * s * .10 * a, y + T(a)[1] * s * .10 * a) for a in np.linspace(.6, 9.2, 60)], w)                                                                      # spiral
    elif k == 5: [poly(m, g([(-.9 + i * .3, .9 - i * .45), (.9 - i * .3, .9 - i * .45), (.9 - i * .3, .5 - i * .45), (-.9 + i * .3, .5 - i * .45)])) for i in range(3)]; circ(m, x, y - .68 * s, s * .2)     # step temple
    elif k == 6: line(m, g([(0, .95), (0, -.2)]), w); [line(m, g([(0, -.2), (.45 * q, -.75), (.9 * q, -.45 + abs(q) * .1)]), w) for q in (-1, -.45, .45, 1)]                                       # palm
    elif k == 7: poly(m, g([(-.3, -.9), (.3, -.9), (.2, -.6), (.62, -.15), (.5, .45), (.2, .9), (-.2, .9), (-.5, .45), (-.62, -.15), (-.2, -.6)])); line(m, g([(-.4, -.75), (-.85, -.4), (-.6, 0)]), w); line(m, g([(.4, -.75), (.85, -.4), (.6, 0)]), w)      # jar
    elif k == 8: line(m, g([(-.95 + i * .19, .45 * math.sin(i * 1.25)) for i in range(10)]), int(w * 1.3)); circ(m, x + .82 * s, y - .42 * s, s * .2)                                                  # snake
    elif k == 9: poly(m, [(x + T(a * math.pi / 5 - math.pi / 2)[0] * s * (.95 if a % 2 == 0 else .4), y + T(a * math.pi / 5 - math.pi / 2)[1] * s * (.95 if a % 2 == 0 else .4)) for a in range(10)])          # star
    elif k == 10: circ(m, x, y - .5 * s, s * .26); poly(m, g([(-.5, -.15), (.5, -.15), (.34, .5), (.34, .95), (.08, .95), (0, .5), (-.08, .95), (-.34, .95), (-.34, .5)])); line(m, g([(.5, -.1), (.85, -.55), (.85, .9)]), w)      # person with a stick
def relief(name, C, seed=401, dark=.55):
    q = np.random.default_rng(seed); m = np.zeros((N, N), np.float32); R = 4; rh = N / R; seq = [q.permutation(11)[:7] for _ in range(R)]
    for r in range(R):
        n = len(seq[r]); [glyph(m, int(k), (i + .5) * N / n, (r + .5) * rh + 3, N / n * .37) for i, k in enumerate(seq[r])]
        cv2.rectangle(m, (0, int(r * rh)), (N, int(r * rh + 13)), 1, -1); [cv2.line(m, (int(i * N / n), int(r * rh + 26)), (int(i * N / n), int((r + 1) * rh - 12)), .75, 4, cv2.LINE_AA) for i in range(n)]
    f, g, s, t = noise(N, 2.2, seed), noise(N, 2.9, seed + 1), noise(N, 1.0, seed + 2), noise(N, 1.6, seed + 3); wear = ss(.35, .95, f + .5 * t)[..., None]
    h = gaussian_filter(m, 2.0, mode='wrap') * (1 - .55 * wear[..., 0]) + .10 * t + .04 * s; cav = cavity(h, 9, 2.6); col = hx(C) * (1 + .07 * f + .08 * g + .05 * t + .04 * s + .16 * cav)[..., None] * (1 - (1 - dark) * .55 * (np.clip(gaussian_filter(m, 7, mode='wrap') - m, 0, 1))[..., None]); save(name, col, gaussian_filter(h, .8, mode='wrap'), 11, .86)
def glaze(name, cols, gold='#e2ae3e', white='#efe6cf', seed=431):
    q = np.random.default_rng(seed); R, K = 16, 6; rh, cw = N / R, N / K; r = (I // rh).astype(int); X = (J + (r % 2) * cw / 2) % N; c = (X // cw).astype(int) % K; u, v = X % cw, I % rh; e = np.minimum(np.minimum(u, cw - u), np.minimum(v, rh - v)) - 2; m = ss(-1.5, 2.5, e); pal = np.array([hx(k) for k in cols]); col = pal[q.integers(0, len(cols), (R, K))[r, c]] * q.uniform(.88, 1.1, (R, K))[r, c][..., None]
    d = np.zeros((N, N), np.float32); w2 = np.zeros((N, N), np.float32)
    for x in range(8):      # flower band
        cx, cy = (x + .5) * N / 8, rh * 3; [cv2.ellipse(w2, tuple(_p((cx + T(a)[0] * 28, cy + T(a)[1] * 28))), (int(21 * 256), int(9.5 * 256)), math.degrees(a), 0, 360, 1, -1, cv2.LINE_AA, SH) for a in np.arange(8) * math.pi / 4]; circ(d, cx, cy, 13)
    for y in (rh * 1.5, rh * 4.5): cv2.rectangle(d, (0, int(y - 5)), (N, int(y + 5)), 1, -1)
    n = 16
    for i in range(n): poly(d, [(i * N / n, rh * 13.9), ((i + 1) * N / n, rh * 13.9), ((i + .5) * N / n, rh * 12.4)])
    for y in (rh * 12.2, rh * 14.1): cv2.rectangle(w2, (0, int(y - 4)), (N, int(y + 4)), 1, -1)
    f, g, s = noise(N, 2.2, seed), noise(N, 1.5, seed + 1), noise(N, .7, seed + 2); col = col * (1 - w2[..., None]) + hx(white) * w2[..., None]; col = col * (1 - d[..., None]) + hx(gold) * d[..., None]; chip = ss(1.25, 1.5, f + .55 * g)[..., None] * 1.0
    col = col * (1 + .06 * f + .05 * g + .03 * s)[..., None]; col = col * (1 - chip) + hx('#c9a878') * chip; j = hx('#8d7a5c') * (1 + .1 * s)[..., None]; col = j * (1 - m[..., None]) + col * m[..., None]; h = m + .25 * gaussian_filter(np.maximum(d, w2), 1.5) - .35 * chip[..., 0] + .04 * g; save(name, col, gaussian_filter(h, .9, mode='wrap'), 5, np.where(m * (1 - chip[..., 0]) > .5, .22, .85))
def mosaic(name, seed=461):
    q = np.random.default_rng(seed); n = 64; w = N / n; r, c = (I // w).astype(int), (J // w).astype(int); P = np.zeros((n, n), int); C = ['#eadcc0', '#2f6f8f', '#b9502f', '#e0a63c', '#3a3f48', '#7fb3b8']
    y, x = np.mgrid[0:n, 0:n] + .5; cx, cy = np.abs(x - n / 2), np.abs(y - n / 2); d1 = cx + cy; mx = np.maximum(cx, cy); an = np.arctan2(y - n / 2, x - n / 2); rr = np.hypot(cx, cy)
    P[(d1 < 31) & (d1 > 28)] = 1; P[(d1 <= 26) & (d1 > 25)] = 3; star = rr < 9 + 5 * np.cos(8 * an); P[(rr < 19) & (rr > 17)] = 4; P[star & (rr <= 17)] = 2; P[(rr < 4.2)] = 3; ex, ey = np.minimum(x, n - x), np.minimum(y, n - y); d2 = ex + ey; r2 = np.hypot(ex, ey); P[(d2 < 27) & (d2 > 25)] = 1; P[(r2 < 13) & (r2 > 11)] = 5; P[(r2 < 7 + 3 * np.cos(4 * np.arctan2(ey, ex)))] = 2; P[r2 < 3] = 4
    u, v = J % w, I % w; e = np.minimum(np.minimum(u, w - u), np.minimum(v, w - v)) - 1.1 - .6 * q.uniform(0, 1, (n, n))[r, c]; m = ss(-.8, 1.1, e); f, g, s = noise(N, 2.4, seed), noise(N, 1.4, seed + 1), noise(N, .6, seed + 2); pal = np.array([hx(k) for k in C]); col = pal[P[r, c]] * (q.uniform(.84, 1.12, (n, n))[r, c] * (1 + .06 * f + .04 * g))[..., None]; col = hx('#a7977c') * (1 + .1 * s)[..., None] * (1 - m[..., None]) + col * m[..., None]
    save(name, col, gaussian_filter(m * (.8 + .2 * q.uniform(0, 1, (n, n))[r, c]), .7, mode='wrap'), 4, np.where(m > .5, .42, .9))
ANC = dict(relief_sand=lambda: relief('relief_sand', '#d9b98a'), relief_grey=lambda: relief('relief_grey', '#a9a498', 409), glaze_blue=lambda: glaze('glaze_blue', ['#1f5fa8', '#1b5496', '#2a6fb8', '#1d5a9f']), mosaic=lambda: mosaic('mosaic'))
import tex_map, bk
tex_map.MAPT.update(ANC); bk.SIZE.update(relief=11, glaze=9, mosaic=10)      # now the names work like every other material: relief_sand, relief_grey, glaze_blue, mosaic
