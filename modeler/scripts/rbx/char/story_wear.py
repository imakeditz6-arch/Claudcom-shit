"""clothes for story characters: jobs, royals, heroes, sleepover (own designs)"""
from family_wear import *
hx3 = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
BK, NV = '#1d1c23', '#26324f'
def trousers(n, c, belt='#17151a', buckle=SILVER, shoe='#1f1b20', sole='#0f0d10', crease=True, k=.85, pockets=True):
    w = new('pants', n); T, L = w.T, w.L; waist(T, c, belt, buckle, stitch=dark(c, .3)); L.cloth(c); folds_leg(L, 1.58, k, stack=k)
    if crease: L.fold([(0, .05), (.01, .9), (0, 1.62)], .022, .022, tint=-.12); L.fold([(2, .05), (2, 1.62)], .022, .02, tint=-.10)
    side_seams(L)
    if pockets: back_pocket(L, c, dark(c, .3)); L.line([(.48, -.05), (.70, .32)], .016, d=-.02)
    L.grain(.03)
    if shoe: loafers(L, shoe, sole, top=1.58); w.sole = tuple(int(x) for x in rgb(sole) * (255 if rgb(sole).max() <= 1 else 1))
    return w
def shorts_sleeve(w, c, end=.86, st=None): A = w.A; A.cloth(c, v1=end); [A.fold([(-.9 + .5 * i, .10), (-.7 + .5 * i, .34), (-.45 + .5 * i, .62)], .04, .016, tint=.06) for i in range(5)]; A.band(end - .11, end, c, .03, .02, .5); A.stitch(fr(end - .09), st or dark(c, .3)); return A
def shield(r): return curve(np.array([(-.78, -.80), (-.40, -.72), (0, -1.0), (.40, -.72), (.78, -.80), (.74, .10), (.42, .66), (0, 1.0), (-.42, .66), (-.74, .10)]) * r, 80, True)
def open_coat(T, c, st, gap=.40):
    E = [(gap, -.3), (gap - .05, .4), (gap - .09, 1.1), (gap - .06, 2.3)]; jacket(T, c, E, .06, stitch=st); lapels(T, c, .42, end=1.02, w=.56, inner=gap - .12, stitch=st)
# ------------------------------------------------------------------ police
@piece('Boy', 'shirt', 'Police Shirt')
def R_Police():
    w = new('shirt', 'police'); T = w.T; c, s_ = NV, '#141b2e'; T.cloth(c); folds_torso(T, .8); placket(T, c, .085, stitch=s_); shirt_collar(T, c, .31, .31, s_); tie(T, '#12151f', .10, 1.42); T.patch(box(-.13, .96, .13, 1.01, .01), GOLD, .03, .015, .4, .9)
    for s in (-1, 1): pocket(T, s * .60, .74, .46, .46, c, .14, s_, .06, .03, GOLD)
    T.shape(turn(shield(.15), .60, .50), '#f2c552', '#8f6a1c', .02, .025, .8); T.shape(turn(round_star(.075), .60, .49), '#fff2c0'); T.patch(box(-.80, .56, -.40, .66, .015), GOLD, .02, .012, .4, .8); T.text('OFFICER', -.60, .61, .072, '#2a2210', 'Montserrat')
    T.text('POLICE', 3, .62, .40, WHITE, 'Montserrat', track=.03); T.band(1.70, 2.4, '#17161c', .04, .02, .5, .15); T.patch(box(-.17, 1.72, .17, 1.90, .02), SILVER, .06, .02, .4, .9, hole=box(-.11, 1.765, .11, 1.855, .01))
    for u in (-.72, .78, 1.6, 2.4, -1.6): T.patch(box(u - .15, 1.68, u + .15, 1.98, .04), '#201f27', .07, .03, .5, .2); T.dots([(u, 1.76)], .026, SILVER, .02, .8)
    A = shorts_sleeve(w, c, st=s_); A.shape(turn(shield(.20), 1, .40), '#33508c', '#f2c552', .025, .015); A.shape(turn(round_star(.09), 1, .38), '#f2c552'); return w
@piece('Boy', 'pants', 'Police Trousers')
def R_Police_Pants():
    w = trousers('policep', '#202a44', shoe=None); w.L.patch(box(.95, -.3, 1.05, 1.60), '#5d7fd0', .006, .01, .2); boots(w.L, '#1b1a20', '#0d0c10', 1.44, laces='#3a3944'); w.sole = (13, 12, 16); return w
