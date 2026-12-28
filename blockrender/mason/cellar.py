"""The word `cellar:`: a room dug under the ground floor.

`cellar: 3 tall` digs a storey with 3 blocks of headroom under the box's
ground floor, which becomes its ceiling. Its walls are the walls' block,
its floor the floor's block, and a ladder in the inside back-right corner
climbs up through the ground floor. `under the whole site` digs it under
the whole plot instead, its walls on the site's edge, the ground its
ceiling round the house. A block on the line is its walls' and floor's
(`cellar: 4 tall, deepslate bricks`). `stairs down` goes down by a
straight flight in place of the ladder, along the inside of the back wall,
climbing toward the right to step off onto the ground floor in the back
right corner, the floor open over it (`stairs down of stone bricks`, or
`stone brick stairs down`, for their block; the cellar's walls' block, else
the floor's, by default). A box can be sunk or have a cellar, not both.
"""
import re
from dataclasses import dataclass

from ..palette import STAIRS_FOR

from .reading import _block, _err, _number, _parts, _stair_block
from .stairs import LADDER_BLOCK

WHOLE = r'(?:under |below )?(?:the )?(?:whole |entire )?(?:site|plot)'   # 'under the whole site'


@dataclass
class Cellar:
    """A storey dug under the ground floor."""
    height: int           # rows of headroom under the ground floor
    whole: bool = False   # under the whole site, not the box alone
    block: str = ''       # its walls' and floor's block; '' means the house's walls' and floor's
    stairs: str = ''      # 'stairs down': the flight's stairs block ('' a ladder); 'yes' the walls' or floor's


def read_cellar(src, n, value):
    """'3 tall' -> Cellar(3); 'under the whole site' and its block (walls and floor:
    'deepslate bricks', 'of deepslate bricks') may come with it."""
    example = 'cellar: 4 tall, under the whole site, deepslate bricks'
    parts = re.split(r',|\band\b', value)
    stairs = ''
    for p in list(parts):
        m = re.fullmatch(r'\s*(?:(.+?) )?stairs? down(?: of (.+))?\s*', p)
        if m:
            words = m[2] or (m[1] or '').removesuffix(' stairs')
            stairs = _stair_block(src, n, words) if words else 'yes'
            parts.remove(p)
    whole = [p for p in parts if re.fullmatch(WHOLE, p.strip())]
    if not whole and re.search(r'\b(site|plot|whole)\b', value):
        _err(src, n, f"for a cellar under the whole plot, write it like '{example}'")
    rest = ', '.join(p for p in parts if p not in whole)
    height, block = _parts(src, n, rest, _number(r'(\d+)(\s+blocks?)?(\s+tall)?'), example)
    if not height:
        _err(src, n, f"cellar should be how many blocks tall, like 'cellar: 3 tall' or '{example}', not '{value}'")
    return Cellar(height, bool(whole), _block(src, n, block and block.removeprefix('of '), ''), stairs)


def lay_out_cellar(box, cellar, sunk, line, fail):
    """Set the cellar's headroom; not with a sunk box."""
    if cellar:
        box.cellar, box.cellar_whole = cellar.height, cellar.whole
        box.cellar_walls, box.cellar_floor_block = cellar.block or box.walls, cellar.block or box.floor
        box.cellar_stairs = cellar.stairs
    if box.cellar and sunk:
        fail('cellar', f"a box can be sunk or have a cellar, not both (sunk is on line {line['sunk']})")


def build_cellar(w, box, site, fail=None):
    """The cellar's floor, the walls' block round it below the ground (a
    plinth keeps its own block above), and the way down. Under the whole
    site, the floor and walls go out to the site's edge, the ground left
    over it as its ceiling round the house. Returns the way down's blocks
    (the ladder's, or the flight's stairs)."""
    y0, y1, walls, floor = box.cellar_floor, box.base - 2, box.cellar_walls, box.cellar_floor_block
    if box.cellar_whole:
        x0, z0, x1, z1 = 0, 0, site.width - 1, site.depth - 1
        w.fill(x0, y0, z0, x1, y0, z1, floor)
        w.hollow(x0, y0 + 1, z0, x1, -2, z1, walls)
        w.clear(x0 + 1, y0 + 1, z0 + 1, x1 - 1, -2, z1 - 1)
    else:
        w.fill(box.x0, y0, box.z0, box.x1, y0, box.z1, floor)
        w.hollow(box.x0, y0 + 1, box.z0, box.x1, min(y1, -1), box.z1, walls)
    w.clear(box.x0 + 1, y0 + 1, box.z0 + 1, box.x1 - 1, y1, box.z1 - 1)
    if getattr(box, 'cellar_stairs', ''):
        return stairs_down(w, box, fail)
    x, z = box.x1 - 1, box.z1 - 1
    for y in range(y0 + 1, box.base):
        w.put(x, y, z, LADDER_BLOCK, wall='+z')
    return [(x, y, z) for y in range(y0 + 1, box.base)]


def stairs_down(w, box, fail):
    """The flight from the cellar's floor up to the ground floor, along the
    inside of the back wall, climbing toward the right: one stair a row, its
    top stair in the ground floor's row, then the floor in the back right
    corner to step off onto; the floor open over it. -> the stairs' cells."""
    rise = box.base - (box.cellar_floor + 1)          # rows from the cellar's floor to the ground floor's
    z, xr = box.z1 - 1, box.x1 - 1                    # the back row inside; the step-off block
    x0 = xr - rise
    if x0 < box.x0 + 1:
        (fail or _raise)('cellar', f"the stairs down climb {rise} rows, a block along for each, and step off: the "
                                   f"room is {box.width - 2} wide inside, {rise + 1} is needed; make the box wider "
                                   f"or the cellar lower")
    block = box.cellar_stairs if box.cellar_stairs != 'yes' else STAIRS_FOR.get(
        box.cellar_walls, STAIRS_FOR.get(box.cellar_floor_block, 'stone_brick_stairs'))
    cells = []
    for i in range(rise):
        x, y = x0 + i, box.cellar_floor + 1 + i
        for yy in range(y + 1, box.base):             # open over the stair: the floor's rows above it
            w.remove(x, yy, z)
        w.put(x, y, z, block, facing='+x')
        cells.append((x, y, z))
    return cells


def _raise(word, msg):
    from .reading import MasonError
    raise MasonError(f'{word}: {msg}')
