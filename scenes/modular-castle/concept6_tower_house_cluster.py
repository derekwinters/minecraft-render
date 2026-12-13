"""Concept 6: tower-house cluster.

Each module is one tall tower house (pale harled walls, corbelled corner
turrets, steep slate roof with crow-stepped gables) standing in its own
16x16 walled yard (barmkin). A single tower house is already a finished
castle; the cluster grows by adding neighbouring towers whose yards join
along the 16-block seams. Shown: four towers of stepped heights; next
yard (3,1) staked out.

Foundations: the two back towers on the crest sit on the hill CUT FLAT
(retaining edges); the two front towers on the slope stand on plinths
EXTENDED DOWN to the terrain with buttresses.

All numbers are ESTIMATE (proposal) unless marked USER.

    python -m blockrender scenes/modular-castle/concept6_tower_house_cluster.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import castle_site as S  # noqa: E402

TOWERS = {                  # cell: (floor, wall height, foundation, roof axis)
    (1, 2): (14, 20, 'cut', 'x'),      # ESTIMATE
    (2, 2): (15, 24, 'cut', 'z'),      # ESTIMATE: tallest, on the crown
    (1, 1): (11, 17, 'plinth', 'z'),   # ESTIMATE
    (2, 1): (11, 19, 'plinth', 'x'),   # ESTIMATE
}
NEXT = [(3, 1)]
TW, TD = 8, 10              # ESTIMATE: tower house footprint (x by z)
BARMKIN_H = 4               # ESTIMATE: yard wall height
TURRET = 3                  # ESTIMATE: corner turret 3x3

HARL = 'polished_diorite'   # pale harled walls
BASE = 'stone_bricks'
ROOF = 'deepslate_tile_stairs'
SLATE = 'deepslate_tiles'
# Wall palette; build(palette={...}) overrides keys. 'paint', if given, is
# called as paint(world, tower) after each tower house is built (tower: dict
# with x0, x1, z0, z1, g, h, top, ridge_y, wall) to repaint its walls.
PALETTE = dict(harl=HARL, base=BASE, roof=ROOF, slate=SLATE, paint=None)


def turret(w, x0, z0, y0, h, p=None):
    p = p or PALETTE
    """Corbelled corner turret: starts in the air on an upside-down stair
    ring, rises above the wall head, pointed cap."""
    x1, z1 = x0 + TURRET - 1, z0 + TURRET - 1
    for x in range(x0, x1 + 1):
        w.put(x, y0 - 1, z0, 'stone_brick_stairs', facing='+z', half='top')
        w.put(x, y0 - 1, z1, 'stone_brick_stairs', facing='-z', half='top')
    for z in range(z0 + 1, z1):
        w.put(x0, y0 - 1, z, 'stone_brick_stairs', facing='+x', half='top')
        w.put(x1, y0 - 1, z, 'stone_brick_stairs', facing='-x', half='top')
    w.put(x0 + 1, y0 - 1, z0 + 1, p['base'])
    S.box(w, x0, x1, z0, z1, y0, y0 + h - 1, p['harl'])
    w.put(x0 + 1, y0 + h - 3, z0, 'glass_pane')
    w.put(x0, y0 + h - 3, z0 + 1, 'glass_pane')
    S.spire(w, x0 - 1, x1 + 1, z0 - 1, z1 + 1, y0 + h, p['roof'], p['slate'], steep=2)


def tower_house(w, x0, z0, g, h, axis, p=None, windows=True, chimney=True):
    """Tower house at corner (x0, z0), floor g, wall height h. windows /
    chimney=False leave out the concept's window pattern and back-gable
    chimney (interiors.py sets its own). Returns the ridge height."""
    p = p or PALETTE
    x1, z1 = x0 + TW - 1, z0 + TD - 1
    top = g + h - 1
    S.box(w, x0, x1, z0, z1, g, top, p['harl'])
    w.fill(x0, g, z0, x1, g + 1, z0, p['base'])              # rubble base course
    w.fill(x0, g, z0, x0, g + 1, z1, p['base'])
    for y in range(g + 5, top - 1, 4) if windows else ():
        w.put((x0 + x1) // 2, y, z0, 'glass_pane')
        w.put(x0, y, (z0 + z1) // 2, 'glass_pane')
        w.put(x0 + 2, y + 1, z0, 'glass_pane')
    xm = (x0 + x1) // 2
    w.clear(xm, g, z0, xm, g + 1, z0)
    w.door(xm, g, z0, 'dark_oak_door', facing='-z')
    # steep slate roof: each course two blocks up, crow-stepped gables
    if axis == 'x':
        lo, hi, a0, a1 = z0, z1, x0, x1
    else:
        lo, hi, a0, a1 = x0, x1, z0, z1
    i, y = 0, top + 1
    while lo + i <= hi - i:
        l, r = lo + i, hi - i
        for k in range(2):
            yy = y + 2 * i + k
            last = k == 1
            for v in range(a0, a1 + 1):
                gable = v in (a0, a1)
                for u in (l, r):
                    q = (v, yy, u) if axis == 'x' else (u, yy, v)
                    if gable:
                        w.put(*q, p['harl'])
                    elif l == r:
                        w.put(*q, p['slate'])
                    elif last:
                        f = ('+z' if u == l else '-z') if axis == 'x' else \
                            ('+x' if u == l else '-x')
                        w.put(*q, p['roof'], facing=f)
                    else:
                        w.put(*q, p['slate'])
                for u in range(l + 1, r):
                    q = (v, yy, u) if axis == 'x' else (u, yy, v)
                    w.put(*q, p['harl'] if gable else p['slate'])
        i += 1
    # crow steps: alternate gable-top blocks one higher
    ridge_y = y + 2 * i
    for v in (a0, a1):
        for u in range(lo, hi + 1):
            depth = min(u - lo, hi - u)
            yy = y + 2 * depth + 2
            q = (v, yy, u) if axis == 'x' else (u, yy, v)
            if yy <= ridge_y:
                w.put(*q, p['harl'])
    # corner turrets on the two front corners (and the back-left one)
    ty = top - 3
    turret(w, x0 - 1, z0 - 1, ty, 6, p)
    turret(w, x1 - 1, z0 - 1, ty, 6, p)
    turret(w, x0 - 1, z1 - 1, ty, 6, p)
    # chimney on the back gable
    if chimney:
        w.fill(x1 - 1, top, z1 - 1, x1 - 1, ridge_y + 2, z1 - 1, p['base'])
    if p.get('paint'):
        p['paint'](w, dict(x0=x0, x1=x1, z0=z0, z1=z1, g=g, h=h, top=top, ridge_y=ridge_y,
                           wall=p['harl']))
    return ridge_y


def barmkin(w, x0, x1, z0, z1, g, open_sides, p=None):
    p = p or PALETTE
    """Yard wall around the module edge, except sides shared with a
    neighbour that is already built (open_sides)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = (('w' not in open_sides and x == x0) or ('e' not in open_sides and x == x1) or
                    ('s' not in open_sides and z == z0) or ('n' not in open_sides and z == z1))
            if edge:
                w.fill(x, g, z, x, g + BARMKIN_H - 2, z, p['base'])
                w.put(x, g + BARMKIN_H - 1, z, 'stone_brick_slab')


