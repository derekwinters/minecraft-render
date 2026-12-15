"""Stone clapper bridge: role palette, constants and the builder shared by the scene.

A rustic clapper bridge: big flat stone lintels (smooth stone) laid across
chunky, battered rubble piers (cobblestone, mossy stone bricks, stone,
andesite) with pointed cutwaters on the upstream side. No arches. A low kerb
of stone-brick slabs runs along both deck edges, broken by simple stone posts
over the piers; lanterns only on the four bridge-end posts.

    short span   one lintel bay between the two shore abutments, no piers
    long span    several lintel bays on piers standing in the water
    stepped      (option) the deck climbs one block at a time from each bank
                 to a raised crown, a stair at each step; the steps sit over
                 the supports (abutments and piers), so every lintel lies flat

Frame (the repo's, inclusive ranges): x runs along the bridge, left bank to
right bank, seen from downstream; y is up; z runs INTO the build across the
deck: z = 0 is the downstream face, the deck is z 0 .. DECK_W-1, the upstream
face is z = DECK_W-1 and the cutwaters point upstream (+z). x = 0 is the first
open cell beside the left abutment; the abutments run back into the banks from
x = -1 and x = span. Design y is in-game y (water surface at sea level, 63).

Source tags on every constant:
    COUNT     derived from other constants
    ESTIMATE  a design proposal: the user gave no measurements for this concept
"""
from blockrender import World

# ---------------------------------------------------------------- the site
WATER_SURFACE = 63      # ESTIMATE: top face of the water at y=63 (sea level); top water blocks y=62
WATER_DEPTH = 3         # ESTIMATE: water blocks deep in the channel (y 60..62)
BED = WATER_SURFACE - WATER_DEPTH - 1      # COUNT: gravel bed row, y=59
DECK_HEIGHT = 4         # ESTIMATE: lintel row above the water surface: lintels at y=67,
                        # walking level y=68, 4 open rows (y 63..66) under a flat deck
DECK_Y = WATER_SURFACE + DECK_HEIGHT       # COUNT: y of the deck (lintel) blocks, 67
WALK_Y = DECK_Y + 1     # COUNT: walking level of the flat deck and of the banks, 68
APPROACH = WALK_Y - WATER_SURFACE          # COUNT: 5; the banks slope 1:1 from the water
                                           # to the walking level over 5 columns
REACH = 6               # ESTIMATE (context): water and bank shown up- and downstream of the deck
LAND = 3                # ESTIMATE (context): bank top shown beyond each abutment

# ---------------------------------------------------------------- deck
DECK_W = 5              # ESTIMATE: overall width across z (z 0..4): kerb, 3-wide walk, kerb
WALK_W = DECK_W - 2     # COUNT: 3-wide walk between the kerbs (z 1..3)
POST_LANTERN = True     # ESTIMATE: lanterns on the four bridge-end posts only (kept subtle)

# ---------------------------------------------------------------- supports
ABUT_LEN = APPROACH     # COUNT: 5; each abutment runs 5 back into the bank, so the deck
                        # meets the bank top flush where the 1:1 slope ends
PIER_T = 3              # ESTIMATE: pier thickness along the bridge (x) above the footing
BUTTRESS = 1            # ESTIMATE: piers and abutments stand 1 proud of both deck faces,
                        # topped 2 below the deck with a sloped stair cap (chunky, no crenels)
BATTER = 1              # ESTIMATE: the footing courses stand 1 proud of the pier on every
                        # face (a one-step batter, finished with sloped stairs)
FOOTING_TOP = WATER_SURFACE                # COUNT: top footing course y=63, one row out of the water
CUTWATER_TOP = DECK_Y - 3                  # COUNT: y=64; the upstream nose stops 3 below the
                        # deck and is capped with stairs sloping down to its tip
