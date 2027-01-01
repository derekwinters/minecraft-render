"""The Norse timber builders behind Mason's Norse words (norse.py): the
timber hall, its porch and finials, the long fire, the yard's lantern poles,
woodpiles, drying racks and spruces, the log palisade, its gate and the
watchtower, the plank jetty, open water and the longship.

They work in the builders' own frame: the yard's ground blocks at y = 0
(walking surface y = 1), a building's floor flush with the yard, water at
y = -1 and below; norse.py moves what they build down one row into Mason's
frame (the floor course y 0, the site's grass y -1). x runs across the
front, z into the build, ranges are inclusive.

Every block a builder puts comes from the roles in `P`: norse.py fills it
from the file's theme for each build (roles_from), the rest from ROLES, the
Frosthaven style's own (scenes/frosthaven/frosthaven.theme). All proportions are
ESTIMATE (the Frosthaven style's first design concept, Dec 2026).
"""
import math

from ..palette import PALETTE
from ..world import site_ground

# ---------------------------------------------------------------- roles
# Every value: ESTIMATE (the Frosthaven style's design choice). The theme's lines
# replace the first group (roles_from); the second group is the words' own.
ROLES = {
    'wall': 'spruce_planks',           # theme walls: stave (vertical plank) walls
    'footing': 'cobblestone',          # theme walls' foot: the stone sill course under every timber wall
    'frame': 'dark_oak_log',           # theme corners: corner posts, gate posts, finial horns
    'post': 'stripped_spruce_log',     # theme trim: posts, sill and tie beams, door frames
    'floor': 'spruce_planks',          # theme floor
    'roof_full': 'spruce_planks',      # theme floor: the ridge course under the cap
    'roof_under': 'spruce_planks',     # theme floor: inner roof boarding
    'roof': 'spruce_stairs',           # theme roof: the shingled roof skin
    'trim': 'spruce_stairs',           # theme roof: porch and tower roofs
    'trim_slab': 'spruce_slab',        # theme roof: the palisade walk, benches in the ship
    'roof_band': 'dark_oak_stairs',    # theme stairs: a darker shingle band every fourth row
    'verge': 'dark_oak_stairs',        # theme stairs: bargeboards along the gable verges
    'roof_slab': 'dark_oak_slab',      # theme stairs: ridge cap
    'gable': 'dark_oak_planks',        # theme stairs: gable triangles
    'door': 'spruce_door',             # theme door
    'hatch': 'spruce_trapdoor',        # theme door: vent hatches, oars
    'fence': 'spruce_fence',           # theme door: fences, palisade tips, lantern poles
    'palisade': 'spruce_log',          # theme roof: the palisade logs
    # the words' own
    'ground': 'grass_block',
    'path': 'dirt_path',
    'footing_moss': 'mossy_cobblestone',
    'infill': 'packed_mud',            # daub panels between posts on long walls
    'infill2': 'mud_bricks',           # every other bay, so the panels read as panels
    'accent_red': 'red_terracotta',    # carved and painted accents, used sparingly
    'accent_red_stairs': 'red_nether_brick_stairs',  # the dragon heads' tongues: terracotta has no stairs
    'accent_gold': 'gold_block',
    'banner': 'red_banner',
    'light': 'lantern',
    'fire': 'campfire',
}
P = dict(ROLES)


def _wood(block):
    """'spruce_stairs', 'spruce_planks', 'spruce_door', 'dark_oak_log' -> 'spruce', ..., 'dark_oak'."""
    for end in ('_stairs', '_planks', '_door', '_slab', '_log', '_trapdoor', '_fence'):
        if block.endswith(end):
            return block.removesuffix(end).removeprefix('stripped_')
    return block


def _have(block, fallback):
    return block if block in PALETTE else fallback


