"""Palespire workshops: the shared kit (code helpers, not a design).

The three work buildings (glassmaker.py, brewery.py, stonemason.py) are one
family: a compact stone hall on a stone brick foot, a 2 x 2 stone brick
pilaster on every corner, a corbel table under the eaves, pointed openings in
stone brick frames, a deepslate brick gable roof and a spruce floor and
ceiling. This module builds those parts; each building file adds its own
massing and trade.

    Hall(x0, z0, w, d)                     a rectangular hall and its face coordinates
    build_hall(w, P, hall, ...)            foot, walls, floor, ceiling, pilasters, corbels
    opening(w, P, hall, face, u0, u1, ...) a pointed (3 wide) or square-headed (1 wide) opening
    gable_roof(w, P, hall, axis, ...)      deepslate brick gable roof and its gable walls
    smoke(w, P, x, y, z, top)              a hidden campfire whose smoke leaves a stack at `top`

Coordinates (repo rules): x left -> right across the front, y up, z into the
build, z = 0 the front wall plane. Floor blocks at y = 0 (the walking surface
is y = 1), grass at y = -1.

Sources: USER = stated by the user, ESTIMATE = proposed here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)
sys.path.insert(0, os.path.join(STYLE, 'castle'))

import roles                                          # noqa: E402
from castle import OPP, STEP, disc_row, disc, spire, pointed   # noqa: E402,F401  (reused from the castle)

# ------------------------------------------------------------------ the shared hall
FLOOR_Y = 0             # ESTIMATE: spruce floor blocks at y 0 (walking surface y 1), level with the stone brick foot
WALL_TOP = 5            # USER (tower hall): "Is it 4 blocks high before starting the ceiling on 5?" -> 4 rows of air
#                         (y 1-4) and the ceiling on row 5; the walls run y 1-5, 5 rows over the floor
CEILING_Y = 5           # USER (same quote): spruce ceiling on row 5, the loft floor under the roof
FOOT_ROWS = 1           # ESTIMATE: one course of stone bricks at the foot (y 0), like the castle's plinth but low
PILASTER = 2            # ESTIMATE: 2 x 2 stone brick pilaster on each corner, standing 1 proud of both faces
#                         (the castle's 2-wide corner pilasters, scaled to a hall)
CORBEL_EVERY = 2        # ESTIMATE: a corbel under the eave every other block, as on the curtain wall
EAVE_OUT = 1            # ESTIMATE: roof overhang on every side
SMOKE_PUFFS = 4         # ESTIMATE (view only): puffs drawn over each smoking stack (not exported)
WEATHER_Y = 1           # ESTIMATE: weathering reaches the foot and the first stone row only
SEED = 11               # weathering randomness

FACES = ('-z', '+x', '+z', '-x')
UDIR = {'-z': '+x', '+x': '+z', '+z': '-x', '-x': '-z'}    # +u along each face, seen from outside
LEFT = {'-z': '-x', '+x': '-z', '+z': '+x', '-x': '+z'}    # -u along each face


class Hall:
    """A rectangular hall x0..x1, z0..z1 (outer wall faces). A face's cells are
    (u, y, d): u across the face from its left as seen from outside, d into
    the wall (0 = the wall plane, -1 = one block outside it)."""

    def __init__(self, x0, z0, w, d):
        self.x0, self.z0, self.w, self.d = x0, z0, w, d
        self.x1, self.z1 = x0 + w - 1, z0 + d - 1

    def width(self, face):
        return self.w if face in ('-z', '+z') else self.d

    def xz(self, face, u, d=0):
        if face == '-z':
            return self.x0 + u, self.z0 + d
        if face == '+z':
            return self.x1 - u, self.z1 - d
        if face == '-x':
            return self.x0 + d, self.z1 - u
        return self.x1 - d, self.z0 + u

    def at(self, face, u, y, d=0):
        x, z = self.xz(face, u, d)
        return x, y, z

    def mid(self, face):
        return (self.width(face) - 1) // 2


def build_hall(w, P, hall, pilasters=('fl', 'fr', 'bl', 'br'), corbel_faces=('-z', '+z'),
               ceiling=True, skip=None):
    """Foot, stone walls to WALL_TOP, spruce floor and ceiling, corner
    pilasters ('fl' front-left, 'fr', 'bl', 'br') and a corbel table on
    `corbel_faces` (the eave sides). `skip(x, z)` -> True leaves a column out
    (where another part, such as a round tower, stands)."""
    skip = skip or (lambda x, z: False)
    x0, x1, z0, z1 = hall.x0, hall.x1, hall.z0, hall.z1
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if skip(x, z):
                continue
            edge = x in (x0, x1) or z in (z0, z1)
            if edge:
                for y in range(FLOOR_Y, WALL_TOP + 1):
                    w.put(x, y, z, P['base'] if y < FLOOR_Y + FOOT_ROWS else P['wall'])
            else:
                w.put(x, FLOOR_Y, z, P['floor'])
                if ceiling:
                    w.put(x, CEILING_Y, z, P['ceiling'])
    corners = {'fl': (x0, z0, -1, -1), 'fr': (x1, z0, 1, -1), 'bl': (x0, z1, -1, 1), 'br': (x1, z1, 1, 1)}
    for key in pilasters:
        cx, cz, sx, sz = corners[key]
        for dx in range(PILASTER):
            for dz in range(PILASTER):
                for y in range(FLOOR_Y, WALL_TOP + 1):
                    w.put(cx + sx * dx, y, cz + sz * dz, P['base'])
    for face in corbel_faces:
        n = hall.width(face)
        for u in range(1, n - 1, CORBEL_EVERY):
            x, z = hall.xz(face, u, -1)
            if skip(x, z) or skip(*hall.xz(face, u, 0)):
                continue
            w.put(x, WALL_TOP, z, P['corbel'], facing=OPP[face], half='top')


def opening_cells(u0, u1, y0, spring):
    """(u, y) cells of an opening u0..u1, y0..spring; a 3-wide one also gets
    its pointed head row at spring + 1 (the middle cell only)."""
    cells = [(u, y) for u in range(u0, u1 + 1) for y in range(y0, spring + 1)]
    if u1 - u0 == 2:
        cells.append((u0 + 1, spring + 1))
    return cells


def opening(w, P, hall, face, u0, u1, y0, spring, fill=None, frame='head', sill=False):
    """Cut an opening through the wall of `face` and return its top y.

    1 wide: a square-headed slit or door, y0..spring. 3 wide: pointed, the
    full width to `spring`, then a head row with an upside-down stone stair
    in each side cell (the opening narrows half a block) and the middle open,
    as the castle's curtain bays. `fill(u, y)` -> block name or None (air)
    glazes it. `frame`: 'ring' (stone bricks round it in the wall plane),
    'head' (a stone brick lintel over it) or None. `sill`: a stone brick
    course under it and a slab ledge one block out (a window)."""
    cells = opening_cells(u0, u1, y0, spring)
    top = max(y for _, y in cells)
    if frame == 'ring':
        for y in range(y0, top + 1):
            for u in (u0 - 1, u1 + 1):
                w.put(*hall.at(face, u, y), P['frame'])
        for u in range(u0 - 1, u1 + 2):
            w.put(*hall.at(face, u, top + 1), P['frame'])
    elif frame == 'head':
        for u in range(u0, u1 + 1):
            w.put(*hall.at(face, u, top + 1), P['frame'])
    if frame and sill:
        for u in range(u0, u1 + 1):
            w.put(*hall.at(face, u, y0 - 1), P['frame'])
    for u, y in cells:
        b = fill(u, y) if fill else None
        if b:
            w.put(*hall.at(face, u, y), b)
        else:
            w.remove(*hall.at(face, u, y))
    if u1 - u0 == 2:
        hy = spring + 1
        w.put(*hall.at(face, u0, hy), P['wall_stairs'], facing=LEFT[face], half='top')
        w.put(*hall.at(face, u1, hy), P['wall_stairs'], facing=UDIR[face], half='top')
    if sill:
        for u in range(u0, u1 + 1):
            w.put(*hall.at(face, u, y0 - 1, -1), P['ledge'], half='top')
    return top


def door(w, P, hall, face, u, y=FLOOR_Y + 1):
    """A spruce door in a 1-wide opening, its panel flush with the outside,
    with a step up to it."""
    w.door(*hall.at(face, u, y), P['door'], facing=face, hinge='left')
    step(w, P, hall, face, u, u)


def step(w, P, hall, face, u0, u1):
    """A stone brick stair outside a doorway, from the ground (surface y 0)
    up to the floor (surface y 1)."""
    for u in range(u0, u1 + 1):
        w.put(*hall.at(face, u, FLOOR_Y, -1), P['foot_stairs'], facing=OPP[face], half='bottom')


def gable_roof(w, P, hall, axis, run=1, eave_y=WALL_TOP + 1, out=EAVE_OUT, skip=None):
    """Deepslate brick gable roof over the hall, ridge along `axis` ('x' or 'z').

    Across the slope, cell k from the eave edge (k = 0 is the overhang, k = 1
    the wall plane): run 1 (a 45-degree roof) puts a stair at eave_y +
    max(0, k - 1), so the overhang and the wall-plane cell sit level on the
    wall top; run 2 (a half pitch) puts a stair lip at k = 0, then slabs
    rising half a block a cell. The middle cell of the odd span is the
    ridge: a full block (run 1) or a slab (run 2). The gable walls under it
    are stone, up to the roof. Returns the ridge's top y."""
    skip = skip or (lambda x, z: False)
    if axis == 'z':
        a0, a1 = hall.x0 - out, hall.x1 + out           # across the slope
        b0, b1 = hall.z0 - out, hall.z1 + out           # along the ridge
        gables = (hall.z0, hall.z1)
        lo, hi = '+x', '-x'                              # facing up the slope from the a0 side / the a1 side
    else:
        a0, a1 = hall.z0 - out, hall.z1 + out
        b0, b1 = hall.x0 - out, hall.x1 + out
        gables = (hall.x0, hall.x1)
        lo, hi = '+z', '-z'
    n = a1 - a0 + 1
    assert n % 2 == 1, 'gable_roof: the span must be odd so the ridge is one cell'

    def xz(a, b):
        return (a, b) if axis == 'z' else (b, a)

    ridge_top = eave_y
    for i in range(n):
        a = a0 + i
        k = min(i, n - 1 - i)
        facing = lo if i < n - 1 - i else hi
        ridge = i == n - 1 - i
        if run == 1:
            y = eave_y + max(0, k - 1)
            kind = ('block', None) if ridge else ('stairs', 'bottom')
        else:
            if k == 0:
                y, kind = eave_y, ('stairs', 'bottom')
            else:
                j = k - 1
                y, kind = eave_y + j // 2, ('slab', 'bottom' if j % 2 == 0 else 'top')
        ridge_top = max(ridge_top, y + (0.5 if kind == ('slab', 'bottom') else 1))
        in_walls = (hall.x0 <= a <= hall.x1) if axis == 'z' else (hall.z0 <= a <= hall.z1)
        for b in range(b0, b1 + 1):
            x, z = xz(a, b)
            if skip(x, z):
                continue
            on_gable = b in gables
            if kind[0] == 'block':
                w.put(x, y, z, P['roof'])
            elif kind[0] == 'stairs':
                w.put(x, y, z, P['roof_stairs'], facing=facing, half='bottom')
            elif on_gable and kind[1] == 'top':
                w.put(x, y, z, P['roof'])               # closes the half gap under a top slab at the gable
            else:
                w.put(x, y, z, P['roof_slab'], half=kind[1])
            if on_gable and in_walls:
                for yy in range(WALL_TOP + 1, y):
                    w.put(x, yy, z, P['wall'])
    return ridge_top


