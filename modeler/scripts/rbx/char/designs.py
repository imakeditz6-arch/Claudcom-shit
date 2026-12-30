"""All clothes. Every function paints one piece. Own designs."""
import zlib
from parts import *
from out import Wear
ALL = {}
def piece(sex, kind, title):
    def d(f): ALL[f.__name__] = dict(f=f, sex=sex, kind=kind, title=title); return f
    return d
def new(kind, n): return Wear(kind, zlib.crc32(n.encode()) % 9973)
def both(w, fn):
    """paint the two legs one by one, so patterns, rips and chains are not mirrored"""
    from wear import Panel
    fn(w.X, 0); P = Panel(4, seed=w.X.seed + 7); fn(P, 1); w.Y = w.flipped(P)
def fr(v, a=-2, b=2, n=40): q = np.linspace(a, b, n); return np.c_[q, q * 0 + v]
def tee(w, c, end=.80, under=None, neck=None, k=.8, uend=1.72, ucuff=None, st=None, boxy=0):
    """t-shirt with short sleeves, maybe long sleeves under it"""
    T, A = w.T, w.A; T.cloth(c); folds_torso(T, k); T.band(1.93, 2.4, c, .012, .02, .25); T.stitch(fr(1.955, -3, 3, 60), st or dark(c, .25)); crew(T, neck if neck is not None else c, stitch=st or dark(c, .22))
    if under is not None: A.cloth(under, v1=uend); folds_sleeve(A, uend - .1, .9); cuff(A, ucuff if ucuff is not None else under, uend - .12, uend); A.band(-.3, end, c, .055, .03, .75)
    else: A.cloth(c, v1=end)
    q = A.region(None, -.3, end); A.wrinkle(.012, .4, .8, 1.3, 4, q); [A.fold([(-.9 + .5 * i, .10), (-.7 + .5 * i, .34), (-.45 + .5 * i, .60)], .04, .016, tint=.06) for i in range(5)]; A.stitch(fr(end - .045), st or dark(c, .25))
    if under is None: A.band(end - .02, end, dark(c, .25), 0, 0, 0)
    return T, A
def sweat(w, c, rib=None, hoodie=False, end=1.72, bag=.4, k=1.0, neck=True, cords=WHITE, inner=None, lining=None, pocket_=True, tips=None):
    """sweatshirt or hoodie"""
    T, A = w.T, w.A; r_ = rib if rib is not None else (dark(c, .12) if not callable(c) else '#333333'); T.cloth(c); folds_torso(T, k); hem(T, r_)
    if not hoodie and neck: crew(T, r_)
    A.cloth(c, v1=end); folds_sleeve(A, end - .17, k, bag=bag); cuff(A, r_, end - .18, end)
    if hoodie and pocket_: kangaroo(T, c if not callable(c) else c, stitch=None if not callable(c) else '#222222')
    return T, A
def longs(w, c, end=1.72, k=.9, cuff_=None, st=None):
    """shirt sleeves"""
    A = w.A; A.cloth(c, v1=end); folds_sleeve(A, end - .18, k); A.band(end - .19, end, cuff_ if cuff_ is not None else c, .035, .02, .5); cutv(A, end); s = st if st is not None else (dark(c, .28) if not callable(c) else '#222222'); A.stitch(fr(end - .16), s); A.stitch(fr(end - .03), s); A.dots([(1.62, end - .095)], .028, WHITE, .02, .5, holes=4); return A
def argyle(base, c1, c2, ln, s=.5):
    def f(U, V):
        x, y = U / s, V / (s * 1.3); d = lambda a, b: np.abs(((x - a + .5) % 1) - .5) + np.abs(((y - b + .5) % 1) - .5); out = np.empty((*U.shape, 3), 'f'); out[:] = rgb(base); alt = ((np.floor(x + .5) % 2) == 0)[..., None]
        m = np.clip((.5 - d(0, 0)) * s * PPU * .8 + .5, 0, 1)[..., None]; out = out * (1 - m) + np.where(alt, rgb(c1), rgb(c2)) * m; e = np.abs(((x + y + .5) % 1) - .5), np.abs(((x - y + .5) % 1) - .5)
        for q in e: k = ((q < .022) & (((U + V * .7) * 30 % 1) < .62))[..., None]; out = np.where(k, rgb(ln), out)
        return out
    return f
def denim_top(p, c, st, b=None): p.denim(.25, blotch=b or (lambda U, V: .55 * noise(U.shape, 90, 5, 2)))


# =============================== BOYS: TOPS ===============================
@piece('Boy', 'shirt', 'Lightning Hoodie')
def B_Lightning_Hoodie():
    w = new('shirt', 'lightning'); c, y = '#3d414d', '#ffc93c'; T, A = sweat(w, c, hoodie=True); T.shape(turn(bolt(.40), 0, .82, 1, 8), y, '#16161c', .035, .012); hood(T, c, cords=WHITE); T.grain(.03)
    T.shape(turn(bolt(.34), 3, 1.32, 1, 8), y, '#16161c', .03, .012); A.band(.62, .74, y, .004, .01, 0); A.band(.78, .82, y, .004, .01, 0); A.grain(.03); return w
@piece('Boy', 'shirt', 'Blue Flannel')
def B_Blue_Flannel():
    w = new('shirt', 'flannel'); T = w.T; p = plaid('#2f5f9e', [(.25, .16, '#16233f', .75), (.62, .05, '#e9eef5', .85), (.74, .02, '#e9eef5', .7), (.0, .05, '#0f1830', .6)], .50)
    T.cloth('#f1efec'); folds_torso(T, .6); crew(T, '#f7f5f2'); T.shape(turn(round_star(.16), 0, .72), INK); jacket(T, p, [(.36, -.3), (.40, .3), (.46, 1.0), (.50, 1.7), (.56, 2.3)], .045, stitch='#1a2740'); folds_torso(T, .9, seed=4)
    for s in (-1, 1): pocket(T, s * .74, .52, .36, .40, p, .13, '#1a2740', button=WHITE)
    shirt_collar(T, p, .40, .30, '#1a2740', gap=.30, band=False); longs(w, p, st='#1a2740'); return w
@piece('Boy', 'shirt', 'Flame Tee')
def B_Flame_Tee():
    w = new('shirt', 'flame'); T, A = tee(w, '#1f1f26', under='#e9e6e1', k=1.1)
    for P, S_, rg, v0 in ((T, 6, 13, 2.02), (A, 4, 9, .82)):
        for col, k in (('#d8321f', 1.0), ('#ff7a1c', .74), ('#ffd23f', .46)):
            r = np.random.default_rng(4); [P.shape(turn(flame(.62 * k * q, .56 * k), -S_ / 2 + (i + .5) * S_ / rg, v0 + .02), col, t=.004) for i, q in enumerate(r.uniform(.65, 1.25, rg))]
    T.text('BLAZE', 0, .74, .34, '#ffd23f', edge='#d8321f', ew=.028, arc=.07); return w
@piece('Boy', 'shirt', 'Navy Varsity')
def B_Navy_Varsity():
    w = new('shirt', 'varsity'); T, A = w.T, w.A; n, cr, rd = '#24365e', '#efe5d2', '#c8323a'; T.cloth(n); folds_torso(T, 1.0); hem(T, n, 1.76)
    for a, b in ((1.80, 1.85), (1.89, 1.94)): T.band(a, b, cr, .004, .01, 0)
    crew(T, n, .34, .16, .11); T.line(half(.395, .215)[1:-1], .03, cr); T.line([(0, .26), (0, 2.05)], .016, d=-.02); T.stitch([(.06, .3), (.06, 1.75)], dark(n, .4)); T.dots([(-.03 + .03, y) for y in np.linspace(.42, 1.86, 6)], .042, cr, .03, .7, .5, rim='#b9ac94')
    T.text('S', -.50, .72, .62, cr, edge=rd, ew=.045, t=.03); [welt(T, (s * .78, 1.12), (s * .56, 1.42), cr) for s in (-1, 1)]; T.text('STAR', 3, .56, .34, cr, edge=rd, ew=.025, arc=.10); T.shape(turn(round_star(.30), 3, 1.08), cr, rd, .035, .02); T.text('07', 3, 1.10, .20, n)
    A.cloth(cr, v1=1.72, spec=.25); folds_sleeve(A, 1.54, 1.2, bag=.6); cuff(A, n); A.band(1.58, 1.61, cr, .004, .01, 0); A.band(1.65, 1.68, cr, .004, .01, 0); A.shape(turn(round_star(.17), 1, .42), rd, n, .025, .01); return w
@piece('Boy', 'shirt', 'Utility Vest')
def B_Utility_Vest():
    w = new('shirt', 'utility'); T, A = w.T, w.A; o, k_ = '#6d7350', '#25262c'; T.cloth(k_); folds_torso(T, .8); turtle(T, k_, .14); jacket(T, o, [(.05, -.3), (.05, .22), (.045, 1.0), (.045, 2.3)], .05, stitch=dark(o, .4)); cut_ = half(.42, .24)
    T.patch(cut_, k_, -.03, .03, 0); turtle(T, k_, .14); folds_torso(T, .6, seed=3); zipper(T, 0, .26, 2.3, '#1b1c20', pull=.36); s_ = dark(o, .4)
    for s in (-1, 1): pocket(T, s * .55, .52, .50, .42, o, .15, s_, 0, .045, INK, True); pocket(T, s * .55, 1.24, .62, .56, o, .18, s_, 0, .06, INK, True); T.cord([(s * .82, -.1), (s * .82, .46)], .09, '#2a2b30', .025, .1); T.patch(box(s * .82 - .07, .30, s * .82 + .07, .40, .02), INK, .04, .02, .5, .5)
    T.patch(box(2.35, .45, 3.65, 1.10, .05), o, .03, .03, .4, stitch=s_); T.text('SQUAD', 3, .78, .28, '#e6e2d4', 'Montserrat', track=.06); T.band(1.90, 2.4, dark(o, .15), .025, .02, .4)
    A.cloth(k_, v1=1.72); folds_sleeve(A, 1.55, 1.1); cuff(A, k_); A.patch(box(.72, .30, 1.28, .52, .03), '#3a3c44', .02, .02, .4, stitch='#777b86'); w.label('01', 1, .41, .15, '#e6e2d4', font='Montserrat'); return w
