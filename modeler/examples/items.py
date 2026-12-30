"""items to copy from. Build one:  python scripts/make.py examples/items.py Knight_Sword"""
from rbx import *




@item('Swords')
def Knight_Sword(b):
    b.blade(.62, 5.0, taper(.27, .20, 1, .16), th=.065, full=(.42, .26, 0, .62)); grip2(b, -.52, .42); g = both([(0, .40, 1), (.30, .42), (.75, .47), (1.02, .60), (1.16, .56), (1.17, .42), (1.05, .36), (.72, .30), (.28, .24), (0, .22, 1)], 8)
    b.relief(mov(g, 0, .14), rnd_(.13, .10), 'gold', 0, RR(.10)); b.relief(both([(0, .30, 1), (.20, .34), (.26, .52), (.16, .74), (0, .98, 1)]), rnd_(.125, .10), 'gold', 0, RR(.10)); gem_(b, 0, .60, .115, 'gem:ruby', y=.12, sz=1.2); [gem_(b, s * 1.10, .62, .05, 'gem:ruby', y=.10) for s in (-1, 1)]; filig(b, [(.30, .49), (.55, .52), (.85, .60), (1.0, .64)], .018, 'rgold', mov(g, 0, .14))
    b.lathe([(0, -.56), (.09, -.56), (.13, -.60), (.10, -.64), (.0, -.64)][::-1], 'gold', n=22); disc(b, 0, -.80, .20, .13, 'gold', rim='gold'); gem_(b, 0, -.80, .095, 'gem:ruby', y=.125); b.ball(0, 0, -1.02, .05, .05, .05, 'gold', 12, 8)


@item('Swords')
def Fire_Sword(b):
    L = shp([(-.18, .55, 1), (-.34, 1.0), (-.20, 1.45), (-.42, 1.95, 1), (-.26, 2.3), (-.16, 2.7), (-.36, 3.25, 1), (-.12, 3.6), (-.02, 4.1), (.16, 4.55), (.06, 5.3, 1), (.40, 4.55), (.34, 3.9), (.24, 3.45), (.44, 2.75, 1), (.30, 2.45), (.22, 2.0), (.42, 1.45, 1), (.36, 1.0), (.18, .55, 1)], 8)
    b.relief(L, bevel(.075, .13, .0), 'bsteel', 0, (.035, .13), 24, emat='neon:orange'); core = L.buffer(-.135).simplify(.004); b.relief(core, lambda d: .092, 'neon:lava', 0, (.03,), 30); b.relief(core.buffer(-.07), lambda d: .104, 'neon:yellow', 0, (.02,), 30)
    grip2(b, -.60, .34, .12, 'leather:dark', 'bsteel', 9); b.relief(both([(0, .30, 1), (.28, .30), (.62, .22), (.95, .36), (1.12, .78, 1), (.86, .62), (.70, .64), (.74, .98, 1), (.52, .74), (.36, .70), (.22, .86), (0, .82, 1)], 8), rnd_(.15, .11), 'bsteel', 0, RR(.11)); gem_(b, 0, .56, .15, 'neon:orange', 'gold', y=.145, n=10); [b.horn(spl([(s * .16, 0, )[:2], (s * .3, -.12), (s * .34, -.36)], 6, False) @ A([[1, 0, 0], [0, 0, 1]]) + (0, 0, -.62), .07, .008, 'gold') for s in (-1, 1)]; b.ball(0, 0, -.70, .15, .13, .13, 'bsteel', 18, 12); gem_(b, 0, -.70, .07, 'neon:orange', 'gold', y=.115)


