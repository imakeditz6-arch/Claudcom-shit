"""muscle body for the two-legged giants. about 6 units high in the sketch; k makes parts wider"""
from rk import *
from moves import *
class Giant:
    def __init__(g, c, M, B=None, bulk=1., belly=0., hunch=.0, arm=1., legs='flat', hand=1., thin=1., claws=True, fingers=4, foot=1., shoulder=1., clawc=('#15100c', '#5d4d3a'), D=None, neck=1., grip=()):
        g.grip = grip; g.fist = {}
        g.c, g.M = c, M; c.M = M; B = B or M; D = D or M; k, w = bulk, bulk ** .5; hu = hunch; c.res = max(c.res, 400); T = thin
        g.hips, g.waist, g.chest = A((0, .10, 3.0)), A((0, .02, 3.45)), A((0, .05 - .30 * hu, 4.30)); g.neck = A((0, -.02 - .62 * hu, 5.12 - .10 * hu)); g.head = g.neck + (0, -.16 - .30 * hu, .36 - .16 * hu)
        c.bone('root', (0, 0, 0), (0, -.6, 0)); c.bone('hips', g.hips, g.hips - (0, 0, .5), 'root'); c.bone('spine', g.hips + (0, 0, .1), g.waist + (0, 0, .2), 'root'); c.bone('chest', g.waist + (0, 0, .2), g.neck, 'spine'); c.bone('neck', g.neck, g.head, 'chest'); c.bone('head', g.head, g.head + (0, -.2, .8), 'neck'); X = 'chest'
        ch = lambda x, y, z: (x, y - .30 * hu * max(0, (z - 3.4) / .9), z)
        # trunk
        c.ell(ch(0, .06, 4.28), (.80 * w * T, .56 * k, .84), M, X, .3, ax=(0, 0, 1)); c.ell((0, .02, 3.42), (.60 * k * T, .43 * k * T, .56), M, 'spine', .3, ax=(0, 0, 1)); c.ell((0, .08, 2.98), (.60 * w, .44 * k, .40), M, 'hips', .3, ax=(0, 0, 1)); g.ch = ch
        if belly: c.ell((0, -.34 - .20 * belly, 3.34), (.66 * k + .12 * belly, .52 + .30 * belly, .62 + .10 * belly), B, 'spine', .35, ax=(0, 0, 1))
        c.cap(ch(0, .42, 4.9), (0, .36, 3.0), .16, .15, M, X, .3); c.ell((0, -.16 * k - .24 * hu, 4.02), (.68 * w * T, .46 * k * T, .66), M, X, .34, ax=(0, 0, 1)); g.hu = hu
        for s in (-1, 1):
            c.ell(ch(s * .40 * w, -.30 * k, 4.55), (.47 * w, .17 * k * T * (1 - .35 * min(1, belly)), .38), M, X, .36, (-12, 0, s * -20), ax=(1, 0, .3 * s)); c.ell(ch(s * .66 * w, .20, 4.12), (.27 * k, .36 * k, .74), M, X, .18, (0, s * -10, 0)); c.ell(ch(s * .42, .44 * k, 4.62), (.34, .17, .40), M, X, .14, (0, s * 14, 0))
            c.cap(g.neck + (s * .16, .10, .16), ch(s * .92 * shoulder * w, .10, 4.98), .24 * k, .20 * k, M, X, .22); c.cap(g.neck + (s * .20, -.10, .24), ch(s * .16, -.38, 4.78), .11, .09, M, 'neck', .10); c.ell(ch(s * .26, .38, 3.7), (.17, .15, .62), M, 'spine', .14); c.ell((s * .30, .34 * k, 2.86), (.34 * k, .32 * k, .36), M, 'hips', .16)
        c.cap(g.neck + (0, .02, -.25), g.head + (0, .06, .10), .36 * w * neck, .29 * w * neck, M, 'neck', .2)
        # arms
        for s, n in ((-1, 'R'), (1, 'L')):
            sh = A(ch(s * 1.02 * shoulder * w, .04, 4.80)); el = sh + A((s * .36, .16, -1.14)) * (1, 1, arm); wr = el + A((s * .06, -.42, -1.02)) * (1, 1, arm); a, l, h = c.bone(f'arm_{n}_up', sh, el, X), c.bone(f'arm_{n}_low', el, wr, f'arm_{n}_up'), c.bone(f'hand_{n}', wr, wr + (0, -.1, -.4), f'arm_{n}_low'); d = unit(el - sh); f = unit(wr - el); setattr(g, n, (sh, el, wr))
            c.ell(sh + (s * .04, 0, -.06), (.33 * k, .33 * k, .42), M, a, .11, (0, s * -16, 0)); c.cap(sh, el, .24 * k * T, .17 * k * T, M, a, .14); c.ell(sh + d * .62 * arm + (0, -.15 * k, .02), (.175 * k, .18 * k, .38 * arm), M, a, .06, (6, s * -16, 0)); c.ell(sh + d * .58 * arm + (s * .03, .16 * k, 0), (.19 * k, .19 * k, .44 * arm), M, a, .06, (4, s * -16, 0)); c.ell(el + (0, .06, 0), (.15 * k, .16 * k, .17), M, l, .10)
            c.cap(el, wr, .19 * k * T, .115 * w, M, l, .12); c.ell(el + f * .34 * arm + (s * .10, .02, 0), (.155 * k, .185 * k, .40 * arm), M, l, .06, (-22, s * -4, 0)); c.ell(el + f * .36 * arm + (-s * .06, -.05, 0), (.135 * k, .155 * k, .38 * arm), M, l, .06, (-22, 0, 0)); g.hand(n, s, wr, unit(f + A((0, .15, -.35))), hand * w, claws, fingers, clawc, D)
        # legs
        for s, n in ((-1, 'R'), (1, 'L')):
            hp = A((s * .40 * w, .08, 2.92)); u = f'leg_{n}_up'
            if legs == 'flat': kn, an, ft = A((s * .54 * w, -.14, 1.64)), A((s * .56 * w, .14, .40)), None
            else: kn, an, ft = A((s * .56 * w, -.42, 1.78)), A((s * .56 * w, .52, .98)), A((s * .58 * w, .02, .20))
            c.bone(u, hp, kn, 'hips'); l = c.bone(f'leg_{n}_low', kn, an, u); d = unit(kn - hp); f = unit(an - kn); c.ell(hp + (s * .10, .02, -.10), (.36 * k, .40 * k, .50), M, u, .22); c.cap(hp, kn, .36 * k * T, .23 * k * T, M, u, .2)
            for dx, dy, r, dz in ((.17, -.15, .20, .04), (-.06, -.23, .18, .10), (-.17, -.13, .17, -.24), (.03, .21, .22, .06)): c.ell(hp + d * (.62 - dz) + (s * dx * w, dy * k, 0), (r * k * .9, r * k, .52), M, u, .07, (-6 if legs == 'flat' else -20, s * -4, 0))
            c.ell(kn + (-s * .13, -.10, .22), (.12, .13, .20), M, u, .09); c.ell(kn + (0, -.13, .0), (.13 * w, .11, .15), M, l, .09); c.cap(kn, an, .22 * k * T, .125 * w, M, l, .14)
            for dx, r in ((.09, .17), (-.08, .16)): c.ell(kn + f * .40 + (s * dx * w, .13 * k, 0), (r * k, r * k, .42), M, l, .06, (12 if legs == 'flat' else 46, 0, 0))
            c.cap(kn + (0, -.12, -.15), an + (0, -.08, .1), .08, .06, M, l, .08)
            if legs == 'flat': g.foot(n, s, an, l, foot * w, claws, clawc, D)
            else:
                m = c.bone(f'shank_{n}', an, ft, l); c.ell(an + (0, .04, 0), (.125, .16, .15), M, m, .09); c.cap(an, ft, .135 * w, .14 * w, M, m, .11); t = c.bone(f'foot_{n}', ft, ft + (0, -.6, -.1), m); c.ell(ft + (0, -.10, -.02), (.22 * w, .30, .16), D, t, .12); g.toes(ft + (0, -.18, 0), s, t, foot * w, 3, clawc, D, .50)
    def hand(g, n, s, wr, d, k, claws, nf, cc, D):
        c = g.c; h = f'hand_{n}'; side = unit(np.cross(d, (s, 0, 0))); side = side if side[1] < 0 else -side; out = A((s, 0, 0)); p = wr + d * .24 * k; c.cap(wr, p, .12 * k, .16 * k, D, h, .10); c.box(tuple(p + d * .06 * k), (.085 * k, .19 * k, .20 * k), .07 * k, D, h, .10, (math.degrees(math.atan2(-d[1], -d[2])) * -1, 0, 0)); fb = c.bone(f'fingers_{n}', p + d * .22 * k, p + d * .6 * k, h)
        for i in range(nf):
            q = (i / max(1, nf - 1) - .5) * 2; r = p + d * .22 * k + side * q * .165 * k; L = (.30, .35, .34, .28)[i if nf == 4 else min(i, 3)] * k; e = unit(d + side * q * .20 + out * -.05); c1 = unit(e - out * .30 + (0, -.10, 0)); c2 = unit(e - out * .75 + (0, -.18, 0)); P_ = [r - d * .06 * k, r + e * L * .9, r + e * L * .9 + c1 * L * .72, r + e * L * .9 + c1 * L * .72 + c2 * L * .45]
            if n in g.grip: q0 = r + side * -q * .03 * k; a1 = unit(e * .80 + out * .12); a2 = unit(-out + e * .25); a3 = unit(-e - out * .10); P_ = [q0 - d * .06 * k, q0 + a1 * L * .62, q0 + a1 * L * .62 + a2 * L * .80, q0 + a1 * L * .62 + a2 * L * .80 + a3 * L * .55]; g.fist[n] = p + d * .27 * k - out * .10 * k; g.side = side
            c.chain([tuple(z) for z in P_], [.074 * k, .064 * k, .056 * k, .040 * k], D, fb, .035); [c.ell(tuple(P_[j]), .070 * k - .006 * j, D, fb, .03) for j in (1, 2)]
            if claws and n not in g.grip: z = P_[3]; c.claw([z - c2 * .05 * k, z + c2 * .10 * k + out * .02 * s * s, z + c2 * .22 * k - out * .06, z + c2 * .29 * k - out * .15], .042 * k, fb, *cc)
        t = p + side * .13 * k - d * .02 * k; e = unit(d * .55 + side * .85 - out * .25); P_ = [t, t + e * .22 * k, t + e * .22 * k + unit(e + d * .7 - out * .3) * .22 * k]
        if n in g.grip: e = unit(-out * .9 + side * .35 + d * .35); P_ = [t, t + e * .20 * k, t + e * .20 * k + unit(d * .9 - out * .25 - side * .3) * .24 * k]
        c.chain([tuple(z) for z in P_], [.090 * k, .070 * k, .045 * k], D, h, .06)
        if claws and n not in g.grip: z = P_[2]; e = unit(e + d * .9 - out * .4); c.claw([z - e * .04 * k, z + e * .10 * k, z + e * .22 * k - out * .06], .042 * k, h, *cc)
    def foot(g, n, s, an, l, k, claws, cc, D):
        c = g.c; t = c.bone(f'foot_{n}', an, an + (0, -.7, -.3), l); c.ell(an, (.14 * k, .17 * k, .16), D, t, .10); c.cap(an + (0, .02, -.05), an + (s * .03, -.48 * k, -.24), .17 * k, .13 * k, D, t, .12); c.ell((an[0], an[1] + .12, .15), (.16 * k, .19 * k, .15), D, t, .10); c.ell((an[0] + s * .03, an[1] - .42 * k, .14), (.25 * k, .24 * k, .13), D, t, .12); g.toes(A((an[0] + s * .03, an[1] - .55 * k, .13)), s, t, k * .8, 5 if not claws else 4, cc if claws else None, D, .24)
    def toes(g, p, s, t, k, n, cc, D, L):
        c = g.c
        for i in range(n):
            q = (i / (n - 1) - .5) * 2; d = unit(A((q * .42, -1, 0))); r = A((p[0] + q * .20 * k, p[1] + abs(q) * .06, .13)); l = L * (1.15 - .35 * abs(q)); z = [r + (0, .1, .03), r + d * l * .5 + (0, 0, .03), r + d * l]; c.chain([tuple(v) for v in z], [.115 * k, .100 * k, .075 * k], D, t, .06); c.ell(tuple(z[1]), .105 * k, D, t, .04)
            if cc: e = z[2]; c.claw([e - d * .04, e + d * .12 * k + (0, 0, .03), e + d * .24 * k + (0, 0, -.03), e + d * .31 * k + (0, 0, -.10)], .062 * k, t, *cc)
    def muscles(g, abs_=True, veins=True, k=1., ribs=True):
        """sculpt strokes on top of the forms: stomach, ribs, chest lines, neck cords, veins; all lie on the skin"""
        c, M, ch = g.c, g.M, g.ch; X = 'chest'
        for s in (-1, 1):
            n = 'R' if s < 0 else 'L'; sh, el, wr = getattr(g, n)
            if abs_:
                for i in range(4): p = c.proj([ch(s * .145 * k, -.55, 3.95 - .245 * i)], .040)[0]; c.ell(p, (.135 * k, .07, .112), M, 'spine', .07); c.pr[-1]['fine'] = True
                [c.stroke([ch(s * .44, -.5, 3.74 - .20 * i), ch(s * .60, -.3, 3.84 - .20 * i), ch(s * .74, .0, 3.98 - .20 * i)], [.02, .05, .03], 'spine', k=.05) for i in range(4)]
            if ribs: [c.stroke([ch(s * .30, -.6, 4.14 - .14 * i), ch(s * .58, -.4, 4.18 - .14 * i), ch(s * .80, .0, 4.30 - .14 * i)], [.015, .035, .02], X, k=.06) for i in range(3)]; [c.stroke([ch(s * .10, -.7, 4.50 + .08 * i), ch(s * .45, -.6, 4.56 + .08 * i), ch(s * .86, -.3, 4.68 + .06 * i)], [.006, .012, .006], X, k=.04) for i in range(3) if g.hu < .5]
            [c.stroke([sh + (s * .10, dy, .34), sh + (s * .34, dy * .8, .0), sh + (s * .30, dy * .3, -.42)], [.012, .030, .012], f'arm_{n}_up', k=.05) for dy in (-.30, -.13, .05, .22)]; [c.stroke([sh * (.55, 1, 1) + (0, dy, .22), sh * (.8, 1, 1) + (0, dy, .20), sh + (0, dy, .26)], [.012, .03, .012], X, k=.05) for dy in (-.12, .06, .22)]
            hp, kn = A((s * .40, .08, 2.8)), A((s * .55, -.2, 1.7)); [c.stroke([hp + (s * dx, -.5, 0), (hp + kn) / 2 + (s * dx * 1.2, -.5, 0), kn + (s * dx * .4, -.4, .1)], [.012, .030, .012], f'leg_{n}_up', k=.05) for dx in (-.18, .02, .24)]
            if veins:
                rr = random.Random(5 + s)
                for j in range(3): c.stroke([el + (wr - el) * t + A((s * .3 * k, -.16 + .16 * j + .10 * rr.uniform(-1, 1), 0)) for t in np.linspace(.05, .98, 6)], [.010, .016, .010], f'arm_{n}_low', k=.02)
                c.stroke([sh + (el - sh) * t + A((s * .05 + .08 * rr.uniform(-1, 1), -.5, 0)) for t in np.linspace(.2, 1, 6)], [.010, .018, .012], f'arm_{n}_up', k=.02)
    joints = staticmethod(lambda P: np.clip(np.exp(-((P[:, 2] - 1.7) / .35) ** 2) + np.exp(-((P[:, 2] - 3.62) / .30) ** 2) * (np.abs(P[:, 0]) > .95) + .8 * np.exp(-((P[:, 2] - 5.0) / .35) ** 2) * (np.abs(P[:, 0]) < .8) + .7 * (P[:, 2] < .6) + .8 * ((P[:, 2] < 2.75) & (np.abs(P[:, 0]) > 1.0)) + .30, 0, 1).astype(F4))
def mouth(c, H, J, up, lo, ut, lt, col=FL if 'FL' in globals() else '#6e2f2a'): pass
