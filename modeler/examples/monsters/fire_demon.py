from rbx import *



@monster(attack='claws', goat=True, view=(-24, 2, 0), k=3.3, fz=4.4, fo=(0, -.35, .35), manx=.45)
def Fire_Demon(c):
    """horned demon lord with wings, burnt skin and glowing cracks"""
    M, B = '#2a1512', '#3a1d17'; c.big, c.two = 3.3, True; c.r.seed(9); g = Giant(c, M, B, bulk=1.12, hunch=.45, arm=1.08, legs='goat', hand=1.2, shoulder=1.20, neck=1.15, D='#170c0b', clawc=('#070505', '#3a2c26')); g.muscles(); hd = tuple(g.head + (0, -.08, .02)); X = 'chest'
    with c.at((0, 0, 0), 1.10, hd):
        J = c.bone('jaw', (0, -.04, .02), (0, -.50, -.22), 'head'); H = 'head'; c.ell((0, .05, .36), (.29, .38, .32), M, H, .16); c.ell((0, -.16, .20), (.26, .32, .26), M, H, .12)
        for s in (-1, 1):
            c.cap((s * .04, -.475, .355), (s * .27, -.30, .50), .062, .085, M, H, .045); c.ell((s * .145, -.44, .285), (.080, .09, .050), M, H, .035, sub=True); c.ball((s * .135, -.375, .29), .058, '#ffb020', H, neon='yellow'); c.ell((s * .235, -.33, .17), (.085, .12, .060), M, H, .05); c.cap((s * .24, -.33, .15), (s * .20, -.38, -.02), .055, .04, M, H, .04); c.ell((s * .22, -.30, .02), (.05, .12, .09), M, H, .06, sub=True)
            c.ell((s * .055, -.535, .165), (.042, .055, .04), M, H, .03); c.ell((s * .042, -.585, .150), (.020, .04, .024), '#0a0403', H, .015, sub=True); c.chain([(s * .28, .04, .32), (s * .44, .16, .42), (s * .62, .36, .56)], [.09, .07, .012], M, H, .05, ((0, .9, .3), .4))
            c.rhorn([(s * .17, -.16, .58), (s * .44, -.02, .86), (s * .80, .16, .90), (s * 1.06, .10, 1.18), (s * 1.02, -.16, 1.56), (s * .86, -.40, 1.72)], .155, H, '#0c0908', '#5a4838', 20, 16, tip='#b8a688', depth=.10); c.rhorn([(s * .26, -.26, .50), (s * .42, -.34, .62), (s * .50, -.50, .80)], .055, H, '#0c0908', '#5a4838', 6, 9); c.rhorn([(s * .27, -.10, -.10), (s * .40, -.16, -.20), (s * .44, -.34, -.26)], .055, J, '#0c0908', '#5a4838', 6, 9)
        c.chain([(0, -.44, .34), (0, -.545, .23), (0, -.565, .175)], [.045, .045, .05], M, H, .04); snarl(c, H, J, M, .235, .54, .045, .015, (8, 8), (.13, .12), .34, wide=.95); c.chain([(-.26, .02, -.04), (-.25, -.28, -.21), (-.13, -.50, -.34), (0, -.56, -.37), (.13, -.50, -.34), (.25, -.28, -.21), (.26, .02, -.04)], [.10, .085, .085, .10, .085, .085, .10], M, J, .07); c.ell((0, -.10, -.22), (.22, .28, .12), M, J, .10); [c.rhorn([(0, -.56 + .10 * i, -.44), (0, -.62 + .10 * i, -.56), (0, -.60 + .12 * i, -.70 + .06 * i)], .05 - .008 * i, J, '#0c0908', '#5a4838', 5, 9) for i in range(3)]
        [c.stroke([(-.20, -.5, .46 + .055 * i), (0, -.6, .40 + .06 * i), (.20, -.5, .46 + .055 * i)], [.008, .02, .008], H) for i in range(4)]
        for s in (-1, 1): [c.stroke([(s * (.09 + .05 * i), -.65, .16), (s * (.14 + .06 * i), -.6, .07), (s * (.19 + .05 * i), -.5, -.04)], [.008, .016, .008], H) for i in range(3)]
    # wings with real finger bones
    MB = '#3b120d'
    for s, n in ((-1, 'R'), (1, 'L')):
        r0, r1, r2 = A((s * .42, .42, 4.85)), A((s * 1.75, 1.05, 6.35)), A((s * 3.10, 1.15, 6.75)); w1 = c.bone(f'wing_{n}1', r0, r1, X); w2 = c.bone(f'wing_{n}2', r1, r2, w1); tips = [A((s * 5.6, 1.2, 5.65)), A((s * 5.1, 1.35, 3.9)), A((s * 4.0, 1.45, 2.65)), A((s * 2.65, 1.45, 2.05))]
        c.cap(r0, r1, .20, .12, M, w1, .16); c.cap(r1, r2, .12, .085, M, w2, .06); c.ell(r1, .15, M, w1, .06); c.ell(r2, .12, M, w2, .05); c.claw([r2 + (0, 0, .05), r2 + (s * .06, -.12, .30), r2 + (s * -.02, -.34, .42)], .075, w2, '#070505', '#3a2c26'); fs = []
        for i, t in enumerate(tips): b = c.bone(f'wing_{n}f{i + 1}', r2, t, w2); m_ = (r2 + t) / 2 + A((s * .28, 0, .42 - .1 * i)); q = spline([r2, m_, t], 7); c.chain([tuple(z) for z in q], list(np.linspace(.080, .018, len(q))), M, b, .03); fs.append((q, b)); c.claw([t, t + unit(t - m_) * .10, t + unit(t - m_) * .2], .022, b, '#070505', '#3a2c26', 6)
        root = spline([r1, (r0 + r1) / 2 + (s * .05, .02, -.35), A((s * .50, .50, 3.35))], 7); L = [(q, b) for q, b in fs] + [(root, w1)]
        for i in range(4):
            (qa, ba), (qb, bb) = L[i], L[i + 1]
            def fn(u, v, qa=qa, qb=qb): m = len(qa) - 1; f = v * m; j = min(int(f), m - 1); a_ = qa[j] + (qa[j + 1] - qa[j]) * (f - j); m = len(qb) - 1; f = v * m; j = min(int(f), m - 1); e = qb[j] + (qb[j + 1] - qb[j]) * (f - j); p = a_ + (e - a_) * u; sag = 4 * u * (1 - u); return p + (r2 - p) * .16 * sag * v + A((0, .22 * sag * v ** .7, 0))
            c.wing(fn, 9, 12, lambda P, qa=qa, r2=r2: srgb('#4a1710') * (.35 + 1.1 * fbm(P, 1.6, 5, 2) + .5 * sm(ridge(P, 1.8, 3, 1), .88, .97))[:, None], [ba, bb], .035, .55); c.hf[len(c.hd) - 1] = lambda P: .035 * ridge(P, 1.5, 4, 1) + .010 * fbm(P, 9, 3)
    # spikes on shoulders, arms and back; tail
    for s, n in ((-1, 'R'), (1, 'L')):
        sh, el, wr = getattr(g, n)
        for a_, L_ in ((.05, .42), (.45, .55), (.85, .42)): p = c.proj([sh + (s * .5 * cs(a_), .12, .5 * sn(a_))], .05)[0]; d = unit(A((s * cs(a_), .1, sn(a_) + .3))); c.rhorn([p, p + d * L_ * .5, p + d * L_ + (0, 0, .10)], .085, f'arm_{n}_up', '#0c0908', '#4a3a2e', 6, 9)
        for i in range(4): t = .15 + .2 * i; p = c.proj([el + (wr - el) * t + (s * .1, .4, 0)], .03)[0]; c.rhorn([p, A(p) + (s * .03, .12, .06), A(p) + (s * .04, .26 - .03 * i, .16)], .05, f'arm_{n}_low', '#0c0908', '#4a3a2e', 5, 8)
    for i in range(7): p = c.proj([(0, 1.2, 5.0 - .30 * i)], .05)[0]; c.rhorn([p, A(p) + (0, .16, .08), A(p) + (0, .34 - .02 * i, .24)], .08, X if i < 4 else 'spine', '#0c0908', '#4a3a2e', 6, 9)
    T_ = [(0, .42, 2.85), (0, 1.15, 2.25), (.15, 2.0, 1.55), (.45, 2.9, 1.15), (.95, 3.7, 1.30), (1.45, 4.2, 1.85)]; pb = 'hips'; q = spline(T_, 3)
    for i in range(5): pb = c.bone(f'tail{i + 1}', T_[i], T_[i + 1], pb)
    c.chain([tuple(z) for z in q], list(np.linspace(.21, .045, len(q))), M, [f'tail{min(i // 3 + 1, 5)}' for i in range(len(q) - 1)], .2); e = A(T_[-1]); [c.claw([e, e + A(d) * .5, e + A(d)], .07, 'tail5', '#070505', '#3a2c26') for d in ((.25, .15, .42), (.40, .05, .16), (.02, .30, .20))]
    rag(c, [(0, -.62, 2.95), (0, -.70, 2.2), (0, -.62, 1.05)], .62, .50, '#200d0b', '#0a0404', 'hips', 5, 10, .30, 7); rag(c, [(0, .58, 2.95), (0, .70, 2.2), (0, .66, 1.15)], .72, .55, '#200d0b', '#0a0404', 'hips', 5, 10, .30, 8); IR = lambda P: srgb('#2b2622') * (.4 + 1.2 * fbm(P, 6, 4, 2))[:, None]
    c.kit(lambda b: b.sweep([(-.04, -.12), (.05, -.13), (.08, 0), (.05, .13), (-.04, .12)], [(.76 * cs(a), .06 + .58 * sn(a), 2.96) for a in np.arange(30) * pi / 15], (0, 0, 1), 'x', closed=True), IR, 'hips', .45); c.ball((0, -.58, 2.96), (.20, .10, .20), IR, 'hips', .4, 18, 11); c.ball((0, -.66, 2.96), (.09, .05, .09), '#ff8a1a', 'hips', neon='orange')
    wetpaint(c); base = hide(.017, wr=1.0, wmask=lambda P, N: Giant.joints(P), warts=0, red='#4a1510', blot='#0c0706', blotk=.9, vein='#120606', dirt=('#0c0908', 1.6), rough=(.58, .34))
    def lava(s, X):      # glowing cracks in burnt skin
        h, C, R = base(s, X); P = X['P']; Q = P + .22 * (np.stack([vn(P, 2.0, k) for k in range(3)], 1) - .5); c_ = s.cells(Q, X['area'], lambda P: .13 + .10 * vn(P, 1.2, 2), 11, 2); m = sm(fbm(P, .75, 3, 1), .50, .64) * (1 - s._wet) * (P[:, 2] < 5.35); e = c_['e'] * c_['R'] / .15; g_ = (1 - sm(e, .015, .085)) * m; gl = (1 - sm(e, .05, .38)) * m; C = mix(C, srgb('#5a0f04'), gl * .75); C = mix(C, srgb('#ff5a0a'), g_); C = mix(C, srgb('#ffd060'), g_ ** 4 * .9); return h - .045 * g_ + .012 * gl, C, mix(R, .8, g_)
    c.skin_ = mouthwet(lava); c.dens = lambda P: 1 + 1.4 * sm(-P[:, 1], .35, .75) * (P[:, 2] > 5.2) * (np.abs(P[:, 0]) < .7) - .35 * (np.abs(P[:, 0]) > 1.9) * (P[:, 1] > .8)