@piece('Boy', 'shirt', 'Rugby Polo')
def B_Rugby_Polo():
    w = new('shirt', 'rugby'); T, A = w.T, w.A; p = stripes('#f0e7d6', '#254a3c', .56, .5, off=.10); T.cloth(p); folds_torso(T, 1.0); hem(T, '#254a3c', 1.90, True); T.patch(half(.30, .13), dark('#254a3c', .4), 0, 0, 0); placket(T, '#f7f3ea', .08, .02, .62, '#c9bfae'); buttons(T, '#e8e0cf', 0, .20, .52, 3); shirt_collar(T, '#f7f3ea', .32, .30, '#c9bfae', gap=.03, band=False)
    T.shape(turn(round_star(.10), .55, .47), '#d9ac4f'); T.text('8', 3, .98, .80, '#f7f3ea', edge='#1b362c', ew=.03); A.cloth(p, v1=1.72); folds_sleeve(A, 1.55); cuff(A, '#254a3c'); return w
@piece('Boy', 'shirt', 'Long Coat and Chain')
def B_Coat_Chain():
    w = new('shirt', 'coat'); T, A = w.T, w.A; c, k_ = '#c4a67c', '#212228'; T.cloth(k_); folds_torso(T, .7); turtle(T, k_, .15); chain(T, [(-.36, .10), (-.22, .46), (0, .60), (.22, .46), (.36, .10)], SILVER, .032, 40); T.patch(turn(round_star(.085), 0, .70), SILVER, .03, .02, .5, .9)
    jacket(T, c, [(.42, -.3), (.40, .3), (.36, 1.1), (.42, 2.3)], .06, stitch=dark(c, .25)); folds_torso(T, .8, seed=5); lapels(T, c, .44, end=1.12, w=.62, inner=.36, stitch=dark(c, .25)); [welt(T, (s * .92, 1.34), (s * .62, 1.42), c, .09) for s in (-1, 1)]; T.dots([(.52, 1.28), (.52, 1.56)], .05, '#5a4128', .025, .5, holes=4); T.line([(3, .1), (3, 2.1)], .014, d=-.016); T.band(1.60, 1.70, c, .03, .02, .5, u0=1.1, u1=4.9)
    A.cloth(c, v1=1.74); folds_sleeve(A, 1.56, 1.0); A.band(1.50, 1.58, c, .03, .02, .5); A.patch(box(.90, 1.49, 1.05, 1.59, .02), '#5a4128', .03, .02, .4, .5, hole=box(.94, 1.52, 1.01, 1.56)); A.stitch(fr(1.70), dark(c, .25)); return w
@piece('Boy', 'shirt', 'Denim over Hoodie')
def B_Denim_Hoodie():
    w = new('shirt', 'denimhood'); T, A = w.T, w.A; h, d, st = '#ece8e1', '#4d7098', '#d79b4a'; T.cloth(h); folds_torso(T, .6); T.band(1.80, 2.4, dark(h, .08), .02, .02, .3); T.rib(1.81, 2.3); m0 = T.region(None); jacket(T, d, [(.34, -.3), (.36, .4), (.40, 1.2), (.42, 2.3)], .05); q = T.region(np.vstack([[(.34, -.3), (.36, .4), (.40, 1.2), (.42, 2.3)], [(6 - .42, 2.3), (6 - .40, 1.2), (6 - .36, .4), (6 - .34, -.3)]]))
    folds_torso(T, .8, seed=6); T.denim(.25, q, blotch=lambda U, V: .55 * noise(U.shape, 90, 5, 2)); E = [(.34, .3), (.36, .4), (.40, 1.2), (.42, 1.74)]
    for s in (-1, 1): [T.stitch([(s * (u + e), v) for u, v in E], st) for e in (.035, .12)]; pocket(T, s * .72, .56, .40, .42, d, .15, st, button=SILVER); T.line([(s * .56, 1.0), (s * .60, 1.76)], .012, d=-.014); T.stitch([(s * .585, 1.0), (s * .625, 1.76)], st); T.dots([(s * .40, y) for y in (.62, .98, 1.34, 1.68)], .030, SILVER, .02, .8)
    T.line([(2.2, .5), (3.8, .5)], .014, d=-.016); T.stitch([(2.2, .53), (3.8, .53)], st); T.band(1.76, 2.4, d, .03, .02, .45, u0=.42, u1=5.58); T.band(1.76, 2.4, d, .03, .02, .45, u0=-5.58, u1=-.42); T.denim(.2, T.region(box(.42, 1.76, 5.58, 2.3))); T.stitch(fr(1.79, .45, 5.55, 90), st); hood(T, h, cords='#cfc8bd')
    A.cloth(d, v1=1.72); folds_sleeve(A, 1.54, 1.1); A.line([(1.6, -.1), (1.7, 1.55)], .014, d=-.016); A.stitch([(1.63, 0), (1.73, 1.55)], st); A.band(1.54, 1.72, d, .03, .02, .5); cutv(A, 1.72); A.denim(.25, blotch=lambda U, V: .6 * np.exp(-((V - 1.0) / .25) ** 2) - .2); A.stitch(fr(1.57), st); A.dots([(1.5, 1.63)], .03, SILVER, .02, .8); return w
@piece('Boy', 'shirt', 'Black School Uniform')
def B_School_Black():
    w = new('shirt', 'gakuran'); T, A = w.T, w.A; c, g = '#23242e', '#dcb159'; T.cloth(c); folds_torso(T, 1.0); T.patch(half(.46, .15, e=6), c, .05, .04, .5); T.patch(half(.46, .13, 3, e=6), c, .05, .04, .5); T.line([(0, 0), (0, 2.1)], .016, d=-.022); T.line([(.05, .18), (.05, 2.1)], .010, d=-.008); T.line([(-.44, .135), (0, .165), (.44, .135)], .014, g, smoothit=True)
    buttons(T, g, 0, .32, 1.78, 5, .058, 0, .9, rim='#a87d2e'); T.dots([(-.30, .075)], .035, g, .02, .9); pocket(T, .56, .52, .36, .06, c, None, dark(c, .5), 0); [welt(T, (s * .82, 1.40), (s * .46, 1.40), c, .11) for s in (-1, 1)]; T.line([(3, .2), (3, 2.1)], .014, d=-.016); T.band(1.94, 2.4, c, .012, .02, .3)
    A.cloth(c, v1=1.74); folds_sleeve(A, 1.58, 1.0); A.band(1.50, 1.53, g, .006, .01, .1); A.dots([(1.65, 1.60), (1.65, 1.68)], .032, g, .02, .9); return w
@piece('Boy', 'shirt', 'Sweater Vest and Tie')
def B_Vest_Tie():
    w = new('shirt', 'vesttie'); T, A = w.T, w.A; v_, s1, s2 = '#d9c096', '#8a2432', '#25365c'; T.cloth('#f5f3f0'); folds_torso(T, .5); shirt_collar(T, '#fbfaf8', .30, .32, '#d4d0cc'); tie(T, None, .10, 1.2, pat=lambda U, V: np.where((((U * .9 + V) / .11) % 1 < .36)[..., None], rgb('#e4c56a'), rgb(s1)).astype('f'))
    V_ = np.array([(.40, -.3), (.40, .02), (.05, .84), (0, .90)]); P = np.vstack([V_, mir(V_)[::-1][1:]]); T.patch(np.vstack([V_[:-1], [(0, .90)], mir(V_[:-1])[::-1] + (0, 0), [(-3.31, -.31), (-3.31, 2.31), (3.31, 2.31), (3.31, -.31)]]), v_, .045, .03, .6); m = T.region(np.vstack([V_[:-1], [(0, .90)], mir(V_[:-1])[::-1], [(-3.31, -.31), (-3.31, 2.31), (3.31, 2.31), (3.31, -.31)]])); T.knit(.07, .010, m)
    for a, col in ((.030, s2), (.085, s1)): T.line([(-.41 - a, -.05), (-.41 - a, .03), (0, .90 + a * 1.9), (.41 + a, .03), (.41 + a, -.05)], .032, col, smoothit=False)
    shirt_collar(T, '#fbfaf8', .30, .32, '#d4d0cc', band=False); hem(T, v_, 1.80); T.band(1.84, 1.875, s2, .003, .01, 0); T.band(1.90, 1.935, s1, .003, .01, 0); T.shape([(.46, .56), (.70, .56), (.70, .74), (.58, .84), (.46, .74)], s2, '#e4c56a', .02, .015); T.shape(turn(round_star(.07), .58, .68), '#e4c56a'); longs(w, '#f5f3f0', st='#d0ccc8'); return w
@piece('Boy', 'shirt', 'Neon Gamer Hoodie')
def B_Neon_Gamer():
    w = new('shirt', 'neon'); c, cy, mg = '#17181f', '#21e6ff', '#ff3fb4'; T, A = sweat(w, c, hoodie=True, k=1.2, cords=cy); G = dict(col=None)
    def glow(P, L, col, wd=.030): P.line(L, wd * 3.2, col, alpha=.28, soft=1, smoothit=False); P.line(L, wd, lite(col, .25), smoothit=False)
    for s, col in ((-1, cy), (1, mg)): glow(T, [(s * .98, .42), (s * .62, .42), (s * .44, .62), (s * .44, 1.02), (s * .62, 1.18), (s * .98, 1.18)], col); glow(T, [(3 + s * .9, .98), (3 + s * .5, .98), (3 + s * .3, 1.18), (3 + s * .3, 1.7)], col)
    T.text('GG', 0, .84, .46, WHITE, edge=mg, ew=.025); T.text('PRESS START', 3, 1.50, .13, cy, 'Montserrat', track=.05); hood(T, c, cords=cy, tips=mg, lining=mg); glow(A, [(-2.2, .50), (.7, .50), (1.0, .70), (2.2, .70)], cy); glow(A, [(-2.2, .60), (.62, .60), (.92, .80), (2.2, .80)], mg); A.band(1.50, 1.53, cy, 0, 0, 0); return w
