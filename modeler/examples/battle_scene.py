"""Whole ancient battle scenes: castle, walls, village, river, mountains, two armies, camera shots, weather.
~/.rbx/py scripts/make.py examples/battle_scene.py Frozen_War --quick          two small pictures (shot 0 and 3; --shot=1,4 for others)
~/.rbx/py scripts/make.py examples/battle_scene.py Frozen_War --out=DIR        all pictures + all Roblox files"""
from rbx import *

# 1. a finished kingdom with your own changes on top
@battle(kind='snow')
def Frozen_War(M):
    take_away(M, 'Catapult')                                    # remove pieces
    M.on('Ice_Spire', -60, 20, 20)     # M.on = stands on the hill, M.put = you give the height
    for x in (-24, 24): M.on('War_Banner:navy', x, 30)
    troop(M, 'navy', -150, 30, 120, rows=2, wide=5, kind='sword', move='Gallop', gap=(7, 13), rider=True)   # riders that come from the side
    shot(M, 'Riders', 4, (-120, -6, 5), (-128, 4, 6), (-150, 30, 5))

# 2. your own place from an empty field
@battle(kind='desert', empty=True, size=(200, 160))
def Desert_Duel(M):
    M.on('Rose_Arena', 0, 40)
    for x, y, a in ((-80, 60, 20), (84, 66, -25), (-96, -20, 60)): M.on('Desert_House', x, y, a)
    M.scatter(['Palm_Tree', 'Cactus', 'Desert_Rocks'], 40, rbox(-180, -140, 180, 140), 5)
    troop(M, 'teal', -22, -56, 90, 3, 6, 'spear', 'Guard')
    troop(M, 'orange', 22, -56, -90, 3, 6, 'sword', 'Guard', side=2)
    shot(M, 'Wide', 6, (-70, -150, 46), (-40, -130, 34), (0, 0, 10), lens=30)
    shot(M, 'Between', 4, (0, -122, 6), (0, -108, 7), (0, 30, 12), lens=26)
