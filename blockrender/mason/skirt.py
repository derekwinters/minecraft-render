"""The words `plinth:` and `buttresses:`: what stands against the walls'
foot, outside.

`plinth: cobblestone, at the back and sides` lays a row of that block
against the outside of the named walls (`at the front`, `back`, `left`,
`right`, `sides`, or all four with no place said), along each wall's
length from corner to corner, on the ground in the walls' lowest row,
and a row of its stairs on top, stepping up to the wall. A wall's door
or anything already outside it leaves a gap.

`buttresses: 2 high, at 2 and 6 from the front, on the sides` stands a
buttress against each named wall at each place (counted from that wall's
front, or left, corner, as `windows:` counts): a column of the walls'
block `2 high` (on the plinth, when there is one, in its stairs' place)
capped with a stair of it stepping up to the wall; `from the ground`
stands it on the ground (a raised house's: up its plinth too), and
`deepslate bricks 3 high at the foot` makes its lowest rows of that
block. The buttresses every
so many blocks of the walls line (`walls: stone bricks, buttresses every
8`) are stepped up the whole wall instead.
"""
import re
from dataclasses import dataclass

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _phrases

PLINTH = 'plinth: cobblestone, at the back and sides'
BUTTRESSES = 'buttresses: 2 high, at 2 and 6 from the front, on the sides'
OUT = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
PLACES = {'front': ('front',), 'back': ('back',), 'left': ('left',), 'right': ('right',),
          'sides': ('left', 'right'), 'side': ('left', 'right'), 'each side': ('left', 'right'),
          'both sides': ('left', 'right'), 'all round': tuple(OUT), 'round': tuple(OUT)}


@dataclass
class Plinth:
    block: str
    walls: tuple          # 'front', 'back', 'left', 'right'


@dataclass
class Buttresses:
    high: int
    at: tuple             # counted from the wall's front (a side) or left (the front or back) corner
    walls: tuple
    block: str = ''       # '' the walls'
    ground: bool = False  # from the ground (a raised house's: its plinth's rows too), not the walls' foot
    foot: str = ''        # its lowest rows of this block
    foot_high: int = 0


def _walls(src, n, p, example):
    """'at the back and sides' (one part after `_phrases`, or its pieces)
    -> the walls named, or None when `p` names none."""
    m = re.fullmatch(r'(?:at|on|along|against) (?:the )?(.+)', p)
    words = m[1] if m else p
    if words in PLACES:
        return PLACES[words]
    if m:
        _err(src, n, f"'{p}': say which walls, like '{example}'")
    return None


def _split(value):
    """The line's parts, with 'at the back and sides' kept whole."""
    value = re.sub(r'\b(at|on|along|against) the (front|back|left|right|sides?) and (?:the )?(front|back|left|right|sides?)\b',
                   r'\1 the \2+\3', value)
    return _phrases(value)


def _sides(src, n, p, example):
    walls = ()
    for piece in p.split('+'):
        got = _walls(src, n, piece if piece.startswith(('at ', 'on ', 'along ', 'against ')) or piece == p
                     else 'at the ' + piece, example)
        if got is None:
            return None
        walls += got
    return tuple(dict.fromkeys(walls))


def read_plinth(src, n, value):
    """'cobblestone, at the back and sides' -> Plinth."""
    block, walls = None, None
    for p in _split(value):
        got = _sides(src, n, p, PLINTH)
        if got is not None:
            if walls is not None:
                _err(src, n, f"'{p}': say the walls once, like '{PLINTH}'")
            walls = got
        elif block is None:
            block = _block(src, n, p)
        else:
            _err(src, n, f"'{p}' is extra: a plinth is a block, and the walls it runs along, like '{PLINTH}'")
    if not block:
        _err(src, n, f"say the plinth's block, like '{PLINTH}'")
    if STAIRS_FOR.get(block, block + '_stairs') not in PALETTE:
        _err(src, n, f"a plinth steps up to the wall with stairs of its block, and {block.replace('_', ' ')} has none")
    return Plinth(block, walls or tuple(OUT))


