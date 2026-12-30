"""war_camp.py: tents, wooden walls, siege machines, ruins, cottages, mountains and the things soldiers carry.
Pieces with a team colour are called with the colour behind the name: 'War_Tent:crimson', 'War_Banner:navy' (cloth: colours of references/materials.md)"""
from ancient_world import *
_E = A([0, 0, 0])
def tex_noise(x, y, s=0): return (np.sin(x * 1.7 + s) * np.cos(y * 1.3 - s * 2) + .5 * np.sin(x * 3.1 - y * 2.3 + s * 3) + .25 * np.sin(x * 6.3 + y * 5.1 + s)) / 1.75
# ---------------------------------------------------------------- small helpers
def fire_(b, x, y, z, k=1.0, n=7):
    """flames made of many bent tongues. In Roblox a real Fire effect is put here as well"""
    r = b.r
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-.3, .3); q = (.30 if i else 0) * k; h = (r.uniform(.75, 1.15) if i else 1.7) * k; w = (.19 if i else .27) * k; s = r.uniform(-1, 1); P = [(x + (q + .12 * k * math.sin(3.2 * t + s)) * math.cos(a) * (1 - .5 * t), y + (q + .12 * k * math.sin(2.6 * t - s)) * math.sin(a) * (1 - .5 * t), z + h * t) for t in np.linspace(0, 1, 7)]
        b.tube(P, [w * v for v in (.55, .95, 1.0, .80, .52, .25, .02)], 'neon:orange' if i % 2 or not i else 'neon:yellow', 7)
    b.lathe([(0, 0), (.24 * k, .10 * k), (.22 * k, .5 * k), (.08 * k, .95 * k), (0, 1.05 * k)], 'neon:yellow', x, y - .1 * k, z, 9); b.light(x, y, z + 1.2 * k, 1.6 * k, 16 * k ** .5, (1, .58, .26))
def pole(b, x, y, z, h, r=.14, mat='wood_oak', tip='metal:gold'): b.tube([(x, y, z), (x, y, z + h)], [r, r * .8], mat, 10); tip and b.lathe([(0, 0), (r * 1.5, .05), (r * 1.7, .22), (r * .9, .42), (r * .5, .7), (0, 1.0)], tip, x, y, z + h - .05, 10)
def rope(b, p, q, sag=.3, r=.045): b.tube(cords(p, q, sag, 7), r, 'cloth:tan', 5)
def peg(b, x, y): b.beam((x, y, -.2), (x * 1.02, y * 1.02, .7), .14, .14, 'wood_walnut', .03)
def stake(b, p, q, r=.24, mat='wood_oak'): p, q = A(p, float), A(q, float); d = unit(q - p); b.tube([p, q - d * r * 3.4], [r * 1.05, r], mat, 8, cap=True); b.tube([q - d * r * 3.4, q], [r, .01], 'wood_honey', 8)
def emblem(b, x, y, z, k, kind, mat='metal:gold'):
    """sign on a banner, front looks to -y"""
    with b.at(x, y, z, k=k):
        if kind == 'star': star_(b, 0, 0, 0, .8, mat, .10)
        elif kind == 'crown': b.soft([(-.7, -.45), (.7, -.45), (.85, .5), (.42, .05), (0, .75), (-.42, .05), (-.85, .5)], .12, mat, .04); [b.ball(q, -.06, w, .11, .11, .11, mat, 8, 6) for q, w in ((-.85, .55), (0, .82), (.85, .55))]
        elif kind == 'sword': b.soft([(-.10, -.55), (.10, -.55), (.10, .75), (0, 1.0), (-.10, .75)], .12, mat, .03); b.soft([(-.45, -.62), (.45, -.62), (.45, -.48), (-.45, -.48)], .16, mat, .03); b.box(0, 0, -1.0, .12, .12, .4, mat, .03); b.ball(0, 0, -1.05, .13, .13, .13, mat, 8, 6)
        elif kind == 'lion': b.soft([(-.55, -.6), (.55, -.6), (.75, .1), (.45, .65), (0, .80), (-.45, .65), (-.75, .1)], .10, mat, .05); [b.soft([(s * .15, .05), (s * .42, .18), (s * .36, .32), (s * .14, .24)], .16, 'paint:ink', .02) for s in (-1, 1)]; b.soft([(-.16, -.12), (.16, -.12), (0, -.32)], .16, 'paint:ink', .02)
        else: b.soft([(.62 * math.cos(a), .62 * math.sin(a)) for a in np.linspace(0, 6.28, 25)[:-1]], .10, mat, .06)
EMB = dict(navy='lion', royal='lion', blue='lion', crimson='sword', red='sword', wine='sword', dgreen='star', green='star', purple='crown', gold='crown', ink='sword')
def hang(b, w, h, col, trim='amber', wind=.35, cut=.9, seed=0, emb=None):
    """long cloth that hangs from z = 0 down, waves a little; front looks to -y"""
    f = lambda u, v: ((u - .5) * w * (1 - .02 * v), -wind * (v ** 1.4) * (.6 + .4 * math.sin(3.1 * v + 5 * u + seed)) - .10 * math.sin(9 * u + 2.5 * v + seed) * v, -v * (h - cut * abs(1 - 2 * abs(u - .5)) * (1 if cut > 0 else 0)) - (0 if cut > 0 else 0)); b.sheet(f, 14, 16, 'cloth:' + col, t=.05)
    for a, e in ((.05, .10), (.90, .95)): b.sheet(lambda u, v: tuple(A(f(a + (e - a) * u, v)) - (0, .045, 0)), 1, 16, 'cloth:' + trim, t=.03)
    m = f(.5, .42); emblem(b, 0, m[1] - .07, m[2], w * .30, emb or EMB.get(col, 'star'))
