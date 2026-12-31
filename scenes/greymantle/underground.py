"""Modular castle: underground sections (rules sheet v4, section 9).

A row of three neighbouring 16 x 16 cells with underground level -1 under
all three and level -2 under the middle one, cut open at the front so the
rooms show.

    python -m blockrender scenes/greymantle/underground.py

Writes
    out/underground_sections.png        cutaway from the front-left
    out/underground_sections_front.png  front section through the openings
                                        (slice z = local 7), with a ruler

Each section fills its whole cell except a 1-thick perimeter wall in local 0
and 15 (USER: "consume the full 16x16 except for a wall around the
perimeter"), so neighbours share a 2-thick wall. All other numbers are
ESTIMATE (proposal) unless marked USER.
g = the surface ground walking level (top of the 2-thick ground slab).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                              # noqa: E402
from blockrender import World, render, iso, ortho, L   # noqa: E402

# ================================================================ rules sheet v4, section 9
CELL = 16                   # USER: layout grid of 16 x 16 cells
SLAB = K.SLAB               # USER: floors 2 thick
STOREY = K.STOREY           # sheet: storey pitch 6 (2 slab + 4 clear), also downward
PERIM = (0, CELL - 1)       # USER: section fills its cell except a perimeter wall ...
PERIM_T = 1                 # ... 1 thick in local 0 and 15 (sheet, ESTIMATE): room local 1..14
SLOT = (7, 8)               # sheet: openings only at local 7..8 ...
SLOT_H = 3                  # ... 2 wide, 3 high
# levels: level k (k = 1, 2, ...) walks at g - 6k; its floor slab is g-6k-2 .. g-6k-1;
# the ceiling of level -1 is the ground slab g-2 .. g-1

# ================================================================ scene numbers (ESTIMATE)
G = 0                       # surface ground walking level
N_CELLS = 3                 # a row of three neighbouring cells along x
DEEP = {0: 1, 1: 2, 2: 1}   # levels under each cell: the middle cell has level -2 too
OPEN = {(0, 1): 'open'}     # shared walls with an opening (cell 0 | cell 1, level -1);
                            # cell 1 | cell 2 keeps its slot solid
HOUSE_CELL = 0              # short tower house above cell 0, stair down inside it
HOUSE_STAIR_Z = (8, 9)      # stair 2 wide at local z 8..9, climbing -x inside the house
HOUSE_STAIR_X = 10          # lowest step at local x 10 (top step at x 5)
DEEP_STAIR_Z = (12, 13)     # level -1 -> -2 stair in cell 1 at local z 12..13 ...
DEEP_STAIR_X = 13           # ... lowest step at local x 13, climbing -x
HATCH_CELL = 2              # cell 2: courtyard hatch (stairwell with a kerb)
HATCH_Z = (11, 12)          # hatch stair 2 wide at local z 11..12 ...
HATCH_X = 4                 # ... lowest step at local x 4, climbing +x
EARTH_OUT = 4               # earth shown round the row
EARTH_BACK = 4              # earth shown behind the row
BASE_Y = G - 3 * STOREY - 2  # bottom of the earth block
CUT_Z = SLOT[0]             # cutaway: keep z >= 7, the cut runs through the opening slot
CAMERA = dict(view='front-left', yaw=24, pitch=16)
SCALE = 22
FRONT_SCALE = 22

WALL = 'deepslate_bricks'   # perimeter walls: dark, so they read against floors and earth
FLOOR = K.FLOOR_MAT         # floor and ceiling slabs
EARTH = 'dirt'
FRAME = K.FEATURE           # cosmetic: frame round a used opening slot
PAVING = 'smooth_stone'     # top row of the ground slab over the sections (courtyard)


def level_walk(k, g=G):
    """Walking level of underground level -k."""
    return g - STOREY * k


def section(w, cx0, cz0, levels, g=G):
    """Underground section under the cell at (cx0, cz0): levels -1 .. -levels.
    Perimeter wall in local 0 and 15 from the lowest floor slab up to the
    ground slab, floor slabs 2 thick, rooms 14 x 14 with 4 clear rows."""
    x0, x1 = cx0 + PERIM[0], cx0 + PERIM[1]
    z0, z1 = cz0 + PERIM[0], cz0 + PERIM[1]
    bottom = level_walk(levels, g) - SLAB
    w.fill(x0, bottom, z0, x1, g - SLAB - 1, z1, WALL)          # solid block, then hollow out
    for k in range(1, levels + 1):
        y = level_walk(k, g)
        w.clear(x0 + PERIM_T, y, z0 + PERIM_T, x1 - PERIM_T, y + STOREY - SLAB - 1,
                z1 - PERIM_T)
        w.fill(x0 + PERIM_T, y - SLAB, z0 + PERIM_T, x1 - PERIM_T, y - 1, z1 - PERIM_T, FLOOR)
        for lx, lz in ((3, 11), (12, 11)):
            w.put(cx0 + lx, y, cz0 + lz, 'lantern')
    return dict(x=(x0, x1), z=(z0, z1), bottom=bottom)


def slot_opening(w, x_shared, cz0, y):
    """Opening 2 wide (local z 7..8) x 3 high through the 2-thick shared wall."""
    w.clear(x_shared, y, cz0 + SLOT[0], x_shared + 1, y + SLOT_H - 1, cz0 + SLOT[1])
    # light dressed-stone frame (jambs + lintel) so the slot reads in the dark wall
    w.fill(x_shared, y + SLOT_H, cz0 + SLOT[0], x_shared + 1, y + SLOT_H, cz0 + SLOT[1], FRAME)
    for z in (cz0 + SLOT[0] - 1, cz0 + SLOT[1] + 1):
        w.fill(x_shared, y, z, x_shared + 1, y + SLOT_H, z, FRAME)


def build():
    g = G
    w = World()
    X1 = N_CELLS * CELL - 1
    Z1 = CELL - 1
    # earth everywhere round and under the row, ground slab on top (2 thick)
    w.fill(-EARTH_OUT, BASE_Y, 0, X1 + EARTH_OUT, g - 4, Z1 + EARTH_BACK, EARTH)
    w.fill(-EARTH_OUT, g - 3, 0, X1 + EARTH_OUT, g - 2, Z1 + EARTH_BACK, 'dirt')
    w.fill(-EARTH_OUT, g - 1, 0, X1 + EARTH_OUT, g - 1, Z1 + EARTH_BACK, 'grass_block')
    secs = {}
    for i in range(N_CELLS):
        secs[i] = section(w, i * CELL, 0, DEEP[i], g)
        # the ceiling: the 2-thick ground slab over the whole cell (paved on top)
        w.fill(i * CELL, g - SLAB, 0, i * CELL + CELL - 1, g - 2, Z1, FLOOR)
        w.fill(i * CELL, g - 1, 0, i * CELL + CELL - 1, g - 1, Z1, PAVING)
    # shared-wall openings
    for (a, b), kind in OPEN.items():
        slot_opening(w, a * CELL + CELL - 1, 0, level_walk(1, g))
    # level -1 -> -2 stair in cell 1 (inside the cell)
    c1 = 1 * CELL
    K.flight(w, DEEP_STAIR_Z[0], DEEP_STAIR_Z[1], c1 + DEEP_STAIR_X,
             level_walk(2, g), level_walk(1, g), '-x')
    # surface: short tower house in cell 0 with the stair down inside it
    hc = HOUSE_CELL * CELL
    house = K.tower_house(w, hc, 0, g, K.PALETTES['dark'], K.SHORT)
    for x in range(hc + 5, hc + 11):                     # clear the house's ground floor row
        for z in range(HOUSE_STAIR_Z[0], HOUSE_STAIR_Z[1] + 1):
            w.clear(x, g - SLAB, z, x, g + 3, z)
    K.flight(w, HOUSE_STAIR_Z[0], HOUSE_STAIR_Z[1], hc + HOUSE_STAIR_X,
             level_walk(1, g), g, '-x')
    # cell 2: courtyard hatch, a stairwell with a 1-high kerb, inside the cell
    h2 = HATCH_CELL * CELL
    K.flight(w, HATCH_Z[0], HATCH_Z[1], h2 + HATCH_X, level_walk(1, g), g, '+x')
    hx0, hx1 = h2 + HATCH_X, h2 + HATCH_X + STOREY - 1
    for x in range(hx0 - 1, hx1 + 2):
        for z in range(HATCH_Z[0] - 1, HATCH_Z[1] + 2):
            edge = x in (hx0 - 1, hx1 + 1) or z in (HATCH_Z[0] - 1, HATCH_Z[1] + 1)
            if edge and not (x == hx1 + 1 and HATCH_Z[0] <= z <= HATCH_Z[1]):
                w.put(x, g, z, K.TRIM_WALL)
    # surface: the cell outline (over the perimeter walls) in brick, paving inside
    for i in range(N_CELLS):
        for x in range(i * CELL, i * CELL + CELL):
            for z in range(0, CELL):
                if (x - i * CELL) in PERIM or z in PERIM:
                    if w.get(x, g - 1, z) is not None and w.get(x, g - 1, z).name == PAVING:
                        w.put(x, g - 1, z, FLOOR)
    return w, secs, house


def check(w):
    """Assert the section rules on the built world."""
    g = G
    for i in range(N_CELLS):
        cx0 = i * CELL
        y = level_walk(1, g)
        for lx in PERIM:                                   # perimeter wall in local 0 and 15
            for lz in range(CELL):
                b = w.get(cx0 + lx, y + 3, lz)
                assert b is not None and b.name in (WALL, FRAME), (i, lx, lz)
        for lx in range(1, CELL - 1):                      # room local 1..14 is open
            assert w.get(cx0 + lx, y + 3, 3) is None or w.get(cx0 + lx, y + 3, 3).name != WALL
        for x in range(cx0, cx0 + CELL):                   # ceiling: ground slab 2 thick
            for yy in (g - 2, g - 1):
                assert w.get(x, yy, 3) is not None
    # shared wall 2 thick, opening only at local 7..8 where wanted
    for a in range(N_CELLS - 1):
        xs = (a * CELL + CELL - 1, a * CELL + CELL)
        y = level_walk(1, g)
        open_ = [(z, yy) for z in range(CELL) for yy in range(y, y + 4)
                 if all(w.get(x, yy, z) is None for x in xs)]
        if (a, a + 1) in OPEN:
            assert sorted({z for z, _ in open_}) == list(SLOT), open_
            assert len({yy for _, yy in open_}) == SLOT_H
        else:
            assert not open_


def main():
    g = G
    w, secs, house = build()
    check(w)
    K.weather(w)
    cut = w.clipped(z=(CUT_Z, None))
    W1, W2 = level_walk(1, g), level_walk(2, g)
    c0, c1, c2 = 0, CELL, 2 * CELL
    z = CUT_Z
    labels = [
        L('Building above (short tower house), stair down inside it, same cell',
          (c0 + 6, g + 8, z), 'right'),
        L('Ceiling = the 2-thick ground slab (g-2..g-1) over the whole cell',
          (c0 + 1.5, g - 1, z), 'right'),
        L('Perimeter wall 1 thick in local 0 (and 15)', (c0 + 0.5, W1 + 3.5, z), 'right'),
        L('Level -1: walks at g-6, 4 clear, room 14 x 14',
          (c0 + 6.5, W1, z + 2), 'right'),
        L('Floor slab 2 thick (g-8..g-7)', (c0 + 2.5, W1 - 2, z), 'right'),
        L('Opening local 7..8, 2 wide x 3 high, door or bars', (c1, W1 + 1.5, z), 'right'),
        L('Level -2 under one cell: walks at g-12', (c1 + 8.5, W2, z + 2), 'right'),
        L('Stair -1 to -2 inside the cell', (c1 + DEEP_STAIR_X - 3, W2 + 3, DEEP_STAIR_Z[0]), 'left'),
        L('Shared wall 2 thick (local 15 + local 0)', (c2, W1 + 0.5, z), 'left'),
        L('No opening: shared wall solid, section sealed', (c2 - 1, W1 + 1.5, 10), 'left'),
        L('Courtyard hatch: stair down inside the cell', (c2 + HATCH_X + 3, g, HATCH_Z[0]), 'left'),
        L('No neighbour: solid perimeter wall at the slot', (c2 + 15.5, W1 + 1.5, z + 0.5), 'left'),
        L('Ground under a cell with no level -2: solid', (c2 + 8, W2, z), 'left'),
    ]
    render(cut, iso(**CAMERA), 'out/underground_sections.png',
           title='Underground sections: each fills its 16 x 16 cell inside a perimeter wall',
           note=f'Three neighbouring cells, cut open at z = {CUT_Z} (through the slot). '
                'Level -1 under all three, '
                'level -2 under the middle one. g = surface ground walking level. '
                'Proposal (rules sheet v4, section 9).',
           labels=labels, scale=SCALE)
    # front section through the slot row (local z 7), ruler relative to g
    sec = w.clipped(z=(SLOT[1], SLOT[1]))
    labels = [
        L('Ground slab 2 thick = ceiling of level -1', (c0 + 1.5, g - 1, 8), 'right'),
        L('Level -1 walks at g-6 (4 clear)', (c0 + 12.5, W1 + 0.5, 8), 'right'),
        L('Floor slab 2 thick', (c0 + 3.5, W1 - 1, 8), 'right'),
        L('Perimeter wall 1 thick (local 0)', (c0 + 0.5, W1 + 3, 8), 'right'),
        L('Opening 2 wide x 3 high through the 2-thick wall', (c1, W1 + 1.5, 8), 'right'),
        L('Level -2 walks at g-12', (c1 + 4.5, W2 + 0.5, 8), 'right'),
        L('Building above, stair inside it', (c0 + 7.5, g + 6, 8), 'right'),
        L('Shared wall 2 thick, slot left solid', (c2, W1 + 1.5, 8), 'left'),
        L('Perimeter wall at local 15, no neighbour', (c2 + 15.5, W1 + 1.5, 8), 'left'),
        L('Level -2 floor slab, then solid ground', (c1 + 10.5, W2 - 1, 8), 'left'),
    ]
    render(sec, ortho('front'), 'out/underground_sections_front.png',
           title='Section through the opening slot (local z = 8)',
           note='Rows relative to the surface g. Each level: 2-thick slab + 4 clear = 6.',
           labels=labels, scale=FRONT_SCALE, ruler=True, grid=True,
           ruler_vfmt=lambda v: f'g{v - g:+d}' if v != g else 'g')


if __name__ == '__main__':
    main()
