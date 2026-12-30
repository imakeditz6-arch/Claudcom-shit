"""monsters.py: easy commands to sculpt realistic monsters. Everything here sits on giant.py (muscle body), rk.py (sculpting, skins, fur) and moves.py (animations)"""
import os, sys, time, random, math
import numpy as np
from giant import *
import giant as _g, rk
MON = {}; FL, FL2 = '#6e2f2a', '#3a1412'      # wet mouth
def monster(moves='two', view=(-28, 4, 0), attack='claws', goat=False, heavy=1., **k):
    """moves: 'two' (two legs, use Giant), 'dragon', 'croc', 'hydra' (four legs), 'rex', 'spider', 'serpent'.  attack (two legs): claws, slam, swing, pounce"""
    def d(f): MON[f.__name__] = (f, dict(k, moves=moves, view=view, attack=attack, goat=goat, heavy=heavy)); return f
    return d
real = monster
def teeth(c, curve, L, r, bone, d, n=9, jit=.15, lean=(0, 0, 0), old=.7):
    """row of teeth along a curve (one side, mirrored), L = lengths"""
    q = spline(curve, 10); m = len(L)
    for s in (-1, 1):
        for i, l in enumerate(L): x = q[int(round((i + .5) / m * (len(q) - 1)))] * (s, 1, 1); l = l * (1 + jit * c.r.uniform(-1, 1)); e = unit(A(d) + A(lean) * (s, 1, 1) + (0, .10 * c.r.uniform(-1, 1), 0)); c.tooth([x - e * .05, x + e * l * .55, x + e * l + (0, .10 * l, 0)], r * (l / max(L)) ** .5, bone, old=old, n=n)
def snarl(c, H, J, M, W, L, up, dn, n=(9, 8), tl=(.12, .11), gape=.32, lipc=None, tongue=True, big=(0, 1.5), wide=1.):
    """open angry mouth. W = half width, L = how far it sticks out, up = height of the upper lip, dn = height of the lower lip at the back"""
    lipc = lipc or M; arc = lambda w, l, z0, z1: [(w * sn(a), -l * cs(a) ** .8 if cs(a) > 0 else 0, z0 + (z1 - z0) * (1 - cs(a)) ** 1.5) for a in np.linspace(0, pi / 2, 8)]
    U = arc(W, L, up, up - .10 * L); D_ = arc(W * .94, L * .93, dn - gape, dn)
    for s in (-1, 1): c.chain([(x * s, y, z) for x, y, z in U], [.052 * wide] * 8, lipc, H, .045); c.chain([(x * s, y, z) for x, y, z in D_], [.055 * wide] * 8, lipc, J, .045)
    c.ell((0, -.42 * L, up + .035), (W * .86, L * .52, .05), FL, H, .04); c.ell((0, -.40 * L, dn - gape * .62), (W * .80, L * .54, .06), FL, J, .05, (-math.degrees(math.atan2(gape * .8, L)), 0, 0)); c.ell((0, .02 * L, (up + dn) / 2 - gape * .15), (W * .72, L * .25, gape * .62), FL2, H, .05)
    if tongue: c.chain([(0, -.10 * L, dn - gape * .30), (0, -.45 * L, dn - gape * .48), (0, -.72 * L, dn - gape * .62), (0, -.86 * L, dn - gape * .56)], [W * .34, W * .34, W * .28, W * .16], '#8a4440', J, .03, ((0, 0, 1), .42))
    ln = lambda m, b: [(1.0 if i not in b else 1.75) * (1 - .45 * i / m) for i in range(m)]
    teeth(c, [(x * .93, y * .95, z - .01) for x, y, z in U], [tl[0] * v for v in ln(n[0], (2,))], .030 * wide, H, (0, .06, -1)); teeth(c, [(x * .93, y * .95, z + .01) for x, y, z in D_], [tl[1] * v for v in ln(n[1], (1, 2))], .028 * wide, J, (0, .06, 1)); return U, D_
class Names(dict):
    def __missing__(s, k): raise ValueError(f'"{k}" is not known here. Use one of: ' + ' '.join(s))