# ------------------------------------------------------------------ hospital
@piece('Boy', 'shirt', 'Doctor Coat')
def R_Doctor():
    w = new('shirt', 'doctor'); T = w.T; c, st = '#fbfcfd', '#c5d0da'; T.cloth('#4fa8b8'); folds_torso(T, .5); vneck(T, '#3f93a4', .34, .50, .07, rib=False); open_coat(T, c, st, .42); folds_torso(T, .8, seed=4)
    for s in (-1, 1): pocket(T, s * .74, 1.22, .46, .50, c, None, st, 0, .04)
    pocket(T, .72, .62, .38, .36, c, None, st, .04, .03); T.cord([(.64, .44), (.64, .68)], .035, '#3a66c4', .035, .4); T.cord([(.74, .46), (.74, .68)], .035, '#d8404c', .035, .4)
    T.cord([(-.38, -.10), (-.40, .30), (-.30, .72), (-.18, .98)], .050, '#2a2f3a', .05, .4); T.cord([(.38, -.10), (.36, .26), (.22, .62), (.12, .84), (.12, 1.05)], .050, '#2a2f3a', .05, .4); T.dots([(-.16, 1.06)], .085, SILVER, .05, .9, rim='#5c626c')
    T.patch(box(-.94, .58, -.56, .80, .02), '#eef3f7', .03, .015, .4, stitch='#4fa8b8'); T.text('DOCTOR', -.75, .69, .080, '#2f7f90', 'Montserrat'); T.line([(3, 1.3), (3, 2.3)], .014, d=-.02); longs(w, c, 1.74, st=st); return w
@piece('Boy', 'shirt', 'Lab Coat')
def R_Lab():
    w = new('shirt', 'lab'); T = w.T; c, st = '#fbfcfd', '#c5d0da'; T.cloth('#7c68b8'); folds_torso(T, .5); turtle(T, '#8f7bca', .14); open_coat(T, c, st, .40); folds_torso(T, .8, seed=7)
    for s in (-1, 1): pocket(T, s * .74, 1.22, .46, .50, c, None, st, 0, .04)
    T.patch([(-.06, .60), (.06, .60), (.06, .82), (.22, 1.16), (-.22, 1.16), (-.06, .82)], '#e9f6ff', .02, .02, .3, .5); T.patch([(-.13, .98), (.13, .98), (.21, 1.15), (-.21, 1.15)], '#6fe08a', .025, .01, .1, .5); T.dots([(-.04, 1.05), (.07, 1.09), (.02, .92)], .022, '#d8ffe2', .01)
    pocket(T, .72, .62, .38, .36, c, None, st, .04, .03); T.cord([(.66, .44), (.66, .68)], .035, '#f0a03c', .035, .4); T.cord([(.76, .46), (.76, .68)], .035, '#4b7be0', .035, .4); T.line([(3, 1.3), (3, 2.3)], .014, d=-.02); longs(w, c, 1.74, st=st); return w
@piece('Girl', 'shirt', 'Nurse Scrubs')
def R_Scrubs():
    w = new('shirt', 'scrubs'); T = w.T; c, d = '#58b4c0', '#3c93a0'; T.cloth(c); folds_torso(T, .9); vneck(T, d, .36, .50, .085, rib=False); T.stitch([(-.42, .02), (0, .62), (.42, .02)], WHITE); pocket(T, .58, .76, .46, .46, c, None, WHITE, .05, .035); T.shape(turn(heart(.10), .58, .82), '#f2657f', WHITE, .018, .012)
    for s in (-1, 1): pocket(T, s * .60, 1.40, .52, .46, c, None, WHITE, 0, .035)
    T.patch(box(-.80, .56, -.36, .76, .02), WHITE, .03, .015, .4); T.text('NURSE', -.58, .66, .095, '#e0506c', 'Montserrat'); T.stitch(fr(1.95, -3, 3, 60), WHITE); shorts_sleeve(w, c, .86, WHITE); return w
@piece('Girl', 'pants', 'Scrub Pants')
def R_Scrub_Pants():
    w = new('pants', 'scrubp'); T, L = w.T, w.L; c = '#58b4c0'; waist(T, c, elastic=True, cord=WHITE, loops=False); L.cloth(c); folds_leg(L, 1.58, 1.0, stack=1.0); side_seams(L, WHITE); L.band(1.55, 1.66, c, .02, .02, .4); L.stitch(fr(1.57), WHITE); sneaker(L, WHITE, WHITE, '#f2879b', WHITE); w.sole = (240, 238, 234); return w
# ------------------------------------------------------------------ kitchen
@piece('Boy', 'shirt', 'Chef Jacket')
def R_Chef():
    w = new('shirt', 'chef'); T = w.T; c, st = '#fcfbf8', '#d3cdc6'; T.cloth(c); folds_torso(T, .9); T.patch([(-.44, .16), (.44, .16), (.36, 1.95), (-.36, 1.95)], c, .03, .025, .4, stitch=st); buttons(T, '#26252c', -.27, .36, 1.62, 5, .042); buttons(T, '#26252c', .27, .36, 1.62, 5, .042); turtle(T, c, .13, rib=False)
    r = '#d63a3a'; T.patch([(-.40, .02), (.40, .02), (.10, .30), (-.10, .30)], r, .05, .03, .5); T.patch([(-.10, .28), (.02, .28), (-.06, .56), (-.24, .50)], r, .045, .02, .5); T.patch([(.0, .28), (.11, .28), (.24, .52), (.08, .58)], dark(r, .08), .045, .02, .5); T.dots([(0, .29)], .062, r, .06, .2); pocket(T, .70, .68, .34, .34, c, None, st, .03, .025); T.cord([(.68, .48), (.68, .66)], .035, '#26252c', .03, .4)
    A = longs(w, c, 1.72, st=st); A.band(1.53, 1.56, r, .004, .01, 0); return w
