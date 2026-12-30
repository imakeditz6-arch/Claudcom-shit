from rbx import *


def chitin(pore=.05, edge='#0a0605', gloss=(.20, .42), dirt=('#1a130d', .8), k=1., hair=0.):
    """hard shell of insects"""
    def f(s, X):
        P, N, C = X['P'], X['N'], X['col']; t = fbm(P, .9, 4, 2); t2 = fbm(P, 5, 4, 1); c = s.cells(P, X['area'], lambda P: pore * (.6 + .9 * vn(P, 1.5, 1)), 3, 2); pit = sm(c['d'], .10, .42); fr = ridge(P, 4.0, 4, 2, (1, 1, .5)); h = k * (.010 * pit + .012 * fr + .010 * fbm(P, 10, 3, 1)); cv = X['big'] * .55 + X['fine'] * .55
        C = C * (.45 + 1.1 * t)[:, None]; C = C * (.75 + .5 * t2)[:, None]; C = mix(C, srgb(edge), (1 - pit) * .55); C = C * (1 - .7 * sm(-cv, .03, .7))[:, None]; C = mix(C, C * 1.9 + A((.035, .02, .012), F4), sm(cv, .25, 1.3) * .7); dm = sm(1 - P[:, 2] / dirt[1] + .9 * (fbm(P, 2.4, 4, 3) - .5), .35, 1.1) * .8; C = mix(C, srgb(dirt[0]) * (.5 + .8 * t2)[:, None], dm)
        return h, C, np.clip(gloss[0] + (gloss[1] - gloss[0]) * t2 + .25 * (1 - pit) + .4 * dm, .08, 1)
    return f


