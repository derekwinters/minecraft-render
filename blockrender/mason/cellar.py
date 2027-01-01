"""The word `cellar:`: a room dug under the ground floor.

`cellar: 3 tall` digs a storey with 3 blocks of headroom under the box's
ground floor, which becomes its ceiling. Its walls are the walls' block,
its floor the floor's block, and a ladder in the inside back-right corner
climbs up through the ground floor. `under the whole site` digs it under
the whole plot instead, its walls on the site's edge, the ground its
ceiling round the house. A block on the line is its walls' and floor's
(`cellar: 4 tall, deepslate bricks`). `stairs down` goes down by a
straight flight in place of the ladder, along the inside of the back wall,
climbing toward the right to step off onto the ground floor in the back
right corner (`climbing to the left`: in the back left corner; `along the
left wall`: down the inside of the left wall from the front left corner), the floor
open over it, `railed with spruce fence` along the opening on the room's
side and `closed with cobblestone` underneath (`stairs down of stone bricks`, or
`stone brick stairs down`, for their block; the cellar's walls' block, else
the floor's, by default). `smooth stone floor` lays the floor inside its
walls of that block; `cobblestone at the foot and top` makes its walls'
bottom row and top row (under the ground storey's walls) of it; `dark oak
beams at 2 and 5 from left` runs beams under the floor above, front to
back, on those columns counted from the inside of the left wall. A box can
be sunk or have a cellar, not both.
"""
import re
from dataclasses import dataclass

from ..palette import STAIRS_FOR

from .reading import _block, _err, _number, _parts, _phrases, _stair_block
from .stairs import LADDER_BLOCK

WHOLE = r'(?:under |below )?(?:the )?(?:whole |entire )?(?:site|plot)'   # 'under the whole site'


HEADROOM = 3              # rows clear over a stair down that starts under the floor


@dataclass
class Cellar:
    """A storey dug under the ground floor."""
    height: int           # rows of headroom under the ground floor
    whole: bool = False   # under the whole site, not the box alone
    block: str = ''       # its walls' and floor's block; '' means the house's walls' and floor's
    stairs: str = ''      # 'stairs down': the flight's stairs block ('' a ladder); 'yes' the walls' or floor's
    floor: str = ''       # 'smooth stone floor': the floor inside its walls of this block ('' its block)
    courses: str = ''     # 'cobblestone at the foot and top': its walls' bottom and top rows of this block
    beams: tuple = ()     # (block, (column, ...)): beams under the floor above, front to back, from the left
    left: bool = False    # the stairs down climb toward the left, stepping off in the back left corner
    rail: str = ''        # a fence along the opening over the stairs down, on the room's side; '' none
    under: str = ''       # the stairs down closed underneath with this block; '' open under them
    side: bool = False    # the stairs down along the left wall, climbing to the front left corner
    low: bool = False     # 'first step under the floor': the top stair a row under the floor's row, one stair fewer


def read_cellar(src, n, value):
    """'3 tall' -> Cellar(3); 'under the whole site' and its block (walls and floor:
    'deepslate bricks', 'of deepslate bricks') may come with it."""
    example = 'cellar: 4 tall, under the whole site, deepslate bricks'
    floor = courses = ''
    beams, left = (), False
    rail = under = ''
    if m := re.search(r',\s*railed with ([^,]+)', value):
        rail, value = _block(src, n, m[1] if 'fence' in m[1] else m[1] + ' fence'), value[:m.start()] + value[m.end():]
    if m := re.search(r',\s*(?:closed|filled) (?:underneath |under them )?with ([^,]+)', value):
        under, value = _block(src, n, m[1]), value[:m.start()] + value[m.end():]
    low = bool(re.search(r',\s*(?:its )?first (?:step|stair) (?:under|below) the floor\b', value))
    value = re.sub(r',\s*(?:its )?first (?:step|stair) (?:under|below) the floor\b', '', value)
    side = bool(re.search(r',\s*(?:running )?along the left(?: wall| side)?\b', value))
    value = re.sub(r',\s*(?:running )?along the left(?: wall| side)?\b', '', value)
    if re.search(r',\s*climbing (?:to(?:ward)? )?the left\b', value):
        left, value = True, re.sub(r',\s*climbing (?:to(?:ward)? )?the left\b', '', value)
    keep = []
    value = re.sub(r' at the (foot|bottom) and (?:the )?top', ' at the foot+top', value)
    value = re.sub(r'beams at ((?:\d+(?:, | and ))*\d+)', lambda m: 'beams at ' + '+'.join(re.findall(r'[0-9]+', m[1])), value)
    for p in _phrases(value):
        if m := re.fullmatch(r'(.+?) floor|floor of (.+)', p):
            floor = _block(src, n, m[1] or m[2])
        elif m := re.fullmatch(r'(.+?) at the foot\+top', p):
            courses = _block(src, n, m[1])
        elif m := re.fullmatch(r'(.+?) beams at ([0-9+]+)(?: blocks?)? from (?:the )?left', p):
            beams = (_block(src, n, m[1] if m[1].endswith(('log', 'logs', 'wood')) else m[1] + ' log'),
                     tuple(int(v) for v in re.findall(r'[0-9]+', m[2])))
        else:
            keep.append(p)
    value = ', '.join(keep)
    parts = re.split(r',|\band\b', value)
    stairs = ''
    for p in list(parts):
        m = re.fullmatch(r'\s*(?:(.+?) )?stairs? down(?: of (.+))?\s*', p)
        if m:
            words = m[2] or (m[1] or '').removesuffix(' stairs')
            stairs = _stair_block(src, n, words) if words else 'yes'
            parts.remove(p)
    whole = [p for p in parts if re.fullmatch(WHOLE, p.strip())]
    if not whole and re.search(r'\b(site|plot|whole)\b', value):
        _err(src, n, f"for a cellar under the whole plot, write it like '{example}'")
    rest = ', '.join(p for p in parts if p not in whole)
    height, block = _parts(src, n, rest, _number(r'(\d+)(\s+blocks?)?(\s+tall)?'), example)
    if not height:
        _err(src, n, f"cellar should be how many blocks tall, like 'cellar: 3 tall' or '{example}', not '{value}'")
    return Cellar(height, bool(whole), _block(src, n, block and block.removeprefix('of '), ''), stairs,
                  floor, courses, beams, left, rail, under, side, low)


