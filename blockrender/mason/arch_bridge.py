"""The word `arch bridge:`: a stone bridge with the castle wall's body on
arches over a river, a building of its own kind, with its `drawn arches:`,
`cutwaters:`, `wall buttresses:`, `bridge posts:` and `river banks:` lines.

    arch bridge: 81 long, 5 wide, walk 8 over the water, abutments 12 long,
                 stone bricks paving, polished andesite kerbs
    drawn arches: 3, 17 wide, on piers 3 thick, polished diorite faces,
                  chiseled stone bricks keystones, deepslate brick jamb stairs
    cutwaters: 2 over the water, deepslate brick stairs caps, cobblestone footings
    wall buttresses: every 20, from 10, 2 steps, cobblestone base, deepslate brick stairs caps
    bridge posts: lanterns every 10, blocks every 5, stone brick wall rail
    river banks: 3 deep, 6 reach, 3 long, gravel bed

The site's x runs along the bridge, z across it (the downstream face at
the front), y 0 the water's surface. The bridge's west end stands
`3 long` (the banks' level run) and the `abutments 12 long` in from the
site's left, the deck's front face `6 reach` in from its front: the river
runs under the openings with water `3 deep` over a `gravel bed`, its banks
sloping a block a block up to the walking level, then running on level
for 3; a dirt path in line with the walk beyond the deck.

`arch bridge`: a deck `81 long` and `5 wide`, its walk `8 over the water`:
a solid body of the walls' block (weathered) from the bank or the arches
up to the deck's face row, the face rows of the walls' block, the walk of
`paving` between `kerbs` one in from each face.

`drawn arches`: `3` openings `17 wide` between `piers 3 thick`, each the
drawn arch: over its springing line (the water's surface, so its keystone
row sits right under the deck's face row), a run of top slabs over the
middle 3 columns, half a block lower a run of blocks 2 wide each side, then
of top slabs 2 wide, then an upside-down stair a column, the next a block
lower, and the `jamb stair` on the springing line; on both faces of the
`faces` block (slabs and stairs of it, a ring up each riser and up each
jamb), the middle column's `keystone`, stone-brick slabs and stairs
between the faces.

`cutwaters`: on each pier's upstream side a nose of the walls' block
`2 over the water` under a stair cap, its tip a row further out a row lower,
the middle rising to the walk - 2 row; a footing of the `footings` block
round each pier under a ledge of its stairs at the water's surface.

`wall buttresses`: a stepped buttress on every `20`th column `from 10` past
the west end (the piers' middles, and the abutments' where enough rows
show over the bank), `2 steps` out from the deck's face: the `base` block
from the bank or the bed to the footing, then the walls' block, the outer
step capped with a stair; the abutment columns between with a battered
plinth of the base block and its stairs, a row out on each face.

`bridge posts`: on both faces from end to end, a lantern post on every
`10`th column from the west end (a block, two of the `rail` block, a
lantern), a block post on the other `5`ths, the `rail` between, a lantern
post at each end.

Places are the site's; the bridge is one per site so far."""
import re
from dataclasses import dataclass

from ..world import site_ground
from .reading import _block, _err, _phrases

EXAMPLE = 'arch bridge: 81 long, 5 wide, walk 8 over the water, abutments 12 long'
WORDS = ('theme', 'site', 'at', 'arch bridge', 'drawn arches', 'cutwaters', 'wall buttresses', 'bridge posts',
         'river banks', 'walls')

# the drawn arch, over its springing line: the runs from the crown outward ((columns from the crown), piece),
# each half a block lower, then the end columns' undersides (outer half, inner half)
DRAWN_CROWN = 5.5
DRAWN_RUNS = (2, 2, 2)              # columns per run on each side, the middle counted in the first
DRAWN_ENDS = ((4, 4.5), (3, 3.5), (0, 0.5))
KEYSTONE_UP = 6                     # the keystone row over the springing line


@dataclass
class ArchBridge:
    long: int = 0
    wide: int = 5
    walk: int = 8
    abut: int = 12
    pave: str = 'stone_bricks'
    kerb: str = 'polished_andesite'


@dataclass
class Arches:
    count: int = 1
    wide: int = 17
    pier: int = 3
    face: str = 'polished_diorite'
    keystone: str = 'chiseled_stone_bricks'
    jamb: str = 'deepslate_brick_stairs'


@dataclass
class Cutwaters:
    up: int = 2
    cap: str = 'deepslate_brick_stairs'
    footing: str = 'cobblestone'


@dataclass
class Buttresses:
    every: int = 20
    first: int = 10
    steps: int = 2
    base: str = 'cobblestone'
    cap: str = 'deepslate_brick_stairs'


