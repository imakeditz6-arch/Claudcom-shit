"""clothes for the next 50 characters (own designs)"""
from story_wear import *
def fur(P, v0, v1, c='#fdfaf4', **k): P.band(v0, v1, c, .07, .05, .55, **k); P.bump(lambda U, V: noise(U.shape, 7, 3, 2) * ((V > v0) & (V < v1)), .012)
def belt(T, c='#1b1a20', v0=1.60, v1=1.80, bk=GOLD, w=.17): T.band(v0, v1, c, .045, .02, .5, .2); T.patch(box(-w, v0 - .02, w, v1 + .02, .02), bk, .075, .02, .45, .9, hole=box(-w + .06, v0 + .04, w - .06, v1 - .04, .01))
def face_(T, u, v, k, ear=None): [T.dots([(u + s * .17 * k, v)], .045 * k, '#1d1a24', .02, .7) for s in (-1, 1)]; [T.dots([(u + s * .155 * k, v - .018 * k)], .014 * k, WHITE, .024, .3) for s in (-1, 1)]; [T.dots([(u + s * .28 * k, v + .09 * k)], .045 * k, '#ff9db0', .003, 0, 0) for s in (-1, 1)]; t = np.linspace(-1, 1, 12); [T.line(np.c_[u + s * .045 * k + t * .045 * k, v + .075 * k + .035 * k * (1 - t ** 2)], .016 * k, '#1d1a24', .004) for s in (-1, 1)]
# ---- costumes
@piece('Boy', 'shirt', 'Q')
def Q_Pirate():
    w = new('shirt', 'pirate'); T, A = w.T, w.A; s_ = stripes('#f4eee2', '#b52a33', .34, .5); T.cloth(s_); folds_torso(T, .8); vneck(T, '#e8dfcd', .36, .48, .07, rib=False); jacket(T, '#4a2f22', [(.52, -.3), (.50, .5), (.46, 1.1), (.50, 2.3)], .055, stitch='#c79a4a'); [T.dots([(s * .60, y) for y in (.62, .92, 1.22)], .040, GOLD, .03, .9, rim='#8a6424') for s in (-1, 1)]; T.band(1.50, 1.76, '#c9852c', .05, .03, .6); [T.fold([(-3, v), (0, v + .02), (3, v)], .03, .02, tint=.08) for v in (1.57, 1.66)]; T.patch(turn(box(-.15, -.13, .15, .13, .02), .0, 1.63), GOLD, .08, .02, .5, .9, hole=turn(box(-.09, -.07, .09, .07, .01), .0, 1.63)); T.cord([(-.80, -.2), (-.30, .62), (.30, 1.20), (.72, 1.52)], .13, '#2c1c14', .06, .2)
    A.cloth(s_, v1=1.70); folds_sleeve(A, 1.45, 1.2, bag=1.0); cuff(A, '#e8dfcd', 1.52, 1.70, rib=False); return w
@piece('Boy', 'pants', 'Q')
def Q_Pirate_Pants():
    w = trousers('piratep', '#3b3344', belt='#2c1c14', buckle=GOLD, shoe=None, crease=False, pockets=False); boots(w.L, '#4a2f22', '#20130d', 1.02); w.L.band(.98, 1.18, '#5d3c2b', .06, .03, .6); w.L.dots([(0, 1.45)], .06, GOLD, .03, .9); w.sole = (32, 19, 13); return w
@piece('Boy', 'shirt', 'Q')
def Q_Vampire():
    w = new('shirt', 'vamp'); T, A = w.T, w.A; k, r = '#1f1c28', '#a51d2f'; T.cloth('#f8f4f2'); folds_torso(T, .4); [T.patch([(-.16 + d, .30 + i * .24), (.16 + d, .30 + i * .24), (.24 + d, .56 + i * .24), (-.24 + d, .56 + i * .24)], '#fdfbfa', .02 + i * .006, .03, .45) for i, d in ((3, 0), (2, 0), (1, 0), (0, 0))]; vest_shape(T, r, 1.02); [T.dots([(0, y) for y in (1.18, 1.38, 1.58)], .036, GOLD, .025, .9)]; jacket(T, k, [(.62, -.3), (.66, .8), (.74, 1.6), (.80, 2.3)], .07, stitch=r)
    for s in (-1, 1): T.patch([(s * .34, -.2), (s * .72, -.2), (s * .98, .30), (s * .60, .66), (s * .46, .24)], r, .085, .03, .6); T.line([(s * .66, .66), (s * .80, 2.2)], .035, r, .02)
    T.dots([(0, .26)], .105, '#d8283c', .07, .9, rim=GOLD); [T.fold([(3 + u * .7, .1), (3 + u, 2.2)], .06, .035, tint=.05) for u in (-1.1, -.55, 0, .55, 1.1)]; A.cloth(k, v1=1.62); folds_sleeve(A, 1.46, 1.0); A.band(1.46, 1.62, r, .04, .02, .5); A.band(1.60, 1.74, '#fdfbfa', .02, .02, .4); [A.fold([(u, 1.62), (u, 1.74)], .02, .02, tint=.06) for u in np.arange(-2, 2, .14)]; return w
