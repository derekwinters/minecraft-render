"""Logging ward 2 (PROPOSAL): the builders for ward2_scene.py and test_ward2.py.

A 3 x 4 plot ward WEST of ward 1 on the same plot grid, sharing ward 1's west curtain
(the "animal farm wall", USER Dec 2026): a grove per tree species, the logging hut
module on the centre plot, one plot kept empty for a future species (USER), dirt-path
lanes (USER: all paths dirt), light posts at every lane crossing (USER: light posts to
keep mobs away) and mini gate form B (USER) through ward 1's west curtain on its
first seam.

Frame: ward 1's design frame (wards/v10_ward.json; vision.py's): x across the front
(+x = east), y up (walking level g = 9 = world Y 93), z into the ward (+z = south).
Ward 1's grid is x 24..87; ward 2's is x -24..23, z 24..87, so ward 2's east border
(x 22..23) lies under ward 1's west curtain (x 22..25). World = design + (2616, 84, -248)
(Ward.placement(): ward 2's grid is world X 2592..2639, Z -224..-161).

Source tags: USER (stated by Derek), PLAN (the agreed plan, an estimate unless noted),
FILE / CODE (read from the ward and style data), COUNT (derived), ESTIMATE (proposal).
"""
import copy
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.join(CASTLE, 'mini-gate'))
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                           # noqa: E402
from blockrender.export import Placement                # noqa: E402
from blockrender.palette import PALETTE                 # noqa: E402
from castlekit import Ward                              # noqa: E402
import farm_kit as FK                                   # noqa: E402
import logging_hut_site as HS                           # noqa: E402
import mini_gate_kit as MG                              # noqa: E402

# ---------------------------------------------------------------- grid (ward 1's)
WARD = 'v10_ward'           # FILE: ward 1's settled layout (not changed)
PLOT = 16                   # USER: plots 16 x 16
BORDER = 2                  # USER: 2-block border, usable 12 x 12
PLOTS = (3, 4)              # PLAN (accepted): 3 columns x 4 rows
USABLE = (BORDER, PLOT - BORDER - 1)    # COUNT: local 2..13
OVERHEAD = 4                # FILE (ward grid "overhead"): rows kept clear over a lane
WALK_CLEAR = 3              # ESTIMATE: rows kept clear of leaves over a grove's walk
COLOURWAY = 'light'         # ESTIMATE: ward 2's new curtain and towers (ward 1's west side is light)

# ---------------------------------------------------------------- plots
# (column, row): column 0 = west, column 2 = beside ward 1; row 0 = front (north). PLAN + USER
LAYOUT = {
    (0, 0): 'oak', (1, 0): 'birch', (2, 0): 'cherry',
    (0, 1): 'acacia', (1, 1): 'hut', (2, 1): 'poplar',
    (0, 2): 'mangrove', (1, 2): 'empty', (2, 2): 'dark_oak',
    (0, 3): 'pale_oak', (1, 3): 'giant_spruce', (2, 3): 'jungle',
}
EMPTY_NOTE = 'kept empty for a future species'   # USER: "Keep it empty for a future species."
# grove gates: rows 0 and 1 open onto the lane between them (the mini gate's lane), rows 2
# and 3 onto the lane between them. ESTIMATE
GATE_SIDE = {0: '+z', 1: '-z', 2: '+z', 3: '-z'}
# planting per species: tree spots (lower corner for 2 x 2) on the plot's local grid,
# the walk column (1 wide, from the gate across the grove) and the ground. PLAN grids:
# 1 x 1 on a 4 grid (9 trees), cherry / acacia on a 5 grid (4), mangrove on a 6 grid (4),
# 2 x 2 species as 4 squares (corners every 6).
GRID4 = (3, 7, 11)          # PLAN: 4 grid, 3 x 3 trees (gap 3)
GRID5 = (5, 10)             # PLAN: 5 grid, 2 x 2 trees
GRID6 = (4, 10)             # PLAN: 6 grid, 2 x 2 trees (mangrove) / 2 x 2 squares' corners
PLANTING = {
    'oak': dict(grid=GRID4, walk=9, ground='grass_block'),
    'birch': dict(grid=GRID4, walk=9, ground='grass_block'),
    'poplar': dict(grid=GRID4, walk=9, ground='grass_block'),
    'cherry': dict(grid=GRID5, walk=8, ground='grass_block'),
    'acacia': dict(grid=GRID5, walk=8, ground='grass_block', patches='coarse_dirt'),
    'mangrove': dict(grid=GRID6, walk=7, ground='mud'),
    'dark_oak': dict(grid=GRID6, walk=8, ground='grass_block', patches='coarse_dirt'),
    'pale_oak': dict(grid=GRID6, walk=8, ground='pale_moss_block'),
    'giant_spruce': dict(grid=GRID6, walk=8, ground='podzol'),
    'jungle': dict(grid=GRID6, walk=8, ground='grass_block'),
}
PATCH_EVERY = 5             # ESTIMATE: about one ground cell in 5 is coarse dirt (acacia, dark oak)
STATES_BIG = ('grown', 'sapling', 'stump', 'grown')    # ESTIMATE: as farm_kit's 2 x 2 plots
FENCE = 'spruce_fence'      # ESTIMATE: low grove fence
GATE = 'spruce_fence_gate'  # ESTIMATE
MARKER_H = 2                # ESTIMATE: species marker post, 2 logs of the grove's own wood + lantern
LAMP_MARGIN = 2             # ESTIMATE: low lanterns placed as for light 11, so the real light
                            # (trunks block it) still reaches 9 at every sapling