def arrow(b, x, y, z, rx, rz, L=2.4, col='white'):
    with b.at(x, y, z, rz, rx): b.tube([(0, 0, -.3), (0, 0, L)], .035, 'wood_honey', 5); [b.plate([(0, L - .55), (.14, L - .45), (.14, L - .05), (0, L - .12)], .02, 'cloth:' + col) for _ in (0,)]; b.M.append(b.M[-1] @ A(Mx.Rotation(math.radians(120), 4, 'Z'))); b.plate([(0, L - .55), (.14, L - .45), (.14, L - .05), (0, L - .12)], .02, 'cloth:' + col); b.M.pop()
# ---------------------------------------------------------------- tents and flags
@ready(view=(-32, 14))
def War_Tent(b, col='crimson'):
    """ridge tent for soldiers, 10 wide, 14 deep"""
    W, D, H = 5.0, 6.8, 7.4; c = 'cloth:' + col; e = 'cloth:cream'
    for s in (-1, 1):
        roof = lambda u, v, s=s: (s * (W * v ** .92 + .10), -D + 2 * D * u, H - (H - .75) * v - .42 * math.sin(math.pi * v) * (1 + .22 * math.cos(6.28 * u * 3)) - .16 * math.sin(math.pi * u) * (1 - v))
        b.sheet(roof, 24, 10, e, t=.08); [b.sheet(lambda u, v, a=a, w=w: tuple(A(roof(a + w * u, v)) + (s * .07, 0, .06)), 2, 10, c, t=.05) for a, w in ((.0, .07), (.30, .10), (.60, .10), (.93, .07))]
        b.sheet(lambda u, v, s=s: (s * (W + .10 + .35 * v), -D + 2 * D * u, .75 - .73 * v + .05 * math.sin(19 * u)), 20, 2, c, t=.06)
        b.sheet(lambda u, v, s=s: (s * (W + .13 + .02 * v), -D + 2 * D * u, .80 - (.34 + .16 * abs(math.sin(9 * math.pi * u))) * v), 60, 1, 'cloth:amber', t=.05)
        for y in (-D + .3, -D / 3, D / 3, D - .3): rope(b, (s * (W * .62), y, 3.1), (s * (W + 2.6), y * 1.05, .35), .12); peg(b, s * (W + 2.6), y * 1.05)
        # front flap, tied open
        b.sheet(lambda u, v, s=s: (s * (.16 + (W - .1) * u * v ** .92 + (1 - u) * (1.55 * math.sin(math.pi * min(1, v * 1.02)) * .55 + .30 * v)), -D + .05 - .55 * (1 - u) * math.sin(math.pi * v) - .10 * math.sin(7 * u + 3 * v), H - .1 - (H - .12) * v), 8, 12, e, t=.06)
    b.sheet(lambda u, v: ((2 * u - 1) * W * v ** .92, D - .05 + .15 * math.sin(math.pi * v) * math.sin(math.pi * u), H - .1 - (H - .1) * v), 12, 12, e, t=.06)
    for y in (-D - .1, D + .1): pole(b, 0, y, 0, H + .3, .17)
    b.tube([(0, -D, H - .05), (0, D, H - .05)], .13, 'wood_oak', 8); pennant(b, 0, -D - .1, H + .9, 2.2, 2.0, col)
    b.box(-2.6, 2.5, 0, 2.2, 6.0, .45, 'cloth:brown', .18); b.box(-2.6, 5.0, .45, 1.6, .9, .35, 'cloth:cream', .15); crate(b, 2.7, 4.2, 0, 1.6, 8); lamp = (0, -1.0, 5.2); hang_lamp(b, *lamp, .7, k=.8, e=1.4); b.box(0, 0, .01, 9.4, 13, .05, 'cloth:mud', .02)
