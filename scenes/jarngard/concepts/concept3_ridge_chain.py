"""Concept 3: ridge chain.

The modules line up along the hill's east-west ridge (row j=2), all one
depth, so the castle grows lengthways: gatehouse, hall, keep. A tower caps
each end of the chain, so it is closed and finished at every stage (to
grow, move the end tower out one module and fill the gap). Red tile roofs
make it read apart from the other concepts.

Foundations: the west end (gatehouse + tower) is on the steep west slope
on a plinth EXTENDED DOWN to the terrain; the hall and keep sit on the
crest CUT FLAT with retaining edges.

All numbers are ESTIMATE (proposal) unless marked USER.

    python -m blockrender scenes/jarngard/concepts/concept3_ridge_chain.py
"""
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'greymantle')))   # greymantle kits (castle_site)

import castle_site as S  # noqa: E402

ROW = 2                     # ESTIMATE: the ridge row of the module grid
BAND = (43, 52)             # ESTIMATE: chain depth (z) shared by every module
FLOORS = {0: 12, 1: 14, 2: 15, 3: 14}   # ESTIMATE: per-module floor level
PLINTH_MODS = (0, 3)        # extended foundations at both ends (slopes)
END_TOWER = 7               # ESTIMATE: end towers 7x7
END_TOWER_H = 17
GATE_H = 10                 # ESTIMATE: gatehouse wall height
HALL_WALL = 7               # ESTIMATE
KEEP_H = 17                 # ESTIMATE
ROOF = 'red_terracotta_stairs'
ROOF_TOP = 'red_terracotta'
STONE = S.STONE
NEXT = [(3, 1)]


def end_tower(w, x0, z0, g):
    x1, z1 = x0 + END_TOWER - 1, z0 + END_TOWER - 1
    top = g + END_TOWER_H - 1
    S.box(w, x0, x1, z0, z1, g, top, STONE)
    S.corbel(w, x0, x1, z0, z1, top - 1)
    S.spire(w, x0 - 1, x1 + 1, z0 - 1, z1 + 1, top, ROOF, ROOF_TOP)
    S.windows(w, x0, x1, z0, z1, (g + 5, g + 10), every=3, faces='swne')


def gatehouse(w, x0, x1, g):
    z0, z1 = BAND
    S.box(w, x0, x1, z0, z1, g, g + GATE_H - 1, STONE)
    S.crenellate(w, x0, x1, z0, z1, g + GATE_H)
    for tx in (x0, x1 - 2):          # twin half-round fronts as square bastions
        S.box(w, tx, tx + 2, z0 - 2, z0, g, g + GATE_H + 1, STONE)
        S.crenellate(w, tx, tx + 2, z0 - 2, z0, g + GATE_H + 2)
    xm = (x0 + x1) // 2
    w.clear(xm - 1, g, z0 - 2, xm + 1, g + 3, z1)
    S.gate(w, xm - 1, xm + 1, z0, g, 4)
    S.windows(w, x0, x1, z0, z1, (g + 6,), every=3, faces='s', off=3)


def hall(w, x0, x1, g):
    z0, z1 = BAND[0] + 1, BAND[1] - 1
    S.box(w, x0, x1, z0, z1, g, g + HALL_WALL - 1, STONE, deck=False)
    for x in range(x0 + 2, x1 - 1, 3):
        w.fill(x, g + 2, z0, x, g + 4, z0, 'glass_pane')
        w.fill(x, g - 1, z0 - 1, x, g + HALL_WALL - 3, z0 - 1, STONE)
        w.put(x, g + HALL_WALL - 2, z0 - 1, 'stone_brick_stairs', facing='+z')
    S.gable_roof(w, x0, x1, z0, z1, g + HALL_WALL, ROOF, STONE, axis='x', overhang=1,
                 ridge='red_terracotta')
    # dormer-ish chimney stacks at both gables
    for x in (x0 + 1, x1 - 1):
        w.fill(x, g + HALL_WALL, z1 - 2, x, g + HALL_WALL + 7, z1 - 2, 'cobblestone')


