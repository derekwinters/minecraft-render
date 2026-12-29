"""Logging ward 2 (PROPOSAL): the builders for ward2_scene.py and test_ward2.py.

A 3 x 4 plot ward WEST of ward 1 on the same plot grid, sharing ward 1's west curtain
(the "animal farm wall", USER Dec 2026): a grove per tree species, the logging hut
module on the centre plot, one plot kept empty for a future species (USER), 2-wide
dirt paths between the plots (USER: all paths dirt, 2 wide), one fence round every plot
with the middle 4 of each side left open (USER), lanterns on the fence posts only (USER:
no posts scattered about; light keeps mobs away) and mini gate form B (USER) through
ward 1's west curtain on its first seam, stamped from Mason with ward 1's ring
(ward1_curtain_gate.variant.toml).

Frame: ward 1's design frame (wards/v10_ward.json; vision.py's): x across the front
(+x = east), y up (walking level g = 9 = world Y 93), z into the ward (+z = south).
Ward 1's grid is x 24..87; ward 2's is x -24..23, z 24..87, so ward 2's east border
(x 22..23) lies under ward 1's west curtain (x 22..25). World = design + (2616, 84, -248)
(Ward.placement(): ward 2's grid is world X 2592..2639, Z -224..-161).

Source tags: USER (stated by the user), PLAN (the agreed plan, an estimate unless noted),
FILE / CODE (read from the ward and style data), COUNT (derived), ESTIMATE (proposal).
"""
import copy
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'greymantle')   # the style: kits, ward 1's data
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.join(CASTLE, 'mini-gate'))
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                           # noqa: E402
from blockrender.mason.stamp import stamped             # noqa: E402
from blockrender.palette import PALETTE                 # noqa: E402
from castlekit import Ward                              # noqa: E402
import farm_kit as FK                                   # noqa: E402
import mini_gate_kit as MG                              # noqa: E402

