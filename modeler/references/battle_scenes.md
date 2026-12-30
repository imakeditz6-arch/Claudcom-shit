# Ancient battle scenes (kingdoms, armies, film camera, weather)

One small file gives a whole place: castle, walls, village, river, mountains, two armies, camera shots, weather and all Roblox scripts. Start from `examples/battle_scene.py`.

```python
from rbx import *

@battle(kind='snow')                      # fire  ice  desert  snow  green
def Frozen_War(M):                        # M already holds the finished kingdom, change it here
    take_away(M, 'Catapult')
    M.on('Ice_Spire', -60, 20, 20)
    troop(M, 'navy', -150, 30, 120, rows=2, wide=5, kind='sword', move='Gallop', gap=(7, 13), rider=True)
    shot(M, 'Riders', 4, (-120, -6, 5), (-128, 4, 6), (-150, 30, 5))
```

`@battle(kind='desert', empty=True, size=(200, 160))` gives only the ground, sky and weather of that kingdom (size = half width, half depth), for your own place.

## Contents
1. Run it  2. The map  3. Place pieces  4. All pieces  5. Soldiers  6. Camera shots  7. Weather and light  8. What is in the Roblox files  9. Only one piece  10. Make it look like a film

## 1. Run it

```bash
~/.rbx/py scripts/make.py work/my_war.py --quick                 # 2 small pictures (shots 0 and 3), --shot=1,4 for others
nohup ~/.rbx/py scripts/make.py work/my_war.py --out=/mnt/user-data/outputs > log.txt 2>&1 &     # all pictures + Roblox files
```

The first run of a kingdom builds about 40 pieces and needs some minutes; they stay in the cache, so later runs only need the picture (about 1 minute). If a command is stopped by a time limit, start it again in the background, finished pieces are kept. Make **one** kingdom per chat on a small plan and send the first picture early.

## 2. The map

Studs, x = right, y = back (north), z = up. A piece with turn 0 looks to -y. The big kingdom is 840 x 660: castle on a hill at (0, 262), wall with gate on the line y = 150, battlefield from y = -90 to 130, defenders around y = 60 to 90 looking to -y, attackers around y = -58 looking to +y (turn 180), river with bridge at y = -104, camp of the attackers around y = -210, mountains outside.

## 3. Place pieces

```
M.on(name, x, y, turn, size)              stands on the ground, also on hills         M.put(name, x, y, turn, z, size)   you give the height
M.scatter([names], how_many, area, r)     random on free ground. area = rbox(x0, y0, x1, y1), r = distance
M.road([(x, y), (x, y)], width, 0, False, 'dirt')   then once M.close(3)              M.trail([(x, y), ...], width, 'dirt')   path over hills
take_away(M, 'Catapult', 'War_Tent')      take_away(M, 'Snowy_Pine', inside=(x0, y0, x1, y1))
M.box(name)['lo'], ['hi']                 size of a piece
```

## 4. All pieces

- **Castles and walls:** Castle Fire_Castle Ice_Castle Snow_Castle Desert_Castle Mountain_Castle · Ancient_Wall Ancient_Wall_Broken Ancient_Wall_Stairs Ancient_Wall_Tower Ancient_Gate · Fire_Wall Fire_Gate Fire_Tower · Ice_Wall Ice_Gate Ice_Tower · Fortress_Wall Fortress_Gate Fortress_Tower · Palace_Gate Lookout_Tower Palisade Palisade_Gate
- **Temples and monuments:** Stone_Temple Greek_Temple Pyramid_Temple Fire_Temple Ice_Temple Buried_Temple Great_Pyramid Battle_Arena Rose_Arena Victory_Arch Aqueduct Ancient_Obelisk Guardian_Lion Giant_Stone_Head
- **Homes:** Cottage_Thatch Cottage_Tall Cottage_Long Knight_Inn Blacksmith Windmill Village_Well · Snow_House Snow_House_Tall Snow_House_Long · Desert_House Desert_House_Tall
- **Ruins:** Ruined_House Ruined_Tower Old_Columns Desert_Ruins Desert_Tower_Ruin Desert_House_Ruin
- **War camp:** War_Tent Command_Tent Snowy_Camp_Tent War_Banner Wall_Banner Weapon_Rack Catapult Supply_Pile Spike_Barrier Camp_Fire Battle_Ground Hay_Bales Hay_Cart Wood_Fence Sign_Post (banner and tents take a colour: `War_Banner:navy`)
- **Bridges:** Wood_Bridge Stone_Bridge Snow_Bridge Ice_Bridge Lava_Bridge
- **Land:** Mountain_Sharp Mountain_Wide Mountain_Low (also `:snow` `:ice` `:fire`) Volcano Canyon_Mesa Sand_Dunes Cliff · caves Lava_Cave Ice_Cave Snow_Cave Desert_Cave Forest_Cave · Waterfall Frozen_Waterfall · Lava_River Lava_Lake Frozen_River Frozen_Lake Oasis Snow_Road Cracked_Ground
- **Nature:** Big_Oak Autumn_Tree Pine_Tree Small_Pine Snowy_Pine Snowy_Tree Palm_Tree Palm_Tree_B Cactus Burnt_Tree Burning_Tree Tall_Grass · Rock_Group Big_Rock Snow_Rocks Desert_Rocks Burnt_Rocks Burnt_Boulder Fire_Rocks · Ice_Crystals Fire_Crystals Ice_Spire