@piece('Boy', 'shirt', 'Stars Basketball Jersey')
def B_Basketball():
    w = new('shirt', 'jersey'); T, A = tee(w, '#f3f1ee', .72, k=.6); c, y = '#c9283a', '#ffd166'; E = [(.52, -.3), (.46, .02), (.30, .22), (0, .30)]; P = np.array([(-.86, -.3), (-.86, 2.3), (.86, 2.3)])
    arm = [(.80, -.3), (.80, .25), (.92, .55), (1.22, .72), (1.5, .75), (1.78, .72), (2.08, .55), (2.20, .25), (2.20, -.3)]; nk = [(-.44, -.3), (-.42, .04), (-.24, .24), (0, .30), (.24, .24), (.42, .04), (.44, -.3)]; body_ = np.vstack([nk, arm, [(3.31, -.3), (3.31, 2.3), (-3.31, 2.3), (-3.31, -.3)], mir(arm)[::-1]]); T.patch(body_, c, .04, .03, .55, .10); [T.line(np.array(q)[1:-1] if len(q) == 7 else np.array(q)[1:-1] * (s, 1), .05, col, d=.01) for q, s in ((nk, 1), (arm, 1), (arm, -1)) for col in (y,)]; folds_torso(T, .8, seed=3)
    T.text('STARS', 0, .62, .30, WHITE, edge='#1d2747', ew=.025, arc=.06); T.text('10', 0, 1.12, .62, WHITE, edge='#1d2747', ew=.035); T.text('10', 3, 1.05, .74, WHITE, edge='#1d2747', ew=.035)
    for s in (-1, 1): T.patch(box(s * 1.5 - .12, .80, s * 1.5 + .12, 2.3), '#1d2747', .008, .01, .1); [T.line([(s * 1.5 + q, .80), (s * 1.5 + q, 2.3)], .022, y) for q in (-.12, .12)]
    return w
@piece('Boy', 'shirt', 'Football Jersey')
def B_Football():
    w = new('shirt', 'football'); T, A = w.T, w.A; a, b = '#2f7fd6', '#f4f4f2'; p = stripes(a, b, .40, .5, False, .10); T.cloth(p, spec=.12); folds_torso(T, .9); vneck(T, '#173a6b', .32, .34, .06); T.patch([(-.70, .42), (-.44, .42), (-.44, .62), (-.57, .74), (-.70, .62)], '#173a6b', .02, .02, .3); T.shape(turn(round_star(.085), -.57, .56), '#ffd166'); T.text('SUNNY CITY', 0, 1.0, .185, '#173a6b', edge=WHITE, ew=.035); T.patch(box(2.4, .36, 3.6, 1.5, .06), a, .004, .02, .1); T.text('LEO', 3, .56, .24, WHITE); T.text('7', 3, 1.10, .78, WHITE, edge='#173a6b', ew=.03); hem(T, '#173a6b', 1.93, False)
    A.cloth(a, v1=.84, spec=.12); [A.fold([(-.9 + .5 * i, .10), (-.7 + .5 * i, .34), (-.45 + .5 * i, .60)], .04, .016, tint=.06) for i in range(5)]; A.wrinkle(.010, .4); A.band(.72, .84, '#173a6b', .02, .02, .4); A.band(.62, .66, b, .004, .01, 0); cutv(A, .84); A.band(1.45, 1.62, b, .03, .03, .4); A.rib(1.45, 1.62); A.patch(turn(round_star(.05), 1, 1.53), a, 0, 0, 0); A.a[(A.V > .84) & (A.V < 1.45)] = 0; return w
@piece('Boy', 'shirt', 'Argyle Sweater')
def B_Argyle():
    w = new('shirt', 'argyle'); b = '#7a4a35'; T, A = sweat(w, b, dark(b, .2), neck=False, bag=.5, k=.9); p = argyle(b, '#e8d3ae', '#c0683a', '#fff3dc'); T.band(.46, 1.62, p, .0, .0, 0); T.knit(.066, .010); shirt_collar(T, '#f7f4ef', .32, .28, '#cfcac3'); T.patch(ring(half(.45, .24), half(.36, .15)), dark(b, .2), .03, .03, .5); shirt_collar(T, '#f7f4ef', .33, .29, '#cfcac3', band=False); A.knit(.066, .010); [A.band(q, q + .035, '#e8d3ae', .003, .01, 0) for q in (.60, .70)]; return w
@piece('Boy', 'shirt', 'Orange Puffer Vest')
def B_Puffer_Vest():
    w = new('shirt', 'puffervest'); h, o = '#8d929b', '#ef7a26'; T, A = sweat(w, h, hoodie=True, pocket_=False, k=.8); jacket(T, o, [(.045, -.3), (.045, .6), (.045, 1.4), (.045, 2.3)], .05, spec=.30)
    m = 1 - np.clip((.07 - np.abs(T.U)) * 40, 0, 1); s_ = .30; q = ((T.V + .06) / s_) % 1; T.z += .11 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)) * m; T.sh *= 1 - .40 * np.exp(-(np.minimum(q, 1 - q) / .06) ** 2) * m; r = np.random.default_rng(3)
    for i in range(7):
        for u in np.arange(-3, 3, .17): T.fold([(u + r.normal(0, .03), i * s_ - .06 + .01), (u + r.normal(0, .03), i * s_ - .06 + r.uniform(.05, .12))], .018, -.020, 6)
    zipper(T, 0, .1, 2.3, '#5a2c10', pull=.44); hood(T, h, cords=WHITE); T.patch(box(.42, .60, .78, .76, .02), '#23242b', .02, .02, .4); T.text('PEAK', .60, .68, .12, WHITE, 'Montserrat'); return w
@piece('Boy', 'shirt', 'Skeleton Hoodie')
def B_Skeleton():
    w = new('shirt', 'skeleton'); c, b = '#1c1c22', '#efece4'; T, A = sweat(w, c, hoodie=True, pocket_=False, k=1.1)
    for k_ in (0, 3):
        [T.shape(turn(box(-.055, -.045, .055, .045, .025), k_, y), b) for y in np.arange(.52, 1.72, .115)]
        for i, (wd, y) in enumerate(((.52, .56), (.60, .74), (.62, .92), (.58, 1.10), (.46, 1.28))): [T.line([(k_ + s * .10, y), (k_ + s * wd * .62, y - .05), (k_ + s * wd, y + .05), (k_ + s * (wd - .06), y + .15), (k_ + s * (wd - .24), y + .18)], .070, b, d=.004) for s in (-1, 1)]
        [T.shape(curve(np.array([(.08, 1.56), (.30, 1.46), (.56, 1.50), (.52, 1.70), (.28, 1.78), (.10, 1.72)]) * (s, 1) + (k_, 0), 40, True), b) for s in (-1, 1)]
    zipper(T, 0, .2, 2.3, c, '#6d6f78', .03, None); hood(T, c, cords='#efece4')
    for v0, v1 in ((.14, .84), (.98, 1.44)): A.line([(1, v0 + .06), (1, v1 - .06)], .10, b, smoothit=False); [A.shape(turn(disc(.075), 1 + x, y), b) for x in (-.055, .055) for y in (v0 + .06, v1 - .06)]; A.line([(0, v0 + .06), (0, v1 - .06)], .09, b, smoothit=False); [A.shape(turn(disc(.068), x, y), b) for x in (-.05, .05) for y in (v0 + .06, v1 - .06)]
    return w
@piece('Boy', 'shirt', 'Red Track Jacket')
def B_Track_Red():
    w = new('shirt', 'track'); T, A = w.T, w.A; c, b = '#c22632', '#f5f2ee'; T.cloth(c, spec=.22); folds_torso(T, 1.2); T.patch([(-3.31, -.31), (3.31, -.31), (3.31, .46), (1.0, .46), (0, .74), (-1.0, .46), (-3.31, .46)], '#1f2430', .012, .02, .2, .2); T.line([(-1.0, .46), (0, .74), (1.0, .46)], .045, b, smoothit=False); T.line([(1.0, .46), (3.3, .46)], .045, b, smoothit=False); T.line([(-1.0, .46), (-3.3, .46)], .045, b, smoothit=False); turtle(T, '#1f2430', .16); zipper(T, 0, .0, 2.3, '#14161c', pull=.30); hem(T, '#1f2430', 1.82); [welt(T, (s * .80, 1.14), (s * .62, 1.52), b, .035) for s in (-1, 1)]; T.text('RUNNER', 3, .92, .26, b, edge=None, arc=.0, slant=.18); T.shape(turn(bolt(.09), .52, .84), b)
    A.cloth(c, v1=1.72, spec=.22); folds_sleeve(A, 1.55, 1.2, bag=.4); [A.patch(box(1 + q - .045, -.3, 1 + q + .045, 1.54), b, .008, .01, .2) for q in (-.17, 0, .17)]; cuff(A, '#1f2430'); return w
@piece('Boy', 'shirt', 'Camo Hoodie')
def B_Camo_Hoodie():
    w = new('shirt', 'camo'); p = blobs(['#7c8160', '#4e5a3c', '#2f3529', '#b3a981'], [.15, .55, .85], .34, 11); T, A = w.T, w.A; T.cloth(p); folds_torso(T, 1.1); hem(T, '#343a2c'); kangaroo(T, p, stitch='#20241b'); T.patch(box(-.44, .66, .44, .98, .04), '#20231c', .015, .02, .35); T.text('EXPLORE', 0, .82, .17, '#e9e3cf', 'Montserrat', track=.04); hood(T, blobs(['#7c8160', '#4e5a3c', '#2f3529', '#b3a981'], [.15, .55, .85], .30, 23), lining='#20241b', cords='#e9e3cf')
    A.cloth(blobs(['#7c8160', '#4e5a3c', '#2f3529', '#b3a981'], [.15, .55, .85], .34, 31, 4), v1=1.72); folds_sleeve(A, 1.55, 1.1, bag=.4); cuff(A, '#343a2c'); return w


# =============================== BOYS: PANTS ===============================
def jeans(w, c, st, wear=.30, end=1.66, stack=1.0, belt=None, buckle=SILVER, k=1.0, cen=.62, L=None):
    T, L = w.T, L if L is not None else w.L; waist(T, c, belt, buckle, stitch=st); T.denim(.2, T.region(None) if belt is None else T.region(None, 1.86, 3)); L.cloth(c); folds_leg(L, end, k, stack=stack); side_seams(L, st); front_pocket(L, c, st); back_pocket(L, c, st); L.denim(wear, blotch=lambda U, V: np.exp(-((U - .02) / .28) ** 2 - ((V - cen) / .42) ** 2) - .35 * np.exp(-((np.abs(U) - 1) / .22) ** 2)); return T, L
