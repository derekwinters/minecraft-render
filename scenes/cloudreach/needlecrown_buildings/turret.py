"""Cloudreach, Needlecrown Grand building: a turret from the turret ring.

    python -m blockrender scenes/cloudreach/needlecrown_buildings/turret.py

A round stone shaft with chiseled bands and open arrow slits at the four
compass points, a corbel of upside-down stone brick stairs carrying a wider
watch chamber with purple glass windows, and a tall amethyst cone with a gold
finial. Inside, a spiral stair of stone brick stairs winds round a stone core
from the spruce door up through the chamber floor. It stands on a paved pad
where the ring's parapet meets it on both sides.

Every size is an ESTIMATE (the city's turrets are radius 2 to 3 at massing
level; this detailed version is radius 3 with a radius 4 chamber).
Writes out/cloudreach_needlecrown_turret_{iso,iso_back,front,plan,cutaway}.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nbkit as N                       # noqa: E402
from blockrender import World, L        # noqa: E402

NAME = 'Turret'
SLUG = 'turret'

R = 3                    # shaft radius, outside (ESTIMATE; the city's turrets are 2 to 3)
SHAFT_TOP = 10           # shaft wall rows y 1 to 10 (ESTIMATE)
BAND_EVERY = 4           # chiseled band every this many rows (ESTIMATE)
CHAMBER_R = R + 1        # watch chamber radius, carried on the corbel (ESTIMATE)
CHAMBER_FLOOR = SHAFT_TOP + 1   # corbel ring and chamber floor, y 11 (walking surface 12)
CHAMBER_H = 4            # chamber wall rows, y 12 to 15 (ESTIMATE)
ROOF_R = CHAMBER_R + 1   # cone radius at the eaves, one block of overhang (ESTIMATE)
ROOF_H = 9               # cone height (ESTIMATE: "tall, needle-like" to match the city)
SLIT_YS = (3, 7)         # arrow slits, 2 tall from these rows, at the four compass points (ESTIMATE)
STEPS_PER_TURN = 8       # spiral stair (ESTIMATE)
PAD = 4                  # paved pad round the shaft, blocks (ESTIMATE)
PARAPET_RUN = 5          # parapet length each side of the turret (ESTIMATE)

CX = CZ = R              # shaft centre, so the front of the shaft touches z = 0


def disc(r):
    return N.K.disc(CX, CZ, r)


def ring(r):
    return N.K.perimeter(disc(r))


def toward_centre(x, z):
    """Cardinal side of a rim cell that faces the shaft's axis."""
    dx, dz = CX - x, CZ - z
    if abs(dx) >= abs(dz):
        return '+x' if dx > 0 else '-x'
    return '+z' if dz > 0 else '-z'


def tangent(dx, dz):
    """Cardinal direction of travel (counter-clockwise seen from above, x right, z into the
    page) at offset (dx, dz) from the axis: the way the stair's tall back faces."""
    tx, tz = -dz, dx
    if abs(tx) >= abs(tz):
        return '+x' if tx > 0 else '-x'
    return '+z' if tz > 0 else '-z'


