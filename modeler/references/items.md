# Swords, weapons, shields, magic things, chests

```python
from rbx import *

@item(view=(-28, 8))
def Ice_Sword(b):
    ...
```

The item stands upright in the x-z plane: **the front looks at -y, the hand is at z = 0**, the blade goes up. A character is 5 studs, so a sword is 5-6 long, a dagger 2.5, a big axe or staff 6-7, a shield 3.5-4 high. Items get painted skin (scratches, dirt in corners, worn edges) by themselves when you export; the quick picture shows plain colours.

## Functions

```
b.blade(z0, z1, w, th=.07, mats=('steel', 'edge'), full=(.34, .22, 0, .72))   sharp blade from z0 to z1. w = half width: a function of 0..1, use taper(.27, .20, 1, .16) = (start, end, power, tip)
                                                                              c = function 0..1 -> sideways shift for curved blades: curve(-.5); full = groove (depth, half width, from, to)
b.relief(outline, profile, mat, y=0, rings=RR(.1), emat=None)                 thick flat shape with a round or sharp border: guards, wings, axe heads, shields
      profile: rnd_(h, r) round border, bevel(h, r) sharp border; h = half thickness, r = border width; use the same r in RR(r)
b.grip(z0, z1, r, mat='leather:brown')     grip2(b, z0, z1, r, mat, cap)      leather grip (grip2 also has metal ends)
b.coil(z0, z1, r, turns, mat)              cord around a handle               b.ito(z0, z1, a, b, mat)     Japanese wrap
b.horn(path, r0, r1, mat, ring=0)          bent horn, claw, thorn             b.crys((x,y,z), (dx,dy,dz), L, r, mat)   crystal
b.gemcut(x, y, z, r, mat)                  cut stone                          gem_(b, x, z, r, mat, rim='gold', y=.12) stone in a metal cup, front and back
b.rune(x, y, z, h, number, 'neon:cyan')    glowing sign                       b.tube, b.lathe, b.ball, b.box, b.cyl    like in buildings
shaft(b, z0, z1, r, mat='wood:walnut', cap='iron')  long handle               pommel(b, z, r, mat, gem)
filig(b, points, r, mat, outline)          thin gold curls on a relief        kata(b, wrap='cloth:red', L=5.2)         whole katana
dish(b, outline, mat, h=.3)                bulging shield plate               straps(b)                                straps on its back
bottle(b, profile, col, neon, zt, neck)    glass bottle with a glowing drink  AXE, bow(...)                            see the examples
```

Outlines (x, z): `both([half])` = right half mirrored, `shp([...])` = whole outline; a third value 1 keeps a sharp corner: `both([(0, 0, 1), (.4, .1), (.9, .5, 1)])`. `star(x, z, r, r2, 5)`, `circ(x, z, r)`, `flw(x, z, r)`. Move and turn: `mov(o, x, z)`, `rot(o, degrees)`. Outlines are shapely shapes: `.buffer(-.1)` makes a smaller one, good for inlays.

## Materials here (other names than buildings)

- metal, plain name: `steel edge dsteel bsteel gold rgold silver bronze iron copper red blue purple teal green rust white rose`. `edge` is the bright sharpened border, `dsteel` dark, `bsteel` black.
- `wood:` `leather:` `cloth:` `paint:` `lac:` (shiny lacquer) + brown tan black red blue green purple white navy crimson teal grey cream orange pink sky yellow oak walnut dark honey birch ash slate gold hot lime mint choco bark royal violet snow ink rose sand moss ice
- `neon:` cyan blue pink purple green lime red orange yellow white rose lava ice ..., `gem:` ruby emerald sapphire ... (copy the names used in `examples/items.py`)

## A strong design

1. One clear idea that you can read from far away (flames, leaves, bat wings, ice, gears).
2. A silhouette that is not a plain cross: curved guard, notches, layers.
3. Two metals + one grip colour + one glowing or gem accent. More colours look like a toy.
4. The middle of the guard is the place for the biggest detail, the pommel repeats it in small.
5. Look at the back as well: `y` positive is the back side, most helpers do both sides.
