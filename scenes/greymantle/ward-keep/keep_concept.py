"""Ward keep: a quick concept render of a 100-block keep tower on a 2 x 2 plot.

    python -m blockrender scenes/greymantle/ward-keep/keep_concept.py

    out/ward_keep_iso.png          the keep on its 32 x 32 plot, from the front-left
    out/ward_keep_iso_rear.png     the keep from the back-right
    out/ward_keep_front.png        front elevation with a height ruler
    out/ward_keep_section.png      section through the middle: storeys and windows
    out/ward_keep_cutaway.png      the back half in 3D: storeys and windows from inside
    out/ward_keep_plan_ground.png  plan of the ground storey (through the gate passage)
    out/ward_keep_plan_middle.png  plan of the middle shaft (storey 3, through the windows)
    out/ward_keep_plan_upper.png   plan of the upper shaft (storey 5, through the windows)
    out/ward_keep_plan_roof.png    roof plan: the setback walks and the spire from above

The 3D files (Litematica, structure .nbt, viewer) come from keep_export.py.

The height plan (tier heights, spire drum, belfry, spire inset, which tiers
have windows, total height) is a Keep; build(kp=...) and views(kp, ...) take
one, so keep75_concept.py and keep75_two_tier_concept.py render the 75-block
variants from the same code. KEEP, the default, is the 100-block keep.

The outside massing and detailing, and the interior floors (two 12-tall
storeys per 24-tall tier, a 2-thick slab over 10 clear rows); no furnishings
or stairs yet.

Materials: the modular castle's ward stone style ('greymantle', light
colourway: stone bricks weathered with cracked and mossy ones, cobblestone
base, polished diorite accent, deepslate brick second accent, deepslate tile
roof), through castlekit's Style, Roles, Canvas and parts, as the ward stone
bridge does. Nothing in the castle folder changes.

Frame (the repo's): x left -> right across the front, y up, z into the build,
z = 0 the plot's front edge (negative z is outside the plot). The plot is
x, z 0..31; y = 0 is the ground walking level (ground blocks at y = -1), so a
block's y is also its height above the ground.

Every number is a named constant. Source tags:
    USER        stated by the user
    COUNT       derived from other constants
    ESTIMATE    a design proposal (change freely; the build re-derives from it)
    ASSUMPTION  a stand-in for an open user decision
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World, render, iso, ortho, L, Style as RenderStyle   # noqa: E402
from castlekit import Style, Canvas, parts as P                             # noqa: E402

# ---------------------------------------------------------------- plot and footprint
PLOT = 32               # USER: a 2 x 2 plot of 16 x 16 plots = 32 x 32 blocks (x, z 0..31)
BASE = 24               # USER: the keep's base footprint is 24 x 24, centred on the plot
RING = (PLOT - BASE) // 2   # COUNT: 4, the free ring round the base inside the plot (USER: 4)
CONTEXT = 2             # ESTIMATE (view only): gravel strip shown outside the plot edge

# ---------------------------------------------------------------- height and setbacks
TOTAL_HEIGHT = 100      # USER: ground to the top of the beacon, spire included
SETBACK_EVERY = 24      # USER: each tier is 24 tall (was 25): tiers y 0..23, 24..47, 48..71
SETBACK_STEP = 2        # USER (approved; was an estimate): each setback steps in 2 per side
                        # (24 -> 20 -> 16 -> 12)
TIERS = 3               # COUNT: three walled tiers below the spire (3 x 24 = 72 rows)
TIER_HEIGHTS = (SETBACK_EVERY,) * TIERS   # COUNT: (24, 24, 24)
WALL_T = 3              # ESTIMATE: shell thickness
PILASTER_W = 3          # ESTIMATE: corner pilasters 3 wide on each face; panels between are
                        # recessed 1 block
QUOIN_ROWS = 3          # ESTIMATE: diorite quoins on the corner arris, every other 3 rows
BASE_COURSE = 2         # ESTIMATE: cobblestone base course rows at the foot of the base tier

# ---------------------------------------------------------------- storeys and floors
STOREY_H = 12           # USER: floor to floor; two storeys per 24-tall tier
FLOOR_T = 2             # USER: each floor slab is 2 blocks thick
CLEAR_H = STOREY_H - FLOOR_T   # COUNT: 10 clear rows above each floor (USER: 10)
STOREYS_PER_TIER = SETBACK_EVERY // STOREY_H   # COUNT: 2 (Keep checks every tier holds
                                                # whole storeys)
# Layout (ESTIMATE): each storey is its 10 clear rows with its 2-thick slab ABOVE them,
# so the upper slab of every tier is the setback deck and the walks sit on storey floors.
# Floor levels (walking y): 0, 12, 24, 36, 48, 60, then 72 (the spire walk). The ground
# storey's slab is below grade (y -2..-1).

# ---------------------------------------------------------------- openings
SLIT_COLS = (4, 8, 15, 19)      # ESTIMATE: base tier arrow slits, columns along each 24 face
SLIT_YS = (6, 12, 18)           # ESTIMATE: base tier slit bottoms (3 tall). They still fit:
                                # 6..8 in storey 1, 12..14 and 18..20 in storey 2, clear of
                                # the slabs at 10..11 and 22..23, so the base keeps its slits
SLIT_H = 3                      # ESTIMATE
WIN_W = 2               # USER: Gothic windows 2 wide
WIN_H = 6               # USER: 6 tall (the straight-sided glass)
WIN_SILL = 2            # USER: glass starts 2 above the storey floor
WIN_REACH = 8           # USER ("about 8"): the head reaches 8 above the sill: the stair point
                        # (row 7 above the sill) and a chiseled keystone over it (row 8)
WIN_COLS = {1: (5, 13), 2: (4, 10)}   # ESTIMATE: left column of each window of the pair on
                        # each face of the middle (20) and upper (16) shafts, symmetric
WIN_TIERS = (1, 2)      # ESTIMATE: Gothic windows in the middle and upper shafts; the base
                        # keeps its slits (they fit)

# ---------------------------------------------------------------- gatehouse (ASSUMPTION)
GATEHOUSE = True        # ASSUMPTION: a fortified gatehouse with a portcullis on the front face;
                        # the user has not chosen between a plain door and a gatehouse. It stays
                        # inside the 24 x 24 footprint so the 4-block ring stays free.
GATEHOUSE_W = 12        # ESTIMATE: frontispiece width, centred (x 10..21)
GATE_TOWER_W = 3        # ESTIMATE: flanking towers at each end of the frontispiece
GATE_TOWER_H = 20       # ESTIMATE: flanking towers' rows (y 0..19), merlons above
GATE_WALL_H = 14        # ESTIMATE: gate wall rows between the towers (y 0..13), parapet above
GATE_W = 4              # ESTIMATE: gate opening (the castle gates' 4)
GATE_H = 4              # ESTIMATE: clear rows under the portcullis teeth (y 0..3)
PORTCULLIS_IN = 1       # ESTIMATE: portcullis plane 1 behind the front face
DOORS_IN = 3            # ESTIMATE: inner gate doors 3 behind the front face

# ---------------------------------------------------------------- spire and beacon
SPIRE_INSET = TIERS * SETBACK_STEP   # COUNT: 6, the spire drum is 12 x 12 (x 10..21)
SPIRE_DRUM = 14         # ESTIMATE: drum rows (y 72..85), stretched from 11 so the top stays at
                        # 100 with 24-tall tiers (the pyramid is unchanged)
BELFRY_H = 8            # ESTIMATE: belfry opening rows (y 74..81, was 6), 2 wide on each face,
                        # taller to suit the stretched drum
SPIRE_TIP = 4           # COUNT: the pyramid ends on a 4 x 4 iron block layer (a beacon base)
BEACON = 2              # ESTIMATE: 2 x 2 beacons on the 4 x 4 iron layer (the shaft is even-width,
                        # so no single block sits on its centre line; each beacon has a full
                        # 3 x 3 iron base under it). USER: a beacon at the tip, not a battlement crown

# ---------------------------------------------------------------- derived heights (the 100; a Keep derives its own)
X0 = RING                                     # COUNT: footprint x, z 4..27
TOP_Y = TOTAL_HEIGHT - 1                      # COUNT: the beacon row (y 99; its top face at 100)
SPIRE_Y = TIERS * SETBACK_EVERY               # COUNT: 72, the spire's first row
IRON_Y = TOP_Y - 1                            # COUNT: 98
PYR_Y = SPIRE_Y + SPIRE_DRUM                  # COUNT: 86, the pyramid's first row (rows 86..97)
SPIRE_W = BASE - 2 * SPIRE_INSET              # COUNT: 12
PYR_RINGS = (SPIRE_W - SPIRE_TIP) // 2        # COUNT: 4 rings, 12, 10, 8, 6 wide
PYR_STEEP = (IRON_Y - PYR_Y) // PYR_RINGS     # COUNT: 3 rows per ring
assert PYR_STEEP * PYR_RINGS == IRON_Y - PYR_Y, 'spire rows must divide into whole rings'


class Keep:
    """A keep's height plan: the tier heights (bottom up), the spire drum and
    belfry rows, the total height, the spire drum's inset from the base and
    the tiers with Gothic windows. Everything else derives (COUNT); the asserts
    check that every tier holds whole storeys, the spire rows divide into whole
    pyramid rings and the drum fits the top deck. KEEP (the 100) matches the
    module constants above: tiers y 0..23, 24..47, 48..71; spire 72, drum
    72..85, pyramid 86..97, iron 98, beacon 99."""

    def __init__(self, total_height, tier_heights, spire_drum, belfry_h,
                 spire_inset=None, win_tiers=WIN_TIERS, belfry_cols=None):
        self.total_height = total_height
        self.tier_heights = tuple(tier_heights)
        self.spire_drum = spire_drum
        self.belfry_h = belfry_h
        self.tiers = len(self.tier_heights)
        self.tier_y0 = [sum(self.tier_heights[:k]) for k in range(self.tiers)]
        for h in self.tier_heights:
            assert h % STOREY_H == 0, f'tier of {h} rows is not whole {STOREY_H}-tall storeys'
        self.storeys = sum(self.tier_heights) // STOREY_H
        self.spire_y = sum(self.tier_heights)                 # the spire's first row
        # the drum's inset from the base, per side: by default one SETBACK_STEP
        # past the top tier; a plan with fewer tiers can pass a deeper inset to
        # keep a narrower drum
        self.spire_inset = self.tiers * SETBACK_STEP if spire_inset is None else spire_inset
        self.win_tiers = tuple(win_tiers)                      # tiers with Gothic windows
        self.spire_w = BASE - 2 * self.spire_inset
        # belfry opening columns along each drum face (0 = the face's left
        # corner); by default one 2-wide opening on the centre line
        mid = (self.spire_w - 1) // 2
        self.belfry_cols = (mid, mid + 1) if belfry_cols is None else tuple(belfry_cols)
        assert all(2 <= x < self.spire_w - 2 for x in self.belfry_cols), \
            'belfry openings must clear the drum corners'
        self.top_y = total_height - 1                         # the beacon row
        self.iron_y = self.top_y - 1
        self.pyr_y = self.spire_y + spire_drum                # the pyramid's first row
        self.pyr_rings = (self.spire_w - SPIRE_TIP) // 2
        self.pyr_steep = (self.iron_y - self.pyr_y) // self.pyr_rings
        assert self.pyr_steep * self.pyr_rings == self.iron_y - self.pyr_y, \
            'spire rows must divide into whole rings'
        assert self.spire_y + 2 + belfry_h < self.pyr_y - 1, 'belfry must stay under the drum band'
        assert self.spire_inset >= self.tiers * SETBACK_STEP, 'the drum must fit the top deck'
        assert all(k < self.tiers for k in self.win_tiers)


KEEP = Keep(TOTAL_HEIGHT, TIER_HEIGHTS, SPIRE_DRUM, BELFRY_H)   # the 100-block keep
assert (KEEP.spire_y, KEEP.pyr_y, KEEP.iron_y, KEEP.top_y, KEEP.spire_w, KEEP.spire_inset) == \
    (SPIRE_Y, PYR_Y, IRON_Y, TOP_Y, SPIRE_W, SPIRE_INSET)

ROLES = {'iron': 'iron_block', 'beacon': 'beacon',   # ESTIMATE: beacon roles added to the style
         'storey_floor': 'spruce_planks',   # ESTIMATE: top row of the interior slabs
         'shadow': 'polished_blackstone'}   # render stand-in: just inside the back face's
                                            # openings and the hollow drum's belfry, so the
                                            # background does not show through (not in the section)

# ---------------------------------------------------------------- view
OUT = 'out'
LABEL_SIZE = 26         # ESTIMATE (view only)
SCALE_ISO = 20          # ESTIMATE (view only): px per block, iso (about 2400 px tall)
SCALE_FRONT = 21        # ESTIMATE (view only): px per block, front elevation and section
SECTION_Z = PLOT // 2   # ESTIMATE (view only): the section keeps z >= 16 (the back half)
ISO_YAW = 35            # ESTIMATE (view only): turned a little toward the front face
ISO_PITCH = 24          # ESTIMATE (view only): flatter than isometric so the tall shaft reads
SCALE_PLAN = 40         # ESTIMATE (view only): px per block, plans
PLAN_CUTS = (3, 5)      # ESTIMATE (view only): plan cut heights above the storey floor: the
                        # ground storey at y 3 (through the gate passage, under the arch), the
                        # shafts 5 above the floor (through the windows' glass)
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # ESTIMATE: compass with the export's
                        # placement (rotate 0): the gate faces north; no plot chosen yet


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


def tier_box(k, kp=KEEP):
    """(x0, x1, z0, z1, y0, y1) of tier k of keep kp (y1 its deck row)."""
    i = X0 + k * SETBACK_STEP
    y0 = kp.tier_y0[k]
    return i, PLOT - 1 - i, i, PLOT - 1 - i, y0, y0 + kp.tier_heights[k] - 1


def ground(c, context=True):
    """The plot's grass pad (y = -1) with the path to the gate; with context,
    also the gravel strip outside the plot edge (view only, not exported)."""
    m = CONTEXT if context else 0
    for x in range(-m, PLOT + m):
        for z in range(-m, PLOT + m):
            inside = 0 <= x < PLOT and 0 <= z < PLOT
            c.put(x, -1, z, 'pad' if inside else 'lane')
    gx = (PLOT - GATE_W) // 2
    for x in range(gx, gx + GATE_W):                 # path from the gate across the ring
        for z in range(-m, X0):
            c.put(x, -1, z, 'path')


def parapet_ring(c, x0, x1, z0, z1, y):
    """Crenellated parapet on the outer ring of a deck at walking level y:
    merlons on even distances from the nearest corner, diorite coping, and a
    corner pinnacle with a lantern."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            corner = x in (x0, x1) and z in (z0, z1)
            along = (x - x0) if z in (z0, z1) else (z - z0)
            n = (x1 - x0) if z in (z0, z1) else (z1 - z0)
            d = min(along, n - along)
            if corner:
                c.fill(x, y, z, x, y + 2, z, 'wall')
                c.put(x, y + 3, z, 'accent_a')
                c.put(x, y + 4, z, 'lantern')
            elif d % 2 == 0:
                c.fill(x, y, z, x, y + 1, z, 'wall')
                c.put(x, y + 2, z, 'accent_a_slab', half='bottom')
            else:
                c.put(x, y, z, 'wall')
                c.put(x, y + 1, z, 'accent_a_slab', half='bottom')


