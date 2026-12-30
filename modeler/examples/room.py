from rbx import *


@room(view=(26, 24), open=True)
def Bedroom(b):
    """a room without a front wall, so a camera can look in. open=True shows it from the inside"""
    w, d, h = 20, 16, 10
    b.box(0, 0, 0, w, d, .4, 'planks_honey', .02)                                     # floor, top at z = .4
    with b.at(0, d / 2, .4, 0): wall(b, w, h, 'plaster_sky', [win(3.5, 3, 5, 5, cur='cloth:pink', lit=True)], inn='plaster_sky')      # back wall, front looks at -y
    with b.at(-w / 2, 0, .4, -90): wall(b, d, h, 'plaster_sky', [door(-3, 4.2, 7.7, 'paint:white')], inn='plaster_sky')              # left wall
    b.box(0, d / 2 - .45, .4, w - .8, .2, .6, 'paint:white')                          # skirting board
    with b.at(3.5, 3.2, .4):                                                          # bed 5 x 8
        b.box(0, 0, 0, 5.2, 7.6, 1.0, 'wood_honey', .1); b.box(0, 3.9, 0, 5.4, .4, 4.0, 'wood_honey', .15); b.box(0, -.1, 1.0, 4.9, 7.3, .8, 'paint:white', .3)
        b.box(0, -1.2, 1.35, 5.2, 5.2, .7, 'cloth:rose', .3); [b.box(x, 2.6, 1.7, 2.0, 1.3, .55, 'cloth:white', .27) for x in (-1.15, 1.15)]
        bear(b, 0, 1.5, 2.1, .8)
    with b.at(8.2, 6, .4): b.box(0, 0, 0, 2.2, 2.2, 2.4, 'wood_honey', .08); b.box(0, -1.12, 1.3, 1.8, .1, .8, 'paint:white', .03); b.ball(0, -1.2, 1.7, .1, .1, .1, 'metal:brass'); b.lathe([(0, 2.4), (.4, 2.4), (.1, 2.6), (.1, 3.4)], 'metal:brass'); b.lathe([(.75, 3.2), (.45, 4.2)], 'lamp'); b.light(0, -.3, 3.7, .7, 9)
    with b.at(-5, 6.6, .4): shelves(b, 5, 6.4, 4, books, 1.3)                         # book shelf
    with b.at(-6.8, -4.2, .4, 90): table(b, 0, 0, 0, 5, 2.4, 2.9); b.box(0, .5, 2.9, 2.4, .2, 1.5, 'paint:ink', .06); b.box(0, .38, 3.05, 2.2, .06, 1.2, 'neon:cyan', .02); b.box(0, -.4, 2.9, 1.8, .6, .1, 'paint:lgrey', .04)
    b.lathe([(0, .4), (4.2, .4), (4.2, .5), (0, .52)], 'cloth:lilac', 0, -2.2, 0, 48)     # round carpet
    pot(b, -8.4, 6.3, .4, .7, 1.1)