def plate(P, pts, c='#b9c1cf', t=.05): P.patch(pts, c, t, .035, .6, .75)
@piece('Boy', 'shirt', 'Q')
def Q_Knight(b='#2f56b5'):
    w = new('shirt', 'knight'); T, A = w.T, w.A; c, d, g = '#bcc4d2', '#7d879a', '#efbd4a'; T.cloth(d, spec=.5); T.knit(.075, .012); T.patch([(-1.0, -.3), (1.0, -.3), (1.05, .9), (.86, 1.46), (-.86, 1.46), (-1.05, .9)], c, .06, .05, .6, .75); T.patch([(2.0, -.3), (4.0, -.3), (4.05, .9), (3.86, 1.46), (2.14, 1.46), (1.95, .9)], c, .06, .05, .6, .75); T.patch([(-.42, .30), (.42, .30), (.42, .95), (0, 1.36), (-.42, .95)], b, .085, .03, .5, .2); T.shape(turn(star(.24, .34, 4), 0, .74), g, None, .02, .6); T.line([(-.42, .30), (.42, .30), (.42, .95), (0, 1.36), (-.42, .95), (-.42, .30)], .035, g, .02, spec=.7, smoothit=False); turtle(T, c, .16, rib=False)
    [T.dots([(s * .84, y) for y in (.20, .60, 1.0)], .035, g, .03, .9) for s in (-1, 1)]; belt(T, '#5a3522', 1.50, 1.70, g); [T.band(1.72 + i * .10, 1.80 + i * .10, c, .04 - .01 * i, .02, .5, .7) for i in range(3)]
    A.cloth(d, spec=.5); A.knit(.075, .012); A.band(-.3, .42, c, .09, .06, .6, .75); A.band(.40, .56, c, .06, .04, .6, .75); A.line(fr(.41), .025, g, .02, spec=.7); A.band(.86, 1.02, c, .07, .05, .6, .75); A.band(1.08, 1.62, c, .06, .04, .6, .75); A.line(fr(1.12), .025, g, .02, spec=.7); A.cloth('#5a3522', 1.62, 9); return w
@piece('Boy', 'pants', 'Q')
def Q_Knight_Pants():
    w = new('pants', 'knightp'); T, L = w.T, w.L; c, d, g = '#bcc4d2', '#7d879a', '#efbd4a'; T.cloth(d, 1.34, spec=.5); L.cloth(d, spec=.5); L.knit(.075, .012); L.band(.10, .62, c, .06, .05, .6, .75); L.band(.68, .92, c, .09, .07, .6, .8); L.dots([(0, .80)], .07, g, .06, .9); L.band(.98, 1.60, c, .06, .05, .6, .75); L.line([(0, 1.02), (0, 1.58)], .02, '#8f99ac', .01); L.band(1.62, 1.74, c, .05, .03, .6, .75); L.band(1.76, 9, '#9aa4b6', .06, .04, .6, .7); w.sole = (92, 100, 116); return w
@piece('Boy', 'shirt', 'Q')
def Q_Santa():
    w = new('shirt', 'santa'); T, A = w.T, w.A; r = '#c8202f'; T.cloth(r); folds_torso(T, 1.1); T.patch(box(-.15, .1, .15, 2.4, .03), '#fdfaf4', .06, .05, .5); T.patch(half(.62, .28), '#fdfaf4', .08, .05, .6); T.patch(half(.62, .22, 3), '#fdfaf4', .08, .05, .6); cut(T, half(.30, .10)); belt(T, w=.20); T.band(1.90, 2.4, '#fdfaf4', .06, .04, .5); T.grain(.05); A.cloth(r, v1=1.74); folds_sleeve(A, 1.42, 1.2, bag=.6); fur(A, 1.46, 1.74); return w
@piece('Boy', 'pants', 'Q')
def Q_Santa_Pants(): w = trousers('santap', '#c8202f', shoe=None, crease=False, pockets=False); boots(w.L, '#1f1d24', '#0f0e12', 1.24); fur(w.L, 1.10, 1.28); w.sole = (15, 14, 18); return w
@piece('Girl', 'pants', 'Q')
def Q_Santa_Skirt(): w = new('pants', 'santas'); skirt(w, 'Q_Santa_Skirt', '#c8202f', '#1b1a20', lines=[(.80, 1.0, '#fdfaf4')], under='#8f1722', legs=lambda L: tights(L, '#fbf4ee')); boots(w.L, '#1f1d24', '#0f0e12', 1.30); fur(w.L, 1.20, 1.34); w.sole = (15, 14, 18); return w
def zig(P, v, h, c, n, W): P.patch([(-W / 2 - .3, -.4)] + [(-W / 2 + W * i / (2 * n), v + (h if i % 2 else 0)) for i in range(2 * n + 1)] + [(W / 2 + .3, -.4)], c, .05, .03, .5)
@piece('Boy', 'shirt', 'Q')
def Q_Elf():
    w = new('shirt', 'elf'); T, A = w.T, w.A; g, r, y = '#2f8a48', '#d0303a', '#f2c552'; T.cloth(g); folds_torso(T, .9); zig(T, .26, .26, r, 9, 6); T.dots([(-3 + 6 * (i + .5) / 9, .56) for i in range(9)], .045, y, .04, .9); T.line([(0, .55), (0, 1.5)], .02, dark(g, .3), -.012); T.dots([(0, y_) for y_ in (.84, 1.10, 1.36)], .050, '#fdfaf4', .03, .2); belt(T, '#5a3522', 1.56, 1.76, y); A.cloth(stripes(r, '#fdfaf4', .30, .5), v1=1.74); folds_sleeve(A, 1.5, .8); A.band(-.3, .50, g, .06, .04, .5); A.band(1.54, 1.74, g, .05, .03, .5); return w
