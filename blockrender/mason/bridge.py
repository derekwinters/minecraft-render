"""The words `bridge:`, `arches:` and `piers:`: a building that is a bridge.

`bridge: 45 long, 5 wide, 4 high` is a deck in place of a box: 45 blocks
along x, 5 across, its walking level 4 above the ground (the deck's own
row the one under it, of the floor line's block). What carries it is said
on its own line, of the walls line's block:

- `arches: 3, 17 wide` makes the bridge a solid body from the ground to the
  deck with 3 arched openings 17 wide through it, front to back, on piers
  3 thick between them (`on piers 2 thick` for others); the ends left over
  are solid, the abutments. An opening's top follows a half ellipse from
  the ground at its sides to its crown, which stands 3 rows under the deck's
  walking level (a row of the body over it, then the deck), and each step of
  it is an upside-down stair; a block on the line makes the blocks round the
  opening on both faces of it, the arch ring (`polished diorite`).
- `piers: 2, 3 thick` stands the deck on 2 piers 3 thick, from the ground to
  under the deck, as wide as the deck, the bays between them open, and on a
  solid end at each end as long as a pier is thick: the piers spread so the
  bays between are equal, or `11 apart` says the bays, the ends taking what
  is left.

The walls line gives the body's block, its foot (the bottom row of the
outside faces) and weathering; `walk:` puts a parapet or a rail on both
edges of the deck (`walk: railed with spruce fence`, `walk: parapet,
crenellated`). A second building may stand on the deck (`cover at: on the
bridge`), as on a flat roof, a covered bridge's sides and roof.
"""
import math
import re
from dataclasses import dataclass

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _phrases
from .roof import cope, coping_slab

EXAMPLE = 'bridge: 45 long, 5 wide, 4 high'
ARCHES = 'arches: 3, 17 wide'
PIERS = 'piers: 2, 3 thick'
PIER_THICK = 3            # a pier's thickness along the bridge when its line gives none
ENDS = 'ends: 1 wider, stone brick slab caps, steps'
STRINGERS = 'stringers: stripped spruce log'
BRIDGE_WORDS = ('theme', 'site', 'ground', 'at', 'bridge', 'walls', 'floor', 'arches', 'piers', 'ends', 'stringers',
                'walk')   # what a bridge may have


@dataclass
class Bridge:
    """A deck `long` along x, `wide` across, its walking level `high` above the ground."""
    long: int
    wide: int
    high: int


@dataclass
class Arches:
    """Openings through a solid body, each `wide`, on piers `thick` between."""
    count: int
    wide: int
    thick: int = PIER_THICK
    ring: str = ''        # the blocks round each opening on both faces; '' : the body's
    smooth: bool = False  # its top in half blocks, slabs and stairs (smooth_soffits), not whole steps
    spans: list = None    # (x0, x1) of each opening, set when laid out


@dataclass
class Piers:
    """Piers `thick` along the bridge under the deck, the bays between `apart` (0: spread evenly)."""
    count: int
    thick: int = PIER_THICK
    apart: int = 0
    wider: int = 0        # blocks wider than the deck on each side
    cutwaters: bool = False   # a pointed nose on each face, up to the water, a stair on it
    cap: str = ''         # a row of this block on top, a row under the deck's (room for stringers); '' none
    into_bed: bool = False    # on a river: set a row into the bed, the ends' bottom row all foot, the piers' none
    spans: list = None    # (x0, x1) of each pier, set when laid out
    ends: list = None     # (x0, x1) of each solid end, set when laid out


@dataclass
class Ends:
    """A bridge's solid ends on piers (its abutments): how they differ from the deck."""
    wider: int = 0        # blocks wider than the deck on each side
    caps: str = ''        # slabs of this block on the wider part, in the deck's row
    steps: bool = False   # a step up of the walls' stairs off each end, across the deck