EMPTY_LAMPS = ((5, 5), (10, 5), (5, 10), (10, 10))   # ESTIMATE: low lanterns ready for saplings

# ---------------------------------------------------------------- paths and light posts (USER)
PATH = 'dirt_path'          # USER: every walking surface in ward 2 is dirt path
EDGE = 'coarse_dirt'        # PLAN: a light post stands on a coarse-dirt edging block
POST = 'stripped_spruce_log'  # PLAN: light post 3 logs tall
POST_H = 3                  # PLAN
ARM = 'spruce_fence'        # PLAN: fence cap and arm on top of the post
LANTERN_Y = POST_H - 1      # COUNT: the lantern hangs under the arm (arm at POST_H)
# mobs spawn only at block light 0 (Minecraft); saplings grow at 9+ (farm_kit.LIGHT_MIN)
MOB_MIN = 1                 # Minecraft rule: block light >= 1 stops spawning
LIGHT = {'lantern': 15, 'torch': 14, 'wall_torch': 14, 'campfire': 15, 'fire': 15,
         'soul_lantern': 10, 'candle': 3}   # Minecraft block light levels

# ---------------------------------------------------------------- mini gate (USER: form B)
GATE_SEAM = 1               # PLAN: ward 1's west curtain, first seam (passage world Z -210..-207)
PLINTH = 1                  # FILE (curtain variant buttressed): ward 1's west curtain plinth stands
                            # 1 out, on column 2's last usable column (buttresses 2 out every 8)
HUT_TURN = 2                # ESTIMATE: the hut turned 180 degrees so its door faces north, onto
                            # the mini gate's lane (its own frame has the door on +z)
HUT_GROUND = {'gravel': PATH, 'grass_block': 'grass_block'}   # USER: no gravel in ward 2


# ================================================================= frames
def ward1():
    return Ward(WARD)


def ward2(wd):
    """Ward 2 as a second Ward on ward 1's plot grid, west of it: new curtain on its
    front, back and west sides (ward 1's buttressed curtain spec), new corner towers on
    its two west corners and a seam tower mid-way along its west side (as ward 1's);
    ward 1's west curtain and its NW / SW corner towers are its east side (not rebuilt).
    The same construction as mini_gate_kit.ward2, mirrored."""
    w2 = copy.copy(wd)
    w2.data = copy.deepcopy(wd.data)
    ni, nj = PLOTS
    w2.origin = (wd.grid_box[0] - PLOT * ni, wd.origin[1])
    w2.n = (ni, nj)
    x0, z0 = w2.origin
    w2.grid_box = (x0, x0 + PLOT * ni - 1, z0, z0 + PLOT * nj - 1)
    out = w2.data['curtain']['offset_out']
    gb = w2.grid_box
    w2.ring = (gb[0] - out, gb[1] + out, gb[2] - out, gb[3] + out)
    w2.data['grid']['plots'] = [ni, nj]
    w2.data['curtain']['sides'] = ['front', 'back', 'left']
    w2.data['curtain']['colourway'] = COLOURWAY
    keep = {'corner_fl', 'corner_bl', 'seam_left'}
    w2.data['buildings'] = [dict(b, colourway=COLOURWAY) for b in wd.data['buildings']
                            if b['id'] in keep]
    w2.placements = {p['id']: p for p in w2.data['buildings']}
    w2.__dict__.pop('_tower_boxes', None)
    old = [wd.canvas(World(), i, wd.building(i)).box(*wd.building(i).footprint())
           for i in ('corner_fl', 'corner_bl', 'seam_left')]
    own_rb = Ward.ring_boxes.__get__(w2)
    w2.ring_boxes = lambda: own_rb() + old
    return w2


