"""The word `tower house:`: a tall stone tower house of storeys on floor
slabs under a steep crow-stepped roof, a building of its own kind, with its
`corner turrets:`, `chimney stack:` and `switchback stair:` lines.

    tower house: 8 wide, 10 deep, 4 storeys of 6 rows, floors 2 thick, stone bricks floors,
                 stone under smooth stone ground floor, polished diorite quoins 3 rows long and short,
                 deepslate brick stairs corbels under a polished diorite crown 2 rows,
                 windows 2 tall from row 1, slits on the ground storey, door at the front,
                 chiseled stone bricks lintel, torches either side of the door,
                 red banners 3 under the top, crow-stepped roof front to back, garret windows in the gables
    corner turrets: front left and front right and back left, 3 wide, 6 tall, 3 under the top, oak fence finials
    chimney stack: right wall, 2 wide, stone brick slab caps, campfire in pale oak trapdoors, hay under the fire
    switchback stair: 5 long at 6 and 7 from front from 1 from left, floor landing at the left end,
                      polished andesite stairs treads, polished andesite landings,
                      stone brick wall rails, spruce fence rails upstairs

The tower (`8 wide, 10 deep`) stands where `at:` puts it: walls 1 thick of
the walls line's block, `4 storeys of 6 rows`, a slab `2 thick` of the
`floors` block under every storey above the ground one, the top storey's
slab the walls' deck (the garret's floor); a ground floor of its own over
the inside, its top at the walking level (the first block under the
second). A course of the theme's foot at the walking level. `quoins` of
the block up each corner, `3 rows` a course, `long and short` (the corner
and a block beside it along each wall in turn) up to under the `crown`:
the walls' top `2 rows` of that block, on a ring of upside-down `corbels`
one out under it. Windows of the theme's glass `2 tall from row 1` on every
storey above the ground one: in the front and back walls 2 in from each
corner, in the side walls either side of the chimney breast's place (the
middle of the right wall); on the ground storey open `slits` in their
place in the side walls. The theme's door, a pair `at the front` in the
middle under a `lintel`, `torches either side` of it a row over the door;
two `banners` on the front's middle, `3 under the top`. The roof: a steep
gable (two rows up for each one in) of the theme's roof `front to back`,
its gable ends of the walls' block, `crow-stepped` up each gable, and
`garret windows` two wide in the middle of each gable.

`corner turrets`: on the corners named, a square turret `3 wide` corbelled out
over the corner (its inside corner over the tower's corner block), `6
tall` from `3 under the top` of the walls, on a ring of the crown's
corbels with a walls' block under its inner corner, its top rows of the
crown's block, a glass pane in its front and its left face, and a steep
spire of the theme's roof, a `finial` of the block named on its tip.

`chimney stack`: the stack `2 wide` against the `right wall`'s middle,
from over the walls up through the roof to a row over the ridge, of the
walls' block, a slab `cap` on each column; `campfire in pale oak
trapdoors` lights a campfire on the first column in its cap's place, open
trapdoors round it where nothing solid stands, `hay under the fire` a
hay bale under it where the stack's blocks hide it on every side.

`switchback stair`: a stair up a 2-wide loop of cells `5 long` `at 6 and
7 from front`, counted from the inside's front-left corner, every storey
one lap: from the `floor landing at the left end` 3 treads up to the right
along the front lane, a 2-cell landing across the right end at floor +3,
3 treads back along the back lane, the top one set in the next floor;
the floors cut open over it, two rows clear over every step, a full
`landing` block under the landings between floors; `rails` round the
openings on the ground floor and the treads high over it, `upstairs` the
upper floors' own.

Places are the site's; the rooms' things are `furniture:` lines, counted
from the inside of the tower's front-left corner, `on storey 2` and up
(the garret `on storey 5`).
"""
import re
from dataclasses import dataclass

from ..palette import PALETTE, STAIRS_FOR
from .reading import _block, _err, _phrases

EXAMPLE = 'tower house: 8 wide, 10 deep, 4 storeys of 6 rows, floors 2 thick'
WORDS = ('theme', 'site', 'yard', 'at', 'tower house', 'corner turrets', 'chimney stack', 'switchback stair', 'walls',
         'furniture')
CORNERS = ('front left', 'front right', 'back left', 'back right')
H4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIR_OF = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


