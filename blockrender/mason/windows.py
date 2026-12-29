"""The word `windows:`: the same windows in every outside wall.

`windows: 2 per wall, glass panes` spreads 2 windows evenly along every
outside wall of the box and its wing, on every storey, one above the
other; a wall too short for that many gets as many as fit. `2 tall` and
`2 wide` make each window taller or a pair of panes (`2 wide on each
side`: those walls' alone, on the ground storey); `open` in place of
the block leaves each an empty hole, no glass; `arched` steps a pair's
top row in to a point. A number or size
marked `upstairs` is for the storeys above the ground one. Windows start
one block above the floor, keep a block of wall beside every corner, door
and hearth, and never open onto a stair (`behind the stairs too` lets them)
or hide behind a lower wing's roof.
`lintel of dark oak log across the front` lays one beam over all the
front's ground-storey openings, a row over the highest; `pentice of
deepslate tiles at the front on stone brick brackets` runs a row of its
slabs a block out along the whole wall at that row, a shop's roof over
its window, an upside-down stair under each end (`over the door`: a door
hood, over the door and a block either side, its brackets turned out).
`shutters oak at the front` hangs open trapdoors of that wood either side
of each ground-storey window on those walls; `sills oak slab at the sides
and back` sets a sill under each (a slab outside, a full block in the wall).
"""
import dataclasses
import re
from dataclasses import dataclass, field

from ..palette import PALETTE, STAIRS_FOR
from ..world import World
from .geometry import ARCHED, OPEN, _glaze, _no_round_arch, _panes, _spread, _walls
from .reading import OUT, MasonError, _block, _err, _flag, _number, _parts, _phrases

OPEN_SAME_AS = ('open', 'open holes', 'no glass', 'empty', 'air')   # an open hole: in place of the block
from .patio import patio_post_xs
from .roof import build_roof
from .wing import build_wing_roof


@dataclass
class Slits:
    """Slits a block wide in one of the box's walls, beside its windows:
    at these blocks along it (counted as a placed window's) and these rows
    up from the walking level (each slit's lowest block), `tall` blocks high
    (None: as tall as the windows of the storey it is in), open or of the
    windows' block."""
    wall: str             # 'front', 'back', 'left' or 'right'
    at: list
    rows: list
    tall: int | None = None
    open: bool = False
    cells: list = field(default_factory=list)   # (x, y, z) of each slit's lowest block, set when built


@dataclass
class Windows:
    """The same number of windows in every wall, each one block wide or a
    pair; the storeys above the ground one may have a number or size of their own."""
    per_wall: int
    block: str | None     # None until the theme gives it; OPEN: an empty hole
    tall: int = 1         # blocks high, up from one block above the floor
    upstairs: dict = field(default_factory=dict)   # {'per_wall': 1, 'tall': 1}: above the ground storey
    wide: int = 1         # 2: a pair side by side
    cells: list = field(default_factory=list)   # (x, y, z) of each window's lowest blocks, set when built
    walls: dict = field(default_factory=dict)   # {'front': 2, ...}: a wall's own number, over per_wall
    holes: list = field(default_factory=list)   # (x, y, z) of every block of an open window, set when built
    arched: bool | None = None   # a pointed arch in each window's top row
    arch: str = ''        # the arch's stairs block, set when laid out
    at: dict = field(default_factory=dict)     # {'front': [3, 8]}: a wall's windows at these blocks from the box's front left corner
    rows: dict = field(default_factory=dict)   # {'left': [4, 11], 'towers': [15]}: at these rows up from the walking level, not storey by storey
    up: int = 1           # rows from the storey's walking level to a window's lowest block
    columns: bool = False # the front's windows between the patio's columns (into `at` when built)
    slits: bool = False   # the towers' windows at rows are slits, one block wide
    wall_slits: list = field(default_factory=list)   # [Slits]: slits of their own in the box's walls
    heights: dict = field(default_factory=dict)   # (x, y, z) of each window's lowest block -> how tall, set when built
    shutters: tuple = ()  # (wood, walls): open trapdoors either side of each ground-storey window in those walls
    by_stairs: bool = False   # 'behind the stairs too': a window may open beside a stair
    sills: tuple = ()     # (wood, walls): a slab under each ground-storey window in those walls, outside
    pentice: tuple = ()   # (block, wall, brackets): a slab roof along that wall over its ground-storey openings
    lintel: tuple = ()    # (block, wall): one beam over all that wall's ground-storey openings
    wide_at: dict = field(default_factory=dict)   # {'left': 2}: a wall's own width on the ground storey

    def of(self, storey, what, wall=None):
        """Storey `storey`'s 'per_wall', 'tall' or 'wide' (a wall's own width
        on the ground storey, `2 wide on each side`, when `wall` is given)."""
        if what == 'wide' and wall and not storey and wall in self.wide_at:
            return self.wide_at[wall]
        return self.upstairs.get(what, getattr(self, what)) if storey else getattr(self, what)

    def count(self, storey, wall, placed=True):
        """How many windows go in a wall ('front', 'wing back', ...) on a storey:
        its own number (or how many blocks it is placed at; not `placed`, a
        tower's wall: those blocks are the box's, so passed over), else the
        number per wall, upstairs first when marked so (what upstairs doesn't
        say is as below); else none."""
        said = self._said(storey, wall, placed)
        return len(said) if isinstance(said, list) else said or 0

    def at_of(self, storey, wall):
        """The blocks a wall's windows are placed at on a storey ([3, 8]),
        upstairs first when marked so; None when they are spread."""
        said = self._said(storey, wall)
        return said if isinstance(said, list) else None

    def _said(self, storey, wall, placed=True):
        """What the line says of a wall on a storey: a number, or the blocks it is placed at."""
        up, none = self.upstairs, {}
        for said in ([up.get('walls', {}), up.get('at', {}) if placed else none, {wall: up.get('per_wall')}]
                     if storey else []) + [self.walls, self.at if placed else none, {wall: self.per_wall}]:
            if said.get(wall) is not None:
                return said[wall]
        return None