HORN = Names(ram=[(.12, -.10, .49), (.44, -.02, .86), (.80, .16, .90), (1.06, .10, 1.18), (1.02, -.16, 1.56), (.86, -.40, 1.72)], bull=[(.13, -.03, .47), (.56, -.04, .64), (.86, -.16, .82), (.98, -.40, 1.12)], up=[(.15, -.13, .50), (.27, -.12, .96), (.30, .06, 1.32), (.24, .26, 1.62)], back=[(.14, -.10, .48), (.32, .16, .84), (.42, .54, .94), (.46, .92, .84)], short=[(.15, -.14, .47), (.24, -.24, .74), (.26, -.34, .90)], curl=[(.24, -.04, .52), (.54, .16, .66), (.72, .16, .32), (.62, -.12, .06), (.46, -.34, .12)])
EAR = Names(long=[(.34, .04, .30), (.54, .16, .40), (.82, .34, .58)], small=[(.30, .04, .30), (.38, .10, .36), (.46, .18, .44)], torn=[(.32, .04, .28), (.52, .14, .30), (.70, .28, .20)], wolf=[(.20, .08, .44), (.27, .11, .64), (.33, .14, .84)])
def face(c, g, kind='ogre', size=1.2, eyes='#ffb52e', glow=None, slit=False, brow=1., jaw=1., teeth=1., gape=.30, tusks=0., horns=None, ears=None, nose=None, chin=0, wrinkles=True, hornc=('#1a1410', '#7a6a50', '#d8c9a6'), third_eye=False):
    """a whole angry face on the body g. kind: ogre (wide, heavy), demon (sharp), skull (thin skin over bone), beast (long wolf mouth).
    eyes = colour, glow = 'red' 'orange' 'yellow' 'green' 'blue' ... for shining eyes; horns: ram bull up back short curl; ears: long small torn wolf; tusks 0..1.5; chin = number of chin spikes"""
    M = c.M; hd = tuple(g.head + (0, -.14, -.06)); fc_ = c.fcol = getattr(c, 'fcol', None) or M; c.face_at = A(hd); c.face_k = size
    with c.at((0, 0, 0), size, hd):
        J = c.bone('jaw', (0, -.02, .0), (0, -.55, -.20), 'head'); H = 'head'; b = brow; dark = '#120606'; K0, K1, K2 = hornc
        W, L, up, dn, ex = Names(ogre=(.30, .58, .055, .02, 1.), demon=(.235, .54, .045, .015, .85), skull=(.215, .44, .065, -.01, .72), beast=(.20, .60, .03, .0, .8))[kind]
        if kind == 'beast':
            c.ell((0, .02, .26), (.32, .40, .29), M, H, .2); c.ell((0, -.26, .20), (.25, .30, .20), M, H, .14); c.box((0, -.62, .10), (.135, .34, .115), .09, M, H, .12, (5, 0, 0)); c.ell((0, -.90, .06), (.115, .12, .10), M, H, .06); c.ell((0, -1.005, .105), (.072, .060, .055), '#0a0808', H, .03)
            for s in (-1, 1): c.cap((s * .06, -.47, .285), (s * .23, -.28, .405), .050 * b, .075 * b, M, H, .05); c.ell((s * .25, -.26, .12), (.13, .19, .12), M, H, .09); c.cap((s * .09, -.88, .12), (s * .11, -.48, .20), .035, .045, M, H, .04); c.ell((s * .050, -1.045, .100), (.022, .030, .018), '#020101', H, .015, sub=True)
            U = [(.0, -.955, -.005), (.075, -.93, -.01), (.125, -.78, .005), (.145, -.55, .02), (.19, -.30, .02)]; Lw = [(.0, -.84, -.33), (.06, -.82, -.325), (.10, -.68, -.27), (.13, -.45, -.18), (.18, -.24, -.08)]
            for s in (-1, 1): c.chain([(x * s, y, z) for x, y, z in U], [.036, .042, .045, .05, .06], '#171212', H, .035); c.chain([(x * s, y, z) for x, y, z in Lw], [.040, .044, .048, .055, .07], '#171212', J, .035); wrinkles and [c.stroke([(s * .05, -.90 + .07 * i, .19), (s * .13, -.86 + .07 * i, .13), (s * .15, -.83 + .07 * i, .06)], [.008, .018, .008], H) for i in range(6)]
            c.chain([(0, -.18, -.14), (0, -.50, -.27), (0, -.80, -.385)], [.14 * jaw, .105 * jaw, .065], M, J, .08); c.ell((0, -.55, .015), (.105, .36, .035), FL, H, .03); c.ell((0, -.50, -.215), (.10, .33, .035), FL, J, .03, (-24, 0, 0)); c.ell((0, -.20, -.06), (.13, .12, .10), FL2, H, .04); c.chain([(0, -.24, -.10), (0, -.50, -.17), (0, -.72, -.255), (0, -.83, -.29)], [.085, .08, .065, .035], '#8a4440', J, .02, ((0, 0, 1), .38))
            globals()['teeth'](c, [(x * .92, y * .985, z - .015) for x, y, z in U], [v * teeth for v in (.07, .08, .20, .09, .10, .11, .13, .11, .08)], .030, H, (0, .08, -1)); globals()['teeth'](c, [(x * .90, y * .985, z + .02) for x, y, z in Lw], [v * teeth for v in (.06, .17, .08, .09, .10, .11, .09, .07)], .027, J, (0, .02, 1)); ey, er = (.140, -.360, .245), .062
        else:
            k = ex; c.ell((0, .08, .34), (.36 * k + .02, .42 * k + .04, .34 * k + .02), M, H, .2 * k); c.ell((0, -.14, .18), (.34 * k, .36 * k, .27), M, H, .14 * k)
            for s in (-1, 1):
                c.cap((s * .05, -.50 * k - .03, .375), (s * .30 * k, -.33 * k, .475), .080 * b * k, .092 * b * k, M, H, .055); c.ell((s * .17 * k, -.45 * k - .02, .29), (.085, .09, .058), M if kind != 'skull' else '#1a1210', H, .038, sub=True); c.ell((s * .26 * k, -.36 * k, .17), (.115 * k, .13 * k, .08), M, H, .06)
                if kind == 'skull': c.ell((s * .20, -.22, .07), (.045, .11, .085), M, H, .06, sub=True); c.ell((s * .24, .03, .60), (.10, .16, .10), M, H, .10, sub=True); [c.chain([(s * (.12 + .045 * i), -.42 + .10 * i, .03), (s * (.12 + .05 * i), -.42 + .10 * i, -.12 + .02 * i), (s * (.12 + .045 * i), -.38 + .10 * i, -.27 + .06 * i)], [.010, .006, .010], '#6a3a36', H, .012) for i in range(3)]
                else: c.chain([(s * .12 * k, -.58 * k, .19), (s * .22 * k, -.52 * k, .10), (s * .31 * k, -.36 * k, .0)], [.035, .05 * k, .04], M, H, .05)
                nk = nose or ('skull' if kind == 'skull' else 'wide' if kind == 'ogre' else 'sharp')
                if nk == 'wide': c.ell((s * .105, -.585, .16), (.075, .075, .06), M, H, .04); c.ell((s * .070, -.665, .135), (.030, .05, .026), dark, H, .02, sub=True)
                elif nk == 'sharp': c.ell((s * .055, -.535 * (k / .85), .165), (.042, .055, .04), M, H, .03); c.ell((s * .042, -.585 * (k / .85), .150), (.020, .04, .024), dark, H, .015, sub=True)
                else: c.ell((s * .030, -.40, .17), (.020, .06, .040), '#0a0504', H, .012, sub=True)
            if nk == 'wide': c.chain([(0, -.46, .36), (0, -.565, .24), (0, -.61, .185)], [.055, .06, .075], M, H, .05)
            elif nk == 'sharp': c.chain([(0, -.44 * k / .85, .34), (0, -.545 * k / .85, .23), (0, -.565 * k / .85, .175)], [.045, .045, .05], M, H, .04)
            else: c.cap((0, -.37, .34), (0, -.385, .20), .026, .024, M, H, .03)
            wd = dict(ogre=1.15, demon=.95, skull=.55)[kind]; n = dict(ogre=(8, 7), demon=(8, 8), skull=(12, 11))[kind]; tl = dict(ogre=(.10, .10), demon=(.13, .12), skull=(.095, .095))[kind]; snarl(c, H, J, M, W, L, up, dn, n, tuple(t * teeth for t in tl), gape, wide=wd); jr = dict(ogre=.125, demon=.088, skull=.054)[kind] * jaw; z0 = -.02 - gape
            c.chain([(-W, .04, -.05), (-W * 1.0, -.28 * k, z0 + .11), (-W * .57, -.52 * L / .58, z0 + .01), (0, -.57 * L / .58, z0 - .01), (W * .57, -.52 * L / .58, z0 + .01), (W, -.28 * k, z0 + .11), (W, .04, -.05)], [jr] * 7, M, J, .08); c.ell((0, -.10, -.22), (W * .96, .30 * k, .13 * jaw), M, J, .11); ey, er = {'ogre': (.165, -.395, .30), 'demon': (.140, -.365, .29), 'skull': (.112, -.275, .30)}[kind], dict(ogre=.070, demon=.062, skull=.040)[kind]
            if wrinkles: [c.stroke([(-.24 * k + .03 * i, -.5, .50 + .06 * i), (0, -.6, .45 + .07 * i), (.24 * k - .03 * i, -.5, .50 + .06 * i)], [.010, .024, .010], H) for i in range(4)]; [c.stroke([(s * (.14 + .07 * i) * k, -.65, .17 - .02 * i), (s * (.19 + .08 * i) * k, -.6, .05 - .02 * i), (s * (.24 + .06 * i) * k, -.5, -.08)], [.010, .022, .010], H) for i in range(3) for s in (-1, 1)]; [c.stroke([(s * .28 * k, -.45, .30 - .04 * i), (s * .36 * k, -.3, .33 - .09 * i), (s * .40 * k, -.1, .34 - .13 * i)], [.006, .014, .006], H) for i in range(4) for s in (-1, 1)]
        dk = '#%02x%02x%02x' % tuple(int(int(eyes[i:i + 2], 16) * .45) for i in (1, 3, 5)); E = [(A(ey) * (s, 1, 1), s) for s in (-1, 1)] + ([(A((0, ey[1] - .06, ey[2] + .24)), 0)] if third_eye else [])
        for p, s in E:
            if glow: c.ball(tuple(p), er * .95, eyes, H, neon=glow)
            else: c.reye(tuple(p), (s * .16, -1, -.05), er, H, (eyes, dk), slit=slit, white='#5a4a32', iris_r=.70 if kind != 'beast' else 1.2)
            if s: c.chain([(p[0] - s * .085, p[1] - .085, p[2] - .035), (p[0] + s * .005, p[1] - .09, p[2] - .068), (p[0] + s * .10, p[1] + .01, p[2] - .05)], [.020, .029, .022], M, H, .028)
        for s in (-1, 1):
            if horns: c.rhorn([tuple(A(p) * (s, 1, 1)) for p in (HORN[horns] if isinstance(horns, str) else horns)], .15 if horns != 'short' else .11, H, K0, K1, 18, 16, tip=K2, depth=.09)
            if ears: E_ = EAR[ears]; w = ears == 'wolf'; c.chain([tuple(A(p) * (s, 1, 1)) for p in E_], [.12, .095, .018] if not w else [.14, .10, .018], M, H, .06, ((0, 1, .2 * (not w)), .42)); m = A(E_[1]) * (s, 1, 1) - (0, .07, .02); c.ell(tuple(m), (.13, .05, .07) if not w else (.065, .05, .15), '#2a1614', H, .05, (0, s * (-30 if not w else 14), 0), sub=True)
            if tusks: c.tooth([(s * W * .72, -.47 * L / .58, z0 + .07), (s * W * .88, -.60 * L / .58, z0 + .20 * tusks), (s * W * 1.0, -.62 * L / .58, z0 + .40 * tusks), (s * W * .95, -.55 * L / .58, z0 + .60 * tusks)] if kind != 'beast' else [(s * .10, -.74, -.27), (s * .20, -.80, -.20), (s * .26, -.80, .02 * tusks), (s * .25, -.74, .22 * tusks)], .072 if kind == 'ogre' else .055, J, old=.95, n=12)
        [c.rhorn([(0, -.52 * L / .58 + .10 * i, -.09 - gape), (0, -.60 * L / .58 + .10 * i, -.21 - gape), (0, -.58 * L / .58 + .12 * i, -.35 - gape + .06 * i)], .05 - .008 * i, J, K0, K1, 5, 9) for i in range(int(chin))]
