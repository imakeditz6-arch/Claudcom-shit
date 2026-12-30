#!/bin/bash
# make_scene.sh KIND OUT [PY] : all Roblox files of a battle scene (pieces, ground, army, scripts). KIND = fire ice desert snow green, or FILE.py:function
H="$(cd "$(dirname "$0")" && pwd)"; PY="${3:-$HOME/.rbx/py}"; N=$("$PY" "$H/scenefiles.py" "$1" "$2" kits | tail -1)
seq 1 "$N" | xargs -P 3 -I{} "$PY" "$H/scenefiles.py" "$1" "$2" fbx {} 2>&1 | grep "bad\|Error\|line "
"$PY" "$H/scenefiles.py" "$1" "$2" lua 2>&1 | tail -2; ls -la "$2/Roblox" | awk 'NF>8{print $5,$9}'