def lay_out_cellar(box, cellar, sunk, line, fail):
    """Set the cellar's headroom; not with a sunk box."""
    if cellar:
        box.cellar, box.cellar_whole = cellar.height, cellar.whole
        box.cellar_walls, box.cellar_floor_block = cellar.block or box.walls, cellar.block or box.floor
        box.cellar_stairs = cellar.stairs
        box.cellar_inner_floor, box.cellar_courses, box.cellar_beams = cellar.floor, cellar.courses, cellar.beams
        box.cellar_left, box.cellar_rail, box.cellar_under = cellar.left, cellar.rail, cellar.under
        box.cellar_side, box.cellar_low = cellar.side, cellar.low
        if cellar.low and not cellar.stairs:
            fail('cellar', "'first step under the floor' is for stairs down: say 'stairs down'")
        if cellar.side and (cellar.left or not cellar.stairs):
            fail('cellar', "'along the left wall' runs the stairs down by the left wall: say 'stairs down', "
                           "and leave out 'climbing to the left'")
        if (cellar.rail or cellar.under) and not cellar.stairs:
            fail('cellar', "'railed with' and 'closed with' go with the stairs down: say 'stairs down' too")
        if cellar.left and not cellar.stairs:
            fail('cellar', "'climbing to the left' turns the stairs down: say 'stairs down' too")
    if box.cellar and sunk:
        fail('cellar', f"a box can be sunk or have a cellar, not both (the foundation is on line {line['foundation']})")


def build_cellar(w, box, site, fail=None):
    """The cellar's floor, the walls' block round it below the ground (a
    plinth keeps its own block above), and the way down. Under the whole
    site, the floor and walls go out to the site's edge, the ground left
    over it as its ceiling round the house. Returns the way down's blocks
    (the ladder's, or the flight's stairs)."""
    y0, y1, walls, floor = box.cellar_floor, box.base - 2, box.cellar_walls, box.cellar_floor_block
    if box.cellar_whole:
        x0, z0, x1, z1 = 0, 0, site.width - 1, site.depth - 1
        w.fill(x0, y0, z0, x1, y0, z1, floor)
        w.hollow(x0, y0 + 1, z0, x1, -2, z1, walls)
        w.clear(x0 + 1, y0 + 1, z0 + 1, x1 - 1, -2, z1 - 1)
    else:
        w.fill(box.x0, y0, box.z0, box.x1, y0, box.z1, floor)
        w.hollow(box.x0, y0 + 1, box.z0, box.x1, min(y1, -1), box.z1, walls)
    w.clear(box.x0 + 1, y0 + 1, box.z0 + 1, box.x1 - 1, y1, box.z1 - 1)
    if not box.cellar_whole:
        dress_cellar(w, box, y0)
    if getattr(box, 'cellar_stairs', ''):
        return stairs_down(w, box, fail)
    x, z = box.x1 - 1, box.z1 - 1
    for y in range(y0 + 1, box.base):
        w.put(x, y, z, LADDER_BLOCK, wall='+z')
    return [(x, y, z) for y in range(y0 + 1, box.base)]