def build():
    w = World()
    # pad and the ring's parapet meeting the turret on both sides
    w.fill(CX - R - PAD, 0, CZ - R - PAD, CX + R + PAD, 0, CZ + R + PAD, N.PAVE)
    for x in list(range(CX - R - PARAPET_RUN, CX - R)) + list(range(CX + R + 1, CX + R + PARAPET_RUN + 1)):
        w.put(x, 1, CZ, N.TRIM)
        w.put(x, 2, CZ, N.PARAPET)
    # shaft: andesite with chiseled bands, a stone brick base course
    inside = disc(R) - ring(R)
    for x, z in ring(R):
        for y in range(1, SHAFT_TOP + 1):
            b = N.TRIM if y == 1 else N.CORBEL_BAND if y % BAND_EVERY == 0 else N.WALL
            w.put(x, y, z, b)
    for x, z in disc(R):
        w.put(x, 0, z, N.TRIM if (x, z) in ring(R) else N.PAVE)
    # corbel: upside-down stairs round the rim at the chamber's radius
    for x, z in ring(CHAMBER_R):
        w.put(x, CHAMBER_FLOOR, z, N.TRIM_STAIRS, facing=toward_centre(x, z), half='top')
    for x, z in disc(CHAMBER_R) - ring(CHAMBER_R):
        w.put(x, CHAMBER_FLOOR, z, N.WOOD if (x, z) in inside else N.TRIM)
    # chamber walls with purple glass at the four compass points, a chiseled band at the eaves
    for x, z in ring(CHAMBER_R):
        for y in range(CHAMBER_FLOOR + 1, CHAMBER_FLOOR + CHAMBER_H + 1):
            top = y == CHAMBER_FLOOR + CHAMBER_H
            w.put(x, y, z, N.CORBEL_BAND if top else N.WALL)
    for x, z in ((CX, CZ - CHAMBER_R), (CX, CZ + CHAMBER_R), (CX - CHAMBER_R, CZ), (CX + CHAMBER_R, CZ)):
        axis = 'x' if x == CX else 'z'
        for y in (CHAMBER_FLOOR + 2, CHAMBER_FLOOR + 3):
            N.pane(w, x, y, z, axis)
    # cone roof with a gold finial
    eaves = CHAMBER_FLOOR + CHAMBER_H + 1
    N.K.cone(w, CX, CZ, eaves, ROOF_H, ROOF_R, N.ROOF_CAP, tip=N.GOLD)
    for x, z in disc(ROOF_R - 1) - ring(ROOF_R - 1):          # ceiling under the cone
        w.put(x, eaves, z, N.WOOD)
    # door, arrow slits
    N.door(w, CX, 1, CZ - R, '-z')
    w.put(CX, 3, CZ - R, N.CORBEL_BAND)
    w.put(CX + 1, 3, CZ - R - 1, 'lantern', hanging=True)
    w.put(CX + 1, 4, CZ - R - 1, 'chain')
    for y0 in SLIT_YS:
        for x, z in ((CX - R, CZ), (CX + R, CZ), (CX, CZ + R)) + (((CX, CZ - R),) if y0 > 3 else ()):
            for y in (y0, y0 + 1):
                w.remove(x, y, z)
    # spiral stair round a stone core, counter-clockwise from the door
    for y in range(1, CHAMBER_FLOOR + 1):
        w.put(CX, y, CZ, N.TRIM)
    start = math.atan2(-1, 0)                                   # the door side (-z)
    steps = CHAMBER_FLOOR                                       # step k at y = 1 + k, the last in the floor
    sector = {}
    for x, z in inside - {(CX, CZ)}:
        dx, dz = x - CX, z - CZ
        a = (math.atan2(dz, dx) - start) % (2 * math.pi)
        sector[(x, z)] = int(a / (2 * math.pi) * STEPS_PER_TURN) % STEPS_PER_TURN
    for k in range(steps):
        y = 1 + k
        for (x, z), s in sector.items():
            if s == k % STEPS_PER_TURN:
                w.put(x, y, z, N.TRIM_STAIRS, facing=tangent(x - CX, z - CZ))
    # open the chamber floor over the last two steps
    for (x, z), s in sector.items():
        if s in ((steps - 2) % STEPS_PER_TURN, (steps - 3) % STEPS_PER_TURN):
            w.remove(x, CHAMBER_FLOOR, z)
    # chamber: a guard's table and stool, barrels, a lantern
    fy = CHAMBER_FLOOR + 1
    N.table(w, CX + 2, fy, CZ + 1)
    w.put(CX + 2, fy, CZ + 2, N.WOOD_STAIRS, facing='+z')
    w.put(CX - 2, fy, CZ + 2, 'barrel')
    w.put(CX - 2, fy, CZ + 1, 'barrel')
    w.put(CX - 2, fy + 1, CZ + 2, 'lantern')
    w.put(CX, eaves - 1, CZ, 'lantern', hanging=True)
    return w, eaves