def plot_box(w2, i, j):
    return w2.plot_box(i, j)


def plot_of(w2, x, z):
    gx0, gx1, gz0, gz1 = w2.grid_box
    if not (gx0 <= x <= gx1 and gz0 <= z <= gz1):
        return None
    return (x - gx0) // PLOT, (z - gz0) // PLOT


# ================================================================= mini gate B
class _Left:
    """Point mini_gate_kit at ward 1's WEST curtain (its builders use the module's SIDE)."""

    def __enter__(self):
        self.old = MG.SIDE
        MG.SIDE = 'left'

    def __exit__(self, *a):
        MG.SIDE = self.old


def gate_box(wd):
    with _Left():
        return MG.gate_box(wd, GATE_SEAM)


def build_ward1(wd, food_farm=True):
    """Ward 1 as built (ward file untouched) with mini gate B in its west curtain:
    the curtain leaves the gate's columns free, the gate tower is built mirrored onto
    the west side (side frame d 0 = the west field face, ward 2 at d < 0).
    Returns (world, own, infos, gate info in the side frame)."""
    with _Left():
        skip = [MG._ward_box(wd, MG.gate_box(wd, GATE_SEAM))]
        rb = wd.ring_boxes
        wd.ring_boxes = lambda: rb() + skip
        try:
            w, own, infos, _ = wd.build(pads=True, curtain=True)
        finally:
            del wd.ring_boxes
        if food_farm:
            import ward_scene as WS
            WS.set_food_farm(wd, w, own)
        before = set(w.blocks)
        gi = MG.gate_tower(w, wd, GATE_SEAM)
        wd.style.weather(w)
        own['mini_gate'] = set(w.blocks) - before | _box_blocks(w, wd, gi)
    return w, own, infos, gi


def _box_blocks(w, wd, gi):
    u0, u1, d0, d1 = gi['box']
    with _Left():
        cells = {MG.ward_xz(wd, u, d) for u in range(u0, u1 + 1) for d in range(d0 - 1, d1 + 2)}
    return {q for q in w.blocks if (q[0], q[2]) in cells and q[1] >= wd.g - 1}


def gate_passage(wd, gi):
    """Ward-frame (x0, x1, z0, z1) of the gate passage."""
    pu0, pu1, d0, d1 = gi['passage']
    with _Left():
        pts = [MG.ward_xz(wd, u, d) for u in (pu0, pu1) for d in (d0, d1)]
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(zs), max(zs)


# ================================================================= ward 2 ground
def build_ring(wd, w2):
    """Ward 2's ring (curtain + towers) and the 2-row ground on its grid: dirt path in
    every lane (USER), grass on the plots (groves repaint theirs)."""
    w, own, infos, _ = w2.build(pads=False, curtain=True)
    g = w2.g
    gx0, gx1, gz0, gz1 = w2.grid_box
    lanes = set(w2.border_cells())
    for x in range(gx0, gx1 + 1):
        for z in range(gz0, gz1 + 1):
            if w.get(x, g - 1, z) is None:
                w.put(x, g - 1, z, PATH if (x, z) in lanes else 'grass_block')
            if w.get(x, g - 2, z) is None:
                w.put(x, g - 2, z, 'dirt')
    return w, own, infos


# ================================================================= groves
def _curtain_sides(w2, i, j):
    """Sides of plot (i, j) that face a curtain (no fence there: the wall encloses)."""
    out = set()
    if i == 0:
        out.add('-x')
    if i == PLOTS[0] - 1:
        out.add('+x')                                   # ward 1's west curtain
    if j == 0:
        out.add('-z')
    if j == PLOTS[1] - 1:
        out.add('+z')
    return out