@piece('Boy', 'pants', 'Chef Check Pants')
def R_Chef_Pants():
    w = new('pants', 'chefp'); T, L = w.T, w.L; p = checks('#f4f2ee', '#34343d', .10); a = '#fbfaf6'; L.cloth(p); folds_leg(L, 1.58, .9, stack=.9); side_seams(L); waist(T, p, elastic=True, loops=False, fly=False); T.band(1.52, 1.78, a, .05, .03, .5); T.cord([(-.10, 1.66), (-.34, 1.76), (-.10, 1.70)], .035, a, .03); L.patch(box(-1.02, -.35, .86, .92, .04), a, .045, .03, .55, stitch='#d3cdc6'); loafers(L, '#24222a', '#0f0d10', top=1.58); w.sole = (15, 13, 16); return w
@piece('Boy', 'shirt', 'Waiter Vest')
def R_Waiter():
    w = new('shirt', 'waiter'); T = w.T; c = '#25242c'; T.cloth('#fbfaf8'); folds_torso(T, .5); placket(T, '#fbfaf8', .085, stitch='#d4d0cc'); buttons(T, BK, 0, .42, .72, 2, .028); knit = vest_shape(T, c, .92); shirt_collar(T, WHITE, .30, .28, '#d4d0cc', band=False); T.dots([(0, y) for y in (1.10, 1.34, 1.58)], .040, '#c9a24a', .024, .8)
    for s in (-1, 1): T.patch([(0, .24), (s * .27, .13), (s * .30, .24), (s * .27, .36)], '#a92f3c', .06, .04, .5, .2); welt(T, (s * .74, 1.26), (s * .40, 1.33), dark(c, .3), .055)
    T.dots([(0, .245)], .060, '#8c2431', .07, .2); T.patch([(.52, .70), (.74, .67), (.72, .90), (.56, .90)], WHITE, .03, .02, .4); longs(w, '#fbfaf8', st='#d4d0cc'); return w
def vest_shape(T, c, dep):
    Q = np.array([(.42, -.3), (.42, .02), (.06, dep - .06), (0, dep)]); T.patch(np.vstack([Q[:-1], [(0, dep)], mir(Q[:-1])[::-1], [(-3.31, -.31), (-3.31, 2.31), (3.31, 2.31), (3.31, -.31)]]), c, .045, .03, .6, stitch=dark(c, .4)); T.line([(0, dep), (0, 2.2)], .014, d=-.016); folds_torso(T, .5, seed=3)
@piece('Boy', 'shirt', 'Pizza Polo')
def R_Pizza():
    w = new('shirt', 'pizza'); T = w.T; c, y = '#d8352f', '#ffd152'; T.cloth(c); folds_torso(T, 1.0); placket(T, c, .10, .05, .62, stitch='#8e1f1c'); buttons(T, WHITE, 0, .34, .54, 2, .028); shirt_collar(T, y, .32, .30, '#c78f1e'); q = turn(np.array([(-1, -.62), (0, -.84), (1, -.62), (0, 1)]) * .30, 0, 1.06, 1, 0); T.shape(curve(q, 60, True) if False else q, y, '#8a4a18', .03, .02); T.cord([(-.29, .88), (0, .82), (.29, .88)], .085, '#c97b32', .03); T.dots([(-.10, 1.00), (.12, .98), (.01, 1.16)], .052, '#c22a22', .015, .3)
    T.text('SLICE', 0, 1.50, .22, WHITE, edge='#8e1f1c', ew=.025, track=.03); T.text('SLICE', 3, .80, .42, y, edge='#8e1f1c', ew=.035, arc=.06); T.text('FAST PIZZA', 3, 1.16, .16, WHITE, 'Montserrat', track=.03); A = shorts_sleeve(w, c, .84, '#8e1f1c'); A.band(.70, .84, y, .03, .02, .4); return w
# ------------------------------------------------------------------ fire, garage, farm
def bars(P, v, y='#f6e03a', s='#e8edf0'): P.band(v, v + .20, y, .012, .012, .2); P.band(v + .06, v + .14, s, .016, .010, .1)
@piece('Boy', 'shirt', 'Firefighter Jacket')
def R_Fire():
    w = new('shirt', 'fire'); T, A = w.T, w.A; c = '#3a3a44'; T.cloth(c); folds_torso(T, 1.1); T.patch(box(-.13, .1, .13, 2.4, .02), c, .045, .025, .5, stitch='#6c6c78'); turtle(T, '#c9302c', .16, rib=False); [T.patch(box(-.17, y, .17, y + .09, .02), SILVER, .06, .02, .4, .8) for y in (.42, .86, 1.62)]; bars(T, 1.12); bars(T, .60)
    for s in (-1, 1): pocket(T, s * .70, 1.42, .56, .46, c, .15, '#6c6c78', 0, .06, None, True)
    T.shape(turn(shield(.16), .66, .40), '#c9302c', '#f2c552', .022, .02); T.text('FIRE', 3, .42, .32, '#f6e03a', 'Montserrat', track=.05); A.cloth(c, v1=1.74); folds_sleeve(A, 1.5, 1.2, bag=.5); bars(A, .62); bars(A, 1.34); A.grain(.03); return w
