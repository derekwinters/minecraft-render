"""The word `trim:`: lintels and sills round the openings.

`trim: deepslate bricks` puts a block of deepslate bricks over every door,
window and hearth (a lintel) and under every window (a sill), on every
storey and every wall, the wing's too; `round the windows` makes it a
surround, the jambs either side and the corners too. It only replaces wall: the walls'
block, the foot or the walls upstairs, never a corner post, a beam or the
roof. It needs a door, windows or a hearth to trim. `sills only` leaves
out the lintels, `lintels only` the sills; a wall's slits of their own are
trimmed as its windows are; `at the back and sides` trims those walls only; `over
the door head` sets a door's lintel over its head (`door: chiseled stone
brick head`), not in its place.

An arched door or window's arch is trim too: stairs of the trim's block,
or with no trim, of the walls' block (lay_out_arches).
"""
import re
from dataclasses import dataclass

from ..palette import STAIRS_FOR
from .reading import _block, _err, _phrases


@dataclass
class Trim:
    block: str | None     # None until the theme gives it
    round: bool = False   # a surround all round each window: jambs and corners too
    sills: bool = False   # the sills alone, no lintels
    walls: tuple = ()     # the walls trimmed ('front', 'back', 'left', 'right'); () every wall
    over_head: bool = False   # a door's lintel over its head, a row up
    lintels: bool = False # the lintels alone, no sills


ROUND = r',?\s*(?:all )?(?:round|around) (?:the |each )?windows?|,?\s*surrounds?'


def read_trim(src, n, value):
    """'deepslate bricks' -> Trim('deepslate_bricks'); nothing: the theme's;
    'polished andesite round the windows': a surround round each."""
    m = re.search(ROUND, value)
    if m:
        value = (value[:m.start()] + value[m.end():]).strip(' ,')
    sills, walls, rest, over, lintels = False, (), [], False, False
    value = re.sub(r'\b(at|on) the (front|back|left|right|sides?) and (?:the )?(front|back|left|right|sides?)\b',
                   r'\1 the \2+\3', value)
    for p in _phrases(value):
        if re.fullmatch(r'(?:the )?sills only|only (?:the )?sills|sills', p):
            sills = True
        elif re.fullmatch(r'(?:the )?lintels only|only (?:the )?lintels', p):
            lintels = True
        elif p in ('over the door head', 'over the door heads', 'over the head', 'over the heads'):
            over = True
        elif w := re.fullmatch(r'(?:at|on) the ([a-z+]+)(?: walls?)?', p):
            names = {'sides': ('left', 'right'), 'side': ('left', 'right')}
            walls = tuple(s for part in w[1].split('+') for s in names.get(part, (part,)))
            if not set(walls) <= {'front', 'back', 'left', 'right'}:
                _err(src, n, f"'{p}': say which walls, like 'trim: polished andesite, sills only, at the back and sides'")
        else:
            rest.append(p)
    if sills and m:
        _err(src, n, "a surround goes all round each window: leave out 'sills only' or 'round the windows'")
    if lintels and (sills or m):
        _err(src, n, "'lintels only' leaves out the sills: leave out 'sills only' or 'round the windows'")
    if over and sills:
        _err(src, n, "'over the door head' places a lintel, and 'sills only' leaves them out: say one")
    return Trim(_block(src, n, ', '.join(rest)), bool(m), sills, walls, over, lintels)


def build_trim(w, box, trim, doors, fire, windows, fail):
    """A lintel over each opening (`doors` and `fire`: (x, y, z) of each
    door's lower half and the hearth's fire) and window, a sill under each
    window: wall only. Returns where they are."""
    holes = windows.cells if windows else []
    slits = [(x, y, z, sl.tall or windows.of(_storey_of(box, y), 'tall')) for sl in windows.wall_slits
             for x, y, z in sl.cells] if windows else []   # a wall's slits of its own: trimmed as windows
    if trim.walls:                                  # on those walls only
        on = {'front': lambda x, z: z == box.z0, 'back': lambda x, z: z == box.z1,
              'left': lambda x, z: x == box.x0, 'right': lambda x, z: x == box.x1}
        keep = lambda x, z: any(on[s](x, z) for s in trim.walls)   # noqa: E731
        holes = [c for c in holes if keep(c[0], c[2])]
        slits = [c for c in slits if keep(c[0], c[2])]
        doors, fire = [c for c in doors if keep(c[0], c[2])], [c for c in fire if keep(c[0], c[2])]
    trimmed = ([] if trim.sills else [(x, y + 2, z) for x, y, z in doors] + [(x, y + 1, z) for x, y, z in fire] +
               [(x, y + windows.heights[(x, y, z)], z) for x, y, z in holes] +
               [(x, y + t, z) for x, y, z, t in slits]) + \
              ([] if trim.lintels else [(x, y - 1, z) for x, y, z in holes] + [(x, y - 1, z) for x, y, z, _ in slits])
    if not trimmed:
        fail('trim', "there is nothing to trim: add a 'door:' or 'windows:' line")
    if trim.round:                                  # each window's surround: jambs and corners too
        for x, y, z in holes:
            along = (1, 0) if z in (box.z0, box.z1) else (0, 1)
            for d in (-1, 0, 1):
                for yy in range(y - 1, y + windows.heights[(x, y, z)] + 1):
                    trimmed.append((x + d * along[0], yy, z + d * along[1]))
    trimmed = [p for p in trimmed if w.get(*p) and w.get(*p).name in (box.walls, box.foot, box.upstairs)]
    for p in trimmed:
        w.put(*p, trim.block)
    return trimmed


def _storey_of(box, y):
    """The storey whose rows y is in."""
    return max((k for k in range(box.storeys) if box.storey_base(k) <= y), default=0)


def lay_out_arches(box, door, windows, trim, fail):
    """Check every arched opening can take its arch, a pair (an arched
    window 2 tall or more, its top row the arch), and give each the
    arch's block: stairs of the trim's block, else of the walls'."""
    block = trim.block if trim else box.walls
    for word, part in (('door', door), ('windows', windows)):
        if not (part and part.arched):
            continue
        storeys = (0, 1) if word == 'windows' else (0,)    # the ground storey's, and those above it
        if any((part.of(s, 'wide') if word == 'windows' else part.wide) != 2 for s in storeys):
            fail(word, f"an arch spans a pair: add '2 wide', like "
                       f"'{'windows: 2 per wall, 3 tall, 2 wide' if word == 'windows' else 'door: front, 2 wide'}, arched'")
        if word == 'windows' and any(part.of(s, 'tall') < 2 for s in storeys):
            fail(word, "an arched window's top row is its arch: make it 2 tall or more, like "
                       "'windows: 2 per wall, 3 tall, 2 wide, arched'")
        if block not in STAIRS_FOR:
            fail(word, f"the arch is made of the {'trim' if trim else 'walls'}' block as stairs, and there are "
                       f"no stairs of '{block.replace('_', ' ')}': add trim of a block that has them, like "
                       f"'trim: stone bricks'")
        part.arch = STAIRS_FOR[block]