@piece('Boy', 'pants', 'Ripped Blue Jeans')
def B_Ripped_Jeans():
    w = new('pants', 'ripped'); 
    def leg(L, i): jeans(w, '#5d86b5', '#d79b4a', end=1.62, L=L); rip(L, (.05, -.02)[i], (.86, .74)[i], (.52, .42)[i], (.22, .16)[i], 3 + 5 * i); rip(L, (-.10, .12)[i], (1.16, 1.02)[i], (.30, .46)[i], (.12, .20)[i], 5 + 6 * i); turnup(L, '#9db9d6', 1.52, 1.66, '#d79b4a'); sneaker(L, WHITE, accent='#c93a3a', stripe='bars', top=1.66)
    both(w, leg); w.sole = (240, 238, 234); return w
@piece('Boy', 'pants', 'Black Ripped Jeans')
def B_Black_Jeans():
    w = new('pants', 'blackrip'); 
    def leg(L, i):
        jeans(w, '#2b2c33', '#5c5e68', .22, belt='#15151a', L=L); rip(L, (.02, -.04)[i], (.84, .66)[i], (.58, .40)[i], (.30, .12)[i], 8 + 3 * i, thread='#b9bcc4'); rip(L, (.10, .02)[i], (1.22, .96)[i], (.34, .56)[i], (.10, .28)[i], 9 + 3 * i, thread='#b9bcc4'); chain(L, [(.62, .02), (.92, .34), (1.30, .42), (1.74, .10)], SILVER, .036, 34) if i == 0 else None; sneaker(L, '#1b1b20', WHITE, '#f2f0ec', WHITE, 1.52, WHITE, kind='high', star_=WHITE)
    both(w, leg); w.sole = (240, 238, 234); return w
@piece('Boy', 'pants', 'Khaki Cargo')
def B_Khaki_Cargo():
    w = new('pants', 'khaki'); T, L = w.T, w.L; c = '#a98f63'; waist(T, c, '#4a3524', GOLD, stitch=dark(c, .35)); L.cloth(c); folds_leg(L, 1.56, 1.1); side_seams(L, dark(c, .35)); front_pocket(L, c); back_pocket(L, c, dark(c, .35)); L.patch(box(-.44, .62, .44, 1.14, .04), c, .018, .02, .35, stitch=dark(c, .35)); cargo(L, c, stitch=dark(c, .35), button='#4a3524'); L.grain(.04); boots(L, '#6b4327', '#2b1d14', 1.42, '#d8b98a'); w.sole = (43, 29, 20); return w
@piece('Boy', 'pants', 'Black Tech Cargo')
def B_Tech_Cargo():
    w = new('pants', 'tech'); T, L = w.T, w.L; c = '#26282f'; waist(T, c, '#101116', '#8f96a3', stitch='#4b4f5b'); L.cloth(c, spec=.10); folds_leg(L, 1.60, 1.3, stack=1.4); side_seams(L, '#4b4f5b'); cargo(L, c, .66, stitch='#4b4f5b', button='#8f96a3'); L.band(1.28, 1.35, '#101116', .03, .02, .5); L.patch(box(.86, 1.265, 1.10, 1.365, .02), '#8f96a3', .03, .02, .4, .8, hole=box(.91, 1.29, 1.05, 1.34)); L.cord([(1.24, .62), (1.34, 1.0), (1.26, 1.40)], .05, '#e2483d', .02); L.cord([(.45, .10), (.58, .55), (.70, .70)], .05, '#101116', .02); w.label('X-01', 1.0, 1.10, .11, '#e8e8ea', font='Montserrat'); L.band(1.54, 1.66, c, .04, .03, .5); L.rib(1.55, 1.66); sneaker(L, '#34363f', WHITE, '#e2483d', '#e8e8ea', kind='runner', stripe='zig'); w.sole = (240, 238, 234); return w
@piece('Boy', 'pants', 'Grey Sweatpants')
def B_Sweatpants():
    w = new('pants', 'sweatpants'); T, L = w.T, w.L; c = '#8f939c'; waist(T, c, elastic=True, cord=WHITE, loops=False); L.cloth(c); folds_leg(L, 1.52, 1.5, stack=1.4); front_pocket(L, c); back_pocket(L, c, dark(c, .3)); w.label('COZY', .0, .30, .15, WHITE); L.band(1.50, 1.64, dark(c, .10), .035, .03, .5); L.rib(1.51, 1.64); L.grain(.05); sneaker(L, WHITE, WHITE, '#23242b', '#23242b', stripe='band', sock=WHITE); w.sole = (240, 238, 234); return w
@piece('Boy', 'pants', 'Navy Track Pants')
def B_Track_Pants():
    w = new('pants', 'trackp'); T, L = w.T, w.L; c = '#1f2430'; waist(T, c, elastic=True, cord=WHITE, loops=False); L.cloth(c, spec=.20); folds_leg(L, 1.58, 1.3, stack=1.3); [L.patch(box(1 + q - .042, -.3, 1 + q + .042, 1.60), WHITE, .008, .01, .2) for q in (-.16, 0, .16)]; L.line([(.46, .03), (.60, .36)], .016, d=-.02); L.band(1.56, 1.68, c, .03, .03, .45, .2); L.rib(1.57, 1.68); sneaker(L, '#c22632', WHITE, WHITE, WHITE, stripe='bars', kind='runner'); w.sole = (240, 238, 234); return w
@piece('Boy', 'pants', 'Grey School Trousers')
def B_School_Trousers():
    w = new('pants', 'schoolt'); T, L = w.T, w.L; c = '#5b5f69'; waist(T, c, '#1c1a1c', SILVER, stitch=dark(c, .3)); L.cloth(c); folds_leg(L, 1.58, .8, stack=.8); L.fold([(0, .05), (.01, .9), (0, 1.62)], .022, .022, tint=-.12); L.fold([(2, .05), (2, 1.62)], .022, .02, tint=-.10); side_seams(L); L.line([(.50, -.05), (.72, .30)], .016, d=-.02); back_pocket(L, c, dark(c, .3)); L.grain(.045); loafers(L, '#4a2a20', '#1c1213', top=1.58); w.sole = (28, 18, 19); return w
@piece('Boy', 'pants', 'Red Plaid Pants')
def B_Plaid_Pants():
    w = new('pants', 'plaidp'); T, L = w.T, w.L; p = plaid('#b3262f', [(.25, .15, '#1a1518', .72), (.60, .045, '#f3d9a4', .8), (.75, .04, '#1a1518', .7), (.0, .03, '#f1efe9', .55)], .50); waist(T, p, '#17151a', SILVER, stitch='#1a1518'); 
    def leg(L, i): L.cloth(p); folds_leg(L, 1.46, 1.1); side_seams(L); back_pocket(L, p, '#1a1518'); chain(L, [(.60, .02), (.95, .30), (1.35, .34), (1.76, .08)], SILVER, .034, 34) if i == 0 else None; zipper(L, .02, .72, 1.02, INK, SILVER, .03, None); boots(L, '#1b1a1f', '#2b2a30', 1.36, '#e9d9a8')
    both(w, leg); w.sole = (43, 42, 48); return w
@piece('Boy', 'pants', 'Camo Pants')
def B_Camo_Pants():
    w = new('pants', 'camop'); T, L = w.T, w.L; q = blobs(['#8d8a78', '#5d5f55', '#33352f', '#c6c0aa'], [.10, .55, .85], .34, 43); waist(T, q, '#23231f', SILVER, stitch='#23231f'); 
    def leg(L, i): p = blobs(['#8d8a78', '#5d5f55', '#33352f', '#c6c0aa'], [.10, .55, .85], .34, (41, 52)[i], 4); L.cloth(p); folds_leg(L, 1.56, 1.2, stack=1.3); side_seams(L, '#23231f'); cargo(L, p, .68, stitch='#23231f', button=INK); L.band(1.52, 1.66, '#33352f', .035, .03, .5); L.rib(1.53, 1.66); sneaker(L, '#ded6c4', WHITE, '#5d5f55', '#33352f', stripe='swoop')
    both(w, leg); w.sole = (240, 238, 234); return w
@piece('Boy', 'pants', 'Beige Chinos')
def B_Chinos():
    w = new('pants', 'chino'); T, L = w.T, w.L; c = '#cdb48b'; waist(T, c, '#7a4b2b', GOLD, stitch=dark(c, .25)); L.cloth(c); folds_leg(L, 1.52, .9); side_seams(L); L.line([(.48, -.05), (.70, .32)], .016, d=-.02); L.stitch([(.45, -.05), (.67, .33)], dark(c, .3)); back_pocket(L, c, dark(c, .25)); turnup(L, lite(c, .22), 1.42, 1.56, dark(c, .25)); a = L.region(None, 1.56, 1.70); L.band(1.56, 2.4, '#26406e', .0, .0, 0); L.rib(1.56, 1.7); sneaker(L, '#26406e', WHITE, '#f1ede4', WHITE, 1.68); w.sole = (240, 238, 234); return w
@piece('Boy', 'pants', 'Basketball Shorts')
def B_Basket_Shorts():
    w = new('pants', 'bshorts'); T, L = w.T, w.L; c, y = '#c9283a', '#ffd166'; waist(T, c, elastic=True, cord=WHITE, loops=False, line=y); L.cloth('#202127', spec=.12); folds_leg(L, 1.4, .7); L.band(-.3, .96, c, .07, .03, .8, .15); q = L.region(None, -.3, .95); L.wrinkle(.02, .5, .8, 1.8, 5, q); [L.fold([(u, .12), (u + .08, .5), (u + .02, .92)], .05, .024, tint=.08) for u in (-1.7, -1.2, -.35, .15, .5, 1.55)]; L.patch(box(.86, -.3, 1.14, .96), '#1d2747', .008, .01, .1); [L.line([(1 + s * .14, -.3), (1 + s * .14, .96)], .028, y, smoothit=False) for s in (-1, 1)]; L.band(.89, .93, y, .004, .01, 0); w.label('10', -.02, .62, .26, WHITE, edge='#1d2747', ew=.02)
    sneaker(L, '#f2f0ec', '#c9283a', '#c9283a', INK, 1.46, None, WHITE, 'high', 'swoop'); w.sole = (201, 40, 58); return w
