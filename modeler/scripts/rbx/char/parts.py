"""Pieces of clothes: folds, collars, hoods, pockets, zips, ties, belts, shoes. T = torso, A = left sleeve (outside is +u), L = left leg (outside is +u)."""
import math
import numpy as np
from wear import *

WHITE, OFF, INK, GOLD, SILVER = '#f6f3ef', '#ece4d8', '#1d1b22', '#d9ac4f', '#c9ced6'
half = lambda rx, ry, u=0, v=0, top=-.12, n=24, e=2.0: np.array([(u - rx, top)] + [(u - rx * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), v + ry * abs(math.sin(t)) ** (2 / e)) for t in np.linspace(0, math.pi, n)] + [(u + rx, top)])
ring = lambda a, b: np.vstack([a, b[::-1]])
mir = lambda P, s=-1: np.array(P, float) * (s, 1)


def cut(p, P):
    """open a hole: skin shows"""
    for d, win, a in p.wins(P, .05): p.a[win] *= 1 - p.poly(np.array(P, float), d, win, a)
def cutv(p, v0, v1=9): p.a *= 1 - np.clip((p.V - v0) * PPU + .5, 0, 1) * np.clip((v1 - p.V) * PPU + .5, 0, 1)


# --- folds -----------------------------------------------------------------
def folds_torso(T, k=1.0, hem=1.8, seed=0, boxy=False):
    r = np.random.default_rng(T.seed * 7 + seed); j = lambda q=.03: r.normal(0, q)
    k = k * .85; T.wrinkle(.013 * k, .65, .8, 1.5, 1)
    for c in (0, 3):                        # front and back
        for s in (-1, 1):
            for i in range(3): T.fold([(c + s * (1.06 + j(.02)), .20 + .15 * i + j()), (c + s * (.84 - .04 * i + j()), .36 + .17 * i + j()), (c + s * (.60 - .07 * i + j(.05)), .62 + .20 * i + j(.05))], .036 + .006 * i, s * 0 + .020 * k * (1 - .15 * i), tint=.10 * k)
            for i in range(4): y = hem - .10 - .16 * i; T.fold([(c + s * (1.10 + j(.04)), y - .06 + j()), (c + s * (.72 + j(.05)), y + .03 + j()), (c + s * (.34 + .07 * i + j(.06)), y - .01 + j())], .034, .019 * k * (1 - .14 * i), tint=.09 * k)
        T.fold([(c - .55 + j(.05), hem - .12), (c + j(.05), hem - .05), (c + .5 + j(.05), hem - .14)], .04, .014 * k)
    for s in (-1, 1):                       # sides
        for i in range(6): y = .45 + .24 * i + j(); T.fold([(s * (1.08 + j(.03)), y), (s * 1.5, y + .07 * (-1) ** i + j()), (s * (1.92 + j(.03)), y + .02 + j())], .040, .018 * k, tint=.10 * k)


def folds_sleeve(A, end=1.7, k=1.0, seed=0, bag=0.):
    r = np.random.default_rng(A.seed * 11 + seed); j = lambda q=.03: r.normal(0, q); k = k * .82; A.wrinkle(.011 * k, .55, .8, 1.3, 1)
    if end > 1.0:
        for i in range(5):                  # elbow: creases meet on the inside of the bend
            y = .72 + .135 * i; A.fold([(-1.05 + j(), y - .10 * (i - 2) + j()), (-.45 + j(.05), y + j(.02)), (.18 + j(.06), y + .10 * (i - 2) * .8 + j())], .034, .026 * k * (1 - .10 * abs(i - 2)), tint=.13 * k)
            A.fold([(.45 + j(.05), y + .08 + j()), (.95 + j(.05), y + .02 + j()), (1.5 + j(.05), y + .10 + j())], .040, .013 * k)
    for i in range(3 + int(bag * 3)):       # bunched up above the cuff
        y = end - .09 - (.075 + .02 * bag) * i; u = r.uniform(-2, 2); q = r.uniform(.8, 1.5); A.fold([(u - q, y + j(.02)), (u, y + .035 * (-1) ** i), (u + q, y - .02 + j(.02))], .024 + .012 * bag, (.017 + .02 * bag) * k, tint=.08 * k)
    for i in range(3): A.fold([(-.9 + .3 * i + j(.05), .06), (-.7 + .32 * i + j(.05), .26 + j(.04)), (-.42 + .3 * i + j(.05), .50 + j(.04))], .040, .014 * k, tint=.06 * k)


