# Buildings, rooms and props

Contents: 1 the idea, 2 the frame, 3 basic shapes, 4 walls, doors, windows, 5 roofs, 6 towers and castles, 7 signs, lamps, plants, props, 8 mistakes

## 1. The idea

```python
from rbx import *

@building(view=(-28, 10))        # view = (turn, height) of the first picture; use @room(open=True) for rooms, @prop() for small things
def My_Shop(b):                   # the function name becomes the file name
    ...
```

x = right, y = back, z = up. The front of every building looks at **-y**. z = 0 is the ground. Numbers are studs.

## 2. The frame: `b.at`

`with b.at(x, y, z, rz=0, rx=0, ry=0, k=1):` moves (and turns, and scales by k) everything inside the block. Build each part around its own 0,0,0 and move it there. Blocks can be inside each other.

Anything that hangs on a wall (sign, awning, lamp, flower box, ivy) is made for a wall whose front looks at -y. For the other sides turn the frame: front `rz=0`, right side `rz=90`, back `rz=180`, left side `rz=-90`, for example `with b.at(w/2, 0, 0, 90): win...`.

## 3. Basic shapes

```
b.light(x, y, z, e=1.0, r=14, col=(1, .82, .58))   # warm light; e = strength, r = reach in studs
b.box(x, y, z, w, d, h, mat, r=.05, grain=None)   # soft-edged box: x, y = middle, z = bottom
b.beam(p, q, w, h, mat, r=.04, up=(0, 0, 1), ext=0)   # soft-edged bar from p to q
b.lathe(prof, mat, x=0, y=0, z=0, n=20, sharp=38, a0=0, turn=360, sy=1)   # turn a (radius, height) line around z
b.cyl(x, y, z, r, h, mat, n=18, r2=None, ch=.04)   #
b.ball(x, y, z, rx, ry, rz, mat, n=14, m=8)   #
b.tube(path, r, mat, n=8, closed=False, cap=True)   # round wire or pipe along a path; r may be a list
b.sweep(prof, path, up, mat, closed=False, sharp=30, cap=True, inner=False)   # pull a profile (out, up) along a flat path with clean corners: mouldings, frames, gutters
b.plate(outline, t, mat, holes=(), side=None, back=None, uvrot=False)   # flat shape in the x-z plane with thickness: front at y=0 looks at -y, back at y=t. outline and holes are (x, z) lists
b.soft(outline, t, mat, r=.06)   # like plate, but with a soft front edge
b.sheet(fn, nu, nv, mat, both=True, t=.03, uv=None, look=None)   # cloth: fn(u, v) with u, v 0..1 gives a point
b.text(t, x, y, z, h, mat, depth=.16, font='LuckiestGuy', width=None, align='CENTER', bevel=.025)   # real 3D letters; h = height of the capitals, z = bottom line, front at y
```

Shapes made with `with b.at(...)` and a loop are often enough: `[b.box(x, 0, 0, .3, .3, 5, 'wood_oak') for x in (-4, 0, 4)]`.
Randomness: use `b.r.random()`, `b.r.uniform(a, b)`, so the model looks the same every time.

## 4. Walls, doors, windows

`four(b, w, d, H, mat, front=[...], back=[...], left=[...], right=[...])` makes four walls with real holes. The lists hold `win(...)` and `door(...)`. In them x = 0 is the middle of the wall and z = 0 its bottom. Keep 0.6 studs between openings and from the corners.
Door styles: `panel` (house), `half` (glass on top), `glass` (cafe), `shop`, `plank` (old wood), `lattice` (Japanese). `double=True` two leaves, `open_=70` open by 70 degrees, `round_=True` round top. Windows: `cur='cloth:pink'` curtains, `lit=True` warm light, `shut='paint:navy'` shutters, `nx, nz` number of bars.
For houses with a pointed roof give `gy=rise` (front and back get the triangle) or `gx=rise` (left and right).

