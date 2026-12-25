"""The word `trim:`: lintels and sills round the openings.

`trim: deepslate bricks` puts a block of deepslate bricks over every door,
window and hearth (a lintel) and under every window (a sill), on every
storey and every wall, the wing's too. It only replaces wall: the walls'
block, the foot or the walls upstairs, never a corner post, a beam or the
roof. It needs a door, windows or a hearth to trim.
"""
from dataclasses import dataclass

from .reading import _block


@dataclass
class Trim:
    block: str | None     # None until the theme gives it


def read_trim(src, n, value):
    """'deepslate bricks' -> Trim('deepslate_bricks'); nothing: the theme's."""
    return Trim(_block(src, n, value))


def build_trim(w, box, trim, doors, fire, windows, fail):
    """A lintel over each opening (`doors` and `fire`: (x, y, z) of each
    door's lower half and the hearth's fire) and window, a sill under each
    window: wall only. Returns where they are."""
    holes = windows.cells if windows else []
    trimmed = [(x, y + 2, z) for x, y, z in doors] + [(x, y + 1, z) for x, y, z in fire] + \
              [(x, y + windows.of(y > box.base + 1, 'tall'), z) for x, y, z in holes] + \
              [(x, y - 1, z) for x, y, z in holes]
    if not trimmed:
        fail('trim', "there is nothing to trim: add a 'door:' or 'windows:' line")
    trimmed = [p for p in trimmed if w.get(*p) and w.get(*p).name in (box.walls, box.foot, box.upstairs)]
    for p in trimmed:
        w.put(*p, trim.block)
    return trimmed