@piece('Boy', 'pants', 'Firefighter Pants')
def R_Fire_Pants():
    w = new('pants', 'firep'); T, L = w.T, w.L; c = '#3a3a44'; waist(T, c, '#c9302c', SILVER, stitch='#6c6c78'); L.cloth(c); folds_leg(L, 1.50, 1.1, stack=1.1); side_seams(L); cargo(L, c, .50, stitch='#6c6c78'); bars(L, 1.02); boots(L, '#1d1c22', '#c9302c', 1.40); w.sole = (180, 46, 42); return w
@piece('Boy', 'shirt', 'Mechanic Overall')
def R_Mechanic():
    w = new('shirt', 'mech'); T = w.T; c, st = '#3f618f', '#c9d6e8'; T.cloth(c); folds_torso(T, 1.1); zipper(T, 0, .12, 2.3); shirt_collar(T, c, .34, .32, st, gap=.10)
    for s in (-1, 1): pocket(T, s * .62, .70, .50, .46, c, .14, st, .03, .035)
    T.patch(turn(disc(.21, 40, .12), -.62, .44), WHITE, .025, .015, .4, stitch='#c9302c'); T.text('MAX', -.62, .44, .12, '#c9302c'); T.cord([(.56, .46), (.56, .70)], .06, SILVER, .04, .8); T.dots([(.56, .46)], .070, SILVER, .04, .8, holes=1); T.text('GARAGE', 3, .62, .34, '#f3c24a', edge='#22344f', ew=.03, arc=.06)
    T.dots([(.30, 1.36), (-.70, 1.52)], .10, '#2b415f', -.002, 0, 0); T.band(1.70, 1.90, '#2b2a32', .035, .02, .5); T.patch(box(-.13, 1.72, .13, 1.88, .02), SILVER, .05, .02, .4, .8); rolled(w, c, st, 1.02); return w
@piece('Boy', 'pants', 'Mechanic Pants')
def R_Mechanic_Pants():
    w = new('pants', 'mechp'); T, L = w.T, w.L; c, st = '#3f618f', '#c9d6e8'; T.cloth(c, 1.34); L.cloth(c); folds_leg(L, 1.54, 1.1, stack=1.0); side_seams(L, st); front_pocket(L, c, st); back_pocket(L, c, st); L.patch(box(-.34, .66, .34, 1.12, .04), dark(c, .12), .025, .02, .35, stitch=st); L.dots([(.2, 1.30), (-.3, .52)], .09, '#2b415f', -.002, 0, 0); boots(L, '#6d4a30', '#2a1a12', 1.42, laces='#d9b98a'); w.sole = (42, 26, 18); return w
@piece('Boy', 'shirt', 'Farmer Overall')
def R_Farmer():
    w = new('shirt', 'farmer'); T = w.T; p = plaid('#c23a34', [(.25, .15, '#5a1418', .75), (.62, .05, '#f3dcc0', .8), (.0, .04, '#5a1418', .6)], .46); d, st = '#54779f', '#e0a45c'; T.cloth(p); folds_torso(T, .7); placket(T, p, .085, stitch='#5a1418'); shirt_collar(T, p, .32, .31, '#5a1418'); overall_top(T, d, st); [T.dots([(s * .46, .74)], .060, GOLD, .035, .9, rim='#8a6424') for s in (-1, 1)]; pocket(T, 0, .84, .56, .40, d, None, st, 0, .05); T.stitch([(-.52, .64), (.52, .64)], st); T.band(1.70, 1.84, d, .03, .02, .4); T.stitch(fr(1.73, -3, 3, 80), st); rolled(w, p, '#5a1418'); return w
@piece('Boy', 'pants', 'Farmer Jeans')
def R_Farmer_Pants():
    w = new('pants', 'farmerp'); d, st = '#54779f', '#e0a45c'; T, L = w.T, w.L; T.cloth(d, 1.34); T.denim(.25); L.cloth(d); folds_leg(L, 1.46, 1.0); side_seams(L, st); front_pocket(L, d, st); back_pocket(L, d, st); L.denim(.30); L.patch(turn(box(-.24, -.22, .24, .22, .03), .05, .88, 1, 6), p_ := plaid('#c23a34', [(.25, .15, '#5a1418', .7), (.7, .05, '#f3dcc0', .8)], .24), .02, .02, .3, stitch='#f3dcc0'); boots(L, '#4f7a3e', '#27391f', 1.30); w.sole = (39, 57, 31); return w
