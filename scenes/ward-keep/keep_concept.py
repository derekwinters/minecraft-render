"""Ward keep: a quick concept render of a 100-block keep tower on a 2 x 2 plot.

    python -m blockrender scenes/ward-keep/keep_concept.py

    out/ward_keep_iso.png     the keep on its 32 x 32 plot, from the front-left
    out/ward_keep_front.png   front elevation with a height ruler
    out/ward_keep_section.png section through the middle: storeys and windows

Concept: the outside massing and detailing, and the interior floors (two
12-tall storeys per 24-tall tier, a 2-thick slab over 10 clear rows); no
furnishings or stairs yet, no 3D exports.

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
CASTLE = os.path.join(os.path.dirname(HERE), 'modular-castle')
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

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
WALL_T = 3              # ESTIMATE: shell thickness
PILASTER_W = 3          # ESTIMATE: corner pilasters 3 wide on each face; panels between are
                        # recessed 1 block
QUOIN_ROWS = 3          # ESTIMATE: diorite quoins on the corner arris, every other 3 rows
BASE_COURSE = 2         # ESTIMATE: cobblestone base course rows at the foot of the base tier

# ---------------------------------------------------------------- storeys and floors
STOREY_H = 12           # USER: floor to floor; two storeys per 24-tall tier
FLOOR_T = 2             # USER: each floor slab is 2 blocks thick
CLEAR_H = STOREY_H - FLOOR_T   # COUNT: 10 clear rows above each floor (USER: 10)
STOREYS_PER_TIER = SETBACK_EVERY // STOREY_H   # COUNT: 2
assert STOREYS_PER_TIER * STOREY_H == SETBACK_EVERY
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

# ---------------------------------------------------------------- derived heights
X0 = RING                                     # COUNT: footprint x, z 4..27
TOP_Y = TOTAL_HEIGHT - 1                      # COUNT: the beacon row (y 99; its top face at 100)
SPIRE_Y = TIERS * SETBACK_EVERY               # COUNT: 72, the spire's first row
IRON_Y = TOP_Y - 1                            # COUNT: 98
PYR_Y = SPIRE_Y + SPIRE_DRUM                  # COUNT: 86, the pyramid's first row (rows 86..97)
SPIRE_W = BASE - 2 * SPIRE_INSET              # COUNT: 12
PYR_RINGS = (SPIRE_W - SPIRE_TIP) // 2        # COUNT: 4 rings, 12, 10, 8, 6 wide
PYR_STEEP = (IRON_Y - PYR_Y) // PYR_RINGS     # COUNT: 3 rows per ring
assert PYR_STEEP * PYR_RINGS == IRON_Y - PYR_Y, 'spire rows must divide into whole rings'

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


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


def tier_box(k):
    """(x0, x1, z0, z1, y0, y1) of tier k (y1 its deck row)."""
    i = X0 + k * SETBACK_STEP
    return i, PLOT - 1 - i, i, PLOT - 1 - i, k * SETBACK_EVERY, (k + 1) * SETBACK_EVERY - 1


def ground(c):
    for x in range(-CONTEXT, PLOT + CONTEXT):
        for z in range(-CONTEXT, PLOT + CONTEXT):
            inside = 0 <= x < PLOT and 0 <= z < PLOT
            c.put(x, -1, z, 'pad' if inside else 'lane')
    gx = (PLOT - GATE_W) // 2
    for x in range(gx, gx + GATE_W):                 # path from the gate across the ring
        for z in range(-CONTEXT, X0):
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


def storey_floors(k):
    """Walking levels of the storeys of tier k (each with CLEAR_H rows above it)."""
    y0 = k * SETBACK_EVERY
    return [y0 + i * STOREY_H for i in range(STOREYS_PER_TIER)]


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


def tier(c, k, shadows):
    x0, x1, z0, z1, y0, y1 = tier_box(k)
    n = x1 - x0 + 1
    for y in range(y0, y1 + 1):                      # shell, WALL_T thick
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if min(x - x0, x1 - x, z - z0, z1 - z) < WALL_T:
                    c.put(x, y, z, 'wall')
    for fl in storey_floors(k):                      # slab over each storey (the top one is
        sy = fl + CLEAR_H                            # the setback deck)
        c.fill(x0, sy, z0, x1, sy + FLOOR_T - 1, z1, 'floor')
    for fl in storey_floors(k):                      # plank finish on each storey's floor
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
        if k in WIN_TIERS:
            for x in WIN_COLS[k]:
                for fl in storey_floors(k):
                    gothic_window(f, x, fl)
                    if shadows and face == '+z':
                        y = fl + WIN_SILL
                        f.fill(x, y, WALL_T, x + WIN_W - 1, y + WIN_H, WALL_T, 'shadow')
    if k > 0:                                        # the setback walk below this tier
        px0, px1, pz0, pz1, _, _ = tier_box(k - 1)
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


def spire(c, shadows=True):
    i = X0 + SPIRE_INSET
    x0, x1 = i, PLOT - 1 - i
    y0 = SPIRE_Y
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
    mid = (x1 - x0) // 2
    for face in ('-z', '+x', '+z', '-x'):             # belfry openings, 2 wide
        f = P.face_canvas(c, box, face, y0=0)
        for x in (mid, mid + 1):
            f.put(x, y0 + 1, 0, 'accent_a_slab', half='bottom')
            f.clear(x, y0 + 2, 0, x, y0 + 2 + BELFRY_H - 1, 1)
            if shadows:                               # the drum is hollow: see-through
                f.fill(x, y0 + 2, 2, x, y0 + 2 + BELFRY_H - 1, 2, 'shadow')
            f.put(x, y0 + 2 + BELFRY_H, 0, 'feature')
    # steep pyramid: rings SPIRE_W, SPIRE_W - 2, ... each PYR_STEEP rows
    a, b, y = x0, x1, PYR_Y
    for r in range(PYR_RINGS):
        for k in range(PYR_STEEP):
            last = k == PYR_STEEP - 1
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


def build(shadows=True):
    """The keep. shadows: a dark block just inside each back-face opening, so
    the exterior views do not see the background straight through the aligned
    front and back openings (a render stand-in; the section is built without)."""
    st, R = roles()
    w = World()
    c = Canvas(w, roles=R)
    ground(c)
    for k in range(TIERS):
        tier(c, k, shadows)
    gate = gatehouse(c) if GATEHOUSE else None
    sp = spire(c, shadows)
    parapet_ring(c, *tier_box(TIERS - 1)[:4], SPIRE_Y)    # walk round the spire drum
    # weather the keep's plain stone bricks (not the ground)
    tmp = World()
    for pos, b in w.items():
        if pos[1] >= 0:
            tmp.blocks[pos] = b
    st.weather(tmp)
    for pos, b in tmp.items():
        w.put(*pos, b.name, **b.props)
    return w, dict(gate=gate, spire=sp)


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = build()
    gx0, gx1, ax0, ax1 = info['gate']
    sx0, sx1, ta, tb, bo = info['spire']
    style = RenderStyle(label_size=LABEL_SIZE, label_gap=14, ao=0.30, glow=0.40)
    note = (f'{len(w)} blocks; plot {PLOT} x {PLOT} (2 x 2 plots), base {BASE} x {BASE} centred, '
            f'{RING}-block free ring; setbacks every {SETBACK_EVERY} (in {SETBACK_STEP} per side); '
            f'top of the beacon {TOTAL_HEIGHT} above the ground; storeys {STOREY_H} floor to floor '
            f'({FLOOR_T}-thick slabs, {CLEAR_H} clear). Concept: no furnishings')
    t0, t1, t2 = (tier_box(k) for k in range(3))
    mid = PLOT / 2
    bt = TOP_Y + 0.5
    gate_lab = L('Gatehouse (ASSUMPTION): portcullis in a diorite arch',
                 (mid, 2.5, X0 + PORTCULLIS_IN + 0.5), 'right')
    tower_lab = L('Gate towers flank the arch',
                  (gx0 + 1.5, GATE_TOWER_H - 3, X0), 'right')
    common = [
        L(f'Beacon: {BEACON} x {BEACON} beacons on {SPIRE_TIP} x {SPIRE_TIP} iron, top y={TOTAL_HEIGHT}', (bo + 1, TOP_Y + 1, bo + 1), 'right'),
        L(f'Spire: deepslate tiles, {SPIRE_W} wide, y {PYR_Y}..{IRON_Y - 1}',
          (mid, PYR_Y + 6, sx0 + 2), 'right'),
        L(f'Spire drum with belfry openings, y {SPIRE_Y}..{PYR_Y - 1}',
          (mid, SPIRE_Y + 3, sx0), 'right'),
        L(f'Setback 3, y={SPIRE_Y}: crenellated walk round the spire',
          (t2[0] + 3.5, SPIRE_Y + 1.5, t2[2]), 'left'),
        L(f'Upper shaft {t2[1] - t2[0] + 1} x {t2[1] - t2[0] + 1}, y {t2[4]}..{t2[5]}: 2 storeys, Gothic windows',
          (t2[0] + 5.5, t2[4] + 12, t2[2] + 1), 'left'),
        L(f'Setback 2, y={t2[4]}: walk, lantern pinnacles',
          (t1[0] + 0.5, t2[4] + 3, t1[2] + 0.5), 'left'),
        L('String course: diorite band, deepslate-brick edge',
          (t1[1] - 5.5, t1[5] - 0.5, t1[2]), 'right'),
        L(f'Middle shaft {t1[1] - t1[0] + 1} x {t1[1] - t1[0] + 1}, y {t1[4]}..{t1[5]}: 2 storeys, Gothic windows',
          (t1[0] + 6.5, t1[4] + 7, t1[2] + 1), 'left'),
        L(f'Setback 1, y={t1[4]}: in {SETBACK_STEP} per side',
          (t0[0] + 0.5, t1[4] + 3, t0[2] + 0.5), 'left'),
        L('Corner pilasters, diorite quoins',
          (t0[0] + 0.5, 14, t0[2]), 'left'),
        tower_lab, gate_lab,
    ]
    slit_lab = f'Base {BASE} x {BASE}, y 0..{t0[5]}: 2 storeys, arrow slits'
    iso_labels = common + [
        L(slit_lab, (X0, SLIT_YS[1] + 1.5, t0[3] - SLIT_COLS[0] + 0.5), 'left'),
        L(f'{RING}-block free ring inside the plot', (2, 0, 20), 'left'),
        L(f'Plot edge: {PLOT} x {PLOT} (2 x 2 plots), dashed', (0, 0, 6), 'left'),
        L('Outside the plot (gravel, context)', (PLOT + 1, 0, 4), 'right'),
    ]
    guides = []
    corners = [(0, 0, 0), (PLOT, 0, 0), (PLOT, 0, PLOT), (0, 0, PLOT)]
    for i in (3, 0):   # the two edges in front of the keep (guides draw over everything)
        guides.append((corners[i], corners[(i + 1) % 4], (40, 40, 40)))
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/ward_keep_iso.png',
           style=style, scale=SCALE_ISO, guides=guides,
           title=f'Ward keep: a {TOTAL_HEIGHT}-block keep tower on a 2 x 2 plot (concept)',
           note=note, labels=iso_labels)
    front_labels = common + [
        L(slit_lab, (X0 + SLIT_COLS[0] + 0.5, SLIT_YS[2] + 1.5, X0), 'left'),
        L(f'{RING}-block free ring (left)', (2, -0.5, 0), 'left'),
        L(f'{RING}-block free ring (right)', (PLOT - 2, -0.5, 0), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}/ward_keep_front.png', style=style, scale=SCALE_FRONT,
           ruler=True, grid=True, ruler_vtitle='height above ground',
           title='Ward keep: front elevation', note=note, labels=front_labels)
    section(style)


def section(style):
    """Front view of the back half (z >= SECTION_Z): the floors cut through,
    the back wall's Gothic windows seen from inside, storey levels labelled."""
    w, info = build(shadows=False)
    sx0, sx1, ta, tb, bo = info['spire']
    t0, t1, t2 = (tier_box(k) for k in range(3))
    zc = SECTION_Z
    labels = []
    for k, t in enumerate((t0, t1, t2)):
        for i, fl in enumerate(storey_floors(k)):
            n = k * STOREYS_PER_TIER + i + 1
            if fl == 0:
                txt = f'Storey 1: floor y=0 (slab below grade), {CLEAR_H} clear to y={CLEAR_H}'
            else:
                deck = ' (setback deck)' if i == 0 else ''
                txt = f'Storey {n}: floor y={fl}{deck}, slab y {fl - FLOOR_T}..{fl - 1}'
            labels.append(L(txt, (t[0] + WALL_T + 1.5, fl - 0.5, zc), 'left'))
    labels.append(L(f'Spire walk y={SPIRE_Y} on the upper shaft deck; hollow drum above',
                    (sx0 + 3.5, SPIRE_Y - 0.5, zc), 'left'))
    # one back-wall window of the middle shaft, storey 3 (floor y=24), seen from inside
    fl = storey_floors(1)[0]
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
        L(f'Same window from inside, upper shaft (floor y={storey_floors(2)[1]})',
          (t2[1] - WIN_COLS[2][0] - 0.5, storey_floors(2)[1] + WIN_SILL + 3, t2[3] - 1), 'right'),
        L(f'Arrow slits in the base still fit both storeys',
          (t0[1] - SLIT_COLS[0] + 0.5, SLIT_YS[1] + 1.5, t0[3] - 1), 'right'),
        L(f'Shell {WALL_T} thick, cut at z={zc}', (t0[0] + 1.5, 16, zc), 'left'),
    ]
    note = (f'Section: the back half of the keep (z >= {zc}) seen from the front. Storeys '
            f'{STOREY_H} floor to floor: {CLEAR_H} clear rows under a {FLOOR_T}-thick slab '
            f'(stone, spruce plank finish); the top slab of each tier is the setback deck')
    render(w, ortho('front'), f'{OUT}/ward_keep_section.png', style=style, scale=SCALE_FRONT,
           clip={'z': (zc, None)}, ruler=True, grid=True, ruler_vtitle='height above ground',
           title='Ward keep: section through the middle, storeys and windows',
           note=note, labels=labels)


if __name__ == '__main__':
    main()