@piece('Boy', 'pants', 'Q')
def Q_Elf_Pants(): w = new('pants', 'elfp'); T, L = w.T, w.L; T.cloth('#2f8a48', 1.34); L.cloth(stripes('#d0303a', '#fdfaf4', .30, .5)); folds_leg(L, 1.5, .6); L.band(-.3, .34, '#2f8a48', .05, .04, .5); L.cloth('#2f8a48', 1.60, 9); L.band(1.50, 1.66, '#d0303a', .05, .03, .5); L.dots([(0, 1.80)], .07, '#f2c552', .05, .9); w.sole = (28, 70, 40); return w
@piece('Boy', 'shirt', 'Q')
def Q_Cowboy():
    w = new('shirt', 'cowboy'); T, A = w.T, w.A; p = plaid('#e9dcc4', [(.25, .10, '#3f6a9c', .7), (.70, .05, '#a8452f', .7), (.0, .03, '#3f6a9c', .5)], .44); T.cloth(p); folds_torso(T, .7); placket(T, p, .085, stitch='#7a5a3c'); buttons(T, WHITE, 0, .60, 1.7, 5, .028); c = '#8a5630'; jacket(T, c, [(.50, -.3), (.48, .6), (.44, 1.2), (.58, 1.9), (.70, 2.3)], .055, stitch='#e4bd80', spec=.1); T.shape(turn(round_star(.17), .74, .62), GOLD, '#8a6424', .025, .03, .9); pocket(T, -.76, .74, .38, .34, c, .10, '#e4bd80', .04, .03); T.patch([(-.66, .02), (.66, .02), (.10, .62), (-.10, .62)], '#c0303a', .08, .04, .6); T.dots([(x, y) for x, y in ((-.38, .14), (-.12, .16), (.14, .13), (.40, .15), (-.22, .30), (.04, .32), (.24, .28), (-.02, .48))], .028, WHITE, .003, 0, 0); belt(T, '#4a2c1a', 1.70, 1.90, GOLD, .20); longs(w, p, st='#7a5a3c'); return w
@piece('Boy', 'pants', 'Q')
def Q_Cowboy_Pants(): w = new('pants', 'cowboyp'); T, L = jeans(w, '#4c6f9c', '#e0a45c', .30, 1.40, .8, k=.9, belt='#4a2c1a', buckle=GOLD); L.patch([(-.86, .1), (.5, .1), (.95, .5), (.95, 1.42), (-.86, 1.42)], '#8a5630', .045, .03, .5, .1, stitch='#e4bd80') if False else None; boots(L, '#7a4826', '#2a170c', 1.22); L.shape(turn(round_star(.13), 0, 1.42), '#e4bd80', None, .012); w.sole = (42, 23, 12); return w
@piece('Boy', 'shirt', 'Q')
def Q_Magician(k='#23202e', p='#7a3fc0', bow='#d8303c'):
    w = new('shirt', 'magic'); T, A = w.T, w.A; T.cloth('#fbfaf8'); folds_torso(T, .4); vest_shape(T, p, .92); T.dots([(0, y) for y in (1.10, 1.32, 1.54)], .040, GOLD, .025, .9); [T.shape(turn(round_star(.06), u, v), '#f2c552', None, .006) for u, v in ((.30, 1.10), (-.32, 1.24), (.28, 1.50), (-.26, 1.66))]; shirt_collar(T, WHITE, .28, .26, '#d4d0cc', band=False); jacket(T, k, [(.48, -.3), (.46, .5), (.40, 1.1), (.70, 1.7), (.95, 2.3)], .06, stitch=dark(k, .3)); lapels(T, p, .40, end=1.05, w=.52, inner=.34, spec=.35)
    for s in (-1, 1): T.patch([(0, .24), (s * .29, .11), (s * .32, .24), (s * .29, .38)], bow, .07, .04, .5, .3)
    T.dots([(0, .245)], .065, dark(bow, .2), .08, .3); T.shape(turn(round_star(.26), 3, .80), '#f2c552', None, .01, .3); A.cloth(k, v1=1.62); folds_sleeve(A, 1.44, 1.0); A.band(1.44, 1.62, p, .04, .02, .5, .3); A.band(1.60, 1.76, '#fdfbfa', .02, .02, .4); return w
@piece('Boy', 'shirt', 'Q')
def Q_Pilot():
    w = new('shirt', 'pilot'); T, A = w.T, w.A; c, n = '#fafbfd', '#222e4c'; T.cloth(c); folds_torso(T, .8); placket(T, c, .085, stitch='#ccd4e0'); tie(T, n, .10, 1.46); shirt_collar(T, c, .31, .31, '#ccd4e0')
    for s in (-1, 1): pocket(T, s * .60, .76, .46, .44, c, .13, '#ccd4e0', .05, .03, GOLD); T.shape([(s * .60, .50), (s * .60 + .30, .42), (s * .60 + .26, .50), (s * .60 + .16, .56), (s * .60, .58), (s * .60 - .16, .56), (s * .60 - .26, .50), (s * .60 - .30, .42)], '#f2c552', '#8a6424', .012, .025, .9) if s > 0 else None
    T.band(1.74, 2.4, '#17161c', .04, .02, .5, .15); T.patch(box(-.15, 1.76, .15, 1.92, .02), GOLD, .06, .02, .4, .9); A = shorts_sleeve(w, c, .86, '#ccd4e0'); A.band(-.3, .22, n, .05, .03, .5); [A.band(v, v + .035, '#f2c552', .058, .008, .1, .8) for v in (.0, .07, .14)]; return w
