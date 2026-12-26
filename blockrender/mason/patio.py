"""The word `patio:` (or `deck:`): a deck across the front (or a side) of the box.

`patio: front, 3 deep, oak` lays a deck as wide as the box, level with its
floor, 3 blocks out from the front wall (3 deep if left out; the block
from the theme). On a raised box it stands on the plinth's block; on a sunk box it is
dug out; the front steps go down (or up) from its edge. `roofed` adds a
lean-to roof over it, of the deck's wood or `roofed with dark oak`, its
front edge on a fence post at each outer corner (`4 posts`: and one either
side of the front steps). `railed` puts a fence round its edge, open at
the front steps; the posts and the railing are one fence, of the deck's
wood or `railed with oak`. `patio: left` (or `right`) lays it along that
side wall instead, the whole depth of the box, its roof falling away
from the wall and its posts at its outer corners. `steep` makes the roof
climb a block for every one, all stairs.
"""
import re
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from .geometry import _fence, _lean_to, _pair, _posts
from .reading import OUT, _block, _err, _flag, _no_stray_not, _number, _parts, _phrases, _place
from .roof import roof_block

PATIO_DEPTH = 3               # a patio's depth (and a balcony's on posts) when the file gives none


SIDES = ('front', 'left', 'right')   # where a patio can go


@dataclass
class Patio:
    """A deck across the whole front of the box (or along a side wall),
    level with its floor."""
    depth: int            # blocks out from the front wall
    block: str | None     # None until the theme gives it
    roofed: bool = False  # a lean-to roof over it, on posts
    roof_block: str = ''  # its roof's stairs block; '' means the deck's wood
    railed: bool = False  # a fence round its edge, open at the front steps
    fence_block: str = '' # the posts' and railing's fence; '' means the deck's wood
    post_count: int = 2   # 2: the outer corners; 4: and either side of the front steps
    z0: int = 0           # its front edge, set when built
    roof_y: tuple = ()    # (low, high): y of its roof's front and back rows, set when built
    posts: list = field(default_factory=list)   # (x, z) of each post, set when built
    rails: list = field(default_factory=list)   # (x, y, z) of each block of railing, set when built
    side: str = 'front'   # the wall it is against: 'front', 'left' or 'right'
    steep: bool = False   # its roof climbs a block for every one, all stairs

    fence = property(lambda self: self.fence_block or _fence(self.block))


# ------------------------------------------------------------------ reading
def read_patio(src, n, value):
    """'front, 3 deep, oak, roofed with dark oak, 4 posts, railed' (any
    order; each part may be left out) -> a Patio."""
    example, said, parts = 'patio: front, 2 deep, birch, roofed with dark oak, 4 posts, railed', {}, []
    for p in _phrases(value):
        m = re.fullmatch(r'(not )?(roofed|covered|railed|fenced) with (.+)', p)
        posts = re.fullmatch(r'(\d+) posts?', p)
        if m and m[1]:
            _err(src, n, f"'{p}': write 'not {m[2]}' alone, or the block alone")
        if m:
            said['roof' if m[2] in ('roofed', 'covered') else 'fence'] = m[3]
        if posts:
            said['posts'] = int(posts[1])
        if re.fullmatch(r'(an? )?(railings?|rails?|fence|fenced in)', p):
            _err(src, n, f"for a fence round the deck, write 'railed' (or 'railed with oak'), like '{example}'")
        if re.fullmatch(r'(an? )?(porch |patio )?roof', p):
            _err(src, n, f"for a roof over the deck, write 'roofed' (or 'roofed with dark oak'), like '{example}'")
        parts += [] if posts else [m[2] if m else p]
    roofed, value = _flag(src, n, ', '.join(parts), ('roofed', 'covered', 'with a roof'))
    railed, value = _flag(src, n, value, ('railed', 'fenced', 'with a railing', 'with railings'))
    steep, value = _flag(src, n, value, ('steep', 'steeply roofed', 'steep roof'))
    _no_stray_not(src, n, value, ['roofed', 'railed', 'steep'])
    if steep and not roofed:
        _err(src, n, "'steep' is for the patio's roof: add 'roofed', like 'patio: left, 3 deep, roofed, steep'")
    parts = [_place(p, OUT) for p in _phrases(value)]
    sides = [p for p in parts if p in OUT]
    if 'back' in sides or len(sides) > 1:
        _err(src, n, "a patio goes at the front or at one side so far: write 'patio: front', "
                     "'patio: left' or 'patio: right'")
    depth, block = _parts(src, n, ', '.join(p for p in parts if p not in OUT),
                          _number(r'(\d+)(\s+blocks?)?(\s+(?:deep|wide|out))?'), example)
    if said.get('posts', 2) not in (2, 4):
        _err(src, n, "a patio's roof stands on 2 posts (its outer corners) or 4 (and either side of the "
                     f"front steps): write it like '{example}'")
    if 'posts' in said and not roofed:
        _err(src, n, "the posts hold up the patio's roof: add 'roofed'")
    fence = said.get('fence') and _block(src, n, said['fence'])
    return Patio(depth or PATIO_DEPTH, _block(src, n, block), bool(roofed),
                 said.get('roof') and roof_block(src, n, said['roof']) or '', bool(railed),
                 fence and (fence if fence.endswith('_fence') else _fence(fence)) or '', said.get('posts', 2),
                 side=sides[0] if sides else 'front', steep=bool(steep))


