"""riders.py: soldiers, guards, archers, commanders, kings and riders for battle scenes.
Every soldier is made of 10 blocky parts, every horse of 11 parts, so the same moves work in Blender pictures and in Roblox (army script).
Standing pieces for the background:  M.put('Soldier:crimson:spear:March:3', x, y, rz)   M.put('Rider:navy:sword:Gallop:5', x, y, rz)
name : colour of the army : kind (sword spear archer flag guard commander king) : move : picture number of the move (0-15)"""
from ancient_world import *
import ancient_world as AW, war_camp as WC
from mathutils import Matrix as Mx
rot = lambda f=0, s=0, t=0: Mx.Rotation(rad(t), 4, 'Z') @ Mx.Rotation(rad(s), 4, 'Y') @ Mx.Rotation(rad(-f), 4, 'X')         # degrees: forward, side, turn
# part -> (parent, joint)
MAN = dict(Torso=(None, (0, 0, 2.0)), Head=('Torso', (0, 0, 4.0)), UArmL=('Torso', (1.5, 0, 3.7)), LArmL=('UArmL', (1.5, 0, 3.0)), UArmR=('Torso', (-1.5, 0, 3.7)), LArmR=('UArmR', (-1.5, 0, 3.0)), ULegL=(None, (.5, 0, 2.0)), LLegL=('ULegL', (.5, 0, 1.05)), ULegR=(None, (-.5, 0, 2.0)), LLegR=('ULegR', (-.5, 0, 1.05)))
HORSE = dict(HBody=(None, (0, 0, 3.6)), HNeck=('HBody', (0, -2.0, 4.4)), HTail=('HBody', (0, 2.9, 4.5)), HFUL=('HBody', (.62, -1.7, 3.3)), HFLL=('HFUL', (.62, -1.7, 1.75)), HFUR=('HBody', (-.62, -1.7, 3.3)), HFLR=('HFUR', (-.62, -1.7, 1.75)), HBUL=('HBody', (.66, 1.95, 3.5)), HBLL=('HBUL', (.66, 2.1, 1.8)), HBUR=('HBody', (-.66, 1.95, 3.5)), HBLR=('HBUR', (-.66, 2.1, 1.8)))
SEAT = (0, .15, 3.05)       # where the rider's feet level moves to (hips land on the saddle)
TEAM = dict(crimson=('metal:steel', 'metal:gold', 'cloth:ink'), navy=('metal:steel', 'metal:chrome', 'cloth:slate'), royal=('metal:chrome', 'metal:gold', 'cloth:white'), green=('metal:steel', 'metal:brass', 'paint:brown'), teal=('metal:brass', 'metal:gold', 'cloth:cream'), orange=('metal:brass', 'metal:gold', 'cloth:cream'), ink=('metal:dark', 'metal:gold', 'cloth:crimson'))
def _limb(b, x, z0, z1, m, w=.94, r=.07, y=0): b.box(x, y, z0, w, w, z1 - z0, m, r)
def soldier_parts(col='crimson', kind='sword'):
    """part -> function that draws it (standing, arms down)"""
    st, trim, under = TEAM.get(col, TEAM['crimson']); c = 'cloth:' + col; big = kind in ('commander', 'king'); plate = big or kind in ('guard', 'sword'); lea = 'wood_walnut'
    def Torso(b):
        b.box(0, 0, 2.0, 2.0, 1.0, 2.0, under, .07); b.box(0, 0, 3.02 if plate else 3.3, 2.1, 1.12, .98 if plate else .70, st, .12)
        b.box(0, -.545, 1.62, 1.18, .12, 2.1, c, .03); b.box(0, .545, 1.62, 1.18, .12, 2.1, c, .03); [b.box(s * .57, -.565, 1.62, .07, .13, 2.1, trim, .02) for s in (-1, 1)]; b.box(0, 0, 2.18, 2.08, 1.12, .26, 'paint:cocoa', .05); b.box(0, -.64, 2.13, .42, .10, .36, trim, .04)
        for i in range(5): b.box(-.82 + .41 * i, 0, 1.50, .37, 1.06, .62, st if plate else 'paint:cocoa', .05) if i in (0, 4) else None
        with b.at(0, -.63, 2.98): WC.emblem(b, 0, 0, 0, .34, WC.EMB.get(col, 'star'))
        b.lathe([(.62, 3.92), (.70, 4.0), (.66, 4.14), (.50, 4.14)], st, n=20)
        if kind == 'archer': b.M.append(b.M[-1] @ A(Mx.Translation((.35, .82, 3.1)) @ rot(0, 22))); b.lathe([(0, -.9), (.30, -.9), (.34, .7), (.28, .7), (.26, -.7)], 'paint:cocoa', n=12); [(b.tube([(x, y, 0), (x, y, 1.15)], .035, 'wood_oak', 5), [b.box(x, y + q * .06, .85, .02 if q else .12, .12 if q else .02, .3, 'paint:snow', .003) for q in (0, 1)]) for x, y in ((0, 0), (.13, .06), (-.12, .08), (.02, -.14), (-.10, -.10))]; b.M.pop()
        if big:
            with b.at(0, .60, 4.0): WC.PIECES['Back_Cape'](b, col)
    def Head(b):
        if kind == 'archer':
            b.lathe([(0, 4.02), (.52, 4.02), (.62, 4.14), (.62, 5.0), (.5, 5.14), (0, 5.14)], 'paint:ink', n=20); b.lathe([(.74, 4.0), (.76, 4.5), (.74, 5.0), (.56, 5.32), (.22, 5.5), (0, 5.54)], c, n=22); b.box(0, -.68, 4.52, .92, .22, .30, 'paint:ink', .05); b.box(0, -.72, 4.05, .98, .16, .50, c, .06); return
        b.lathe([(0, 4.02), (.56, 4.02), (.66, 4.14), (.68, 4.8), (.62, 5.12), (.40, 5.38), (0, 5.5)], st, n=24); b.lathe([(.69, 4.72), (.73, 4.76), (.73, 4.92), (.69, 4.96)], trim, n=24); b.box(0, -.655, 4.56, 1.02, .10, .13, 'paint:ink', .02); b.box(0, -.69, 4.10, .13, .13, .92, trim, .03); [b.box(s * (.16 + .15 * i), -.67, 4.26, .06, .08, .20, 'paint:ink', .01) for s in (-1, 1) for i in range(2)]
        if kind == 'king': b.lathe([(.66, 5.06), (.74, 5.08), (.76, 5.34), (.68, 5.34)], 'metal:gold', n=24); [(b.lathe([(.10, 0), (.08, .22), (0, .38)], 'metal:gold', .71 * cs(a), .71 * sn(a), 5.32, 8), b.ball(.76 * cs(a), .76 * sn(a), 5.2, .06, .06, .06, 'gem:red' if i % 2 else 'gem:blue', 8, 6)) for i, a in enumerate(np.arange(8) * math.pi / 4)]
        elif kind in ('commander', 'guard'): b.sheet(lambda u, v: ((v - .5) * .24, -.62 + 1.75 * u, 5.12 + (.58 + .15 * math.sin(u * 5)) * math.sin(math.pi * min(1, u * .8 + .22)) - .5 * max(0, u - .5) + .05), 12, 2, c, t=.16)
        else: b.lathe([(.10, 0), (.05, .16), (0, .3)], trim, 0, 0, 5.46, 8)
    def arm(s):
        x = 1.5 * s
        def U(b): _limb(b, x, 2.92, 3.98, under); b.ball(x + s * .06, 0, 3.86, .66, .64, .42, st, 14, 8) if plate else b.box(x, 0, 3.55, 1.02, 1.02, .46, c, .08); plate and b.lathe([(.64, 0), (.67, .05), (.64, .1)], trim, x + s * .06, 0, 3.72, 16)
        def L(b):
            _limb(b, x, 2.0, 3.06, under, .92); b.box(x, 0, 2.28, 1.02, 1.02, .58, st, .08); b.box(x, 0, 1.96, .98, .98, .40, 'paint:cocoa', .10); b.box(x, 0, 2.80, 1.05, 1.05, .09, trim, .03)
            if s < 0:
                with b.at(x, -.05, 2.16, rx=90):
                    if kind in ('spear', 'guard'): WC.PIECES['Hand_Spear'](b)
                    elif kind == 'flag': WC.PIECES['Hand_Flag'](b, col)
                    elif kind in ('commander', 'king'): WC.PIECES['Hand_Royal_Sword'](b)
                    elif kind == 'sword': WC.PIECES['Hand_Sword'](b)
            elif kind in ('sword', 'spear', 'guard'):
                with b.at(x, 0, 1.86, rx=90): WC.PIECES['Hand_Shield'](b, col)
            elif kind == 'archer':
                with b.at(x, 0, 2.10): b.tube([(0, -.55 + .75 * abs(t) ** 1.6 * 1.0, t * 1.9) for t in np.linspace(-1, 1, 17)][:0] or [(0, 1.9 * t, .50 * abs(t) ** 1.7 - .25) for t in np.linspace(-1, 1, 17)], [.05 + .06 * (1 - abs(t)) for t in np.linspace(-1, 1, 17)], 'wood_walnut', 8); b.tube([(0, -1.9, .25), (0, 1.9, .25)], .018, 'paint:snow', 4); b.tube([(0, -.25, -.25), (0, .25, -.25)], .14, 'paint:cocoa', 8)
        return U, L
    def leg(s):
        x = .5 * s
        def U(b): _limb(b, x, .95, 2.05, under, .95); b.box(x, 0, 1.25, 1.0, 1.0, .42, st if plate else 'paint:cocoa', .07)
        def L(b): _limb(b, x, .2, 1.10, under, .93); b.box(x, -.03, .34, 1.0, 1.02, .66, st if plate else 'paint:cocoa', .08); b.box(x, -.06, 0, 1.0, 1.12, .40, 'paint:cocoa', .08); b.ball(x, -.44, 1.05, .30, .20, .28, trim, 10, 7) if plate else None
        return U, L
    (UL, LL), (UR, LR), (KL, FL), (KR, FR) = arm(1), arm(-1), leg(1), leg(-1); return dict(Torso=Torso, Head=Head, UArmL=UL, LArmL=LL, UArmR=UR, LArmR=LR, ULegL=KL, LLegL=FL, ULegR=KR, LLegR=FR)
