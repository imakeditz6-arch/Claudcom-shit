"""battles.py: finished recipes for whole battle scenes. A recipe gives back a Map (groundkit) with ground, castle, camps, armies, camera shots and weather.
kingdom('fire' | 'ice' | 'desert' | 'snow' | 'green', seed, soldiers) is the big one. Change it with the options or put more pieces on top with M.put(...)"""
from groundkit import *
from kingdoms import KINGDOMS
ARMY = dict(fire=('ink', 'crimson'), ice=('royal', 'crimson'), desert=('teal', 'orange'), snow=('navy', 'crimson'), green=('green', 'crimson'))
# name -> the pieces that a kingdom uses
SET = dict(
    fire=dict(castle='Fire_Castle', wall='Fire_Wall', gate='Fire_Gate', tower='Fire_Tower', temple='Fire_Temple', house=['Desert_House_Ruin:', 'Ruined_House'], tree=['Burnt_Tree', 'Burnt_Tree', 'Burning_Tree'], hills=['Mountain_Wide:fire', 'Mountain_Low:fire'], big='Volcano', cave='Lava_Cave', small=['Fire_Crystals', 'Fire_Rocks', 'Cracked_Ground'], rocks=['Burnt_Rocks', 'Burnt_Boulder'], bridge='Lava_Bridge', ground='basalt', path='cobble_dark', water='neon:#ff6a00', bank='lavacrack', weather='Fire', sun=((1., .60, .36), 5.2, 26, 212), sky=((.20, .08, .07), (1., .36, .14), 1.5), haze=((.42, .15, .08), 900)),
    ice=dict(castle='Ice_Castle', wall='Ice_Wall', gate='Ice_Gate', tower='Ice_Tower', temple='Ice_Temple', house=[], tree=['Snowy_Pine', 'Snowy_Pine', 'Ice_Crystals'], hills=['Mountain_Sharp:ice', 'Mountain_Wide:ice'], big='Ice_Spire', cave='Ice_Cave', small=['Ice_Crystals', 'Ice_Spire'], rocks=['Snow_Rocks'], bridge='Ice_Bridge', ground='snowy', path='ice_smooth', water='ice_smooth', bank='snowy', weather='Ice', sun=((.80, .90, 1.), 3.0, 32, 215), sky=((.06, .22, .62), (.62, .82, 1.), .95), haze=((.62, .80, .98), 1100), fall='Frozen_Waterfall'),
    desert=dict(castle='Desert_Castle', wall='Ancient_Wall', gate='Ancient_Gate', tower='Ancient_Wall_Tower', temple='Buried_Temple', house=['Desert_House', 'Desert_House_Tall'], tree=['Palm_Tree', 'Palm_Tree_B', 'Cactus', 'Cactus'], hills=['Sand_Dunes', 'Canyon_Mesa'], big='Great_Pyramid', cave='Desert_Cave', small=['Desert_Ruins', 'Ancient_Obelisk'], rocks=['Desert_Rocks'], bridge='Stone_Bridge', ground='sandy_desert', path='sandy', water='water', bank='sandy_desert', weather='Desert', sun=((1., .82, .56), 4.4, 30, 215), sky=((.08, .28, .66), (1., .80, .55), .95), haze=((1., .80, .56), 1000)),
    snow=dict(castle='Snow_Castle', wall='Fortress_Wall', gate='Fortress_Gate', tower='Fortress_Tower', temple='Snow_Cave', house=['Snow_House', 'Snow_House_Tall', 'Snow_House_Long'], tree=['Snowy_Pine', 'Snowy_Pine', 'Snowy_Pine', 'Snowy_Tree'], hills=['Mountain_Sharp:snow', 'Mountain_Wide:snow'], big='Mountain_Sharp:snow', cave='Snow_Cave', small=['Snow_Rocks'], rocks=['Snow_Rocks'], bridge='Snow_Bridge', ground='snowy', path='dirt', water='ice_smooth', bank='snowy', weather='Snow', sun=((1., .86, .72), 2.8, 22, 215), sky=((.16, .28, .50), (.80, .84, .92), .95), haze=((.80, .85, .93), 900)),
    green=dict(castle='Mountain_Castle', wall='Ancient_Wall', gate='Palace_Gate', tower='Ancient_Wall_Tower', temple='Stone_Temple', house=['Cottage_Thatch', 'Cottage_Tall', 'Cottage_Long'], tree=['Big_Oak', 'Pine_Tree', 'Pine_Tree', 'Autumn_Tree'], hills=['Mountain_Sharp', 'Mountain_Wide', 'Mountain_Low'], big='Mountain_Sharp', cave='Forest_Cave', small=['Ruined_Tower', 'Old_Columns'], rocks=['Rock_Group', 'Big_Rock'], bridge='Wood_Bridge', ground='grass', path='dirt', water='water', bank='grass', weather='Clear', sun=((1., .86, .66), 4.2, 28, 215), sky=((.05, .24, .70), (.84, .90, 1.), .95), haze=((.80, .88, 1.), 1300), fall='Waterfall'))