def roles_from(theme):
    """The roles for a build in this theme: its walls, corners, trim, floor,
    roof, stairs and door lines over ROLES (a block the palette lacks keeps
    the Frosthaven one)."""
    def one(key):
        v = theme.get(key)
        return v[0] if isinstance(v, tuple) else v
    r = dict(ROLES)
    walls = theme.get('walls')
    if walls:
        r['wall'] = walls[0] or r['wall']
        r['footing'] = walls[1] or r['footing']
    if one('corners'):
        r['frame'] = one('corners')
    if one('trim'):
        r['post'] = one('trim')
    floor = one('floor')
    if floor:
        r['floor'] = r['roof_full'] = r['roof_under'] = floor
    roof = one('roof')
    if roof:
        wood = _wood(roof)
        r['roof'] = r['trim'] = roof
        r['trim_slab'] = _have(f'{wood}_slab', r['trim_slab'])
        r['palisade'] = _have(f'{wood}_log', r['palisade'])
    stairs = one('stairs')
    if stairs:
        wood = _wood(stairs)
        r['verge'] = r['roof_band'] = stairs
        r['roof_slab'] = _have(f'{wood}_slab', r['roof_slab'])
        r['gable'] = _have(f'{wood}_planks', r['gable'])
    door = one('door')
    if door:
        wood = _wood(door)
        r['door'] = door
        r['hatch'] = _have(f'{wood}_trapdoor', r['hatch'])
        r['fence'] = _have(f'{wood}_fence', r['fence'])
    return r


def use(roles):
    """Build with these roles from now on (norse.py, before each build)."""
    P.clear()
    P.update(roles)


# ---------------------------------------------------------------- hall defaults
HALL_WALL_TOP = 4        # ESTIMATE: top row of the long walls (floor top y=1, so walls 4 rows incl. sill)
HALL_EAVE = 2            # ESTIMATE: roof runs 2 blocks past the long walls, down to y=3 (2 above the yard)
HALL_GABLE_OH = 1        # ESTIMATE: roof overhang past each gable wall
HALL_POST_STEP = 4       # ESTIMATE: spacing of the inner roof posts and the wall posts