```
four(b, w, d, H, mat, front=(), back=(), left=(), right=(), t=.7, gx=0, gy=0, inn='plaster_room', skin=None)   # four walls of a house. gx: gable height on the left and right walls, gy: gable height on front and back
wall(b, L, H, mat, ops=(), t=.7, inn='plaster_room', gable=0, side=None, skin=None)
win(x, z, w, h, col='paint:white', nx=2, nz=2, cur=None, lit=False, dark=False, sill='stone_white', top=None, shut=None, box=None, round_=False, case=True, mid=True, rise=None, casek=1.0, sashc=None, topm=None, open_=.55)   # window. top: None, 'stone', 'hood', 'brick:<texture>'; shut: shutter colour; box: flower list
door(x, w=4.2, h=7.7, col='paint:navy', frame='paint:white', style='panel', side=1, transom=0, open_=0, double=False, sill='stone', top=None, case=True, z=0, back=None, topm=None, round_=False, num=None)   # door hole with frame; every leaf is its own part with the pivot on the hinge
curtain(b, w, h, y, col, open_=.55, z=0, tie=True)
shutter(b, x, w, h, col, z=0)
baywin(b, x, z, w, h, d=1.7, col='paint:white', base='paint:white', roof='metal:verdigris', cur='cloth:cream', nz=2)   # window that sticks out, with its own little roof
dormer(b, x, y, z, w, h, rise, D, mat, kind, col, wn, trim='paint:white', skin=None, ov=.45)   # small roof window; y = front, D = how deep it goes into the roof
nook(b, x, z, w, h, y=0, round_=True, frame='stone_white', bars='wood_dark', lit=True, nx=2, nz=3, fw=.5, out=.42, rise=None)   # window that sits on a wall (no hole needed): thick frame, bars, glass
roundwin(b, x, z, r, y=0, frame='wood_dark', glass='glow', bars=2)   # round window: ring, glass and bars
glasswall(b, w, h, nx, nz, col='metal:dark', f=.24, z=0, y=0, base=0, inn=None, d=.4)   # big shop window wall
floors(b, w, d, z, t=.4, top='planks_oak', under='plaster_room')
timber(b, L, H, xs=(), zs=(), braces=(), mat='wood_dark', w=.55, y=0, t=.22)   # wooden beams on a wall: xs upright posts, zs lying beams, braces = (x0, z0, x1, z1)
siding(b, L, H, col, skip=(), gable=0, e=.56)   # wooden boards over a wall; skip = list of (x0, z0, x1, z1)
band(b, w, d, z, h=.5, out=.16, mat='stone_white')
cornice(b, w, d, z, mat='stone_white', prof=..., k=1.0, dent=0)
quoins(b, w, d, z0, z1, mat='stone_white', big=1.5, small=1.0, h=.86)
```

## 5. Roofs

`gable` = ridge along x (its triangles are left and right: use `gx=rise` in `four`, and rise for both the same). `hip` = four slopes, always closed, the safest. `shed` = porch. `parapet` = flat roof with a low wall. `cone` and `pyramid` = towers. kind: `shingle` (flat pieces) or `kawara` (round Japanese tiles). `col` is one of the `roof:` colours without the word roof: `'slate'`, `'clay'`, `'rosy'` ... Glass houses and straw huts: `b.box` or `b.lathe` with `glass` or `thatch`.

```
gable(b, L, D, z, rise, ov=1.2, kind='shingle', col='slate', trim='paint:white', soffit=None, eave=None, cap=.34, gut=True, rafters=False, th=.34, sidesw=(1, 1))   # roof with the ridge along x over a house L wide and D deep
hip(b, L, D, z, rise, ov=1.2, kind='shingle', col='slate', trim='paint:white', cap=.3, gut=True, th=.3, brackets=0)   # roof with four sides
shed(b, L, D, z, drop, kind='shingle', col='slate', trim='paint:white', ov=.4, th=.26, ceil=True)   # porch roof that leans on a wall at y=0 and goes to y=-D
parapet(b, w, d, z, h, mat, cope='stone_white', t=.7, floor='stone_dark')
cone(b, prof, col, kind='shingle', e=.85, w=1.05, soffit='wood_dark', x=0, y=0, z=0, trim=None, tip=True)   # round roof; prof = (radius, height) points from the edge to the tip
pyramid(b, w, z, h, col, kind='shingle', ov=.9, trim='wood_dark', flare=.0)   # square roof, all four sides meet at one point
chimney(b, x, y, z, h, w=2.4, mat='brick_red', pots=2, snow=False)
gutter(b, p, q, mat='paint:white', down=())   # half round gutter from p to q with down pipes (list of 0..1, ground height)
ridge(b, p, q, kind, col, r=.34, ends=True)   # caps on the ridge
snowcap(b, L, W, t=.55, seed=0, mat='paint:snow')   # soft snow blanket L x W, lying in the x-y plane
icicles(b, p, q, n, L=(.4, 1.2))
```

## 6. Towers and castles

On round walls the x of an opening is **degrees**: 0 = front, 90 = right. `pol(deg, r)` gives the point on a circle.