def horse_parts(col='crimson', coat='brown', armor=True):
    st, trim, under = TEAM.get(col, TEAM['crimson']); m = 'paint:' + coat; hair = 'paint:ink' if coat not in ('snow', 'white') else 'paint:grey'; c = 'cloth:' + col
    def HBody(b):
        k = Clay((-1.7, -3.2, 2.2), (1.7, 3.5, 5.6), .16); k.egg((0, -1.55, 3.95), (1.08, 1.35, 1.22), .4).egg((0, .2, 3.85), (1.04, 2.0, 1.10), .5).egg((0, 1.95, 4.05), (1.14, 1.35, 1.18), .5).rod((0, -2.0, 4.3), (0, -2.75, 4.95), .82, .66, .5); k.sym(lambda s: (k.egg((s * .62, -1.75, 3.45), (.52, .72, .85), .3), k.egg((s * .66, 2.0, 3.6), (.56, .85, .95), .3))); k.done(b, m)
        def cape(u, v, y0, y1, w=1.16, dp=2.0): a = (u - .5) * 2; h = abs(a); y = y0 + (y1 - y0) * v; x = np.sign(a) * w * min(1, h * 1.9) ** .7 * (1 + .10 * max(0, h - .4)); z = 5.12 - .20 * min(1, h * 2.2) ** 2 - dp * max(0, h - .36) / .64; return x + .05 * math.sin(v * 16) * max(0, h - .4) * np.sign(a), y, z
        for y0, y1, w in ((.95, 3.05, 1.24), (-2.85, -.75, 1.18)): b.sheet(lambda u, v: cape(u, v, y0, y1, w), 30, 14, c, t=.07); [b.sheet(lambda u, v, e=e: cape(e * .035 + (1 - 2 * e) * 0 + u * .035 + e * .93, v, y0, y1, w + .03), 2, 14, trim if False else 'cloth:amber', t=.10) for e in (0, 1)]
        for s in (-1, 1):
            with b.at(s * 1.40, 2.1, 3.65, rz=90 * s): WC.emblem(b, 0, 0, 0, .42, WC.EMB.get(col, 'star'))
        b.sheet(lambda u, v: (lambda a: (1.17 * math.sin(a), -.75 + 1.6 * v, 3.98 + 1.17 * math.cos(a)))((u - .5) * 3.6), 20, 3, 'cloth:brown', t=.08); b.sheet(lambda u, v: ((u - .5) * 1.5, -.62 + 1.4 * v, 5.13 + .34 * (abs(v - .5) * 2) ** 2.4 - .22 * (abs(u - .5) * 2) ** 2), 10, 12, 'paint:cocoa', t=.16); [b.tube([(s * 1.2, -.05, 4.6), (s * 1.34, -.25, 3.2)], .045, 'paint:cocoa', 5) for s in (-1, 1)]
        if armor: b.sheet(lambda u, v: (lambda a: (1.02 * math.sin(a), -2.62 - .28 * math.cos(a) - .10 * v, 4.55 - 1.15 * v))((u - .5) * 2.3), 16, 6, st, t=.10)
    def HNeck(b):
        k = Clay((-.9, -5.3, 4.0), (.9, -1.4, 8.0), .125); k.rods([(0, -2.05, 4.55), (0, -2.75, 5.65), (0, -3.2, 6.55), (0, -3.42, 6.95)], [.86, .62, .50, .46], .3); k.rods([(0, -3.35, 7.0), (0, -4.0, 6.62), (0, -4.62, 6.05), (0, -4.80, 5.85)], [.47, .39, .29, .27], .18); k.egg((0, -3.42, 6.72), (.44, .52, .46), .25); k.egg((0, -4.78, 5.84), (.31, .30, .26), .15)
        k.sym(lambda s: (k.rod((s * .24, -3.12, 7.28), (s * .30, -3.06, 7.72), .13, .04, .08), k.egg((s * .20, -4.99, 5.93), (.07, .07, .09), .05, True))); k.done(b, m)
        for s in (-1, 1): b.ball(s * .40, -3.78, 6.86, .09, .13, .13, 'paint:ink', 10, 8); b.ball(s * .455, -3.83, 6.90, .03, .035, .035, 'paint:snow', 6, 5)
        for i in range(13): t = i / 12; p = A((0, -1.98 + -1.20 * t, 5.35 + 2.1 * t)); q = .30 + .10 * math.sin(i * 2.1); [b.tube([p + (s * .10, .0, .12), p + (s * .40, .24, .02), p + (s * .52, .34, -.38 - q)], [.17, .16, .02], hair, 6) for s in (-1, 1)]; b.tube([p + (0, -.05, .0), p + (0, .22, .24), p + (0, .42, .0)], [.16, .14, .03], hair, 6)
        [b.tube([(x, -3.35, 7.40), (x * 1.6, -3.85, 7.18), (x * 2, -4.05, 6.72)], [.10, .11, .02], hair, 6) for x in (-.13, 0, .13)]
        for P in ([(s * .36, -4.42, 6.10) for s in (0,)],): pass
        ringy = lambda y, z, r, ry: b.tube([(r * cs(a), y + .22 * sn(a) * ry, z + r * sn(a) * .95) for a in np.linspace(0, 2 * math.pi, 15)], .045, 'paint:cocoa', 5); ringy(-4.38, 6.24, .37, 1.2); ringy(-3.62, 6.80, .52, 1.0); [b.tube([(s * .40, -4.42, 6.15), (s * .50, -3.60, 6.65)], .04, 'paint:cocoa', 5) for s in (-1, 1)]; [b.tube([(s * .38, -4.42, 6.08), (s * .80, -2.9, 5.35), (s * .58, -1.5, 5.45), (s * .12, -.85, 5.75)], .035, 'paint:cocoa', 5) for s in (-1, 1)]
        if armor: b.sheet(lambda u, v: (lambda a, r: (r * math.sin(a), -3.55 - 1.02 * v - .30 * r * math.cos(a) - .12, 7.13 - .92 * v + .62 * r * math.cos(a) - .02))((u - .5) * 2.0, .52 - .16 * v), 10, 8, st, t=.05); b.lathe([(.12, 0), (.05, .25), (0, .5)], trim, 0, -3.92, 7.12, 8)
    def HTail(b): [b.tube([(x, 3.05, 4.85), (x * 1.6, 3.62, 4.72), (x * 2.4, 3.98 + abs(x) * -.6, 3.5), (x * 2.2, 3.95, 1.9 + abs(x))], [.14, .20, .19, .02], hair, 7) for x in (-.16, -.05, .08, .17)]
    def leg(front, s):
        x = (.62 if front else .66) * s
        def U(b): k = Clay((x - .75, -2.7 if front else 1.0, 1.3), (x + .75, -.8 if front else 3.1, 4.3), .16); (k.rods([(x, -1.7, 3.3), (x, -1.72, 2.5), (x, -1.7, 1.75)], [.46, .36, .27], .15) if front else k.rods([(x, 1.95, 3.5), (x, 1.75, 2.75), (x, 2.12, 1.8)], [.68, .46, .27], .2)); k.done(b, m)
        def L(b): y = -1.7 if front else 2.1; q = Clay((x - .55, y - .8, .1), (x + .55, y + .7, 2.2), .125); q.rods([(x, y, 1.78), (x, y - (0 if front else .02), 1.1), (x, y - (.02 if front else .1), .55), (x, y - .12, .30)], [.27, .19, .20, .26], .1); q.done(b, m if coat != 'brown' else 'paint:cocoa'); b.lathe([(0, 0), (.36, 0), (.38, .06), (.28, .36), (0, .36)], 'paint:ink', x, y - .17, 0, 14)
        return U, L
    (a, b1), (c1, d), (e, f), (g, h) = leg(1, 1), leg(1, -1), leg(0, 1), leg(0, -1); return dict(HBody=HBody, HNeck=HNeck, HTail=HTail, HFUL=a, HFLL=b1, HFUR=c1, HFLR=d, HBUL=e, HBLL=f, HBUR=g, HBLR=h)
