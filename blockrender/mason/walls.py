"""The words `walls:`, `corners:` and `floor:`: what the box is made of.

`walls: stone bricks` is the block of the walls (stone bricks if left
out). On the same line, a block marked `at the foot` is the bottom row of
the ground storey's walls (a base course; `no foot` keeps a theme's off), a block marked `upstairs` is
the walls of every storey above the ground one, and `weathered` mixes
cracked and mossy blocks into the walls round the house's edge
(`not weathered` keeps a theme's weathering off). A block marked `band at
the upper floor` is one row of it round the walls, level with the floor
between the ground storey and the one above (`band under the upper floor`:
the ground storey's top row, just under it). A block marked `posts every
3` stands a post of it every 3 blocks along each wall from its corner, the
walls' full height (`upstairs`: on the walls upstairs only), a timber
frame or board-and-batten (`battens` is the same). `corners: oak logs` is a post of that block at each corner;
a block marked `upstairs` is the posts of every storey above the ground
one; `standing out` makes each post a 2 x 2 pilaster, a block proud of
both walls. `floor: oak planks` is the block of every floor. Left out, each comes from the theme
(theme.py); a theme that leaves out the corners or the floor makes the
corners and the ground floor the walls' block and the floors between
storeys oak planks.
"""
import re

from ..palette import CRACKED_FOR, PALETTE
from .reading import _block, _err, _flag, _no_stray_not, _phrases

UPPER_FLOOR_BLOCK = 'oak_planks'   # the floors between storeys
WEATHERED = ('weathered', 'worn')  # the mark, and its other name
STANDING_OUT = ('standing out', 'stand out', 'sticking out', 'proud', 'as pilasters', 'pilasters')   # the mark, other names


# ------------------------------------------------------------------ reading
def _aged(block):
    """A block's (cracked, mossy) kinds, each None when the game has none."""
    return CRACKED_FOR.get(block), PALETTE.get('mossy_' + block) and 'mossy_' + block


def read_walls(src, n, value):
    """'stone bricks, cobblestone at the foot, spruce upstairs, weathered,
    polished diorite band at the upper floor' (any order; each may be left
    out) -> (the walls' block, the bottom row's, the block above the ground
    storey, each None when not said; whether weathered: True, False for 'not
    weathered', None when not said; the band: (its block, 'at' or 'under'
    the upper floor) or None; the posts: (their block, every how many,
    upstairs only) or None)."""
    weathered, value = _flag(src, n, value, WEATHERED)
    _no_stray_not(src, n, value, ['weathered'])
    post = r'(?:posts?|battens?|studs?)'
    marks = {'posts': rf'(?:an? )?(?:(.+?) {post}|{post} of (.+?))( upstairs)? every (\d+)(?: blocks?)?( upstairs)?',
             'band': r'(?:an? )?(?:(.+?) band|band of (.+?)) (at|under|below) the (?:upper|upstairs|first) floor',
             'foot': r'no (foot|base course)|(.+) at the (?:foot|bottom|base)',
             'upstairs': r'upstairs (.+)|(.+) upstairs', 'walls': r'(.+)'}
    got = {}
    for p in _phrases(value):
        if re.search(r'\b(set back|setback|recessed|panels?)\b', p):
            _err(src, n, f"'{p}': Mason stands the corners out of the walls rather than setting the walls "
                         f"back: write 'corners: stone bricks, standing out'")
        kind, m = next((k, m) for k, pat in marks.items() if (m := re.fullmatch(pat, p)))
        if kind != 'posts' and re.search(r'\b(posts?|battens?|studs?|timber[ -]fram(e|ed|ing)|half[ -]timber(ed)?)\b', p):
            _err(src, n, f"'{p}': say the posts' block and how far apart, like 'walls: calcite, dark oak posts "
                         f"every 3' (or 'every 3 upstairs')")
        if kind not in ('band', 'posts') and re.search(r'\b(band|girt|string course|belt course|stripe)\b', p):
            _err(src, n, f"'{p}': say the band's block and where it runs, like 'walls: stone bricks, "
                         f"polished diorite band at the upper floor' (or 'under the upper floor')")
        if kind == 'posts':
            if 'posts' in got or not int(m[4]) > 1:
                _err(src, n, f"'{p}': " + ("say the posts once, like 'walls: calcite, dark oak posts every 3'"
                                           if 'posts' in got else "posts stand at least 2 apart, with wall between"))
            got['posts'] = (_block(src, n, m[1] or m[2]), int(m[4]), bool(m[3] or m[5]))
            continue
        if kind == 'band':
            if 'band' in got:
                _err(src, n, f"'{p}' is extra: a house has one band so far")
            got['band'] = (_block(src, n, m[1] or m[2]), 'at' if m[3] == 'at' else 'under')
            continue
        if kind in got:
            _err(src, n, f"'{p}' is extra: write it like "
                         f"'walls: stone bricks, cobblestone at the foot, spruce upstairs'")
        got[kind] = '' if p.startswith('no ') else m[1] or m[2]
    foot = '' if got.get('foot') == '' else _block(src, n, got.get('foot'))   # 'no foot': '', over a theme's
    return _block(src, n, got.get('walls')), foot, _block(src, n, got.get('upstairs')), weathered, got.get('band'), got.get('posts')