@piece('Boy', 'pants', 'Star Baggy Jeans')
def B_Star_Jeans():
    w = new('pants', 'starj'); T, L = jeans(w, '#93b1cf', '#f1ede4', .35, 1.70, 1.5, k=1.3); r = np.random.default_rng(2)
    for u, v, s, d in ((-.02, .56, .30, 8), (.98, .34, .22, -12), (.95, .98, .28, 10), (-.98, .70, .24, 0), (2.02, 1.0, .30, -8), (.10, 1.24, .22, -14), (-1.2, 1.3, .18, 12), (1.45, 1.38, .17, 20)): L.patch(turn(round_star(s), u, v, 1, d), '#27406b', .012, .015, .15, stitch='#c9d8e8', inset=.022)
    sneaker(L, '#27406b', WHITE, '#f1ede4', WHITE, 1.70, WHITE, kind='platform', star_=WHITE); w.sole = (240, 238, 234); return w


# =============================== GIRLS: TOPS ===============================
PK, LV, CR = '#f6a9c4', '#c5b3ea', '#fbf3e8'
def daisy(P, u, v, k=.12, c=WHITE, m='#ffc83a', deg=0): P.shape(turn(flower(k, 6), u, v, 1, deg), c, t=.008); P.shape(turn(disc(k * .30), u, v), m, t=.012)
def scatter(P, f, step=.42, seed=1, v0=0, v1=2.0, jit=.07):
    """draw f(u, v, i) again and again over the cloth, evenly and seamless"""
    r = np.random.default_rng(seed); n = int(round(P.w / step)); st = P.w / n; i = 0
    for b in range(int((v1 - v0) / (step * .87)) + 2):
        for a in range(n): f(-P.w / 2 + (a + .5 * (b % 2)) * st + r.uniform(-jit, jit), v0 + b * step * .87 + r.uniform(-jit, jit), i); i += 1
def berry(P, u, v, k=.13, deg=0):
    P.shape(turn(curve(np.array([(0, .62), (-.46, .10), (-.42, -.34), (0, -.40), (.42, -.34), (.46, .10)]) * k * 1.7, 40, True), u, v, 1, deg), '#e63b4e', t=.012); [P.shape(turn(disc(k * .055, 10, k * .09), u + x * k, v + y * k), '#ffe08a') for x, y in ((-.36, -.12), (.0, -.22), (.36, -.12), (-.18, .22), (.2, .22), (.0, .58))]; P.shape(turn(star(k * .62, .5, 5), u, v - .60 * k, 1, deg), '#4f9a4b', t=.014)
@piece('Girl', 'shirt', 'Pink Heart Hoodie')
def G_Pink_Heart_Hoodie():
    w = new('shirt', 'pinkheart'); T, A = sweat(w, PK, '#f08fb2', hoodie=True); T.shape(turn(heart(.30), 0, .82), WHITE, '#e8638f', .035, .014); T.shape(turn(heart(.17), 0, .81), '#f57ba4'); hood(T, PK, cords=WHITE, lining='#fbd6e3'); T.shape(turn(heart(.20), 3, 1.34), WHITE, '#e8638f', .03); T.grain(.02)
    [A.shape(turn(heart(.10), u, .66 + .0 * i), WHITE, t=.008) for i, u in enumerate(np.arange(-1.75, 2, .5))]; A.band(.50, .53, WHITE, .003, .01, 0); A.band(.79, .82, WHITE, .003, .01, 0); return w
def sailor_collar(T, c, line, rib_, bow=True):
    for s in (-1, 1): T.patch(mir([(.46, -.2), (.80, -.2), (.80, .12), (.02, .80), (.0, .70), (.30, .16), (.32, -.2)], s), c, .045, .03, .6); [T.line(mir([(.80 - q, .10 - q * .4), (.02 + q * .3, .76 - q)], s), .020, line, smoothit=False) for q in (.05, .10)]
    T.patch([(3 - .80, -.2), (3.80, -.2), (3.80, .66), (3 - .80, .66)], c, .045, .03, .6); [T.line([(3 - .80 + q, -.1), (3 - .80 + q, .66 - q), (3.80 - q, .66 - q), (3.80 - q, -.1)], .020, line, smoothit=False) for q in (.05, .10)]; ribbon(T, rib_, .80, 1.12)
@piece('Girl', 'shirt', 'Sailor Uniform')
def G_Sailor():
    w = new('shirt', 'sailor'); T, A = w.T, w.A; n, rd = '#27355f', '#d8394b'; T.cloth('#f8f5f1'); folds_torso(T, .7); T.patch([(-.34, -.2), (.34, -.2), (0, .74)], '#f8f5f1', -.01, .02, 0); cut(T, half(.27, .12)); T.line([(-.22, .20), (.22, .20)], .018, n, smoothit=False); sailor_collar(T, n, WHITE, rd); T.band(1.90, 2.4, '#f8f5f1', .02, .02, .3); pocket(T, .52, 1.02, .30, .32, '#f8f5f1', None, '#cfcac3')
    A.cloth('#f8f5f1', v1=1.72); folds_sleeve(A, 1.54, .8, bag=.6); A.band(1.50, 1.72, n, .04, .03, .5); cutv(A, 1.72); [A.band(q, q + .022, WHITE, .003, .01, 0) for q in (1.54, 1.59)]; return w
@piece('Girl', 'shirt', 'Lavender Cardigan')
def G_Lavender_Cardigan():
    w = new('shirt', 'cardi'); T, A = w.T, w.A; c = LV; T.cloth('#fbf8f5'); folds_torso(T, .5); T.line([(0, .1), (0, 2.1)], .012, d=-.012); buttons(T, '#e6dcf4', 0, .40, 1.9, 6, .026); shirt_collar(T, '#fdfbf9', .30, .30, '#d9d2e2', band=False); E = [(.30, -.3), (.24, .4), (.12, 1.0), (.10, 2.3)]; jacket(T, c, E, .06); q = T.region(np.vstack([E, mir(E)[::-1] + (6, 0)])); q = np.maximum(q, T.region(np.vstack([np.array(E) - (6, 0), mir(E)[::-1]]))); T.wrinkle(.012, .6, .8, 1.4, 5, q); T.knit(.060, .009, q); hem(T, c, 1.80)
    [T.cord([(s * u, v) for u, v in [(.33, -.3), (.27, .4), (.15, 1.0), (.13, 2.3)]], .085, lite(c, .22), .03, 0) for s in (-1, 1)]; T.dots([(.13, y) for y in (1.12, 1.40, 1.68)], .042, '#fff6d9', .025, .5, holes=4); T.shape(turn(flower(.12, 5), -.58, .66), '#fff6ec', '#a991d6', .012); T.shape(turn(disc(.035), -.58, .66), '#f6c453'); shirt_collar(T, '#fdfbf9', .32, .31, '#d9d2e2', band=False); ribbon(T, '#a58ad8', .30, .62, True)
    for s in (-1, 1): pocket(T, s * .60, 1.04, .42, .40, c, None, None, 0, .035); T.band(1.04, 1.10, lite(c, .22), .02, .02, .3, u0=s * .60 - .21, u1=s * .60 + .21)
    A.cloth(c, v1=1.72); folds_sleeve(A, 1.52, .9, bag=.9); A.knit(.060, .009); cuff(A, lite(c, .22), 1.52); return w
@piece('Girl', 'shirt', 'Strawberry Sweater')
def G_Strawberry_Sweater():
    w = new('shirt', 'berry'); c = '#fff1ee'; T, A = sweat(w, c, '#f2879b', neck=False, bag=.8, k=.8); scatter(T, lambda u, v, i: berry(T, u, v, .135, (-1) ** i * 12), .60, 3, .50, 1.55); scatter(A, lambda u, v, i: berry(A, u, v, .125, (-1) ** i * 12), .66, 4, .24, 1.25); T.knit(.060, .008); A.knit(.060, .008); crew(T, '#f2879b', .36, .17, .10); T.patch(curve([(-.02, .16), (-.44, .08), (-.52, .26), (-.28, .40), (-.04, .34)], 40, True), WHITE, .035, .03, .5); T.patch(curve(mir([(-.02, .16), (-.44, .08), (-.52, .26), (-.28, .40), (-.04, .34)]), 40, True), WHITE, .035, .03, .5); return w
@piece('Girl', 'shirt', 'Striped Tee with Suspenders')
def G_Striped_Tee():
    w = new('shirt', 'stripe'); p = stripes('#fbf7f2', '#24242c', .22, .36, off=.02); T, A = tee(w, p, 1.02, k=.7, neck='#24242c', st='#8d8a90')
    for s in (-1, 1):
        for c in (0, 3): T.cord([(c + s * .56, -.2), (c + s * .56, 1.0), (c + s * .56, 2.2)], .13, '#c8323f', .03, .1, .55); T.stitch([(c + s * .52, -.1), (c + s * .52, 2.0)], '#8d1f2a'); T.stitch([(c + s * .60, -.1), (c + s * .60, 2.0)], '#8d1f2a')
        T.patch(box(s * .56 - .085, 1.36, s * .56 + .085, 1.48, .02), GOLD, .045, .02, .5, .9, hole=box(s * .56 - .05, 1.39, s * .56 + .05, 1.45, .01))
    return w
@piece('Girl', 'shirt', 'Denim Jacket over Floral')
def G_Denim_Floral():
    w = new('shirt', 'denimfloral'); T, A = w.T, w.A; d, st = '#8fb3d6', '#fff4e0'; T.cloth('#fff7f0'); folds_torso(T, .5); cols = ['#f28aa9', '#f6b352', '#8bb6e8']; scatter(T, lambda u, v, i: daisy(T, u, v, .075, cols[i % 3], '#fff3c9') if abs(u) < .6 else None, .26, 5, .36, 1.95, .03); crew(T, '#fff7f0', .33, .16, .05); E = [(.36, -.3), (.38, .4), (.44, 1.2), (.46, 2.3)]; jacket(T, d, E, .05); q = T.region(np.vstack([E, mir(E)[::-1] + (6, 0)])); q = np.maximum(q, T.region(np.vstack([np.array(E) - (6, 0), mir(E)[::-1]]))); T.denim(.16, q, blotch=lambda U, V: .5 * noise(U.shape, 90, 5, 2)); folds_torso(T, .6, seed=3)
    for s in (-1, 1): [T.stitch([(s * (u + e), v) for u, v in E], st) for e in (.035, .11)]; pocket(T, s * .74, .54, .38, .40, d, .14, st, button='#fff4e0'); T.line([(s * .60, .98), (s * .62, 1.76)], .012, d=-.014); T.stitch([(s * .625, .98), (s * .645, 1.76)], st)
    T.band(1.78, 2.4, d, .03, .02, .4, u0=.47, u1=5.53); T.band(1.78, 2.4, d, .03, .02, .4, u0=-5.53, u1=-.47); T.stitch(fr(1.81, .5, 5.5, 90), st); shirt_collar(T, d, .42, .30, st, gap=.30, band=False); T.patch(turn(heart(.26), 3, .98), '#f7a8c0', .012, .02, .2, stitch='#d9628a'); T.text('BLOOM', 3, 1.42, .20, WHITE, edge='#5f86b0', ew=.018); T.line([(2.2, .5), (3.8, .5)], .014, d=-.016); T.stitch([(2.2, .53), (3.8, .53)], st); T.patch(turn(flower(.10, 6), -.80, 1.30), WHITE, .012, .01, .2)
    A.cloth(d, v1=1.72); folds_sleeve(A, 1.5, .9); A.denim(.16, blotch=lambda U, V: .5 * noise(U.shape, 90, 6, 2)); A.band(1.44, 1.72, lite(d, .35), .045, .03, .5); cutv(A, 1.72); A.stitch(fr(1.48), st); A.stitch(fr(1.68), st); daisy(A, 1, .50, .16); return w