def _rng(a, b):
    return range(min(a, b), max(a, b) + 1)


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
         inner_posts=True, open_gable=False, gable_doors=(True, True), side_door=None,
         porch=False, smoke_hole=True, finials='dragon', infill=True, ext_posts=True,
         fascia=True, bands=True, seed=0):
    """A Norse timber hall: low timber-framed walls on a stone sill, a steep roof
    whose eaves come down almost to the yard and whose ridge and eaves sweep up
    toward both gables (an upturned-hull line), crossed bargeboards with
    dragon-head finials, and an optional bow to the long walls (narrower at the
    ends, as at Trelleborg).

    Walls: a cobble footing, a stripped-log sill beam, stripped-log posts every
    `post_step` and daub panels between them (packed mud and mud brick bays in
    turn); gables of vertical plank staves under a stripped-log tie beam, a dark
    oak triangle above. ext_posts: upright dark oak props outside the long walls under the
    eave, one at each wall post, standing proud of the wall (Trelleborg).

    Roof: spruce shingles banded with dark oak every fourth row (`bands`), dark
    oak verges with a trapdoor barge board under them, a dark oak trapdoor fascia
    under the long eaves (`fascia`, where the eave is high enough), a dark oak
    ridge cap and a raised smoke louvre over the hearth.

    x0, z0: left end, front wall (at the widest point). length: wall-to-wall along
    x. width: wall-to-wall across z at the middle (odd, so the ridge is one block).
    gable_oh: roof overhang past the gables, an int or (left, right).
    bow: how much narrower each long wall is over the last `bow_len` blocks.
    sheer: ridge lift over the last 3 blocks of the walls and over the gable
    overhang. open_gable: the left gable is open below a lintel (workshops).
    side_door: an x on the front wall to put a door in; porch=True builds a gabled
    porch over it, out through the eave.

    Returns a dict of key points for labels: 'zc', 'x1', 'ridge', 'door_x', ...
    """
    assert width % 2 == 1, 'width must be odd (one-block ridge)'
    x1 = x0 + length - 1
    hw_max = width // 2
    zc = z0 + hw_max
    ridge = wall_top + 1 + hw_max          # roof surface row right over the centre line
    oh0, oh1 = gable_oh if isinstance(gable_oh, tuple) else (gable_oh, gable_oh)
    xa, xb = x0 - oh0, x1 + oh1            # roof ends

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

    def panel(x):                          # daub of the bay at x
        return P['infill'] if ((x - x0) // post_step) % 2 == 0 else P['infill2']

    # floor, sill, walls ---------------------------------------------------------
    sill = []
    for x in _rng(x0, x1):
        h = hw(x)
        for z in _rng(zc - h, zc + h):
            w.put(x, 0, z, P['floor'])
            edge = x in (x0, x1) or abs(z - zc) == h
            if not edge:
                continue
            if open_gable and x == x0 and abs(z - zc) < h:
                for y in _rng(wall_top + 1, top(x, z) - 1):
                    w.put(x, y, z, P['gable'])
                w.put(x, wall_top, z, P['post'], axis='z')     # lintel beam over the open end
                continue
            w.put(x, 1, z, P['footing'])
            sill.append((x, 1, z))
            for y in _rng(2, top(x, z) - 1):
                if x in (x0, x1):          # gable: sill, staves, tie beam, triangle
                    if y == 2:
                        blk, ax = P['post'], 'z'
                    elif y <= wall_top:
                        blk, ax = P['wall'], None
                    elif y == wall_top + 1:
                        blk, ax = P['post'], 'z'
                    else:
                        blk, ax = P['gable'], None
                else:
                    post = (x - x0) % post_step == 0
                    if post:
                        blk, ax = P['post'], None
                    elif y == 2:
                        blk, ax = P['post'], 'x'                 # sill beam
                    elif y <= wall_top and infill:
                        blk, ax = panel(x), None
                    else:
                        blk, ax = P['wall'], None
                if ax:
                    w.put(x, y, z, blk, axis=ax)
                else:
                    w.put(x, y, z, blk)
    # where the bow steps in, close the step with wall up to the roof
    for x in _rng(x0, x1 - 1):
        for side in (-1, 1):
            if hw(x) != hw(x + 1):
                xi, xo = (x, x + 1) if hw(x) < hw(x + 1) else (x + 1, x)
                hi, ho = hw(xi), hw(xo)
                for d in _rng(hi, ho):
                    z = zc + side * d
                    w.put(xi, 1, z, P['footing']); sill.append((xi, 1, z))
                    for y in _rng(2, top(xi, z) - 1):
                        if y == 2:
                            w.put(xi, y, z, P['post'], axis='z')
                        else:
                            w.put(xi, y, z, panel(xi) if infill and y <= wall_top else P['wall'])
    footing_mix(w, sill, seed)
    # corner posts, dark oak, full height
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
                if x in (xa, xb):
                    blk = P['verge']
                elif bands and d % 4 == 3:
                    blk = P['roof_band']
                else:
                    blk = P['roof']
                w.put(x, t, z, blk, facing='+z' if z < zc else '-z')
                if inside(x, z) and d < hw(x):
                    w.put(x, t - 1, z, P['roof_under'])

    # external props under the long eaves ------------------------------------------
    door_x = side_door
    if ext_posts and eave >= 2:
        for x in range(x0 + post_step, x1, post_step):
            if door_x is not None and abs(x - door_x) <= 3:
                continue
            for s_ in (-1, 1):
                z = zc + s_ * (hw(x) + 1)
                w.put(x, 0, z, P['footing'])
                for y in _rng(1, top(x, z) - 1):
                    w.put(x, y, z, P['frame'])

    # gable doors and vents --------------------------------------------------------
    for x, use, face in ((x0, gable_doors[0], '-x'), (x1, gable_doors[1], '+x')):
        if not use:
            continue
        w.door(x, 1, zc, P['door'], facing=face)
        for z in (zc - 1, zc + 1):
            for y in (1, 2, 3):
                w.put(x, y, z, P['post'])
        w.put(x, 3, zc, P['gable'])                 # lintel board
        # a carved hood over the door: stair brackets and a slab canopy, red-painted keystone
        ox = x - 1 if face == '-x' else x + 1
        inward = '+x' if face == '-x' else '-x'
        if w.get(ox, 3, zc) is None:
            for z in (zc - 1, zc + 1):
                w.put(ox, 3, z, 'dark_oak_stairs', facing=inward, half='top')
            w.put(ox, 3, zc, P['roof_slab'], half='top')
            if wall_top >= 4:
                w.put(x, 4, zc, P['accent_red'])      # painted board over the lintel
        # a hatch-covered vent high in the gable
        vy = wall_top + 3
        if top(x, zc) - 1 > vy:
            w.put(x, vy, zc, P['hatch'], facing=face, open=False, half='top')
        # lantern by the door, under the gable overhang
        if (oh0 if face == '-x' else oh1) >= 1:
            w.put(ox, wall_top + 1, zc + 2, P['light'], hanging=True)
            w.put(ox, wall_top + 2, zc + 2, 'chain')

    # front side door, with a gabled porch or an eave notch --------------------------
    porch_info = None
    if side_door is not None:
        zf = zc - hw(door_x)
        w.door(door_x, 1, zf, P['door'], facing='-z')
        for dx in (-1, 1):
            for y in (1, 2, 3):
                w.put(door_x + dx, y, zf, P['frame'])
        w.put(door_x, 3, zf, P['post'], axis='x')
        if porch:
            porch_info = gable_porch(w, door_x, zf, zf - eave - 2)
        else:
            for z in _rng(zc - hw(door_x) - eave, zf - 1):
                for y in (1, 2):
                    w.remove(door_x, y, z)

    # eave fascia and barge boards --------------------------------------------------
    if fascia:
        for x in _rng(xa, xb):
            reach = hw(x) + eave
            for z, face in ((zc - reach, '-z'), (zc + reach, '+z')):
                y = top(x, z) - 1
                if y >= 2 and w.get(x, y, z) is None and w.get(x, y + 1, z) is not None:
                    w.put(x, y, z, 'dark_oak_trapdoor', facing=face, open=True)
        for x, face in ((xa, '-x'), (xb, '+x')):
            for z in _rng(zc - hw(x) - eave, zc + hw(x) + eave):
                y = top(x, z) - 1
                if abs(z - zc) >= 1 and y >= 2 and w.get(x, y, z) is None:
                    w.put(x, y, z, 'dark_oak_trapdoor', facing=face, open=True)

    # smoke louvre over the hearth ---------------------------------------------------
    xm = (x0 + x1) // 2
    if smoke_hole:
        t = top(xm, zc)
        w.remove(xm, t, zc); w.remove(xm, t + 1, zc)
        for dx in (-1, 1):
            w.put(xm + dx, t + 1, zc, P['fence'])
        for dx in (-1, 0, 1):
            w.put(xm + dx, t + 2, zc, P['roof_slab'])

    # inner roof posts and tie beams -------------------------------------------------
    posts = []
    if inner_posts and width >= 9:
        dz = max(2, hw_max - 2)
        for x in range(x0 + post_step, x1 - 1, post_step):
            for s_ in (-1, 1):
                z = zc + s_ * dz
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
            'door_x': door_x, 'posts': posts, 'inside': inside, 'porch': porch_info}


