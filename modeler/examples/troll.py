from rbx import *


@monster(height=18, view=(-28, 3, 0), attack='swing', heavy=1.5, club=True)
def Swamp_Troll(c):
    """heavy giant with a club. height = studs (a character is 5)"""
    c.r.seed(2)
    g = Giant(c, '#454a38', '#6d6a50', bulk=1.25, belly=.4, hunch=.9, arm=1.2, hand=1.35, foot=1.2, shoulder=1.15, neck=1.25, D='#3c3f30', grip=('R',))
    g.muscles(abs_=False, ribs=False)
    face(c, g, 'ogre', size=1.25, eyes='#ffb52e', glow='#ff9a1e', brow=.75, tusks=.55, ears='long')
    spikes(c, g, shoulders=3, arms=3, back=5)
    loincloth(c, '#33261a', k=1.25)
    weapon(c, g, 'club')
    skin(c, 'hide', warts=420, red='#5e3a30', blot='#20231a', blotk=.8, moss=('#3a4a1e', .8), dirt=('#1d1812', 1.3))
