"""Shared builders for the foundation rules scene (foundations.py).
Written for the earlier joined-building rule set (v2); the outer-wall rules
(v3) are drawn by outer_wall.py with the kit.py modules.

Illustrates the spec "Modular castle: connection rules and hill foundations"
(connections_and_foundations.md). Every number below comes from that spec:
USER where the spec marks it USER, otherwise ESTIMATE (a proposal in the
spec). Numbers only this illustration needs (window spacing, turret height,
roof inset) are ESTIMATE too.

Modules are built in plot-local coordinates: a plot's corner (x0, z0) is its
local (0, 0); local x and z run 0..15. Coordinates as in CLAUDE.md (x right,
y up, z into the build, inclusive ranges). `d` is a module's datum: the
walking surface of its ground floor, so its 2-thick ground slab sits at
y = d-2 .. d-1.
"""
from blockrender import World

# ---------------------------------------------------------------- grid and levels (spec)
PLOT = 16                   # USER: plot 16 x 16
EDGE = (0, PLOT - 1)        # spec: each module walls its own edge rows (local 0 / 15)
FLOOR_T = 2                 # USER: floors 2 blocks thick everywhere
HEADROOM = 4                # spec ESTIMATE: 4 clear rows per storey
PITCH = FLOOR_T + HEADROOM  # spec ESTIMATE: storey pitch 6 (floor tops at d, d+6, d+12)
TERRACE_STEP = PITCH        # spec ESTIMATE: terraces step by whole storeys

# ---------------------------------------------------------------- seam door slots (spec)
SLOT = (7, 8)               # spec ESTIMATE: two reserved slots per seam at local 7-8
DOOR_H = 3                  # spec ESTIMATE: 3 high
GROUND_DOOR_DY = 0          # spec: ground door floor at datum
WALK_DOOR_DY = PITCH        # spec: walk door floor at datum + 6

# ---------------------------------------------------------------- wall bay / curtain (spec)
WALK_TOP_DY = PITCH         # spec: wall-walk deck top = datum + 6
CURTAIN_T = 3               # spec: 3 thick (1 parapet + 2-wide walk)
CURTAIN_Z0 = SLOT[0] - 1    # ESTIMATE: parapet row local 6 so the walk lines up with the slots
PARAPET_H = 2               # spec: parapet 2 high, merlons on the upper row
PIER = 3                    # spec: end pier 3 x 3
PIER_RISE = 2               # spec: end pier rises 2 above the parapet, then merlons
ARCADE_EVERY = 4            # ESTIMATE: piers carrying the deck on the yard side

# ---------------------------------------------------------------- tower house look (ESTIMATE)
TURRET = 3                  # ESTIMATE: corner turret 3 x 3, inside the plot
TURRET_H = 5                # ESTIMATE: turret walls above the roof walk
ROOF_INSET = 3              # ESTIMATE: gable roof inset 3 (2-wide roof walk + parapet)
WINDOWS = (3, 12)           # ESTIMATE: window columns (local), clear of the 7-8 slots
ENTRANCE = (11, 12)         # ESTIMATE: main entrance (local) on the front face, off the slot
QUOIN_ROWS = 2              # ESTIMATE: rows per quoin stone before long/short swap

# ---------------------------------------------------------------- materials (spec)
BODY = 'stone_bricks'       # spec: stone-brick body with cracked / mossy mix
MIX = (('cracked_stone_bricks', 0.18), ('mossy_stone_bricks', 0.12))  # ESTIMATE (as round 2)
COURSE = 'deepslate_bricks' # spec: deepslate-brick plinth course at datum - 1
ROOF = 'deepslate_tile_stairs'
SLATE = 'deepslate_tiles'
DOOR = 'dark_oak_door'
CAP = 'stone_brick_slab'    # retaining-wall cap
APRON = 'gravel'            # ESTIMATE: apron surface

