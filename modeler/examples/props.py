from rbx import *


@prop(view=(-30, 14))
def Market_Stall(b):
    for x in (-3.6, 3.6):
        for y in (-1.6, 1.6): b.beam((x, y, 0), (x, y, 8 if y > 0 else 7), .35, .35, 'wood_oak')
    with b.at(0, 1.7, 7.9): awning(b, 8, 0, 4, 1.2, 'crimson', 'cream', frame=False)
    b.box(0, 0, 2.6, 8, 3.4, .25, 'wood_honey', .05); b.box(0, -1.6, .4, 7.4, .2, 2.2, 'wood_oak', .05)
    for i, c in enumerate(('red', 'orange', 'lime', 'yellow')):
        with b.at(-2.8 + 1.85 * i, -.4, 2.85): b.box(0, 0, 0, 1.6, 2.0, .5, 'wood_oak', .04); [b.ball(-.5 + .33 * (k % 4), -.65 + .42 * (k // 4), .55 + .06 * (k % 2), .2, .2, .19, 'paint:' + c, 14, 10) for k in range(16)]
    crate(b, -5, 1, 0, 1.8); barrel(b, 5.2, .6); sack(b, 5, -1.8, 0, .9)


@prop(view=(-28, 10))
def Treasure_Crystal(b):
    rock(b, 0, 0, .8, 2.6, 2.2, .85, 'stone_dark', 4); crystals(b, 0, 0, .9, 1.5, 'gem:cyan', 9, 2)
