"""Modular castle: growing uphill (connections sheet v6, section 10).

    python -m blockrender scenes/modular-castle/uphill.py

Writes
    out/uphill_section.png  slice up the hill through 4 plots in a row (x = 8),
                            seen from the left (uphill = right), with a ruler
    out/uphill_iso.png      a strip 2 plots wide x 4 plots deep climbing the
                            hill, side curtain on the left, from the front-left
    out/uphill_plan.png     top view of the same strip: pad level per plot,
                            stairs and ramps

Layout (v8/v9, USER): plots 16 x 16 with a 2-block border (usable local
2..13), 4-thick curtain centred on the plot seam (parapet row, 2-wide walk
at g+6, inner railing), 4-wide lanes (2 + 2 borders), seam towers 4 wide.
Section 10 rules (pads in steps of 3, the level change on the seam inside the
lane, cut <= 4 / fill, bank buildings, cellars) are all PROPOSALS
(ESTIMATE). The hill profiles below are ESTIMATE (an example hill, not
measured), chosen to show every rule.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                              # noqa: E402
import vision_modules as VM                  # noqa: E402
from blockrender import World, render, iso, ortho, L   # noqa: E402

# ================================================================ layout (USER, v8/v9)
PLOT = 16                   # USER: plots 16 x 16
BORDER = 2                  # USER: 2-block border, usable local 2..13
U0, U1 = BORDER, PLOT - 1 - BORDER
RING_OUT = K.WALL_THICK // 2    # USER (v8): 4-thick curtain centred on the seam
STOREY = K.STOREY           # USER/agreed: 2-thick floors, storey pitch 6
WALK = K.WALL_WALK          # walk at g + 6

# ================================================================ section 10 rules (ESTIMATE)
PAD_STEP = 3                # pads are multiples of 3 above the first ward's pad
FIRST_PAD = 9               # first 64 x 64 ward pad (vision v9)
MAX_DIFF = 6                # neighbours differ by 0, 3 or 6
MAX_CUT = 4                 # cut at most 4 at a plot's high side
MAX_FILL = 4                # fill up to 4 at the low side, past that a plinth
STEEP = 8                   # a plot rising more than 8 across its 16 is steep
RAMP_PER = 2                # slab ramp: 1 up per 2 along (half a block per block)
SLOT = (7, 8)               # cellar reserved opening, local 7..8, 2 wide ...
SLOT_H = 3                  # ... 3 high

# ================================================================ materials
BODY = K.BODY
BASE = K.BASE
RAIL = K.RAIL
PATH = 'gravel'             # lanes
FILL = 'sand'               # made ground (fill under a pad), drawn pale yellow
GHOST = 'white_wool'        # the natural ground surface where it was cut away (a white line)
GHOST_WALL = 'purple_stained_glass'   # the old curtain's removed part, drawn as a ghost
CELLAR_WALL = 'deepslate_bricks'    # as underground.py: dark perimeter walls
CW_CURTAIN = K.PALETTES['light']
CW_TOWER = K.PALETTES['dark']
CW_HOUSE = K.PALETTES['light']

# ================================================================ section scene (ESTIMATE)
# One column of plots (x 0..15) going uphill in z: plot j covers z 16j .. 16j+15.
SEC_PADS = [9, 12, 18, 24]  # ESTIMATE: first ward 9, then steps 3, 6, 6
SEC_GROUND = [(-8, 8), (16, 10), (32, 20), (48, 22), (54, 22), (60, 28), (78, 31)]
                            # ESTIMATE: natural ground (z, walking level), linear between;
                            # 20 up over 64, plot 1 steep (rises 9), steep again at the top
SEC_Z = (-8, 76)            # section extent in z
SEC_X = 8                   # slice plane (local x 8: the doors and the cellar slot)
SEC_BASE = 6                # bottom of the earth shown
SEC_OLD_WALL_SEAM = 1       # the old back curtain stood on seam 1 (z 16) before the push
SEC_CELLAR_PLOT = 2         # full-plot cellar under plot 2 (pad 18; plot 1 is 6 lower)
SEC_BANK_PLOT = 1           # steep plot 1 (pad 12): bank tower house
SEC_BANK_Z = 4              # tower house local z 4..13 (back wall on the usable edge)
SEC_KITCHEN_PLOT = 0        # kitchen house on the first ward's plot
SEC_HATCH_Z = 36            # cellar stair from the plot's surface: lowest step z 36 ...
SEC_SCALE = 26

# ================================================================ iso / plan scene (ESTIMATE)
# A strip 2 plots wide (x 0..31) x 4 plots deep (z 0..63) climbing the hill,
# the side curtain on the left (centred on the seam x 0: x -2..1), the next
# column's border beyond the right lane (x 32..33, same pads).
ISO_PADS = [9, 12, 18, 21]  # ESTIMATE: per plot row; row 1 is steep (bank + terraces)
ISO_GROUND = [(-6, 8), (16, 10), (32, 20), (48, 22), (64, 25), (76, 27)]
                            # ESTIMATE: natural ground along z (both columns)
ISO_FIELD_DROP = 3          # ESTIMATE: outside the curtain the ground falls 1 per 3 to the left
ISO_X = (-6, 35)            # strip extent shown (x)
ISO_Z = (0, 63)             # ... (z): row 0 = the first ward's back row
ISO_BASE = 4
ISO_CENTRE_LANE = (14, 17)  # uphill lane between the columns: the main route (slab ramps)
ISO_RIGHT_LANE = (30, 33)   # uphill lane on the right: stairs only
ISO_BANK = (1, 1)           # bank short tower house (8 x 8, 3 storeys): plot (i, j)
ISO_BANK_SIZE = K.SHORT
ISO_BANK_LX = 2             # ... at local x 2..9 (its -x face on the centre lane)
ISO_BANK_LZ = 6             # ... local z 6..13
ISO_BANK_DOOR_Z = 12        # ... first-floor side door, 1 wide, at local z 12 (ramp at 18;
                            # the side windows take local z 8 and 11)
ISO_FARM = (0, 1)           # terraced farm on the other steep plot
ISO_FARM_STRIP = 3          # strips 3 deep ...
ISO_FARM_STEP = 1           # ... stepping 1 (sheet: 1 to 3)
ISO_KITCHEN = (0, 2)
ISO_FOUNTAIN = (1, 0)
ISO_TOWER_STOREYS = 3       # seam tower at the 6 step: from the lower g, deck lower g + 18
ISO_SEAM_PROJ = RING_OUT    # seam tower projects 2 past the field face (as vision.seam_tower)
ISO_CAMERA = dict(view='front-left', yaw=36, pitch=40)
ISO_SCALE = 20
PLAN_SCALE = 22
PLAN_COLOURS = {9: 'yellow_concrete', 12: 'lime_concrete', 18: 'light_blue_concrete',
                21: 'magenta_concrete'}


def interp(pts, z):
    for (za, ya), (zb, yb) in zip(pts, pts[1:]):
        if za <= z <= zb:
            return ya + (yb - ya) * (z - za) / (zb - za)
    return pts[0][1] if z < pts[0][0] else pts[-1][1]


def nat_level(pts, z):
    return int(round(interp(pts, z)))


def pick_pad(lo, hi, prev):
    """Section 10: the lowest multiple of 3 (above FIRST_PAD) that keeps the
    cut at the high side to MAX_CUT; capped at prev + MAX_DIFF."""
    p = FIRST_PAD
    while hi - p > MAX_CUT:
        p += PAD_STEP
    return min(p, prev + MAX_DIFF) if prev is not None else p


# ---------------------------------------------------------------- shared builders
def earth_column(w, x, z, nat, base):
    w.fill(x, base, z, x, nat - 2, z, 'dirt')
    w.put(x, nat - 1, z, 'grass_block')


def set_level(w, x, z, nat, level, top='grass_block', ghost=False):
    """Cut or fill the column (x, z) from its natural level to `level`.
    With ghost, the cut-away natural surface stays as a GHOST line; fill is FILL, the old grass stays
    buried under it (the natural ground line)."""
    if level < nat:
        w.clear(x, level, z, x, nat - 1, z)
        if ghost and nat - 1 > level:
            w.put(x, nat - 1, z, GHOST)
    elif level > nat:
        w.fill(x, nat, z, x, level - 1, z, FILL)
    w.put(x, level - 1, z, top)


def retaining_border(w, x, z, lo, hi, face):
    """Upper plot's border built up solid from the lower lane (lo) to the
    upper pad (hi): stone bricks, cobble foot on the face block."""
    w.fill(x, lo, z, x, hi - 1, z, BODY)
    if face:
        w.put(x, lo, z, BASE)


def ramp(w, xs, z0, dz, y0, rise):
    """Slab ramp along z from walking level y0 rising `rise` over
    RAMP_PER * rise blocks, first cell at z0, direction dz (+1/-1);
    solid cobble core under it."""
    n = RAMP_PER * rise
    for k in range(1, n + 1):
        z = z0 + dz * (k - 1)
        h2 = 2 * y0 + k                      # height in half blocks
        top_full = h2 // 2                   # walking level of the full part
        for x in xs:
            w.fill(x, y0 - 1, z, x, top_full - 1, z, BASE)
            w.clear(x, top_full, z, x, top_full + 4, z)
            if h2 % 2:
                w.put(x, top_full, z, K.TRIM_SLAB)
    return z0 + dz * (n - 1)


def stairs_z(w, xs, z0, dz, y0, rise, fill=BASE):
    """Stair flight along z: first step at z0, climbing toward dz, from
    walking level y0 up `rise`; solid core."""
    facing = '+z' if dz > 0 else '-z'
    for k in range(rise):
        z = z0 + dz * k
        y = y0 + k
        for x in xs:
            if y > y0:
                w.fill(x, y0 - 1, z, x, y - 1, z, fill)
            w.put(x, y, z, K.TRIM_STAIRS, facing=facing)
            w.clear(x, y + 1, z, x, y + 4, z)
    return z0 + dz * rise


def stairs_x(w, zs, x0, dx, y0, rise, fill=BASE):
    facing = '+x' if dx > 0 else '-x'
    for k in range(rise):
        x = x0 + dx * k
        y = y0 + k
        for z in zs:
            if y > y0:
                w.fill(x, y0 - 1, z, x, y - 1, z, fill)
            w.put(x, y, z, K.TRIM_STAIRS, facing=facing)
            w.clear(x, y + 1, z, x, y + 4, z)
    return x0 + dx * rise


def copy_kitchen(w, px0, pz0, g):
    src, info = VM.kitchen_house()
    for (x, y, z), b in src.items():
        if not (U0 <= x <= U1 and U0 <= z <= U1) and y < info['g'] + 4:
            continue                         # borders are lanes
        w.put(px0 + x, y - info['g'] + g, pz0 + z, b.name, **b.props)
    bx0, bx1, bz0, bz1 = info['box']
    return dict(box=(px0 + bx0, px0 + bx1, pz0 + bz0, pz0 + bz1), g=g,
                ridge=info['ridge'] - info['g'] + g,
                door=(px0 + info['door'][0], g + 1, pz0 + info['door'][2]))


def upper_door(w, x0, x1, z, y, facing):
    """2-wide door through a wall at walking level y (cleared 2 high),
    feature lintel."""
    for x in (x0, x1):
        w.clear(x, y, z, x, y + 1, z)
    w.door(x0, y, z, K.DOOR, facing=facing, hinge='left')
    w.door(x1, y, z, K.DOOR, facing=facing, hinge='right')
    w.put(x0, y + 2, z, K.FEATURE)
    w.put(x1, y + 2, z, K.FEATURE)


# ================================================================ 1. section
def sec_pad(j):
    return SEC_PADS[j] if 0 <= j < len(SEC_PADS) else None


def sec_level(z):
    """Pad level of the plot that z lies in (first ward in front of plot 0)."""
    j = z // PLOT
    if j < 0:
        return SEC_PADS[0]
    if j >= len(SEC_PADS):
        return None
    return SEC_PADS[j]


def build_section():
    w = World()
    xs = range(0, PLOT)
    nat = {z: nat_level(SEC_GROUND, z) for z in range(SEC_Z[0], SEC_Z[1] + 1)}
    info = {'nat': nat}
    # natural hill
    for z, n in nat.items():
        for x in xs:
            earth_column(w, x, z, n, SEC_BASE)
    # pads and lanes: every plot at its pad (cut drawn pale, fill in made ground)
    top_z = len(SEC_PADS) * PLOT - 1
    for z in range(SEC_Z[0], top_z + 1):
        lv = sec_level(z)
        lz = z % PLOT
        border = lz < BORDER or lz > PLOT - 1 - BORDER
        for x in xs:
            set_level(w, x, z, nat[z], lv, PATH if border else 'grass_block', ghost=True)
    # level changes on the seams: lower border = path at the lower pad, upper
    # border built up solid with its retaining face on the seam, railing on
    # the outer row and a 1-wide path on the inner row
    seams = {}
    for j in range(1, len(SEC_PADS)):
        lo, hi = SEC_PADS[j - 1], SEC_PADS[j]
        zs = j * PLOT
        seams[j] = (lo, hi, zs)
        if j == SEC_CELLAR_PLOT:
            continue                      # the cellar's perimeter wall does it
        for x in xs:
            for z in (zs, zs + 1):
                w.clear(x, lo, z, x, max(nat[z], hi) - 1, z)
                if nat[z] > hi:
                    w.put(x, nat[z] - 1, z, GHOST)
                retaining_border(w, x, z, lo, hi, face=(z == zs))
                if z == zs + 1:
                    w.put(x, hi - 1, z, PATH)
            w.put(x, hi, zs, RAIL)
    info['seams'] = seams

    # ---- the old back curtain of the first ward (walk 9 + 6 = 15), on seam 1,
    # taken down: lower plot's half removed (path at 9), upper half cut to the
    # upper pad 12 = the retaining wall, railing added
    zs = SEC_OLD_WALL_SEAM * PLOT
    old_g = SEC_PADS[0]
    old_walk = old_g + WALK
    for x in xs:
        # rows: d0 parapet z zs+1 (field face, +z), d1..2 walk zs, zs-1, d3 railing zs-2
        for z in range(zs - RING_OUT, zs + RING_OUT):
            w.clear(x, SEC_PADS[1], z, x, old_walk + 2, z)
        for z in (zs - 2, zs - 1):        # removed: drawn pale
            w.fill(x, old_g, z, x, old_walk - 1, z, GHOST_WALL)
        w.fill(x, SEC_PADS[1], zs, x, old_walk - 1, zs + 1, GHOST_WALL)
        w.put(x, old_walk, zs - 2, GHOST_WALL)                # old railing
        w.put(x, old_walk, zs + 1, GHOST_WALL)                # old parapet
        if x % 2 == 0:
            w.put(x, old_walk + 1, zs + 1, GHOST_WALL)        # old merlon
        w.put(x, old_g - 1, zs - 2, PATH)
        w.put(x, old_g - 1, zs - 1, PATH)
        w.put(x, SEC_PADS[1], zs, RAIL)                   # new railing on the kept half
    info['old_wall'] = (zs, old_g, old_walk)

    # ---- plot 0: kitchen house on the first ward's pad
    info['kitchen'] = copy_kitchen(w, 0, SEC_KITCHEN_PLOT * PLOT, SEC_PADS[SEC_KITCHEN_PLOT])

    # ---- plot 2: full-plot cellar, levels from its own pad (g - 6); its
    # perimeter wall on the seam is the retaining face toward plot 1
    pj = SEC_CELLAR_PLOT
    g2 = SEC_PADS[pj]
    lo = SEC_PADS[pj - 1]
    cz0, cz1 = pj * PLOT, pj * PLOT + PLOT - 1
    lvl = g2 - STOREY                     # level -1 walks at g - 6
    bottom = lvl - K.SLAB
    for x in xs:
        for z in range(cz0, cz1 + 1):
            w.clear(x, bottom, z, x, g2 - 1, z)
        # perimeter wall in local 0 and 15 (x 0 and 15 too; only z shows here)
        for z in (cz0, cz1):
            w.fill(x, bottom, z, x, g2 - 1, z, CELLAR_WALL)
        w.fill(x, bottom, cz0 + 1, x, lvl - 1, cz1 - 1, K.FLOOR_MAT)     # floor slab
        w.fill(x, g2 - K.SLAB, cz0 + 1, x, g2 - 1, cz1 - 1, K.FLOOR_MAT)  # ceiling = ground slab
        top = 'grass_block'
        for z in range(cz0 + 1, cz1):
            lz = z - cz0
            w.put(x, g2 - 1, z, PATH if lz <= 1 or lz >= PLOT - 2 else top)
        w.put(x, g2, cz0, RAIL)           # railing on the upper border's outer row
    for x in (0, PLOT - 1):
        for z in range(cz0, cz1 + 1):
            w.fill(x, bottom, z, x, g2 - 1, z, CELLAR_WALL)
    # opening local 7..8 -> door straight out to the lower lane (floor = lane)
    assert lvl == lo, 'cellar door needs the lower neighbour exactly 6 lower'
    for x in SLOT:
        w.clear(x, lvl, cz0, x, lvl + SLOT_H - 1, cz0)
    w.door(SLOT[0], lvl, cz0, K.DOOR, facing='-z', hinge='left')
    w.door(SLOT[1], lvl, cz0, K.DOOR, facing='-z', hinge='right')
    for x in SLOT:
        w.put(x, lvl + 2, cz0, K.BARS)
        w.put(x, lvl + SLOT_H, cz0, K.FEATURE)
    for x in (SLOT[0] - 1, SLOT[1] + 1):
        w.fill(x, lvl, cz0, x, lvl + SLOT_H, cz0, K.FEATURE)
    w.put(SLOT[0], lvl + 2, cz1 - 1, 'lantern')
    # cellar stair up into the plot (inside the plot, 2 wide at x 7..8)
    hz = SEC_HATCH_Z
    for k in range(STOREY):
        for x in SLOT:
            z = hz + k
            y = lvl + k
            if k:
                w.fill(x, lvl, z, x, y - 1, z, BASE)
            w.put(x, y, z, K.TRIM_STAIRS, facing='+z')
            w.clear(x, y + 1, z, x, min(y + 3, g2 - 1), z)
    for x in (SLOT[0] - 1, SLOT[1] + 1):
        for z in range(hz + 1, hz + STOREY):
            w.put(x, g2, z, RAIL)
    for x in SLOT:
        w.put(x, g2, hz + 1, RAIL)
    info['cellar'] = dict(z=(cz0, cz1), lvl=lvl, bottom=bottom, g=g2)

    # ---- plot 1: steep (natural ground rises 9 across it) -> bank building:
    # tall tower house, ground door at g to the lower lane, first-floor door at
    # g + 6 onto the upper lane (plot 2's border path) by a 2-long bridge over
    # the lower path
    pj = SEC_BANK_PLOT
    g1 = SEC_PADS[pj]
    tz0 = pj * PLOT + SEC_BANK_Z
    th = K.tower_house(w, 0, tz0 - K.TOWER_OFF[1], g1, CW_HOUSE, K.TALL)
    bx0, bx1, bz0, bz1 = th['box']
    xm = (bx0 + bx1) // 2
    f1 = g1 + STOREY
    upper_door(w, xm, xm + 1, bz1, f1, '+z')
    for z in range(bz1 + 1, (pj + 1) * PLOT + 1):          # bridge deck over the lower path
        for x in range(xm - 1, xm + 3):
            w.put(x, f1 - 1, z, BODY)
        for x in (xm - 1, xm + 2):
            w.put(x, f1, z, RAIL)
    for x in (xm, xm + 1):
        w.remove(x, f1, (pj + 1) * PLOT)                   # gap in the railing
        w.put(x, f1 - 1, (pj + 1) * PLOT, PATH)
    info['bank'] = dict(th, f1=f1, bridge=(bz1 + 1, (pj + 1) * PLOT))

    # ---- the curtain at the top, centred on the seam after the last plot:
    # g = the last plot's pad, walk = pad + 6. Uphill: the ground outside is
    # higher than the pad, so it stands in a cut.
    gt = SEC_PADS[-1]
    zt = len(SEC_PADS) * PLOT                # seam z 64: curtain z 62..65
    ground = {(x, z): w_top(w, x, z) for x in xs for z in range(zt - 3, zt + 3)}
    cur = K.curtain(w, 0, zt + RING_OUT - PLOT, gt, CW_CURTAIN, 'back', 0, PLOT - 1,
                    ground=ground)
    info['curtain'] = dict(cur, g=gt, z=(zt - RING_OUT, zt + RING_OUT - 1))
    K.weather(w)
    return w, info


def w_top(w, x, z):
    """Walking level on top of the highest block in the column."""
    ys = [y for y in range(0, 60) if w.get(x, y, z) is not None and w.get(x, y, z).name != GHOST]
    return max(ys) + 1


def section_labels(info):
    x = SEC_X
    nat = info['nat']
    P = SEC_PADS
    k = info['kitchen']
    zo, og, ow = info['old_wall']
    c = info['cellar']
    b = info['bank']
    cu = info['curtain']
    s2 = info['seams'][2]
    s3 = info['seams'][3]
    s1 = info['seams'][1]
    zt = cu['z'][0]
    lab = [
        L(f'First ward: one pad {P[0]} (kitchen house)', (x, P[0] + 3, 5), 'left'),
        L(f'Old back curtain, walk {ow} (ghost): taken down after the push',
          (x, ow, zo + 1), 'left'),
        L(f'Its lower half removed: 2-wide path at {P[0]}', (x, P[0] + 2, zo - 1.5), 'left'),
        L(f'Upper half kept to pad {P[1]} = retaining wall, railing added (step '
          f'{s1[1] - s1[0]})', (x, P[1] - 1.5, zo), 'left'),
        L(f'Steep plot (ground rises {nat[2 * PLOT - 1] - nat[PLOT]} across it), pad {P[1]}: '
          f'bank building', (x, b['top'] - 6, b['box'][2]), 'left'),
        L(f'Ground door at g {P[1]} onto the lower lane', (x, P[1] + 1, b['box'][2]), 'left'),
        L(f'Fill {P[1] - nat[PLOT + 2]} at the low side (made ground)',
          (x, nat[PLOT + 2] + 0.5, PLOT + 2.5), 'left'),
        L('Natural ground line: grass, white where cut away; sand = fill',
          (x, nat[40] - 0.5, 40.5), 'right'),
        L(f'Lower plot\'s border: 2-wide path at {s2[0]}', (x, s2[0] + 0.5, s2[2] - 1),
          'left'),
        L(f'First-floor door at g+6 = {b["f1"]}, bridge to the upper lane',
          (x, b['f1'] + 1, b['box'][3] + 1.5), 'left'),
        L(f'Cellar slot local 7..8 = door to the lower lane (floor {c["lvl"]} = lane '
          f'{s2[0]}: 6 lower)', (x, c['lvl'] + 1, c['z'][0] + 0.5), 'right'),
        L(f'Cellar perimeter wall = retaining face on the seam, {s2[1] - s2[0]} high',
          (x, s2[1] - 1.5, c['z'][0] + 0.5), 'right'),
        L(f'Full-plot cellar under pad {c["g"]}: level -1 at {c["g"]}-6 = {c["lvl"]}',
          (x, c['lvl'] + 2, c['z'][0] + 12), 'right'),
        L('Cellar stair inside its own plot', (x, c['lvl'] + 3, SEC_HATCH_Z + 3), 'right'),
        L(f'Pad {P[2]}: lowest multiple of 3 with cut <= {MAX_CUT} '
          f'(cut {nat[3 * PLOT - 1] - P[2]} at the high side)',
          (x, P[2] + 1.5, 3 * PLOT - 4), 'right'),
        L(f'Upper border built up solid {s3[1] - s3[0]}: stone-brick face, cobble foot',
          (x, s3[0] + 2, s3[2]), 'right'),
        L(f'Railing + 1-wide path at {s3[1]}', (x, s3[1] + 0.5, s3[2] + 1.5), 'right'),
        L(f'Pad {P[3]}: fill {P[3] - nat[3 * PLOT + 2]} at the low side',
          (x, nat[3 * PLOT + 2] + 0.5, 3 * PLOT + 2.5), 'right'),
        L(f'Pad {P[3]}: cut {nat[zt - 1] - P[3]} at the high side',
          (x, P[3] + 1.5, zt - 1.5), 'right'),
        L(f'Curtain at the top: g {cu["g"]}, walk {cu["walk"]} = pad + 6',
          (x, cu['walk'] + 1, zt + 2), 'right'),
        L('Uphill: ground outside higher than the pad (curtain in a cut)',
          (x, nat[zt + 6] - 1, zt + 6.5), 'right'),
    ]
    return lab


def render_section():
    w, info = build_section()
    sl = w.clipped(x=(SEC_X, SEC_X))
    render(sl, ortho('right'), 'out/uphill_section.png',
           title='Growing uphill: section up the hill through 4 plots (pads 9, 12, 18, 24)',
           note='Slice at plot-local x 8 (through the doors and the cellar slot), seen from '
                'the right side; uphill to the right. Ruler: absolute block rows.\n'
                'Neighbouring pads differ by 0, 3 or 6; every level change sits on the seam, '
                'in the lane. Example hill and all numbers: proposal (sheet v6, section 10).',
           labels=section_labels(info), scale=SEC_SCALE, ruler=True, grid=True)
    return w, info


# ================================================================ 2. iso strip
def iso_nat(x, z):
    n = nat_level(ISO_GROUND, z)
    if x < -RING_OUT:
        n -= (-RING_OUT - x) // ISO_FIELD_DROP
    return n


def iso_pad(z):
    return ISO_PADS[min(max(z // PLOT, 0), len(ISO_PADS) - 1)]


def in_lane(x, lane):
    return lane[0] <= x <= lane[1]


def copy_module(w, src, g0, px0, pz0, g):
    for (x, y, z), b in src.items():
        if not (U0 <= x <= U1 and U0 <= z <= U1) and y < g0 + 4:
            continue                         # borders are lanes
        w.put(px0 + x, y - g0 + g, pz0 + z, b.name, **b.props)


def side_door(w, x, z0, z1, y, facing):
    """2-wide door in a wall along z (an x face) at walking level y."""
    for z in (z0, z1):
        w.clear(x, y, z, x, y + 1, z)
    w.door(x, y, z0, K.DOOR, facing=facing, hinge='right')
    w.door(x, y, z1, K.DOOR, facing=facing, hinge='left')
    w.put(x, y + 2, z0, K.FEATURE)
    w.put(x, y + 2, z1, K.FEATURE)


def crossing_up(w, lane, z0, z1, lo, hi):
    """A lane crossing raised to the upper level: solid, gravel on top."""
    for x in range(lane[0], lane[1] + 1):
        for z in range(z0, z1 + 1):
            w.clear(x, hi, z, x, hi + 6, z)
            w.fill(x, lo - 1, z, x, hi - 2, z, BASE)
            w.put(x, hi - 1, z, PATH)


def walk_stair(w, ground, zs, g0, p):
    """Curtain cells zs (left side) where the walk climbs one block per cell:
    2-wide stair on the walk rows, parapet and railing step with it."""
    a = p['a']
    K.foundation(w, ground, [(x, z) for z in zs for x in range(-RING_OUT, RING_OUT)], g0,
                 batter=(-1, 0))
    walk0 = g0 + WALK
    for k, z in enumerate(zs):
        y = walk0 + k                    # the stair block; its top is y + 1
        w.fill(-RING_OUT, g0, z, RING_OUT - 1, y - 1, z, BODY)
        w.put(-RING_OUT, g0, z, BASE)
        for x in (-1, 0):
            w.put(x, y, z, K.TRIM_STAIRS, facing='+z')
        w.fill(-RING_OUT, y, z, -RING_OUT, y + 1, z, BODY)        # parapet
        w.put(-RING_OUT, y + 2, z, a['slab'])
        w.put(RING_OUT - 1, y, z, BODY)
        w.put(RING_OUT - 1, y + 1, z, RAIL)                       # railing


def iso_seam_tower(w, ground, z0, g_lo, g_hi, p):
    """Seam tower (vision.seam_tower, 4 wide, projecting 2) on the left
    curtain where the walk steps 6: stands from the lower g, 3 storeys (deck
    g_lo + 18); the walk enters at g_lo + 6 and g_hi + 6, the ladder joins
    them; 2-wide ground door onto the lower lane."""
    a, b = p['a'], p['b']
    box = (-RING_OUT - ISO_SEAM_PROJ, RING_OUT - 1, z0, z0 + 2 * BORDER - 1)
    x0, x1, zb0, zb1 = box
    K.foundation(w, ground, [(x, z) for x in range(x0, x1 + 1) for z in range(zb0, zb1 + 1)],
                 g_lo, batter=(-1, 0))
    n = ISO_TOWER_STOREYS
    top = K._tower_shell(w, box, g_lo, n, '-x')
    K.band(w, x0, x1, zb0, zb1, g_lo, BASE)
    K.band(w, x0, x1, zb0, zb1, top, b['full'])
    import castle_site as CS
    CS.crenellate(w, x0, x1, zb0, zb1, top + 1)
    for x, z in K.perimeter(x0, x1, zb0, zb1):
        if w.get(x, top + 1, z) is not None:
            w.put(x, top + 2, z, K.TRIM_SLAB)
    P, _ = K.frame(-RING_OUT, 0, 'left')
    for u, g in ((zb0, g_lo), (zb1, g_hi)):
        K._walk_door(w, P, u, g)
        walk = g + WALK
        for y in range(walk, walk + K.WALK_DOOR_H):
            w.put(-RING_OUT, y, u, a['full'])
        for d in (0, 1, 2):
            hx, hz = P(u, d)
            w.put(hx, walk + K.WALK_DOOR_H, hz, a['full'])
    for z, hinge in ((zb0, 'right'), (zb0 + 1, 'left')):
        w.clear(x1, g_lo, z, x1, g_lo + 1, z)
        w.door(x1, g_lo, z, K.DOOR, facing='-x', hinge=hinge)
        w.put(x1, g_lo + 2, z, a['full'])
    K.banner(w, x0 - 1, top - 2, (zb0 + zb1) // 2, '+x')
    return dict(box=box, top=top, g=g_lo, walks=(g_lo + WALK, g_hi + WALK))


def terraced_farm(w, px0, pz0, g):
    """Steep plot as a terraced farm: strips ISO_FARM_STRIP deep stepping
    ISO_FARM_STEP inside the usable area, stone-brick kerbs on the step faces,
    a water channel down the middle of each strip, a 3-high faced back edge
    above the lower path with a railing."""
    crops = ['wheat', 'carrots', 'potatoes', 'beetroots']
    strips = []
    n = (U1 - U0 + 1) // ISO_FARM_STRIP
    for si in range(n):
        lv = g + si * ISO_FARM_STEP
        za = pz0 + U0 + si * ISO_FARM_STRIP
        strips.append((za, lv))
        for z in range(za, za + ISO_FARM_STRIP):
            for x in range(px0 + U0, px0 + U1 + 1):
                w.clear(x, g, z, x, lv + 6, z)
                if lv > g:
                    w.fill(x, g - 1, z, x, lv - 2, z, 'dirt')
                kerb = si > 0 and z == za
                if kerb:
                    w.fill(x, g, z, x, lv - 1, z, BODY)
                elif x - px0 == 7:
                    w.put(x, lv - 1, z, 'water')
                else:
                    w.put(x, lv - 1, z, 'farmland')
                    w.put(x, lv, z, crops[si % 4])
    zb = pz0 + U1
    top = strips[-1][1]
    for x in range(px0 + U0, px0 + U1 + 1):
        w.fill(x, g, zb, x, top - 1, zb, BODY)
        w.put(x, g, zb, BASE)
        w.put(x, top, zb, RAIL)
    return strips


def build_iso():
    w = World()
    info = {}
    X0, X1 = ISO_X
    Z0, Z1 = ISO_Z
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            earth_column(w, x, z, iso_nat(x, z), ISO_BASE)
    # curtain ground (natural), taken before the pads
    ground = {(x, z): iso_nat(x, z) for x in range(X0, RING_OUT + 1) for z in range(Z0, Z1 + 1)}
    # pads: one level per plot, borders gravel
    for x in range(RING_OUT, X1 + 1):
        for z in range(Z0, Z1 + 1):
            lx, lz = x % PLOT, z % PLOT
            border = not (U0 <= lx <= U1 and U0 <= lz <= U1)
            set_level(w, x, z, iso_nat(x, z), iso_pad(z), PATH if border else 'grass_block')
    # seams across the slope: upper border built up with its face on the seam
    lanes = (ISO_CENTRE_LANE, ISO_RIGHT_LANE)
    for j in range(1, len(ISO_PADS)):
        lo, hi = ISO_PADS[j - 1], ISO_PADS[j]
        zs = j * PLOT
        for x in range(RING_OUT, X1 + 1):
            if any(in_lane(x, ln) for ln in lanes):
                continue
            for z in (zs, zs + 1):
                w.clear(x, lo, z, x, hi + 6, z)
                retaining_border(w, x, z, lo, hi, face=(z == zs))
            w.put(x, hi - 1, zs + 1, PATH)
            w.put(x, hi, zs, RAIL)
    info['seams'] = {j: (ISO_PADS[j - 1], ISO_PADS[j], j * PLOT) for j in range(1, 4)}

    # ---- centre lane: the main route, slab ramps in the lane beside the lower
    # row, the crossing at the upper level; the lower paths climb into it
    C = ISO_CENTRE_LANE
    cx = range(C[0], C[1] + 1)
    ramps = []
    for j, z_ramp in ((1, PLOT - RAMP_PER * 3 - 2), (2, PLOT + 1), (3, 3 * PLOT - RAMP_PER * 3 - 2)):
        lo, hi, zs = info['seams'][j]
        rise = hi - lo
        z_end = ramp(w, cx, z_ramp, 1, lo, rise)
        crossing_up(w, C, z_end + 1, zs + BORDER - 1, lo, hi)
        ramps.append((z_ramp, z_end, lo, hi))
        if rise == 3:
            stairs_x(w, (zs - 2, zs - 1), C[0] - 3, 1, lo, 3)
            stairs_x(w, (zs - 2, zs - 1), C[1] + 3, -1, lo, 3)
        else:                                   # 6: a 2-wide flight along the lower path
            stairs_x(w, (zs - 2, zs - 1), C[0] - 6, 1, lo, 6)
    info['ramps'] = ramps

    # ---- right lane: stairs only. 3 steps inside the 4 x 4 crossing (3 stairs +
    # landing); the 6 step as a 6-flight in the lane, crossing at the upper level
    R_ = ISO_RIGHT_LANE
    rx = range(R_[0], R_[1] + 1)
    flights = []
    for j in (1, 2, 3):
        lo, hi, zs = info['seams'][j]
        if hi - lo == 3:
            stairs_z(w, rx, zs - 2, 1, lo, 3)
            flights.append(('crossing', zs - 2, lo, hi))
        else:
            stairs_z(w, rx, zs - 2 - 6, 1, lo, 6)
            crossing_up(w, R_, zs - 2, zs + 1, lo, hi)
            stairs_x(w, (zs - 2, zs - 1), R_[0] - 6, 1, lo, 6)
            flights.append(('lane', zs - 8, lo, hi))
    info['flights'] = flights

    # ---- left curtain: walk = the plot row's pad + 6; 3 steps on the walk at
    # the seam crossing, the 6 step in a seam tower
    cp = CW_CURTAIN
    segs = []
    pads = ISO_PADS
    plan = []                           # (z0, z1, g)
    z = Z0
    towers = {}
    for j in range(len(pads)):
        zs_next = (j + 1) * PLOT
        z_end = Z1 if j == len(pads) - 1 else zs_next - BORDER - 1
        plan.append((z, z_end, pads[j]))
        if j < len(pads) - 1:
            d = pads[j + 1] - pads[j]
            if d == 3:
                walk_stair(w, ground, list(range(zs_next - 2, zs_next + 1)), pads[j], cp)
                z = zs_next + 1
            else:
                towers[j + 1] = iso_seam_tower(w, ground, zs_next - BORDER, pads[j],
                                               pads[j + 1], CW_TOWER)
                z = zs_next + BORDER
    for z0, z1, g in plan:
        segs.append(K.curtain(w, -RING_OUT, 0, g, cp, 'left', u0=z0, u1=z1, ground=ground))
        segs[-1]['g'] = g
        segs[-1]['z'] = (z0, z1)
    info['curtain'] = segs
    info['towers'] = towers

    # ---- buildings
    bi, bj = ISO_BANK
    bx0, bz0 = bi * PLOT + ISO_BANK_LX, bj * PLOT + ISO_BANK_LZ
    gb = pads[bj]
    th = K.tower_house(w, bx0 - K.TOWER_OFF[0], bz0 - K.TOWER_OFF[1], gb, CW_HOUSE,
                       ISO_BANK_SIZE)
    dz = bj * PLOT + ISO_BANK_DOOR_Z
    xd, yd = th['box'][0], gb + STOREY
    w.clear(xd, yd, dz, xd, yd + 1, dz)
    w.door(xd, yd, dz, K.DOOR, facing='-x', hinge='left')
    w.put(xd, yd + 2, dz, K.FEATURE)
    info['bank'] = dict(th, side=(xd, yd + 1, dz + 0.5))
    fi, fj = ISO_FARM
    info['farm'] = terraced_farm(w, fi * PLOT, fj * PLOT, pads[fj])
    ki, kj = ISO_KITCHEN
    info['kitchen'] = copy_kitchen(w, ki * PLOT, kj * PLOT, pads[kj])
    fo_i, fo_j = ISO_FOUNTAIN
    src, finfo = VM.fountain_plot()
    copy_module(w, src, finfo['g'], fo_i * PLOT, fo_j * PLOT, pads[fo_j])
    info['fountain'] = (fo_i * PLOT + 8, pads[fo_j] + 1, fo_j * PLOT + 8)
    K.weather(w)
    return w.clipped(x=(X0, X1), z=(Z0, Z1)), info


def iso_labels(info):
    P = ISO_PADS
    s = info['seams']
    cur = info['curtain']
    tw = info['towers'][2]
    b = info['bank']
    lab = []
    lab.append(L(f'Walk = the row\'s pad + 6: {cur[0]["walk"]}, {cur[1]["walk"]}, '
                 f'{cur[2]["walk"]}, {cur[3]["walk"]}', (-1, cur[0]['walk'], 8), 'left'))
    lab.append(L(f'Walk steps 3 ({P[0] + 6} -> {P[1] + 6}): 2-wide stair on the walk at the seam, '
                 'parapet + railing step', (-1, P[0] + WALK + 1.5, 15.5), 'left'))
    lab.append(L(f'Seam tower at the 6 step: walk enters at {tw["walks"][0]} and '
                 f'{tw["walks"][1]}, stair inside', (tw['box'][0], tw['top'] - 3, 31.5), 'left'))
    lab.append(L(f'Walk steps 3 again ({P[2] + 6} -> {P[3] + 6})',
                 (-1, P[2] + WALK + 1.5, 47.5), 'left'))
    lab.append(L('Field face follows the hill: plinth + batter', (-2, P[0] - 1, 5), 'left'))
    lab.append(L(f'Steep plot: terraced farm, strips step {ISO_FARM_STEP}',
                 (6, info['farm'][1][1] + 0.5, info['farm'][1][0] + 1.5), 'left'))
    zs = s[2][2]
    lab.append(L(f'Seam {s[2][0]} | {s[2][1]}: upper border built up solid, retaining face '
                 'on the seam', (4.5, s[2][0] + 3, zs), 'left'))
    lab.append(L(f'Lower border: 2-wide path at {s[2][0]}', (3, s[2][0], zs - 1), 'left'))
    lab.append(L(f'6 step: 2-wide flight of 6 along the lower path', (10, s[2][0] + 3, zs - 1.5),
                 'left'))
    lab.append(L(f'Pad {P[0]} (first ward)', (8, P[0], 8), 'left'))
    lab.append(L(f'Railing + 1-wide path on the upper border ({s[1][1]})',
                 (6, s[1][1] + 0.5, s[1][2] + 1), 'left'))
    r1, r2, r3 = info['ramps']
    lab.append(L(f'Main route: slab ramp, {RAMP_PER * 3} long per 3 up ({r1[2]} -> {r1[3]})',
                 (15.5, (r1[2] + r1[3]) / 2, (r1[0] + r1[1]) / 2), 'right'))
    lab.append(L(f'Ramp {RAMP_PER * 6} long for the 6 step ({r2[2]} -> {r2[3]})',
                 (16, (r2[2] + r2[3]) / 2 + 0.5, (r2[0] + r2[1]) / 2), 'right'))
    lab.append(L('Lower path climbs 3 into the raised crossing', (12, P[0] + 1.5, 14.5), 'right'))
    lab.append(L(f'Bank building: ground door at {b["g"]} to the lower lane',
                 (b['door'][0], b['g'] + 1, b['box'][2]), 'right'))
    lab.append(L(f'First-floor door at {b["g"] + STOREY} straight onto the ramp',
                 b['side'], 'right'))
    lab.append(L(f'Kitchen house on pad {P[2]}', info['kitchen']['door'], 'right'))
    lab.append(L(f'Fountain plot, pad {P[0]}', info['fountain'], 'right'))
    f = info['flights']
    lab.append(L('3 step inside the 4 x 4 crossing: 3 stairs + landing',
                 (32, f[0][2] + 2, f[0][1] + 1.5), 'right'))
    lab.append(L('6 step: flight of 6 in the lane, crossing raised',
                 (32, f[1][2] + 3, f[1][1] + 3), 'right'))
    lab.append(L(f'Pad {P[3]}: cut 4 at the high side', (24, P[3], 58), 'right'))
    return lab


def render_iso():
    w, info = build_iso()
    render(w, iso(**ISO_CAMERA), 'out/uphill_iso.png',
           title='Growing uphill: a strip 2 plots wide x 4 deep climbing the hill',
           note=f'Pads by plot row (front to back): {", ".join(map(str, ISO_PADS))}. '
                'Centre lane = main route (slab ramps); right lane = stairs. '
                'Every level change is on a seam, in a lane; usable areas stay level '
                '(except the terraced farm).\nExample hill; all numbers are proposals '
                '(sheet v6, section 10). The strip is cut out of a larger ward.',
           labels=iso_labels(info), scale=ISO_SCALE)
    return w, info


# ================================================================ 3. plan
def render_plan(w, info):
    X0, X1 = ISO_X
    pw = w.clipped(x=(X0, X1))
    for x in range(RING_OUT, X1 + 1):
        for z in range(ISO_Z[0], ISO_Z[1] + 1):
            lx, lz = x % PLOT, z % PLOT
            if not (U0 <= lx <= U1 and U0 <= lz <= U1):
                continue
            g = iso_pad(z)
            b = pw.get(x, g - 1, z)
            if b is not None and b.name == 'grass_block' and pw.get(x, g, z) is None:
                pw.put(x, g - 1, z, PLAN_COLOURS[g])
    P = ISO_PADS
    lab = []
    for j in range(len(P)):
        for i in range(2):
            px, pz = i * PLOT + 8, j * PLOT + 8
            what = {ISO_BANK: 'bank tower house', ISO_FARM: 'terraced farm',
                    ISO_KITCHEN: 'kitchen house', ISO_FOUNTAIN: 'fountain'}.get((i, j), 'open')
            at = (27, P[j], j * PLOT + 3) if (i, j) == ISO_BANK else \
                (px - (5 if i == 0 else -5), P[j], pz + 3)
            lab.append(L(f'Plot ({i}, {j}): pad {P[j]}, {what}', at,
                         'left' if i == 0 else 'right'))
    for k, (z0, z1, lo, hi) in enumerate(info['ramps']):
        lab.append(L(f'Ramp {lo} -> {hi} ({z1 - z0 + 1} long)',
                     (15.5 + (k % 2), hi, (z0 + z1) / 2), 'right'))
    for kind, z0, lo, hi in info['flights']:
        n = hi - lo
        lab.append(L(f'Stairs {lo} -> {hi} ({"in the crossing" if kind == "crossing" else "6-flight in the lane"})',
                     (32, hi, z0 + n / 2), 'right'))
    for c in info['curtain']:
        lab.append(L(f'Curtain walk {c["walk"]} (g {c["g"]})',
                     (-1, c['walk'], (c['z'][0] + c['z'][1]) / 2), 'left'))
    lab.append(L(f'Lower path: 2-wide 6-flight {P[1]} -> {P[2]} into the raised crossing',
                 (10, P[2], 2 * PLOT - 1), 'left'))
    tw = info['towers'][2]
    lab.append(L(f'Seam tower (walks {tw["walks"][0]} | {tw["walks"][1]})',
                 (tw['box'][0] + 1, tw['top'], tw['box'][2] + 2), 'left'))
    render(pw, ortho('top'), 'out/uphill_plan.png',
           title='Growing uphill: plan of the strip, pad level per plot',
           note='Usable areas coloured by pad: yellow 9, green 12, blue 18, magenta 21. '
                'Front (gate side, downhill) at the bottom. Proposal (sheet v6, section 10).',
           labels=lab, scale=PLAN_SCALE)


def main():
    render_section()
    w, info = render_iso()
    render_plan(w, info)


if __name__ == '__main__':
    main()