# Accent schemes: same style (tower house) gets the same accent places in a
# different colour; the wall bay (different style) carries its accent only on
# its deck rows, so bands line up across modules.
SCHEME_DEEPSLATE = dict(name='deepslate', quoin='deepslate_bricks', band='deepslate_bricks',
                        lintel='deepslate_bricks', stair='deepslate_brick_stairs')
SCHEME_DIORITE = dict(name='diorite', quoin='polished_diorite', band='polished_diorite',
                      lintel='polished_diorite', stair='polished_diorite_stairs')

SIDES = {   # side -> (normal axis, local edge index, outward facing)
    'w': ('x', 0, '-x'), 'e': ('x', PLOT - 1, '+x'),
    's': ('z', 0, '-z'), 'n': ('z', PLOT - 1, '+z'),
}
INWARD = {'-x': '+x', '+x': '-x', '-z': '+z', '+z': '-z'}


def _face(x0, z0, side, along, depth=0):
    """World (x, z) of the cell `along` the given side, `depth` rows inward."""
    axis, edge, _ = SIDES[side]
    inward = depth if edge == 0 else -depth
    if axis == 'x':
        return x0 + edge + inward, z0 + along
    return x0 + along, z0 + edge + inward


# ---------------------------------------------------------------- ground
def flat_ground(w, x0, x1, z0, z1, g, depth=3):
    """Flat grass strip with walking surface g (grass block at g-1)."""
    w.fill(x0, g - 1 - depth, z0, x1, g - 2, z1, 'dirt')
    w.fill(x0, g - 1, z0, x1, g - 1, z1, 'grass_block')


def stake(w, ground, x0, z0, post='oak_fence', mark='dirt_path'):
    """Stake out an empty plot: dashed dirt-path outline and corner posts."""
    x1, z1 = x0 + PLOT - 1, z0 + PLOT - 1
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            g = ground(x, z)
            corner = x in (x0, x1) and z in (z0, z1)
            if corner:
                w.fill(x, g, z, x, g + 1, z, post)
            if corner or (x + z) % 2 == 0:
                w.put(x, g - 1, z, mark)


def seam_mark(w, ground, x, z0, z1, mark='dirt_path'):
    """Seam line on open ground: the two edge rows either side of the seam
    between x-1 and x, from z0 to z1."""
    for z in range(z0, z1 + 1):
        for xx in (x - 1, x):
            g = ground(xx, z)
            b = w.get(xx, g - 1, z)
            if b is not None and b.name == 'grass_block' and w.get(xx, g, z) is None:
                w.put(xx, g - 1, z, mark)


# ---------------------------------------------------------------- shared wall details
def blind_arch(w, x0, z0, side, y, sch, panel=BODY):
    """Reserved slot on an unbuilt side: the edge-row cells at SLOT, rows
    y..y+DOOR_H-1, are recessed one block (panel set one row inward) under an
    upside-down stair lintel."""
    _, _, out = SIDES[side]
    for a in SLOT:
        x, z = _face(x0, z0, side, a)
        w.clear(x, y, z, x, y + DOOR_H - 1, z)
        px, pz = _face(x0, z0, side, a, 1)
        w.fill(px, y, pz, px, y + DOOR_H - 1, pz, panel)
        w.put(x, y + DOOR_H, z, sch['stair'], facing=INWARD[out], half='top')


def door_slot(w, x0, z0, side, y, sch, door=True, depth=1):
    """Open reserved slot: cut SLOT x DOOR_H through `depth` rows from the
    edge, stair lintel above; dark oak door pair in the edge row."""
    _, _, out = SIDES[side]
    for a in SLOT:
        for k in range(depth):
            x, z = _face(x0, z0, side, a, k)
            w.clear(x, y, z, x, y + DOOR_H - 1, z)
        x, z = _face(x0, z0, side, a)
        w.put(x, y + DOOR_H, z, sch['stair'], facing=INWARD[out], half='top')
    if door:
        for a, hinge in zip(SLOT, ('left', 'right')):
            x, z = _face(x0, z0, side, a)
            w.door(x, y, z, DOOR, facing=out, hinge=hinge, open=True)


