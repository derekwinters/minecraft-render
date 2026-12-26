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

EXAMPLE = 'bridge: 45 long, 5 wide, 4 high'
ARCHES = 'arches: 3, 17 wide'
PIERS = 'piers: 2, 3 thick'
PIER_THICK = 3            # a pier's thickness along the bridge when its line gives none
BRIDGE_WORDS = ('theme', 'site', 'ground', 'at', 'bridge', 'walls', 'floor', 'arches', 'piers', 'walk')   # what a bridge may have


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
    spans: list = None    # (x0, x1) of each opening, set when laid out


@dataclass
class Piers:
    """Piers `thick` along the bridge under the deck, the bays between `apart` (0: spread evenly)."""
    count: int
    thick: int = PIER_THICK
    apart: int = 0
    spans: list = None    # (x0, x1) of each pier, set when laid out
    ends: list = None     # (x0, x1) of each solid end, set when laid out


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
    if not count:
        _err(src, n, f"say how many, at least 1, like '{example}'")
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
        else:
            a.ring = _block(src, n, re.sub(r'^(?:a |an )?(?:arch )?(?:rings? )?(?:of )?', '', p).removesuffix(' ring'))
    if a.wide < 3:
        _err(src, n, f"how wide is each arch, at least 3? Write it like '{ARCHES}'")
    if a.thick < 1:
        _err(src, n, "a pier between arches is at least 1 thick")
    return a


def read_piers(src, n, value):
    """'2, 3 thick, 11 apart' (any order) -> Piers."""
    count, rest = _count(src, n, value, PIERS)
    pr = Piers(count)
    for p in rest:
        if m := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+thick', p):
            pr.thick = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+apart', p):
            pr.apart = int(m[1])
        else:
            _err(src, n, f"'{p}' is not part of the piers: write it like '{PIERS}', or 'piers: 2, 3 thick, 11 apart'")
    if pr.thick < 1:
        _err(src, n, "a pier is at least 1 thick")
    return pr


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
        p.ends = [(box.x0, x - bays - 1), (p.spans[-1][1] + bays + 1, box.x1)]


def arch_top(wide, crown, i):
    """The highest open row of column i (0 at the left) of an arch `wide`
    whose crown's open row is `crown`: a half ellipse from the ground at
    its sides; -1 for a column with no opening."""
    half, u = wide / 2, abs(i - (wide - 1) / 2)
    return math.ceil((crown + 1) * math.sqrt(max(0.0, 1 - (u / half) ** 2))) - 1


# ------------------------------------------------------------------ building
def build_bridge(w, box, bridge, arches, piers, walk, deck_block, rail_block, bottom=0):
    """The body (or its ends and piers), the deck on it, the walk on its
    edges. `bottom`: the body's lowest row, under 0 on a riverbed."""
    top = box.height - 1                                # the deck's row
    zs = range(box.z0, box.z1 + 1)
    if arches:                                          # solid, then each opening cut through it
        w.fill(box.x0, bottom, box.z0, box.x1, top - 1, box.z1, box.walls)
        stairs = STAIRS_FOR.get(box.walls, box.walls + '_stairs')
        crown = top - 3
        ring_stairs = STAIRS_FOR.get(arches.ring, arches.ring + '_stairs')
        for x0, x1 in arches.spans:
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
    if piers:                                           # the ends and the piers, open between
        for x0, x1 in piers.ends + piers.spans:
            if x0 <= x1 and top > 0:
                w.fill(x0, bottom, box.z0, x1, top - 1, box.z1, box.walls)
    if box.foot:                                        # the bottom row of the outside faces, all under the water
        for (x, y, z), b in list(w.items()):
            if b.name == box.walls and (y < 0 or y == 0 and (z in (box.z0, box.z1) or x in (box.x0, box.x1))):
                w.put(x, y, z, box.foot)
    w.fill(box.x0, top, box.z0, box.x1, top, box.z1, deck_block)
    if walk and (walk.parapet or walk.rail):            # on both edges of the deck
        block = box.walls if walk.parapet else rail_block
        for z in (box.z0, box.z1):
            w.fill(box.x0, top + 1, z, box.x1, top + 1, z, block)
            if walk.crenellated:
                for x in range(box.x0, box.x1 + 1):
                    if min(x - box.x0, box.x1 - x) % 2 == 0:
                        w.put(x, top + 2, z, box.walls)