# ------------------------------------------------------------------ reading
def read_windows(src, n, value):
    """'2 per wall, glass panes, 2 tall, 2 wide' (any order; the block and
    the sizes may be left out: glass panes, 1 tall, 1 wide) -> Windows. A
    number or size marked 'upstairs' is for the storeys above the ground one."""
    example = 'windows: 2 per wall, glass panes, 2 tall, 2 wide'
    _no_round_arch(src, n, re.sub(r'\ball\s+round\b', '', value), 'windows: 2 per wall, 3 tall, 2 wide, arched')
    value = _join_lists(value)
    arched, value = _flag(src, n, value, ARCHED)
    by_stairs, value = _flag(src, n, value, ('behind the stairs too', 'behind the stairs', 'over the stairs too'))
    count = _number(r'(\d+)\s+(?:windows?\s+)?(?:per|in each|each)\s+wall')
    ground, upstairs, rest, dress = {}, {}, [], {}
    for p in _phrases(value):
        if m := re.fullmatch(r'(?:an? )?(?:pentice(?: of)? (.+?)|(.+?) pentice) (?:at|along|on) the (front|back|left|right)'
                             r'(?: wall)?( over the door)?(?: on (.+?) brackets)?', p):
            dress['pentice'] = (_block(src, n, m[1] or m[2]), m[3], m[5] and _block(src, n, m[5]), bool(m[4]))
            continue
        if m := re.fullmatch(r'(?:an? )?(?:lintel(?: of)? (.+?)|(.+?) lintel) (?:across|along|at|on|over) the '
                             r'(front|back|left|right)(?: wall)?', p):
            dress['lintel'] = (_block(src, n, m[1] or m[2]), m[3])
            continue
        if m := re.fullmatch(r'(shutters|sills)(?: of)? (.+?)(?: (?:at|on|in) (?:the )?(.+))?', p):
            dress[m[1]] = _dress(src, n, m[1], m[2], m[3] or 'all round')
            last = m[1]
            continue
        if dress and re.sub(r'^(?:at |on |in )?(?:the )?', '', p) in DRESS:   # 'sills of oak at the sides and back'
            wood, walls = dress[last]
            more = DRESS[re.sub(r'^(?:at |on |in )?(?:the )?', '', p)]
            dress[last] = (wood, walls + tuple(k for k in more if k not in walls))
            continue
        if re.search(r'\b(downstairs|ground (floor|storey))\b', p):
            _err(src, n, "what isn't marked 'upstairs' is for the ground storey: write it like "
                         "'windows: 2 per wall, 1 per wall upstairs'")
        up = re.fullmatch(r'upstairs:? (.+)|(.+) upstairs|upstairs', p)
        q, into = (up[1] or up[2] or '', upstairs) if up else (p, ground)
        if re.fullmatch(r'\d+\s+(?:windows?\s+)?(?:per|a|each)\s+side', q):
            _err(src, n, "for the side walls, write '2 on each side'; for every wall, '2 per wall'")
        if _placed(src, n, p, q, into, bool(up)):
            continue
        q = re.sub(r'^(?:no|none)(?:\s+windows?)?\s+(?=at |on |in )', '0 ', q)   # 'none at the front': 0
        each = re.fullmatch(r'(\d+)\s+(?:windows?\s+)?(?:at|on|in)\s+(?:the\s+)?(front|back|left|right|each side|'
                            r'both sides|sides)(?:\s+(?:walls?|sides?))?', q)
        for wall in (['left', 'right'] if each and 'side' in each[2] else [each[2]] if each else []):
            if wall in into.setdefault('walls', {}) or wall in into.get('at', {}):
                _err(src, n, f"'{p}': the {wall} is already given: say each wall once, like "
                             f"'windows: 2 at the front, 3 at the back, 2 on each side'")
            into['walls'][wall] = int(each[1])
        if each:
            continue
        if (w_ := re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+wide\s+(?:at|on|in)\s+(?:the\s+)?(front|back|left|right|each '
                               r'side|both sides|sides)', q)) and not up:   # '2 wide on each side': those walls' own
            for wall in (['left', 'right'] if 'side' in w_[2] else [w_[2]]):
                into.setdefault('wide_at', {})[wall] = int(w_[1])
            if int(w_[1]) not in (1, 2):
                _err(src, n, f"a window is 1 or 2 wide (a pair), not {w_[1]}: write it like '{example}'")
            continue
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(tall|high|wide|across|up)', q)
        what, got = (('wide' if m[2] in ('wide', 'across') else m[2] if m[2] == 'up' else 'tall'), int(m[1])) if m else \
            ('per_wall', count(q)) if up else (None, None)
        if up and (got is None or not got and what != "up"):
            _err(src, n, "upstairs, the windows can change how many, how tall and how wide: write it "
                         "like 'windows: 2 per wall, glass panes, 1 per wall upstairs'")
        if what in into:
            _err(src, n, f"'{p}' is extra: say it once, like '{example}'")
        if what == 'wide' and got not in (1, 2):
            _err(src, n, f"a window is 1 or 2 wide (a pair), not {got}: write it like '{example}'")
        if m and not got and not (up and what == "up") or q in ('tall', 'high'):
            _err(src, n, f"how tall, in blocks? Write it like '{example}'")
        if re.fullmatch(r'(double|paired|in pairs|pairs?)( (of )?windows?)?', p):
            _err(src, n, f"for paired windows, say how wide, like '{example}'")
        if what:
            into[what] = got
        else:
            rest.append(p)
    if any(p in OPEN_SAME_AS for p in rest) and len([p for p in rest if not count(p)]) > 1:
        _err(src, n, "an open window has no block: keep 'open' or the block, like 'windows: 2 per wall, open'")
    if 'not open' in rest:
        _err(src, n, "'open' stands in place of the windows' block: for glass, write the block, "
                     "like 'windows: 2 per wall, glass panes'")
    per_wall, block = _parts(src, n, ', '.join(rest), count, example)
    if not per_wall and not ground.get('walls') and not ground.get('at') and not ground.get('rows') \
            and not ground.get('columns') and not ground.get('wall_slits'):
        _err(src, n, "how many on the ground storey? Write it like 'windows: 2 per wall, 1 per wall upstairs'"
             if upstairs else "how many? Write it like 'windows: 2 per wall'")
    if ground.get('slits') and 'towers' not in ground.get('rows', {}):
        _err(src, n, "slits go in the towers at rows: write it like 'windows: 2 per wall, slits in the towers "
                     "at rows 4, 9 and 14'")
    for wall in ground.get('rows', {}):
        if wall in upstairs.get('at', {}) or wall in upstairs.get('walls', {}):
            _err(src, n, f"the {wall}'s windows are at rows, not storey by storey: leave out what the "
                         f"{wall} has upstairs")
    if ground.get('up', 1) < 1 or upstairs.get('up', 1) < 0:
        _err(src, n, "a window starts 1 row up from the floor or more (upstairs, a loft's, 0 up: level with "
                     "its floor): write it like 'windows: 2 per wall, 2 up'")
    return Windows(per_wall, window_block(src, n, block), ground.get('tall', 1), upstairs,
                   ground.get('wide', 1), walls=ground.get('walls', {}), arched=arched,
                   at=ground.get('at', {}), rows=ground.get('rows', {}), up=ground.get('up', 1),
                   columns=ground.get('columns', False), slits=ground.get('slits', False),
                   wall_slits=ground.get('wall_slits', []), shutters=dress.get('shutters', ()),
                   sills=dress.get('sills', ()), pentice=dress.get('pentice', ()), lintel=dress.get('lintel', ()),
                   wide_at=ground.get('wide_at', {}), by_stairs=bool(by_stairs))