@dataclass
class TowerHouse:
    wide: int = 0
    deep: int = 0
    storeys: int = 4
    rows: int = 6
    slab: int = 2
    floor: str = 'stone_bricks'
    ground: tuple = ()                 # (under, top) of the ground floor; () none
    quoins: str = 'polished_diorite'
    quoin_rows: int = 3
    corbels: str = 'deepslate_brick_stairs'
    crown: str = 'polished_diorite'
    crown_rows: int = 2
    win_tall: int = 2
    win_up: int = 1
    slits: bool = False
    lintel: str = 'chiseled_stone_bricks'
    torches: bool = False
    banners: str = ''
    banner_down: int = 3
    crow: bool = False
    axis: str = 'z'
    garret_windows: bool = False


@dataclass
class Turrets:
    corners: tuple = ()
    wide: int = 3
    tall: int = 6
    down: int = 3
    finial: str = 'oak_fence'


@dataclass
class Stack:
    wall: str = 'right'
    wide: int = 2
    cap: str = 'stone_brick_slab'
    trapdoor: str = ''
    hay: bool = False


@dataclass
class Switchback:
    long: int = 5
    lanes: tuple = (6, 7)
    left: int = 1
    tread: str = 'polished_andesite_stairs'
    landing: str = 'polished_andesite'
    rail: str = 'stone_brick_wall'
    rail_up: str = 'spruce_fence'


def _read(src, n, value, word, table, example):
    for p in _phrases(value.replace(' and ', ' & ')):
        p = p.replace(' & ', ' and ')
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def _stairs(src, n, s):
    b = _block(src, n, s)
    return b if b.endswith('_stairs') else STAIRS_FOR[b]


def read_tower_house(src, n, value):
    t = TowerHouse()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a tower house', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'(\d+) storeys of (\d+) rows', lambda g: put(storeys=int(g[1]), rows=int(g[2]))),
        (r'floors (\d+) thick', lambda g: put(slab=int(g[1]))),
        (r'(.+?) under (.+?) ground floor', lambda g: put(ground=(b(g[1]), b(g[2])))),
        (r'(.+?) floors', lambda g: put(floor=b(g[1]))),
        (r'(.+?) quoins (\d+) rows long and short', lambda g: put(quoins=b(g[1]), quoin_rows=int(g[2]))),
        (r'(.+?) corbels under an? (.+?) crown (\d+) rows',
         lambda g: put(corbels=_stairs(src, n, g[1]), crown=b(g[2]), crown_rows=int(g[3]))),
        (r'windows (\d+) tall from row (\d+)', lambda g: put(win_tall=int(g[1]), win_up=int(g[2]))),
        (r'slits on the ground storey', lambda g: put(slits=True)),
        (r'door at the front', lambda g: None),
        (r'(.+?) lintel', lambda g: put(lintel=b(g[1]))),
        (r'torches either side of the door', lambda g: put(torches=True)),
        (r'(.+?) banners (\d+) under the top', lambda g: put(banners=b(g[1] + ' banner'), banner_down=int(g[2]))),
        (r'crow-stepped roof (front to back|left to right)',
         lambda g: put(crow=True, axis='z' if g[1] == 'front to back' else 'x')),
        (r'garret windows in the gables', lambda g: put(garret_windows=True)),
    ], EXAMPLE)
    if not (t.wide and t.deep):
        _err(src, n, f"say how wide and deep the tower is, like '{EXAMPLE}'")
    if t.slab != 2:
        _err(src, n, 'a tower house\'s floors are 2 thick: the slab rows under each storey')
    return t


def read_turrets(src, n, value):
    t = Turrets()
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    corner = '(?:front|back) (?:left|right)'
    _read(src, n, value, 'the turrets', [
        (rf'({corner}(?: and {corner})*)', lambda g: put(corners=tuple(g[1].split(' and ')))),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'(\d+) under the top', lambda g: put(down=int(g[1]))),
        (r'(.+?) finials', lambda g: put(finial=_block(src, n, g[1]))),
    ], 'turrets: front left and front right, 3 wide, 6 tall, 3 under the top')
    if not t.corners:
        _err(src, n, "say which corners carry a turret, like 'turrets: front left and back right'")
    return t