def _ring_cells(lo, hi):
    out = []
    for a in range(lo, hi + 1):
        out += [(a, lo, '-z'), (a, hi, '+z')]
    for b in range(lo + 1, hi):
        out += [(lo, b, '-x'), (hi, b, '+x')]
    return out


def gate_cell(sp, j):
    lo, hi = USABLE
    walk = PLANTING[sp]['walk'] if sp in PLANTING else 8
    return (walk, hi if GATE_SIDE[j] == '+z' else lo)


def marker_cell(sp, j):
    gx, gz = gate_cell(sp, j)
    return (gx + 1, gz)


def fence(P, w2, i, j, sp, post_cells=()):
    """Low fence on the usable edge (not on curtain sides), a gate on the walk column and
    a marker post beside it."""
    lo, hi = USABLE
    skip = _curtain_sides(w2, i, j)
    gc, mc = gate_cell(sp, j), marker_cell(sp, j)
    for lx, lz, side in _ring_cells(lo, hi):
        if (lx, lz) in post_cells or (lx, lz) in (gc, mc):
            continue
        on = {'-x'} if lx == lo else {'+x'} if lx == hi else set()
        on |= {'-z'} if lz == lo else {'+z'} if lz == hi else set()
        if on & skip:
            continue
        if P.get(lx, 0, lz) is None:
            P.put(lx, 0, lz, FENCE)
    P.put(*gc[:1], 0, gc[1], GATE, facing='+z' if GATE_SIDE[j] == '+z' else '-z')
    P.put(gc[0], -1, gc[1], PATH)


def marker(P, sp, j):
    """Species marker post beside the gate: the grove's own log, a lantern on top."""
    mx, mz = marker_cell(sp, j)
    log = FK.SPECIES[sp]['log'] if sp in FK.SPECIES else POST
    P.fill(mx, 0, mz, mx, MARKER_H - 1, mz, log)
    P.put(mx, MARKER_H, mz, 'lantern')
    return P.pt(mx + 0.5, MARKER_H + 0.5, mz + 0.5)


def tree_spots(sp, j):
    """Tree spots of species sp in a grove of row j: the grid in x and z; a 4 grid's
    rows move one back from a gate on the front fence, so the gate's marker post stays
    out of every sapling's 3 x 3 growth column."""
    grid = PLANTING[sp]['grid']
    zs = tuple(z + 1 for z in grid) if grid == GRID4 and GATE_SIDE[j] == '-z' else grid
    return [(x, z) for z in zs for x in grid]


def walk_cells(sp):
    lo, hi = USABLE
    return [(PLANTING[sp]['walk'], z) for z in range(lo + 1, hi)]


