"""@battle: whole battle scenes in a file of your own.  See references/battle_scenes.md and examples/battle_scene.py"""
import sys, os, subprocess, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (H, H + '/..') if p not in sys.path]
from groundkit import Map, need, noise2, smooth, rbox, Point, LineString, Polygon; import battles; from battles import troop, SET, ARMY
BATTLES = {}
def piece(b, name):
    """one finished piece inside a model of your own: piece(b, 'Ice_Gate')  piece(b, 'War_Banner:navy')"""
    import ancient_world, war_camp, lands, kingdoms, riders; q = name.split(':')
    if q[0] not in ancient_world.PIECES: import difflib; raise ValueError(f'there is no piece {q[0]}. Close names: ' + ' '.join(difflib.get_close_matches(q[0], ancient_world.PIECES, 6, .3)))
    ancient_world.PIECES[q[0]](b, *q[1:])
def battle(kind='green', seed=3, soldiers=True, empty=False, size=(420, 330)):
    """kind = fire ice desert snow green. empty=True: only flat ground, sky and weather of that kingdom"""
    def deco(f): BATTLES[f.__name__] = f; f.battle = dict(kind=kind, seed=seed, soldiers=soldiers, empty=empty, size=size); return f
    return deco
def take_away(M, *names, inside=None):
    """removes pieces: take_away(M, 'Catapult')  take_away(M, 'Snowy_Pine', inside=(x0, y0, x1, y1))"""
    M.L = [q for q in M.L if not (q[0].startswith(tuple(n.replace(':', '_') for n in names)) and (inside is None or inside[0] <= q[1] <= inside[2] and inside[1] <= q[2] <= inside[3]))]
def shot(M, name, seconds, start, end, look, look_end=None, lens=35): M.shots.append((name, seconds, start, end, look, look_end or look, lens))
def make_map(f):
    o = dict(f.battle); os.environ['RBX_OWN'] = f.__code__.co_filename
    if o.pop('empty'):
        K = SET[o['kind']]; W, D = o['size']; M = Map(f.__name__, -W, -D, W, D, o['seed']); M.grass = K['ground']; M.water = K['water']; M.kind = o['kind']; M.look = K; M.people3 = []; M.army = []; M.wallmen = []; M.spawn = (0, -60, 4); M.march = 50; M.charge = 40; M.shots = []
    else: M = battles.kingdom(**o)
    M.name = f.__name__; f(M)
    if not M.shots: shot(M, 'All', 6, (-120, -260, 110), (-60, -220, 80), (0, 0, 10))
    return M
def _pic(file, name, i, W, Hh, smp, out): return subprocess.Popen([sys.executable, H + '/show.py', f'{file}:{name}', str(i), '.35', str(W), str(Hh), str(smp), out], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def _wait(js):
    for j in js:
        t = j.communicate()[0]
        if j.returncode: raise ValueError(t[-1500:])
def build_battle(name, f):
    import rbx; from PIL import Image; t0 = time.time(); O = rbx.OPT; file = os.path.abspath(sys.argv[1]); d = f'{O["OUT"]}/{name}'; os.makedirs(d, exist_ok=True); M = make_map(f); n = len(M.shots); print(f'{name}: {len(M.L)} pieces, {len(M.people3)} soldiers and riders, {n} camera shots: ' + ', '.join(q[0] for q in M.shots), flush=True); T = []; two = (os.cpu_count() or 1) > 3
    if O['Q']: want = [int(v) for v in O['shot'].split(',')] if O.get('shot') else [0, min(3, n - 1)][:min(2, n)]; W, Hh, smp = 640, 400, 6
    else: want = list(range(n)); W, Hh, smp = 1280, 720, 20
    L = [(i, f'{d}/{name}_{M.shots[i][0]}.png') for i in dict.fromkeys(want)]; k = 2 if two else 1
    for a in range(0, len(L), k): _wait([_pic(file, name, i, W, Hh, smp, p) for i, p in L[a:a + k]]); [print(f'  picture: {p}   {time.time() - t0:.0f} s', flush=True) for _, p in L[a:a + k]]
    if O['Q'] or 'pic' in O: return
    r = subprocess.run(['bash', H + '/make_scene.sh', f'{file}:{name}', d, sys.executable], capture_output=True, text=True); print(r.stdout[-1200:], r.stderr[-600:]); need_ = [f'{d}/Roblox/{q}' for q in ('BattleScene.rbxmx', f'Build_{name}.lua', f'{name}_Ground.fbx')]; miss = [q for q in need_ if not os.path.exists(q)]
    if miss: raise ValueError('missing: ' + ' '.join(miss))
    [os.remove(q) for q in __import__('glob').glob(d + '/facts_*.json')]; open(d + '/HOW_TO_USE.txt', 'w').write(HOW.replace('@@', name)); print(f'  ready: {d}   {time.time() - t0:.0f} s')
HOW = """@@ - BATTLE SCENE FOR ROBLOX
1. Roblox Studio: right-click ReplicatedStorage > Insert > Insert from File > Roblox/BattleScene.rbxmx
2. File > Import 3D: import every .fbx file of the folder Roblox, one after the other. Do not move them.
3. Open Roblox/Build_@@.lua, copy all of it, paste it in the Command Bar (Window > Command Bar), press Enter.
4. Press Play. Buttons: BATTLE (march, charge, fight), FILM (camera shots), WEATHER, HIDE.
Weak phone: ReplicatedStorage > BattleScene > Settings > MaxSoldiers = 60, Particles = 0.
For your own film: the list at the end of the script Client.
"""
