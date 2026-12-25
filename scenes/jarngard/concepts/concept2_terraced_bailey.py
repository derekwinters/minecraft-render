"""Concept 2: terraced bailey.

The front slope is cut into flat 16x16 terraces, one module each, stepping
up to a small tower on the crown. Each terrace carries one building: stable
at the bottom, great hall in the middle, watch tower on top. The stone
retaining walls are the finished edges, so every terrace built so far is
complete. The chapel module to the west instead stands on a plinth
EXTENDED DOWN the slope, for comparison. Next terrace (3,0) staked out.

All numbers are ESTIMATE (proposal) unless marked USER.

    python -m blockrender scenes/jarngard/concepts/concept2_terraced_bailey.py
"""
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'greymantle')))   # greymantle kits (castle_site)

import castle_site as S  # noqa: E402

# terrace cells and their levels (walking surface)
STABLE = ((2, 0), 5)        # ESTIMATE: lowest terrace
HALL = ((2, 1), 10)         # ESTIMATE
TOWER = ((2, 2), 15)        # ESTIMATE: crown terrace
CHAPEL = ((1, 1), 11)       # ESTIMATE: plinth module, west of the hall
NEXT = [(3, 0)]

HALL_W, HALL_D, HALL_WALL = 11, 8, 6    # ESTIMATE
CHAPEL_W, CHAPEL_D, CHAPEL_WALL = 7, 11, 6
BELL = 4                                # ESTIMATE: bell tower 4x4
TOWER_SIZE, TOWER_H = 7, 14             # ESTIMATE
STABLE_W, STABLE_D, STABLE_WALL = 10, 7, 4

STONE = S.STONE


def terrace(w, ground, cellij, floor, top='grass_block'):
    x0, x1, z0, z1 = S.cell(*cellij)
    S.cut_pad(w, ground, x0, x1, z0, z1, floor, apron=0, top=top)
    return x0, x1, z0, z1


def steps(w, ground, x, z_from, y_from, y_to, width=3):
    """Straight stair flight climbing in +z from (x, y_from) to y_to."""
    z, y = z_from, y_from
    while y < y_to:
        for xx in range(x, x + width):
            w.fill(xx, S.BASE_Y + 3, z, xx, y - 1, z, S.RETAIN)
            w.put(xx, y, z, 'stone_brick_stairs', facing='+z')
            w.clear(xx, y + 1, z, xx, y + 5, z)
        y += 1
        z += 1


def stable(w, c, g):
    x0, x1, z0, z1 = c
    bx0 = x0 + 2
    bz0 = z0 + 5
    bx1, bz1 = bx0 + STABLE_W - 1, bz0 + STABLE_D - 1
    w.fill(bx0, g, bz0, bx1, g + STABLE_WALL - 1, bz1, 'spruce_planks')
    w.clear(bx0 + 1, g, bz0, bx1 - 1, g + 2, bz1 - 1)
    for x in range(bx0, bx1 + 1, 3):
        w.fill(x, g, bz0, x, g + STABLE_WALL - 1, bz0, 'oak_log')
        if x < bx1:
            w.put(x + 1, g, bz0, 'oak_fence')
            w.put(x + 2, g, bz0, 'oak_fence')
    w.fill(bx0, g + 3, bz0, bx1, g + 3, bz0, 'oak_log')
    for x in range(bx0 + 1, bx1, 3):
        w.put(x, g, bz0 + 2, 'hay_block')
    S.gable_roof(w, bx0, bx1, bz0, bz1, g + STABLE_WALL, 'spruce_stairs', 'spruce_planks',
                 axis='x', ridge='spruce_slab')
    # paddock fence
    for x in range(x0 + 1, x1):
        w.put(x, g, z0 + 1, 'oak_fence')
    for z in range(z0 + 1, bz0):
        w.put(x0 + 1, g, z, 'oak_fence')
        w.put(x1 - 1, g, z, 'oak_fence')
    for x in range(x0 + 6, x0 + 9):
        w.remove(x, g, z0 + 1)


def hall(w, c, g):
    x0, x1, z0, z1 = c
    hx0 = x0 + 1
    hz0 = z0 + 5
    hx1, hz1 = hx0 + HALL_W - 1, hz0 + HALL_D - 1
    w.fill(hx0, g - 1, hz0, hx1, g - 1, hz1, STONE)
    S.box(w, hx0, hx1, hz0, hz1, g, g + HALL_WALL - 1, STONE, deck=False)
    for x in range(hx0 + 2, hx1 - 1, 3):
        w.fill(x, g + 2, hz0, x, g + 4, hz0, 'glass_pane')
    S.windows(w, hx0, hx1, hz0, hz1, (g + 3, g + 4), every=3, faces='w', off=2)
    xm = (hx0 + hx1) // 2
    w.fill(xm - 1, g, hz0 - 1, xm + 1, g + 4, hz0 - 1, STONE)   # porch
    w.clear(xm, g, hz0 - 1, xm, g + 2, hz0)
    w.door(xm, g, hz0 - 1, 'dark_oak_door', facing='-z')
    S.gable_roof(w, hx0, hx1, hz0, hz1, g + HALL_WALL, 'dark_oak_stairs', STONE, axis='x',
                 ridge='dark_oak_slab')
    # chimney
    w.fill(hx1 - 2, g + HALL_WALL, hz1 - 1, hx1 - 2, g + HALL_WALL + 6, hz1 - 1, 'cobblestone')


