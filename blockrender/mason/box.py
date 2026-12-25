"""The words `box:` and `storeys:`: the building itself.

`box: 7 wide, 5 deep, 4 tall` is a hollow box of walls 7 blocks across,
5 back and 4 high above its floor, standing on the ground (its floor level
with the grass). `storeys: 2` stacks a second storey of the same height on
top, with a one-block floor between them. The box is the only line a file
must have; everything else is added to it.
"""
import dataclasses
from dataclasses import dataclass

from .geometry import _storey
from .reading import _count, _err, _sizes


@dataclass
class Box:
    width: int            # along x
    depth: int            # along z
    height: int           # wall height of one storey in blocks, above its floor
    walls: str = ''       # block names, filled in from 'walls:', 'floor:' and 'corners:'
    upstairs: str = ''    # the walls' block above the ground storey; '' means the walls'
    foot: str = ''        # the ground storey's bottom row of wall; '' means the walls'
    floor: str = ''
    upper_floor: str = '' # the floors between storeys
    corners: str = ''     # corner posts; '' means the walls' block
    x0: int = 0           # front-left corner, set once the site is known
    z0: int = 0
    base: int = 0         # y of the lowest wall layer (the floor is at base - 1)
    storeys: int = 1      # storeys stacked, each `height` tall, with a floor between
    jetty: int = 0        # blocks the storeys above the ground one stick out at the front
    jetty_sides: bool = False   # and at both sides
    cellar: int = 0       # rows of headroom in a cellar under the ground floor; 0 means none
    weathered: bool = False   # cracked and mossy blocks mixed into the walls

    def storey_base(self, i):
        """y of the lowest wall layer of storey i (0 is the ground storey)."""
        return self.base + i * (self.height + 1)

    def storey_box(self, i):
        """Storey i's walls as a box of their own: above the ground storey,
        as much bigger as the jetty sticks out."""
        j = self.jetty if i else 0
        s = j if self.jetty_sides else 0
        return dataclasses.replace(self, x0=self.x0 - s, width=self.width + 2 * s, z0=self.z0 - j,
                                   depth=self.depth + j)

    def walls_of(self, i):
        """The block of storey i's walls."""
        return self.upstairs if i and self.upstairs else self.walls

    top = property(lambda self: self.storey_base(self.storeys) - 2)    # y of the highest wall layer
    cellar_floor = property(lambda self: self.base - 2 - self.cellar)   # y of the cellar's floor
    x1 = property(lambda self: self.x0 + self.width - 1)               # the back-right corner
    z1 = property(lambda self: self.z0 + self.depth - 1)


# ------------------------------------------------------------------ reading
def read_box(src, n, value):
    """'7 wide, 5 deep, 4 tall' -> a Box."""
    size, _ = _sizes(src, n, value, 'box: 7 wide, 5 deep, 4 tall')
    return Box(size['wide'], size['deep'], size['tall'])


def read_storeys(src, n, value):
    """'2' -> 2. A cellar is not counted here: it has a line of its own."""
    if 'cellar' in value or 'basement' in value:
        _err(src, n, "the cellar goes on a line of its own, like 'cellar: 3 tall'")
    return _count('storeys', 'storey', 2)(src, n, value)


# ------------------------------------------------------------------ building
def build_shell(w, box, plinth):
    """A box's plinth (if raised), floor, and each storey's hollow walls and
    corner posts (see geometry._storey)."""
    if plinth:                                          # solid under the footprint
        w.fill(box.x0, 0, box.z0, box.x1, box.base - 1, box.z1, plinth.block)
    p = bool(plinth)                                    # the plinth's block under the walls
    w.fill(box.x0 + p, box.base - 1, box.z0 + p, box.x1 - p, box.base - 1, box.z1 - p, box.floor)
    for i in range(box.storeys):
        _storey(w, box, i)
