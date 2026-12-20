"""Stone arch bridge: role palette, constants and the builder shared by the scene.

A sibling of the ward stone bridge in the same castle stone palette (weathered
stone bricks, polished diorite accent, deepslate-brick second accent, chiseled
keystones, cobblestone foot, polished andesite kerbs) with different details:
the arch shape and the parapet are switches, and there are no merlons.

    ARCH_STYLE  'pointed'    (default, Derek's choice) gothic two-centred arches on a taller deck
                'round'      semicircular arches; narrower arches spring higher
                'segmental'  wide, flat arches with a deepslate-brick hood course
                'lintel'     flat smooth-stone lintels (the clapper bridge)
    PARAPET     'fence'      (default, Derek's choice) a stone-brick wall railing between stone-brick posts
                'posts'      low capped stone-brick posts with gaps between
                'solid'      a plain low wall with diorite slab coping
    stepped     (option) the deck climbs one block at a time from each bank to
                a raised crown in half-block slab steps (no stairs on the walk):
                each rise is a bottom-slab cell, then the full block; the steps
                sit over the supports, so every bay is level and its arch
                simply rises with the deck
    dry         (option) the same bridge over a dry hollow with a lane
    grid        (option, fence only) placed in world x: a lit fence post on every
                world x divisible by POST_GRID (10: posts only on x ending in 0), the
                approved rail everywhere between; LIT_POST picks the post's body and
                top piece (LIT_POSTS), the lantern standing on the top piece
    fence_material  (option, grid only) FENCE_MATERIAL picks the rail and grid-post
                material (FENCE_MATERIALS): any choice but the approved stone brick
                builds the rail in that wall block and each grid post as a 2-high
                wall post of the same block with the lantern on top (no full block)

    short span  one opening on shore abutments, no piers
    long span   several openings on piers in the water, upstream cutwaters

Frame (the repo's, inclusive ranges): x runs along the bridge, left bank to
right bank, seen from downstream; y is up; z runs INTO the build across the
deck: z = 0 is the downstream face, the deck is z 0 .. DECK_W-1 and the
cutwaters point upstream (+z). x = 0 is the first open cell beside the left
abutment; the abutments run back into the banks from x = -1 and x = span.
Design y is in-game y (water surface at sea level, 63).

Source tags on every constant:
    COUNT     derived from other constants
    user      chosen by the user (Derek)
    USER      the user's rule, as stated
    ESTIMATE  a design proposal: the user gave no measurements for this concept
"""
import math

from blockrender import World

# ---------------------------------------------------------------- switches
ARCH_STYLE = 'pointed'  # user (Derek chose): default arch; 'round' | 'segmental' | 'pointed' | 'lintel'
PARAPET = 'fence'       # user (Derek chose): default parapet; 'fence' | 'posts' | 'solid'
STEPPED = False         # ESTIMATE: default deck is flat; the scene renders both
DRY = False             # ESTIMATE: default is over water; the scene renders one span over land

# ---------------------------------------------------------------- the site
WATER_SURFACE = 63      # ESTIMATE: top face of the water at y=63 (sea level); top water blocks y=62
WATER_DEPTH = 3         # ESTIMATE: water blocks deep in the channel (y 60..62)
BED = WATER_SURFACE - WATER_DEPTH - 1      # COUNT: gravel bed row, y=59
REACH = 6               # ESTIMATE (context): water and bank shown up- and downstream of the deck
LAND = 3                # ESTIMATE (context): bank top shown beyond each abutment
ROAD_W = 3              # ESTIMATE: lane under the bridge in the over-land version
FLOOR_TOP = WATER_SURFACE - 1              # COUNT: the dry floor's grass sits where the water was

# ---------------------------------------------------------------- deck
DECK_W = 5              # ESTIMATE: overall width across z (z 0..4), as the ward bridge
WALK_W = DECK_W - 2     # COUNT: 3-wide walk between the parapets (z 1..3)
END_POST_H = 3          # ESTIMATE: bank-end lantern posts (cobble, wall, diorite), lantern on top
FENCE_POST_EVERY = 4    # ESTIMATE: 'fence' parapet: a post every 4 columns (and over each pier)
POSTS_EVERY = 3         # ESTIMATE: 'posts' parapet: a post every 3 columns (2-wide gaps)