def main():
    w, eaves = build()
    top = eaves + ROOF_H + 1
    labels = {
        'iso': [L('Gold finial', (CX + 0.5, top + 0.5, CZ + 0.5), side='right'),
                L(f'Amethyst cone, {ROOF_H} high', (CX + 0.5, eaves + 3, CZ - 2), side='right'),
                L('Watch chamber, purple glass at the compass points', (CX + 0.5, CHAMBER_FLOOR + 3.5, CZ - CHAMBER_R),
                  side='right'),
                L('Corbel of upside-down stone brick stairs', (CX - CHAMBER_R, CHAMBER_FLOOR + 0.5, CZ + 0.5),
                  side='left'),
                L('Arrow slits', (CX - R, SLIT_YS[1] + 1, CZ + 0.5), side='left'),
                L(f'Chiseled band every {BAND_EVERY} rows', (CX - 2, BAND_EVERY + 0.5, CZ - 2), side='left'),
                L('Spruce door under a lantern', (CX + 0.5, 1.5, CZ - R), side='right'),
                L('The ring parapet', (CX - R - 3.5, 2.5, CZ + 0.5), side='left')],
        'back': [L('Arrow slits at the four compass points', (CX + 0.5, SLIT_YS[0] + 1, CZ + R + 1), side='right'),
                 L('Chamber window', (CX + CHAMBER_R + 1, CHAMBER_FLOOR + 3, CZ + 0.5), side='right')],
        'front': [L(f'Finial, {top} up', (CX + 0.5, top + 1, 0), side='right'),
                  L(f'Eaves, {eaves} up', (CX - ROOF_R, eaves, 0), side='left'),
                  L(f'Chamber floor, walking surface {CHAMBER_FLOOR + 1} up', (CX - CHAMBER_R, CHAMBER_FLOOR + 1, 0),
                    side='left'),
                  L(f'Shaft {2 * R + 1} across', (CX + R + 1, 5, 0), side='right'),
                  L(f'Chamber {2 * CHAMBER_R + 1} across', (CX + CHAMBER_R + 1, CHAMBER_FLOOR + 2, 0), side='right')],
        'plan': [L(f'Spiral stair, {STEPS_PER_TURN} steps a turn', (CX + 1.5, 2, CZ - 0.5), side='right'),
                 L('Stone core', (CX + 0.5, 2, CZ + 0.5), side='left'),
                 L('Door (its chiseled lintel seen from above)', (CX + 0.5, 3, CZ - R + 0.5), side='left'),
                 L('Arrow slit', (CX + R + 0.5, 3, CZ + 0.5), side='right'),
                 L('Ring parapet', (CX - R - 2.5, 3, CZ + 0.5), side='left')],
        'cutaway': [L(f'Spiral stair round a stone core, {CHAMBER_FLOOR} steps', (CX + 1.5, 5, CZ + 1.5),
                      side='right'),
                    L('Watch chamber: table, stool, barrels', (CX - 1.5, CHAMBER_FLOOR + 1.5, CZ + 2.5), side='left'),
                    L('Stair comes up through the floor', (CX + 0.5, CHAMBER_FLOOR + 1, CZ + 1), side='right'),
                    L('Wood ceiling under the cone', (CX + 1.5, eaves + 1, CZ + 1.5), side='left'),
                    L('Arrow slit', (CX + R, SLIT_YS[1] + 1, CZ + 0.5), side='right')],
    }
    notes = {'iso': f'Shaft {2 * R + 1} across, chamber {2 * CHAMBER_R + 1} across, finial {top} blocks up. '
                    'Same stone, purple glass, amethyst and gold as the city\'s turret ring.',
             'back': 'The back faces out over the ring\'s edge: slits on every side.',
             'front': 'Front elevation, every block to scale.',
             'plan': 'Plan at the ground floor, through the lower slits: the stair winds up round the core from the door.',
             'cutaway': 'Front half removed through the axis.'}
    N.views(SLUG, NAME, w, (CX - R, CX + R, CZ - R, CZ + R, top), labels, {'z': (CZ, None)}, 3, notes)


if __name__ == '__main__':
    main()