def spikes(c, g, shoulders=0, arms=0, back=0, knees=0, L=.45, r=.085, col=('#1a1410', '#7a6a50')):
    """rows of horn spikes; the numbers say how many"""
    for s, n in ((-1, 'R'), (1, 'L')):
        sh, el, wr = getattr(g, n)
        for a in np.linspace(.05, .95, shoulders) if shoulders else (): p = c.proj([sh + (s * .5 * cs(a), .10, .5 * sn(a))], .05)[0]; d = unit(A((s * cs(a), .1, sn(a) + .3))); c.rhorn([p, p + d * L * .5, p + d * L + (0, 0, .10)], r, f'arm_{n}_up', *col, 6, 9)
        for t in np.linspace(.12, .85, arms) if arms else (): p = A(c.proj([el + (wr - el) * t + (s * .1, .4, 0)], .03)[0]); c.rhorn([p, p + (s * .03, .27 * L, .13 * L), p + (s * .04, .55 * L, .35 * L)], r * .6, f'arm_{n}_low', *col, 5, 8)
        if knees: p = A(c.proj([c.bones[f'leg_{n}_low'][0] + (0, -.6, .05)], .04)[0]); c.rhorn([p, p + (0, -.4 * L, .1), p + (0, -.7 * L, .3 * L)], r * .8, f'leg_{n}_low', *col, 5, 8)
    for t in np.linspace(0, 1, back) if back else (): p = A(c.proj([g.ch(0, 1.2, 5.0 - 2.0 * t)], .05)[0]); q = L * (1 - .35 * t); c.rhorn([p, p + (0, .4 * q, .2 * q), p + (0, .8 * q, .6 * q)], r, 'chest' if t < .5 else 'spine', *col, 6, 9)