def dress_cellar(w, box, y0):
    """A cellar's own floor inside its walls, its courses at the foot and top
    (the top one under the ground storey's walls), and beams under the floor
    over it, front to back."""
    inner, courses, beams = (getattr(box, k, v) for k, v in
                             (('cellar_inner_floor', ''), ('cellar_courses', ''), ('cellar_beams', ())))
    if inner:
        w.fill(box.x0 + 1, y0, box.z0 + 1, box.x1 - 1, y0, box.z1 - 1, inner)
    if courses:
        for y in (y0, box.base - 1):
            for x in range(box.x0, box.x1 + 1):
                for z in range(box.z0, box.z1 + 1):
                    if x in (box.x0, box.x1) or z in (box.z0, box.z1):
                        w.put(x, y, z, courses)
    if beams:
        block, cols = beams
        for c in cols:
            for z in range(box.z0 + 1, box.z1):
                w.put(box.x0 + 1 + c, box.base - 2, z, block, axis='z')


def stairs_down(w, box, fail):
    """The flight from the cellar's floor up to the ground floor, along the
    inside of the back wall, climbing toward the right: one stair a row, its
    top stair in the ground floor's row, then the floor in the back right
    corner to step off onto; the floor open over it. -> the stairs' cells."""
    rise = box.base - (box.cellar_floor + 1)          # rows from the cellar's floor to the ground floor's
    low = getattr(box, 'cellar_low', False)
    rise -= low                                       # the top stair a row under the floor: one fewer
    if getattr(box, 'cellar_side', False):
        return _down_the_side(w, box, rise, fail)
    left = getattr(box, 'cellar_left', False)
    z, xr = box.z1 - 1, (box.x0 + 1 if left else box.x1 - 1)   # the back row inside; the step-off block
    x0 = xr + rise if left else xr - rise
    if not box.x0 + 1 <= x0 <= box.x1 - 1:
        (fail or _raise)('cellar', f"the stairs down climb {rise} rows, a block along for each, and step off: the "
                                   f"room is {box.width - 2} wide inside, {rise + 1} is needed; make the box wider "
                                   f"or the cellar lower")
    block = box.cellar_stairs if box.cellar_stairs != 'yes' else STAIRS_FOR.get(
        box.cellar_walls, STAIRS_FOR.get(box.cellar_floor_block, 'stone_brick_stairs'))
    cells = []
    for i in range(rise):
        x, y = (x0 - i if left else x0 + i), box.cellar_floor + 1 + i
        for yy in range(y + 1, box.base):             # open over the stair: the floor's rows above it
            if not low or yy - y <= HEADROOM:         # under the floor: open only where the head needs it
                w.remove(x, yy, z)
        w.put(x, y, z, block, facing='-x' if left else '+x')
        cells.append((x, y, z))
        for yy in range(box.cellar_floor + 1, y) if box.cellar_under else ():
            w.put(x, yy, z, box.cellar_under)
        if box.cellar_rail and w.get(x, box.base - 1, z) is None and w.get(x, box.base, z - 1) is None:
            w.put(x, box.base, z - 1, box.cellar_rail)
    beams = getattr(box, 'cellar_beams', ())
    for c in beams[1] if beams else ():                # the beams stop short of the stairs' strip
        got = w.get(box.x0 + 1 + c, box.base - 2, z)
        if got and got.name == beams[0]:
            w.remove(box.x0 + 1 + c, box.base - 2, z)
    return cells


def _down_the_side(w, box, rise, fail):
    """The flight down along the inside of the left wall: its top stair a
    block back from the front left corner, where it steps off, descending
    toward the back; the floor open over it, the rail on its right."""
    x, zs = box.x0 + 1, box.z0 + 1                    # the column inside the left wall; the step-off
    if zs + rise > box.z1 - 1:
        (fail or _raise)('cellar', f"the stairs down along the left wall need {rise + 1} blocks front to back: "
                                   f"the room is {box.depth - 2} deep inside; make the box deeper or the cellar lower")
    block = box.cellar_stairs if box.cellar_stairs != 'yes' else STAIRS_FOR.get(
        box.cellar_walls, STAIRS_FOR.get(box.cellar_floor_block, 'stone_brick_stairs'))
    cells = []
    low = getattr(box, 'cellar_low', False)
    for i in range(rise):
        z, y = zs + 1 + i, box.base - 1 - low - i
        for yy in range(y + 1, box.base):
            if not low or yy - y <= HEADROOM:
                w.remove(x, yy, z)
        w.put(x, y, z, block, facing='-z')
        cells.append((x, y, z))
        for yy in range(box.cellar_floor + 1, y) if box.cellar_under else ():
            w.put(x, yy, z, box.cellar_under)
        if box.cellar_rail and w.get(x, box.base - 1, z) is None and w.get(x + 1, box.base, z) is None:
            w.put(x + 1, box.base, z, box.cellar_rail)
    return cells


def _raise(word, msg):
    from .reading import MasonError
    raise MasonError(f'{word}: {msg}')