@ready(view=(-24, 14))
def Command_Tent(b, col='crimson'):
    """big round tent of the commander, 22 wide, with table, map and chair inside"""
    R, H, T, n = 10.0, 7.6, 15.5, 16; c, e = 'cloth:' + col, 'cloth:cream'; gap = .5 * math.pi / n * 2.6; ph = lambda a: (math.sin(a), -math.cos(a))      # a = 0 is the door (front, -y)
    for i in range(n):
        a0, a1 = gap + (2 * math.pi - 2 * gap) * i / n, gap + (2 * math.pi - 2 * gap) * (i + 1) / n; m = c if i % 2 else e
        def side(u, v, a0=a0, a1=a1): a = a0 + (a1 - a0) * u; r = R - .16 * math.sin(math.pi * u) + .10 * v + .22 * v * v; return (r * ph(a)[0], r * ph(a)[1], H * (1 - v) + .02)
        b.sheet(side, 5, 6, m, t=.08)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m = c if i % 2 else e
        def top(u, v, a0=a0, a1=a1): a = a0 + (a1 - a0) * u; r = (R + .75) * v; return (r * ph(a)[0], r * ph(a)[1], T - (T - H) * v ** .72 - .20 * math.sin(math.pi * u) * v)
        b.sheet(top, 5, 9, m, t=.08); b.sheet(lambda u, v, a0=a0, a1=a1: (lambda a, q: ((R + .78 + .05 * v) * ph(a)[0], (R + .78 + .05 * v) * ph(a)[1], H + .02 - (.45 + .75 * math.sin(math.pi * u)) * v))(a0 + (a1 - a0) * u, 0), 8, 2, e if i % 2 else c, t=.06)
        b.tube([(r * ph(a0)[0], r * ph(a0)[1], T - (T - H) * v ** .72 + .06) for v in np.linspace(.03, 1, 8) for r in ((R + .75) * v,)], .07, 'cloth:amber', 5); q = ph(a0); b.ball((R + .85) * q[0], (R + .85) * q[1], H - .5, .16, .16, .22, 'metal:gold', 8, 6)
        if i % 2 == 0 and i: rope(b, ((R + .7) * q[0], (R + .7) * q[1], H), ((R + 4.6) * q[0], (R + 4.6) * q[1], .3), .3); peg(b, (R + 4.6) * q[0], (R + 4.6) * q[1])
    for s in (-1, 1):      # door cloth, tied to the side
        q = ph(s * gap); b.sheet(lambda u, v, s=s: (q[0] * R * .985 + s * (-1.15 * (1 - u) * (.30 + .70 * (abs(v - .55) * 1.8) ** 1.5)), q[1] * R - .25 - .20 * math.sin(6 * u), H * (1 - v)), 8, 12, c, t=.06); b.lathe([(.5, -.12), (.56, 0), (.5, .12)], 'cloth:amber', q[0] * R * .985 - s * .15, q[1] * R - .28, H * .45, 12); pole(b, q[0] * (R + .1) + s * .2, q[1] * (R + .5), 0, H + .6, .2)
        with b.at(s * 6.2, -11.4): pole(b, 0, 0, 0, 12.5, .16); b.tube([(-1.5, 0, 12.0), (1.5, 0, 12.0)], .09, 'metal:gold', 8); b.M.append(b.M[-1] @ A(Mx.Translation((0, -.12, 11.9)))); hang(b, 2.6, 7.0, col, seed=s); b.M.pop()
    pole(b, 0, 0, 0, T + 1.0, .3); flagpole(b, 0, 0, T + .4, 4.4, col, 3.6, 2.2)
    b.lathe([(0, .03), (R - .3, .03), (R - .3, 0)], 'cloth:mud', n=40); b.box(0, -2.2, .04, 4.4, 14.5, .05, 'cloth:' + col, .02); [b.box(s * 2.0, -2.2, .06, .3, 14.5, .05, 'cloth:amber', .01) for s in (-1, 1)]
    table(b, 0, 1.8, 0, 6.4, 3.6, 2.9, 'wood_walnut'); b.box(.2, 1.8, 2.92, 4.4, 2.6, .05, 'cloth:sand', .02, ); [b.box(x, y, 2.97, .26, .26, .45, 'paint:' + k, .05) for x, y, k in ((-1.2, 1.4, 'crimson'), (-.7, 2.3, 'crimson'), (.9, 1.2, 'navy'), (1.6, 2.4, 'navy'), (1.3, 1.8, 'navy'))]; b.tube([(-1.0, 1.7, 3.0), (-.1, 1.9, 3.0), (.9, 1.5, 3.0)], .04, 'paint:crimson', 5)
    with b.at(0, 5.6, 0): b.box(0, 0, 0, 3.0, 2.6, 1.5, 'wood_walnut', .1); b.box(0, 0, 1.5, 2.6, 2.2, .3, c, .12); b.box(0, 1.2, 1.4, 3.2, .4, 4.6, 'wood_walnut', .12); b.box(0, .95, 2.0, 2.4, .2, 3.4, c, .1); [b.box(s * 1.45, 0, 1.5, .35, 2.6, 1.2, 'wood_walnut', .1) for s in (-1, 1)]; [b.ball(s * 1.5, 1.2, 6.1, .28, .28, .28, 'metal:gold', 10, 8) for s in (-1, 1)]
    for x, y, h in ((-6.4, 4.4, 1.7), (-6.9, 2.3, 1.4), (6.6, 4.6, 1.8)): crate(b, x, y, 0, h, b.r.uniform(-12, 12))
    barrel(b, 7.2, 2.0); hang_lamp(b, 0, 0.2, 9.2, 1.6, k=1.4, e=2.2)
@ready(view=(-30, 8))
def War_Banner(b, col='crimson'):
    """tall flag in the ground, 13 high"""
    pole(b, 0, 0, -.4, 13.0, .16); b.tube([(-1.7, 0, 12.0), (1.7, 0, 12.0)], .09, 'metal:gold', 8); [b.ball(s * 1.75, 0, 12.0, .16, .16, .16, 'metal:gold', 8, 6) for s in (-1, 1)]
    with b.at(0, -.16, 11.9): hang(b, 3.0, 8.2, col)
    [rock(b, x, y, .08, .55, .5, .38, 'stone_dark', i + 2, 9, 6) for i, (x, y) in enumerate(((.5, .2), (-.5, .3), (.05, -.55)))]
@ready(view=(-30, 10))
def Wall_Banner(b, col='crimson'):
    """long cloth for a wall: hangs from z = 0 down, put it at the height of the top"""
    b.tube([(-2.3, -.3, 0), (2.3, -.3, 0)], .13, 'metal:gold', 8); [b.ball(s * 2.35, -.3, 0, .22, .22, .22, 'metal:gold', 10, 8) for s in (-1, 1)]; [b.tube([(s * 1.6, .2, .1), (s * 1.6, -.3, 0)], .09, 'metal:iron', 6) for s in (-1, 1)]
    with b.at(0, -.42, -.1): hang(b, 4.2, 12.5, col, wind=.15)
# ---------------------------------------------------------------- wooden war things
@ready(view=(-30, 14))
def Palisade(b):
    """wall of pointed logs, 16 long, 11 high"""
    r = b.r; x = -8 + .55
    while x < 8: h = r.uniform(9.8, 11.4); q = r.uniform(.50, .58); stake(b, (x, r.uniform(-.08, .08), -.4), (x + r.uniform(-.12, .12), r.uniform(-.1, .1), h), q, r.choice(['wood_oak', 'wood_walnut', 'wood_oak'])); x += 1.12
    for z in (3.0, 7.6): b.beam((-8, .62, z), (8, .62, z), .5, .55, 'wood_walnut', .08); [b.lathe([(.68, -.16), (.74, 0), (.68, .16)], 'cloth:tan', xx, 0, z, 10) for xx in (-6.3, -1.8, 2.7, 7.2)]
    for x in (-5, 4.6): b.beam((x, 4.0, 0), (x, .7, 7.2), .5, .5, 'wood_oak', .07); stake(b, (x, 4.2, 1.4), (x, 4.2, -.4), .25)
    b.box(0, 2.0, 4.4, 16, 2.4, .3, 'planks_oak', .04)