# ---------------------------------------------------------------- moves: name -> (seconds, loop, function(phase 0..1) -> joint: (forward, side, turn), 'Root': (x, y, z, lean forward))
S_ = lambda p, k=1, o=0: math.sin(2 * math.pi * (p * k + o)); up = lambda p, o=0: max(0., S_(p, 1, o)); ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
def keys(p, *K):
    """smooth between (time, value) points"""
    for (a, u), (b_, v) in zip(K, K[1:]):
        if p <= b_: e = ease((p - a) / max(1e-6, b_ - a)); return u + (v - u) * e
    return K[-1][1]
HOLD = dict(UArmR=(12, -4, 0), LArmR=(84, 0, 0), UArmL=(14, 5, 0), LArmL=(78, 0, -14))
def legs(p, a, k, z=0.): f = lambda o: (a * S_(p, 1, o), -k * up(p, o + .30) - 4); (l, m), (r, n) = f(0), f(.5); return dict(ULegL=(l, 0, 0), LLegL=(m, 0, 0), ULegR=(r, 0, 0), LLegR=(n, 0, 0))
def March(p): return dict(HOLD, **legs(p, 27, 46), Root=(0, 0, -.10 + .10 * abs(S_(p, 1, .0)), 0), Torso=(2, 0, 4 * S_(p)), Head=(0, 0, -4 * S_(p)), UArmR=(12 + 5 * S_(p, 2), -4, 0))
def Stand(p): return dict(HOLD, Root=(0, 0, 0, 0), Torso=(1.2 * S_(p), 0, 0), Head=(-1.5 * S_(p, 1, .1), 0, 7 * S_(p, 1, .3)), ULegL=(0, -5, 0), ULegR=(0, 5, 0))
def Guard(p): return dict(Stand(p), UArmR=(18, -16, 0), LArmR=(72, 0, 0), Head=(0, 0, 16 * S_(p)))
def Charge(p): return dict(legs(p, 52, 88), Root=(0, 0, -.16 + .30 * abs(S_(p, 1, .1)), 15), Torso=(4, 0, 9 * S_(p)), Head=(-14, 0, -9 * S_(p)), UArmR=(16 + 16 * S_(p), -8, 0), LArmR=(30 + 8 * S_(p), 0, 0), UArmL=(32 - 8 * S_(p), 8, 0), LArmL=(68, 0, -18))
def Spear_Ready(p): q = .5 + .5 * S_(p); return dict(Root=(0, 0, -.16 - .03 * q, 4), Torso=(5, 0, -20), Head=(-6, 0, 18), UArmR=(-34 - 3 * q, -8, 0), LArmR=(38, 0, 10), UArmL=(40, 4, 14), LArmL=(56, 0, 0), ULegL=(30, 0, 0), LLegL=(-30, 0, 0), ULegR=(-24, 0, 0), LLegR=(-14, 0, 0))
def Attack(p):
    a = keys(p, (0, 0), (.30, 1), (.46, -1), (.62, -1), (1, 0)); g = keys(p, (0, 0), (.46, 1), (.65, 1), (1, 0)); return dict(Root=(0, -.5 * g, -.16 - .14 * g, 4 + 9 * g), Torso=(4 + 8 * g, 0, 26 * a), Head=(-10, 0, -24 * a), UArmR=(70 + 85 * a, -10, 0), LArmR=(58 - 46 * -min(0, a) + 20 * max(0, a), 0, 0), UArmL=(36 - 20 * g, 10, 0), LArmL=(66, 0, -10), ULegL=(24 + 18 * g, 0, 0), LLegL=(-26 - 20 * g, 0, 0), ULegR=(-20 - 14 * g, 0, 0), LLegR=(-12, 0, 0))