@item('Swords')
def Leaf_Sword(b):
    L = both([(0, .72, 1), (.16, .85), (.34, 1.5), (.45, 2.3), (.40, 3.2), (.26, 4.2), (.10, 4.95), (0, 5.4, 1)], 10); b.relief(L, bevel(.075, .16, .0), 'green', 0, (.035, .16), 24, emat='edge'); b.tube([(0, 0, .7), (0, 0, 2.6), (0, 0, 4.9)], [.10, .085, .02], 'neon:lime', 8); [b.tube([(0, y * .07, z), (s * .13, y * .078, z + .20), (s * .28 * k, y * .035, z + .52)], [.028, .022, .008], 'neon:lime', 6) for s in (-1, 1) for y in (-1, 1) for z, k in ((1.3, 1), (1.9, 1.12), (2.5, 1.08), (3.1, .92), (3.7, .66))]
    b.lathe([(0, -.62)] + [(.115 + .018 * sn(q * 17) + .02 * q, -.62 + 1.1 * q) for q in np.linspace(0, 1, 14)] + [(0, .48)], 'wood:walnut', n=14, sharp=70); [b.tube([(.135 * cs(q * 9 + p), .125 * sn(q * 9 + p), -.60 + 1.1 * q) for q in np.linspace(0, 1, 40)], .024, 'cloth:moss', 6) for p in (0, pi)]
    for s in (-1, 1): b.horn(np.c_[spl([(s * .02, .50), (s * .40, .42), (s * .82, .52), (s * 1.04, .84), (s * .90, 1.08), (s * .74, .96), (s * .82, .84)], 6, False)][:, [0, 0, 1]] * (1, 0, 1), .13, .03, 'wood:walnut', 12); b.horn(np.c_[spl([(s * .02, .60), (s * .32, .66), (s * .46, .90), (s * .42, 1.16)], 6, False)][:, [0, 0, 1]] * (1, 0, 1), .08, .015, 'wood:walnut', 10)
    lf = shp([(0, 0, 1), (.11, .10), (.12, .24), (0, .44, 1), (-.12, .24), (-.11, .10)], 6)
    for x, y, z, a, k in ((.62, -.10, .50, -50, 1), (-.62, -.10, .50, 50, 1), (.95, -.06, .66, -75, .9), (-.95, -.06, .66, 75, .9), (.30, .10, .56, -20, .9), (-.30, .10, .56, 20, .9), (.78, .08, .52, -35, .8), (-.78, .08, .52, 35, .8), (.12, .05, -.66, -160, .9), (-.10, -.05, -.66, 150, .8)): b.relief(mov(rot(sa.scale(lf, k, k, origin=(0, 0)), a), x, z), rnd_(.022, .03), 'lac:lime', y, RR(.03, 3))
    b.ball(0, 0, .60, .19, .17, .19, 'wood:walnut', 16, 12); gem_(b, 0, .60, .12, 'gem:emerald', 'gold', y=.15, n=8, sz=1.2); [b.ball(s * .88, -.05, 1.0, .06, .06, .06, 'neon:rose', 12, 8) for s in (-1, 1)]; b.ball(0, 0, -.68, .15, .14, .13, 'wood:walnut', 16, 10)


@item('Swords')
def Night_Katana(b): kata(b, ('bsteel', 'purple'), 'cloth:ink', 'leather:purple', 'dsteel', 5.4, P_([(q * cs(a), q * sn(a)) for i in range(4) for a, q in ((rad(i * 90 + 45 - 32), .30), (rad(i * 90 + 45), .58), (rad(i * 90 + 45 + 32), .30))]), k=-.60, tm='bsteel'); b.tube([(-.60 * ((z - .66) / 4.74) ** 2 - .02, s * .046, z) for z in np.linspace(.9, 4.6, 24) for s in (-1,)], .018, 'neon:purple', 6); b.tube([(-.60 * ((z - .66) / 4.74) ** 2 - .02, .046, z) for z in np.linspace(.9, 4.6, 24)], .018, 'neon:purple', 6); b.sheet(lambda u, v: (.13 + (u - .5) * .10 + .22 * v + .05 * sn(v * 6), .02 + .05 * sn(v * 8), -1.05 - v * .95), 3, 14, 'cloth:purple', t=.018); b.sheet(lambda u, v: (.13 + (u - .5) * .10 + .40 * v + .05 * sn(v * 6 + 1), -.02 - .05 * sn(v * 7), -1.05 - v * .70), 3, 14, 'cloth:purple', t=.018)


