"""small things for the shop windows"""
import math
import numpy as np
from bk import A, unit
from pieces import *
def loaf(b, x, y, z, k=1, c='leaf:crust'): b.ball(x, y, z + .20 * k, .52 * k, .26 * k, .24 * k, c, 12, 8); [b.tube([(x + i * .22 * k - .06, y - .16 * k, z + .37 * k), (x + i * .22 * k + .06, y + .10 * k, z + .43 * k)], .028 * k, 'paint:lemon', 5) for i in (-1, 0, 1)]
def baguette(b, x, y, z, k=1, rz=0): 
    with b.at(x, y, z, rz=rz): b.tube([(-.75 * k, 0, .1), (-.6 * k, 0, .11 * k), (0, 0, .13 * k), (.6 * k, 0, .11 * k), (.75 * k, 0, .1)], [.03, .11 * k, .14 * k, .11 * k, .03], 'leaf:crust', 8); [b.tube([(i * .25 * k - .07, -.06, .24 * k), (i * .25 * k + .07, .05, .25 * k)], .02, 'paint:lemon', 4) for i in (-2, -1, 0, 1, 2)]
def bun(b, x, y, z, k=1, c='leaf:crust', top=None): b.ball(x, y, z + .17 * k, .30 * k, .30 * k, .21 * k, c, 12, 7); b.ball(x, y, z + .33 * k, .13 * k, .13 * k, .07 * k, top, 8, 5) if top else None
def croissant(b, x, y, z, k=1): t = np.linspace(-1.25, 1.25, 11); b.tube([(x + .36 * k * math.sin(a), y - .30 * k * math.cos(a) + .12, z + .15 * k) for a in t], [(.04 + .13 * math.cos(a * 1.05) ** 1.0 * (1 if i % 2 else .84)) * k for i, a in enumerate(t)], 'leaf:crust', 8)
def donut(b, x, y, z, k=1, c='leaf:icing', rx=0):
    with b.at(x, y, z, rx=rx): b.tube([(.21 * k * math.cos(a), .21 * k * math.sin(a), .11 * k) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], .11 * k, 'leaf:crust', 8, closed=True); b.tube([(.21 * k * math.cos(a), .21 * k * math.sin(a), .145 * k) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], .098 * k, c, 8, closed=True)
def cupcake(b, x, y, z, k=1, c='leaf:icing'): b.lathe([(0, 0), (.16 * k, 0), (.23 * k, .22 * k), (0, .22 * k)], 'paint:amber', x, y, z, 12); b.lathe([(.26 * k, .20 * k), (.27 * k, .28 * k), (.20 * k, .34 * k), (.21 * k, .39 * k), (.12 * k, .45 * k), (.12 * k, .49 * k), (0, .58 * k)], c, x, y, z, 12, sharp=70); b.ball(x, y, z + .60 * k, .06 * k, .06 * k, .06 * k, 'paint:red', 8, 5)
def cake(b, x, y, z, k=1, c='leaf:icing', c2='paint:white'): b.cyl(x, y, z, .62 * k, .07, 'paint:white', 20); b.cyl(x, y, z + .07, .50 * k, .46 * k, c2, 20, ch=.05); b.cyl(x, y, z + .40 * k, .53 * k, .16 * k, c, 20, ch=.05); [b.ball(x + .40 * k * math.cos(a), y + .40 * k * math.sin(a), z + .62 * k, .08 * k, .08 * k, .08 * k, 'paint:red', 8, 5) for a in np.linspace(0, 6.28, 8, endpoint=False)]
def basket(b, x, y, z, r=.6, h=.45, fill=None):
    b.lathe([(0, 0), (r * .8, 0), (r, h), (r * .92, h), (r * .74, .06), (0, .06)], 'paint:tan', x, y, z, 16); b.tube([(x + r * .97 * math.cos(a), y + r * .97 * math.sin(a), z + h) for a in np.linspace(0, 6.28, 16, endpoint=False)], .06, 'paint:honey', 6, closed=True); fill and fill(b, x, y, z + h * .5)
