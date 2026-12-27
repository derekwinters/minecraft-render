"""Modular castle: the v10 ward on a hill (uphill growth rules).

the user (USER): "Can you show me what it would look like on a hill". The
same 16 plots as vision.py v10 (4 x 4 plots of 16 x 16, 2-block borders,
4-thick curtain centred on the plot seams, corner towers on the corner seam
crossings, seam towers mid-side, gatehouse on plot (2, 0)), laid on a slope
that rises toward the back, by section 10 of connections_and_foundations.md
("Growing uphill"). Spec rules applied (ESTIMATE in the spec, followed as
written):

- every plot one flat pad, a multiple of 3 above the first pad (9); the
  pad is the lowest multiple of 3 that keeps the cut at the plot's high
  side to 4 or less (low side filled, at most 4); a two-plot module takes
  one level for both plots; neighbours differ by 0, 3 or 6;
- level changes happen on the seam, in the lane: the lower plot's border
  stays a 2-wide path at its level, the upper plot's border is built solid
  to its pad with the retaining face on the seam (stone bricks, cobble
  foot), a stone-brick-wall railing on its outer row, a 1-wide path on its
  inner row;
- stairs only in lanes: a 3 step as 3 stairs + landing in the 4 x 4 lane
  crossing; a 6 step as a flight of 6 in the uphill lane just below the
  crossing, the crossing at the upper level, the cross lane's lower half
  climbing into it with 2-wide flights; the main route and the horse route
  on slab ramps (6 long per 3) in the uphill lane beside the lower row, the
  crossing at the upper level;
- curtain walk = the plot pad behind it + 6; a 3 difference is a 2-wide
  stair of 3 on the walk; a 6 difference gets a seam tower ("mid-wall
  tower") the walk enters at both levels; the uphill side gets a ditch, 4
  wide, stone-brick lined, along the field face;
- stage 2 ("grown uphill"): the back side pushed out one plot row (16);
  the old back curtain cut down to the upper pad as the retaining wall
  (railing added), its corner and seam towers kept.

Uphill = back (+z): the gate faces downhill. The left column stays the
push-out side (open). Everything else is a PROPOSAL; numbers ESTIMATE
unless marked USER or SPEC.

    python -m blockrender scenes/jarngard/concepts/vision_hill.py      (--check: no renders)

Writes out/hill_iso.png, out/hill_side.png, out/hill_rear.png,
out/hill_grown_iso.png, out/hill_compare.png and out/hill_costs.md.
"""
import math
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.normpath(os.path.join(HERE, '..', '..', 'greymantle'))   # the greymantle style's kits
sys.path.insert(0, GREY)

import castle_site as S                       # noqa: E402
import farm_kit as F                          # noqa: E402
import kit as K                               # noqa: E402
import lava_house as LH                       # noqa: E402
import rooms as R                             # noqa: E402
import vision as V                            # noqa: E402  (v10 builders, reused)
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

V10_MAP = dict(V.PLOT_MAP)
V10_RING, V10_GRID = V.RING, V.GRID

# ---------------------------------------------------------------- terrain (all ESTIMATE)
# Ground profile along z (into the site, uphill): G_FRONT at the ward's
# front plot edge, rising SLOPE_1 per block, steepening smoothly to SLOPE_2
# between KNEE z0 and z1 (the hill gets steeper toward the back). Across x
# the hill is a spur: it falls SIDE_FALL per block beyond SIDE_FLAT of the
# ward's centre line, so the side walls stand on plinths.
G_FRONT = 9.5               # ESTIMATE: ground at z 24 (the first pad, 9, sits on it)
Z_FRONT = 24
SLOPE_1 = 0.19              # ESTIMATE: ~3 per plot row (16): rows 0..2 step 3
SLOPE_2 = 0.36              # ESTIMATE: ~6 per plot row behind the knee: row 3 steps 6
KNEE = (66, 84)             # ESTIMATE: where the slope steepens
X_MID = 55.5                # the ward's centre line (x 24..87)
SIDE_FLAT = 30              # ESTIMATE: flat-ish across the ward ...
SIDE_FALL = 0.45            # ... then falling 0.45 per block outside it
WIGGLE = (0.45, 0.35)       # ESTIMATE: natural unevenness (x, z amplitudes)
SITE = (-6, 117, -8, 127)   # site ground x0, x1, z0, z1
TREE_N = 34                 # trees scattered outside the walls and ditch

# ---------------------------------------------------------------- spec section 10 (SPEC)
FIRST_PAD = V.PAD_G         # 9: the first ward's pad
PAD_STEP = 3                # SPEC: pads in multiples of 3 above the first pad
MAX_CUT = 4                 # SPEC: cut at most 4 at a plot's high side
MAX_FILL = 4                # SPEC: fill up to 4 at the low side (past that, a plinth)
MAX_NEIGHBOUR = 6           # SPEC: neighbouring plots differ by 0, 3 or 6
DITCH_W = 4                 # SPEC: ditch 4 wide ...
DITCH_DEPTH = 3             # SPEC: ... and 3 deep along the field face (see ditch())
RAMP_RUN = 2                # SPEC: slab ramps, half a block per block (6 long per 3 up)
RETAIN = 'stone_bricks'     # SPEC: retaining face on the seam, stone bricks ...
RETAIN_FOOT = 'cobblestone'  # ... with a cobble foot
RAIL = 'stone_brick_wall'   # SPEC: railing on the upper border's outer row
STAIR = 'stone_brick_stairs'
RAMP_SLAB, RAMP_FULL = 'stone_brick_slab', 'stone_bricks'
UNDER = 'cobblestone'       # fill under stairs, ramps and raised crossings
DITCH_LINE = 'stone_bricks'  # SPEC: stone-brick lined
# Crossings on the main route (gate court -> fountain -> tall tower house) and the
# horse route (gate court -> paddock gate) take slab ramps (SPEC); all others stairs.
RAMP_CROSSINGS = {(56, 40): 'main route', (56, 56): 'main route', (72, 40): 'horse route'}

# ---------------------------------------------------------------- stage 2 (ESTIMATE)
ROWS_1, ROWS_2 = 4, 5       # SPEC: push an uphill side out one plot row (16) at a time
STAGE2_BUILT = {            # open plots built in stage 2 (existing modules)
    (1, 0): ('store', 'Front, centre-left', 'Store house (short tower house, door -x)'),
    (3, 2): ('lava', 'Row 3, right', 'Lava house'),
    (3, 3): ('bees', 'Back-right', 'Bee garden (farm_kit)'),
    (1, 4): ('lodge', 'Row 5, centre-left', 'Lodging (tall tower house)'),
    (2, 4): ('crop', 'Row 5, centre-right', 'Crop farm (farm_kit)'),
    (0, 4): ('open_l4', 'Row 5, left', 'open'),
    (3, 4): ('open_r4', 'Row 5, right', 'open'),
}
STAGE2_CW = {'store': 'light', 'lava': 'dark', 'bees': 'light', 'lodge': 'dark', 'crop': 'dark'}

# ---------------------------------------------------------------- render (ESTIMATE)
SCALE = 18
PITCH = 40
LABEL = 32
SIDE_SCALE = 18
REAR_YAW, REAR_PITCH = 32, 56   # steep, nearly square to the back face: the ditch floor shows
REAR_CLIP = {'x': (14, 106), 'z': (44, 118), 'y': (8, None)}   # the hill cut at y 8
GROWN_PITCH = 48
GROWN_CLIP = {'x': (6, 108), 'z': (14, 122)}
ISO_CLIP = {'x': (4, 108), 'z': (0, 116)}   # the ward and a margin of hill round it
COMPARE_SCALE = 8
OUT = 'out'
RING_KEYS = ('curtain', 'gate', 'corner', 'seam', 'midtower', 'walkstair', 'kept')


# ================================================================ terrain + pads
def base_ground(z):
    k0, k1 = KNEE
    if z <= k0:
        return G_FRONT + SLOPE_1 * (z - Z_FRONT)
    if z <= k1:
        t = z - k0
        return G_FRONT + SLOPE_1 * (k0 - Z_FRONT) + SLOPE_1 * t + \
            (SLOPE_2 - SLOPE_1) * t * t / (2 * (k1 - k0))
    return base_ground(k1) + SLOPE_2 * (z - k1)


FLAT = None                 # set to a level for the flat-ground baseline (costs only)


def natural_ground(x, z):
    if FLAT is not None:
        return FLAT
    side = SIDE_FALL * max(0.0, abs(x - X_MID) - SIDE_FLAT)
    wig = WIGGLE[0] * math.sin(x * 0.21 + 0.7) + WIGGLE[1] * math.sin(z * 0.17 + 2.1)
    return int(round(base_ground(z) - side + wig))


def build_site():
    w = World()
    nat = {}
    x0, x1, z0, z1 = SITE
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g = natural_ground(x, z)
            nat[(x, z)] = g
            S._column(w, x, z, g)
    return w, nat, dict(nat)


