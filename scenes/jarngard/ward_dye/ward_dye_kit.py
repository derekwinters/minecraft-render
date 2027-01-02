"""Färgargården, the dye ward (PROPOSAL): the builders for ward_dye_scene.py and test_ward_dye.py.

A 3 x 4 plot ward for everything made with dye (USER, Dec 2026: wool, banners, carpets,
beds, stained glass, terracotta), the first ward added to Järngård (USER). Layout v5 (USER):
the dye garden across the front row, the middle row with the Kiln house on plot (0, 1), an
apiary (the style's module, USER) on plot (1, 1) and the Dyehouse on plot (2, 1) (its two vaults under (1, 1) and
(2, 1)), and the 16 sheep pens across the back two rows as built in game: two rows the full
width, a 4-wide path between them wall to wall and a 2-wide cross path through the middle.
The ward gate is a wall gate in the right (x 48) side, centred on z 32, at the lane between
the middle row and the pens (USER). It stands west of ward 1, sharing ward 1's west
curtain (USER), drawn in its own design frame and mirrored east-west into the world
(WORLD_X0, WORLD_Z0).

Frame: x 0..47 across the front, y up (walking level g = 9 = world Y 93, as ward 1), z 0..63
into the ward; world X = WORLD_X0 - x, Z = WORLD_Z0 + z (USER: west of ward 1), so +x is
west, the front north and the x 0 side east (README: orientation and world coordinates). The curtain and its corner towers are ward 1's current ring, as
ward 2's (the railed Dec 2026 design: the walk at g + 7, the deepslate rail on diorite corbels,
the railed corner towers), written in Mason (ward_dye_curtain.mason.yaml, with the gate's passage) and
stamped by the castle kit's Ward on ward 1's ward file (RING_FILE): the curtain is 4 thick
centred on the outer plot seams (x -2..1 and 46..49, z -2..1 and 62..65) and the 8 x 8 corner
towers are centred on the corner seam points (x -4..3 / 44..51, z -4..3 / 60..67). The left
(x 0) side is the wall shared with ward 1, to be taken down later (USER): it is drawn plain
(plain_side) and nothing in the ward depends on it. The geometry tests read these from the
built World, not from these notes.

The clearance rule (USER): buildings keep open space round them, even in a corner, and
never touch the curtain, the gate or the corner towers: every building keeps WALL_CLEARANCE
open blocks to them above ground. The sheep pens are as built (USER): their fences touch both
side curtains and the back curtain, and the two back corner pens are cut round the towers.
Below ground the cellar rule (USER) wins: a building's cellar is the full chunk(s) of its plot,
fitted with the standard vault, so the Kiln house's vault reaches under the shared (x 0, east) curtain
and the Dyehouse's under the gate-side (x 47, west) curtain. Those foundations go only one row down (g-1, on the
vaults' ceiling slab); the vaults leave that row to them and seal the outer hall rows under
them with a 1-thick wall (the ward's edge).

Source tags: USER (the player), PLAN (the agreed plans, v5 the latest), FILE / CODE (ward 1's
data and kits), COUNT (derived), ESTIMATE (a proposal made here).
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'greymantle')   # the style
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                         # noqa: E402
from blockrender.mason import compile_file           # noqa: E402
from castlekit import Ward                            # noqa: E402
DYEHOUSE_FILE = os.path.join(CASTLE, 'dyehouse', 'dyehouse.mason.yaml')   # FILE: the Dyehouse (Mason)
KILN_FILE = os.path.join(CASTLE, 'kiln_house', 'kiln_house.mason.yaml')   # FILE: the Kiln house (Mason)
APIARY_FILE = os.path.join(CASTLE, 'apiary', 'apiary.mason.yaml')         # FILE: the apiary (Mason, one plot)

# ---------------------------------------------------------------- grid
WARD = 'v10_ward'           # FILE: ward 1's ward file: plot size, curtain spec and variant, towers
PLOT = 16                   # USER: 16 x 16 plots
BORDER = 2                  # USER: 2-block plot border (4-wide lanes)
PLOTS = (3, 4)              # USER: 3 x 4 plots
CURTAIN_VARIANT = 'railed'  # FILE (USER, Dec 2026, ward 1's main design): ward 1's ring, as ward 2's:
                            # the railed curtain (deepslate rail, diorite corbels, walk at g + 7) and
                            # the railed corner towers; the blocks are the Mason file's
RING_FILE = os.path.join(HERE, 'ward_dye_curtain.mason.yaml')   # FILE: the ring's curtain, its four
                            # railed corner towers and the gate's passage in Mason
RING_AT = (-16, -16)        # FILE: that file's site corner in the ward's design frame
GATE_SIDE = 'right'         # USER: the gate in the x 48 side, not the front wall
GATE_Z = (30, 33)           # USER: centred on z 32, on the lane z 30..33 (COUNT: the passage's 4 columns)
GATE_FORM = 'wall gate'     # ESTIMATE: the mini gate's form B2 (a 4 x 4 arched passage, nothing built
#                             up): a gatehouse would stand 3 into the ward, onto the pens and the Dyehouse
SHARED_SIDE = 'left'        # USER: the x 0 side is shared with ward 1, to be taken down later: plain
WORLD_X0 = 2639             # USER (west of ward 1, sharing its west curtain at X 2638..2641; CODE: ward
#                             1's plots start at X 2640): world X = WORLD_X0 - design x (mirrored)
WORLD_Z0 = -224             # CODE (ward 1's plots run Z -224..-161, and this ward lines up with them):
#                             world Z = WORLD_Z0 + design z
WALL_CLEARANCE = 2          # ESTIMATE (USER rule): open blocks between a building and
#                             the curtain's inner face, the gate or a tower
DY = None                   # set in build(): world Y 93 -> design g (9)
COLOURS = ('white', 'light_gray', 'gray', 'black', 'brown', 'red', 'orange', 'yellow',
           'lime', 'green', 'cyan', 'light_blue', 'blue', 'purple', 'magenta', 'pink')   # USER: one order everywhere
GROUND = 93                 # USER (Järngård): the modules' walking level, world Y 93

# ---------------------------------------------------------------- front row j 0: the dye garden (PLAN)
GARDEN = (2, 45, 2, 13)     # PLAN: plots (0..2, 0) merged, usable x 2..45, z 2..13
STRIP_W, STRIP_L = 2, 8     # USER: 2 x 8 strips
STRIP_Z = (5, 12)           # ESTIMATE: z 5..12, as before (grass in front, the composters behind)
STRIP_PITCH = 3             # PLAN (v5): a strip and a 1-wide walk
SLOTS_X = tuple(range(3, 43, STRIP_PITCH))   # COUNT: 14 strips across the full width, x 3..43 (no
#                             gate path now): one per plant dye, then the spares
# USER: one strip for each dye a plant gives directly, in this order; beetroot for red (it is food too), no rose bush. Blue comes
# from cornflower (lapis as an alternative), black from squid; lime, cyan, purple and the grays are crafted.
DYE_PLANTS = (('Beetroot', 'red', 'beetroots'), ('Orange tulip', 'orange', 'orange_tulip'),
              ('Sunflower', 'yellow', 'sunflower'), ('Peony', 'pink', 'peony'),
              ('Lilac', 'magenta', 'lilac'), ('Blue orchid', 'light blue', 'blue_orchid'), ('Cornflower', 'blue', 'cornflower'),
              ('Lily of the valley', 'white', 'lily_of_the_valley'), ('Cactus', 'green', 'cactus'),
              ('Cocoa on jungle logs', 'brown', 'cocoa'))
SMALL_FLOWERS = ('orange_tulip', 'blue_orchid', 'cornflower', 'lily_of_the_valley')   # one block tall, on grass
# USER (Bedrock): bone meal on a small flower spreads copies onto empty grass round it, so these strips
# are planted as a checkerboard (half the cells open grass), and every strip is ringed by dirt path
# (the 1-wide walks between strips, plus a walk along each end) so no grass touches another strip's.
GARDEN_WALK_Z = (STRIP_Z[0] - 1, STRIP_Z[1] + 1)   # CODE: dirt-path walks along both ends of the strips
COMPOSTERS = (33, 43, 13)   # PLAN: composters on the garden's back edge, behind the spare strips
LIGHT_POSTS = ((14, 13), (24, 13))   # ESTIMATE: two lanterns on posts at the garden's back edge

# ---------------------------------------------------------------- sheep pens: the back two rows (USER, as built)
PEN_AREA = (2, 45, 34, 61)  # PLAN: the back two plot rows inside the curtain, x 2..45, z 34..61
PEN_X = (2, 45)             # USER: the end fences on x 2 and x 45, touching the side curtains' inner faces
FRONT_ROW = (36, 46)        # USER: the front row's fences z 36 (far) .. 46 (on the path)
WALK_Z = (47, 50)           # USER: the 4-wide path between the rows, wall to wall
BACK_ROW = (51, 61)         # USER: the back row's fences z 51 (on the path) .. 61, on the back curtain
GROUPS = ((2, 7, 12, 17, 22), (25, 30, 35, 40, 45))   # COUNT: the fences of the 2 groups of 4 pens a row
#                             (4 inside along x, PEN_PITCH 5), the cross path between them
PEN_PITCH = 5               # USER: 4 inside along the row
CROSS_X = (23, 24)          # USER: the 2-wide cross path through both rows
CROSS_Z = (34, 61)          # USER: from the lane (z 30..33) to the back curtain
PENS_PER_ROW = 8            # USER: 16 colours, two rows of 8
# The double gate is an airlock (USER): each pair of pens shares a lock-style entrance, so one
# gate can be closed before the next is opened and no sheep follows you out. One vestibule is shared
# by two neighbouring pens: on the divider fence between them, at the path, 1 wide x 2 deep inside
# (USER, as built), with ONE outer gate on the path fence and an inner gate into each of the two
# pens. The lock is a closed fence ring: its side fences run one past its inner end to meet the
# divider fence in a corner, so every fence and gate joins a neighbour (no diagonal gap a sheep could
# slip through). It costs each pen 3 cells (its inner gate and two fences beside it).
VESTIBULE = (1, 2)          # USER: inside, wide (along x) x deep (along z, into the row)
FENCE = 'spruce_fence'
FENCE_GATE = 'spruce_fence_gate'
PEN_SHEEP = 2               # ESTIMATE: sheep drawn per pen (USER: 2 to 8 per colour)

# ---------------------------------------------------------------- the middle row (PLAN v5, cleared)
KILN_AT = (4, 18)           # PLAN (v5): x 4..13, z 18..25 on plot (0, 1), 2 clear of the shared (east) curtain
YARD = (18, 29, 18, 29)     # PLAN (v5): plot (1, 1), over the Dyehouse's second vault: now the apiary's
APIARY_AT = (16, 16)        # USER: the apiary on plot (1, 1); its plot frame's corner (the chunk's) in the ward
APIARY_MIRROR = True        # ESTIMATE: the module mirrored left-right on the plot, its gate still north, so the
#                             yard vault's hatch (x 19, z 23..24) lands on the keeper's walk round the hives, not
#                             in a flower bed; with the ward's own east-west mirror into the world the apiary
#                             is built in game exactly as its module draws it
HATCH = 'spruce_trapdoor'   # FILE (dyehouse.mason.yaml): the yard vault's hatch
GROUND_BLOCKS = ('grass_block', 'gravel', 'dirt_path')   # CODE: the ground row (g-1) a plot module may relay
DYEHOUSE_AT = (34, 18)      # PLAN (v5): x 34..43, z 18..28 on plot (2, 1) (10 x 11, USER); its vaults fill (1, 1) + (2, 1);
#                             2 clear of the gate-side (west) curtain and of the gate (x 46, z 30..33)
MIDDLE_PLOTS = ((2, 13), (18, 29), (34, 45))   # COUNT: the three plots' x inside their lanes, z 18..29


def pen_geometry(towers=frozenset()):
    """Fences, airlock vestibules, gates and pens of the two rows (ward design x, z).

    `towers`: the corner towers' (x, z) cells at the walking level, which the back corner pens
    are cut round (the tower stands in for the fence there). Each pen: colour, rect (its fence
    rectangle before any cut), cells (the grass inside), gate (its inner gate), vestibule (index
    into vestibules), cut (cells lost to a tower). Each vestibule: cells, outer (the gate on
    the path fence), inner (the two inner gates), pens, row."""
    rows, vests, fences, gates = [], [], set(), set()
    colour = iter(COLOURS)
    for r, (near, far) in enumerate(((FRONT_ROW[1], FRONT_ROW[0]), (BACK_ROW[0], BACK_ROW[1]))):
        lo, hi = min(near, far), max(near, far)
        s = -1 if near > far else 1           # into the row from the path
        pens = []
        for g in GROUPS:
            ps = []
            for xa, xb in zip(g, g[1:]):
                cells = {(x, z) for x in range(xa + 1, xb) for z in range(lo + 1, hi)}
                ps.append(dict(colour=next(colour), rect=(xa, xb, lo, hi), cells=cells))
            for k in range(0, len(ps), 2):    # a vestibule on every 2nd divider of the group
                xf = g[k + 1]
                vc = [(xf, near + s * j) for j in range(1, VESTIBULE[1] + 1)]
                inner = [(xf - 1, near + s), (xf + 1, near + s)]
                side = [(xf + d, near + s * j) for j in range(2, VESTIBULE[1] + 2) for d in (-1, 1)]
                for p, cell in ((ps[k], inner[0]), (ps[k + 1], inner[1])):
                    p['cells'] -= set(inner) | set(side)
                    p['gate'] = cell
                    p['vestibule'] = len(vests)
                vests.append(dict(cells=vc, outer=(xf, near), inner=inner,
                                  pens=(ps[k]['colour'], ps[k + 1]['colour']), row=r))
            pens += ps
        for p in pens:
            p['cut'] = len(p['cells'] & towers)
            p['cells'] -= towers
        rows.append(dict(near=near, far=far, lo=lo, hi=hi, s=s, pens=pens))
    inside = set().union(*(p['cells'] for r in rows for p in r['pens']))
    open_ = inside | {c for v in vests for c in v['cells']}
    for (x, z) in open_:                      # the fence: every cell round the grass (8 ways)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = (x + dx, z + dz)
                if c not in open_:
                    fences.add(c)
    for v in vests:
        gates.add(v['outer'])
        gates.update(v['inner'])
    fences -= gates
    fences -= set(towers)
    for r in rows:
        for p in r['pens']:
            p['inside'] = (min(c[0] for c in p['cells']), max(c[0] for c in p['cells']),
                           min(c[1] for c in p['cells']), max(c[1] for c in p['cells']))
    return dict(walk=WALK_Z, rows=rows, vestibules=vests, fences=fences, gates=gates)


# ================================================================= the ward
def ward():
    """The dye ward as a castlekit Ward on ward 1's data: 3 x 4 plots from (0, 0), the curtain
    on all four sides with the gate's passage in its right side, and the four corner towers,
    all stamped from their Mason file (RING_FILE at RING_AT). No gatehouse and no seam towers:
    the gate is a wall gate, and a seam tower in the middle of a side would stand on the pens
    or the gate (ESTIMATE, see README)."""
    wd = Ward(WARD)
    w2 = copy.copy(wd)
    w2.data = copy.deepcopy(wd.data)
    ni, nj = PLOTS
    w2.origin = (0, 0)
    w2.n = (ni, nj)
    w2.grid_box = (0, PLOT * ni - 1, 0, PLOT * nj - 1)
    out = w2.data['curtain']['offset_out']
    gb = w2.grid_box
    w2.ring = (gb[0] - out, gb[1] + out, gb[2] - out, gb[3] + out)
    w2.data['grid']['plots'] = [ni, nj]
    w2.data['grid']['origin'] = [0, 0]
    keep = ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl')
    w2.data['curtain']['variant'] = CURTAIN_VARIANT
    w2.data['buildings'] = [dict(b) for b in wd.data['buildings'] if b['id'] in keep]   # railed, as ward 1's
    w2.placements = {p['id']: p for p in w2.data['buildings']}
    w2.__dict__.pop('_tower_boxes', None)
    w2.__dict__.pop('_ring_stamp', None)
    w2.ring_mason = lambda variant=None: RING_FILE      # the ring and its towers stamped from Mason
    w2.ring_at = RING_AT
    return w2


def gate_cells():
    """The design (x, z) columns of the gate's passage through the curtain, from the ring's
    Mason file (its passage, set where it was built)."""
    b = compile_file(RING_FILE)
    return sorted((x + RING_AT[0], z + RING_AT[1]) for x, z in b.passage.cells)


def plain_side(w, own, g):
    """The shared left curtain drawn plain (USER: to be taken down, so not dressed): between
    the corner towers, everything outside its field face (x -2) goes, the plinth, the buttresses,
    the corbelled parapet with its rail, posts and lanterns, and a plain parapet 2 high stands on
    the field face instead. The run between the towers is measured on the towers' bodies (at grade,
    from the field face in): their corbel rings and skirts stand 1 out over and beside the run's
    end columns, which are the curtain's and go plain too. Only the curtain's blocks are touched;
    the curtain's own cells in `own` are kept in step."""
    cur = own['curtain']
    tower = {p for k in ('corner_fl', 'corner_bl') for p in own[k]}
    towers = {(x, z) for (x, y, z) in tower if y == g and x >= -2}
    z0 = max(z for (x, z) in towers if z < 32) + 1
    z1 = min(z for (x, z) in towers if z > 32) - 1
    face = min(x for (x, y, z) in cur if z0 <= z <= z1 and y == g)   # the field face's x at grade
    face = max(face, -2)
    walk = max(y for (x, y, z) in cur if x == 0 and z == (z0 + z1) // 2)   # the walk's floor row
    gone = [p for p in cur if p[0] < face and z0 <= p[2] <= z1]
    for p in gone:
        w.blocks.pop(p, None)
        cur.discard(p)
    for z in range(z0, z1 + 1):
        for y in (walk + 1, walk + 2):
            if (face, y, z) in tower:
                continue
            w.put(face, y, z, 'stone_bricks')
            cur.add((face, y, z))
    return dict(z=(z0, z1), face=face, removed=len(gone))


def place(w, src, at, dy, keep=()):
    """Copy a module World into the ward World at (x0, z0), world Y -> design y by dy. Cells in
    `keep` (the curtain's and towers' own blocks) are never overwritten."""
    x0, z0 = at
    keep = set(keep)
    for (x, y, z), b in src.blocks.items():
        p = (x + x0, y + dy, z + z0)
        if p not in keep:
            w.blocks[p] = b


def apiary_module(g):
    """The apiary's Mason file -> its World on plot (1, 1) in the ward's frame (y 0 of the
    module at g), mirrored left-right on the plot when APIARY_MIRROR (facings with it)."""
    from blockrender.export import Placement
    b = compile_file(APIARY_FILE)
    x0, z0 = APIARY_AT
    if APIARY_MIRROR:
        return Placement(offset=(x0 + PLOT, g, z0), mirror_x=True).apply(b.world)
    return Placement(offset=(x0, g, z0)).apply(b.world)


def place_apiary(w, g, keep=()):
    """Stamp the apiary on plot (1, 1), over the yard vault. Above ground every block goes in;
    on the ground row (g-1) it only relays ground blocks (grass, gravel, path) and leaves the
    vault's hatch; nothing goes below g-1. Returns dict(world, skipped (cells not stamped),
    below (module cells under g-1, none expected))."""
    src = apiary_module(g)
    keep = set(keep)
    skipped, below = [], [p for p in src.blocks if p[1] < g - 1]
    for p, b in src.blocks.items():
        if p in keep or p[1] < g - 1:
            skipped.append(p)
            continue
        if p[1] == g - 1:
            old = w.blocks.get(p)
            if old is None or old.name not in GROUND_BLOCKS:
                skipped.append(p)
                continue
        w.blocks[p] = b
    return dict(world=src, skipped=skipped, below=below)


def ground(w, g, keep=()):
    """Grass over the merged areas (their inner lanes dropped) and the middle row's plots;
    never over the curtain's or a tower's own foundation (`keep`)."""
    keep = set(keep)

    def fill(x0, x1, z0, z1, name):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, g - 1, z) not in keep:
                    w.put(x, g - 1, z, name)
    gx0, gx1, gz0, gz1 = GARDEN
    fill(gx0, gx1, gz0, gz1, 'grass_block')
    a, b, c, d = PEN_AREA
    fill(a, b, c, d, 'grass_block')
    for x0, x1 in MIDDLE_PLOTS:
        fill(x0, x1, 18, 29, 'grass_block')


