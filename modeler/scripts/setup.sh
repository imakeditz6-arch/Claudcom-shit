#!/bin/bash
# setup.sh : gets Python + Blender ready (about 1-3 minutes, 1.5 GB). Safe to run again. At the end it writes scripts/py, the command that runs everything.
H="$(cd "$(dirname "$0")" && pwd)"; W="${RBX_HOME:-$HOME/.rbx}"; [ -w "$HOME" ] || W=/tmp/rbx; mkdir -p "$W" || exit 1; L="$W/setup.log"; : > "$L"
LIBS="numpy scipy pillow opencv-python-headless scikit-image shapely matplotlib"
say() { echo "setup: $*"; }
ok() { "$@" -c "import bpy, numpy, scipy, cv2, skimage, shapely, PIL; print('blender', bpy.app.version_string)" 2>>"$L"; }
write() { printf '#!/bin/bash\nexport PYTHONWARNINGS=ignore RBX_CACHE="%s/cache" %s\n%s "$@"\n' "$W" "$2" "$1" > "$W/py"; chmod +x "$W/py"; cp "$W/py" "$H/py" 2>/dev/null; }
finish() { say "ready: $1"; say "run things with:  $W/py $H/make.py FILE.py --quick"; exit 0; }
[ -x "$W/py" ] && grep -q bpy_ok "$W/state" 2>/dev/null && ok "$W/py" >/dev/null && { cp "$W/py" "$H/py" 2>/dev/null; finish "Blender was already installed"; }
free=$(df -Pm "$W" | awk 'NR==2 {print $4}'); say "free disk space ${free} MB"
UV=$(command -v uv || true); if [ -z "$UV" ]; then python3 -m pip install -q --target "$W/uv" uv >>"$L" 2>&1 || python3 -m pip install -q --break-system-packages --target "$W/uv" uv >>"$L" 2>&1; [ -x "$W/uv/bin/uv" ] && UV="$W/uv/bin/uv"; fi
try() {   # python, blender version
  "$1" -c "import sys" 2>>"$L" || return 1; rm -rf "$W/site"; say "installing Blender $2 for $("$1" -V 2>&1) ..."
  if [ -n "$UV" ]; then "$UV" pip install -q --python "$1" --target "$W/site" "bpy==$2" $LIBS >>"$L" 2>&1; else "$1" -m pip install -q --target "$W/site" "bpy==$2" $LIBS >>"$L" 2>&1; fi || { rm -rf "$W/site"; return 1; }
  write "\"$1\"" "PYTHONPATH=\"$W/site\""; ok "$W/py" >>"$L" 2>&1 || { rm -rf "$W/site"; return 1; }; echo bpy_ok > "$W/state"; "$UV" cache clean >/dev/null 2>&1; return 0; }
if [ "$1" != "--no-blender" ] && { [ "${free:-9999}" -gt 1700 ] || [ -d "$W/site" ]; }; then
  P=$(command -v python3.13 || true); [ -n "$P" ] && try "$P" 5.3.1 && finish "Blender 5.3"
  P=$(command -v python3.11 || true); [ -n "$P" ] && try "$P" 5.0.1 && finish "Blender 5.0"
  if [ -n "$UV" ]; then "$UV" python install 3.13 >>"$L" 2>&1; P=$("$UV" python find 3.13 2>>"$L"); [ -n "$P" ] && try "$P" 5.3.1 && finish "Blender 5.3"; fi
  # Python 3.11 from the Ubuntu server, unpacked in its own folder (nothing in the system changes)
  B=http://archive.ubuntu.com/ubuntu/pool/universe/p/python3.11; A=$(dpkg --print-architecture 2>/dev/null || echo amd64); mkdir -p "$W/deb" "$W/py311"; good=1
  for n in libpython3.11-minimal libpython3.11-stdlib python3.11-minimal; do f="${n}_3.11.0~rc1-1~22.04.1_${A}.deb"; [ -s "$W/deb/$f" ] || curl -sfL --max-time 120 -o "$W/deb/$f" "$B/$f" 2>>"$L" || python3 -c "import urllib.request,sys; urllib.request.urlretrieve(sys.argv[1], sys.argv[2])" "$B/$f" "$W/deb/$f" 2>>"$L" || good=0; dpkg -x "$W/deb/$f" "$W/py311" 2>>"$L" || good=0; done
  rm -f "$W/py311/usr/lib/python3.11/sitecustomize.py"; [ $good = 1 ] && [ -n "$UV" ] && try "$W/py311/usr/bin/python3.11" 5.0.1 && finish "Blender 5.0"
  say "Blender could not be installed here (details: $L)."
fi
# without Blender: buildings, rooms and props still work and become .glb files
P=$(command -v python3); if ! "$P" -c "import numpy, scipy, PIL, matplotlib, shapely" 2>/dev/null; then if [ -n "$UV" ]; then "$UV" pip install -q --python "$P" --target "$W/lite" numpy scipy pillow shapely matplotlib >>"$L" 2>&1; else "$P" -m pip install -q --break-system-packages --target "$W/lite" numpy scipy pillow shapely matplotlib >>"$L" 2>&1; fi; fi
[ -d "$W/lite" ] && write "\"$P\"" "RBX_NO_BLENDER=1 PYTHONPATH=\"$W/lite\"" || write "\"$P\"" "RBX_NO_BLENDER=1"
"$W/py" -c "import numpy, scipy, PIL" 2>>"$L" && { echo lite > "$W/state"; finish "WITHOUT Blender. Buildings, rooms and props work (.glb files). Items, monsters, hair and characters need Blender"; }
say "failed. Look at $L"; exit 1