@monster(moves='spider', view=(-17, 9, 0), k=2.8, fz=4.4, fo=(0, -.45, .0), manx=.60)
def Giant_Spider(c):
    """hairy hunting spider"""
    M, D, K = '#33241a', '#1a120d', ('#0a0706', '#2f2218', '#7d6448'); c.big, c.two, c.M = 3.0, True, M; c.r.seed(6); c.res = 430; z0 = 1.75; c.bone('root', (0, 0, 0), (0, -.5, 0)); c.bone('head', (0, .1, z0), (0, -1.2, z0), 'root'); c.bone('belly', (0, .45, z0 + .1), (0, 2.6, z0 + .6), 'root')
    c.ell((0, -.35, z0), (.66, .82, .40), M, 'head', .12); c.ell((0, -.92, z0 + .10), (.40, .36, .36), M, 'head', .14); c.ell((0, -.35, z0 + .36), (.14, .20, .07), M, 'head', .08, sub=True); c.cap((0, .35, z0), (0, .62, z0 + .08), .16, .18, D, 'belly', .08); c.ell((0, 1.62, z0 + .52), (.92, 1.18, .86), M, 'belly', .15, (-10, 0, 0)); c.ell((0, 2.60, z0 + .34), (.22, .30, .20), D, 'belly', .12); [c.cap((s * .09, 2.72, z0 + .32), (s * .14, 3.02, z0 + .30), .065, .035, D, 'belly', .03) for s in (-1, 1)]
    # eyes: 2 big, 6 small, black and shiny
    for s in (-1, 1):
        for x, y, z, r in ((.125, -1.225, .13, .098), (.285, -1.13, .16, .062), (.15, -1.10, .34, .056), (.31, -.95, .34, .066)): c.ell((s * x, y + .03, z0 + z), (r * 1.25,) * 3, D, 'head', .04); c.ball((s * x, y - .02, z0 + z), r, lambda P: srgb('#0c0404') + srgb('#5a0f08') * (sm(-P[:, 1], .9, 1.35) * .35)[:, None], 'head', .04, 18, 12)
        ch = c.bone(f'fang_{"L" if s > 0 else "R"}', (s * .17, -1.12, z0 - .10), (s * .17, -1.30, z0 - .75), 'head'); c.ell((s * .18, -1.20, z0 - .22), (.165, .21, .34), D, ch, .05, (-12, 0, 0)); c.claw([(s * .17, -1.27, z0 - .46), (s * .19, -1.36, z0 - .66), (s * .15, -1.33, z0 - .88), (s * .09, -1.20, z0 - 1.04)], .085, ch, '#0a0505', '#4a1a10', 12)
        pp = [A(p) for p in ((s * .34, -1.0, z0 - .10), (s * .58, -1.35, z0 + .18), (s * .62, -1.82, z0 - .08), (s * .52, -2.02, z0 - .62))]; pb = 'head'
        for i in range(3): pb = c.bone(f'feeler_{"L" if s > 0 else "R"}{i + 1}', pp[i], pp[i + 1], pb); c.cap(pp[i], pp[i + 1], (.115, .095, .085)[i], (.095, .085, .10)[i], M, pb, .04)
        # legs: thigh up, shin down, thin foot
        for j, (ya, an, R_, hk) in enumerate(((-.72, -58, 1.12, 1.05), (-.42, -20, 1.0, 1.0), (-.10, 18, 1.0, .98), (.18, 56, 1.18, 1.05))):
            d = A((s * cs(rad(an)), sn(rad(an)), 0)); p0 = A((s * .48, ya, z0 - .06)); p1 = p0 + d * .42 + (0, 0, .10); p2 = p0 + d * 1.75 * R_ + (0, 0, 1.45 * hk); p3 = p0 + d * 2.35 * R_ + (0, 0, 1.10 * hk); p4 = p0 + d * 3.30 * R_ + (0, 0, -.55); p5 = p0 + d * 3.75 * R_ + (0, 0, -z0 + .08); n = f'{"L" if s > 0 else "R"}{j + 1}'; b1 = c.bone(f'leg_{n}_a', p1, p2, 'root'); b2 = c.bone(f'leg_{n}_b', p2, p4, b1); b3 = c.bone(f'leg_{n}_c', p4, p5, b2)
            c.cap(p0, p1, .20, .17, D, 'root', .08); c.chain([tuple(p1), tuple((p1 + p2) / 2 + (0, 0, .10)), tuple(p2)], [.165, .185, .125], M, b1, .05); c.ell(tuple(p2), .145, D, b2, .04); c.cap(p2, p3, .135, .125, M, b2, .04); c.chain([tuple(p3), tuple((p3 + p4) / 2 + d * .12), tuple(p4)], [.13, .125, .080], M, b2, .04); c.ell(tuple(p4), .092, D, b3, .03); c.cap(p4, p5, .082, .050, M, b3, .03); e = unit(p5 - p4); [c.claw([p5 - e * .02, p5 + e * .06 + d * .10 + np.cross(d, (0, 0, 1)) * q * .05, p5 + d * .20 + (0, 0, -.06)], .034, b3, '#050303', '#3a2418', 7) for q in (-1, 1)]
            for t in (.25, .5, .75): p = c.proj([lerp(p2, p4, t) + d * .4 + (0, 0, .3)], .02)[0]; c.claw([p, A(p) + d * .10 + (0, 0, .12), A(p) + d * .14 + (0, 0, .26)], .022, b2, '#080504', '#4a3020', 5)
    fl_ = lambda P, N: np.where((P[:, 1:2] > .5) & (np.abs(P[:, 0:1]) < 1.05), A([[0, 1., .15]]), np.stack([np.sign(P[:, 0]) * .8, P[:, 1] * .3, -.5 * np.ones(len(P))], 1)); ms = lambda P, N: 1. * (P[:, 1] > .5) * (np.abs(P[:, 0]) < 1.05) + 1.5 * (np.hypot(P[:, 0], P[:, 1]) > .9) * (P[:, 2] > .30) + .55 * (P[:, 1] < .5) * ~((P[:, 1] < -1.0) & (np.abs(P[:, 0]) < .42) & (P[:, 2] > 1.7))
    cards(c, 3100, ms, lambda P: .24 + .14 * (P[:, 1] > 1.0) * (np.abs(P[:, 0]) < 1.0) - .05 * (P[:, 2] < 1.2), .11, fl_, K, .62, .10, 4, curl=.05, thick=.75, locks=30, clump=.25); cards(c, 1500, ms, lambda P: .13, .09, fl_, K, .35, .10, 5, curl=.05, thick=.9, locks=60, rows=3)
    def paint(P, N, C): a = np.hypot(P[:, 0], P[:, 1]); j = sm(vn(P, 1.7, 3), .52, .66) * (a > 1.0) * .6; C = mix(C, srgb('#6a4a2c'), j * (P[:, 1] < 1.2)); y = P[:, 1] - 1.6; m = sm(.30 + .12 * np.sin(y * 9) - np.abs(P[:, 0]), -.03, .05) * sm(N[:, 2], .1, .5) * (np.abs(y) < .95); return mix(C, srgb('#7d3a18'), m * .75)
    wetpaint(c); c.P(paint); c.skin_ = chitin(.045, gloss=(.30, .55), k=1.2); c.dens = lambda P: 1 + .9 * sm(-P[:, 1], .7, 1.0) * (np.abs(P[:, 0]) < .6)