def folds_leg(L, end=1.66, k=1.0, seed=0, stack=1.0):
    k = k * .80; r = np.random.default_rng(L.seed * 13 + seed); j = lambda q=.03: r.normal(0, q); L.wrinkle(.012 * k, .6, .8, 1.5, 1)
    for i in range(4): L.fold([(-.62 + j(.02), .04 + .10 * i), (-.22 + j(.04), .13 + .13 * i + j(.02)), (.22 + j(.06), .15 + .17 * i + j())], .034, .019 * k * (1 - .12 * i), tint=.10 * k)
    for i in range(4): y = .78 + .12 * i; L.fold([(-.70 + j(), y + .05 * (i - 1.5) + j(.02)), (.0 + j(.08), y + j(.02)), (.68 + j(), y + .06 * (i - 1.5) + j(.02))], .034, .017 * k, tint=.09 * k)
    for i in range(5): y = .70 + .13 * i; L.fold([(1.45 + j(.05), y - .05 * (i - 2)), (2 + j(.05), y), (2.55 + j(.05), y - .05 * (i - 2))], .032, .022 * k, tint=.12 * k)
    for i in range(int(4 * stack)):
        y = end - .08 - .095 * i; u = r.uniform(-2, 2); q = r.uniform(.9, 1.7); L.fold([(u - q, y + j(.02)), (u - q * .3, y + .05 * (-1) ** i), (u + q * .4, y - .035 * (-1) ** i), (u + q, y + j(.02))], .028, .023 * k, tint=.12 * k); u += 2; q = r.uniform(.6, 1.1); L.fold([(u - q, y + .04), (u, y - .02), (u + q, y + .05)], .026, .018 * k, tint=.10 * k)


# --- neck ------------------------------------------------------------------
def crew(T, col, rx=.36, ry=.17, w=.085, inner=None, rib=True, back=.07, stitch=None, open_=True):
    a, b = half(rx + w, ry + w), half(rx, ry); T.patch(ring(a, b), col, .022, .03, .4)
    if rib: q = T.region(ring(a, b)); ang = np.arctan2(T.V + .02, T.U); T.z += .008 * np.abs(np.sin(ang * 34)) * q; T.sh *= 1 - .16 * (1 - np.abs(np.sin(ang * 34))) * q
    if inner is not None: T.patch(b, inner, -.02, .05, 0); T.sh *= 1 - .35 * T.region(b)
    elif open_: cut(T, b)
    T.patch(ring(half(rx + w, back + .03, 3), half(rx, -.02, 3, top=-.2)), col, .02, .03, .35)
    if stitch is not None: T.stitch(half(rx + w + .025, ry + w + .025)[1:-1], stitch)
def vneck(T, col, rx=.36, dep=.62, w=.075, rib=True, inner=None):
    f = lambda e: np.array([(-rx - e, -.12), (-rx - e, .0), (-.02 - e * .35, dep + e * 1.4), (.02 + e * .35, dep + e * 1.4), (rx + e, .0), (rx + e, -.12)]); T.patch(ring(f(w), f(0)), col, .022, .03, .4)
    if inner is None: cut(T, f(0))
    if rib: q = T.region(ring(f(w), f(0))); g = np.abs(np.sin((np.abs(T.U) * .5 + T.V) * 58)); T.z += .008 * g * q; T.sh *= 1 - .16 * (1 - g) * q
    T.patch(ring(half(rx + w, .09, 3), half(rx, -.02, 3, top=-.2)), col, .02, .03, .35)
def shirt_collar(T, col, spread=.30, drop=.30, stitch=None, t=.035, w=.47, gap=.02, band=True):
    if band: T.patch(half(.30, .10), dark(col, .35), .0, 0, 0)
    for s in (-1, 1): T.patch(mir([(w * s * s, -.12), (gap + .04, -.12), (gap, .055), (spread, drop), (w + .06, .10)], s), col, t, .03, .5, stitch=stitch, inset=.03)
    T.patch(half(w + .05, .10, 3, e=4), col, t, .03, .45, stitch=stitch, inset=.03)
