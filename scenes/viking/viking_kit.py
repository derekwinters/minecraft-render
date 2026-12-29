"""Viking style kit: the role palette and the shared builders of the viking style.

Every viking module and the village concept are built from these helpers, so
a material change in PALETTE (or a proportion in a builder's defaults) reaches
every render. Coordinates follow the repo rules: x across the front, y up,
z into the build, inclusive ranges, a block at (x, y, z) fills [x, x+1].

Ground convention used by every viking scene: the ground blocks sit at y = 0
(walking surface y = 1); a building's floor blocks replace the ground at
y = 0, so floors are flush with the yard; water blocks sit at y = -1 (surface
one block below the yard).

All proportions are ESTIMATE (a first design concept; nothing here is measured
from a build). The numbers are the builders' keyword defaults, named in
UPPER_CASE below, so a scene can override any of them.
"""
import math

# ---------------------------------------------------------------- role palette
# Every value: ESTIMATE (design choice for the concept).
PALETTE = {
    'ground': 'grass_block',
    'yard': 'coarse_dirt',             # trodden yards round doors and hearths
    'path': 'dirt_path',
    'gravel': 'gravel',
    'shore': 'sand',
    'water': 'water',
    'footing': 'cobblestone',          # stone sill course under every timber wall
    'footing_moss': 'mossy_cobblestone',
    'floor': 'spruce_planks',
    'post': 'stripped_spruce_log',     # posts, tie beams, door frames
    'frame': 'dark_oak_log',           # corner posts, gate posts, finial horns
    'wall': 'spruce_planks',           # stave (vertical plank) walls
    'infill': 'packed_mud',            # daub panels between posts on long walls
    'gable': 'dark_oak_planks',        # gable triangles
    'roof': 'spruce_stairs',           # shingled roof skin
    'roof_slab': 'dark_oak_slab',      # ridge cap
    'roof_full': 'spruce_planks',
    'verge': 'dark_oak_stairs',        # bargeboards along the gable verges
    'roof_under': 'spruce_planks',     # inner roof boarding
    'trim': 'spruce_stairs',           # bargeboards, porch and tower roofs
    'trim_slab': 'spruce_slab',
    'fence': 'spruce_fence',
    'door': 'spruce_door',
    'hatch': 'spruce_trapdoor',
    'palisade': 'spruce_log',
    'accent_red': 'red_terracotta',    # carved and painted accents, used sparingly
    'accent_gold': 'gold_block',
    'banner': 'red_banner',
    'light': 'lantern',
    'fire': 'campfire',
}
P = PALETTE

# ---------------------------------------------------------------- hall defaults
HALL_WALL_TOP = 4        # ESTIMATE: top row of the long walls (floor top y=1, so walls 4 rows incl. sill)
HALL_EAVE = 2            # ESTIMATE: roof runs 2 blocks past the long walls, down to y=3 (2 above the yard)
HALL_GABLE_OH = 1        # ESTIMATE: roof overhang past each gable wall
HALL_POST_STEP = 4       # ESTIMATE: spacing of the inner roof posts and the wall posts


def _rng(a, b):
    return range(min(a, b), max(a, b) + 1)


_FLIP = {'+x': '-x', '-x': '+x'}


def merge_mirrored(w, src, x0, x1):
    """Copy the blocks of `src` into `w` mirrored left-right across the span
    x0..x1 (x -> x0 + x1 - x), turning facings, walls and door hinges with them."""
    for (x, y, z), b in src.items():
        props = dict(b.props)
        for k in ('facing', 'wall'):
            if props.get(k) in _FLIP:
                props[k] = _FLIP[props[k]]
        if 'hinge' in props:
            props['hinge'] = 'right' if props['hinge'] == 'left' else 'left'
        w.put(x0 + x1 - x, y, z, b.name, **props)


def ground(w, x0, x1, z0, z1, block=None):
    """Grass (or `block`) at y = 0 over the inclusive rectangle."""
    w.fill(x0, 0, z0, x1, 0, z1, block or P['ground'])


def footing_mix(w, cells_y, seed=0):
    """Swap about a third of the given footing cells for mossy cobblestone (seeded)."""
    for i, (x, y, z) in enumerate(cells_y):
        if (x * 73856093 ^ y * 19349663 ^ z * 83492791 ^ seed) % 3 == 0:
            w.put(x, y, z, P['footing_moss'])