# ------------------------------------------------------------------ music
@piece('Boy', 'shirt', 'Rock Star Leather')
def R_Leather():
    w = new('shirt', 'leather'); T, A = w.T, w.A; c, st = '#26252d', '#5c5b68'; T.cloth('#f3f0ec'); folds_torso(T, .6); crew(T, '#f3f0ec'); T.shape(turn(bolt(.30), 0, .86, 1, 10), '#e23b4e', BK, .025, .01); jacket(T, c, [(.30, -.3), (.34, .5), (.38, 1.2), (.40, 2.3)], .06, stitch=st, spec=.45); folds_torso(T, 1.0, seed=5); lapels(T, c, .40, end=.98, w=.60, inner=.26, stitch=st, spec=.45)
    for s in (-1, 1): T.line([(s * .92, 1.30), (s * .60, 1.42)], .05, SILVER, .02, spec=.8); T.dots([(s * u, v) for u, v in ((.62, .30), (.72, .42), (.62, .50))], .026, SILVER, .03, .9)
    T.band(1.84, 2.4, c, .03, .02, .4, .4); T.shape(turn(round_star(.40), 3, .92), None or '#e23b4e', '#f3f0ec', .035, .02); T.text('ROCK', 3, 1.52, .30, '#f3f0ec', edge='#e23b4e', ew=.025); A.cloth(c, v1=1.74, spec=.45); folds_sleeve(A, 1.52, 1.4, bag=.4); A.line([(1.6, 1.2), (1.6, 1.72)], .05, SILVER, .02, spec=.8); A.band(1.56, 1.74, c, .03, .02, .4, .4); A.dots([(x, 1.65) for x in np.arange(-1.9, 1.5, .24)], .026, SILVER, .03, .9); return w
# ------------------------------------------------------------------ royal
def ermine(P, C, w=.17):
    P.cord(C, w, '#fdfaf4', .06, 0, .55); q = curve(C, 60); P.bump(lambda U, V: 0 * U); [P.shape([(x, y - .035), (x + .018, y + .035), (x - .018, y + .035)], '#2a2730', None, .01, .0) for x, y in q[3:-2:7]]
@piece('Boy', 'shirt', 'Royal Robe')
def R_King():
    w = new('shirt', 'king'); T, A = w.T, w.A; r, g = '#a3202f', '#efbd4a'; T.cloth('#f7efe0'); folds_torso(T, .5); T.patch(box(-.24, .1, .24, 2.4), '#f7efe0', .02, .02, .3); [T.line([(s * .20, .1), (s * .20, 2.2)], .03, g, .015, spec=.7) for s in (-1, 1)]; T.dots([(0, y) for y in (.50, .78, 1.06, 1.34)], .052, g, .03, .9, rim='#8a5f14'); jacket(T, r, [(.40, -.3), (.38, .5), (.36, 1.2), (.40, 2.3)], .06, stitch=g); folds_torso(T, 1.0, seed=6)
    for s in (-1, 1): ermine(T, [(s * .46, .30), (s * .44, .8), (s * .42, 1.4), (s * .46, 2.2)]); scatter_ = [T.shape(turn(flower(.075, 4), s * u, v), g, None, .008, .4) for u, v in ((.92, .60), (.76, .96), (1.02, 1.28), (.78, 1.62))]
    T.patch(half(.98, .42), '#fdfaf4', .07, .05, .6); T.patch(half(.98, .34, 3), '#fdfaf4', .07, .05, .6); [T.shape([(x, y - .035), (x + .018, y + .035), (x - .018, y + .035)], '#2a2730', None, .01) for x, y in ((-.72, .16), (-.45, .28), (-.16, .34), (.16, .34), (.45, .28), (.72, .16), (2.4, .12), (2.8, .22), (3.2, .22), (3.6, .12))]; cut(T, half(.30, .10)); T.dots([(0, .40)], .10, '#3f7be0', .05, .9, rim=g); T.band(1.62, 1.76, g, .03, .02, .5, .7); T.dots([(0, 1.69)], .075, '#d8404c', .05, .9, rim='#8a5f14')
    A.cloth(r, v1=1.74); folds_sleeve(A, 1.44, 1.2, bag=.8); [A.shape(turn(flower(.075, 4), u, v), g, None, .008, .4) for u, v in ((-1.2, .40), (0, .62), (1, .40), (.4, 1.10), (-.8, 1.12), (1.5, 1.0))]; A.band(1.46, 1.74, '#fdfaf4', .06, .04, .5); [A.shape([(x, 1.56), (x + .018, 1.63), (x - .018, 1.63)], '#2a2730', None, .01) for x in np.arange(-1.9, 2, .30)]; return w
@piece('Boy', 'pants', 'Royal Pants')
def R_King_Pants():
    w = trousers('kingp', '#f1e6d2', belt='#7a1722', buckle=GOLD, shoe=None, crease=False, pockets=False); w.L.patch(box(.93, -.3, 1.07, 1.4), '#efbd4a', .008, .01, .2, .5); boots(w.L, '#5c2433', '#241016', 1.14); w.L.band(1.14, 1.26, '#efbd4a', .05, .02, .5, .7); w.sole = (36, 16, 22); return w