def tail_(c, L=1., r=.21, tip='claw', col=None):
    """long tail with 5 bones; tip: claw, club or None"""
    T = [(0, .42, 2.85), (0, 1.15, 2.25), (.15 * L, 1.15 + .85 * L, 1.55), (.45 * L, 1.15 + 1.75 * L, 1.15), (.95 * L, 1.15 + 2.55 * L, 1.30), (1.45 * L, 1.15 + 3.05 * L, 1.85)]; pb = 'hips'; q = spline(T, 3)
    for i in range(5): pb = c.bone(f'tail{i + 1}', T[i], T[i + 1], pb)
    c.chain([tuple(z) for z in q], list(np.linspace(r, r * .22, len(q))), col or c.M, [f'tail{min(i // 3 + 1, 5)}' for i in range(len(q) - 1)], .2); e = A(T[-1])
    if tip == 'claw': [c.claw([e, e + A(d) * .5, e + A(d)], .07, 'tail5', '#070505', '#3a2c26') for d in ((.25, .15, .42), (.40, .05, .16), (.02, .30, .20))]
    if tip == 'club': c.ell(tuple(e), (.26, .30, .24), col or c.M, 'tail5', .10); [c.rhorn([e + A(d) * .18, e + A(d) * .36, e + A(d) * .55], .07, 'tail5', '#1a1410', '#7a6a50', 5, 8) for d in ((1, 0, .2), (-1, 0, .2), (0, .3, 1), (0, 1, .1), (.6, .5, .6), (-.6, .5, .6))]