# ---------------------------------------------------------------- the hall
def hall(w, x0, z0, length, width, *, wall_top=HALL_WALL_TOP, eave=HALL_EAVE,
         gable_oh=HALL_GABLE_OH, bow=0, bow_len=5, sheer=(1, 2), post_step=HALL_POST_STEP,
         inner_posts=True, open_front=False, open_gable=False, gable_doors=(True, True), side_door=None,
         smoke_hole=True, finials='dragon', infill=True, seed=0):
    """A Norse timber hall: low walls on a stone sill, a steep roof whose eaves come
    down almost to the yard and whose ridge and eaves sweep up toward both gables
    (an upturned-hull line), crossed bargeboards with dragon-head finials, and an
    optional bow to the long walls (narrower at the ends, as at Trelleborg).

    x0, z0: left end, front wall (at the widest point). length: wall-to-wall along
    x. width: wall-to-wall across z at the middle (odd, so the ridge is one block).
    bow: how much narrower each long wall is over the last `bow_len` blocks.
    sheer: ridge lift over the last 3 blocks of the walls and over the gable
    overhang. open_gable: the left gable is open below a lintel (workshops).
    side_door: an x on the front wall to put a door in, with a notch
    in the eave over it. open_front: the front long wall is posts only (smithy).

    Returns a dict of key points for labels: 'zc', 'x1', 'ridge', 'door_x', ...
    """
    assert width % 2 == 1, 'width must be odd (one-block ridge)'
    x1 = x0 + length - 1
    hw_max = width // 2
    zc = z0 + hw_max
    ridge = wall_top + 1 + hw_max          # roof surface row right over the centre line
    xa, xb = x0 - gable_oh, x1 + gable_oh  # roof ends

    def hw(x):
        x = min(max(x, x0), x1)
        return hw_max - (bow if min(x - x0, x1 - x) < bow_len else 0)

    def lift(x):
        if x < x0 or x > x1:
            return sheer[1]
        return sheer[0] if min(x - x0, x1 - x) < 3 else 0

    def top(x, z):                         # roof surface row at a column
        return ridge + lift(x) - abs(z - zc)

    def inside(x, z):
        return x0 <= x <= x1 and abs(z - zc) <= hw(x)

    # floor, sill, walls ---------------------------------------------------------
    sill = []
    for x in _rng(x0, x1):
        h = hw(x)
        for z in _rng(zc - h, zc + h):
            w.put(x, 0, z, P['floor'])
            edge = x in (x0, x1) or abs(z - zc) == h
            if not edge:
                continue
            is_front = z < zc and abs(z - zc) == h
            if open_front and is_front and x not in (x0, x1):
                if (x - x0) % post_step == 0:
                    for y in _rng(1, top(x, z) - 1):
                        w.put(x, y, z, P['post'])
                continue
            if open_gable and x == x0 and abs(z - zc) < h:
                for y in _rng(wall_top + 1, top(x, z) - 1):
                    w.put(x, y, z, P['gable'])
                w.put(x, wall_top, z, P['post'], axis='z')     # lintel beam over the open end
                continue
            w.put(x, 1, z, P['footing'])
            sill.append((x, 1, z))
            for y in _rng(2, top(x, z) - 1):
                if x in (x0, x1):
                    blk = P['gable'] if y > wall_top else P['wall']
                else:
                    post = (x - x0) % post_step == 0
                    blk = P['post'] if post else (P['infill'] if infill and y <= wall_top else P['wall'])
                w.put(x, y, z, blk)
        # where the bow steps in, close the step with wall up to the roof
    for x in _rng(x0, x1 - 1):
        for side in (-1, 1):
            if hw(x) != hw(x + 1):
                xi, xo = (x, x + 1) if hw(x) < hw(x + 1) else (x + 1, x)
                hi, ho = hw(xi), hw(xo)
                for d in _rng(hi, ho):
                    z = zc + side * d
                    if open_front and side < 0:
                        continue
                    w.put(xi, 1, z, P['footing']); sill.append((xi, 1, z))
                    for y in _rng(2, top(xi, z) - 1):
                        w.put(xi, y, z, P['infill'] if infill and y <= wall_top else P['wall'])
    footing_mix(w, sill, seed)
    # corner and gable-middle posts
    for x in (x0, x1):
        for z in (zc - hw(x), zc + hw(x)):
            for y in _rng(2, top(x, z) - 1):
                w.put(x, y, z, P['frame'])

    # roof -------------------------------------------------------------------------
    for x in _rng(xa, xb):
        reach = hw(x) + eave
        for z in _rng(zc - reach, zc + reach):
            d = abs(z - zc)
            t = top(x, z)
            if d == 0:
                w.put(x, t, z, P['roof_full'])
                w.put(x, t + 1, z, P['roof_slab'])
            else:
                blk = P['verge'] if x in (xa, xb) else P['roof']
                w.put(x, t, z, blk, facing='+z' if z < zc else '-z')
                if inside(x, z) and d < hw(x):
                    w.put(x, t - 1, z, P['roof_under'])

    # gable doors and vents --------------------------------------------------------
    door_cells = []
    for x, use, face in ((x0, gable_doors[0], '-x'), (x1, gable_doors[1], '+x')):
        if not use:
            continue
        w.door(x, 1, zc, P['door'], facing=face)
        for z in (zc - 1, zc + 1):
            for y in (1, 2):
                w.put(x, y, z, P['post'])
        w.put(x, 3, zc - 1, P['post']); w.put(x, 3, zc + 1, P['post'])
        w.put(x, 3, zc, P['post'], axis='z')        # lintel
        door_cells.append((x, zc))
        # a hatch-covered vent high in the gable
        vy = wall_top + 2
        if top(x, zc) - 1 > vy:
            w.put(x, vy, zc, P['hatch'], facing=face, open=False, half='top')
        # lantern by the door, under the gable overhang
        ox = x - 1 if face == '-x' else x + 1
        w.put(ox, wall_top + 1, zc + 2, P['light'], hanging=True)
        w.put(ox, wall_top + 2, zc + 2, 'chain')

    # front side door with an eave notch -------------------------------------------
    door_x = None
    if side_door is not None and not open_front:
        door_x = side_door
        zf = zc - hw(door_x)
        w.door(door_x, 1, zf, P['door'], facing='-z')
        for dx in (-1, 1):
            for y in (1, 2, 3):
                w.put(door_x + dx, y, zf, P['frame'])
        w.put(door_x, 3, zf, P['post'], axis='x')
        # cut the eave so the doorway has 2 rows of headroom out to the yard
        for z in _rng(zc - hw(door_x) - eave, zf - 1):
            for y in (1, 2):
                if top(door_x, z) == y or w.get(door_x, y, z) is not None:
                    w.remove(door_x, y, z)
        for z in _rng(zc - hw(door_x) - eave, zf - 1):
            t = top(door_x, z)
            if t <= 2:
                w.remove(door_x, t, z)
        # a little gabled hood of spruce stairs over the notch
        zh = zc - hw(door_x) - eave
        for dx, f in ((-1, '+x'), (1, '-x')):
            w.put(door_x + dx, 3, zh, P['trim'], facing=f)
        w.put(door_x, 4, zh, P['trim_slab'])

    # smoke hole over the hearth ---------------------------------------------------
    xm = (x0 + x1) // 2
    if smoke_hole:
        t = top(xm, zc)
        w.remove(xm, t + 1, zc)
        w.put(xm, t, zc, P['hatch'], facing='-z', open=True)

    # inner roof posts and tie beams -------------------------------------------------
    posts = []
    if inner_posts and width >= 9:
        dz = max(2, hw_max - 2)
        for x in range(x0 + post_step, x1 - 1, post_step):
            for s in (-1, 1):
                z = zc + s * dz
                for y in _rng(1, top(x, z) - 2):
                    w.put(x, y, z, P['post'])
                posts.append((x, z))
            yb = top(x, zc + dz) - 1
            for z in _rng(zc - dz + 1, zc + dz - 1):
                if top(x, z) - 1 > yb:
                    w.put(x, yb, z, P['post'], axis='z')

    # finials ------------------------------------------------------------------------
    if finials:
        for x in (xa, xb):
            (dragon_finial if finials == 'dragon' else small_finial)(w, x, top(x, zc), zc)

    return {'x0': x0, 'x1': x1, 'z0': z0, 'zc': zc, 'xm': xm, 'hw': hw, 'top': top,
            'ridge': ridge, 'wall_top': wall_top, 'xa': xa, 'xb': xb, 'eave': eave,
            'door_x': door_x, 'posts': posts, 'inside': inside}


