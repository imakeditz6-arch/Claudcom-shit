"""clothes for the family and for grown-ups in the crowd (own designs)"""
from designs import *
import math
def rolled(w, c, st, end=1.02):
    """shirt sleeve rolled up over the elbow"""
    A = w.A; A.cloth(c, v1=end); folds_sleeve(A, end - .16, .9); A.band(end - .17, end, lite(c, .12) if not callable(c) else c, .055, .03, .6); A.band(end - .10, end - .085, st, -.004, .0, 0); A.stitch(fr(end - .03), st); return A
def knit_vest(w, v_, dep=.80, edge=None):
    T = w.T; Q = np.array([(.40, -.3), (.40, .02), (.05, dep - .06), (0, dep)]); P = np.vstack([Q[:-1], [(0, dep)], mir(Q[:-1])[::-1], [(-3.31, -.31), (-3.31, 2.31), (3.31, 2.31), (3.31, -.31)]]); T.patch(P, v_, .045, .03, .6); m = T.region(P); T.wrinkle(.010, .6, .8, 1.3, 4, m); T.knit(.064, .010, m); e = edge or lite(v_, .14); T.cord([(-.43, -.12), (-.43, .03), (0, dep + .05), (.43, .03), (.43, -.12)], .075, e, .02, 0); hem(T, v_, 1.80); return T
@piece('Boy', 'shirt', 'Dad Knit Vest')
def F_Dad_Vest():
    w = new('shirt', 'dadvest'); T = w.T; p = plaid('#dfeafa', [(.25, .07, '#7ea2d4', .55), (.75, .07, '#7ea2d4', .55)], .22); T.cloth(p); folds_torso(T, .5); placket(T, p, .085, stitch='#7f9cc6'); buttons(T, WHITE, 0, .34, .8, 3, .028); shirt_collar(T, '#edf3fc', .31, .32, '#9db4d6'); knit_vest(w, '#34466b', .78); T.dots([(.0, y) for y in (.98, 1.22, 1.46, 1.70)], .036, '#6b4a30', .024, .4, holes=4); T.line([(0, .86), (0, 2.2)], .014, d=-.014); shirt_collar(T, '#edf3fc', .31, .32, '#9db4d6', band=False)
    for s in (-1, 1): welt(T, (s * .72, 1.28), (s * .38, 1.36), '#2a3a5b', .055)
    rolled(w, p, '#7f9cc6'); return w
@piece('Boy', 'pants', 'Dad Trousers')
def F_Dad_Trousers():
    w = new('pants', 'dadt'); T, L = w.T, w.L; c = '#a88d69'; waist(T, c, '#5a3622', GOLD, stitch=dark(c, .3)); L.cloth(c); folds_leg(L, 1.56, .9, stack=.9); L.fold([(0, .05), (.01, .9), (0, 1.60)], .022, .020, tint=-.10); L.fold([(2, .05), (2, 1.60)], .022, .02, tint=-.10); side_seams(L); L.line([(.48, -.05), (.70, .32)], .016, d=-.02); L.stitch([(.45, -.05), (.67, .33)], dark(c, .3)); back_pocket(L, c, dark(c, .3)); L.grain(.03); loafers(L, '#6b3f26', '#2a1812', top=1.58, strap='#7d4c2f'); w.sole = (42, 24, 18); return w