def read_chimney_stack(src, n, value):
    s = Stack()
    b = lambda v: _block(src, n, v)                     # noqa: E731
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a chimney stack', [
        (r'(right|left) wall', lambda g: put(wall=g[1])),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(.+?) caps', lambda g: put(cap=b(g[1]))),
        (r'campfire in (.+?) trapdoors', lambda g: put(trapdoor=b(g[1] + ' trapdoor'))),
        (r'hay under the fire', lambda g: put(hay=True)),
    ], 'chimney stack: right wall, 2 wide, stone brick slab caps')
    if s.wall != 'right':
        _err(src, n, "a tower house's chimney stack stands against its right wall so far")
    return s


def read_switchback(src, n, value):
    s = Switchback()
    b = lambda v: _block(src, n, v)                     # noqa: E731
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a switchback stair', [
        (r'(\d+) long at (\d+) and (\d+) from front from (\d+) from left',
         lambda g: put(long=int(g[1]), lanes=(int(g[2]), int(g[3])), left=int(g[4]))),
        (r'floor landing at the left end', lambda g: None),
        (r'(.+?) treads', lambda g: put(tread=_stairs(src, n, g[1]))),
        (r'(.+?) landings', lambda g: put(landing=b(g[1]))),
        (r'(.+?) rails upstairs', lambda g: put(rail_up=b(g[1]))),
        (r'(.+?) rails', lambda g: put(rail=b(g[1]))),
    ], 'switchback stair: 5 long at 6 and 7 from front from 1 from left')
    if s.lanes[1] != s.lanes[0] + 1 or s.long < 3:
        _err(src, n, 'a switchback runs up two lanes side by side (6 and 7 from front), 3 or more long')
    return s


# ---------------------------------------------------------------- drawing
class _Canvas:
    """Puts parts by role (R: role -> block) in the site's frame."""

    def __init__(self, w, roles):
        self.w, self.R = w, roles

    def put(self, x, y, z, role, **props):
        self.w.put(x, y, z, self.R.get(role, role), **props)

    def get(self, x, y, z):
        return self.w.get(x, y, z)

    def is_role(self, x, y, z, role):
        b = self.w.get(x, y, z)
        return b is not None and b.name == self.R.get(role, role)

    def remove(self, x, y, z):
        self.w.blocks.pop((x, y, z), None)

    def fill(self, x0, y0, z0, x1, y1, z1, role, **props):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.put(x, y, z, role, **props)

    def clear(self, x0, y0, z0, x1, y1, z1):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.remove(x, y, z)


def _perimeter(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]