DRESS = {'front': ('front',), 'back': ('back',), 'left': ('left',), 'right': ('right',),
         'sides': ('left', 'right'), 'each side': ('left', 'right'), 'both sides': ('left', 'right'),
         'all round': ('front', 'back', 'left', 'right'), 'every wall': ('front', 'back', 'left', 'right')}


def _dress(src, n, kind, words, where):
    """'shutters oak at the front', 'sills of oak slab at the sides and back',
    'sills of polished diorite at the front' -> (the block, the walls): the
    shutters' trapdoor; a sill's slab, or the block set in the wall."""
    if kind == 'shutters':
        piece = _block(src, n, words).removesuffix('_planks').removesuffix('_trapdoor') + '_trapdoor'
        if piece not in PALETTE:
            _err(src, n, f"there is no {piece.replace('_', ' ')} for the shutters: name a wood, like "
                         f"'shutters of oak at the front'")
    else:
        piece = _block(src, n, words)
    walls = []
    for part in re.split(r'\s*(?:\band\b|&)\s*', where):
        part = re.sub(r'^(?:the )', '', part.strip()).removesuffix(' walls').removesuffix(' wall')
        if part not in DRESS:
            _err(src, n, f"'{part}': {kind} go at the front, back, left, right, sides or all round, like "
                         f"'{kind} of oak at the sides and back'")
        walls += [k for k in DRESS[part] if k not in walls]
    return piece, tuple(walls)


def _openings(w, box, wall, below):
    """(x, y, z) of each opening in a wall's run between its corners under
    row `below`: a hole, a door, a window's glass or bars."""
    z_or_x = {'front': box.z0, 'back': box.z1, 'left': box.x0, 'right': box.x1}[wall]
    run = [(a, z_or_x) for a in range(box.x0 + 1, box.x1)] if wall in ('front', 'back') else \
        [(z_or_x, a) for a in range(box.z0 + 1, box.z1)]
    out = []
    for x, z in run:
        for y in range(box.base, below):
            b = w.get(x, y, z)
            if b is None or b.name.endswith(('_door', '_pane', 'glass')) or b.name == 'iron_bars':
                out.append((x, y, z))
    return out


