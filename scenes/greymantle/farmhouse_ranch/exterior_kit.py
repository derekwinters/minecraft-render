"""Small shared kit for the farmhouse EXTERIOR studies (exterior_studies.py): four
"modified two-storey" farmhouse shells on the farmhouse's own single plot
(wards/farmhouse_plot.json: one 16 x 16 chunk, 2-block lane border, usable 12 x 12),
each set in a ring of grass. Exterior only: walls, roofs, porches, windows, doors,
chimneys and a little landscaping; no rooms, no basement.

Frame: the plot's own (as ranch_kit): x 0..15 across the front (west -> east), z 0..15
into the plot (front = -z = north), y 0 = the yard's walking level (grass top; the grass
blocks sit at y -1). Inclusive ranges throughout.
"""
from ranch_kit import new_world, sub, USABLE, chimney  # noqa: F401  (re-exported)
from castlekit.ward import changed

GRASS_RING = 2               # PROPOSAL (USER asked for "a little grass around the house"): at least
                             # 2 grass blocks between the lane border and the house on every side
HOUSE_BOX = (USABLE[0] + GRASS_RING, USABLE[1] - GRASS_RING,
             USABLE[0] + GRASS_RING, USABLE[1] - GRASS_RING)   # DERIVED: x 4..11, z 4..11 (8 x 8):
                             # every wall, porch deck and post stays inside it (eaves, steps and the
                             # path may reach into the grass)
FLOOR = 1                    # ESTIMATE: ground-floor walking level, one step above the yard
LANE_CLEAR = 3               # CODE (ward rule): lane cells stay clear up to y 3


def assemble(builder, wd=None):
    """Grass over the whole usable area, then the design. Returns
    (world, ward, canvas, info, mine): mine = the house, the yard and the plot's ground."""
    w, wd, c, pads = new_world(wd)
    before = dict(w.blocks)
    lo, hi = USABLE
    for x in range(lo, hi + 1):
        for z in range(lo, hi + 1):
            c.put(x, -1, z, 'grass_block')
    info = builder(c)
    mine = changed(w, before) | {p for p in pads if p in w.blocks}
    info['n'] = len(mine)
    return w, wd, c, info, mine


# ---------------------------------------------------------------- walls
def rect_cells(x0, x1, z0, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def ring(x0, x1, z0, z1):
    return {(x, z) for x, z in rect_cells(x0, x1, z0, z1) if x in (x0, x1) or z in (z0, z1)}


def box_walls(c, M, rect, top, base=True, floor=True):
    """Walls of rect (x0, x1, z0, z1) from y 1 to `top` (plinth M['base'] at y 0, a floor
    inside at y 0), corner posts M['post'] full height. Returns the wall cells."""
    x0, x1, z0, z1 = rect
    cells = ring(*rect)
    for x, z in cells:
        if base:
            c.put(x, 0, z, M['base'])
        for y in range(1, top + 1):
            c.put(x, y, z, M['wall'])
    if floor:
        for x, z in rect_cells(x0 + 1, x1 - 1, z0 + 1, z1 - 1):
            c.put(x, 0, z, M.get('floor', 'oak_planks'))
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(1, top + 1):
            c.put(x, y, z, M['post'], axis='y')
    return cells


def band(c, cells, y, block, axis_of=None):
    """A horizontal band (girt, string course) on wall cells at row y."""
    for x, z in cells:
        if axis_of:
            c.put(x, y, z, block, axis=axis_of(x, z))
        else:
            c.put(x, y, z, block)


# ---------------------------------------------------------------- roofs
def sym_profile(lo, hi):
    """Symmetric 45-degree profile across lo..hi: {coord: (level, facing sign)}; facing
    sign +1 = climbs toward +, -1 toward -, 0 = single ridge cell."""
    out = {}
    for t in range(lo, hi + 1):
        a, b = t - lo, hi - t
        out[t] = (min(a, b), 1 if a < b else (-1 if b < a else 0))
    return out


def roof(c, M, ridge, along, profile, base, tops, stairs=None, block=None):
    """A pitched roof. ridge 'x' (ridge parallel to x, slopes across z) or 'z'.
    along: (lo, hi) of the ridge-axis extent (overhangs included). profile:
    {cross coord: (level, sign)} (sym_profile or a custom one). Each cell's stair sits at
    y = base + level. Where `tops` already holds a roof as high or higher the cell is
    skipped (valleys of cross gables); a lower one stays under the new one (eaves over a
    wing roof). Returns tops updated: (x, z) -> stair y."""
    stairs = stairs or M['roof_stairs']
    block = block or M['roof_block']
    up = {('x', 1): '+z', ('x', -1): '-z', ('z', 1): '+x', ('z', -1): '-x'}
    for a in range(along[0], along[1] + 1):
        for t, (lv, sg) in profile.items():
            x, z = (a, t) if ridge == 'x' else (t, a)
            y = base + lv
            old = tops.get((x, z))
            if old is not None and old >= y:
                continue
            if sg == 0:
                c.put(x, y, z, block)
            else:
                c.put(x, y, z, stairs, facing=up[(ridge, sg)])
            tops[(x, z)] = y
    return tops


def fill_under(c, cells, y_from, tops, block):
    """Fill wall cells from y_from up to just under their roof (gables, saltbox sides)."""
    for x, z in cells:
        if (x, z) in tops:
            for y in range(y_from, tops[(x, z)]):
                c.put(x, y, z, block)


# ---------------------------------------------------------------- openings
OUT = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}
BACK = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}


def window(c, M, x, z, y, face, h=2, w=1, shutters=True, sill=False, lintel=False):
    """Glass in the wall at (x, z) (w wide along the wall, h tall from row y), face = the
    wall's outward side. Shutters: open trapdoors flat on the wall each side. Sill: a top
    slab under the window outside. Lintel: M['lintel'] in the wall over the opening."""
    dx, dz = OUT[face]
    run = (1, 0) if face in ('-z', '+z') else (0, 1)
    cells = [(x + run[0] * k, z + run[1] * k) for k in range(w)]
    for cx, cz in cells:
        for k in range(h):
            c.put(cx, y + k, cz, M['glass'])
        if sill:
            c.put(cx + dx, y - 1, cz + dz, M['sill'], half='top')
        if lintel:
            c.put(cx, y + h, cz, M['lintel'])
    if shutters:
        for e in (-1, w):
            sx, sz = x + run[0] * e + dx, z + run[1] * e + dz
            behind = c.get(sx - dx, y, sz - dz)
            if behind is not None and ('door' in behind.name or 'glass' in behind.name):
                continue
            for k in range(h):
                if c.get(sx, y + k, sz) is None:
                    c.put(sx, y + k, sz, M['shutter'], open=True, facing=BACK[face], half='bottom')
    return cells


def door(c, M, x, z, face, y=FLOOR, hinge='left'):
    c.door(x, y, z, M['door'], facing=face, hinge=hinge)


# ---------------------------------------------------------------- yard
def path(c, cells, block='dirt_path'):
    for x, z in cells:
        c.put(x, -1, z, block)


def plants(c, spots):
    """{(x, z): block} on the grass (y 0): flowers, bushes (leaves), fences."""
    for (x, z), b in spots.items():
        c.put(x, 0, z, b)


def footprint_text(body, porch=None, extra=''):
    """'house W x D' (+ porch) caption text."""
    bw, bd = body
    s = f'house {bw} x {bd}'
    if porch:
        s += f' + {porch}'
    return s + extra