@dataclass
class Posts:
    lanterns: int = 10
    blocks: int = 5
    rail: str = 'stone_brick_wall'


@dataclass
class Banks:
    deep: int = 3
    reach: int = 6
    land: int = 3
    bed: str = 'gravel'


def _read(src, n, value, word, table, example):
    for p in _phrases(value):
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def _stairs(src, n, s):
    b = _block(src, n, s)
    if not b.endswith('_stairs'):
        _err(src, n, f"'{s}' are not stairs: name a stair block, like 'deepslate brick stairs'")
    return b


def read_arch_bridge(src, n, value):
    t = ArchBridge()
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'an arch bridge', [
        (r'(\d+) long', lambda g: put(long=int(g[1]))),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'walk (\d+) over the water', lambda g: put(walk=int(g[1]))),
        (r'abutments (\d+) long', lambda g: put(abut=int(g[1]))),
        (r'(.+?) paving', lambda g: put(pave=_block(src, n, g[1]))),
        (r'(.+?) kerbs', lambda g: put(kerb=_block(src, n, g[1]))),
    ], EXAMPLE)
    if not t.long:
        _err(src, n, f"say how long the bridge is, end to end, like '{EXAMPLE}'")
    if t.wide < 5:
        _err(src, n, 'an arch bridge is 5 wide or more: two face rows, two kerbs and the walk')
    return t


def read_drawn_arches(src, n, value):
    a = Arches()
    put = lambda **kw: a.__dict__.update(kw)           # noqa: E731
    ex = 'drawn arches: 3, 17 wide, on piers 3 thick'
    _read(src, n, value, 'the drawn arches', [
        (r'(\d+)', lambda g: put(count=int(g[1]))),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'on piers (\d+) thick', lambda g: put(pier=int(g[1]))),
        (r'(.+?) faces', lambda g: put(face=_block(src, n, g[1]))),
        (r'(.+?) keystones', lambda g: put(keystone=_block(src, n, g[1]))),
        (r'(.+?) jamb stairs', lambda g: put(jamb=_stairs(src, n, g[1] + ' stairs'))),
    ], ex)
    if a.wide != 2 * sum(DRAWN_RUNS) + 2 * len(DRAWN_ENDS) - 1:
        _err(src, n, f'the drawn arch is {2 * sum(DRAWN_RUNS) + 2 * len(DRAWN_ENDS) - 1} wide so far')
    return a


def read_cutwaters(src, n, value):
    c = Cutwaters()
    put = lambda **kw: c.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the cutwaters', [
        (r'(\d+) over the water', lambda g: put(up=int(g[1]))),
        (r'(.+?) caps', lambda g: put(cap=_stairs(src, n, g[1]))),
        (r'(.+?) footings', lambda g: put(footing=_block(src, n, g[1]))),
    ], 'cutwaters: 2 over the water, deepslate brick stairs caps, cobblestone footings')
    return c


def read_wall_buttresses(src, n, value):
    b = Buttresses()
    put = lambda **kw: b.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the buttresses', [
        (r'every (\d+)', lambda g: put(every=int(g[1]))),
        (r'from (\d+)', lambda g: put(first=int(g[1]))),
        (r'(\d+) steps', lambda g: put(steps=int(g[1]))),
        (r'(.+?) base', lambda g: put(base=_block(src, n, g[1]))),
        (r'(.+?) caps', lambda g: put(cap=_stairs(src, n, g[1]))),
    ], 'wall buttresses: every 20, from 10, 2 steps, cobblestone base, deepslate brick stairs caps')
    if b.steps != 2:
        _err(src, n, "a bridge's buttresses step out twice so far")
    return b


def read_bridge_posts(src, n, value):
    p = Posts()
    put = lambda **kw: p.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the bridge posts', [
        (r'lanterns every (\d+)', lambda g: put(lanterns=int(g[1]))),
        (r'blocks every (\d+)', lambda g: put(blocks=int(g[1]))),
        (r'(.+?) rail', lambda g: put(rail=_block(src, n, g[1]))),
    ], 'bridge posts: lanterns every 10, blocks every 5, stone brick wall rail')
    if p.lanterns % p.blocks:
        _err(src, n, 'the lantern posts fall on the block posts\' places: every 10 and every 5, say')
    return p


def read_river_banks(src, n, value):
    k = Banks()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the river banks', [
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'(\d+) reach', lambda g: put(reach=int(g[1]))),
        (r'(\d+) long', lambda g: put(land=int(g[1]))),
        (r'(.+?) bed', lambda g: put(bed=_block(src, n, g[1]))),
    ], 'river banks: 3 deep, 6 reach, 3 long, gravel bed')
    return k