def dragon_finial(w, x, apex, zc):
    """Crossed bargeboards at a gable apex: two dark oak horns rising out of the
    ridge in a V and ending in stair-carved dragon heads, a red tongue below each."""
    for s in (-1, 1):
        w.put(x, apex + 1, zc + s, P['frame'])
        w.put(x, apex + 2, zc + 2 * s, P['frame'])
        w.put(x, apex + 3, zc + 2 * s, 'dark_oak_stairs', facing='+z' if s > 0 else '-z', half='bottom')
        w.put(x, apex + 3, zc + 3 * s, 'dark_oak_stairs', facing='+z' if s > 0 else '-z', half='top')
        w.put(x, apex + 2, zc + 3 * s, P['accent_red'] + '_stairs', facing='+z' if s > 0 else '-z', half='top')


def small_finial(w, x, apex, zc):
    """The dwellings' finial: two short crossed horns, each ending in a stair-cut head."""
    for s in (-1, 1):
        w.put(x, apex + 1, zc + s, P['frame'])
        w.put(x, apex + 2, zc + s, 'dark_oak_stairs', facing='-z' if s > 0 else '+z', half='bottom')


# ---------------------------------------------------------------- furnishing
def long_hearth(w, xm, zc, half_len=3):
    """A stone-kerbed long fire on the hall's centre line: campfires in a
    cobblestone-slab kerb, a cauldron at one end."""
    for x in _rng(xm - half_len, xm + half_len):
        for z in (zc - 1, zc, zc + 1):
            w.put(x, 0, z, P['footing'])
        for z in (zc - 1, zc + 1):
            w.put(x, 1, z, 'cobblestone_slab')
    for x in _rng(xm - half_len + 1, xm + half_len - 1):
        w.put(x, 1, zc, P['fire'] if (x - xm) % 2 == 0 else 'cobblestone_slab')
    w.put(xm - half_len, 1, zc, 'cobblestone_slab')
    w.put(xm + half_len, 1, zc, 'cauldron')


