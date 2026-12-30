"""Ten builds from the user's own story videos."""
from rbx import *
import math, random
cs, sn, pi = math.cos, math.sin, math.pi

def wheel(b, x, y, z, r, w=1.0, rim='metal:iron', tyre='paint:ink', spoke='wood_oak', n=10, hub='metal:gold'):
    """wheel that rolls along y; middle at x, y, z"""
    with b.at(x, y, z, ry=90):
        b.lathe([(r * .86, -w / 2), (r * .97, -w / 2), (r, -w * .36), (r, w * .36), (r * .97, w / 2), (r * .86, w / 2), (r * .84, 0), (r * .86, -w / 2)], tyre, n=40); b.lathe([(r * .74, -w * .34), (r * .87, -w * .34), (r * .87, w * .34), (r * .74, w * .34), (r * .74, -w * .34)], rim, n=40)
        b.lathe([(0, -w * .62), (r * .13, -w * .62), (r * .2, -w * .45), (r * .2, w * .45), (r * .13, w * .62), (0, w * .62)], hub, n=20)
        for i in range(n): a = 2 * pi * i / n; b.beam((r * .15 * cs(a), r * .15 * sn(a), 0), (r * .78 * cs(a), r * .78 * sn(a), 0), .34, .34, spoke, .06)

def weather_cannon(b, main, dark, trim, inner, glow, frost):
    """giant cannon on wheels, points up to the front"""
    for s in (-1, 1):
        wheel(b, s * 5.2, 1.0, 4.2, 4.2, 1.3, trim, 'paint:ink', trim, 10, dark); b.beam((s * 3.3, 2.0, 4.0), (s * 3.3, -.6, 9.0), 1.3, 2.4, main, .15); b.beam((s * 3.0, 1.0, 4.2), (s * 2.0, 13.0, .7), 1.1, 1.3, main, .12); b.box(s * 2.0, 13.2, 0, 1.6, 2.0, 1.2, dark, .15)
        with b.at(s * 4.05, -.6, 9.0, ry=90): b.lathe([(0, -.4), (1.5, -.4), (1.6, -.2), (1.6, .3), (1.2, .5), (0, .5)], trim, n=24); [b.ball(1.05 * cs(i * pi / 3), 1.05 * sn(i * pi / 3), .5 * s if s > 0 else -.42, .16, .16, .12, dark, 10, 6) for i in range(6)]
    b.beam((-6, 1.0, 4.2), (6, 1.0, 4.2), .9, .9, 'metal:iron', .1); b.box(0, 7.4, 1.9, 5.0, 3.0, .5, dark, .1); b.box(0, 12.6, .5, 4.4, 1.0, .8, main, .1)
    with b.at(0, -.6, 9.0, rx=58):
        b.lathe([(0, -7.4), (.9, -7.4), (1.2, -6.9), (1.2, -6.4), (2.4, -6.2), (3.1, -5.4), (3.3, -4.4), (3.3, 5.0), (3.0, 5.2)], main, n=48)
        for z, k in ((-4.2, .32), (-.2, .34), (4.6, .42)): b.lathe([(3.28, z - .5), (3.28 + k, z - .4), (3.28 + k, z + .4), (3.28, z + .5)], trim, n=48); [b.ball((3.3 + k) * cs(i * pi / 6), (3.3 + k) * sn(i * pi / 6), z, .17, .17, .17, 'metal:chrome', 10, 7) for i in range(12)]
        b.lathe([(3.0, 5.0), (2.9, 6.0), (2.35, 13.0), (2.6, 13.4), (2.75, 14.2), (2.6, 14.6), (1.95, 14.6), (1.9, 14.2), (1.9, 11.0), (0, 11.0)], dark, n=48); b.lathe([(1.88, 11.2), (0, 11.2)], glow, n=40); b.lathe([(1.86, 14.0), (1.9, 12.2)], glow, n=40)
        for i in range(6): a = i * pi / 3 + .3; b.tube([(3.35 * cs(a), 3.35 * sn(a), -3.2), (3.75 * cs(a), 3.75 * sn(a), -2.6), (3.75 * cs(a), 3.75 * sn(a), 3.2), (3.35 * cs(a), 3.35 * sn(a), 3.8)], .22, inner, 10)
        for i in range(5): b.lathe([(2.95 - i * .13, 6.5 + i * 1.2), (3.1 - i * .13, 6.6 + i * 1.2), (3.1 - i * .13, 6.9 + i * 1.2), (2.92 - i * .13, 7.0 + i * 1.2)], 'metal:iron', n=40)
    b.box(4.2, 5.4, 4.4, .5, 2.0, 2.4, dark, .1); b.lathe([(0, 0), (.16, 0), (.16, 2.2), (.4, 2.3), (.4, 2.9), (0, 3.0)], trim, 4.2, 5.4, 6.8, 14)
    b.light(0, -14, 17, 2.4, 26, (1, .5, .15) if not frost else (.4, .8, 1))
    if frost:
        r = random.Random(3)
        for i in range(16): x = r.uniform(-5.6, 5.6); y = r.choice((-2.4, 1.0, 4.2)) + r.uniform(-.6, .6); z = 8.4 if abs(x) > 4.4 else 4.0; b.lathe([(0, 0), (.24, 0), (.14, -.9), (0, -r.uniform(1.2, 2.2))][::-1], 'gem:ice', x, 1.0, z - (.2 if abs(x) > 4.4 else 0), 7)