# ---------------------------------------------------------------- the drawn arch
def drawn_soffits(spring):
    """Per column, left to right: the soffit's underside (left half, right half) over y = spring."""
    left, lev = [], spring + DRAWN_CROWN
    for k, wide in enumerate(DRAWN_RUNS):
        left += [(lev - k * 0.5, lev - k * 0.5)] * wide
    left += [(spring + o, spring + i) for o, i in DRAWN_ENDS]
    half = len(left) - 1
    out = [None] * (2 * half + 1)
    for d, (o, i) in enumerate(left):
        out[half - d] = (o, i)
        out[half + d] = (i, o)
    return out


def drawn_piece(bot):
    """(kind, first solid row, cell, facing) for a soffit pair."""
    a, b = bot
    if a == b:
        if float(a).is_integer():
            return 'block', int(a), None, None
        return 'slab', int(a + 0.5), int(a - 0.5), None
    lo = min(a, b)
    return 'stair', int(lo) + 1, int(lo), '-x' if a < b else '+x'


# ---------------------------------------------------------------- building
def build(w, ox, oz, t, a, c, bt, p, k, roles):
    """Lay the bridge and its river in `w`, its west bank's foot at site x = ox
    (the bridge's local x 0 the first opening's first column), its front face
    on z = oz; y 0 the water's surface. Returns its cells, for labels and checks."""
    R = roles
    walls = set()                                       # the cells of the walls' block, weathered after

    def put(x, y, z, block, **props):
        w.put(x + ox, y, z + oz, block, **props)
        walls.discard((x + ox, y, z + oz))

    def wall(x, y, z):
        put(x, y, z, R['wall'])
        walls.add((x + ox, y, z + oz))

    W, n = t.wide, a.wide
    bays, piers, xx = [], [], 0
    for i in range(a.count):
        bays.append((xx, xx + n - 1))
        xx += n
        if i < a.count - 1:
            piers.append((xx, xx + a.pier - 1))
            xx += a.pier
    span = xx
    if span + 2 * t.abut != t.long:
        raise ValueError(f'{a.count} arches {n} wide on piers {a.pier} thick and abutments {t.abut} long '
                         f'make a bridge {span + 2 * t.abut} long, not {t.long}')
    walk = t.walk
    xa, xb = -t.abut, span + t.abut - 1
    bed = -k.deep - 1

    # --- the river and its banks
    app = walk
    with site_ground():
        x0, x1 = -t.abut - k.land, span + t.abut + k.land - 1
        for x in range(x0, x1 + 1):
            d = -1 - x if x < 0 else x - span if x >= span else None
            for z in range(-k.reach, W + k.reach):
                if d is None:
                    put(x, bed, z, k.bed)
                    for y in range(bed + 1, 0):
                        put(x, y, z, 'water')
                    continue
                top = min(-1 + d, walk - 1)
                for y in range(bed, top + 1):
                    put(x, y, z, 'grass_block' if y == top else 'dirt' if y >= top - 2 else 'stone')
                if (x < -app or x >= span + app) and 1 <= z <= W - 2 and top == walk - 1:
                    put(x, top, z, 'dirt_path')

    # --- the arches: each column's first solid row
    top, springs = {}, []
    spring = walk - 2 - KEYSTONE_UP
    for b0, _ in bays:
        springs.append(spring)
        for i, bot in enumerate(drawn_soffits(spring)):
            top[b0 + i] = drawn_piece(bot)[1]

    # --- masonry up to the deck's face row
    for x in range(xa, xb + 1):
        for z in range(W):
            for y in range(top.get(x, bed + 1), walk - 1):
                wall(x, y, z)

    # --- piers: cutwaters upstream, footings all round, buttresses downstream
    def buttress(x, low, base, crown, side):
        z1 = -1 if side < 0 else W
        z2 = z1 + side
        toward = '+z' if side < 0 else '-z'
        for y in range(low, base + 1):
            for z in (z1, z2):
                put(x, y, z, bt.base)
        for y in range(base + 1, crown):
            wall(x, y, z1)
        cap = min(base + 3, walk - 4)
        if cap > base:
            for y in range(base + 1, cap):
                wall(x, y, z2)
            put(x, cap, z2, bt.cap, facing=toward)

    course = walk - 2
    posts_at = {x for x in range(xa, xb + 1) if (x - xa) % bt.every == bt.first % bt.every}
    nose = c.up
    buttresses = []
    for p0, p1 in piers:
        pm = (p0 + p1) // 2
        body = {(x, z) for x in range(p0, p1 + 1) for z in range(W)}
        z1, z2 = W, W + 1
        for x in range(p0, p1 + 1):
            for y in range(bed + 1, nose + 1):
                wall(x, y, z1)
            put(x, nose + 1, z1, c.cap, facing='-z')
            body.add((x, z1))
        for y in range(bed + 1, nose):
            wall(pm, y, z2)
        put(pm, nose, z2, c.cap, facing='-z')
        for x in (pm - 1, pm + 1):
            if p0 <= x <= p1 and x != pm:
                for y in range(bed + 1, nose - 1):
                    put(x, y, z2, c.footing)
                put(x, nose - 1, z2, c.cap, facing='-z')
                body.add((x, z2))
        body.add((pm, z2))
        for y in range(nose + 1, course):
            wall(pm, y, z1)
        body |= {(pm, -1), (pm, -2)}
        foot = {}
        for (x, z) in body:
            for dx, dz, f in ((1, 0, '-x'), (-1, 0, '+x'), (0, 1, '-z'), (0, -1, '+z')):
                cc = (x + dx, z + dz)
                if cc not in body and cc not in foot:
                    foot[cc] = f
        stairs = c.footing + '_stairs'
        for (x, z), f in foot.items():
            for y in range(bed + 1, 0):
                put(x, y, z, c.footing)
            put(x, 0, z, stairs, facing=f)
        buttresses.append(pm)
        buttress(pm, bed + 1, -1, course, -1)

    # --- the abutments: a cobblestone foot on the bank slope, buttresses or a plinth
    for x in list(range(xa, 0)) + list(range(span, xb + 1)):
        d = -1 - x if x < 0 else x - span
        y = min(-1 + d, walk - 1) + 1
        if y <= walk - 3:
            for z in (0, W - 1):
                put(x, y, z, bt.base)
    for x in list(range(xa, 0)) + list(range(span, xb + 1)):
        d = -1 - x if x < 0 else x - span
        bank = min(-1 + d, walk - 1)
        if xa < x < xb and x in posts_at and course - bank - 1 >= 2:
            buttresses.append(x)
            for side in (-1, 1):
                buttress(x, bank, bank, course, side)
        elif bank + 1 <= walk - 4:
            for zp, f in ((-1, '+z'), (W, '-z')):
                put(x, bank, zp, bt.base)
                put(x, bank + 1, zp, bt.base + '_stairs', facing=f)

    # --- the drawn arches' faces and soffits
    for (b0, b1), sp in zip(bays, springs):
        cols = drawn_soffits(sp)
        pieces = [drawn_piece(bot) for bot in cols]
        tp = {b0 + i: pc[1] for i, pc in enumerate(pieces)}
        mid = b0 + n // 2
        for z in range(W):
            face = z in (0, W - 1)
            for x in range(b0, b1 + 1):
                if face:
                    put(x, tp[x], z, a.keystone if x == mid else a.face)
                    for nb in (x - 1, x + 1):
                        if nb in tp and tp[nb] < tp[x]:
                            for y in range(tp[nb], tp[x]):
                                put(nb, y, z, a.face)
                kind, _, cell, facing = pieces[x - b0]
                if kind == 'slab':
                    put(x, cell, z, (a.face + '_slab') if face else R['slab'], half='top')
                elif kind == 'stair':
                    blk = (a.jamb if x in (b0, b1) else a.face + '_stairs') if face else R['stairs']
                    put(x, cell, z, blk, facing=facing, half='top')
            if face:
                for x, nb in ((b0, b0 - 1), (b1, b1 + 1)):
                    for y in range(sp, tp[x] + 1):
                        put(nb, y, z, a.face)

    # --- the deck: face rows, kerbs and paving
    for x in range(xa, xb + 1):
        y = walk - 1
        for z in range(W):
            if z in (0, W - 1):
                wall(x, y, z)
            else:
                put(x, y, z, t.kerb if z in (1, W - 2) else t.pave)

    # --- the posts and rail on both faces
    def lantern_post(x, z):
        wall(x, walk, z)
        put(x, walk + 1, z, p.rail)
        put(x, walk + 2, z, p.rail)
        put(x, walk + 3, z, 'lantern')
    for z in (0, W - 1):
        for x in range(xa + 1, xb):
            if (x - xa) % p.lanterns == 0:
                lantern_post(x, z)
            elif (x - xa) % p.blocks == 0:
                wall(x, walk, z)
            else:
                put(x, walk, z, p.rail)
        for x in (xa, xb):
            lantern_post(x, z)
    return dict(bays=bays, piers=piers, span=span, xa=xa + ox, xb=xb + ox, walk=walk, springs=springs,
                buttresses=sorted(b + ox for b in buttresses), front=oz, walls=walls, top=top, ox=ox)