@piece('Girl', 'shirt', 'Princess Bodice')
def R_Princess(c='#f7a9c8', p='#fff3f8', g='#f0c14f', sash='#f08cb4'):
    w = new('shirt', 'princess'); T, A = w.T, w.A; T.cloth(c); folds_torso(T, .5); T.patch([(-.44, .1), (.44, .1), (.20, 1.70), (-.20, 1.70)], p, .02, .02, .35); [T.cord([(-.36 + i * .035, .50 + i * .24), (.36 - i * .035, .62 + i * .24)], .026, g, .02, .5) for i in range(5)]; [T.cord([(.36 - i * .035, .50 + i * .24), (-.36 + i * .035, .62 + i * .24)], .026, g, .02, .5) for i in range(5)]
    [T.line([(s * .45, .1), (s * .21, 1.70)], .035, g, .015, spec=.6) for s in (-1, 1)]; T.dots([(s * u, v) for s in (-1, 1) for u, v in ((.70, .86), (.90, 1.14), (.62, 1.34), (.86, 1.58))], .024, '#fff3f8', .02, .7); T.patch(half(.62, .30), p, .04, .03, .45); T.patch(half(.62, .24, 3), p, .04, .03, .45); T.dots([tuple(q) for q in half(.62, .30)[1:-1:2]], .032, WHITE, .03, .7); cut(T, half(.34, .13)); T.shape(turn(heart(.085), 0, .40), '#7ec8ff', g, .022, .03, .9); T.band(1.70, 2.4, sash, .03, .02, .4)
    A.cloth(p, v1=1.72); folds_sleeve(A, 1.5, .7); A.band(-.3, .62, c, .09, .07, .6); [A.fold([(u, -.1), (u * 1.02, .56)], .05, .03, tint=.08) for u in np.arange(-2, 2, .26)]; A.band(.60, .68, g, .03, .02, .5, .6); A.band(1.60, 1.72, c, .03, .02, .4); A.band(1.58, 1.61, g, .02, .01, .2, .6); return w
@piece('Girl', 'pants', 'Princess Skirt')
def R_Princess_Skirt():
    w = new('pants', 'princess'); skirt(w, 'R_Princess_Skirt', '#f7a9c8', '#f08cb4', lines=[(.78, .82, '#f0c14f'), (.86, .97, '#fff3f8')], under='#f3dbe6', legs=lambda L: knee_socks(L, '#fff6fa', 1.00, '#f7a9c8')); loafers(w.L, '#f08cb4', '#c9628c', top=1.60, bow='#f0c14f'); w.sole = (201, 98, 140); return w
# ------------------------------------------------------------------ hero, ninja, space
@piece('Boy', 'shirt', 'Star Hero Suit')
def R_Hero(c='#2f5fd0', r='#d8303c', y='#ffd23f'):
    w = new('shirt', 'hero'); T, A = w.T, w.A; T.cloth(c, spec=.18); folds_torso(T, .45); [T.line([(s * .12, 1.10), (s * .52, 1.30), (s * .60, 1.70)], .012, dark(c, .2), -.012) for s in (-1, 1)]; T.line([(-.70, .98), (-.36, 1.12), (0, 1.02), (.36, 1.12), (.70, .98)], .014, dark(c, .2), -.012); T.patch(turn(disc(.36), 0, .72), r, .03, .03, .45, .3); T.line(turn(disc(.36), 0, .72).tolist() + [turn(disc(.36), 0, .72)[0].tolist()], .035, y, .02, spec=.5); T.shape(turn(round_star(.27), 0, .70), y, None, .03, .4)
    T.cord([(-1.0, -.1), (-.50, .20), (0, .26), (.50, .20), (1.0, -.1)], .12, r, .06, .2); T.patch(np.vstack([[(1.8, -.3), (2.06, .8), (1.96, 2.35), (4.04, 2.35), (3.94, .8), (4.2, -.3)]]), r, .05, .03, .6, .15); [T.fold([(3 + u * .7, .05), (3 + u, 2.2)], .06, .035, tint=.06) for u in (-.72, -.36, 0, .36, .72)]; T.shape(turn(round_star(.32), 3, .80), y, None, .012, .3); T.band(1.70, 1.90, y, .035, .02, .5, .5); T.dots([(0, 1.80)], .13, r, .04, .6, rim='#b98a1c')
    A.cloth(c, v1=1.30, spec=.18); folds_sleeve(A, 1.2, .5); A.cloth(r, 1.18, 9, spec=.25); A.band(1.14, 1.26, y, .03, .02, .5, .4); return w
@piece('Boy', 'pants', 'Star Hero Pants')
def R_Hero_Pants(c='#2f5fd0', r='#d8303c', y='#ffd23f', so='#8a1a22'):
    w = new('pants', 'herop'); T, L = w.T, w.L; T.cloth(c, 1.34); L.cloth(c, spec=.18); folds_leg(L, 1.0, .45); L.line([(-.5, .70), (0, .82), (.5, .70)], .014, dark(c, .2), -.012); boots(L, r, so, 1.02, spec=.4); L.band(1.0, 1.12, y, .05, .02, .5, .5); w.sole = hx3(so); return w