# ---------------------------------------------------------------- world grid (opt-in: build(..., grid=True))
# The bridge placed in game with its 'fence' posts on the world grid, so paths
# started anywhere line up. x along the bridge is the in-game coordinate (world
# X or Z, whichever the bridge runs along).
POST_GRID = 10          # USER (Derek): posts only on x ending in 0, none on the 5s
LIGHT_GRID = 10         # USER: lanterns only on posts whose coordinate ends in 0 (every grid post)
GRID_WEST_X = 100       # ESTIMATE: example in-game x of the west bank-end post
# Lit grid post styles: name -> (body at rail level, top piece under the lantern).
# 'stone_bricks' as the body is the weathered stone-brick mix (_wall).
LIT_POSTS = {           # USER (Derek: diorite for both parts of the post as another version)
    'stone': ('stone_bricks', 'stone_brick_wall'),
    'stone_diorite_top': ('stone_bricks', 'diorite_wall'),
    'diorite_wall': ('diorite_wall', 'diorite_wall'),       # a thin 2-high diorite wall post
    'diorite_block': ('polished_diorite', 'diorite_wall'),
}
LIT_POST = 'stone'      # ESTIMATE: pending Derek's pick
# Fence materials (rail and grid posts in one material): name -> wall block.
FENCE_MATERIALS = {     # USER (Derek: keep the fence and post materials the same; try deepslate variants, diorite, etc.)
    'stone_brick': 'stone_brick_wall',              # the approved rail (posts by LIT_POST)
    'deepslate_brick': 'deepslate_brick_wall',
    'polished_deepslate': 'polished_deepslate_wall',
    'cobbled_deepslate': 'cobbled_deepslate_wall',
    'deepslate_tile': 'deepslate_tile_wall',
    'diorite': 'diorite_wall',
    'tuff_brick': 'tuff_brick_wall',
    'polished_blackstone_brick': 'polished_blackstone_brick_wall',
    'andesite': 'andesite_wall',
}
FENCE_MATERIAL = 'stone_brick'  # ESTIMATE: pending Derek's pick (Derek: rail and posts in one material, try deepslate, diorite, etc.)
FENCE_POST_H = 2        # USER (Derek: no block on the posts): a non-default fence's grid post is 2 walls high
GRID_END_EXTEND = 0     # pending Derek: columns to extend the deck onto each bank (only 0 is built)

# ---------------------------------------------------------------- supports
PIER_T = 3              # ESTIMATE: pier thickness along the bridge
BATTER = 1              # ESTIMATE: the cobblestone footing stands 1 proud of every pier face
FOOTING_TOP = WATER_SURFACE                # COUNT: footing course (cobble stairs) at y=63, one row out
CUTWATER_TOP = WATER_SURFACE + 2           # COUNT: y=65, deepslate-brick stair cap on the nose
SHORT_ABUT_STEPS = 2    # ESTIMATE: stepped short span: 2 steps on each abutment (crown +2)
STEP_PITCH = 2          # COUNT (user: every slope is slabs): a 1-block rise takes 2 columns, slab then full
LONG_ABUT_STEPS = 1     # ESTIMATE: stepped long span: 1 step on each abutment, 1 over each pier

# ---------------------------------------------------------------- arch styles
# Per style (all ESTIMATE): deck_h = walking level above the water surface;
# crown = masonry courses between the crown's top open row and the paving
# (ring, and the hood for 'segmental'); short / long = clear opening widths,
# left to right; rise = open rows at the crown of a segmental arch; ratio =
# the pointed arch's radius as a share of its width (1.0 = equilateral).
# Every arch of a bridge reaches the same crown under a flat deck, so a
# narrower round or pointed arch springs higher off its pier.
ARCH_STYLES = {
    'round': dict(deck_h=7, crown=1, short=(9,), long=(5, 7, 9, 7, 5)),
    'segmental': dict(deck_h=6, crown=2, short=(13,), long=(11, 13, 11), rise=3),
    'pointed': dict(deck_h=8, crown=1, short=(8,), long=(6, 8, 8, 8, 6), ratio=0.8),
    'lintel': dict(deck_h=5, crown=0, short=(6,), long=(5, 5, 5, 5, 5)),
}
PARAPETS = ('fence', 'posts', 'solid')