def Thrust(p):
    g = keys(p, (0, 0), (.25, -.35), (.45, 1), (.6, 1), (1, 0)); r = Spear_Ready(0); return dict(r, Root=(0, -.6 * g, -.16 - .12 * max(0, g), 4 + 8 * g), Torso=(5 + 6 * g, 0, -20 + 40 * g), Head=(-8, 0, 18 - 38 * g), UArmR=(-34 + 74 * g, -8, 0), LArmR=(38 - 38 * max(0, g) + 20 * max(0, -g), 0, 0), ULegL=(30 + 14 * g, 0, 0), LLegL=(-30 - 16 * g, 0, 0), ULegR=(-24 - 12 * g, 0, 0))
def Shield_Wall(p): return dict(Root=(0, 0, -.30, 6), Torso=(8 + S_(p), 0, 8), Head=(-8, 0, -6), UArmL=(62 + S_(p), -10, 0), LArmL=(36, 0, -10), UArmR=(-6, -8, 0), LArmR=(74, 0, 0), ULegL=(36, 0, 0), LLegL=(-46, 0, 0), ULegR=(-22, 0, 0), LLegR=(-28, 0, 0))
def Cheer(p): q = abs(S_(p)); return dict(Root=(0, 0, .30 * q, 0), Torso=(-6, 0, 0), Head=(-12, 0, 0), UArmR=(158 + 14 * q, -8, 0), LArmR=(16 + 34 * (1 - q), 0, 0), UArmL=(40 + 26 * q, 10, 0), LArmL=(62, 0, 0), ULegL=(0, -8, 0), ULegR=(0, 8, 0), LLegL=(-10 * (1 - q), 0, 0), LLegR=(-10 * (1 - q), 0, 0))
def Shoot(p):
    d = keys(p, (0, 0), (.5, 1), (.62, 1), (.68, 0), (1, 0)); r = keys(p, (0, 0), (.15, 1), (.7, 1), (1, 0)); return dict(Root=(0, 0, -.06, 0), Torso=(-6 * r, 0, -58 * r), Head=(4, 0, 54 * r), UArmL=(84 * r + 20, 24 * r, 34 * r), LArmL=(10 + 30 * (1 - r), 0, 0), UArmR=(80 * r + 10, -10 - 24 * d, 30 - 60 * d), LArmR=(30 + 96 * d, 0, 0), ULegL=(18, -4, 0), ULegR=(-14, 4, 0))
