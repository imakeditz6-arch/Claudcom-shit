# Hair and characters

## Hair

```python
@hair()
def My_Hair():
    start(1, RX=.84, ZT=1.02, back=-.42, cols=dict(h=(62, 42, 34)))   # seed, half width, top, length of the back, colour (r, g, b); a second colour t=(...) for tips
    ...
```

The result is one mesh under 4,000 triangles with a painted strand texture, pulled close to the head. Look at `examples/hair.py` first. The 25 finished styles are in `scripts/rbx/styles.py`: copy the function that is nearest to the wish, then change it:
`curtain side_sweep spiky mullet emo crop two_block slick topknot long_boy quiff curly dreads windswept split_bed` (boys), `twintails ponytail spacebuns hime bob wavy y2k braids halfup jelly` (girls).

Places on the head: azimuth `a` 0 = face, 90 = side (minus = other side), 180 = back. Length `s` 0 = top, 1 = forehead line, 1.5 = ear, 2+ = neck and lower.

```
cover((70, 92, 114, 136, 158), end, width, da, out, up)     big top layer from the parting line
crown(x0, y0, a, end, width, o, da, out, up)                one big lock from the top
lay(a, s0, s1, width, da, out, up)   rows([(a, s0, s1, width, da, out, up), ...])   short layers that flick out (rows = both sides)
B([(x, z), ...], width, lift, side)                         fringe and face locks, drawn from the front; side -1 / 1 mirrors: for sd in S: B(..., sd)
slickside(side, items)                                      sides combed back
tail(path, R, n, width)   braid(path, R, n)   bun((x,y,z), r, direction)   ball(...)   tie(...)   bow(point, normal, size)
```

Rules that matter: the hair must cover the top, both sides and the back without holes; clear big locks first, thin ones at the end; no long needles; keep it close to the head, big heavy hair looks wrong on blocky characters.

## Characters

```python
@character()
def Boy_2():
    return dict(body='Boy', top='B_Lightning_Hoodie', pants='B_Khaki_Cargo', hair='curtain', col='#5a3a26',
                tone='light', eyes='Boy_Royal_Blue_2', mood='Eyes_Open+Mouth_Smile', acc=[('beanie', dict(col='#3f7d6a'))])
```

15 parts with R15 joints, all with the same height. The first time a piece of clothing or a hair is used it is painted (10-20 seconds), then it is stored.

- `body`: `Boy`, `Girl`, `Skirt` (girl with a real 3D skirt; use a `*_Skirt` or gown for pants)
- `tone`: `light tan brown deep`; `col` = hair colour (`#rrggbb`, or None for the original); `hair` = a style name from above, or the name of an `@hair()` function in the same file
- `eyes`: boys `Boy_Amber_3` `Boy_Charcoal_2` `Boy_Dark_Brown` `Boy_Emerald` `Boy_Hazel_3` `Boy_Ice_Blue` `Boy_Red_2` `Boy_Royal_Blue_2` `Boy_Teal` `Boy_Violet_3`, girls `G01_Star_Layers` `G02_Bow_Twintails` `G05_Space_Buns` `G08_Star_Long_Waves` `G09_Curly_Pigtails` `G10_Side_Bow_Curtain` and `men` (grown-ups: `Eyes_Happy` or `Eyes_Closed`)
- `mood`: parts with +: `Eyes_Open Eyes_Happy Eyes_Closed Eyes_Shock`, `Mouth_Smile Mouth_Open Mouth_Grin Mouth_Smirk Mouth_Neutral Mouth_Small Mouth_Cat Mouth_O Mouth_Shout Mouth_Sad Mouth_Wobble Mouth_Talk`, `Brows_Normal Brows_Angry Brows_Sad`, `Extra_Blush Extra_BigBlush Extra_Sweat Extra_Tears Extra_Shadow`
- `acc`: list of (name, options): `cap police chef helmet straw beanie witch crown specs headphones santa tophat pirate patch knight grad ears horns halo antenna flowers bucket party`

Tops and pants (B = boy, G = girl, F = family, U = plain, R = jobs, Q = costumes; tops and pants with the same middle name belong together):

- Tops: B_Lightning_Hoodie B_Blue_Flannel B_Flame_Tee B_Navy_Varsity B_Utility_Vest B_Rugby_Polo B_Coat_Chain B_Denim_Hoodie B_School_Black B_Vest_Tie B_Neon_Gamer B_Basketball B_Football B_Argyle B_Puffer_Vest B_Skeleton B_Track_Red B_Camo_Hoodie G_Pink_Heart_Hoodie G_Sailor G_Lavender_Cardigan G_Strawberry_Sweater G_Striped_Tee G_Denim_Floral G_Rainbow_Sweater G_Plaid_Pinafore G_Pink_Varsity G_Cat_Sweater G_Lace_Blouse G_Butterfly_Tee G_Daisy_Overalls G_Snowflake_Sweater G_Moon_Tee G_Cow_Hoodie G_Cloud_Hoodie G_Blazer U_White_Tee U_Black_Tee U_Cream_Turtleneck U_Grey_Hoodie
- Pants, skirts and gowns: B_Ripped_Jeans B_Black_Jeans B_Khaki_Cargo B_Tech_Cargo B_Sweatpants B_Track_Pants B_School_Trousers B_Plaid_Pants B_Camo_Pants B_Chinos B_Basket_Shorts B_Star_Jeans G_Heart_Jeans G_Sailor_Skirt G_Lavender_Skirt G_Tennis_Skirt G_Black_Skirt G_Daisy_Flares G_Overalls G_Red_Plaid_Skirt G_Pink_Cargo G_Black_Jeans G_Cow_Pants G_Joggers
