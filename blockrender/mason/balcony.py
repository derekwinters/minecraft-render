"""The word `balcony:`: the upper storey's floor carried out at the front.

`balcony: front, oak` carries the floor between the ground and upper
storeys out over the whole patio, with a fence round its front and sides
and a door onto it from the upper storey, above the front door. It needs
two storeys, and a patio under it or `on posts` (then it is a patio's
default depth, with a post under each outer corner). The fence is the
block's wood (oak if the block is not a wood).
"""
from dataclasses import dataclass, field

from .geometry import _fence, _posts
from .patio import PATIO_DEPTH
from .reading import _block, _err, _flag, _no_stray_not, _front


@dataclass
class Balcony:
    """The upper storey's floor carried out over the patio (or, on posts,
    over the ground), with a fence round its edge and a door onto it."""
    block: str | None     # None until the theme gives it
    on_posts: bool = False   # a post under each outer corner
    fence: str = ''       # set when built
    door: tuple = ()      # (x, y, z) of its door's lower half, set when built
    z0: int = 0           # its front edge, set when built
    posts: list = field(default_factory=list)   # (x, z) of each post, set when built


def read_balcony(src, n, value):
    """'front, oak, on posts' (any order; each may be left out) -> a Balcony."""
    on_posts, value = _flag(src, n, value, ('on posts', 'posts'))
    _no_stray_not(src, n, value, ['on posts'])
    _, block = _front(src, n, value, 'balcony: front, oak')
    return Balcony(_block(src, n, block), bool(on_posts))


def build_balcony(src, n, w, box, balcony, patio, door, shift=0):
    # `door`: the door block onto it, the front door's; `shift`: how far the front door is from the middle
    """The floor between the ground and upper storeys, carried out over the
    whole patio (or as far as a patio's default depth, on posts); a fence
    along its front and sides; a door from the upper storey above the
    front door."""
    if box.storeys < 2:
        _err(src, n, "a balcony is on the upper storey: add 'storeys: 2'")
    if box.height_of(1) < 2:
        _err(src, n, "the door onto the balcony is 2 high: make the half storey at least '2 tall upstairs'")
    if not patio and not balcony.on_posts:
        _err(src, n, "a balcony stands over the patio or on posts: add 'patio: front' "
                     "or write 'balcony: front, on posts'")
    if patio and patio.roofed:
        _err(src, n, "a roofed patio can't have a balcony over it: leave out 'roofed' or the balcony")
    y, z0 = box.storey_base(1) - 1, patio.z0 if patio else box.z0 - PATIO_DEPTH
    if z0 < 0:
        _err(src, n, 'there is no room on the site for the balcony: move the box back with at:')
    balcony.fence, balcony.z0 = _fence(balcony.block), z0
    if balcony.on_posts:                                # from the ground (or the deck) up
        balcony.posts = _posts(w, box, z0, box.base if patio else 0, y - 1, balcony.fence)
    w.fill(box.x0, y, z0, box.x1, y, box.z0 - 1, balcony.block)
    w.fill(box.x0, y + 1, z0, box.x1, y + 1, z0, balcony.fence)
    for x in (box.x0, box.x1):
        w.fill(x, y + 1, z0, x, y + 1, box.z0 - 1, balcony.fence)
    balcony.door = ((box.x0 + box.x1) // 2 + shift, y + 1, box.z0)   # over the front door
    w.door(*balcony.door, door, facing='-z')