@ready(view=(-28, 12))
def Palisade_Gate(b, col='crimson'):
    """wooden camp gate with a lookout, 20 wide; the way through is 10 wide"""
    for s in (-1, 1):
        [stake(b, (s * x, y, -.4), (s * x, y, h), .55) for x, y, h in ((5.6, -1.6, 17.6), (9.2, -1.6, 17.6), (5.6, 2.4, 17.6), (9.2, 2.4, 17.6))]; [b.beam((s * 5.4, y, z), (s * 9.5, y, z), .45, .5, 'wood_walnut', .06) for y in (-1.6, 2.4) for z in (4.0, 11.3)]; [b.beam((s * x, -1.8, z), (s * x, 2.7, z), .45, .5, 'wood_walnut', .06) for x in (5.6, 9.2) for z in (4.0, 11.3)]; b.beam((s * 5.6, -1.7, .5), (s * 9.2, -1.7, 10.8), .35, .35, 'wood_oak', .05); b.beam((s * 9.2, -1.7, .5), (s * 5.6, -1.7, 10.8), .35, .35, 'wood_oak', .05)
        with b.at(s * 7.4, -2.3, 10.6): hang(b, 2.8, 6.4, col, seed=s)
        with b.at(s * 5.0, -2.2, 0): torch(b, 0, 6.4, 0, 1.2)
        with b.at(s * 5.0, -.6, .4, s * 66, part='Door1' if s < 0 else 'Door2'): [stake(b, (s * -(.5 + i * .92), 0, 0), (s * -(.5 + i * .92), 0, 9.2 + .5 * (i % 2)), .44, 'wood_walnut' if i % 2 else 'wood_oak') for i in range(5)]; [b.box(s * -2.4, .45, z, 4.8, .3, .55, 'metal:iron', .05) for z in (2.0, 6.6)]
    b.box(0, .4, 11.5, 21, 5.2, .45, 'planks_dark', .05)
    for y in (-2.0, 2.8): [stake(b, (x, y, 11.6), (x, y, 14.6 + .3 * (i % 2)), .32) for i, x in enumerate(np.arange(-10, 10.1, .70 if y < 0 else 2.2))]; b.beam((-10.3, y + .3, 13.6), (10.3, y + .3, 13.6), .3, .35, 'wood_walnut', .05)
    skull = None; b.soft([(-3.2, 10.0), (3.2, 10.0), (3.4, 12.6), (0, 13.6), (-3.4, 12.6)], .3, 'wood_walnut', .1) if False else None
    with b.at(0, -2.5, 12.9): b.lathe([(0, 0)], 'metal:gold') if False else emblem(b, 0, 0, .3, 1.7, EMB.get(col, 'star'))
@ready(view=(-32, 12))
def Lookout_Tower(b, col='crimson'):
    """wooden watch tower, 26 high"""
    P = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; f = lambda s, z: (s[0] * (4.6 - .075 * z), s[1] * (4.6 - .075 * z), z)
    for s in P: b.tube([f(s, 0), f(s, 23)], [.42, .34], 'wood_oak', 9)
    for i in range(4):
        a, c = P[i], P[(i + 1) % 4]
        for z in (.8, 8.0, 15.4): b.beam(f(a, z), f(c, z), .36, .4, 'wood_walnut', .05)
        for z in (.8, 8.0): b.beam(f(a, z), f(c, z + 7.2), .28, .28, 'wood_oak', .04); b.beam(f(c, z), f(a, z + 7.2), .28, .28, 'wood_oak', .04)
        with b.at(0, 0, 16.3, 90 * i): b.box(0, -4.0, .5, 8.2, .25, 2.7, 'planks_oak', .04); b.box(0, -4.05, 3.1, 8.6, .5, .3, 'wood_walnut', .05)
    b.box(0, 0, 16.0, 8.8, 8.8, .5, 'planks_dark', .05); pyramid(b, 9.4, 22.6, 5.0, 'bark', ov=.5); ladder(b, (0, -5.3, 0), (0, -4.1, 16.4), 2.0); flagpole(b, 0, 0, 27.4, 4.6, col, 3.4, 2.0); hang_lamp(b, 0, 0, 22.4, 1.0, k=1.2, e=2.0)
    with b.at(0, -4.25, 19.0): hang(b, 2.8, 6.0, col, wind=.2)
@ready(view=(-30, 16))
def Spike_Barrier(b):
    """pointed logs against horses, 9 long"""
    b.tube([(-4.6, 0, 2.0), (4.6, 0, 2.0)], .38, 'wood_walnut', 9)
    for i, x in enumerate(np.linspace(-4.0, 4.0, 7)): s = 1 if i % 2 else -1; stake(b, (x, s * 2.3, 0), (x, -s * 2.5, 4.3), .27); b.lathe([(.42, -.12), (.50, 0), (.42, .12)], 'cloth:tan', x, 0, 2.0, 9)
@ready(view=(-24, 12))
def Weapon_Rack(b, col='crimson'):
    for s in (-1, 1): b.box(s * 3.4, 0, 0, .4, 2.2, .4, 'wood_walnut', .06); b.box(s * 3.4, 0, 0, .4, .4, 4.6, 'wood_walnut', .06)
    for z in (1.2, 4.0): b.beam((-3.6, 0, z), (3.6, 0, z), .3, .35, 'wood_oak', .05)
    for i, x in enumerate((-2.6, -1.8, 1.0, 1.8, 2.6)):
        with b.at(x, -.25, .1, 0, -5): spear_(b, z0=0, z1=7.2 if i % 2 else 6.8)
    with b.at(-.4, -.5, 4.2, 0, 176): sword_(b, .9)
    with b.at(-2.2, -1.1, 1.5, 0, -16): shield_(b, col, 1.0)
    with b.at(2.0, -1.2, 1.45, 0, -18): shield_(b, col, 1.0)
