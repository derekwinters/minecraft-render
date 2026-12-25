"""Concept 5: fortified manor.

A lived-in manor rather than a fortress: stone ground floors with jettied
half-timber upper storeys under steep dark roofs. The manor house is
stage 1 (module (1,1)); then a gate-court module (2,1) with a half-timber
gatehouse in a low crenellated wall, then an outbuildings module (3,1)
with a barn and a smithy. Each module's walls close it off, so the place
looks finished after every addition. Next module (1,0), a walled garden,
staked out.

Foundations: the manor house stands on a plinth EXTENDED DOWN the west
slope; the gate court and outbuildings sit on the hill CUT FLAT with
retaining edges.

All numbers are ESTIMATE (proposal) unless marked USER.

    python -m blockrender scenes/jarngard/concepts/concept5_fortified_manor.py
"""
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'greymantle')))   # greymantle kits (castle_site)

import castle_site as S  # noqa: E402

MANOR = ((1, 1), 12)        # ESTIMATE: plinth module
COURT = ((2, 1), 11)        # ESTIMATE: cut pad
OUTB = ((3, 1), 10)         # ESTIMATE: cut pad
NEXT = [(1, 0)]
STONE_FLOOR_H = 4           # ESTIMATE: stone ground storey height
TIMBER_H = 4                # ESTIMATE: each half-timber storey
COURT_WALL_H = 5            # ESTIMATE: low curtain around the court

STONE = 'cobblestone'
TRIM = 'stone_bricks'
FRAME = 'spruce_log'
INFILL = 'white_wool'       # plaster panels
ROOF = 'dark_oak_stairs'
ROOF_SLAB = 'dark_oak_slab'


