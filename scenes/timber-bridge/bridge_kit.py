"""Timber covered bridge: the shared builder for both spans (bridge-specific helper).

One family, two spans: the deck, the truss sides, the gable roof and the two portals are
the same code; only the clear span and the number of piers change.

Frame (repo convention): x runs along the bridge (left bank to right bank), y up, z across
the deck and INTO the picture (z = 0 is the front, downstream truss side). The river (or
the dry gully) runs along z, under the bridge.

Every number is a named constant below. The user gave no measurements, so every value is
an ESTIMATE (design proposal) unless tagged otherwise.

Palette (PROPOSAL), taken from the modular castle's warm timber buildings:
    spruce planks deck, gable infill     the spruce cottage (cottage_palettes 'base')
    spruce fence sides                   the spruce cottage's planks, as an open railing
    stripped spruce log posts, base logs the logging hut (frame_post / frame_plate)
    dark oak log plate, sills, ties      the logging hut (timber)
    dark oak stairs and planks roof      the logging hut and the spruce cottage (roof)
    cobblestone footing, stone bricks    the farm walls and outbuildings (cobble base row)
    oak fence, lanterns on posts         the farm lantern posts (farm_kit.lantern_post)
"""

# ------------------------------------------------------------------ cross-section
DECK_W = 5            # ESTIMATE: deck width, truss side to truss side (z 0..4)
                      # (interior clear width DECK_W - 2 = 3, the brief's "5 wide, interior 3")
WALL_H = 4            # ESTIMATE: rows from the walking level to the top plate (plate included)
POST_EVERY = 4        # ESTIMATE: truss post spacing along x (one window bay = 3 between posts)
EAVE_OUT = 1          # ESTIMATE: roof overhang past each truss side
GABLE_OUT = 1         # ESTIMATE: roof hood past each portal

# ------------------------------------------------------------------ levels (y)
WATER_DEPTH = 3       # ESTIMATE: water rows (y -3..-1); surface top at y = 0
BANK_TOP = 3          # ESTIMATE: top of the bank grass (grass blocks at y = 2), 3 above the water
DECK_Y = 3            # ESTIMATE: deck row; walking level y = 4, one stair up from the bank.
                      # Planks across the full width in this row. At the two outer edges
                      # (z 0 and z DECK_W-1) the posts drop into this row and stand on the
                      # full-length sill log one row lower at y = DECK_Y - 1; between the
                      # posts the edge is deck planks (user: "Under the fence should be
                      # planks like the bridge floor"), and the fences sit on those planks.
                      # (sill logs and middle stringer at y = 2 leave 2 clear rows over the water)

# ------------------------------------------------------------------ ends and piers (x)
ABUT_LEN = 3          # ESTIMATE: stone abutment length under each end of the deck
ABUT_WING = 1         # ESTIMATE: abutment wider than the deck on each side
APPROACH = 5          # ESTIMATE: bank shown beyond each end of the deck
PIER_W = 3            # ESTIMATE: pier thickness along x
SITE_Z = 6            # ESTIMATE: ground and water shown on each side of the deck (z)

# ------------------------------------------------------------------ blocks (PROPOSAL)
DECK = 'spruce_planks'
STRINGER = 'stripped_spruce_log'   # laid along x (axis='x'), like the sills
SILL = 'stripped_spruce_log'       # user: "One long, stripped log, runs along the bottom of
                                   # the whole bridge": one horizontal log per truss side,
                                   # full length at y = DECK_Y - 1, the posts stand on it
EDGE = DECK                        # user: planks under the fences, like the bridge floor:
                                   # the deck row at the edges between the posts
RAIL = 'spruce_fence'              # the sides between the posts (user: fences, not blocks)
WALL = 'spruce_planks'             # portal gable infill
POST = 'stripped_spruce_log'
PLATE = 'dark_oak_log'
BRACE = 'spruce_stairs'
ROOF = 'dark_oak_stairs'
RIDGE = 'dark_oak_planks'
RIDGE_CAP = 'dark_oak_slab'
FOOTING = 'cobblestone'
ABUTMENT = 'stone_bricks'
ABUT_CAP = 'stone_brick_slab'
STEP = 'stone_brick_stairs'
PIER_CAP = 'dark_oak_log'
LAMP_POST = 'oak_fence'
LAMP = 'lantern'
BED = 'gravel'