@ready(view=(-24, 18))
def Camp_Fire(b):
    for i in range(11): a = 2 * math.pi * i / 11; rock(b, 1.9 * math.cos(a), 1.9 * math.sin(a), .22, .52, .46, .42, 'stone_dark', i, 9, 6)
    for i in range(6): a = i * 1.047; stake(b, (1.35 * math.cos(a), 1.35 * math.sin(a), .15), (-.15 * math.cos(a), -.15 * math.sin(a), 1.3), .20, 'wood_dark')
    b.lathe([(0, .05), (1.5, .05), (1.5, 0)], 'paint:cocoa', n=14); fire_(b, 0, 0, .35, 1.45)
    for s in (-1, 1): stake(b, (s * 2.4, 0, 0), (s * 2.0, 0, 4.9), .13); 
    b.tube([(-2.3, 0, 4.4), (2.3, 0, 4.4)], .09, 'metal:iron', 7); chain(b, (0, 0, 4.4), (0, 0, 3.5), 0, .08); b.lathe([(0, 0), (.55, .06), (.82, .42), (.80, .85), (.66, 1.05), (.74, 1.12), (.62, 1.12), (.60, .92), (0, .90)], 'metal:iron', 0, 0, 2.45, 18)
    for a in (200, 320, 90): x, y = 5.2 * math.cos(rad(a)), 5.2 * math.sin(rad(a)); d = (-math.sin(rad(a)), math.cos(rad(a))); log(b, (x - 2.0 * d[0], y - 2.0 * d[1], .55), (x + 2.0 * d[0], y + 2.0 * d[1], .55), .55, 'wood_bark')
@ready(view=(-36, 14))
def Catapult(b):
    """siege machine, 20 long"""
    for s in (-1, 1):
        b.beam((s * 2.6, -7, 1.9), (s * 2.6, 8, 1.9), .9, 1.0, 'wood_oak', .08); [wheel(b, s * 3.6, y, 1.9, 1.9, .5, 8, rz=90) for y in (-5.4, 5.8)]; b.beam((s * 2.6, -3.4, 2.2), (s * 2.6, -.4, 9.4), .7, .8, 'wood_oak', .07); b.beam((s * 2.6, 3.6, 2.2), (s * 2.6, .2, 9.4), .7, .8, 'wood_oak', .07); b.box(s * 2.6, -.1, 9.0, .9, 1.4, .7, 'metal:iron', .08); [b.box(s * 2.6, y, 1.35, 1.0, .5, 1.15, 'metal:iron', .05) for y in (-6.4, 7.4)]
    for y in (-6.4, -1.6, 3.4, 7.3): b.beam((-2.6, y, 1.9), (2.6, y, 1.9), .7, .8, 'wood_walnut', .06)
    b.tube([(-3.0, -.1, 9.5), (3.0, -.1, 9.5)], .48, 'wood_walnut', 12); b.tube([(-2.9, 1.0, 3.0), (2.9, 1.0, 3.0)], .42, 'metal:iron', 12); [b.tube([(x, 1.0 + .45 * math.cos(a), 3.0 + .45 * math.sin(a)) for a in np.linspace(0, 6.28, 14)], .09, 'cloth:tan', 5) for x in np.arange(-1.7, 1.75, .19)]
    b.tube([(0, .8, 2.4), (0, 3.4, 5.9), (0, 8.6, 12.6)], [.48, .42, .30], 'wood_oak', 10); [b.lathe([(.50, -.2), (.56, 0), (.50, .2)], 'metal:iron', 0, y, z, 12) for y, z in ()]
    with b.at(0, 9.1, 13.0, 0, -36): b.lathe([(0, 0), (.9, .1), (1.45, .55), (1.6, 1.0), (1.45, 1.0), (1.25, .6), (0, .35)], 'wood_walnut', n=18); rock(b, 0, 0, 1.0, 1.05, 1.0, .95, 'stone_dark', 5, 14, 9)
    rope(b, (0, 6.0, 9.2), (0, 7.3, 2.6), .1, .09); [rock(b, x, y, .6, .95, .9, .8, 'stone_dark', i + 3, 12, 8) for i, (x, y) in enumerate(((5.8, 5.6), (7.4, 6.6), (6.4, 7.8)))]; rock(b, 6.5, 6.7, 1.75, .9, .85, .8, 'stone_dark', 9, 12, 8)
@ready(view=(-30, 14))
def Supply_Pile(b, col='crimson'):
    for x, y, z, s, r in ((-2.6, 0, 0, 2.4, 6), (0, .4, 0, 2.2, -8), (-1.4, .2, 2.4, 2.0, 14)): crate(b, x, y, z, s, r)
    barrel(b, 2.3, -.3); barrel(b, 4.0, .7); barrel(b, 3.1, 2.4); sack(b, -4.6, -.6, 0, 1.0); sack(b, -4.4, 1.2, 0, 1.1); sack(b, 1.0, -2.0, 0, .9); [b.tube([(4.9 + .13 * i, -1.7 + .1 * (i % 3), .06), (4.1 + .09 * i, 1.35, 4.5)], .05, 'wood_honey', 6) for i in range(5)]
    with b.at(-.6, -1.6, .1, 14, -16): shield_(b, col, .95)
@ready(view=(-30, 30))
def Battle_Ground(b, col='crimson', col2='navy'):
    """things that lie on a battlefield: arrows, shields, broken spears, a torn flag"""
    r = b.r
    for i in range(16): x, y = r.uniform(-9, 9), r.uniform(-7, 7); arrow(b, x, y, 0, r.uniform(15, 40), r.uniform(-60, 60), 2.3, r.choice(['white', 'crimson', 'cream']))
    for i, (x, y, z, rz, c) in enumerate(((-5, 2, .25, 40, col), (4, -3, .22, 160, col2), (1, 5, .22, 260, col))):
        with b.at(x, y, z, rz, -84): shield_(b, c, .95)
    for x, y, rz in ((-2, -4, 25), (6, 4, 100)):
        with b.at(x, y, .12, rz, 90): b.tube([(0, 0, 0), (0, 0, 3.6)], .085, 'wood_oak', 7); b.tube([(0, 0, 3.6), (.1, .05, 3.9)], [.085, .01], 'wood_honey', 6)
    with b.at(-7, -4, 0, 18, 14): pole(b, 0, 0, -.5, 6.6, .12, tip=None); b.sheet(lambda u, v: (.1 + 3.0 * u, .25 * math.sin(5 * u + 2 * v), 6.0 - 2.0 * v * (1 - .35 * u * abs(math.sin(9 * v + 4 * u))) - .5 * u), 12, 8, 'cloth:' + col2, t=.05)
    for x, y, q in ((3, 1, .5), (-4, -6, .7), (8, -5, .6), (-8, 5, .55)): rock(b, x, y, .1, q, q * .9, q * .6, 'stone_dark', int(x + 20), 10, 7)