def turtle(T, col, h=.13, rib=True):
    T.patch(half(.44, h, e=5), col, .05, .07, .45); T.patch(half(.44, h, 3, e=5), col, .05, .07, .45); T.line([(-.42, h * .48), (0, h * .62), (.42, h * .48)], .02, d=-.02)
    if rib: q = np.maximum(T.region(half(.44, h, e=5)), T.region(half(.44, h, 3, e=5))); g = np.abs(np.sin(T.U * 60)); T.z += .008 * g * q; T.sh *= 1 - .18 * (1 - g) * q
def hood(T, col, inner=None, lining=None, cords=None, tips=None, back=True, rx=.64, ry=.40):
    """hood down: thick roll in front, big soft pouch on the back"""
    lining = lining if lining is not None else dark(col, .35); a = half(rx, ry); b = half(.31, .19, e=1.7)
    if inner is not None: T.patch(half(.34, .23), inner, 0, 0, 0); T.sh *= 1 - .30 * T.region(half(.34, .10))
    for s in (1, -1): T.patch(np.array([(s * rx, -.14), (s * (rx + .02), .05), (s * (rx - .10), .26), (s * .30, .385), (-s * .07, .43), (-s * .075, .30), (s * .06, .20), (s * .22, .13), (s * .32, -.02), (s * .33, -.14)]), col, .085, .11, .55); T.line([(s * .345, -.05), (s * .25, .145), (s * .09, .225), (-s * .05, .315)], .014, d=-.012)
    if inner is None: cut(T, half(.30, .10, e=1.7))
    for s in (-1, 1): T.fold([(s * .60, .08), (s * .46, .22), (s * .26, .31)], .03, .022, tint=.12); T.fold([(s * .54, -.02), (s * .43, .12), (s * .30, .20)], .02, -.012)
    if back:
        T.patch(curve([(3 - .74, -.2), (3 - .80, .16), (3 - .62, .56), (3 - .24, .84), (3, .89), (3.24, .84), (3.62, .56), (3.80, .16), (3.74, -.2)], 50), col, .11, .20, .6); T.patch(half(.44, .22, 3, e=2.4), lining, -.05, .07, .0); T.sh *= 1 - .35 * T.region(half(.44, .16, 3)); T.line([(3, .24), (3.0, .55), (3, .88)], .016, d=-.016)
        for s in (-1, 1): T.fold([(3 + s * .66, .18), (3 + s * .46, .46), (3 + s * .16, .62)], .045, .030, tint=.14); T.fold([(3 + s * .56, .06), (3 + s * .36, .32), (3 + s * .10, .44)], .035, .022, tint=.10)
    if cords is not None:
        for s, e in ((-1, .92), (1, .84)): T.dots([(s * .15, .335)], .030, SILVER, .02, .8, .4, rim=dark(SILVER, .3)); T.cord([(s * .15, .335), (s * .17, .52), (s * .155, e - .10), (s * .165, e)], .036, cords, .03); T.cord([(s * .165, e), (s * .167, e + .085)], .042, tips if tips is not None else SILVER, .03, .6)


# --- front -----------------------------------------------------------------
def hem(T, col, v=1.80, rib=True, stitch=None, t=.03, v1=2.4):
    T.band(v, v1, col, t, .03, .4)
    if rib: T.rib(v + .012, v1, .052, .010)
    if stitch is not None: q = np.linspace(-3, 3, 60); T.stitch(np.c_[q, q * 0 + v + .03], stitch)
def cuff(A, col, v0=1.54, v1=1.72, rib=True, t=.03, stitch=None):
    A.band(v0, v1, col, t, .03, .45); cutv(A, v1)
    if rib: A.rib(v0 + .01, v1, .052, .010)
    if stitch is not None: q = np.linspace(-2, 2, 40); A.stitch(np.c_[q, q * 0 + v0 + .03], stitch)
def buttons(T, col, u=0, v0=.22, v1=1.85, n=6, r=.034, holes=4, spec=.4, rim=None): T.dots([(u, y) for y in np.linspace(v0, v1, n)], r, col, .022, spec, .5, holes, rim)
def placket(T, col, w=.085, v0=.05, v1=2.4, stitch=None, u=0):
    T.patch(box(u - w, v0, u + w, v1), col, .018, .02, .32)
    if stitch is not None: [T.stitch([(u + s * (w - .022), v0), (u + s * (w - .022), v1)], stitch) for s in (-1, 1)]