def smoke(w, P, x, y, z, top, puffs=SMOKE_PUFFS):
    """A lit campfire at (x, y, z), hidden in a flue or a spire; its smoke is
    drawn rising from the stack's top at `top` (render only: smoke and
    smoke_lift are not exported). In the game a campfire's smoke rises
    through the blocks over it."""
    w.put(x, y, z, P['hearth'], lit=True, smoke=puffs, smoke_lift=top - y)


def ground(w, P, x0, x1, z0, z1):
    """Grass at y -1 wherever nothing (a yard, a path) is there yet."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, -1, z) not in w:
                w.put(x, -1, z, P['ground'])


def with_ground(w, margin=3):
    """A grass plot round everything in `w`, `margin` blocks wide."""
    P = roles.palette()
    (x0, _, z0), (x1, _, z1) = w.bounds()
    ground(w, P, x0 - margin, x1 + margin, z0 - margin, z1 + margin)
    return w


def weather_low(w, keep=lambda x, y, z: True):
    """Moss and cracks low down only, as on the castle (whose shares are in
    roles.WEATHERING), but only in the bottom WEATHER_Y rows: a hall's whole
    wall is lower than the castle's weathered band. `keep(x, y, z)` limits it
    (the stone yard's stock stays clean)."""
    for i, (old, new, share, _) in enumerate(roles.WEATHERING[roles.DEFAULT]):
        w.replace(old, new, share, seed=SEED + i,
                  where=lambda x, y, z: y <= WEATHER_Y and keep(x, y, z))


def count(w, P):
    skipped = {P['ground'], P['path'], P['yard']}
    return sum(1 for _, b in w.items() if b.name not in skipped)


def paste(dst, src, dx, dz, dy=0):
    """Copy every block of `src` into `dst`, shifted by (dx, dy, dz)."""
    for (x, y, z), b in src.items():
        dst.put(x + dx, y + dy, z + dz, b.name, **b.props)