# ------------------------------------------------------------------ laying out
def check_side_patio(site, box, patio, got, fail):
    """A patio at a side: on a box on the ground, with room on the site
    beside it, and nothing else against that wall so far."""
    if patio.side == 'front':
        return
    out = box.x0 - patio.depth if patio.side == 'left' else box.x1 + patio.depth
    if not 0 <= out < site.width:
        fail('patio', f"there is no room on the site for the patio on the {patio.side}: move the box with at:")
    for word, what in (('raised', 'a raised box'), ('sunk', 'a sunk box'), ('balcony', 'a balcony'),
                       ('jetty', 'a jetty')):
        if word in got:
            fail('patio', f"a patio at a side can't go with {what} so far: put it at the front")
    wing, tower, ch = got.get('wing'), got.get('tower'), got.get('chimney')
    if wing and (wing.right == (patio.side == 'right')):
        fail('patio', f"the wing is on the {patio.side}: put the patio on the other side")
    if tower and tower.outside and patio.side in tower.place:
        fail('patio', f"the tower stands on the {patio.side}: put the patio on the other side")
    if ch and not ch.inside and patio.side in ch.place:
        fail('patio', f"the chimney is on the {patio.side}: put the patio on the other side")


def side_gap(box, spots, door, patio):
    """Where a side patio's railing is open: in line with the door in that
    wall, or at the middle of its outer edge -> [z]."""
    if patio.side in spots:
        return [z for _, z in _pair(patio.side, *spots[patio.side][1:3], door.wide)]
    return [(box.z0 + box.z1) // 2]


def side_cells(box, patio):
    """A side patio's columns, from its outer edge to the wall -> [[(x, z)]]."""
    step = -1 if patio.side == 'left' else 1
    wall = box.x0 if patio.side == 'left' else box.x1
    return [[(wall + step * k, z) for z in range(box.z0, box.z1 + 1)] for k in range(patio.depth, 0, -1)]


# ------------------------------------------------------------------ building
def build_deck(w, box, patio, plinth, sunk, front):
    """The deck, from the front wall out to `front`, level with the floor:
    dug out on a sunk box, solid underneath on a raised one."""
    patio.z0, y = front, box.base - 1
    if patio.side != 'front':                       # along a side wall, on the ground
        for x, z in (c for col in side_cells(box, patio) for c in col):
            w.put(x, y, z, patio.block)
        return
    if sunk:                                        # dug out
        w.clear(box.x0, box.base, front, box.x1, -1, box.z0 - 1)
    if plinth and plinth.height > 1:                # solid under the deck
        w.fill(box.x0, 0, front, box.x1, y - 1, box.z0 - 1, plinth.block)
    w.fill(box.x0, y, front, box.x1, y, box.z0 - 1, patio.block)


def build_railing(w, box, patio, gap):
    """A fence along the deck's front edge and down both sides to the wall,
    one block up from the deck, open at the front steps (`gap`: their x).
    At a side: along its outer edge and both ends to the wall, open at
    the middle of its outer edge (`gap`: that z)."""
    z0, y = patio.z0, box.base
    if patio.side != 'front':
        cols = side_cells(box, patio)
        cells = [c for c in cols[0] if c[1] not in gap] + [c for col in cols[1:] for c in (col[0], col[-1])]
        for x, z in cells:
            w.put(x, y, z, patio.fence)
            patio.rails.append((x, y, z))
        return
    cells = [(x, z0) for x in range(box.x0, box.x1 + 1) if x not in gap] + \
        [(x, z) for x in (box.x0, box.x1) for z in range(z0 + 1, box.z0)]
    for x, z in cells:
        w.put(x, y, z, patio.fence)
        patio.rails.append((x, y, z))


def build_patio_roof(src, n, w, box, patio, gap):
    """A lean-to roof over the whole patio, of the patio's wood (or its own
    block): rows of stairs and slabs in turn, climbing one block for every
    two towards the house, the top row against the front wall at the eaves
    (one storey), at the floor of a half storey, or just under the upper
    windows. Its front edge stands on a post at each outer corner, from
    the deck up, and with 4 posts one either side of the front steps (`gap`:
    their x)."""
    high = box.top if box.storeys == 1 else box.storey_base(1) - bool(box.upper)
    low = high - (patio.depth - 1 if patio.steep else patio.depth // 2)
    if low - box.base < 2:
        _err(src, n, f'the roof over the patio would be {low - box.base} block(s) above the deck at '
                     f'its edge; it needs 2: make the patio less deep')
    stairs = patio.roof_block or STAIRS_FOR.get(patio.block, 'oak_stairs')
    patio.roof_y = (low, high)
    if patio.side != 'front':                           # falling away from a side wall
        cols = side_cells(box, patio)
        _lean_to(w, cols, high, stairs, '+x' if patio.side == 'left' else '-x', patio.steep)
        out = cols[0][0][0]
        corners = [(out, box.z0), (out, box.z1)]
        if patio.post_count == 4:                       # either side of the gap in the outer edge
            corners[1:1] = [(out, min(gap) - 1), (out, max(gap) + 1)]
        for x, z in corners:
            w.fill(x, box.base, z, x, low - 1, z, patio.fence)
        patio.posts = corners
        return
    rows = [[(x, patio.z0 + k) for x in range(box.x0, box.x1 + 1)] for k in range(patio.depth)]
    _lean_to(w, rows, high, stairs, '+z', patio.steep)
    patio.posts = _posts(w, box, patio.z0, box.base, low - 1, patio.fence)
    if patio.post_count == 4:                           # either side of the front steps
        for x in (min(gap) - 1, max(gap) + 1):
            if not box.x0 < x < box.x1:
                _err(src, n, "the front steps are too near a corner for posts beside them: write '2 posts'")
            w.fill(x, box.base, patio.z0, x, low - 1, patio.z0, patio.fence)
            patio.posts.insert(-1, (x, patio.z0))