def zipper(T, u=0, v0=.05, v1=2.3, tape=INK, metal=SILVER, w=.05, pull=.42, teeth=True):
    T.patch(box(u - w, v0, u + w, v1), tape, .004, .01, .25); y = v0
    while y < v1 and teeth: T.patch(box(u - .020, y, u + .003, y + .013), metal, .012, .008, 0, .8); T.patch(box(u - .003, y + .011, u + .020, y + .024), metal, .012, .008, 0, .8); y += .024
    if pull is not None: T.patch(box(u - .036, pull, u + .036, pull + .07, .014), metal, .035, .02, .5, .9); T.patch(box(u - .020, pull + .06, u + .020, pull + .20, .016), metal, .030, .02, .5, .9, hole=box(u - .009, pull + .145, u + .009, pull + .18))
def kangaroo(T, col, v0=1.24, v1=1.80, w=.66, stitch=None, zip_=False):
    P = [(-w + .22, v0), (w - .22, v0), (w, v0 + .30), (w, v1), (-w, v1), (-w, v0 + .30)]; T.patch(P, col, .030, .035, .45); s = stitch if stitch is not None else dark(col, .3); T.stitch([(-w + .24, v0 + .035), (w - .24, v0 + .035)], s)
    for q in (-1, 1): T.patch(mir([(w - .235, v0 + .012), (w - .012, v0 + .315), (w - .030, v0 + .335), (w - .255, v0 + .030)], q), dark(col, .62), -.01, .01, .0); T.stitch([(q * (w - .285), v0 + .03), (q * (w - .055), v0 + .345)], s); T.fold([(q * (w - .10), v0 + .42), (q * .30, v0 + .40), (q * .1, v0 + .46)], .04, .014)
    T.stitch([(-w + .035, v0 + .36), (-w + .035, v1)], s); T.stitch([(w - .035, v0 + .36), (w - .035, v1)], s)
    if zip_: zipper(T, 0, v0, v1, w=.06, pull=None)
def pocket(T, u, v, w, h, col, flap=None, stitch=None, point=.05, t=.028, button=None, deep=False):
    P = [(u - w / 2, v), (u + w / 2, v), (u + w / 2, v + h - point), (u, v + h), (u - w / 2, v + h - point)] if point else box(u - w / 2, v, u + w / 2, v + h, .03); T.patch(P, col, t, .025, .45, stitch=stitch, inset=.025)
    if deep: T.line([(u - w * .16, v + .05), (u - w * .16, v + h - .03)], .02, d=-.02); T.line([(u + w * .16, v + .05), (u + w * .16, v + h - .03)], .02, d=-.02)
    if flap: T.patch([(u - w / 2 - .02, v - .02), (u + w / 2 + .02, v - .02), (u + w / 2 + .02, v + flap - .03), (u, v + flap + (.03 if point else 0)), (u - w / 2 - .02, v + flap - .03)], col, .03, .022, .5, stitch=stitch, inset=.025)
    if button is not None: T.dots([(u, v + (flap or .1) - .035)], .026, button, .02, .6)
def welt(T, a, b, col, w=.05):
    a, b = np.array(a, float), np.array(b, float); e = (b - a) / np.linalg.norm(b - a); n = np.array([-e[1], e[0]]) * w / 2; T.patch([a - n, b - n, b + n, a + n], col, .022, .02, .45); T.line([a - n * .9, b - n * .9], .012, dark(col, .7), smoothit=False)
def jacket(T, col, edge, t=.05, r=.03, shadow=.6, stitch=None, spec=0., inset=.04):
    """open jacket around the body: edge = opening on the right side from top to bottom"""
    E = np.array(edge, float); P = np.vstack([E, mir(E)[::-1] + (T.w, 0)]); T.patch(P, col, t, r, shadow, spec, flat=False)
    if stitch is not None: [T.stitch([(s * (u + inset), v) for u, v in E], stitch) for s in (-1, 1)]
def lapels(T, col, top=.36, notch=.42, end=1.05, w=.52, t=.045, shawl=False, collar=None, inner=.0, stitch=None, spec=0.):
    for s in (-1, 1):
        P = curve([(top - .02, -.14), (w, .16), (w - .02, .48), (inner + .16, end - .14), (inner, end)], 40) if shawl else np.array([(top, -.14), (w + .04, .20), (w - .10, .30), (w + .10, .37), (w - .03, .58), (inner + .12, end - .18), (inner, end)]); I = [(inner, end), (inner + .10, end * .62), (top - .14, .10), (top - .10, -.14)]; P = np.vstack([P, I]); T.patch(mir(P, s), col, t, .025, .55, spec, stitch=stitch, inset=.022)
        if not shawl: T.patch(mir([(top - .11, -.14), (top + .10, -.14), (w + .05, .19), (w - .10, .30), (top - .10, .12)], s), collar if collar is not None else col, t * 1.1, .025, .5, spec)
    T.patch(half(.50, .13, 3, e=4), collar if collar is not None else col, .04, .03, .45, spec)