def wings(c, skin='#4a1710', bone='#2a1512', size=1.):
    """bat wings with real finger bones"""
    M = bone; X = 'chest'
    for s, n in ((-1, 'R'), (1, 'L')):
        z = lambda p: A((s * (.42 + (p[0] - .42) * size), .42 + (p[1] - .42) * size, 4.85 + (p[2] - 4.85) * size)); r0, r1, r2 = z((.42, .42, 4.85)), z((1.75, 1.05, 6.35)), z((3.10, 1.15, 6.75)); w1 = c.bone(f'wing_{n}1', r0, r1, X); w2 = c.bone(f'wing_{n}2', r1, r2, w1); tips = [z(p) for p in ((5.6, 1.2, 5.65), (5.1, 1.35, 3.9), (4.0, 1.45, 2.65), (2.65, 1.45, 2.05))]
        c.cap(r0, r1, .20, .12, M, w1, .16); c.cap(r1, r2, .12, .085, M, w2, .06); c.ell(r1, .15, M, w1, .06); c.ell(r2, .12, M, w2, .05); c.claw([r2 + (0, 0, .05), r2 + (s * .06, -.12, .30), r2 + (s * -.02, -.34, .42)], .075, w2, '#070505', '#3a2c26'); fs = []
        for i, t in enumerate(tips): b = c.bone(f'wing_{n}f{i + 1}', r2, t, w2); m_ = (r2 + t) / 2 + A((s * .28, 0, .42 - .1 * i)); q = spline([r2, m_, t], 7); c.chain([tuple(v) for v in q], list(np.linspace(.080, .018, len(q))), M, b, .03); fs.append((q, b)); c.claw([t, t + unit(t - m_) * .10, t + unit(t - m_) * .2], .022, b, '#070505', '#3a2c26', 6)
        L = fs + [(spline([r1, (r0 + r1) / 2 + (s * .05, .02, -.35), A((s * .50, .50, 3.35))], 7), w1)]
        for i in range(4):
            (qa, ba), (qb, bb) = L[i], L[i + 1]
            def fn(u, v, qa=qa, qb=qb, r2=r2): m = len(qa) - 1; f = v * m; j = min(int(f), m - 1); a_ = qa[j] + (qa[j + 1] - qa[j]) * (f - j); m = len(qb) - 1; f = v * m; j = min(int(f), m - 1); e = qb[j] + (qb[j + 1] - qb[j]) * (f - j); p = a_ + (e - a_) * u; sag = 4 * u * (1 - u); return p + (r2 - p) * .16 * sag * v + A((0, .22 * sag * v ** .7, 0))
            c.wing(fn, 9, 12, lambda P: srgb(skin) * (.35 + 1.1 * fbm(P, 1.6, 5, 2) + .5 * sm(ridge(P, 1.8, 3, 1), .88, .97))[:, None], [ba, bb], .035, .55); c.hf[len(c.hd) - 1] = lambda P: .035 * ridge(P, 1.5, 4, 1) + .010 * fbm(P, 9, 3)
def loincloth(c, col='#33261a', front=True, back=True, L=1.4, w=.85, belt='leather', k=1.):
    """ragged cloth and a belt. belt: leather, iron, gold, bronze or None. k = wider for fat monsters"""
    for y, on, sd in ((-.62, front, 3), (.60, back, 5)):
        if on: rag(c, [(0, y * k, 2.96), (0, y * 1.14 * k, 2.96 - L * .45), (0, y * 1.05 * k, 2.96 - L)], w * k, w * .8 * k, col, '#0c0806', 'hips', 5, 9, .30, sd)
    fn = lambda b: b.sweep([(-.05, -.13), (.05, -.14), (.07, 0), (.05, .14), (-.05, .13)], [(.76 * k * cs(a), .04 + .62 * k * sn(a), 2.97 + .03 * sn(3 * a)) for a in np.arange(30) * pi / 15], (0, 0, 1), 'x', closed=True)
    if belt == 'leather': c.kit(fn, lambda P: srgb('#2e2014') * (.45 + 1.1 * fbm(P, 7, 4))[:, None], 'hips', .8)
    elif belt: gold(c, fn, 'hips', belt)