def lantern_post(w, x, z, h=3):
    """A spruce fence post with a lantern on top."""
    for y in _rng(1, h):
        w.put(x, y, z, P['fence'])
    w.put(x, h + 1, z, P['light'])


def spruce_tree(w, x, z, h=7, seed=0):
    """A simple conical spruce (log trunk, layered leaves)."""
    for y in _rng(1, h):
        w.put(x, y, z, 'spruce_log')
    radii = [2, 2, 1, 2, 1, 1, 0] if h >= 7 else [2, 1, 1, 0]
    y0 = h - len(radii) + 2
    for i, r in enumerate(radii):
        y = y0 + i
        for dx in _rng(-r, r):
            for dz in _rng(-r, r):
                if abs(dx) + abs(dz) <= r + (1 if r >= 2 else 0) and (dx or dz or y > h):
                    if w.get(x + dx, y, z + dz) is None:
                        w.put(x + dx, y, z + dz, 'spruce_leaves')
    w.put(x, h + 1, z, 'spruce_leaves')


def woodpile(w, x0, x1, z, h=2, axis='z'):
    """A stack of split logs against a wall."""
    for x in _rng(x0, x1):
        for y in _rng(1, h):
            w.put(x, y, z, 'log_pile', axis=axis)


# ---------------------------------------------------------------- palisade
PAL_HEIGHT = 5           # ESTIMATE: log rows above the yard (y=1..5)
PAL_WALK_Y = 3           # ESTIMATE: walk slab row (top-half slab at y=3, walking surface y=4)


def palisade(w, cells, inside, *, height=PAL_HEIGHT, walk_y=PAL_WALK_Y, gaps=(), seed=0):
    """A log palisade on the given (x, z) cells: spruce logs on a cobble footing,
    alternately `height` and `height` + 1 rows tall, each taller log topped by
    a sharpened fence tip;
    a fighting walk of top slabs behind it on the `inside` side, carried on
    fence posts. inside(x, z) -> True for cells inside the enclosure. Cells in
    `gaps` are left open (gates)."""
    cs = set(cells) - set(gaps)
    walk = set()
    for (x, z) in cs:
        tall = (x + z + seed) % 2 == 0      # 4-neighbours always differ, so the tips stand free
        h = height + tall
        w.put(x, 0, z, P['footing'])
        for y in _rng(1, h):
            w.put(x, y, z, P['palisade'])
        if tall:
            w.put(x, h + 1, z, P['fence'])  # the sharpened point
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (x + dx, z + dz)
            if c not in cs and c not in gaps and inside(*c):
                walk.add(c)
    gap_n = set()
    for (gx, gz) in gaps:
        for dx in _rng(-1, 1):
            for dz in _rng(-1, 1):
                gap_n.add((gx + dx, gz + dz))
    for (x, z) in walk:
        if (x, z) in gap_n:
            continue
        w.put(x, walk_y, z, P['trim_slab'], half='top')
        if (x + z) % 3 == 0:
            for y in _rng(1, walk_y - 1):
                w.put(x, y, z, P['fence'])
    return walk