def merlons(w, cells, y, mat=BODY):
    """Merlons on alternate cells, ends always solid."""
    for i, (x, z) in enumerate(cells):
        if i in (0, len(cells) - 1) or (x + z) % 2 == 0:
            w.put(x, y, z, mat)


def weather(w, seed=3, where=None):
    """Stone-brick body mix (cracked / mossy)."""
    left = 1.0
    for i, (name, frac) in enumerate(MIX):
        w.replace(BODY, name, frac / left, seed=seed + i, where=where)
        left -= frac


# ---------------------------------------------------------------- tower house
def tower_house(w, x0, z0, d, storeys, sch, joined='', roof_axis='x', entrance='s',
                stairs=True):
    """Tower house filling plot (x0, z0): walls in all four edge rows,
    2-thick floors every PITCH, accent bands on the floor rows, quoins,
    reserved slots on every side (door if the side is in `joined`, blind
    arch otherwise), roof walk with parapet, inset gable roof and corner
    turrets inside the plot. Returns a dict of key heights."""
    x1, z1 = x0 + PLOT - 1, z0 + PLOT - 1
    deck = d + PITCH * storeys            # roof-walk surface
    floors = [d + PITCH * k for k in range(storeys + 1)]   # floor tops, incl. roof walk
    band_rows = {f - r for f in floors[1:] for r in (1, 2)}

    def perim(x, z):
        return x in (x0, x1) or z in (z0, z1)

    w.fill(x0, d - FLOOR_T, z0, x1, d - 1, z1, BODY)                   # ground slab
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if perim(x, z):
                w.fill(x, d, z, x, deck - 1, z, BODY)
                w.put(x, d - 1, z, COURSE)                            # plinth course
    for f in floors[1:]:
        w.fill(x0, f - FLOOR_T, z0, x1, f - 1, z1, BODY)              # 2-thick floors
    # parapet round the roof walk
    ring = [(x, z0) for x in range(x0, x1 + 1)] + [(x1, z) for z in range(z0 + 1, z1 + 1)] + \
           [(x, z1) for x in range(x1 - 1, x0 - 1, -1)] + [(x0, z) for z in range(z1 - 1, z0, -1)]
    for x, z in ring:
        w.put(x, deck, z, BODY)
    for side_cells in ([(x, z0) for x in range(x0, x1 + 1)], [(x, z1) for x in range(x0, x1 + 1)],
                       [(x0, z) for z in range(z0, z1 + 1)], [(x1, z) for z in range(z0, z1 + 1)]):
        merlons(w, side_cells, deck + 1)
    # quoins (long / short) on the four corners, then bands over them
    for cx, dx in ((x0, 1), (x1, -1)):
        for cz, dz in ((z0, 1), (z1, -1)):
            for y in range(d, deck):
                k = ((y - d) // QUOIN_ROWS) % 2
                pts = [(cx, cz), (cx + dx, cz) if k == 0 else (cx, cz + dz)]
                for x, z in pts:
                    w.put(x, y, z, sch['quoin'])
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if perim(x, z):
                for y in band_rows:
                    w.put(x, y, z, sch['band'])
    # windows (2-high slits, accent lintel) on every storey, every side
    for s in 'wens':
        for k in range(storeys):
            y = floors[k] + 1
            for a in WINDOWS:
                if s == entrance and k == 0 and a in ENTRANCE:
                    continue
                x, z = _face(x0, z0, s, a)
                w.fill(x, y, z, x, y + 1, z, 'glass_pane')
                w.put(x, y + 2, z, sch['lintel'])
    # reserved slots
    for s in 'wens':
        for dy in (GROUND_DOOR_DY, WALK_DOOR_DY):
            if PITCH * storeys <= dy:
                continue
            if s in joined:
                door_slot(w, x0, z0, s, d + dy, sch)
            else:
                blind_arch(w, x0, z0, s, d + dy, sch)
    # main entrance on the front face, off the slots
    if entrance:
        _, _, out = SIDES[entrance]
        for a, hinge in zip(ENTRANCE, ('left', 'right')):
            x, z = _face(x0, z0, entrance, a)
            w.clear(x, d, z, x, d + DOOR_H - 1, z)
            w.door(x, d, z, DOOR, facing=out, hinge=hinge)
            w.put(x, d + DOOR_H - 1, z, sch['stair'], facing=INWARD[out], half='top')
    # interior stair flights, one per storey, along the back wall
    if stairs:
        for k in range(storeys):
            base = floors[k]
            east = k % 2 == 0
            for i in range(PITCH):
                lx = 3 + i if east else 12 - i
                y = base + i
                for lz in (13, 14):
                    w.put(x0 + lx, y, z0 + lz, 'stone_brick_stairs',
                          facing='+x' if east else '-x')
                    if y >= floors[k + 1] - FLOOR_T:
                        continue
                    w.clear(x0 + lx, floors[k + 1] - FLOOR_T, z0 + lz,
                            x0 + lx, floors[k + 1] - 1, z0 + lz)
                if y >= floors[k + 1] - FLOOR_T:
                    break
    # inset gable roof and corner turrets
    a0, a1 = ROOF_INSET, PLOT - 1 - ROOF_INSET
    _gable(w, x0 + a0, x0 + a1, z0 + a0, z0 + a1, deck, roof_axis, sch)
    for cx in (x0, x1 - TURRET + 1):
        for cz in (z0, z1 - TURRET + 1):
            _turret(w, cx, cz, deck, sch)
    return dict(deck=deck, floors=floors, x1=x1, z1=z1)


def _gable(w, x0, x1, z0, z1, y, axis, sch):
    """Full-pitch gable roof, ridge along `axis`, crow-stepped gable ends
    in body stone with an accent coping block on each step."""
    if axis == 'x':
        lo, hi, a0, a1 = z0, z1, x0, x1
        P = lambda u, yy, v: (v, yy, u)          # noqa: E731
        up, dn = '+z', '-z'
    else:
        lo, hi, a0, a1 = x0, x1, z0, z1
        P = lambda u, yy, v: (u, yy, v)          # noqa: E731
        up, dn = '+x', '-x'
    i = 0
    while lo + i <= hi - i:
        l, r = lo + i, hi - i
        yy = y + i
        for v in range(a0 + 1, a1):
            if l == r or r - l == 1:
                for u in range(l, r + 1):
                    w.put(*P(u, yy, v), SLATE)
            else:
                w.put(*P(l, yy, v), ROOF, facing=up)
                w.put(*P(r, yy, v), ROOF, facing=dn)
                for u in range(l + 1, r):
                    w.put(*P(u, yy, v), SLATE)
        for v in (a0, a1):                       # gable walls
            for u in range(l, r + 1):
                w.put(*P(u, yy, v), BODY)
            for u in (l, r):                     # crow step: coping one up
                w.put(*P(u, yy + 1, v), sch['band'] if (r - l) > 1 else BODY)
        i += 1


def _turret(w, x0, z0, deck, sch):
    x1, z1 = x0 + TURRET - 1, z0 + TURRET - 1
    w.clear(x0, deck, z0, x1, deck + TURRET_H, z1)
    w.hollow(x0, deck, z0, x1, deck + TURRET_H - 1, z1, BODY)
    y = deck + TURRET_H
    w.fill(x0, y - 1, z0, x1, y - 1, z1, sch['band'])          # accent ring
    for x in range(x0, x1 + 1):
        w.put(x, y, z0, ROOF, facing='+z')
        w.put(x, y, z1, ROOF, facing='-z')
    w.put(x0, y, z0 + 1, ROOF, facing='+x')
    w.put(x1, y, z0 + 1, ROOF, facing='-x')
    w.put(x0 + 1, y, z0 + 1, SLATE)
    w.put(x0 + 1, y + 1, z0 + 1, SLATE)
    w.put(x0 + 1, y + 2, z0 + 1, 'oak_fence')
    for x, z in ((x0 + 1, z0), (x0, z0 + 1), (x1, z0 + 1), (x0 + 1, z1)):
        w.put(x, deck + 2, z, 'glass_pane')


# ---------------------------------------------------------------- wall bay
def wall_bay(w, x0, z0, d, sch, west='frame', east='pier'):
    """Curtain wall bay across plot (x0, z0), running along x at local
    z = CURTAIN_Z0 .. +2: outer parapet row (front) and a 2-wide walk lined
    up with the seam slots. Deck 2 thick with its top at d + WALK_TOP_DY,
    carried on the outer wall and on yard-side arcade piers (the ground
    passage under the deck lines up with the ground door slots).

    west / east: 'frame' - the bay's edge row next to a built neighbour:
                 a 1-thick end wall up to pier height with both door slots
                 cut through;
                 'pier'  - open end: 3x3 end pier, crenellated, blind arches
                 on its outer face;
                 'pier-open' - the end pier after a neighbour arrived: it
                 stays, with both slots cut through it."""
    zo = z0 + CURTAIN_Z0                      # parapet row (outer, front)
    zw = (zo + 1, zo + 2)                     # walk rows = SLOT rows
    zs = range(zo, zo + CURTAIN_T)
    x1 = x0 + PLOT - 1
    top = d + WALK_TOP_DY                     # deck top
    pier_top = top + PARAPET_H - 1 + PIER_RISE
    w.fill(x0, d - FLOOR_T, zo, x1, d - 1, zo + CURTAIN_T - 1, BODY)   # footing / passage floor
    w.fill(x0, d - 1, zo, x1, d - 1, zo, COURSE)                       # plinth course, front
    w.fill(x0, d, zo, x1, top - 1, zo, BODY)                           # outer wall
    w.fill(x0, top - FLOOR_T, zo, x1, top - 1, zo + CURTAIN_T - 1, BODY)   # 2-thick deck
    # deck rows are floor rows: accent band on both faces
    w.fill(x0, top - FLOOR_T, zo, x1, top - 1, zo, sch['band'])
    w.fill(x0, top - FLOOR_T, zo + 2, x1, top - 1, zo + 2, sch['band'])
    # arcade on the yard side, carrying the deck
    for lx in range(0, PLOT, ARCADE_EVERY):
        w.fill(x0 + lx, d, zo + 2, x0 + lx, top - FLOOR_T - 1, zo + 2, BODY)
    w.fill(x0, top - FLOOR_T - 1, zo + 2, x1, top - FLOOR_T - 1, zo + 2, BODY)
    for lx in range(0, PLOT, ARCADE_EVERY):     # arch shoulders
        for dx, f in ((-1, '+x'), (1, '-x')):
            x = x0 + lx + dx
            if x0 <= x <= x1:
                w.put(x, top - FLOOR_T - 1, zo + 2, 'stone_brick_stairs', facing=f, half='top')
    # parapet: solid row, then merlons
    w.fill(x0, top, zo, x1, top, zo, BODY)
    merlons(w, [(x, zo) for x in range(x0, x1 + 1)], top + 1)
    for side, mode in (('w', west), ('e', east)):
        lx_edge = 0 if side == 'w' else PLOT - 1
        out = '-x' if side == 'w' else '+x'
        if mode == 'frame':
            xs = [x0 + lx_edge]
        else:
            xs = [x0 + lx_edge + (k if side == 'w' else -k) for k in range(PIER)]
        for x in xs:
            w.fill(x, d, zo, x, pier_top, zo + CURTAIN_T - 1, BODY)
            w.clear(x, pier_top + 1, zo, x, pier_top + 1, zo + CURTAIN_T - 1)
        # pier / frame top: merlons round its rim
        rim = [(x, z) for x in xs for z in zs
               if x in (xs[0], xs[-1]) or z in (zs[0], zs[-1])]
        for x, z in rim:
            corner = x in (xs[0], xs[-1]) and z in (zs[0], zs[-1])
            if corner or (x + z) % 2 == 0:
                w.put(x, pier_top + 1, z, BODY)
        # accent band on the deck rows carries round the pier
        for x in xs:
            for z in zs:
                if x == x0 + lx_edge or z in (zs[0], zs[-1]):
                    w.fill(x, top - FLOOR_T, z, x, top - 1, z, sch['band'])
        for dy in (GROUND_DOOR_DY, WALK_DOOR_DY):
            y = d + dy
            ex = x0 + lx_edge
            inward = INWARD[out]
            if mode == 'pier':
                for z in zw:
                    w.clear(ex, y, z, ex, y + DOOR_H - 1, z)
                    ix = ex + (1 if side == 'w' else -1)
                    w.fill(ix, y, z, ix, y + DOOR_H - 1, z, BODY)
                    w.put(ex, y + DOOR_H, z, sch['stair'], facing=inward, half='top')
            else:
                for x in xs:
                    w.clear(x, y, zw[0], x, y + DOOR_H - 1, zw[1])
                for z in zw:
                    w.put(ex, y + DOOR_H, z, sch['stair'], facing=inward, half='top')
    return dict(top=top, pier_top=pier_top, zo=zo)


# ---------------------------------------------------------------- hill foundations (spec section 6)
CUT_MAX_RISE, CUT_MAX_DROP = 4, 1         # spec ESTIMATE: cut pad when rise <= 4, drop <= 1
PLINTH_DROP, PLINTH_MAX_RISE = (2, 8), 1  # spec ESTIMATE: plinth when drop 2..8, rise <= 1
SPLIT_MAX = 4                             # spec ESTIMATE: split pad when rise and drop <= 4
BATTER_EVERY = 4                          # spec ESTIMATE: plinth steps out 1 every 4 rows down
BUTTRESS_EVERY = 4                        # spec ESTIMATE: buttresses every 4 on downhill faces
BUTTRESS_FIRST = 1                        # ESTIMATE: first buttress at local 1
APRON_W = 1                               # spec ESTIMATE: apron 1 wide


def rise_drop(ground, x0, x1, z0, z1, d):
    """Spec: rise = highest ground above datum, drop = lowest ground below
    datum, over the footprint (0 when none)."""
    vals = [ground[(x, z)] for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
    return max(0, max(vals) - d), max(0, d - min(vals))


def classify(rise, drop):
    """Foundation rule for one plot at one datum (spec table)."""
    if rise <= CUT_MAX_RISE and drop <= CUT_MAX_DROP:
        return 'cut'
    if PLINTH_DROP[0] <= drop <= PLINTH_DROP[1] and rise <= PLINTH_MAX_RISE:
        return 'plinth'
    if rise <= SPLIT_MAX and drop <= SPLIT_MAX:
        return 'split'
    return 'step'


def terrain(w, ground, base_y, top='grass_block', dirt=3):
    """Terrain columns for every (x, z) in `ground` (walking surface)."""
    for (x, z), g in ground.items():
        w.fill(x, base_y, z, x, g - 2 - dirt, z, 'stone')
        w.fill(x, max(base_y, g - 1 - dirt), z, x, g - 2, z, 'dirt')
        w.put(x, g - 1, z, top)


def cut_region(w, ground, x0, x1, z0, z1, d, sides='wens', wall=BODY, cap=CAP):
    """Cut pad over x0..x1, z0..z1 (the module footprint): everything above
    the slab is dug away; an apron APRON_W wide on `sides` is levelled to
    the datum; uphill banks beyond it get a stone-brick retaining wall,
    capped with slabs. Low edges of the apron are faced in stone."""
    orig = dict(ground)
    ex = lambda s: APRON_W if s in sides else 0   # noqa: E731
    ax0, ax1, az0, az1 = x0 - ex('w'), x1 + ex('e'), z0 - ex('s'), z1 + ex('n')
    for x in range(ax0, ax1 + 1):
        for z in range(az0, az1 + 1):
            g = orig[(x, z)]
            w.clear(x, d - FLOOR_T, z, x, max(g, d) + 2, z)
            w.fill(x, min(g, d) - 2, z, x, d - 2, z, wall if g < d else 'dirt')
            w.put(x, d - 1, z, APRON)
            ground[(x, z)] = d
    # retaining wall ring just outside the apron, where the bank is higher
    ring = [(x, az0 - 1) for x in range(ax0 - 1, ax1 + 2)] * ('s' in sides) + \
           [(x, az1 + 1) for x in range(ax0 - 1, ax1 + 2)] * ('n' in sides) + \
           [(ax0 - 1, z) for z in range(az0, az1 + 1)] * ('w' in sides) + \
           [(ax1 + 1, z) for z in range(az0, az1 + 1)] * ('e' in sides)
    for x, z in ring:
        g = orig.get((x, z))
        if g is None or g <= d:
            continue
        w.fill(x, d - 1, z, x, g - 1, z, wall)
        w.put(x, g, z, cap)
    return ring


def plinth_region(w, ground, x0, x1, z0, z1, d, faces='wens', downhill='s', mat=BODY):
    """Plinth under x0..x1, z0..z1: solid stone brick from the terrain up
    to the slab (the module puts its deepslate-brick course at d - 1);
    battered - on each face in `faces` it steps out 1 every BATTER_EVERY
    rows going down; buttresses every BUTTRESS_EVERY on the `downhill`
    face, each projecting 1 beyond the batter with a stair cap."""
    orig = dict(ground)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g = orig[(x, z)]
            w.clear(x, d - FLOOR_T, z, x, max(g, d) + 2, z)
            w.fill(x, min(g, d) - 2, z, x, d - FLOOR_T - 1, z, mat)
            ground[(x, z)] = d

    def out_cells(face, k):
        """Cells k rows outside the face (k >= 1), along its length."""
        if face == 's':
            return [(x, z0 - k) for x in range(x0, x1 + 1)]
        if face == 'n':
            return [(x, z1 + k) for x in range(x0, x1 + 1)]
        if face == 'w':
            return [(x0 - k, z) for z in range(z0, z1 + 1)]
        return [(x1 + k, z) for z in range(z0, z1 + 1)]
    batter = []
    for face in faces:
        k = 1
        while True:
            top = d - 1 - BATTER_EVERY * k       # highest row of step k
            cells = [(x, z) for x, z in out_cells(face, k)
                     if (x, z) in orig and orig[(x, z)] - 1 <= top]
            if not cells:
                break
            for x, z in cells:
                w.fill(x, orig[(x, z)] - 2, z, x, top, z, mat)
                batter.append((x, top, z))
            k += 1
    butts = []
    if downhill in faces:
        f = {'s': '+z', 'n': '-z', 'w': '+x', 'e': '-x'}[downhill]
        n = (x1 - x0 + 1) if downhill in 'sn' else (z1 - z0 + 1)
        for a in range(BUTTRESS_FIRST, n, BUTTRESS_EVERY):
            k = 1
            while True:
                top = d - 1 - FLOOR_T - BATTER_EVERY * (k - 1)   # cap row of this stage
                cells = out_cells(downhill, k)
                x, z = cells[a]
                if (x, z) not in orig or orig[(x, z)] - 1 > top:
                    break
                w.fill(x, orig[(x, z)] - 2, z, x, top - 1, z, mat)
                w.put(x, top, z, 'stone_brick_stairs', facing=f)
                butts.append((x, top, z))
                k += 1
    return batter, butts


def front_steps(w, ground, x0, x1, z, d, mat=BODY):
    """Stair flight from the datum at a front face (first cell outside at
    z - 1) down toward -z until it meets the terrain."""
    k = 1
    while True:
        zz, yy = z - k, d - 1 - k                  # stair block row; its top is d - k
        if all(ground.get((x, zz), yy + 1) >= d - k for x in range(x0, x1 + 1)):
            break
        for x in range(x0, x1 + 1):
            g = ground.get((x, zz), yy)
            if g - 1 < yy:
                w.fill(x, g - 1, zz, x, yy - 1, zz, mat)
            w.clear(x, yy, zz, x, yy + 4, zz)
            w.put(x, yy, zz, 'stone_brick_stairs', facing='+z')
        k += 1
    return z - k