def dress_front(w, box, windows):
    """A wall's lintel and pentice over its ground-storey openings: the
    lintel a beam of its block from the first opening to the last, a row over
    the highest; the pentice a row of slabs a block out along the whole wall
    at that row, an upside-down stair of the brackets' block under each end."""
    upper = box.storey_base(1) if box.storeys > 1 else box.top + 1
    out = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
    toward = {'front': '+z', 'back': '-z', 'left': '+x', 'right': '-x'}
    for kind in ('lintel', 'pentice'):
        got = getattr(windows, kind)
        if not got:
            continue
        holes = _openings(w, box, got[1], upper)
        if not holes:
            raise MasonError(f"windows: the {kind} goes over the {got[1]} wall's openings: it has none")
        y = max(h[1] for h in holes) + 1
        along = 'x' if got[1] in ('front', 'back') else 'z'
        if kind == 'lintel':
            a0, a1 = (min(h[0 if along == 'x' else 2] for h in holes), max(h[0 if along == 'x' else 2] for h in holes))
            for a in range(a0, a1 + 1):
                x, z = (a, holes[0][2]) if along == 'x' else (holes[0][0], a)
                w.put(x, y, z, got[0], axis=along)
            continue
        ox, oz = out[got[1]]
        slab = STAIRS_FOR.get(got[0], '').replace('_stairs', '_slab')
        slab = slab if slab in PALETTE else got[0]
        a0, a1 = (box.x0, box.x1) if along == 'x' else (box.z0, box.z1)
        door = [h for h in holes if w.get(*h) and w.get(*h).name.endswith('_door')]
        if got[3] and not door:
            raise MasonError(f"windows: the pentice over the door: there is no door in the {got[1]} wall")
        if got[3]:                                      # a door hood: the door and a block either side
            k = 0 if along == 'x' else 2
            a0, a1 = min(h[k] for h in door) - 1, max(h[k] for h in door) + 1
        for a in range(a0, a1 + 1):
            x, z = (a, {'front': box.z0, 'back': box.z1}[got[1]]) if along == 'x' else \
                ({'left': box.x0, 'right': box.x1}[got[1]], a)
            if w.get(x + ox, y, z + oz) is None:
                w.put(x + ox, y, z + oz, slab, **({'half': 'bottom'} if slab.endswith('_slab') else {}))
            if got[2] and a in (a0, a1):
                st = STAIRS_FOR.get(got[2], got[2])
                way = toward[got[1]] if not got[3] else \
                    {('x', a0): '-x', ('x', a1): '+x', ('z', a0): '-z', ('z', a1): '+z'}[(along, a)]   # a hood's: out
                w.put(x + ox, y - 1, z + oz, st, facing=way, half='top')


def dress_windows(w, box, windows):
    """The shutters and sills of the ground storey's windows in the walls
    they are asked for: an open trapdoor against the wall either side of
    each window (of a pair, either side of both), its full height; under it a
    sill, a slab outside the wall in the top half of the row under the window
    (only where nothing is), or a full block in the wall there."""
    out = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
    toward = {'front': '+z', 'back': '-z', 'left': '+x', 'right': '-x'}
    upper = box.storey_base(1) if box.storeys > 1 else box.top + 1
    cells = {c for c in windows.cells if c[1] < upper}
    for kind in ('shutters', 'sills'):
        if not getattr(windows, kind):
            continue
        piece, walls = getattr(windows, kind)
        for x, y, z in sorted(cells):
            wall = 'front' if z == box.z0 else 'back' if z == box.z1 else 'left' if x == box.x0 else \
                'right' if x == box.x1 else None
            if wall not in walls:
                continue
            ox, oz = out[wall]
            ax, az = (1, 0) if wall in ('front', 'back') else (0, 1)
            if kind == 'sills' and PALETTE[piece].shape == 'slab':
                if w.get(x + ox, y - 1, z + oz) is None:
                    w.put(x + ox, y - 1, z + oz, piece, half='top')
                continue
            if kind == 'sills':                         # a block in the wall under the window
                w.put(x, y - 1, z, piece)
                continue
            for side in (-1, 1):
                nx, nz = x + ax * side, z + az * side
                if (nx, y, nz) in cells:                # the other pane of a pair
                    continue
                for yy in range(y, y + windows.heights.get((x, y, z), windows.of(0, 'tall'))):
                    if w.get(nx + ox, yy, nz + oz) is None:
                        w.put(nx + ox, yy, nz + oz, piece, facing=toward[wall], half='bottom', open=True)


LIST = r'\d+(?:\s*(?:,\s*and|,|\band\b)\s*\d+)*'
WALLS = r'front|back|left|right|each side|both sides|sides|each wall|every wall|all walls|towers?'


def _join_lists(value):
    """'front at 3, 5 and 8' -> 'front at 3+5+8': a list of blocks or rows
    kept as one part of the line (its commas and 'and' are its own)."""
    return re.sub(rf'\b(at(?:\s+rows?)?)\s+({LIST})(?=\s*(?:,|$|\bat\s+rows?\b|\bupstairs\b))',
                  lambda m: f"{m[1]} {'+'.join(re.findall(r'[0-9]+', m[2]))}", value)


SLIT_WALLS = r'front|back|left|right|each side|both sides|sides|each wall|every wall|all walls'
SLIT_EXAMPLE = 'open slits 3 tall in the front at 4, 8, 15 and 19 at rows 6, 12 and 18'