@item('Weapons')
def Battle_Axe(b):
    shaft(b, -1.7, 2.75, .10, 'wood:oak', 'iron', [(-.55, .55, 'leather:brown')]); L = shp([(p[0] + .02, *p[1:]) for p in AXE], 10); b.relief(L, bevel(.13, .34, .0), 'steel', 0, (.05, .16, .34), 16, emat='edge'); bk_ = shp([(-.04, 2.62), (-.34, 2.60), (-.66, 2.78, 1), (-.60, 2.44), (-.72, 2.10, 1), (-.34, 2.28), (-.04, 2.26)], 8); b.relief(bk_, bevel(.13, .12, .0), 'steel', 0, (.04, .12), 18); b.relief(shp([(-.20, 2.10), (.20, 2.10), (.24, 2.44), (.20, 2.78), (-.20, 2.78), (-.24, 2.44)], 6), rnd_(.18, .10), 'dsteel', 0, RR(.10)); [b.ball(0, s * .175, z, .05, .035, .05, 'gold', 12, 8) for s in (-1, 1) for z in (2.24, 2.64)]; b.horn([(0, 0, 2.7), (0, 0, 3.0), (0, 0, 3.35)], .11, .006, 'steel', 10); [b.tube([(.42 + .28 * cs(a), s * .115, 2.44 + .20 * sn(a)) for a in np.linspace(-1.2, 1.2, 12)], .018, 'gold', 6) for s in (-1, 1)]; [band(b, z, .115, .10, 'iron') for z in (2.0, 1.86)]


@item('Weapons', view=(20, 8, -30))
def Star_Wand(b):
    b.lathe([(0, -1.05), (.07, -1.04), (.095, -.95), (.06, -.86), (.055, .95), (.09, 1.02), (.06, 1.12), (0, 1.12)], 'lac:pink', n=20, sharp=50); b.coil(-.8, .8, .062, 5, 'lac:snow', .024); b.relief(star(0, 1.62, .62, .30).buffer(.05, join_style=1).buffer(-.0), rnd_(.16, .20), 'gold', 0, RR(.20)); b.relief(star(0, 1.62, .34, .16).buffer(.03), rnd_(.19, .05), 'lac:yellow', 0, RR(.05)); gem_(b, 0, 1.62, .12, 'gem:rose', 'gold', y=.19, n=8)
    for s in (-1, 1): [b.sheet(lambda u, v, w=w: (s * (.05 + v * (.32 + w)) + (u - .5) * .08, .03 * sn(v * 8), 1.02 - v * (.55 + w) + .10 * sn(v * 4)), 3, 14, 'cloth:rose', t=.015) for w in (0, .18)]; b.relief(shp([(0, 1.04, 1), (s * .18, 1.16), (s * .34, 1.10), (s * .30, .96), (s * .16, .96)], 7), rnd_(.05, .05), 'cloth:rose', 0, RR(.05)); b.relief(star(s * .62, 2.02, .10, .045), rnd_(.03, .03), 'neon:yellow', 0, (.01, .03)) if False else None
    b.ball(0, 0, 1.03, .09, .08, .09, 'gem:rose', 14, 9); b.ball(0, 0, -1.10, .10, .10, .10, 'gem:rose', 14, 9)


