"""Concept 4: tower and bridge.

Two kinds of module only. A TOWER module is a 16x16 platform with one
big chamfered tower; it is complete on its own. A BRIDGE module is a
16-block curtain wall carried on arches over the slope, walkway on top,
joining two towers. The castle grows by adding a bridge and a tower at its
end, so every stage ends in a tower. Shown: crown tower (2,2), front tower
(2,0) and west tower (0,2) with bridges (2,1) and (1,2); next bridge
(3,2) staked out.

Foundations: the crown tower stands on the hill CUT FLAT (pad with a
retaining edge); the front and west towers stand on plinths EXTENDED DOWN
the slope with buttresses, and the bridge piers go straight down to the
ground.

All numbers are ESTIMATE (proposal) unless marked USER.

    python -m blockrender scenes/jarngard/concepts/concept4_tower_bridge.py
"""
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'greymantle')))   # greymantle kits (castle_site)

import castle_site as S  # noqa: E402

TOWERS = {                  # cell: (floor, foundation)
    (2, 2): (15, 'cut'),    # ESTIMATE: crown
    (2, 0): (7, 'plinth'),  # ESTIMATE: front slope
    (0, 2): (12, 'plinth'),  # ESTIMATE: west slope
}
BRIDGES = [((2, 1), 'z'), ((1, 2), 'x')]   # cell, run direction
NEXT = [(3, 2)]
TOWER_SIZE = 11             # ESTIMATE: tower 11x11 with 2-block chamfers
CHAMFER = 2
WALK = 23                   # ESTIMATE: bridge walkway level (one level for all)
TOWER_TOP = 28              # ESTIMATE: tower parapet walk level (same for all)
BRIDGE_W = 5                # ESTIMATE: bridge width (walkway 3 + parapets)
EXT = (3, 2)                # bridge ends run over the tower platforms to the tower
PIER_EVERY = 5              # ESTIMATE: arch spacing
STONE = 'stone_bricks'
DARK = 'deepslate_bricks'   # accent band and roofs
ROOF = 'deepslate_tile_stairs'


def chamfer_cells(x0, z0, n, c):
    out = []
    for x in range(x0, x0 + n):
        for z in range(z0, z0 + n):
            dx = min(x - x0, x0 + n - 1 - x)
            dz = min(z - z0, z0 + n - 1 - z)
            if dx + dz >= c:
                out.append((x, z, dx + dz == c or dx == 0 or dz == 0))
    return out


def tower(w, x0, z0, g):
    n = TOWER_SIZE
    cells = chamfer_cells(x0, z0, n, CHAMFER)
    for x, z, edge in cells:
        if edge:
            w.fill(x, g, z, x, TOWER_TOP - 1, z, STONE)
            if (x + z) % 2 == 0:
                w.put(x, TOWER_TOP, z, STONE)
        w.put(x, g - 1, z, STONE)
        w.put(x, TOWER_TOP - 1, z, STONE)
    # accent band at the walkway level and a dark roof cone above the deck
    for x, z, edge in cells:
        if edge:
            w.put(x, WALK + 3, z, DARK)
    inner = x0 + 3, z0 + 3, n - 6
    S.spire(w, inner[0], inner[0] + inner[2] - 1, inner[1], inner[1] + inner[2] - 1,
            TOWER_TOP, ROOF, 'deepslate_tiles', steep=2)
    for y in range(g + 4, TOWER_TOP - 2, 5):
        for x, z, edge in cells:
            if edge and (x - x0) == n // 2 or edge and (z - z0) == n // 2:
                w.put(x, y, z, 'glass_pane')
    xm = x0 + n // 2
    w.clear(xm, g, z0, xm, g + 1, z0)
    w.door(xm, g, z0, 'dark_oak_door', facing='-z')
    return cells


def bridge(w, ground, c, run):
    """Curtain wall bridge across a whole module, walkway at WALK."""
    x0, x1, z0, z1 = c
    if run == 'z':
        m = (x0 + x1) // 2 - BRIDGE_W // 2
        a0, a1, b0 = z0 - EXT[0], z1 + EXT[1], m
        put = lambda u, v, y, n, **k: w.put(v, y, u, n, **k)          # noqa: E731
        fill = lambda u, v, y0, y1, n: w.fill(v, y0, u, v, y1, u, n)  # noqa: E731
        gnd = lambda u, v: ground[(v, u)]                            # noqa: E731
    else:
        m = (z0 + z1) // 2 - BRIDGE_W // 2
        a0, a1, b0 = x0 - EXT[0], x1 + EXT[1], m
        put = lambda u, v, y, n, **k: w.put(u, y, v, n, **k)          # noqa: E731
        fill = lambda u, v, y0, y1, n: w.fill(u, y0, v, u, y1, v, n)  # noqa: E731
        gnd = lambda u, v: ground[(u, v)]                            # noqa: E731
    for u in range(a0, a1 + 1):
        k = (u - a0) % PIER_EVERY
        for v in range(b0, b0 + BRIDGE_W):
            outer = v in (b0, b0 + BRIDGE_W - 1)
            if k in (0, 1):                     # pier down to the ground
                fill(u, v, gnd(u, v) - 1, WALK - 1, STONE)
            else:                               # arch: deck plus a curved soffit
                fill(u, v, WALK - 3, WALK - 1, STONE)
                if k == 2:
                    put(u, v, WALK - 4, 'stone_brick_stairs',
                        facing=('-z' if run == 'z' else '-x'), half='top')
                elif k == PIER_EVERY - 1:
                    put(u, v, WALK - 4, 'stone_brick_stairs',
                        facing=('+z' if run == 'z' else '+x'), half='top')
            if outer:
                fill(u, v, WALK, WALK, STONE)
                if (u + v) % 2 == 0:
                    put(u, v, WALK + 1, STONE)


def build():
    w, ground = S.build_site()
    pads = {}
    for cij, (g, how) in sorted(TOWERS.items(), key=lambda t: t[1][1] != 'cut'):
        x0, x1, z0, z1 = S.cell(*cij)
        if how == 'cut':
            S.cut_pad(w, ground, x0, x1, z0, z1, g, apron=0, top='gravel')
        else:
            S.plinth(w, ground, x0, x1, z0, z1, g, top='gravel')
        S.crenellate(w, x0, x1, z0, z1, g)
        pads[cij] = (x0, z0, g)
    for cij, (x0, z0, g) in pads.items():
        m = (S.MOD - TOWER_SIZE) // 2
        tower(w, x0 + m, z0 + m, g)
        # gaps in the platform parapet for the bridges and the door
        xm = x0 + 8
        w.remove(xm, g, z0)
        w.remove(xm - 1, g, z0)
    for cij, run in BRIDGES:
        bridge(w, ground, S.cell(*cij), run)
    # path to the front tower
    fx0, fz0, fg = pads[(2, 0)]
    S.ramp(w, ground, fx0 + 7, fz0 - 1, fg, width=2, path_to=1)
    S.finish(w, ground, [S.cells(0, 2, 0, 2)], next_plots=NEXT)
    return w


world = build()

if __name__ == '__main__':
    S.render_concept(world, 'concept4_tower_bridge', 'Concept 4: Tower and bridge')