def _wall_slits(src, n, p, q, into, up):
    """A part that cuts slits of their own in the box's walls:
    '[open] slits [3 tall] in the front at 4+8 at rows 6+12' ('on each
    side', 'all round', 'in each wall'), into `into['wall_slits']`; whether
    it was one. Slits in the towers are _placed's."""
    m = re.fullmatch(rf'(open\s+)?(?:arrow\s+)?slits?(?:\s+(\d+)(?:\s+blocks?)?\s+(?:tall|high))?\s+'
                     rf'(?:(?:in|on)\s+(?:the\s+)?(towers?|{SLIT_WALLS})(?:\s+walls?)?|(all\s+(?:a)?round))'
                     rf'(?:\s+at\s+([0-9+]+))?(?:\s+at\s+rows?\s+([0-9+]+))?', q)
    if not m or m[3] in ('tower', 'towers') and not m[1] and not m[2]:
        return False
    opened, tall, wall, spots, rows = bool(m[1]), m[2], m[3] or 'all round', m[5], m[6]
    if wall in ('tower', 'towers'):
        _err(src, n, f"'{p}': a tower's slits are of the windows' block and as tall as the windows upstairs so "
                     f"far: write it like 'slits in the towers at rows 4, 9 and 14'")
    if up:
        _err(src, n, f"'{p}': slits are at their rows on every storey: leave out 'upstairs'")
    if tall is not None and int(tall) < 1:
        _err(src, n, f"'{p}': how tall, in blocks? Write it like '{SLIT_EXAMPLE}'")
    if not spots or not rows:
        _err(src, n, f"'{p}': say where along the wall and at which rows, like '{SLIT_EXAMPLE}'")
    nums = [int(k) for k in spots.split('+')]
    if len(set(nums)) < len(nums):
        _err(src, n, f"'{p}': a block is said twice")
    sides = (['front', 'back', 'left', 'right'] if 'wall' in wall or 'round' in wall else
             ['left', 'right'] if 'side' in wall else [wall])
    high = int(tall) if tall else 2                     # a slit as tall as the windows: 2 rows at least

    def span(rs, h):
        return {r + k for r in rs for k in range(h)}
    these = span([int(k) for k in rows.split('+')], high)
    for side in sides:                                  # a wall's slits again at other rows: another tier's
        if any(s.wall == side and these & span(s.rows, s.tall or 2) for s in into.get('wall_slits', [])):
            _err(src, n, f"'{p}': the {side}'s slits at these rows are already given: say each wall's slits at a "
                         f"row once, like '{SLIT_EXAMPLE}'")
        into.setdefault('wall_slits', []).append(
            Slits(side, nums, [int(k) for k in rows.split('+')], int(tall) if tall else None, opened))
    return True


def _placed(src, n, p, q, into, up):
    """A part that places a wall's windows (`q`, the part `p` less 'upstairs'):
    'front at 3+8' (blocks from the box's front left corner, along the
    wall), 'left at rows 4+11' (rows up from the walking level), both
    ('front at 3+8 at rows 1+9'), 'between the columns' (the front's, in
    the patio's columns' gaps) and 'slits in the towers at rows 15+21' ->
    into `into`; whether it was one."""
    if _wall_slits(src, n, p, q, into, up):
        return True
    m = re.fullmatch(rf'(slits?\s+)?(?:(?:in|on)\s+)?(?:the\s+)?(?:({WALLS})(?:\s+walls?)?\s+)?(?:windows?\s+)?'
                     rf'(?:(?:at|from)\s+([0-9+]+)|(between (?:the )?columns))?(?:\s*at\s+rows?\s+([0-9+]+))?', q)
    if not m or not (m[3] or m[4] or m[5]):
        return False
    slits, wall, spots, cols, rows = m[1], m[2] or ('front' if m[4] else ''), m[3], m[4], m[5]
    wall = 'towers' if wall in ('tower', 'towers') else wall
    if slits and wall != 'towers':
        _err(src, n, f"'{p}': slits go in the towers at rows, or in a wall at blocks and rows: write it like "
                     f"'slits in the towers at rows 4, 9 and 14' or '{SLIT_EXAMPLE}'")
    if not wall:
        _err(src, n, f"'{p}': which wall? Write it like 'windows: front at 3 and 8, back at 5'")
    if wall == 'towers' and (spots or cols or not rows):
        _err(src, n, f"'{p}': a tower's windows go in the middle of its outer faces, at rows: write it like "
                     f"'windows: 2 per wall, slits in the towers at rows 4, 9 and 14'")
    if cols and wall != 'front':
        _err(src, n, f"'{p}': the columns stand in front of the front wall: write it like "
                     f"'windows: between the columns'")
    if rows and up:
        _err(src, n, f"'{p}': windows at rows are at those rows on every storey: leave out 'upstairs'")
    for side in (['front', 'back', 'left', 'right'] if 'wall' in wall else ['left', 'right'] if 'side' in wall
                 else [wall]):
        placed = side in into.get('walls', {}) or side in into.get('at', {})
        if (spots or cols) and placed or rows and side in into.get('rows', {}):
            _err(src, n, f"'{p}': the {side} is already given: say each wall once, like "
                         f"'windows: front at 3 and 8, back at 5'")
        nums = lambda said: [int(k) for k in said.split('+')]   # noqa: E731
        if spots:
            into.setdefault('at', {})[side] = nums(spots)
            if len(set(nums(spots))) < len(nums(spots)):
                _err(src, n, f"'{p}': a block is said twice")
        if cols:
            into['columns'] = True
            into.setdefault('at', {})['front'] = []      # filled in when built, from the columns
        if rows:
            into.setdefault('rows', {})[side] = nums(rows)
    if slits:
        into['slits'] = True
    return True


def window_block(src, n, words):
    """A window's block in plain words ('glass panes'), or 'open' (no
    glass, an empty hole) -> its palette name or OPEN; nothing: None."""
    return OPEN if words in OPEN_SAME_AS else _block(src, n, words)