def stage_maps(rows):
    pm = dict(V10_MAP)
    if rows == ROWS_2:
        pm.update(STAGE2_BUILT)
    return pm


def set_stage(rows, pm, pads):
    """Point vision.py's plot helpers at this stage's plots, pads and ring."""
    V.PLOT_MAP.clear()
    V.PLOT_MAP.update(pm)
    V.PLOT_G.clear()
    V.PLOT_G.update(pads)
    V.GRID = (24, 24 + 16 * 4 - 1, 24, 24 + 16 * rows - 1)
    V.RING = (V.GRID[0] - V.RING_OUT, V.GRID[1] + V.RING_OUT,
              V.GRID[2] - V.RING_OUT, V.GRID[3] + V.RING_OUT)


def reset_v10():
    V.PLOT_MAP.clear()
    V.PLOT_MAP.update(V10_MAP)
    V.PLOT_G.clear()
    V.GRID, V.RING = V10_GRID, V10_RING


def choose_pads(nat, pm):
    """SPEC: per module (a two-plot module as one), the lowest multiple of 3
    (from 9) that keeps the cut at the high side to MAX_CUT. Returns
    (pads {plot: g}, table rows, failures)."""
    pads, rows, fails = {}, [], []
    done = set()
    for p in sorted(pm, key=lambda q: (q[1], q[0])):
        key = pm[p][0]
        if p in done:
            continue
        ps = [q for q in pm if pm[q][0] == key]
        cells = [(x, z) for q in ps for x in range(V.plot_box(*q)[0], V.plot_box(*q)[1] + 1)
                 for z in range(V.plot_box(*q)[2], V.plot_box(*q)[3] + 1)]
        hi = max(nat[c] for c in cells)
        lo = min(nat[c] for c in cells)
        g = FIRST_PAD
        while hi - g > MAX_CUT:
            g += PAD_STEP
        for q in ps:
            pads[q] = g
            done.add(q)
        rows.append((ps, key, lo, hi, g, hi - g, max(0, g - lo)))
        if g - lo > MAX_FILL:
            fails.append(f'{key}: fill {g - lo} at the low side (> {MAX_FILL}: plinth)')
        if hi - lo > 8:
            fails.append(f'{key}: rises {hi - lo} across its plot: a steep plot')
    for (i, j), g in pads.items():
        for q in ((i + 1, j), (i, j + 1)):
            if q in pads and abs(pads[q] - g) > MAX_NEIGHBOUR:
                fails.append(f'plots {(i, j)} / {q} differ by {abs(pads[q] - g)}')
    return pads, rows, fails


def ward_inner(rows):
    """Interior of the ward (inside the curtain): plot cells not under the wall."""
    gx0, gx1, gz0, gz1 = V.GRID
    return gx0 + 2, gx1 - 2, gz0 + 2, gz1 - 2


def build_pads(w, nat, ground, pads, own, earth):
    """Cut / fill every plot to its pad (grass top, dirt fill), then the
    retaining faces on the seams (SPEC): the upper plot's border cell next
    to a lower plot's border is stone bricks from the lower pad (cobble
    foot) up to the upper pad."""
    ix0, ix1, iz0, iz1 = ward_inner(None)
    for p, g in pads.items():
        x0, x1, z0, z1 = V.plot_box(*p)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                n = nat[(x, z)]
                w.clear(x, g, z, x, max(n, g) + 1, z)
                if n < g:
                    w.fill(x, n - 1, z, x, g - 2, z, 'dirt')
                w.put(x, g - 1, z, 'grass_block')
                ground[(x, z)] = g
                if ix0 <= x <= ix1 and iz0 <= z <= iz1:
                    earth['pad_cut'] += max(0, n - g)
                    earth['pad_fill'] += max(0, g - n)

    def faces():
        bc = V.border_cells()
        for (x, z), p in bc.items():
            if not (ix0 <= x <= ix1 and iz0 <= z <= iz1):
                continue
            g = pads[p]
            low = min((pads[bc[q]] for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))
                       if q in bc and bc[q] != p and pads[bc[q]] < g), default=None)
            if low is None:
                continue
            w.put(x, low, z, RETAIN_FOOT)
            w.fill(x, low + 1, z, x, g - 1, z, RETAIN)
            earth['pad_fill'] -= max(0, g - max(low, nat[(x, z)]))
    own.run('retain', faces)


# ================================================================ the ring
def segs(side, rows, pads):
    """Curtain segments of a side: [(u0, u1, g)], g = the pad behind it (SPEC:
    walk = that plot's pad + 6)."""
    rx0, rx1, rz0, rz1 = V.RING
    n = rx1 - rx0 + 1 if side in ('front', 'back') else rz1 - rz0 + 1
    out = []
    count = 4 if side in ('front', 'back') else rows
    for k in range(count):
        p = {'front': (k, 0), 'back': (k, rows - 1), 'left': (0, k), 'right': (3, k)}[side]
        u0 = 0 if k == 0 else 2 + 16 * k
        u1 = n - 1 if k == count - 1 else 2 + 16 * (k + 1) - 1
        out.append((u0, u1, pads[p]))
    return out


def tower_box(side, u, proj=V.SEAM_PROJ):
    P, _ = K.frame(*V.side_cell(side), side)
    return K._bbox([P(uu, d) for uu in (u - 2, u + 1) for d in (-proj, K.WALL_THICK - 1)])


def seam_tower2(w, side, u, ga, gb, p, ground):
    """Seam tower on the seam at u (4 wide: u-2..u+1, d -2..3; in borders
    only), as vision.seam_tower but between two curtain segments: ga on the
    -u side, gb on the +u side. It stands from the lower g. A 6 difference
    (SPEC: the mid-wall tower) adds a storey: deck at g + 18, the lower walk
    enters storey 2, the upper walk storey 3, the ladder joins them. With a
    3 difference the tower keeps both walk doors at the lower walk and the
    walk stair stands on the walk right beside it (walk_stair)."""
    a, b = p['a'], p['b']
    P, out = K.frame(*V.side_cell(side), side)
    box = tower_box(side, u)
    x0, x1, z0, z1 = box
    g = min(ga, gb)
    diff = abs(ga - gb)
    n = K.TOWER_STOREYS + diff // K.STOREY
    K.foundation(w, ground, [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)],
                 g, batter=K._VEC[out])
    top = K._tower_shell(w, box, g, n, out)
    K.band(w, x0, x1, z0, z1, g, K.BASE)
    K.band(w, x0, x1, z0, z1, top, b['full'])
    S.crenellate(w, x0, x1, z0, z1, top + 1)
    for x, z in K.perimeter(x0, x1, z0, z1):
        if w.get(x, top + 1, z) is not None:
            w.put(x, top + 2, z, K.TRIM_SLAB)
    doors = []
    for uf, st, gs in ((u - 2, -1, ga), (u + 1, 1, gb)):
        gw = gs if diff == 6 else g
        walk = gw + K.WALL_WALK
        K._walk_door(w, P, uf, gw)
        jx, jz = P(uf, 0)
        for y in range(walk, walk + K.WALK_DOOR_H):
            w.put(jx, y, jz, a['full'])
        for d in (0, 1, 2):
            hx, hz = P(uf, d)
            w.put(hx, walk + K.WALK_DOOR_H, hz, a['full'])
        dx_, dz_ = P(uf + 0.5 * st, 1.5)
        doors.append((dx_ + 0.5, walk + 1.5, dz_ + 0.5))
    # ground door, 2 wide, in the inner face at the lower level: on the lower
    # half of the lane it closes (u-2..u-1 if the -u side is lower)
    inner = K.WALL_THICK - 1
    fdir = K._INV[out]
    du = (u - 2, u - 1) if ga <= gb else (u, u + 1)
    for uu, hinge in zip(du, ('left', 'right')):
        x, z = P(uu, inner)
        w.clear(x, g, z, x, g + 1, z)
        w.door(x, g, z, K.DOOR, facing=fdir, hinge=hinge)
        w.put(x, g + 2, z, a['full'])
    ox, oz = K._VEC[out]
    fx, fz = P(u, -V.SEAM_PROJ)
    K.banner(w, fx + ox, top - 2, fz + oz, K._INV[out])
    gx, gz = P(du[0], inner)
    return dict(box=box, top=top, g=g, n=n, doors=doors, side=side, u=u, diff=diff,
                ga=ga, gb=gb, ground_door=(gx + 0.5, g + 1, gz + 0.5),
                lane=[P(uu, inner + 1) for uu in du],
                at=(fx + 0.5 + ox * 0.5, top - 3, fz + 0.5 + oz * 0.5))


