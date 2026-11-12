"""Concept 6: Japanese-style pagoda garden.

A three-tier pagoda on a stone platform, a red torii-style gate at the
front of a gravel path, a small pond with an arched bridge, stone lanterns
and pink cherry trees. The existing house gets white walls, red posts and
a dark tile roof to match. All dimensions are ESTIMATE (proposal); the
site comes from meadow_site.py.

    python -m blockrender scenes/lucas_meadow/concept6_pagoda_garden.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import L  # noqa: E402
import meadow_site as S  # noqa: E402

# ---------------------------------------------------------------- garden (all ESTIMATE, proposal)
PAGODA_X = (34, 40)            # ESTIMATE: 7x7 ground tier
PAGODA_Z = (7, 13)
TIERS = [(0, 3), (1, 3), (2, 2)]   # ESTIMATE: (inset from the ground tier, wall height)
PLATFORM = 1                   # ESTIMATE: stone platform margin around the pagoda
TORII_Z = 2                    # ESTIMATE: gate across the path in front of the pagoda
TORII_SPAN = (34, 40)          # ESTIMATE: post positions (x)
TORII_H = 5                    # ESTIMATE
POND = (19, 28, 8, 17)         # ESTIMATE: pond bounding box (rounded corners)
BRIDGE_Z = (12, 13)            # ESTIMATE: arched bridge crosses the pond along x
CHERRY_TREES = [(17, 20), (31, 21), (45, 22), (24, 26)]   # ESTIMATE (x, z)
LANTERNS = [(35, 4), (39, 4), (30, 10)]                  # ESTIMATE stone lanterns (x, z)

WALL = 'white_wool'
POST = 'red_terracotta'
ROOF = 'deepslate_tile_stairs'
ROOF_FLAT = 'deepslate_tiles'


def roof_ring(w, x0, x1, z0, z1, y):
    """Eave ring of stairs one block outside the tier, flat tiles inside."""
    w.fill(x0, y, z0, x1, y, z1, ROOF_FLAT)
    for x in range(x0 - 1, x1 + 2):
        w.put(x, y, z0 - 1, ROOF, facing='+z')
        w.put(x, y, z1 + 1, ROOF, facing='-z')
    for z in range(z0, z1 + 1):
        w.put(x0 - 1, y, z, ROOF, facing='+x')
        w.put(x1 + 1, y, z, ROOF, facing='-x')
    # upturned corners
    for x in (x0 - 1, x1 + 1):
        for z in (z0 - 1, z1 + 1):
            w.put(x, y, z, ROOF_FLAT)
            w.put(x, y + 1, z, 'deepslate_tile_slab')


def pagoda(w, g):
    px0, px1 = PAGODA_X
    pz0, pz1 = PAGODA_Z
    m = PLATFORM
    w.fill(px0 - m - 1, g - 1, pz0 - m - 1, px1 + m + 1, g - 1, pz1 + m + 1, 'stone_bricks')
    w.fill(px0 - m, g, pz0 - m, px1 + m, g, pz1 + m, 'stone_brick_slab')
    y = g + 1
    for inset, h in TIERS:
        x0, x1, z0, z1 = px0 + inset, px1 - inset, pz0 + inset, pz1 - inset
        w.hollow(x0, y, z0, x1, y + h - 1, z1, WALL)
        w.clear(x0 + 1, y, z0 + 1, x1 - 1, y + h - 1, z1 - 1)
        for x in (x0, x1):
            for z in (z0, z1):
                w.fill(x, y, z, x, y + h - 1, z, POST)
        xm = (x0 + x1) // 2
        if inset == 0:
            w.clear(xm, y, z0, xm, y + 1, z0)
            w.door(xm, y, z0, 'dark_oak_door', facing='-z')
        else:
            w.put(xm, y + 1, z0, 'glass_pane')
            w.put(x0, y + 1, (z0 + z1) // 2, 'glass_pane')
        roof_ring(w, x0, x1, z0, z1, y + h)
        y += h + 1
    xm, zm = (px0 + px1) // 2, (pz0 + pz1) // 2
    w.fill(xm, y, zm, xm, y + 2, zm, 'oak_fence')     # finial
    w.put(xm, y + 3, zm, 'gold_block')
    return y + 3


def torii(w, ground):
    a, b = TORII_SPAN
    g = ground[((a + b) // 2, TORII_Z)]
    for x in (a, b):
        w.fill(x, g, TORII_Z, x, g + TORII_H - 1, TORII_Z, POST)
    w.fill(a + 1, g + TORII_H - 2, TORII_Z, b - 1, g + TORII_H - 2, TORII_Z, POST)   # tie beam
    w.fill(a - 1, g + TORII_H, TORII_Z, b + 1, g + TORII_H, TORII_Z, POST)           # top beam
    w.fill(a - 1, g + TORII_H + 1, TORII_Z, b + 1, g + TORII_H + 1, TORII_Z,
           'deepslate_tile_slab')
    w.put(a - 2, g + TORII_H, TORII_Z, 'deepslate_tile_stairs', facing='+x', half='top')
    w.put(b + 2, g + TORII_H, TORII_Z, 'deepslate_tile_stairs', facing='-x', half='top')


def pond(w, ground, g):
    x0, x1, z0, z1 = POND
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            corner = min(x - x0, x1 - x) + min(z - z0, z1 - z)
            if corner < 2:
                continue
            w.put(x, g - 1, z, 'water')
            w.put(x, g - 2, z, 'water')
            ground[(x, z)] = None
    # arched bridge along x
    za, zb = BRIDGE_Z
    for z in (za, zb):
        w.put(x0, g, z, 'red_terracotta_stairs', facing='+x')
        w.put(x0 + 1, g + 1, z, 'red_terracotta_stairs', facing='+x')
        w.fill(x0 + 2, g + 1, z, x1 - 2, g + 1, z, 'spruce_slab', half='top')
        w.put(x1 - 1, g + 1, z, 'red_terracotta_stairs', facing='-x')
        w.put(x1, g, z, 'red_terracotta_stairs', facing='-x')
    for x in (x0 + 2, x1 - 2):
        w.put(x, g + 2, za - 1, POST)
        w.put(x, g + 2, zb + 1, POST)
    w.fill(x0 + 2, g + 2, za - 1, x1 - 2, g + 2, za - 1, 'oak_fence')
    w.fill(x0 + 2, g + 2, zb + 1, x1 - 2, g + 2, zb + 1, 'oak_fence')
    for x in (x0 + 2, x1 - 2):
        w.put(x, g + 2, za - 1, POST)
        w.put(x, g + 2, zb + 1, POST)


def build():
    w, ground = S.build_site()
    g = S.TOP_GROUND
    S.level(w, ground, 15, 45, 1, 19, g)
    pagoda(w, g)
    torii(w, ground)
    pond(w, ground, g)
    # gravel paths: torii to the pagoda door, pagoda to the bridge, bridge toward the house
    xm = (PAGODA_X[0] + PAGODA_X[1]) // 2
    S.path(w, ground, [(xm - 1, 0), (xm - 1, PAGODA_Z[0] - PLATFORM - 2)], name='gravel', width=3)
    S.path(w, ground, [(POND[1] + 1, BRIDGE_Z[0]), (PAGODA_X[0] - PLATFORM - 2, BRIDGE_Z[0])],
           name='gravel', width=2)
    hx = (S.HOUSE_X[0] + S.HOUSE_X[1]) // 2
    S.path(w, ground, [(POND[0] - 1, BRIDGE_Z[0]), (hx, BRIDGE_Z[0]), (hx, S.HOUSE_Z[0] - 1)],
           name='gravel', width=2)
    for x, z in LANTERNS:
        gg = ground[(x, z)]
        w.put(x, gg, z, 'cobblestone_wall')
        w.put(x, gg + 1, z, 'lantern')
    for x, z in CHERRY_TREES:
        S.tree(w, x, ground[(x, z)], z, log='spruce_log', leaves='cherry_leaves', trunk=4, r=3)
    # existing house restyled: white walls, red posts, dark tile roof
    S.house(w, wall=WALL, post=POST, roof=ROOF, roof_top='deepslate_tile_slab',
            floor='stone_bricks')
    S.sunflowers(w, ground, n=14, keep_out=[(14, 46, 0, 20)])
    return w


world = build()

if __name__ == '__main__':
    g = S.TOP_GROUND
    xm = (PAGODA_X[0] + PAGODA_X[1] + 1) / 2
    S.render_concept(world, 'concept6_pagoda_garden', 'Concept 6: Pagoda garden', [
        L('Three-tier pagoda', (xm, g + 10, PAGODA_Z[0] + 1), side='right'),
        L('Torii gate', (TORII_SPAN[1] + 0.5, g + TORII_H, TORII_Z), side='right'),
        L('Pond with arched bridge', ((POND[0] + POND[1] + 1) / 2, g + 1.5, BRIDGE_Z[0]),
          side='right'),
        L('Cherry trees', (CHERRY_TREES[0][0] + 0.5, g + 6, CHERRY_TREES[0][1]), side='left'),
        S.house_label(),
    ])