def on_stilts(w, hall_world, r):
    """Stand a hall built on the yard (in `hall_world`) `r` rows up on stilts
    in `w`: every block lifted r rows, so the floor is on row r; a dark oak
    stilt on a cobble pad under every corner post and wall post (the cells
    whose second row over the floor is the frame or an upright post), the
    stilt reaching up to the floor; the props under the eaves carried down to
    the yard on pads of their own. -> the stilts' (x, z) cells."""
    assert r >= 2, 'a hall raised on stilts stands at least 2 rows up'
    for (x, y, z), blk in hall_world.items():
        w.blocks[(x, y + r, z)] = blk
    stilts = []
    props = {(x, z) for (x, y, z), blk in hall_world.items() if y == 0 and blk.name != P['floor']}
    for (x, z) in sorted(props):                         # a prop's pad: carry the prop down to the yard
        for yy in _rng(1, r):
            w.put(x, yy, z, P['frame'])
        w.put(x, 0, z, P['footing'])
    for (x, y, z), blk in sorted(hall_world.items()):
        if (x, z) in props:
            continue
        if y == 2 and (blk.name == P['frame'] or (blk.name == P['post'] and 'axis' not in blk.props)):
            stilts.append((x, z))
            for yy in _rng(1, r - 1):
                w.put(x, yy, z, P['frame'])
            w.put(x, 0, z, P['footing'])
    return stilts


