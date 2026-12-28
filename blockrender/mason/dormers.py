"""The word `dormers:` (or `dormer:`): small gabled windows on a roof slope.

`dormers: 2 at the front` stands two dormers on the roof's front slope,
lighting the half storey under it. Each is 3 wide: its face in the plane
of the wall below, a window in the middle from one block above the floor
to one row above the knee wall, a cheek either side, and a little gable
roof of the roof's block running back into the main roof. They are
spread along the wall as windows are, each in the middle of its share.
They need a half storey and a gable roof that slopes down to that wall.
`standing out` sets each a block in front of the wall instead, out over
the eave: its face closed under the window down to the floor's row, the
wall behind the window opened into the room.
"""
import re
from dataclasses import dataclass, field
from fractions import Fraction

from ..palette import STAIRS_FOR
from .geometry import _glaze
from .reading import FACING, OUT, _err, _phrases

DORMER_WIDE = 3           # a cheek, the window, a cheek


@dataclass
class Dormers:
    """How many dormers stand on each slope: {wall: count}."""
    count: dict
    out: int = 0          # blocks the face stands in front of the wall below
    cells: list = field(default_factory=list)   # (x, y, z) of each dormer window's lowest pane, set when built
    footprint: set = field(default_factory=set) # (x, z) of every column a dormer stands in, set when built


def read_dormers(src, n, value):
    """'2 at the front, 1 at the back' (a place left out is the front) -> Dormers."""
    example, count, out = 'dormers: 2 at the front', {}, 0
    for p in _phrases(value):
        if p in ('standing out', 'out over the eave', 'standing out 1'):
            out = 1
            continue
        m = re.fullmatch(r'(\d+)(?:\s+dormers?)?(?:\s+(?:at|on|in)(?:\s+the)?\s+(front|back|left|right)'
                         r'(?:\s+(?:slope|side|wall))?)?', p)
        bare = re.sub(r'^(at |on |in )?(the )?|( slope| side| wall)$', '', p)
        if not m and bare in OUT:
            _err(src, n, f"say how many at the {bare} too, like 'dormers: 2 at the front, 2 at the back'"
                 if count else f"how many, and on which slope? Write it like '{example}'")
        if not m and re.fullmatch(r'\d+(\s+blocks?)?\s+(tall|high|wide)', p):
            _err(src, n, f"a dormer is 3 wide and its window as tall as the knee wall and one row more: "
                         f"leave out '{p}'")
        if not m:
            _err(src, n, f"'{p}' is extra: write it like '{example}'")
        place = m[2] or 'front'
        if place in count:
            _err(src, n, f"'{p}': the {place} is already given: say each slope once, like "
                         f"'dormers: 2 at the front, 1 at the back'")
        if not int(m[1]):
            _err(src, n, f"how many? Write it like '{example}'")
        count[place] = int(m[1])
    return Dormers(count, out)


def _starts(length, k):
    """Where each of k dormers starts along a wall `length` long, corner to
    corner: each in the middle of an equal share, a tie going to the wall's
    nearer end (so the dormers sit evenly about the middle)."""
    out = []
    for i in range(k):
        s = Fraction(2 * i + 1, 2 * k) * length - Fraction(DORMER_WIDE, 2)
        out.append(int(s) if s.denominator == 1 or 2 * i + 1 <= k else int(s) + 1)
    return out


