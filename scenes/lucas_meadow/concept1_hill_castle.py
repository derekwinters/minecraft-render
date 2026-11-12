"""Concept 1: hill castle.

A small stone castle on the upper meadow: a square keep inside a short
curtain wall with four corner towers and a front gatehouse. The existing
house is restyled to stone and timber. All dimensions are ESTIMATE
(proposal); the site comes from meadow_site.py.

    python -m blockrender scenes/lucas_meadow/concept1_hill_castle.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import L  # noqa: E402
import meadow_site as S  # noqa: E402

# ---------------------------------------------------------------- castle (all ESTIMATE, proposal)
WALL_X = (22, 42)           # ESTIMATE: curtain wall outer extent, 21 wide
WALL_Z = (3, 19)            # ESTIMATE: 17 deep
WALL_H = 5                  # ESTIMATE: curtain wall height above ground
TOWER = 5                   # ESTIMATE: corner towers 5x5
TOWER_H = 8                 # ESTIMATE: tower height
KEEP_X = (28, 36)           # ESTIMATE: keep 9x9
KEEP_Z = (9, 17)
KEEP_H = 12                 # ESTIMATE: keep height
GATE_W = 3                  # ESTIMATE: gate opening, centred in the front wall
GATE_H = 4

STONE = 'stone_bricks'
TRIM = 'cobblestone'


def crenellate(w, x0, x1, z0, z1, y):
    """Alternating merlons on the rim of a rectangle at height y."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                if (x + z) % 2 == 0:
                    w.put(x, y, z, STONE)


def tower(w, x0, z0, g):
    x1, z1 = x0 + TOWER - 1, z0 + TOWER - 1
    w.fill(x0, g - 1, z0, x1, g - 1, z1, TRIM)
    w.hollow(x0, g, z0, x1, g + TOWER_H - 1, z1, STONE)
    w.fill(x0, g + TOWER_H - 1, z0, x1, g + TOWER_H - 1, z1, STONE)
    crenellate(w, x0, x1, z0, z1, g + TOWER_H)
    xm = x0 + TOWER // 2
    w.put(xm, g + TOWER_H - 3, z0, 'glass_pane')


def build():
    w, ground = S.build_site()
    g = S.TOP_GROUND
    x0, x1 = WALL_X
    z0, z1 = WALL_Z
    S.level(w, ground, x0 - 1, x1 + 1, z0 - 1, z1 + 1, g)
    # courtyard: gravel
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            S.surface(w, ground, x, z, 'gravel')
    # curtain wall with walkway rim
    w.hollow(x0, g, z0, x1, g + WALL_H - 1, z1, STONE)
    w.clear(x0 + 1, g, z0 + 1, x1 - 1, g + WALL_H - 1, z1 - 1)
    crenellate(w, x0, x1, z0, z1, g + WALL_H)
    # corner towers
    for tx in (x0 - 1, x1 - TOWER + 2):
        for tz in (z0 - 1, z1 - TOWER + 2):
            tower(w, tx, tz, g)
    # gatehouse: opening plus a raised gate block with banner-ish trim
    xm = (x0 + x1) // 2
    gx0, gx1 = xm - GATE_W // 2, xm + GATE_W // 2
    w.fill(gx0 - 1, g, z0, gx1 + 1, g + WALL_H + 1, z0, STONE)
    crenellate(w, gx0 - 1, gx1 + 1, z0, z0, g + WALL_H + 2)
    w.clear(gx0, g, z0, gx1, g + GATE_H - 1, z0)
    w.fill(gx0, g + GATE_H - 1, z0, gx1, g + GATE_H - 1, z0, 'iron_bars')
    w.put(gx0 - 1, g + 2, z0 - 1, 'torch', wall='+z')
    w.put(gx1 + 1, g + 2, z0 - 1, 'torch', wall='+z')
    # path from the gate down the slope
    for z in range(z0 - 1, z0 - 3, -1):
        for x in range(gx0, gx1 + 1):
            S.surface(w, ground, x, z, 'dirt_path')
    # keep
    kx0, kx1 = KEEP_X
    kz0, kz1 = KEEP_Z
    w.hollow(kx0, g, kz0, kx1, g + KEEP_H - 1, kz1, STONE)
    w.fill(kx0, g + KEEP_H - 1, kz0, kx1, g + KEEP_H - 1, kz1, STONE)
    crenellate(w, kx0, kx1, kz0, kz1, g + KEEP_H)
    km = (kx0 + kx1) // 2
    w.door(km, g, kz0, 'dark_oak_door', facing='-z')
    for y in (g + 4, g + 8):
        for x in (kx0 + 2, kx1 - 2):
            w.put(x, y, kz0, 'glass_pane')
        w.put(kx0, y, kz0 + 4, 'glass_pane')
    w.put(km, g + KEEP_H + 1, kz0 + 4, 'oak_fence')
    w.put(km, g + KEEP_H + 2, kz0 + 4, 'oak_fence')
    w.put(km, g + KEEP_H + 3, kz0 + 4, 'red_terracotta')   # flag
    w.put(km + 1, g + KEEP_H + 3, kz0 + 4, 'red_terracotta')
    w.replace(STONE, 'cobblestone', 0.08, seed=3)
    # existing house, restyled: stone walls, timber posts, dark roof
    S.house(w, wall='cobblestone', post='spruce_log', roof='dark_oak_stairs',
            roof_top='dark_oak_slab', floor='stone_bricks')
    S.sunflowers(w, ground, keep_out=[(x0 - 2, x1 + 2, z0 - 2, z1 + 2)])
    return w


world = build()

if __name__ == '__main__':
    xm = (WALL_X[0] + WALL_X[1] + 1) / 2
    S.render_concept(world, 'concept1_hill_castle', 'Concept 1: Hill castle', [
        L('Stone keep', ((KEEP_X[0] + KEEP_X[1] + 1) / 2, S.TOP_GROUND + KEEP_H - 2, KEEP_Z[0]),
          side='right'),
        L('Corner towers and curtain wall',
          (WALL_X[1] - 0.5, S.TOP_GROUND + 5, WALL_Z[0] - 1), side='right'),
        L('Gate', (xm, S.TOP_GROUND + 2, WALL_Z[0]), side='right'),
        S.house_label(),
    ])
