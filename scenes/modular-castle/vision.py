"""Modular castle: the vision. One walled ward on the shared hill.

v4 layout (Derek: "an outer wall with towers, then the interior buildings
can just have space between them"; "don't keep tearing down wall towers").
Connection rules: /mnt/project-files/modular-castle/connections/
connections_and_foundations.md (v4), summarised in catalog.md. One ward of
3 x 3 cells (48 x 48 to the curtain's outer faces) on the hill's crown; the
curtain runs in the wall cells' outer edge rows (no inner rail) with a 7 x 7
corner tower at every corner (local -3..3) and NO interval towers (towers may
be up to 48 apart); the gatehouse is in the front-middle cell, facing
downhill. Each side's curtain has one g, so it steps only inside the corner
towers. Inside, three free-standing buildings with gaps of 4 or more (6 or
more along the main route) and 3 or more from the curtain and the towers'
proud rows; the short tower house is WALL-ATTACHED (Derek: "the short tower
house connected to the outer wall"): built into the back curtain at the
curtain's g 3, so its first floor (9) is the back walk, which runs through
it (kit.wall_tower_house; catalog "Wall-attached buildings"). Outside: the
approach ramp, one crop-farm module from farm_kit.py by the gate road, and
the next growth step staked out: the left side pushed out 32.

Cell map (cells (i, j), x = 8 + 16 i, z = 8 + 16 j; front, downhill, at the
bottom; g = curtain level per side):

          new BL - - - - - BL corner -- SHORT TOWER HOUSE in the back curtain - BR corner
          :  (staked)      | low court          lean-to                        |
    j=2   :  push the      left g 9   tall tower house (crown) chapel  | right g 9
          :  left side     |  well                                     |
    j=1   :  out 32        |  kitchen garden  route  great hall        |
          new FL - - - - - FL corner -- front g 9 -- GATEHOUSE (2,1) -- FR corner
    j=0                    crop farm             approach ramp
         i=-1   i=0         i=1        i=2        i=3

Everything here is a PROPOSAL; every number is ESTIMATE unless marked USER.

    python -m blockrender scenes/modular-castle/vision.py

Writes out/vision_iso.png (main view, labelled), out/vision_rear.png,
out/vision_styles.png (style sheet incl. curtain pieces), out/vision_gatehouse.png,
out/vision_towers.png and out/vision_wallhouse.png (close-ups), and
out/vision_materials.md.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                       # noqa: E402
import farm_kit as F                          # noqa: E402
import kit as K                               # noqa: E402
from blockrender import World, render, iso, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

# ---------------------------------------------------------------- ward (ESTIMATE)
WARD = (1, 3, 1, 3)         # cells i0..i1, j0..j1: 3 x 3 cells = 48 x 48 (ESTIMATE)
GATE_CELL = (2, 1)          # spec: one wall-cell segment, front middle, faces downhill
# Curtain g per segment (spec v4: neighbours differ by 0 or 6, the step inside
# a tower). With corner towers only, every segment of a side shares one g and
# the sides step only inside the corner towers. Index = cell along the side
# (i for front/back, j for left/right).
WALL_G = {
    'front': {1: 9, 2: 9, 3: 9},     # ESTIMATE: front edge ground 5..9
    'left': {1: 9, 2: 9, 3: 9},      # ESTIMATE: one g; over the crown (ground up to 14
                                     # under the wall) the curtain is cut in and retains
                                     # the yard up to the walk (spec section 7)
    'right': {1: 9, 2: 9, 3: 9},     # ESTIMATE: right edge ground 2..10
    'back': {1: 3, 2: 3, 3: 3},      # ESTIMATE: back edge ground 2..4: down 6, steps in
}                                    # the back corner towers
# No interval towers: v4 allows 48 between towers, so a 3 x 3 ring has corner
# towers only (interval towers come in when a side grows past 48).
# Corner towers: key -> (walls [(cell, side, end)], storeys, colourway)
CORNERS = {
    'fl': ([((1, 1), 'front', 'start'), ((1, 1), 'left', 'start')], 2, 'light'),
    'fr': ([((3, 1), 'front', 'end'), ((3, 1), 'right', 'start')], 2, 'dark'),
    'br': ([((3, 3), 'back', 'end'), ((3, 3), 'right', 'end')], 3, 'light'),
    'bl': ([((1, 3), 'back', 'start'), ((1, 3), 'left', 'end')], 3, 'dark'),
}
CURTAIN_CW = 'light'        # one colourway for the whole curtain ring (diorite coping)
GATE_CW = 'light'

# Buildings: key -> (name, style, (x0, z0) footprint corner, g, colourway, foundation)
BUILDINGS = {
    'tall': ('Tall tower house', 'tower house', (40, 48), 15, 'light', 'plinth'),
    'short': ('Short tower house', 'tower house', None, 3, 'dark', 'wall'),
    'hall': ('Great hall', 'great hall', (53, 35), 13, 'dark', 'split'),
    'chapel': ('Chapel', 'chapel', (52, 48), 13, 'light', 'plinth'),
}
# Wall-attached (catalog "Wall-attached buildings"): key -> (wall cell, side, u0,
# mode, ground door wall). The short tower house is built INTO the back curtain
# (its back wall is the field face) at local u 10..17 of cell (1, 3), x 34..41,
# z 64..71: g = the back curtain's g 3, so its first floor (9) is the back walk
# and the walk passes through it. Back, not left: the left side is the one
# staked to be pushed out (its curtain comes down). (ESTIMATE)
ATTACHED = {'short': ((1, 3), 'back', 10, 'into', '-x')}
LOW_COURT = (28, 33, 64, 68)    # ESTIMATE: one court at the back curtain's g 3 for the BL
                                # corner door and the tower house's -x ground door
LOW_STEPS = (29, 31, 63)        # ESTIMATE: 3-wide flight from it up into the ward (-z)
GARDEN = (30, 37, 34, 41, 12)   # ESTIMATE: kitchen garden on the short house's old plot
APRON = 1                   # foundation pad 1 wider than the footprint (spec margin 2
                            # incl. buttresses / retaining wall)
GAP_MIN, GAP_ROUTE, GAP_WALL = 4, 6, 3     # spec gaps
GATE_COURT = (43, 51, 30, 32)   # cut pad behind the gate passage, at the gate's g
WELL = (35, 44, 14)         # well corner (x, z) and its pad level
LEAN_TO = (45, 51, 65, 67, 5)   # ESTIMATE: lean-to against the back curtain (inner face
                                # z 68): x0, x1, z0, z1, floor; not on the left side, which
                                # is the one staked to be pushed out; clear of door lanes;
                                # 3 right of the wall-attached tower house
FARM = ('crop', 28, 1, 4, 'dark')   # farm_kit module, corner (x, z), g, colourway
PUSH_SIDE = 'left'          # spec v4 growth: push one side out ...
PUSH = 32                   # ... by whole cells, usually 2 (= 32); staked, not built
STAKE_EVERY = 8             # cosmetic: a stake post every 8 along the new field faces
SITE_X0 = -14               # site ground extended left so the staked push fits
RAMP_W = 3
DOOR_COURT = (3, 5)         # spec: 3 clear rows (local 3..5) in front of tower doors

# ---------------------------------------------------------------- render settings
SCALE = 20                  # px per block, main and rear views
MAIN_PITCH = 48             # main view looks down a little more than iso, into the ward
MAIN_CLIP = {'x': (SITE_X0, 79), 'z': (0, 79)}
REAR_CLIP = {'x': (16, 79), 'z': (16, 79)}
CLOSE_SCALE = 28            # px per block, close-ups
PAD = 2                     # grass round each style-sheet module
TILE_W = 1500               # style-sheet tile width, px (2 columns)
TILE_RENDER = 2600          # tile render long side before it is scaled to TILE_W
TILE_LABEL = 40             # tile label font size before scaling
OUT = 'out'


def cell(i, j):
    x0, _, z0, _ = S.cell(i, j)
    return x0, z0


def pal(cw):
    return K.PALETTES[cw]


def bbox_of(key):
    """Ground footprint (x0, x1, z0, z1) of a building (buttresses included)."""
    if key in ATTACHED:
        c, side, u0, mode, _ = ATTACHED[key]
        size = K.SHORT if key == 'short' else K.TALL
        return K.wall_attached_box(*cell(*c), side, u0, size['W'], size['D'], mode)
    name, style, (x0, z0), g, cw, _ = BUILDINGS[key]
    if key == 'tall':
        return x0, x0 + K.TALL['W'] - 1, z0, z0 + K.TALL['D'] - 1
    if key == 'short':
        return x0, x0 + K.SHORT['W'] - 1, z0, z0 + K.SHORT['D'] - 1
    if key == 'hall':
        return x0, x0 + K.HALL_L - 1, z0 - 1, z0 + K.HALL_D
    return x0, x0 + K.NAVE[0] + K.CHAPEL_TOWER - 1, z0, z0 + K.NAVE[1] + 1


def gap(a, b):
    """Clear blocks between two boxes (the larger of the x and z gaps)."""
    dx = max(a[0] - b[1], b[0] - a[1]) - 1
    dz = max(a[2] - b[3], b[2] - a[3]) - 1
    return max(dx, dz)


class Owner:
    """Attribute every block to the module whose builder placed it last."""

    def __init__(self, w):
        self.w, self.of = w, {}

    def run(self, key, fn, *a, **k):
        before = dict(self.w.blocks)
        out = fn(*a, **k)
        for pos, b in self.w.blocks.items():
            if before.get(pos) is not b:
                self.of[pos] = key
        return out


def wall_segments():
    """[(cell, side, g)] for every curtain segment of the ward."""
    i0, i1, j0, j1 = WARD
    segs = []
    for i in range(i0, i1 + 1):
        segs.append(((i, j0), 'front', WALL_G['front'][i]))
        segs.append(((i, j1), 'back', WALL_G['back'][i]))
    for j in range(j0, j1 + 1):
        segs.append(((i0, j), 'left', WALL_G['left'][j]))
        segs.append(((i1, j), 'right', WALL_G['right'][j]))
    return segs


def seg_g(c, side):
    return WALL_G[side][c[0] if side in ('front', 'back') else c[1]]


def piece_boxes():
    boxes = {}
    for k, (walls, _, _) in CORNERS.items():
        c, side, end = walls[0]
        boxes[f'corner_{k}'] = K.corner_box(*cell(*c), side, end)
    boxes['gate'] = K.gatehouse_box(*cell(*GATE_CELL))
    for k, (c, side, u0, mode, _) in ATTACHED.items():
        if mode == 'into':                         # it replaces the curtain there
            boxes[k] = bbox_of(k)
    return boxes


def flight_up(w, ground, xs, z_edge, g):
    """Stair flight climbing +z from the natural ground onto a pad at level g
    whose front edge is z_edge (top step at z_edge - 1)."""
    for n in range(0, 13):
        if min(ground[(x, z_edge - n - 1)] for x in xs) >= g - n:
            break
    if n == 0:
        return
    K.flight(w, xs[0], xs[-1], z_edge - n, g - n, g, '+z')
    for k in range(n):
        for x in xs:
            ground[(x, z_edge - n + k)] = g - n + k + 1


def climb(w, ground, xs, z, y, dz=1):
    """Stair flight from a pad at level y climbing +z (dz=-1: -z) into the
    rising natural ground, until it reaches the surface."""
    while max(ground[(x, z)] for x in xs) > y:
        for x in xs:
            gr = ground[(x, z)]
            w.clear(x, y, z, x, gr + 4, z)
            w.fill(x, min(gr, y) - 1, z, x, y - 1, z, K.BASE)
            w.put(x, y, z, K.TRIM_STAIRS, facing='+z' if dz > 0 else '-z')
            ground[(x, z)] = y + 1
        y += 1
        z += dz


def build_site():
    """castle_site's hill, with the ground extended left to SITE_X0 so the
    staked 32 push of the left side fits on it."""
    w, ground = S.build_site()
    for x in range(SITE_X0, S.SITE[0]):
        for z in range(S.SITE[0], S.SITE[1] + 1):
            g = S.natural_ground(x, z)
            ground[(x, z)] = g
            S._column(w, x, z, g)
    return w, ground


def stake_push(w, ground):
    """Stake the next growth step (spec v4 section 5): the left side pushed
    out PUSH. Dashed strips where the lengthened front and back curtains and
    the new left curtain will stand, dashed 7 x 7 outlines with fence posts
    for the two new corner towers, posts on the cell seams. The old left
    curtain then comes down; the old FL / BL corner towers stay as mid-wall
    towers (48 and 32 from their neighbours)."""
    i0, i1, j0, j1 = WARD
    X0 = S.cell(i0, j0)[0] - PUSH                  # new left field face
    Z0, Z1 = S.cell(i0, j0)[2], S.cell(i1, j1)[3]
    lo, hi = -K.CORNER_OUT, K.CORNER_IN
    old_l = S.cell(i0, j0)[0] + lo                 # old corner towers start here
    T = K.WALL_THICK

    def mark(x, z, post=False):
        g = ground.get((x, z))
        if g is None:
            return
        b = w.get(x, g - 1, z)
        if b is None or b.name not in ('grass_block', S.GRID_MARK) or w.get(x, g, z) is not None:
            return
        w.put(x, g - 1, z, S.GRID_MARK)
        if post:
            w.put(x, g, z, 'oak_fence')
            w.put(x, g + 1, z, 'oak_fence')
    strip = set()
    for x in range(X0 + hi + 1, old_l):            # lengthened front + back curtains
        for d in range(T):
            strip |= {(x, Z0 + d), (x, Z1 - d)}
    for z in range(Z0 + hi + 1, Z1 - hi):          # new left curtain
        for d in range(T):
            strip.add((X0 + d, z))
    for x, z in strip:
        mark(x, z)
    towers = []
    for zc in (Z0, Z1):                            # new corner towers, local -3..3
        tx0, tx1 = X0 + lo, X0 + hi
        tz0, tz1 = (zc + lo, zc + hi) if zc == Z0 else (zc - hi, zc - lo)
        towers.append((tx0, tx1, tz0, tz1))
        for x, z in K.perimeter(tx0, tx1, tz0, tz1):
            corner = x in (tx0, tx1) and z in (tz0, tz1)
            mark(x, z, post=corner)
    for x in range(X0 + hi + STAKE_EVERY, old_l, STAKE_EVERY):   # posts on the field face
        for z in (Z0, Z1):
            mark(x, z, post=True)
    for z in range(Z0 + hi + STAKE_EVERY, Z1 - hi, STAKE_EVERY):
        mark(X0, z, post=True)
    return dict(X0=X0, towers=towers)


def build():
    w, ground = build_site()
    own = Owner(w)
    boxes = piece_boxes()
    skip = list(boxes.values())

    # ---- curtain ring, towers and gatehouse (each with its own foundation)
    cp = pal(CURTAIN_CW)
    curtain = {}
    for c, side, g in wall_segments():
        curtain[(c, side)] = own.run('curtain', K.curtain, w, *cell(*c), g, cp, side,
                                     skip=skip, ground=ground)
    gx0, gz0 = cell(*GATE_CELL)
    gbox = boxes['gate']
    gg = seg_g(GATE_CELL, 'front')
    own.run('gate', K.foundation, w, ground,
            [(x, z) for x in range(gbox[0], gbox[1] + 1) for z in range(gbox[2], gbox[3] + 1)],
            gg)
    info = {'gate': own.run('gate', K.gatehouse, w, gx0, gz0, gg, pal(GATE_CW)),
            'curtain': curtain}
    for k, (walls, n, cw) in CORNERS.items():
        ws = [(*cell(*c), side, end, seg_g(c, side)) for c, side, end in walls]
        info[f'corner_{k}'] = own.run(f'corner_{k}', K.corner_tower, w, ws, pal(cw), n=n,
                                      ground=ground)

    # ---- building pads (cut / split / plinth, spec table), then buildings
    for k, (name, style, _, g, cw, how) in BUILDINGS.items():
        if k in ATTACHED:                          # own foundation in wall_attached
            continue
        bx0, bx1, bz0, bz1 = bbox_of(k)
        own.run(k, S.plinth, w, ground, bx0 - APRON, bx1 + APRON, bz0 - APRON, bz1 + APRON,
                g, top='grass_block')
    B = {k: BUILDINGS[k] for k in BUILDINGS}
    (x, z), g, cw = B['tall'][2], B['tall'][3], B['tall'][4]
    info['tall'] = own.run('tall', K.tower_house, w, x - K.TOWER_OFF[0], z - K.TOWER_OFF[1],
                           g, pal(cw), K.TALL)
    c, side, u0, mode, door = ATTACHED['short']
    gw = seg_g(c, side)                            # the curtain's g there
    info['short'] = own.run('short', K.wall_tower_house, w, *cell(*c), side, u0, gw,
                            pal(B['short'][4]), K.SHORT, mode=mode, door=door,
                            ground=ground)
    assert info['short']['g'] == B['short'][3], 'BUILDINGS g must match the walk rule'
    (x, z), g, cw = B['hall'][2], B['hall'][3], B['hall'][4]
    info['hall'] = own.run('hall', K.great_hall, w, x - 1, z - 1, g, pal(cw), door='-x')
    (x, z), g, cw = B['chapel'][2], B['chapel'][3], B['chapel'][4]
    info['chapel'] = own.run('chapel', K.chapel, w, x - 1, z - 1, g, pal(cw))

    # ---- yard: door courts, gate court, steps, paths, well, lean-to, dressing
    def door_court(c, side, us, g):
        P, _ = K.frame(*cell(*c), side)
        pts = [P(u, d) for u in us for d in DOOR_COURT]
        cut_court(*K._bbox(pts), g)

    def cut_court(x0, x1, z0, z1, g):
        terrain = ('grass_block', 'dirt', 'stone')
        for x in range(x0 - 1, x1 + 2):            # only terrain is cut: turrets and
            for z in range(z0 - 1, z1 + 2):        # eaves overhead stay
                gr = ground.get((x, z))
                inside = x0 <= x <= x1 and z0 <= z <= z1
                for y in range(g, gr):
                    b = w.get(x, y, z)
                    if b is not None and b.name in terrain:
                        if inside:
                            w.remove(x, y, z)
                        else:
                            w.put(x, y, z, S.RETAIN)        # face the bank
                if inside:
                    if gr < g:
                        w.fill(x, gr - 1, z, x, g - 2, z, K.BASE)
                    w.put(x, g - 1, z, 'grass_block')
                    ground[(x, z)] = g

    def yard():
        # spec: keep 3 clear in front of tower doors; cut down to the door's g
        for k, (walls, _, _) in CORNERS.items():
            gb = min(seg_g(c, sd) for c, sd, _ in walls)
            c, sd, en = next((c, sd, en) for c, sd, en in walls if seg_g(c, sd) == gb)
            uf = K.CORNER_IN if en == 'start' else K.MOD_N - 1 - K.CORNER_IN
            st = 1 if en == 'start' else -1
            door_court(c, sd, (uf + st, uf + st * 3), gb)
        cx0, cx1, cz0, cz1 = GATE_COURT
        S.plinth(w, ground, cx0, cx1, cz0, cz1, gg, top='grass_block', buttress=0)
        climb(w, ground, range(46, 49), cz1 + 1, gg)
        # paths from the gate to every door (painted on grass)
        S.path(w, ground, [(46, 30), (46, 45)], width=3)
        S.path(w, ground, [(46, 45), (43, 46)], width=2)
        S.path(w, ground, [(46, 31), (33, 31), (33, 32)], width=2)    # to the garden
        S.path(w, ground, [(48, 38), (51, 38)], width=2)
        S.path(w, ground, [(48, 46), (55, 46), (55, 47)], width=2)
        S.path(w, ground, [(38, 45), (39, 45)], width=2)
        # steps up onto the building pads where a path meets a pad edge
        # kitchen garden on the short tower house's old plot
        gx0, gx1, gz0, gz1, gg_ = GARDEN
        S.plinth(w, ground, gx0 - APRON, gx1 + APRON, gz0 - APRON, gz1 + APRON, gg_,
                 top='grass_block', buttress=0)
        K.garden(w, gx0, gx1, gz0, gz1, gg_)
        flight_up(w, ground, (33, 34), gz0 - APRON, gg_)
        # low court at the back curtain's g for the BL corner door and the
        # wall-attached tower house's ground door, with a flight up to the ward
        sg = BUILDINGS['short'][3]
        cut_court(*LOW_COURT, sg)
        sx0, sx1, sz0 = LOW_STEPS
        climb(w, ground, range(sx0, sx1 + 1), sz0, sg, dz=-1)
        S.path(w, ground, [(38, 45), (30, 45), (30, 52)], width=2)
        flight_up(w, ground, (43, 44), BUILDINGS['tall'][2][1] - APRON, BUILDINGS['tall'][3])
        flight_up(w, ground, (55,), BUILDINGS['chapel'][2][1] + 2 - APRON,
                  BUILDINGS['chapel'][3])
        # well on a small pad between the two tower houses
        wx, wz, wg = WELL
        S.plinth(w, ground, wx, wx + 2, wz, wz + 2, wg, top='grass_block', buttress=0)
        K.well(w, wx, wz, wg)
        # lean-to against the back curtain (spec: roof below the walk, g + 6)
        lx0, lx1, lz0, lz1, lg = LEAN_TO
        S.plinth(w, ground, lx0, lx1, lz0, lz1, lg, top='grass_block', buttress=0)
        for x in range(lx0, lx1 + 1):              # mono-pitch slate roof, high side on
            for z in range(lz0, lz1 + 1):          # the wall, top lg + 3 = 8 < walk 9
                y = lg + 2 + (1 if z > lz0 else 0)
                if z == lz1:
                    w.put(x, y, z, K.SLATE)
                else:
                    w.put(x, y, z, K.ROOF, facing='+z')
        for x in (lx0, (lx0 + lx1) // 2, lx1):
            w.fill(x, lg, lz0, x, lg + 1, lz0, 'oak_fence')
        K.stores(w, lx0 + 1, lz1 - 1, lg, ['HhB.', 'Hhb.'])
        K.stores(w, lx1 - 2, lz1 - 1, lg, ['bH', '.H'])
        # lantern posts along the main route (subtle light)
        for x, z in ((45, 36), (50, 36), (45, 44), (50, 44), (52, 46)):
            if w.get(x, ground[(x, z)], z) is None:
                K.lantern_post(w, x, ground[(x, z)], z)
        for x, z in ((62, 46), (31, 47), (34, 50)):
            if w.get(x, ground[(x, z)], z) is None:
                w.put(x, ground[(x, z)], z, 'barrel')
        w.put(37, ground[(37, 47)], 47, 'hay_block')
    own.run('yard', yard)

    # ---- outside: approach ramp, farm module, staked next ward, trees
    def outside():
        zr = gbox[2] - 1
        zend = S.ramp(w, ground, 46, zr, gg, width=RAMP_W, path_to=0)
        for x in (45, 46 + RAMP_W):
            for z in (zend - 1, 6):
                g = ground[(x, z)]
                if w.get(x, g, z) is None:
                    K.lantern_post(w, x, g, z)
        info['push'] = stake_push(w, ground)
    own.run('site', outside)
    key, fx, fz, fg, fcw = FARM
    own.run('farm', S.plinth, w, ground, fx, fx + 15, fz, fz + 15, fg, top='grass_block')
    info['farm'] = own.run('farm', F.MODULES[key][0], w, fx, fz, fg, pal(fcw))
    S.trees(w, ground, keep_out=[(18, 77, 18, 77), (26, 51, 0, 18),
                                 (SITE_X0, 23, 18, 77)])
    K.weather(w)
    return w, ground, info, own


def check_gaps():
    """Spec gaps between the buildings, the gatehouse, the corner towers
    (their proud rows) and the curtain."""
    i0, i1, j0, j1 = WARD
    x0, _, z0, _ = S.cell(i0, j0)
    _, x1, _, z1 = S.cell(i1, j1)
    inner = (x0 + K.WALL_THICK - 1, x1 - K.WALL_THICK + 1, z0 + K.WALL_THICK - 1,
             z1 - K.WALL_THICK + 1)                      # the curtain's inner faces
    rows = []
    boxes = {k: bbox_of(k) for k in BUILDINGS}
    boxes['gate'] = K.gatehouse_box(*cell(*GATE_CELL))
    for k, (walls, _, _) in CORNERS.items():
        c, side, end = walls[0]
        boxes[f'corner_{k}'] = K.corner_box(*cell(*c), side, end)
    keys = list(boxes)
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            ka, kb = keys[a], keys[b]
            if not (ka in BUILDINGS or kb in BUILDINGS):
                continue
            rows.append((ka, kb, gap(boxes[ka], boxes[kb])))
    wall = {}
    for k in BUILDINGS:
        if k in ATTACHED:
            wall[k] = 'attached'                   # exception to the 3-gap rule
            continue
        bx0, bx1, bz0, bz1 = boxes[k]
        wall[k] = min(bx0 - inner[0], inner[1] - bx1, bz0 - inner[2], inner[3] - bz1) - 1
    return rows, wall


# ---------------------------------------------------------------- labels
ACCENT_RULE = {             # where each style puts its accents (for labels)
    'tower house': 'quoins + crown',
    'gatehouse': 'arch + machicolations',
    'great hall': 'bands + window surrounds',
    'chapel': 'base course + bell stage',
    'curtain': 'coping only',
    'corner tower': 'base batter + merlon caps',
}


def building_label(k, short=False):
    name, style, _, g, cw, _ = BUILDINGS[k]
    if short:
        return f'{name} ({cw})'
    return f'{name} - {cw}: {pal(cw)["a"]["short"]} {ACCENT_RULE[style]}'


def main_labels(info, ground):
    t, s, h, ch, gt = (info[k] for k in ('tall', 'short', 'hall', 'chapel', 'gate'))
    fl, fr = info['corner_fl'], info['corner_fr']
    c11 = info['curtain'][((1, 1), 'front')]
    c31 = info['curtain'][((3, 1), 'front')]
    c12 = info['curtain'][((1, 2), 'left')]
    push = info['push']
    nt = push['towers'][0]
    farm = info['farm']
    sb = bbox_of('short')
    X0 = push['X0']
    return [
        L('Corner tower 7 x 7 at local -3..3 (light): diorite base batter + merlon caps',
          (fl['box'][0] + 2, fl['top'] - 2, fl['box'][2]), 'left'),
        L('Curtain: 3 thick, walk at g+6, no inner rail, diorite coping only',
          (34.5, c11['walk'] + 2, 24), 'left'),
        L('Left curtain at one g: cut into the crown, retains the yard; no interval towers',
          (24, c12['walk'] - 1.5, 46.5), 'left'),
        L(f'Growth staked: left side pushed out {PUSH}; old left curtain comes down, '
          'its corner towers stay as mid-wall towers',
          (X0 + 1.5, ground[(X0 + 1, 52)] + 0.1, 52.5), 'left'),
        L('New corner tower staked (7 x 7)', ((nt[0] + nt[1]) / 2 + 0.5,
                                              ground[(nt[0] + 3, nt[2])] + 1, nt[2]), 'left'),
        L(building_label('short') + ', built into the back curtain',
          (sb[0], s['top'] - 2, sb[2] + 2), 'left'),
        L('Kitchen garden on the short tower house\'s old plot',
          (GARDEN[0] + 0.5, GARDEN[4] + 0.5, (GARDEN[2] + GARDEN[3]) / 2 + 0.5), 'left'),
        L(f'Crop farm module (farm_kit): outside the ward by the gate road',
          (farm['at'][0], farm['at'][1], farm['at'][2]) if farm.get('at') else (36, 6, 1),
          'left'),
        L('Approach ramp from the foot of the hill', (47.5, 6, 15), 'left'),
        L('Gatehouse (light): replaces one curtain segment, diorite arch + machicolations',
          (gt['box'][0] + 1.5, gt['TT'] + 1, gt['box'][2]), 'right'),
        L(building_label('tall'), (t['box'][0] + 4, t['top'] + 0.5, t['box'][2]), 'right'),
        L(building_label('chapel'), (ch['at'][0], ch['at'][1] + 1.5, ch['at'][2]), 'right'),
        L(building_label('hall'), (h['box'][0] + 6.5, BUILDINGS['hall'][3] + 9.5,
                                   h['box'][2]), 'right'),
        L('Main route from the gate: gaps 6+ along it, 4+ elsewhere',
          (47.5, ground[(47, 40)] + 0.1, 40.5), 'right'),
        L('Corner tower (dark): 48 to the next tower, so no interval towers',
          (fr['box'][0] + 3, fr['top'] - 2, fr['box'][2]), 'right'),
        L('Curtain plinth with batter on the slope',
          (63.5, c31['walk'] - 9, 24), 'right'),
    ]


def rear_labels(info, ground):
    """Points on faces seen from the back right (+x and +z faces)."""
    t, h, ch, sh = info['tall'], info['hall'], info['chapel'], info['short']
    br, bl = info['corner_br'], info['corner_bl']
    return [
        L('Corner tower (light), 3 storeys: back curtain g, side curtain g+6',
          (br['box'][1] + 1, br['top'] - 3, br['box'][2] + 3.5), 'right'),
        L('Back curtain 6 lower: steps inside the corner towers',
          (44.5, info['curtain'][((2, 3), 'back')]['walk'] + 1, 72), 'right'),
        L('Right curtain at one g, 48 between corner towers: no interval tower',
          (72, info['curtain'][((3, 2), 'right')]['walk'] - 2, 47.5), 'left'),
        L('Corner tower (dark), 3 storeys', (bl['box'][0] + 3.5, bl['top'] - 3,
                                             bl['box'][3] + 1), 'right'),
        L(building_label('tall', True), (t['box'][0] + 4, t['top'] - 4, t['box'][3] + 1),
          'left'),
        L('Short tower house (dark) built into the back curtain: its back wall is the '
          'field face', (sh['box'][0] + 2.5, sh['top'] - 4, sh['box'][3] + 1), 'right'),
        L(building_label('chapel', True), (ch['box'][1] + 1, BUILDINGS['chapel'][3] + 3, 56),
          'right'),
        L(building_label('hall', True), (h['box'][1] - 2, h['ridge'] - 1, h['box'][3]),
          'right'),
    ]


# ---------------------------------------------------------------- counting
MOD_NAMES = {
    'curtain': ('Curtain (all segments)', CURTAIN_CW),
    'gate': ('Gatehouse', GATE_CW),
    'corner_fl': ('Corner tower, front left', CORNERS['fl'][2]),
    'corner_fr': ('Corner tower, front right', CORNERS['fr'][2]),
    'corner_br': ('Corner tower, back right (3 storeys)', CORNERS['br'][2]),
    'corner_bl': ('Corner tower, back left (3 storeys)', CORNERS['bl'][2]),
    'tall': ('Tall tower house', BUILDINGS['tall'][4]),
    'short': ('Short tower house (in the back curtain)', BUILDINGS['short'][4]),
    'hall': ('Great hall', BUILDINGS['hall'][4]),
    'chapel': ('Chapel', BUILDINGS['chapel'][4]),
    'yard': ('Ward yard (gate court, low court, steps, well, garden, lean-to, dressing)',
             '-'),
    'farm': ('Crop farm module (outside)', FARM[4]),
    'site': ('Approach + stake (ramp, posts, staked push)', '-'),
}
RING = [k for k in MOD_NAMES if k == 'curtain' or k == 'gate' or k.startswith('corner')]


def materials_md(w, own):
    keys = list(MOD_NAMES)
    per = {k: K.count(w, keep=lambda x, y, z, k=k: own.of.get((x, y, z)) == k) for k in keys}
    tot = K.count(w, keep=lambda x, y, z: (x, y, z) in own.of)
    cols = [n for n, _ in K.GROUPS] + ['Dressing', 'Other', 'Total']
    rows = ['| Module | Colourway | ' + ' | '.join(cols) + ' |',
            '|---|---|' + '---:|' * len(cols)]
    sub = {c: 0 for c in cols}
    for k in keys:
        gr = K.grouped(per[k])
        name, cw = MOD_NAMES[k]
        rows.append(f'| {name} | {cw} | ' + ' | '.join(f'{gr[c]:,}' for c in cols) + ' |')
        if k in RING:
            for c in cols:
                sub[c] += gr[c]
    gt = K.grouped(tot)
    rows.append('| **Wall ring (curtain + towers + gatehouse)** | | ' +
                ' | '.join(f'**{sub[c]:,}**' for c in cols) + ' |')
    rows.append('| **Whole castle** | | ' + ' | '.join(f'**{gt[c]:,}**' for c in cols) + ' |')
    names = sorted(tot, key=lambda n: -tot[n])
    full = ['| Block | ' + ' | '.join(MOD_NAMES[k][0] for k in keys) + ' | Total |',
            '|---|' + '---:|' * (len(keys) + 1)]
    for n in names:
        full.append(f'| {n} | ' + ' | '.join(f'{per[k][n]:,}' if per[k][n] else '-'
                                             for k in keys) + f' | {tot[n]:,} |')
    md = ['# Modular castle vision: bill of materials', '',
          'Block counts for the walled ward (vision.py, layout v4: outer curtain with corner '
          'towers, free-standing buildings inside, the short tower house built into the back '
          'curtain), per module and in total. Terrain is '
          'excluded (natural stone, dirt, grass, paths, trees, farmland, crops, water). '
          'Each module includes its own foundation (plinth, cut facing, batter, '
          'buttresses). A door counts once. "Stone bricks (all kinds)" is plain + cracked '
          '+ mossy (about 70 / 18 / 12). "Dressing" is hay, barrels, fences, lanterns, '
          'torches, banners, the well roof and ladders. The farm module\'s own extras '
          '(composters, animals, flowers ...) are in "Other". All sizes are proposals '
          '(ESTIMATE).', '',
          '\n'.join(rows), '', '## Every block', '', '\n'.join(full), '']
    with open(f'{OUT}/vision_materials.md', 'w') as f:
        f.write('\n'.join(md))
    print(f'wrote {OUT}/vision_materials.md')
    print('\n'.join(rows))
    return per, tot, sub


# ---------------------------------------------------------------- style sheet
STYLE_TILES = [   # (key, title, style, colourway, view)
    ('tall', 'Tower house, tall', 'tower house', 'light', 'front-left'),
    ('short', 'Tower house, short, built into the curtain', 'tower house', 'dark',
     'front-left'),
    ('gate', 'Gatehouse in the curtain', 'gatehouse', GATE_CW, 'front-left'),
    ('hall', 'Great hall', 'great hall', 'dark', 'front-left'),
    ('chapel', 'Chapel with bell tower', 'chapel', 'light', 'front-left'),
    ('curtain', 'Curtain segment (one cell side, 16 long)', 'curtain', CURTAIN_CW,
     'front-left'),
    ('corner', 'Corner tower 7 x 7 with curtain stubs', 'corner tower', 'light',
     'front-right'),
]


def standalone(key, cw):
    """One module alone on a flat grass pad (cell origin 0, 0; walking level 0)."""
    w = World()
    p = pal(cw)
    cp = pal(CURTAIN_CW)
    if key == 'tall':
        info = K.tower_house(w, 0, 0, 0, p, K.TALL)
    elif key == 'short':                          # as placed: built into a curtain
        c, side, u0, mode, door = ATTACHED['short']
        skip = [K.wall_attached_box(0, 0, side, u0 - 6, K.SHORT['W'], K.SHORT['D'], mode)]
        K.curtain(w, 0, 0, 0, cp, side, u0=0, u1=13, skip=skip)
        info = K.wall_tower_house(w, 0, 0, side, u0 - 6, 0, p, K.SHORT, mode=mode,
                                  door=door)
        info['accents'] = [t for t in info['accents'] if not t[0].startswith('Chimney')] + \
            [('Walk door 2 x 3 at g+6',
              info['walk_doors'][0], 'left')]
    elif key == 'gate':
        skip = [K.gatehouse_box(0, 0)]
        K.curtain(w, 0, 0, 0, cp, 'front', u0=-3, u1=18, skip=skip)
        info = K.gatehouse(w, 0, 0, 0, p)
    elif key == 'hall':
        info = K.great_hall(w, 0, 0, 0, p)
    elif key == 'chapel':
        info = K.chapel(w, 0, 0, 0, p)
    elif key == 'curtain':
        info = K.curtain(w, 0, 0, 0, p, 'front')
        info['accents'].append(('Ends always meet a tower or the gatehouse',
                                (15.5, 4, 1.5), 'right'))
    else:
        walls = [(0, 0, 'front', 'start', 0), (0, 0, 'left', 'start', 0)]
        skip = [K.corner_box(0, 0, 'front', 'start')]
        K.curtain(w, 0, 0, 0, cp, 'front', u0=0, u1=9, skip=skip)
        K.curtain(w, 0, 0, 0, cp, 'left', u0=0, u1=9, skip=skip)
        info = K.corner_tower(w, walls, p)
        # the 1-wide ground door is in the inner corner, out of sight from the
        # field side: it is shown in vision_towers.png instead
        info['accents'] = [t for t in info['accents'] if not t[0].startswith('Ground door')]
    (x0, _, z0), (x1, _, z1) = w.bounds()
    for x in range(x0 - PAD, x1 + PAD + 1):           # small grass pad round it
        for z in range(z0 - PAD, z1 + PAD + 1):
            if w.get(x, -1, z) is None:
                w.put(x, -1, z, 'grass_block')
            w.put(x, -2, z, 'dirt')
    K.weather(w)
    return w, info, p


def style_sheet():
    os.makedirs(f'{OUT}/_tiles', exist_ok=True)
    tiles = []
    for key, title, style, cw, view in STYLE_TILES:
        w, info, p = standalone(key, cw)
        labels = [L(K.accent_text(t, p), pt, side) for t, pt, side in info['accents']
                  if pt is not None]
        tmp = f'{OUT}/_tiles/vision_style_{key}.png'
        render(w, iso(view), tmp, labels=labels, min_long_side=TILE_RENDER,
               style=Style(label_size=TILE_LABEL))
        im = Image.open(tmp).convert('RGB')
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
        c = K.grouped(K.count(w))
        sub = (f'{cw} colourway: accent A {p["a"]["name"]}, accent B {p["b"]["name"]}.  '
               f'{c["Polished diorite"]:,} diorite, {c["Deepslate bricks"]:,} deepslate '
               f'brick, {c["Stone bricks (all kinds)"]:,} stone brick')
        tiles.append((im, f'{title}: accents on {ACCENT_RULE[style]}', sub))
    cols, margin, gap_, title_h, head_h = 2, 40, 28, 104, 92
    rows_n = (len(tiles) + cols - 1) // cols
    row_h = [max(t.height for t, *_ in tiles[r * cols:(r + 1) * cols]) + title_h
             for r in range(rows_n)]
    foot = ['One material list for every module:'] + \
        [f'{role}: {what}' for role, what in K.MATERIAL_LIST] + \
        ['Colourways swap only the two accents: light = diorite A / deepslate B, '
         'dark = deepslate A / diorite B. Same style, different colourway; different '
         'style, accents in a different place.',
         'Wall pieces: curtain = coping only; corner tower = base batter + merlon caps; '
         'gatehouse = arch + machicolations. (Interval towers only once a side passes 48.)']
    foot_h = 40 + 36 * len(foot)
    W = 2 * margin + cols * TILE_W + (cols - 1) * gap_
    H = 2 * margin + head_h + sum(row_h) + (rows_n - 1) * gap_ + foot_h
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), 'Modular castle kit: buildings and wall pieces, two colourways, '
           'one material list', font=font(46), fill=INK)
    for i, (im, title, sub) in enumerate(tiles):
        r, cc = divmod(i, cols)
        x = margin + cc * (TILE_W + gap_)
        y = margin + head_h + sum(row_h[:r]) + r * gap_
        tile_h = row_h[r]
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, y + tile_h + 6), 14, fill=BG,
                            outline=(200, 196, 188), width=2)
        tf = 34
        while d.textlength(title, font=font(tf)) > TILE_W - 28 and tf > 20:
            tf -= 1
        d.text((x + 14, y + 10), title, font=font(tf), fill=INK)
        sf = 22
        while d.textlength(sub, font=font(sf, bold=False)) > TILE_W - 28 and sf > 14:
            sf -= 1
        d.text((x + 14, y + 58), sub, font=font(sf, bold=False), fill=(90, 88, 84))
        sheet.paste(im, (x, y + title_h + (tile_h - title_h - im.height) // 2))
    fy = H - margin - foot_h + 20
    d.line((margin, fy - 14, W - margin, fy - 14), fill=(200, 196, 188), width=2)
    for i, line in enumerate(foot):
        d.text((margin, fy + 36 * i), line, font=font(26, bold=(i == 0)), fill=INK)
    sheet.save(f'{OUT}/vision_styles.png')
    print(f'wrote {OUT}/vision_styles.png  {W}x{H}')


# ---------------------------------------------------------------- close-ups
def stack(paths, out, title):
    """Stack renders vertically on one sheet under a title."""
    ims = [Image.open(p).convert('RGB') for p in paths]
    margin, gap_, head = 30, 24, 80
    W = 2 * margin + max(i.width for i in ims)
    H = 2 * margin + head + sum(i.height for i in ims) + gap_ * (len(ims) - 1)
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, margin), title, font=font(44), fill=INK)
    y = margin + head
    for i in ims:
        sheet.paste(i, (margin + (W - 2 * margin - i.width) // 2, y))
        y += i.height + gap_
    sheet.save(out)
    print(f'wrote {out}  {sheet.size}')


def closeups(w, info):
    gt = info['gate']
    p = pal(GATE_CW)
    c21 = info['curtain'][((3, 1), 'front')]
    labels = [L(K.accent_text(t, p), pt, side) for t, pt, side in gt['accents']]
    labels.append(L('Curtain coping (diorite)', (57.5, c21['walk'] + 2.3, 24), 'right'))
    gb = gt['box']
    render(w, iso('front-left', yaw=35), f'{OUT}/vision_gatehouse.png', labels=labels,
           scale=CLOSE_SCALE, clip={'x': (gb[0] - 8, gb[1] + 8), 'z': (gb[2] - 3, gb[3] + 2),
                                    'y': (3, None)},
           title='Gatehouse (light) in the curtain: front 1 outside the field face, '
                 'towers project 3')
    # corner towers: FL from outside and from the ward, BL (the step) from the ward
    fl, bl = info['corner_fl'], info['corner_bl']
    pl, pd = pal(CORNERS['fl'][2]), pal(CORNERS['bl'][2])
    c11 = info['curtain'][((1, 1), 'front')]
    outside = [L('Corner: ' + K.accent_text(t, pl), pt, side)
               for t, pt, side in fl['accents'][:3]] + \
              [L('Projects 3 on both faces (local -3..3)',
                 (fl['box'][0], fl['g'] + 6, fl['box'][2] + 1.5), 'left'),
               L('Curtain coping (diorite), no interval towers on the run',
                 (34.5, c11['walk'] + 2.3, 24), 'right')]
    render(w, iso('front-left'), f'{OUT}/_tiles/towers_out.png', labels=outside,
           scale=CLOSE_SCALE, clip={'x': (12, 38), 'z': (12, 31), 'y': (2, None)})
    fx0, fx1, fz0, fz1 = fl['box']
    inside = [L('Ground door 1 wide in the inner corner (3 clear in front)',
                fl['ground_door'], 'right'),
              L('Tower stands 1 row proud of the curtain inner face',
                (fx1 + 1, fl['g'] + 4, fz1 - 1.5), 'right'),
              L('Walk door 2 x 3 at g+6 (front)', fl['doors'][0], 'left'),
              L('Walk door 2 x 3 at g+6 (left)', fl['doors'][1], 'right'),
              L('No inner rail: 2-wide walk open to the ward',
                (33.5, c11['walk'] + 0.5, 27), 'left')]
    render(w, iso('back-right', pitch=42), f'{OUT}/_tiles/towers_in.png', labels=inside,
           scale=CLOSE_SCALE, clip={'x': (16, 34), 'z': (18, 33), 'y': (6, None)})
    bx0, bx1, bz0, bz1 = bl['box']
    step = [L('Back curtain g 3: walk door at 9', bl['doors'][0], 'right'),
            L('Left curtain g 9: walk door at 15 (the step is inside the tower)',
              bl['doors'][1], 'left'),
            L('Ground door at the lower g, inner corner', bl['ground_door'], 'right'),
            L('3 storeys from g 3: deck at 21', (bx1 + 1, bl['top'] - 2, bz0 + 2.5),
              'left')]
    render(w, iso('front-right', pitch=38), f'{OUT}/_tiles/towers_step.png', labels=step,
           scale=CLOSE_SCALE, clip={'x': (16, 31), 'z': (62, 78), 'y': (0, None)})  # x 31: clear of
    # the wall-attached tower house's turret spire (x 32)
    stack([f'{OUT}/_tiles/towers_out.png', f'{OUT}/_tiles/towers_in.png',
           f'{OUT}/_tiles/towers_step.png'], f'{OUT}/vision_towers.png',
          'Corner towers 7 x 7 (local -3..3): front left outside and from the ward; '
          'back left, where the curtain steps 6')


# close-up of the wall-attached tower house (ESTIMATE clips, chosen to show it)
WALLHOUSE_CLIP_IN = {'x': (28, 50), 'z': (60, 76), 'y': (0, None)}   # clear of the
                            # tall tower house's turret, pad buttresses and the chapel eaves
WALLHOUSE_PITCH = 55        # look down into the low court
WALLHOUSE_CLIP_EAST = {'x': (30, 50), 'z': (60, 76), 'y': (0, None)}
WALLHOUSE_CLIP_OUT = {'x': (28, 50), 'z': (62, 80), 'y': (0, None)}


def wallhouse_closeup(w, info):
    sh = info['short']
    x0, x1, z0, z1 = sh['box']
    g, walk = sh['g'], sh['walk']
    dl, dr = sh['walk_doors']
    cz = (LOW_COURT[2] + LOW_COURT[3]) / 2 + 0.5
    ward = [L(f'Walk door 2 x 3 at {walk} (back walk): the walk runs through the first floor',
              dl, 'left'),
            L(f'Ground door at g {g} in the side wall, into the ward', sh['door'], 'left'),
            L(f'Low court at g {g}, shared with the corner tower door',
              (LOW_COURT[0] + 1.5, g, cz), 'left'),
            L('Steps up into the ward', (LOW_STEPS[0] + 1.5, g + 3, LOW_STEPS[2] - 2.5),
              'left'),
            L('Crown and turrets stand clear above the parapet',
              (x0 + 4, sh['top'] + 0.5, z0), 'right'),
            L(f'g {g} = the back curtain\'s g, so the first floor ({walk}) is the walk level',
              (x0 + 5.5, walk + 2, z0), 'right'),
            L('Chimney on the side wall, not the curtain side',
              sh['accents'][4][1], 'right'),
            ]
    clip_in = dict(WALLHOUSE_CLIP_IN, y=(0, sh['ridge'] + 3))
    render(w, iso('front-left', pitch=WALLHOUSE_PITCH), f'{OUT}/_tiles/wallhouse_in.png', labels=ward,
           scale=CLOSE_SCALE, clip=clip_in)
    lx0, lx1, lz0, lz1, lg = LEAN_TO
    east = [L(f'Walk door 2 x 3 at {walk} (other side): walk in one door, out the other',
              dr, 'left'),
            L('Chimney stack over the side wall', sh['accents'][4][1], 'left'),
            L('Front: banners, windows from the first floor up', (x0 + 3.5, walk + 2, z0),
              'left'),
            L('Lean-to against the curtain, roof below the walk',
              ((lx0 + lx1) / 2 + 0.5, lg + 3, lz0), 'right'),
            L('Curtain walk continues to the corner tower', (lx1 - 1.5, walk, 69.5), 'right')]
    render(w, iso('front-right', pitch=40), f'{OUT}/_tiles/wallhouse_east.png', labels=east,
           scale=CLOSE_SCALE, clip=dict(WALLHOUSE_CLIP_EAST, y=(0, sh['ridge'] + 3)))
    outside = [L('Back wall = the curtain\'s field face: the curtain is continuous',
                 (x0 + 2.5, walk - 3, z1 + 1), 'left'),
               L('Parapet stops at the tower walls, like at any wall tower',
                 (x1 + 3.5, walk + 1.5, z1 + 1), 'right'),
               L('Turret corbelled out over the field face', (x0, sh['top'] + 2, z1 + 2),
                 'left')]
    render(w, iso('back-right', pitch=34), f'{OUT}/_tiles/wallhouse_out.png',
           labels=outside, scale=CLOSE_SCALE,
           clip=dict(WALLHOUSE_CLIP_OUT, y=(0, sh['ridge'] + 3)))
    stack([f'{OUT}/_tiles/wallhouse_in.png', f'{OUT}/_tiles/wallhouse_east.png',
           f'{OUT}/_tiles/wallhouse_out.png'], f'{OUT}/vision_wallhouse.png',
          'Short tower house built into the back curtain: from the ward (two sides), '
          'and from outside')


def main():
    w, ground, info, own = build()
    rows, wall = check_gaps()
    for r in rows:
        print('gap', *r)
    print('to curtain', wall)
    render(w, iso('front-left', pitch=MAIN_PITCH), f'{OUT}/vision_iso.png', labels=main_labels(info, ground),
           scale=SCALE, clip=MAIN_CLIP,
           title='Modular castle: one walled ward, free-standing buildings inside, '
                 'the short tower house built into the back curtain')
    render(w, iso('back-right'), f'{OUT}/vision_rear.png', labels=rear_labels(info, ground),
           scale=SCALE, clip=REAR_CLIP, title='Modular castle: from the back right')
    closeups(w, info)
    wallhouse_closeup(w, info)
    style_sheet()
    materials_md(w, own)


if __name__ == '__main__':
    main()
