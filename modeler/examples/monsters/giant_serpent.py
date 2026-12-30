from rbx import *



@monster(moves='serpent', view=(-24, 4, 0), k=3.0, fz=5.4, fo=(0, -.7, -.05), manx=.8)
def Giant_Serpent(c):
    """giant snake that rises out of its own coils"""
    M, B, D = '#3b4428', '#a59a68', '#12150c'; c.big, c.two, c.M = 3.2, True, M; c.res = 450; c.r.seed(12); c.bone('root', (0, .5, 0), (0, 0, 0)); C_ = []
    for a in np.linspace(0, 2 * pi * 1.62, 34): t = a / (2 * pi * 1.62); r = 2.15 - .95 * t; C_.append((r * cs(a + .6), .9 + r * .92 * sn(a + .6), .42 + .62 * sm(t, .45, .75)))
    e = C_[-1]; UPP = [(.0, .55, 1.70), (.0, .60, 2.65), (.0, .30, 3.65), (.0, -.10, 4.55), (.0, -.55, 5.10), (.0, -1.10, 5.25)]; tail = [(3.2, 2.9, .10), (3.05, 2.35, .20), (2.55, 2.0, .32)]; q = spline(tail + C_[:] + [(e[0] * .55, .78, 1.30)] + UPP, 2); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; L = s_[-1]; m = 78; u = np.linspace(0, L, m); q = np.stack([np.interp(u, s_, q[:, i]) for i in range(3)], 1); t = np.linspace(0, 1, m); r = np.interp(t, (0, .10, .30, .70, .90, 1), (.05, .22, .44, .50, .40, .30)); nb = 11; bi = []; pb = 'root'; k0 = int(m * .62)
    N_ = [f'coil{i + 1}' for i in range(5)] + [f'neck{i + 1}' for i in range(6)]; ed = list(np.linspace(0, k0, 6).astype(int)) + list(np.linspace(k0, m - 1, 7).astype(int)[1:])
    for i, n in enumerate(N_): c.bone(n, q[ed[i]], q[ed[i + 1]], 'root' if i <= 5 else N_[i - 1])
    bn = [N_[min(int(np.searchsorted(ed, i, 'right')) - 1, nb - 1)] for i in range(m - 1)]; c.chain([tuple(p) for p in q], list(r), M, bn, .06); hd = q[-1]; c.bone('head', hd, hd + (0, -1.4, -.05), N_[-1]); c.axis_q = q
    # hood behind the head
    for i in range(13): t_ = i / 12; p = lerp(A((0, .16, 3.95)), A((0, -.98, 5.26)), t_) + A((0, -.03, .10)) * sn(pi * t_); w_ = .70 * sn(pi * (.10 + .80 * t_)); c.ell(tuple(p), (w_ + .30, .20, .30), M, N_[-3 if t_ < .3 else -2 if t_ < .65 else -1], .30, (-62 + 42 * t_, 0, 0))
    with c.at((0, 0, 0), 1.25, tuple(hd)):
        J = c.bone('jaw', (0, -.12, -.12), (0, -.95, -.75), 'head'); H = 'head'; c.ell((0, -.18, .04), (.34, .40, .22), M, H, .14); c.ell((0, -.62, .03), (.27, .46, .17), M, H, .14); c.ell((0, -.98, -.01), (.18, .20, .13), M, H, .10)
        for s in (-1, 1):
            c.cap((s * .15, -.88, .11), (s * .30, -.36, .20), .035, .065, M, H, .05); c.ell((s * .275, -.58, .085), (.06, .10, .06), M, H, .03, sub=True); c.reye((s * .222, -.575, .085), (s * .90, -.55, .08), .075, H, ('#e8d23a', '#5a5a08'), iris_r=.97); c.ell((s * .30, -.20, -.02), (.12, .26, .15), M, H, .10); c.ell((s * .10, -1.12, .05), (.02, .04, .024), '#050505', H, .02, sub=True); c.ell((s * .20, -.90, .02), (.025, .05, .03), '#050505', H, .025, sub=True); [c.rhorn([(s * (.29 - .05 * i), -.42 + .16 * i, .22 + .02 * i), (s * (.34 - .05 * i), -.30 + .18 * i, .34 + .03 * i), (s * (.36 - .05 * i), -.12 + .20 * i, .40 + .03 * i)], .042, H, '#14160c', '#5a5636', 5, 8) for i in range(3)]
        U = [(0, -1.155, -.085), (.11, -1.10, -.085), (.20, -.84, -.075), (.265, -.50, -.07), (.31, -.14, -.12)]; Lw = [(0, -.72, -.86), (.10, -.70, -.82), (.17, -.54, -.65), (.235, -.32, -.42), (.29, -.08, -.20)]
        for s in (-1, 1): c.chain([(x * s, y, z) for x, y, z in U], [.05] * 5, B, H, .05); c.chain([(x * s, y, z) for x, y, z in Lw], [.05, .055, .06, .07, .08], B, J, .05); c.ell((s * .28, -.16, -.20), (.035, .10, .16), FL, H, .05, (18, 0, 0))
        c.chain([(0, .0, -.28), (0, -.30, -.52), (0, -.60, -.82)], [.20, .15, .10], B, J, .09); c.ell((0, -.58, -.07), (.20, .52, .045), FL, H, .03); c.ell((0, -.34, -.45), (.17, .42, .045), FL, J, .03, (-46, 0, 0)); c.ell((0, -.10, -.17), (.20, .13, .15), FL2, H, .05)
        for s in (-1, 1): c.ell((s * .105, -.98, -.10), (.055, .09, .06), FL, H, .04); c.tooth([(s * .105, -1.00, -.08), (s * .110, -1.03, -.34), (s * .105, -.95, -.60)], .045, H, old=.3, n=12)
        teeth(c, [(x * .85, y * .96, z - .02) for x, y, z in U[1:]], [.10] * 11, .018, H, (0, .35, -1)); teeth(c, [(x * .85, y * .96, z + .04) for x, y, z in Lw], [.14] + [.09] * 10, .018, J, (0, .5, 1))
        tb = c.bone('tongue', (0, -.40, -.36), (0, -1.5, -.45), J); c.chain([(0, -.40, -.42), (0, -.80, -.46), (0, -1.10, -.44)], [.045, .036, .028], '#1c0a0c', tb, .01, ((0, 0, 1), .5)); [c.chain([(0, -1.08, -.44), (s * .06, -1.28, -.42), (s * .16, -1.46, -.46)], [.026, .016, .007], '#1c0a0c', tb, .01) for s in (-1, 1)]
    ax = np.asarray(q); tr = cKDTree(ax); tg = np.gradient(ax, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); up0 = A((0, 0, 1.)); dn = np.repeat(-up0[None], m, 0); w = sm(tg[:, 2], .30, .85); w = np.maximum.accumulate(np.where(np.arange(m) < k0 * .8, 0, w))[:, None]; dn = dn * (1 - w) + A([[0, -1., 0]]) * w; dn = dn - tg * (dn * tg).sum(1, keepdims=True); dn /= np.linalg.norm(dn, axis=1, keepdims=True) + 1e-9; sd = np.cross(tg, dn); u_ = np.linspace(0, L, m)
    def par(P): d, i = tr.query(P, k=16, workers=3); j_ = np.argmin(d - r[i], 1); i = i[np.arange(len(P)), j_]; D_ = P - ax[i]; l = u_[i] + (D_ * tg[i]).sum(1); an = np.arctan2((D_ * sd[i]).sum(1), (D_ * dn[i]).sum(1)); return l.astype(F4), an.astype(F4)      # an = 0 on the belly
    hy = lambda P: (P[:, 1] < hd[1] + .15) & (P[:, 2] > 4.0)
    def paint(P, N, C): l, an = par(P); b = 1 - sm(np.abs(an), .75, 1.0); s_ = sm(np.cos(l * 4.2 + .8 * np.sin(l * .9)) + .9 * np.cos((np.abs(an) - pi) * 1.6) + .5 * (fbm(P, 1.8, 3, 1) - .5), .35, .75) * (1 - b) * ~hy(P); C = mix(C, srgb(B), b * .9 * ~hy(P)); C = mix(C, srgb(D), s_ * .92); return mix(C, srgb('#7d7a3a'), sm(np.abs(np.abs(an) - 1.25), .14, .02) * .5 * ~hy(P))
    wetpaint(c); c.P(paint); base = reptile(lambda P: .034 * (1 - .35 * hy(P)) * (1 - .3 * (P[:, 0] > 2.3)), dark='#0c0f08', groove='#080a05', dome=.30, var=.30, wr=.3, depth=1.2, rough=(.50, .22), dirt=('#2a2115', .55))
    def skin(s, X):
        h, C, R = base(s, X); l, an = par(X['P']); b = (1 - sm(np.abs(an), .74, .84)) * ~hy(X['P']); f = (l * 5.2) % 1; g = sm(f, 0, .10); h2 = .035 * (1 - f) * g + .004 * fbm(X['P'], 14, 3); C2 = X['col'] * (.55 + .55 * g * (.5 + .9 * fbm(X['P'], 3, 4)))[:, None]; return mix(h, h2, b), mix(C, C2, b), mix(R, .30, b)
    c.skin_ = mouthwet(skin); c.dens = lambda P: 1 + 1.7 * hy(P)