def _ground(w, xa, xb, z0, z1):
    """Bank ground x xa..xb: stone and dirt to the grass row at BANK_TOP - 1."""
    bot = -WATER_DEPTH - 1
    w.fill(xa, bot, z0, xb, -1, z1, 'stone')
    w.fill(xa, 0, z0, xb, BANK_TOP - 2, z1, 'dirt')
    w.fill(xa, BANK_TOP - 1, z0, xb, BANK_TOP - 1, z1, 'grass_block')


def _abutment(w, xa, xb, face):
    """Stone abutment under one end: cobblestone footing to the water line, stone-brick
    courses above to the deck seat (y = DECK_Y - 1, flush with the bank grass, with the
    sill logs set into its top so they bear on stone); slab caps on the wings beside the
    deck."""
    z0, z1 = -ABUT_WING, DECK_W - 1 + ABUT_WING
    bot = -WATER_DEPTH - 1
    w.fill(xa, bot, z0, xb, 0, z1, FOOTING)
    w.fill(xa, 1, z0, xb, DECK_Y - 1, z1, ABUTMENT)
    for z in (z0, z1):
        for x in range(xa, xb + 1):
            w.put(x, DECK_Y, z, ABUT_CAP)
    # a plinth course stepping out at the water face
    w.fill(face, bot, z0, face, -WATER_DEPTH, z1, FOOTING)


def _pier(w, px):
    """Pier px..px+PIER_W-1: cobblestone from the river bed to the water line with a
    cutwater nose on both faces, one stone-brick course at y 0, a dark-oak cap beam across
    at y = DECK_Y - 2 = 1 under the sill logs and stringer."""
    z0, z1 = -ABUT_WING, DECK_W - 1 + ABUT_WING
    bot = -WATER_DEPTH - 1
    xe = px + PIER_W - 1
    mid = px + PIER_W // 2
    cap = DECK_Y - 2
    w.fill(px, bot, z0, xe, -1, z1, FOOTING)
    w.fill(px, 0, z0, xe, cap - 1, z1, ABUTMENT)
    for nz, face in ((z1 + 1, '-z'), (z0 - 1, '+z')):     # cutwater noses, both sides
        w.fill(mid, bot, nz, mid, -1, nz, FOOTING)
        w.put(mid, 0, nz, STEP, facing=face)
    w.fill(px, cap, z0, xe, cap, z1, PIER_CAP)


def _truss_side(w, x0, x1, z):
    """One truss side at row z: a horizontal stripped-spruce sill log
    the full length one row under the deck (y = DECK_Y - 1); posts every POST_EVERY
    dropping into the deck row and standing straight on the sill; deck planks between
    the posts in the deck row (the floor runs out to the edge); a spruce-fence railing
    between the posts directly on those planks; an open window row
    braced by upside-down stairs at each post; the top plate."""
    y0 = DECK_Y + 1
    w.fill(x0, DECK_Y - 1, z, x1, DECK_Y - 1, z, SILL, axis='x')   # bottom base log
    for x in range(x0, x1 + 1):
        w.put(x, y0 + WALL_H - 1, z, PLATE)           # top plate
        if (x - x0) % POST_EVERY == 0:
            w.fill(x, DECK_Y, z, x, y0 + WALL_H - 2, z, POST)    # post on the sill log
            continue
        w.put(x, DECK_Y, z, EDGE)                     # deck planks under the fences
        w.put(x, y0, z, RAIL)                         # fence railing on the planks
        k = (x - x0) % POST_EVERY
        if k == 1:
            w.put(x, y0 + 2, z, BRACE, facing='-x', half='top')
        elif k == POST_EVERY - 1:
            w.put(x, y0 + 2, z, BRACE, facing='+x', half='top')


def _portal(w, x):
    """Portal at end wall x: 3-wide, 3-high opening under a dark-oak lintel with
    braced corners, spruce gable infill above."""
    y0 = DECK_Y + 1
    lo, hi = 1, DECK_W - 2
    w.put(x, y0 + 2, lo, BRACE, facing='-z', half='top')
    w.put(x, y0 + 2, hi, BRACE, facing='+z', half='top')
    w.fill(x, y0 + WALL_H - 1, 0, x, y0 + WALL_H - 1, DECK_W - 1, PLATE)   # lintel
    w.fill(x, y0 + WALL_H, lo, x, y0 + WALL_H, hi, WALL)                   # gable