def vest_front(T, col, dep=.70, rx=.38, w=.06, trim=None): vneck(T, trim if trim is not None else col, rx, dep, w)
def tie(T, col, v0=.09, end=1.45, w=.085, pat=None, loose=0.):
    c = pat if pat is not None else col; v0 += loose; T.patch([(-.075, v0), (.075, v0), (.045, v0 + .13), (-.045, v0 + .13)], c, .05, .035, .5); T.patch([(-.042, v0 + .125), (.042, v0 + .125), (w, end - .10), (0, end), (-w, end - .10)], c, .035, .03, .55); T.fold([(-.01, v0 + .14), (.012, v0 + .28), (0.0, v0 + .46)], .018, -.012)
def ribbon(T, col, v=.27, k=1.0, tails=True, knot=None):
    """bow"""
    if tails: [T.patch(np.array([(.01 * s, 0), (.08 * s, .02), (.20 * s, .34), (.13 * s, .33), (.09 * s, .40), (.02 * s, .10)]) * k + (0, v), dark(col, .10), .025, .03, .5) for s in (-1, 1)]
    for s in (-1, 1):
        T.patch(curve(np.array([(.02 * s, -.03), (.14 * s, -.12), (.30 * s, -.15), (.345 * s, 0), (.30 * s, .14), (.14 * s, .10), (.02 * s, .04)]) * k + (0, v), 40), col, .055, .06, .55); T.fold(np.array([(.05 * s, -.01), (.15 * s, -.045), (.25 * s, -.06)]) * k + (0, v), .016 * k, -.02); T.fold(np.array([(.05 * s, .015), (.14 * s, .04), (.22 * s, .055)]) * k + (0, v), .014 * k, -.016)
    T.patch(box(-.05 * k, v - .055 * k, .05 * k, v + .065 * k, .03 * k), knot or col, .075, .04, .5)
def chain(T, P, col=SILVER, w=.030, n=46):
    C = curve(P, n)
    for i in range(n - 1):
        a, b = C[i], C[i + 1]; c = (a + b) / 2; e = (b - a) / np.linalg.norm(b - a); f = np.array([-e[1], e[0]]); k = np.linalg.norm(b - a) * .72; q = w * (.62 if i % 2 else .30); T.patch([c + e * k * math.cos(z) + f * q * math.sin(z) for z in np.linspace(0, 6.28, 12, endpoint=False)], col, .025, .012, .35, 1.0)


# --- pants -----------------------------------------------------------------
def waist(T, col, belt=None, buckle=SILVER, v=1.72, loops=True, elastic=False, cord=None, fly=True, stitch=None, line=None):
    """the part of the pants that sits on the torso"""
    T.cloth(col, v); T.band(v, v + .13, belt if belt is not None else col, .035, .02, .45, .25 if belt is not None else 0)
    if elastic: T.rib(v, v + .13, .045, .014)
    if line is not None: T.band(v + .045, v + .085, line, .004, .01, 0)
    if loops and not elastic: [T.patch(box(u - .035, v - .02, u + .035, v + .15), col, .04, .02, .5, stitch=stitch, inset=.012) for u in (-.62, .62, 1.5, -1.5, 2.4, -2.4, 3)]
    if belt is not None: T.patch(box(-.10, v - .015, .10, v + .145, .02), buckle, .05, .02, .5, .9, hole=box(-.065, v + .025, .065, v + .105, .01)); T.patch(box(-.012, v + .05, .075, v + .08), buckle, .04, .01, .3, .9)
    elif not elastic: T.dots([(0, v + .065)], .038, SILVER, .03, .8, .5, rim=dark(SILVER, .3))
    if cord is not None: [T.cord([(s * .05, v + .07), (s * .10, v + .20), (s * .075, v + .36)], .030, cord) for s in (-1, 1)]
    if fly and not elastic: T.line([(.09, v + .13), (.09, 2.1)], .012, d=-.012)