def walk_stair(w, side, u_first, w_low, step):
    """SPEC: a 2-wide stair of 3 on the walk itself (rows 1..2), rising from
    w_low in direction step (+1 / -1 along u), u_first the first stair
    column; the upper segment's body is cut down under it. The parapet and
    railing are the upper segment's, so they step with it."""
    P, _ = K.frame(*V.side_cell(side), side)
    facing = {('front', 1): '+x', ('front', -1): '-x', ('back', 1): '+x',
              ('back', -1): '-x', ('left', 1): '+z', ('left', -1): '-z',
              ('right', 1): '+z', ('right', -1): '-z'}[(side, step)]
    cells = []
    for k in range(3):
        u = u_first + step * k
        for d in K.WALK_ROWS:
            x, z = P(u, d)
            w.clear(x, w_low + k, z, x, w_low + 3 + 3, z)
            w.put(x, w_low + k, z, STAIR, facing=facing)
            cells.append((x, w_low + k, z))
    return cells


def build_ring(w, ground, own, info, rows, pads, stage_tag=''):
    """Curtain, corner towers, gatehouse, seam towers (v10's mid-side ones
    plus a mid-wall tower wherever the walk steps 6, SPEC), walk stairs
    wherever it steps 3."""
    cp = V.pal(V.CURTAIN_CW)
    towers = {}
    for k in V.CORNERS:
        towers[f'corner_{k}'] = V.corner_box(k)
    gbox = K.gatehouse_box(*V.gate_cell())
    towers['gate'] = gbox
    seams = []                  # (side, u, ga, gb, kind)
    rx0, rx1, rz0, rz1 = V.RING
    for side in ('left', 'right', 'back'):
        sg = segs(side, rows, pads)
        for (a0, a1, ga), (b0, b1, gb) in zip(sg, sg[1:]):
            u = b0
            mid = (side in ('left', 'right') and u + rz0 == 24 + 16 * V.SEAM_AT) or \
                (side == 'back' and u + rx0 == 24 + 16 * V.SEAM_AT)
            if abs(ga - gb) == 6:
                seams.append((side, u, ga, gb, 'midtower'))
            elif mid:
                seams.append((side, u, ga, gb, 'seam'))
        if side == 'back' and not any(s[0] == 'back' for s in seams):
            u = 24 + 16 * V.SEAM_AT - rx0
            g = sg[0][2]
            seams.append(('back', u, g, g, 'seam'))
    for side, u, ga, gb, kind in seams:
        towers[f'{kind}_{side}_{u}'] = tower_box(side, u)
    skip = list(towers.values())
    info['segs'] = {}
    for side in ('front', 'back', 'left', 'right'):
        info['segs'][side] = segs(side, rows, pads)
        for u0, u1, g in info['segs'][side]:
            own.run('curtain', K.curtain, w, *V.side_cell(side), g, cp, side, u0=u0, u1=u1,
                    skip=skip, ground=ground)
    gg = pads[V.GATE_PLOT]
    own.run('gate', K.foundation, w, ground,
            [(x, z) for x in range(gbox[0], gbox[1] + 1) for z in range(gbox[2], gbox[3] + 1)], gg)
    info['gate'] = own.run('gate', K.gatehouse, w, *V.gate_cell(), gg, V.pal(V.GATE_CW))
    info['seams'] = []
    for side, u, ga, gb, kind in seams:
        cw = V.SEAM_SIDES.get(side, 'light') if kind == 'seam' else 'dark'
        t = own.run(kind, seam_tower2, w, side, u, ga, gb, V.pal(cw), ground)
        t['kind'] = kind
        info['seams'].append(t)
    for k, (walls, cw) in V.CORNERS.items():
        ws = []
        for side, end in walls:
            sg = info['segs'][side]
            ws.append((*V.corner_cell(k), side, end, (sg[0] if end == 'start' else sg[-1])[2]))
        n = K.TOWER_STOREYS + (max(wl[4] for wl in ws) - min(wl[4] for wl in ws)) // K.STOREY
        info[f'corner_{k}'] = own.run('corner', K.corner_tower, w, ws, V.pal(cw), n=n,
                                      ground=ground, inn=V.CORNER_INN, proj=V.CORNER_PROJ,
                                      ground_door=True)
        info[f'corner_{k}']['walls'] = ws
        bx = V.corner_box(k)
        gl = min(wl[4] for wl in ws)
        bcs = V.border_cells()
        for x in range(bx[0] - 1, bx[1] + 2):          # batter ring stops at usable areas
            for z in range(bx[2] - 1, bx[3] + 2):
                if V.in_box(x, z, bx) or V.plot_at(x, z) is None or (x, z) in bcs:
                    continue
                b = w.get(x, gl, z)
                if b is not None and b.name.endswith('stairs'):
                    w.remove(x, gl, z)
    # walk stairs where the walk steps 3 (SPEC); beside a tower when the step
    # falls on a tower seam
    info['walk_stairs'] = []
    for side in ('front', 'back', 'left', 'right'):
        sg = info['segs'][side]
        for (a0, a1, ga), (b0, b1, gb) in zip(sg, sg[1:]):
            if ga == gb:
                continue
            assert abs(ga - gb) in (3, 6), (side, ga, gb)
            if abs(ga - gb) == 6:
                assert any(s[0] == side and s[1] == b0 for s in seams), (side, b0)
                continue
            t = next((s for s in seams if s[0] == side and s[1] == b0), None)
            step = 1 if gb > ga else -1
            if t is None:
                u_first = b0 if step == 1 else b0 - 1
            else:
                u_first = b0 + 2 if step == 1 else b0 - 3
            cells = own.run('walkstair', walk_stair, w, side, u_first, min(ga, gb) + K.WALL_WALK,
                            step)
            info['walk_stairs'].append(dict(side=side, cells=cells, lo=min(ga, gb),
                                            hi=max(ga, gb), tower=t is not None))
    info['towers'] = towers
    return towers


# ================================================================ stage 2: grow uphill
def grow_uphill(w, ground, own, info, pads, nat):
    """SPEC: push the back side out one plot row. The old back curtain comes
    down: its two rows in the old back row's border (the lower plot) are
    removed to the lane; its two rows in the new row's border are kept up to
    the new pad as the retaining wall (they are already on the seam), with a
    cobble foot and the railing added (by the lanes). The old back corner
    towers and back seam tower stay: their walk doors onto the old back walk
    are walled up; each old corner tower stands where the side walk steps 6,
    so it serves as that seam's tower (the new walk enters on its deck)."""
    old = dict(info)
    rx0, rx1, rz0, rz1 = V10_RING                 # the stage-1 ring (4 rows)
    keep_boxes = [old['towers'][k] for k in old['towers'] if not k.startswith(('corner_f',
                                                                                 'gate'))]
    g_old = old['segs']['back'][0][2]
    seam = rz1 - 1                                # z 88: first row of the new plots
    g_new = pads[(0, 4)]
    kept, removed = 0, 0

    def cut():
        nonlocal kept, removed
        for x in range(rx0, rx1 + 1):
            for z in range(rz1 - 3, rz1 + 1):
                if any(V.in_box(x, z, b) for b in keep_boxes):
                    continue
                if z < seam:                      # old row's border: down to the lane
                    for y in range(g_old, g_new + 12):
                        if w.get(x, y, z) is not None:
                            removed += 1
                            w.remove(x, y, z)
                    w.put(x, g_old - 1, z, 'gravel')
                else:                             # new row's border: keep to the new pad
                    for y in range(g_new, g_new + 6):
                        if w.get(x, y, z) is not None:
                            removed += 1
                            w.remove(x, y, z)
                    kept += sum(1 for y in range(g_old, g_new) if w.get(x, y, z) is not None)
                    if z == seam:
                        w.put(x, g_old, z, RETAIN_FOOT)
                ground[(x, z)] = g_old if z < seam else g_new
    own.run('kept', cut)
    # wall up the old walk doors onto the back curtain
    def wall_up():
        n = 0
        for k in ('bl', 'br'):
            ci = old[f'corner_{k}']
            for (cx, cz, sd, en, gw), q in zip(ci['walls'], ci['doors']):
                if sd != 'back':
                    continue
                P, _ = K.frame(cx, cz, sd)
                uf = V.CORNER_INN if en == 'start' else K.MOD_N - 1 - V.CORNER_INN
                for d in K.WALK_ROWS:
                    x, z = P(uf, d)
                    w.fill(x, gw + K.WALL_WALK, z, x, gw + K.WALL_WALK + K.WALK_DOOR_H - 1, z,
                           K.BODY)
                    n += K.WALK_DOOR_H
        for t in old['seams']:
            if t['side'] != 'back':
                continue
            P, _ = K.frame(*V.side_cell('back'), 'back')
            for uf in (t['u'] - 2, t['u'] + 1):
                for d in K.WALK_ROWS:
                    x, z = P(uf, d)
                    gw = t['g'] + K.WALL_WALK
                    w.fill(x, gw, z, x, gw + K.WALK_DOOR_H - 1, z, K.BODY)
        return n
    own.run('kept', wall_up)
    return dict(kept=kept, removed=removed, seam=seam, g_old=g_old, g_new=g_new,
                keep_boxes=keep_boxes)


