"""Concept 1: hilltop keep first.

Stage 1 is a square keep on the crown of the hill (module (2,2)). The castle
then rings outward one 16x16 module at a time: wall bays and corner towers.
Shown here after four more modules: west wall bay (1,2), corner tower
(1,1), gate bay (2,1) and corner tower (3,1); the next bay (3,2) is staked
out. Every open wall end stops at a capped end pier, so each stage reads
finished.

Foundations: the keep sits on the crown CUT FLAT (levelled pad with a
stone retaining edge); the outer wall modules on the front slope stand on
plinths EXTENDED DOWN to the terrain, with buttresses.

All numbers are ESTIMATE (proposal) unless marked USER.

    python -m blockrender scenes/jarngard/concepts/concept1_hilltop_keep.py
"""
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'greymantle')))   # greymantle kits (castle_site)

import castle_site as S  # noqa: E402

KEEP_CELL = (2, 2)          # USER: start with one structure; on the crown
KEEP_FLOOR = 14             # ESTIMATE: crown pad level
KEEP_SIZE = 12              # ESTIMATE: 12x12 keep centred in its 16x16 module
KEEP_H = 18                 # ESTIMATE: keep wall height
TURRET = 3                  # ESTIMATE: 3x3 corner turrets on the keep
TURRET_UP = 3               # ESTIMATE: turrets rise 3 above the keep roof
WALL_T = 2                  # ESTIMATE: curtain wall thickness
WALL_H = 8                  # ESTIMATE: curtain wall height above the bay floor
TOWER = 7                   # ESTIMATE: corner tower 7x7
TOWER_H = 13                # ESTIMATE
PIER = 3                    # ESTIMATE: capped end pier where a wall stops
BAY_FLOOR = 11              # ESTIMATE: outer ring level (plinth on the slope)
GATE_W = 3                  # ESTIMATE
GATE_H = 4
NEXT = [(3, 2)]             # staked-out next module

STONE = S.STONE