BREAD = [loaf, croissant, bun, donut, lambda b, x, y, z, k=1: bun(b, x, y, z, k, 'leaf:crust2'), cupcake, loaf, lambda b, x, y, z, k=1: donut(b, x, y, z, k, 'leaf:choco'), croissant]
def breads(b, w, row): n = max(2, int(w / 1.05)); [BREAD[(i * 2 + row * 3) % len(BREAD)](b, -w / 2 + (i + .5) * w / n, b.r.uniform(-.08, .08), 0, 1.0) for i in range(n)]
def books(b, w, row=0, h=1.15, d=.8):
    C = ['red', 'blue', 'green', 'amber', 'violet', 'cream', 'teal', 'rose', 'navy', 'orange', 'crimson', 'sky']; x = -w / 2 + .05; i = 0
    while x < w / 2 - .22:
        t = b.r.uniform(.13, .27); q = h * b.r.uniform(.74, 1.0)
        if b.r.random() < .07: b.box(x + .35, 0, 0, .7, d * .8, .16, f'paint:{b.r.choice(C)}', .02); b.box(x + .35, 0, .16, .62, d * .75, .16, f'paint:{b.r.choice(C)}', .02); x += .76; continue
        c = b.r.choice(C); b.box(x + t / 2, 0, 0, t, d, q, f'paint:{c}', .025); b.box(x + t / 2, -d / 2 - .002, q * .70, t * .8, .02, .07, 'paint:gold' if c != 'amber' else 'paint:white', .004); x += t + .012; i += 1
def ball(b, x, y, z, k=1, c=('red', 'white')): 
    r = .34 * k; b.ball(x, y, z + r, r, r, r, f'paint:{c[0]}', 14, 9); b.lathe([(r * 1.005, -.07 * k), (r * 1.02, 0), (r * 1.005, .07 * k)], f'paint:{c[1]}', x, y, z + r, 16)
def bear(b, x, y, z, k=1, c='tan', bow='red'):
    m, l = f'cloth:{c}', 'cloth:cream'; s = lambda px, py, pz, rx, ry, rz, mm=m, n=12: b.ball(x + px * k, y + py * k, z + pz * k, rx * k, ry * k, rz * k, mm, n, 7)
    s(0, 0, .36, .34, .28, .36); s(0, -.20, .36, .22, .12, .24, l); s(0, -.02, .92, .30, .27, .27); s(0, -.25, .86, .13, .10, .10, l); s(0, -.34, .90, .05, .03, .035, 'paint:black', 8); [s(q * .11, -.255, .98, .03, .02, .035, 'paint:black', 8) for q in (-1, 1)]
    for q in (-1, 1): s(q * .23, 0, 1.14, .11, .07, .11); s(q * .23, -.05, 1.14, .065, .04, .065, l); s(q * .36, -.10, .46, .11, .11, .20); s(q * .22, -.26, .12, .14, .20, .12); s(q * .22, -.45, .13, .09, .03, .08, l); s(q * .10, -.27, .66, .10, .05, .07, f'paint:{bow}', 8)
    s(0, -.29, .66, .045, .04, .045, f'paint:{bow}', 8)
def robot(b, x, y, z, k=1, c='sky', c2='red'):
    with b.at(x, y, z, k=k): b.box(0, 0, .38, .56, .38, .56, f'paint:{c}', .06); b.box(0, 0, 1.0, .46, .36, .36, f'paint:{c}', .07); b.box(0, -.18, 1.09, .34, .04, .15, 'paint:ink', .02); [b.ball(q * .09, -.21, 1.165, .04, .03, .04, 'lamp', 8, 5) for q in (-1, 1)]; b.tube([(0, 0, 1.36), (0, 0, 1.52)], .025, 'metal:steel', 6); b.ball(0, 0, 1.56, .06, .06, .06, f'paint:{c2}', 8, 5); [(b.box(q * .15, 0, 0, .19, .30, .40, f'paint:{c2}', .04), b.beam((q * .36, 0, .84), (q * .40, -.10, .42), .14, .14, f'paint:{c2}', .04)) for q in (-1, 1)]; b.box(0, -.19, .52, .34, .05, .26, 'paint:cream', .02); [b.cyl(q * .09, -.21, .60, .04, .04, 'paint:amber', 8) for q in (-1, 1)]
def blocks(b, x, y, z, k=1): [b.box(x + dx * k, y + dy * k, z + dz * k, .34 * k, .34 * k, .34 * k, f'paint:{c}', .03) for dx, dy, dz, c in ((-.2, 0, 0, 'red'), (.2, .04, 0, 'blue'), (0, 0, .34, 'yellow'))]
def car(b, x, y, z, k=1, c='red'):
    with b.at(x, y, z, k=k): b.box(0, 0, .12, .95, .42, .22, f'paint:{c}', .07); b.box(-.03, 0, .32, .50, .36, .20, 'paint:sky', .06); b.box(-.03, 0, .49, .46, .34, .06, f'paint:{c}', .03); [_wheel(b, dx, dy) for dx in (-.28, .28) for dy in (-.24, .16)]