def build_dormers(src, n, w, box, dormers, roof, glass, ch):
    """The dormers on each slope they are asked for, spread along its wall
    (see _starts), each built by _dormer."""
    if not box.upper:
        _err(src, n, "dormers light a half storey: add one on the box line, like "
                     "'box: 8 wide, 6 deep, 4 tall, 2 tall upstairs'")
    if not roof or roof.style != 'gable':
        _err(src, n, "dormers stand on a gable roof's slope: add one, like 'roof: gable, oak'"
             if not roof else f"dormers stand on a gable roof's slope so far, not a {roof.style} roof")
    b = box.storey_box(box.storeys - 1)
    for place, k in dormers.count.items():
        out = OUT[place]
        if (roof.ridge_along == 'x') == (out[0] != 0):
            _err(src, n, f"the {place} of this gable roof is a gable end: dormers go on the "
                         f"{' and '.join(('front', 'back') if roof.ridge_along == 'x' else ('left', 'right'))}")
        if ch and ch.wall == place:
            _err(src, n, f"the chimney stands against the {place} wall: put the dormers on another slope")
        along = (1, 0) if out[1] else (0, 1)            # along the wall, from its left or front corner
        x0, z0 = b.x1 if out[0] > 0 else b.x0, b.z1 if out[1] > 0 else b.z0
        length, room = (b.width, b.depth) if out[1] else (b.depth, b.width)
        starts = _starts(length, k)
        fit = (length + 1) // (DORMER_WIDE + 1)
        if k > fit:
            _err(src, n, f"the {place} slope has room for {fit} dormer{'s' * (fit != 1)} with wall between them")
        for a in starts:
            cols = [(x0 + along[0] * (a + i), z0 + along[1] * (a + i)) for i in range(DORMER_WIDE)]
            if not _dormer(w, box, cols, out, along, room, roof, glass, dormers.footprint, dormers.out):
                _err(src, n, f"the roof is too low for a dormer: it must climb above y = {box.top + 3}")
            dormers.cells.append((cols[1][0] + out[0] * dormers.out, box.storey_base(box.storeys - 1) + 1,
                                  cols[1][1] + out[1] * dormers.out))


def _dormer(w, box, cols, out, along, room, roof, glass, footprint, o=0):
    """One dormer on the wall facing `out`, its three columns `cols` (a
    cheek, the window, a cheek) along the wall: from one block in front of
    the wall back until the main roof over its middle is as high as its
    ridge, the main roof cleared and the dormer built in its place; at that
    last row, only where the main roof leaves room. False when the roof
    never gets that high before its middle (`room`: the box's depth across
    the ridge). `o`: the face stands that many blocks in front of the wall."""
    s, ytop = box.storeys - 1, box.top + 1              # its walls: one row above the knee wall
    full = {st: blk for blk, st in STAIRS_FOR.items()}.get(roof.block, roof.block)
    walls, slab = box.walls_of(s), roof.block.replace('_stairs', '_slab')

    def at(i, d):                                       # column i, d blocks in from the wall
        return cols[i][0] - out[0] * d, cols[i][1] - out[1] * d

    def high(x, z):                                     # the main roof's top in a column
        return max(y for y in range(box.top, box.top + 2 * room + 2) if w.get(x, y, z) or y == box.top)
    last = next((d for d in range(room // 2 + 1) if high(*at(1, d)) >= ytop + 2), None)
    if last is None:
        return False
    base = box.storey_base(s)
    for d in range(-1 - o, last + 1 - o):
        def put(x, y, z, name, **props):
            if d < last - o or not w.get(x, y, z):
                w.put(x, y, z, name, **props)
        for i in range(DORMER_WIDE):
            x, z = at(i, d)
            footprint.add((x, z))
            if d < last - o:                            # the main roof cleared (in front, its eave)
                w.clear(x, box.top + (d >= -o), z, x, high(x, z), z)
            for y in range(box.top + 1, ytop + 1) if d >= -o and i != 1 else ():   # a cheek
                put(x, y, z, walls)
            if o and d == -o:                           # standing out: the face closed down to the floor's row
                for y in range(base, box.top + 1):
                    put(x, y, z, walls)
            if i == 1:                                  # the gable over the window, the ridge behind
                put(x, ytop + 1, z, walls if d == -o else full)
                put(x, ytop + 2, z, slab)
            else:
                put(x, ytop + 1, z, roof.block, facing=FACING[along if i == 0 else (-along[0], -along[1])])
    x, z = at(1, -o)                                    # the window, from the knee wall up
    for y in range(base + 1, ytop + 1):
        _glaze(w, x, y, z, glass, 'x' if out[1] else 'z')
        for d in range(1 - o, 1):                       # the wall behind it opened into the room
            bx, bz = at(1, d)
            w.remove(bx, y, bz)
    return True
