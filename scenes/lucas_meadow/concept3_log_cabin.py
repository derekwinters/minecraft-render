"""Concept 3: log cabin homestead.

One bigger spruce-log cabin with a covered front porch and a cobblestone
chimney, a fenced cow pasture with a hay feeder and a woodpile. The
existing house is restyled in spruce logs to match. All dimensions are
ESTIMATE (proposal); the site comes from meadow_site.py.

    python -m blockrender scenes/lucas_meadow/concept3_log_cabin.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import L  # noqa: E402
import meadow_site as S  # noqa: E402

# ---------------------------------------------------------------- homestead (all ESTIMATE, proposal)
CABIN_X = (22, 32)        # ESTIMATE: 11 wide
CABIN_Z = (6, 13)         # ESTIMATE: 8 deep
CABIN_WALL_H = 4          # ESTIMATE
PORCH_D = 3               # ESTIMATE: porch depth in front of the cabin (toward -z)
CHIMNEY_X = 33            # ESTIMATE: chimney on the right gable end
CHIMNEY_TOP = 13          # ESTIMATE: height above ground
PASTURE = (35, 45, 4, 18)  # ESTIMATE: fenced pasture x0, x1, z0, z1
WOODPILE = (19, 20, 11, 13)  # ESTIMATE: log stack beside the cabin (x0, x1, z0, z1)
WOODPILE_H = 2

LOG = 'spruce_log'


def cow(w, x, y, z, flip=False):
    """Blocky stand-in for a cow: white/brown body, a head, on 1-high legs."""
    dx = -1 if flip else 1
    w.put(x, y, z, 'oak_fence')
    w.put(x + dx, y, z, 'oak_fence')
    w.put(x, y + 1, z, 'white_wool')
    w.put(x + dx, y + 1, z, 'spruce_planks')
    w.put(x + 2 * dx, y + 1, z, 'dark_oak_planks')


def build():
    w, ground = S.build_site()
    g = S.TOP_GROUND
    x0, x1 = CABIN_X
    z0, z1 = CABIN_Z
    S.level(w, ground, x0 - 4, x1 + 2, z0 - PORCH_D - 2, z1 + 2, g)
    # cabin: log walls on a cobblestone footing, steep spruce roof
    S.cottage(w, x0, x1, z0, z1, g, wall=LOG, post=LOG, roof='spruce_stairs',
              base='cobblestone', wall_h=CABIN_WALL_H, axis='x', door=('-z', 3))
    # porch: plank deck, fence posts, slab roof
    pz0 = z0 - PORCH_D
    w.fill(x0, g - 1, pz0, x1, g - 1, z0 - 1, 'spruce_planks')
    for x in (x0, x0 + 5, x1):
        w.fill(x, g, pz0, x, g + 2, pz0, 'oak_fence')
    for x in range(x0, x1 + 1):
        for z in range(pz0, z0):
            w.put(x, g + 3, z, 'spruce_slab')
    w.put(x0 + 8, g, pz0 + 1, 'oak_stairs', facing='+z')   # porch bench-chair
    w.put(x0 + 6, g + 2, pz0, 'lantern', hanging=True)
    # chimney on the right gable end
    cz = (z0 + z1) // 2
    w.fill(CHIMNEY_X, g - 1, cz - 1, CHIMNEY_X + 1, g + CHIMNEY_TOP - 1, cz + 1, 'cobblestone')
    w.put(CHIMNEY_X, g + CHIMNEY_TOP, cz, 'campfire')
    # woodpile
    wx0, wx1, wz0, wz1 = WOODPILE
    w.fill(wx0, g, wz0, wx1, g + WOODPILE_H - 1, wz1, 'oak_log')
    w.fill(wx0 - 1, g, wz0, wx0 - 1, g, wz1, 'oak_log')
    # pasture with fence, gate gap, hay feeder and cows
    px0, px1, pz0_, pz1 = PASTURE
    pg = S.pad(w, ground, px0, px1, pz0_, pz1, at=g)
    for x in range(px0, px1 + 1):
        for z in range(pz0_, pz1 + 1):
            if x in (px0, px1) or z in (pz0_, pz1):
                w.put(x, pg, z, 'oak_fence')
    w.remove(px0, pg, pz0_ + 5)
    w.put(px0 + 4, pg, pz0_ + 6, 'hay_block')
    w.put(px0 + 4, pg, pz0_ + 7, 'hay_block')
    cow(w, px0 + 2, pg, pz0_ + 2)
    cow(w, px0 + 6, pg, pz0_ + 10, flip=True)
    cow(w, px0 + 7, pg, pz0_ + 4)
    # paths and trees
    S.path(w, ground, [(x0 + 3, pz0 - 1), (x0 + 3, z0 - PORCH_D - 2)])
    hx = (S.HOUSE_X[0] + S.HOUSE_X[1]) // 2
    S.path(w, ground, [(x0 + 3, pz0 - 2), (hx, pz0 - 2), (hx, S.HOUSE_Z[0] - 1)])
    S.path(w, ground, [(x1 + 1, pz0 - 2), (px0 - 1, pz0 - 2), (px0 - 1, pz0_ + 5)])
    for tx, tz in ((15, 19), (25, 22), (43, 25)):
        S.tree(w, tx, ground[(tx, tz)], tz, log='spruce_log', trunk=5)
    # existing house in spruce logs to match the cabin
    S.house(w, wall='spruce_planks', post=LOG, roof='spruce_stairs', roof_top='spruce_slab',
            floor='cobblestone')
    S.sunflowers(w, ground, keep_out=[(x0 - 4, x1 + 2, z0 - PORCH_D - 2, z1 + 2),
                                      (px0, px1, pz0_, pz1)])
    return w


world = build()

if __name__ == '__main__':
    g = S.TOP_GROUND
    cz = (CABIN_Z[0] + CABIN_Z[1]) // 2
    S.render_concept(world, 'concept3_log_cabin', 'Concept 3: Log cabin homestead', [
        L('Log cabin with porch', (CABIN_X[0] + 7.5, g + 2, CABIN_Z[0] - PORCH_D), side='right'),
        L('Stone chimney', (CHIMNEY_X + 1, g + CHIMNEY_TOP - 2, cz - 1), side='right'),
        L('Cow pasture', (PASTURE[0] + 3, g + 1.5, PASTURE[2] + 2), side='right'),
        L('Woodpile', (WOODPILE[0], g + 1.5, WOODPILE[2] + 1), side='left'),
        S.house_label(),
    ])