def build(palette=None):
    """palette: overrides for PALETTE's keys (wall materials); None = default."""
    p = {**PALETTE, **(palette or {})}
    w, ground = S.build_site()
    order = sorted(TOWERS, key=lambda c: TOWERS[c][2] != 'cut')
    for cij in order:
        g, h, how, axis = TOWERS[cij]
        c = S.cell(*cij)
        if how == 'cut':
            S.cut_pad(w, ground, *c, g, apron=0)
        else:
            S.plinth(w, ground, *c, g, top='grass_block')
    for cij in order:
        g, h, how, axis = TOWERS[cij]
        x0, x1, z0, z1 = S.cell(*cij)
        i, j = cij
        open_sides = ''.join(s for s, n in (('w', (i - 1, j)), ('e', (i + 1, j)),
                                            ('s', (i, j - 1)), ('n', (i, j + 1)))
                             if n in TOWERS)
        barmkin(w, x0, x1, z0, z1, g, open_sides, p)
        tower_house(w, x0 + 4, z0 + 3, g, h, axis, p)
        # yard gate
        if 's' not in open_sides:
            xm = x0 + 8
            w.clear(xm, g, z0, xm + 1, g + BARMKIN_H, z0)
    # steps between yards of different level
    for (a, b) in (((1, 1), (1, 2)), ((2, 1), (2, 2))):
        x0, x1, z0, z1 = S.cell(*b)
        lo = TOWERS[a][0]
        hi = TOWERS[b][0]
        y = lo
        z = z0 - (hi - lo)
        while y < hi:
            for x in (x0 + 1, x0 + 2):
                w.put(x, y, z, 'stone_brick_stairs', facing='+z')
            y += 1
            z += 1
        for x in (x0 + 1, x0 + 2):
            w.clear(x, hi, z0, x, hi + 2, z0)
    xm = S.cell(2, 1)[0] + 8
    S.ramp(w, ground, xm, S.cell(2, 1)[2] - 1, TOWERS[(2, 1)][0], width=2, path_to=0)
    S.seams(w, ground, S.cells(1, 2, 1, 2))
    S.finish(w, ground, [S.cells(1, 2, 1, 2)], next_plots=NEXT)
    return w


world = build()

if __name__ == '__main__':
    S.render_concept(world, 'concept6_tower_house_cluster', 'Concept 6: Tower-house cluster')