# ---------------------------------------------------------------- ruins
def broken(b, L, H, t, mat, seed=1, miss=.5, z0=0):
    """stone wall with a broken top along x, made of real blocks"""
    r = np.random.default_rng(seed); c = 1.5; n = int(H / c); p = r.uniform(0, 6, 3); top = lambda x: H * (1 - miss * np.clip(.5 + .38 * math.sin(x * .38 + p[0]) + .25 * math.sin(x * .95 + p[1]) + .16 * math.sin(x * 2.3 + p[2]), 0, 1))
    for j in range(n):
        x = -L / 2 - (.0 if j % 2 else 1.3)
        while x < L / 2: w = r.uniform(2.0, 3.0); a, e = max(x, -L / 2), min(x + w, L / 2); x += w; m = (a + e) / 2; (e - a > .5 and (j + .6) * c < top(m)) and b.box(m, r.uniform(-.06, .06), z0 + j * c, e - a - .05, t + r.uniform(-.1, .1), c - .05, mat, .10)
@ready(view=(-30, 16))
def Ruined_House(b):
    m = 'ashlar'; 
    with b.at(0, -7, 0): broken(b, 20, 11, 1.4, m, 2, .75)
    with b.at(0, 7, 0): broken(b, 20, 13, 1.4, m, 5, .55)
    with b.at(-9.4, 0, 0, 90): broken(b, 13, 13, 1.4, m, 7, .5)
    with b.at(9.4, 0, 0, 90): broken(b, 13, 9, 1.4, m, 9, .8)
    b.box(0, 0, 0, 19, 13, .2, 'cobble_dark', .05); [b.beam(p, q, .7, .8, 'wood_dark', .08) for p, q in (((-7, -5, .5), (3, 6.6, 9.5)), ((-3, -6, .4), (6.5, 2, 1.2)), ((5, 6, .3), (8.6, -4, 6.6)))]; rubble(b, 3, -1, 6, 16, m, 3, .9); rubble(b, -6, -10, 4, 8, m, 4, .8); ivy(b, [(0, 0), (0, 4), (.6, 7)], 2.0) if False else None
    for x, y in ((-7, 3), (6, -9.2), (9.8, 6)): bush(b, x, y, .6, 1.2, 1.1, .9, 40)
@ready(view=(-28, 12))
def Ruined_Tower(b, col='crimson'):
    """round tower with a broken top, 30 high"""
    r = np.random.default_rng(4); R0, c, n = 8.5, 1.7, 20; f = lambda a: 17 + 9 * math.sin(a + .6) + 4 * math.sin(2.7 * a + 1) + 1.5 * math.sin(7 * a)
    for j in range(17):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (j % 2)) / n; z = j * c
            if z + c * .5 > f(a) or (abs((a + math.pi) % (2 * math.pi) - math.pi) < .26 and z < 8.4): continue
            arcb(b, R0 - 1.7, R0 + r.uniform(-.05, .12) - .03 * j, z, c - .05, math.degrees(a) - 180 / n + .3, math.degrees(a) + 180 / n - .3, 'ashlar', 3, .08)
    b.lathe([(0, .2), (R0 - 1.6, .2), (R0 - 1.6, 0)], 'cobble_dark', n=30); rubble(b, 9, -6, 7, 18, 'ashlar', 5, 1.2); rubble(b, -8, -9, 5, 10, 'ashlar', 8, 1.0); [b.beam((x, -5, z), (x * .6, 5.5, z + 1.2), .8, .8, 'wood_dark', .08) for x, z in ((-3, 11), (1.5, 11.4))]; bush(b, 7, 6, .8, 1.6, 1.4, 1.2, 60); bush(b, -8, 3, .6, 1.3, 1.2, 1.0, 50)
    with b.at(*pol(-38, R0 + .3)[:2], 16.5, -38): hang(b, 3.4, 9.0, col, seed=3)
