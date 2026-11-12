"""Concept 5: windmill farmstead.

A tall cobblestone windmill with a wooden cap and four cloth sails, a red
barn with hay bales, a wheat field and a sunflower field. The existing
house becomes the farmhouse (white walls, log corners, dark roof). All
dimensions are ESTIMATE (proposal); the site comes from meadow_site.py.

    python -m blockrender scenes/lucas_meadow/concept5_windmill_farm.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import L  # noqa: E402
import meadow_site as S  # noqa: E402

# ---------------------------------------------------------------- farm (all ESTIMATE, proposal)
MILL_X = (36, 40)          # ESTIMATE: 5x5 tower
MILL_Z = (8, 12)
MILL_H = 16                # ESTIMATE: stone tower height
CAP_H = 3                  # ESTIMATE: wooden cap above the tower
SAIL_LEN = 7               # ESTIMATE: each sail arm, from the hub
BARN_X = (19, 27)          # ESTIMATE: 9 wide
BARN_Z = (4, 11)           # ESTIMATE: 8 deep
BARN_WALL_H = 5            # ESTIMATE
WHEAT = (18, 29, 15, 21)   # ESTIMATE: wheat field x0, x1, z0, z1
SUNFLOWER_FIELD = (33, 44, 17, 23)   # ESTIMATE


def field(w, ground, x0, x1, z0, z1, crop):
    g = S.pad(w, ground, x0 - 1, x1 + 1, z0 - 1, z1 + 1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if crop == 'wheat':
                w.put(x, g - 1, z, 'water' if x == (x0 + x1) // 2 else 'farmland')
                if x != (x0 + x1) // 2:
                    w.put(x, g, z, 'wheat')
            elif (z - z0) % 2 == 0:
                w.put(x, g - 1, z, 'farmland')
                w.put(x, g, z, 'sunflower', height=1.6)
            else:
                w.put(x, g - 1, z, 'dirt_path')
    return g


def build():
    w, ground = S.build_site()
    g = S.TOP_GROUND
    # windmill
    x0, x1 = MILL_X
    z0, z1 = MILL_Z
    S.level(w, ground, x0 - 2, x1 + 2, z0 - 3, z1 + 2, g)
    w.hollow(x0, g, z0, x1, g + MILL_H - 1, z1, 'cobblestone')
    for x in (x0, x1):
        for z in (z0, z1):
            w.remove(x, g + MILL_H - 1, z)      # chamfer the top corners
    xm, zm = (x0 + x1) // 2, (z0 + z1) // 2
    w.door(xm, g, z0, 'dark_oak_door', facing='-z')
    w.put(xm, g + 5, z0, 'glass_pane')
    top = g + MILL_H
    w.fill(x0, top - 1, z0, x1, top - 1, z1, 'spruce_planks')
    S.gable_roof(w, x0, x1, z0, z1, top - 1 + 1, 'spruce_stairs', 'spruce_planks', axis='z',
                 overhang=0)
    # sails on the front (-z) face: hub, four arms, cloth beside each arm
    hy = top - 2
    hz = z0 - 1
    w.put(xm, hy, hz, 'oak_log')
    for i in range(1, SAIL_LEN + 1):
        w.put(xm, hy + i, hz, 'oak_fence')         # up
        w.put(xm, hy - i, hz, 'oak_fence')         # down
        w.put(xm + i, hy, hz, 'oak_fence')         # right
        w.put(xm - i, hy, hz, 'oak_fence')         # left
        if i >= 2:
            w.put(xm + 1, hy + i, hz, 'white_wool')
            w.put(xm - 1, hy - i, hz, 'white_wool')
            w.put(xm + i, hy - 1, hz, 'white_wool')
            w.put(xm - i, hy + 1, hz, 'white_wool')
    # barn: red walls, log corners, dark roof, big front door
    bx0, bx1 = BARN_X
    bz0, bz1 = BARN_Z
    bg = S.pad(w, ground, bx0 - 2, bx1 + 2, bz0 - 2, bz1 + 1, at=g)
    S.cottage(w, bx0, bx1, bz0, bz1, bg, wall='red_terracotta', post='oak_log',
              roof='dark_oak_stairs', base='cobblestone', wall_h=BARN_WALL_H, axis='z',
              door=('-z', None), window='glass_pane')
    bm = (bx0 + bx1) // 2
    w.clear(bm - 1, bg, bz0, bm + 1, bg + 2, bz0)
    w.fill(bm - 1, bg + 3, bz0, bm + 1, bg + 3, bz0, 'oak_planks')
    for x, z in ((bx1 + 1, bz0), (bx1 + 1, bz0 + 1), (bx1 + 2, bz0)):
        w.put(x, bg, z, 'hay_block')
    w.put(bx1 + 1, bg + 1, bz0, 'hay_block')
    # fields
    field(w, ground, *WHEAT, 'wheat')
    field(w, ground, *SUNFLOWER_FIELD, 'sunflower')
    # farm track linking barn, mill and the farmhouse
    hx = (S.HOUSE_X[0] + S.HOUSE_X[1]) // 2
    S.path(w, ground, [(bm, bz0 - 2), (xm, bz0 - 2), (xm, z0 - 2)])
    S.path(w, ground, [(bx0 - 2, bz0 - 2), (bx0 - 2, 24), (hx, 24), (hx, S.HOUSE_Z[0] - 1)])
    for tx, tz in ((14, 8), (44, 30), (25, 30)):
        S.tree(w, tx, ground[(tx, tz)], tz)
    # existing house as the farmhouse
    S.house(w, wall='white_wool', post='oak_log', roof='dark_oak_stairs',
            roof_top='dark_oak_slab', floor='oak_planks')
    S.sunflowers(w, ground, n=14, keep_out=[(14, 46, 2, 25)])
    return w


world = build()

if __name__ == '__main__':
    g = S.TOP_GROUND
    xm = (MILL_X[0] + MILL_X[1]) // 2
    S.render_concept(world, 'concept5_windmill_farm', 'Concept 5: Windmill farmstead', [
        L('Windmill with sails', (xm + 0.5, g + MILL_H - 2 + 4.5, MILL_Z[0] - 1), side='right'),
        L('Red barn', ((BARN_X[0] + BARN_X[1] + 1) / 2, g + 4, BARN_Z[0]), side='right'),
        L('Wheat field', (WHEAT[0] + 2, g, WHEAT[3] - 1), side='right'),
        L('Sunflower field', (SUNFLOWER_FIELD[1] - 2, g, SUNFLOWER_FIELD[3] - 1), side='right'),
        S.house_label(),
    ])
