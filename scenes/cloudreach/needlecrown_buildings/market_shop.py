"""Cloudreach, Needlecrown Grand building: a market shop from the market tier.

    python -m blockrender scenes/cloudreach/needlecrown_buildings/market_shop.py

A shop house: the ground floor opens to the street behind a counter of
barrels and spruce slabs between stone brick corner posts, under a purple
stair awning on spruce fence posts. Goods stand in front and inside (hay,
barrels, a composter, a cauldron, potted flowers). The upper storey is
jettied one block out over the street on a row of upside-down stone brick
stairs, and has the family's room: bed, carpet, barrels, window boxes. A
purple gable roof runs across the front with an amethyst ridge; a ladder
inside goes up through a hatch.

Every size is an ESTIMATE (the brief asked for about 7 x 7; the city's
market stalls are 3 to 4 blocks at massing level).
Writes out/cloudreach_needlecrown_market_shop_{iso,iso_back,front,plan,cutaway}.png.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nbkit as N                       # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Market shop'
SLUG = 'market_shop'

W_ = 7                   # width across the front (x) (ESTIMATE, from the brief: about 7 x 7)
D_ = 6                   # ground floor depth (z), z 0 to 5 (ESTIMATE; 7 with the jetty)
GROUND_H = 4             # ground floor rows, y 1 to 4 (ESTIMATE)
UPPER_FLOOR_Y = GROUND_H + 1     # upper floor blocks, y 5 (walking surface 6)
UPPER_H = 3              # upper wall rows, y 6 to 8 (ESTIMATE)
EAVES_Y = UPPER_FLOOR_Y + UPPER_H + 1   # first roof course, y 9
JETTY = 1                # upper storey sticks out this far over the street (ESTIMATE)
AWNING = 1               # awning courses beyond the jetty, each a step down (ESTIMATE; 2 hid the shop front)


def build():
    w = World()
    x1, z1 = W_ - 1, D_ - 1
    zf = -JETTY                                  # upper front wall
    N.paving(w, 0, zf - AWNING, x1, z1)
    # ground floor: stone brick floor edge, spruce inside, side and back walls, open front
    w.fill(0, 0, 0, x1, 0, z1, N.TRIM)
    w.fill(1, 0, 1, x1 - 1, 0, z1 - 1, N.WOOD)
    for y in range(1, GROUND_H + 1):
        for z in range(D_):
            w.put(0, y, z, N.WALL)
            w.put(x1, y, z, N.WALL)
        for x in range(W_):
            w.put(x, y, z1, N.WALL)
    for x, z in ((0, 0), (x1, 0), (0, z1), (x1, z1)):
        w.fill(x, 1, z, x, GROUND_H, z, N.TRIM)
    for x in range(W_):
        w.put(x, GROUND_H, 0, N.TRIM)            # lintel over the shop front
    N.window(w, 0, 2, 3, 2, 'z', '-x')
    N.window(w, x1, 2, 3, 2, 'z', '+x')
    N.door(w, 2, 1, z1, '+z')
    # counter: barrels at the ends, spruce slab top between
    w.put(1, 1, 0, 'barrel')
    w.put(x1 - 1, 1, 0, 'barrel')
    for x in range(2, x1 - 1):
        w.put(x, 1, 0, N.WOOD_SLAB, half='top')
    w.put(2, 2, 0, 'flower_pot', plant='allium')
    w.put(4, 2, 0, 'flower_pot', plant='pink_tulip')
    w.put(3, 2, 0, 'candle')
    # goods inside along the back, and the ladder up
    w.put(1, 1, z1 - 1, 'hay_block')
    w.put(1, 2, z1 - 1, 'hay_block')
    w.put(1, 1, z1 - 2, 'composter')
    w.put(3, 1, z1 - 1, 'cauldron')
    w.put(4, 1, z1 - 1, 'barrel')
    w.put(1, 1, 2, 'barrel')
    w.put(3, 3, 2, 'lantern', hanging=True)
    for y in range(1, UPPER_FLOOR_Y + 1):
        w.put(x1 - 1, y, z1 - 1, 'ladder', wall='+z')
    w.put(x1 - 1, UPPER_FLOOR_Y + 1, z1 - 1, N.HATCH, open=True, facing='+z')
    # jetty: a row of upside-down stairs under the overhanging front
    for x in range(W_):
        w.put(x, GROUND_H, zf, N.TRIM_STAIRS, facing='+z', half='top')
    # awning: purple stairs over the street, on fence posts
    for k in range(AWNING):
        for x in range(W_):
            w.put(x, GROUND_H - k, zf - 1 - k, N.ROOF, facing='+z')
    zp = zf - AWNING
    for x in (0, x1):
        for y in range(1, GROUND_H - AWNING + 1):
            w.put(x, y, zp, N.FENCE)
    w.put(3, GROUND_H - AWNING, zp, 'lantern', hanging=True)
    # street goods under the awning
    w.put(1, 1, zp, 'barrel')
    w.put(x1 - 1, 1, zp, 'hay_block')
    w.put(x1 - 1, 1, zp + 1, 'composter')
    # upper storey: floor, walls (jettied front), windows with window boxes
    w.fill(0, UPPER_FLOOR_Y, zf, x1, UPPER_FLOOR_Y, z1, N.TRIM)
    w.fill(1, UPPER_FLOOR_Y, zf + 1, x1 - 1, UPPER_FLOOR_Y, z1 - 1, N.WOOD)
    w.put(x1 - 1, UPPER_FLOOR_Y, z1 - 1, 'ladder', wall='+z')
    N.walls(w, 0, UPPER_FLOOR_Y + 1, zf, x1, EAVES_Y - 1, z1, N.WALL)
    for x, z in ((0, zf), (x1, zf), (0, z1), (x1, z1)):
        w.fill(x, UPPER_FLOOR_Y + 1, z, x, EAVES_Y - 1, z, N.TRIM)
    for x in range(W_):                          # front and back walls up under the first roof course
        w.put(x, EAVES_Y, zf, N.WALL)
        w.put(x, EAVES_Y, z1, N.WALL)
    for x in (2, 4):
        N.window(w, x, UPPER_FLOOR_Y + 1, zf, 2, 'x', '-z')
        w.put(x, UPPER_FLOOR_Y + 1, zf - 1, 'flower_pot', plant='allium' if x == 2 else 'pink_tulip')
    N.window(w, 3, UPPER_FLOOR_Y + 1, z1, 2, 'x', '+z')
    # roof: gable across the front, ridge along x, side gables filled with a window each
    ridge = N.gable_roof_x(w, 0, x1, zf, z1, EAVES_Y)
    for x in (0, x1):
        N.gable_fill_x(w, zf, z1, x, EAVES_Y)
        N.pane(w, x, EAVES_Y + 1, (zf + z1) // 2, 'z')
    # upstairs: bed, carpet, barrels, a candle, a lantern
    fy = UPPER_FLOOR_Y + 1
    N.bed(w, 1, fy, z1 - 2, '+z')
    w.put(1, fy, 0, 'barrel')
    w.put(1, fy + 1, 0, 'candle')
    w.fill(2, fy, 1, 4, fy, 3, 'purple_carpet')
    w.put(x1 - 1, fy, 0, 'bookshelf')
    w.put(x1 - 1, fy + 1, 0, 'lantern')
    return w, ridge


def main():
    w, ridge = build()
    x1, z1 = W_ - 1, D_ - 1
    zf = -JETTY
    zp = zf - AWNING
    labels = {
        'iso': [L(f'Purple gable across the front, amethyst ridge at {ridge} up', (x1 + 1, ridge + 0.5, 2),
                  side='right'),
                L(f'Upper storey jettied {JETTY} out on upside-down stairs', (x1 + 0.5, GROUND_H + 0.5, zf),
                  side='right'),
                L('Window boxes', (4.5, UPPER_FLOOR_Y + 1.5, zf - 1), side='right'),
                L('Purple stair awning on fence posts', (x1 + 0.5, GROUND_H - 0.5, zp + 0.5), side='right'),
                L('Open shop front, counter of barrels and slabs', (3.5, 1.5, 0), side='left'),
                L('Goods on the street: barrel, hay, composter', (1.5, 1.5, zp + 0.5), side='left'),
                L('Stone brick corner posts', (0, 2.5, 0.5), side='left')],
        'back': [L('Back door', (2.5, 1.5, z1 + 1), side='right'),
                 L('Gable window', (x1 + 1, EAVES_Y + 1.5, 2.5), side='right')],
        'front': [L(f'Ridge, {ridge} up', (3.5, ridge + 1, 0), side='right'),
                  L(f'Eaves, {EAVES_Y} up', (-1, EAVES_Y, 0), side='left'),
                  L(f'Upper floor, walking surface {UPPER_FLOOR_Y + 1} up', (0, UPPER_FLOOR_Y + 1, 0), side='left'),
                  L('Awning', (-0.2, GROUND_H, 0), side='left'),
                  L('Counter', (2.5, 1.5, 0), side='right'),
                  L(f'{W_} wide', (x1 + 1, 1, 0), side='right')],
        'plan': [L('Counter: barrels and spruce slabs', (3.5, 2, 0.5), side='right'),
                 L('Hay, composter, cauldron, barrel', (1.5, 2, z1 - 1.5), side='left'),
                 L('Ladder up', (x1 - 0.5, 2, z1 - 0.5), side='right'),
                 L('Awning posts', (0.5, 2, zp + 0.5), side='left'),
                 L('Back door', (2.5, 2, z1 + 0.5), side='left')],
        'cutaway': [L('Living room over the shop: bed, carpet, bookshelf', (1.5, UPPER_FLOOR_Y + 1.5, z1 - 2.5),
                      side='left'),
                    L('Ladder through a hatch', (x1 - 0.5, UPPER_FLOOR_Y + 1.5, z1 - 0.5), side='right'),
                    L('Shop: hay, composter, cauldron, barrels', (3.5, 1.5, z1 - 0.5), side='right'),
                    L('Counter', (3.5, 1.5, 0.5), side='left')],
    }
    notes = {'iso': f'{W_} x {D_} blocks on the ground, {W_} x {D_ + JETTY} upstairs, ridge {ridge} blocks up. '
                    'Same stone, purple stairs and glass as the city\'s market tier.',
             'back': 'A back door to the lane behind; a window in each side gable.',
             'front': 'The street front, every block to scale.',
             'plan': 'The shop floor: counter at the front, goods along the back, the ladder up.',
             'cutaway': f'Left wall, jetty front, awning and roof removed (cut at {EAVES_Y - 1} blocks up).'}
    N.views(SLUG, NAME, w, (0, x1, zf, z1, ridge), labels,
            {'x': (1, None), 'z': (0, None), 'y': (None, EAVES_Y - 1)}, 2, notes)


if __name__ == '__main__':
    main()
