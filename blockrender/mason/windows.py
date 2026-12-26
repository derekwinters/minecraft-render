"""The word `windows:`: the same windows in every outside wall.

`windows: 2 per wall, glass panes` spreads 2 windows evenly along every
outside wall of the box and its wing, on every storey, one above the
other; a wall too short for that many gets as many as fit. `2 tall` and
`2 wide` make each window taller or a pair of panes; `open` in place of
the block leaves each an empty hole, no glass; `arched` steps a pair's
top row in to a point. A number or size
marked `upstairs` is for the storeys above the ground one. Windows start
one block above the floor, keep a block of wall beside every corner, door
and hearth, and never open onto a stair or hide behind a lower wing's roof.
"""
import dataclasses
import re
from dataclasses import dataclass, field

from ..world import World
from .geometry import ARCHED, OPEN, _no_round_arch, _spread, _walls
from .reading import OUT, _block, _err, _flag, _number, _parts, _phrases

OPEN_SAME_AS = ('open', 'open holes', 'no glass', 'empty', 'air')   # an open hole: in place of the block
from .roof import build_roof
from .wing import build_wing_roof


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

    def of(self, storey, what):
        """Storey `storey`'s 'per_wall', 'tall' or 'wide'."""
        return self.upstairs.get(what, getattr(self, what)) if storey else getattr(self, what)

    def count(self, storey, wall):
        """How many windows go in a wall ('front', 'wing back', ...) on a storey:
        its own number, else the number per wall, upstairs first when marked
        so (what upstairs doesn't say is as below); else none."""
        for said in ([self.upstairs.get('walls', {}), {wall: self.upstairs.get('per_wall')}] if storey else []) + \
                [self.walls, {wall: self.per_wall}]:
            if said.get(wall) is not None:
                return said[wall]
        return 0


# ------------------------------------------------------------------ reading
def read_windows(src, n, value):
    """'2 per wall, glass panes, 2 tall, 2 wide' (any order; the block and
    the sizes may be left out: glass panes, 1 tall, 1 wide) -> Windows. A
    number or size marked 'upstairs' is for the storeys above the ground one."""
    example = 'windows: 2 per wall, glass panes, 2 tall, 2 wide'
    _no_round_arch(src, n, value, 'windows: 2 per wall, 3 tall, 2 wide, arched')
    arched, value = _flag(src, n, value, ARCHED)
    count = _number(r'(\d+)\s+(?:windows?\s+)?(?:per|in each|each)\s+wall')
    ground, upstairs, rest = {}, {}, []
    for p in _phrases(value):
        if re.search(r'\b(downstairs|ground (floor|storey))\b', p):
            _err(src, n, "what isn't marked 'upstairs' is for the ground storey: write it like "
                         "'windows: 2 per wall, 1 per wall upstairs'")
        up = re.fullmatch(r'upstairs:? (.+)|(.+) upstairs|upstairs', p)
        q, into = (up[1] or up[2] or '', upstairs) if up else (p, ground)
        if re.fullmatch(r'\d+\s+(?:windows?\s+)?(?:per|a|each)\s+side', q):
            _err(src, n, "for the side walls, write '2 on each side'; for every wall, '2 per wall'")
        q = re.sub(r'^(?:no|none)(?:\s+windows?)?\s+(?=at |on |in )', '0 ', q)   # 'none at the front': 0
        each = re.fullmatch(r'(\d+)\s+(?:windows?\s+)?(?:at|on|in)\s+(?:the\s+)?(front|back|left|right|each side|'
                            r'both sides|sides)(?:\s+(?:walls?|sides?))?', q)
        for wall in (['left', 'right'] if each and 'side' in each[2] else [each[2]] if each else []):
            if wall in into.setdefault('walls', {}):
                _err(src, n, f"'{p}': the {wall} is already given: say each wall once, like "
                             f"'windows: 2 at the front, 3 at the back, 2 on each side'")
            into['walls'][wall] = int(each[1])
        if each:
            continue
        m = re.fullmatch(r'(\d+)(?:\s+blocks?)?\s+(tall|high|wide|across)', q)
        what, got = (('wide' if m[2] in ('wide', 'across') else 'tall'), int(m[1])) if m else \
            ('per_wall', count(q)) if up else (None, None)
        if up and not got:
            _err(src, n, "upstairs, the windows can change how many, how tall and how wide: write it "
                         "like 'windows: 2 per wall, glass panes, 1 per wall upstairs'")
        if what in into:
            _err(src, n, f"'{p}' is extra: say it once, like '{example}'")
        if what == 'wide' and got not in (1, 2):
            _err(src, n, f"a window is 1 or 2 wide (a pair), not {got}: write it like '{example}'")
        if m and not got or q in ('tall', 'high'):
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
    if not per_wall and not ground.get('walls'):
        _err(src, n, "how many on the ground storey? Write it like 'windows: 2 per wall, 1 per wall upstairs'"
             if upstairs else "how many? Write it like 'windows: 2 per wall'")
    return Windows(per_wall, window_block(src, n, block), ground.get('tall', 1), upstairs,
                   ground.get('wide', 1), walls=ground.get('walls', {}), arched=arched)