def read_corners(src, n, value):
    """'stone bricks, dark oak logs upstairs, standing out' (each may be
    left out) -> (the posts' block, the posts' block above the ground
    storey, each None when not said; whether they stand out as 2 x 2
    pilasters)."""
    out, value = _flag(src, n, value, STANDING_OUT)
    _no_stray_not(src, n, value, ['standing out'])
    parts, got = [], {}
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+)(\s+blocks?)?\s+(wide|thick|square)', p):
            if m[1] != '2' or not out:
                _err(src, n, f"'{p}': a corner post is one block, or 2 x 2 when it stands out of the walls: "
                             f"write it like 'corners: stone bricks, standing out'")
        elif re.search(r'\b(only|downstairs|below|ground (storey|story|floor))\b', p):
            _err(src, n, f"'{p}': the block with no mark is the ground storey's posts, so say both, like "
                         f"'corners: stone bricks, oak logs upstairs'")
        elif re.search(r'\b(upper|second|first|top) (storey|story|floor)|\babove\b', p):
            _err(src, n, f"'{p}': the posts of the storeys above the ground one are marked 'upstairs', like "
                         f"'corners: stone bricks, oak logs upstairs'")
        elif m := re.fullmatch(r'upstairs (.+)|(.+) upstairs', p):
            if 'upstairs' in got:
                _err(src, n, f"'{p}' is extra: write it like 'corners: stone bricks, dark oak logs upstairs'")
            got['upstairs'] = m[1] or m[2]
        else:
            parts.append(p)
    return _block(src, n, ', '.join(parts) or None), _block(src, n, got.get('upstairs')), bool(out)


def read_floor(src, n, value):
    """'smooth stone, spruce upstairs' (either may be left out) -> (the
    floors' block, the block of the floors between storeys), each None when
    not said. A number here is most likely meant as storeys."""
    if re.fullmatch(r'\d+', value):
        _err(src, n, f"'floor:' is what the floors are made of; for how many storeys, "
                     f"write 'storeys: {value}'")
    got = {}
    for p in _phrases(value):
        m = re.fullmatch(r'upstairs (.+)|(.+) upstairs', p)
        kind = 'upstairs' if m else 'floor'
        if kind in got:
            _err(src, n, f"'{p}' is extra: write it like 'floor: smooth stone, spruce upstairs'")
        got[kind] = (m[1] or m[2]) if m else p
    return _block(src, n, got.get('floor')), _block(src, n, got.get('upstairs'))