def build_ring_stage2(w, ground, own, info, pads, nat):
    """The new row's wall: left and right curtain segments on row 5, the new
    back curtain, new back corner towers and back seam tower (same rules).
    The side walks step 6 at the old corner towers: they enter at the old
    walk (a door) and on the deck (the new walk is 6 higher = the deck)."""
    old = dict(info)
    cp = V.pal(V.CURTAIN_CW)
    rows = ROWS_2
    new = {}
    for k in ('bl', 'br'):
        new[f'corner_{k}'] = V.corner_box(k)
    g = pads[(0, 4)]
    u_seam = 24 + 16 * V.SEAM_AT - V.RING[0]
    new['seam_back'] = tower_box('back', u_seam)
    skip = list(new.values()) + list(old['towers'].values())
    rz1_old = V10_RING[3]
    info2 = {}
    for side in ('left', 'right'):
        sg = segs(side, rows, pads)
        u0, u1, gs = sg[-1]
        own.run('curtain', K.curtain, w, *V.side_cell(side), gs, cp, side, u0=u0, u1=u1,
                skip=skip, ground=ground)
    for u0, u1, gs in segs('back', rows, pads):
        own.run('curtain', K.curtain, w, *V.side_cell('back'), gs, cp, 'back', u0=u0, u1=u1,
                skip=skip, ground=ground)
    t = own.run('seam', seam_tower2, w, 'back', u_seam, g, g, V.pal('dark'), ground)
    t['kind'] = 'seam'
    info2['seam_back'] = t
    for k in ('bl', 'br'):
        walls, cw = V.CORNERS[k]
        ws = [(*V.corner_cell(k), side, end, g) for side, end in walls]
        info2[f'corner_{k}'] = own.run('corner', K.corner_tower, w, ws, V.pal(cw),
                                       ground=ground, inn=V.CORNER_INN, proj=V.CORNER_PROJ,
                                       ground_door=True)
        bx = V.corner_box(k)
        bcs = V.border_cells()
        for x in range(bx[0] - 1, bx[1] + 2):
            for z in range(bx[2] - 1, bx[3] + 2):
                if V.in_box(x, z, bx) or V.plot_at(x, z) is None or (x, z) in bcs:
                    continue
                b = w.get(x, g, z)
                if b is not None and b.name.endswith('stairs'):
                    w.remove(x, g, z)
    # the new side walks (row 5, walk g + 6) arrive on the old corner towers'
    # decks (g_old + 12 = g + 6): open the merlons where the walk enters
    def open_decks():
        out = []
        for k in ('bl', 'br'):
            ci = old[f'corner_{k}']
            x0, x1, z0, z1 = ci['box']
            side = 'left' if k == 'bl' else 'right'
            P, _ = K.frame(*V.side_cell(side), side)
            for d in K.WALK_ROWS:
                x, _z = P(0, d)
                for y in range(ci['top'] + 1, ci['top'] + 4):
                    w.remove(x, y, z1)
                out.append((x + 0.5, ci['top'] + 1, z1 + 0.5))
            assert ci['top'] + 1 == g + K.WALL_WALK, (ci['top'], g)
        return out
    info2['deck_entries'] = own.run('kept', open_decks)
    info2['towers'] = new
    return info2