SHORT_OPENING = 6       # ESTIMATE: short span clear opening between the abutment faces
LONG_OPENING = 5        # ESTIMATE: clear opening of each long-span bay
LONG_BAYS = 5           # ESTIMATE: long span bays (4 piers); odd, so one bay is the crown
LONG_SPAN = LONG_BAYS * LONG_OPENING + (LONG_BAYS - 1) * PIER_T   # COUNT: 37 between abutments

# ---------------------------------------------------------------- stepped deck option
STEPPED = False         # ESTIMATE: default deck; the scene renders both
SHORT_ABUT_STEPS = 2    # ESTIMATE: steps on each abutment of the stepped short span (crown +2)
LONG_ABUT_STEPS = 1     # ESTIMATE: steps on each abutment of the stepped long span; with one
                        # step over each pier the crown bay stands +3 (lintel y=70, walking y=71)

# ---------------------------------------------------------------- dry crossing
ROAD_W = 3              # ESTIMATE: lane under the bridge in the over-land version
FLOOR_TOP = WATER_SURFACE - 1              # COUNT: the dry floor's grass sits where the water was

# ---------------------------------------------------------------- role palette
PALETTE = {
    'lintel': 'smooth_stone',               # the big deck slabs, one per bay
    'bearing': 'stone_bricks',              # deck stones over the supports, top course of piers
    'step': 'stone_brick_stairs',           # walk and kerb steps of the stepped deck
    'kerb': 'stone_brick_slab',             # low kerb along both deck edges
    'post': 'stone_bricks',                 # simple stone posts
    'post_cap': 'stone_brick_slab',
    'post_shaft': 'stone_brick_wall',       # bridge-end posts: brick, wall, lantern
    'light': 'lantern',
    'rubble_cap': 'cobblestone_stairs',     # batter ledges and cutwater caps
    'bank_top': 'grass_block', 'bank_soil': 'dirt', 'bank_rock': 'stone',
    'bed': 'gravel', 'water': 'water', 'path': 'dirt_path',
}
# ESTIMATE: rubble mix of the piers and abutments (weights). Below FOOTING_TOP the
# mossy share doubles (wet courses).
RUBBLE = (('cobblestone', 50), ('mossy_stone_bricks', 18), ('andesite', 14),
          ('stone', 10), ('cracked_stone_bricks', 8))
BEARING_MIX = (('stone_bricks', 70), ('mossy_stone_bricks', 20), ('cracked_stone_bricks', 10))


