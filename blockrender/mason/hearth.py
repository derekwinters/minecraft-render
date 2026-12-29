"""The word `hearth:`: an open hearth against a wall inside a room.

    hearth: right, 4 from front, 2 wide, deepslate bricks, polished deepslate hearthstone,
            hood, flue 3 above the floor over it, capped

A fire (a campfire a block, `2 wide`) against the inside face of a wall of
the room (`left`, `right`, `back`, `front`; the ground storey's, or
`upstairs`, `on storey 2`), counted along that wall from the room's front
(on the front or back wall, its left) inside corner as furniture is; a jamb
of the hearth's block either side of it the room's full height; the flue
of that block over the fire from 2 rows up, through the floor over the
room and on up (`flue 3 above the floor over it`: to 3 rows over that
floor, a stack on the roof or terrace there; `capped` a slab of it on
top). `polished deepslate hearthstone` lays that block in the floor's row
under the fire and in front of it; `hood` sets an upside-down stair of the
hearth's block in front of the flue's foot, over the fire. Nothing
stands in front of the fire.
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _phrases

EXAMPLE = 'hearth: right, 4 from front, 2 wide, deepslate bricks, flue 3 above the floor over it, capped'
IN = {'right': (1, 0), 'left': (-1, 0), 'back': (0, 1), 'front': (0, -1)}   # the way into the wall
FIRE = 'campfire'


@dataclass
class Hearth:
    wall: str
    at: int
    block: str = ''
    wide: int = 1
    storey: int = 0
    stone: str = ''               # the hearthstone's block; '' none
    hood: bool = False
    flue: int = 0                 # rows the flue stands over the floor above; 0: up to that floor's top
    capped: bool = False
    cells: list = field(default_factory=list)   # (x, z) in front of each fire, kept clear; set when built


CHIMNEY = ("or, for a fire in a chimney, the hearth goes on the chimney line, like "
           "'chimney: left, stone bricks, with a hearth'")


def read_hearth(src, n, value):
    """'right, 4 from front, 2 wide, deepslate bricks, ...' -> Hearth."""
    wall, at, block, wide, storey, stone, hood, flue, capped = None, None, None, 1, 0, '', False, 0, False
    for p in _phrases(value):
        if p in IN:
            wall = p
        elif m := re.fullmatch(r'(\d+) from (?:the )?(left|front)', p):
            at = int(m[1])
        elif m := re.fullmatch(r'(\d+) wide', p):
            wide = int(m[1])
        elif p == 'upstairs':
            storey = 1
        elif m := re.fullmatch(r'on (?:the )?storey (\d+)', p):
            storey = int(m[1]) - 1
        elif m := re.fullmatch(r'(.+?) hearthstone|hearthstone of (.+)', p):
            stone = _block(src, n, m[1] or m[2])
        elif p in ('hood', 'with a hood'):
            hood = True
        elif m := re.fullmatch(r'flue (\d+) above the floor over it', p):
            flue = int(m[1])
        elif p == 'capped':
            capped = True
        elif p in ('yes', 'true', 'a hearth'):
            _err(src, n, f"say which wall and where along it, like '{EXAMPLE}'; {CHIMNEY}")
        elif block is None:
            block = _block(src, n, p)
        else:
            _err(src, n, f"'{p}': what is it? Write it like '{EXAMPLE}'")
    if wall is None or at is None:
        _err(src, n, f"say which wall and where along it, like '{EXAMPLE}'; {CHIMNEY}")
    if not 1 <= wide <= 3:
        _err(src, n, "a hearth is 1 to 3 wide")
    return Hearth(wall, at, block or '', wide, storey, stone, hood, flue, capped)


def build_hearth(w, box, h, room, fail):
    """Lay the hearth in `room` ((x0, x1, z0, z1, floor y, rows) of its storey)."""
    x0, x1, z0, z1, y, rows = room
    block = h.block or box.walls
    dx, dz = IN[h.wall]
    along = (0, 1) if dx else (1, 0)
    if dx:
        wx, start = (x1 if dx > 0 else x0), z0 + h.at
        fires = [(wx, start + k) for k in range(h.wide)]
        jambs = [(wx, start - 1), (wx, start + h.wide)]
    else:
        wz, start = (z1 if dz > 0 else z0), x0 + h.at
        fires = [(start + k, wz) for k in range(h.wide)]
        jambs = [(start - 1, wz), (start + h.wide, wz)]
    if any(not (x0 <= x <= x1 and z0 <= z <= z1) for x, z in fires + jambs):
        fail('hearth', f"the hearth and its jambs don't fit along the {h.wall} wall: move it")
    top = box.storey_base(h.storey + 1) - 1 + h.flue if h.storey + 1 < box.storeys or box.lid else y + rows - 1
    for x, z in jambs:
        for yy in range(y, y + rows):
            w.put(x, yy, z, block)
    stairs = STAIRS_FOR.get(block)
    face = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(dx, dz)]
    for x, z in fires:
        fx, fz = x - dx, z - dz                          # in front of the fire
        if h.stone:
            w.put(x, y - 1, z, h.stone)
            w.put(fx, y - 1, fz, h.stone)
        w.put(x, y, z, FIRE)
        w.remove(x, y + 1, z)
        if h.hood and stairs:
            w.put(fx, y + 2, fz, stairs, facing=face, half='top')
        for yy in range(y + 2, top + 1):
            w.put(x, yy, z, block)
        if h.capped:
            slab = block.removesuffix('s') + '_slab'
            w.put(x, top + 1, z, slab if slab in PALETTE else block, **({'half': 'bottom'} if slab in PALETTE else {}))
        h.cells.append((fx, fz))
    return h.cells