# ---------------------------------------------------------------- grid (ward 1's)
WARD = 'v10_ward'           # FILE: ward 1's settled layout (not changed)
PLOT = 16                   # USER: plots 16 x 16 (the chunk grid)
PATH_W = 2                  # USER: "only use 2 block wide paths between each plot"
LANE = (0, PLOT - 1)        # COUNT: each plot gives local 0 and 15 to the path (1 + 1 = 2 wide)
FENCE_RING = (1, PLOT - 2)  # USER: one fence round each plot, just inside the path (local 1, 14)
OPENING = (6, 9)            # USER: "keep the middle 4 of each side open" (local 6..9, no gates)
BORDER = 2                  # PLAN: planting stays inside local 2..13, as before
PLOTS = (3, 4)              # PLAN (accepted): 3 columns x 4 rows
USABLE = (BORDER, PLOT - BORDER - 1)    # COUNT: local 2..13
OVERHEAD = 4                # FILE (ward grid "overhead"): rows kept clear over paths and the fence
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
# planting per species: tree spots (lower corner for 2 x 2) on the plot's local grid,
# the walk (a 1-wide cross: column x = walk and row z = walk, joining the four fence
# openings), the ground and the flush light pattern. PLAN grids: 1 x 1 on a 4 grid
# (9 trees), cherry / acacia on a 5 grid (4), mangrove on a 6 grid (4), 2 x 2 species
# as 4 squares (corners every 6).
GRID4 = (3, 7, 11)          # PLAN: 4 grid, 3 x 3 trees (gap 3)
GRID5 = (5, 10)             # PLAN: 5 grid, 2 x 2 trees
GRID6 = (4, 10)             # PLAN: 6 grid, 2 x 2 trees (mangrove) / 2 x 2 squares' corners
# flush light blocks set into the ground (ESTIMATE patterns, COUNT: each one alone puts
# every tree spot within 3 steps, i.e. light 11 by 15 - distance - 1, so the plan does not
# lean on the fence lanterns, which curtain sides lack): local (x, z), never on a tree
# cell or a walk
FLUSH_PIN4 = ((3, 4), (10, 3), (11, 10), (4, 11), (6, 6))   # 4 grid: a pinwheel + one by the middle tree
FLUSH_ROW7 = ((5, 7), (10, 7))                              # 5 grid: between the tree pairs
FLUSH_MANGROVE = ((4, 7), (10, 7))                          # mangrove (6 grid): the same, on its trees
FLUSH_SQUARES = ((6, 5), (9, 5), (6, 10), (9, 10))          # 2 x 2 squares: one beside each, round the crossing
PLANTING = {
    'oak': dict(grid=GRID4, walk=9, ground='grass_block', flush=FLUSH_PIN4),
    'birch': dict(grid=GRID4, walk=9, ground='grass_block', flush=FLUSH_PIN4),
    'poplar': dict(grid=GRID4, walk=9, ground='grass_block', flush=FLUSH_PIN4),
    'cherry': dict(grid=GRID5, walk=8, ground='grass_block', flush=FLUSH_ROW7),
    'acacia': dict(grid=GRID5, walk=8, ground='grass_block', patches='coarse_dirt', flush=FLUSH_ROW7),
    'mangrove': dict(grid=GRID6, walk=8, ground='mud', flush=FLUSH_MANGROVE),
    'dark_oak': dict(grid=GRID6, walk=8, ground='grass_block', patches='coarse_dirt', flush=FLUSH_SQUARES),
    'pale_oak': dict(grid=GRID6, walk=8, ground='pale_moss_block', flush=FLUSH_SQUARES),
    'giant_spruce': dict(grid=GRID6, walk=8, ground='podzol', flush=FLUSH_SQUARES),
    'jungle': dict(grid=GRID6, walk=8, ground='grass_block', flush=FLUSH_SQUARES),
}
PATCH_EVERY = 5             # ESTIMATE: about one ground cell in 5 is coarse dirt (acacia, dark oak)
STATES_BIG = ('grown', 'sapling', 'stump', 'grown')    # ESTIMATE: as farm_kit's 2 x 2 plots
FENCE = 'spruce_fence'      # ESTIMATE: the plot fence
FENCE_LANTERN = 'lantern'   # USER (lights on the fence line): a lantern on top of a fence post
FLUSH = 'shroomlight'       # ESTIMATE: flush light block in place of a ground block (light 15)
LAMP_MARGIN = 2             # ESTIMATE: lights planned for light 11, so the real light (trunks
                            # block it) still reaches 9 at every sapling

# ---------------------------------------------------------------- paths
PATH = 'dirt_path'          # USER: every walking surface in ward 2 is dirt path
EDGE = 'coarse_dirt'        # PLAN: the hut's paved front apron becomes coarse dirt
# mobs spawn only at block light 0 (Minecraft); saplings grow at 9+ (farm_kit.LIGHT_MIN)
MOB_MIN = 1                 # Minecraft rule: block light >= 1 stops spawning
LIGHT = {'lantern': 15, 'torch': 14, 'wall_torch': 14, 'campfire': 15, 'fire': 15,
         'shroomlight': 15, 'soul_lantern': 10, 'candle': 3}   # Minecraft block light levels

# ---------------------------------------------------------------- mini gate (USER: form B)
GATE_SEAM = 1               # PLAN: ward 1's west curtain, first seam (passage world Z -210..-207)
GATE_APRON = 4              # ESTIMATE: dirt path this far out in front of the gate passage
                            # (its 4-wide mouth); the fence stays off it
PLINTH = 1                  # FILE (curtain variant railed): ward 1's west curtain
                            # plinth stands 1 out, on column 2's last usable column (buttresses 2 out
                            # under the lantern posts, world Z ending in 0)
HUT = os.path.join(CASTLE, 'logging-hut', 'logging_hut.mason.yaml')   # FILE: the style's logging hut;
                            # its Mason frame has the door on its front (z 5), facing north onto the
                            # mini gate's path, so it goes onto the plot unturned