@piece('Girl', 'shirt', 'Pastel Rainbow Sweater')
def G_Rainbow_Sweater():
    w = new('shirt', 'rainbow'); C_ = ['#f8a5b6', '#fcc99a', '#fdeaa0', '#b4e2b6', '#a7d3f4', '#cbb6ee']
    def p(U, V): i = np.clip(V / 1.80 * 6, 0, 5.999); k = i.astype(int); t = np.clip((i - k) * 26, 0, 1)[..., None]; q = np.array([rgb(c) for c in C_]); return (q[np.maximum(k - 1, 0)] * (1 - t) + q[k] * t).astype('f')
    T, A = sweat(w, p, '#cbb6ee', bag=.8, k=.8); T.knit(.060, .009); A.knit(.060, .009); T.patch(turn(cloud(.27), 0, .84), WHITE, .035, .05, .4); T.shape(turn(disc(.022), -.07, .84), INK); T.shape(turn(disc(.022), .07, .84), INK); T.line([(-.03, .875), (0, .895), (.03, .875)], .012, INK); crew(T, '#f8a5b6', .36, .17, .10); return w
RP = plaid('#b92f3e', [(.25, .15, '#26203a', .70), (.60, .04, '#f6e2b8', .85), (.74, .04, '#26203a', .6), (.0, .03, '#f6f1ea', .6)], .50)
@piece('Girl', 'shirt', 'Plaid Pinafore')
def G_Plaid_Pinafore():
    w = new('shirt', 'pinafore'); T, A = w.T, w.A; T.cloth('#fbf8f4'); folds_torso(T, .5); shirt_collar(T, '#fdfbf8', .32, .32, '#d6d0ca'); B_ = [(-.60, .56), (.60, .56), (.64, 1.10), (3.31, 1.10), (3.31, 2.31), (-3.31, 2.31), (-3.31, 1.10), (-.64, 1.10)]; T.patch(B_, RP, .045, .03, .55); T.patch([(2.36, 1.12), (2.40, .56), (3.60, .56), (3.64, 1.12)], RP, .045, .03, .5)
    for s in (-1, 1): T.cord([(s * .50, -.2), (s * .50, .62)], .17, RP, .045, 0, .55); T.cord([(3 + s * .50, -.2), (3 + s * .40, .62)], .17, RP, .045, 0, .55); T.dots([(s * .50, .66)], .055, GOLD, .035, .8, holes=4)
    T.stitch([(-.56, .60), (.56, .60)], '#f6e2b8'); T.band(1.46, 1.60, '#26203a', .03, .02, .5); T.patch(box(-.09, 1.445, .09, 1.615, .02), GOLD, .045, .02, .4, .9, hole=box(-.055, 1.48, .055, 1.58, .01)); folds_torso(T, .5, seed=2); ribbon(T, '#26203a', .26, .85); A.cloth('#fbf8f4', v1=1.72); folds_sleeve(A, 1.52, .8, bag=1.0); cuff(A, '#fbf8f4', 1.54, rib=False, stitch='#d6d0ca'); return w
@piece('Girl', 'shirt', 'Pink Star Varsity')
def G_Pink_Varsity():
    w = new('shirt', 'pinkvarsity'); T, A = w.T, w.A; c, i = '#f58fb4', '#fff8f2'; T.cloth(c); folds_torso(T, .9); hem(T, i, 1.76); [T.band(a, a + .035, c, .004, .01, 0) for a in (1.81, 1.89)]; crew(T, i, .34, .16, .11); T.line(half(.395, .215)[1:-1], .028, c); T.line([(0, .26), (0, 2.05)], .016, d=-.02); T.dots([(0, y) for y in np.linspace(.42, 1.86, 6)], .042, i, .03, .7, .5, rim='#d9b8c2'); T.patch(turn(round_star(.25), -.50, .74), '#ffd45e', .02, .03, .3, stitch='#c98d1a', inset=.02); T.text('A', .50, .74, .44, i, edge='#d25584', ew=.035, t=.02); [welt(T, (s * .80, 1.12), (s * .58, 1.42), i) for s in (-1, 1)]
    T.text('LUCKY', 3, .60, .32, i, edge='#d25584', ew=.028, arc=.10); T.shape(turn(round_star(.34), 3, 1.14), '#ffd45e', '#d25584', .03, .014); A.cloth(i, v1=1.72, spec=.12); folds_sleeve(A, 1.54, .9, bag=.7); cuff(A, c); [A.band(q, q + .03, i, .004, .01, 0) for q in (1.58, 1.65)]; A.patch(turn(heart(.13), 1, .46), c, .015, .02, .2); return w
@piece('Girl', 'shirt', 'Cat Sweater')
def G_Cat_Sweater():
    w = new('shirt', 'cat'); c, k_ = '#f1e4d2', '#2c2a33'; T, A = sweat(w, c, k_, bag=.8, k=.8); f = curve([(-.36, .10), (-.36, -.38), (-.16, -.24), (0, -.26), (.16, -.24), (.36, -.38), (.36, .10), (.18, .28), (0, .30), (-.18, .28)], 80, True); T.patch(np.array(f) + (0, .92), k_, .015, .03, .25); [T.shape(turn(disc(.065, 30, .080), s * .16, .92), '#ffd45e') for s in (-1, 1)]; [T.shape(turn(disc(.022, 20, .062), s * .16, .92), INK) for s in (-1, 1)]; T.shape(turn(heart(.035), 0, 1.03), '#f7a0b8'); [T.line([(s * .22, 1.03 + q), (s * .46, 1.01 + q * 2.4)], .012, '#8b8794' if 0 else '#6c6975') for s in (-1, 1) for q in (0, .035)]; [T.shape(np.array([(-.30, .62), (-.29, .72), (-.21, .69)]) * (s, 1), '#f7a0b8') for s in (-1, 1)]
    T.line([(3, 1.5), (3.05, 1.2), (3.24, 1.0), (3.10, .80), (3.0, .90)], .07, k_); [T.shape(turn(disc(.075, 30, .06), 3 + x, y), k_) for x, y in ((-.42, 1.42), (.44, 1.42))]; [T.shape(turn(disc(.028), 3 + x + e, y - .085 + abs(e) * .4), k_) for x, y in ((-.42, 1.42), (.44, 1.42)) for e in (-.065, 0, .065)]; T.knit(.060, .008); [A.band(q, q + .10, k_, .0, .0, 0) for q in (.44, .70, .96)]; A.knit(.060, .008); return w
@piece('Girl', 'shirt', 'Lace Blouse')
def G_Lace_Blouse():
    w = new('shirt', 'lace'); T, A = w.T, w.A; c, r_ = '#fdf9f5', '#8f2436'; T.cloth(c); folds_torso(T, .7); T.patch(box(-.30, .1, .30, 1.5, .03), c, .02, .02, .35); [T.fold([(u, .15), (u, 1.48)], .018, .024, tint=.05) for u in (-.24, -.16, .16, .24)]; T.line([(0, .1), (0, 2.1)], .010, d=-.012); buttons(T, '#efe2d6', 0, .72, 1.86, 5, .028); fringe = lambda P, L: [P.dots([(x, y)], .045, c, .022, .1, .45) for x, y in L]
    fringe(T, [(s * .32, y) for s in (-1, 1) for y in np.arange(.20, 1.5, .075)]); C_ = half(.52, .30); fringe(T, [tuple(q) for q in C_[3:-3:2]]); T.patch(half(.52, .28), c, .035, .03, .45); fringe(T, [(3 + x, y) for x, y in half(.52, .24)[3:-3:2]]); T.patch(half(.52, .22, 3), c, .035, .03, .45); cut(T, half(.30, .10)); ribbon(T, r_, .34, 1.15); T.band(1.80, 2.4, r_, .03, .02, .4)
    A.cloth(c, v1=1.76); folds_sleeve(A, 1.44, 1.0, bag=1.2); A.band(1.44, 1.52, r_, .02, .02, .4); fringe(A, [(x, 1.70) for x in np.arange(-2, 2, .075)]); A.band(1.52, 1.70, c, .02, .02, .3); [A.fold([(u, 1.54), (u + .02, 1.70)], .02, .03, tint=.08) for u in np.arange(-2, 2, .13)]; return w
@piece('Girl', 'shirt', 'Purple Butterfly Tee')
def G_Butterfly_Tee():
    w = new('shirt', 'butterfly'); T, A = tee(w, '#cdb8f0', .82, under='#fbf7ff', k=.8, neck='#b79ce6'); T.shape(turn(butterfly(.46), 0, .92), '#7d57c9', '#fff6ff', .03, .012); T.shape(turn(butterfly(.34), 0, .90), '#b48df0'); T.shape(turn(butterfly(.20), 0, .885), '#f3d9ff'); [T.shape(turn(round_star(q), u, v), WHITE) for u, v, q in ((-.62, .52, .06), (.64, .60, .05), (.56, 1.36, .07), (-.56, 1.30, .05))]; [T.shape(turn(butterfly(q), 3 + u, v, 1, d), '#7d57c9', '#fff6ff', .02) for u, v, q, d in ((-.36, 1.06, .20, -18), (.10, .76, .26, 10), (.48, 1.20, .16, 24))]; [A.band(q, q + .06, '#b79ce6', .002, .01, 0) for q in (1.0, 1.16, 1.32)]; return w
