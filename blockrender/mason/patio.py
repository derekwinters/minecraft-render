"""The word `patio:` (or `deck:`): a deck across the front of the box.

`patio: front, 3 deep, oak` lays a deck as wide as the box, level with its
floor, 3 blocks out from the front wall (3 deep if left out; the block
from the theme). On a raised box it stands on the plinth's block; on a sunk box it is
dug out; the front steps go down (or up) from its edge. `roofed` adds a
lean-to roof over it of the deck's wood, its front edge on a fence post
at each outer corner.
"""
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from .geometry import _fence, _lean_to, _posts
from .reading import _block, _err, _flag, _no_stray_not, _front, _number

PATIO_DEPTH = 3               # a patio's depth (and a balcony's on posts) when the file gives none


@dataclass
class Patio:
    """A deck across the whole front of the box, level with its floor."""
    depth: int            # blocks out from the front wall
    block: str | None     # None until the theme gives it
    roofed: bool = False  # a lean-to roof over it, on two posts
    z0: int = 0           # its front edge, set when built
    roof_y: tuple = ()    # (low, high): y of its roof's front and back rows, set when built
    posts: list = field(default_factory=list)   # (x, z) of each post, set when built


# ------------------------------------------------------------------ reading
def read_patio(src, n, value):
    """'front, 3 deep, oak, roofed' (any order; each part may be left out) -> a Patio."""
    roofed, value = _flag(src, n, value, ('roofed', 'covered', 'with a roof'))
    _no_stray_not(src, n, value, ['roofed'])
    depth, block = _front(src, n, value, 'patio: front, 3 deep, oak',
                          _number(r'(\d+)(\s+blocks?)?(\s+deep)?'))
    return Patio(depth or PATIO_DEPTH, _block(src, n, block), bool(roofed))


# ------------------------------------------------------------------ building
def build_deck(w, box, patio, plinth, sunk, front):
    """The deck, from the front wall out to `front`, level with the floor:
    dug out on a sunk box, solid underneath on a raised one."""
    patio.z0, y = front, box.base - 1
    if sunk:                                        # dug out
        w.clear(box.x0, box.base, front, box.x1, -1, box.z0 - 1)
    if plinth and plinth.height > 1:                # solid under the deck
        w.fill(box.x0, 0, front, box.x1, y - 1, box.z0 - 1, plinth.block)
    w.fill(box.x0, y, front, box.x1, y, box.z0 - 1, patio.block)


def build_patio_roof(src, n, w, box, patio):
    """A lean-to roof over the whole patio, of the patio's wood: rows of
    stairs and slabs in turn, climbing one block for every two towards the
    house, the top row against the front wall at the eaves (one storey) or
    just under the upper windows. Its front edge stands on a fence post at
    each outer corner, from the deck up."""
    high = box.top if box.storeys == 1 else box.storey_base(1)
    low = high - patio.depth // 2
    if low - box.base < 2:
        _err(src, n, f'the roof over the patio would be {low - box.base} block(s) above the deck at '
                     f'its edge; it needs 2: make the patio less deep')
    rows = [[(x, patio.z0 + k) for x in range(box.x0, box.x1 + 1)] for k in range(patio.depth)]
    _lean_to(w, rows, high, STAIRS_FOR.get(patio.block, 'oak_stairs'), '+z')
    patio.roof_y = (low, high)
    patio.posts = _posts(w, box, patio.z0, box.base, low - 1, _fence(patio.block))
