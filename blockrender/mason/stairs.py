"""The word `stairs:` (or `staircase:`), and the ladder it replaces.

With more than one storey, a ladder against the back wall, in the inside
back-left corner, climbs through a hole in each floor above. `stairs: oak`
puts a straight flight of oak stairs there instead: one stair per block of
storey height, then one block of floor to step off onto, along the inside
of the back wall when it is long enough, else along the left wall.
`turning` bends the flight round an inside corner, with a one-block
landing in the corner, so a tall storey fits on short walls. A flight is
never in front of a door, a hearth or the cellar's ladder. The floor above
is open over it.
"""
import re
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from .plan import ladder_spot
from .reading import FACING, MasonError, _err, _flag, _no_stray_not, _phrases, _spot, _stair_block

LADDER_BLOCK = 'ladder'       # the way up between storeys, when there are no stairs
TURNING = ('turning', 'l-shaped', 'with a landing')   # the mark, and its other names
CORNERS = ('back left', 'back right', 'front left', 'front right')   # the order a turning flight tries them


@dataclass
class Stairs:
    """A flight up to each floor above, in place of the ladder: straight
    along one inside wall, or turning at a landing in an inside corner."""
    block: str | None     # a stairs block; None until the theme gives it
    turning: bool = False # round an inside corner, with a landing there
    way: str = ''         # where it runs, set when built: 'along the back wall', 'turning in the back left corner'
    cells: list = field(default_factory=list)   # (x, y, z) of each stair (and landing), set when built

    along = property(lambda self: self.way.split()[2] if self.way.startswith('along') else '')   # 'back', 'left'


def read_stairs(src, n, value):
    """'oak' (or 'oak stairs', 'stone bricks'; nothing: the theme's), and
    'turning' -> Stairs."""
    turning, value = _flag(src, n, value, TURNING)
    _no_stray_not(src, n, value, ['turning'])
    for p in _phrases(value):
        if _spot(re.sub(r'^(in|at|along|up) ', '', p)) or re.match(r'(in|at|along|up) the ', p):
            _err(src, n, f"Mason picks where the stairs go, keeping them clear of the doors: leave out '{p}'")
        if re.fullmatch(r'(spiral|winding|curved|round|circular)( stairs| staircase)?', p):
            _err(src, n, f"Mason's stairs are straight, or turn once at a landing: write it like "
                         f"'stairs: oak, turning'")
    return Stairs(value and _stair_block(src, n, value) or None, bool(turning))


def check_stairs(box, stairs, fail):
    """Stairs need a storey to go up to."""
    if stairs and box.storeys < 2:
        fail('stairs', "stairs go up to a second storey: add 'storeys: 2'")


def build_way_up(src, n, w, box, stairs, inside, roof_room=False):
    """The way up between storeys: a ladder against the back wall, in the
    inside back-left corner, through a hole in each floor above (storeys
    set back: the upper storey's corner, a pier of wall behind the ladder
    where the wall isn't there below); or, with
    `stairs`, a flight (see _flight), the floor above open over every
    stair but the lowest. With a floor under the roof and room over it
    (`roof_room`), the ladder climbs through that floor too. Returns the
    ladder's blocks."""
    run, cells = _flight(src, n, box, stairs, inside) if stairs else None, []
    landing = {s: b for b, s in STAIRS_FOR.items()}.get(stairs.block, stairs.block) if stairs else ''
    for i in range(1, box.storeys):
        y, below = box.storey_base(i) - 1, box.storey_base(i - 1)
        if not stairs:                              # set back: in the upper tier's corner, on a pier below it
            b = box.storey_box(i) if box.setback else box
            lx, lz = ladder_spot(b)                     # the wall it hangs on
            for yy in range(below, y + 1):
                if not w.get(lx, yy, lz):
                    w.put(lx, yy, lz, box.walls_of(i - 1))
                w.put(lx, yy, lz - 1, LADDER_BLOCK, wall='+z')
                cells.append((lx, yy, lz - 1))
            continue
        for k, (x, z, way) in enumerate(run[:_rise(box)]):   # the last cell is the floor above
            if way:
                w.put(x, below + k, z, stairs.block, facing=FACING[way])
            else:                                   # the landing: a full block
                w.put(x, below + k, z, landing)
            stairs.cells.append((x, below + k, z))
            for yy in range(y - box.thick + 1, y + 1):   # the floor open over it, a storey's height up
                if 0 < yy - (below + k) < box.height:
                    w.remove(x, yy, z)
    if box.lid and not stairs and roof_room:        # up through the floor under the roof, too
        b, y = box.storey_box(box.storeys - 1), box.top
        lx, lz = ladder_spot(b)
        for yy in range(box.storey_base(box.storeys - 1), y + 1):
            w.put(lx, yy, lz - 1, LADDER_BLOCK, wall='+z')
            cells.append((lx, yy, lz - 1))
    return cells


