"""The word `stairs:` (or `staircase:`), and the ladder it replaces.

With more than one storey, a ladder against the back wall, in the inside
back-left corner, climbs through a hole in each floor above. `stairs: oak`
puts a straight flight of oak stairs there instead: one stair per block of
storey height, then one block of floor to step off onto, along the inside
of the back wall when it is long enough, else along the left wall; never
in front of a door or a hearth. The floor above is open over the flight.
"""
from dataclasses import dataclass, field

from .reading import _err, _stair_block

LADDER_BLOCK = 'ladder'       # the way up between storeys, when there are no stairs


@dataclass
class Stairs:
    """A straight flight up to each floor above, in place of the ladder."""
    block: str | None     # a stairs block; None until the theme gives it
    along: str = ''       # the inside wall it climbs along: 'back' or 'left', set when built
    cells: list = field(default_factory=list)   # (x, y, z) of each stair, set when built


def read_stairs(src, n, value):
    """'oak' (or 'oak stairs', 'stone bricks'; nothing: the theme's) -> Stairs."""
    return Stairs(value and _stair_block(src, n, value) or None)


def check_stairs(box, stairs, fail):
    """Stairs need a storey to go up to."""
    if stairs and box.storeys < 2:
        fail('stairs', "stairs go up to a second storey: add 'storeys: 2'")


def build_way_up(src, n, w, box, stairs, inside):
    """The way up between storeys: a ladder against the back wall, in the
    inside back-left corner, through a hole in each floor above; or, with
    `stairs`, a straight flight (see _flight), the floor above open over
    every stair but the lowest. Returns the ladder's blocks."""
    run, cells = _flight(src, n, box, stairs, inside) if stairs else None, []
    for i in range(1, box.storeys):
        y, below = box.storey_base(i) - 1, box.storey_base(i - 1)
        if not stairs:
            for yy in range(below, y + 1):
                w.put(box.x0 + 1, yy, box.z1 - 1, LADDER_BLOCK, wall='+z')
                cells.append((box.x0 + 1, yy, box.z1 - 1))
            continue
        for k, (x, z) in enumerate(run[:box.height]):   # the last cell is the floor above
            w.put(x, below + k, z, stairs.block, facing='+x' if stairs.along == 'back' else '+z')
            stairs.cells.append((x, below + k, z))
            if k:
                w.remove(x, y, z)
    return cells


def _flight(src, n, box, stairs, inside):
    """Where a straight flight goes: one stair per block of storey height,
    climbing one block per block along, then one block of floor to step
    off onto. Along the inside of the back wall from the left when it is
    long enough, else along the left wall from the front; never over the
    block just inside a door (`inside`: [(place, (x, z))]). Returns the
    cells (x, z), bottom first."""
    need = box.height + 1
    runs = {'back': [(box.x0 + 1 + k, box.z1 - 1) for k in range(need)] if box.width - 2 >= need else [],
            'left': [(box.x0 + 1, box.z0 + 1 + k) for k in range(need)] if box.depth - 2 >= need else []}
    for along, run in runs.items():
        if run and not any(cell in run for _, cell in inside):
            stairs.along = along
            return run
    for place, cell in inside:
        if any(cell in run for run in runs.values()):
            _err(src, n, f'the stairs would block the {place}, and no other inside wall is long '
                         f'enough for them: a storey {box.height} tall needs {need} blocks along one')
    _err(src, n, f'there is no room for stairs: a storey {box.height} tall needs {need} blocks '
                 f'along an inside wall, and the longest is {max(box.width, box.depth) - 2}')