def weapon(c, g, kind='club', L=1., side='R'):
    """in the fist (make the body with grip=('R',)). kind: club, sword, axe, hammer"""
    hp = A(g.fist[side]); ax = unit(A((.10, -1., -.42))); up = unit(np.cross(np.cross(ax, A((0, 0, 1.))), ax)); sd = np.cross(ax, up); hb = 'hand_' + side; rr = random.Random(4); at = lambda t, u=0., v=0.: hp + ax * t + up * u + sd * v
    WD = lambda P: mix(srgb('#33241a') * (.35 + 1.2 * fbm(np.stack([(P - hp) @ ax * .5, P[:, 0] * 4, P[:, 2] * 4], 1), 1.6, 5, 2))[:, None], srgb('#120b07'), sm(fbm(P, 2.4, 4, 5), .50, .66) * .8); BK = lambda P: .055 * ridge(np.stack([(P - hp) @ ax * .5, P[:, 0] * 3.2, P[:, 2] * 3.2], 1), 2.0, 4, 1) + .02 * fbm(P, 9, 3)
    if kind == 'club':
        q = spline([at(-.75), at(-.3), at(0), at(.6 * L), at(1.25 * L), at(1.9 * L), at(2.45 * L), at(2.85 * L)], 4); c.kit(lambda b: b.tube([tuple(p) for p in q], list(np.interp(np.linspace(0, 1, len(q)), (0, .12, .3, .5, .75, .92, 1), (.105, .12, .13, .17, .27, .33, .20)) * (1 + .10 * np.sin(np.arange(len(q)) * 2.3))), 'x', 18), WD, hb, .85); c.hf[len(c.hd) - 1] = BK
        for i in range(9): t = rr.uniform(.62, .97); p = q[int(t * (len(q) - 1))]; u = unit(np.cross(ax, A((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))))); c.rhorn([p + u * .18, p + u * .40 + ax * .03, p + u * .59 + ax * .10], .075, hb, '#2c2620', '#a3957a', 5, 8)
        return
    e = dict(sword=.55, axe=2.3 * L, hammer=2.2 * L)[kind]; c.kit(lambda b: b.tube([tuple(at(t)) for t in np.linspace(-.6, e, 12)], [.10] * 12, 'x', 12), WD, hb, .85); c.hf[len(c.hd) - 1] = BK
    def slab(b, O, z0, z1, th):      # flat shape: O = outline (along, up), thin at the border
        n = len(O); m = np.mean(O, 0); P = [tuple(at(m[0], m[1], th))] + [tuple(at(*(m + (A(o) - m) * .62), th)) for o in O] + [tuple(at(*o)) for o in O] + [tuple(at(*(m + (A(o) - m) * .62), -th)) for o in O] + [tuple(at(m[0], m[1], -th))]; F = []
        for i in range(n): j = (i + 1) % n; F += [(0, 1 + i, 1 + j), (1 + i, 1 + n + i, 1 + n + j, 1 + j), (1 + n + i, 1 + 2 * n + i, 1 + 2 * n + j, 1 + n + j), (1 + 2 * n + i, 1 + 3 * n, 1 + 2 * n + j)]
        flat(b, P, F)
    if kind == 'sword': Z = 3.2 * L; gold(c, lambda b: slab(b, [(.55, .17), (Z * .45, .15), (Z * .80, .22), (Z, .0), (Z * .84, -.16), (Z * .5, -.13), (.55, -.17)], 0, 0, .055), hb, 'steel'); gold(c, lambda b: b.tube([tuple(at(.52, u)) for u in np.linspace(-.42, .42, 9)], [.06, .075, .08, .085, .09, .085, .08, .075, .06], 'x', 10), hb, 'iron')
    if kind == 'axe':
        for s in (1, -1): gold(c, lambda b, s=s: slab(b, [(e - .62, .06 * s), (e - .75, .55 * s), (e - .95, .95 * s), (e - .30, 1.12 * s), (e + .32, .92 * s), (e + .10, .52 * s), (e - .02, .06 * s)][::s], 0, 0, .10), hb, 'steel')
        gold(c, lambda b: b.tube([tuple(at(t)) for t in (e - .75, e - .3, e + .12)], [.15, .17, .13], 'x', 14), hb, 'iron')
    if kind == 'hammer': gold(c, lambda b: b.tube([tuple(at(e, u)) for u in (-.85, -.84, -.60, -.56, .56, .60, .84, .85)], [.30, .42, .42, .34, .34, .42, .42, .30], 'x', 14), hb, 'iron')
def skin(c, kind='hide', **k):
    """kind: hide (bare skin; pore, warts, wr = folds, red, vein, blot, dirt, moss), scales (rad = scale size), fur (cols = dark, middle, light), stone (kind, glow, moss), lava (hide with glowing cracks; hot = colour)"""
    wetpaint(c); wm = lambda P, N: Giant.joints(P); n = c.face_at
    if kind == 'scales': r = k.pop('rad', .06); c.skin_ = mouthwet(reptile(r if callable(r) else (lambda P: r * (.7 + .6 * vn(P, 1.3, 1))), wmask=wm, **k))
    elif kind == 'stone': c.skin_ = mouthwet(stone(**k))
    elif kind == 'fur': fur_(c, **k)
    elif kind == 'lava':
        hot = k.pop('hot', '#ff5a0a'); hot2 = k.pop('hot2', '#ffd060'); base = hide(.017, **{**dict(wr=1.0, wmask=wm, red='#4a1510', blot='#0c0706', blotk=.9, vein='#120606', dirt=('#0c0908', 1.6), rough=(.58, .34)), **k})
        def lava(s, X): h, C, R = base(s, X); P = X['P']; Q = P + .22 * (np.stack([vn(P, 2.0, i) for i in range(3)], 1) - .5); c_ = s.cells(Q, X['area'], lambda P: .13 + .10 * vn(P, 1.2, 2), 11, 2); m = sm(fbm(P, .75, 3, 1), .47, .62) * (1 - s._wet) * (P[:, 2] < n[2] - .2); e = c_['e'] * c_['R'] / .15; g_ = (1 - sm(e, .015, .085)) * m; gl = (1 - sm(e, .05, .38)) * m; C = mix(C, srgb(hot) * .25, gl * .75); C = mix(C, srgb(hot), g_); C = mix(C, srgb(hot2), g_ ** 4 * .9); return h - .045 * g_ + .012 * gl, C, mix(R, .8, g_)
        c.skin_ = mouthwet(lava)
    else: c.skin_ = mouthwet(hide(**{**dict(pore=.017, wr=1.3, wmask=wm), **k}))
    c.dens = lambda P: 1 + 1.3 * sm(n[1] + .05 - P[:, 1], 0, .35) * (P[:, 2] > n[2] - .7) * (np.abs(P[:, 0]) < .8) - .35 * (np.abs(P[:, 0]) > 1.9) * (P[:, 1] > .8)
