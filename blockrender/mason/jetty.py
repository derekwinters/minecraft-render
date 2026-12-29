"""The word `jetty:`: the upper storeys sticking out past the front wall.

`jetty: 1 block at the front` builds every storey above the ground one as
if the box were one block deeper, out at the front, with the floor
between showing underneath; `jetty: front and sides` sticks out at both
sides too. It needs two storeys or more, and so far can't go with a
balcony or a roofed patio (nor, with `sides`, a wing or a chimney).
`on dark oak corbels` sets an upside-down stair of that wood under the
jetty's edge at each post and corner of the storey above.
"""
import re

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _phrases, _place


def read_jetty(src, n, value):
    """'1 block at the front' or 'front and sides' (the number may be left
    out: 1 block) -> (blocks out, whether at the sides too)."""
    depth, sides, corbels = None, False, ''
    m = re.search(r',?\s*on (?:(.+?) )?corbels?(?: at the posts)?\s*$', value)
    if m:
        corbels, value = _block(src, n, m[1] or 'dark oak') if m[1] else 'dark_oak_stairs', value[:m.start()]
        corbels = STAIRS_FOR.get(corbels, corbels if corbels.endswith('_stairs') else corbels + '_stairs')
        if corbels not in PALETTE:
            _err(src, n, f"'{m[0].strip(', ')}': corbels are upside-down stairs: name a block with stairs, like "
                         f"'jetty: 1 block at the front, on dark oak corbels'")
    for p in _phrases(re.sub(r'\bat\b', ',', value)):
        p, m = _place(p, ('front', 'sides')), re.fullmatch(r'(\d+)(\s+blocks?)?', p)
        if m and int(m[1]) and depth is None:
            depth = int(m[1])
        elif p in ('sides', 'both sides'):
            sides = True
        elif p in ('back', 'left', 'right', 'left side', 'right side'):
            _err(src, n, "a jetty is at the front, or the front and sides, so far: "
                         "write 'jetty: 1 block at the front' or 'jetty: front and sides'")
        elif p != 'front':
            _err(src, n, f"'{p}' is extra: write it like 'jetty: 1 block at the front'")
    return depth or 1, sides, corbels


def lay_out_jetty(box, got, fail):
    """Set the jetty on the box; it needs an upper storey, and nothing that
    meets the jettied wall."""
    box.jetty, box.jetty_sides, box.jetty_corbels = got.get('jetty', (0, False, ''))
    if box.jetty and box.storeys < 2:
        fail('jetty', "a jetty is the upper storey sticking out: add 'storeys: 2'")
    ch = got.get('chimney')
    clash = {'wing': box.jetty_sides, 'balcony': True, 'chimney': box.jetty_sides or ch and ch.wall == 'front',
             'patio': 'patio' in got and got['patio'].roofed}   # parts that meet the jettied wall
    for word in ('wing', 'patio', 'balcony', 'chimney'):     # in the order of the word list
        if box.jetty and word in got and clash.get(word):
            fail('jetty', f"a jettied house can't have a {'roofed ' * (word == 'patio')}{word} so far: "
                          f"leave out one or the other")


def build_corbels(w, box):
    """Under the jettied front's edge, an upside-down stair at each post and
    corner of the storey over it, its back to the wall below."""
    up, y = box.storey_box(1), box.storey_base(1)
    walls = {box.walls_of(1), box.walls}
    for x in range(up.x0, up.x1 + 1):
        have = w.get(x, y, up.z0)
        if have is not None and have.name not in walls and x in range(up.x0, up.x1 + 1) and \
                (x in (up.x0, up.x1) or have.name in (box.posts, box.upper_corners, box.corners)):
            w.put(x, y - 2, up.z0, box.jetty_corbels, facing='+z', half='top')


def check_jetty_fits(site, box, fail):
    """The jettied storeys stay on the site."""
    up = box.storey_box(1)
    if box.jetty and (up.x0 < 0 or up.x1 >= site.width or up.z0 < 0):
        fail('jetty', 'the upper storey sticks out off the site: move the box with at:')
