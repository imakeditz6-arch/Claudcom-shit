"""two more faces for the two-legged monster kit"""
from rbx import *


@monster(height=17, attack='claws', goat=True)
def Horned_Demon(c):
    c.r.seed(5)
    g = Giant(c, '#4a1712', '#6a2a1e', bulk=1.1, belly=0, hunch=.35, arm=1.1, hand=1.2, foot=1.1, shoulder=1.2, neck=1.1, D='#2a0d0a')
    g.muscles()
    face(c, g, 'demon', size=1.15, eyes='#ffd21e', glow='#ff7a12', horns='bull', ears='long', teeth=1.1)
    wings(c, '#3a0f0c', '#1c0a08'); tail_(c, 1.1); spikes(c, g, shoulders=3, arms=3, back=6, knees=2)
    loincloth(c, '#1d1512', belt='iron')
    skin(c, 'lava', hot='#ff5a14')


@monster(height=15, attack='swing', club=True)
def Ghoul_King(c):
    c.r.seed(8)
    g = Giant(c, '#5d5a4c', '#77705c', bulk=.72, belly=0, hunch=.3, arm=1.1, hand=1.15, foot=1.1, shoulder=1.05, neck=.85, D='#4a4032', grip=('R',))
    g.muscles()
    face(c, g, 'skull', size=1.1, eyes='#5ad1ff', glow='#3ab8ff', horns='short', nose='skull')
    spikes(c, g, shoulders=4, back=5); loincloth(c, '#23202c', belt='gold'); weapon(c, g, 'sword', 1.15)
    skin(c, 'hide', red='#6a5a44', wr=1.3)