def _wheel(b, x, y): 
    with b.at(x, y + .08, .13, rx=90): b.lathe([(0, 0), (.13, 0), (.13, .08), (0, .08)], 'paint:black', n=12); b.lathe([(0, .081), (.06, .081), (0, .10)], 'metal:chrome', n=8)
def pinwheel(b, x, y, z, k=1, cols=('red', 'yellow', 'sky', 'green'), stick=1.2):
    b.tube([(x, y, z), (x, y, z + stick * k)], .03, 'paint:white', 6); c = A([x, y - .06, z + stick * k])
    for i, q in enumerate(cols): a = i * math.pi / 2; d, e = A([math.cos(a), 0, math.sin(a)]), A([-math.sin(a), 0, math.cos(a)]); P = [c, c + d * .42 * k, c + (d + e) * .34 * k + (0, -.10, 0), c]; T = P[:3]; n = [(0, -1, 0)] * 3; F = (0, 1, 2) if np.cross(T[1] - T[0], T[2] - T[0])[1] < 0 else (2, 1, 0); b.add(f'paint:{q}', T, [F], n); b.add(f'paint:{q}', T, [F[::-1]], [(0, 1, 0)] * 3)
    b.ball(*c, .05, .05, .05, 'paint:amber', 8, 5)
def toys(b, w, row):
    n = max(2, int(w / 1.15)); K = [lambda x: bear(b, x, 0, 0, .92, ('tan', 'pink', 'cream', 'brown')[row % 4], ('red', 'blue', 'rose', 'yellow')[row % 4]), lambda x: ball(b, x, 0, 0, 1.15, (('red', 'white'), ('blue', 'yellow'), ('green', 'white'))[row % 3]), lambda x: robot(b, x, 0, 0, .74, ('sky', 'amber', 'mint')[row % 3], ('red', 'blue', 'tomato')[row % 3]), lambda x: blocks(b, x, 0, 0, 1.0), lambda x: car(b, x, 0, 0, .95, ('red', 'blue', 'yellow')[row % 3]), lambda x: bear(b, x, 0, 0, .80, 'pink', 'red'), lambda x: pinwheel(b, x, 0, 0, .95, stick=.7)]
    [K[(i + row * 2) % len(K)](-w / 2 + (i + .5) * w / n) for i in range(n)]
def camera_(b, x, y, z, k=1, c='ink'):
    with b.at(x, y, z, k=k): b.box(0, 0, 0, .86, .32, .52, f'paint:{c}', .06); b.box(0, 0, .50, .34, .28, .14, f'paint:{c}', .05); b.box(0, 0, .12, .87, .325, .08, 'metal:chrome', .01)
    with b.at(x, y - .15 * k, z + .25 * k, rx=90, k=k): b.lathe([(.21, 0), (.21, .16), (.17, .16), (.17, .24), (.14, .24), (.12, .20), (0, .19)], 'paint:black', n=18); b.lathe([(.215, .05), (.215, .10)], 'metal:chrome', n=18); b.lathe([(0, .215), (.10, .20)], 'mirror', n=14)
SCN = dict(sea=('sky', 'blue', 'lemon'), hill=('peach', 'green', 'amber'), town=('lilac', 'plum', 'amber'), love=('blush', 'rose', 'white'), night=('navy', 'dblue', 'lemon'))
def photo(b, x, y, z, w=.9, h=1.1, kind='sea', frame='metal:brass', lean=-8):
    a, c, d = SCN[kind]
    with b.at(x, y, z, rx=lean): b.box(0, 0, 0, w, .06, h, 'paint:white', .01); P = [(-w / 2, -.03, 0), (-w / 2, -.03, h), (w / 2, -.03, h), (w / 2, -.03, 0)]; b.sweep([(-.05, -.02), (.05, -.02), (.05, .04), (-.05, .06)], P, (0, -1, 0), frame, closed=True); b.box(0, -.032, .10, w - .18, .02, h - .2, f'paint:{a}', .004); b.box(0, -.046, .10, w - .18, .012, h * .34, f'paint:{c}', .003); b.M.append(b.M[-1] @ np.array([[1, 0, 0, w * .16], [0, 1, 0, -.056], [0, 0, 1, h * .64], [0, 0, 0, 1.]])); (heart_(b, .15, f'paint:{d}') if kind == 'love' else b.plate([(.12 * math.cos(t), .12 * math.sin(t)) for t in np.linspace(0, 6.28, 14, endpoint=False)], .02, f'paint:{d}', back='')); b.M.pop()