def gable_porch(w, xd, zf, zp, half=3, base=3):
    """A gabled porch over a door in a front wall at row zf, reaching out to row
    zp (< zf): its ridge runs out from the wall, its roof of spruce stairs (eaves
    at row `base`) on two dark oak posts, a carved lintel (a stripped log with
    red-painted ends) under a plank gable, horned finials, and a plank floor
    with benches along both sides."""
    xl, xr = xd - half, xd + half
    for x in _rng(xl, xr):
        for z in _rng(zp, zf - 1):
            for y in _rng(1, base + 1):
                w.remove(x, y, z)
            if abs(x - xd) < half:
                w.put(x, 0, z, P['floor'])
    ridge = base + half
    for z in _rng(zp, zf - 1):
        for x in _rng(xl, xr):
            k = abs(x - xd)
            row = ridge - k
            if k == 0:
                w.put(x, row, z, P['roof_full'])
                w.put(x, row + 1, z, P['roof_slab'])
            else:
                blk = P['verge'] if z == zp else (P['roof_band'] if k == half - 1 else P['roof'])
                w.put(x, row, z, blk, facing='+x' if x < xd else '-x')
            if 0 < k < half and w.get(x, row - 1, z) is None and z > zp:
                w.put(x, row - 1, z, P['roof_under'])
    # front gable: posts, carved lintel, plank triangle, finial
    for x in (xd - half + 1, xd + half - 1):
        w.put(x, 0, zp, P['footing'])
        for y in _rng(1, base):
            w.put(x, y, zp, P['frame'])
    for x in _rng(xd - half + 2, xd + half - 2):
        end = abs(x - xd) == half - 2 and half > 2
        if end:
            w.put(x, base, zp, P['accent_red'])
        else:
            w.put(x, base, zp, P['post'], axis='x')
        for y in _rng(base + 1, ridge - abs(x - xd) - 1):
            w.put(x, y, zp, P['gable'])
    for s_ in (-1, 1):
        w.put(xd + s_, ridge + 1, zp, P['frame'])
        w.put(xd + s_, ridge + 2, zp, 'dark_oak_stairs', facing='-x' if s_ > 0 else '+x')
    # benches along the porch sides
    for z in _rng(zp + 1, zf - 1):
        for x, f in ((xd - half + 1, '-x'), (xd + half - 1, '+x')):
            if w.get(x, 1, z) is None:
                w.put(x, 1, z, 'spruce_stairs', facing=f)
    return {'xd': xd, 'zp': zp, 'ridge': ridge}


def dragon_finial(w, x, apex, zc):
    """Crossed bargeboards at a gable apex: two dark oak horns rising out of the
    ridge in a V and ending in stair-carved dragon heads, a red tongue below each."""
    for s in (-1, 1):
        w.put(x, apex + 1, zc + s, P['frame'])
        w.put(x, apex + 2, zc + 2 * s, P['frame'])
        w.put(x, apex + 3, zc + 2 * s, 'dark_oak_stairs', facing='+z' if s > 0 else '-z', half='bottom')
        w.put(x, apex + 3, zc + 3 * s, 'dark_oak_stairs', facing='+z' if s > 0 else '-z', half='top')
        w.put(x, apex + 2, zc + 3 * s, P['accent_red_stairs'], facing='+z' if s > 0 else '-z', half='top')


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


def shield(w, x, y, z, wall):
    """A shield hung on a wall: an item frame holding a shield on the `wall` side
    of the cell (x, y, z), as builders hang them in the game."""
    w.put(x, y, z, 'item_frame', wall=wall, item='shield')


