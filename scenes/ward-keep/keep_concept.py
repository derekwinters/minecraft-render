"""Ward keep: a quick concept render of a 100-block keep tower on a 2 x 2 plot.

    python -m blockrender scenes/ward-keep/keep_concept.py

    out/ward_keep_iso.png     the keep on its 32 x 32 plot, from the front-left
    out/ward_keep_front.png   front elevation with a height ruler

Concept only: the outside massing and detailing, no interiors (each tier is a
hollow shell closed by a deck), no 3D exports.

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
SETBACK_EVERY = 25      # USER: "setbacks about every 25 blocks": tiers y 0..24, 25..49, 50..74
SETBACK_STEP = 2        # ESTIMATE: each setback steps in 2 blocks per side (24 -> 20 -> 16 -> 12)
TIERS = 3               # COUNT: three walled tiers below the spire (3 x 25 = 75 rows)
WALL_T = 3              # ESTIMATE: shell thickness (each tier is hollow, closed by its deck)
PILASTER_W = 3          # ESTIMATE: corner pilasters 3 wide on each face; panels between are
                        # recessed 1 block
QUOIN_ROWS = 3          # ESTIMATE: diorite quoins on the corner arris, every other 3 rows
BASE_COURSE = 2         # ESTIMATE: cobblestone base course rows at the foot of the base tier

# ---------------------------------------------------------------- openings
SLIT_COLS = (4, 8, 15, 19)      # ESTIMATE: base tier arrow slits, columns along each 24 face
SLIT_YS = (6, 12, 18)           # ESTIMATE: base tier slit bottoms (3 tall)
SLIT_H = 3                      # ESTIMATE
MID_WIN_COLS = (6, 13)          # ESTIMATE: middle tier windows, columns along each 20 face
MID_WIN_UP = (5, 14)            # ESTIMATE: middle tier window bottoms above the tier floor
MID_WIN_H = 3                   # ESTIMATE
TOP_WIN_COLS = ((5, 6), (9, 10))   # ESTIMATE: upper tier paired windows on each 16 face
TOP_WIN_UP = (6, 15)            # ESTIMATE
TOP_WIN_H = 4                   # ESTIMATE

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
SPIRE_DRUM = 11         # ESTIMATE: drum rows (y 75..85) with tall belfry openings
BELFRY_H = 6            # ESTIMATE: belfry opening rows (y 77..82), 2 wide on each face
SPIRE_TIP = 4           # COUNT: the pyramid ends on a 4 x 4 iron block layer (a beacon base)
BEACON = 2              # ESTIMATE: 2 x 2 beacons on the 4 x 4 iron layer (the shaft is even-width,
                        # so no single block sits on its centre line; each beacon has a full
                        # 3 x 3 iron base under it). USER: a beacon at the tip, not a battlement crown

# ---------------------------------------------------------------- derived heights
X0 = RING                                     # COUNT: footprint x, z 4..27
TOP_Y = TOTAL_HEIGHT - 1                      # COUNT: the beacon row (y 99; its top face at 100)
SPIRE_Y = TIERS * SETBACK_EVERY               # COUNT: 75, the spire's first row
IRON_Y = TOP_Y - 1                            # COUNT: 98
PYR_Y = SPIRE_Y + SPIRE_DRUM                  # COUNT: 86, the pyramid's first row (rows 86..97)
SPIRE_W = BASE - 2 * SPIRE_INSET              # COUNT: 12
PYR_RINGS = (SPIRE_W - SPIRE_TIP) // 2        # COUNT: 4 rings, 12, 10, 8, 6 wide
PYR_STEEP = (IRON_Y - PYR_Y) // PYR_RINGS     # COUNT: 3 rows per ring
assert PYR_STEEP * PYR_RINGS == IRON_Y - PYR_Y, 'spire rows must divide into whole rings'

ROLES = {'iron': 'iron_block', 'beacon': 'beacon',   # ESTIMATE: beacon roles added to the style
         'shadow': 'polished_blackstone'}   # render stand-in: the unlit inside behind each
                                            # opening (the shells are hollow, no interiors)

# ---------------------------------------------------------------- view
OUT = 'out'
LABEL_SIZE = 26         # ESTIMATE (view only)
SCALE_ISO = 20          # ESTIMATE (view only): px per block, iso (about 2400 px tall)
SCALE_FRONT = 21        # ESTIMATE (view only): px per block, front elevation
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


def tier(c, k):
    x0, x1, z0, z1, y0, y1 = tier_box(k)
    n = x1 - x0 + 1
    for y in range(y0, y1):                          # hollow shell, WALL_T thick
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if min(x - x0, x1 - x, z - z0, z1 - z) < WALL_T:
                    c.put(x, y, z, 'wall')
    c.fill(x0, y1, z0, x1, y1, z1, 'floor')          # deck: the next setback's walk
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
                    f.fill(x, y, WALL_T, x, y + SLIT_H - 1, WALL_T, 'shadow')
        elif k == 1:
            for x in MID_WIN_COLS:
                for up in MID_WIN_UP:
                    y = y0 + up
                    f.put(x, y - 1, 0, 'accent_a_slab', half='bottom')     # sill
                    f.put(x, y + MID_WIN_H, 0, 'accent_a_slab', half='top')   # hood
                    for yy in range(y, y + MID_WIN_H):
                        f.put(x, yy, 1, 'glass', axis='x')
                        f.remove(x, yy, 2)
                        f.put(x, yy, WALL_T, 'shadow')
        else:
            for pair in TOP_WIN_COLS:
                for up in TOP_WIN_UP:
                    y = y0 + up
                    for x in pair:
                        f.put(x, y - 1, 0, 'accent_a_slab', half='bottom')
                        f.put(x, y + TOP_WIN_H, 0, 'feature')             # chiseled head
                        for yy in range(y, y + TOP_WIN_H):
                            f.put(x, yy, 1, 'glass', axis='x')
                            f.remove(x, yy, 2)
                            f.put(x, yy, WALL_T, 'shadow')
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
            c.fill(xm, y, z + WALL_T, xm, y + SLIT_H - 1, z + WALL_T, 'shadow')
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


def spire(c):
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


def build():
    st, R = roles()
    w = World()
    c = Canvas(w, roles=R)
    ground(c)
    for k in range(TIERS):
        tier(c, k)
    gate = gatehouse(c) if GATEHOUSE else None
    sp = spire(c)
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
            f'top of the beacon {TOTAL_HEIGHT} above the ground. Concept: no interiors')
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
        L(f'Upper shaft {t2[1] - t2[0] + 1} x {t2[1] - t2[0] + 1}, y {t2[4]}..{t2[5]}: paired windows',
          (t2[0] + 5.5, t2[4] + 12, t2[2] + 1), 'left'),
        L(f'Setback 2, y={t2[4]}: walk, lantern pinnacles',
          (t1[0] + 0.5, t2[4] + 3, t1[2] + 0.5), 'left'),
        L('String course: diorite band, deepslate-brick edge',
          (t1[1] - 5.5, t1[5] - 0.5, t1[2]), 'right'),
        L(f'Middle shaft {t1[1] - t1[0] + 1} x {t1[1] - t1[0] + 1}, y {t1[4]}..{t1[5]}: windows',
          (t1[0] + 6.5, t1[4] + 7, t1[2] + 1), 'left'),
        L(f'Setback 1, y={t1[4]}: in {SETBACK_STEP} per side',
          (t0[0] + 0.5, t1[4] + 3, t0[2] + 0.5), 'left'),
        L('Corner pilasters, diorite quoins',
          (t0[0] + 0.5, 14, t0[2]), 'left'),
        tower_lab, gate_lab,
    ]
    slit_lab = f'Base {BASE} x {BASE}, y 0..{t0[5]}: arrow slits'
    iso_labels = common + [
        L(slit_lab, (X0, SLIT_YS[2] + 1.5, t0[3] - SLIT_COLS[0] + 0.5), 'left'),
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


if __name__ == '__main__':
    main()