@piece('Boy', 'shirt', 'Q')
def Q_Detective():
    w = new('shirt', 'detect'); T, A = w.T, w.A; c, st = '#c6a273', '#8a6a42'; T.cloth('#fbfaf8'); folds_torso(T, .4); shirt_collar(T, WHITE, .30, .28, '#d4d0cc'); tie(T, '#7c2430', .10, 1.2); jacket(T, c, [(.40, -.3), (.30, .5), (-.10, 1.05), (-.16, 2.3)], .06, stitch=st); folds_torso(T, .9, seed=8); lapels(T, c, .44, end=1.02, w=.66, inner=.28, stitch=st); T.dots([(s * .30, y) for s in (-1, 1) for y in (1.16, 1.40, 2.0)], .046, '#5a4026', .03, .5, holes=4); belt(T, '#a07c4e', 1.60, 1.80, '#5a4026'); [T.patch(turn(box(-.10, -.16, .10, .16, .02), s * .86, .2), c, .05, .03, .5) for s in (-1, 1)]; T.line([(3, 1.85), (3, 2.3)], .014, d=-.02); T.patch([(2.0, -.2), (4.0, -.2), (3.9, .62), (2.1, .62)], c, .05, .03, .5, stitch=st); A.cloth(c, v1=1.74); folds_sleeve(A, 1.5, 1.1); A.band(1.38, 1.47, '#a07c4e', .04, .02, .5); A.patch(box(-.10, 1.36, .10, 1.49, .02), '#5a4026', .06, .02, .4, .4); return w
@piece('Boy', 'shirt', 'Q')
def Q_Kimono(c='#2b4a86', wv='#a9c4ee', y='#e7b34a', ob='#b8323c', fl='#f7a8bf'):
    w = new('shirt', 'kimono'); T, A = w.T, w.A; l = '#f4efe4'
    def waves(P, W, v0, v1):
        for j, v in enumerate(np.arange(v0, v1, .20)):
            for i in range(int(W / .40) + 2):
                x = -W / 2 + (i + (j % 2) * .5) * .40; t = np.linspace(math.pi, 2 * math.pi, 14); [P.line(np.c_[x + r * np.cos(t), v + r * np.sin(t)], .014, wv, .003, .8) for r in (.18, .11)]
    T.cloth(c); waves(T, 6, 1.72, 2.3); waves(T, 6, 1.0, 1.4); T.patch([(-.36, -.3), (.36, -.3), (.05, .66), (-.05, .60)], '#f8f4ec', -.01, .02, 0); folds_torso(T, .8); T.cord([(-.46, -.2), (-.10, .50), (.30, 1.16), (.40, 1.5)], .14, l, .035, 0, .4); T.cord([(.46, -.2), (.16, .40), (.02, .62)], .14, l, .025, 0, .3); [T.shape(turn(flower(.13, 5), u, v, 1, d), fl, '#fff0f4', .012, .006) for u, v, d in ((.74, .46, 10), (-.78, .72, 40), (.92, .80, 70), (3.4, .5, 0), (2.5, .8, 30), (3.0, 1.0, 60))]; T.band(1.36, 1.78, y, .06, .03, .6); T.band(1.51, 1.62, ob, .075, .02, .4); T.dots([(0, 1.565)], .075, '#f4efe4', .08, .3); T.patch(box(2.55, 1.10, 3.45, 1.66, .06), y, .10, .05, .6); A.cloth(c, v1=1.70); waves(A, 4, 1.1, 1.6); folds_sleeve(A, 1.5, 1.2, bag=1.2); A.band(1.60, 1.72, l, .04, .03, .5); return w
@piece('Boy', 'pants', 'Q')
def Q_Kimono_Pants(c='#39415e'): w = new('pants', 'kimonop'); T, L = w.T, w.L; T.cloth(c, 1.34); L.cloth(c); [L.fold([(u, -.1), (u * 1.02, 1.62)], .04, .035, tint=.08) for u in np.arange(-1.8, 2, .30)]; L.band(1.56, 1.66, c, .04, .03, .5); L.cloth('#f8f4ec', 1.66, 1.84); L.cloth('#a06a3a', 1.86, 9); L.cord([(-.34, 1.90), (0, 1.72), (.34, 1.90)], .05, '#b8323c', .04); w.sole = (110, 72, 38); return w
@piece('Boy', 'shirt', 'Q')
def Q_Zombie():
    w = new('shirt', 'zombie'); T, A = w.T, w.A; c = '#6d7f93'; T.cloth(c); folds_torso(T, 1.3); crew(T, dark(c, .2)); placket(T, c, .085, .2, 2.4, dark(c, .35)); [rip(T, u, v, a, b, s_, None, '#a8b4c0') for u, v, a, b, s_ in ((-.52, .84, .50, .20, 2), (.50, 1.36, .56, .22, 5), (3.4, .9, .6, .2, 7))]; [T.dots([(u, v)], r, '#4c5a44', -.002, 0, 0) for u, v, r in ((.62, .60, .13), (-.30, 1.50, .16), (.10, 1.10, .08), (2.7, 1.3, .15))]; A.cloth(c, v1=1.06); folds_sleeve(A, 1.0, 1.0); q = [(-2 + i * .2, 1.06 + (.13 if i % 2 else -.03)) for i in range(21)]; A.patch([(-2.2, .9)] + q + [(2.2, .9)], c, .01, .02, .4); return w
@piece('Boy', 'shirt', 'Q')
def Q_Gown(c='#27346a', g='#f0c14f', ti='#7c2430'):
    w = new('shirt', 'gown'); T, A = w.T, w.A; T.cloth('#fbfaf8'); shirt_collar(T, WHITE, .30, .30, '#d4d0cc'); tie(T, ti, .10, .9); jacket(T, c, [(.36, -.3), (.10, .55), (.04, .9), (.04, 2.3)], .06, stitch=dark(c, .3)); [T.fold([(u, .3), (u * 1.05, 2.3)], .05, .035, tint=.06) for u in (-1.0, -.62, .62, 1.0, 2.2, 2.6, 3, 3.4, 3.8)]; [T.patch([(s * .32, -.3), (s * .66, -.3), (s * .56, 1.62), (s * .38, 1.80), (s * .20, 1.62)], g, .09, .03, .5, .15) for s in (-1, 1)]; [T.shape(turn(round_star(.10), s * .40, 1.36), c, None, .012) for s in (-1, 1)]; A.cloth(c, v1=1.76); folds_sleeve(A, 1.6, 1.3, bag=1.0); A.band(1.60, 1.66, g, .02, .01, .3); return w