def drying_rack(w, x0, x1, z, h=2, hang='leather'):
    """A fish and hide drying rack: spruce fence posts at both ends, a stripped
    log pole across the top along x, item frames of hides or catch hung on it."""
    for x in (x0, x1):
        for y in _rng(1, h):
            w.put(x, y, z, P['fence'])
    for x in _rng(x0, x1):
        w.put(x, h + 1, z, P['post'], axis='x')
    for x in _rng(x0 + 1, x1 - 1):
        w.put(x, h, z, 'item_frame', wall='-z', item=hang)


def weapon_rack(w, x, z, facing='-z'):
    """A weapon rack: an armour stand in mail, standing in the yard."""
    w.put(x, 1, z, 'armor_stand', facing=facing)


def crates(w, cells):
    """Stacks of barrels and chests (crates) on the given (x, z, height) cells."""
    for i, (x, z, hgt) in enumerate(cells):
        for y in _rng(1, hgt):
            w.put(x, y, z, 'barrel' if (i + y) % 3 else 'chest', facing='-z')


def planter(w, x0, x1, z, plant='poppy'):
    """A planter strip along x: dirt at the yard level with a row of flowers."""
    for x in _rng(x0, x1):
        w.put(x, 0, z, 'dirt')
        w.put(x, 1, z, (plant, 'dandelion', 'cornflower')[x % 3])


def woodpile(w, x0, x1, z, h=2, axis='z'):
    """A stack of logs laid on their sides against a wall (vanilla logs, so
    the 3D files carry them): spruce, with an oak log here and there."""
    for x in _rng(x0, x1):
        for y in _rng(1, h):
            w.put(x, y, z, 'oak_log' if (x + 2 * y + 3 * z) % 5 == 0 else 'spruce_log', axis=axis)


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


def buttress(w, x, z, out=-1):
    """A raking buttress against the field side of a palisade running along x
    at row z: a frame post two high on a footing pad, capped by a verge stair
    whose tall back leans on the logs. `out` is the field-side step in z."""
    w.put(x, 0, z + out, P['footing'])
    for y in (1, 2):
        w.put(x, y, z + out, P['frame'])
    w.put(x, 3, z + out, P['verge'], facing='+z' if out < 0 else '-z')