HUT_GROUND = {'gravel': PATH, 'grass_block': EDGE}   # USER: no gravel in ward 2; PLAN: the
                            # grass apron coarse dirt


RING2 = os.path.join(HERE, 'ward2_curtain.mason.yaml')   # ward 2's curtain and towers (Mason)
RING2_AT = (-32, 16)        # FILE: that file's site corner in ward 1's design frame


# ================================================================= frames
def ward1():
    return Ward(WARD)


def ward2(wd):
    """Ward 2 as a second Ward on ward 1's plot grid, west of it: new curtain on its
    front, back and west sides (ward 1's curtain spec and variant, railed, with its walk at g + 7), new corner towers on
    its two west corners (ward 1's railed corner towers) and a seam tower mid-way along its west side (as ward 1's);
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
    w2.__dict__.pop('_ring_stamp', None)         # ward 1's ring, if it was built
    old = [wd.canvas(World(), i, wd.building(i)).box(*wd.building(i).footprint())
           for i in ('corner_fl', 'corner_bl', 'seam_left')]
    own_rb = Ward.ring_boxes.__get__(w2)
    w2.ring_boxes = lambda: own_rb() + old
    w2.ring_mason = lambda variant=None: RING2          # its ring and towers stamped from Mason
    w2.ring_at = RING2_AT
    rx0, rx1, rz0, rz1 = wd.ring
    out = MG.TOWER_OUT
    w2.ring_shared = [(rx0 - out, rx1 + out, rz0 - out, rz1 + out)]   # ward 1's ring and towers: not rebuilt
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
    """Point mini_gate_kit at ward 1's WEST curtain (its frames use the module's SIDE)."""

    def __enter__(self):
        self.old = MG.SIDE
        MG.SIDE = 'left'

    def __exit__(self, *a):
        MG.SIDE = self.old


def gate_box(wd):
    with _Left():
        return MG.gate_box(wd, GATE_SEAM)


RING_GATE = os.path.join(HERE, 'ward1_curtain_gate.variant.toml')   # ward 1's ring with gate B in its west curtain
GATE_TOP = 11               # FILE (mini_gate_b.mason.yaml: 12 tall): gate B's top row, the deck walked at g + 12
GATE_ARCH = 4               # FILE (mini_gate_b.mason.yaml: the passage 4 tall): its arch's top row


def gate_info(wd):
    """Gate B's tower and passage in mini_gate_kit's side frame (u along the
    west curtain, d in from its field face): {'box', 'passage'}."""
    with _Left():
        u0, u1, d0, d1 = MG.gate_box(wd, GATE_SEAM)
        us = MG.seam_u(wd, GATE_SEAM)
        pt = MG.side_pt(wd)
    pu0, walk = us - MG.B_PASS_W // 2, wd.ring_p().wall_walk
    pts = dict(deck=pt(u0 + 2, GATE_TOP + 1.5, d0 + 1), arch_out=pt(pu0 + 1, GATE_ARCH + 0.5, d0),
               mach=pt(pu0 + 2, GATE_TOP, d0 - 1), walk_door=pt(u0, walk + 1.5, 1.5))
    return dict(box=(u0, u1, d0, d1), passage=(pu0, us + MG.B_PASS_W // 2 - 1, d0, d1), pts=pts)


def build_ward1(wd, food_farm=True):
    """Ward 1 as built (ward file untouched) with mini gate B in its west curtain:
    the ring stamped from ward1_curtain_gate.variant.toml (ward 1's curtain.mason.yaml
    with the gate tower of mini_gate_b.mason.yaml on the west side's first seam).
    Returns (world, own, infos, gate info in the side frame)."""
    gi = gate_info(wd)
    with _Left():
        gate = MG._ward_box(wd, gi['box'])
    wd.__dict__.pop('_ring_stamp', None)                # a ring stamped before is the ward file's
    wd.ring_mason = lambda variant=None: RING_GATE      # the gate's ring in place of the ward file's
    wd.ring_extra = {gate}                              # its tower: part of the curtain, not a ring tower
    try:
        w, own, infos, _ = wd.build(pads=True, curtain=True)
    finally:
        del wd.ring_mason, wd.ring_extra
        wd.__dict__.pop('_ring_stamp', None)
    if not food_farm:                                   # the ward stamps it (food_farm.mason.yaml): left out
        for p in own.pop('food_farm', ()):
            w.blocks.pop(p, None)
    wd.style.weather(w)
    own['mini_gate'] = _box_blocks(w, wd, gi)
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
def lane_cell(lx, lz):
    """True on the plot's share of the 2-wide path (local 0 or 15 on either axis)."""
    return lx in LANE or lz in LANE


def build_ring(wd, w2):
    """Ward 2's ring (curtain + towers) and the 2-row ground on its grid: dirt path on
    every plot's local 0 and 15 (USER: 2-wide dirt paths between the plots), grass inside
    (groves repaint theirs)."""
    w, own, infos, _ = w2.build(pads=False, curtain=True)
    g = w2.g
    gx0, gx1, gz0, gz1 = w2.grid_box
    for x in range(gx0, gx1 + 1):
        for z in range(gz0, gz1 + 1):
            lx, lz = (x - gx0) % PLOT, (z - gz0) % PLOT
            if w.get(x, g - 1, z) is None:
                w.put(x, g - 1, z, PATH if lane_cell(lx, lz) else 'grass_block')
            if w.get(x, g - 2, z) is None:
                w.put(x, g - 2, z, 'dirt')
    return w, own, infos


# ================================================================= the plot fence (USER)
def fence_ring():
    """The fence line's cells in order round the plot (local 1 and 14, enclosing 1..14),
    each with its side ('-z', '+x', '+z', '-x'; corners take the side they start)."""
    lo, hi = FENCE_RING
    out = [(a, lo, '-z') for a in range(lo, hi)]
    out += [(hi, b, '+x') for b in range(lo, hi)]
    out += [(a, hi, '+z') for a in range(hi, lo, -1)]
    out += [(lo, b, '-x') for b in range(hi, lo, -1)]
    return out


def is_corner(lx, lz):
    return lx in FENCE_RING and lz in FENCE_RING


def is_opening(lx, lz):
    """The middle 4 of a side (USER): local 6..9 along it, no gate."""
    if is_corner(lx, lz):
        return False
    along = lx if lz in FENCE_RING else lz
    return OPENING[0] <= along <= OPENING[1]


def fence_plan(x0, z0, blocked):
    """The fence of the plot whose local (0, 0) is world (x0, z0). blocked(x, z): a world
    column the fence must stay off (a curtain, tower, plinth, buttress, the mini gate or
    its apron). A lantern stands on every corner post and on every post where the fence
    stops (both ends of each opening; where a wall or tower cuts it).
    Returns dict(fence=[(lx, lz)], lanterns=[(lx, lz)], openings=[(lx, lz)]) (local)."""
    ring = fence_ring()
    n = len(ring)
    on = [not is_opening(lx, lz) and not blocked(x0 + lx, z0 + lz) for lx, lz, _ in ring]
    fence, lanterns, openings = [], [], []
    for k, (lx, lz, _) in enumerate(ring):
        if on[k]:
            fence.append((lx, lz))
            if is_corner(lx, lz) or not on[k - 1] or not on[(k + 1) % n]:
                lanterns.append((lx, lz))
        elif is_opening(lx, lz) and not blocked(x0 + lx, z0 + lz):
            openings.append((lx, lz))
    return dict(fence=fence, lanterns=lanterns, openings=openings)


def build_fence(P, plan):
    """Fence on the plan's cells (plot ground under it), a lantern on top of the posts the
    plan marks, dirt path through the openings (USER: all paths dirt)."""
    for lx, lz in plan['fence']:
        P.put(lx, 0, lz, FENCE)
    for lx, lz in plan['lanterns']:
        P.put(lx, 1, lz, FENCE_LANTERN)
    for lx, lz in plan['openings']:
        P.put(lx, -1, lz, PATH)


def fence_points(P, plan):
    """Label points: a fence cell mid-run, an opening's middle, a fence lantern."""
    out = {}
    runs = [q for q in plan['fence'] if not is_corner(*q) and q not in plan['lanterns']]
    if runs:
        out['fence'] = P.pt(runs[0][0] + .5, .6, runs[0][1] + .5)
    if plan['openings']:
        q = plan['openings'][len(plan['openings']) // 2]
        out['opening'] = P.pt(q[0] + .5, .1, q[1] + .5)
    if plan['lanterns']:
        q = plan['lanterns'][0]
        out['lantern'] = P.pt(q[0] + .5, 1.4, q[1] + .5)
    return out


# ================================================================= groves
def tree_spots(sp):
    """Tree spots of species sp: its grid in x and z."""
    grid = PLANTING[sp]['grid']
    return [(x, z) for z in grid for x in grid]


def walk_cells(sp):
    """The 1-wide cross walk joining the four openings (column and row = the walk)."""
    lo, hi = USABLE
    k = PLANTING[sp]['walk']
    return sorted({(k, z) for z in range(lo, hi + 1)} | {(x, k) for x in range(lo, hi + 1)})


def _reach(margin=LAMP_MARGIN):
    """Steps (Manhattan, flat) a light 1 above or below the sapling row may be from a
    sapling and still give farm_kit.LIGHT_MIN + margin (15 - steps - 1)."""
    return 15 - FK.LIGHT_MIN - margin - FK.TREE_LANTERN


def grove(w, w2, i, j, sp, blocked):
    """One species grove on plot (i, j): ground, the plot fence (openings, fence-post
    lanterns), the cross walk, flush light blocks in the ground (the species' pattern,
    checked to put every tree spot within reach of a light, margin included), the trees
    in mixed states, leaves pruned off the paths and fence (below OVERHEAD) and the walk
    (below WALK_CLEAR). Returns info: trees, lights, worst sapling light
    (farm_kit.check_growth), label points."""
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
    plan = fence_plan(x0, z0, blocked)
    build_fence(P, plan)
    walk = [q for q in walk_cells(sp) if P.get(q[0], 0, q[1]) is None]
    for lx, lz in walk:
        P.put(lx, -1, lz, PATH)
    big = FK.SPECIES[sp]['big']
    hr = FK.SPECIES[sp]['headroom']

    def free(x, z):                      # nothing built (a ring tower) over the 3 x 3 column
        return all(P.get(x + a, dy, z + b) is None for a in range(-1, 2 + big)
                   for b in range(-1, 2 + big) for dy in range(1, hr + 1))
    spots = [q for q in tree_spots(sp) if free(*q)]
    cells = [(x + a, z + b) for x, z in spots for a in range(1 + big) for b in range(1 + big)]
    flush = [q for q in pl['flush'] if P.get(q[0], 0, q[1]) is None]
    assert not set(flush) & (set(cells) | set(walk)), f'{sp}: a flush light on a tree cell or walk'
    r = _reach()
    short = [c for c in cells if all(abs(c[0] - x) + abs(c[1] - z) > r
                                     for x, z in plan['lanterns'] + flush)]
    assert not short, f'{sp}: tree cells {short} out of reach of every light'
    for lx, lz in flush:
        P.put(lx, -1, lz, FLUSH)
    states = STATES_BIG if big else FK.STATES
    trees = FK.plant(P, spots, sp, states=states, offset=i + 2 * j)
    _prune(P, walk)
    lamps = plan['lanterns'] + flush
    worst = FK.check_growth(P, trees, sp, lamps)
    sap = [(x, z) for x, z, st in trees if st == 'sapling']
    stump = [(x, z) for x, z, st in trees if st == 'stump']
    grown = [(x, z) for x, z, st in trees if st == 'grown']
    wk = walk[len(walk) // 4]
    return dict(sp=sp, trees=trees, dropped=len(tree_spots(sp)) - len(spots), plan=plan,
                flush=flush, flush_pts=[P.pt(x + .5, 0, z + .5) for x, z in flush],
                lamps=[P.pt(x + .5, 1.5, z + .5) for x, z in plan['lanterns']],
                worst=worst, cells=cells, walk=P.pt(wk[0] + .5, 0, wk[1] + .5),
                sapling=sap and P.pt(sap[0][0] + .5 + big * .5, .6, sap[0][1] + .5 + big * .5),
                stump=stump and P.pt(stump[0][0] + .5 + big * .5, 1, stump[0][1] + .5 + big * .5),
                grown=grown and P.pt(grown[0][0] + .5, 6, grown[0][1] + .5),
                centre=P.pt(8, 0, 8), **fence_points(P, plan))


def _prune(P, walk):
    """Leaves pruned off the paths and the fence line (outside the planting area, below
    OVERHEAD) and off the walk (below WALK_CLEAR), as a forester keeps paths open."""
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


def empty_plot(w, w2, i, j, blocked):
    """The plot kept for a future species (USER): grass inside the plot fence (openings,
    fence-post lanterns); nothing planted, no other light."""
    x0, _, z0, _ = w2.plot_box(i, j)
    P = FK.Plot(w, x0, z0, w2.g)
    lo, hi = USABLE
    for lx in range(lo, hi + 1):
        for lz in range(lo, hi + 1):
            if P.get(lx, 0, lz) is None:
                P.put(lx, -1, lz, 'grass_block')
    plan = fence_plan(x0, z0, blocked)
    build_fence(P, plan)
    return dict(sp='empty', plan=plan, flush=[], centre=P.pt(8, 0, 8),
                lamps=[P.pt(x + .5, 1.5, z + .5) for x, z in plan['lanterns']],
                **fence_points(P, plan))


# ================================================================= logging hut
def hut(w, w2, i, j):
    """The style's Mason logging hut (scenes/greymantle/logging-hut) on plot (i, j),
    its site's corner on the plot's corner. Render-time ground override (USER: dirt
    paths, no gravel): its gravel lane becomes dirt path, its grass front apron coarse
    dirt with a dirt-path strip from the front door to its fence opening; the blocks
    low over the path and the fence line are trimmed as the ward kit does
    (Ward._plot_building)."""
    hw, b = stamped(HUT, ground=True)                 # its own ground too: overridden below
    cells = b.hut
    x0, _, z0, _ = w2.plot_box(i, j)
    g = w2.g
    lo, hi = USABLE
    for (x, y, z), blk in hw.items():
        inside = lo <= x <= hi and lo <= z <= hi
        if not inside and -1 <= y < OVERHEAD:
            continue
        name = blk.name
        if y == -1:
            name = HUT_GROUND.get(name, name)
        w.put(x0 + x, g + y, z0 + z, name, **blk.props)
    dx, _, dz = cells['door']
    z = dz - 1                                        # from the front door toward the path
    while lo <= z <= hi:
        if w.get(x0 + dx, g, z0 + z) is None:
            w.put(x0 + dx, g - 1, z0 + z, PATH)
        z -= 1
    bx0, bx1, bz0, bz1 = cells['box']
    return dict(info=cells, door=(x0 + dx + .5, g + 1.5, z0 + bz0),
                roof=(x0 + (bx0 + bx1 + 1) / 2, g + cells['ridge'] - 1, z0 + (bz0 + bz1 + 1) / 2),
                yard=(x0 + 10, g + .5, z0 + 3.5), logyard=(x0 + 3.5, g + 2, z0 + 10),
                box=(x0 + bx0, x0 + bx1, z0 + bz0, z0 + bz1))


def hut_plot(w, w2, i, j, blocked):
    """The hut plot: the plot fence (as every plot) round the hut module."""
    x0, _, z0, _ = w2.plot_box(i, j)
    P = FK.Plot(w, x0, z0, w2.g)
    plan = fence_plan(x0, z0, blocked)
    build_fence(P, plan)
    info = hut(w, w2, i, j)
    info.update(plan=plan, flush=[], **fence_points(P, plan))
    return info


# ================================================================= assembly
def build(wd=None, ward1=True, food_farm=True):
    """The whole proposal: ward 2 (ring, ground, plot fences, groves, hut) and, with
    ward1, ward 1 as built with mini gate B. Returns dict(world, w2, wd, groves, hut,
    gate, own1, infos1, ring_infos)."""
    wd = wd or ward1_obj()
    w2 = ward2(wd)
    w, own2, ring_infos = build_ring(wd, w2)
    w1 = gi = None
    if ward1:
        w1, own1, infos1, gi = build_ward1(wd, food_farm=food_farm)
    blocked = fence_blocker(w, w1, wd, w2, gi)
    groves = {}
    hut_info = None
    for (i, j), sp in LAYOUT.items():
        if sp == 'hut':
            hut_info = hut_plot(w, w2, i, j, blocked)
        elif sp == 'empty':
            groves[(i, j)] = empty_plot(w, w2, i, j, blocked)
        else:
            groves[(i, j)] = grove(w, w2, i, j, sp, blocked)
    res = dict(w2=w2, wd=wd, groves=groves, hut=hut_info, own2=own2,
               ring_infos=ring_infos, ward2_world=w)
    if ward1:
        for q, blk in w.blocks.items():          # ward 2 under ward 1's blocks where they meet
            if q not in w1.blocks:
                w1.blocks[q] = blk
        _gate_ground(w1, wd, w2, gi)
        res.update(world=w1, own1=own1, infos1=infos1, gate=gi)
    else:
        res.update(world=w)
    return res


def fence_blocker(w, w1, wd, w2, gi):
    """blocked(x, z) for the plot fences: a column taken at the fence or lantern row by
    ward 2's ring (curtain, towers) or ward 1 (its west curtain, plinth, buttresses, seam
    tower), a ring tower's footprint (its room is open at the fence row), the mini
    gate's columns or the path apron in front of its passage."""
    g = w2.g
    cols = set()
    for world in (w, w1):
        if world is None:
            continue
        cols |= {(q[0], q[2]) for q in world.blocks if g <= q[1] <= g + 1}
    for a, b, c, d in list(w2.ring_boxes()) + list(wd.ring_boxes()):    # tower rooms too
        cols |= {(x, z) for x in range(a, b + 1) for z in range(c, d + 1)}
    if gi is not None:
        cols |= {(q[0], q[2]) for q in _box_blocks(w1, wd, gi)}
        x0, x1, z0, z1 = gate_passage(wd, gi)
        cols |= {(x, z) for x in range(x0 - GATE_APRON, x0) for z in range(z0, z1 + 1)}
    return lambda x, z: (x, z) in cols


def ward1_obj():
    return Ward(WARD)


def _gate_ground(w, wd, w2, gi):
    """The apron in front of the gate passage is dirt path (the passage is 4 wide, ward
    2's path 2 wide: the fence stays off the apron)."""
    x0, x1, z0, z1 = gate_passage(wd, gi)
    for x in range(x0 - GATE_APRON, x0):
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


def wall_blocks(res):
    """Every block of the curtains: ward 2's new curtain and (with ward 1) ward 1's, whose
    west curtain is ward 2's east side. Their lantern posts (variant railed)
    are the wall design, not posts in the plots."""
    out = set(res['own2'].get('curtain', ()))
    if res.get('own1'):
        out |= set(res['own1'].get('curtain', ()))
    return out


def spawn_cells(w, w2, i, j, skip=()):
    """Ground cells of plot (i, j) (its whole 16 x 16, paths included) where a mob could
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