def window_block(src, n, words):
    """A window's block in plain words ('glass panes'), or 'open' (no
    glass, an empty hole) -> its palette name or OPEN; nothing: None."""
    return OPEN if words in OPEN_SAME_AS else _block(src, n, words)


# ------------------------------------------------------------------ building
def build_windows(src, roof_line, w, box, windows, doors, fire, ch, wing, stairs, roof, fail, dormers=(), beside=()):
    """Check the windows fit the storeys, work out what each storey keeps
    clear of (`doors` and `fire`: (x, y, z) of each door's lower half and
    the hearth's fire), which of the box's wall is hidden behind a lower
    wing's roof or a tower outside (`beside`), and where a half storey has no wall, then put the windows
    in (see _windows_in)."""
    if windows.upstairs and box.storeys < 2:
        fail('windows', "there is no upstairs: add 'storeys: 2'")
    full = range(box.storeys - bool(box.upper))         # a half storey's windows may reach into a gable
    tall = max([windows.of(s, 'tall') for s in full])
    low = min(box.height, wing.box.height) if wing else box.height   # a lower wing's walls too
    if tall >= low:                                 # a row of wall under each, from the floor
        fail('windows', f'a window {tall} tall needs a storey at least {tall + 1} tall: '
                        f'windows start 1 block above the floor')
    stack = ch.against if ch else []                # the wall the chimney stands against
    keep = [(x, z) for x, _, z in doors + fire]
    if windows.upstairs:                            # upstairs: clear of its own doors and the chimney
        up_keep = [(x, z) for x, y, z in doors if y > box.base] + stack
    hidden = set()                                  # the box's wall behind a lower wing's roof
    if wing and wing.box.storeys < box.storeys and roof:
        scratch, shared, out = World(), box.x1 if wing.right else box.x0, 1 if wing.right else -1
        build_wing_roof(src, roof_line, scratch, box, wing, roof)
        hidden = {(x, y, box.z1) for (x, y, z), _ in scratch.items() if z in (box.z1, box.z1 + 1)} if wing.cross else \
            {(shared, y, z) for (x, y, z), _ in scratch.items() if x == shared + out}
    if box.upper:                                   # the half storey: its knee wall, and a gable over it
        hidden = set(hidden) | above_the_walls(box, roof, dormers, wing)
    hidden = set(hidden) | set(beside)
    if ch and (ch.wide > 1 or ch.inside):           # no window opens onto a wide stack or a breast
        hidden |= {(x, y, z) for x, z in stack for y in range(box.base, box.top + 1)}
    _windows_in(w, box, windows, keep, wing, stairs, up_keep if windows.upstairs else keep, hidden)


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


def _windows_in(w, box, windows, keep, wing, stairs, up_keep, hidden=()):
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
    for name in names:
        for s in range(box.storeys):
            if name not in [n for n, _, _ in walls[s]]:
                continue
            _, cells, axis = next(wall for wall in walls[s] if wall[0] == name)
            _spread(w, windows, s, name, cells, axis, box.storey_base(s) + 1, lambda pane, rows:
                    on_stairs & {(x + dx, yy, z + dz) for x, z in pane for yy in rows for dx, dz in OUT.values()}
                    or {(x, yy, z) for x, z in pane for yy in rows} & set(hidden))


def open_holes(w, windows):
    """Take out anything built into an open window after it (a gable
    filled up under the roof): it stays an empty hole."""
    for cell in windows.holes:
        w.remove(*cell)
