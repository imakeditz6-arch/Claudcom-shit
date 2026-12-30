# Blender on Claude's cloud computer

No PC needed. Claude installs Blender on its own computer and makes 3D models, pictures and short clips.

![Characters](roblox_assets/00_Pictures/Characters.jpg)

## Start prompt (every new chat)

In claude.ai, turn on **Code execution and file creation** in Settings first. Then paste this:

```
Use the skill in this repo: https://github.com/imakeditz6-arch/Claudcom-shit
Get it with git, read SKILL.md and follow it step by step. Install Blender on your own cloud computer, tell me when it is ready, then ask me: a 3D model, a picture or a short clip?
Use simple English and short messages.
```

## Claude, start here

Read `SKILL.md`. Do not download the whole repo (1 GB), only the parts in step 1 there. The models are downloaded by themselves when they are needed.

## What is in this repo

| Folder | What |
| --- | --- |
| `SKILL.md` | the guide for Claude |
| `modeler/` | the modelling kit: installs Blender, makes houses, castles, rooms, items, hair, characters, monsters and battle scenes for Roblox |
| `claude_blender.py`, `library.json` | the helper that loads the 611 ready models, and their list |
| `roblox_assets/` | characters, hair, clothes, buildings, places, towns, weapons, items, creatures, monsters, powers, 125 moves, 188 sounds |
| `monsters/` | big monsters and dragons as `.blend` files |
| `faces/`, `fonts/` | the faces of Inox, the caption font (SIL Open Font License) |

For story videos use [lol-lol-lol](https://github.com/imakeditz6-arch/lol-lol-lol). For Blender on a PC use [pc-shit](https://github.com/imakeditz6-arch/pc-shit).