def gate(w, xc, z, *, width=4, height=4, inside_dir=1):
    """A gateway in a palisade line running along x at row z: dark oak gate
    posts, a stripped-log lintel, a gabled spruce hood whose ridge runs through
    the gate, red banners on the posts, and two plank leaves shown swung open
    inward. The opening is `width` wide from xc - width//2 and `height` tall.
    inside_dir: +1 if the inside is toward +z."""
    xl = xc - width // 2
    xr = xl + width - 1
    top = height + 1                      # lintel row
    for x in (xl - 1, xr + 1):
        w.put(x, 0, z, P['footing'])
        for y in _rng(1, top + 1):
            w.put(x, y, z, P['frame'])
        w.put(x, top - 1, z - inside_dir, P['banner'], wall='+z' if inside_dir > 0 else '-z')
    for x in _rng(xl, xr):
        w.put(x, 0, z, P['path'])
        for y in _rng(1, height):
            w.remove(x, y, z)
        w.put(x, top, z, P['post'], axis='x')
    # leaves, swung open inward against the palisade
    for x in (xl, xr):
        for k in (1, 2):
            for y in _rng(1, height):
                w.put(x, y, z + inside_dir * k, P['wall'])
    # gabled hood: rows climb from the post line to a two-block ridge
    half = (width + 4) // 2
    ridge = top + 1 + half - 1
    for zz in (z - 1, z, z + 1):
        for i in range(half):
            row = top + 1 + i
            for x, f in ((xl - 2 + i, '+x'), (xr + 2 - i, '-x')):
                w.put(x, row, zz, P['trim'], facing=f)
        for x in _rng(xl, xr):
            for y in _rng(top + 1, ridge):
                if w.get(x, y, zz) is None and zz == z:
                    w.put(x, y, zz, P['gable'])
        for x in _rng(xl - 2 + half - 1, xr + 2 - half + 1):
            w.put(x, ridge + 1, zz, P['roof_slab'])
    return {'xl': xl, 'xr': xr, 'top': top, 'ridge': ridge}


