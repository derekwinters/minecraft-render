"""The word `stalls:`: a row of animal stalls along a building's open front.

`stalls: 3, 2 wide, 2 from left` stands three stalls side by side on the
ground storey, the first 2 from the inside of the left wall (counted as
furniture is, from 0), each 2 wide and the room's depth, a fence between
two stalls from the front to the back (spruce fence; `oak fence` names
another), and a fence gate of the fence's wood in the front wall across
each stall's width (the front open, on posts: `walls: open at the
front`). At the back of each stall, a hay block in its first column and
a water cauldron in its second (`no feed` leaves them out), and a
lantern hangs over each stall's last column at the front (`no lanterns`).
`on coarse dirt` floors the stalls with it.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE
from .reading import _block, _err, _phrases

STALLS = 'stalls: 3, 2 wide, 2 from left'
FENCE = 'spruce_fence'


@dataclass
class Stalls:
    """A row of stalls along the open front."""
    count: int
    wide: int
    left: int
    fence: str = FENCE
    feed: bool = True             # a hay block and a water cauldron at the back of each
    lanterns: bool = True         # a lantern over each, at the front
    floor: str = ''               # the stalls' floor block; '' the building's
    cells: list = field(default_factory=list)   # (x, y, z) of each block put, once built
    gates: list = field(default_factory=list)   # (x, z) of each stall's gate, once built


def read_stalls(src, n, value):
    """'3, 2 wide, 2 from left, oak fence, no feed' -> Stalls."""
    got, fence, floor = {}, FENCE, ''
    feed = lanterns = True
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(?: stalls?)?', p):
            got['count'] = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? wide(?: each)?', p):
            got['wide'] = int(m[1])
        elif m := re.fullmatch(r'(?:the first )?(\d+)(?: blocks?)? from (?:the )?left(?: wall)?', p):
            got['left'] = int(m[1])
        elif p in ('no feed', 'no hay', 'no hay or water'):
            feed = False
        elif m := re.fullmatch(r'(?:on|floored with|bedded on|floor of) (.+)', p):
            floor = _block(src, n, m[1])
        elif p in ('no lanterns', 'no lantern'):
            lanterns = False
        elif m := re.fullmatch(r'(.+?) fences?|fences? of (.+)', p):
            fence = _block(src, n, (m[1] or m[2]) + ' fence')
        else:
            _err(src, n, f"'{p}' is not part of the stalls: write them like '{STALLS}'")
    if set(got) != {'count', 'wide', 'left'} or not got['count'] or not got['wide']:
        _err(src, n, f"say how many stalls, how wide each is and where the first is, like '{STALLS}'")
    if feed and got['wide'] < 2:
        _err(src, n, "a stall's hay and water stand side by side at its back: make it 2 wide, or say 'no feed'")
    return Stalls(got['count'], got['wide'], got['left'], fence, feed, lanterns, floor)


def build_stalls(w, box, st, fail):
    """The stalls on the ground storey: their dividers, gates in the open
    front, hay and water at the back, a lantern hanging over each."""
    if 'front' not in box.open:
        fail('stalls', "the stalls open onto the front through their gates: say 'walls: open at the front'")
    t = box.wall_thick
    x0, x1, z0, z1, y0 = box.x0 + t, box.x1 - t, box.z0 + t, box.z1 - t, box.base
    wood = st.fence.removesuffix('_fence')
    gate = wood + '_fence_gate' if wood + '_fence_gate' in PALETTE else 'oak_fence_gate'
    right = x0 + st.left + st.count * (st.wide + 1) - 2
    if right > x1:
        fail('stalls', f"the stalls don't fit: {st.count} of {st.wide} wide from {st.left} from left reach "
                       f"{right - x0}, and the room is {x1 - x0 + 1} wide inside its walls")

    def put(x, y, z, name, **props):
        w.put(x, y, z, name, **props)
        st.cells.append((x, y, z))
    for i in range(st.count):
        a = x0 + st.left + i * (st.wide + 1)
        for x in range(a, a + st.wide):                 # the gate, in the open front
            put(x, y0, box.z0, gate, facing='-z')
            st.gates.append((x, box.z0))
            for z in range(z0, z1 + 1) if st.floor else ():   # its floor
                w.put(x, y0 - 1, z, st.floor)
        if i < st.count - 1:                            # the fence to the next
            for z in range(z0, z1 + 1):
                put(a + st.wide, y0, z, st.fence)
        if st.feed:
            put(a, y0, z1, 'hay_block')
            put(a + 1, y0, z1, 'water_cauldron')
        if st.lanterns:                                 # hanging under whatever is over it
            x = a + st.wide - 1
            top = next((y for y in range(y0 + 1, y0 + 16) if w.get(x, y, z0) is not None), None)
            if top is None:
                fail('stalls', "there is nothing over the stalls for a lantern to hang from")
            put(x, top - 1, z0, 'lantern', hanging=True)
    return st