```
tower(b, x, y, r, H, mat, ops=(), col='navy', rh=9, top='merlon', z=0, base=True, cope='stone', drum=3.4, r1=None, flag=None, jamb='stone')   # castle tower; top: merlon (battlement and small roof), roof (roof only), open (battlement only)
rwall(b, r, H, mat, ops=(), t=.8, r1=None, n=40, inn='plaster_room', jamb='stone_white', seam=180, jw=.42)   # round wall with real holes. op.x = degrees from the front; r1 = radius at the top
slit(x, z, w=.9, h=3.6, lit=True)
cdoor(x=0, w=4.4, h=8.4, col='wood_walnut', **k)
merlons(b, p, q, z, mat, t=.9, h=1.7, base=1.5, cope='stone', gap=3.0, ends=True)   # battlement on a straight wall, p and q = (x, y) of the outside edge
rmerlons(b, r, z, mat, t=.9, h=1.7, base=1.5, n=None, cope='stone', corb=True, out=.6)   # battlement ring of a round tower
corbels(b, L, z, mat, d=.6, gap=1.3)
arcb(b, r0, r1, z, h, a0, a1, mat, n=4, r=.05)   # block that follows a circle, angles in degrees from the front
pol(deg, r, z=0)   # point on a circle; 0 degrees = front (-y), + goes to the right
banner(b, x, z, w, h, c1='crimson', c2='amber', y=0, em='star', cut=True)   # long cloth banner with a gold rod; z = top
torch(b, x, z, y=0, k=1.0, on=True, c=('orange', 'yellow'))   # torch on a wall
flagpole(b, x, y, z, h, c='crimson', w=3.4, fh=2.0, c2=None, side=1)
pennant(b, x, y, z, h=2.6, w=2.6, c='crimson')
disc(b, r, z, h, mat, n=48, x=0, y=0)
```

## 7. Signs, lamps, plants, props