# ---------------------------------------------------------------- role palette
# The ward stone bridge's blocks (castle 'greymantle' style, light colourway),
# defined here so this module does not depend on the castle folder.
PALETTE = {
    'wall': 'stone_bricks',                 # masonry body (weathered by WEATHER)
    'base': 'cobblestone',                  # footings, foot of the abutments, end-post base
    'base_stairs': 'cobblestone_stairs',    # footing ledge
    'trim_stairs': 'stone_brick_stairs',    # cornice, soffit smoothing (never on the walk)
    'pave_slab': 'stone_brick_slab',        # deck steps: every walking slope is a slab
    'rail': 'stone_brick_wall',             # fence railing, end-post shaft
    'feature': 'chiseled_stone_bricks',     # keystones
    'accent_a': 'polished_diorite',         # voussoir ring, end-post head
    'accent_a_stairs': 'polished_diorite_stairs',
    'accent_a_slab': 'polished_diorite_slab',   # post caps and coping
    'accent_b': 'deepslate_bricks',         # segmental hood course
    'accent_b_stairs': 'deepslate_brick_stairs',  # springers, cutwater caps
    'pave': 'stone_bricks', 'kerb': 'polished_andesite',
    'kerb_slab': 'polished_andesite_slab',  # kerb on the deck steps
    'lintel': 'smooth_stone',               # the lintel style's deck slabs (the castle's paving)
    'light': 'lantern',
    'bank_top': 'grass_block', 'bank_soil': 'dirt', 'bank_rock': 'stone',
    'bed': 'gravel', 'water': 'water', 'path': 'dirt_path',
}
# ESTIMATE (the castle style's weathering mix): every plain wall block by position
WEATHER = (('stone_bricks', 70), ('cracked_stone_bricks', 18), ('mossy_stone_bricks', 12))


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


def _wall(w, x, y, z):
    w.put(x, y, z, _pick(WEATHER, x, y, z))


def _r(v):
    return int(math.floor(v + 0.5))


# ---------------------------------------------------------------- arch shapes
def profile(style, n):
    """Open rows above the springing line for each of the n columns of one arch."""
    s = ARCH_STYLES[style]
    if style == 'round':                       # semicircle on the opening's width
        a = n / 2
        return [max(1, _r(math.sqrt(max(0.0, a * a - (i + 0.5 - a) ** 2)))) for i in range(n)]
    if style == 'segmental':                   # circle through both springings and the crown
        a, rise = n / 2, s['rise']
        r = (a * a + rise * rise) / (2 * rise)
        yc = rise - r
        return [max(1, min(rise, _r(yc + math.sqrt(max(0.0, r * r - (i + 0.5 - a) ** 2)))))
                for i in range(n)]
    if style == 'pointed':                     # two-centred: each half an arc of radius R
        R = s['ratio'] * n
        out = []
        for i in range(n):
            u = i + 0.5
            u = u if u <= n / 2 else n - u     # mirror the right half onto the left
            out.append(max(1, _r(math.sqrt(max(0.0, R * R - (u - R) ** 2)))))
        return out
    raise ValueError(style)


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


def deck_levels(span, piers, stepped, abut_steps, abut_len):
    """Deck level (0 = flat) for every x from -abut_len to span+abut_len-1, and
    the step cells [(x, facing)].

    Stepped: from each bank the deck climbs one block at each step cell, which
    carries a bottom slab (half a block) on its level, so the walk grades
    level, slab, level + 1. The step cells are every STEP_PITCH-th cell of the
    abutment counted back from the channel (so each slab has a full cell
    above it before the next one) and the first (bank-side) cell of every
    pier up to the middle. Left half computed, right half mirrored, so the
    crown sits in the middle and every bay is level."""
    xs = range(-abut_len, span + abut_len)
    if not stepped:
        return {x: 0 for x in xs}, []
    mid = (span - 1) / 2
    steps = [-1 - STEP_PITCH * k for k in range(abut_steps)]
    assert not steps or steps[-1] > -abut_len + 1, 'abutment too short for its slab steps'
    steps += [p0 for (p0, p1) in piers if p1 < mid]
    lev = {}
    for x in xs:
        m = x if x <= mid else span - 1 - x
        lev[x] = sum(1 for s in steps if s < m)
    cells = [(s, '+x') for s in steps] + [(span - 1 - s, '-x') for s in steps]
    return lev, sorted(cells)


