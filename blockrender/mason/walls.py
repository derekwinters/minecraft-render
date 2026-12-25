"""The words `walls:`, `corners:` and `floor:`: what the box is made of.

`walls: stone bricks` is the block of the walls (stone bricks if left
out). On the same line, a block marked `at the foot` is the bottom row of
the ground storey's walls (a base course), a block marked `upstairs` is
the walls of every storey above the ground one, and `weathered` mixes
cracked and mossy blocks into the walls round the house's edge.
`corners: oak logs` is a post of that block at each corner; `floor: oak
planks` is the block of every floor. Left out, the corners and the ground
floor are the walls' block and the floors between storeys are oak planks.
"""
import re

from ..palette import CRACKED_FOR, PALETTE
from .reading import _block, _err, _flag, _phrases

WALL_BLOCK = 'stone_bricks'   # what each part is made of when the file names nothing
UPPER_FLOOR_BLOCK = 'oak_planks'   # the floors between storeys


# ------------------------------------------------------------------ reading
def _aged(block):
    """A block's (cracked, mossy) kinds, each None when the game has none."""
    return CRACKED_FOR.get(block), PALETTE.get('mossy_' + block) and 'mossy_' + block


def read_walls(src, n, value):
    """'stone bricks, cobblestone at the foot, spruce upstairs, weathered'
    (any order; each may be left out) -> (the walls' block, the bottom row's
    or '', the block above the ground storey or '', whether weathered)."""
    weathered, value = _flag(value, ('weathered', 'worn'))
    marks = {'foot': r'(.+) at the (?:foot|bottom|base)', 'upstairs': r'upstairs (.+)|(.+) upstairs',
             'walls': r'(.+)'}
    got = {}
    for p in _phrases(value):
        kind, m = next((k, m) for k, pat in marks.items() if (m := re.fullmatch(pat, p)))
        if kind in got:
            _err(src, n, f"'{p}' is extra: write it like "
                         f"'walls: stone bricks, cobblestone at the foot, spruce upstairs'")
        got[kind] = m[1] or m[2]
    blocks = (_block(src, n, got.get('walls'), WALL_BLOCK), _block(src, n, got.get('foot'), ''),
              _block(src, n, got.get('upstairs'), ''))
    if weathered and not any(any(_aged(b)) for b in blocks):
        can = [k for k in PALETTE if any(_aged(k))]
        _err(src, n, f"{' and '.join(b for b in blocks if b).replace('_', ' ')} can't weather: "
                     f"only {', '.join(can).replace('_', ' ')} have cracked or mossy kinds")
    return (*blocks, weathered)


read_corners = _block    # 'oak logs' -> 'oak_log'


def read_floor(src, n, value):
    """The floors' block. A number here is most likely meant as storeys."""
    if re.fullmatch(r'\d+', value):
        _err(src, n, f"'floor:' is what the floors are made of; for how many storeys, "
                     f"write 'storeys: {value}'")
    return _block(src, n, value)


# ------------------------------------------------------------------ laying out
def dress_box(box, got, fail):
    """Give the box its walls', floors' and corners' blocks; walls upstairs
    need an upstairs."""
    box.walls, box.foot, box.upstairs, box.weathered = got.get('walls', (WALL_BLOCK, '', '', False))
    box.floor = got.get('floor', box.walls)
    box.upper_floor = got.get('floor', UPPER_FLOOR_BLOCK)
    box.corners = got.get('corners', box.walls)
    if box.upstairs and box.storeys < 2:
        fail('walls', "there is no upstairs: add 'storeys: 2'")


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