def keep(w, ground):
    x0, x1, z0, z1 = S.cell(*KEEP_CELL)
    S.cut_pad(w, ground, x0, x1, z0, z1, KEEP_FLOOR, apron=0)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.put(x, KEEP_FLOOR - 1, z, 'gravel')
    m = (MOD - KEEP_SIZE) // 2
    kx0, kx1, kz0, kz1 = x0 + m, x0 + m + KEEP_SIZE - 1, z0 + m, z0 + m + KEEP_SIZE - 1
    g = KEEP_FLOOR
    top = g + KEEP_H - 1
    S.box(w, kx0, kx1, kz0, kz1, g, top, STONE)
    S.crenellate(w, kx0 - 1, kx1 + 1, kz0 - 1, kz1 + 1, top + 1)
    for x in range(kx0 - 1, kx1 + 2):
        w.put(x, top, kz0 - 1, STONE)
        w.put(x, top, kz1 + 1, STONE)
    for z in range(kz0 - 1, kz1 + 2):
        w.put(kx0 - 1, top, z, STONE)
        w.put(kx1 + 1, top, z, STONE)
    S.corbel(w, kx0 - 1, kx1 + 1, kz0 - 1, kz1 + 1, top - 1)
    for tx in (kx0 - 1, kx1 - TURRET + 2):
        for tz in (kz0 - 1, kz1 - TURRET + 2):
            w.fill(tx, top, tz, tx + TURRET - 1, top + TURRET_UP, tz + TURRET - 1, STONE)
            S.pyramid_roof(w, tx, tx + TURRET - 1, tz, tz + TURRET - 1, top + TURRET_UP + 1,
                           'deepslate_tile_stairs', 'deepslate_tiles')
    S.windows(w, kx0, kx1, kz0, kz1, (g + 5, g + 10, g + 14), every=3, faces='swne')
    km = (kx0 + kx1) // 2
    w.clear(km, g, kz0, km + 1, g + 2, kz0)
    w.door(km, g, kz0, 'dark_oak_door', facing='-z')
    w.door(km + 1, g, kz0, 'dark_oak_door', facing='-z', hinge='right')
    S.flag(w, km, top + 1, (kz0 + kz1) // 2, pole=4)
    return kx0, kx1, kz0, kz1


MOD = S.MOD


def bay_pad(w, ground, i, j):
    x0, x1, z0, z1 = S.cell(i, j)
    S.plinth(w, ground, x0, x1, z0, z1, BAY_FLOOR, top='grass_block')
    return x0, x1, z0, z1


def wall_x(w, x0, x1, z0, g):
    """Curtain wall running along x, outer face at z0."""
    S.box(w, x0, x1, z0, z0 + WALL_T - 1, g, g + WALL_H - 1, STONE)
    S.crenellate(w, x0, x1, z0, z0, g + WALL_H, sides='s')


def wall_z(w, z0, z1, x0, g, outer='w'):
    """Curtain wall running along z from x0, outer face west or east."""
    S.box(w, x0, x0 + WALL_T - 1, z0, z1, g, g + WALL_H - 1, STONE)
    xo = x0 if outer == 'w' else x0 + WALL_T - 1
    S.crenellate(w, xo, xo, z0, z1, g + WALL_H, sides='w')


def pier(w, x0, z0, g):
    """Capped end pier: a short square tower that closes an open wall end."""
    S.box(w, x0, x0 + PIER - 1, z0, z0 + PIER - 1, g, g + WALL_H + 1, STONE)
    S.crenellate(w, x0, x0 + PIER - 1, z0, z0 + PIER - 1, g + WALL_H + 2)


def corner_tower(w, x0, z0, g):
    x1, z1 = x0 + TOWER - 1, z0 + TOWER - 1
    top = g + TOWER_H - 1
    S.box(w, x0, x1, z0, z1, g, top, STONE)
    S.corbel(w, x0, x1, z0, z1, top)
    S.spire(w, x0 - 1, x1 + 1, z0 - 1, z1 + 1, top + 1, 'deepslate_tile_stairs',
            'deepslate_tiles')
    S.windows(w, x0, x1, z0, z1, (g + 4, g + 8), every=3, faces='sw')


def build():
    w, ground = S.build_site()
    g = BAY_FLOOR
    # ring modules first (plinths), then the keep's cut pad on the crown
    west = bay_pad(w, ground, 1, 2)
    sw = bay_pad(w, ground, 1, 1)
    gate = bay_pad(w, ground, 2, 1)
    se = bay_pad(w, ground, 3, 1)
    keep(w, ground)
    # west bay: wall along its west edge, end pier at the north (open) end
    wall_z(w, west[2], west[3] - PIER, west[0], g)
    pier(w, west[0], west[3] - PIER + 1, g)
    # corner towers at the outer corners, walls to the module edges
    corner_tower(w, sw[0], sw[2], g)
    wall_z(w, sw[2] + TOWER, sw[3], sw[0], g)
    wall_x(w, sw[0] + TOWER, sw[1], sw[2], g)
    corner_tower(w, se[1] - TOWER + 1, se[2], g)
    wall_x(w, se[0], se[1] - TOWER, se[2], g)
    wall_z(w, se[2] + TOWER, se[3] - PIER, se[1] - WALL_T + 1, g, outer='e')
    pier(w, se[1] - PIER + 1, se[3] - PIER + 1, g)
    # gate bay: wall with twin gate towers in the middle
    wall_x(w, gate[0], gate[1], gate[2], g)
    xm = (gate[0] + gate[1]) // 2
    for tx in (xm - 4, xm + 2):
        S.box(w, tx, tx + 3, gate[2] - 1, gate[2] + 3, g, g + WALL_H + 3, STONE)
        S.crenellate(w, tx, tx + 3, gate[2] - 1, gate[2] + 3, g + WALL_H + 4)
    S.box(w, xm - 1, xm + 1, gate[2] - 1, gate[2] + 3, g, g + WALL_H + 1, STONE)
    S.crenellate(w, xm - 1, xm + 1, gate[2] - 1, gate[2] - 1, g + WALL_H + 2, sides='s')
    w.clear(xm - 1, g, gate[2] - 1, xm + 1, g + GATE_H - 1, gate[2] + 3)
    S.gate(w, xm - 1, xm + 1, gate[2] - 1, g, GATE_H)
    for tx in (xm - 4, xm + 5):
        w.put(tx, g + 6, gate[2] - 1, 'glass_pane')
    w.put(xm - 2, g + 2, gate[2] - 2, 'torch', wall='+z')
    w.put(xm + 2, g + 2, gate[2] - 2, 'torch', wall='+z')
    # ramp/stair down from the gate to the foot of the hill
    S.ramp(w, ground, xm - 1, gate[2] - 2, g, path_to=0)
    # courtyard path to the keep
    S.path(w, ground, [(xm - 1, gate[2] + 4), (xm - 1, S.cell(*KEEP_CELL)[2] - 1)],
           name='gravel', width=3)
    # module seams: pilasters on the outer walls, lines on the bailey grass
    front = S.cell(1, 1)[2]
    S.pilasters(w, ground, S.cell(1, 1)[0], S.cell(3, 1)[1], front, g + WALL_H)
    S.pilasters_z(w, ground, S.cell(1, 1)[2], S.cell(1, 2)[3], S.cell(1, 1)[0], g + WALL_H)
    S.seams(w, ground, S.cells(1, 3, 1, 2))
    S.finish(w, ground, [S.cells(1, 3, 1, 2)], next_plots=NEXT)
    return w


world = build()

if __name__ == '__main__':
    S.render_concept(world, 'concept1_hilltop_keep', 'Concept 1: Hilltop keep first')
