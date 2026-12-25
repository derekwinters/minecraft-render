"""The word `cellar:`: a room dug under the ground floor.

`cellar: 3 tall` digs a storey with 3 blocks of headroom under the box's
ground floor, which becomes its ceiling. Its walls are the walls' block,
its floor the floor's block, and a ladder in the inside back-right corner
climbs up through the ground floor. A box can be sunk or have a cellar,
not both.
"""
from .reading import _count
from .stairs import LADDER_BLOCK

read_cellar = _count('cellar', 'block', '3 tall', r'(\s+tall)?')   # '3 tall' -> 3


def lay_out_cellar(box, cellar, sunk, line, fail):
    """Set the cellar's headroom; not with a sunk box."""
    box.cellar = cellar
    if box.cellar and sunk:
        fail('cellar', f"a box can be sunk or have a cellar, not both (sunk is on line {line['sunk']})")


def build_cellar(w, box):
    """The cellar's floor, the walls' block round it below the ground (a
    plinth keeps its own block above), and the ladder. Returns the ladder's
    blocks."""
    y0, y1 = box.cellar_floor, box.base - 2
    w.fill(box.x0, y0, box.z0, box.x1, y0, box.z1, box.floor)
    w.hollow(box.x0, y0 + 1, box.z0, box.x1, min(y1, -1), box.z1, box.walls)
    w.clear(box.x0 + 1, y0 + 1, box.z0 + 1, box.x1 - 1, y1, box.z1 - 1)
    x, z = box.x1 - 1, box.z1 - 1
    for y in range(y0 + 1, box.base):
        w.put(x, y, z, LADDER_BLOCK, wall='+z')
    return [(x, y, z) for y in range(y0 + 1, box.base)]