def side_seams(L, stitch=None, u=1.0, v1=1.7):
    for s in ((1, -1) if isinstance(u, float) else ()): L.line([(s * u, -.1), (s * u, v1)], .014, d=-.014)
    if stitch is not None: L.stitch([(u - .035, 0), (u - .035, v1)], stitch); L.stitch([(u + .035, 0), (u + .035, v1)], stitch)
def front_pocket(L, col, stitch=None): L.patch([(.52, -.1), (.98, -.1), (.98, .28)], dark(col, .18), -.012, .015, 0); C = curve([(.44, -.1), (.56, .16), (.98, .27)], 24); L.line(C, .014, d=-.016); L.stitch(C + (-.03, .03), stitch if stitch is not None else dark(col, .3))
def back_pocket(L, col, stitch=None, v=.12): pocket(L, 1.98, v, .52, .50, col, stitch=stitch, point=.07, t=.022)
def cargo(L, col, v=.72, u=1.0, w=.62, h=.56, stitch=None, button=None): pocket(L, u, v, w, h, col, .18, stitch, 0, .055, button, True)
def turnup(L, col, v0=1.50, v1=1.68, stitch=None, t=.05):
    L.band(v0, v1, col, t, .03, .55)
    if stitch is not None: q = np.linspace(-2, 2, 40); L.stitch(np.c_[q, q * 0 + v0 + .03], stitch)
def rip(L, u, v, w, h, seed=1, skin=None, thread='#dfe5ea'):
    """torn hole with white threads"""
    r = np.random.default_rng(seed); n = 22; t = np.linspace(0, 2 * math.pi, n, endpoint=False); P = np.c_[u + w / 2 * np.cos(t) * r.uniform(.80, 1.12, n), v + h / 2 * np.sin(t) * r.uniform(.65, 1.2, n)]; L.patch(P + (0, 0), thread, .012, .02, .1); Q = offset(P, .018)
    if skin is None: cut(L, Q)
    else: L.patch(Q, skin, -.02, .02, 0)
    L.sh *= 1 - .25 * L.region(Q + (0, -h * .32)) * L.region(Q)
    for i in range(max(3, int(h / .035))):
        y = v - h / 2 + (i + .7) * .035 + r.normal(0, .004)
        if abs(y - v) > h * .42: continue
        a = w / 2 * math.sqrt(max(0, 1 - ((y - v) / (h / 2)) ** 2)); s = r.random() < .72; x0, x1 = (u - a, u + a) if s else ((u - a, u - a * r.uniform(-.1, .5)) if r.random() < .5 else (u + a * r.uniform(-.1, .5), u + a)); C = curve([(x0, y), ((x0 + x1) / 2, y + r.normal(.008, .008)), (x1, y + r.normal(0, .005))], 10)
        for d, win, o in L.wins(C, .04): D, _, _ = L._dist(win, C + d); m = np.clip((.0075 - D) * PPU + .5, 0, 1); L.c[win] = np.where(m[..., None] > .3, rgb(thread), L.c[win]); L.a[win] = np.maximum(L.a[win], m); L.z[win] += .01 * m