# ------------------------------------------------------------------ reading
def read_bridge(src, n, value):
    """'45 long, 5 wide, 4 high' (any order) -> a Bridge."""
    size = {}
    for p in _phrases(value):
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(long|wide|high|tall)', p)
        if not m:
            _err(src, n, f"'{p}' is not a size: write it like '{EXAMPLE}', its length along the front, its "
                         f"width across, and its walking level above the ground")
        word = {'tall': 'high'}.get(m[2], m[2])
        if word in size or not int(m[1]):
            _err(src, n, f"'{p}': say each size once, more than 0, like '{EXAMPLE}'")
        size[word] = int(m[1])
    missing = [k for k in ('long', 'wide', 'high') if k not in size]
    if missing:
        _err(src, n, f"say how {' and '.join(missing)} the bridge is, like '{EXAMPLE}'")
    if size['wide'] < 3 or size['high'] < 2:
        _err(src, n, "a bridge is at least 3 wide and 2 high (its deck a row over the ground)")
    return Bridge(size['long'], size['wide'], size['high'])


def _count(src, n, value, example):
    """'3, 17 wide' -> (3, the other parts)."""
    parts, count = _phrases(value), None
    for p in parts:
        if re.fullmatch(r'\d+', p):
            if count is not None:
                _err(src, n, f"'{p}': say how many once, like '{example}'")
            count = int(p)
    if count is None or (not count and example != PIERS):
        _err(src, n, f"say how many, at least 1, like '{example}'" + (" (or 0 piers: one span between the "
                                                                      "solid ends)" if example == PIERS else ''))
    return count, [p for p in parts if not re.fullmatch(r'\d+', p)]


def read_arches(src, n, value):
    """'3, 17 wide, on piers 3 thick, polished diorite' (any order) -> Arches."""
    if not re.search(r'(^|,)\s*\d+\s*(,|$)', value):
        _err(src, n, f"arches carry a bridge's deck: say how many, like '{ARCHES}'; an arch goes on its opening's "
                     f"line: 'windows: 2 per wall, 3 tall, 2 wide, arched' or 'door: front, 2 wide, arched'")
    count, rest = _count(src, n, value, ARCHES)
    a = Arches(count, 0)
    for p in rest:
        if m := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+wide', p):
            a.wide = int(m[1])
        elif m := re.fullmatch(r'(?:on )?piers? (\d+)(?: blocks?)? thick|(\d+)(?: blocks?)? apart', p):
            a.thick = int(m[1] or m[2])
        elif p in ('arched', 'round', 'through', 'under the deck'):
            continue
        elif p in ('smooth', 'smoothed', 'smooth arches'):
            a.smooth = True
        else:
            a.ring = _block(src, n, re.sub(r'^(?:a |an )?(?:arch )?(?:rings? )?(?:of )?', '', p).removesuffix(' ring'))
    if a.wide < 3:
        _err(src, n, f"how wide is each arch, at least 3? Write it like '{ARCHES}'")
    if a.thick < 1:
        _err(src, n, "a pier between arches is at least 1 thick")
    if a.smooth and a.wide < 5:
        _err(src, n, "a smooth arch is at least 5 wide, room for its slabs and stairs")
    return a


def read_piers(src, n, value):
    """'2, 3 thick, 11 apart, 1 wider, cutwaters, dark oak log caps' (any order) -> Piers."""
    count, rest = _count(src, n, value, PIERS)
    pr = Piers(count)
    for p in rest:
        if m := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+thick', p):
            pr.thick = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+apart', p):
            pr.apart = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+wider(?: than the deck)?', p):
            pr.wider = int(m[1])
        elif p in ('cutwaters', 'with cutwaters', 'cutwater noses', 'pointed'):
            pr.cutwaters = True
        elif p in ('set into the bed', 'into the bed', 'set into the riverbed', 'footed in the bed'):
            pr.into_bed = True
        elif m := re.fullmatch(r'(?:with )?(?:(.+?) caps?|capped with (.+))', p):
            pr.cap = _block(src, n, m[1] or m[2])
        else:
            _err(src, n, f"'{p}' is not part of the piers: write it like '{PIERS}', or 'piers: 2, 3 thick, 11 apart'")
    if pr.thick < 1:
        _err(src, n, "a pier is at least 1 thick")
    if pr.cutwaters and pr.thick % 2 == 0:
        _err(src, n, "a cutwater points from a pier's middle: make the piers an odd number thick")
    return pr