@prop(view=(-34, 10))
def Heat_Cannon(b): weather_cannon(b, 'paint:hotred', 'paint:ink', 'paint:snow', 'metal:copper', 'neon:orange', False)
@prop(view=(-34, 10))
def Ice_Cannon(b): weather_cannon(b, 'paint:snow', 'paint:navy', 'paint:sky', 'metal:chrome', 'neon:cyan', True)

@prop(view=(-14, 4))
def Weather_Dial(b):
    """gold wall machine: turn the hand to HOT or COLD"""
    b.box(0, 0, 0, 7.4, .7, 7.4, 'metal:gold', .14); b.box(0, -.3, .35, 6.7, .3, 6.7, 'metal:brass', .1); [(b.ball(s * 3.1, -.5, 3.7 + t * 3.1, .26, .2, .26, 'metal:chrome', 14, 8)) for s in (-1, 1) for t in (-1, 1)]
    with b.at(0, -.45, 3.7, rx=90):
        b.lathe([(0, 0), (2.7, 0), (2.75, .1), (2.75, .3), (2.5, .35), (2.45, .15), (0, .15)], 'metal:gold', n=60); b.lathe([(0, .16), (2.4, .16), (2.4, .2), (0, .2)], 'metal:brass', n=60)
        for i in range(25):
            a = math.radians(-120 + i * 10) if False else math.radians(210 - i * 10); m = 'neon:red' if i < 12 else 'neon:cyan' if i > 12 else 'neon:green'; b.beam((2.86 * cs(a), 2.86 * sn(a), .12), (3.24 * cs(a), 3.24 * sn(a), .12), .2, .16, m, .03)
        b.lathe([(0, .2), (.75, .2), (.7, .55), (.3, .75), (0, .78)], 'metal:chrome', n=30); a = math.radians(200); b.beam((0, 0, .5), (2.2 * cs(a), 2.2 * sn(a), .5), .34, .26, 'paint:ink', .06); b.ball(2.15 * cs(a), 2.15 * sn(a), .5, .3, .3, .25, 'paint:hotred', 14, 9)
    b.text('HOT', -1.75, -.52, .55, .55, 'paint:hotred', .1, 'LuckiestGuy'); b.text('COLD', 1.7, -.52, .55, .55, 'paint:royal', .1, 'LuckiestGuy')