# ---- cosy hoodies and shirts
@piece('Boy', 'shirt', 'Q')
def Q_Dino():
    w = new('shirt', 'dino'); c, b, o = '#58b368', '#f6efb0', '#ff8f4a'; T, A = sweat(w, c, hoodie=True, k=.9, pocket_=False, cords='#f6efb0'); T.patch(turn(disc(.52, 50, .66), 0, 1.12), b, .02, .03, .35); [T.line([(-.44, v), (0, v + .04), (.44, v)], .018, dark(b, .16), -.008) for v in (.72, .92, 1.12, 1.32, 1.52)]; hood(T, c, cords='#f6efb0'); [T.patch([(3 - .16, v + .13), (3, v - .13), (3 + .16, v + .13)], o, .08, .03, .6) for v in (.62, .92, 1.22, 1.52)]; [T.dots([(u, v)], r, '#3f9651', .004, 0, 0) for u, v, r in ((.86, .6, .10), (-.84, .9, .12), (.92, 1.2, .08), (-.9, 1.4, .07), (2.3, .7, .1), (3.8, 1.1, .12))]; [A.dots([(u, v)], r, '#3f9651', .004, 0, 0) for u, v, r in ((.4, .5, .12), (1.3, .8, .10), (-.6, 1.0, .13), (0, 1.2, .08), (-1.5, .6, .1))]; return w
@piece('Boy', 'pants', 'Q')
def Q_Dino_Pants(): w = new('pants', 'dinop'); T, L = w.T, w.L; c = '#58b368'; waist(T, c, elastic=True, cord='#f6efb0', loops=False, fly=False); L.cloth(c); folds_leg(L, 1.52, 1.1, stack=1.2); [L.dots([(u, v)], r, '#3f9651', .004, 0, 0) for u, v, r in ((.4, .5, .12), (-.5, .9, .10), (1.2, .9, .13), (.2, 1.25, .08), (-1.4, .6, .1))]; L.band(1.52, 1.66, c, .05, .03, .5); L.cloth('#4aa35b', 1.66, 9); [L.patch(turn(disc(.10, 24, .13), u, 1.90), '#fdfaf4', .05, .03, .5) for u in (-.28, 0, .28)]; w.sole = (52, 120, 66); return w
@piece('Girl', 'shirt', 'Q')
def Q_Bunny():
    w = new('shirt', 'bunny'); c = '#fbdfe8'; T, A = sweat(w, c, '#f3b3c9', hoodie=True, k=.9, cords='#f3b3c9', pocket_=False); [T.patch(turn(disc(.10, 30, .26), s * .15, .58, 1, s * 10), WHITE, .025, .02, .4) for s in (-1, 1)]; [T.patch(turn(disc(.05, 24, .18), s * .15, .60, 1, s * 10), '#ffb3c8', .012, .015, .1) for s in (-1, 1)]; T.patch(turn(disc(.36, 40, .29), 0, .98), WHITE, .035, .03, .45); face_(T, 0, .97, 1.0); hood(T, c, cords='#f3b3c9'); T.shape(turn(heart(.10), 0, 1.50), '#f58fb4'); [A.shape(turn(heart(.09), u, v), '#f58fb4') for u, v in ((-1, .5), (0, .8), (1, .5), (.5, 1.2), (-.6, 1.2))]; return w
@piece('Girl', 'shirt', 'Q')
def Q_Bee():
    w = new('shirt', 'bee'); y, k = '#ffcf4a', '#2a2630'; T, A = sweat(w, y, k, bag=.8, k=.8); [T.band(v, v + .20, k, 0, 0, 0) for v in (1.12, 1.50)]; [A.band(v, v + .18, k, 0, 0, 0) for v in (.40, .78, 1.16)]; [T.patch(turn(disc(.15, 24, .10), s * .20, .56, 1, s * -35), '#eaf6ff', .02, .02, .3, .3) for s in (-1, 1)]; T.patch(turn(disc(.24, 36, .18), 0, .74), '#ffe08a', .03, .03, .4); [T.line([(u, .60), (u, .88)], .05, k, .012, smoothit=False) for u in (.10, .19)]; face_(T, -.07, .73, .55); T.knit(.066, .010); A.knit(.066, .010); crew(T, k); hem(T, k); return w
@piece('Boy', 'shirt', 'Q')
def Q_Frog():
    w = new('shirt', 'frog'); c = '#8fcf6a'; T, A = sweat(w, c, dark(c, .10), hoodie=True, k=.9, cords=WHITE); T.patch(turn(disc(.38, 40, .28), 0, .84), '#c8efaa', .03, .03, .4); [T.patch(turn(disc(.12), s * .22, .60), '#c8efaa', .04, .03, .4) for s in (-1, 1)]; [T.dots([(s * .22, .59)], .055, '#1d1a24', .03, .7) for s in (-1, 1)]; [T.dots([(s * .205, .57)], .018, WHITE, .035, .3) for s in (-1, 1)]; t = np.linspace(-1, 1, 20); T.line(np.c_[t * .18, .86 + .07 * (1 - t ** 2)], .020, '#1d1a24', .004); [T.dots([(s * .28, .88)], .045, '#ff9db0', .003, 0, 0) for s in (-1, 1)]; hood(T, c, cords=WHITE); [A.band(v, v + .10, '#f6fff0', 0, 0, 0) for v in (.60, .78)]; return w
