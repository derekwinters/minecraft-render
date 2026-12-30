"""Cloudreach, Needlecrown Grand building: a terrace house from the lowest ring.

    python -m blockrender scenes/cloudreach/needlecrown_buildings/terrace_house.py

Two storeys under a purple gable that faces the street: stone brick corners,
base course and floor band, polished andesite walls, purple glass windows
with chiseled lintels and stair sills, a spruce door under a hanging lantern,
a stone brick chimney with a campfire on top. Inside: a kitchen and table on
the ground floor, a ladder up to a bedroom under the roof.

Every size is an ESTIMATE (the city's houses are 4 to 6 by 5 to 6 at massing
level; this detailed version is about 7 x 9, 2 storeys).
Writes out/cloudreach_needlecrown_terrace_house_{iso,iso_back,front,plan,cutaway}.png.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nbkit as N                       # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Terrace house'
SLUG = 'terrace_house'

W_ = 7                   # width across the front (x), outside walls (ESTIMATE, from the brief: about 7 x 9)
D_ = 9                   # depth (z), outside walls (ESTIMATE, from the brief)
GROUND_H = 4             # ground floor wall rows, y 1 to 4 (ESTIMATE)
UPPER_FLOOR_Y = 5        # upper floor blocks (walking surface y 6) (ESTIMATE)
UPPER_H = 3              # upper wall rows, y 6 to 8 (ESTIMATE)
EAVES_Y = UPPER_FLOOR_Y + UPPER_H + 1      # first roof course, y 9
CHIMNEY = (5, 7)         # chimney column (x, z), back right, inside the wall line (ESTIMATE)
CHIMNEY_ABOVE = 2        # it rises this far above the ridge (ESTIMATE)


def build():
    w = World()
    x1, z1 = W_ - 1, D_ - 1
    N.paving(w, 0, 0, x1, z1)
    # floors
    w.fill(0, 0, 0, x1, 0, z1, N.TRIM)
    w.fill(1, 0, 1, x1 - 1, 0, z1 - 1, N.WOOD)
    # walls: andesite panels, stone brick corners, base course and floor band
    top = EAVES_Y - 1
    N.walls(w, 0, 1, 0, x1, top, z1, N.WALL)
    for z in range(D_):                    # side walls up under the first roof course
        w.put(0, EAVES_Y, z, N.WALL)
        w.put(x1, EAVES_Y, z, N.WALL)
    for x, z in ((0, 0), (x1, 0), (0, z1), (x1, z1)):
        w.fill(x, 1, z, x, top, z, N.TRIM)
    for y in (1, UPPER_FLOOR_Y):
        for x in range(W_):
            w.put(x, y, 0, N.TRIM)
            w.put(x, y, z1, N.TRIM)
        for z in range(D_):
            w.put(0, y, z, N.TRIM)
            w.put(x1, y, z, N.TRIM)
    w.fill(1, UPPER_FLOOR_Y, 1, x1 - 1, UPPER_FLOOR_Y, z1 - 1, N.WOOD)
    # front: door in the middle, windows either side, two windows upstairs
    N.door(w, 3, 1, 0, '-z')
    w.put(3, 3, 0, N.CORBEL_BAND)
    w.put(3, 3, -1, 'lantern', hanging=True)
    w.put(3, 4, -1, 'chain')
    for x in (1, 5):
        N.window(w, x, 2, 0, 2, 'x', '-z')
        N.window(w, x, 6, 0, 2, 'x', '-z')
    # sides and back
    for z in (2, 6):
        for x, out in ((0, '-x'), (x1, '+x')):
            N.window(w, x, 2, z, 2, 'z', out)
            N.window(w, x, 6, z, 2, 'z', out)
    N.window(w, 2, 2, z1, 2, 'x', '+z')
    N.window(w, 2, 6, z1, 2, 'x', '+z')
    N.door(w, 4, 1, z1, '+z')
    # roof and gables
    ridge = N.gable_roof_z(w, 0, x1, 0, z1, EAVES_Y)
    for z in (0, z1):
        N.gable_fill_z(w, 0, x1, z, EAVES_Y)
        N.pane(w, 3, EAVES_Y + 1, z, 'x')
        w.put(3, EAVES_Y + 2, z, N.CORBEL_BAND)
    # chimney with a campfire on top
    cx, cz = CHIMNEY
    for y in range(1, ridge + CHIMNEY_ABOVE + 1):
        w.put(cx, y, cz, N.TRIM)
    w.put(cx, ridge + CHIMNEY_ABOVE + 1, cz, 'campfire')
    # ground floor: kitchen (furnace and smoker under the chimney), table and chairs, barrels
    w.put(cx - 1, 1, cz, 'furnace')
    w.put(cx, 1, cz - 1, 'smoker')
    w.put(1, 1, z1 - 1, 'crafting_table')
    w.put(1, 1, z1 - 2, 'barrel')
    N.table(w, 2, 1, 4)
    w.put(2, 1, 3, N.WOOD_STAIRS, facing='-z')
    w.put(2, 1, 5, N.WOOD_STAIRS, facing='+z')
    w.put(3, 4, 4, 'lantern', hanging=True)
    # ladder up to the bedroom, through a hatch
    for y in range(1, UPPER_FLOOR_Y + 1):
        w.put(x1 - 1, y, 1, 'ladder', wall='-z')
    w.put(x1 - 1, UPPER_FLOOR_Y + 1, 1, N.HATCH, open=True, facing='-z')
    # upstairs: bed, bookshelf, carpet, flower pot, barrel
    N.bed(w, 1, UPPER_FLOOR_Y + 1, z1 - 2, '+z')
    w.put(2, UPPER_FLOOR_Y + 1, z1 - 1, 'bookshelf')
    w.put(1, UPPER_FLOOR_Y + 1, 2, 'barrel')
    w.put(1, UPPER_FLOOR_Y + 2, 2, 'flower_pot')
    w.fill(2, UPPER_FLOOR_Y + 1, 3, 4, UPPER_FLOOR_Y + 1, 5, 'purple_carpet')
    w.put(3, UPPER_FLOOR_Y + 1, z1 - 1, 'candle')
    return w, ridge


def main():
    w, ridge = build()
    x1, z1 = W_ - 1, D_ - 1
    top = ridge + CHIMNEY_ABOVE + 1
    labels = {
        'iso': [L(f'Purple stair gable, amethyst ridge at {ridge} up', (3.5, ridge + 1, -0.5), side='right'),
                L('Stone brick chimney with a campfire', (CHIMNEY[0] + 0.5, top + 0.5, CHIMNEY[1] + 0.5),
                  side='right'),
                L('Gable window, chiseled head', (3.5, EAVES_Y + 1.5, 0)),
                L(f'Upper floor band at {UPPER_FLOOR_Y} up', (0, UPPER_FLOOR_Y + 0.5, 3.5)),
                L('Purple glass windows, stair sills', (1.5, 6.5, 0), side='left'),
                L('Spruce door under a hanging lantern', (3.5, 1.5, 0), side='right'),
                L('Stone brick corners and base course', (0, 2.5, 0.5))],
        'back': [L('Back door to the ring', (4.5, 1.5, z1 + 1), side='right'),
                 L('Chimney', (CHIMNEY[0] + 0.5, ridge + 1.5, CHIMNEY[1] + 0.5))],
        'front': [L(f'Ridge, {ridge} up', (3.5, ridge + 1, 0), side='right'),
                  L(f'Eaves, {EAVES_Y} up', (-1, EAVES_Y, 0), side='left'),
                  L(f'Upper floor, walking surface {UPPER_FLOOR_Y + 1} up', (0, UPPER_FLOOR_Y + 1, 0), side='left'),
                  L(f'{W_} wide', (x1 + 1, 1, 0), side='right')],
        'plan': [L('Furnace and smoker by the chimney', (CHIMNEY[0] - 0.5, 2, CHIMNEY[1] + 0.5), side='right'),
                 L('Table and chairs', (2.5, 2, 4.5), side='left'),
                 L('Crafting table, barrel', (1.5, 2, z1 - 0.5), side='left'),
                 L('Front door', (3.5, 2, 0.5), side='left')],
        'cutaway': [L('Bedroom: bed, bookshelf, carpet, candle', (1.5, UPPER_FLOOR_Y + 1.5, z1 - 2.5),
                      side='left'),
                    L('Ladder up through a hatch', (x1 - 0.5, UPPER_FLOOR_Y + 1.5, 1.5), side='right'),
                    L('Furnace and smoker by the chimney', (CHIMNEY[0] - 0.5, 1.5, CHIMNEY[1] + 0.5), side='right'),
                    L('Table and chairs', (2.5, 2, 4.5), side='left'),
                    L('Spruce plank floors', (4.5, 1, 6.5), side='right')],
    }
    notes = {'iso': f'{W_} x {D_} blocks, 2 storeys, top {top} blocks up. Polished andesite, stone bricks, '
                    'purple stairs and glass, as the Needlecrown Grand houses.',
             'back': 'A back door and windows to the ring behind; the chimney on the back right.',
             'front': 'The street front: a gable facing the terrace, every block to scale.',
             'plan': 'The ground floor: kitchen, table, ladder up.',
             'cutaway': f'Front wall, left wall and roof removed (cut at {EAVES_Y - 1} blocks up).'}
    N.views(SLUG, NAME, w, (0, x1, 0, z1, top), labels, {'z': (1, None), 'x': (1, None), 'y': (None, EAVES_Y - 1)}, 2, notes)


if __name__ == '__main__':
    main()
