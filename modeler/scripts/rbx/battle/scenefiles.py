"""scenefiles.py KIND OUT kits | fbx I | lua | glb | blend : all files of a battle scene for Roblox. KIND = fire ice desert snow green, or FILE.py:function
OUT/Roblox/<Name>_Kit_I.fbx (pieces), <Name>_Ground.fbx, <Name>_Army.fbx, BattleScene.rbxmx (scripts), Build_<Name>.lua ; all together: bash make_scene.sh KIND OUT"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..']; os.environ.setdefault('RBX_NO_CALM', '1')
from groundkit import *; import show, battles, riders, scene, bk, nob; from PIL import Image; import xml.etree.ElementTree as ET
KIND, OUT, what = sys.argv[1:4]; OUT = os.path.abspath(OUT); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); M = show.make(KIND); NAME = M.name; LIM = int(os.environ.get('KITTRI', 640000)); os.makedirs(OUT + '/Roblox', exist_ok=True)
NAT = ('Tree', 'Oak', 'Pine', 'Bush', 'Grass', 'Rock', 'Hedge', 'Flower_Bed', 'Plants', 'Field'); area = lambda n: (M.box(n)['hi'][0] - M.box(n)['lo'][0]) * (M.box(n)['hi'][1] - M.box(n)['lo'][1])
def kind(n): return 'Nature' if any(t in n for t in NAT) and n != 'Tree_House' else 'Buildings' if area(n) > 230 and M.box(n)['hi'][2] > 9 else 'Street'
def kits():
    """pieces -> kits with less than LIM triangles; every piece gets a place in the kit"""
    U = sorted({q[0] for q in M.L}, key=lambda n: (('Buildings', 'Street', 'Nature').index(kind(n)), n)); K = [[]]; t = 0
    for n in U:
        c = M.box(n)['tri']
        if K[-1] and t + c > LIM: K.append([]); t = 0
        K[-1].append(n); t += c
    P = []
    for L in K:
        x, y, h, d = 0, 140, 0, {}
        for n in sorted(L, key=lambda n: (M.box(n)['lo'][1] - M.box(n)['hi'][1], n)):
            lo, hi = M.box(n)['lo'], M.box(n)['hi']; w = hi[0] - lo[0]
            if x + w > 420: x, y, h = 0, y + h + 10, 0
            d[n] = (round(x - lo[0], 2), round(y - lo[1], 2)); x += w + 10; h = max(h, hi[1] - lo[1])
        P.append(d)
    return P
def slim():
    """small copies of the pictures"""
    check_pictures()
    os.makedirs(nob.CACHE + '/small', exist_ok=True)
    for im in bpy.data.images:
        p = bpy.path.abspath(im.filepath)
        if p and os.path.exists(p) and '/textures/' in p:
            q = nob.CACHE + '/small/' + os.path.basename(p)
            if not os.path.exists(q): i = Image.open(p); m = 1024 if 'palette' in p or 'land_' in p else 512; t = f'{q}.{os.getpid()}.jpg'; (i.resize((m, m), Image.LANCZOS) if i.size[0] > m else i).save(t, quality=88); os.replace(t, q)
            im.filepath = q; im.reload()
ARMY = sorted({(t['col'], t['kind']) for t in M.army} | {(t['col'], 'flag') for t in M.army if t['flag']} | {(t['col'], 'horse') for t in M.army if t['rider']}) if getattr(M, 'army', None) else []
CLOTH = {'wood_*': 'paint:cocoa', 'gem:red': 'paint:crimson', 'gem:*': 'paint:blue'}
def army():
    """one mesh for every limb; all soldiers next to each other"""
    from kingdoms import recolor; P = {}
    for i, (c, k) in enumerate(ARMY):
        n = f'Army_{c}_{k}'; b = bk.Kit(n, 1); rig, parts = (riders.HORSE, riders.horse_parts(c)) if k == 'horse' else (riders.MAN, riders.soldier_parts(c, k)); P[n] = (i % 8 * 16 + 20., i // 8 * 16 + 20.)
        with recolor(b, CLOTH):
            for limb, f in parts.items():
                with b.at(0, 0, 0, part=limb): b.info[limb] = A(rig[limb][1], float); f(b)
        for limb in parts:
            L = [q for q in b.g if q[0] == limb]; g = b.g.setdefault((limb, 'Paint'), [[], [], [], [], 0])
            for q in L:
                if q[1] == 'Paint': continue
                assert q[1] in ('Metal', 'Roof', 'Leaves'), q; h = b.g.pop(q); o = g[4]; g[0] += h[0]; g[1] += [tuple(v + o for v in t) for t in h[1]]; g[2] += h[2]; g[3] += h[3]; g[4] += h[4]
        for o in b.finish(): o.location = [v + w for v, w in zip(o.location, (*P[n], 0))]
    return P
def marks(i):
    for k, p in (('O', (0, 0, 0)), ('X', (100, 0, 0)), ('Y', (0, 100, 0))): bpy.ops.mesh.primitive_cube_add(size=1, location=p); o = bpy.context.object; o.name = o.data.name = f'{NAME}_Mark{k}_{i}'
def export(p): bpy.ops.export_scene.fbx(filepath=p, object_types={'MESH'}, path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', bake_anim=False, mesh_smooth_type='FACE', use_custom_props=False)
def facts():
    F = {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        a = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); W = np.array(o.matrix_world); a = a @ W[:3, :3].T + W[:3, 3]; o.data.calc_loop_triangles(); F[o.name] = (len(o.data.loop_triangles), a.min(0), a.max(0))
    return F
if what == 'kits': print(len(kits()) + 1 + bool(ARMY))
elif what == 'fbx':
    i = int(sys.argv[4]); P = kits(); p = f'{OUT}/Roblox/{NAME}_Kit_{i}.fbx' if i <= len(P) else f'{OUT}/Roblox/{NAME}_{"Ground" if i == len(P) + 1 else "Army"}.fbx'
    if i <= len(P):
        for n, (x, y) in P[i - 1].items():
            with bpy.data.libraries.load(f'{LIB}{n}.blend', link=False) as (a, b): b.collections = [n]
            for o in b.collections[0].all_objects: bpy.context.scene.collection.objects.link(o); o.parent is None and setattr(o, 'location', (o.location[0] + x, o.location[1] + y, o.location[2]))
            merge_materials()
    elif i == len(P) + 1: M.ground(water=getattr(M, 'water', 'water'))
    else: army()
    slim(); marks(i); bpy.context.view_layer.update(); a = facts(); export(p); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); bpy.context.view_layer.update(); c = facts(); bad = [k for k in a if k not in c or a[k][0] != c[k][0] or a[k][0] >= 20000 or max(np.abs(a[k][j] - c[k][j]).max() for j in (1, 2)) > .05 or (c[k][2] - c[k][1]).max() > 2000] + [k for k in c if k not in a]
    json.dump({k: [[round(float(x), 4) for x in v[1]], [round(float(x), 4) for x in v[2]]] for k, v in c.items()}, open(f'{OUT}/facts_{i}.json', 'w')); print(os.path.basename(p), 'parts', len(c), 'triangles', sum(v[0] for v in c.values()), 'largest', max(v[0] for v in c.values()), 'MB', round(os.path.getsize(p) / 1e6, 1), 'pictures', sum(q.size[0] > 0 for q in bpy.data.images), 'bad', len(bad), bad[:4], f'{time.time() - t0:.0f} s', flush=True)
elif what == 'lua':
    P = kits(); g = len(P) + 1; rnd = lambda v: ('%.2f' % v).rstrip('0').rstrip('.') or '0'; pc = [f'{n},{i + 1},{rnd(x)},{rnd(y)},{kind(n)}' for i, d in enumerate(P) for n, (x, y) in d.items()] + [f'{NAME}_Ground,{g},0,0,Ground'] + [f'Army_{c}_{k},{g + 1},{i % 8 * 16 + 20},{i // 8 * 16 + 20},Army' for i, (c, k) in enumerate(ARMY)]
    li = [f"{n}," + ','.join(rnd(v) for v in (*l[:4], l[4], *[c * 255 for c in l[5]])) for d in P for n in d for l in M.info[n].get('lights', [])]; pl = [','.join([n] + [rnd(v) for v in r]) for n, *r in M.L] + [f'{NAME}_Ground,0,0,0,0,1']; fold = lambda L: '[[\n' + '\n'.join(';'.join(L[i:i + 6]) for i in range(0, len(L), 6)) + '\n]]'
    s = open(H + '/build_scene.lua').read()
    for a, b in dict(NAME=NAME, KITS=str(g + bool(ARMY)), ARMY='true' if ARMY else 'false', PIECES=fold(pc), LIGHTS=fold(li), PLACES=fold(pl), SPAWN=', '.join(map(rnd, getattr(M, 'spawn', (0, 0, 3)))), NEON='{' + ', '.join(f'{k} = "{v}"' for k, v in bk.NEON.items()) + '}').items(): s = s.replace('@@' + a + '@@', b)
    open(f'{OUT}/Roblox/Build_{NAME}.lua', 'w').write(s); print('script', len(s), 'characters,', len(pl), 'places,', len(li), 'lamps')
    # ---- the scripts: numbers of all moves, the scene, one .rbxmx
    N = 32; f1 = lambda v: ('%.1f' % v).rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < .05 else ('%.1f' % v).rstrip('0').rstrip('.'); f2 = lambda v: ('%.3f' % v).rstrip('0').rstrip('.') if abs(v) > .0005 else '0'; v3 = lambda t: 'Vector3.new(' + ', '.join(f2(float(x)) for x in t) + ')'; o = ['-- the numbers of all moves of the soldiers and horses (made in Blender)', 'local Moves = { Frames = %d, Seat = %s, Rigs = {}, Man = {}, Horse = {} }' % (N, v3(riders.SEAT))]
    for nm, rig, piv, mv in (('Man', riders.MAN, (0, 0, 2), riders.MOVES), ('Horse', riders.HORSE, (0, 1.9, 3.2), riders.H_MOVES)):
        o.append(f'Moves.Rigs.{nm} = {{ Pivot = {v3(piv)}, Parts = {{\n' + '\n'.join(f'\t{{ Name = "{k}",' + (f' Up = "{u}",' if u else '') + f' Joint = {v3(j)} }},' for k, (u, j) in rig.items()) + '\n} }')
        for k, (sec, loop, fn) in mv.items():
            F = [fn(i / N) for i in range(N + 1)]; J = [q for q in rig if any(q in f for f in F)]; o.append(f'Moves.{nm}.{k} = {{ Time = {sec}, Loop = {"true" if loop else "false"},\n\tRoot = {{' + ','.join('{' + ','.join(f2(v) for v in f.get('Root', (0, 0, 0, 0))) + '}' for f in F) + '},\n' + '\n'.join(f'\t{q} = {{' + ','.join('{' + ','.join(f1(v) for v in f.get(q, (0, 0, 0))) + '}' for f in F) + '},' for q in J) + '\n}')
    moves = '\n'.join(o) + '\nreturn Moves\n'; L3 = lambda x, y, z=0: '{ ' + ', '.join(f2(float(v)) for v in (x, z, -y)) + ' }'; tn = {}; T = []
    for t in getattr(M, 'army', []): b = f"{'attack' if t['side'] == 2 else 'defend'}_{'rider_' if t['rider'] else ''}{t['kind']}"; tn[b] = tn.get(b, 0) + 1; h = float(M.height(A([t['x']]), A([t['y']]))[0]); T.append(f"\t\t{{ Name = \"{b}_{tn[b]}\", Side = {t['side']}, Team = \"{t['col']}\", Kind = \"{t['kind']}\", Move = \"{t['move'] if not (t['rider'] and t['move'] == 'Gallop') and t['move'] != 'March' else 'Stand'}\", Rows = {t['rows']}, Wide = {t['wide']}, Gap = {{ {t['gap'][0]}, {t['gap'][1]} }}, Rider = {'true' if t['rider'] else 'false'}, Flag = {'true' if t['flag'] else 'false'}, At = {L3(t['x'], t['y'], h)}, Turn = {f2(t['rz'])} }},")
    fov = lambda lens: 2 * math.degrees(math.atan(36 * 9 / 16 / 2 / lens)); SH = [f'\t\t{{ Name = "{n}", Time = {d}, From = {L3(*a)}, To = {L3(*b)}, Look = {L3(*c)}, LookTo = {L3(*e)}, Zoom = {fov(z):.1f} }},' for n, d, a, b, c, e, z in getattr(M, 'shots', [])]
    scn = f'-- troops, camera shots and weather of this map\nreturn {{\n\tWhere = Vector3.new(0, 0.5, 0), -- the middle of the map (the same as in the build script)\n\tWeather = "{getattr(M, "look", {}).get("weather", "Clear")}",\n\tMarch = {getattr(M, "march", 50)}, -- studs that the attackers walk\n\tCharge = {getattr(M, "charge", 50)}, -- studs that they run\n\tTroops = {{\n' + '\n'.join(T) + '\n\t},\n\tShots = {\n' + '\n'.join(SH) + '\n\t},\n}\n'
    R = dict(Moves=moves, Scene=scn, **{n: open(f'{H}/roblox/{n}.luau').read() for n in ('Settings', 'Weather', 'Army', 'Director', 'Client')}); os.makedirs(OUT + '/scripts', exist_ok=True); [open(f'{OUT}/scripts/{n}.luau', 'w').write(v) for n, v in R.items()]; c = [0]
    def item(cls, name, src=None, ctx=None, kids=''):
        c[0] += 1; assert src is None or (']]>' not in src and len(src) < 199000), (name, len(src)); return f'<Item class="{cls}" referent="RBX{c[0]:032X}"><Properties><string name="Name">{name}</string>' + (f'<ProtectedString name="Source"><![CDATA[{src}]]></ProtectedString>' if src is not None else '') + (f'<token name="RunContext">{ctx}</token><bool name="Disabled">false</bool>' if ctx is not None else '') + f'</Properties>{kids}</Item>\n'
    x = '<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">\n' + item('Folder', 'BattleScene', kids=''.join(item('ModuleScript', n, R[n]) for n in R if n != 'Client') + item('Script', 'Client', R['Client'], 2)) + '</roblox>\n'; open(f'{OUT}/Roblox/BattleScene.rbxmx', 'w').write(x); ET.fromstring(x); print('BattleScene.rbxmx', len(x) // 1024, 'KB, moves', len(moves) // 1024, 'KB, troops', len(T), 'shots', len(SH))
else:
    M.build(); show.add_people(M); slim(); sc = bpy.context.scene; bpy.context.view_layer.update()
    if what == 'glb':
        p = f'{OUT}/{NAME}.glb'; bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=16, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14, export_yup=True, export_apply=False, export_animations=False, export_cameras=False, export_lights=False, export_image_format='JPEG', export_jpeg_quality=82, use_visible=False)
    else:
        show.light_up(M, 1080, 1920, 32); q = M.shots[0]; show.aim(sc, 1080, 1920, q[2], q[4], q[6]); bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); p = f'{OUT}/{NAME}.blend'; bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
    print(os.path.basename(p), round(os.path.getsize(p) / 1e6, 1), 'MB', f'{time.time() - t0:.0f} s', flush=True)
sys.stdout.flush(); os._exit(0)