def overall_top(T, d, st, ug=None):
    """bib and straps of dungarees"""
    T.patch([(-.56, .60), (.56, .60), (.66, 1.16), (1.1, 1.34), (3.31, 1.34), (3.31, 2.31), (-3.31, 2.31), (-3.31, 1.34), (-1.1, 1.34), (-.66, 1.16)], d, .05, .03, .6); T.patch([(2.46, 1.36), (2.58, .72), (3.42, .72), (3.54, 1.36)], d, .05, .03, .5)
    for s in (-1, 1): T.cord([(s * .46, -.2), (s * .46, .72)], .17, d, .05, 0, .55); T.stitch([(s * .40, -.1), (s * .40, .6)], st); T.stitch([(s * .52, -.1), (s * .52, .6)], st); T.cord([(3 + s * .46, -.2), (3 + s * .30, .80)], .17, d, .05, 0, .55)
@piece('Girl', 'shirt', 'Daisy Dungarees Top')
def G_Daisy_Overalls():
    w = new('shirt', 'daisyover'); y, d, st = '#ffd86b', '#6f9ccc', '#fff1d2'; T, A = tee(w, y, .84, k=.6, neck='#ffe59a'); m0 = T.a.copy(); overall_top(T, d, st); q = np.maximum(T.region([(-.56, .60), (.56, .60), (.66, 1.16), (1.1, 1.34), (3.31, 1.34), (3.31, 2.31), (-3.31, 2.31), (-3.31, 1.34), (-1.1, 1.34), (-.66, 1.16)]), np.maximum(T.region(box(-.55, -.3, -.37, .72)), T.region(box(.37, -.3, .55, .72)))); T.denim(.28, np.maximum(q, T.region([(2.46, 1.36), (2.58, .72), (3.42, .72), (3.54, 1.36)])), blotch=lambda U, V: .5 * noise(U.shape, 90, 5, 2)); [T.dots([(s * .46, .74)], .060, GOLD, .035, .9, rim='#a87d2e') for s in (-1, 1)]
    T.stitch([(-.52, .64), (.52, .64)], st); pocket(T, 0, .84, .56, .42, d, None, st, 0, .05); daisy(T, 0, 1.05, .13); folds_torso(T, .5, seed=2); T.band(1.70, 1.84, d, .03, .02, .4); T.stitch(fr(1.73, -3, 3, 80), st); T.stitch(fr(1.81, -3, 3, 80), st); scatter(A, lambda u, v, i: daisy(A, u, v, .075), .44, 4, .12, .70, .03); return w
@piece('Girl', 'shirt', 'Snowflake Sweater')
def G_Snowflake_Sweater():
    w = new('shirt', 'snow'); c, i = '#4a78b8', '#f7fbff'; T, A = sweat(w, c, dark(c, .12), bag=.8, k=.8)
    def flake(P, u, v, k):
        for a in range(0, 180, 60): P.line(turn([(0, -k), (0, k)], u, v, 1, a), k * .15, i, smoothit=False)
        for a in range(0, 360, 60): [P.line(turn([(0, -k * .58), (s * k * .26, -k * .84)], u, v, 1, a), k * .12, i, smoothit=False) for s in (-1, 1)]
    for P, w_, n in ((T, 6, 6), (A, 4, 4)):
        [flake(P, -w_ / 2 + (q + .5) * w_ / n + (.5 if P is T else 0), .92, .24) for q in range(n)]
        for v in (.52, 1.32): [P.shape(turn([(0, -.06), (.06, 0), (0, .06), (-.06, 0)], -w_ / 2 + (q + .5) * .2, v), i) for q in range(int(w_ / .2))]
        for v in (.42, .61, 1.23, 1.41): P.band(v, v + .025, i, .0, .0, 0)
    T.knit(.060, .009); A.knit(.060, .009); return w
@piece('Girl', 'shirt', 'Black Moon Tee')
def G_Moon_Tee():
    w = new('shirt', 'moon'); c, y = '#212029', '#f5ecd0'; T, A = tee(w, c, .82, k=1.0); T.shape(turn(moon(.36), -.04, .88, 1, -20), y, t=.01); [T.shape(turn(round_star(q), u, v), y) for u, v, q in ((.16, .80, .11), (.34, 1.04, .06), (.46, .62, .05), (-.52, .58, .06))]; T.text('LUNA', 0, 1.42, .20, y, 'Montserrat', track=.12); [T.shape(turn(moon(.13), 3 - .56 + .28 * i, .56, 1, -20 if i % 2 else 160), y) if i != 2 else T.shape(turn(disc(.13), 3, .56), y) for i in range(5)]; A.cloth(lambda U, V: np.where((((V + .02) / .20) % 1 < .5)[..., None], rgb('#f3eee6'), rgb('#212029')).astype('f'), .82, 1.72); A.wrinkle(.010, .5, 1, 1, 6, A.region(None, .84, 1.7)); A.sh *= 1 - .35 * np.exp(-np.clip(A.V - .82, 0, 9) / .05) * (A.V > .82); cuff(A, c); return w
COW = lambda s, w=6.0: blobs(['#fbf7f2', '#2b2629'], [.62], .42, s, w, 1)
@piece('Girl', 'shirt', 'Cow Print Hoodie')
def G_Cow_Hoodie():
    w = new('shirt', 'cow'); T, A = w.T, w.A; p = COW(4); T.cloth(p); folds_torso(T, .8); hem(T, '#f7b3c6'); kangaroo(T, '#f7b3c6', stitch='#d97f9b'); hood(T, COW(8), lining='#f7b3c6', cords='#f7b3c6', tips='#2b2629'); T.shape(turn(heart(.13), 0, .74), '#f58bab', WHITE, .03); A.cloth(COW(6, 4.0), v1=1.72); folds_sleeve(A, 1.54, .8, bag=.6); cuff(A, '#f7b3c6'); return w
@piece('Girl', 'shirt', 'Blue Cloud Hoodie')
def G_Cloud_Hoodie():
    w = new('shirt', 'cloud'); p = fade('#8fc4f5', '#d9ecff', .1, 1.8); T, A = w.T, w.A; T.cloth(p); folds_torso(T, .8); hem(T, '#7db4ea'); [T.shape(turn(cloud(q), u, v), WHITE, t=.012) for u, v, q in ((-.55, .72, .22), (.52, .98, .26), (-1.5, 1.0, .28), (1.5, .62, .24), (2.4, 1.24, .28), (3.55, 1.40, .24), (-.62, 1.30, .18))]; kangaroo(T, '#a9d2f8', stitch='#6fa3d8'); hood(T, '#8fc4f5', cords=WHITE, lining='#fff3b8'); [T.shape(turn(round_star(q), u, v), '#ffd84f', t=.012) for u, v, q in ((.0, .80, .13), (-.24, 1.06, .07), (.74, .56, .06), (3, 1.20, .12))]
    A.cloth(p, v1=1.72); folds_sleeve(A, 1.54, .8, bag=.6); [A.shape(turn(cloud(q), u, v), WHITE, t=.012) for u, v, q in ((1.0, .46, .24), (0, .84, .18), (-1.2, .60, .20), (1.4, 1.12, .20), (2.0, .7, .15))]; A.shape(turn(round_star(.08), .55, .60), '#ffd84f'); cuff(A, '#7db4ea'); return w
@piece('Girl', 'shirt', 'Beige Blazer')
def G_Blazer():
    w = new('shirt', 'blazer'); T, A = w.T, w.A; p = plaid('#d8c3a2', [(.25, .10, '#a98a62', .45), (.62, .03, '#7c5f3e', .5), (.75, .03, '#fff5e2', .5)], .40); t_ = '#fbf6ef'; T.cloth(t_); folds_torso(T, .5); T.knit(.055, .007, T.region(box(-.6, -.3, .6, 2.3))); turtle(T, t_, .15); chain(T, [(-.30, .20), (-.14, .44), (0, .52), (.14, .44), (.30, .20)], GOLD, .026, 34); T.dots([(0, .57)], .045, GOLD, .03, .9)
    jacket(T, p, [(.36, -.3), (.32, .4), (.06, 1.10), (.06, 1.6), (.16, 2.3)], .055); folds_torso(T, .6, seed=2); lapels(T, p, .42, end=1.10, w=.58, inner=.05); T.dots([(.0, 1.20), (.0, 1.46)], .055, '#5a4128', .03, .5, holes=4); [T.patch(box(s * .62 - .24, 1.20, s * .62 + .24, 1.32, .015), p, .035, .02, .5) for s in (-1, 1)]; T.line([(3, .14), (3, 2.1)], .014, d=-.016); A.cloth(p, v1=1.74); folds_sleeve(A, 1.54, .8); A.band(1.68, 1.74, t_, 0, 0, 0); A.dots([(1.62, 1.50), (1.62, 1.58)], .030, '#5a4128', .02, .5); return w


# =============================== GIRLS: PANTS AND SKIRTS ===============================
SKIRT = {}
def skirt(w, name, col, band_=None, end=.62, lines=None, under=None, legs=None, pleats=5):
    """painted skirt for the template, real 3D skirt for the skirt body"""
    T, L = w.T, w.L; b = band_ if band_ is not None else dark(col, .15); T.cloth(col, 1.70); T.band(1.70, 1.80, b, .03, .02, .45); legs(L); L.band(-.3, .36, under if under is not None else dark(col, .45), .01, .01, .2); 
    def late(L):
        skirt_leg(L, col, end, pleats); [L.band(end - (1 - a) * end, end - (1 - b_) * end, c, .002, .01, 0) for a, b_, c in (lines or [])]
    w.late = late
    SKIRT[name] = dict(col=col if callable(col) else rgb(col), band=b, lines=[(a, b_, c) for a, b_, c in (lines or [])]); w.skirt = SKIRT[name]
def knee_socks(L, col, top=.98, trim=None):
    L.band(top, 9, col, .02, .02, .35); L.rib(top, top + .12, .05, .010); L.wrinkle(.008, .4, .8, 1.2, 3, L.region(None, top + .14, 1.7))
    if trim is not None: [L.band(q, q + .035, trim, .003, .01, 0) for q in (top + .16, top + .23)]