def garden(w, g, info):
    strips = []
    for k, x0 in enumerate(SLOTS_X):
        cells = [(x, z) for x in range(x0, x0 + STRIP_W) for z in range(STRIP_Z[0], STRIP_Z[1] + 1)]
        if k < len(DYE_PLANTS):
            name, colour, plant = DYE_PLANTS[k]
        else:
            name, colour, plant = 'Spare', None, None
        for x, z in cells:
            if plant == 'cactus':
                w.put(x, g - 1, z, 'sand')
                if (x + z) % 2 == 0:                               # cactus needs a free cell round it
                    w.put(x, g, z, 'cactus')
            elif plant == 'cocoa':
                w.put(x, g - 1, z, 'grass_block')
                if x == x0:                                        # a jungle log post, cocoa on its east face
                    if z % 2 == 1:
                        for y in (g, g + 1):
                            w.put(x, y, z, 'jungle_log')
                        w.put(x + 1, g + 1, z, 'cocoa', facing='-x')
            elif plant in ('sunflower', 'peony', 'lilac'):
                w.put(x, g - 1, z, 'grass_block')
                if plant == 'sunflower':
                    w.put(x, g, z, 'sunflower')
                else:
                    w.put(x, g, z, plant)
                    w.put(x, g + 1, z, plant, half='upper')
            elif plant in SMALL_FLOWERS:                           # small flowers on grass, a checkerboard
                w.put(x, g - 1, z, 'grass_block')
                if (x + z) % 2 == 0:
                    w.put(x, g, z, plant)
            elif plant == 'beetroots':                             # beetroot on hydrated farmland
                w.put(x, g - 1, z, 'farmland')
                w.put(x, g, z, 'beetroots')
            else:
                w.put(x, g - 1, z, 'farmland')
        strips.append(dict(name=name, colour=colour, x=(x0, x0 + STRIP_W - 1), z=STRIP_Z))
    for k, x0 in enumerate(SLOTS_X):                               # 1-wide walks between the strips
        xw = x0 + STRIP_W
        if xw < GARDEN[1] and k < len(SLOTS_X) - 1:
            w.fill(xw, g - 1, STRIP_Z[0], xw, g - 1, STRIP_Z[1], 'dirt_path')
    for z in GARDEN_WALK_Z:                                        # and along both ends: every strip ringed
        w.fill(GARDEN[0], g - 1, z, GARDEN[1], g - 1, z, 'dirt_path')
    for k, x0 in enumerate(SLOTS_X):                               # water for the farmland strips
        if k >= len(DYE_PLANTS) or DYE_PLANTS[k][2] == 'beetroots':
            w.put(x0, g - 1, (STRIP_Z[0] + STRIP_Z[1]) // 2, 'water')
            w.remove(x0, g, (STRIP_Z[0] + STRIP_Z[1]) // 2)
    cx0, cx1, cz = COMPOSTERS
    w.fill(cx0, g, cz, cx1, g, cz, 'composter')
    for x, z in LIGHT_POSTS:
        w.put(x, g, z, 'spruce_fence')
        w.put(x, g + 1, z, 'lantern')
    info['strips'] = strips


def tower_cells_at(own, g):
    """The corner towers' (x, z) footprint from the walking level up (their batter and their
    doorways included)."""
    return {(x, z) for k in ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl')
            for (x, y, z) in own.get(k, ()) if y >= g}


def pens(w, g, info, own):
    pg = pen_geometry(frozenset(tower_cells_at(own, g)))
    w.fill(PEN_X[0], g - 1, WALK_Z[0], PEN_X[1], g - 1, WALK_Z[1], 'dirt_path')    # the path between the rows
    w.fill(CROSS_X[0], g - 1, CROSS_Z[0], CROSS_X[1], g - 1, CROSS_Z[1], 'dirt_path')   # the cross path
    for (x, z) in pg['fences']:
        w.put(x, g, z, FENCE)
    for v in pg['vestibules']:
        x, z = v['outer']
        w.put(x, g, z, FENCE_GATE, facing='+z')            # on the path fence (runs along x)
        for (x, z) in v['inner']:
            w.put(x, g, z, FENCE_GATE, facing='+x')        # in a short fence along z
        for (x, z) in [v['outer']] + v['cells'] + v['inner']:
            w.put(x, g - 1, z, 'dirt_path')
    for r in pg['rows']:
        fz = r['far'] - r['s']                             # the row of grass along the far fence
        for p in r['pens']:
            ia, ib, ic, idd = p['inside']
            sheep = 'sheep' if p['colour'] == 'white' else f"{p['colour']}_sheep"
            mid = (ic + idd) // 2
            for k in range(PEN_SHEEP):
                w.put(ia + 1 + k, g, mid - 1 + 3 * k, sheep, facing='+x' if k else '-x')
            xs = sorted(x for (x, z) in p['cells'] if z == fz)
            p['cauldron'] = (xs[0] if p['rect'][0] > 20 or not p['cut'] else xs[-1], fz)
            w.put(p['cauldron'][0], g, fz, 'water_cauldron')    # a drink at the far fence
    for r in pg['rows']:                                   # lanterns on the path fence's plain posts
        for grp in GROUPS:
            for x in grp[::2]:
                w.put(x, g + 1, r['near'], 'lantern')
    info['pens'] = pg

    def grass(x, z):                          # a grass block with nothing on it but sheep
        top = w.blocks.get((x, g, z))
        return w.blocks[(x, g - 1, z)].name == 'grass_block' and (top is None or top.name.endswith('sheep'))
    info['pen_grass'] = {p['colour']: sum(grass(x, z) for (x, z) in p['cells'])
                         for r in pg['rows'] for p in r['pens']}


def build(modules=True):
    """The dye ward. Returns dict(world, wd, own, infos, dye, kiln, g, dy)."""
    wd = ward()
    w, own, infos, blds = wd.build(pads=True, curtain=True)
    g = wd.g
    dy = g - GROUND
    info = {}
    info['plain'] = plain_side(w, own, g)
    info['gate'] = gate_cells()
    keep = own_cells(own)
    ground(w, g, keep)
    garden(w, g, info)
    pens(w, g, info, own)
    res = dict(world=w, wd=wd, own=own, infos=infos, g=g, dy=dy, info=info)
    if modules:
        dw, dinfo = mason_module(DYEHOUSE_FILE)
        kw, kinfo = mason_module(KILN_FILE)
        place(w, dw, DYEHOUSE_AT, dy, keep)
        place(w, kw, KILN_AT, dy, keep)
        res.update(dye=(dw, dinfo), kiln=(kw, kinfo))
        res['apiary'] = place_apiary(w, g, keep)
    return res


def mason_module(path):
    """A vault house's Mason file -> (World in its module frame: x and z from the house's
    front-left corner, y world Y; dict(sealed=the sealed hall cells, module (x, z); size=the
    house's (wide, deep), from the file))."""
    b = compile_file(path)
    vh = b.vault_house
    cx, cz = vh['corner']
    w = World()
    for (x, y, z), blk in b.world.blocks.items():
        w.blocks[(x - cx, y + vh['level'], z - cz)] = blk
    return w, dict(sealed=vh['sealed'], size=(b.box.width, b.box.depth))


# ================================================================= clearance
RING_PARTS = ('curtain', 'corner_fl', 'corner_fr', 'corner_br', 'corner_bl')


def own_cells(own):
    """Every (x, y, z) block of the curtain (its gate's passage in it) and the towers."""
    return {p for k in RING_PARTS for p in own.get(k, ())}



def ring_cells(res, above=True):
    """Design (x, z) cells of the curtain and towers at or above the walking level
    (above=True) or anywhere (above=False, the foundations too)."""
    g = res['g']
    out = set()
    for k in RING_PARTS:
        for (x, y, z) in res['own'].get(k, ()):
            if y >= g or not above:
                out.add((x, z))
    return out


def tower_cells(res):
    g = res['g']
    return {(x, z) for k in ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl')
            for (x, y, z) in res['own'].get(k, ()) if y >= g}


def module_cells(src, at, y_min=None, y_max=None):
    x0, z0 = at
    return {(x + x0, z + z0) for (x, y, z) in src.blocks
            if (y_min is None or y >= y_min) and (y_max is None or y <= y_max)}


def gap(cells, obstacles):
    """Smallest number of open blocks between two cell sets along x or z (Chebyshev distance
    minus 1: two cells touching at a corner have a gap of 0)."""
    best = None
    for (x, z) in cells:
        for (a, b) in obstacles:
            d = max(abs(x - a), abs(z - b)) - 1
            if best is None or d < best:
                best = d
    return best


def clearances(res):
    """{name: dict(gap to the curtain, the gate and the towers above ground, footprint box, cellar
    box, clash: module blocks that would fall on a curtain or tower block, sealed: the hall rows
    under the curtain, under_ring: cellar cells under the curtain or a tower, foundation: the
    lowest curtain / tower row (relative to g), gate_gap: open blocks to the gate's passage)}
    for the Dyehouse and the Kiln house, and the pens (their gaps; the pens may touch the walls)."""
    wall = ring_cells(res)
    deep = ring_cells(res, above=False)
    g = res['g']
    own = own_cells(res['own'])
    gate = set(res['info']['gate'])
    out = {}
    for name, key, at in (('Dyehouse', 'dye', DYEHOUSE_AT), ('Kiln house', 'kiln', KILN_AT)):
        src, minfo = res[key]
        above = module_cells(src, at, y_min=GROUND)
        below = module_cells(src, at, y_max=GROUND - 2)
        xs, zs = [c[0] for c in above], [c[1] for c in above]
        bx = (min(c[0] for c in below), max(c[0] for c in below), min(c[1] for c in below), max(c[1] for c in below))
        dy = res['dy']
        clash = sorted(p for p in ((x + at[0], y + dy, z + at[1]) for (x, y, z) in src.blocks) if p in own)
        sealed = [(x + at[0], z + at[1]) for x, z in minfo['sealed']]
        out[name] = dict(gap=gap(above, wall), gate_gap=gap(above, gate), box=(min(xs), max(xs), min(zs), max(zs)),
                         cellar=bx, clash=clash, sealed=sealed, under_ring=sorted(below & deep),
                         foundation=min(y for (x, y, z) in own) - g)
    pg = res['info']['pens']
    pen = set(pg['fences']) | set(pg['gates'])
    towers = tower_cells(res)
    out['Sheep pens'] = dict(gap=gap(pen, wall - towers), gap_tower=gap(pen, towers), gate_gap=gap(pen, gate),
                             overlap=sorted(pen & wall),
                             box=(min(c[0] for c in pen), max(c[0] for c in pen),
                                  min(c[1] for c in pen), max(c[1] for c in pen)), cellar=None)
    return out
