"""The word `flight:`: a flight of stairs of its own, where the file says.

    flight: stone bricks, 0 from left, 7 from front, 8 to the right, railed with stone brick wall
    flight: stone bricks, 4 from left, 6 from front, upstairs, 5 to the front, 1 to the right,
            off to the back, solid under

A flight starts on a storey's floor (the ground storey's, or `upstairs`,
`on storey 3`) at a block counted as furniture is, from the inside faces of
that storey's left and front walls, and runs in legs (`8 to the right`,
`5 to the front`, `1 to the left`, `2 to the back`), a stair a block, each
a row higher than the last; each stair faces the next, and the last the way
off it (its leg's way, or `off to the back`, ...), onto the floor above.
The floor and walls over each stair are opened 3 rows for headroom.
`solid under` fills under each stair from the storey's floor with the
stairs' block (a flight that is a wall between rooms); `railed with stone
brick wall` sets that block on the floor above along each side of the
opening over the flight. With a flight, the house has no ladder: the
flights are the way up.

`ladder: outside, right, 4 from the front` is the other way up of its own:
a ladder up the top storey's outside face (`left`, `right`, `back`), that
far along it from its front (or left) corner, from the terrace it stands
on to the deck, the parapet opened at its head.
"""
import re
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from .reading import _block, _err, _phrases, _stair_block

EXAMPLE = 'flight: stone bricks, 0 from left, 7 from front, 8 to the right'
WAYS = {'right': (1, 0), 'left': (-1, 0), 'back': (0, 1), 'front': (0, -1)}
FACE = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}
HEADROOM = 3


@dataclass
class Flight:
    block: str                    # a stairs block
    left: int
    front: int
    storey: int = 0               # from 0
    legs: list = field(default_factory=list)   # [(dx, dz, how many)]
    off: tuple = ()               # the way off the last stair; () its leg's
    solid: bool = False
    rail: str = ''
    cells: list = field(default_factory=list)  # (x, y, z, facing) of each stair, set when built


def read_flight(src, n, value):
    """'stone bricks, 0 from left, 7 from front, 8 to the right' -> Flight."""
    block, left, front, storey, legs, off, solid, rail = None, None, None, 0, [], (), False, ''
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+) from (?:the )?(left|front)', p):
            if m[2] == 'left':
                left = int(m[1])
            else:
                front = int(m[1])
        elif p == 'upstairs':
            storey = 1
        elif m := re.fullmatch(r'on (?:the )?storey (\d+)', p):
            storey = int(m[1]) - 1
            if storey < 0:
                _err(src, n, f"'{p}': storeys are counted from 1, the ground storey")
        elif m := re.fullmatch(r'(?:then )?(\d+) (?:to(?:ward)? the |)(right|left|front|back)', p):
            legs.append((*WAYS[m[2]], int(m[1])))
        elif m := re.fullmatch(r'off (?:to(?:ward)? )?the (right|left|front|back)', p):
            off = WAYS[m[1]]
        elif p in ('solid under', 'solid underneath', 'filled under'):
            solid = True
        elif m := re.fullmatch(r'railed with (.+)', p):
            rail = _block(src, n, m[1])
        elif block is None:
            block = _stair_block(src, n, p)
        else:
            _err(src, n, f"'{p}': what is it? Write it like '{EXAMPLE}'")
    if left is None or front is None:
        _err(src, n, f"say where the flight starts, like '{EXAMPLE}'")
    if not legs:
        _err(src, n, f"say which way it climbs and how far, like '{EXAMPLE}'")
    if any(k < 1 for _, _, k in legs):
        _err(src, n, "a leg of no stairs is none: leave it out")
    return Flight(block, left, front, storey, legs, off, solid, rail)