for q in SET.values(): q['house'] = [n.rstrip(':') for n in q['house']]; q['rocks'] = [n.rstrip(':') for n in q['rocks']]
def troop(M, col, x, y, rz, rows=4, wide=8, kind='spear', move='March', gap=(3.8, 4.4), n=8, rider=False, side=1):
    """a block of soldiers that looks to rz (0 = -y). They use n pictures of the move, so they do not all step the same way"""
    r = M.r; t = rad(rz); M.army.append(dict(col=col, x=x, y=y, rz=rz, rows=rows, wide=wide, kind=kind, move=move, gap=gap, rider=rider, side=side, flag=not rider and kind in ('spear', 'sword') and wide > 3))
    for i in range(rows):
        for j in range(wide):
            u, v = (j - (wide - 1) / 2) * gap[0], i * gap[1]; p = (i * 5 + j * (3 if rider or move in ('Charge', 'Attack', 'Thrust', 'Cheer') else 0)) % n * (16 // n); k = 'flag' if i == 0 and j == wide // 2 and not rider and move in ('March', 'Stand') else kind; jx, jy = (r.uniform(-.7, .7), r.uniform(-.9, .9)) if rider or move in ('Charge', 'Attack') else (0, 0); px, py = x + (u + jx) * cs(t) - (v + jy) * sn(t), y + (u + jx) * sn(t) + (v + jy) * cs(t)
            M.people3.append((('Rider:' if rider else 'Soldier:') + f'{col}:{k}:{move}:{p}', px, py, rz + (r.uniform(-7, 7) if move in ('Charge', 'Attack') else 0)))
def kingdom(kind='green', seed=3, soldiers=True, size=(420, 330)):
    """840 x 660 studs: castle with walls in the north, battlefield in the middle, camps left and right, river with a bridge, mountains around"""
    K = SET[kind]; W, D = size; M = Map(f'{kind.title()}_Kingdom', -W, -D, W, D, seed); M.grass = K['ground']; M.water = K['water']; M.kind = kind; M.look = K; M.people3 = []; M.army = []; r = M.r; n1, n2 = noise2(seed), noise2(seed + 5, 5, .010); mine, foe = ARMY[kind]; L = LineString
    need([K[k] for k in ('castle', 'wall', 'gate', 'tower', 'temple', 'big', 'cave', 'bridge')] + K['house'] + K['tree'] + K['hills'] + K['small'] + K['rocks'] + ['War_Tent', 'Command_Tent', 'War_Banner', 'Weapon_Rack', 'Camp_Fire', 'Catapult', 'Supply_Pile', 'Spike_Barrier', 'Palisade', 'Lookout_Tower', 'Tall_Grass'] + ([K['fall']] if 'fall' in K else []))
    YW = 150                                                                                 # line of the big wall
    def hill(x, y): d = np.maximum(np.maximum(np.abs(x) - (W - 130), np.where(y > 0, y - (D - 20), -y - (D - 95))), 0); return smooth(d / 130) * (26 + 10 * n1(x, y)) + 1.1 * (1 + n2(x, y)) * smooth((np.hypot(x / 1.6, y + 20) - 60) / 80) * smooth(np.abs(y - YW) / 16) + 36 * smooth((90 - np.hypot(np.maximum(np.abs(x) - 6, 0), np.maximum(np.abs(y - 262) - 4, 0))) / 46)
    M.hill = hill
    # river across the field, bridge on the road
    riv = L([(-W - 20, -96), (-300, -112), (-190, -92), (-90, -106), (0, -104), (90, -98), (190, -116), (300, -96), (W + 20, -110)]); riv = L(riv.segmentize(10).simplify(0)); M.river = (riv.buffer(19), riv, 27, 6.5); M.zw = -2.4 if kind != 'fire' else -3.0
    g = M.box(K['gate']); gd = -g['lo'][1]; M.road([(0, YW - gd + 2), (0, -84)], 15, 0, False, K['path']); M.road([(0, -124), (0, -D + 40)], 15, 0, False, K['path']); M.close(3)
    b_ = M.box(K['bridge']); bl = b_['hi'][0] - b_['lo'][0]; M.put(K['bridge'], 0, -104, 90, -.1, 46 / bl); M.decks.append((rbox(-1, -1, 1, 1), 0)) if False else None
    if kind == 'fire':
        def crusts(s):
            G = []
            for _ in range(260):
                q = riv.interpolate(r.uniform(0, riv.length)); x, y, R = q.x + r.uniform(-6, 6), q.y + r.uniform(-14, 14), r.uniform(1.2, 4.2); a0 = r.uniform(0, 6); G.append(Polygon([(x + R * r.uniform(.65, 1.05) * 1.3 * cs(a0 + i * .785), y + R * r.uniform(.65, 1.05) * .8 * sn(a0 + i * .785)) for i in range(8)]))
            s.flat('River_Crust', so.unary_union([g for g in G if g.is_valid]).intersection(M.river[0]), s.zw + .22, 'basalt', 'basalt', .3)
        M.extra.append(crusts)
    # wall with gate and towers, castle behind it
    M.put(K['gate'], 0, YW, 0); w = M.box(K['wall']); wl = 48.; x0 = max(abs(g['lo'][0]), g['hi'][0]) - 1
    for s in (-1, 1):
        x = x0
        for i in range(5): M.put(K['wall'], s * (x + wl / 2), YW, 0); x += wl; (i in (1, 3)) and (M.put(K['tower'], s * (x + 11), YW, 0), None); x += 22 if i in (1, 3) else 0
    M.on(K['castle'], 0, 262, 0, 1.15, .1); M.trail([(0, YW + 4), (0, 176), (0, 219)], 13, K['path'])
    # behind the wall: homes or temple left and right
    H = K['house'] or [K['small'][0]]
    for s in (-1, 1):
        for i in range(4): M.on(H[(i + (s > 0)) % len(H)], s * (104 + i * 40), 192 + 6 * (i % 2), 0 if i % 2 else 8 * s); i < 3 and M.on(H[(i + 1) % len(H)], s * (118 + i * 42), 236 + 4 * (i % 2), -6 * s)
    M.on(K['temple'], -262, 20, 62); M.on(K['cave'], 288, 28, -68); 'fall' in K and M.on(K['fall'], 330, -176, -70, 1.25)
    if kind == 'desert': M.put('Oasis', 214, -186, 20, .05); M.put(K['big'], -250, -226, 25, 0, .92)
    if kind == 'fire': M.put('Lava_Lake', 210, -196, 20, .05); M.put('Cracked_Ground', -120, -178, 40, .05); [M.put('Cracked_Ground', x, y, a, .03, k) for x, y, a, k in ((150, 74, 100, 1), (-84, 16, 10, 1.1), (74, 8, 60, 1.2), (-190, -30, 80, 1.2), (190, -20, 200, 1.1), (120, -180, 20, 1.2))]
    if kind in ('ice', 'snow'): M.put('Frozen_Lake', 214, -196, 20, .05)
    if kind == 'green': M.put('Aqueduct', -236, -192, 24, 0)
    # the camp of the attackers in the south, war things on the field
    M.put('Command_Tent' if kind != 'snow' else 'Command_Tent', -74, -214, 18); [M.put('War_Tent' if kind not in ('snow', 'ice') else 'Snowy_Camp_Tent', x, y, a) for x, y, a in ((-112, -190, 30), (-124, -222, 50), (-104, -250, 12), (66, -222, -18), (92, -240, -30), (62, -254, -8), (106, -208, -44))]; [M.put('Camp_Fire', x, y, 0) for x, y in ((-94, -226, ), (78, -206))]
    [M.put(n, x, y, a) for n, x, y, a in (('Catapult', -58, -146, 176), ('Catapult', 62, -150, 186), ('Weapon_Rack', -56, -196, 30), ('Weapon_Rack', 44, -206, -30), ('Supply_Pile', -52, -236, 0), ('Supply_Pile', 40, -240, 40), ('Lookout_Tower', -146, -168, 20))]
    for s in (-1, 1): [M.put(f'War_Banner:{foe}', s * 13, y, 0) for y in (-140, -176, -212)]; [M.put(f'War_Banner:{mine}', s * 13, y, 0) for y in (92, 58)]; [M.put('Spike_Barrier', s * x, y, 0) for x, y in ((64, 56), (72, 62), (136, 54), (152, 58), (168, 54))]
    for x, y, a in ((-150, 60, 30), (158, 84, -40), (-170, -40, 10), (176, -40, 60)): M.put(r.choice(K['small']), x, y, a, 0, .9)
    # mountains around
    big = lambda n, x, y, a, k: M.put(n, x, y, a, -3, k, False); q = M.box(K['hills'][0]); R0 = max(q['hi'][0], q['hi'][1])
    M.big = []
    for i, (x, y, k) in enumerate(((-330, 262, 1.3), (-210, 372, 1.35), (0, 452, 1.7), (215, 376, 1.35), (338, 256, 1.35), (394, 110, 1.2), (400, -60, 1.1), (384, -236, 1.2), (-398, 118, 1.25), (-404, -48, 1.1), (-392, -300, 1.2))): n = K['big'] if i == 2 and kind in ('fire', 'snow', 'green') else K['hills'][i % len(K['hills'])]; big(n, x, y, math.degrees(math.atan2(-x, y)) + r.uniform(-22, 22), k * (1.0 if kind != 'desert' else .9))
    # trees and stones on the free ground
    field = rbox(-128, -92, 128, 130); wood = rbox(-W + 14, -D + 14, W - 14, D - 14).difference(field); camp = rbox(-160, -272, 124, -128); mt = [Point(e[1], e[2]).buffer(.55 * e[5] * R0) for e in M.L[-11:]]; M.scatter(K['tree'], 230 if kind in ('green', 'snow') else 150 if kind != 'desert' else 70, wood.difference(camp), 6, 40, (.8, 1.35), extra=mt); M.scatter(K['rocks'], 60, wood, 4, 30, (.8, 1.9), extra=mt); kind == 'green' and M.scatter(['Tall_Grass'], 260, rbox(-W + 30, -D + 30, W - 30, YW - 20), 1.4, 20, (.8, 1.3)); kind == 'fire' and M.scatter(['Fire_Crystals', 'Fire_Rocks'], 14, wood.difference(camp), 9, 40, (.6, 1.1), extra=mt); kind == 'ice' and M.scatter(['Ice_Crystals'], 22, wood.difference(camp), 8, 40, (.6, 1.2), extra=mt)
    if soldiers:
        for s in (-1, 1): troop(M, mine, s * 38, 66, 0, 3, 11, 'spear', 'Shield_Wall', n=2); troop(M, mine, s * 42, 86, 0, 3, 9, 'archer', 'Shoot', n=8); troop(M, foe, s * 40, -58, 180, 5, 9, 'sword', 'March', n=8, side=2); troop(M, foe, s * 100, -44, 180 + 8 * s, 2, 5, 'spear', 'Gallop', (7, 13), rider=True, n=8, side=2)
        troop(M, mine, 0, 78, 0, 1, 1, 'king', 'Stand', rider=True); troop(M, foe, 0, -36, 180, 1, 1, 'commander', 'Rear', rider=True, n=1, side=2); M.people3[-1] = (M.people3[-1][0][:-1] + '7',) + M.people3[-1][1:]; [troop(M, mine, s * 9, 90, 0, 3, 1, 'guard', 'Guard') for s in (-1, 1)]; M.wallmen = [(f'Soldier:{mine}:{"archer" if i % 2 else "guard"}:Guard:{i % 8 * 2}', s * (x0 + 14 + i * 12), YW - 1.0, r.uniform(-14, 14)) for s in (-1, 1) for i in range(8)]
    M.spawn = (0, -128, 4); M.march = 62; M.charge = 54
    # camera shots: name, seconds, from -> to, looks at -> looks at, lens
    M.shots = [('Kingdom', 6.0, (-84, -318, 128), (-50, -270, 100), (0, 70, 24), (0, 100, 28), 32), ('Over_The_Army', 5.0, (26, -96, 13), (18, -62, 9), (-4, 90, 16), (-2, 110, 20), 30), ('Commander', 3.5, (12, -19, 6.0), (10, -21, 7.4), (-.6, -37, 7.2), (-.4, -37, 7.8), 40), ('Defenders', 4.0, (-52, 42, 5.0), (-30, 41, 5.6), (-10, 74, 6), (12, 74, 6.5), 30), ('Castle', 5.0, (64, 60, 26), (50, 84, 40), (0, 262, 66), (0, 262, 78), 34), ('Charge', 4.0, (128, 0, 5), (118, -8, 6), (92, -46, 6), (88, -50, 6), 32)]
    return M