# --- shoes -----------------------------------------------------------------
def sneaker(L, col=WHITE, sole=WHITE, accent=None, laces=WHITE, top=1.64, toe=None, sock=None, kind='low', stripe=None, star_=None):
    """trainers painted on the foot. kind: low, high, runner, platform"""
    if sock is not None: L.band(top - .12, top + .10, sock, .02, .02, .4); L.rib(top - .12, top + .1, .05, .008)
    a = accent if accent is not None else dark(col, .15); sh = {'low': 1.875, 'high': 1.885, 'runner': 1.85, 'platform': 1.80}[kind]; topline = curve([(-2.35, top + .035), (-2, top), (-1.65, top + .035), (-1, top + .075), (-.42, top + .02), (0, top - .005), (.42, top + .02), (1, top + .075), (1.65, top + .035), (2, top), (2.35, top + .035)], 60); L.patch(np.vstack([topline, [(2.35, 2.4), (-2.35, 2.4)]]), col, .05, .04, .6, .10)
    L.line(topline[8:-8] + (0, .035), .02, d=-.02); L.patch([(-.20, top - .045), (.20, top - .045), (.17, top + .18), (-.17, top + .18)], col, .035, .03, .4)       # tongue
    t = toe if toe is not None else col; L.patch(half(.46, -.075, 0, 1.86, 2.3, e=2.6), t, .022, .03, .3, .12); L.line(half(.46, -.075, 0, 1.86, 2.3, e=2.6)[1:-1], .012, d=-.014)
    for s in (-1, 1): L.patch(mir([(.13, top + .01), (.27, top + .0), (.30, 1.80), (.19, 1.83), (.12, 1.80)], s), a, .02, .02, .35); L.dots([(s * .20, y) for y in np.linspace(top + .04, 1.78, 3)], .014, SILVER, .008, .6, 0)
    for i, y in enumerate(np.linspace(top + .035, 1.79, 4)): L.cord([(-.20, y + .008), (.20, y - .008)], .026, laces, .028, .05, .5)
    for s in (-1, 1): L.cord(curve([(0, top + .02), (s * .10, top - .035), (s * .16, top + .01), (s * .05, top + .035)], 16), .018, laces, .02); L.cord([(0, top + .03), (s * .09, top + .10)], .016, laces, .02)
    for c in (1, -1):
        if stripe == 'swoop': L.patch(curve([(c * .52, 1.80), (c * .85, 1.845), (c * 1.45, top + .09), (c * 1.02, 1.79), (c * .66, 1.76)], 30), a, .014, .015, .3)
        elif stripe == 'bars': [L.patch([(c * (.62 + .17 * i), top + .10), (c * (.71 + .17 * i), top + .10), (c * (.80 + .17 * i), sh), (c * (.71 + .17 * i), sh)], a, .012, .012, .25) for i in range(3)]
        elif stripe == 'band': L.patch([(c * .46, 1.79), (c * 1.55, 1.79), (c * 1.55, 1.83), (c * .46, 1.83)], a, .01, .01, .2)
        elif stripe == 'zig': L.shape([(c * .5, 1.82), (c * .75, 1.72), (c * .92, 1.80), (c * 1.2, 1.70), (c * 1.42, 1.78), (c * 1.42, 1.81), (c * 1.2, 1.735), (c * .93, 1.835), (c * .75, 1.755), (c * .5, 1.85)], a)
        if star_ is not None: L.patch(turn(star(.10), c * 1.0, top + .125), star_, .008, .01, .1)
    L.patch([(1.80, top + .03), (2.20, top + .03), (2.16, 1.86), (1.84, 1.86)], a, .02, .02, .35)
    L.band(sh, 2.4, sole, .05, .025, .5, .06); L.line([(-2.2, sh + .035), (2.2, sh + .035)], .010, dark(sole, .25), d=-.008, smoothit=False)
    if kind == 'platform': L.line([(-2.2, sh + .10), (2.2, sh + .10)], .014, a, smoothit=False)
    if kind == 'runner': L.bump(lambda U, V: -.03 * (np.sin(U * 9) > .75) * (V > sh + .05)); L.patch(curve([(1.2, 2.3), (1.35, sh + .04), (1.8, sh + .02), (2.2, sh + .02), (2.65, sh + .04), (2.8, 2.3)], 30), a, .01, .02, .2)