@piece('Girl', 'shirt', 'Mom Cozy Cardigan')
def F_Mom_Cardigan():
    w = new('shirt', 'momc'); T, A = w.T, w.A; c, r = '#e7d6ba', '#f1e5cf'; T.cloth('#a794c4'); folds_torso(T, .5); T.rib(-.3, 2.3, .055, .008); crew(T, '#b3a1cd', rx=.34, ry=.16); E = [(.42, -.3), (.36, .4), (.30, 1.0), (.27, 2.3)]; jacket(T, c, E, .065); q = np.maximum(T.region(np.vstack([E, mir(E)[::-1] + (6, 0)])), T.region(np.vstack([np.array(E) - (6, 0), mir(E)[::-1]]))); T.wrinkle(.014, .6, .8, 1.4, 6, q); T.knit(.080, .013, q)
    for s in (-1, 1):
        for u in (.62, .86): T.cord([(s * u, -.2), (s * u, 1.0), (s * u, 2.2)], .075, r, .022, 0, .35)
    hem(T, c, 1.82); [T.cord([(s * u, v) for u, v in [(.45, -.3), (.39, .4), (.33, 1.0), (.30, 2.3)]], .105, r, .035, 0) for s in (-1, 1)]; T.dots([(.33, y) for y in (.96, 1.26, 1.56)], .050, '#8a6242', .028, .45, holes=4)
    for s in (-1, 1): pocket(T, s * .72, 1.18, .40, .42, c, None, None, 0, .04); T.band(1.18, 1.25, r, .025, .02, .3, u0=s * .72 - .20, u1=s * .72 + .20)
    t = np.linspace(-1, 1, 24); T.line(np.c_[t * .24, .02 + .44 * (1 - np.abs(t) ** 1.7)], .016, '#e8b94a', .012, spec=.6); T.shape(turn(heart(.075), 0, .50), '#f0c14f', '#b98322', .012, .02, .6); A.cloth(c, v1=1.74); folds_sleeve(A, 1.50, 1.0, bag=1.0); A.knit(.080, .013); A.cord([(0, -.2), (0, 1.5)], .09, r, .022, 0, .35); cuff(A, r, 1.50, 1.74); return w
@piece('Girl', 'pants', 'Mom Blue Jeans')
def F_Mom_Jeans():
    w = new('pants', 'momj'); T, L = jeans(w, '#5f86b8', '#e0a45c', .30, 1.58, .8, k=.85); turnup(L, '#a9c3df', 1.46, 1.59, '#e0a45c'); L.band(1.59, 1.70, '#f7efe4', 0, 0, 0); sneaker(L, '#f8f3ea', '#d8b98f', '#d9a98a', '#fbf7f0', 1.70); w.sole = (216, 185, 143); return w
@piece('Girl', 'shirt', 'Stella Knit Sweater')
def F_Sis_Sweater():
    w = new('shirt', 'stella'); c = '#8c2438'; T, A = sweat(w, c, dark(c, .22), bag=.8, k=.9); T.band(.36, 1.02, '#f4ebe0', .0, .0, 0); T.band(.30, .36, '#f0b64a', 0, 0, 0); T.band(1.02, 1.08, '#f0b64a', 0, 0, 0); T.shape(turn(round_star(.30), 0, .70, 1, -8), '#f0b64a', '#8c2438', .03, .01); T.knit(.066, .010); T.text('STELLA', 0, 1.36, .24, '#f4ebe0', font='LuckiestGuy', edge=dark(c, .35), ew=.022, track=.02); crew(T, dark(c, .22)); hem(T, dark(c, .22))
    for v0, v1 in ((.60, .84), (.96, 1.20)): A.band(v0, v1, '#f4ebe0', 0, 0, 0)
    for v in (.58, .86, .94, 1.22): A.band(v - .02, v + .02, '#f0b64a', 0, 0, 0)
    A.knit(.066, .010); return w
@piece('Girl', 'pants', 'Black Flares')
def F_Sis_Flares():
    w = new('pants', 'sisf'); T, L = jeans(w, '#34343e', '#7a7a88', .30, 1.72, .7, k=.9, belt='#1c1a1f', buckle=SILVER); [L.shape(turn(round_star(s), u, v, 1, d), None or col, '#f4ebe0', .014, .008) for u, v, s, d, col in ((.40, 1.36, .13, 10, '#8c2438'), (-.20, 1.48, .09, -12, '#f0b64a'), (1.0, 1.42, .12, 0, '#8c2438'), (2.0, 1.40, .12, 8, '#f0b64a'))]; sneaker(L, '#24242b', '#f4f0ea', '#8c2438', WHITE, 1.74, kind='platform'); w.sole = (244, 240, 234); return w
@piece('Boy', 'shirt', 'Orion Hoodie')
def F_Bro_Hoodie():
    w = new('shirt', 'orion'); c = '#25262e'; T, A = sweat(w, c, hoodie=True, bag=.7, k=1.1); P = [(-.40, .44), (.24, .40), (-.13, .74), (.0, .77), (.13, .80), (-.27, 1.10), (.36, 1.12)]
    for a, b in ((0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 1), (5, 6)): T.line([P[a], P[b]], .014, '#9fb4ff', .002, .85, smoothit=False)
    for i, (u, v) in enumerate(P): T.shape(turn(star(.075 if i in (2, 3, 4) else .10, .38, 4), u, v), '#ffffff', None, .004, glow=.3)
    T.text('ORION', 0, 1.26 - .02, .15, '#dfe5ff', font='LuckiestGuy', track=.04); hood(T, c, lining='#3b3f55'); T.grain(.03); [A.band(a, b, '#f2f0ec', .004, .01, 0) for a, b in ((.56, .66), (.74, .84))]; A.grain(.03); return w