def _shell(c, x0, x1, z0, z1, y0, y1, role='wall'):
    """Hollow walls y0..y1 under a solid deck at y1."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or y in (y0, y1) or z in (z0, z1):
                    c.put(x, y, z, role)
    if x1 - x0 >= 2 and z1 - z0 >= 2 and y1 - y0 >= 1:
        c.clear(x0 + 1, y0, z0 + 1, x1 - 1, y1 - 1, z1 - 1)
    c.fill(x0, y1, z0, x1, y1, z1, role)


def _course(c, x0, x1, z0, z1, y, role, skip_taken=True):
    """A ring of upside-down stairs one out of a rectangle (corbels)."""
    ring = [(x, z0 - 1, '+z') for x in range(x0 - 1, x1 + 2)] + [(x, z1 + 1, '-z') for x in range(x0 - 1, x1 + 2)] + \
           [(x0 - 1, z, '+x') for z in range(z0, z1 + 1)] + [(x1 + 1, z, '-x') for z in range(z0, z1 + 1)]
    for x, z, f in ring:
        if skip_taken and c.get(x, y, z) is not None:
            continue
        c.put(x, y, z, role, facing=f, half='top')


def _spire(c, x0, x1, z0, z1, y):
    """A steep pyramid of the roof, each ring twice (castle_site.spire)."""
    yy = y
    while x1 - x0 >= 2 and z1 - z0 >= 2:
        for k in range(2):
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    edge = x in (x0, x1) or z in (z0, z1)
                    if edge and k == 1:
                        f = '+z' if z == z0 else '-z' if z == z1 else '+x' if x == x0 else '-x'
                        c.put(x, yy, z, 'roof_stairs', facing=f)
                    else:
                        c.put(x, yy, z, 'roof')
            yy += 1
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    c.fill(x0, yy, z0, x1, yy, z1, 'roof')
    c.put((x0 + x1) // 2, yy + 1, (z0 + z1) // 2, 'finial')
    return yy + 1


def _turret(c, x0, z0, y0, size, h, crown_rows):
    x1, z1 = x0 + size - 1, z0 + size - 1
    _course(c, x0 + 1, x1 - 1, z0 + 1, z1 - 1, y0 - 1, 'corbel', skip_taken=False)
    c.put(x0 + 1, y0 - 1, z0 + 1, 'wall')
    _shell(c, x0, x1, z0, z1, y0, y0 + h - 1)
    for y in range(y0 + h - crown_rows, y0 + h):
        for x, z in _perimeter(x0, x1, z0, z1):
            c.put(x, y, z, 'crown')
    c.put(x0 + 1, y0 + 2, z0, 'glass')
    c.put(x0, y0 + 2, z0 + 1, 'glass', axis='z')
    _spire(c, x0 - 1, x1 + 1, z0 - 1, z1 + 1, y0 + h)


def _steep_gable(c, x0, x1, z0, z1, y, axis, crow):
    """A steep roof over x0..x1, z0..z1 from y, its ridge along `axis`, the
    gable ends of the walls (kit.steep_gable, no eaves or verge) -> the row
    over the ridge."""
    if axis == 'x':
        lo, hi, a0, a1 = z0, z1, x0, x1
        at = lambda u, yy, v: (v, yy, u)                # noqa: E731
        up, dn = '+z', '-z'
    else:
        lo, hi, a0, a1 = x0, x1, z0, z1
        at = lambda u, yy, v: (u, yy, v)                # noqa: E731
        up, dn = '+x', '-x'
    top = y
    for i in range(0, (hi - lo) // 2 + 1):
        lft, rgt = lo + i, hi - i
        if lft > rgt:
            break
        for yy, stair_row in ((y + 2 * i, False), (y + 2 * i + 1, True)):
            top = max(top, yy + 1)
            for v in range(a0, a1 + 1):
                for u, f in ((lft, up), (rgt, dn)):
                    if v in (a0, a1):
                        c.put(*at(u, yy, v), 'wall')
                    elif lft == rgt or not stair_row:
                        c.put(*at(u, yy, v), 'roof')
                    else:
                        c.put(*at(u, yy, v), 'roof_stairs', facing=f)
                if v in (a0, a1):
                    for u in range(max(lft + 1, lo), min(rgt - 1, hi) + 1):
                        c.put(*at(u, yy, v), 'wall')
    if crow:
        for v in (a0, a1):
            for u in range(lo, hi + 1):
                yy = y + 2 * min(u - lo, hi - u) + 2
                if yy <= top:
                    c.put(*at(u, yy, v), 'wall')
    return top


def _solid(b):
    d = b is not None and PALETTE.get(b.name)
    return bool(d) and d.shape == 'full' and d.opaque


def _stack(c, cells, y0, y1, st):
    """The chimney stack's columns y0..y1, a cap over each, and its fire."""
    for x, z in cells:
        c.fill(x, y0, z, x, y1, z, 'wall')
        c.put(x, y1 + 1, z, 'cap')
    if not st.trapdoor:
        return None
    (x, z), top = cells[0], y1 + 1
    under = c.get(x, top - 1, z)
    c.put(x, top, z, 'campfire', lit=True, facing='-z')
    if st.hay and _solid(under) and all(_solid(c.get(x + dx, top - 1, z + dz)) for dx, dz in H4):
        c.put(x, top - 1, z, 'hay_block', axis='y')
    for dx, dz in H4:
        b = c.get(x + dx, top, z + dz)
        if b is not None and (_solid(b) or not b.name.endswith('_slab')):
            if not _solid(b):                          # a roof stair: the stack's block
                c.put(x + dx, top, z + dz, 'wall')
            continue
        c.put(x + dx, top, z + dz, st.trapdoor, facing=DIR_OF[(-dx, -dz)], half='bottom', open=True)
    return (x, top, z)


# ---------------------------------------------------------------- the switchback
def _step_dir(a, b):
    return DIR_OF[(b[0] - a[0], b[1] - a[1])]