def Point(p):
    g = keys(p, (0, 0), (.22, 1), (.80, 1), (1, 0)); return dict(HOLD, Root=(0, -.2 * g, -.05 * g, 5 * g), Torso=(4 * g, 0, 18 * g), Head=(-6 * g, 0, -14 * g), UArmR=(12 + 82 * g, -4, 0), LArmR=(84 - 80 * g, 0, 0), UArmL=(10 * (1 - g), 10, 0), LArmL=(30, 0, 0), ULegL=(20 * g, 0, 0), LLegL=(-18 * g, 0, 0), ULegR=(-14 * g, 0, 0))
def Kneel(p): g = keys(p, (0, 0), (1, 1)); return dict(Root=(0, 0, -.98 * g, 4 * g), Torso=(12 * g, 0, 0), Head=(22 * g, 0, 0), UArmR=(12 + 24 * g, -4, 0), LArmR=(84 - 26 * g, 0, 0), UArmL=(14 + 40 * g, 5, 0), LArmL=(78 - 30 * g, 0, -14), ULegL=(86 * g, 0, 0), LLegL=(-88 * g, 0, 0), ULegR=(-4 * g, 0, 0), LLegR=(-84 * g, 0, 0))
def Fall(p): g = keys(p, (0, 0), (.35, .32), (.75, 1.04), (.85, .97), (1, 1)); return dict(Root=(0, .9 * g, -1.45 * g * g, -88 * g), Torso=(6 * math.sin(math.pi * g), 0, 0), Head=(14 * math.sin(math.pi * g), 0, 0), UArmR=(12 + 30 * g, -48 * g, 0), LArmR=(84 - 70 * g, 0, 0), UArmL=(14 + 20 * g, 52 * g, 0), LArmL=(78 - 66 * g, 0, 0), ULegL=(22 * g, -8 * g, 0), LLegL=(-34 * g, 0, 0), ULegR=(6 * g, 6 * g, 0), LLegR=(-8 * g, 0, 0))
SIT = dict(ULegL=(62, -17, 16), LLegL=(-66, 0, 0), ULegR=(62, 17, -16), LLegR=(-66, 0, 0), UArmL=(24, 4, 0), LArmL=(62, 0, -16), UArmR=(12, -8, 0), LArmR=(80, 0, 0))
def Ride(p): return dict(SIT, Torso=(2 + 2 * S_(p, 2), 0, 0), Head=(-2 * S_(p, 2), 0, 0))
def Ride_Charge(p): q = S_(p, 1, .1); return dict(SIT, Root=(0, 0, .14 * max(0, q), 0), Torso=(20 + 6 * q, 0, 0), Head=(-18 - 5 * q, 0, 0), UArmR=(-34 + 5 * q, -10, 0), LArmR=(22, 0, 0))
def Ride_Point(p): g = keys(p, (0, 0), (.25, 1), (.8, 1), (1, 0)); return dict(SIT, Torso=(4 * g, 0, 16 * g), Head=(-4 * g, 0, -12 * g), UArmR=(12 + 88 * g, -8, 0), LArmR=(80 - 76 * g, 0, 0))
def hl(p, o, a, k, c=0): return a * S_(p, 1, o) + c, k * up(p, o + .28)
def horse(p, F, B, a, k, neck, body, bob, tail):
    d = dict(Root=(0, 0, bob * S_(p, 1 if a > 25 else 2, .1), 0), HBody=(body * S_(p, 1 if a > 25 else 2, .05), 0, 0), HNeck=(neck[0] + neck[1] * S_(p, 1 if a > 25 else 2, .35), 0, 0), HTail=(-tail - 6 * S_(p, 1, .2), 7 * S_(p, 1), 0))
    for n, o, fr in (('HF', F, 1), ('HB', B, 0)):
        for s, q in zip('LR', o): u, l = hl(p, q, a, k); d[f'{n}U{s}'] = (u + (0 if fr else -4), 0, 0); d[f'{n}L{s}'] = (-l if fr else l * .0 - l * .85, 0, 0)
    return d
