from rbx import *


@building(view=(-28, 10))
def Small_Cafe(b):
    """street cafe with a flat above it. x = right, y = back, z = up; the front looks at -y"""
    w, d, h1, h2 = 24, 18, 11, 9.5                       # a character is 5 studs, so a floor is 9 to 11
    b.box(0, 0, 0, w + 1.2, d + 1.2, .5, 'stone')        # base
    with b.at(0, 0, .5):
        floors(b, w, d, 0, .3, 'planks_oak')
        four(b, w, d, h1, 'brick_red',
             front=[door(-7.5, 4.4, 8, 'paint:dgreen', style='glass'), win(4, 2.2, 13, 6.4, nx=4, nz=1, lit=True)],
             back=[win(0, 3, 4, 5)], left=[win(0, 3, 4, 5)], right=[win(0, 3, 4, 5)])
        with b.at(0, -d / 2): awning(b, 22, 10.4, 3.4, 1.7, 'dgreen', 'cream')
        with b.at(0, -d / 2 - .2, 10.9): board(b, 11, 2.1, 'CAFE', 'paint:cream', 'paint:dgreen')
        with b.at(0, 0, h1):
            band(b, w, d, 0, .6)
            floors(b, w, d, 0, .3)
            four(b, w, d, h2 + 2.6, 'plaster_cream',
                 front=[win(x, 5.0, 3.6, 5.4, cur='cloth:pink', shut='paint:dgreen') for x in (-7.5, 0, 7.5)],
                 back=[win(x, 5, 3.4, 5) for x in (-6, 6)], left=[win(0, 5, 3.4, 5)], right=[win(0, 5, 3.4, 5)])
            for x in (-7.5, 0, 7.5):
                with b.at(x, -d / 2 - .1, 4.0): flowerbox(b, 4, ('red', 'pink', 'white'))
            hip(b, w, d, h2 + 2.6, 7, 1.4, 'shingle', 'slate')
            chimney(b, 7, 3, h2 + 5, 6)
    pot(b, -11, -11.2, 0, .8, 1.2); pot(b, -4, -11.2, 0, .8, 1.2)
    table(b, 5, -13.5, 0, 3, 3, 2.6); bench(b, 5, -16, 0, 3); lamp_post(b, 11.5, -13)
    b.light(0, 0, 9, 1.2, 18)