@piece('Girl', 'pants', 'Heart Patch Jeans')
def G_Heart_Jeans():
    w = new('pants', 'heartj'); T, L = jeans(w, '#a9c6e4', '#fff4e6', .30, 1.62, .9, k=.9); [L.patch(turn(heart(s), u, v, 1, d), c, .015, .02, .2, stitch=WHITE, inset=.022) for u, v, s, d, c in ((0, .72, .22, -8, '#f58fb0'), (1.0, 1.10, .16, 12, '#e8637f'), (-.95, .46, .15, 0, '#f9c0d2'))]; turnup(L, '#dbe8f5', 1.50, 1.64, '#f58fb0'); sneaker(L, WHITE, accent='#f58fb0', stripe='swoop', top=1.64, laces='#f9c0d2'); w.sole = (240, 238, 234); return w
@piece('Girl', 'pants', 'Navy Sailor Skirt')
def G_Sailor_Skirt():
    w = new('pants', 'sailors'); skirt(w, 'G_Sailor_Skirt', '#27355f', lines=[(.78, .82, '#f7f4ee'), (.86, .90, '#f7f4ee')], legs=lambda L: knee_socks(L, '#f8f5f1', .92, '#27355f')); loafers(w.L, '#4a2a22', '#1c1213', top=1.58, strap='#3b2019'); w.sole = (28, 18, 19); return w
LP = plaid('#cdbdf0', [(.25, .14, '#9a82d4', .55), (.62, .04, '#ffffff', .85), (.75, .03, '#7a5fc0', .5)], .50)
@piece('Girl', 'pants', 'Lavender Plaid Skirt')
def G_Lavender_Skirt():
    w = new('pants', 'lavs'); skirt(w, 'G_Lavender_Skirt', LP, '#a48bdc', under='#8a72c8', legs=lambda L: tights(L, '#fbf8fd')); loafers(w.L, '#f3eaf8', '#a48bdc', top=1.56, bow='#a48bdc', strap='#e2d3f2'); w.sole = (164, 139, 220); return w
@piece('Girl', 'pants', 'White Tennis Skirt')
def G_Tennis_Skirt():
    w = new('pants', 'tennis'); skirt(w, 'G_Tennis_Skirt', '#faf6f1', '#f2879b', lines=[(.84, .89, '#f2879b')], under='#e9e2da', legs=lambda L: knee_socks(L, '#fdfaf7', 1.10, '#f2879b')); sneaker(w.L, WHITE, WHITE, '#f2879b', '#fbd3dc', 1.62, stripe='band', kind='platform'); w.sole = (240, 238, 234); return w
@piece('Girl', 'pants', 'Black Pleated Skirt')
def G_Black_Skirt():
    w = new('pants', 'blacks'); skirt(w, 'G_Black_Skirt', '#2a2931', '#17161b', legs=lambda L: tights(L, '#3a3841'), under='#1d1c22'); w.T.patch(box(-.10, 1.69, .10, 1.81, .02), SILVER, .045, .02, .4, .9, hole=box(-.065, 1.725, .065, 1.775, .01)); boots(w.L, '#201f25', '#0f0e12', 1.30, '#8e8b98'); w.sole = (15, 14, 18); return w
@piece('Girl', 'pants', 'Daisy Flare Jeans')
def G_Daisy_Flares():
    w = new('pants', 'flares'); T, L = jeans(w, '#6e97c6', '#fff1d2', .28, 1.74, .6, k=.8); [daisy(L, u, v, k, WHITE, '#ffc83a', d) for u, v, k, d in ((-.20, 1.42, .17, 0), (.42, 1.20, .12, 20), (.95, 1.44, .18, 8), (1.4, 1.16, .11, 0), (-.95, 1.38, .15, 30), (2.0, 1.40, .15, 12), (.98, .90, .10, 4))]; L.line([(-1.9, 1.62), (1.9, 1.62)], .012, d=-.01); L.stitch(fr(1.72), '#fff1d2'); sneaker(L, '#fff4e4', '#e7cfa6', '#ffc83a', WHITE, 1.76, kind='platform'); w.sole = (231, 207, 166); return w
@piece('Girl', 'pants', 'Denim Dungaree Bottoms')
def G_Overalls():
    w = new('pants', 'overp'); d, st = '#6f9ccc', '#fff1d2'; T, L = w.T, w.L; T.cloth(d, 1.34); T.denim(.28, blotch=lambda U, V: .5 * noise(U.shape, 90, 5, 2)); T.band(1.70, 1.84, d, .03, .02, .4); T.stitch(fr(1.73, -3, 3, 80), st); T.stitch(fr(1.81, -3, 3, 80), st); L.cloth(d); folds_leg(L, 1.50, .9); side_seams(L, st); front_pocket(L, d, st); back_pocket(L, d, st); L.denim(.28, blotch=lambda U, V: np.exp(-((U - .02) / .28) ** 2 - ((V - .62) / .42) ** 2) - .3); L.patch(box(-.24, .66, .24, 1.06, .04), '#ffd86b', .015, .02, .25, stitch=WHITE); daisy(L, 0, .86, .12); turnup(L, '#c3d9ee', 1.36, 1.54, st); L.cloth('#fffaf2', 1.54, 1.72); L.rib(1.54, 1.72); L.sh *= 1 - .3 * np.exp(-np.clip(L.V - 1.54, 0, 9) / .04) * (L.V > 1.54); sneaker(L, '#ffd86b', WHITE, WHITE, WHITE, 1.66, WHITE); w.sole = (240, 238, 234); return w
@piece('Girl', 'pants', 'Red Plaid Skirt')
def G_Red_Plaid_Skirt():
    w = new('pants', 'redplaid'); skirt(w, 'G_Red_Plaid_Skirt', RP, '#26203a', legs=lambda L: tights(L, '#2b2833'), under='#26203a'); loafers(w.L, '#7a2432', '#1c1213', top=1.56, strap='#5e1a26'); w.sole = (28, 18, 19); return w
@piece('Girl', 'pants', 'Pink Cargo Pants')
def G_Pink_Cargo():
    w = new('pants', 'pinkcargo'); T, L = w.T, w.L; c = '#f3b3c9'; waist(T, c, '#fff8f2', SILVER, stitch='#d9789b'); L.cloth(c); folds_leg(L, 1.56, 1.0, stack=1.3); side_seams(L, '#d9789b'); front_pocket(L, c, '#d9789b'); cargo(L, c, .66, stitch='#d9789b', button=WHITE); L.band(1.50, 1.64, c, .035, .03, .45); L.rib(1.51, 1.64); L.cord([(1.24, .22), (1.34, .60), (1.26, 1.0)], .045, '#fff8f2', .02); sneaker(L, WHITE, WHITE, '#f58fb4', WHITE, stripe='zig', kind='platform'); w.sole = (240, 238, 234); return w
@piece('Girl', 'pants', 'Black Star Jeans')
def G_Black_Jeans():
    w = new('pants', 'blackj'); T, L = jeans(w, '#34323c', '#8b85a0', .20, 1.60, .9, belt='#121116', k=.9); [L.shape(turn(round_star(s), u, v, 1, d), '#e9e2f4', t=.006) for u, v, s, d in ((1.0, .50, .15, 0), (.85, .80, .10, 16), (1.14, 1.02, .12, -10), (1.0, 1.28, .08, 0))]; chain(L, [(.60, .02), (.95, .28), (1.35, .32), (1.76, .08)], SILVER, .030, 38); sneaker(L, '#c5b3ea', WHITE, WHITE, WHITE, 1.52, WHITE, kind='high', star_=WHITE); w.sole = (240, 238, 234); return w
@piece('Girl', 'pants', 'Cow Print Pants')
def G_Cow_Pants():
    w = new('pants', 'cowp'); T, L = w.T, w.L; waist(T, COW(14), '#f7b3c6', SILVER, stitch='#d97f9b'); 
    def leg(L, i): p = blobs(['#fbf7f2', '#2b2629'], [.60], .36, (21, 34)[i], 4, 1); L.cloth(p); folds_leg(L, 1.66, .8); side_seams(L); back_pocket(L, p, '#d97f9b'); sneaker(L, '#f7b3c6', WHITE, WHITE, WHITE, 1.66, kind='platform')
    both(w, leg); w.sole = (240, 238, 234); return w
@piece('Girl', 'pants', 'Cozy Blue Joggers')
def G_Joggers():
    w = new('pants', 'joggers'); T, L = w.T, w.L; c = '#a9cdf0'; waist(T, c, elastic=True, cord=WHITE, loops=False); L.cloth(c); folds_leg(L, 1.50, 1.1, stack=1.3); front_pocket(L, c); L.patch(turn(cloud(.20), 0, .42), WHITE, .015, .02, .2); L.patch(turn(round_star(.10), .30, .62), '#ffd84f', .012, .02, .2); L.band(1.48, 1.62, '#7db4ea', .035, .03, .45); L.rib(1.49, 1.62); L.grain(.03); sneaker(L, '#fff6da', WHITE, '#7db4ea', '#7db4ea', stripe='swoop', sock=WHITE); w.sole = (240, 238, 234); return w


# =============================== BASICS: to wear under a jacket ===============================
@piece('Both', 'shirt', 'Basic White Tee')
def U_White_Tee():
    w = new('shirt', 'uwhite'); tee(w, '#f7f5f1', .80, k=.6); return w
@piece('Both', 'shirt', 'Basic Black Tee')
def U_Black_Tee():
    w = new('shirt', 'ublack'); tee(w, '#25262d', .80, k=1.0); return w
@piece('Both', 'shirt', 'Cream Turtleneck')
def U_Cream_Turtleneck():
    w = new('shirt', 'ucream'); T, A = w.T, w.A; c = '#f3e8d6'; T.cloth(c); folds_torso(T, .6); T.rib(-.3, 2.3, .075, .008); turtle(T, c, .16); hem(T, c, 1.86); A.cloth(c, v1=1.72); folds_sleeve(A, 1.55, .7, bag=.4); A.rib(-.3, 1.54, .075, .008); cuff(A, c); return w
@piece('Both', 'shirt', 'Basic Grey Hoodie')
def U_Grey_Hoodie():
    w = new('shirt', 'ugrey'); T, A = sweat(w, '#a7abb4', hoodie=True); hood(T, '#a7abb4', cords=WHITE); T.grain(.05); A.grain(.05); return w
