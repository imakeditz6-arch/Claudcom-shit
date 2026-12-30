---
name: roblox-modeler
description: Makes high quality 3D models for Roblox with Blender, right inside the chat - houses, shops, castles, rooms, furniture, props, swords and other items, blocky characters with clothes and faces, anime hair, big realistic monsters with bones and animations, and whole ancient battle scenes with kingdoms, armies, film camera and weather. Gives .fbx and .glb files ready for Roblox Studio plus a preview picture. Use this skill whenever the person asks to make, model, build or change anything 3D for Roblox, Blender, a game, a map or a story video (for example "make me a cafe", "model a dragon", "I need a sword", "make hair for my character", "make 5 houses like this picture", "make an ancient war scene with an army"), also when they only send a picture and say "make this".
---

# Roblox modeler

You write a short Python file, the tools here turn it into a detailed textured model, check it and render a preview. You look at the preview, fix what is wrong, then export. Nothing here has to be modelled from zero: copy the nearest example and change it.

Paths below start in this skill's folder. Work in your own folder (for example `/home/claude/work`), because the skill folder may be read-only.

## 1. Set up (once per chat, 1-3 minutes)

```bash
bash scripts/setup.sh
```

It installs Blender as a Python module and prints the command that runs everything, `~/.rbx/py`. If it says "WITHOUT Blender", buildings, rooms and props still work (.glb files); items, monsters, hair and characters do not. Then tell the person that network access for code may be off (Settings > Capabilities) and carry on with what works.

If the command is stopped by a time limit, run it again in the background and look at the log: `nohup bash scripts/setup.sh > setup.txt 2>&1 &`

## 2. Pick the kind and read its page

| The person wants | Start from | Read first |
|---|---|---|
| house, shop, castle, any building | `examples/house.py`, `examples/castle_tower.py`, `examples/from_your_videos.py` (station, crane, cannon, motorbike, sign) | `references/buildings.md`, `references/materials.md` |
| room, furniture, stall, street prop | `examples/room.py`, `examples/props.py` | the same two |
| sword, axe, staff, shield, chest | `examples/items.py` | `references/items.md` |
| troll, demon, giant (two legs) | `examples/troll.py`, `examples/two_legged.py` | `references/monsters.md` |
| dragon, dinosaur, spider, snake, wolf ... | `examples/monsters/*.py` | `references/monsters.md` |
| hair | `examples/hair.py` | `references/hair_characters.md` |
| battle, army, war film, kingdom, ancient world (fire, ice, desert, snow, green) | `examples/battle_scene.py`, `examples/ancient_town.py` (whole town, no army) | `references/battle_scenes.md` |
| character with clothes and face | `examples/characters.py` | `references/hair_characters.md` |

Read only the page you need. For "how do I put it in Roblox" read `references/roblox_import.md`.

## 3. Write, look, fix

```bash
~/.rbx/py scripts/make.py work/my_house.py --quick          # 15-60 seconds, only a small picture
```

Open the picture and look at it properly before you say anything about it. Ask yourself: Would I know what this is without the name? Is something floating, cut off, inside out or in the wrong place? Is it big enough next to the 5-stud character? Is any side empty? Then fix and run again. Two or three rounds make the difference between "ok" and "wow", and quick rounds are cheap. The command also prints warnings with positions, and errors show the line in your file.

If the person sent a picture, compare your preview with it side by side: overall shape first, then colours, then small things.

## 4. Final files

```bash
nohup ~/.rbx/py scripts/make.py work/my_house.py --out=/mnt/user-data/outputs > log.txt 2>&1 &
sleep 45; tail -5 log.txt
```

Without `--quick` you get `NAME.fbx`, `NAME.glb` and `NAME.png`. A building needs about 1 minute, an item or character 1 minute, a monster 4-8 minutes (skin is sculpted and baked), so run it in the background and look at the log every 40 seconds. Do not start it twice.

Give the person the files, show the preview picture, and say in one or two short sentences what it is, how big it is in studs, and how to import it: Roblox Studio > Home > Import 3D > choose the .fbx. Be honest that it was checked in Blender, not in Roblox Studio.

## What good looks like

These rules come from a creator who used these tools for more than 500 models. They are the usual reasons why a model gets rejected:

- **Size.** 1 unit = 1 stud and a character is about 5 studs. Doors are 7.5-9 high, a floor 9-11, a small house 24 wide, a mansion 60+, a castle 100+. Too small is the most common complaint, so go bigger when unsure. Monsters are 2-6 times higher than a character.
- **Detail in three sizes.** Big shape, then medium pieces (window frames, roof edge, steps, chimney, signs), then small ones (handles, flower boxes, bricks, lamps). A box with a texture looks cheap.
- **Every side.** People walk around the model. Put windows on the back and the sides as well.
- **A story.** A cafe has tables, a menu board and a lamp; a farm has hay and a fence. Three to six props around the model make it alive.
- **3-5 colours that fit together.** One main colour, one second colour, wood or stone, one bright accent.
- **Realistic, dangerous monsters.** Not cute, not blocky: muscles, claws, teeth, wrinkles, old skin. No blood.
- **Characters stay blocky** like Roblox, all with the same height, hair close to the head and not bulky. Use the ready faces, do not draw your own eyes.
- **Under 20,000 triangles per part.** The tools split and check this for you.

## Working on a small plan

Messages can be limited, so make one good model per chat, tell the person what you are doing in short words, and send files as soon as they are ready. If someone asks for 20 things, make a list, finish the first two or three completely, send them, and go on when they say "continue". Do not print long logs or whole files in the chat; that uses up the conversation.

Talk in the language and style of the person, but keep names, signs and text inside models in English unless they ask for something else.