# ---------------------------------------------------------------- village
def cottage(b, w, d, h, rise, kind, col, mat='plaster_cream', wood='wood_dark', two=False, seed=1):
    r = random.Random(seed); H = h + (8.2 if two else 0); b.box(0, 0, 0, w + 1.0, d + 1.0, .9, 'cobble', .12)
    wn = lambda x, z: win(x, z, 2.4, 3.0, 'paint:brown', 2, 2, lit=True, shut='wood_walnut', sill='wood_dark')
    with b.at(0, 0, .8):
        four(b, w, d, H, mat, front=[door(-w * .22, 4.4, 7.6, col='wood_walnut', frame='wood_dark', style='plank', sill='stone_dark'), wn(w * .24, 3.2)] + ([wn(-w * .24, h + 2.4), wn(w * .24, h + 2.4)] if two else []), back=[wn(-w * .22, 3.2), wn(w * .22, 3.2)], left=[wn(0, 3.2)] + ([wn(0, h + 2.4)] if two else []), right=[wn(-d * .18, 3.2)] + ([wn(0, h + 2.4)] if two else []), gx=rise)
        for a, L, g in ((0, w, 0), (90, d, 1), (180, w, 0), (-90, d, 1)):
            with b.at(*{0: (0, -d / 2), 90: (w / 2, 0), 180: (0, d / 2), -90: (-w / 2, 0)}[a], 0, a):
                xs = [-L / 2 + .3, L / 2 - .3] + ([-L * .02] if not g else [-L * .33, L * .33]); timber(b, L, H, xs, [.3, H - .3] + ([h] if two else []), [], wood, .6)
                br = [(-L / 2 + .5, H - 3.0, -L / 2 + 2.8, H - .4), (L / 2 - .5, H - 3.0, L / 2 - 2.8, H - .4)]; timber(b, L, H, (), (), br, wood, .45)
                if g: timber(b, L, H + rise, [0], [], [(-L * .30, H + .2, 0, H + rise * .72), (L * .30, H + .2, 0, H + rise * .72)], wood, .5) if False else [b.beam((q * L * .28, -.12, H + .3), (0, -.12, H + rise * .66), .45, .25, wood, .04) for q in (-1, 1)]; 
        if two: band(b, w, d, h - .1, .6, .35, wood)
        if kind == 'thatch':
            ov = 1.6; s = math.hypot(d / 2 + ov, rise); sl = rise / (d / 2); zz = H - ov * sl
            for q in (-1, 1): b.sheet(lambda u, v, q=q: ((u - .5) * (w + 2.4), q * (d / 2 + ov) * v, H + rise + .75 - (rise + ov * sl) * v + .10 * math.sin(14 * u + 4 * v) + .28 * math.sin(math.pi * v)), 18, 8, 'thatch', t=1.1)
            b.tube([(-w / 2 - 1.3, 0, H + rise + .85), (w / 2 + 1.3, 0, H + rise + .85)], .62, 'thatch', 9); [b.sheet(lambda u, v, q=q: ((u - .5) * 2 * (w / 2 + 1.25), q * (.45 + 1.5 * v), H + rise + 1.12 - 1.5 * v * sl - .1), 26, 1, 'wood_oak', t=.12) if False else b.tube([((i / 12 - .5) * (w + 2.0), q * (.8 + .55 * (i % 2)), H + rise + 1.32 - (.8 + .55 * (i % 2)) * sl + .02) for i in range(13)], .09, 'wood_oak', 5) for q in (-1, 1)]
        else: gable(b, w, d, H, rise, 1.2, 'shingle', col, 'wood_dark', gut=False)
        chimney(b, w * .30, d * .12, H + rise * .35, rise * .9 + 1.6, 2.0, 'cobble', 1)
    with b.at(-w * .22 + 3.2, -d / 2, 0): torch(b, 0, 6.4)
@ready(view=(-28, 12))
def Cottage_Thatch(b):
    """small farm house with a straw roof"""
    cottage(b, 21, 15, 9.4, 7.4, 'thatch', None); barrel(b, 8.4, -9.2); barrel(b, 10.2, -8.6, r=.8, h=2.1); hay(b, -9.0, -9.6, rz=12); path_(b, [(-4.6, -9), (-4.0, -12), (-5, -15)], 3); bush(b, 12.4, 2, .6, 1.5, 1.6, 1.3, 60)
@ready(view=(26, 12))
def Cottage_Tall(b):
    """two storeys, dark roof"""
    cottage(b, 19, 15, 9.0, 8.0, 'tile', 'bark', 'plaster_white', two=True); crate(b, 8.2, -9.0, 0, 1.9, 10); sack(b, 5.9, -9.0); bench(b, 1.8, -9.2, 0, 4); pot(b, -8.4, -8.8, 0, .7, 1.0, cols=('red', 'yellow'))
@ready(view=(-26, 12))
def Cottage_Long(b):
    """long house of a rich family"""
    cottage(b, 29, 16, 9.4, 8.6, 'tile', 'clay', 'plaster_sand'); awn = 0
    with b.at(6, -8, 0): shed(b, 10, 5, 8.6, 1.6, col='clay', trim='wood_dark'); [b.box(s * 4.6, -4.6, 0, .5, .5, 7.2, 'wood_dark', .06) for s in (-1, 1)]; table(b, 0, -2.6, 0, 5, 2.2, 2.8); basket(b, -1.2, -2.6, 2.9, .6, .5); basket(b, 1.0, -2.5, 2.9, .6, .5)
    wheel(b, 13.4, -8.9, 1.7, 1.7, .35); barrel(b, 15.8, -3)
# ---------------------------------------------------------------- mountains and rocks
@ready(view=(-28, 12))
def Cliff(b):
    """rock wall, 46 wide, 34 high; put several in a row"""
    c = Clay((-26, -11, -3), (26, 13, 39), .75); r = np.random.default_rng(6)
    for i, (x, y, w, h) in enumerate(((-15, 2, 11, 17), (-2, 0, 12, 20), (12, 3, 11, 15), (20, 4, 8, 11), (-22, 5, 7, 12), (5, 6, 14, 17))): c.crag((x, y, h * .62), (w, 9.5, h), 20 + i, 15, .6, .07)
    c.done(b, 'stone_dark', .25); [bush(b, x, -7.5, .6, 1.8, 1.5, 1.3, 60) for x in (-18, -4, 15)]; [rock(b, x, -9, .4, q, q * .9, q * .7, 'stone_dark', int(q * 9), 12, 8) for x, q in ((-10, 2.0), (3, 1.5), (9, 2.4), (21, 1.8))]
# ---------------------------------------------------------------- what soldiers carry. The hand is at 0, 0, 0; blade or point goes up
def spear_(b, z0=-2.3, z1=5.0, k=1.0):
    b.tube([(0, 0, z0), (0, 0, z1 - 1.0)], .085 * k, 'wood_oak', 8); b.tube([(0, 0, z0 - .22), (0, 0, z0 + .1)], [.03, .10 * k], 'metal:iron', 8); b.lathe([(.10 * k, 0), (.14 * k, .06), (.10 * k, .42), (.07 * k, .5)], 'metal:gold', 0, 0, z1 - 1.25, 10); w, h = .24 * k, 1.15 * k; o = z1 - .85; P = [(0, 0, o), (w, 0, o + .30 * h), (w * .72, 0, o + .55 * h), (0, 0, o + h), (-w * .72, 0, o + .55 * h), (-w, 0, o + .30 * h)]; m = (0, .065, o + .42 * h)
    for s in (-1, 1):
        for i in range(6): a, c, d = A(P[i]), A(P[(i + 1) % 6]), A((0, s * .07, o + .40 * h)); n = unit(np.cross(c - a, d - a)); n = n if n[1] * s > 0 else -n; b.add('metal:chrome', [a, c, d], [(0, 1, 2)], [n] * 3)