def gate(w, xc, z, *, width=4, height=4, inside_dir=1):
    """A gateway in a palisade line running along x at row z: dark oak gate
    posts, a stripped-log lintel with red-painted ends on stair corbels, a deep
    gabled spruce hood whose ridge runs through the gate, horn finials at both
    ends of its ridge, red banners on the posts, and two plank leaves shown swung open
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
    # carved lintel: red-painted ends and stair corbels under it at both posts
    w.put(xl, top, z, P['accent_red']); w.put(xr, top, z, P['accent_red'])
    w.put(xl, top - 1, z, P['verge'], facing='-x', half='top')
    w.put(xr, top - 1, z, P['verge'], facing='+x', half='top')
    # gabled hood, deep enough to shelter the gate: rows climb from the post line
    # to a two-block ridge; dark oak verges front and back, a shingle band
    half = (width + 4) // 2
    ridge = top + 1 + half - 1
    zh0, zh1 = z - 2, z + 1
    for zz in _rng(zh0, zh1):
        edge = zz in (zh0, zh1)
        for i in range(half):
            row = top + 1 + i
            for x, f in ((xl - 2 + i, '+x'), (xr + 2 - i, '-x')):
                key = 'verge' if edge else ('roof_band' if i == 1 else 'trim')
                w.put(x, row, zz, P[key], facing=f)
        for x in _rng(xl, xr):
            for y in _rng(top + 1, ridge):
                if w.get(x, y, zz) is None and zz == z:
                    w.put(x, y, zz, P['gable'])
        for x in _rng(xl - 2 + half - 1, xr + 2 - half + 1):
            w.put(x, ridge + 1, zz, P['roof_slab'])
    # crossed horn finials at both ends of the hood ridge
    # (the bargeboards cross over the ridge and climb outward, as on the halls)
    xa, xb = xl - 2 + half - 1, xr + 2 - half + 1          # the two ridge cells
    for zz in (zh0, zh1):
        for x, out in ((xa, -1), (xb, 1)):
            w.put(x, ridge + 1, zz, P['frame'])
            w.put(x + out, ridge + 2, zz, P['frame'])
            w.put(x + out, ridge + 3, zz, P['fence'])
    return {'xl': xl, 'xr': xr, 'top': top, 'ridge': ridge}


def watchtower(w, x0, z0, *, size=5, deck=8, roof_h=3):
    """A timber watchtower: four dark oak corner posts, a plank deck at row
    `deck` (walking surface deck + 1) with a fence rail, a hipped spruce roof
    on the posts with dark oak shingle rings and a carved, gilded finial, knee
    braces under the deck, a ladder up the back, a hanging lantern and a red banner."""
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
    # knee braces: top-half stairs on the outer faces of each corner post,
    # carrying the overhanging deck rim
    for z in (z0, z1):
        w.put(x0 - 1, deck - 1, z, P['verge'], facing='+x', half='top')
        w.put(x1 + 1, deck - 1, z, P['verge'], facing='-x', half='top')
    for x in (x0, x1):
        w.put(x, deck - 1, z0 - 1, P['verge'], facing='+z', half='top')
        w.put(x, deck - 1, z1 + 1, P['verge'], facing='-z', half='top')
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
                # carved finial: a dark oak post, a fence spike and a gilded knob
                w.put(x, y, z, P['roof_full']); w.put(x, y + 1, z, P['frame'])
                w.put(x, y + 2, z, P['fence']); w.put(x, y + 3, z, P['accent_gold'])
            else:
                band = round(k) in (2, r)          # dark oak shingle rings at the eave and halfway up
                w.put(x, y, z, P['roof_band' if band else 'trim'], facing=f)
    # ladder on the back (+z) face, inside the post line
    lx = int(xm)
    for y in _rng(1, deck):
        if w.get(lx, y, z1) is None:
            w.put(lx, y, z1, 'ladder', wall='+z')
    w.remove(lx, deck, z1)
    w.put(int(xm), deck + 3, int(zm), P['light'], hanging=True)
    w.put(int(xm), deck - 1, z0 - 1, P['banner'], wall='+z')
    return {'deck': deck, 'x1': x1, 'z1': z1, 'roof_y': deck + 4 + int(r - 0.5)}


# ---------------------------------------------------------------- jetty and longship
def water(w, x0, x1, z0, z1, depth=3):
    """Open water `depth` rows deep (y = -depth .. -1) over a sand bed: the site's."""
    with site_ground():
        w.fill(x0, -depth - 1, z0, x1, -depth - 1, z1, 'sand')
        w.fill(x0, -depth, z0, x1, -1, z1, 'water')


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