```
steps(b, w, n, h, run=.95, mat='stone', y=0, cheek=None)   # stairs that come out of the wall at y and go to -y; h = full height
column(b, x, y, z, h, r=.42, mat='paint:white', square=False, flutes=False)
rail(b, p, q, h=2.6, mat='paint:white', kind='turned', gap=.62, post=True)   # railing from p to q (floor points)
rails(b, pts, h=2.6, mat='paint:white', kind='turned', gap=.62)   # railing along several points, one post per corner
picket(b, p, q, h=2.7, mat='paint:white', gap=.58)
awning(b, w, z, d=3.2, drop=1.5, c1='red', c2='white', n=None, curve=0, val=.62, y=0, plain=False, frame=True)   # striped cloth roof over a shop window, z = height at the wall
board(b, w, h, text, back='paint:cream', ink='paint:crimson', frame='wood_red', y=0, t=.34, font='LuckiestGuy', th=None, lamps=0, star=None)   # shop sign with a frame and 3D letters, bottom at z=0
star_(b, x, y, z, r, mat, t=.14, k=.45)
hang_sign(b, x, z, text, back, ink, w=2.6, h=2.0, d=.3, side=1)   # sign that hangs on an arm, square to the wall
wall_lamp(b, x, z, y=0, mat='metal:iron')
lantern(b, x, y, z, r=.62, h=1.3, c1='paint:white', c2='paint:red')
bulbs(b, p, q, n, sag=.6, r=.13, cols=('lamp',))
bush(b, x, y, z, rx, ry, rz, n=90, mat='leaf:leaf', L=.55, core='leaf:dleaf', seed=None)   # leafy ball
flower(b, x, y, z, r=.22, mat='leaf:petalr', mid='paint:amber', n=6, tilt=None)
bed(b, w, d, z, cols, dens=5, h=.55, leafk='leaf:leaf')   # flowers and leaves in a rectangle around x=0, y=0
flowerbox(b, w, cols, mat='wood_honey')
pot(b, x, y, z=0, r=.6, h=1.0, mat='roof:clay:3', kind='bush', cols=('red',), k=1.0)
cherry(b, x, y, z=0, h=13, R=6.5, n=1500, mats=('leaf:sakura', 'leaf:sakura', 'leaf:sakura2'), L=.62, seed=3)   # tree with a bent trunk, branches and petals or leaves
clock(b, x, z, r, rim='metal:iron', y=0, h=10, m=9, face='paint:white')   # clock face on a wall with 3D hands
lamp_post(b, x, y, z=0, h=11, side=0)   # street lamp; side = 0 lantern on top, 1 / -1 arm like in the video
cloth_sign(b, w, h, cols, n=5, mat='cloth:navy', text=None, ink='paint:white')   # short door curtain in strips
loaf(b, x, y, z, k=1, c='leaf:crust')
baguette(b, x, y, z, k=1, rz=0)
bun(b, x, y, z, k=1, c='leaf:crust', top=None)
croissant(b, x, y, z, k=1)
donut(b, x, y, z, k=1, c='leaf:icing', rx=0)
cupcake(b, x, y, z, k=1, c='leaf:icing')
cake(b, x, y, z, k=1, c='leaf:icing', c2='paint:white')
basket(b, x, y, z, r=.6, h=.45, fill=None)
books(b, w, row=0, h=1.15, d=.8)
ball(b, x, y, z, k=1, c=('red', 'white'))
bear(b, x, y, z, k=1, c='tan', bow='red')
robot(b, x, y, z, k=1, c='sky', c2='red')
blocks(b, x, y, z, k=1)
car(b, x, y, z, k=1, c='red')
pinwheel(b, x, y, z, k=1, cols=('red', 'yellow', 'sky', 'green'), stick=1.2)
camera_(b, x, y, z, k=1, c='ink')
photo(b, x, y, z, w=.9, h=1.1, kind='sea', frame='metal:brass', lean=-8)
heart_(b, r, mat, t=.06)
shelves(b, w, h, n, fn, d=1.1, mat='wood_honey', z=0, back=None, y=0)   # open shelf: n boards, fn(b, width, row) fills them
bucket(b, x, y, z, cols, r=.42, h=.75, mat='metal:steel')
icecone(b, x, y, z, k=1, cols=('paint:pink', 'paint:cream', 'paint:brown'))
flame(b, x, y, z, k=1.0, c=('orange', 'yellow'))
barrel(b, x, y, z=0, r=.95, h=2.5, lying=0, mat='wood_oak', hoop='metal:iron', rz=0)
crate(b, x, y, z=0, s=2.0, rz=0, mat='wood_oak', f='wood_walnut')
sack(b, x, y, z=0, k=1.0, col='tan', open_=None)
rock(b, x, y, z, rx, ry, rz, mat='stone_dark', seed=1, n=16, m=10, rough=.22, flat=True)   # natural stone: a ball pushed in and out
rocks(b, L, mat='stone_dark')
wheel(b, x, y, z, r, w=.4, sp=10, mat='wood_walnut', rim='metal:iron', rz=0)   # wagon wheel, stands upright; axle along y
ivy(b, P, w=1.0, dens=9, mats=('leaf:leaf', 'leaf:dleaf', 'leaf:leaf'), L=.55, y=-.12)   # climbing plant on a wall (front at -y): P = line of (x, z) points
path_(b, pts, w=3.2, mat='stone', seed=3)   # stepping stones
pine(b, x, y, z=0, h=13, r=4.2, n=6, snow=False, mats=('leaf:dleaf', 'leaf:dleaf', 'leaf:leaf'))
tree(b, x, y, z=0, h=13, R=6.5, n=1300, mats=('leaf:leaf', 'leaf:leaf', 'leaf:dleaf'), seed=3, L=.75)
grass(b, L, h=.9, n=9, mats=('leaf:grassy', 'leaf:leaf'))
mush(b, x, y, z=0, r=1.0, h=1.4, cap='paint:hotred', dot='paint:white', stem='paint:cream', nd=9, lean=0)
crystal(b, x, y, z, h, r, c='gem:cyan', rx=0, rz=0, n=6)
crystals(b, x, y, z, k=1.0, c='gem:cyan', n=7, seed=1)
ladder(b, p, q, w=1.6, mat='wood_oak', gap=1.0)
chain(b, p, q, sag=.5, r=.12, mat='metal:iron', L=.42)
neon(b, t, x, y, z, h, c='pink', font='FredokaOne', width=None, back=None)   # glowing letters
ntube(b, P, c='pink', r=.09, closed=False)
nrect(b, x, z, w, h, y=0, c='pink', r=.09)
hang_lamp(b, x, y, z, L=1.0, c='metal:iron', k=1.0, e=1.2)   # old lantern on a chain; z = top
bench(b, x, y, z=0, w=5, rz=0, mat='wood_oak', back=False)
table(b, x, y, z=0, w=4, d=2.4, h=2.4, mat='wood_oak', rz=0)
hay(b, x, y, z=0, w=3.2, d=1.7, h=1.6, rz=0)
fence(b, p, q, h=3.0, mat='wood_oak', gap=5.0, n=2)   # farm fence
car_sign(b)
cloud_smoke(b, x, y, z, n=5, k=1.0, mat='paint:lgrey')
log(b, p, q, r, mat)
```

## 8. Mistakes that happen often

- Things on the wall sit inside the wall: the front wall of `four(b, w, d, ...)` has its outside at y = -d/2, so use `b.at(0, -d/2, z)`.
- A second floor needs its own `with b.at(0, 0, h1)`; put `floors(...)` between the storeys and `band(...)` or `cornice(...)` over the seam.
- Text is behind a board: letters stand in front of y, so move the board back or the text forward by 0.1.
- Lights: `b.light(x, y, z, e, r)` near lamps and in rooms; windows with `lit=True` glow.
- Leaves and roof tiles cost the most triangles. Under 60,000 for a house and 250,000 for a castle is fine.