def heart_(b, r, mat, t=.06): b.soft([(r * 16 * math.sin(a) ** 3 / 15, r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 15) for a in np.linspace(0, 2 * math.pi, 26, endpoint=False)], t, mat, min(.03, r * .2))
def photos(b, w, row): n = max(2, int(w / 1.2)); [(camera_(b, -w / 2 + (i + .5) * w / n, 0, 0, .95, ('ink', 'crimson', 'cream')[i % 3]) if (i + row) % 3 == 1 else photo(b, -w / 2 + (i + .5) * w / n, .05, 0, .95, 1.1 if i % 2 else .9, ('sea', 'hill', 'love', 'town', 'night')[(i + row * 2) % 5], ('metal:brass', 'paint:white', 'wood_walnut')[(i + row) % 3])) for i in range(n)]
def clip(b, x, y, z, c, kind=0, k=1):
    """hair clip"""
    b.M.append(b.M[-1] @ np.array([[k, 0, 0, x], [0, k, 0, y], [0, 0, k, z], [0, 0, 0, 1.]])); m = f'paint:{c}'
    if kind == 0: star_(b, 0, 0, 0, .30, m, .12)
    elif kind == 1: heart_(b, .27, m, .12)
    elif kind == 2: b.soft([(0, -.06), (-.32, -.20), (-.32, .20), (0, .06), (.32, .20), (.32, -.20)], .12, m, .03); b.ball(0, -.04, 0, .08, .08, .09, m, 8, 5)
    else: b.soft([(.32 * math.cos(t), .13 * math.sin(t)) for t in np.linspace(0, 6.28, 16, endpoint=False)], .10, m, .03); star_(b, .10, -.02, 0, .09, 'paint:white', .04)
    b.M.pop()
def clips(b, w, row):
    C = ['rose', 'sky', 'amber', 'violet', 'mint', 'red', 'pink', 'lilac', 'yellow']; n = max(3, int(w / .85)); b.box(0, .22, 0, w, .08, 1.35, 'cloth:white', .02); [clip(b, -w / 2 + (i + .5) * w / n, .14, .38 + .62 * j, C[(i * 2 + row * 3 + j * 4) % 9], (i + j + row) % 4) for i in range(n) for j in (0, 1)]
def shelves(b, w, h, n, fn, d=1.1, mat='wood_honey', z=0, back=None, y=0):
    """open shelf: n boards, fn(b, width, row) fills them"""
    with b.at(0, y, z):
        [b.box(s * (w / 2 - .08), 0, 0, .16, d, h, mat) for s in (-1, 1)]; b.box(0, d / 2 - .02, .02, w - .2, .08, h - .02, back or mat, .01)
        for i in range(n):
            q = h * i / n + .05; b.box(0, 0, q, w - .3, d, .14, mat, .03)
            with b.at(0, -.05, q + .14): fn(b, w - .6, i)
        b.box(0, 0, h - .06, w + .1, d + .1, .16, mat)
def bucket(b, x, y, z, cols, r=.42, h=.75, mat='metal:steel'):
    b.lathe([(0, 0), (r * .75, 0), (r, h), (r * 1.06, h), (r * 1.06, h + .05), (r * .92, h + .05), (r * .9, h - .1), (0, h - .1)], mat, x, y, z, 16); n = 9
    for i in range(n): a, q = i * 2.4, r * 1.25 * math.sqrt((i + .3) / n); p = A([x + q * math.cos(a), y + q * math.sin(a), z + h + .95 - q * .5]); b.tube([(x + q * .3 * math.cos(a), y + q * .3 * math.sin(a), z + h - .1), p], .025, 'paint:green', 4); flower(b, *p, .24, FL[cols[i % len(cols)]], tilt=(math.cos(a) * q, math.sin(a) * q - .3, 1)); [leaf1(b, (x + q * .5 * math.cos(a), y + q * .5 * math.sin(a), z + h + .1), (math.cos(a + e), math.sin(a + e), 1.6), (0, 0, 1), .6, .22, 'leaf:leaf') for e in (0, 1.5)]
def icecone(b, x, y, z, k=1, cols=('paint:pink', 'paint:cream', 'paint:brown')): b.lathe([(0, 0), (.42 * k, 1.35 * k), (.36 * k, 1.35 * k), (0, .4)], 'paint:honey', x, y, z, 18); [b.lathe([(.02, 1.30 * k * q / 6), (.42 * k * q / 6 + .03, 1.35 * k * q / 6)], 'paint:tan', x, y, z, 18) for q in (3, 4, 5)]; [b.ball(x + dx * k, y, z + dz * k, .36 * k, .36 * k, .34 * k, c, 14, 9) for (dx, dz), c in zip(((-.22, 1.55), (.22, 1.55), (0, 2.02)), cols)]; b.ball(x, y, z + 2.40 * k, .10 * k, .10 * k, .10 * k, 'paint:red', 8, 6)