@piece('Boy', 'shirt', 'Navy Suit')
def F_Suit():
    w = new('shirt', 'suit'); T, A = w.T, w.A; c = '#2d3650'; T.cloth('#fbfaf8'); folds_torso(T, .4); shirt_collar(T, '#ffffff', .30, .30, '#d4d0cc'); tie(T, None, .10, 1.5, pat=stripes('#a92f3c', '#7c1d2a', .16, .5)); jacket(T, c, [(.42, -.3), (.30, .5), (.06, 1.05), (-.06, 1.2), (-.04, 2.3)], .05, stitch=dark(c, .3)); lapels(T, c, end=1.06, collar=dark(c, .15)); shirt_collar(T, '#ffffff', .30, .28, '#d4d0cc', band=False); T.dots([(.0, y) for y in (1.18, 1.46)], .045, '#161a28', .024, .4, holes=4)
    for s in (-1, 1): pocket(T, s * .66, 1.36, .40, .12, c, None, None, 0, .035)
    T.patch([(.50, .60), (.80, .57), (.80, .64), (.50, .67)], dark(c, .2), .01, .02, .3); T.patch([(.55, .60), (.62, .44), (.68, .56), (.74, .42), (.77, .58)], WHITE, .02, .015, .3); T.grain(.03); A.cloth('#fbfaf8', v1=1.74); A.band(-.3, 1.64, c, .05, .03, .5); folds_sleeve(A, 1.5, 1.0); A.dots([(1.75, y) for y in (1.40, 1.48, 1.56)], .028, '#161a28', .02, .4); A.grain(.03); return w
@piece('Boy', 'pants', 'Suit Trousers')
def F_Suit_Trousers():
    w = new('pants', 'suitt'); T, L = w.T, w.L; c = '#2d3650'; waist(T, c, '#17151a', SILVER, stitch=dark(c, .3)); L.cloth(c); folds_leg(L, 1.58, .8, stack=.8); L.fold([(0, .05), (.01, .9), (0, 1.62)], .022, .024, tint=-.14); L.fold([(2, .05), (2, 1.62)], .022, .02, tint=-.12); side_seams(L); back_pocket(L, c, dark(c, .3)); L.grain(.03); loafers(L, '#1f1b20', '#0f0d10', top=1.58); w.sole = (15, 13, 16); return w
@piece('Boy', 'shirt', 'Builder Vest')
def F_Builder():
    w = new('shirt', 'builder'); T, A = tee(w, '#5b6577', 1.0, k=.9); o, y, s = '#f47a1f', '#f7e23b', '#e9eef2'; jacket(T, o, [(.30, -.3), (.24, .4), (.06, .9), (.05, 2.3)], .05, stitch=dark(o, .3)); zipper(T, 0, .92, 2.3)
    for u in (-1, 1): T.band(-.3, 2.3, y, .004, .01, 0, u0=u * .66 - .13, u1=u * .66 + .13); T.band(-.3, 2.3, s, .006, .01, 0, u0=u * .66 - .07, u1=u * .66 + .07); T.band(-.3, 2.3, s, .006, .01, 0, u0=u * 2.5 - .07, u1=u * 2.5 + .07)
    T.band(1.30, 1.62, y, .008, .01, .1); T.band(1.38, 1.54, s, .012, .01, .1); folds_torso(T, .5, seed=5); return w
@piece('Girl', 'shirt', 'Office Blouse')
def F_Office():
    w = new('shirt', 'office'); T, A = w.T, w.A; c = '#f3f0fa'; T.cloth(c); folds_torso(T, .9); placket(T, c, .085, stitch='#c9c2dc'); buttons(T, '#d8d0ea', 0, .62, 1.7, 5, .026); shirt_collar(T, '#ffffff', .30, .30, '#c9c2dc'); ribbon(T, '#3a4470', .30, .95, True); longs(w, c, st='#c9c2dc'); T.grain(.02); return w