def keep(w, x0, x1, g):
    z0, z1 = BAND[0] - 1, BAND[1] + 1
    kx0, kx1 = x0 + 1, x1 - 1
    top = g + KEEP_H - 1
    S.box(w, kx0, kx1, z0, z1, g, top, STONE)
    S.crenellate(w, kx0, kx1, z0, z1, top + 1)
    S.pyramid_roof(w, kx0 + 2, kx1 - 2, z0 + 2, z1 - 2, top + 1, ROOF, ROOF_TOP)
    S.windows(w, kx0, kx1, z0, z1, (g + 5, g + 10, g + 14), every=3, faces='sw')
    for x in (kx0, kx1 - 1):          # corner buttresses
        for z in (z0 - 1,):
            w.fill(x, g - 1, z, x + 1, g + 6, z, STONE)
            w.put(x, g + 7, z, 'stone_brick_stairs', facing='+z')
            w.put(x + 1, g + 7, z, 'stone_brick_stairs', facing='+z')
    xm = (kx0 + kx1) // 2
    w.clear(xm, g, z0, xm + 1, g + 2, z0)
    w.door(xm, g, z0, 'dark_oak_door', facing='-z')
    w.door(xm + 1, g, z0, 'dark_oak_door', facing='-z', hinge='right')
    S.flag(w, xm, top + 2, z0 + 1, pole=3)


def link_wall(w, x0, x1, g, h=8):
    """Short crenellated link between a module's building and the end tower."""
    z0, z1 = BAND[0] + 2, BAND[1] - 2
    S.box(w, x0, x1, z0, z1, g, g + h - 1, STONE)
    S.crenellate(w, x0, x1, z0, z1, g + h)


def build():
    w, ground = S.build_site()
    pads = {}
    # crest pads first, then the plinths on the end slopes
    order = sorted(FLOORS, key=lambda i: i in PLINTH_MODS)
    for i in order:
        x0, x1, z0, z1 = S.cell(i, ROW)
        g = FLOORS[i]
        if i in PLINTH_MODS:
            S.plinth(w, ground, x0, x1, z0, z1, g, top='gravel')
        else:
            S.cut_pad(w, ground, x0, x1, z0, z1, g, apron=0, top='gravel')
        pads[i] = (x0, x1)
    # end tower + gatehouse (module 0)
    x0, x1 = pads[0]
    end_tower(w, x0, BAND[0] + 1, FLOORS[0])
    gatehouse(w, x0 + END_TOWER, x1, FLOORS[0])
    # hall (module 1)
    hall(w, *pads[1], FLOORS[1])
    # keep (module 2)
    keep(w, *pads[2], FLOORS[2])
    # east end: link wall + end tower (module 3)
    x0, x1 = pads[3]
    link_wall(w, x0, x1 - END_TOWER, FLOORS[3])
    end_tower(w, x1 - END_TOWER + 1, BAND[0] + 1, FLOORS[3])
    # paths: up the west slope to the gate, along the front terrace
    xm = (pads[0][0] + END_TOWER + pads[0][1]) // 2
    S.ramp(w, ground, xm - 1, S.cell(0, ROW)[2] - 1, FLOORS[0], path_to=2)
    S.seams(w, ground, (S.cell(0, ROW)[0], S.cell(3, ROW)[1], S.cell(0, ROW)[2], S.cell(0, ROW)[3]))
    S.finish(w, ground, [(S.cell(0, ROW)[0], S.cell(3, ROW)[1], S.cell(0, ROW)[2], S.cell(0, ROW)[3])],
             next_plots=NEXT)
    return w


world = build()

if __name__ == '__main__':
    S.render_concept(world, 'concept3_ridge_chain', 'Concept 3: Ridge chain')