# ---------------------------------------------------------------- terrain
def terrain(w, span, walk, dry=False, p=PALETTE):
    """Channel (water, or a dry grassy floor with a lane) between x 0..span-1,
    banks either side sloping 1:1 up to the walking level. Returns the box shown."""
    app = walk - WATER_SURFACE
    x0, x1 = -app - LAND, span + app + LAND - 1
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
            top = min(WATER_SURFACE - 1 + d, walk - 1)
            for y in range(BED, top + 1):
                w.put(x, y, z, p['bank_top'] if y == top else
                      p['bank_soil'] if y >= top - 2 else p['bank_rock'])
            if (x < -app or x >= span + app) and 1 <= z <= DECK_W - 2 and top == walk - 1:
                w.put(x, top, z, p['path'])           # approach path in line with the walk
    return x0, x1, z0, z1


# ---------------------------------------------------------------- the bridge
def _lit_post(w, x, y, z, p=PALETTE, style=LIT_POST):
    """A grid fence post with a lantern, in one of the LIT_POSTS styles: the
    body at rail level ('stone_bricks' = the weathered mix), the top piece
    above it, the lantern standing on the top piece (a lantern can stand on a
    wall post in game)."""
    body, top = LIT_POSTS[style]
    if body == 'stone_bricks':
        _wall(w, x, y, z)
    else:
        w.put(x, y, z, body)
    w.put(x, y + 1, z, top)
    w.put(x, y + 2, z, p['light'])


def _fence_post(w, x, y, z, wall, p=PALETTE):
    """A grid fence post in a non-default fence material: FENCE_POST_H wall
    blocks of the rail's material (the lowest at rail level), lantern on top."""
    for k in range(FENCE_POST_H):
        w.put(x, y + k, z, wall)
    w.put(x, y + FENCE_POST_H, z, p['light'])


def grid_origin(openings, arch=ARCH_STYLE, west_x=GRID_WEST_X):
    """World offset (added to the build's local x) that puts the west bank-end
    post (local xa) on world x = west_x. openings is unused (xa depends on the
    arch's deck height alone) but kept so callers name the bridge they place."""
    if west_x % POST_GRID:
        raise ValueError(f'west_x {west_x} is not on the {POST_GRID}-grid (a world x ending in 0)')
    xa = -ARCH_STYLES[arch]['deck_h'] - GRID_END_EXTEND
    return west_x - xa