def read_buttresses(src, n, value):
    """'2 high, at 2 and 6 from the front, on the sides' -> Buttresses."""
    high, at, walls, block, ground, foot = 0, [], None, '', False, ('', 0)
    for p in _split(value):
        if m := re.fullmatch(r'(\d+)(?: blocks?)? (?:high|tall)', p):
            high = int(m[1])
        elif re.fullmatch(r'\d+(?: from the (?:front|left))?', p) and at:   # 'at 6, 10 and 15': the rest follow
            at.append(int(p.split()[0]))
        elif p in ('from the ground', 'on the ground', 'down to the ground'):
            ground = True
        elif m := re.fullmatch(r'(.+?) (\d+)(?: blocks?| rows?)? (?:high|tall) at the foot|(.+?) at the foot', p):
            foot = (_block(src, n, m[1] or m[3]), int(m[2]) if m[2] else 1)
        elif m := re.fullmatch(r'at ([\d+]+)(?: from the (?:front|left)(?: corner)?)?', p):
            at += [int(a) for a in m[1].split('+')]
        elif m := re.fullmatch(r'every (\d+).*', p):
            _err(src, n, "buttresses every so many blocks go on the walls line, like "
                         "'walls: stone bricks, buttresses every 8'; here say where, like '" + BUTTRESSES + "'")
        elif (got := _sides(src, n, p, BUTTRESSES)) is not None:
            if walls is not None:
                _err(src, n, f"'{p}': say the walls once, like '{BUTTRESSES}'")
            walls = got
        elif not block:
            block = _block(src, n, p)
        else:
            _err(src, n, f"'{p}' is extra: say how high, where and on which walls, like '{BUTTRESSES}'")
    if not high or not at:
        _err(src, n, f"say how high the buttresses are and where they stand, like '{BUTTRESSES}'")
    return Buttresses(high, tuple(at), walls or tuple(OUT), block, ground, *foot)


def _along(box, side):
    """The wall `side`'s cells, from its front (or left) corner -> [(x, z)]."""
    if side in ('front', 'back'):
        z = box.z0 if side == 'front' else box.z1
        return [(x, z) for x in range(box.x0, box.x1 + 1)]
    x = box.x0 if side == 'left' else box.x1
    return [(x, z) for z in range(box.z0, box.z1 + 1)]


def _facing(side):
    dx, dz = OUT[side]
    return {(1, 0): '-x', (-1, 0): '+x', (0, 1): '-z', (0, -1): '+z'}[(dx, dz)]


def build_plinth(w, box, plinth):
    """The plinth's row and its stairs outside each named wall, where the
    ground is free (a door's steps, a lean-to: a gap)."""
    stairs = STAIRS_FOR.get(plinth.block, plinth.block + '_stairs')
    for side in plinth.walls:
        dx, dz = OUT[side]
        for x, z in _along(box, side):
            ox, oz = x + dx, z + dz
            if w.get(ox, box.base, oz) is None and w.get(ox, box.base + 1, oz) is None:
                w.put(ox, box.base, oz, plinth.block)
                w.put(ox, box.base + 1, oz, stairs, facing=_facing(side))


def build_buttresses_at(w, box, bu, plinth, weather):
    """Each buttress: its column outside the wall at its place, on the
    plinth when there is one, and its stair cap."""
    block = bu.block or box.walls
    stairs = STAIRS_FOR.get(block, block + '_stairs')
    for side in bu.walls:
        dx, dz = OUT[side]
        cells = _along(box, side)
        for a in bu.at:
            if not 0 < a < len(cells) - 1:
                raise ValueError(f"a buttress at {a} from the corner is off the {side} wall, "
                                 f"{len(cells)} long: put it between its corners")
            x, z = cells[a]
            ox, oz = x + dx, z + dz
            y0 = 0 if bu.ground else box.base + 1 if plinth and side in plinth.walls else box.base
            for y in range(y0, y0 + bu.high):
                if y < y0 + bu.foot_high:
                    w.put(ox, y, oz, bu.foot)
                else:
                    weather(w, ox, y, oz, block)
            w.put(ox, y0 + bu.high, oz, stairs, facing=_facing(side))
