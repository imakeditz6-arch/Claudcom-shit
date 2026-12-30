"""A whole ancient desert town: big wall with gate, avenue, pyramid temple, arena, marble temple, market and homes.
~/.rbx/py scripts/make.py examples/ancient_town.py Ancient_Town --quick     two small pictures
~/.rbx/py scripts/make.py examples/ancient_town.py Ancient_Town --out=DIR   all pictures + all Roblox files"""
from rbx import *
import math, random
from kingdoms import mudhouse
from ancient_world import amphora, palm

def stall(b, col, goods):
    """market stall with a cloth roof"""
    W, D = 9.0, 5.0
    for sx in (-1, 1):
        for sy, h in ((-1, 7.0), (1, 8.4)): b.box(sx * (W / 2 - .3), sy * (D / 2 - .3), 0, .34, .34, h, 'wood_oak', .06)
    b.box(0, -.7, 2.5, W - .2, 3.2, .3, 'planks_oak', .05); b.box(0, -2.2, .2, W - .8, .2, 2.3, 'planks_oak', .04); b.box(0, 1.9, 0, W - .8, 1.0, 1.7, 'planks_oak', .05)
    for i in range(6): b.sheet(lambda u, v, i=i: (-W / 2 - .5 + (W + 1) * (i + u) / 6, -D / 2 - 1.2 + (D + 1.8) * v, 6.7 + 1.9 * v - .5 * math.sin(math.pi * v) - .10 * math.sin(math.pi * u)), 4, 8, 'cloth:' + (col if i % 2 else 'cream'), t=.07)
    r = random.Random(len(goods) * 7 + len(col))
    if goods == 'jars': [amphora(b, -3.4 + i * 1.35, -.7 + (i % 2) * .7, 2.8, .95, i) for i in range(6)]; [amphora(b, x, 1.9, 1.7, 1.1, k) for k, x in enumerate((-2.6, 0, 2.4))]
    elif goods == 'cloth':
        for i in range(7): c = ('crimson', 'teal', 'amber', 'purple', 'green', 'orange', 'navy')[i]; b.tube([(-3.5 + i * 1.16, -1.9, 3.15 + .06 * (i % 2)), (-3.5 + i * 1.16, .6, 3.15 + .06 * (i % 2))], .40, 'cloth:' + c, 16)
        [b.box(-2.6 + i * 1.7, 1.9, 1.7, 1.3, .9, .5 + .3 * (i % 3), 'cloth:' + c, .12) for i, c in enumerate(('teal', 'crimson', 'amber', 'purple'))]
    else:
        for i in range(4):
            x = -3.2 + i * 2.13; b.box(x, -.8, 2.8, 1.85, 2.4, .55, 'planks_oak', .05); m = ('paint:tomato', 'paint:orange', 'paint:green', 'paint:sand')[i]
            for j in range(16): b.ball(x - .62 + (j % 4) * .41 + r.uniform(-.05, .05), -1.7 + (j // 4) * .58 + r.uniform(-.05, .05), 3.38 + r.uniform(0, .14), .27, .27, .25 if i < 3 else .18, m, 10, 8)
        [amphora(b, x, 1.9, 1.7, 1.0, k) for k, x in enumerate((-2.6, 2.6))]

@building(view=(-28, 14))
def Market_Fruit(b): stall(b, 'crimson', 'fruit')
@building(view=(-28, 14))
def Market_Jars(b): stall(b, 'teal', 'jars')
@building(view=(-28, 14))
def Market_Cloth(b): stall(b, 'amber', 'cloth')
@building(view=(-28, 14))
def Rich_House(b):
    """big clay house with a roof garden"""
    mudhouse(b, 27, 20, 11.5, True, 7, 'purple'); [amphora(b, x, -12.2, 0, 1.7, i) for i, x in enumerate((6, 8, 10.4))]
    with b.at(-9.5, 5, 11.4): palm(b, 0, 0, 0, 6.5, 5, 9, 3.4)
@building(view=(-28, 14))
def Bread_House(b):
    """bakery with a dome oven on the side"""
    mudhouse(b, 19, 15, 10, False, 9, 'orange'); b.lathe([(4.0, 0), (4.0, 1.6), (3.7, 3.4), (2.6, 5.0), (1.1, 5.7), (0, 5.8)], 'plaster_sand', 13.0, 0, 0, 30); b.box(13.0, -3.75, 1.5, 2.3, .7, 1.9, 'paint:ink', .3); b.ball(13.0, -3.9, 1.9, .7, .25, .35, 'neon:orange', 12, 8); b.lathe([(.8, 0), (.7, 2.6), (.9, 2.7), (.9, 3.0), (.5, 3.0)], 'plaster_sand', 13.0, 1.0, 5.2, 16); b.light(13, -5.4, 2.4, 1.4, 14, (1, .55, .2))

@battle(kind='desert', empty=True, size=(330, 300), seed=11)
def Ancient_Town(M):
    X, Y = 194, 170; r = M.r; up = lambda i: -.04 * (i % 2)
    d = lambda x, y: np.maximum(np.maximum(np.abs(x) - 236, np.abs(y) - 212), 0); n1, n2 = noise2(5), noise2(8, 5, .012)
    M.hill = lambda x, y: smooth(d(x, y) / 90) * (20 + 8 * n1(x, y)) + smooth(d(x, y) / 20) * (1.2 + n2(x, y))
    # streets and squares
    st = 'ashlar_sand'; M.road([(0, -Y - 60), (0, -72)], 20, 0, False, st); [(M.road([(s * 42, -30), (s * 170, -30)], 15, 0, False, st), M.road([(s * 9, -98), (s * 168, -98)], 11, 0, False, st), M.road([(s * 112, -98), (s * 112, 40)], 11, 0, False, st)) for s in (-1, 1)]; M.close(3)
    M.plazas.append((Point(0, -30).buffer(43), st, .3, st))
    # the wall: gate in the south, towers, one broken part
    M.put('Ancient_Gate', 0, -Y, 0); [M.put('Ancient_Wall', s * (63 + i * 47.6), -Y, 0, up(i)) for s in (-1, 1) for i in range(3)]; [M.put('Ancient_Wall_Tower', s * X, t * Y, 0) for s in (-1, 1) for t in (-1, 0, 1)]
    for s in (-1, 1):
        for t in (-1, 1): [M.put('Ancient_Wall_Broken' if (s, t, i) == (-1, 1, 1) else 'Ancient_Wall', s * X, t * (38 + i * 46.6), 90 * s, up(i)) for i in range(3)]
    [M.put('Ancient_Wall', -157 + i * 44.8, Y, 180, up(i)) for i in range(8)]; [M.put('Ancient_Wall_Stairs', s * 120, -Y + 14, 0) for s in (-1, 1)]
    # avenue: arch, obelisk, lions, temple
    M.put('Victory_Arch', 0, -112, 0, .12); M.put('Ancient_Obelisk', 0, -30, 0, .3); M.put('Pyramid_Temple', 0, 100, 0); [M.put('Guardian_Lion', s * 22, 6, 0, .3) for s in (-1, 1)]
    M.put('Greek_Temple', -134, 108, 0); M.put('Rose_Arena', 134, 106, 0); M.put('Giant_Stone_Head', -73, 24, 40, 0, .9); [M.put('Aqueduct', x, 47, 0, up(i)) for i, x in enumerate((168, 121))]; M.put('Old_Columns', 74, 24, -30, 0, .8); M.put('Oasis', -74, 118, 0, .05, .8) if False else None
    # market on the big square
    S_ = ['Market_Fruit', 'Market_Jars', 'Market_Cloth']
    for i, a in enumerate((32, 50, 130, 148, 212, 230, 310, 328)): t = math.radians(a); M.put(S_[i % 3], 33 * math.cos(t), -30 + 33 * math.sin(t), a - 90, .3)      # fronts look to the middle
    M.put('Village_Well', 62, -30 + 14, 10); M.put('Village_Well', -120, -110 - 24, 0); M.put('Hay_Cart', -30, -126, 60); M.put('Supply_Pile', 28, -134, -20); M.put('Supply_Pile', 60, -48, 15)
    # homes
    A_, B_, C_, D_ = 'Desert_House', 'Desert_House_Tall', 'Rich_House', 'Bread_House'
    for s in (-1, 1):
        f = s; M.row('S', -20, s * 54 + (0 if s > 0 else 0), [B_, A_] if s > 0 else [A_, B_], 3.4, flip=s); M.row('S', -20, s * 122, [C_, B_] if s > 0 else [B_, C_], 3.4, flip=s)
        M.row('N', -40, s * 50, [A_, B_, A_] if s > 0 else [B_, A_, A_], 2.6, flip=s); M.row('N', -40, s * 121, [B_, A_] if s > 0 else [D_, B_], 3.4, flip=s)
        M.row('S', -90, s * 26, [D_, B_, A_] if s > 0 else [C_, A_, B_], 3.0, flip=s); M.row('S', -90, s * 122, [A_, B_] if s > 0 else [A_, A_], 5, flip=s)
        M.row('N', -106, s * 30, [B_, A_, B_] if s > 0 else [A_, B_, A_], 3.2, flip=s); M.row('N', -106, s * 114, [C_, A_] if s > 0 else [B_, D_], 3.4, flip=s)
    # green along the avenue and in the yards
    [M.put('Palm_Tree' if k % 2 else 'Palm_Tree_B', s * 14.5, y, 70 * k, .0, .95) for s in (-1, 1) for k, y in enumerate((-146, -132, -84, -76))]
    M.scatter(['Palm_Tree', 'Palm_Tree_B'], 44, rbox(-172, -148, 172, 152), 4.2, 60, (.75, 1.15))
    # the desert outside
    M.put('Oasis', 92, -236, 20, .05); M.put('Oasis', -150, -244, 160, .05, .9); M.put('Desert_Ruins', -70, -226, 20, 0, 1); M.put('Desert_House', 150, -230, -20); M.put('Great_Pyramid', -262, 236, 0, -1, .95, False); M.put('Great_Pyramid', -204, 272, 0, -1, .5, False)
    big = [(268, 214, 'Canyon_Mesa', 1.0), (296, 40, 'Sand_Dunes', .9), (300, -170, 'Canyon_Mesa', .8), (-300, 30, 'Sand_Dunes', .9), (-300, -160, 'Sand_Dunes', 1.0), (60, 282, 'Canyon_Mesa', .9), (-80, 300, 'Sand_Dunes', .8)]; [M.put(n, x, y, math.degrees(math.atan2(-x, y)), -2, k, False) for x, y, n, k in big]
    far = [Point(x, y).buffer(70 * k) for x, y, n, k in big] + [Point(-262, 236).buffer(66), Point(-204, 272).buffer(34)]
    M.scatter(['Palm_Tree', 'Cactus', 'Cactus', 'Desert_Rocks'], 90, rbox(-310, -290, 310, 290).difference(rbox(-216, -200, 216, 196)), 5, 40, (.8, 1.3), extra=far + [rbox(-48, -300, 48, -196)])
    M.spawn = (0, -205, 4)
    shot(M, 'Town_From_Above', 7, (-190, -330, 190), (-120, -310, 160), (0, 0, 8), (0, 10, 12), 30)
    shot(M, 'Gate', 5, (26, -262, 8), (12, -238, 7), (0, -150, 26), (0, -120, 24), 26)
    shot(M, 'Avenue', 6, (-5, -146, 8), (-3, -92, 9), (0, 40, 24), (0, 60, 28), 28)
    shot(M, 'Market', 5, (6, -62, 8), (0, -58, 7.4), (-24, -6, 7), (-20, 0, 9), 24)
    shot(M, 'Temple', 5, (-13, -18, 7), (-10, -12, 10), (4, 80, 26), (4, 90, 30), 24)
    shot(M, 'Streets', 5, (40, -98, 6), (70, -98, 6), (150, -96, 8), (170, -96, 9), 28)
    shot(M, 'Arena', 5, (70, 40, 46), (84, 44, 40), (134, 106, 8), (134, 106, 6), 28)