def leafs(P, W, H, seed, bg):
    r = np.random.default_rng(seed); cols = ['#ff6f7d', '#ffc94a', '#fdf6ee', '#ff9a56']
    for i in range(int(W * H * 2.4)):
        u, v, d = r.uniform(-W / 2, W / 2), r.uniform(-.1, H), r.uniform(0, 360); [P.shape(turn(disc(.05, 18, .20), u, v, 1, d + q), '#2e8f6a' if q else '#3fb083', None, .003) for q in (0, 45)] if i % 2 else (P.shape(turn(flower(.17, 5), u, v, 1, d), cols[i % 4], None, .004), P.dots([(u, v)], .032, '#ffe28a', .01, 0, 0))
@piece('Boy', 'shirt', 'Q')
def Q_Hawaii(c='#2f93b8'):
    w = new('shirt', 'hawaii'); T, A = w.T, w.A; T.cloth('#fdfaf5'); folds_torso(T, .6); crew(T, '#fdfaf5'); m = T.a.copy(); jacket(T, c, [(.36, -.3), (.38, .5), (.42, 1.2), (.46, 2.3)], .05, stitch='#d6f0f6'); X = T.region(np.vstack([[(.36, -.3), (.38, .5), (.42, 1.2), (.46, 2.3)], [(6 - .46, 2.3), (6 - .42, 1.2), (6 - .38, .5), (6 - .36, -.3)]])); from wear import Panel; r = np.random.default_rng(2); cols = ['#ff6f7d', '#ffc94a', '#fdf6ee', '#ff9a56']
    pts = [(u, v) for v in np.arange(.12, 2.2, .40) for u in np.arange(.68 + (.2 if int(v / .4) % 2 else 0), 5.4, .46)]
    for i, (u, v) in enumerate(pts):
        u = u if u <= 3.3 else u - 6; d = r.uniform(0, 360); [T.shape(turn(disc(.045, 16, .19), u, v, 1, d + q), '#1f7a5a', None, .003) for q in (0, 50, 100)]; T.shape(turn(flower(.14, 5), u, v, 1, d), cols[i % 4], None, .005); T.dots([(u, v)], .030, '#ffe28a', .01, 0, 0)
    shirt_collar(T, c, .44, .34, '#d6f0f6', gap=.34, band=False); A = shorts_sleeve(w, c, .88, '#d6f0f6')
    for i, (u, v) in enumerate([(u, v) for v in (.14, .52) for u in np.arange(-1.8 + (.2 if v > .3 else 0), 2, .5)]): d = r.uniform(0, 360); [A.shape(turn(disc(.045, 16, .19), u, v, 1, d + q), '#1f7a5a', None, .003) for q in (0, 50, 100)]; A.shape(turn(flower(.14, 5), u, v, 1, d), cols[i % 4], None, .005)
    return w
@piece('Boy', 'pants', 'Q')
def Q_Beach_Shorts():
    w = new('pants', 'beachs'); T, L = w.T, w.L; c = '#ffb14a'; waist(T, c, elastic=True, cord=WHITE, loops=False, fly=False); L.cloth(c, v1=.98); folds_leg(L, .92, .8, stack=.6); side_seams(L, WHITE); L.stitch(fr(.92), WHITE); L.band(.62, .70, WHITE, .004, .01, 0); L.cloth('#7a5236', 1.86, 9); [L.cord([(s * .40, 1.90), (s * .20, 1.76), (0, 1.80)], .07, '#3a2a22', .05) for s in (-1, 1)]; w.sole = (70, 46, 30); return w
@piece('Boy', 'shirt', 'Q')
def Q_Baseball(n='#22305c', r='#cf2f3c'):
    w = new('shirt', 'baseball'); T, A = w.T, w.A; c = lambda U, V: (rgb('#fbfaf6') * (1 - (np.abs((U / .16 + .5) % 1 - .5) < .045)[..., None]) + rgb('#8b97bb') * (np.abs((U / .16 + .5) % 1 - .5) < .045)[..., None]).astype('f'); T.cloth(c); folds_torso(T, 1.0); [T.line([(s * .05, .1), (s * .05, 2.2)], .035, n, .008, smoothit=False) for s in (-1, 1)]; buttons(T, WHITE, 0, .34, 1.86, 5, .034); crew(T, n, rib=False); T.text('HAWKS', 0, .82, .36, r, edge=n, ew=.028, arc=.06, slant=.12); T.text('23', .60, 1.34, .32, n, edge='#fbfaf6', ew=.02); T.text('23', 3, 1.02, .74, n, edge=r, ew=.035); T.text('HAWKS', 3, .42, .22, n); A = shorts_sleeve(w, c, .88, '#8b97bb'); A.band(.76, .88, n, .02, .02, .4); A.shape(turn(round_star(.16), 1, .40), r, n, .02, .012); return w
@piece('Boy', 'shirt', 'Q')
def Q_TieDye():
    w = new('shirt', 'tiedye'); P_ = [rgb(x) for x in ('#ff5f8f', '#ffb347', '#fff07a', '#6fdc8c', '#5aa9ff', '#a77bff')]
    def swirl(cx, cy):
        def f(U, V):
            x = ((U - cx + 3) % 6) - 3; y = V - cy; r = np.hypot(x, y); a = np.arctan2(y, x) / (2 * np.pi) + r * .85 + .05 * noise(U.shape, 40, 4, 2); k = (a * 6) % 6; i = k.astype(int) % 6; q = smooth(np.clip((k - np.floor(k) - .55) / .45, 0, 1))[..., None]; C = np.array(P_); o = C[i] * (1 - q) + C[(i + 1) % 6] * q; return (o * (1 - .28 * smooth(noise(U.shape, 26, 9, 2) + .2)[..., None]) + rgb('#ffffff') * .28 * smooth(noise(U.shape, 26, 9, 2) + .2)[..., None]).astype('f')
        return f
    T, A = tee(w, swirl(0, .95), .84, k=.9, neck='#fdf6ee', st='#ffffff'); return w