def container(b, x, y, z, col, rz=0, L=20., open_=False, name=None):
    """shipping container with ribs and doors"""
    W, H = 8.0, 8.6; m = 'paint:' + col
    with b.at(x, y, z, rz=rz):
        b.box(0, 0, .3, L - .5, W - .5, H - .6, m, .02)
        for s in (-1, 1): [b.box(-L / 2 + .9 + i * .8, s * (W / 2 - .24), .55, .42, .3, H - 1.2, m, .06) for i in range(int((L - 1.4) / .8))]
        [b.box(L / 2 - .24, -W / 2 + .9 + i * .8, .55, .3, .42, H - 1.2, m, .06) for i in range(8)]
        for sy in (-1, 1):
            for z0 in (0, H - .5): b.box(0, sy * (W / 2 - .2), z0, L, .4, .5, m, .05)
            for sx in (-1, 1): b.box(sx * (L / 2 - .22), sy * (W / 2 - .22), 0, .5, .5, H, m, .05); [b.box(sx * (L / 2 - .3), sy * (W / 2 - .3), q, .68, .68, .55, 'metal:steel', .06) for q in (-.02, H - .5)]
        for sx in (-1, 1): [b.box(sx * (L / 2 - .2), 0, q, .4, W, .5, m, .05) for q in (0, H - .5)]
        for s in (-1, 1): b.box(-L / 2 + .16, s * 1.88, .5, .2, 3.6, H - 1.0, m, .05); [(b.tube([(-L / 2 - .02, s * q, .4), (-L / 2 - .02, s * q, H - .4)], .11, 'metal:steel', 8), b.box(-L / 2 - .08, s * q, 3.4, .16, .8, .22, 'metal:steel', .04)) for q in (.8, 2.7)]
        if name: b.text(name, 0, -W / 2 - .02, H / 2 - .6, 1.5, 'paint:snow', .1, 'LuckiestGuy', L * .55)

@prop(view=(-34, 12))
def Container_Red(b): container(b, 0, 0, 0, 'crimson', name='KAIO LINE')
@prop(view=(-30, 14))
def Container_Stack(b):
    C = ['crimson', 'navy', 'dgreen', 'teal', 'orange', 'slate', 'wine', 'royal']; k = 0; r = random.Random(4)
    for row, n in ((0, 3), (1, 3), (2, 2), (3, 1)):
        for i in range(n):
            for d in range(2 if row < 2 else 1): container(b, r.uniform(-.25, .25) + (20.8 * d - 10.4 if row < 2 else (-5 if row == 2 else -3)), i * 8.5, row * 8.62, C[k % 8], 180 * (k % 2)); k += 1