def chapel(w, c, g):
    x0, x1, z0, z1 = c
    cx0 = x0 + 4
    cz0 = z0 + 3
    cx1, cz1 = cx0 + CHAPEL_W - 1, cz0 + CHAPEL_D - 1
    S.box(w, cx0, cx1, cz0, cz1, g, g + CHAPEL_WALL - 1, 'polished_diorite', deck=False)
    for z in range(cz0 + 2, cz1, 3):
        w.fill(cx0, g + 2, z, cx0, g + 4, z, 'glass_pane')
    S.gable_roof(w, cx0, cx1, cz0, cz1, g + CHAPEL_WALL, 'deepslate_tile_stairs',
                 'polished_diorite', axis='z', ridge='deepslate_tile_slab')
    # bell tower at the front gable
    bx0 = cx0 + (CHAPEL_W - BELL) // 2
    top = g + CHAPEL_WALL + 7
    S.box(w, bx0, bx0 + BELL - 1, cz0 - 2, cz0 + 1, g, top, 'polished_diorite')
    for x in (bx0 + 1, bx0 + 2):
        w.clear(x, top - 2, cz0 - 2, x, top - 1, cz0 - 2)
    w.clear(bx0, top - 2, cz0 - 1, bx0, top - 1, cz0)
    S.spire(w, bx0 - 1, bx0 + BELL, cz0 - 3, cz0 + 2, top + 1, 'deepslate_tile_stairs',
            'deepslate_tiles')
    w.clear(bx0 + 1, g, cz0 - 2, bx0 + 2, g + 2, cz0 - 2)
    w.door(bx0 + 1, g, cz0 - 2, 'dark_oak_door', facing='-z')
    w.door(bx0 + 2, g, cz0 - 2, 'dark_oak_door', facing='-z', hinge='right')


def watch_tower(w, c, g):
    x0, x1, z0, z1 = c
    tx0 = x0 + (S.MOD - TOWER_SIZE) // 2
    tz0 = z0 + 3
    tx1, tz1 = tx0 + TOWER_SIZE - 1, tz0 + TOWER_SIZE - 1
    top = g + TOWER_H - 1
    S.box(w, tx0, tx1, tz0, tz1, g, top, STONE)
    S.corbel(w, tx0, tx1, tz0, tz1, top)
    S.crenellate(w, tx0 - 1, tx1 + 1, tz0 - 1, tz1 + 1, top + 1)
    for x in range(tx0 - 1, tx1 + 2):
        for z in (tz0 - 1, tz1 + 1):
            w.put(x, top, z, STONE)
    for z in range(tz0, tz1 + 1):
        for x in (tx0 - 1, tx1 + 1):
            w.put(x, top, z, STONE)
    S.corbel(w, tx0 - 1, tx1 + 1, tz0 - 1, tz1 + 1, top - 1)
    S.windows(w, tx0, tx1, tz0, tz1, (g + 4, g + 8, g + 11), every=3, faces='sw')
    S.flag(w, (tx0 + tx1) // 2, top + 1, (tz0 + tz1) // 2, pole=4)
    xm = (tx0 + tx1) // 2
    w.clear(xm, g, tz0, xm, g + 1, tz0)
    w.door(xm, g, tz0, 'dark_oak_door', facing='-z')


def build():
    w, ground = S.build_site()
    # top-down so each lower terrace's retaining wall faces the cut above
    tw = terrace(w, ground, *TOWER)
    ha = terrace(w, ground, *HALL)
    st = terrace(w, ground, *STABLE)
    ch = S.cell(*CHAPEL[0])
    S.plinth(w, ground, *ch, CHAPEL[1], top='grass_block')
    # low crenellated parapet on each terrace's front (downhill) edge
    for (x0, x1, z0, z1), g in ((tw, TOWER[1]), (ha, HALL[1]), (st, STABLE[1])):
        S.crenellate(w, x0, x1, z0, z0, g, sides='s')
    S.crenellate(w, ch[0], ch[0], ch[2], ch[3], CHAPEL[1], sides='w')
    S.crenellate(w, ch[0], ch[1], ch[2], ch[2], CHAPEL[1], sides='s')
    watch_tower(w, tw, TOWER[1])
    hall(w, ha, HALL[1])
    stable(w, st, STABLE[1])
    chapel(w, ch, CHAPEL[1])
    # stairs between terraces, through gaps in the parapets
    sx = st[0] + 13
    for x in range(sx, sx + 3):
        w.remove(x, HALL[1], ha[2])
        w.remove(x, TOWER[1], tw[2])
    steps(w, ground, sx, ha[2] - (HALL[1] - STABLE[1]), STABLE[1], HALL[1])
    steps(w, ground, sx, tw[2] - (TOWER[1] - HALL[1]), HALL[1], TOWER[1])
    # gate in the bottom terrace's parapet and a path down
    for x in range(st[0] + 6, st[0] + 9):
        w.remove(x, STABLE[1], st[2])
    S.path(w, ground, [(st[0] + 6, st[2] - 1), (st[0] + 6, 0)])
    S.seams(w, ground, (ch[0], st[1], st[2], tw[3]))
    S.finish(w, ground, [(ch[0], tw[1], st[2], tw[3])], next_plots=NEXT)
    return w


world = build()

if __name__ == '__main__':
    S.render_concept(world, 'concept2_terraced_bailey', 'Concept 2: Terraced bailey')