# ------------------------------------------------------------------ laying out
def dress_box(box, got, theme, fail):
    """Give the box its walls', floors' and corners' blocks and whether they
    are weathered: each the file's, else the theme's. Walls upstairs written
    in the file need an upstairs, and walls the file calls weathered a block
    with cracked or mossy kinds (the theme's weathering takes where it can)."""
    said = got.get('walls', (None,) * 6)
    box.walls, box.foot, box.upstairs = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, themed = got.get('floor', (None, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or themed[0] or box.walls      # part by part, as the walls
    box.upper_floor = floor[1] or themed[1] or floor[0] or themed[0] or UPPER_FLOOR_BLOCK
    corners, box.upper_corners, box.corners_out = got.get('corners', (None, None, False))
    box.corners = corners or theme.get('corners') or box.walls
    box.upper_corners = box.upper_corners or ''
    box.band, box.band_at = said[4] or ('', '')
    box.posts, box.posts_every, box.posts_up = said[5] or ('', 0, False)
    if box.posts_up and box.storeys < 2:
        fail('walls', "there is no upstairs for the posts: add 'storeys: 2', or leave out 'upstairs'")
    for word, up in (('walls', said[2] or said[4]), ('floor', floor[1]), ('corners', box.upper_corners)):
        if up and box.storeys < 2:
            fail(word, "there is no upstairs: add 'storeys: 2'" if not said[4] or said[2] else
                 "there is no upper floor for the band: add 'storeys: 2'")
    if box.band_at == 'at' and box.upstairs:
        fail('walls', "at the upper floor the walls are the beam under the walls upstairs: put the band "
                      "'under the upper floor'")
    blocks = (box.walls, box.foot, box.upstairs)
    if said[3] and not any(any(_aged(b)) for b in blocks if b):
        can = [k for k in PALETTE if any(_aged(k))]
        fail('walls', f"{' and '.join(b for b in blocks if b).replace('_', ' ')} can't weather: "
                      f"only {', '.join(can).replace('_', ' ')} have cracked or mossy kinds")


def check_corners_out(site, box, wing, fail):
    """Corners standing out need a block of the site round the box, and
    a box with no wing or jetty (so far)."""
    if not box.corners_out:
        return
    if box.upper_corners:
        fail('corners', "corners standing out are one post from the ground to the eaves: leave out "
                        "'standing out' or the block upstairs")
    if wing or box.jetty:
        fail('corners', f"corners can't stand out on a house with a {'wing' if wing else 'jetty'} so far: "
                        f"leave out 'standing out' or the {'wing' if wing else 'jetty'}")
    if box.x0 < 1 or box.z0 < 1 or box.x1 + 1 >= site.width or box.z1 + 1 >= site.depth:
        fail('corners', 'there is no room on the site for the corners standing out: move the box with at:')


# ------------------------------------------------------------------ building
def build_posts(w, box, wing):
    """The posts: in each outside wall (the wing's too), one every so many
    blocks from its left or front corner, up the walls' full height
    (upstairs only: from the floor above the ground storey), between the
    corners. They take the place of the walls' blocks only (not the foot,
    a window, a door or a beam)."""
    walls = (box.walls, box.upstairs) if not box.posts_up else (box.upstairs or box.walls,)
    first = 1 if box.posts_up else 0
    for b, storeys in [(box.storey_box(i), [i]) for i in range(first, box.storeys)] + \
            ([(wing.box, range(first, wing.box.storeys))] if wing else []):
        for i in storeys:
            ys = range(box.storey_base(i), box.storey_base(i) + box.height_of(i))
            cells = [(x, z) for x in range(b.x0 + 1, b.x1) for z in (b.z0, b.z1) if (x - b.x0) % box.posts_every == 0] + \
                    [(x, z) for z in range(b.z0 + 1, b.z1) for x in (b.x0, b.x1) if (z - b.z0) % box.posts_every == 0]
            for x, z in cells:
                for y in ys:
                    blk = w.get(x, y, z)
                    if blk and blk.name in walls:
                        w.put(x, y, z, box.posts)


def build_band(w, box, wing):
    """The band: one row of its block round the walls (the wing's too, when
    it has an upper floor), at the floor between the ground storey and the
    one above or the row under it. It takes the place of the walls' blocks
    only: windows, doors, trim, corner posts of another block stay."""
    at = box.band_at == 'at'
    y = box.storey_base(1) - (1 if at else 2)
    rings = [box.storey_box(1 if at else 0)] + ([wing.box] if wing and wing.box.storeys > 1 else [])
    for b in rings:
        for x in range(b.x0, b.x1 + 1):
            for z in range(b.z0, b.z1 + 1):
                blk = w.get(x, y, z)
                if (x in (b.x0, b.x1) or z in (b.z0, b.z1)) and blk and blk.name in (box.walls, box.foot,
                                                                                       box.upstairs, box.posts):
                    w.put(x, y, z, box.band, axis='x' if z in (b.z0, b.z1) else 'z')


def build_pilasters(w, box, skip=''):
    """At each corner a 2 x 2 pilaster of the corners' block: the corner
    post and the three blocks outside it, from the ground (or a sunk box's
    floor) to the top of the walls, its foot row the foot's block. None at
    the `skip` corner ('front left'), where a tower outside stands."""
    y0 = min(box.base, 0)
    yf = max(box.base, 0) if box.foot else None         # the band round the lowest row that shows
    for x, dx in ((box.x0, -1), (box.x1, 1)):
        for z, dz in ((box.z0, -1), (box.z1, 1)):
            if skip == f"{'front' if dz < 0 else 'back'} {'left' if dx < 0 else 'right'}":
                continue
            w.fill(min(x, x + dx), y0, min(z, z + dz), max(x, x + dx), box.top, max(z, z + dz), box.corners)
            if yf is not None:
                w.fill(min(x, x + dx), yf, min(z, z + dz), max(x, x + dx), yf, max(z, z + dz), box.foot)


def _weather(block, x, y, z):
    """The block at (x, y, z) of weathered walls: by a fixed pattern (the
    same every time), about 18 in 100 cracked and 12 mossy, where the
    block has those kinds."""
    n = (x * 374761393 + y * 668265263 + z * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    cracked, mossy = _aged(block)
    k = (n ^ (n >> 16)) % 100
    return (cracked if k < 18 else mossy if k < 30 else None) or block


def weather_walls(w, box, wing, more=()):
    """Swap some of the walls' blocks round the house's edge (every storey's,
    and the wing's, and `more`: (x, z) of a yard's wall) for their cracked
    and mossy kinds."""
    rims = [box.storey_box(i) for i in range(box.storeys)] + ([wing.box] if wing else [])
    rim = {(x, z) for b in rims for x in range(b.x0, b.x1 + 1) for z in range(b.z0, b.z1 + 1)
           if x in (b.x0, b.x1) or z in (b.z0, b.z1)} | set(more)
    for (x, y, z), blk in list(w.items()):
        if (x, z) in rim and blk.name in (box.walls, box.foot, box.upstairs):
            w.put(x, y, z, _weather(blk.name, x, y, z))