def longship(w, xs, zc, *, length=23, beam=7, water_y=-1, mast=True, shields=True, oars=(-1, 1)):
    """A clinker-built longship afloat, its stern at x = xs and bow toward +x:
    a dark oak hull tapering to both ends, a spruce deck at the waterline laid
    over stripped-log cross beams, rowing benches across the beam, a row of
    painted shields along the gunwales, oars run out between them, curling stem
    and stern posts with a dragon head at the prow, a steering oar, and a mast
    with a bordered, striped sail on a yard. oars: the sides (-1 = -z, +1 = +z)
    to run oars out on; leave out the side moored against a jetty."""
    hb = beam // 2
    deck = water_y + 1
    mid = length // 2
    for u in range(length):
        s = math.sin(math.pi * (u + 0.5) / length) ** 0.55
        b = max(0, round(hb * s))
        x = xs + u
        beam_row = 3 <= u <= length - 4 and u % 3 == 0 and b >= 2 and u != mid
        for h, bb in ((water_y - 1, max(0, b - 2)), (water_y, max(0, b - 1)), (deck, b), (deck + 1, b)):
            for v in _rng(-bb, bb):
                edge = abs(v) == bb
                if h < deck:
                    w.put(x, h, zc + v, 'dark_oak_planks')
                elif h == deck:
                    if edge:
                        w.put(x, h, zc + v, 'dark_oak_planks')
                    elif beam_row:
                        w.put(x, h, zc + v, P['post'], axis='z')       # a cross beam under the bench
                    else:
                        w.put(x, h, zc + v, P['floor'])
                elif edge:
                    w.put(x, h, zc + v, 'dark_oak_planks')
        rise = max(0, 3 - min(u, length - 1 - u))     # the sheer: gunwale climbs 3 over the end blocks
        for r in range(1, rise + 1):
            for v in (-b, b):
                w.put(x, deck + 1 + r, zc + v, 'dark_oak_planks')
        if beam_row:                                   # a rowing bench right across the beam
            for v in _rng(-b + 1, b - 1):
                w.put(x, deck + 1, zc + v, P['trim_slab'])
        mid_hull = 3 <= u <= length - 4 and b == hb
        # the shield row: painted shields set along the gunwale on the odd frames,
        # red, yellow, white and black in turn, on both sides
        if shields and mid_hull and u % 2 == 1:
            col = ('red_wool', 'yellow_wool', 'white_wool', 'black_wool')[(u // 2) % 4]
            w.put(x, deck + 1, zc - b, col)
            w.put(x, deck + 1, zc + b, col)
        # oars run out flat on the even frames, two blocks clear of the hull
        if oars and mid_hull and u % 2 == 0 and u != mid:
            for side in oars:
                for k in (1, 2):
                    w.put(x, deck, zc + side * (b + k), P['hatch'], half='bottom',
                          facing='+z' if side > 0 else '-z')
    # stem (bow, +x): a post curling up out of the keel line into a dragon head
    xb = xs + length
    for (px, py) in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (1, 5)):
        w.put(xb + px, deck + py, zc, 'dark_oak_planks')
    w.put(xb + 1, deck + 6, zc, 'dark_oak_planks')
    w.put(xb + 2, deck + 6, zc, P['accent_gold'])                                   # head, gilded eye
    w.put(xb + 3, deck + 6, zc, 'dark_oak_stairs', facing='-x', half='top')         # snout
    w.put(xb + 3, deck + 5, zc, P['accent_red_stairs'], facing='-x', half='top')   # tongue
    w.put(xb + 2, deck + 7, zc, 'dark_oak_stairs', facing='+x')                      # crest
    # stern post (-x): rises as high as the stem and rolls back over into a scroll
    xt = xs - 1
    for (px, py) in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (-1, 4), (-1, 5), (-1, 6), (-2, 6),
                     (-2, 7), (-3, 7)):
        w.put(xt + px, deck + py, zc, 'dark_oak_planks')
    w.put(xt - 4, deck + 7, zc, 'dark_oak_stairs', facing='+x', half='top')         # the scroll's lip
    w.put(xt - 4, deck + 6, zc, 'dark_oak_stairs', facing='+x')
    w.put(xt - 3, deck + 6, zc, P['accent_gold'])                                   # gilded boss in the curl
    # steering oar on the starboard (back, +z) quarter: shaft down the hull side,
    # a blade below the waterline and a tiller across the gunwale
    for y in (deck - 2, deck - 1, deck, deck + 1):
        w.put(xs + 2, y, zc + hb + 1, P['post'] if y >= deck - 1 else 'dark_oak_planks')
    w.put(xs + 2, deck + 2, zc + hb, P['trim_slab'])
    if mast:
        xm = xs + mid
        sh = hb + 1                                    # the sail is beam + 2 wide
        for y in _rng(deck + 1, deck + 11):
            w.put(xm, y, zc, P['post'])
        for v in _rng(-sh - 1, sh + 1):
            w.put(xm, deck + 11, zc + v, P['post'], axis='z')
        for v in _rng(-sh, sh):
            for y in _rng(deck + 4, deck + 10):
                border = abs(v) == sh or y in (deck + 4, deck + 10)
                w.put(xm + 1, y, zc + v, 'red_wool' if border or (v + sh) % 2 == 0 else 'white_wool')
        # stays: fence lines from the yard ends down to the gunwales either side
        for v in (-sh - 1, sh + 1):
            w.put(xm, deck + 10, zc + v, P['fence'])
    return {'deck': deck, 'bow': xb, 'stern': xt, 'mid': xs + mid}