def _rise(box):
    """Stairs in a flight: one per block from a floor to the top row of the
    floor above, less the one stepped off onto."""
    return box.height + box.thick - 1


def _runs(box, stairs):
    """Every place a flight could go, in the order Mason tries them ->
    [(where, [(x, z, the way it climbs, or None for the landing)])], bottom
    first. A cell outside the room makes a run that doesn't fit: []."""
    h, xi, zi = _rise(box), (box.x0 + 1, box.x1 - 1), (box.z0 + 1, box.z1 - 1)

    def run(start, moves, landing=None):            # a cell, then one per move: the last is the floor above
        out = [start]
        for dx, dz in moves:
            out.append((out[-1][0] + dx, out[-1][1] + dz))
        if not all(xi[0] <= x <= xi[1] and zi[0] <= z <= zi[1] for x, z in out):
            return []
        return [(x, z, None if k in (landing, h) else moves[k]) for k, (x, z) in enumerate(out)]
    if not stairs.turning:
        return [('along the back wall', run((xi[0], zi[1]), [(1, 0)] * h)),
                ('along the left wall', run((xi[0], zi[0]), [(0, 1)] * h))]
    up = h // 2                                     # stairs up to the landing; the rest after it
    out = []
    for corner in CORNERS:
        for first in ('side', 'end'):                # up the side wall first, or along the back or front
            tx, tz = (1 if 'right' in corner else -1), (1 if 'back' in corner else -1)
            cx, cz = xi[tx > 0], zi[tz > 0]
            a, b = ((0, tz), (-tx, 0)) if first == 'side' else ((tx, 0), (0, -tz))   # towards the corner, then away
            out.append((f'turning in the {corner} corner',
                        run((cx - a[0] * up, cz - a[1] * up), [a] * up + [b] * (h - up), up)))
    return out


def _flight(src, n, box, stairs, inside):
    """Where the flight goes: the first of _runs that fits in the room and
    keeps clear of the block just inside each door, a hearth and the cellar's
    ladder (`inside`: [(what, (x, z))]). Returns its cells (x, z, way),
    bottom first."""
    runs = [(where, cells) for where, cells in _runs(box, stairs) if cells]

    def blocks(cells, what, cell):                  # the top cell is the floor above: clear of the cellar
        return cell in [(x, z) for x, z, _ in (cells[:-1] if what == 'cellar ladder' else cells)]
    for where, cells in runs:
        if not any(blocks(cells, what, cell) for what, cell in inside):
            stairs.way = where
            return cells
    h, up = _rise(box), _rise(box) // 2
    storey = f'a storey {box.height} tall' + (f' on floors {box.thick} thick' if box.thick > 1 else '')
    turn = '' if stairs.turning or not _flight_fits(box, inside) else \
        "; add 'turning' to bend them round a corner, like 'stairs: oak, turning'"
    for what, cell in inside:
        if any(blocks(cells, what, cell) for _, cells in runs):
            _err(src, n, f'the stairs would block the {what} in every corner they fit' if stairs.turning else
                 f'the stairs would block the {what}, and no other inside wall is long enough for them: '
                 f'{storey} needs {h + 1} blocks along one' + turn)
    if stairs.turning:
        _err(src, n, f'there is no room for turning stairs: {storey} needs {up + 1} blocks along one '
                     f'inside wall and {h - up + 1} along the next, the corner in both')
    _err(src, n, f'there is no room for stairs: {storey} needs {h + 1} blocks '
                 f'along an inside wall, and the longest is {max(box.width, box.depth) - 2}' + turn)


def _flight_fits(box, inside):
    """Whether a turning flight would go where a straight one won't."""
    try:
        _flight('', 0, box, Stairs('oak_stairs', True), inside)
    except MasonError:
        return False
    return True