def fur_(c, cols=('#0c0a09', '#2b2723', '#7a7064'), L=.30, n=3200, bare='#2a2220', chest=True):
    nk = c.face_at; k = c.face_k; snout = lambda P: sm(nk[1] - .30 * k - P[:, 1], 0, .2) * (P[:, 2] > nk[2] - .75); arm_ = lambda P: np.abs(P[:, 0]) > 1.15
    def flow(P, N): f = np.zeros((len(P), 3), F4); f[:, 2] = -1; f[:, 1] = .35; h = sm(P[:, 2], nk[2] - .35, nk[2] + .05) * (P[:, 1] < nk[1] + .6); f = mix(f, np.repeat(A([[0, 1.0, .15]], F4), len(P), 0) + np.stack([.5 * np.sign(P[:, 0]), 0 * P[:, 0], 0 * P[:, 0]], 1).astype(F4), h); tl = sm(P[:, 1], .8, 1.0) * (P[:, 2] < 3.2); return mix(f, np.repeat(A([[0, .35, -1]], F4), len(P), 0), tl)
    nude = lambda P, N: np.clip(chest * sm(-P[:, 1], .15, .45) * sm(-N[:, 1], .15, .55) * sm(P[:, 2], 3.1, 3.35) * (1 - sm(P[:, 2], 4.55, 4.8)) * (np.abs(P[:, 0]) < .72) + (P[:, 2] < .30) + (np.abs(P[:, 0]) > 1.2) * (P[:, 2] < 2.5) + snout(P), 0, 1).astype(F4)
    def mask(P, N): z = P[:, 2]; m = .42 + .9 * sm(z, 4.5, 5.0) + .8 * sm(P[:, 1], .1, .4) + .6 * arm_(P) * (z < 3.9) + .5 * ((z < 1.9) & (z > .8)) + 1.4 * (P[:, 1] > .85); return m * (1 - sm(nude(P, N), .2, .5)) * (1 - snout(P)) * (z > .35) * (1 - .985 * (z > nk[2] + .55 * k)) * (1 - .97 * ((P[:, 1] < nk[1] - .10) & (z > nk[2] - .15)))
    ln = lambda P: L * (1 + 1.0 * sm(P[:, 2], 4.4, 5.0) * (P[:, 1] > nk[1] - .05) * (P[:, 2] < nk[2] + .75) + .5 * (P[:, 1] > .85) + .3 * arm_(P) * sm(3.9 - P[:, 2], 0, .5))
    cards(c, n, mask, ln, .20, flow, cols, .34, .30, 3, light=lambda P, N: .15 * sm(P[:, 2], 4.2, 5.2)); cards(c, n // 2, lambda P, N: mask(P, N) * (sm(P[:, 2], 4.2, 4.7) + (P[:, 1] > .85)) + 1e-6, lambda P: ln(P) * 1.35, .17, flow, cols, .55, .35, 7, light=lambda P, N: .15); c.skin_ = mouthwet(pelt(flow, cols, 1., nude, bare))
# ------------------------------------------------------------------ build
def build_monster(name, f):
    """sculpt -> game mesh -> skin pictures -> bones -> moves -> files -> preview"""
    import rbx, rshot, bk, nob; from PIL import Image; O = rbx.OPT; k = MON[name][1]; d = f'{O["OUT"]}/{name}'; os.makedirs(d + '/textures', exist_ok=True); t = time.time(); say = lambda *a: print(*a, f'({time.time() - t:.0f} s)', flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); c = Real(name); Real.now = c; c.big, c.two = 3., True; c.M = '#454a38'; c.face_at, c.face_k = A((0, -.5, 5.4)), 1.; f(c); h = float(k.get('height', 0)); c.big = h / 6.2 if h else c.big; size = int(O.get('size') or 1024); say('sculpted', len(c.pr), 'soft shapes,', len(c.hd), 'hard pieces')
    if O['Q']:
        c.res = int(c.res * .60); v, F = Creature.surface(c); obs = []
        def ob(n, P, F, col, r): m = bpy.data.meshes.new(n); m.from_pydata((A(P) * c.big).tolist(), [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new(n, m); bpy.context.scene.collection.objects.link(o); q = bpy.data.materials.new(n); q.use_nodes = True; b = q.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = r; m.materials.append(q); return o, m, q, b
        o, m, q, b = ob('clay', v, F.tolist(), None, .6); vn_ = np.empty(len(v) * 3, 'f4'); m.vertices.foreach_get('normal', vn_); C = np.asarray(c.base(np.asarray(v), vn_.reshape(-1, 3)), float); C = C[0] if isinstance(C, tuple) else C; a = m.attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(C[:, :3], 0, 1), np.ones(len(v))].ravel().astype('f4')); n = q.node_tree.nodes.new('ShaderNodeAttribute'); n.attribute_name = 'C'; q.node_tree.links.new(n.outputs[0], b.inputs['Base Color'])
        for h_ in c.hd:
            cc = np.clip((h_['col'](h_['P'][:1])[0] if callable(h_['col']) else rgb(h_['col'])), 0, 1); o, m, q, b = ob('h', h_['P'], [tuple(x) for x in h_['F'] if len(set(x)) > 2], None, .4); b.inputs['Base Color'].default_value = (*map(float, cc), 1)
            if h_['neon']: b.inputs['Emission Color'].default_value = (*map(float, cc), 1); b.inputs['Emission Strength'].default_value = 3
        hb = c.bones.get('head') or next((b for n_, b in c.bones.items() if n_.startswith('head')), None); fo_ = (c.face_at + (0, -.25, .15) if hasattr(c, 'fcol') or hb is None else A(hb[0]) + A(k.get('fo', (0, -.35, .25)))) * c.big; fd_ = c.big * (4.6 if hasattr(c, 'fcol') else k.get('fz', 5.)); I = []
        for i, (v_, fo) in enumerate(((k['view'], 0), ((-14 if hasattr(c, 'fcol') else k['view'][0], 3, 0), 1), ((170, 6, 0), 0))): keep = set(bpy.data.objects); p = f'{d}/q{i}.png'; rshot.picture(p, v_, 460, 520, 8, dict(k, exp=1.0, fd=fd_), man=not fo, focus=tuple(fo_) if fo else None); I.append(np.array(Image.open(p).convert('RGB'))); os.remove(p); [bpy.data.objects.remove(o_) for o_ in list(bpy.data.objects) if o_ not in keep]
        Image.fromarray(np.hstack(I)).save(f'{d}/{name}_quick.png'); say(f'  quick look (colours only, no skin detail yet): {d}/{name}_quick.png'); return
    c.build(d + '/textures', size); say('mesh, bones and skin pictures are ready'); obs = [o for o in bpy.data.objects if o.type == 'MESH']; ao = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; T = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs}; print('  triangles', T); [print('  WARNING', n, 'has more than 20000 triangles, Roblox will not import it: lower c.tris') for n, v in T.items() if v >= 20000]
    mv = animate(ao, name, c.big, k['moves'], **({} if k['moves'] in MOVES else dict(attack=k['attack'], goat=k['goat'], heavy=k['heavy'], club=15. if getattr(c, 'grip', None) or k.get('club') else 0.))); say('  moves:', ', '.join(mv))
    use(ao, bpy.data.actions[f'{name}_Attack']); bpy.context.scene.frame_set(1); p = f'{d}/{name}.png'; keep = set(bpy.data.objects); ao.animation_data.action = None; [setattr(b, 'matrix_basis', Mx()) for b in ao.pose.bones]; bpy.context.view_layer.update(); rshot.picture(p, k['view'], 900, 760, 24, k); I = [Image.open(p).convert('RGB')]; [bpy.data.objects.remove(o_) for o_ in list(bpy.data.objects) if o_ not in keep]
    for a, fr in (('Attack', .47), ('Walk', .25), ('Roar', .5)): use(ao, bpy.data.actions[f'{name}_{a}']); r = ao.animation_data.action.frame_range; bpy.context.scene.frame_set(int(r[0] + (r[1] - r[0]) * fr)); bpy.context.view_layer.update(); rshot.picture(p, k['view'], 450, 380, 10, k, man=False); I.append(Image.open(p).convert('RGB')); [bpy.data.objects.remove(o_) for o_ in list(bpy.data.objects) if o_ not in keep]
    S = Image.new('RGB', (1202, 761)); S.paste(I[0], (0, 0)); [S.paste(i.resize((300, 253)), (902, 254 * j)) for j, i in enumerate(I[1:])]; S.save(p); say(f'  picture: {p}')
    ao.animation_data.action = None; [setattr(b, 'matrix_basis', Mx()) for b in ao.pose.bones]; bpy.context.view_layer.update(); export_rig(ao, obs, name, d, mv); say('  files are in', d)