def sword_(b, k=1.0, grip='wood_walnut', gem='gem:red'):
    b.tube([(0, 0, -.42 * k), (0, 0, .42 * k)], .085 * k, grip, 8); b.ball(0, 0, -.52 * k, .15 * k, .12 * k, .15 * k, 'metal:gold', 10, 8); b.soft([(-.72 * k, .44 * k), (.72 * k, .44 * k), (.80 * k, .62 * k), (.2 * k, .60 * k), (-.2 * k, .60 * k), (-.80 * k, .62 * k)], .18 * k, 'metal:gold', .04) if False else b.tube([(-.75 * k, 0, .58 * k), (-.3 * k, 0, .48 * k), (.3 * k, 0, .48 * k), (.75 * k, 0, .58 * k)], [.05 * k, .09 * k, .09 * k, .05 * k], 'metal:gold', 8); o, L, w = .5 * k, 3.3 * k, .19 * k
    for s in (-1, 1):
        for q in (-1, 1): a, c, d, e, t = A((0, s * .055 * k, o)), A((q * w, 0, o)), A((q * w * .82, 0, o + L * .84)), A((0, s * .05 * k, o + L * .84)), A((0, 0, o + L)); n = unit(np.cross(c - a, e - a)); n = n if n[1] * s > 0 else -n; b.add('metal:chrome', [a, c, d, e], [(0, 1, 2, 3)], [n] * 4); n2 = unit(np.cross(d - e, t - e)); n2 = n2 if n2[1] * s > 0 else -n2; b.add('metal:chrome', [e, d, t], [(0, 1, 2)], [n2] * 3)
def shield_(b, col='crimson', k=1.0, emb=None):
    """shield with its middle at 0, 0, 0, front looks to -y, 2.9 high"""
    H = [(-1.0, 1.35), (0, 1.50), (1.0, 1.35), (1.06, .5), (.92, -.35), (.55, -1.0), (0, -1.5), (-.55, -1.0), (-.92, -.35), (-1.06, .5)]; q = np.array(spline([(x, 0, z) for x, z in H + H[:1]], 4)) if 'spline' in globals() else None; o = [(x * k, z * k) for x, z in H]; i_ = [(x * k * .84, z * k * .84) for x, z in H]; cx = lambda x: .22 * k * (1 - (x / (1.06 * k)) ** 2)
    def dome(out, mat, y0, t): b.soft(out, t, mat, .06 * k); P = [(x, -t - .0, z) for x, z in out]
    b.warp, old = (lambda W, f=b.warp: W), b.warp; dome(o, 'metal:steel', 0, .14 * k); b.M.append(b.M[-1] @ A(Mx.Translation((0, -.10 * k, 0)))); dome(i_, 'cloth:' + col if False else 'paint:' + col, 0, .10 * k); emblem(b, 0, -.06 * k, .12 * k, .62 * k, emb or EMB.get(col, 'star')); b.M.pop(); b.warp = old
    [b.ball(x * .92, -.05 * k, z * .92, .06 * k, .05 * k, .06 * k, 'metal:gold', 8, 5) for x, z in o]; b.box(0, .24 * k, -.12 * k, .9 * k, .10 * k, .24 * k, 'wood_walnut', .03); [b.box(s * .42 * k, .16 * k, -.12 * k, .1 * k, .2 * k, .24 * k, 'wood_walnut', .03) for s in (-1, 1)]
@ready()
def Hand_Spear(b): spear_(b)
@ready()
def Hand_Sword(b): sword_(b)
@ready()
def Hand_Royal_Sword(b): sword_(b, 1.16, 'wood_dark', 'gem:blue'); b.ball(0, -.02, .5, .13, .12, .13, 'gem:blue', 10, 8)
@ready()
def Hand_Shield(b, col='crimson'): shield_(b, col)
@ready()
def Hand_Flag(b, col='crimson'):
    b.tube([(0, 0, -1.7), (0, 0, 8.4)], .09, 'wood_oak', 8); b.lathe([(0, 0), (.16, .1), (.22, .35), (.08, .7), (0, 1.1)], 'metal:gold', 0, 0, 8.3, 10); f = lambda u, v: (.42 * math.sin(6.5 * u + 1.2 * v) * u, .06 + 4.6 * u, 8.0 - 3.1 * v - .55 * u - .25 * u * u); b.sheet(f, 18, 10, 'cloth:' + col, t=.05); [b.sheet(lambda u, v, a=a: f(u, a + .06 * v), 18, 1, 'cloth:amber', t=.09) for a in (.02, .92)]; m = f(.42, .48)
    for s in (-1, 1):
        with b.at(m[0] + s * .06, m[1], m[2], 90 * s): emblem(b, 0, 0, 0, .80, EMB.get(col, 'star'))
@ready()
def Back_Cape(b, col='crimson'):
    """cape for commanders: 0,0,0 is the middle of the shoulders at the back, it hangs down"""
    f = lambda u, v: ((u - .5) * (2.05 + 1.0 * v), .04 + .50 * v ** 1.1 + .16 * math.sin(4.5 * math.pi * u) * v, -.02 - 3.25 * v); b.sheet(f, 22, 12, 'cloth:' + col, t=.06); b.sheet(lambda u, v: f(u, .955 + .045 * v), 22, 1, 'cloth:amber', t=.10); [b.sheet(lambda u, v, a=a: f(a + .035 * u, v), 1, 12, 'cloth:amber', t=.10) for a in (0, .965)]
    [b.ball(s * .86, -1.02, -.08, .17, .10, .17, 'metal:gold', 10, 8) for s in (-1, 1)]; [b.tube([(s * .98, .05, -.02), (s * 1.02, -.5, .06), (s * .86, -1.0, -.06)], .10, 'cloth:' + col, 6) for s in (-1, 1)]; b.tube([(-.86, -1.04, -.10), (0, -1.05, -.28), (.86, -1.04, -.10)], .035, 'metal:gold', 6)