def _pick(mix, x, y, z, salt=0):
    """A fixed pseudo-random choice from (name, weight) pairs by position."""
    h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (salt * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    r = h % sum(wt for _, wt in mix)
    for name, wt in mix:
        if r < wt:
            return name
        r -= wt
    return mix[-1][0]


def rubble(x, y, z):
    mix = RUBBLE
    if y <= FOOTING_TOP:
        mix = tuple((n, wt * 2 if n == 'mossy_stone_bricks' else wt) for n, wt in mix)
    return _pick(mix, x, y, z)


# ---------------------------------------------------------------- layout
def layout(openings, pier_t=PIER_T):
    """Bays [(x0, x1)] (open cells) and piers [(x0, x1)] between them; span = clear length."""
    bays, piers, x = [], [], 0
    for k, n in enumerate(openings):
        bays.append((x, x + n - 1))
        x += n
        if k < len(openings) - 1:
            piers.append((x, x + pier_t - 1))
            x += pier_t
    return bays, piers, x


def deck_levels(span, piers, stepped, abut_steps):
    """Deck level (0 = flat) for every x from -ABUT_LEN to span+ABUT_LEN-1.

    Stepped: from each bank the deck climbs one block at each step cell; the
    step cells are the last `abut_steps` cells of the abutment and the first
    (bank-side) cell of every pier up to the middle. Left half computed, right
    half mirrored, so the crown sits in the middle."""
    xs = range(-ABUT_LEN, span + ABUT_LEN)
    if not stepped:
        return {x: 0 for x in xs}, []
    mid = (span - 1) / 2
    steps = [-1 - k for k in range(abut_steps)]
    steps += [p0 for (p0, p1) in piers if p1 < mid]
    lev = {}
    for x in xs:
        m = x if x <= mid else span - 1 - x
        lev[x] = sum(1 for s in steps if s < m)
    # stair cells: the low cell before each rise, both halves
    stairs = [(s, '+x') for s in steps] + [(span - 1 - s, '-x') for s in steps]
    return lev, sorted(stairs)


# ---------------------------------------------------------------- terrain
def bank_top(d):
    """Top block y of the bank d columns back from the water's edge (1:1 slope)."""
    return min(WATER_SURFACE - 1 + d, WALK_Y - 1)


def terrain(w, span, dry=False, p=PALETTE):
    """Channel (water, or a dry grassy floor with a lane) between x 0..span-1,
    sloped banks either side. Returns the box shown."""
    x0, x1 = -ABUT_LEN - LAND, span + ABUT_LEN + LAND - 1
    z0, z1 = -REACH, DECK_W - 1 + REACH
    lane0 = (span - ROAD_W) // 2
    for x in range(x0, x1 + 1):
        d = -1 - x if x < 0 else x - span if x >= span else None
        for z in range(z0, z1 + 1):
            if d is None:
                if dry:
                    w.fill(x, BED, z, x, FLOOR_TOP - 1, z, p['bank_soil'])
                    road = lane0 <= x < lane0 + ROAD_W
                    w.put(x, FLOOR_TOP, z, p['path'] if road else p['bank_top'])
                else:
                    w.put(x, BED, z, p['bed'])
                    w.fill(x, BED + 1, z, x, WATER_SURFACE - 1, z, p['water'])
                continue
            top = bank_top(d)
            for y in range(BED, top + 1):
                w.put(x, y, z, p['bank_top'] if y == top else
                      p['bank_soil'] if y >= top - 2 else p['bank_rock'])
            # the approach path on the bank top, in line with the walk
            if x < -ABUT_LEN or x >= span + ABUT_LEN:
                if 1 <= z <= DECK_W - 2 and top == WALK_Y - 1:
                    w.put(x, top, z, p['path'])
    return x0, x1, z0, z1


# ---------------------------------------------------------------- masonry
def _support(w, xr, deck_y_at, nose, dry):
    """One rubble support (pier or abutment) over the columns x in xr.

    Body: x in xr, z 0..DECK_W-1, from the bed up to under the deck, plus a
    BUTTRESS row on each face stopping 2 below the deck; with `nose`, a
    pointed cutwater upstream beyond it (2 rows: full width, then the tip).
    Footing: the body footprint grown by BATTER (Manhattan, so the corners
    are chamfered) up to FOOTING_TOP. Every column lower than a neighbour gets
    a sloped cap stair facing that neighbour: batter ledges and nose caps."""
    x0, x1 = xr[0], xr[-1]
    top = {}
    for x in xr:
        for z in range(-BUTTRESS, DECK_W + BUTTRESS):
            top[(x, z)] = deck_y_at(x) - (1 if 0 <= z < DECK_W else 2)
    if nose:
        xm, hw = (x0 + x1) // 2, (x1 - x0) // 2
        for d in range(1, hw + 2):
            for x in range(xm - (hw - d + 1), xm + (hw - d + 1) + 1):
                top[(x, DECK_W - 1 + BUTTRESS + d)] = CUTWATER_TOP - (d - 1)
    body = dict(top)
    for (x, z) in list(body):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for k in range(1, BATTER + 1):
                c = (x + dx * k, z + dz * k)
                if c not in body:
                    top[c] = max(top.get(c, -999), FOOTING_TOP)
    base = BED + 1
    for (x, z), t in top.items():
        for y in range(base, t + 1):
            under_deck = (x, z) in body and z < DECK_W and y == t
            w.put(x, y, z, _pick(BEARING_MIX, x, y, z, 1) if under_deck else rubble(x, y, z))
    # sloped caps on every column lower than a neighbour (toward the highest one)
    for (x, z), t in top.items():
        best = None
        for dx, dz, f in ((1, 0, '+x'), (-1, 0, '-x'), (0, 1, '+z'), (0, -1, '-z')):
            tn = top.get((x + dx, z + dz))
            if tn is not None and tn > t and (best is None or tn > best[0]):
                best = (tn, f)
        if best and w.get(x, t + 1, z) is None and (not dry or t + 1 > FLOOR_TOP):
            w.put(x, t + 1, z, PALETTE['rubble_cap'], facing=best[1])
    return top


def build_bridge(w, openings, stepped=STEPPED, abut_steps=None, dry=False, p=PALETTE):
    """Build one clapper bridge (and its banks) into World w.

    openings: clear width of each bay, left to right; one bay = shore abutments
    only, more = piers in the water. stepped: the stepped deck option.
    Returns an info dict for labels and notes."""
    bays, piers, span = layout(openings)
    if abut_steps is None:
        abut_steps = SHORT_ABUT_STEPS if not piers else LONG_ABUT_STEPS
    lev, stairs = deck_levels(span, piers, stepped, abut_steps)
    box = terrain(w, span, dry, p)
    dy = lambda x: DECK_Y + lev[x]                                   # noqa: E731
    xa, xb = -ABUT_LEN, span + ABUT_LEN - 1

    # supports: abutments (no nose) and piers (cutwater upstream)
    for r in (range(xa, 0), range(span, xb + 1)):
        _support(w, list(r), dy, nose=False, dry=dry)
    for (p0, p1) in piers:
        _support(w, list(range(p0, p1 + 1)), dy, nose=True, dry=dry)

    # deck: one smooth-stone lintel per bay, bearing 1 on each support;
    # stone bricks over the rest of the supports
    lintel = set()
    for (b0, b1) in bays:
        lintel.update(range(b0 - 1, b1 + 2))
    for x in range(xa, xb + 1):
        for z in range(DECK_W):
            w.put(x, dy(x), z, p['lintel'] if x in lintel else _pick(BEARING_MIX, x, 0, z, 2))
    # steps: a stair across the whole width on the low cell before each rise
    stair_x = {}
    for x, f in stairs:
        stair_x[x] = f
        w.fill(x, dy(x) + 1, 0, x, dy(x) + 1, DECK_W - 1, p['step'], facing=f)
    # kerbs on both edges (the step stairs serve as kerb on the step cells)
    for x in range(xa, xb + 1):
        if x in stair_x:
            continue
        for z in (0, DECK_W - 1):
            w.put(x, dy(x) + 1, z, p['kerb'], half='bottom')
    # posts: lantern posts at the bridge ends, plain posts over each pier
    posts = []
    for x in (xa, xb):
        for z in (0, DECK_W - 1):
            w.put(x, dy(x) + 1, z, p['post'])
            w.put(x, dy(x) + 2, z, p['post_shaft'])
            if POST_LANTERN:
                w.put(x, dy(x) + 3, z, p['light'])
        posts.append(x)
    for (p0, p1) in piers:
        pm = (p0 + p1) // 2
        if pm in stair_x:
            pm += 1
        for z in (0, DECK_W - 1):
            w.put(pm, dy(pm) + 1, z, p['post'])
            w.put(pm, dy(pm) + 2, z, p['post_cap'], half='bottom')
        posts.append(pm)

    crown = max(lev.values())
    return dict(bays=bays, piers=piers, span=span, lev=lev, stairs=sorted(stair_x),
                crown=crown, xa=xa, xb=xb, length=xb - xa + 1, posts=posts, box=box,
                stepped=stepped, dry=dry, openings=list(openings))


def build(openings, stepped=STEPPED, dry=False, abut_steps=None):
    """A fresh World with terrain and one bridge. Returns (world, info)."""
    w = World()
    info = build_bridge(w, openings, stepped=stepped, abut_steps=abut_steps, dry=dry)
    return w, info


SHORT = (SHORT_OPENING,)                   # COUNT: the short span's openings
LONG = (LONG_OPENING,) * LONG_BAYS         # COUNT: the long span's openings