# ------------------------------------------------------------------ building
def build_windows(src, roof_line, w, box, windows, doors, fire, ch, wing, stairs, roof, fail, dormers=(), beside=(),
                  patio=(None, None), warn=None):
    """Check the windows fit the storeys, work out what each storey keeps
    clear of (`doors` and `fire`: (x, y, z) of each door's lower half and
    the hearth's fire), which of the box's wall is hidden behind a lower
    wing's roof or a tower outside (`beside`), and where a half storey has no wall, then put the windows
    in (see _windows_in)."""
    if windows.upstairs and box.storeys < 2:
        fail('windows', "there is no upstairs: add 'storeys: 2'")
    full = range(box.storeys - bool(box.upper))         # a half storey's windows may reach into a gable
    tall = max([windows.of(s, 'tall') for s in full])
    up = max([windows.of(s, 'tall') + windows.of(s, 'up') for s in full])
    low = min(box.height, wing.box.height) if wing else box.height   # a lower wing's walls too
    if tall >= low:                                 # a row of wall under each, from the floor
        fail('windows', f'a window {tall} tall needs a storey at least {tall + 1} tall: '
                        f'windows start 1 block above the floor')
    if up > low:
        fail('windows', f'a window {up - tall} up and {tall} tall needs a storey at least {up} tall: '
                        f'make it less tall or less far up')
    if windows.columns:                             # the front's, in the gaps between the patio's columns
        windows.at['front'] = between_columns(box, windows, patio[0], patio[1], doors, fail)
    stack = ch.against if ch else []                # the wall the chimney stands against
    keep = [(x, z) for x, _, z in doors + fire]
    if windows.upstairs:                            # upstairs: clear of its own doors and the chimney
        up_keep = [(x, z) for x, y, z in doors if y > box.base] + stack
    hidden = {}                                     # a cell a window can't use -> what is there
    if wing and wing.box.storeys < box.storeys and roof:   # the box's wall behind a lower wing's roof
        scratch, shared, out = World(), box.x1 if wing.right else box.x0, 1 if wing.right else -1
        build_wing_roof(src, roof_line, scratch, box, wing, roof)
        cells = {(x, y, box.z1) for (x, y, z), _ in scratch.items() if z in (box.z1, box.z1 + 1)} if wing.cross else \
            {(shared, y, z) for (x, y, z), _ in scratch.items() if x == shared + out}
        hidden.update(dict.fromkeys(cells, "the wing's roof"))
    if box.upper:                                   # the half storey: its knee wall, and a gable over it
        hidden.update(dict.fromkeys(above_the_walls(box, roof, dormers, wing), 'the roof (no wall there)'))
    hidden.update(dict.fromkeys(beside, 'the tower beside it'))
    if ch and (ch.wide > 1 or ch.inside):           # no window opens onto a wide stack or a breast
        hidden.update(dict.fromkeys({(x, y, z) for x, z in stack for y in range(box.base, box.top + 1)},
                                    'the chimney'))
    on = [[(x, z) for x, y, z in doors + fire if box.storey_base(k) <= y < box.storey_base(k) + box.height_of(k)]
          + (stack if k else []) for k in range(box.storeys)]   # placed windows: what is on that storey
    _windows_in(w, box, windows, keep, wing, stairs, up_keep if windows.upstairs else keep, hidden, fail, on, warn)
    if windows.wall_slits:                          # beside the windows, after them
        slits_in(w, box, windows, wing, fail)
    dress_windows(w, box, windows)
    dress_front(w, box, windows)


def slits_in(w, box, windows, wing, fail):
    """Each wall's slits of their own (`windows.wall_slits`): a block wide,
    at the blocks the line says (counted along the wall from the box's front
    left corner, as a placed window's) and the rows (up from the walking
    level to each slit's lowest block), on whatever storey's wall is there,
    as tall as the line says (else as that storey's windows), open or of the
    windows' block. Cut into the face as a window is, so thicker walls and
    recessed panels carry them through. One off the wall's run between its
    corners, across a floor, or into a window, a door or the hearth is a
    mistake."""
    glass = {(x, yy, z) for (x, y, z) in windows.cells for yy in range(y, y + windows.heights.get((x, y, z), 1))}
    walls = {box.walls, box.upstairs, box.foot} - {''}
    for sl in windows.wall_slits:
        along = sl.wall in ('front', 'back')
        for row in sl.rows:
            y = box.base + row
            s = next((k for k in range(box.storeys) if box.storey_base(k) <= y < box.storey_base(k) + box.height_of(k)),
                     None)
            if s is None:
                fail('windows', f"the {sl.wall} slits at row {row} are in a floor or over the walls: move them")
            tall = sl.tall or windows.of(s, 'tall')
            lo, hi = box.storey_base(s) - box.base, box.storey_base(s) - box.base + box.height_of(s) - 1
            if row + tall - 1 > hi:
                fail('windows', f"the {sl.wall} slits at row {row}, {tall} tall, run into the floor over them: that "
                                f"storey's rows are {lo} to {hi}, so start them at row {hi - tall + 1} or lower")
            side = box.storey_box(s)
            fixed = {'front': side.z0, 'back': side.z1, 'left': side.x0, 'right': side.x1}[sl.wall]
            face = set(_face(box, s, sl.wall, wing))
            run = sorted((x - box.x0) if along else (z - box.z0) for x, z in face) or [0]
            for k in sl.at:
                x, z = (box.x0 + k, fixed) if along else (fixed, box.z0 + k)
                if (x, z) not in face:
                    fail('windows', f"the {sl.wall} slit at {k} is off the wall's run between its corners on the "
                                    f"storey of row {row}, {run[0]} to {run[-1]} blocks from the "
                                    f"{'left' if along else 'front'} corner: move it")
                for yy in range(y, y + tall):
                    here = w.get(x, yy, z)
                    if (x, yy, z) in glass or here is None or here.name not in walls:
                        what = 'a window' if (x, yy, z) in glass or here is None else \
                            'a door' if here.name.endswith('_door') else f"the {here.name.replace('_', ' ')}"
                        fail('windows', f"the {sl.wall} slit at {k}, row {row}, runs into {what} at y = {yy}: "
                                        f"move the slit" + (f", or place the {sl.wall}'s windows clear of it, like "
                                                            f"'windows: {sl.wall} at 6 and 17, ...'"
                                                            if what == 'a window' else ''))
                dx, dz = {'front': (0, 1), 'back': (0, -1), 'left': (1, 0), 'right': (-1, 0)}[sl.wall]
                inside = [(x + dx * d, yy, z + dz * d) for d in range(1, box.wall_thick) for yy in range(y, y + tall)]
                stop = next((c for c in inside if w.get(*c) is not None), None) if sl.open else None
                if stop:                                # (a ladder's backing in a thick wall)
                    sx, sy, sz = stop
                    back = w.get(sx + dx, sy, sz + dz)
                    fail('windows', f"the {sl.wall} slit at {k}, row {row}, is shut inside the wall by the "
                                    f"{w.get(*stop).name.replace('_', ' ')} at y = {sy}"
                                    + (f", behind the {back.name.replace('_', ' ')}" if back else '') + ": move it")
                for yy in range(y, y + tall):
                    _glaze(w, x, yy, z, OPEN if sl.open else windows.block, 'x' if along else 'z')
                sl.cells.append((x, y, z))