def read_ends(src, n, value):
    """'1 wider, stone brick slab caps, steps' (any order) -> Ends."""
    e = Ends()
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+wider(?: than the deck)?', p):
            e.wider = int(m[1])
        elif re.fullmatch(r'(?:with )?(?:a )?steps?(?: up)?(?: (?:at|off) each end)?', p):
            e.steps = True
        elif m := re.fullmatch(r'(?:with )?(?:(.+?) caps?|capped with (.+))', p):
            e.caps = _block(src, n, m[1] or m[2])
        else:
            _err(src, n, f"'{p}' is not part of the ends: write it like '{ENDS}'")
    if e.caps and not e.wider:
        _err(src, n, "the caps lie on the ends' part wider than the deck: say how much wider, like '1 wider'")
    return e


def read_stringers(src, n, value):
    """'stripped spruce log' -> its block."""
    return _block(src, n, value)


# ------------------------------------------------------------------ laying out
def lay_out(box, arches, piers, fail):
    """Where each arch or pier goes along the bridge (box.x0..x1): the
    rest at the two ends, the abutments, the left the shorter by one when odd."""
    if arches and piers:
        fail('piers', "a bridge stands on arches or on piers: keep one line")
    if arches:
        a = arches
        need = a.count * a.wide + (a.count - 1) * a.thick
        if need > box.width - 2:
            fail('arches', f"{a.count} arches {a.wide} wide on piers {a.thick} thick are {need} long: the bridge "
                           f"needs to be at least {need + 2} long, a block of end each side")
        if box.height < 4:
            fail('arches', "an arch needs the bridge at least 4 high: its opening, a row over it and the deck")
        x = box.x0 + (box.width - need) // 2
        a.spans = [(x + i * (a.wide + a.thick), x + i * (a.wide + a.thick) + a.wide - 1) for i in range(a.count)]
    if piers:
        p = piers
        bays = p.apart or (box.width - 2 * p.thick - p.count * p.thick) // (p.count + 1)
        need = p.count * p.thick + (p.count + 1) * bays
        if bays < 1 or need > box.width - 2 or box.height < 2:
            fail('piers', f"{p.count} piers {p.thick} thick" + (f" {p.apart} apart" if p.apart else '') +
                          f" don't fit under a bridge {box.width} long with an end each side: make it longer, or the "
                          f"piers fewer or closer")
        x = box.x0 + (box.width - need) // 2 + bays
        p.spans = [(x + i * (p.thick + bays), x + i * (p.thick + bays) + p.thick - 1) for i in range(p.count)]
        p.ends = [(box.x0, x - bays - 1), (p.spans[-1][1] + bays + 1, box.x1)] if p.spans else \
            [(box.x0, box.x0 + p.thick - 1), (box.x1 - p.thick + 1, box.x1)]   # 'piers: 0': one span, end to end


def arch_top(wide, crown, i):
    """The highest open row of column i (0 at the left) of an arch `wide`
    whose crown's open row is `crown`: a half ellipse from the ground at
    its sides; -1 for a column with no opening."""
    half, u = wide / 2, abs(i - (wide - 1) / 2)
    return math.ceil((crown + 1) * math.sqrt(max(0.0, 1 - (u / half) ** 2))) - 1


def smooth_soffits(wide, under):
    """Per column (left to right) of a smooth arch `wide`: the underside of
    its top (its left half's, its right half's), in half blocks over the
    springing line, the crown's `under`. From the crown outward, runs of
    two columns each half a block lower (a slab, then a block, ...) while
    the half ellipse through the crown stays within half a block of the
    run at its outer column; then a stair a column, each a block lower, the
    first one's inner half level with the last run; the last column a stair
    on the springing line. The Python stone bridge's 17-wide arch exactly."""
    m, a = (wide + 1) // 2, wide / 2                # columns in each half (the middle one in both when odd)
    curve = lambda u: under * math.sqrt(max(0.0, 1 - (u / a) ** 2))   # noqa: E731
    side, lev = [], under                           # the middle outward: (outer half, inner half)
    while len(side) + 2 <= m - 1:
        u = len(side) + 1 + (0 if wide % 2 else 0.5)    # the run's outer column, from the middle
        if side and curve(u) < lev - 0.5:
            break
        side += [(lev, lev)] * 2
        lev -= 0.5
    inner = lev + 0.5 if side else under
    while len(side) < m - 1:
        inner = max(inner, 0.5)
        side.append((inner - 0.5, inner))
        inner -= 1
    side.append((0, 0.5))                           # the jamb, on the springing line
    left = [(o, i) for o, i in reversed(side)]      # left half: its outer half is its left
    right = [(i, o) for o, i in side]
    return left + right[1:] if wide % 2 else left + right


