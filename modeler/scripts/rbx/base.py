"""shared parts of the second building pack"""
from more import *
BUILD = {}
def building(**opt):
    def deco(f): BUILD[f.__name__] = f; f.opt = opt; return f
    return deco
def floors(b, w, d, z, t=.4, top='planks_oak', under='plaster_room'): b.box(0, 0, z, w - .3, d - .3, t, top, .01)
def log(b, p, q, r, mat): b.tube([p, q], r, mat, 12); d = unit(A(q, float) - A(p, float)); [b.tube([A(c, float) + d * s * -.02, A(c, float) + d * s * .03], r * .84, 'paint:tan', 12) for c, s in ((p, -1), (q, 1))]
def slit(x, z, w=.9, h=3.6, lit=True): return win(x, z, w, h, 'wood_dark', 1, 3, round_=True, case=False, sill=None, lit=lit, dark=not lit)
def cdoor(x=0, w=4.4, h=8.4, col='wood_walnut', **k): return door(x, w, h, col, 'stone', 'plank', round_=True, case=False, back='paint:slate', **k)
def disc(b, r, z, h, mat, n=48, x=0, y=0): b.lathe([(0, z), (r, z), (r, z + h), (0, z + h)], mat, x, y, 0, n)
def tower(b, x, y, r, H, mat, ops=(), col='navy', rh=9, top='merlon', z=0, base=True, cope='stone', drum=3.4, r1=None, flag=None, jamb='stone'):
    """castle tower; top: merlon (battlement and small roof), roof (roof only), open (battlement only)"""
    with b.at(x, y, z):
        if base: b.lathe([(0, 0), (r + .9, 0), (r + .8, 1.4), (r + .1, 2.6), (r - .3, 2.6)], 'cobble', n=40)
        rwall(b, r, H, mat, ops, .9, r1, 40, 'plaster_room', jamb); r = r1 or r; b.lathe([(r - .02, 0), (r + .22, .05), (r + .22, .5), (r - .02, .6)], cope, 0, 0, H * .55, 40)
        if top != 'roof': rmerlons(b, r, H - .3, mat, cope=cope); disc(b, r - .3, H - .2, .5, 'stone_dark')
        if top == 'merlon': rwall(b, r - 1.2, drum, mat, [slit(a, .7, .8, 1.9) for a in (0, 90, 180, 270)] if drum > 3 else [], .6, n=32, jamb=None, seam=135) if drum else None; cone(b, [(r - .1, H + drum - .1), (r * .72, H + drum + rh * .26), (r * .34, H + drum + rh * .62), (0, H + drum + rh)], col)
        if top == 'roof': b.lathe([(r - .1, H - .7), (r + .5, H - .35), (r + .5, H)], cope, n=40); cone(b, [(r + 1.0, H - .1), (r * .74, H + rh * .26), (r * .34, H + rh * .62), (0, H + rh)], col)
        if flag: pennant(b, 0, 0, (H + (drum if top == 'merlon' else 0) + rh + 1.6) if top != 'open' else H + 1, c=flag)