def _nb(cell):
    return [(cell[0] + dx, cell[1] + dz) for dx, dz in H4]


def stair_path(cycle, start, floors):
    """[(cell, walking y, kind)] round the loop from `start` up to the top
    floor (parts.landing_stair_path): a corner cell is walked level with the
    cell before it, every other cell rises 1 (a tread); kind 'land<k>' a cell
    walked flat on floor k, 'turn' a landing between floors, 'step' a tread."""
    n = len(cycle)
    turns = {i for i in range(n) if _step_dir(cycle[i - 1], cycle[i]) != _step_dir(cycle[i], cycle[(i + 1) % n])}
    level = {F: k for k, F in enumerate(floors)}
    i, s = start, floors[0]
    out = [(cycle[i % n], s, 'land0')]
    while s < floors[-1] or out[-1][2] == 'step':
        i += 1
        turn = i % n in turns
        if not turn:
            s += 1
        out.append((cycle[i % n], s, 'step' if not turn else f'land{level[s]}' if s in level else 'turn'))
    return out


def _holes(c, path, F):
    return {cell for cell, _, _ in path if c.get(cell[0], F - 1, cell[1]) is None}


def build_switchback(c, st, x0, z0, floors, interior, storey):
    """The treads, landings, openings and rails (parts.landing_stair) -> the path."""
    lx, (fz, bz) = x0 + 1 + st.left, (z0 + 1 + st.lanes[0], z0 + 1 + st.lanes[1])
    front = [(lx + i, fz) for i in range(st.long)]
    back = [(lx + i, bz) for i in range(st.long)][::-1]
    cycle = front + back
    path = stair_path(cycle, len(cycle) - 2, floors)    # from the back lane's cell by the left end
    for (cell, s, kind), nxt in zip(path, path[1:] + [None]):
        if kind == 'step':
            c.put(cell[0], s - 1, cell[1], 'tread', facing=_step_dir(cell, nxt[0]))
        elif kind == 'turn':
            c.put(cell[0], s - 1, cell[1], 'landing')
    for cell, s, kind in path:                          # two rows clear over every step
        for y in (s, s + 1):
            if c.get(cell[0], y, cell[1]) is not None and not c.is_role(cell[0], y, cell[1], 'tread'):
                c.remove(cell[0], y, cell[1])
    support = {(cell, s - 1) for cell, s, _ in path}
    cells = {cell for cell, _, _ in path}
    for F in floors[1:]:                                # a floor 2 thick or open
        for cell in cells:
            have = [y for y in (F - 2, F - 1) if c.get(cell[0], y, cell[1]) is not None]
            if len(have) == 1 and (cell, have[0]) not in support and not c.is_role(cell[0], have[0], cell[1], 'tread'):
                c.remove(cell[0], have[0], cell[1])
    n = len(floors) - 1
    for k, F in enumerate(floors):                      # the rails
        skip = cells if k < n else _holes(c, path, F)
        room = [q for q in interior if q not in skip]
        land = [q for q, s, kind in path if kind == f'land{k}']
        exits = {e for q in land for e in _nb(q)}
        danger = (_holes(c, path, F) if k > 0 else set()) | {q for q, s, kind in path
                                                            if not kind.startswith('land') and F + 2 <= s < F + storey}
        for x, z in room:
            if (x, z) not in exits and (x, z) not in land and any(q in danger for q in _nb((x, z))) \
                    and c.get(x, F, z) is None:
                c.put(x, F, z, 'rail' if k == 0 else 'rail_up')
    return path