def H_Stand(p): return dict(Root=(0, 0, 0, 0), HNeck=(4 + 5 * S_(p), 0, 0), HTail=(-4, 9 * S_(p, 2), 0), HBody=(.4 * S_(p), 0, 0))
def H_Walk(p): return horse(p, (0, .5), (.75, .25), 21, 38, (2, 4), .8, .05, 10)
def H_Gallop(p): return horse(p, (.0, .10), (.52, .62), 46, 88, (22, 9), 6, .42, 52)
def H_Rear(p): g = keys(p, (0, 0), (.3, 1), (.62, 1), (1, 0)); w = S_(p, 3) * g; return dict(Root=(0, .1 * g, .55 * g, -40 * g), HBody=(0, 0, 0), HNeck=(26 * g, 0, 0), HTail=(24 * g - 4, 0, 0), HFUL=(52 * g + 16 * w, 0, 0), HFLL=(-82 * g - 14 * w, 0, 0), HFUR=(40 * g - 16 * w, 0, 0), HFLR=(-70 * g + 14 * w, 0, 0), HBUL=(40 * g, 0, 0), HBLL=(6 * g, 0, 0), HBUR=(32 * g, 0, 0), HBLR=(12 * g, 0, 0))
MOVES = dict(Stand=(3.2, 1, Stand), Guard=(5., 1, Guard), March=(1.0, 1, March), Charge=(.62, 1, Charge), Spear_Ready=(2.4, 1, Spear_Ready), Attack=(1.1, 1, Attack), Thrust=(1.1, 1, Thrust), Shield_Wall=(2.6, 1, Shield_Wall), Cheer=(.9, 1, Cheer), Shoot=(2.4, 1, Shoot), Point=(3., 0, Point), Kneel=(1.2, 0, Kneel), Fall=(1.1, 0, Fall), Ride=(1.0, 1, Ride), Ride_Charge=(.62, 1, Ride_Charge), Ride_Point=(3., 0, Ride_Point))
H_MOVES = dict(Stand=(4., 1, H_Stand), Walk=(1.15, 1, H_Walk), Gallop=(.62, 1, H_Gallop), Rear=(2.2, 0, H_Rear))
def place(rig, pose):
    """part -> matrix"""
    out = {}; x, y, z, l = pose.get('Root', (0, 0, 0, 0)); root = Mx.Translation((x, y, z)); hz = A(rig[next(iter(rig))][1]) * (0, 0, 1); hz = hz if 'HBody' not in rig else A((0, 1.9, 3.2)); root = root @ Mx.Translation(hz) @ rot(l) @ Mx.Translation(-hz)
    for n, (up_, j) in rig.items(): out[n] = (out[up_] if up_ else root) @ Mx.Translation(j) @ rot(*pose.get(n, (0, 0, 0))) @ Mx.Translation([-v for v in j])
    return out
def draw(b, rig, parts, pose, at=None):
    for n, m in place(rig, pose).items(): b.M.append(b.M[-1] @ A((at or Mx.Identity(4)) @ m)); parts[n](b); b.M.pop()
@ready(view=(-28, 8))
def Soldier(b, col='crimson', kind='sword', move='Stand', i='0'): draw(b, MAN, soldier_parts(col, kind), MOVES[move][2](int(i) / 16))
@ready(view=(-50, 8))
def War_Horse(b, col='crimson', coat='brown', move='Stand', i='0'): draw(b, HORSE, horse_parts(col, coat), H_MOVES[move][2](int(i) / 16))
@ready(view=(-50, 8))
def Rider(b, col='crimson', kind='spear', move='Gallop', i='0', coat='brown'):
    p = int(i) / 16; h = place(HORSE, H_MOVES[move][2](p)); draw(b, HORSE, horse_parts(col, coat), H_MOVES[move][2](p)); mv = dict(Gallop='Ride_Charge', Rear='Ride_Point').get(move, 'Ride'); draw(b, MAN, soldier_parts(col, kind), MOVES[mv][2](p), h['HBody'] @ Mx.Translation(SEAT))