def grove(w, w2, i, j, sp, post_cells=()):
    """One species grove on plot (i, j): ground, fence + gate + marker, walk, low lanterns
    (farm_kit.lamp_cover: every sapling at light 9+), the trees in mixed states, leaves
    pruned off the lanes (below OVERHEAD) and the walk (below WALK_CLEAR).
    Returns info: trees, lamps, worst sapling light (farm_kit.check_growth), points."""
    x0, _, z0, _ = w2.plot_box(i, j)
    P = FK.Plot(w, x0, z0, w2.g)
    lo, hi = USABLE
    pl = PLANTING[sp]
    for lx in range(lo, hi + 1):
        for lz in range(lo, hi + 1):
            gnd = pl['ground']
            if pl.get('patches') and (lx * 7 + lz * 11 + i * 3 + j) % PATCH_EVERY == 0:
                gnd = pl['patches']
            if P.get(lx, 0, lz) is None:
                P.put(lx, -1, lz, gnd)
    fence(P, w2, i, j, sp, post_cells)
    mk = marker(P, sp, j)
    walk = walk_cells(sp)
    for lx, lz in walk:
        P.put(lx, -1, lz, PATH)
    big = FK.SPECIES[sp]['big']
    hr = FK.SPECIES[sp]['headroom']

    def free(x, z):                      # nothing built (a ring tower) over the 3 x 3 column
        return all(P.get(x + a, dy, z + b) is None for a in range(-1, 2 + big)
                   for b in range(-1, 2 + big) for dy in range(1, hr + 1))
    spots = [q for q in tree_spots(sp, j) if free(*q)]
    cells = [(x + a, z + b) for x, z in spots for a in range(1 + big) for b in range(1 + big)]
    no = set(walk) | set(post_cells)
    cand = [(x, z) for x in range(lo + 1, hi) for z in range(lo + 1, hi)
            if (x, z) not in no and P.get(x, 0, z) is None and P.get(x, 1, z) is None]
    keep = FK.LIGHT_MIN
    FK.LIGHT_MIN = keep + LAMP_MARGIN      # cover with a margin: trunks shade the flood
    try:
        lamps = FK.lamp_cover(cells, cand)
    finally:
        FK.LIGHT_MIN = keep
    FK.tree_lanterns(P, lamps)
    states = STATES_BIG if big else FK.STATES
    trees = FK.plant(P, spots, sp, states=states, offset=i + 2 * j)
    _prune(P, walk)
    worst = FK.check_growth(P, trees, sp, lamps)
    sap = [(x, z) for x, z, st in trees if st == 'sapling']
    stump = [(x, z) for x, z, st in trees if st == 'stump']
    grown = [(x, z) for x, z, st in trees if st == 'grown']
    gx, gz = gate_cell(sp, j)
    return dict(sp=sp, trees=trees, dropped=len(tree_spots(sp, j)) - len(spots), lamps=[P.pt(x + .5, FK.TREE_LANTERN + .5, z + .5) for x, z in lamps],
                lamp_cells=lamps, worst=worst, marker=mk, cells=cells,
                gate=P.pt(gx + .5, .5, gz + .5), walk=P.pt(walk[len(walk) // 2][0] + .5, 0, walk[len(walk) // 2][1] + .5),
                sapling=sap and P.pt(sap[0][0] + .5 + big * .5, .6, sap[0][1] + .5 + big * .5),
                stump=stump and P.pt(stump[0][0] + .5 + big * .5, 1, stump[0][1] + .5 + big * .5),
                grown=grown and P.pt(grown[0][0] + .5, 6, grown[0][1] + .5),
                fence=P.pt(lo + 4.5, .7, (hi if GATE_SIDE[j] == '+z' else lo) + .5),
                centre=P.pt(8, 0, 8))


def _prune(P, walk):
    """Leaves pruned off the lanes (outside the usable area, below OVERHEAD) and off the
    walk (below WALK_CLEAR), as a forester keeps paths open."""
    lo, hi = USABLE
    walk = set(walk)
    for lx in range(-1, PLOT + 1):
        for lz in range(-1, PLOT + 1):
            inside = lo <= lx <= hi and lo <= lz <= hi
            top = WALK_CLEAR if (lx, lz) in walk else OVERHEAD if not inside else 0
            for dy in range(0, top):
                b = P.get(lx, dy, lz)
                if b is not None and b.name in FK.SOFT | {'mangrove_propagule'} and \
                        (dy > 0 or b.name != 'mangrove_propagule'):
                    P.w.remove(*P.at(lx, dy, lz))


def empty_plot(w, w2, i, j, post_cells=()):
    """The plot kept for a future species (USER): grass, fence, gate, a blank marker post
    (stripped spruce) and low lanterns ready for saplings; nothing planted."""
    x0, _, z0, _ = w2.plot_box(i, j)
    P = FK.Plot(w, x0, z0, w2.g)
    lo, hi = USABLE
    sp = 'empty'
    for lx in range(lo, hi + 1):
        for lz in range(lo, hi + 1):
            if P.get(lx, 0, lz) is None:
                P.put(lx, -1, lz, 'grass_block')
    fence(P, w2, i, j, sp, post_cells)
    mk = marker(P, sp, j)
    FK.tree_lanterns(P, EMPTY_LAMPS)
    gx, gz = gate_cell(sp, j)
    return dict(sp=sp, marker=mk, gate=P.pt(gx + .5, .5, gz + .5), centre=P.pt(8, 0, 8),
                lamps=[P.pt(x + .5, FK.TREE_LANTERN + .5, z + .5) for x, z in EMPTY_LAMPS])


# ================================================================= logging hut
def hut(w, w2, i, j):
    """The standalone logging hut module (logging_hut_site.build, unchanged) turned
    HUT_TURN quarter turns onto plot (i, j). Render-time ground override (USER: dirt paths,
    no gravel): its gravel lane becomes dirt path, its paved front apron coarse dirt with a
    dirt-path strip from the front door to the lane; the outer-border blocks low over the
    lanes are trimmed as the ward kit does (Ward._plot_building)."""
    hw, info, b, own = HS.build()
    t = Placement(offset=(PLOT, 0, PLOT), rotate=HUT_TURN)
    hw2 = t.apply(hw)
    x0, _, z0, _ = w2.plot_box(i, j)
    g = w2.g
    lo, hi = USABLE
    paving = b.roles('paving')
    fx = info['front_door']
    door_t = t.pos(fx, 0, info['box'][3])            # the front door cell in the turned frame
    for (x, y, z), blk in hw2.items():
        inside = lo <= x <= hi and lo <= z <= hi
        if not inside and -1 <= y < OVERHEAD:
            continue
        name = blk.name
        if y == -1:
            name = HUT_GROUND.get(name, name)
            if name == paving:
                name = EDGE
        w.put(x0 + x, g + y, z0 + z, name, **blk.props)
    dx, _, dz = door_t
    step = -1 if HUT_TURN == 2 else 1                 # from the door toward the lane
    z = dz + step
    while lo <= z <= hi:
        if w.get(x0 + dx, g, z0 + z) is None:
            w.put(x0 + dx, g - 1, z0 + z, PATH)
        z += step
    ridge = info['ridge']
    bx0, bx1, bz0, bz1 = info['box']
    c = lambda x, y, z: (x0 + PLOT - x, g + y, z0 + PLOT - z)                    # noqa: E731
    return dict(info=info, door=c(fx + .5, 1.5, bz1 + 1), roof=c((bx0 + bx1 + 1) / 2, ridge - 1, (bz0 + bz1 + 1) / 2),
                yard=c(6, .5, 12.5), logyard=c(12.5, 2, 6), box=(x0 + PLOT - 1 - bx1, x0 + PLOT - 1 - bx0,
                                                                     z0 + PLOT - 1 - bz1, z0 + PLOT - 1 - bz0))


# ================================================================= light posts
def light_post(w, x, z, g, arm):
    """Light post (USER: light posts keep mobs away): coarse-dirt edging block, POST_H
    stripped spruce logs, a spruce fence cap and arm, a lantern hanging under the arm
    over the next fence cell (coarse dirt under it too).
    arm: (dx, dz) of the arm. Returns the lantern position."""
    w.put(x, g - 1, z, EDGE)
    w.fill(x, g, z, x, g + POST_H - 1, z, POST)
    w.put(x, g + POST_H, z, ARM)
    ax, az = x + arm[0], z + arm[1]
    w.put(ax, g - 1, az, EDGE)                    # the fence runs on under the lantern
    w.put(ax, g, az, FENCE)
    w.put(ax, g + POST_H, az, ARM)
    w.put(ax, g + LANTERN_Y, az, 'lantern', hanging=True)
    return (ax, g + LANTERN_Y, az)


def crossings(w2):
    """Grid corners where lanes meet (crossings and T-junctions at the curtains; not the
    four ring corners): [(a, b)] in seam indices."""
    ni, nj = PLOTS
    out = []
    for a in range(ni + 1):
        for b in range(nj + 1):
            if a in (0, ni) and b in (0, nj):
                continue
            out.append((a, b))
    return out


def _sapling_cells(sp, j):
    if sp not in PLANTING:
        return []
    n = 2 if FK.SPECIES[sp]['big'] else 1
    return [(x + p, z + q) for x, z in tree_spots(sp, j) for p in range(n) for q in range(n)]


def post_site(w2, a, b):
    """(plot (i, j), local corner (lx, lz), arm (dx, dz)) of the light post at grid corner
    (a, b): on the usable corner of a plot touching it (column 2's east corner one in, off
    ward 1's curtain plinth), never on the hut plot, the arm along the fence line (out of
    the lanes), post and arm out of every sapling's 3 x 3 growth column."""
    ni, nj = PLOTS
    lo, hi = USABLE
    prefs = [(a, b), (a - 1, b), (a, b - 1), (a - 1, b - 1)]
    if a == ni:                          # on ward 1's curtain: the plot in front of it first
        prefs = [(a - 1, b - 1), (a - 1, b)]
    for i, j in prefs:
        if not (0 <= i < ni and 0 <= j < nj) or LAYOUT[(i, j)] == 'hut':
            continue
        lx = lo if i == a else hi - (PLINTH if i == ni - 1 else 0)
        lz = lo if j == b else hi
        for arm in ((1 if lx == lo else -1, 0), (0, 1 if lz == lo else -1)):
            cells = [(lx, lz), (lx + arm[0], lz + arm[1])]
            if all(max(abs(cx - x), abs(cz - z)) >= 2 for cx, cz in cells
                   for x, z in _sapling_cells(LAYOUT[(i, j)], j)):
                return (i, j), (lx, lz), arm
    raise ValueError(f'no light-post site at grid corner {(a, b)}')


def post_cells(w2):
    """{(i, j): [(lx, lz), ...]} light-post cells per plot (left out of fences)."""
    out = {}
    for a, b in crossings(w2):
        (i, j), (lx, lz), arm = post_site(w2, a, b)
        out.setdefault((i, j), []).extend([(lx, lz), (lx + arm[0], lz + arm[1])])
    return out


def build_posts(w, w2):
    pts = []
    for a, b in crossings(w2):
        (i, j), (lx, lz), arm = post_site(w2, a, b)
        x0, _, z0, _ = w2.plot_box(i, j)
        pts.append(light_post(w, x0 + lx, z0 + lz, w2.g, arm))
    return pts


# ================================================================= assembly
def build(wd=None, ward1=True, food_farm=True):
    """The whole proposal: ward 2 (ring, ground, groves, hut, posts) and, with ward1,
    ward 1 as built with mini gate B. Returns dict(world, w2, wd, groves, hut, posts,
    gate, own1, infos1, ring_infos)."""
    wd = wd or ward1_obj()
    w2 = ward2(wd)
    w, own2, ring_infos = build_ring(wd, w2)
    pc = post_cells(w2)
    groves = {}
    hut_info = None
    for (i, j), sp in LAYOUT.items():
        if sp == 'hut':
            hut_info = hut(w, w2, i, j)
        elif sp == 'empty':
            groves[(i, j)] = empty_plot(w, w2, i, j, pc.get((i, j), ()))
        else:
            groves[(i, j)] = grove(w, w2, i, j, sp, pc.get((i, j), ()))
    posts = build_posts(w, w2)
    res = dict(w2=w2, wd=wd, groves=groves, hut=hut_info, posts=posts, own2=own2,
               ring_infos=ring_infos, ward2_world=w)
    if ward1:
        w1, own1, infos1, gi = build_ward1(wd, food_farm=food_farm)
        for q, blk in w.blocks.items():          # ward 2 under ward 1's blocks where they meet
            if q not in w1.blocks:
                w1.blocks[q] = blk
        _gate_ground(w1, wd, w2, gi)
        res.update(world=w1, own1=own1, infos1=infos1, gate=gi)
    else:
        res.update(world=w)
    return res


def ward1_obj():
    return Ward(WARD)


def _gate_ground(w, wd, w2, gi):
    """Ward 2's lane in front of the gate is dirt path (the curtain's plinth is not there:
    the gate tower's columns)."""
    x0, x1, z0, z1 = gate_passage(wd, gi)
    for x in range(w2.grid_box[1] - 3, x0):
        for z in range(z0, z1 + 1):
            b = w.get(x, w2.g - 1, z)
            if w.get(x, w2.g, z) is None and (b is None or b.name in ('grass_block', 'gravel')):
                w.put(x, w2.g - 1, z, PATH)


# ================================================================= light check
def _opaque(name):
    m = PALETTE.get(name)
    if m is None:
        return True
    if 'leaves' in name or m.translucent or not m.opaque:
        return False
    return m.full


def light_map(w, box):
    """Block light (Minecraft: a source's level drops 1 per step through every cell that
    is not a full opaque block; leaves pass light) for every cell in box
    (x0, x1, y0, y1, z0, z1), from every light source in w. One multi-source flood."""
    x0, x1, y0, y1, z0, z1 = box
    lv = {}
    buckets = [[] for _ in range(16)]
    for q, b in w.blocks.items():
        s = LIGHT.get(b.name, 0)
        if s and x0 - 15 <= q[0] <= x1 + 15 and z0 - 15 <= q[2] <= z1 + 15:
            if lv.get(q, 0) < s:
                lv[q] = s
                buckets[s].append(q)
    blocks = w.blocks
    op = {}
    for level in range(15, 1, -1):
        for q in buckets[level]:
            if lv.get(q) != level:
                continue
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                n = (q[0] + dx, q[1] + dy, q[2] + dz)
                b = blocks.get(n)
                if b is not None:
                    o = op.get(b.name)
                    if o is None:
                        o = op[b.name] = _opaque(b.name)
                    if o:
                        continue
                if lv.get(n, 0) >= level - 1:
                    continue
                lv[n] = level - 1
                buckets[level - 1].append(n)
    return lv


NO_SPAWN_ON = ('leaves', 'fence', 'slab', 'stairs', 'glass', 'path', 'farmland', 'carpet',
               'bars', 'wall', 'gate', 'hopper', 'chest', 'barrel', 'campfire', 'lantern')
SPAWN_CELL_OK = ('sapling', 'propagule', 'short_grass', 'fern', 'flower', 'carpet', None)


def ring_cells(res):
    """(x, z) columns of every ring tower and the mini gate (their rooms are not plots)."""
    boxes = list(res['w2'].ring_boxes()) + list(res['wd'].ring_boxes())
    out = set()
    for a, b, c, d in boxes:
        out |= {(x, z) for x in range(a, b + 1) for z in range(c, d + 1)}
    if res.get('gate'):
        out |= {(q[0], q[2]) for q in res['own1']['mini_gate']}
    return out


def spawn_cells(w, w2, i, j, skip=()):
    """Ground cells of plot (i, j) (its whole 16 x 16, lanes included) where a mob could
    stand: a full block at g - 1 with two passable cells over it. Dirt path is counted
    too (conservative: Bedrock spawning on it is uncertain)."""
    x0, x1, z0, z1 = w2.plot_box(i, j)
    g = w2.g
    out = []
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b = w.get(x, g - 1, z)
            if b is None or (x, z) in skip:
                continue
            if b.name != 'dirt_path' and (any(k in b.name for k in NO_SPAWN_ON) or not _opaque(b.name)):
                continue
            ok = True
            for y in (g, g + 1):
                c = w.get(x, y, z)
                if c is not None and not any(k in c.name for k in ('sapling', 'propagule')):
                    ok = False
            if ok:
                out.append((x, g, z))
    return out


def _as_if_open(lv, q):
    """Light a sapling at q would get: the cell's own, or (a trunk or stump stands there
    now) one less than its brightest neighbour."""
    x, y, z = q
    n = [lv.get((x + a, y + b, z + c), 0) for a, b, c in
         ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))]
    return max(lv.get(q, 0), max(n) - 1)


