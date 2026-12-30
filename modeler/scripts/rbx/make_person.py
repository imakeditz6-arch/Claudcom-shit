import bk
def person(x=0, y=0, rz=0):
    """a plain blocky character, 5.1 studs tall, only for the picture"""
    b = bk.Kit('Scale_Character')
    with b.at(x, y, 0, rz):
        for s in (-1, 1): b.box(s * .5, 0, 0, .96, .98, .35, 'paint:white', .06); b.box(s * .5, 0, .35, .96, .96, 1.65, 'paint:navy', .06); b.box(s * 1.5, 0, 2.0, .94, .94, 1.55, 'paint:skinb', .06); b.box(s * 1.5, 0, 3.0, .98, .98, 1.02, 'paint:sky', .06)
        b.box(0, 0, 2.0, 2.0, 1.0, 2.0, 'paint:sky', .06); b.lathe([(0, 4.02), (.52, 4.02), (.62, 4.14), (.62, 5.1), (.52, 5.22), (0, 5.22)], 'paint:skinb', n=24); [b.ball(s * .2, -.60, 4.72, .055, .04, .11, 'paint:ink', 8, 6) for s in (-1, 1)]; b.beam((-.14, -.61, 4.44), (.14, -.61, 4.44), .03, .035, 'paint:ink', .01)
    return b