def export_rig(ao, obs, name, d, mv):
    """one fbx with the monster, one fbx for each move, one glb with everything"""
    sel = lambda L: ([o.select_set(False) for o in bpy.data.objects], [o.select_set(True) for o in L]); K = dict(use_selection=True, path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', add_leaf_bones=False, mesh_smooth_type='FACE'); os.makedirs(d + '/moves', exist_ok=True); sel([ao] + obs); bpy.ops.export_scene.fbx(filepath=f'{d}/{name}.fbx', bake_anim=False, **K); sc = bpy.context.scene
    for m in mv: ac = bpy.data.actions[f'{name}_{m}']; use(ao, ac); sc.frame_start, sc.frame_end = 1, int(ac.frame_range[1]); sel([ao]); bpy.ops.export_scene.fbx(filepath=f'{d}/moves/{name}_{m}.fbx', bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0., **K)
    ao.animation_data.action = None
    for m in mv: tr = ao.animation_data.nla_tracks.new(); tr.name = f'{name}_{m}'; tr.strips.new(tr.name, 1, bpy.data.actions[tr.name]); tr.mute = True
    sel([ao] + obs); bpy.ops.export_scene.gltf(filepath=f'{d}/{name}.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{d}/{name}.blend'); [print('  file:', os.path.relpath(os.path.join(r, x), d), f'{os.path.getsize(os.path.join(r, x)) / 1e6:.1f} MB') for r, _, F in os.walk(d) for x in sorted(F) if x.endswith(('.fbx', '.glb'))]
