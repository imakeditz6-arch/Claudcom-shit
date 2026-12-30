from rbx import *


@building(view=(-26, 10))
def Watch_Tower(b):
    """round stone tower. Openings on round walls use degrees: 0 = front, 90 = right side"""
    tower(b, 0, 0, 8, 26, 'ashlar', ops=[cdoor(0, 4.6, 8)] + [slit(a, z) for a in (-60, 60, 180) for z in (10, 18)], col='navy', rh=13, top='merlon', flag='crimson')
    for s in (-1, 1):
        with b.at(*pol(24 * s, 8.1)[:2], 0, 24 * s): torch(b, 0, 7.4)
    rocks(b, [(-9.5, 3, .5, 1.4, 1.2, 1.0), (9.6, -4.5, .4, 1.1, .9, .8), (10.6, -3.2, .3, .6, .6, .5)])
    path_(b, [(0, -9), (1.5, -13), (.5, -17)], 3)
    pine(b, 13, 5, 0, 17, 4.5); bush(b, -10, -4, 1, 2, 1.6, 1.4)
