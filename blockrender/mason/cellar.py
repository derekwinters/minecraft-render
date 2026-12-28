"""The word `cellar:`: a room dug under the ground floor.

`cellar: 3 tall` digs a storey with 3 blocks of headroom under the box's
ground floor, which becomes its ceiling. Its walls are the walls' block,
its floor the floor's block, and a ladder in the inside back-right corner
climbs up through the ground floor. `under the whole site` digs it under
the whole plot instead, its walls on the site's edge, the ground its
ceiling round the house. A block on the line is its walls' and floor's
(`cellar: 4 tall, deepslate bricks`). A box can be sunk or have a cellar, not both.
"""
import re
from dataclasses import dataclass

from .reading import _block, _err, _number, _parts
from .stairs import LADDER_BLOCK

WHOLE = r'(?:under |below )?(?:the )?(?:whole |entire )?(?:site|plot)'   # 'under the whole site'


@dataclass
class Cellar:
    """A storey dug under the ground floor."""
    height: int           # rows of headroom under the ground floor
    whole: bool = False   # under the whole site, not the box alone
    block: str = ''       # its walls' and floor's block; '' means the house's walls' and floor's


def read_cellar(src, n, value):
    """'3 tall' -> Cellar(3); 'under the whole site' and its block (walls and floor:
    'deepslate bricks', 'of deepslate bricks') may come with it."""
    example = 'cellar: 4 tall, under the whole site, deepslate bricks'
    parts = re.split(r',|\band\b', value)
    whole = [p for p in parts if re.fullmatch(WHOLE, p.strip())]
    if not whole and re.search(r'\b(site|plot|whole)\b', value):
        _err(src, n, f"for a cellar under the whole plot, write it like '{example}'")
    rest = ', '.join(p for p in parts if p not in whole)
    height, block = _parts(src, n, rest, _number(r'(\d+)(\s+blocks?)?(\s+tall)?'), example)
    if not height:
        _err(src, n, f"cellar should be how many blocks tall, like 'cellar: 3 tall' or '{example}', not '{value}'")
    return Cellar(height, bool(whole), _block(src, n, block and block.removeprefix('of '), ''))


def lay_out_cellar(box, cellar, sunk, line, fail):
    """Set the cellar's headroom; not with a sunk box."""
    if cellar:
        box.cellar, box.cellar_whole = cellar.height, cellar.whole
        box.cellar_walls, box.cellar_floor_block = cellar.block or box.walls, cellar.block or box.floor
    if box.cellar and sunk:
        fail('cellar', f"a box can be sunk or have a cellar, not both (sunk is on line {line['sunk']})")


def build_cellar(w, box, site):
    """The cellar's floor, the walls' block round it below the ground (a
    plinth keeps its own block above), and the ladder. Under the whole
    site, the floor and walls go out to the site's edge, the ground left
    over it as its ceiling round the house. Returns the ladder's blocks."""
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
    x, z = box.x1 - 1, box.z1 - 1
    for y in range(y0 + 1, box.base):
        w.put(x, y, z, LADDER_BLOCK, wall='+z')
    return [(x, y, z) for y in range(y0 + 1, box.base)]