def lattice(b, p, q, w, mat, n, t=.45):
    """square steel mast between two points"""
    p, q = (np.array(v, float) for v in (p, q)); d = (q - p) / np.linalg.norm(q - p); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); C = [(a * u + c * v) * w / 2 for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [b.beam(p + c, q + c, t, t, mat, .05) for c in C]
    for i in range(n):
        a, e = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
        for j in range(4): c0, c1 = C[j], C[(j + 1) % 4]; b.beam(a + (c0 if i % 2 else c1), e + (c1 if i % 2 else c0), t * .6, t * .6, mat, .03); b.beam(e + c0, e + c1, t * .6, t * .6, mat, .03)

@prop(view=(-32, 8))
def Harbor_Crane(b):
    """big port crane with a hanging container"""
    m, m2 = 'paint:royal', 'paint:sun'
    for sx in (-1, 1):
        for sy in (-1, 1): lattice(b, (sx * 13, sy * 11, 2.4), (sx * 11, sy * 9, 46), 2.4, m, 9, .5); b.box(sx * 13, sy * 11, 1.2, 5.6, 3.4, 1.5, m2, .15); [wheel(b, sx * 13 + q, sy * 11, .9, .9, 1.2, 'metal:iron', 'metal:dark', 'metal:iron', 5, 'metal:iron') if False else b.at and b.lathe([(0, 0), (.9, 0), (.9, 1.3), (0, 1.3)], 'metal:dark', sx * 13 + q, sy * 11, 0, 16) for q in (-1.7, 1.7)]
        lattice(b, (sx * 12, -10, 27), (sx * 12, 10, 27), 1.8, m, 5, .4)
    for sy in (-1, 1): lattice(b, (-12, sy * 10, 34), (12, sy * 10, 34), 1.8, m, 6, .4); b.box(0, sy * 9.4, 45.6, 27, 1.8, 2.0, m, .1)
    for sx in (-1, 1): lattice(b, (sx * 4, 26, 49), (sx * 4, -52, 49), 2.6, m, 18, .5)
    for y in (26, 9, -9, -30, -52): b.box(0, y, 47.6, 10.4, 1.4, 1.4, m, .1)
    lattice(b, (0, 4, 50), (0, 0, 70), 2.6, m, 5, .45); [b.tube([(sx * 1.0, 0, 70), (sx * 4, y, 50.4)], .16, 'metal:steel', 6) for sx in (-1, 1) for y in (-48, -26, 24)]
    b.box(0, 17, 50.2, 11, 9, 7, 'paint:snow', .15); b.box(0, 12.4, 52, 8, .2, 3.2, 'glass', .02); b.box(0, 17, 57.2, 11.6, 9.6, .5, 'paint:slate', .1)
    b.box(0, -34, 46.0, 9.4, 6, 1.6, m2, .15); b.box(5.4, -28.6, 41.8, 4.0, 4.4, 4.2, 'paint:snow', .15); b.box(5.4, -30.9, 42.6, 3.4, .2, 2.6, 'glass', .02)
    [b.tube([(sx * 3, -34 + sy * 2, 46), (sx * 8, -34 + sy * 3, 28.6)], .10, 'metal:dark', 6) for sx in (-1, 1) for sy in (-1, 1)]; b.box(0, -34, 27.6, 20, 7.6, 1.0, m2, .1); container(b, 0, -34, 18.9, 'crimson'); b.light(0, -20, 45, 2, 40, (1, .9, .7))

@prop(view=(-24, 6))
def Floodlight_Tower(b):
    b.box(0, 0, 0, 7, 7, 1.2, 'concrete' if False else 'paint:slate', .15); lattice(b, (0, 0, 1.2), (0, 0, 46), 3.0, 'metal:steel', 12, .4); b.box(0, 0, 46, 12, 3, .5, 'metal:steel', .06); [b.tube([(s * 1.9, 1.5, 1), (s * 1.9, 1.5, 46)], .1, 'metal:iron', 6) for s in ()]
    for i in range(4):
        for j in range(2):
            with b.at(-4.5 + i * 3, -.8, 48 + j * 3, rx=-18): b.box(0, 0, 0, 2.6, 1.2, 2.5, 'metal:dark', .12); b.box(0, -.62, .25, 2.2, .12, 2.0, 'neon:white', .04)
    b.beam((-5.8, .4, 46.3), (-5.8, .4, 53.4), .4, .4, 'metal:steel'); b.beam((5.8, .4, 46.3), (5.8, .4, 53.4), .4, .4, 'metal:steel'); [b.box(0, .4, z, 12.4, .4, .4, 'metal:steel', .05) for z in (47.8, 50.8, 53.4)]; [b.beam((x, .4, z), (x, -.9, z), .3, .3, 'metal:steel') for x in (-4.5, -1.5, 1.5, 4.5) for z in (49.2, 52.2)]; [b.box(x, .4, 46.3, .3, .3, 7.2, 'metal:steel', .04) for x in (-1.5, 1.5)]; b.light(0, -6, 48, 4, 60, (1, .97, .9))

@building(view=(-12, 5))
def Subway_Station(b):
    """ticket hall: gates, yellow line, train sign that counts the minutes. Open at the front for the camera"""
    W, D, H = 34, 44, 13; b.box(0, 0, -.5, W + 1.6, D, .5, 'tile_white' if False else 'pavement', .02); [b.box(s * (W / 2 + .4), 0, 0, .8, D, H, 'plaster_white', .02) for s in (-1, 1)]; [b.box(s * (W / 2 - .06), 0, 0, .16, D, 4.2, 'paint:dgreen', .02) for s in (-1, 1)]; [b.box(s * (W / 2 - .14), 0, 4.2, .3, D, .3, 'paint:snow', .03) for s in (-1, 1)]
    b.box(-11.5, D / 2 - .4, 0, 12.6, .8, H, 'plaster_white', .02); b.box(11.5, D / 2 - .4, 0, 12.6, .8, H, 'plaster_white', .02); b.box(0, D / 2 - .4, 9.6, 10.6, .8, H - 9.6, 'plaster_white', .02); b.box(0, 0, H, W + 1.6, D, .6, 'plaster_grey', .02)
    for s in (-1, 1): b.box(s * 2.65, D / 2 - .5, 0, 5.1, .3, 9.5, 'paint:ink', .04); b.box(s * 5.2, D / 2 - .9, 0, .5, .5, 9.9, 'metal:steel', .05); [b.box(s * 9.4, y, 0, 2.2, 2.2, H, 'plaster_grey', .12) for y in (-8, 12)]; [b.box(s * 9.4, y, 0, 2.7, 2.7, 1.0, 'paint:dgreen', .1) for y in (-8, 12)]
    b.box(0, D / 2 - .9, 9.6, 10.9, .5, .5, 'metal:steel', .05); b.box(0, D / 2 - .72, 0, .12, .1, 9.4, 'metal:chrome', .02)
    b.box(0, -1.5, .0, 1.5, D - 6, .05, 'paint:sun', .01); [b.box(q, -D / 2 + 4 + i * 1.5, .04, .22, .9, .06, 'paint:amber', .03) for i in range(int((D - 8) / 1.5)) for q in (-.45, 0, .45)]
    for x in (-9.0, -5.6, -2.2, 2.2, 5.6, 9.0): b.box(x, 6, 0, 1.0, 5.4, 3.8, 'metal:steel', .14); b.box(x, 6, 3.8, 1.1, 5.5, .22, 'paint:ink', .06); b.box(x, 3.6, 4.02, .6, .8, .1, 'neon:green' if abs(x) > 3 else 'neon:cyan', .02)
    for x in (-7.3, -3.9, 3.9, 7.3): [b.box(x + s * .62, 6.6, 1.0, 1.0, .14, 2.2, 'glass', .02) for s in (-1, 1)]
    b.box(0, -12, 9.0, 16, .9, 3.2, 'paint:ink', .1); b.text('4 MIN', 0, -12.48, 9.55, 2.1, 'neon:yellow', .08, 'PressStart2P' if False else 'LuckiestGuy', 12); [b.tube([(s * 6, -12, 12.2), (s * 6, -12, H)], .14, 'metal:steel', 8) for s in (-1, 1)]
    b.box(0, -D / 2 + .1, H - .1, W + 1.6, .7, 3.4, 'paint:dgreen', .12); b.box(0, -D / 2 - .3, H + .1, W + .6, .12, .25, 'paint:snow', .03); b.box(0, -D / 2 - .3, H + 2.9, W + .6, .12, .25, 'paint:snow', .03); b.text('CENTRAL STATION', 0, -D / 2 - .28, H + .75, 1.7, 'paint:snow', .12, 'LuckiestGuy', 22)
    b.tube([(11.6, -11.95, 12.0), (11.6, -11.95, H + .1)], .12, 'metal:steel', 8)
    with b.at(11.6, -11.8, 10.7, rx=90): b.lathe([(0, 0), (1.5, 0), (1.5, .3), (1.32, .36), (1.3, .3), (0, .3)], 'metal:dark', n=36); b.lathe([(0, .31), (1.28, .31)][::-1], 'paint:snow', n=36); b.beam((0, 0, .36), (0, 1.0, .36), .1, .06, 'paint:ink', .01); b.beam((0, 0, .38), (-.7, .3, .38), .12, .06, 'paint:ink', .01)
    for s in (-1, 1):
        for y in (-15, -4, 8): b.box(s * 11.5, y, H - .35, 1.0, 7, .35, 'metal:chrome', .05); b.box(s * 11.5, y, H - .5, .7, 6.6, .18, 'neon:white', .04)
    b.light(0, -8, 11.5, 2.4, 34, (.95, 1, .97)); b.light(0, 10, 11.5, 2.0, 30, (.95, 1, .97))
    for i, c in enumerate(('hotred', 'royal')):
        with b.at(-W / 2 + 1.7, -14 + i * 4.6, 0, rz=90): b.box(0, 0, 0, 4.0, 2.8, 8.2, 'paint:' + c, .14); b.box(-.4, -1.42, 3.2, 2.9, .1, 4.4, 'glow', .03); [b.lathe([(0, 0), (.22, 0), (.24, .7), (.1, .95), (0, .95)], 'paint:' + ('sun', 'crimson', 'teal', 'lime', 'orange')[(k + j) % 5], -1.45 + k * .52, -1.56, 3.45 + j * 1.4, 12) for k in range(5) for j in range(3)]; b.box(0, -1.45, .8, 2.6, .12, 1.1, 'paint:ink', .06)
    for i in range(2):
        with b.at(W / 2 - 1.0, -15 + i * 5.2, 0, rz=-90): b.box(0, 0, 0, 3.8, 1.8, 7.6, 'metal:steel', .12); b.box(0, -.92, 4.2, 2.8, .1, 2.0, 'neon:blue', .03); b.box(0, -.95, 2.6, 2.6, .12, .8, 'paint:ink', .04); b.box(0, -.9, 6.6, 3.4, .14, .7, 'paint:dgreen', .04); b.text('TICKETS', 0, -.98, 6.72, .42, 'paint:snow', .05, 'LuckiestGuy')
    for s in (-1, 1): b.box(s * 13.6, 16.5, 1.7, 2.0, 7, .3, 'wood_honey', .08); [b.box(s * 13.6, 16.5 + q, 0, 1.6, .4, 1.7, 'metal:dark', .05) for q in (-2.6, 2.6)]

@prop(view=(-52, 9))
def Motorbike(b):
    """black and red bike, front to -y"""
    bk_, red, ch = 'paint:ink', 'paint:hotred', 'metal:chrome'
    for y in (-3.5, 3.3): wheel(b, 0, y, 1.55, 1.55, .62 if y < 0 else .8, red, bk_, ch, 14, ch); b.at and None
    for s in (-1, 1):
        b.tube([(s * .52, -3.5, 1.55), (s * .52, -2.35, 4.2)], .15, ch, 12); b.tube([(s * .5, 3.3, 1.5), (s * .5, 1.0, 1.75), (s * .5, .4, 2.4)], .16, 'metal:dark', 10); b.tube([(s * .55, 2.7, 1.9), (s * .55, 1.9, 3.7)], .2, ch, 12); [b.lathe([(.2, 0), (.3, .06), (.2, .12)], red, s * .55, 2.6 - .1 * k * 2, 2.05 + .2 * k * 1.12, 12) for k in range(6)]
        b.tube([(s * .5, -.9, 1.5), (s * .75, .2, 1.0), (s * .85, 1.6, 1.05), (s * .9, 3.8, 1.5)], [.13, .15, .2, .24], ch, 12); b.tube([(s * .1, -2.3, 4.35), (s * 1.0, -2.2, 4.7), (s * 1.55, -1.75, 4.65)], .09, ch, 10); b.tube([(s * 1.15, -2.08, 4.68), (s * 1.75, -1.62, 4.63)], .15, bk_, 12); b.tube([(s * .9, -2.2, 4.7), (s * 1.15, -2.3, 5.3)], .05, ch, 8); b.ball(s * 1.2, -2.32, 5.45, .32, .1, .22, bk_, 14, 9)
        b.box(s * .95, .5, 1.3, .7, .3, .16, 'metal:steel', .05)
    b.tube([(0, -2.3, 4.1), (0, -1.0, 3.5), (0, .8, 3.2), (0, 2.4, 3.6)], .17, red, 10); b.tube([(0, -2.2, 3.7), (0, -1.1, 1.6), (0, .7, 1.3), (0, .9, 3.1)], .15, red, 10)
    b.ball(0, -.85, 3.95, .72, 1.35, .62, bk_, 26, 16); b.ball(0, -.85, 3.98, .735, .8, .3, red, 24, 12); b.lathe([(0, 0), (.2, 0), (.2, .08), (0, .1)], ch, 0, -1.1, 4.55, 16)
    b.box(0, 1.15, 3.55, 1.0, 2.6, .45, bk_, .2); b.box(0, 2.6, 3.72, .85, 1.3, .42, bk_, .18); b.box(0, 3.5, 3.75, .6, .9, .2, bk_, .08); b.box(0, 3.98, 3.7, .5, .12, .3, 'neon:red', .04)
    b.box(0, -.1, 1.5, 1.05, 1.7, 1.2, 'metal:steel', .16); [b.box(0, -.35, 2.3 + i * .16, 1.2, 1.0, .08, 'metal:dark', .02) for i in range(6)]
    for s in (-1, 1):
        with b.at(s * .52, .2, 1.95, ry=90 * s): b.lathe([(0, 0), (.5, 0), (.5, .12), (.38, .2), (0, .2)], ch, n=24)
    with b.at(0, -2.75, 4.05, rx=90): b.lathe([(0, -.45), (.35, -.4), (.55, 0), (.6, .22), (.5, .26), (0, .26)], bk_, n=28); b.lathe([(0, .3), (.48, .3), (.5, .22)][::-1], 'neon:white', n=28)
    for y, a0, a1, w in ((-3.5, 50, 150, .8), (3.3, 40, 130, .95)): b.sheet(lambda u, v, y=y, a0=a0, a1=a1, w=w: ((v - .5) * w, y - 1.78 * cs(math.radians(a0 + (a1 - a0) * u)), 1.55 + 1.78 * sn(math.radians(a0 + (a1 - a0) * u)) - .5 * (v - .5) ** 2), 16, 4, bk_, t=.06)
    b.tube([(.5, .6, 1.2), (1.1, 1.0, .06)], .08, 'metal:iron', 8); b.light(0, -4.6, 4.0, 1.4, 16, (1, .97, .85))

@prop(view=(-22, 10))
def Tomato_Plant(b):
    b.lathe([(0, 0), (1.05, 0), (1.4, 1.9), (1.62, 1.9), (1.66, 2.5), (1.4, 2.5), (1.34, 2.1), (0, 2.1)], 'roof:clay:2' if False else 'paint:tomato', n=32); b.lathe([(1.36, 2.2), (0, 2.28)], 'dirt', n=24); r = random.Random(5)
    b.tube([(0, 0, 2.1), (.12, .05, 4.2), (-.1, 0, 6.2), (.1, 0, 7.8)], [.16, .13, .10, .05], 'paint:dgreen', 8); b.tube([(.35, .2, 2), (.35, .2, 8)], .07, 'wood_oak', 6)
    for i in range(13):
        a = i * 2.4; z = 3.0 + i * .37; L = 1.9 - .07 * i; e = (L * cs(a), L * sn(a), z + .45); b.tube([(0, 0, z), (e[0] * .5, e[1] * .5, z + .5), e], [.07, .055, .03], 'paint:dgreen', 6)
        for k in range(5):
            t = .45 + .14 * k; q = a + (.7 if k % 2 else -.7) * (k < 4); l = .95 - .05 * k; p0 = (e[0] * t, e[1] * t, z + .5 * t + .1); dx, dy = cs(q), sn(q); b.sheet(lambda u, v, p0=p0, dx=dx, dy=dy, l=l: (p0[0] + dx * l * u - dy * (v - .5) * .62 * math.sin(pi * min(1, .08 + u * .92)) , p0[1] + dy * l * u + dx * (v - .5) * .62 * math.sin(pi * min(1, .08 + u * .92)), p0[2] + .16 * math.sin(pi * u) - .30 * u * u - .25 * abs(v - .5)), 6, 4, 'paint:' + ('green', 'dgreen')[(i + k) % 2], t=.03)
        if i % 13 in (0, 1, 3, 4, 6, 7, 9, 10, 12): x, y, zz = e[0] * .8, e[1] * .8, z - .28; b.tube([(e[0] * .72, e[1] * .72, z + .42), (x, y, zz + .4)], .035, 'paint:dgreen', 5); b.ball(x, y, zz, .43, .43, .38, 'paint:hotred' if i % 4 else 'paint:orange', 18, 12); [b.beam((x, y, zz + .36), (x + .26 * cs(j * 1.257), y + .26 * sn(j * 1.257), zz + .33), .08, .03, 'paint:dgreen', .01) for j in range(5)]

@prop(view=(-12, 4))
def Rule_Sign_Eyes(b):
    """town rule sign: do not look them in the eye"""
    [b.box(s * 4.2, .3, 0, .6, .6, 16.4, 'metal:steel', .08) for s in (-1, 1)]; b.box(0, 0, 4.2, 11, .4, 12, 'paint:snow', .12); b.box(0, -.06, 4.5, 10.4, .36, 11.4, 'paint:sky', .06) if False else None; b.box(0, -.12, 4.2, 11, .3, 1.0, 'paint:royal', .05)
    for i, t in enumerate(("DON'T LOOK", 'THEM IN', 'THE EYE')): b.text(t, 0, -.22, 14.3 - i * 1.45, 1.05, 'paint:navy', .1, 'LuckiestGuy', 9.4 if i == 0 else None)
    with b.at(0, -.2, 8.2, rx=90):
        P = [(2.0 * cs(a), 1.12 * sn(a) * (1 - .25 * abs(cs(a)) ** 3)) for a in np.linspace(0, 2 * pi, 40, endpoint=False)]; b.sheet(lambda u, v: (2.05 * v * cs(2 * pi * u), 1.15 * v * sn(2 * pi * u) * (1 - .3 * abs(cs(2 * pi * u)) ** 3), .06), 40, 3, 'paint:navy', t=.03); b.sheet(lambda u, v: (1.8 * v * cs(2 * pi * u), .92 * v * sn(2 * pi * u) * (1 - .3 * abs(cs(2 * pi * u)) ** 3), .11), 40, 3, 'paint:snow', t=.03)
        b.lathe([(0, .12), (.82, .12), (.82, .16), (0, .17)], 'paint:royal', n=30); b.lathe([(0, .16), (.42, .16), (.42, .2), (0, .21)], 'paint:ink', n=24); b.ball(.25, .28, .22, .14, .14, .04, 'paint:snow', 12, 6)
        b.lathe([(2.35, .1), (2.85, .1), (2.85, .28), (2.35, .28), (2.35, .1)], 'paint:hotred', n=56); b.beam((-1.75, 1.75, .27), (1.75, -1.75, .27), .5, .16, 'paint:hotred', .03)
