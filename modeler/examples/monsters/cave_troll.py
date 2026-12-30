from rbx import *



@monster(attack='swing', heavy=1.5, club=True, view=(-28, 3, 0), k=2.9, fz=4.4, fo=(0, -.35, .25))
def Cave_Troll(c):
    """heavy giant with tusks and warts"""
    M, B = '#454a38', '#6d6a50'; c.big, c.two = 2.9, True; c.r.seed(2); g = Giant(c, M, B, bulk=1.30, belly=.45, hunch=.95, arm=1.24, hand=1.40, foot=1.25, shoulder=1.16, neck=1.3, D='#3c3f30', grip=('R',)); g.muscles(abs_=False, ribs=False); hd = tuple(g.head + (0, -.16, -.10))
    with c.at((0, 0, 0), 1.25, hd):
        J = c.bone('jaw', (0, -.02, .0), (0, -.55, -.20), 'head'); H = 'head'; c.ell((0, .08, .34), (.36, .42, .34), M, H, .2); c.ell((0, -.14, .18), (.34, .36, .27), M, H, .14)
        for s in (-1, 1):
            c.cap((s * .06, -.50, .38), (s * .31, -.34, .47), .085, .095, M, H, .06); c.ell((s * .18, -.47, .295), (.085, .09, .060), M, H, .04, sub=True); c.reye((s * .165, -.395, .30), (s * .16, -1, -.05), .070, H, ('#ffb52e', '#7a3405'), slit=False, white='#6d5a34', iris_r=.62); c.chain([(s * .08, -.49, .27), (s * .18, -.485, .235), (s * .28, -.38, .25)], [.022, .032, .025], M, H, .03)
            c.ell((s * .27, -.36, .17), (.12, .13, .09), M, H, .07); c.chain([(s * .13, -.58, .19), (s * .23, -.52, .10), (s * .32, -.36, .0)], [.035, .05, .04], M, H, .05); c.ell((s * .105, -.585, .16), (.075, .075, .06), M, H, .04); c.ell((s * .070, -.665, .135), (.030, .05, .026), '#120606', H, .02, sub=True)
            c.chain([(s * .34, .04, .30), (s * .54, .16, .40), (s * .82, .34, .58)], [.12, .095, .02], M, H, .06, ((0, .9, .3), .42)); c.ell((s * .52, .07, .37), (.15, .05, .07), '#3a211c', H, .05, (0, s * -30, 0), sub=True); c.cap((s * .30, .0, .10), (s * .30, -.22, -.12), .13, .11, M, H, .10)
        c.chain([(0, -.46, .36), (0, -.565, .24), (0, -.61, .185)], [.055, .06, .075], M, H, .05); [c.cap((-.05, -.50, .30 + .05 * i), (.05, -.50, .30 + .05 * i), .02, .02, M, H, .02) for i in range(3)]
        snarl(c, H, J, M, .30, .58, .055, .02, (8, 7), (.10, .10), .30, wide=1.15); c.chain([(-.30, .04, -.06), (-.30, -.28, -.20), (-.17, -.52, -.31), (0, -.57, -.33), (.17, -.52, -.31), (.30, -.28, -.20), (.30, .04, -.06)], [.13, .12, .12, .13, .12, .12, .13], M, J, .10); c.ell((0, -.12, -.24), (.30, .34, .15), M, J, .14)
        for s in (-1, 1): c.tooth([(s * .20, -.47, -.27), (s * .26, -.60, -.10), (s * .30, -.62, .10), (s * .285, -.55, .29)], .072, J, old=.95, n=12)
        [c.stroke([(-.26 + .03 * i, -.5, .52 + .06 * i), (0, -.6, .47 + .07 * i), (.26 - .03 * i, -.5, .52 + .06 * i)], [.010, .024, .010], H) for i in range(5)]
        for s in (-1, 1): [c.stroke([(s * (.15 + .07 * i), -.65, .17 - .02 * i), (s * (.20 + .08 * i), -.6, .05 - .02 * i), (s * (.25 + .06 * i), -.5, -.08)], [.010, .022, .010], H) for i in range(3)]; [c.stroke([(s * .28, -.45, .30 - .04 * i), (s * .36, -.3, .33 - .09 * i), (s * .40, -.1, .34 - .13 * i)], [.006, .014, .006], H) for i in range(5)]; [c.stroke([(s * .09, -.5, .235 - .03 * i), (s * .18, -.55, .205 - .035 * i), (s * .28, -.5, .23 - .03 * i)], [.008, .014, .008], H) for i in range(2)]
    LTH = lambda P: srgb('#2e2014') * (.45 + 1.1 * fbm(P, 7, 4))[:, None]; IR = lambda P: srgb('#3a332c') * (.4 + 1.2 * fbm(P, 6, 4, 2))[:, None]; BN = lambda P: srgb('#8f7c56') * (.45 + .9 * fbm(P, 5, 4, 1))[:, None]
    for y, d, sd in ((-.80, -1, 3), (.66, 1, 5)): rag(c, [(0, y * .95, 2.98), (0, y * 1.10, 2.4), (0, y * 1.05, 1.62)], 1.05, .85, '#33261a', '#15100a', 'hips', 5, 9, .30, sd)
    c.kit(lambda b: b.sweep([(-.05, -.14), (.05, -.15), (.07, 0), (.05, .15), (-.05, .14)], [(.90 * cs(a), .02 + .80 * sn(a) - .05, 2.98 + .04 * sn(3 * a)) for a in np.arange(30) * pi / 15], (0, 0, 1), 'x', closed=True), LTH, 'hips', .8)
    for a in (-1.9, -1.57, -1.24): c.ball((.92 * cs(a), -.05 + .86 * sn(a), 2.96), (.13, .10, .15), BN, 'hips', .55, 14, 9)
    hp = A(g.fist['R']); ax_ = unit(A((.10, -1., -.42))); rr = random.Random(4); pa = [hp - ax_ * .75, hp - ax_ * .3, hp, hp + ax_ * .6, hp + ax_ * 1.25 + (0, 0, .03), hp + ax_ * 1.9, hp + ax_ * 2.45, hp + ax_ * 2.85]
    WD = lambda P: mix(srgb('#33241a') * (.35 + 1.2 * fbm(np.stack([(P - hp) @ ax_ * .5, P[:, 0] * 4, P[:, 2] * 4], 1), 1.6, 5, 2))[:, None], srgb('#120b07'), sm(fbm(P, 2.4, 4, 5), .50, .66) * .8); BK = lambda P: .055 * ridge(np.stack([(P - hp) @ ax_ * .5, P[:, 0] * 3.2, P[:, 2] * 3.2], 1), 2.0, 4, 1) + .02 * fbm(P, 9, 3)
    q = spline(pa, 4); c.kit(lambda b: b.tube([tuple(p) for p in q], list(np.interp(np.linspace(0, 1, len(q)), (0, .12, .3, .5, .75, .92, 1), (.105, .12, .13, .17, .27, .33, .20)) * (1 + .10 * np.sin(np.arange(len(q)) * 2.3))), 'x', 18), WD, 'hand_R', .85); c.hf[len(c.hd) - 1] = BK
    for i in range(9): t = rr.uniform(.62, .97); p = q[int(t * (len(q) - 1))]; u_ = unit(np.cross(ax_, A((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))))); r_ = .26; c.rhorn([p + u_ * r_ * .7, p + u_ * (r_ + .14) + ax_ * .03, p + u_ * (r_ + .33) + ax_ * .10], .075, 'hand_R', '#2c2620', '#a3957a', 5, 8)
    for i in range(3): u_ = unit(np.cross(ax_, A((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))))); p = q[int((.42 + .10 * i) * len(q))]; c.horn([p, p + u_ * .24 + ax_ * .08, p + u_ * .34 + ax_ * .22], .075, .045, WD, 'hand_R', 8, 0, .85); c.hf[len(c.hd) - 1] = BK
    gold(c, lambda b: [b.tube([tuple(p + (np.cross(ax_, A((0, 0, 1.))) * cs(a) + np.cross(ax_, np.cross(ax_, A((0, 0, 1.)))) * sn(a)) * r_) for a in np.arange(20) * pi / 10], [.035] * 20, 'x', 6, closed=True) for p, r_ in ((hp + ax_ * 1.05, .245), (hp + ax_ * 1.13, .255), (hp + ax_ * 2.05, .335))], 'hand_R', 'iron')
    for s, n in ((1, 'L'),): sh, el, wr = g.L; [c.rhorn([sh + (s * (.10 + .12 * i), dy, .26 - .10 * i), sh + (s * (.24 + .16 * i), dy * 1.2, .52 - .10 * i), sh + (s * (.30 + .20 * i), dy * 1.3, .80 - .14 * i)], .085, f'arm_{n}_up', '#2a2018', '#8f7c60', 6, 9) for i, dy in ((0, -.12), (1, .02), (0, .20))]
    wetpaint(c); c.P(lambda P, N, C: mix(C, srgb('#2d3324'), sm(N[:, 2], .1, .9) * .6)); c.skin_ = mouthwet(hide(.017, wr=1.5, wmask=lambda P, N: Giant.joints(P), warts=420, red='#5e3a30', blot='#20231a', blotk=.8, moss=('#3a4a1e', .80), dirt=('#1d1812', 1.3))); c.dens = lambda P: 1 + 1.2 * sm(-P[:, 1], .5, .9) * (P[:, 2] > 4.6) + .3 * (np.abs(P[:, 0]) > 1.15)