@piece('Boy', 'shirt', 'Ninja Wrap')
def R_Ninja():
    w = new('shirt', 'ninja'); T, A = w.T, w.A; c, r = '#2a2b36', '#c62f3b'; T.cloth('#181820'); T.patch([(.38, -.3), (-.30, .98), (-.30, 2.35), (-3.31, 2.35), (-3.31, -.31), (-.46, -.31), (-.36, .1)], c, .03, .03, .5); T.patch([(-.38, -.3), (.34, 1.10), (.34, 2.35), (3.31, 2.35), (3.31, -.31), (.46, -.31), (.36, .1)], c, .05, .03, .6); folds_torso(T, 1.0); T.cord([(-.40, -.2), (-.02, .46), (.36, 1.14), (.40, 2.2)], .10, '#454757', .03, 0, .4); T.cord([(.40, -.2), (.06, .30)], .10, '#454757', .02, 0, .3)
    T.band(1.44, 1.78, r, .05, .03, .6); [T.fold([(-3, v), (0, v + .02), (3, v)], .03, .02, tint=.08) for v in (1.53, 1.62, 1.70)]; T.patch([(-.62, 1.52), (-.40, 1.50), (-.42, 2.10), (-.60, 2.14)], r, .07, .03, .6); T.patch([(-.46, 1.52), (-.28, 1.54), (-.18, 2.02), (-.36, 2.06)], dark(r, .08), .075, .03, .6); T.dots([(-.44, 1.60)], .10, r, .09, .1); T.shape(turn(star(.26, .30, 4), 3, .80), '#aeb4c4', '#5a5f70', .02, .02, .6)
    A.cloth(c, v1=1.0); folds_sleeve(A, .95, 1.0, bag=.6); A.cloth('#454757', .98, 1.72); [A.line([(-2, v), (2, v + .10)], .016, d=-.02) for v in np.arange(.98, 1.7, .11)]; A.band(.96, 1.04, r, .03, .02, .4); return w
@piece('Boy', 'pants', 'Ninja Pants')
def R_Ninja_Pants():
    w = new('pants', 'ninjap'); T, L = w.T, w.L; c = '#2a2b36'; T.cloth(c, 1.34); L.cloth(c); folds_leg(L, 1.05, 1.3, stack=1.4); L.cloth('#454757', 1.10, 1.70); [L.line([(-2, v), (2, v + .10)], .016, d=-.02) for v in np.arange(1.10, 1.68, .11)]; L.band(1.06, 1.14, '#c62f3b', .03, .02, .4); loafers(L, '#1a1a21', '#0c0c10', top=1.66); w.sole = (12, 12, 16); return w
@piece('Boy', 'shirt', 'Space Suit')
def R_Astro():
    w = new('shirt', 'astro'); T, A = w.T, w.A; c, o, g = '#f1f3f7', '#f2772e', '#a9b2c2'; T.cloth(c); folds_torso(T, 1.2); T.band(-.3, .16, g, .07, .04, .5, .5); T.patch(box(-.46, .62, .46, 1.22, .06), '#dfe4ec', .07, .04, .6, stitch=g); T.patch(box(-.38, .70, .02, .92, .02), '#1c2740', .02, .015, .3, .6); T.line([(-.34, .84), (-.26, .84), (-.22, .75), (-.17, .89), (-.13, .82), (-.02, .82)], .018, '#5df2a0', .01, smoothit=False); T.dots([(.14, .80), (.28, .80)], .048, '#e2433f', .035, .7); T.dots([(.14, 1.05)], .048, '#4aa3ff', .035, .7); T.dots([(.28, 1.05)], .048, '#ffd23f', .035, .7); [T.line([(-.36, v), (0, v)], .022, g, .01) for v in (1.02, 1.10)]
    for s in (-1, 1): T.cord([(s * .46, 1.10), (s * .74, 1.30), (s * .96, 1.10), (s * 1.10, .70)], .08, o if s > 0 else '#4a78d0', .05, .3)
    T.shape(turn(disc(.15), .72, .42), '#24407c', o, .022, .02); T.shape(turn(round_star(.08), .72, .41), WHITE); T.text('SPACE', -.72, .42, .10, '#24407c', 'Montserrat'); T.patch(box(2.35, .30, 3.65, 1.60, .10), '#dfe4ec', .09, .06, .6, stitch=g); T.text('SPACE', 3, .62, .24, '#24407c', 'Montserrat'); [T.patch(box(3 + s * .30 - .20, .86, 3 + s * .30 + .20, 1.44, .06), '#cbd2de', .05, .04, .5) for s in (-1, 1)]; T.band(1.74, 1.90, g, .04, .03, .5, .4)
    A.cloth(c, v1=1.74); folds_sleeve(A, 1.45, 1.4, bag=.6); A.band(.56, .68, o, .012, .012, .2); [A.line(fr(v), .02, dark(c, .2), -.02) for v in (.82, .92, 1.02)]; A.band(1.46, 1.60, g, .05, .03, .5, .5); A.cloth('#e6e9ef', 1.60, 9); A.shape(turn(round_star(.15), 1, .32), '#24407c', None, .012); return w