def timber(w, x0, x1, z0, z1, y0, y1, every=4, win=True):
    """Half-timber storey: plaster box with a log frame (corners, posts
    every `every`, sill and head beams) and windows between posts."""
    w.hollow(x0, y0, z0, x1, y1, z1, INFILL)
    w.clear(x0 + 1, y0, z0 + 1, x1 - 1, y1, z1 - 1)
    for y in (y0, y1):
        for x in range(x0, x1 + 1):
            w.put(x, y, z0, FRAME)
            w.put(x, y, z1, FRAME)
        for z in range(z0, z1 + 1):
            w.put(x0, y, z, FRAME)
            w.put(x1, y, z, FRAME)
    for x in range(x0, x1 + 1, every):
        w.fill(x, y0, z0, x, y1, z0, FRAME)
        w.fill(x, y0, z1, x, y1, z1, FRAME)
    for z in range(z0, z1 + 1, every):
        w.fill(x0, y0, z, x0, y1, z, FRAME)
        w.fill(x1, y0, z, x1, y1, z, FRAME)
    w.fill(x1, y0, z0, x1, y1, z0, FRAME)
    w.fill(x1, y0, z1, x1, y1, z1, FRAME)
    w.fill(x0, y0, z1, x0, y1, z1, FRAME)
    if win:                         # a window in every other panel
        ym = (y0 + y1) // 2
        for k, x in enumerate(range(x0 + every // 2, x1, every)):
            if k % 2 == 0:
                w.put(x, ym, z0, 'glass_pane')
        for k, z in enumerate(range(z0 + every // 2, z1, every)):
            if k % 2 == 0:
                w.put(x0, ym, z, 'glass_pane')


def house(w, x0, x1, z0, z1, g, storeys=1, axis='x', chimney=True, door_x=None):
    """Stone ground storey, jettied half-timber storeys, steep gable roof."""
    top = g + STONE_FLOOR_H - 1
    S.box(w, x0, x1, z0, z1, g, top, STONE, deck=True)
    for x in range(x0 + 2, x1 - 1, 3):
        w.put(x, g + 2, z0, 'glass_pane')
    for z in range(z0 + 2, z1 - 1, 3):
        w.put(x0, g + 2, z, 'glass_pane')
    dx = door_x if door_x is not None else (x0 + x1) // 2
    w.clear(dx, g, z0, dx, g + 1, z0)
    w.door(dx, g, z0, 'dark_oak_door', facing='-z')
    y = top + 1
    jx0, jx1, jz0, jz1 = x0 - 1, x1 + 1, z0 - 1, z1 + 1     # jetty out by one
    for s in range(storeys):
        timber(w, jx0, jx1, jz0, jz1, y, y + TIMBER_H - 1)
        y += TIMBER_H
    w.fill(jx0 + 1, y - 1, jz0 + 1, jx1 - 1, y - 1, jz1 - 1, 'spruce_planks')
    ytop = S.gable_roof(w, jx0, jx1, jz0, jz1, y, ROOF, INFILL, axis=axis, overhang=1,
                        ridge=ROOF_SLAB)
    if chimney:
        cx = jx1 - 2 if axis == 'x' else (jx0 + jx1) // 2 + 2
        cz = (jz0 + jz1) // 2 + 1 if axis == 'x' else jz1 - 2
        w.fill(cx, g, cz, cx, ytop + 1, cz, TRIM)
    return ytop


def manor(w, c, g):
    x0, x1, z0, z1 = c
    # main range along x plus a cross wing at the west end (gable to the front)
    house(w, x0 + 8, x1 - 1, z0 + 6, z1 - 3, g, storeys=1, axis='x', door_x=x0 + 10)
    house(w, x0 + 2, x0 + 7, z0 + 3, z1 - 2, g, storeys=2, axis='z', chimney=False)
    # stair turret in the angle
    tx, tz = x0 + 12, z0 + 3
    S.box(w, tx, tx + 2, tz, tz + 2, g, g + STONE_FLOOR_H + 2 * TIMBER_H, TRIM)
    S.spire(w, tx - 1, tx + 3, tz - 1, tz + 3, g + STONE_FLOOR_H + 2 * TIMBER_H + 1,
            'deepslate_tile_stairs', 'deepslate_tiles')


def court(w, c, g):
    x0, x1, z0, z1 = c
    h = COURT_WALL_H
    # low wall on the front edge, ending at the manor on the west
    S.box(w, x0, x1, z0, z0 + 1, g, g + h - 1, TRIM)
    S.crenellate(w, x0, x1, z0, z0, g + h, mat=TRIM, sides='s')
    # half-timber gatehouse over the gate
    xm = (x0 + x1) // 2
    gx0, gx1, gz0, gz1 = xm - 3, xm + 3, z0 - 1, z0 + 4
    S.box(w, gx0, gx1, gz0, gz1, g, g + h - 1, STONE)
    timber(w, gx0 - 1, gx1 + 1, gz0 - 1, gz1 + 1, g + h, g + h + TIMBER_H - 1)
    S.gable_roof(w, gx0 - 1, gx1 + 1, gz0 - 1, gz1 + 1, g + h + TIMBER_H, ROOF, INFILL,
                 axis='z', overhang=1, ridge=ROOF_SLAB)
    w.clear(xm - 1, g, gz0, xm + 1, g + 3, gz1)
    S.gate(w, xm - 1, xm + 1, gz0, g, 4)
    w.put(xm - 2, g + 2, gz0 - 1, 'torch', wall='+z')
    w.put(xm + 2, g + 2, gz0 - 1, 'torch', wall='+z')
    # well in the yard
    w.fill(xm - 1, g, z0 + 9, xm + 1, g, z0 + 11, TRIM)
    w.put(xm, g, z0 + 10, 'water')
    for x, z in ((xm - 1, z0 + 9), (xm + 1, z0 + 11)):
        w.fill(x, g + 1, z, x, g + 2, z, 'oak_fence')
    w.fill(xm - 1, g + 3, z0 + 9, xm + 1, g + 3, z0 + 11, ROOF_SLAB)
    return xm


def outbuildings(w, c, g):
    x0, x1, z0, z1 = c
    h = COURT_WALL_H
    S.box(w, x0, x1, z0, z0 + 1, g, g + h - 1, TRIM)
    S.crenellate(w, x0, x1, z0, z0, g + h, mat=TRIM, sides='s')
    S.box(w, x1 - 1, x1, z0, z1, g, g + h - 1, TRIM)
    S.crenellate(w, x1, x1, z0, z1, g + h, mat=TRIM, sides='e')
    # corner tower caps the open corner
    S.box(w, x1 - 3, x1 + 1, z0 - 1, z0 + 3, g, g + h + 4, TRIM)
    S.crenellate(w, x1 - 3, x1 + 1, z0 - 1, z0 + 3, g + h + 5, mat=TRIM)
    # barn: timber frame on a low stone base, big roof
    bx0, bx1, bz0, bz1 = x0 + 2, x0 + 9, z0 + 6, z1 - 1
    w.fill(bx0, g, bz0, bx1, g, bz1, STONE)
    timber(w, bx0, bx1, bz0, bz1, g + 1, g + 4, win=False)
    w.clear((bx0 + bx1) // 2, g + 1, bz0, (bx0 + bx1) // 2 + 1, g + 3, bz0)
    S.gable_roof(w, bx0, bx1, bz0, bz1, g + 5, 'spruce_stairs', INFILL, axis='z', overhang=1,
                 ridge='spruce_slab')
    # smithy: small stone hut with a lean-to and a forge chimney
    sx0, sz0 = x0 + 11, z0 + 8
    S.box(w, sx0, sx0 + 2, sz0, sz0 + 4, g, g + 3, STONE, deck=False)
    S.gable_roof(w, sx0, sx0 + 2, sz0, sz0 + 4, g + 4, ROOF, STONE, axis='z', overhang=0,
                 ridge=ROOF_SLAB)
    w.fill(sx0 + 1, g, sz0 + 4, sx0 + 1, g + 7, sz0 + 4, TRIM)
    w.put(sx0 + 1, g, sz0 - 1, 'campfire')
    for x in range(bx0, bx0 + 3):
        w.put(x, g, z0 + 3, 'hay_block')


def build():
    w, ground = S.build_site()
    cc = S.cell(*COURT[0])
    oc = S.cell(*OUTB[0])
    mc = S.cell(*MANOR[0])
    S.cut_pad(w, ground, *cc, COURT[1], apron=0, top='grass_block')
    S.cut_pad(w, ground, *oc, OUTB[1], apron=0, top='grass_block')
    S.plinth(w, ground, *mc, MANOR[1], top='grass_block')
    for x in range(cc[0], cc[1] + 1):
        for z in range(cc[2] + 2, cc[3] + 1):
            if (x + z) % 3 == 0:
                w.put(x, COURT[1] - 1, z, 'gravel')
    manor(w, mc, MANOR[1])
    # garden wall round the manor's open west and front edges
    g = MANOR[1]
    for x in range(mc[0], mc[1] + 1):
        w.put(x, g, mc[2], 'cobblestone_wall')
    for z in range(mc[2], mc[3] + 1):
        w.put(mc[0], g, z, 'cobblestone_wall')
    xm = court(w, cc, COURT[1])
    outbuildings(w, oc, OUTB[1])
    S.ramp(w, ground, xm - 1, cc[2] - 3, COURT[1], path_to=0)
    S.seams(w, ground, (mc[0], oc[1], mc[2], mc[3]))
    S.finish(w, ground, [(mc[0], oc[1], mc[2], mc[3])], next_plots=NEXT)
    return w


world = build()

if __name__ == '__main__':
    S.render_concept(world, 'concept5_fortified_manor', 'Concept 5: Fortified manor')