def lay_out_flight(box, f, room):
    """The flight's stairs as (x, y, z, facing), from its storey's floor in
    `room` (the storey's room: (x0, x1, z0, z1)), each facing the next."""
    dirs = [(dx, dz) for dx, dz, k in f.legs for _ in range(k)]   # each stair's leg's way
    cells = [(room[0] + f.left, room[2] + f.front)]
    for dx, dz in dirs[1:]:                             # each a block on from the last, its leg's way
        cells.append((cells[-1][0] + dx, cells[-1][1] + dz))
    nxt = dirs[1:] + [f.off or dirs[-1]]                # each faces the next, the last the way off it
    y0 = box.storey_base(f.storey)
    return [(cx, y0 + i, cz, FACE[d]) for i, ((cx, cz), d) in enumerate(zip(cells, nxt))]


def build_flight(w, box, f, room, fail, room_above=(0, -1, 0, -1)):
    """Open the headroom over each stair, lay the stairs, fill under them
    (`solid under`) and rail the opening on the floor above (in
    `room_above`, the room over it: (x0, x1, z0, z1))."""
    if f.storey >= box.storeys - 1 and not box.lid:
        fail('flight', f"a flight on storey {f.storey + 1} climbs to the storey above, and the house has "
                       f"{box.storeys}")
    f.cells = lay_out_flight(box, f, room)
    opened = []
    for x, y, z, _ in f.cells:
        for dy in range(1, HEADROOM + 1):
            if w.get(x, y + dy, z) is not None:
                opened.append((x, y + dy, z))
            w.remove(x, y + dy, z)
    full = {s: b for b, s in STAIRS_FOR.items()}.get(f.block, f.block)
    y0 = box.storey_base(f.storey)
    for x, y, z, face in f.cells:
        w.put(x, y, z, f.block, facing=face, half='bottom')
        if f.solid:
            for yy in range(y0, y):
                w.put(x, yy, z, full)
    if f.rail:
        floor = box.storey_base(f.storey + 1) - 1   # the floor above's top row
        holes = {(x, z) for x, y, z in opened if y == floor}
        steps = {(x, z) for x, _, z, _ in f.cells}
        along = {(x, z): (abs(FACE_INV[face][0]), abs(FACE_INV[face][1])) for x, _, z, face in f.cells}
        for (x, z) in sorted(holes):
            ax, az = along.get((x, z), (1, 0))
            for dx, dz in ((az, ax), (-az, -ax)):          # either side, across the flight's way
                cx, cz = x + dx, z + dz
                if (cx, cz) in holes or (cx, cz) in steps:
                    continue
                up = room_above
                if up[0] <= cx <= up[1] and up[2] <= cz <= up[3] and w.get(cx, floor, cz) is not None and \
                        w.get(cx, floor + 1, cz) is None:
                    w.put(cx, floor + 1, cz, f.rail)
    return f.cells


FACE_INV = {v: k for k, v in FACE.items()}


@dataclass
class OutsideLadder:
    wall: str                     # 'left', 'right' or 'back'
    at: int                       # blocks along it from its front (a back wall's: left) corner


def build_outside_ladder(w, box, lad, roof_rows):
    """A ladder up the top storey's outside face, from its floor to the deck,
    its parapet's blocks over the ladder taken out (`roof_rows` of them)."""
    k = box.storeys - 1
    b, y0 = box.storey_box(k), box.storey_base(k)
    if lad.wall in ('left', 'right'):
        face = b.x0 if lad.wall == 'left' else b.x1
        x, z, side = face + (-1 if lad.wall == 'left' else 1), b.z0 + lad.at, '+x' if lad.wall == 'left' else '-x'
        head = (face, b.z0 + lad.at)
    else:
        x, z, side = b.x0 + lad.at, b.z1 + 1, '-z'
        head = (b.x0 + lad.at, b.z1)
    for y in range(y0, box.top + 1):
        w.put(x, y, z, 'ladder', wall=side)
    for y in range(box.top + 1, box.top + 1 + roof_rows):
        w.remove(head[0], y, head[1])
