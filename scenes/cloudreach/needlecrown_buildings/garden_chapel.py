"""Cloudreach, Needlecrown Grand building: a garden chapel from the cherry tier.

    python -m blockrender scenes/cloudreach/needlecrown_buildings/garden_chapel.py

A small nave under a steep purple roof (two blocks up for every one across)
with an amethyst ridge, standing in a grass plot under a cherry tree. Pointed
purple glass lancets with chiseled heads down both sides between stone brick
buttresses, a pointed three-light window over the spruce door, a rose window
in the back wall, and a stone bell-cote with a bell and a gold finial on the
front gable. Inside: spruce stair pews either side of a purple carpet aisle,
an altar with candles and an amethyst cluster, a lectern, and a lantern on a
chain from the roof.

Every size is an ESTIMATE (the brief asked for a small chapel; the city's
garden tier has no chapel at massing level yet).
Writes out/cloudreach_needlecrown_garden_chapel_{iso,iso_back,front,plan,cutaway}.png.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nbkit as N                       # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Garden chapel'
SLUG = 'garden_chapel'

W_ = 7                   # width across the front (x), outside walls (ESTIMATE)
D_ = 11                  # depth (z), outside walls (ESTIMATE)
WALL_H = 7               # wall rows, y 1 to 7 (ESTIMATE)
EAVES_Y = WALL_H + 1     # first roof course, y 8
PITCH = 2                # roof rises this many blocks for each block across (ESTIMATE: "steep")
LANCETS_Z = (2, 5, 8)    # side lancet windows along the nave (ESTIMATE)
LANCET_Y = 3             # lancet glass from y 3 (ESTIMATE)
LANCET_H = 3             # lancet glass rows (ESTIMATE)
BUTTRESS_Z = (0, 3.5, 7, 10)   # buttresses along each side, between the lancets (ESTIMATE; 3.5 means z 3 and 4)
BUTTRESS_H = 4           # buttress rows, y 1 to 4, then a stair cap (ESTIMATE)
PEWS_Z = (2, 4, 6)       # pew rows (ESTIMATE)
ALTAR_Z = 8              # altar row (ESTIMATE)
PLOT = (3, 3, 3, 3)      # grass round the chapel: left, front, right, back, blocks (ESTIMATE)
TREE = (9, -2)           # cherry tree (x, z) on the front right of the plot (ESTIMATE)


def steep_roof_z(w, x0, x1, z0, z1, y, over=1):
    """A steep gable along z: each column a stair on an upside-down stair, PITCH up per block in.
    Returns ({x: lowest roof y over that column}, ridge y)."""
    left, right, k, low = x0 - over, x1 + over, 0, {}
    while left + k < right - k:
        for x, f, back in ((left + k, '+x', '-x'), (right - k, '-x', '+x')):
            yy = y + PITCH * k
            low[x] = yy
            for z in range(z0 - over, z1 + over + 1):
                for d in range(PITCH - 1):
                    w.put(x, yy + d, z, N.ROOF, facing=back, half='top')
                w.put(x, yy + PITCH - 1, z, N.ROOF, facing=f)
        k += 1
    ridge = y + PITCH * k
    low[left + k] = ridge
    for z in range(z0 - over, z1 + over + 1):
        w.put(left + k, ridge, z, N.ROOF_CAP)
    return low, ridge


def build():
    w = World()
    x1, z1 = W_ - 1, D_ - 1
    mid = x1 // 2
    # plot: grass round the chapel, a paved path to the door, a cherry tree
    pl, pf, pr, pb = PLOT
    w.fill(-pl, 0, -pf, x1 + pr, 0, z1 + pb, 'grass_block')
    w.fill(mid - 1, 0, -pf, mid + 1, 0, -1, N.PAVE)
    N.cherry_tree(w, TREE[0], 1, TREE[1])
    for x in (mid - 2, mid + 2):
        w.put(x, 1, -pf, 'flower_pot', plant='allium')
    # floor and walls
    w.fill(0, 0, 0, x1, 0, z1, N.TRIM)
    w.fill(1, 0, 1, x1 - 1, 0, z1 - 1, N.PAVE)
    N.walls(w, 0, 1, 0, x1, WALL_H, z1, N.WALL)
    for x, z in ((0, 0), (x1, 0), (0, z1), (x1, z1)):
        w.fill(x, 1, z, x, WALL_H, z, N.TRIM)
    for x in range(W_):
        for z in (0, z1):
            w.put(x, 1, z, N.TRIM)
            w.put(x, WALL_H, z, N.CORBEL_BAND)
    for z in range(D_):
        for x in (0, x1):
            w.put(x, 1, z, N.TRIM)
            w.put(x, WALL_H, z, N.CORBEL_BAND)
    # roof, with the walls and gables filled up under it
    low, ridge = steep_roof_z(w, 0, x1, 0, z1, EAVES_Y)
    for x in range(W_):
        for y in range(EAVES_Y, low[x]):
            w.put(x, y, 0, N.WALL)
            w.put(x, y, z1, N.WALL)
    for z in range(D_):
        for x in (0, x1):
            for y in range(EAVES_Y, low[x]):
                w.put(x, y, z, N.WALL)
    # side lancets: glass, a chiseled pointed head, a stair sill
    for z in LANCETS_Z:
        for x, out in ((0, '-x'), (x1, '+x')):
            N.window(w, x, LANCET_Y, z, LANCET_H, 'z', out)
    # buttresses: a stone brick pier with a stair cap leaning on the wall
    for bz in BUTTRESS_Z:
        zs = (int(bz), int(bz) + 1) if bz != int(bz) else (int(bz),)
        for z in zs:
            for x, out, f in ((-1, -1, '+x'), (x1 + 1, 1, '-x')):
                w.fill(x, 1, z, x, BUTTRESS_H, z, N.TRIM)
                w.put(x, BUTTRESS_H + 1, z, N.TRIM_STAIRS, facing=f)
    # front: spruce door, a pointed three-light window above, a lantern
    N.door(w, mid, 1, 0, '-z')
    w.put(mid, 3, 0, N.CORBEL_BAND)
    for x in (mid - 1, mid, mid + 1):
        N.pane(w, x, 4, 0, 'x')
        N.pane(w, x, 5, 0, 'x')
    N.pane(w, mid, 6, 0, 'x')
    for x, y in ((mid - 1, 6), (mid + 1, 6), (mid, 7)):
        w.put(x, y, 0, N.CORBEL_BAND)
    for x in (mid - 1, mid, mid + 1):
        w.put(x, 3, -1, N.TRIM_STAIRS, facing='+z', half='top')
    for x in (mid - 2, mid + 2):
        w.put(x, 2, -1, 'lantern')
        w.put(x, 1, -1, N.PARAPET)
    # back: a rose window of purple glass in a chiseled ring, high in the gable
    ry = EAVES_Y + 1
    for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1), (0, 0)):
        w.put(mid + dx, ry + dy, z1, N.GLASS)
    for dx, dy in ((-1, 1), (1, 1), (-1, -1), (1, -1), (0, 2), (0, -2), (-2, 0), (2, 0)):
        w.put(mid + dx, ry + dy, z1, N.CORBEL_BAND)
    # bell-cote on the front gable: a stone base, two wall posts, the bell, a stair roof, a gold finial
    by = ridge + 1
    for x in (mid - 1, mid, mid + 1):
        for z in (-1, 0):
            w.put(x, ridge, z, N.TRIM)
    for y in (by, by + 1):
        w.put(mid - 1, y, 0, N.PARAPET)
        w.put(mid + 1, y, 0, N.PARAPET)
    w.put(mid, by + 1, 0, 'bell', axis='x')
    w.put(mid - 1, by + 2, 0, N.TRIM_STAIRS, facing='+x')
    w.put(mid + 1, by + 2, 0, N.TRIM_STAIRS, facing='-x')
    w.put(mid, by + 2, 0, N.TRIM)
    w.put(mid, by + 3, 0, N.GOLD)
    w.put(mid, by + 4, 0, 'amethyst_cluster')
    # inside: pews, aisle, altar, lectern, lantern on a chain from the roof
    w.fill(mid, 1, 1, mid, 1, ALTAR_Z - 2, 'purple_carpet')
    for z in PEWS_Z:
        for x in (1, 2, x1 - 2, x1 - 1):
            w.put(x, 1, z, N.WOOD_STAIRS, facing='-z')
    for x in (mid - 1, mid + 1):
        w.put(x, 1, ALTAR_Z, N.TRIM_STAIRS, facing='+z', half='top')
        w.put(x, 2, ALTAR_Z, 'candle')
    w.put(mid, 1, ALTAR_Z, N.CORBEL_BAND)
    w.put(mid, 2, ALTAR_Z, 'amethyst_cluster')
    w.put(mid, 1, ALTAR_Z - 1, 'lectern')
    for x in (1, x1 - 1):
        w.put(x, 1, z1 - 1, 'flower_pot', plant='allium')
    w.put(mid, 5, 4, 'lantern', hanging=True)
    for y in range(6, ridge):
        w.put(mid, y, 4, 'chain')
    return w, ridge


def main():
    w, ridge = build()
    x1, z1 = W_ - 1, D_ - 1
    mid = x1 // 2
    top = ridge + 5
    labels = {
        'iso': [L('Gold finial and amethyst cluster', (mid + 0.5, top + 0.5, 0.5), side='right'),
                L('Bell-cote with a bell', (mid + 0.5, ridge + 2.5, 0), side='right'),
                L(f'Steep purple roof ({PITCH} up for 1 across), amethyst ridge at {ridge} up',
                  (x1 + 0.5, EAVES_Y + 3, 5.5), side='right'),
                L('Pointed three-light window', (mid - 0.5, 5.5, 0), side='left'),
                L('Lancet windows with chiseled heads', (0, LANCET_Y + 1.5, LANCETS_Z[1] + 0.5), side='left'),
                L('Stone brick buttresses', (-1, 3.5, 3), side='left'),
                L('Spruce door', (mid + 0.5, 1.5, 0), side='right'),
                L('Cherry tree in a grass plot', (TREE[0] + 0.5, 6, TREE[1] + 0.5), side='right')],
        'back': [L('Rose window of purple glass', (mid + 0.5, EAVES_Y + 1.5, z1 + 1), side='right'),
                 L('Buttresses between the lancets', (x1 + 2, 3.5, 7.5), side='right'),
                 L('Bell-cote', (mid + 0.5, ridge + 2.5, 0.5), side='left')],
        'front': [L(f'Finial, {top} up', (mid + 0.5, top + 1, 0), side='right'),
                  L(f'Ridge, {ridge} up', (mid + 1, ridge + 0.5, 0), side='right'),
                  L(f'Eaves, {EAVES_Y} up', (-1, EAVES_Y, 0), side='left'),
                  L(f'Walls {WALL_H} high, chiseled band on top', (0, WALL_H + 0.5, 0), side='left'),
                  L(f'{W_} wide, {W_ + 2} over the buttresses', (x1 + 2, 1, 0), side='right')],
        'plan': [L('Spruce stair pews', (1.5, 2, PEWS_Z[1] + 0.5), side='left'),
                 L('Purple carpet aisle', (mid + 0.5, 2, 3.5), side='right'),
                 L('Altar: candles, amethyst cluster', (mid + 0.5, 2, ALTAR_Z + 0.5), side='right'),
                 L('Lectern', (mid + 0.5, 2, ALTAR_Z - 0.5), side='left'),
                 L('Buttresses', (x1 + 1.5, 2, 3.5), side='right'),
                 L('Paved path to the door', (mid + 0.5, 1, -2), side='left')],
        'cutaway': [L('Pews either side of the aisle', (x1 - 1.5, 1.5, PEWS_Z[0] + 0.5), side='right'),
                    L('Altar with candles and an amethyst cluster', (mid + 0.5, 2, ALTAR_Z + 0.5),
                      side='right'),
                    L('Lectern', (mid + 0.5, 1.5, ALTAR_Z - 0.5), side='left'),
                    L('Lantern on a chain from the roof', (mid + 0.5, 5.5, 4.5), side='left'),
                    L('Lancet windows', (x1, LANCET_Y + 1.5, LANCETS_Z[2] + 0.5), side='right')],
    }
    notes = {'iso': f'{W_} x {D_} blocks, one tall room, top of the finial {top} blocks up. Same stone, purple '
                    'glass and purple roof as the city, in a grass plot on the cherry garden tier.',
             'back': 'A rose window in the back gable; buttresses along both sides.',
             'front': 'The front gable with the bell-cote, every block to scale.',
             'plan': 'Pews, aisle, lectern and altar.',
             'cutaway': f'Front wall, left wall and roof removed (cut at {WALL_H} blocks up).'}
    N.views(SLUG, NAME, w, (0, x1, 0, z1, top), labels,
            {'z': (1, None), 'x': (1, None), 'y': (None, WALL_H)}, 2, notes)


if __name__ == '__main__':
    main()