@item('Shields', view=(-22, 8, 0))
def Knight_Shield(b):
    H_ = both([(0, 1.62, 1), (.60, 1.50), (1.18, 1.62, 1), (1.24, .6), (1.02, -.55), (.52, -1.40), (0, -1.92, 1)], 10); inn = H_.buffer(-.17)
    def L(b):
        b.relief(H_, lambda d: .055, 'dsteel', .03, (.10, .25, .5, .8), 40); b.relief(H_.difference(inn), rnd_(.105, .08), 'gold', -.02, RR(.08)); cr = so.unary_union([sg.box(-.13, -3, .13, 3), sg.box(-3, .32, 3, .58)]).intersection(inn); q = inn.difference(cr); qs = sorted(q.geoms, key=lambda g: (g.centroid.y > .4, g.centroid.x)); [b.relief(g.buffer(-.02), lambda d: .085, m, -.0, (.05, .2, .4), 40, two=False) for g, m in zip(qs, ('lac:royal', 'paint:snow', 'paint:snow', 'lac:royal'))]; b.relief(cr, rnd_(.12, .06), 'silver', 0, RR(.06), two=False)
        [b.ball(x, -.12, z, .055, .035, .055, 'gold', 12, 8) for x, z in ((0, 1.35), (0, -1.45), (-.95, .45), (.95, .45))]
    shield(b, H_, .34, 1.7, L); b.relief(both([(0, .98, 1), (.16, .66), (.42, .45, 1), (.16, .24), (0, -.10, 1)], 7), rnd_(.10, .10), 'gold', -.44, RR(.10)); gem_(b, 0, .45, .17, 'gem:ruby', y=.545, n=10, two=False); straps(b, .2)