def boots(L, col, sole=INK, top=1.36, laces=None, zip_=False, buckle=False, fluff=None, spec=.3):
    L.patch(np.vstack([curve([(-2.35, top), (-1.2, top + .03), (0, top - .02), (1.2, top + .03), (2.35, top)], 40), [(2.35, 2.4), (-2.35, 2.4)]]), col, .055, .04, .6, spec); L.line([(-2.3, top + .05), (-1.2, top + .08), (0, top + .03), (1.2, top + .08), (2.3, top + .05)], .014, d=-.014); r = np.random.default_rng(5)
    for i in range(4): y = 1.58 + .06 * i; L.fold([(-.8, y - .03 * (i - 1)), (0, y + r.normal(0, .01)), (.8, y - .03 * (i - 1))], .024, .020, tint=.12)
    L.line(half(.46, -.09, 0, 1.86, 2.3, e=2.6)[1:-1], .014, d=-.018)
    if laces is not None:
        L.patch([(-.17, top - .03), (.17, top - .03), (.19, 1.76), (-.19, 1.76)], dark(col, .22), -.01, .02, 0); n = 6; ys = np.linspace(top + .05, 1.74, n)
        for i in range(n): L.dots([(-.21, ys[i]), (.21, ys[i])], .016, SILVER, .012, .8, .3)
        for i in range(n - 1): L.cord([(-.20, ys[i]), (.20, ys[i + 1])], .024, laces, .025); L.cord([(.20, ys[i]), (-.20, ys[i + 1])], .024, laces, .028)
        for s in (-1, 1): L.cord(curve([(0, ys[0]), (s * .12, ys[0] - .05), (s * .17, ys[0] + .02), (s * .04, ys[0] + .02)], 16), .02, laces, .02)
    if zip_: zipper(L, -1.0, top, 1.82, w=.03, pull=top + .02)
    if buckle: L.band(1.60, 1.68, dark(col, .15), .03, .02, .5, spec); L.patch(box(.92, 1.585, 1.10, 1.695, .02), GOLD, .04, .015, .5, .9, hole=box(.955, 1.615, 1.065, 1.665)); L.band(top + .10, top + .17, dark(col, .15), .03, .02, .5, spec); L.patch(box(.92, top + .085, 1.10, top + .185, .02), GOLD, .04, .015, .5, .9, hole=box(.955, top + .115, 1.065, top + .155))
    if fluff is not None: L.band(top - .09, top + .06, fluff, .07, .05, .5); q = L.region(None, top - .10, top + .07); L.z += .030 * noise((L.H, L.W), 16, 3, 2) * q; L.sh *= 1 - .10 * np.clip(noise((L.H, L.W), 13, 9, 2), 0, 1) * q
    L.band(1.875, 2.4, sole, .05, .025, .5, .05); L.bump(lambda U, V: -.04 * (np.sin(U * 21) > .5) * (V > 1.94)); L.patch([(1.52, 1.84), (2.48, 1.84), (2.48, 2.3), (1.52, 2.3)], sole, .05, .02, .4, .05)
def loafers(L, col, sole=INK, sock=None, top=1.70, strap=None, bow=None, sock_top=1.2, trim=None):
    if sock is not None:
        L.band(sock_top, 2.4, sock, .02, .02, .4); L.rib(sock_top, sock_top + .10, .05, .010)
        for i in range(3): L.fold([(-1.2, 1.55 + .05 * i), (0, 1.58 + .05 * i), (1.2, 1.55 + .05 * i)], .02, .012)
        if trim is not None: L.band(sock_top + .03, sock_top + .055, trim, .003, .01, 0); L.band(sock_top + .075, sock_top + .10, trim, .003, .01, 0)
    P = curve([(-2.35, top), (-1.6, top + .035), (-1.0, top + .075), (-.52, top + .09), (-.32, top + .14), (0, top + .165), (.32, top + .14), (.52, top + .09), (1.0, top + .075), (1.6, top + .035), (2.35, top)], 60); L.patch(np.vstack([P, [(2.35, 2.4), (-2.35, 2.4)]]), col, .05, .04, .55, .55); L.line(P[4:-4] + (0, .022), .012, d=-.012)
    if strap is not None: L.patch(box(-1.35, 1.735, 1.35, 1.775, .01), strap, .03, .015, .5, .5); L.dots([(.72, 1.755)], .026, GOLD, .02, .9)
    if bow is not None: ribbon(L, bow, top + .15, .42, False)
    L.band(1.92, 2.4, sole, .04, .02, .45, .1); L.patch([(1.5, 1.88), (2.5, 1.88), (2.5, 2.3), (1.5, 2.3)], sole, .04, .02, .4, .1)
def tights(L, col, v0=0., spec=.05, sheer=1.0): L.cloth(col, v0, 9, spec=spec); L.sh *= 1 - .16 * np.clip(np.abs(((L.U + .5) % 1) - .5) * 2, 0, 1) ** 2
def skirt_leg(L, col, end=.62, pleats=5, k=1.0, line=None, t=.05):
    """skirt painted on the leg for the classic template: pleats, hem and a shadow on the leg"""
    L.band(-.3, end, col, t, .02, .75); q = L.region(None, -.3, end); w = 1.0 / pleats; x = (L.U / w) % 1; f = np.clip(L.V / end, 0, 1); L.z += .055 * k * (x ** .8) * (.35 + .65 * f) * q; L.sh *= 1 - .42 * np.exp(-(x / .16) ** 2) * (.4 + .6 * f) * q
    if line is not None: [L.band(end - a, end - b, line, .002, .01, 0) for a, b in ((.115, .080),)]