def build_smooth(w, x0, wide, under, bottom, zs, faces, walls, ring):
    """One smooth opening from x0: open from `bottom` up to each column's
    top, its slab or stair there (the walls', or the ring's on the faces),
    and on the faces the ring on each column's first solid row, down each
    step and up each side from the springing line."""
    first = {}
    for i, (l, r) in enumerate(smooth_soffits(wide, under)):
        x, lo = x0 + i, min(l, r)
        cell = math.floor(lo)                           # the piece's row, or the first solid one
        first[x] = cell + (0 if l == r and lo == cell else 1)
        w.clear(x, bottom, zs[0], x, cell - (0 if first[x] > cell else 1), zs[-1])
        if first[x] == cell:                            # a whole block: nothing in the open
            continue
        for z in zs:
            of = ring if z in faces and ring else walls
            stairs = STAIRS_FOR.get(of, of + '_stairs')
            if l == r:                                  # a top slab
                slab = stairs.replace('_stairs', '_slab')
                w.put(x, cell, z, slab if slab in PALETTE else of, half='top')
            else:                                       # an upside-down stair, low to the outside
                w.put(x, cell, z, stairs if stairs in PALETTE else of, facing='-x' if l < r else '+x', half='top')
    if ring:
        for z in faces:
            for x, y in first.items():
                w.put(x, y, z, ring)
                for nb in (x - 1, x + 1):               # down each step
                    for yy in range(first.get(nb, y), y):
                        w.put(nb, yy, z, ring)
            for x in (x0 - 1, x0 + wide):               # up each side
                for y in range(0, first[x0] + 1):
                    w.put(x, y, z, ring)


