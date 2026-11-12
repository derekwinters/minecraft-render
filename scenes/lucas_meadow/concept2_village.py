"""Concept 2: farming village.

Three small cottages around a stone well, dirt paths that step down the
terraces, a wheat field with a water channel, and the existing house joins
the village as the fourth house (restyled with log corners and a spruce
roof like the others). All dimensions are ESTIMATE (proposal); the site
comes from meadow_site.py.

    python -m blockrender scenes/lucas_meadow/concept2_village.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import L  # noqa: E402
import meadow_site as S  # noqa: E402

# ---------------------------------------------------------------- village (all ESTIMATE, proposal)
# cottages: (x0, x1, z0, z1, ridge axis, door side)
COTTAGES = [
    (19, 23, 4, 9, 'z', '-z'),     # ESTIMATE: 5x6, upper meadow left
    (34, 39, 3, 7, 'x', '-z'),     # ESTIMATE: 6x5, upper meadow right
    (21, 25, 19, 23, 'z', '-x'),   # ESTIMATE: 5x5, one terrace down toward the house
]
WELL = (28, 13)               # ESTIMATE: centre of a 3x3 well in the village square
SQUARE = (25, 31, 10, 16)     # ESTIMATE: gravel square around the well
FIELD = (34, 44, 11, 19)      # ESTIMATE: wheat field, 11x9 with a water channel


def well(w, ground, cx, cz):
    g = ground[(cx, cz)]
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx or dz:
                w.put(cx + dx, g, cz + dz, 'cobblestone')
    w.put(cx, g - 1, cz, 'water')
    w.put(cx, g, cz, 'water')
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        w.fill(cx + dx, g + 1, cz + dz, cx + dx, g + 2, cz + dz, 'oak_fence')
    w.fill(cx - 1, g + 3, cz - 1, cx + 1, g + 3, cz + 1, 'spruce_slab')


def build():
    w, ground = S.build_site()
    g = S.TOP_GROUND
    sx0, sx1, sz0, sz1 = SQUARE
    S.level(w, ground, sx0, sx1, sz0, sz1, g, top='gravel')
    well(w, ground, *WELL)
    doors = []
    for x0, x1, z0, z1, axis, side in COTTAGES:
        pg = S.pad(w, ground, x0 - 1, x1 + 1, z0 - 1, z1 + 1)
        S.cottage(w, x0, x1, z0, z1, pg, axis=axis, door=(side, None))
        if side == '-z':
            doors.append(((x0 + x1) // 2, z0 - 1))
        else:
            doors.append((x0 - 1, (z0 + z1) // 2))
    # wheat field: farmland rows with a water channel down the middle
    fx0, fx1, fz0, fz1 = FIELD
    S.level(w, ground, fx0 - 1, fx1 + 1, fz0 - 1, fz1 + 1, g)
    fm = (fz0 + fz1) // 2
    for x in range(fx0, fx1 + 1):
        for z in range(fz0, fz1 + 1):
            if z == fm:
                w.put(x, g - 1, z, 'water')
            else:
                w.put(x, g - 1, z, 'farmland')
                w.put(x, g, z, 'wheat')
    for x in range(fx0 - 1, fx1 + 2):
        for z in (fz0 - 1, fz1 + 1):
            w.put(x, g, z, 'oak_fence')
    for z in range(fz0, fz1 + 1):
        w.put(fx1 + 1, g, z, 'oak_fence')
    w.put(fx0 - 1, g, fz0 + 1, 'hay_block')
    # paths: square to each door, and down the terraces to the existing house
    wx, wz = WELL
    for dx, dz in doors:
        S.path(w, ground, [(wx, sz0 - 1 if dz < sz0 else wz), (dx, dz)])
    hx = (S.HOUSE_X[0] + S.HOUSE_X[1]) // 2
    S.path(w, ground, [(sx0 - 1, wz), (hx, wz), (hx, S.HOUSE_Z[0] - 1)])
    S.path(w, ground, [(wx, sz1 + 1), (wx, 24)])
    # the existing house as a village house: log corners, spruce roof
    S.house(w, wall='oak_planks', post='oak_log', roof='spruce_stairs', roof_top='spruce_slab',
            floor='cobblestone')
    S.tree(w, 16, ground[(16, 14)], 14)
    S.tree(w, 42, ground[(42, 26)], 26)
    S.sunflowers(w, ground, keep_out=[(sx0, sx1, sz0, sz1), (fx0 - 1, fx1 + 1, fz0 - 1, fz1 + 1)])
    return w


world = build()

if __name__ == '__main__':
    g = S.TOP_GROUND
    c0 = COTTAGES[0]
    S.render_concept(world, 'concept2_village', 'Concept 2: Farming village', [
        L('Village cottages', ((c0[0] + c0[1] + 1) / 2, g + 4, c0[2]), side='left'),
        L('Well and village square', (WELL[0] + 0.5, g + 3.5, WELL[1]), side='right'),
        L('Wheat field', (FIELD[0] + 3.5, g + 0.5, FIELD[3] - 1.5), side='right'),
        S.house_label(),
    ])