def light_report(res):
    """{(i, j): dict(min_ground, cells, min_sapling)} over ward 2's plots, from the flood
    light map of the whole world (ward 1's lights included). min_sapling: lowest light at
    any sapling cell (2 x 2 squares counted cell by cell) as if a sapling stood there."""
    w, w2 = res['world'], res['w2']
    gx0, gx1, gz0, gz1 = w2.grid_box
    g = w2.g
    lv = light_map(w, (gx0, gx1, g - 3, g + 30, gz0, gz1))
    out = {}
    skip = ring_cells(res)
    for (i, j), sp in LAYOUT.items():
        cells = spawn_cells(w, w2, i, j, skip)
        r = dict(sp=sp, cells=len(cells), min_ground=min(lv.get(c, 0) for c in cells),
                 dark=[c for c in cells if lv.get(c, 0) < MOB_MIN])
        gv = res['groves'].get((i, j))
        if gv and gv.get('cells'):
            x0, _, z0, _ = w2.plot_box(i, j)
            n = 2 if FK.SPECIES[sp]['big'] else 1
            sap = [(x0 + x + a, g, z0 + z + b) for x, z, st in gv['trees'] if st == 'sapling'
                   for a in range(n) for b in range(n)]
            r['min_sapling'] = min(lv.get(q, 0) for q in sap) if sap else None
            r['min_sapling_kit'] = gv['worst']
        out[(i, j)] = r
    return out