@item('Items', view=(-28, 20, 0))
def Treasure_Chest(b):
    W, D, H = 2.6, 1.7, 1.05
    for i in range(3): [b.box(0, s * (D / 2 - .06), .10 + i * .32, W - .10, .12, .30, 'wood:oak:x', .035) for s in (-1, 1)]; [b.box(s * (W / 2 - .06), 0, .10 + i * .32, .12, D - .14, .30, 'wood:oak:y', .035) for s in (-1, 1)]
    b.box(0, 0, .06, W - .12, D - .12, .10, 'wood:walnut:x', .02); [b.box(sx * (W / 2 - .05), sy * (D / 2 - .05), 0, .24, .24, H + .06, 'gold', .035) for sx in (-1, 1) for sy in (-1, 1)]; [b.box(0, s * (D / 2 - .02), z, W + .02, .10, .14, 'gold', .03) for s in (-1, 1) for z in (.04, H - .10)]; [b.box(s * (W / 2 - .02), 0, z, .10, D - .3, .14, 'gold', .03) for s in (-1, 1) for z in (.04, H - .10)]; [[b.ball(sx * (W / 2 - .05), s * (D / 2 + .075), z, .045, .03, .045, 'rgold', 10, 7) for z in (.25, .60)] for sx in (-1, 1) for s in (-1, 1)]
    # open lid, turned back on its hinge
    a = rad(-62); M = np.eye(4); M[1:3, 1:3] = [(cs(a), -sn(a)), (sn(a), cs(a))]; M[:3, 3] = (0, D / 2 - .04, H + .06); b.M.append(b.M[-1] @ M); R = D / 2 - .06; ar = np.linspace(0, pi, 8)
    for t0, t1 in zip(ar, ar[1:]):
        tm = (t0 + t1) / 2; c = (0, -R - .02 + R * .97 * cs(tm), .02 + R * .80 * sn(tm)); L = R * (t1 - t0) * 1.0; m = np.eye(4); q = math.atan2(R * .80 * cs(tm), -R * .97 * sn(tm)); m[1:3, 1:3] = [(cs(q), -sn(q)), (sn(q), cs(q))]; m[:3, 3] = c; b.M.append(b.M[-1] @ m); b.box(0, 0, -.05, W - .12, L, .10, 'wood:oak:x', .03); b.M.pop()
    arc = lambda r, w: [(0, -R - .02 + r * .97 * cs(t), .02 + r * .80 * sn(t)) for t in np.linspace(-.02, pi + .02, 22)]
    for x in (-W / 2 + .06, -.62, .62, W / 2 - .06): P, F = [], []; pa = arc(R + .10, 0); pi_ = arc(R + (.02 if abs(x) < 1 else -.12), 0); w = .11; P = [(x + dx, p[1], p[2]) for p0, p1 in zip(pa, pi_) for dx, p in ((-w, p0), (w, p0), (w, p1), (-w, p1))]; n = len(pa); F = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n - 1) for j in range(4)] + [(0, 1, 2, 3), tuple((n - 1) * 4 + j for j in (3, 2, 1, 0))]; b.solidmesh('gold', P, F, 35)
    for s in (-1, 1): g = P_([(-R - .02 + (R - .04) * .97 * cs(t), .02 + (R - .04) * .80 * sn(t)) for t in np.linspace(0, pi, 20)]); q = np.eye(4); q[:3, :3] = [(0, -1, 0), (1, 0, 0), (0, 0, 1)]; q[0, 3] = s * (W / 2 - .10); b.M.append(b.M[-1] @ q); b.relief(g, lambda d: .05, 'wood:oak:x', 0, (.03,)); b.M.pop()
    b.box(0, -2 * R - .06, -.04, .46, .14, .40, 'gold', .04); b.M.pop()
    b.box(0, -D / 2 - .08, H - .42, .50, .12, .46, 'gold', .04); b.ball(0, -D / 2 - .13, H - .18, .075, .04, .075, 'paint:ink', 14, 9); b.box(0, -D / 2 - .15, H - .36, .06, .03, .18, 'paint:ink', .01); [b.tube([(s * (W / 2 + .04), y, z) for y, z in ((-.28, .68), (-.26, .50), (0, .42), (.26, .50), (.28, .68))], .045, 'gold', 8) for s in (-1, 1)]
    q = random.Random(3)       # the gold: a soft hill, then coins and stones on it
    b.sheet(lambda u, v: ((u - .5) * (W - .22), (v - .5) * (D - .22), H - .16 + .42 * sn(pi * u) ** .7 * sn(pi * v) ** .7), 14, 10, 'gold', t=.05)
    for i in range(95):
        u, v = q.random() * .92 + .04, q.random() * .92 + .04; x, y, z = (u - .5) * (W - .36), (v - .5) * (D - .36), H - .10 + .42 * sn(pi * u) ** .7 * sn(pi * v) ** .7; m = np.eye(4); a, e = q.random() * 6.28, q.uniform(-.75, .75); m[:3, :3] = A([(cs(a), -sn(a), 0), (sn(a), cs(a), 0), (0, 0, 1)]) @ A([(1, 0, 0), (0, cs(e), -sn(e)), (0, sn(e), cs(e))]); m[:3, 3] = x, y, z; b.M.append(b.M[-1] @ m); b.lathe([(0, -.018), (.14, -.014), (.14, .016), (.10, .022), (0, .012)], ('gold', 'gold', 'rgold', 'gold', 'silver')[i % 5], n=13); b.M.pop()
    for i, (x, y, z, c, r) in enumerate(((-.55, -.45, 1.38, 'ruby', .15), (.30, -.50, 1.36, 'emerald', .17), (.85, -.30, 1.30, 'sapphire', .14), (-.95, -.15, 1.26, 'violet', .13), (.05, -.05, 1.52, 'ruby', .12), (.55, .10, 1.45, 'cyan', .12))): b.M.append(b.M[-1] @ MT(x, y, z - .02, i * 40)); b.gemcut(0, 0, 0, r, 'gem:' + c, 8, .55, 'z', 1, .8); b.M.pop()
    with b.at(-.25, -.10, 1.44, 20, rx=-24): b.lathe([(.30, 0), (.33, .02), (.33, .12), (.30, .14), (.28, .12), (.28, .02)], 'gold', n=30); [b.horn([(.305 * cs(t), .305 * sn(t), .12), (.31 * cs(t), .31 * sn(t), .22), (.32 * cs(t), .32 * sn(t), .34)], .065, .012, 'gold', 8) for t in np.arange(8) * pi / 4]
