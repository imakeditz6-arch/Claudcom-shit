"""from rbx import *   gives every tool of the kit"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nob
from base import *
import base, bk
room = prop = building
KINDS = []; OPT = {}
if not nob.FAKE:
    _w = sys.argv[1] if len(sys.argv) > 1 and os.path.exists(sys.argv[1]) else ''; _s = open(_w).read() if _w.endswith('.py') else ''
    if '@monster' in _s: import monsters as _m; from monsters import *; KINDS.append((_m.MON, _m.build_monster))
    if '@item' in _s: import items as _i; from items import *; KINDS.append((_i.ITEMS, _i.build_item))
    if '@hair' in _s: import hair as _h; from hair import *; KINDS.append((_h.HAIRS, _h.build_hair))
    if '@character' in _s: import chars as _c; from chars import *; KINDS.append((_c.CHARS, _c.build_character))
    if '@battle' in _s or 'piece(' in _s or '.py:' in ''.join(sys.argv[1:2]) or 'RBX_OWN' in os.environ: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/battle'); import hook as _b; from hook import *; KINDS.append((_b.BATTLES, _b.build_battle))
