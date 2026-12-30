from rbx import *



@monster(attack='swing', club=True, view=(-26, 3, 0), k=3.0, fz=5.0, fo=(0, -.35, .35), manx=.95)
def Tomb_Guardian(c):
    """old jackal god who guards the tomb"""
    M = '#1c1713'; c.big, c.two, c.M = 5.0, True, M; c.r.seed(4); g = Giant(c, M, M, bulk=1.10, hunch=.12, arm=1.06, hand=1.05, foot=1.05, shoulder=1.14, neck=1.0, clawc=('#0a0706', '#8a6a30'), grip=('R',)); g.muscles(); hd = tuple(g.head + (0, -.06, .02)); X = 'chest'; H = 'head'
    with c.at((0, 0, 0), 1.12, hd):
        J = c.bone('jaw', (0, -.14, .0), (0, -.80, -.14), H); c.ell((0, .02, .30), (.27, .36, .27), M, H, .16); c.ell((0, -.24, .24), (.20, .26, .18), M, H, .12); c.box((0, -.58, .15), (.095, .36, .085), .07, M, H, .12, (6, 0, 0)); c.ell((0, -.90, .11), (.078, .09, .070), M, H, .05); c.ell((0, -.975, .135), (.046, .040, .036), '#060505', H, .02)
        for s in (-1, 1):
            c.cap((s * .05, -.46, .29), (s * .21, -.24, .36), .035, .050, M, H, .05); c.ell((s * .145, -.38, .265), (.060, .085, .034), M, H, .025, sub=True); c.ball((s * .128, -.335, .262), (.045, .045, .030), '#ffc22a', H, neon='yellow'); c.ell((s * .19, -.20, .16), (.09, .17, .10), M, H, .08); c.chain([(s * .16, .06, .50), (s * .22, .08, .82), (s * .25, .06, 1.18), (s * .235, .04, 1.46)], [.095, .115, .080, .012], M, H, .06, ((0, 1, 0), .45)); c.cap((s * .185, .010, .60), (s * .225, .015, .84), .045, .060, '#3a2018', H, .03, sub=True); c.cap((s * .225, .015, .84), (s * .245, .010, 1.12), .060, .035, '#3a2018', H, .03, sub=True)
            U = [(0, -.945, .045), (.055, -.92, .045), (.088, -.72, .065), (.115, -.45, .08), (.16, -.24, .08)]; Lw = [(0, -.86, -.075), (.050, -.84, -.075), (.078, -.65, -.045), (.10, -.42, .0), (.145, -.22, .035)]; c.chain([(x * s, y, z) for x, y, z in U], [.028, .030, .034, .038, .045], M, H, .03); c.chain([(x * s, y, z) for x, y, z in Lw], [.030, .032, .036, .042, .055], M, J, .03)
        c.chain([(0, -.16, -.03), (0, -.48, -.06), (0, -.80, -.105)], [.105, .075, .048], M, J, .06); c.ell((0, -.52, .055), (.075, .34, .022), FL2, H, .02); c.ell((0, -.48, -.025), (.07, .32, .022), FL2, J, .02, (-7, 0, 0)); teeth(c, U, [.05, .06, .14, .07, .07, .08, .09, .07], .022, H, (0, .06, -1)); teeth(c, [(x * .85, y * .98, z + .01) for x, y, z in Lw], [.05, .12, .06, .06, .07, .07, .05], .020, J, (0, .02, 1))
        # striped head cloth with gold band
        for s in (-1, 1):
            def fn(u, v, s=s): a = rad(-40 + 130 * v); r = .33 + .10 * sm(np.float32(u), 0, .35) + .22 * u * u; fr = (1 - sm(np.float32(v), 0, .35)); return A((s * (r * cs(a) * (.95 - .10 * u) + .015), .10 + r * sn(a) * .95 - .16 * u * fr, .47 - 1.02 * u * (1 + .22 * fr) + .02 * sn(v * 40) * u))
            def st(P): k = sm(np.sin(P[:, 2] * 46 + 5 * np.abs(P[:, 0])), -.15, .15); return mix(mix(srgb('#b98528') * np.ones((len(P), 1), F4), np.repeat(srgb('#12203a')[None], len(P), 0), k) * (.5 + .9 * fbm(P, 4, 5))[:, None], srgb('#0c0a08'), sm(fbm(P, 1.8, 4, 4), .55, .72) * .7)
            c.wing(fn, 12, 14, st, H, .05, .62); c.hf[len(c.hd) - 1] = lambda P: .018 * sm(np.sin(P[:, 2] * 46 + 5 * np.abs(P[:, 0])), -.3, .3) + .01 * fbm(P, 12, 3)
        gold(c, lambda b: b.sweep([(-.03, -.055), (.03, -.06), (.045, 0), (.03, .06), (-.03, .055)], [(.325 * cs(a), .055 + .385 * sn(a), .47 + .05 * sn(a)) for a in np.arange(28) * pi / 14], (0, 0, 1), 'x', closed=True), H); gold(c, lambda b: b.tube([(0, -.33, .50), (0, -.42, .62), (0, -.36, .76), (0, -.44, .86), (0, -.52, .82)], [.045, .055, .06, .05, .012], 'x', 9), H)
    # wide gold collar, belt, skirt, rings
    nk = g.neck
    cl = c.lay(lambda u, v: A(((.36 + .66 * u) * cs(2 * pi * v), nk[1] + .02 + (.36 + .66 * u) * .66 * sn(2 * pi * v), nk[2] + .14 - .50 * u ** 1.3 - .12 * u * max(0, -sn(2 * pi * v)))), 8, 44, .055); n0 = len(c.hd); gold(c, lambda b: b.sheet(cl, 8, 44, 'x', t=.05), X)
    for h in c.hd[n0:]:
        f = h['col']; o_ = A((0, nk[1] + .02)); h['col'] = lambda P, f=f: (lambda r, a, C: mix(mix(C, srgb('#0e2f4a') * np.ones((len(P), 1), F4), sm(np.sin(r * 34), .45, .6) * sm(np.sin(a * 44), -.2, .1)), srgb('#6a1c12'), sm(np.sin(r * 34 + pi), .75, .9) * sm(np.sin(a * 30), .2, .4)))(np.hypot(P[:, 0], (P[:, 1] - o_[1]) / .66), np.arctan2((P[:, 1] - o_[1]) / .66, P[:, 0]), f(P))
    for z, r, rg in ((3.12, .72, .12), (2.92, .76, .05)): gold(c, lambda b, z=z, r=r, rg=rg: b.sweep([(-.03, -rg), (.05, -rg), (.075, 0), (.05, rg), (-.03, rg)], [(r * cs(a), .07 + r * .74 * sn(a), z) for a in np.arange(36) * pi / 18], (0, 0, 1), 'x', closed=True), 'hips')
    WH = lambda P: mix(srgb('#8f8468') * (.45 + .9 * fbm(P, 3, 5, 2))[:, None], srgb('#2a2016'), sm(fbm(P, 1.4, 4, 5), .50, .70) * .8)
    def skirt(u, v): a = 2 * pi * v; pl = .035 * np.sign(sn(a * 22)) * u; r = .72 + .22 * u + pl; return A((r * cs(a), .07 + r * .76 * sn(a), 3.0 - 1.12 * u - .05 * sn(a * 5) * u))
    c.wing(skirt, 6, 88, WH, 'hips', .04, .85); c.hf[len(c.hd) - 1] = lambda P: .012 * (vn(P * A((60, 60, 5)), 1, 1) + vn(P * A((5, 5, 60)), 1, 2)) + .03 * ridge(P, 2.0, 3, 4, (1.6, 1.6, .2))
    gold(c, lambda b: loft(b, [[(x * w, -.60 - .32 * t - .05 * (1 - abs(x)), z) for x in (-1, -.5, 0, .5, 1)] + [(x * w, -.55 - .32 * t, z) for x in (1, 0, -1)] for t, w, z in ((0, .20, 3.0), (.25, .25, 2.7), (.6, .30, 2.25), (1., .34, 1.72))]), 'hips'); gold(c, lambda b: b.ball(0, -.70, 3.05, .13, .06, .13, 'x', 16, 10), 'hips')
    for s, n in ((-1, 'R'), (1, 'L')):
        sh, el, wr = g.R if s < 0 else g.L; f = unit(wr - el); d = unit(el - sh)
        def cuff(p, ax, r, L, m=20):
            u = unit(np.cross(ax, (0, 1, .2))); v = np.cross(ax, u); return lambda b: b.sheet(lambda a, t: tuple(p + ax * (a - .5) * L + (u * cs(2 * pi * t) + v * sn(2 * pi * t)) * (r + .035 * (abs(a - .5) > .36))), 9, m, 'x', t=.04)
        gold(c, cuff(el + f * .72, f, .215, .46), f'arm_{n}_low'); gold(c, cuff(sh + d * .62, d, .33, .16), f'arm_{n}_up'); an = A((s * .56 * 1.10 ** .5, .14, .40)); gold(c, cuff(an + (0, -.02, .16), A((0, 0, 1.)), .225, .24), f'leg_{n}_low')
        ly = c.lay(lambda u, v, s=s, sh=sh: A(sh + A((s * (-.10 + .62 * sn(u * 1.45)), (v - .5) * .95 * (.55 + .45 * sn(u * pi * .9 + .3)), .55 - .95 * u * u))), 8, 10, .06); gold(c, lambda b, ly=ly: b.sheet(ly, 8, 10, 'x', t=.05), f'arm_{n}_up'); ly2 = c.lay(lambda u, v, s=s, sh=sh: A(sh + A((s * (.18 + .46 * sn(u * 1.45)), (v - .5) * .72 * (.55 + .45 * sn(u * pi * .9 + .3)), .50 - 1.05 * u * u))), 6, 8, .13); gold(c, lambda b, ly2=ly2: b.sheet(ly2, 6, 8, 'x', t=.05), f'arm_{n}_up', 'bronze')
    # curved sword in the right hand, points forward
    hp = g.fist['R']
    def grip_(b): put(b, *hp, 0, 82, 0); b.tube([(0, 0, -.46), (0, 0, .50)], [.060, .060], 'x', 9); b.ball(0, 0, -.52, .11, .11, .11, 'x', 12, 8); b.ball(0, 0, .52, .16, .12, .06, 'x', 14, 8)
    def sword(b):
        put(b, *hp, 0, 82, 0); R_ = []
        for i in range(31): t = i / 30; z = .52 + 3.0 * t; k = float(np.clip((t - .22) / .78, 0, 1)); y = .52 * sn(k * pi * .92) ** 1.2; w = .060 + .115 * float(sm(np.float32(t), .25, .55)) * (1 - float(sm(np.float32(t), .82, 1.0))); w *= 1 if t < .92 else max(.05, (1 - t) / .08); R_.append([(-.030, y - w * .8, z), (-.036, y, z), (-.022, y + w * .75, z), (0, y + w, z), (.022, y + w * .75, z), (.036, y, z), (.030, y - w * .8, z)])
        loft(b, R_)
    gold(c, grip_, 'hand_R')
    gold(c, sword, 'hand_R', 'steel')
    wetpaint(c); base = hide(.014, wr=.9, wmask=lambda P, N: Giant.joints(P) * .8, red='#3a2018', vein='#0c0a0a', blot='#0b0908', blotk=.6, dirt=('#5a4a30', .9), rough=(.52, .30), groove='#050403')
    def skin(s, X):
        h, C, R = base(s, X); P = X['P']; Q = P + .20 * (np.stack([vn(P, 2.0, k) for k in range(3)], 1) - .5); q = s.cells(Q, X['area'], lambda P: .22, 11, 2); m = sm(fbm(P, .7, 3, 6), .54, .62); e = q['e'] * q['R']; g_ = (1 - sm(e, .004, .014)) * m; C = mix(C, srgb('#b07a22'), g_ * .9); ds = sm(X['N'][:, 2] + .8 * (fbm(P, 2, 4, 3) - .5), .55, .9); return h - .02 * g_, mix(C, srgb('#6a583a') * (.5 + fbm(P, 9, 3))[:, None], ds * .45), mix(R, .35, g_)
    c.skin_ = mouthwet(skin); c.dens = lambda P: 1 + 1.6 * sm(-P[:, 1], .25, .55) * (P[:, 2] > 5.25) * (np.abs(P[:, 0]) < .5)