@piece('Boy', 'shirt', 'Q')
def Q_Bomber():
    w = new('shirt', 'bomber'); T, A = w.T, w.A; c, o = '#5d6b45', '#f08a35'; T.cloth('#1f1e25'); crew(T, '#1f1e25'); jacket(T, c, [(.24, -.3), (.22, .5), (.20, 1.2), (.18, 2.3)], .06, stitch=dark(c, .35), spec=.2); folds_torso(T, 1.3); hem(T, dark(c, .12), 1.78); [T.line([(s * .22, .1), (s * .19, 1.78)], .05, '#c7ccd4', .02, spec=.8) for s in (-1, 1)]; T.patch(turn(disc(.17), .66, .56), '#22304f', .025, .02, .4, stitch='#f0c14f'); T.shape(turn(bolt(.10), .66, .56), '#f0c14f'); [welt(T, (s * .86, 1.10), (s * .60, 1.44), dark(c, .2), .06) for s in (-1, 1)]; T.text('FLY HIGH', 3, .60, .24, '#f0e6cf', 'Montserrat', track=.03); T.shape(turn(round_star(.30), 3, 1.10), '#f0c14f', '#22304f', .025, .015); A.cloth(c, v1=1.72, spec=.2); folds_sleeve(A, 1.5, 1.5, bag=.7); cuff(A, dark(c, .12)); A.patch(box(.74, .34, 1.26, .74, .03), c, .03, .02, .5); A.line([(.78, .40), (1.22, .40)], .04, '#c7ccd4', .02, spec=.8); A.patch(box(1.10, .42, 1.17, .70, .01), o, .04, .02, .4); return w
@piece('Boy', 'shirt', 'Q')
def Q_Galaxy():
    w = new('shirt', 'galaxy'); cols = [rgb(x) for x in ('#15132e', '#33226b', '#7a3fb0', '#e05fa8', '#3f7be0')]
    def g(U, V):
        import cv2; B = lambda s, q: cv2.GaussianBlur(noise(U.shape, s, q, 3), (0, 0), 13); sc = lambda x: (x - x.min()) / (np.ptp(x) + 1e-6); a, b, c_, e = (sc(B(s, q)) for s, q in ((150, 3), (120, 8), (100, 14), (110, 21))); o = np.broadcast_to(cols[0], (*U.shape, 3)).astype('f').copy()
        for i, m_, lo, hi, k in ((1, a, .30, .75, .95), (4, c_, .55, .95, .55), (2, b, .42, .80, .90), (3, b * .7 + e * .3, .60, .90, .85)): o += (cols[i] - o) * (smooth(np.clip((m_ - lo) / (hi - lo), 0, 1)) * k)[..., None]
        return (o * (.97 + .03 * noise(U.shape, 9, 5, 2)[..., None])).astype('f')
    T, A = sweat(w, g, '#15132e', hoodie=True, cords='#e9dcff', k=.9, pocket_=False); r = np.random.default_rng(7); [[P.dots([(r.uniform(-W, W), r.uniform(.05, 1.75))], r.choice([.010, .014, .020]), WHITE, .002, 0, 0) for _ in range(n)] for P, W, n in ((T, 3, 150), (A, 2, 90))]; T.dots([(.34, .96)], .21, '#ffb765', .02, .1, .3); T.line(turn([(.34 * math.cos(t), .085 * math.sin(t)) for t in np.linspace(-.35, math.pi + .35, 24)], .34, .96, 1, -18), .035, '#ffe9c9', .03); [T.shape(turn(star(q, .30, 4), u, v), '#fff6d8', None, .004, glow=.3) for u, v, q in ((-.40, .74, .13), (-.18, 1.30, .09), (.62, 1.36, .08), (-.62, 1.12, .07))]; hood(T, '#241c4a', cords='#e9dcff'); return w
@piece('Boy', 'shirt', 'Q')
def Q_Rain():
    w = new('shirt', 'rain'); T, A = w.T, w.A; y, st = '#ffd035', '#c9951a'; T.cloth(y, spec=.35); folds_torso(T, 1.2); T.patch(box(-.14, .1, .14, 2.4, .02), y, .04, .025, .5, .35, stitch=st); T.dots([(0, v) for v in (.52, .86, 1.20, 1.54)], .050, '#f7f4ee', .035, .7, rim='#a9a29a'); hood(T, y, lining='#f2b51f'); [pocket(T, s * .60, 1.24, .54, .48, y, .16, st, 0, .045) for s in (-1, 1)]; T.band(1.88, 2.4, '#eef2f4', .01, .01, .2, .4); A.cloth(y, v1=1.74, spec=.35); folds_sleeve(A, 1.5, 1.3, bag=.5); A.band(1.40, 1.50, '#eef2f4', .01, .01, .2, .4); A.stitch(fr(1.68), st); return w