# ------------------------------------------------------------------ building
def build_bridge(w, box, bridge, arches, piers, walk, deck_block, rail_block, bottom=0, ends=None, stringers=''):
    """The body (or its ends and piers), the deck on it, the walk on its
    edges. `bottom`: the body's lowest row, under 0 on a riverbed. On
    piers, `ends` (Ends) widens the solid ends, caps their wider part and
    steps up off them; `stringers` lays logs of that block along under the
    deck's edges, end to end, and under its middle across the bays."""
    top = box.height - 1                                # the deck's row
    zs = range(box.z0, box.z1 + 1)
    ends = ends or Ends()
    if arches:                                          # solid, then each opening cut through it
        w.fill(box.x0, bottom, box.z0, box.x1, top - 1, box.z1, box.walls)
        stairs = STAIRS_FOR.get(box.walls, box.walls + '_stairs')
        crown = top - 3
        ring_stairs = STAIRS_FOR.get(arches.ring, arches.ring + '_stairs')
        for x0, x1 in arches.spans if arches.smooth else ():
            build_smooth(w, x0, arches.wide, top - 1.5, bottom, list(zs), (box.z0, box.z1), box.walls, arches.ring)
        for x0, x1 in arches.spans if not arches.smooth else ():
            tops = [arch_top(arches.wide, crown, i) for i in range(arches.wide)]
            for i, t in enumerate(tops):
                x = x0 + i
                if t >= 0:
                    w.clear(x, bottom, box.z0, x, t, box.z1)
                inner = tops[i + 1] if i + 1 < len(tops) and 2 * i < arches.wide - 1 else \
                    tops[i - 1] if i and 2 * i > arches.wide - 1 else t
                if inner > t and stairs in PALETTE:     # a step of the soffit: its stair, low to the outside
                    facing = '-x' if 2 * i < arches.wide - 1 else '+x'
                    for z in zs:
                        w.put(x, t + 1, z, stairs, facing=facing, half='top')
                if arches.ring:                         # round the opening on both faces
                    for z in (box.z0, box.z1):
                        for y in range(t + 1, max(t, inner) + 2):
                            if w.get(x, y, z) is not None and w.get(x, y, z).name == box.walls:
                                w.put(x, y, z, arches.ring)
                            elif w.get(x, y, z) is not None and ring_stairs in PALETTE:
                                w.put(x, y, z, ring_stairs, **w.get(x, y, z).props)
    faces = {box.z0, box.z1}
    if piers:                                           # the ends and the piers, open between (set a row
        bottom = bottom - 1 if bottom < 0 and piers.into_bed else bottom   # into a riverbed, as footings are)
        for x0, x1 in piers.ends:
            if x0 <= x1 and top > 0:
                w.fill(x0, bottom, box.z0 - ends.wider, x1, top - 1, box.z1 + ends.wider, box.walls)
        faces |= {box.z0 - ends.wider, box.z1 + ends.wider}
        up = top - (2 if piers.cap else 0)              # a cap's row, a row free over it under the deck
        z0, z1 = box.z0 - piers.wider, box.z1 + piers.wider
        faces |= {z0, z1}
        for x0, x1 in piers.spans:
            if x0 <= x1 and top > 0:
                w.fill(x0, bottom, z0, x1, up - 1, z1, box.walls)
                if piers.cap:
                    w.fill(x0, up, z0, x1, up, z1, piers.cap)
    if box.foot:                                        # all under the water, and the bottom row: the outside faces,
        sunk = bool(piers) and piers.into_bed and bottom < 0
        in_end = lambda x: sunk and any(x0 <= x <= x1 for x0, x1 in piers.ends)      # noqa: E731
        in_pier = lambda x: sunk and any(x0 <= x <= x1 for x0, x1 in piers.spans)    # noqa: E731
        for (x, y, z), b in list(w.items()):            # on a riverbed the ends right through, the piers' none
            if b.name == box.walls and (y < 0 or y == 0 and (in_end(x) or not in_pier(x) and
                                                             (z in faces or x in (box.x0, box.x1)))):
                w.put(x, y, z, box.foot)
    if piers and piers.cutwaters:                       # a nose on each face at the pier's middle, up to the water
        stairs = STAIRS_FOR.get(box.walls, box.walls + '_stairs')
        for x0, x1 in piers.spans:
            mid = (x0 + x1) // 2
            for nz, facing in ((box.z1 + piers.wider + 1, '-z'), (box.z0 - piers.wider - 1, '+z')):
                w.fill(mid, bottom, nz, mid, -1, nz, box.foot or box.walls)
                w.put(mid, 0, nz, stairs if stairs in PALETTE else box.walls, facing=facing)
    w.fill(box.x0, top, box.z0, box.x1, top, box.z1, deck_block)
    if piers and ends.caps:                             # slabs on the ends' wider part, in the deck's row
        slab = coping_slab(ends.caps, ends.caps)
        for x0, x1 in piers.ends:
            for z in list(range(box.z0 - ends.wider, box.z0)) + list(range(box.z1 + 1, box.z1 + ends.wider + 1)):
                w.fill(x0, top, z, x1, top, z, slab, half='bottom')
    if stringers:                                       # along under the deck: its edges end to end, its middle over the bays
        for z in (box.z0, box.z1):
            w.fill(box.x0, top - 1, z, box.x1, top - 1, z, stringers, axis='x')
        lo, hi = (piers.ends[0][1] + 1, piers.ends[1][0] - 1) if piers else (box.x0, box.x1)
        zm = (box.z0 + box.z1) // 2
        for x in range(lo, hi + 1):
            if w.get(x, top - 1, zm) is None:
                w.put(x, top - 1, zm, stringers, axis='x')
    if piers and ends.steps:                            # a step up off each end, across the deck
        stairs = STAIRS_FOR.get(box.walls, box.walls + '_stairs')
        for x, facing in ((box.x0 - 1, '+x'), (box.x1 + 1, '-x')):
            for z in zs:
                if w.get(x, top, z) is None:
                    w.put(x, top, z, stairs if stairs in PALETTE else box.walls, facing=facing)
    if walk and (walk.parapet or walk.rail):            # on both edges of the deck
        block = box.walls if walk.parapet else rail_block
        for z in (box.z0, box.z1):
            rows = walk.rows if walk.parapet else 1
            w.fill(box.x0, top + 1, z, box.x1, top + rows, z, block)
            if walk.crenellated:
                for x in range(box.x0, box.x1 + 1):
                    if min(x - box.x0, box.x1 - x) % 2 == 0:
                        w.put(x, top + 1 + rows, z, box.walls)
            if walk.parapet and walk.coping:
                cope(w, [(x, z) for x in range(box.x0, box.x1 + 1)], top + 1, coping_slab(walk.coping, box.walls),
                     rows + 1)