**Your own pieces:** write a normal `@building()` function in the same file (`references/buildings.md`) and use its name: `M.on('My_Tower', 40, 20)`.

## 5. Soldiers

`troop(M, colour, x, y, turn, rows, wide, kind, move, gap=(3.8, 4.4), rider=False, side=1)`; x, y = middle of the first row.

- colour: crimson navy royal green teal orange ink · kind: spear sword archer guard flag commander king
- move (on foot): Stand Guard March Charge Spear_Ready Attack Thrust Shield_Wall Cheer Shoot Point Kneel Fall · with `rider=True`: Stand Walk Gallop Rear, gap about (7, 13)
- side 1 = defenders, side 2 = attackers. In Roblox the button BATTLE lets side 2 march and charge at side 1, then they fight.

About 240 soldiers are good for pictures. In Roblox the script makes every troop smaller when there are more than `MaxSoldiers` (160).

## 6. Camera shots

`shot(M, name, seconds, from, to, look_at, look_at_end, lens)`: the camera goes slowly from `from` to `to`. lens 24-30 = wide, 35-45 = people, 60-85 = close-up. A film needs different sizes: one from far and high, one low behind the army, one hero shot from below, one close-up. `M.shots.clear()` first if you do not want the ready ones.

## 7. Weather and light

`M.look = dict(M.look, weather='Storm')` in the scene, or change it in Roblox. Names: Clear Sunset Night Fire Ash Ice Snow Blizzard Desert Sandstorm Rain Storm Fog. Each has its own light, air, colours and particles (embers, ash, snow, ice dust, sand, dust, rain, mist, leaves), Storm also has lightning. `M.look = dict(M.look, sun=((r, g, b), power, height, direction))` changes the light in the pictures.

## 8. What is in the Roblox files

`NAME/Roblox/`: `*_Kit_*.fbx` (pieces, each one time), `*_Ground.fbx`, `*_Army.fbx`, `BattleScene.rbxmx` (scripts), `Build_NAME.lua` (puts everything in its place). The steps for the person are in `HOW_TO_USE.txt`; tell them these 4 steps in your answer. Everything ends in `Workspace.NAME` with the folders Buildings, Street, Nature, Ground; the kits are in ServerStorage.

Scripts inside ReplicatedStorage.BattleScene: Settings, Scene (troops, shots), Moves, Army, Director (camera), Weather, Client. For a film: `_G.Battle.Start(1)`, `_G.Battle.Film("Castle")`, `_G.Battle.Weather.Set("Storm", 4)`, `_G.Battle.Army.Walk(_G.Battle.Troops["attack_sword_1"], 60, 7, "March", "Stand")`. The list is at the end of the script Client. Soldiers are only a picture for this player (no hit points, no damage).

## 9. Only one piece

```python
from rbx import *
@building()
def My_Gate(b): piece(b, 'Ice_Gate')
```
Then `make.py` like any building (.fbx + .glb).

## 10. Make it look like a film

One strong place in the picture (castle, volcano, temple), the army leads the eye there, mountains behind. Big things high and far, small things near the camera. Two colours against each other (navy and crimson). Keep the middle free for the fight. Look at every shot and check: is something in front of the camera, does a soldier stand in a tree, is the castle cut off?
