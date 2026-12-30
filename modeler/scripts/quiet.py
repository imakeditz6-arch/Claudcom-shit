"""hides Blender's chatter, keeps our own lines and errors"""
import sys, re
BAD = re.compile(r'render\s+\||^Fra:|^Saved|Baking map|^Info:|FBX (version|export)|export finished|INFO |INFO: |^\s*$|^\d\d:\d\d')
for l in sys.stdin:
    if not BAD.search(l): sys.stdout.write(l); sys.stdout.flush()