@piece('Boy', 'pants', 'Q')
def Q_Rain_Pants(): w = new('pants', 'rainp'); T, L = jeans(w, '#4c6f9c', '#e0a45c', .30, 1.20, .8, k=.9); boots(L, '#ffd035', '#b9861a', 1.10, spec=.6); L.band(1.08, 1.20, '#f2b51f', .05, .03, .5, .4); w.sole = (185, 134, 26); return w
@piece('Girl', 'shirt', 'Q')
def Q_Patch():
    w = new('shirt', 'patch'); T, A = w.T, w.A; C_ = [rgb(x) for x in ('#ffd6e2', '#cfe8ff', '#fff1c9', '#d9f2d3', '#e6d8ff', '#ffdcc2')]
    def f(U, V): i = (np.floor(U / .5).astype(int) * 2 + np.floor(V / .5).astype(int) * 3) % 6; return np.array(C_)[i].astype('f')
    T.cloth(WHITE); folds_torso(T, .4); crew(T, WHITE); jacket(T, f, [(.26, -.3), (.22, .5), (.20, 1.2), (.20, 2.3)], .06); q = T.region(np.vstack([[(.26, -.3), (.22, .5), (.20, 2.3)], [(5.8, 2.3), (5.78, .5), (5.74, -.3)]])); T.knit(.075, .013); folds_torso(T, .7, seed=3); [T.cord([(s * .30, -.2), (s * .25, .5), (s * .23, 2.2)], .10, '#fff7ef', .035, 0) for s in (-1, 1)]; T.dots([(.24, y) for y in (.62, .96, 1.30, 1.64)], .050, '#f58fb4', .03, .4, holes=4); hem(T, '#fff7ef'); [T.shape(turn(flower(.13, 5), u, v), c_, None, .008) for u, v, c_ in ((.75, .75, '#f58fb4'), (-.75, 1.25, '#7db7f0'), (-.75, .28, '#ffb14a'))]; A.cloth(f, v1=1.72); A.knit(.075, .013); folds_sleeve(A, 1.5, 1.0, bag=.8); cuff(A, '#fff7ef'); return w
@piece('Girl', 'shirt', 'Q')
def Q_Bear(c='#b98556'):
    w = new('shirt', 'bear'); T, A = sweat(w, c, dark(c, .12), bag=.8, k=.8); [T.patch(turn(disc(.13), s * .27, .58), '#8f6038', .025, .025, .4) for s in (-1, 1)]; [T.patch(turn(disc(.07), s * .27, .59), '#e8c49a', .012, .015, .1) for s in (-1, 1)]; T.patch(turn(disc(.38, 40, .33), 0, .86), '#8f6038', .035, .03, .4); T.patch(turn(disc(.17, 30, .13), 0, .97), '#f0d3ae', .02, .02, .2); [T.dots([(s * .17, .80)], .042, '#1d1a24', .02, .7) for s in (-1, 1)]; T.dots([(0, .92)], .042, '#1d1a24', .025, .6); [T.dots([(s * .27, .93)], .045, '#ff9db0', .003, 0, 0) for s in (-1, 1)]; T.knit(.066, .010); A.knit(.066, .010); return w
@piece('Girl', 'shirt', 'Q')
def Q_Angel(): return R_Princess('#fbf9ff', '#ffffff', '#f0c14f', '#f0c14f')
@piece('Girl', 'pants', 'Q')
def Q_Angel_Skirt(): w = new('pants', 'angel'); skirt(w, 'Q_Angel_Skirt', '#fbf9ff', '#f0c14f', lines=[(.80, .85, '#f0c14f')], under='#e6e1f0', legs=lambda L: tights(L, '#fdfbff')); loafers(w.L, '#f0c14f', '#b98a24', top=1.62, bow='#ffffff'); w.sole = (185, 138, 36); return w
@piece('Girl', 'shirt', 'Q')
def Q_Crew():
    w = new('shirt', 'crewf'); T, A = w.T, w.A; c, r = '#2f4f93', '#d8404c'; T.cloth('#fbfaf8'); shirt_collar(T, WHITE, .30, .28, '#d4d0cc'); jacket(T, c, [(.34, -.3), (.18, .6), (.02, 1.0), (.0, 2.3)], .055, stitch=dark(c, .3)); folds_torso(T, .8, seed=2); lapels(T, c, .38, end=.96, w=.50, inner=.16, stitch='#f0c14f'); T.dots([(0, y) for y in (1.12, 1.38, 1.64)], .044, GOLD, .03, .9); T.patch([(-.44, .02), (.44, .02), (.12, .30), (-.12, .30)], r, .08, .04, .55); T.patch([(.02, .26), (.16, .26), (.42, .66), (.16, .70)], r, .075, .03, .55); T.dots([(.06, .28)], .07, dark(r, .1), .09, .2); T.shape([(-.62, .60), (-.34, .52), (-.38, .60), (-.46, .66), (-.62, .68), (-.78, .66), (-.86, .60), (-.90, .52)], '#f2c552', '#8a6424', .012, .025, .9); [welt(T, (s * .84, 1.36), (s * .50, 1.42), dark(c, .2), .06) for s in (-1, 1)]; longs(w, c); [w.A.band(v, v + .03, '#f2c552', .05, .006, .1, .7) for v in (1.40, 1.46)]; return w
# ---- other colours
@piece('Boy', 'shirt', 'Q')
def Q_Wizard(): return Q_Gown('#4a2f8c', '#f0c14f', '#27346a')
@piece('Girl', 'shirt', 'Q')
def Q_Magician_Red(): return Q_Magician('#26202a', '#c4263a', '#f0c14f')
@piece('Girl', 'shirt', 'Q')
def Q_Kimono_Pink(): return Q_Kimono('#e98aa8', '#ffdbe6', '#7c2a4a', '#f0c14f', '#fff3f7')
@piece('Girl', 'pants', 'Q')
def Q_Kimono_Pants_Red(): return Q_Kimono_Pants('#7c2a4a')
@piece('Girl', 'shirt', 'Q')
def Q_Hawaii_Coral(): return Q_Hawaii('#f0637c')
@piece('Girl', 'shirt', 'Q')
def Q_Knight_Red(): return Q_Knight('#b8283a')
@piece('Girl', 'shirt', 'Q')
def Q_Baseball_Pink(): return Q_Baseball('#8c2f5e', '#f0609a')
@piece('Girl', 'shirt', 'Q')
def Q_Bear_Cream(): return Q_Bear('#eed3b4')