def build_bridge(w, openings, arch=ARCH_STYLE, parapet=PARAPET, stepped=STEPPED,
                 dry=DRY, abut_steps=None, p=PALETTE, grid=False, ox=0, lit_post=LIT_POST,
                 fence_material=FENCE_MATERIAL):
    """Build one stone arch bridge (and its banks) into World w.

    openings: clear width of each opening, left to right; one = shore
    abutments only, more = piers in the water. arch / parapet: the style
    switches. grid (fence parapet only): a lit fence post (style lit_post,
    one of LIT_POSTS) on every column whose world x (local x + ox) is
    divisible by POST_GRID, the rail everywhere else; blocks still go in at
    local x. fence_material (one of FENCE_MATERIALS; anything but the
    default needs grid): the rail and the grid posts in that wall block, each
    post a FENCE_POST_H-high wall post with the lantern on top (lit_post is
    then unused). Returns an info dict for labels and notes."""
    if arch not in ARCH_STYLES:
        raise ValueError(f'arch must be one of {sorted(ARCH_STYLES)}, not {arch!r}')
    if parapet not in PARAPETS:
        raise ValueError(f'parapet must be one of {PARAPETS}, not {parapet!r}')
    if grid and parapet != 'fence':
        raise ValueError(f'grid mode places fence posts; parapet {parapet!r} has none to place')
    if lit_post not in LIT_POSTS:
        raise ValueError(f'lit_post must be one of {sorted(LIT_POSTS)}, not {lit_post!r}')
    if fence_material not in FENCE_MATERIALS:
        raise ValueError(f'fence_material must be one of {sorted(FENCE_MATERIALS)}, '
                         f'not {fence_material!r}')
    custom_fence = fence_material != 'stone_brick'
    if custom_fence and not grid:
        raise ValueError('fence_material: other materials are drawn on the world grid only (grid=True)')
    rail = FENCE_MATERIALS[fence_material]
    assert POST_GRID % LIGHT_GRID == 0, 'every grid post is lit'
    if GRID_END_EXTEND:
        raise NotImplementedError('GRID_END_EXTEND: extending the deck onto the banks is pending Derek')
    S = ARCH_STYLES[arch]
    walk0 = WATER_SURFACE + S['deck_h']          # flat walking level
    app = S['deck_h']                            # abutment length = 1:1 bank run
    bays, piers, span = layout(openings)
    if abut_steps is None:
        abut_steps = SHORT_ABUT_STEPS if not piers else LONG_ABUT_STEPS
    lev, steps = deck_levels(span, piers, stepped, abut_steps, app)
    xa, xb = -app, span + app - 1
    walk = {x: walk0 + lev[x] for x in lev}
    box = terrain(w, span, walk0, dry, p)
    W = DECK_W

    # --- arches: first solid row (soffit) per bay column, spring per bay
    top, springs, rises, profiles = {}, [], [], []
    for (b0, b1) in bays:
        n = b1 - b0 + 1
        crown_top = walk[b0] - 2 - S['crown']    # top open row at the crown
        prof = [crown_top - WATER_SURFACE + 1] * n if arch == 'lintel' else profile(arch, n)
        spring = crown_top - max(prof) + 1
        assert spring >= WATER_SURFACE, f'{arch} arch of {n} would spring below the water'
        springs.append(spring)
        rises.append(max(prof))
        profiles.append(prof)
        for i, h in enumerate(prof):
            top[b0 + i] = spring + h

    # --- masonry: abutments, piers and spandrels up to the deck's face row
    for x in range(xa, xb + 1):
        y0 = top.get(x, BED + 1)
        for z in range(W):
            for y in range(y0, walk[x] - 1):
                _wall(w, x, y, z)

    # --- piers: cutwater upstream, battered cobblestone footing all round
    for (p0, p1) in piers:
        pm = (p0 + p1) // 2
        body = {(x, z) for x in range(p0, p1 + 1) for z in range(W)}
        z1, z2 = W, W + 1                        # nose rows beyond the upstream face
        for x in range(p0, p1 + 1):
            for y in range(BED + 1, CUTWATER_TOP + 1):
                _wall(w, x, y, z1)
            w.put(x, CUTWATER_TOP + 1, z1, p['accent_b_stairs'], facing='-z')
            body.add((x, z1))
        for y in range(BED + 1, CUTWATER_TOP):
            _wall(w, pm, y, z2)
        w.put(pm, CUTWATER_TOP, z2, p['accent_b_stairs'], facing='-z')
        for x in (p0, p1):                        # shoulders beside the tip, one lower
            if x != pm:
                for y in range(BED + 1, CUTWATER_TOP - 1):
                    w.put(x, y, z2, p['base'])
                w.put(x, CUTWATER_TOP - 1, z2, p['accent_b_stairs'], facing='-z')
                body.add((x, z2))
        body.add((pm, z2))
        foot = {}
        for (x, z) in body:
            for dx, dz, f in ((1, 0, '-x'), (-1, 0, '+x'), (0, 1, '-z'), (0, -1, '+z')):
                c = (x + dx, z + dz)
                if c not in body and c not in foot:
                    foot[c] = f
        for (x, z), f in foot.items():
            for y in range(BED + 1, FOOTING_TOP):
                w.put(x, y, z, p['base'])
            if not dry or FOOTING_TOP > FLOOR_TOP:
                w.put(x, FOOTING_TOP, z, p['base_stairs'], facing=f)

    # --- cobblestone foot where the abutment faces meet the bank slope
    for x in list(range(xa, 0)) + list(range(span, xb + 1)):
        d = -1 - x if x < 0 else x - span
        y = (FLOOR_TOP if dry else min(WATER_SURFACE - 1 + d, walk0 - 1)) + 1
        if y <= walk0 - 3:
            for z in (0, W - 1):
                w.put(x, y, z, p['base'])

    # --- face details of each opening: ring, keystone, springers, soffit stairs, hood
    ring_cells = set()
    for (b0, b1), spring, prof in zip(bays, springs, profiles):
        n = b1 - b0 + 1
        if arch == 'lintel':
            continue
        mid = sorted({b0 + (n - 1) // 2, b0 + n // 2})
        for z in range(W):
            face = z in (0, W - 1)
            for x in range(b0, b1 + 1):
                if face:
                    w.put(x, top[x], z, p['feature'] if x in mid else p['accent_a'])
                    ring_cells.add((x, top[x]))
                for nb, toward in ((x - 1, '-x'), (x + 1, '+x')):
                    if nb in top and b0 <= nb <= b1 and top[nb] < top[x]:
                        if face:
                            for y in range(top[nb], top[x]):
                                w.put(nb, y, z, p['accent_a'])
                                ring_cells.add((nb, y))
                        w.put(x, top[x] - 1, z, p['accent_a_stairs'] if face else p['trim_stairs'],
                              facing=toward, half='top')
            if face:
                for x, nb, f in ((b0, b0 - 1, '-x'), (b1, b1 + 1, '+x')):
                    for y in range(spring, top[x] + 1):       # jamb ring up the support
                        w.put(nb, y, z, p['accent_a'])
                        ring_cells.add((nb, y))
                    if top[x] - spring >= 2:                 # springer in the corner
                        w.put(x, top[x] - 1, z, p['accent_b_stairs'], facing=f, half='top')
    if arch == 'segmental':                      # deepslate-brick hood outside the ring
        for (x, y) in sorted(ring_cells):
            for c in ((x, y + 1),):
                if c in ring_cells or c[0] not in walk or c[1] > walk[c[0]] - 2:
                    continue
                b = w.get(c[0], c[1], 0)
                if b is not None and b.name in dict(WEATHER):
                    for z in (0, W - 1):
                        w.put(c[0], c[1], z, p['accent_b'])

    # --- deck: paving and kerbs (lintels across each lintel bay), face rows, cornice
    lintel = set()
    if arch == 'lintel':
        for (b0, b1) in bays:
            lintel.update(range(b0 - 1, b1 + 2))
    for x in range(xa, xb + 1):
        y = walk[x] - 1
        for z in range(W):
            if x in lintel:
                w.put(x, y, z, p['lintel'])
            elif z in (0, W - 1):
                _wall(w, x, y, z)
            else:
                w.put(x, y, z, p['kerb'] if z in (1, W - 2) else p['pave'])
        for zc, f in ((-1, '+z'), (W, '-z')):
            if w.get(x, y, zc) is None:
                w.put(x, y, zc, p['trim_stairs'], facing=f, half='top')
    # steps: a bottom slab across the walk (kerbs included) on the low cell before
    # each rise, so every walking slope is half-block slabs, never stairs
    step_x = {}
    for x, f in steps:
        step_x[x] = f
        for z in range(1, W - 1):
            w.put(x, walk[x], z, p['kerb_slab'] if z in (1, W - 2) else p['pave_slab'], half='bottom')

    # --- parapet on both faces: base level beside a step is the higher neighbour's
    para = {x: max(walk[n] for n in (x - 1, x, x + 1) if n in walk) for x in walk}
    pier_mid = [(p0 + p1) // 2 for (p0, p1) in piers]
    post_x, lit_x = set(), set()
    if grid:                                     # world grid: replaces every-4, pier and step posts
        post_x = {x for x in range(xa + 1, xb) if (x + ox) % POST_GRID == 0}
        lit_x = set(post_x)
    elif parapet == 'fence':
        post_x = {x for x in range(xa, xb + 1) if (x - xa) % FENCE_POST_EVERY == 0}
        post_x |= set(pier_mid) | set(step_x)
    elif parapet == 'posts':
        post_x = {x for x in range(xa, xb + 1) if (x - xa) % POSTS_EVERY == 0}
        post_x |= set(step_x) | {xb}
    for z in (0, W - 1):
        for x in range(xa + 1, xb):
            y = para[x]
            for yy in range(walk[x], y):         # beside a step: wall under the raised piece
                _wall(w, x, yy, z)
            if parapet == 'solid':
                _wall(w, x, y, z)
                w.put(x, y + 1, z, p['accent_a_slab'], half='bottom')
            elif x in lit_x and custom_fence:
                _fence_post(w, x, y, z, rail, p)
            elif x in lit_x:
                _lit_post(w, x, y, z, p, lit_post)
            elif x in post_x:
                _wall(w, x, y, z)
                w.put(x, y + 1, z, p['accent_a_slab'], half='bottom')
            elif parapet == 'fence':
                w.put(x, y, z, rail if custom_fence else p['rail'])
        for x in (xa, xb):                       # bank-end lantern posts
            y = walk[x]
            w.put(x, y, z, p['base'])
            for yy in range(y + 1, y + END_POST_H - 1):
                w.put(x, yy, z, p['rail'])
            w.put(x, y + END_POST_H - 1, z, p['accent_a'])
            w.put(x, y + END_POST_H, z, p['light'])

    crown = max(lev.values())
    return dict(bays=bays, piers=piers, span=span, lev=lev, walk=walk, walk0=walk0,
                steps=sorted(step_x), crown=crown, xa=xa, xb=xb, length=xb - xa + 1,
                springs=springs, rises=rises, profiles=profiles, box=box, arch=arch,
                parapet=parapet, stepped=stepped, dry=dry, openings=list(openings),
                deck_h=S['deck_h'], posts=sorted(post_x), grid=grid, ox=ox,
                grid_posts=[(x, x + ox, x in lit_x) for x in sorted(post_x)] if grid else [],
                lit_post=lit_post if grid and not custom_fence else None,
                fence_material=fence_material, rail=rail if parapet == 'fence' else None)


def build(openings, arch=ARCH_STYLE, parapet=PARAPET, stepped=STEPPED, dry=DRY, abut_steps=None,
          grid=False, west_x=GRID_WEST_X, lit_post=LIT_POST, fence_material=FENCE_MATERIAL):
    """A fresh World with terrain and one bridge. Returns (world, info).

    grid=True places the bridge in world x: the west bank-end post on west_x
    and a lit fence post (style lit_post, one of LIT_POSTS) on every world x
    divisible by POST_GRID (ending in 0) between the bank ends. The World is
    then in world x; info keeps the bridge's local x (bays, walk, xa, ...) and
    gives the offset as info['ox'] (world x = local x + ox). fence_material
    (grid only, unless the default): rail and grid posts in one of
    FENCE_MATERIALS."""
    if not grid:
        w = World()
        info = build_bridge(w, openings, arch=arch, parapet=parapet, stepped=stepped,
                            dry=dry, abut_steps=abut_steps, fence_material=fence_material)
        return w, info
    ox = grid_origin(openings, arch, west_x)
    local = World()
    info = build_bridge(local, openings, arch=arch, parapet=parapet, stepped=stepped,
                        dry=dry, abut_steps=abut_steps, grid=True, ox=ox, lit_post=lit_post,
                        fence_material=fence_material)
    w = World()
    for (x, y, z), b in local.blocks.items():
        w.blocks[(x + ox, y, z)] = b
    return w, info


def short(arch=ARCH_STYLE):
    """The short span's openings for an arch style."""
    return ARCH_STYLES[arch]['short']


def long(arch=ARCH_STYLE):
    """The long span's openings for an arch style."""
    return ARCH_STYLES[arch]['long']