@piece('Boy', 'pants', 'Space Pants')
def R_Astro_Pants():
    w = new('pants', 'astrop'); T, L = w.T, w.L; c, o, g = '#f1f3f7', '#f2772e', '#a9b2c2'; T.cloth(c, 1.34); L.cloth(c); folds_leg(L, 1.30, 1.3); L.band(.42, .54, o, .012, .012, .2); [L.line(fr(v), .02, dark(c, .2), -.02) for v in (.78, .88, .98)]; cargo(L, c, .60, stitch=g); boots(L, '#dfe4ec', '#5d6577', 1.34); L.band(1.32, 1.44, g, .05, .03, .5, .5); w.sole = (93, 101, 119); return w
# ------------------------------------------------------------------ sleepover, cheer
def dreams(P, w_, n, v1, seed): r = np.random.default_rng(seed); [P.shape(turn((round_star(.085) if i % 3 else moon(.12)), -w_ / 2 + (i + .5) * w_ / n + r.uniform(-.05, .05), v, 1, r.uniform(-25, 25)), '#ffe08a' if i % 3 else WHITE, None, .004) for j, v in enumerate(np.arange(.30, v1, .36)) for i in range(j % 2, n, 2)]
@piece('Boy', 'shirt', 'Star Pajama')
def R_Pajama():
    w = new('shirt', 'pajama'); T = w.T; c, t = '#5b77c4', '#dfe8ff'; T.cloth(c); dreams(T, 6, 16, 1.9, 1); folds_torso(T, 1.1); T.patch(box(-.11, .1, .11, 2.4), c, .02, .02, .35); [T.line([(s * .11, .1), (s * .11, 2.2)], .020, t, .01) for s in (-1, 1)]; buttons(T, WHITE, 0, .60, 1.76, 4, .042); shirt_collar(T, c, .38, .36, t, gap=.12, band=False); pocket(T, .62, .78, .44, .42, c, None, t, 0, .03); T.line([(.40, .80 - .02), (.84, .80 - .02)], .02, t, .012); A = longs(w, c, 1.72, st=t); dreams(A, 4, 10, 1.4, 3); A.line(fr(1.54), .022, t, .012); return w
@piece('Boy', 'pants', 'Star Pajama Pants')
def R_Pajama_Pants():
    w = new('pants', 'pajamap'); T, L = w.T, w.L; c, t = '#5b77c4', '#dfe8ff'; waist(T, c, elastic=True, cord=WHITE, loops=False, fly=False); L.cloth(c); dreams(L, 4, 10, 1.45, 5); folds_leg(L, 1.56, 1.1, stack=1.2); side_seams(L); L.line(fr(1.56), .022, t, .012); L.cloth('#fbf6f0', 1.66, 9); L.band(1.60, 1.72, c, .03, .02, .4); L.patch(turn(disc(.46, 40, .22), 0, 1.80), '#f4ede4', .06, .06, .4); [L.dots([(s * .16, 1.76)], .036, '#2a2630', .02, .5) for s in (-1, 1)]; L.dots([(0, 1.83)], .040, '#f29bb0', .025, .2); w.sole = (226, 214, 200); return w
@piece('Girl', 'shirt', 'Cheer Top')
def R_Cheer():
    w = new('shirt', 'cheer'); T, A = w.T, w.A; c, o = '#fbf8f4', '#f2694a'; T.cloth(c); folds_torso(T, .7); T.band(1.34, 1.46, o, .006, .01, 0); T.band(1.52, 1.57, o, .006, .01, 0); hem(T, o, 1.82); vneck(T, o, .36, .40, .08); T.shape(turn(round_star(.17), 0, .60 + .02), '#ffc93c', o, .02, .015); T.text('STARS', 0, 1.02, .30, o, edge='#ffc93c', ew=.022, arc=.05); T.text('STARS', 3, .76, .34, o, edge='#ffc93c', ew=.022, arc=.05); A.cloth(c, v1=1.72); folds_sleeve(A, 1.5, .9); cuff(A, o); [A.band(a, b, o, .006, .01, 0) for a, b in ((.52, .64), (.70, .75))]; return w
@piece('Boy', 'shirt', 'Rival Football Shirt')
def R_Rival():
    """same cut as the football shirt, other team"""
    from wear import Panel
    old = Panel.text
    def text(s, t, *a, **k): return old(s, {'SUNNY CITY': 'ROCK TOWN'}.get(t, t), *a, **k)
    Panel.text = text
    try: w = ALL['B_Football']['f']()
    finally: Panel.text = old
    return w
@piece('Girl', 'shirt', 'Star Heroine Suit')
def R_Heroine(): return R_Hero('#7443d0', '#ff62aa', '#ffd560')
@piece('Girl', 'pants', 'Star Heroine Pants')
def R_Heroine_Pants(): return R_Hero_Pants('#7443d0', '#ff62aa', '#ffd560', '#b03a72')
