---
name: blender-cloud
description: Installs Blender on Claude's own cloud computer and makes 3D models, pictures and short clips there, no PC needed. Has a modelling kit for Roblox (houses, castles, rooms, swords, characters, hair, monsters, battle scenes) and the owner's 611 ready models. Use it whenever the owner wants something in 3D or in Blender without a PC.
---
# Blender on Claude's cloud computer

## Talk to the owner
- Simple English, short messages, friendly. No technical words, no long logs.
- Everything in the project is in English only: names, signs, captions, files.
- Do not redo finished work. Say honestly what does not work.

## Start (once per chat)
1. Get this kit. Not the whole repo, it is 1 GB:
   ```bash
   git clone --depth 1 --filter=blob:none --sparse https://github.com/imakeditz6-arch/Claudcom-shit ~/repo
   cd ~/repo && git sparse-checkout set modeler faces fonts && cp -r ~/repo ~/kit && rm -rf ~/kit/.git && cd ~/kit
   ```
2. Install Blender (1 to 3 minutes): `nohup bash modeler/scripts/setup.sh > setup.txt 2>&1 &` then `sleep 60; tail -3 setup.txt`. It ends with "ready: Blender ...". Every script runs with `~/.rbx/py`.
   "WITHOUT Blender" means that this computer could not get it: houses, rooms and props still work, the rest does not. If downloads are blocked, the owner can allow package downloads in Settings (network access for code execution).
3. Ask: "What do we make: a 3D model, a picture or a short clip?"

Every message may start on an empty computer. If `~/kit` is gone, do the start again.

## A new model
Read `modeler/SKILL.md` and follow it (paths there start in `modeler/`). It has examples for houses, castles, rooms, items, hair, characters, monsters and battle scenes. First see if the model is already there (below).

## Ready models, pictures and scenes
`claude_blender.py` loads the 611 models with short commands. Its text at the top is the full list. Write a file and run it with `~/.rbx/py my.py`:
```python
import sys, os; sys.path.insert(0, os.path.expanduser('~/kit')); from claude_blender import *
new_scene('evening'); place('forest')      # around a house: lawn()
a = add('inox', 1.2, -1, turn=0); a.do('scared', 1, 60); a.face('shocked'); a.hold('katana')
w = add('werewolf', 1, 5); w.do('roar', 1, 60)
camera((1, (.4, -5.2, 1.2), (1.3, 1, 2.2)), (60, (.3, -5.8, 1.2), (1.3, 1, 2.5)), lens=30)
look(1, 40)            # small and fast: LOOK at the picture, fix, look again
picture('scare', 40)   # 1080x1920
```
- `find('word')` searches people, monsters, creatures, places, buildings, towns, weapons, items, hair, jackets and moves. Never build again what is there. The owner is **Inox** (`add('inox')`), with changing faces.
- In a scene everything is in metres: people 1.9 m, realistic monsters 4 to 18 m. The files themselves are in Roblox studs: for Roblox Studio give the original file, `get(BY['real_werewolf']['file'])` is its path.
- Trees and walls can stand between the camera and the person: look, then move the camera or the person.
- Copy finished files from `~/ClaudeBlender` to the place where the owner can download them (`/mnt/user-data/outputs` in claude.ai).

## Clips
This computer has no graphics card, so Blender needs a long time for every frame. Keep clips to 2 to 4 seconds, **draft first** (`video('name', 1, 60, draft=True)`, in the background), then ask **"720p or 1080p?"** Never 2K or 4K. Long commands may be stopped: make 20 frames at a time.
For a real **story video** with voice, captions and sounds use the fast story engine: https://github.com/imakeditz6-arch/lol-lol-lol (read "Claude, start here" there).

## Quality
People blocky, all the same height, hair close to the head, no self-drawn eyes. Monsters realistic and dangerous, no blood. Never low poly. Detail on every side. Look at every picture yourself, and fix at least two times, before you call it good.
