"""The words `walls:`, `corners:` and `floor:`: what the box is made of.

`walls: stone bricks` is the block of the walls (stone bricks if left
out). On the same line, a block marked `at the foot` is the bottom row of
the ground storey's walls (a base course; `no foot` keeps a theme's off), a block marked `upstairs` is
the walls of every storey above the ground one, and `weathered` mixes
cracked and mossy blocks into the walls round the house's edge
(`not weathered` keeps a theme's weathering off). `corners: oak logs` is a post of that block at each corner; `floor: oak
planks` is the block of every floor. Left out, each comes from the theme
(theme.py); a theme that leaves out the corners or the floor makes the
corners and the ground floor the walls' block and the floors between
storeys oak planks.
"""
import re

from ..palette import CRACKED_FOR, PALETTE
from .reading import _block, _err, _flag, _no_stray_not, _phrases

UPPER_FLOOR_BLOCK = 'oak_planks'   # the floors between storeys
WEATHERED = ('weathered', 'worn')  # the mark, and its other name


# ------------------------------------------------------------------ reading
def _aged(block):
    """A block's (cracked, mossy) kinds, each None when the game has none."""
    return CRACKED_FOR.get(block), PALETTE.get('mossy_' + block) and 'mossy_' + block


def read_walls(src, n, value):
    """'stone bricks, cobblestone at the foot, spruce upstairs, weathered'
    (any order; each may be left out) -> (the walls' block, the bottom row's,
    the block above the ground storey, each None when not said; whether
    weathered: True, False for 'not weathered', None when not said)."""
    weathered, value = _flag(src, n, value, WEATHERED)
    _no_stray_not(src, n, value, ['weathered'])
    marks = {'foot': r'no (foot|base course)|(.+) at the (?:foot|bottom|base)',
             'upstairs': r'upstairs (.+)|(.+) upstairs', 'walls': r'(.+)'}
    got = {}
    for p in _phrases(value):
        kind, m = next((k, m) for k, pat in marks.items() if (m := re.fullmatch(pat, p)))
        if kind in got:
            _err(src, n, f"'{p}' is extra: write it like "
                         f"'walls: stone bricks, cobblestone at the foot, spruce upstairs'")
        got[kind] = '' if p.startswith('no ') else m[1] or m[2]
    foot = '' if got.get('foot') == '' else _block(src, n, got.get('foot'))   # 'no foot': '', over a theme's
    return _block(src, n, got.get('walls')), foot, _block(src, n, got.get('upstairs')), weathered


read_corners = _block    # 'oak logs' -> 'oak_log'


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
    said = got.get('walls', (None, None, None, None))
    box.walls, box.foot, box.upstairs = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, themed = got.get('floor', (None, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or themed[0] or box.walls      # part by part, as the walls
    box.upper_floor = floor[1] or themed[1] or floor[0] or themed[0] or UPPER_FLOOR_BLOCK
    box.corners = got.get('corners') or theme.get('corners') or box.walls
    for word, up in (('walls', said[2]), ('floor', floor[1])):
        if up and box.storeys < 2:
            fail(word, "there is no upstairs: add 'storeys: 2'")
    blocks = (box.walls, box.foot, box.upstairs)
    if said[3] and not any(any(_aged(b)) for b in blocks if b):
        can = [k for k in PALETTE if any(_aged(k))]
        fail('walls', f"{' and '.join(b for b in blocks if b).replace('_', ' ')} can't weather: "
                      f"only {', '.join(can).replace('_', ' ')} have cracked or mossy kinds")


# ------------------------------------------------------------------ building
def _weather(block, x, y, z):
    """The block at (x, y, z) of weathered walls: by a fixed pattern (the
    same every time), about 18 in 100 cracked and 12 mossy, where the
    block has those kinds."""
    n = (x * 374761393 + y * 668265263 + z * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    cracked, mossy = _aged(block)
    k = (n ^ (n >> 16)) % 100
    return (cracked if k < 18 else mossy if k < 30 else None) or block


def weather_walls(w, box, wing):
    """Swap some of the walls' blocks round the house's edge (every storey's,
    and the wing's) for their cracked and mossy kinds."""
    rims = [box.storey_box(i) for i in range(box.storeys)] + ([wing.box] if wing else [])
    rim = {(x, z) for b in rims for x in range(b.x0, b.x1 + 1) for z in range(b.z0, b.z1 + 1)
           if x in (b.x0, b.x1) or z in (b.z0, b.z1)}
    for (x, y, z), blk in list(w.items()):
        if (x, z) in rim and blk.name in (box.walls, box.foot, box.upstairs):
            w.put(x, y, z, _weather(blk.name, x, y, z))