def _roof(w, xa, xb):
    """Dark-oak gable over the deck, ridge along x at z = DECK_W // 2."""
    yp = DECK_Y + WALL_H                      # plate row
    mid = DECK_W // 2
    for i in range(mid + EAVE_OUT):           # front slope, eave first
        z = -EAVE_OUT + i
        zb = DECK_W - 1 + EAVE_OUT - i
        y = yp + i
        w.fill(xa, y, z, xb, y, z, ROOF, facing='+z')
        w.fill(xa, y, zb, xb, y, zb, ROOF, facing='-z')
    yr = yp + mid + EAVE_OUT - 1
    w.fill(xa, yr, mid, xb, yr, mid, RIDGE)
    w.fill(xa, yr + 1, mid, xb, yr + 1, mid, RIDGE_CAP)


def _lamp_post(w, x, z):
    w.fill(x, BANK_TOP, z, x, BANK_TOP + 1, z, LAMP_POST)
    w.put(x, BANK_TOP + 2, z, LAMP)


def build(w, x0, clear, piers=0, over='water'):
    """Build one bridge with its left deck end at x0.

    clear: clear span between the abutment faces. piers: piers in the span, evenly
    spaced. over: 'water' (river) or 'land' (dry gully, grass floor).
    Returns a dict of points for labels."""
    L = clear + 2 * ABUT_LEN                  # deck length
    x1 = x0 + L - 1
    za, zb = -SITE_Z, DECK_W - 1 + SITE_Z
    bot = -WATER_DEPTH - 1
    wa, wb = x0 + ABUT_LEN, x1 - ABUT_LEN     # the open span (water or gully)

    # ---- site: banks, river or gully
    _ground(w, x0 - APPROACH, wa - 1, za, zb)
    _ground(w, wb + 1, x1 + APPROACH, za, zb)
    if over == 'water':
        w.fill(wa, bot, za, wb, bot, zb, BED)
        w.fill(wa, -WATER_DEPTH, za, wb, -1, zb, 'water')
    else:
        w.fill(wa, bot, za, wb, bot, zb, 'dirt')
        w.fill(wa, -WATER_DEPTH, za, wb, -WATER_DEPTH, zb, 'grass_block')

    # ---- substructure
    _abutment(w, x0, wa - 1, wa - 1)
    _abutment(w, wb + 1, x1, wb + 1)
    pier_xs = []
    if piers:
        bay = (clear - piers * PIER_W) // (piers + 1)
        for i in range(piers):
            px = wa + bay * (i + 1) + PIER_W * i
            _pier(w, px)
            pier_xs.append(px)
    z = DECK_W // 2                           # middle stringer over the open span
    for x in range(wa, wb + 1):               # (beside the two sill logs, same row)
        if w.get(x, DECK_Y - 1, z) is None:
            w.put(x, DECK_Y - 1, z, STRINGER, axis='x')

    # ---- deck planks (the truss sides add the edge planks between posts), portals, roof
    w.fill(x0, DECK_Y, 1, x1, DECK_Y, DECK_W - 2, DECK)
    _truss_side(w, x0, x1, 0)
    _truss_side(w, x0, x1, DECK_W - 1)
    _portal(w, x0)
    _portal(w, x1)
    yp = DECK_Y + WALL_H
    for x in range(x0 + POST_EVERY, x1, POST_EVERY):   # tie beams over each inner post pair
        w.fill(x, yp + 1, 1, x, yp + 1, DECK_W - 2, PLATE)
    _roof(w, x0 - GABLE_OUT, x1 + GABLE_OUT)
    for x in range(x0 + POST_EVERY, x1, 2 * POST_EVERY):   # hanging lanterns, every other tie
        w.put(x, yp, DECK_W // 2, LAMP, hanging=True)

    # ---- approaches: one stone step up from the bank, lantern posts at each portal
    for x, f in ((x0 - 1, '+x'), (x1 + 1, '-x')):
        w.fill(x, BANK_TOP, 0, x, BANK_TOP, DECK_W - 1, STEP, facing=f)
        for z in (-1, DECK_W):
            _lamp_post(w, x, z)
        for dx in range(1, APPROACH):           # dirt path to the step
            xx = x - dx if f == '+x' else x + dx
            w.fill(xx, BANK_TOP - 1, 1, xx, BANK_TOP - 1, DECK_W - 2, 'dirt_path')

    w.replace(ABUTMENT, 'mossy_stone_bricks', 0.12, seed=3)
    w.replace(ABUTMENT, 'cracked_stone_bricks', 0.06, seed=4)

    return dict(x0=x0, x1=x1, L=L, wa=wa, wb=wb, piers=pier_xs, mid=(x0 + x1) / 2,
                plate=yp, ridge=yp + DECK_W // 2 + EAVE_OUT, walk=DECK_Y + 1)