def watchtower(w, x0, z0, *, size=5, deck=8, roof_h=3):
    """A timber watchtower: four dark oak corner posts, a plank deck at row
    `deck` (walking surface deck + 1) with a fence rail, a hipped spruce roof
    on the posts, a ladder up the back, a hanging lantern and a red banner."""
    x1, z1 = x0 + size - 1, z0 + size - 1
    for x in (x0, x1):
        for z in (z0, z1):
            w.put(x, 0, z, P['footing'])
            for y in _rng(1, deck + 3):
                w.put(x, y, z, P['frame'])
    # braces: a stripped-log ring beam at mid height
    for y in (deck // 2,):
        for x in _rng(x0 + 1, x1 - 1):
            w.put(x, y, z0, P['post'], axis='x'); w.put(x, y, z1, P['post'], axis='x')
        for z in _rng(z0 + 1, z1 - 1):
            w.put(x0, y, z, P['post'], axis='z'); w.put(x1, y, z, P['post'], axis='z')
    # deck and its rim
    for x in _rng(x0 - 1, x1 + 1):
        for z in _rng(z0 - 1, z1 + 1):
            if w.get(x, deck, z) is None:
                w.put(x, deck, z, P['floor'])
    for x in _rng(x0 - 1, x1 + 1):
        for z in _rng(z0 - 1, z1 + 1):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                w.put(x, deck + 1, z, P['fence'])
    # hipped roof
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    r = size // 2 + 2
    for x in _rng(x0 - 2, x1 + 2):
        for z in _rng(z0 - 2, z1 + 2):
            dx, dz = abs(x - xm), abs(z - zm)
            k = max(dx, dz)
            y = deck + 4 + int(r - k - 0.5)
            if dx >= dz:
                f = '+x' if x < xm else '-x'
            else:
                f = '+z' if z < zm else '-z'
            if k < 0.5:
                w.put(x, y, z, P['roof_full']); w.put(x, y + 1, z, P['fence']); w.put(x, y + 2, z, P['accent_gold'])
            else:
                w.put(x, y, z, P['trim'], facing=f)
    # ladder on the back (+z) face, inside the post line
    lx = int(xm)
    for y in _rng(1, deck):
        if w.get(lx, y, z1) is None:
            w.put(lx, y, z1, 'ladder', wall='+z')
    w.remove(lx, deck, z1)
    w.put(int(xm), deck + 3, int(zm), P['light'], hanging=True)
    w.put(int(xm), deck - 1, z0 - 1, P['banner'], wall='+z')
    return {'deck': deck, 'x1': x1, 'z1': z1}


# ---------------------------------------------------------------- jetty and longship
def jetty(w, x0, x1, z0, z1, *, deck_y=0):
    """A plank jetty on log piles: a deck of spruce planks over x0..x1, z0..z1
    at row `deck_y`, piles every 3 down into the water, mooring posts."""
    for x in _rng(x0, x1):
        for z in _rng(z0, z1):
            w.put(x, deck_y, z, P['floor'])
    for x in (x0, x1):
        for z in range(min(z0, z1), max(z0, z1) + 1, 3):
            for y in _rng(deck_y - 3, deck_y - 1):
                w.put(x, y, z, P['palisade'])
            w.put(x, deck_y + 1, z, P['fence'])


def longship(w, xs, zc, *, length=23, beam=7, water_y=-1, mast=True, shields=True):
    """A clinker-built longship afloat, its stern at x = xs and bow toward +x:
    a dark oak hull tapering to both ends, a spruce deck at the waterline,
    rowing benches, shields along the gunwales, curling stem and stern posts
    with a dragon head at the prow, a mast with a striped sail."""
    hb = beam // 2
    deck = water_y + 1
    for u in range(length):
        s = math.sin(math.pi * (u + 0.5) / length) ** 0.55
        b = max(0, round(hb * s))
        x = xs + u
        for h, bb in ((water_y - 1, max(0, b - 2)), (water_y, max(0, b - 1)), (deck, b), (deck + 1, b)):
            for v in _rng(-bb, bb):
                edge = abs(v) == bb
                if h < deck:
                    w.put(x, h, zc + v, 'dark_oak_planks')
                elif h == deck:
                    w.put(x, h, zc + v, 'dark_oak_planks' if edge else P['floor'])
                elif edge:
                    blk = 'dark_oak_planks'
                    if shields and 3 <= u <= length - 4 and u % 2 == 1:
                        blk = ('red_wool', 'yellow_wool', 'white_wool')[(u // 2) % 3]
                    w.put(x, h, zc + v, blk)
        rise = max(0, 3 - min(u, length - 1 - u))     # the sheer: gunwale climbs 3 over the end blocks
        for r in range(1, rise + 1):
            for v in (-b, b):
                w.put(x, deck + 1 + r, zc + v, 'dark_oak_planks')
        if 3 <= u <= length - 4 and u % 3 == 0 and b >= 2:
            w.put(x, deck + 1, zc, P['trim_slab'])
    # stem (bow, +x) and stern (-x): posts curling up out of the keel line
    xb = xs + length
    for (px, py) in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (1, 5)):
        w.put(xb + px, deck + py, zc, 'dark_oak_planks')
    w.put(xb + 1, deck + 6, zc, 'dark_oak_planks')
    w.put(xb + 2, deck + 6, zc, P['accent_gold'])                                   # head, gilded eye
    w.put(xb + 3, deck + 6, zc, 'dark_oak_stairs', facing='-x', half='top')         # snout
    w.put(xb + 3, deck + 5, zc, P['accent_red'] + '_stairs', facing='-x', half='top')   # tongue
    w.put(xb + 2, deck + 7, zc, 'dark_oak_stairs', facing='+x')                      # crest
    xt = xs - 1
    for (px, py) in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (-1, 4), (-1, 5)):
        w.put(xt + px, deck + py, zc, 'dark_oak_planks')
    w.put(xt - 2, deck + 5, zc, 'dark_oak_stairs', facing='+x', half='top')         # the curl
    w.put(xt - 2, deck + 4, zc, 'dark_oak_stairs', facing='+x')
    # steering oar on the starboard (back, +z) quarter, hanging down the hull side
    for y in (deck - 1, deck, deck + 1):
        w.put(xs + 2, y, zc + hb + 1, P['post'])
    if mast:
        xm = xs + length // 2
        for y in _rng(deck + 1, deck + 10):
            w.put(xm, y, zc, P['post'])
        for v in _rng(-hb, hb):
            w.put(xm, deck + 10, zc + v, P['post'], axis='z')
            for y in _rng(deck + 4, deck + 9):
                w.put(xm + 1, y, zc + v, 'red_wool' if (v + hb) % 2 == 0 else 'white_wool')
    return {'deck': deck, 'bow': xb, 'stern': xt, 'mid': xs + length // 2}
