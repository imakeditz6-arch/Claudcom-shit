# Monsters

They are sculpted from soft shapes, become a game mesh (each part under 20,000 triangles), get baked skin pictures, bones and six moves (Idle, Walk, Attack, Roar, Hurt, Defeat). `--quick` shows the shape and the colours in about 30 seconds, without skin detail. The full build takes 4-8 minutes: run it in the background, only when the quick look is good.

## Two legs: troll, demon, giant, ghoul, golem

Copy `examples/troll.py` or `examples/two_legged.py` and change the numbers.

```python
@monster(height=18, view=(-28, 3, 0), attack='swing', heavy=1.5, club=True)
def Name(c):
    c.r.seed(2)                                    # other number = other small details
    g = Giant(c, '#454a38', '#6d6a50', bulk=1.25)  # skin colour, belly colour
    g.muscles(); face(c, g, 'ogre'); skin(c, 'hide')
```

- `@monster`: `height` in studs (a character is 5: 12 = big, 18 = giant, 30+ = titan). `attack`: `claws`, `slam`, `swing` (weapon), `pounce`. `heavy` 1 = quick, 1.5 = slow and heavy. `club=True` with a weapon in the hand. `goat=True` together with `Giant(..., legs='goat')` for animal legs.
- `Giant(c, skin, belly_colour, bulk, belly, hunch, arm, hand, foot, shoulder, neck, thin, legs, claws, fingers, D, grip)`: 1 = normal for most. bulk .6 thin ... 1.4 fat, `hunch` 0..1 bent forward, `belly` 0..1, `D` colour of hands and feet, `grip=('R',)` closed fist for a weapon.
- `g.muscles(abs_=True, veins=True, ribs=True)`
- `face(c, g, kind, size, eyes, glow, brow, jaw, teeth, gape, tusks, horns, ears, nose, chin, third_eye)`: kind `ogre` wide and heavy, `demon` sharp, `skull` thin skin over bone, `beast` long wolf mouth. `eyes='#ffb52e'`, `glow='#ff7a12'` makes them shine. horns `ram bull up back short curl`, ears `long small torn wolf`, nose `wide sharp skull`, `tusks` 0..1.5, `chin` = number of spikes, `gape` .2 closed ... .5 wide open.
- `spikes(c, g, shoulders=3, arms=3, back=6, knees=2)` numbers = how many
- `tail_(c, 1.1, tip='claw')`, `wings(c, skin, bone, size)`, `loincloth(c, colour, belt='leather'|'iron'|'gold'|'bronze')`, `weapon(c, g, 'club'|'sword'|'axe'|'hammer', L=1)`
- `skin(c, kind)`: `hide` (warts=0..500, red=, blot=, blotk=, wr= wrinkles, moss=('#3a4a1e', .8), dirt=), `scales` (rad=.05), `fur` (cols=(dark, middle, light)), `stone` (kind=, glow=, moss=), `lava` (hot='#ff5a14')
- `fur_(c, cols, L=.3)` adds real hair on back, shoulders and arms.

## Other animals

`examples/monsters/` holds complete ones. Copy the nearest file, then change sizes, colours, horns, spikes and scales. Keep the bone names, because the moves use them.

| file | moves= | good base for |
|---|---|---|
| tyrant_rex.py | rex | dinosaurs, two-legged lizards |
| black_dragon.py | dragon | dragons, winged beasts |
| ancient_hydra.py | hydra | many heads |
| river_crocodile.py | croc | crocodile, lizard, low four-legged |
| giant_spider.py | spider | spiders, crabs, insects |
| giant_serpent.py | serpent | snakes, sea monsters, worms |
| werewolf.py | two | wolf, bear, big cat people |
| fire_demon.py, cave_troll.py, mutant_brute.py, pale_stalker.py | two | more two-legged ideas |
| stone_titan.py, tomb_guardian.py | two | golems, armoured giants |

Shapes inside those files: `c.cap(a, b, ra, rb, colour, bone, k)` round limb, `c.ell(centre, (rx, ry, rz), colour, bone, k)` egg, `sub=True` cuts away, `k` = how softly it melts into its neighbours, `with c.fine():` only sculpts the skin, `c.rhorn(path, r, bone)` horn, `c.claw`, `c.tooth`, `c.reye(centre, look, r, bone, iris=(a, b), slit=True)` wet eye. Coordinates: front = -y, up = z.

## What makes it dangerous

Low heavy brow with small shining eyes, open mouth with uneven teeth, forward leaning head, long arms and claws, asymmetry (one broken horn, scars), dark skin with one warm colour. Bright colours, big round eyes and smooth skin make it cute. No blood or gore.