def storey_floors(k, kp=KEEP):
    """Walking levels of the storeys of tier k of keep kp (each with CLEAR_H rows above it)."""
    y0 = kp.tier_y0[k]
    return [y0 + i * STOREY_H for i in range(kp.tier_heights[k] // STOREY_H)]


def gothic_window(f, x, fl):
    """A Gothic window on face canvas f, left column x, storey floor at walking
    level fl: a diorite sill, WIN_W x WIN_H glass on the inner plane, an
    upside-down diorite stair point (half a block of glass at the apex) and a
    chiseled keystone, then bare wall up to the slab. The glass sits in the
    panel plane, so the reveal is on the inside."""
    y = fl + WIN_SILL                                 # first glass row
    head = y + WIN_H                                  # the stair point row
    assert y + WIN_REACH - 1 < fl + CLEAR_H, 'window head must stay under the slab'
    for i in range(WIN_W):
        xx = x + i
        f.put(xx, y - 1, 0, 'accent_a_slab', half='top')          # projecting sill
        f.put(xx, y - 1, 1, 'accent_a')                           # sill in the reveal
        for yy in range(y, head):
            f.put(xx, yy, 1, 'glass', axis='x')                   # glass in the panel plane
            f.remove(xx, yy, 2)                                   # 1-deep inner reveal
        f.put(xx, head, 2, 'glass', axis='x')                     # glass behind the point
        f.put(xx, head, 1, 'accent_a_stairs', half='top',
              facing='-x' if i == 0 else '+x')                    # the point
        for yy in range(head + 1, y + WIN_REACH):
            f.put(xx, yy, 1, 'feature')                           # keystone over the point


def tier(c, k, shadows, kp=KEEP):
    x0, x1, z0, z1, y0, y1 = tier_box(k, kp)
    n = x1 - x0 + 1
    for y in range(y0, y1 + 1):                      # shell, WALL_T thick
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if min(x - x0, x1 - x, z - z0, z1 - z) < WALL_T:
                    c.put(x, y, z, 'wall')
    for fl in storey_floors(k, kp):                  # slab over each storey (the top one is
        sy = fl + CLEAR_H                            # the setback deck)
        c.fill(x0, sy, z0, x1, sy + FLOOR_T - 1, z1, 'floor')
    for fl in storey_floors(k, kp):                  # plank finish on each storey's floor
        i = WALL_T
        c.fill(x0 + i, fl - 1, z0 + i, x1 - i, fl - 1, z1 - i, 'storey_floor')
        if fl == 0:                                  # ground storey slab below grade
            c.fill(x0 + i, -2, z0 + i, x1 - i, -2, z1 - i, 'floor')
    box = (x0, x1, z0, z1)
    rec_lo = y0 + (BASE_COURSE if k == 0 else 1)
    for face in ('-z', '+x', '+z', '-x'):
        f = P.face_canvas(c, box, face, y0=0)
        for x in range(n):
            if k == 0:
                for y in range(y0, y0 + BASE_COURSE):
                    f.put(x, y, 0, 'base')
            else:
                f.put(x, y0, 0, 'accent_b')          # dark plinth row on the walk
            f.put(x, y1 - 1, 0, 'accent_a')          # string course: diorite band
            f.put(x, y1, 0, 'accent_b')              # and a deepslate-brick deck edge
            if PILASTER_W <= x < n - PILASTER_W:     # recessed panel between pilasters
                f.clear(x, rec_lo, 0, x, y1 - 2, 0)
        for x in (0, n - 1):                         # quoins on the arris
            for y in range(rec_lo, y1 - 1):
                if ((y - rec_lo) // QUOIN_ROWS) % 2 == 0:
                    f.put(x, y, 0, 'accent_a')
        if k == 0:
            for x in SLIT_COLS:
                for y in SLIT_YS:
                    f.clear(x, y, 1, x, y + SLIT_H - 1, WALL_T - 1)
                    if shadows and face == '+z':
                        f.fill(x, y, WALL_T, x, y + SLIT_H - 1, WALL_T, 'shadow')
        if k in kp.win_tiers:
            for x in WIN_COLS[k]:
                for fl in storey_floors(k, kp):
                    gothic_window(f, x, fl)
                    if shadows and face == '+z':
                        y = fl + WIN_SILL
                        f.fill(x, y, WALL_T, x + WIN_W - 1, y + WIN_H, WALL_T, 'shadow')
    if k > 0:                                        # the setback walk below this tier
        px0, px1, pz0, pz1, _, _ = tier_box(k - 1, kp)
        parapet_ring(c, px0, px1, pz0, pz1, y0)
    return box


def gatehouse(c):
    """Frontispiece on the base tier's front face (z = X0): two flanking
    towers and a gate wall, flush with the pilasters (so proud of the
    recessed panel), a diorite arch, a portcullis and inner doors."""
    z = X0
    gx0 = (PLOT - GATEHOUSE_W) // 2
    gx1 = gx0 + GATEHOUSE_W - 1
    towers = (range(gx0, gx0 + GATE_TOWER_W), range(gx1 - GATE_TOWER_W + 1, gx1 + 1))
    for x in range(gx0, gx1 + 1):
        tw = any(x in t for t in towers)
        top = GATE_TOWER_H if tw else GATE_WALL_H
        for y in range(BASE_COURSE, top):
            c.put(x, y, z, 'wall')
        for y in range(BASE_COURSE):
            c.put(x, y, z, 'base')
        if tw:
            c.put(x, top - 1, z, 'accent_a')
            if x in (towers[0][0], towers[0][-1], towers[1][0], towers[1][-1]):
                c.put(x, top, z, 'wall')
                c.put(x, top + 1, z, 'accent_a_slab', half='bottom')
            else:
                c.put(x, top, z, 'accent_a_slab', half='bottom')
        else:
            c.put(x, top - 1, z, 'accent_b')
    inner = range(gx0 + GATE_TOWER_W, gx1 - GATE_TOWER_W + 1)
    for i, x in enumerate(inner):                     # gate wall parapet
        merlon = i % 2 == 0 or x == inner[-1]
        c.put(x, GATE_WALL_H, z, 'wall')
        if merlon:
            c.put(x, GATE_WALL_H + 1, z, 'wall')
            c.put(x, GATE_WALL_H + 2, z, 'accent_a_slab', half='bottom')
        else:
            c.put(x, GATE_WALL_H + 1, z, 'accent_a_slab', half='bottom')
    for t in towers:                                  # tower slits
        xm = t[1]
        for y in (6, 12):
            c.clear(xm, y, z, xm, y + SLIT_H - 1, z + WALL_T - 1)
    ax0 = (PLOT - GATE_W) // 2
    ax1 = ax0 + GATE_W - 1
    c.clear(ax0, 0, z, ax1, GATE_H, z + DOORS_IN)     # the passage
    for x in range(ax0, ax1 + 1):
        c.put(x, -1, z + 1, 'paving')
        c.put(x, -1, z + 2, 'paving')
    P.arch(c, ax0, ax1, 0, GATE_H + 1, z)             # diorite ring, keystones, springers, teeth
    for x in range(ax0, ax1 + 1):                     # the portcullis (iron bars)
        for y in range(0, GATE_H):
            c.put(x, y, z + PORTCULLIS_IN, 'bars', axis='x')
        c.put(x, GATE_H, z + PORTCULLIS_IN, 'bars', axis='x')
    for i, x in enumerate(range(ax0, ax1 + 1)):       # inner doors
        c.door(x, 0, z + DOORS_IN, facing='-z', hinge='left' if i % 2 == 0 else 'right')
    for x in (ax0 - 2, ax1 + 2):                      # torches beside the arch
        c.put(x, 3, z - 1, 'torch', wall='+z')
    return gx0, gx1, ax0, ax1


def spire(c, shadows=True, kp=KEEP):
    i = X0 + kp.spire_inset
    x0, x1 = i, PLOT - 1 - i
    y0 = kp.spire_y
    PYR_Y, IRON_Y, TOP_Y, BELFRY_H = kp.pyr_y, kp.iron_y, kp.top_y, kp.belfry_h   # noqa: N806
    for y in range(y0, PYR_Y):                        # drum
        for x in range(x0, x1 + 1):
            for z in range(x0, x1 + 1):
                if min(x - x0, x1 - x, z - x0, x1 - z) < 2:
                    edge = x in (x0, x1) and z in (x0, x1)
                    c.put(x, y, z, 'accent_b' if edge else 'wall')
    for x in range(x0, x1 + 1):
        for z in range(x0, x1 + 1):
            if x in (x0, x1) or z in (x0, x1):
                c.put(x, y0, z, 'accent_b')
                c.put(x, PYR_Y - 1, z, 'accent_a')
    box = (x0, x1, x0, x1)
    for face in ('-z', '+x', '+z', '-x'):             # belfry openings (kp.belfry_cols)
        f = P.face_canvas(c, box, face, y0=0)
        for x in kp.belfry_cols:
            f.put(x, y0 + 1, 0, 'accent_a_slab', half='bottom')
            f.clear(x, y0 + 2, 0, x, y0 + 2 + BELFRY_H - 1, 1)
            if shadows:                               # the drum is hollow: see-through
                f.fill(x, y0 + 2, 2, x, y0 + 2 + BELFRY_H - 1, 2, 'shadow')
            f.put(x, y0 + 2 + BELFRY_H, 0, 'feature')
    # steep pyramid: rings spire_w, spire_w - 2, ... each pyr_steep rows
    a, b, y = x0, x1, PYR_Y
    for r in range(kp.pyr_rings):
        for k in range(kp.pyr_steep):
            last = k == kp.pyr_steep - 1
            for x in range(a, b + 1):
                for z in range(a, b + 1):
                    edge = x in (a, b) or z in (a, b)
                    if edge and last:
                        fc = ('+z' if z == a else '-z' if z == b else '+x' if x == a else '-x')
                        c.put(x, y, z, 'roof_stairs', facing=fc)
                    else:
                        c.put(x, y, z, 'roof')
            y += 1
        a, b = a + 1, b - 1
    assert y == IRON_Y and b - a + 1 == SPIRE_TIP
    c.fill(a, IRON_Y, a, b, IRON_Y, b, 'iron')
    bo = a + (SPIRE_TIP - BEACON) // 2
    c.fill(bo, TOP_Y, bo, bo + BEACON - 1, TOP_Y, bo + BEACON - 1, 'beacon')
    return x0, x1, a, b, bo


def build(shadows=True, context=True, kp=KEEP):
    """The keep kp (default KEEP, the 100). shadows: a dark block just inside each back-face opening, so
    the exterior views do not see the background straight through the aligned
    front and back openings (a render stand-in; the section is built without).
    context: the gravel strip outside the plot edge (view only). The 3D export
    (keep_export.py) builds with neither."""
    st, R = roles()
    w = World()
    c = Canvas(w, roles=R)
    ground(c, context)
    for k in range(kp.tiers):
        tier(c, k, shadows, kp)
    gate = gatehouse(c) if GATEHOUSE else None
    sp = spire(c, shadows, kp)
    parapet_ring(c, *tier_box(kp.tiers - 1, kp)[:4], kp.spire_y)   # walk round the spire drum
    # weather the keep's plain stone bricks (not the ground)
    tmp = World()
    for pos, b in w.items():
        if pos[1] >= 0:
            tmp.blocks[pos] = b
    st.weather(tmp)
    for pos, b in tmp.items():
        w.put(*pos, b.name, **b.props)
    assert max(y for _, y, _ in w.blocks) + 1 == kp.total_height, 'beacon top must be the total height'
    return w, dict(gate=gate, spire=sp)


def storeys_txt(n):
    return f'{n} storeys' if n != 1 else '1 storey'


def plan_txt(kp):
    """The tier plan for notes: 'setbacks every 24 (in 2 per side)' or
    'tiers 24 / 12 / 12 tall, setbacks in 2 per side'."""
    hs = kp.tier_heights
    if len(set(hs)) == 1:
        return f'setbacks every {hs[0]} (in {SETBACK_STEP} per side)'
    return 'tiers ' + ' / '.join(str(h) for h in hs) + f' tall, setbacks in {SETBACK_STEP} per side'


def render_style():
    return RenderStyle(label_size=LABEL_SIZE, label_gap=14, ao=0.30, glow=0.40)


def plot_guides(dx=0):
    """Dashed plot edges in front of the keep (guides draw over everything);
    dx shifts them with a keep placed dx along x."""
    corners = [(dx, 0, 0), (dx + PLOT, 0, 0), (dx + PLOT, 0, PLOT), (dx, 0, PLOT)]
    return [(corners[i], corners[(i + 1) % 4], (40, 40, 40)) for i in (3, 0)]


def views(kp=KEEP, prefix='ward_keep', name='Ward keep'):
    """The three main views of a three-tier keep kp: out/<prefix>_iso.png,
    _front.png and _section.png. Returns (world, style, note) for main()."""
    assert kp.tiers == 3, 'the labels name three tiers'
    os.makedirs(OUT, exist_ok=True)
    w, info = build(kp=kp)
    gx0, gx1, ax0, ax1 = info['gate']
    sx0, sx1, ta, tb, bo = info['spire']
    style = render_style()
    note = (f'{len(w)} blocks; plot {PLOT} x {PLOT} (2 x 2 plots), base {BASE} x {BASE} centred, '
            f'{RING}-block free ring; {plan_txt(kp)}; '
            f'top of the beacon {kp.total_height} above the ground; storeys {STOREY_H} floor to floor '
            f'({FLOOR_T}-thick slabs, {CLEAR_H} clear). Concept: no furnishings')
    t0, t1, t2 = (tier_box(k, kp) for k in range(3))
    h1, h2 = kp.tier_heights[1], kp.tier_heights[2]
    mid = PLOT / 2
    gate_lab = L('Gatehouse (ASSUMPTION): portcullis in a diorite arch',
                 (mid, 2.5, X0 + PORTCULLIS_IN + 0.5), 'right')
    tower_lab = L('Gate towers flank the arch',
                  (gx0 + 1.5, GATE_TOWER_H - 3, X0), 'right')
    common = [
        L(f'Beacon: {BEACON} x {BEACON} beacons on {SPIRE_TIP} x {SPIRE_TIP} iron, top y={kp.total_height}',
          (bo + 1, kp.top_y + 1, bo + 1), 'right'),
        L(f'Spire: deepslate tiles, {kp.spire_w} wide, y {kp.pyr_y}..{kp.iron_y - 1}',
          (mid, kp.pyr_y + 6, sx0 + 2), 'right'),
        L(f'Spire drum with belfry openings, y {kp.spire_y}..{kp.pyr_y - 1}',
          (mid, kp.spire_y + 3, sx0), 'right'),
        L(f'Setback 3, y={kp.spire_y}: crenellated walk round the spire',
          (t2[0] + 3.5, kp.spire_y + 1.5, t2[2]), 'left'),
        L(f'Upper shaft {t2[1] - t2[0] + 1} x {t2[1] - t2[0] + 1}, y {t2[4]}..{t2[5]}: '
          f'{storeys_txt(h2 // STOREY_H)}, Gothic windows',
          (t2[0] + 5.5, t2[4] + h2 // 2, t2[2] + 1), 'left'),
        L(f'Setback 2, y={t2[4]}: walk, lantern pinnacles',
          (t1[0] + 0.5, t2[4] + 3, t1[2] + 0.5), 'left'),
        L('String course: diorite band, deepslate-brick edge',
          (t1[1] - 5.5, t1[5] - 0.5, t1[2]), 'right'),
        L(f'Middle shaft {t1[1] - t1[0] + 1} x {t1[1] - t1[0] + 1}, y {t1[4]}..{t1[5]}: '
          f'{storeys_txt(h1 // STOREY_H)}, Gothic windows',
          (t1[0] + 6.5, t1[4] + min(7, h1 // 2), t1[2] + 1), 'left'),
        L(f'Setback 1, y={t1[4]}: in {SETBACK_STEP} per side',
          (t0[0] + 0.5, t1[4] + 3, t0[2] + 0.5), 'left'),
        L('Corner pilasters, diorite quoins',
          (t0[0] + 0.5, 14, t0[2]), 'left'),
        tower_lab, gate_lab,
    ]
    slit_lab = (f'Base {BASE} x {BASE}, y 0..{t0[5]}: '
                f'{storeys_txt(kp.tier_heights[0] // STOREY_H)}, arrow slits')
    iso_labels = common + [
        L(slit_lab, (X0, SLIT_YS[1] + 1.5, t0[3] - SLIT_COLS[0] + 0.5), 'left'),
        L(f'{RING}-block free ring inside the plot', (2, 0, 20), 'left'),
        L(f'Plot edge: {PLOT} x {PLOT} (2 x 2 plots), dashed', (0, 0, 6), 'left'),
        L('Outside the plot (gravel, context)', (PLOT + 1, 0, 4), 'right'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/{prefix}_iso.png',
           style=style, scale=SCALE_ISO, guides=plot_guides(),
           title=f'{name}: a {kp.total_height}-block keep tower on a 2 x 2 plot (concept)',
           note=note, labels=iso_labels)
    front_labels = common + [
        L(slit_lab, (X0 + SLIT_COLS[0] + 0.5, SLIT_YS[2] + 1.5, X0), 'left'),
        L(f'{RING}-block free ring (left)', (2, -0.5, 0), 'left'),
        L(f'{RING}-block free ring (right)', (PLOT - 2, -0.5, 0), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}/{prefix}_front.png', style=style, scale=SCALE_FRONT,
           ruler=True, grid=True, ruler_vtitle='height above ground',
           title=f'{name}: front elevation', note=note, labels=front_labels)
    section(style, kp, prefix, name)
    return w, style, note


def main():
    """Every view of the 100-block keep."""
    w, style, note = views()
    rear(w, style, note)
    plans(style)
    cutaway(style)


def rear(w, style, note):
    """The keep from the back-right: the plain back face (no gate) and the
    right face, the same tiers, walks and windows as the front."""
    sx0, sx1, ta, tb, bo = build_info(w)
    t0, t1, t2 = (tier_box(k) for k in range(3))
    mid = PLOT / 2
    bz = lambda t: t[3] + 1                          # noqa: E731  outer plane of a back face
    labels = [
        L(f'Beacon: {BEACON} x {BEACON} beacons on {SPIRE_TIP} x {SPIRE_TIP} iron, top y={TOTAL_HEIGHT}',
          (bo + 1, TOP_Y + 1, bo + 1), 'left'),
        L(f'Spire pyramid, deepslate tiles, y {PYR_Y}..{IRON_Y - 1}', (mid, PYR_Y + 6.5, sx1 - 1), 'left'),
        L('Belfry openings on every face of the drum', (sx1 + 1, SPIRE_Y + 6, mid + 0.5), 'left'),
        L(f'Setback 3, y={SPIRE_Y}: walk round the spire', (t2[1] + 0.5, SPIRE_Y + 1.5, t2[3] + 0.5), 'right'),
        L('Upper shaft: Gothic windows on every face', (t2[1] + 1, storey_floors(2)[0] + WIN_SILL + 3, t2[3] - WIN_COLS[2][0] - 0.5), 'left'),
        L(f'Back face: the same pair of windows per storey', (t1[1] - WIN_COLS[1][0] - 0.5, storey_floors(1)[1] + WIN_SILL + 3, t1[3]), 'left'),
        L(f'Setback 1, y={t1[4]}: lantern pinnacle at each corner', (t0[1] + 0.5, t1[4] + 4.5, t0[3] + 0.5), 'right'),
        L('String course at each setback', (t0[0] + 5, t0[5] - 0.5, t0[3] + 1), 'right'),
        L('Back face: no gate, arrow slits on both storeys', (t0[1] - SLIT_COLS[0] + 0.5, SLIT_YS[1] + 1.5, t0[3] - 0.5), 'left'),
        L(f'Cobblestone base course, {BASE_COURSE} rows', (t0[0] + 6, 0.5, t0[3] + 1), 'right'),
        L(f'{RING}-block free ring inside the plot', (2, 0, PLOT - 2), 'right'),
        L(f'Plot edge: {PLOT} x {PLOT} (2 x 2 plots), dashed', (PLOT, 0, 10), 'left'),
    ]
    corners = [(0, 0, 0), (PLOT, 0, 0), (PLOT, 0, PLOT), (0, 0, PLOT)]
    guides = [(corners[i], corners[(i + 1) % 4], (40, 40, 40)) for i in (1, 2)]
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_keep_iso_rear.png',
           style=style, scale=SCALE_ISO, guides=guides,
           title='Ward keep: from the back-right', note=note, labels=labels)


def build_info(w):
    """The spire numbers main() and rear() label (x0, x1, tip a, tip b, beacon)."""
    i = X0 + SPIRE_INSET
    a = i + PYR_RINGS
    return i, PLOT - 1 - i, a, a + SPIRE_TIP - 1, a + (SPIRE_TIP - BEACON) // 2


def plans(style):
    """Plans (top views) cut above one storey of each tier, and the roof plan.
    Built without the shadow stand-ins (they would show as dark blocks)."""
    w, _ = build(shadows=False)
    t0, t1, t2 = (tier_box(k) for k in range(3))
    sx0, sx1, ta, tb, bo = build_info(w)
    gx0, gx1 = (PLOT - GATEHOUSE_W) // 2, (PLOT + GATEHOUSE_W) // 2 - 1
    mid = PLOT / 2
    kw = dict(style=style, scale=SCALE_PLAN, ruler=True, grid=True, compass=ROSE,
              ruler_vfmt=lambda z: f'z{z}')

    def inner(t, fl, cut):
        n = t[1] - t[0] + 1 - 2 * WALL_T
        return L(f'Storey floor y={fl}: {n} x {n} inside a {WALL_T}-thick shell; '
                 f'no stairs or furnishings yet', (mid, fl, mid), 'right')

    def win(t, k, cut, side):
        return L(f'Gothic window pair: glass {WIN_W} wide in the panel plane, 1-deep reveal inside',
                 (t[0] + WIN_COLS[k][0] + 1, cut, t[2] + 1.5), side)

    def walk(t, below, y, side):
        return L(f'Setback walk y={y} on the deck below, crenellated parapet',
                 (below[0] + 1.5, y, mid + 2.5), side)

    cut = PLAN_CUTS[0]
    pin = lambda t, y: L('Corner pinnacle with a lantern', (t[1] + 0.5, y, t[3] + 0.5), 'right')  # noqa: E731
    render(w, ortho('top'), f'{OUT}/ward_keep_plan_ground.png', clip={'y': (None, cut)},
           title=f'Ward keep: ground storey plan (floor y=0, cut at y={cut})',
           note=f'Storey 1 of the base tier ({BASE} x {BASE}); front (gate) at the bottom', labels=[
               inner(t0, 0, cut),
               L('Gate passage under a diorite arch; oak doors 3 in',
                 (mid + 1, cut, X0 + 2.5), 'left'),
               L(f'Gatehouse (ASSUMPTION): {GATEHOUSE_W}-wide frontispiece, flanking towers',
                 (gx0 + 1.5, cut, X0 + 0.5), 'left'),
               L(f'Gate towers: arrow slits from y 6 (above this cut)',
                 (gx1 - 1, cut, X0 + 0.5), 'right'),
               L('Portcullis (iron bars), 1 in from the face', (mid - 1.5, cut, X0 + PORTCULLIS_IN + 0.5), 'right'),
               L(f'Corner pilasters {PILASTER_W} wide; panels recessed 1',
                 (t0[0] + 1.5, cut, t0[3] - 0.5), 'left'),
               L(f'{RING}-block free ring (grass) inside the plot', (2, -1, mid), 'left'),
               L('Path from the gate across the ring', (mid + 1, -1, 1.5), 'right'),
           ], **kw)
    for k, t, below, name, side in ((1, t1, t0, 'middle', 'right'), (2, t2, t1, 'upper', 'right')):
        fl = storey_floors(k)[0]
        cut = fl + PLAN_CUTS[1]
        n = t[1] - t[0] + 1
        render(w, ortho('top'), f'{OUT}/ward_keep_plan_{name}.png', clip={'y': (None, cut)},
               title=f'Ward keep: {name} shaft plan (storey {2 * k + 1}, floor y={fl}, cut at y={cut})',
               note=f'The {name} shaft ({n} x {n}) over the walk on the tier below; front at the bottom',
               labels=[inner(t, fl, cut), win(t, k, cut, 'left'), walk(t, below, fl, 'left'),
                       pin(below, fl + 4),
                       L('Parapet: merlons with diorite slab coping',
                         (below[1] + 0.5, fl + 2, below[2] + 6.5), 'right')], **kw)
    render(w, ortho('top'), f'{OUT}/ward_keep_plan_roof.png',
           title='Ward keep: roof plan, the setbacks from above',
           note=f'Setbacks every {SETBACK_EVERY} rows, in {SETBACK_STEP} per side: '
                f'{BASE}, {BASE - 2 * SETBACK_STEP}, {BASE - 4 * SETBACK_STEP}, then the {SPIRE_W}-wide spire',
           labels=[
               L(f'Beacons ({BEACON} x {BEACON}) on the iron layer, y {TOP_Y}', (bo + 1, TOP_Y + 1, bo + 1), 'right'),
               L(f'Spire pyramid: rings {SPIRE_W}, {SPIRE_W - 2}, {SPIRE_W - 4}, {SPIRE_W - 2 * (PYR_RINGS - 1)} wide',
                 (sx0 + 0.5, PYR_Y, mid), 'left'),
               L(f'Walk y={SPIRE_Y} round the spire', (t2[0] + 1.5, SPIRE_Y, mid + 2.5), 'left'),
               L(f'Walk y={t2[4]} round the upper shaft', (t1[1] - 0.5, t2[4], mid - 2.5), 'right'),
               L(f'Walk y={t1[4]} round the middle shaft', (t0[0] + 1.5, t1[4], mid + 6.5), 'left'),
               L('Corner pinnacles with lanterns', (t0[1] + 0.5, t1[4] + 4, t0[3] + 0.5), 'right'),
           ], **kw)


def cutaway(style):
    """The back half (z >= SECTION_Z) in 3D from the front-left: storey floors,
    the windows' reveals and the hollow spire drum."""
    w, info = build(shadows=False)
    t0, t1, t2 = (tier_box(k) for k in range(3))
    sx0, sx1, ta, tb, bo = info['spire']
    zc = SECTION_Z
    fl3 = storey_floors(1)[0]
    labels = [
        L(f'Beacon, top y={TOTAL_HEIGHT}', (bo + 1, TOP_Y + 1, bo + 1.5), 'right'),
        L(f'Hollow spire drum, belfry openings (y {SPIRE_Y}..{PYR_Y - 1})', (sx0 + 2.5, SPIRE_Y + 6, zc), 'left'),
        L(f'Spire walk y={SPIRE_Y} on the upper shaft deck', (t2[0] + 0.5, SPIRE_Y, zc + 2), 'left'),
        L(f'Storeys {STOREY_H} floor to floor: {CLEAR_H} clear, {FLOOR_T}-thick slab',
          (t2[0] + WALL_T + 2, storey_floors(2)[1] - 0.5, zc), 'left'),
        L('Spruce plank floor over a stone slab', (t1[0] + WALL_T + 3, storey_floors(1)[1], zc + 3), 'left'),
        L('Gothic windows from inside: 1-deep reveal, stair point, keystone',
          (t1[1] - WIN_COLS[1][0] - 0.5, fl3 + WIN_SILL + 4, t1[3] - 1), 'right'),
        L('Windows in the left face, cut through', (t1[0] + 1, fl3 + WIN_SILL + 3, t1[3] - WIN_COLS[1][0] - 0.5), 'left'),
        L('Arrow slits in the base, both storeys', (t0[1] - SLIT_COLS[0] + 0.5, SLIT_YS[1] + 1.5, t0[3] - 2), 'right'),
        L(f'Ground storey: floor y=0, slab below grade', (t0[0] + WALL_T + 3, 0, zc + 3), 'left'),
        L(f'Shell {WALL_T} thick, cut at z={zc}', (t0[0] + 1.5, 6, zc), 'left'),
    ]
    note = (f'Cutaway: the back half of the keep (z >= {zc}) from the front-left. '
            f'Concept interior: floors only, no stairs or furnishings yet')
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_keep_cutaway.png',
           clip={'z': (zc, None)}, style=style, scale=SCALE_ISO,
           title='Ward keep: cutaway, storeys and windows from inside', note=note, labels=labels)


def section(style, kp=KEEP, prefix='ward_keep', name='Ward keep'):
    """Front view of the back half (z >= SECTION_Z) of a three-tier keep kp:
    the floors cut through, the back wall's Gothic windows seen from inside,
    storey levels labelled."""
    w, info = build(shadows=False, kp=kp)
    sx0, sx1, ta, tb, bo = info['spire']
    t0, t1, t2 = (tier_box(k, kp) for k in range(3))
    zc = SECTION_Z
    labels = []
    n = 0
    for k, t in enumerate((t0, t1, t2)):
        for i, fl in enumerate(storey_floors(k, kp)):
            n += 1
            if fl == 0:
                txt = f'Storey 1: floor y=0 (slab below grade), {CLEAR_H} clear to y={CLEAR_H}'
            else:
                deck = ' (setback deck)' if i == 0 else ''
                txt = f'Storey {n}: floor y={fl}{deck}, slab y {fl - FLOOR_T}..{fl - 1}'
            labels.append(L(txt, (t[0] + WALL_T + 1.5, fl - 0.5, zc), 'left'))
    assert n == kp.storeys
    labels.append(L(f'Spire walk y={kp.spire_y} on the upper shaft deck; hollow drum above',
                    (sx0 + 3.5, kp.spire_y - 0.5, zc), 'left'))
    # one back-wall window of the middle shaft, its first storey, seen from inside
    fl = storey_floors(1, kp)[0]
    up = storey_floors(2, kp)[-1]
    wx = t1[1] - WIN_COLS[1][0] - 0.5            # the '+z' face runs right to left
    wz = t1[3] - 1
    gy = fl + WIN_SILL
    labels += [
        L(f'Gothic window {WIN_W} x {WIN_H}: glass from {WIN_SILL} above the floor (y {gy})',
          (wx, gy + 1.5, wz), 'right'),
        L(f'Point: diorite stairs at y {gy + WIN_H} (glass behind), keystone y {gy + WIN_H + 1}; '
          f'head {WIN_REACH} above the sill',
          (wx, gy + WIN_H + 0.5, wz - 1), 'right'),
        L(f'Then the {FLOOR_T}-thick slab, y {fl + CLEAR_H}..{fl + STOREY_H - 1} (bare wall outside)',
          (wx + 2, fl + CLEAR_H + 0.5, wz - 1), 'right'),
        L(f'Same window from inside, upper shaft (floor y={up})',
          (t2[1] - WIN_COLS[2][0] - 0.5, up + WIN_SILL + 3, t2[3] - 1), 'right'),
        L(f'Arrow slits in the base still fit both storeys',
          (t0[1] - SLIT_COLS[0] + 0.5, SLIT_YS[1] + 1.5, t0[3] - 1), 'right'),
        L(f'Shell {WALL_T} thick, cut at z={zc}', (t0[0] + 1.5, 16, zc), 'left'),
    ]
    note = (f'Section: the back half of the keep (z >= {zc}) seen from the front. Storeys '
            f'{STOREY_H} floor to floor: {CLEAR_H} clear rows under a {FLOOR_T}-thick slab '
            f'(stone, spruce plank finish); the top slab of each tier is the setback deck')
    render(w, ortho('front'), f'{OUT}/{prefix}_section.png', style=style, scale=SCALE_FRONT,
           clip={'z': (zc, None)}, ruler=True, grid=True, ruler_vtitle='height above ground',
           title=f'{name}: section through the middle, storeys and windows',
           note=note, labels=labels)


if __name__ == '__main__':
    main()