# ---------------------------------------------------------------- the tower
def build(w, box, t, turrets, stack, stair, roles):
    """Lay the tower house in `w` -> its cells, for labels and checks."""
    c = _Canvas(w, roles)
    W, D, n, S = t.wide, t.deep, t.storeys, t.rows
    x0, z0 = box.x0, box.z0
    x1, z1 = x0 + W - 1, z0 + D - 1
    top = n * S - 1
    CR, QR = t.crown_rows, t.quoin_rows
    _shell(c, x0, x1, z0, z1, 0, top)
    for k in range(1, n + 1):                                # the floor slabs
        for y in (k * S - 2, k * S - 1):
            c.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'floor')
    if t.ground:                                             # the ground storey's own floor
        c.fill(x0 + 1, -2, z0 + 1, x1 - 1, -2, z1 - 1, t.ground[0])
        c.fill(x0 + 1, -1, z0 + 1, x1 - 1, -1, z1 - 1, t.ground[1])
    for x, z in _perimeter(x0, x1, z0, z1):                  # the foot
        if c.is_role(x, 0, z, 'wall'):
            c.put(x, 0, z, 'base')
    for i, x in enumerate((x0, x1)):                         # quoins, long and short
        for j, z in enumerate((z0, z1)):
            dx, dz = (1 if i == 0 else -1), (1 if j == 0 else -1)
            for y in range(1, top - CR):
                q2 = (x + dx, y, z) if (y // QR) % 2 == 0 else (x, y, z + dz)
                for q in ((x, y, z), q2):
                    c.put(*q, 'quoins')
    zc = z0 + D // 2                                         # the breast's place in the right wall
    chim_z = list(range(zc - stack.wide + 1, zc + 1)) if stack else [zc - 1, zc]
    side_z = (chim_z[0] - 1, chim_z[-1] + 1)
    xm = x0 + W // 2
    for k in range(1, n):
        y = k * S + t.win_up
        for x in (x0 + 2, x1 - 2):
            for zz in (z0, z1):
                for r in range(t.win_tall):
                    c.put(x, y + r, zz, 'glass', axis='x')
        for zz in side_z:
            for xx in (x0, x1):
                for r in range(t.win_tall):
                    c.put(xx, y + r, zz, 'glass', axis='z')
    if t.slits:
        for zz in side_z:
            for xx in (x0, x1):
                for r in range(t.win_tall):
                    c.remove(xx, t.win_up + r, zz)
    c.clear(xm - 1, 0, z0, xm, 1, z0)                        # the door pair
    for xx, hinge in ((xm - 1, 'left'), (xm, 'right')):
        for half, dy in (('lower', 0), ('upper', 1)):
            c.put(xx, dy, z0, 'door', facing='-z', hinge=hinge, open=False, half=half)
        c.put(xx, 2, z0, 'lintel')
    if t.torches:
        c.put(xm - 2, 2, z0 - 1, 'torch', wall='+z')
        c.put(xm + 1, 2, z0 - 1, 'torch', wall='+z')
    if turrets:
        feet = {'front left': (x0 - 1, z0 - 1), 'front right': (x1 - 1, z0 - 1),
                'back left': (x0 - 1, z1 - 1), 'back right': (x1 - 1, z1 - 1)}
        for corner in turrets.corners:
            _turret(c, *feet[corner], top - turrets.down, turrets.wide, turrets.tall, CR)
    _course(c, x0, x1, z0, z1, top - CR, 'corbel')           # the crown
    for y in range(top - CR + 1, top + 1):
        for x, z in _perimeter(x0, x1, z0, z1):
            if c.is_role(x, y, z, 'wall') or c.is_role(x, y, z, 'quoins'):
                c.put(x, y, z, 'crown')
    if t.banners:
        c.put(xm - 1, top - t.banner_down, z0 - 1, t.banners, wall='+z')
        c.put(xm, top - t.banner_down, z0 - 1, t.banners, wall='+z')
    ridge = _steep_gable(c, x0, x1, z0, z1, top + 1, t.axis, t.crow)
    if t.garret_windows:
        for v in ((z0, z1) if t.axis == 'z' else (x0,)):
            for u in ((xm - 1, xm) if t.axis == 'z' else (zc - 1, zc)):
                for r in range(t.win_tall):
                    if t.axis == 'z':
                        c.put(u, top + 2 + r, v, 'glass', axis='x')
                    else:
                        c.put(v, top + 2 + r, u, 'glass', axis='z')
    fire = None
    if stack:
        fire = _stack(c, [(x1 - 1, cz) for cz in chim_z], top + 1, ridge + 1, stack)
    floors = [k * S for k in range(n + 1)]
    interior = [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)]
    path = build_switchback(c, stair, x0, z0, floors, interior, S) if stair else []
    return dict(box=(x0, x1, z0, z1), top=top, ridge=ridge, door=(xm, 1, z0), chimney=(x1 - 1, chim_z[0], chim_z[-1]),
                fire=fire, floors=floors, stair=path, rooms=(x0 + 1, z0 + 1), side_z=side_z)