def between_columns(box, windows, patio, gap, doors, fail):
    """The front's windows in the gaps between the patio's columns (or
    posts), each in its gap's middle (the lower x when it can't be), but
    the gap the front door is in -> [blocks from the box's front left corner]."""
    xs = patio_post_xs(patio, gap) if patio and patio.side == 'front' and patio.roofed else []
    if len(xs) < 2:
        fail('windows', "there are no columns to put the windows between: add a roofed patio on columns, like "
                        "'patio: front, 2 deep, roofed flat, 6 polished diorite columns'")
    wide = windows.of(0, 'wide')
    door_xs = {x for x, _, z in doors if z == box.z0}
    out = []
    for a, b in zip(xs, xs[1:]):
        gap = range(a + 1, b)
        if len(gap) < wide or door_xs & set(gap):
            continue
        out.append(a + 1 + (len(gap) - wide) // 2 - box.x0)
    return out


def above_the_walls(box, roof, dormers, wing):
    """The half storey's wall cells a window can't use: any with no wall
    over it, so on the knee wall's top row and above it every one but a
    gable's, filled up under the roof (the wing has none); and all of a
    wall with dormers (`dormers`: the walls' names), its windows upstairs."""
    scratch, s = World(), box.storeys - 1
    if roof:
        build_roof(scratch, box, dataclasses.replace(roof))
    high = max([y for (_, y, _), _ in scratch.items()] + [box.top])
    walls = _walls(box.storey_box(s), [], None) + ([('wing', c, a) for _, c, a in _walls(wing.box, [], None)]
                                                   if wing else [])
    return {(x, y, z) for name, cells, _ in walls for x, z in cells for y in range(box.storey_base(s), high + 1)
            if name in dormers or y >= box.top and (name == 'wing' or
                                                    getattr(scratch.get(x, y + 1, z), 'name', '') != box.walls_of(s))}


def _windows_in(w, box, windows, keep, wing, stairs, up_keep, hidden=(), fail=None, on=None, warn=None):
    """The same number of windows in each outside wall of the box and its
    wing, from one block up from the floor (a one-block window is level
    with the top of the door) up as tall as they are, spread evenly; a wall too short for that many gets as many as fit. The
    corners, each of `keep` (a door or hearth, (x, z)) and the blocks either
    side of it are left as wall, and so is a window that would open onto a
    stair just inside it. Each storey gets the same windows, one above the
    other, unless the windows upstairs are set apart: then the storeys above
    keep clear of `up_keep` (their own doors and a chimney) instead. Above
    a lower wing, the wall the box shares with it is an outside wall: it gets
    windows, but not where they would be `hidden` behind the wing's roof."""
    keeps = [keep if not s else up_keep for s in range(box.storeys)]
    walls = []                                          # [storey][(name, cells, axis)]
    for s in range(box.storeys):
        winged = wing and s < wing.box.storeys          # the side shared with the wing: shut
        mine = _walls(box.storey_box(s), keeps[s], wing.side if winged and not wing.cross else None)
        if winged and wing.cross:                       # the back wall but the wing's stretch, a block beside it
            mine = [(n, [(x, z) for x, z in c if n != 'back' or not wing.box.x0 - 1 <= x <= wing.box.x1 + 1], a)
                    for n, c, a in mine]
        walls.append(mine + ([('wing ' + n, c, a) for n, c, a in _walls(wing.box, keeps[s], wing.joined)]
                             if winged else []))
    names = list(dict.fromkeys(n for ws in walls for n, _, _ in ws))   # each wall, each storey up
    on_stairs = set(stairs.cells) if stairs else set()
    hidden = hidden if isinstance(hidden, dict) else dict.fromkeys(hidden, 'another part')

    def blocked(pane, rows):                            # what a window there would open onto, or None
        low = list(rows)[1:] if stairs and not stairs.winding else []   # a straight flight's stair beside
        if not windows.by_stairs and on_stairs & {(x + dx, yy, z + dz) for x, z in pane for yy in low or rows   # the bottom row may pass it
                        for dx, dz in OUT.values()}:
            return 'the stairs'
        return next((hidden[c] for c in ((x, yy, z) for x, z in pane for yy in rows) if c in hidden), None)
    for name in names:
        if name in windows.rows:                        # at rows up from the walking level, not storey by storey
            _at_rows(w, box, windows, name, walls, on, wing, blocked, fail)
            continue
        said = name in windows.walls or name in windows.at   # a wall the line names: its windows must appear
        if said and (warn or fail) and windows.count(0, name) and not any(name in [n for n, _, _ in ws] for ws in walls):
            (warn or fail)('windows', f"the {name} wall's windows have no wall to go in: it is shared with the wing on "
                            f"every storey; leave them out, like 'windows: {{{name}: none}}'")
        before, spread_left = len(windows.cells), []
        for s in range(box.storeys):
            if name not in [n for n, _, _ in walls[s]]:
                continue
            _, cells, axis = next(wall for wall in walls[s] if wall[0] == name)
            if windows.at_of(s, name) is not None:      # at the blocks the line says
                left = _panes(w, windows, s, _spots(box, windows, s, name, on[s], wing, fail), axis,
                              box.storey_base(s) + windows.of(s, 'up'), blocked)
                if left and s == 0 and fail:
                    _left_out(box, name, left, fail, placed=True)
                continue
            spread_left += _spread(w, windows, s, name, cells, axis, box.storey_base(s) + windows.of(s, 'up'),
                                   blocked)
        if said and fail and windows.at_of(0, name) is None and windows.count(0, name) and \
                len(windows.cells) == before:          # asked for, and on no storey at all
            _left_out(box, name, spread_left, warn or fail, placed=False)


def _left_out(box, name, left, fail, placed):
    """A window the line asks for that can't go in, naming the window and
    the part in the way: one placed at a block stops the build (`fail`); a
    wall's spread windows that go in on no storey are a warning (`fail` is
    then the compiler's warn)."""
    along = name.removeprefix('wing ') in ('front', 'back')
    if placed:
        pane, why = left[0]
        k = (pane[0][0] - box.x0) if along else (pane[0][1] - box.z0)
        fail('windows', f"the {name} window at {k} would open onto {why}: move it, or leave it out")
    why = left[0][1] if left else "the wall's corners, doors and hearth (no room between them)"
    fail('windows', f"the {name} wall's windows can't go in: {why} is in the way of each; move that, "
                    f"or leave them out, like 'windows: {{{name}: none}}'")


def _face(box, s, name, wing):
    """Storey s's wall `name` between its corners, doors and all -> [(x, z)];
    a wall shared with the wing on that storey, or its stretch, left out."""
    winged = wing and s < wing.box.storeys
    got = dict((n, c) for n, c, _ in _walls(box.storey_box(s), [], wing.side if winged and not wing.cross else None))
    cells = got.get(name, [])
    if winged and wing.cross and name == 'back':
        cells = [(x, z) for x, z in cells if not wing.box.x0 - 1 <= x <= wing.box.x1 + 1]
    return cells


def _spots(box, windows, s, name, keep, wing, fail, at=None):
    """The panes of storey s's windows in wall `name` at the blocks the line
    says (counted along it from the box's front left corner: x along the
    front and back, z along the sides; a pair's lower block) -> [[(x, z)]].
    One on a door or hearth is left out; one off the wall is a mistake."""
    at = windows.at_of(s, name) if at is None else at
    wide, face = windows.of(s, 'wide', name), set(_face(box, s, name, wing))
    along, side = name in ('front', 'back'), box.storey_box(s)
    fixed = {'front': side.z0, 'back': side.z1, 'left': side.x0, 'right': side.x1}[name]   # its storey's wall line
    panes = []
    for k in at:
        pane = [((box.x0 + k + i, fixed) if along else (fixed, box.z0 + k + i)) for i in range(wide)]
        run = sorted((x - box.x0) if along else (z - box.z0) for x, z in _face(box, 0, name, wing)) or [0]
        if not all(c in face for c in pane) and (s == 0 or not 0 < k and k + wide < (box.width if along else box.depth)):
            fail('windows', f"the {name} window at {k} is off the wall's run between its corners, "
                            f"{run[0]} to {run[-1] - wide + 1} blocks from the {'left' if along else 'front'} "
                            f"corner: move it")
        if not all(c in face for c in pane):
            continue                                    # (upstairs, a wall set back past it)
        if any((x, z) in keep for x, z in pane):
            if s == 0:
                fail('windows', f"the {name} window at {k} is where a door or the hearth is: move it, or "
                                f"say it upstairs, like 'windows: {name} at {k} upstairs'")
            continue                                    # (upstairs, the chimney's stack)
        panes.append(pane)
    return panes


def _at_rows(w, box, windows, name, walls, on, wing, blocked, fail):
    """Wall `name`'s windows at the rows the line says, each counted up from
    the walking level (0) to its lowest block, on whatever storey's wall is
    there: at the blocks the line says, else spread (the wall's number, or
    one in its middle)."""
    for row in windows.rows[name]:
        y = box.base + row
        s = next((k for k in range(box.storeys) if box.storey_base(k) <= y < box.storey_base(k) + box.height_of(k)),
                 None)
        if s is None:
            fail('windows', f"the {name} window at row {row} is in a floor or over the walls: move it")
        lo, hi, tall = box.storey_base(s) - box.base, box.storey_base(s) - box.base + box.height_of(s) - 1, \
            windows.of(s, 'tall')
        if row + tall - 1 > hi:
            fail('windows', f"the {name} window at row {row}, {tall} tall, runs into the floor over it: that "
                            f"storey's rows are {lo} to {hi}, so start it at row {hi - tall + 1} or lower")
        if name not in [n for n, _, _ in walls[s]]:
            continue
        _, cells, axis = next(wall for wall in walls[s] if wall[0] == name)
        if windows.at_of(0, name) is not None and name in ('front', 'back', 'left', 'right'):
            _panes(w, windows, s, _spots(box, windows, s, name, on[s], wing, fail, windows.at_of(0, name)),
                   axis, y, blocked)
        else:                                           # clear of a door or hearth on that storey only
            cells = [(x, z) for x, z in _face(box, s, name, wing)
                     if all(max(abs(x - dx), abs(z - dz)) > 1 for dx, dz in on[s])]
            _spread(w, windows, s, name, cells, axis, y, blocked, windows.count(0, name) or 1)


def open_holes(w, windows):
    """Take out anything built into an open window after it (a gable
    filled up under the roof): it stays an empty hole."""
    for cell in windows.holes:
        w.remove(*cell)