# ================================================================ lanes: stairs, ramps, railings
def lanes(w, own, info, pads, rows, skip_boxes):
    """Gravel lane tops, railings on the upper border's outer row, and the
    crossings (SPEC): 3 stairs + landing in a 3-step crossing, a flight of 6
    below a 6-step crossing (raised) with 2-wide side flights, slab ramps on
    the route crossings (raised)."""
    bc = V.border_cells()
    ix0, ix1, iz0, iz1 = ward_inner(rows)
    ring_cells = set()
    for b in skip_boxes:
        ring_cells |= {(x, z) for x in range(b[0], b[1] + 1) for z in range(b[2], b[3] + 1)}

    def lane(x, z):
        return (x, z) in bc and ix0 <= x <= ix1 and iz0 <= z <= iz1 and (x, z) not in ring_cells

    def level(x, z):
        return pads[bc[(x, z)]]

    TERR = set(V.TERRAIN) | {'stone', RAIL}

    def column(x, z, top, stair=None, facing=None, slab=False, lo=None):
        """Make (x, z) a lane column whose walking surface is `top` (a stair /
        slab sits at top - 1 when given)."""
        y_top = top - 1
        for y in range(y_top, top + 6):
            b = w.get(x, y, z)
            if b is not None and (b.name in TERR or b.name in (RETAIN, RETAIN_FOOT, UNDER, STAIR,
                                                               RAMP_SLAB)):
                w.remove(x, y, z)
        base = lo if lo is not None else y_top
        for y in range(base, y_top):
            b = w.get(x, y, z)
            if b is None or b.name in V.TERRAIN:
                w.put(x, y, z, UNDER)
        if stair:
            w.put(x, y_top, z, STAIR, facing=facing)
        elif slab:
            w.put(x, y_top, z, RAMP_SLAB)
        else:
            b = w.get(x, y_top, z)
            if b is None or b.name in V.TERRAIN:
                w.put(x, y_top, z, 'gravel')

    def tops():
        for (x, z), p in bc.items():
            if not lane(x, z):
                continue
            g = pads[p]
            b = w.get(x, g - 1, z)
            if (b is None or b.name in ('grass_block', 'dirt_path', 'dirt')) and \
                    w.get(x, g, z) is None:
                w.put(x, g - 1, z, 'gravel')
    own.run('lanes', tops)

    def rails():
        n = 0
        for (x, z), p in bc.items():
            if not lane(x, z):
                continue
            g = pads[p]
            if any(lane(*q) and bc[q] != p and level(*q) < g
                   for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))):
                if w.get(x, g, z) is None:
                    w.put(x, g, z, RAIL)
                    n += 1
        return n
    own.run('rail', rails)

    out = []

    def crossings():
        for sx in (40, 56, 72):
            for sz in range(40, 24 + 16 * rows, 16):
                cells = [(x, z) for x in range(sx - 2, sx + 2) for z in range(sz - 2, sz + 2)]
                if any(c in ring_cells for c in cells):
                    continue
                lv = [level(*c) for c in cells]
                lo, hi = min(lv), max(lv)
                if lo == hi:
                    continue
                diff = hi - lo
                kind = 'ramp' if (sx, sz) in RAMP_CROSSINGS else f'stairs{diff}'
                rec = dict(at=(sx, sz), lo=lo, hi=hi, kind=kind,
                           route=RAMP_CROSSINGS.get((sx, sz)))
                if kind == 'stairs3':
                    for x in range(sx - 2, sx + 2):
                        for k, z in enumerate(range(sz - 2, sz + 1)):
                            column(x, z, lo + k + 1, stair=True, facing='+z', lo=lo - 1)
                        column(x, sz + 1, hi, lo=lo - 1)
                else:
                    for x, z in cells:
                        column(x, z, hi, lo=lo - 1)
                    n_up = diff
                    if kind == 'ramp':      # SPEC: half a block per block
                        run = diff * RAMP_RUN
                        for x in range(sx - 2, sx + 2):
                            for k in range(run):
                                z = sz - 2 - run + k
                                if level(x, z) >= hi:
                                    continue
                                h2 = 2 * lo + k + 1          # surface in half blocks
                                if h2 % 2:
                                    column(x, z, (h2 + 1) // 2, slab=True, lo=lo - 1)
                                else:
                                    column(x, z, h2 // 2, lo=lo - 1)
                                    w.put(x, h2 // 2 - 1, z, RAMP_FULL)
                        rec['ramp'] = (sx - 2, sx + 1, sz - 2 - run, sz - 3)
                    else:                    # flight of 6 in the uphill lane below
                        for x in range(sx - 2, sx + 2):
                            for k in range(n_up):
                                z = sz - 2 - n_up + k
                                column(x, z, lo + k + 1, stair=True, facing='+z', lo=lo - 1)
                        rec['flight'] = (sx - 2, sx + 1, sz - 2 - n_up, sz - 3)
                    # the cross lane's lower half climbs into the crossing: 2-wide flights
                    side = []
                    for sgn in (-1, 1):
                        for k in range(n_up):
                            x = sx - 3 - k if sgn < 0 else sx + 2 + k
                            for z in (sz - 2, sz - 1):
                                if not lane(x, z) or level(x, z) >= hi:
                                    continue
                                column(x, z, hi - k, stair=True,
                                       facing='+x' if sgn < 0 else '-x', lo=lo - 1)
                                side.append((x, z))
                    rec['side'] = side
                out.append(rec)
    own.run('lanestair', crossings)
    return out


# ================================================================ modules
def put_src(w, key, src, g0, avoid):
    """vision.put_module with terrain left out of the borders (the lanes and
    retaining walls stay) and tower footprints avoided."""
    ub = V.usable_box(key)
    x0, _, z0, _ = V.module_box(key)

    def keep(q, b):
        x, z = x0 + q[0], z0 + q[2]
        if any(V.in_box(x, z, bx) for bx in avoid):
            return False
        inside = ub[0] <= x <= ub[1] and ub[2] <= z <= ub[3]
        return inside or b.name not in V.TERRAIN
    return V.put_module(w, key, src, g0, keep=keep)


def build_modules(w, ground, own, info, pads, pm, avoid):
    g = pads
    x, z = V.P2W(V.plots_of('tall')[0], 0, 0)
    info['tall'] = own.run('tall', K.tower_house, w, x, z, g[V.plots_of('tall')[0]],
                           V.pal(V.CW['tall']), K.TALL, door='-z')
    info['workshop'] = own.run('workshop', V.workshop_module, w, g[V.plots_of('workshop')[0]])
    info['kitchen'] = own.run('kitchen', V.kitchen_module, w, g[V.plots_of('kitchen')[0]])
    info['enchant'] = own.run('enchant', V.enchant_module, w, g[V.plots_of('enchant')[0]])
    info['stable'] = own.run('stable', V.stable_module, w, g[V.plots_of('stable')[0]])
    info['fountain'] = own.run('fountain', V.fountain_module, w, g[V.plots_of('fountain')[0]])
    for key in sorted({v[0] for v in pm.values()}):
        p = V.plots_of(key)[0]
        if key.startswith('open'):
            x0, _, z0, _ = V.plot_box(*p)
            skip = {(x - x0, z - z0) for bx in avoid for x in range(bx[0], bx[1] + 1)
                    for z in range(bx[2], bx[3] + 1)}
            src, inf = V.VM.open_plot(skip=skip)
            pt, _ = own.run(key, put_src, w, key, src, 0, avoid)
            info[key] = dict(inf, pt=pt, g=g[p])
        elif key in STAGE2_CW:
            src = World()
            p_ = V.pal(STAGE2_CW[key])
            if key == 'lava':
                inf = LH.lava_house(src, 0, 0, 0, p_)
            elif key == 'store':
                inf = K.tower_house(src, 0, 0, 0, p_, K.SHORT, door='-x')
            elif key == 'lodge':
                inf = K.tower_house(src, 0, 0, 0, p_, K.TALL, door='-z')
            elif key == 'bees':
                inf = F.bee_garden(src, 0, 0, 0, p_)
            else:
                inf = F.crop_farm(src, 0, 0, 0, p_)
            top = max(q[1] for q in src.blocks)
            pt, tr = own.run(key, put_src, w, key, src, 0, avoid)
            info[key] = dict(pt=pt, g=g[p], top=top + g[p], trimmed=tr,
                             src_info=inf if isinstance(inf, dict) else {})


def dress(w, ground, own, info):
    info['court'] = own.run('court', V.court_plot, w, ground, info)
    own.run('yard', V.yard, w, ground, info)

    def route():                 # gate court -> the ramp up to the fountain
        g = V.plot_g(*V.GATE_PLOT)
        S.path(w, ground, [(58, 34), (61, 34)], width=2)
        return g
    own.run('court', route)


# ================================================================ ditch + outside
def ditch(w, nat, ground, own, info, pads, rows, earth):
    """SPEC: the uphill side's ditch, 4 wide along the field face (curtain and
    tower faces), stone-brick lined (floor and counterscarp). Its floor is at
    the back curtain's foot (g of the back row): the ground at the field
    face is 3-4 above it, so the ditch is 3-4 deep there (SPEC: 3) and the
    parapet stands walk + 1 - floor above its floor."""
    rx0, rx1, rz0, rz1 = V.RING
    floor = pads[(0, rows - 1)]
    solid = set()
    for b in info['towers'].values():
        solid |= {(x, z) for x in range(b[0], b[1] + 1) for z in range(b[2], b[3] + 1)}
    solid |= {(x, z) for x in range(rx0, rx1 + 1) for z in range(rz0, rz1 + 1)}
    cells = set()
    for x in range(rx0 - 8, rx1 + 9):
        for z in range(rz1 - 4, rz1 + 9):
            if (x, z) in solid:
                continue
            d = min((max(abs(x - sx), abs(z - sz)) for sx, sz in solid
                     if abs(x - sx) <= DITCH_W and abs(z - sz) <= DITCH_W), default=99)
            if d <= DITCH_W and z > rz1 - 3:
                cells.add((x, z))
    face = [nat[(x, rz1 + 1)] for x in range(rx0, rx1 + 1)]

    def dig():
        n = 0
        for x, z in cells:
            g = ground[(x, z)]
            earth['ditch_cut'] += max(0, nat[(x, z)] - floor)
            w.clear(x, floor, z, x, max(g, floor) + 2, z)
            for y in range(min(g, floor) - 1, floor - 1):
                if w.get(x, y, z) is None:
                    w.put(x, y, z, 'dirt')
            b = w.get(x, floor - 1, z)
            if b is None or b.name in V.TERRAIN or b.name == 'stone':
                w.put(x, floor - 1, z, DITCH_LINE)
                n += 1
            ground[(x, z)] = floor
        for x, z in cells:                     # counterscarp: face the higher ground
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q in cells or q in solid or q not in ground:
                    continue
                gq = ground[q]
                if gq > floor:
                    w.fill(q[0], floor, q[1], q[0], gq - 1, q[1], DITCH_LINE)
        return n
    own.run('ditch', dig)
    return dict(cells=cells, floor=floor, face=sum(face) / len(face),
                box=(min(x for x, _ in cells), max(x for x, _ in cells),
                     min(z for _, z in cells), max(z for _, z in cells)))


def outside(w, ground, own, info, nat, rows):
    gbox = info['gate']['box']
    g = V.plot_g(*V.GATE_PLOT)

    def approach():
        zend = S.ramp(w, ground, info['gate']['gate'][0], gbox[2] - 1, g, width=V.RAMP_W,
                      path_to=SITE[2] + 2)
        return zend
    info['approach_z'] = own.run('site', approach)
    rx0, rx1, rz0, rz1 = V.RING
    keep = (rx0 - 4, rx1 + 4, rz0 - 4, rz1 + 10)
    ax = info['gate']['gate'][0]
    n, i = 0, 0
    while n < TREE_N and i < 2000:
        i += 1
        tx = SITE[0] + 3 + (i * 37) % (SITE[1] - SITE[0] - 6)
        tz = SITE[2] + 3 + (i * 53 + i * i * 7) % (SITE[3] - SITE[2] - 6)
        if keep[0] - 3 <= tx <= keep[1] + 3 and keep[2] - 3 <= tz <= keep[3] + 3:
            continue
        if ax - 6 <= tx <= ax + V.RAMP_W + 6 and tz < rz0:
            continue
        gg = ground.get((tx, tz))
        b = w.get(tx, gg - 1, tz) if gg is not None else None
        if b is None or b.name != 'grass_block' or w.get(tx, gg, tz) is not None:
            continue
        if any(w.get(tx + dx, gg + 2, tz + dz) is not None for dx in (-3, 0, 3)
               for dz in (-3, 0, 3)):
            continue
        S.tree(w, tx, gg, tz, trunk=4 + i % 2, r=2)
        n += 1
    # a few rock outcrops on the slope (stone showing through)
    for k in range(18):
        x = SITE[0] + 5 + (k * 29) % (SITE[1] - SITE[0] - 10)
        z = SITE[2] + 5 + (k * 41 + 13) % (SITE[3] - SITE[2] - 10)
        if keep[0] - 2 <= x <= keep[1] + 2 and keep[2] - 2 <= z <= keep[3] + 2:
            continue
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0)):
            gg = ground.get((x + dx, z + dz))
            b = w.get(x + dx, gg - 1, z + dz) if gg is not None else None
            if b is not None and b.name == 'grass_block' and w.get(x + dx, gg, z + dz) is None:
                w.put(x + dx, gg - 1, z + dz, 'stone' if (dx + dz + k) % 3 else 'coarse_dirt')


# ================================================================ build
def build(stage=1):
    reset_v10()
    w, nat, ground = build_site()
    own = V.Owner(w)
    earth = Counter()
    info = {'stage': stage}
    rows = ROWS_1 if stage == 1 else ROWS_2
    pm = stage_maps(rows)
    # pads by the rule, on the plots of this stage
    set_stage(rows, pm, {})
    pads, pad_rows, pad_fails = choose_pads(nat, pm)
    set_stage(rows, pm, pads)
    info.update(pads=pads, pad_rows=pad_rows, pad_fails=pad_fails, rows=rows, pm=pm)
    build_pads(w, nat, ground, pads, own, earth)
    # the ring: stage 1 directly; stage 2 = stage 1's ring, then grown uphill
    set_stage(ROWS_1, pm, pads)
    build_ring(w, ground, own, info, ROWS_1, pads)
    skip_boxes = list(info['towers'].values())
    if stage == 2:
        set_stage(ROWS_2, pm, pads)
        info['grow'] = grow_uphill(w, ground, own, info, pads, nat)
        info['new'] = build_ring_stage2(w, ground, own, info, pads, nat)
        skip_boxes = info['grow']['keep_boxes'] + list(info['new']['towers'].values()) + \
            [info['towers'][k] for k in info['towers'] if k.startswith(('corner_f', 'gate'))]
        info['skip_boxes'] = skip_boxes
    else:
        info['skip_boxes'] = skip_boxes
    set_stage(rows, pm, pads)
    build_modules(w, ground, own, info, pads, pm, skip_boxes)
    info['crossings'] = lanes(w, own, info, pads, rows, skip_boxes)
    dress(w, ground, own, info)
    tow = dict(info['towers']) if stage == 1 else dict(info['new']['towers'])
    if stage == 2:
        tow.update({f'kept{i}': b for i, b in enumerate(info['grow']['keep_boxes'])})
    if FLAT is None:
        info['ditch'] = ditch(w, nat, ground, own, dict(info, towers=tow), pads, rows, earth)
    else:
        info['ditch'] = dict(cells=set())
    outside(w, ground, own, info, nat, rows)
    # wall foundations: cut where the curtain / towers stand in the hill
    ix0, ix1, iz0, iz1 = ward_inner(rows)
    for (x, z), g in ground.items():
        inner = ix0 <= x <= ix1 and iz0 <= z <= iz1
        if inner or (x, z) in info['ditch']['cells']:
            continue
        if g < nat[(x, z)]:
            earth['wall_cut'] += nat[(x, z)] - g
    K.weather(w)
    info['earth'] = earth
    return w, nat, ground, info, own


# ================================================================ checks
def checks(w, info, own):
    """Hill checks: pads by the rule, neighbours, buildings inside their
    usable areas and on their pads (nothing floating, doors not buried),
    every crossing's stairs / ramp climbing in steps of at most 1, the walk
    continuous (steps of at most 1 between walk cells outside towers)."""
    fails = list(info['pad_fails'])
    notes = []
    pads = info['pads']
    for key in ('tall', 'workshop', 'kitchen', 'enchant', 'stable', 'fountain') + \
            tuple(k for k in STAGE2_CW if k in info):
        ps = V.plots_of(key)
        g = pads[ps[0]]
        ub = V.usable_box(key)
        blocks = [p for p, k in own.of.items() if k == key and w.get(*p) is not None
                  and p[1] >= g and not V.in_box(p[0], p[2], ub)
                  and p[1] < g + V.OVERHEAD]
        if blocks:
            fails.append(f'{key}: {len(blocks)} blocks at lane level outside its usable area')
        # floating: every building column inside the usable area that has a
        # block at g must stand on something at g - 1
        cols = {(x, z) for (x, y, z), k in own.of.items() if k == key and y == g
                and w.get(x, y, z) is not None and V.in_box(x, z, ub)}
        fl = [c for c in cols if w.get(c[0], g - 1, c[1]) is None]
        if fl:
            fails.append(f'{key}: {len(fl)} columns float over the pad {fl[:3]}')
    # doors: the cell in front of every door at its level is passable and floored
    for (x, y, z), b in w.items():
        if not b.name.endswith('_door') or b.get('half') != 'lower':
            continue
        f = b.get('facing')
        dx, dz = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[f]
        ok = False
        for s in (1, -1):
            qx, qz = x + s * dx, z + s * dz
            if R.passable(w, (qx, y, qz)) and R.passable(w, (qx, y + 1, qz)):
                below = w.get(qx, y - 1, qz)
                if below is not None or w.get(qx, y - 2, qz) is not None:
                    ok = True
        if not ok:
            fails.append(f'door at {(x, y, z)} facing {f}: blocked or over a drop')
    # crossings: walking surface along each flight / ramp changes by <= 1
    for c in info['crossings']:
        sx, sz = c['at']
        for x in range(sx - 2, sx + 2):
            prof = []
            for z in range(sz - 12, sz + 2):
                prof.append(surface(w, x, z, c['hi'] + 2))
            steps = [abs(a - b) for a, b in zip(prof, prof[1:]) if a is not None and b is not None]
            seg = prof[-8:] if c['kind'] != 'ramp' else prof[-12:]
            st = [abs(a - b) for a, b in zip(seg, seg[1:]) if a is not None and b is not None]
            if st and max(st) > 1:
                fails.append(f'crossing {c["at"]} ({c["kind"]}) column x {x}: jump '
                             f'{max(st)} in {seg}')
                break
        notes.append(f'crossing {c["at"]}: {c["kind"]} {c["lo"]} -> {c["hi"]}'
                     f'{" (" + c["route"] + ")" if c.get("route") else ""}')
    # walk: per side, the walking surface on row 1 changes by <= 1 between towers
    for side, sg in info['segs'].items():
        P, _ = K.frame(*V.side_cell(side), side)
        prev = None
        for u in range(sg[0][0], sg[-1][1] + 1):
            gs = next(g for u0, u1, g in sg if u0 <= u <= u1)
            x, z = P(u, 1)
            if any(V.in_box(x, z, b) for b in info['skip_boxes']) or \
                    any(V.in_box(x, z, b) for b in info['towers'].values()):
                prev = None
                continue
            s = surface(w, x, z, gs + K.WALL_WALK + 3)
            if prev is not None and s is not None and abs(s - prev) > 1 and \
                    not (info['stage'] == 2 and side == 'back'):
                fails.append(f'walk {side} u {u}: jump {prev} -> {s}')
            prev = s
    return fails, notes


def surface(w, x, z, ytop):
    """Walking surface (half blocks as .5) of column (x, z) below ytop."""
    for y in range(ytop, -10, -1):
        b = w.get(x, y, z)
        if b is None or b.name in (RAIL, 'lantern', 'oak_fence', 'torch'):
            continue
        if b.name.endswith('slab') and b.get('half', 'bottom') == 'bottom':
            return y + 0.5
        if b.name.endswith('stairs'):
            return y + 0.5
        return y + 1
    return None


# ================================================================ counting
CATS = [   # (category, owner keys)
    ('Curtain (incl. its plinth / foundation)', ('curtain',)),
    ('Gatehouse', ('gate',)),
    ('Corner towers (4)', ('corner',)),
    ('Seam towers, mid-side (v10)', ('seam',)),
    ('Mid-wall towers where the walk steps 6 (new)', ('midtower',)),
    ('Walk stairs (steps of 3 on the walk)', ('walkstair',)),
    ('Retaining faces in the lanes', ('retain',)),
    ('Lane railings (stone-brick wall)', ('rail',)),
    ('Lane stairs, ramps, raised crossings', ('lanestair',)),
    ('Ditch lining', ('ditch',)),
    ('Plot pads (v10: cobble plinths)', ('pads',)),
    ('Old back curtain changes (stage 2)', ('kept',)),
    ('Buildings + plot dressing (8 built plots, stakes, court)',
     ('tall', 'workshop', 'kitchen', 'enchant', 'stable', 'fountain', 'court', 'yard')),
    ('Stage-2 modules', tuple(STAGE2_CW)),
    ('Open-plot stakes', ('open',)),
]


def cat_counts(w, own):
    def owner(p):
        k = own.of.get(p)
        if k is None:
            return None
        if k.startswith('open'):
            return 'open'
        if k.startswith(('corner_', 'seam_')):
            return k.split('_')[0]
        return k
    per = Counter()
    for (x, y, z), b in w.items():
        if b.name in K.TERRAIN or b.name == 'gravel':
            continue
        if b.name.endswith('_door') and b.get('half') == 'upper':
            continue
        k = owner((x, y, z))
        if k is None:
            continue
        for name, keys in CATS:
            if k in keys:
                per[name] += 1
                break
    return per


def flat_v10():
    """vision.py v10 as built (flat pads at 9 on the crowned hill), for the
    cost comparison and the side-by-side render."""
    reset_v10()
    w, ground, info, own = V.build()
    for (x, y, z), k in list(own.of.items()):
        if k.startswith('seam_'):
            own.of[(x, y, z)] = 'seam'
        elif k.startswith('corner_'):
            own.of[(x, y, z)] = 'corner'
        elif k in ('farm', 'site'):
            own.of.pop((x, y, z))
    nat = {}
    for k, v in V.HILL.items():
        setattr(S, k, v)
    cut = 0
    gx0, gx1, gz0, gz1 = V.GRID
    for x in range(gx0 + 2, gx1 - 1):
        for z in range(gz0 + 2, gz1 - 1):
            cut += max(0, S.natural_ground(x, z) - V.PAD_G)
    return w, info, own, cut


# ================================================================ labels + renders
def plot_pt(p, lx=8.0, lz=8.0, dy=0.0):
    x0, _, z0, _ = V.plot_box(*p)
    return (x0 + lx, V.plot_g(*p) + dy, z0 + lz)


def iso_labels(info, w):
    pads = info['pads']
    cr = {c['at']: c for c in info['crossings']}
    seams = info['seams']
    mid = [t for t in seams if t['kind'] == 'midtower']
    ml = next(t for t in mid if t['side'] == 'left')
    ws = next(s for s in info['walk_stairs'] if s['side'] == 'left')
    wsf = next(s for s in info['walk_stairs'] if s['side'] == 'front')
    st = info['stable']
    r40 = cr[(56, 40)]['ramp']
    r72 = cr[(72, 40)]['ramp']
    f6 = cr[(40, 72)]['flight']
    s3 = cr[(40, 40)]
    fl = info['corner_fl']
    labs = [
        L(f'Row 1 pads at {pads[(0, 0)]} (the first pad)', plot_pt((0, 0)), 'left'),
        L(f'Row 2 pads at {pads[(0, 1)]} (+3)', plot_pt((0, 1)), 'left'),
        L(f'Row 3 pads at {pads[(0, 2)]} (+3)', plot_pt((0, 2), 12, 12), 'left'),
        L(f'Row 4 pads at {pads[(0, 3)]} (+6: one storey)', plot_pt((2, 3), 12, 10), 'left'),
        L('Retaining face on the seam: stone bricks, cobble foot; railing + 1-wide path on top',
          (34.5, pads[(0, 1)] - 1.5, 40.0), 'left'),
        L('3 step: 3 stairs + landing in the lane crossing', (40.0, s3['lo'] + 1.5, 38.5),
          'left'),
        L('6 step: flight of 6 in the uphill lane, crossing raised, 2-wide side flights',
          (f6[0] + 2.0, (pads[(0, 2)] + pads[(0, 3)]) / 2, f6[2] + 3.0), 'left'),
        L(f'Mid-wall tower: the walk steps 6 ({ml["ga"] + 6} -> {ml["gb"] + 6})',
          ml['at'], 'left'),
        L('Walk stair: the walk steps 3 at the seam', (ws['cells'][2][0] + 0.5,
                                                      ws['cells'][2][1] + 1, ws['cells'][2][2]),
          'left'),
        L('Corner tower on its cobble plinth where the hill falls away',
          (fl['box'][0] + 0.0, pads[(0, 0)] - 1.5, fl['box'][2] + 2.5), 'left'),
        L('Main route: slab ramp (6 long per 3) up to the fountain plot',
          (r40[0] + 2.0, pads[(1, 0)] + 1.5, r40[2] + 3.0), 'right'),
        L('Horse route: ramp beside the gate court up to the paddock lane',
          (r72[0] + 1.0, pads[(2, 0)] + 1.5, r72[2] + 2.0), 'right'),
        L('Front walk steps 3 behind the gatehouse (stable plot is 3 higher)',
          (wsf['cells'][2][0] + 0.5, wsf['cells'][2][1] + 1, wsf['cells'][2][2]), 'right'),
        L(f'Stable + paddock: 2-plot module, one level ({pads[(3, 0)]})', st['pt'](st['tree']),
          'right'),
        L(f'Gate court at {pads[(2, 0)]}', info['court']['path'], 'right'),
        L(f'Tall tower house at {pads[(2, 2)]}', (info['tall']['box'][0] + 4,
                                                  info['tall']['top'] + 0.5,
                                                  info['tall']['box'][2]), 'right'),
        L(f'Enchanting tower at {pads[(1, 3)]}', info['enchant']['at']((V.ET.XM + 0.5,
                                                                         V.EJ.J.TOP + 2,
                                                                         V.ET.Z0 + 2)), 'right'),
    ]
    return labs


def rear_labels(info):
    pads = info['pads']
    d = info['ditch']
    rx0, rx1, rz0, rz1 = V.RING
    sb = next(t for t in info['seams'] if t['side'] == 'back')
    mr = next(t for t in info['seams'] if t['kind'] == 'midtower' and t['side'] == 'right')
    walk = pads[(0, 3)] + K.WALL_WALK
    xm = 72.5
    return [
        L(f'Ditch, 4 wide, stone-brick lined: floor at the wall foot ({d["floor"]}), '
          f'ground outside ~{d["face"]:.0f}', (xm, d['floor'] + 0.2, rz1 + 3.5), 'right'),
        L(f'Back walk at {walk}: parapet {walk + 2 - d["floor"]} above the ditch floor',
          (xm + 1, walk + 1.5, rz1 + 0.0), 'right'),
        L('Counterscarp: the hill faced in stone bricks', (xm - 6, d['floor'] + 1.5,
                                                           rz1 + 1 + DITCH_W + 0.0), 'right'),
        L('Back seam tower (v10)', sb['at'], 'left'),
        L(f'Mid-wall tower, right side: walk {mr["ga"] + 6} -> {mr["gb"] + 6}', mr['at'],
          'left'),
        L(f'Right walk: {", ".join(str(s[2] + 6) for s in info["segs"]["right"])} by row',
          (rx1 + 0.0, info['segs']['right'][1][2] + 7.5, 46.5), 'left'),
        L('Hill rising on behind the ward (room for the next row)', (60.5, info['ground_at'](
            60, 110), 110.5), 'right'),
    ]


def grown_labels(info, w):
    """Points on faces seen from the back left (-x and +z faces, tops)."""
    pads = info['pads']
    gr = info['grow']
    new = info['new']
    d = info['ditch']
    cr = {c['at']: c for c in info['crossings']}
    f6 = cr[(40, 88)]['flight']
    ob = info['corner_bl']
    nb = new['corner_bl']
    sb = new['seam_back']
    lo = info['lodge']['pt']
    walk = pads[(0, 4)] + K.WALL_WALK
    return [
        L(f'New row 5, pads at {pads[(0, 4)]} (+6): the back pushed out one plot row (16)',
          plot_pt((0, 4), 14, 4), 'left'),
        L('Old back curtain cut down to the new pad: now the retaining wall, railing on top',
          (36.5, gr['g_new'] + 0.6, gr['seam'] + 0.5), 'left'),
        L(f'Old corner tower kept: the side walk steps 6 here ({walk - 6} -> {walk}, '
          'onto its deck)', (ob['box'][0] + 0.0, ob['top'] - 4, (ob['box'][2] + ob['box'][3]) / 2),
          'left'),
        L('6 step into the new row: flight of 6, raised crossing',
          (f6[0] + 1.0, pads[(0, 3)] + 3.0, f6[3] + 1.0), 'left'),
        L(f'New back wall, walk at {walk}; new corner tower', (nb['box'][0] + 0.0, nb['top'] - 3,
                                                              (nb['box'][2] + nb['box'][3]) / 2),
          'left'),
        L(f'Ditch moved to the new back face (floor {d["floor"]})',
          (d['box'][0] + 14.5, d['floor'] + 0.2, d['box'][3] - 1.5), 'right'),
        L('New back seam tower', (sb['box'][1] - 1.5, sb['top'] - 3, sb['box'][3] + 1.0),
          'right'),
        L('Lodging (tall tower house), row 5', lo((7.5, 22.0, 13.0)), 'right'),
        L('Crop farm (farm_kit), row 5', info['crop']['pt']((6.0, 0.6, 6.0)), 'right'),
    ]


def side_labels(info):
    pads = info['pads']
    rx0, rx1, rz0, rz1 = V.RING
    labs = []
    for j, (u0, u1, g) in enumerate(info['segs']['right']):
        z = rz0 + (u0 + u1) / 2
        labs.append(L(f'Row {j + 1}: pad {pads[(3, j)]}, walk {g + 6}', (rx1 + 1, g + 6.5, z),
                      'left' if j < 2 else 'right'))
    for t in info['seams']:
        if t['side'] == 'right':
            what = 'mid-wall tower (walk steps 6)' if t['kind'] == 'midtower' else \
                'seam tower (v10), walk stair beside it'
            labs.append(L(f'{what.capitalize()}', (rx1 + 3, t['top'] + 1,
                                                    (t['box'][2] + t['box'][3]) / 2 + 0.5),
                          'right' if t['kind'] == 'midtower' else 'left'))
    labs.append(L('Ditch on the uphill side', (rx1 + 1, info['ditch']['floor'] + 0.5,
                                               rz1 + 3.5), 'right'))
    labs.append(L('Plinth + batter where the hill falls away', (rx1 + 1, pads[(3, 0)] - 2,
                                                                 30.5), 'left'))
    return labs


def section_labels(info):
    pads = info['pads']
    cr = {c['at']: c for c in info['crossings']}
    out = []
    for at, c in sorted(cr.items()):
        if at[0] != 56:
            continue
        z = at[1]
        what = {'ramp': f'Slab ramp {c["lo"]} -> {c["hi"]} ({c.get("route")})',
                'stairs3': f'3 stairs + landing {c["lo"]} -> {c["hi"]}',
                'stairs6': f'Flight of 6 {c["lo"]} -> {c["hi"]}, crossing raised'}[c['kind']]
        zz = z - 5 if c['kind'] == 'ramp' else z - 4
        out.append(L(what, (55, (c['lo'] + c['hi']) / 2 + 0.5, zz), 'left' if z < 56 else
                    'right'))
    for j in range(info['rows']):
        out.append(L(f'Row {j + 1} pad {pads[(1, j)]}', (55, pads[(1, j)], 24 + 16 * j + 8),
                     'left' if j < 2 else 'right'))
    return out


def stack(paths, out, title, gap=24, horizontal=False, captions=None):
    ims = [Image.open(p).convert('RGB') for p in paths]
    head = 90
    cap = 64 if captions else 0
    if horizontal:
        H = max(i.height for i in ims) + head + cap + 2 * gap
        W = sum(i.width for i in ims) + gap * (len(ims) + 1)
    else:
        W = max(i.width for i in ims) + 2 * gap
        H = sum(i.height + cap for i in ims) + gap * (len(ims) + 1) + head
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((gap, gap), title, font=font(46), fill=INK)
    x, y = gap, head + gap
    for k, im in enumerate(ims):
        if captions:
            d.text((x + 10, y), captions[k], font=font(40), fill=INK)
        if horizontal:
            sheet.paste(im, (x, y + cap + (H - head - cap - 2 * gap - im.height)))
            x += im.width + gap
        else:
            sheet.paste(im, (x, y + cap))
            y += im.height + cap + gap
    sheet.save(out)
    print(f'wrote {out} {W}x{H}')


def level_baseline():
    """The same ward and code on level ground at 9 (no slope): the cost
    baseline for 'extra because of the hill'."""
    global FLAT
    FLAT = FIRST_PAD
    try:
        w0, _, _, info0, own0 = build(1)
    finally:
        FLAT = None
    return w0, info0, own0


def write_costs(info1, w1, own1, info2, w2, own2, flat, level):
    fw, finfo, fown, fcut = flat
    w0, info0, own0 = level
    c0 = cat_counts(w0, own0)
    c1 = cat_counts(w1, own1)
    c2 = cat_counts(w2, own2)
    cf = cat_counts(fw, fown)
    lines = ['| Category | Level ground (same ward at 9) | v10 as built (crowned hill) | '
             'Hill, stage 1 | Extra: hill - level | Hill, stage 2 |',
             '|---|---:|---:|---:|---:|---:|']
    tot = [0, 0, 0, 0]
    for name, _ in CATS:
        z, a, b, c = c0[name], cf[name], c1[name], c2[name]
        if not (z or a or b or c):
            continue
        lines.append(f'| {name} | {z:,} | {a:,} | {b:,} | {b - z:+,} | {c:,} |')
        for i, v in enumerate((z, a, b, c)):
            tot[i] += v
    lines.append(f'| **Total placed** | **{tot[0]:,}** | **{tot[1]:,}** | **{tot[2]:,}** | '
                 f'**{tot[2] - tot[0]:+,}** | **{tot[3]:,}** |')
    e1, e2 = info1['earth'], info2['earth']
    earth = ['| Earthworks (blocks of dirt / stone moved, not placed) | v10 as built | '
             'Hill, stage 1 | Hill, stage 2 |', '|---|---:|---:|---:|',
             f'| Pad cut (ground above the pads, dug out) | {fcut:,} | {e1["pad_cut"]:,} | '
             f'{e2["pad_cut"]:,} |',
             f'| Pad fill (dirt under the pads, low sides) | (cobble plinths, placed) '
             f'| {e1["pad_fill"]:,} | {e2["pad_fill"]:,} |',
             f'| Cut under the wall and towers (field side) | - | {e1["wall_cut"]:,} | '
             f'{e2["wall_cut"]:,} |',
             f'| Ditch cut | - | {e1["ditch_cut"]:,} | {e2["ditch_cut"]:,} |']
    md = '\n'.join(['## Placed blocks by category', '', *lines, '', '## Earthworks', '',
                    *earth, ''])
    with open(f'{OUT}/hill_costs.md', 'w') as f:
        f.write(md)
    print(md)
    return md


def main():
    w1, nat1, g1, info1, own1 = build(1)
    info1['ground_at'] = lambda x, z: g1[(x, z)]
    f1, n1 = checks(w1, info1, own1)
    print('pads (plots, key, low, high, pad, cut, fill):')
    for r in info1['pad_rows']:
        print('  ', r)
    for n in n1:
        print('note:', n)
    print('walk stairs:', [(s['side'], s['lo'], s['hi'], s['tower']) for s in
                           info1['walk_stairs']])
    print('seam towers:', [(t['side'], t['u'], t['kind'], t['ga'], t['gb'], t['n'])
                           for t in info1['seams']])
    print('ditch:', info1['ditch']['floor'], round(info1['ditch']['face'], 1),
          len(info1['ditch']['cells']))
    print('stage 1 checks:', 'ALL OK' if not f1 else 'FAIL\n  ' + '\n  '.join(f1))
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    set_stage(ROWS_1, info1['pm'], info1['pads'])
    clip = ISO_CLIP
    if '--check' not in sys.argv:
        render(w1, iso('front-left', pitch=PITCH), f'{OUT}/hill_iso.png',
               labels=iso_labels(info1, w1), scale=SCALE, clip=clip,
               style=Style(label_size=LABEL),
               title='The v10 ward on a hill: plots stepped 9 / 12 / 15 / 21 toward the back '
                     '(uphill growth rules)')
        rz1 = V.RING[3]
        render(w1, iso('back-right', yaw=REAR_YAW, pitch=REAR_PITCH), f'{OUT}/hill_rear.png',
               labels=rear_labels(info1), scale=SCALE, clip=REAR_CLIP,
               style=Style(label_size=LABEL),
               title='From uphill (back right): the ditch on the weak side')
        render(w1, ortho('right'), f'{OUT}/_tiles/side_elev.png', labels=side_labels(info1),
               scale=SIDE_SCALE, clip={'x': (40, V.RING[1] + 6), 'z': (2, rz1 + 14)},
               style=Style(label_size=LABEL))
        render(w1, ortho('right'), f'{OUT}/_tiles/side_sect.png',
               labels=section_labels(info1), scale=SIDE_SCALE,
               clip={'x': (24, 55), 'z': (14, rz1 + 8), 'y': (-5, None)},
               style=Style(label_size=LABEL))
        stack([f'{OUT}/_tiles/side_elev.png', f'{OUT}/_tiles/side_sect.png'],
              f'{OUT}/hill_side.png',
              'Side elevation from the right (uphill to the right), and a section through '
              'the central lane (x 55)',
              captions=['Right side: the walk steps with the plots behind it',
                        'Section at x 55: the lane between plot columns 2 and 3'])
    w2, nat2, g2, info2, own2 = build(2)
    f2, n2 = checks(w2, info2, own2)
    print('stage 2 pads:', sorted(info2['pads'].items()))
    print('stage 2 grow:', {k: v for k, v in info2['grow'].items() if k != 'keep_boxes'})
    for n in n2:
        print('note2:', n)
    print('stage 2 checks:', 'ALL OK' if not f2 else 'FAIL\n  ' + '\n  '.join(f2))
    set_stage(ROWS_2, info2['pm'], info2['pads'])
    if '--check' not in sys.argv:
        render(w2, iso('back-left', pitch=GROWN_PITCH), f'{OUT}/hill_grown_iso.png',
               labels=grown_labels(info2, w2), scale=SCALE, clip=GROWN_CLIP,
               style=Style(label_size=LABEL),
               title='Stage 2, grown uphill (from the back left): row 5 at 27; built on open '
                     'plots: store house, lava house, bee garden, lodging, crop farm')
    flat = flat_v10()
    if '--check' not in sys.argv:
        render(flat[0], iso('front-left', pitch=PITCH), f'{OUT}/_tiles/cmp_flat.png',
               scale=COMPARE_SCALE)
        render(w1, iso('front-left', pitch=PITCH), f'{OUT}/_tiles/cmp_hill.png',
               scale=COMPARE_SCALE, clip=clip)
        stack([f'{OUT}/_tiles/cmp_flat.png', f'{OUT}/_tiles/cmp_hill.png'],
              f'{OUT}/hill_compare.png', 'Same ward, same camera and scale: flat v10 (left) '
              'and on the hill, stage 1 (right)', horizontal=True,
              captions=['Flat v10: one pad at 9', 'Hill: pads 9 / 12 / 15 / 21'])
    write_costs(info1, w1, own1, info2, w2, own2, flat, level_baseline())
    reset_v10()
    return info1, info2


if __name__ == '__main__':
    main()
