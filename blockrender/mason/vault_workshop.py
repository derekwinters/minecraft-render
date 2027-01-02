"""The vault workshop words: a one-storey stone workshop over a golem
storage vault under its whole plot.

    vault workshop: walls 4 tall, storey 6, door 2 wide at 7, windows 2 tall from row 1,
        front windows at 4 and 11, back windows at 4 and 7 and 8 and 11,
        left windows at 4 and 6, right windows at 5 and 10, tie beams at 5 and 10,
        lanterns at 8 and 12, eaves 1
    furnace bank: 4 furnaces at 4 from 8, fuel at 3, hand-over at 3 13, deposit barrel at 3 12
    golem vault: chests 3 high, with spacers, band 2 up, cornice 3 up, ...
    copper chest: at 2 13, facing front, golem at 3 12
    copper chest: at 6 3, facing back, golem at 6 4

Every place is counted from the site's front-left corner, x from the left
and z from the front. In place of `box:`, `vault workshop:` stands a
workshop in its `at:` square (`12 wide, 12 deep`): walls `4 tall` of the
theme's walls on a course of its foot, the trim's quoins at the corners, a
door `2 wide` in the front wall under the head block in a surround of the
trim with a torch either side, panes `2 tall from row 1` under a lintel of
the edge block in each wall at the places named (`back windows at 4 and 7`),
a steep gable of the theme's roof along x, its `eaves` over the front and
back, dark oak tie beams under its first row (`tie beams at 5 and 10`),
lanterns hung under them (`lanterns at 8 and 12`, the z of each). The
plot round it is the gravel lane, the floor spruce over the vault's
ceiling. The vault's walk is a `storey` under the workshop's.

`golem vault:` is the vault under the whole plot: a ring of the vault's
walls, its floor and ceiling slabs; chests `3 high` over a sunk strip, in
columns of 2 with a post between (`with spacers`), in a run along each wall
(`left run 3 to 10`: the row just inside the left wall, z 3 to 10; bay 1,
2, ... in the order the runs are named), posts at the corners and run ends,
a step up out of the strip at each place named; a `band` and a `cornice` up
from the walk on the ring; a `spine` of chests 2 high on both sides of a
core; the `vestibule`: its wall along a row, the stair beside it climbing
to the right then turning up under the workshop's back wall at `turning
at`, one iron door in the vestibule wall with a button either side; and
lanterns hung from the cornice. Each `copper chest:` line sets, bay by
bay in the order the runs are named, a copper chest, its golem, a hopper
column from the workshop's floor down into it and a deposit barrel over that (bay 1's column fed by the furnace bank instead).
Or one `copper column:` (copper_column.py, the greymantle vault rule) sets
the vault's one copper chest at the foot of a chest column, fed from
behind: its `line` starts at the cell the hand-over feeds, so the bank and
its deposit barrel feed it, and every run's chests are nearest it.

`furnace bank:` sets furnaces along x (`at 4 from 8`, z 8 on), each fed by a
hopper from a barrel over it and fuelled from the back (`fuel at 3`), their
output a line of hoppers in the floor slab to bay 1's column (`hand-over`),
and bay 1's deposit barrel in the room (`deposit barrel at`).
"""
import re
from dataclasses import dataclass, field

from ..world import site_ground
from .keep import _read
from .reading import _block, _err

WORKSHOP = 'vault workshop: walls 4 tall, storey 6, door 2 wide at 7, windows 2 tall from row 1'
BANK = 'furnace bank: 4 furnaces at 4 from 8, fuel at 3, hand-over at 3 13, deposit barrel at 3 12'
VAULT = 'golem vault: chests 3 high, with spacers, band 2 up, cornice 3 up, left run 3 to 10'
COPPER = 'copper chest: at 2 13, facing front, golem at 3 12'
WORDS = ('theme', 'site', 'yard', 'at', 'vault workshop', 'furnace bank', 'golem vault', 'copper chest',
         'copper column', 'furniture')
FACE = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
RUN = {'left': ('+x', '-x', (1, 0)), 'front': ('+z', '-z', (0, 1)),
       'right': ('-x', '+x', (-1, 0)), 'back': ('-z', '+z', (0, -1))}
LEFT_OF = {'+z': (-1, 0), '-z': (1, 0), '+x': (0, 1), '-x': (0, -1)}   # viewer facing that way
DIRN = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


@dataclass
class Workshop:
    wide: int = 12
    deep: int = 12
    tall: int = 4
    storey: int = 6
    door_wide: int = 2
    door_at: int = 7
    win_tall: int = 2
    win_up: int = 1
    windows: dict = field(default_factory=dict)   # side -> [places]
    ties: tuple = ()
    lanterns: tuple = ()
    eaves: int = 0
    torches: bool = False
    trim: str = 'polished_diorite'
    edge: str = 'deepslate_bricks'
    head: str = 'chiseled_stone_bricks'
    beam: str = 'dark_oak_log'
    floor: str = 'spruce_planks'
    rail: str = 'spruce_fence'


@dataclass
class Bank:
    count: int = 4
    at: int = 4
    start: int = 8
    fuel: int = 3
    handover: tuple = (3, 13)
    deposit: tuple = (3, 12)


@dataclass
class GolemVault:
    high: int = 3
    spacer: bool = False
    band_up: int = 2
    cornice_up: int = 3
    under: tuple = (1, 2, 14, 15)       # x0 z0 x1 z1: the floor the ceiling carries
    runs: list = field(default_factory=list)   # (side, a, b)
    corners: list = field(default_factory=list)
    ends: list = field(default_factory=list)
    steps: list = field(default_factory=list)  # ((x, z), facing)
    strip: tuple = (2, 13)
    spine: tuple = None                 # (mid z, x0, x1, high)
    holding: dict = field(default_factory=dict)   # a run's side -> its chests' items, column by column, bottom up
    spine_holding: dict = field(default_factory=dict)   # 'front' / 'back' -> the spine face's items, the same way
    vest_wall: tuple = (13, 1, 6)
    vest_stair: tuple = (14, 2, 6)
    turn: int = 7
    door: int = 1
    lanterns: list = field(default_factory=list)
    walls: str = 'deepslate_bricks'
    base: str = 'deepslate_tiles'
    slab: str = 'stone_bricks'
    floor: str = 'polished_deepslate'
    line: str = 'polished_diorite'
    frame: str = 'polished_diorite'
    trim: str = 'deepslate_tiles'
    stairs: str = 'polished_diorite_stairs'
    button: str = 'stone_button'


@dataclass
class Copper:
    x: int
    z: int
    facing: str
    golem: tuple


def _ints(s):
    return [int(v) for v in re.findall(r'-?\d+', s)]


def _pairs(s):
    v = _ints(s)
    return [(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)]


NUMS = r'([\d &and]+)'


def read_workshop(src, n, value):
    k = Workshop()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a vault workshop', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'walls (\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'storey (\d+)', lambda g: put(storey=int(g[1]))),
        (r'door (\d+) wide at (\d+)', lambda g: put(door_wide=int(g[1]), door_at=int(g[2]))),
        (r'windows (\d+) tall from row (\d+)', lambda g: put(win_tall=int(g[1]), win_up=int(g[2]))),
        (r'(front|back|left|right) windows at ' + NUMS, lambda g: k.windows.update({g[1]: _ints(g[2])})),
        (r'tie beams at ' + NUMS, lambda g: put(ties=tuple(_ints(g[1])))),
        (r'lanterns at ' + NUMS, lambda g: put(lanterns=tuple(_ints(g[1])))),
        (r'eaves (\d+)', lambda g: put(eaves=int(g[1]))),
        (r'torches by the door', lambda g: put(torches=True)),
        (r'(.+?) trim', lambda g: put(trim=b(g[1]))),
        (r'(.+?) lintels', lambda g: put(edge=b(g[1]))),
        (r'(.+?) door head', lambda g: put(head=b(g[1]))),
        (r'(.+?) beams', lambda g: put(beam=b(g[1]))),
        (r'(.+?) floor', lambda g: put(floor=b(g[1]))),
        (r'(.+?) rails', lambda g: put(rail=b(g[1]))),
    ], WORKSHOP)
    return k


def read_bank(src, n, value):
    k = Bank()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a furnace bank', [
        (r'(\d+) furnaces at (\d+) from (\d+)', lambda g: put(count=int(g[1]), at=int(g[2]), start=int(g[3]))),
        (r'fuel at (\d+)', lambda g: put(fuel=int(g[1]))),
        (r'hand-over at (\d+) (\d+)', lambda g: put(handover=(int(g[1]), int(g[2])))),
        (r'deposit barrel at (\d+) (\d+)', lambda g: put(deposit=(int(g[1]), int(g[2])))),
    ], BANK)
    return k


def _items(s):
    """'stone and spare and stone bricks' -> ['stone', None, 'stone_bricks']."""
    return [None if i.strip() == 'spare' else '_'.join(i.split()) for i in s.split(' and ')]


def read_vault(src, n, value):
    k = GolemVault()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731

    def run(g):
        k.runs.append((g[1], int(g[2]), int(g[3])))
        if g[4]:
            k.holding[g[1]] = _items(g[4])
    _read(src, n, value, 'a golem vault', [
        (r'chests (\d+) high', lambda g: put(high=int(g[1]))),
        (r'with spacers', lambda g: put(spacer=True)),
        (r'band (\d+) up', lambda g: put(band_up=int(g[1]))),
        (r'cornice (\d+) up', lambda g: put(cornice_up=int(g[1]))),
        (r'under the house from (\d+) (\d+) to (\d+) (\d+)', lambda g: put(under=tuple(int(g[i]) for i in range(1, 5)))),
        (r'(left|front|right|back) run (\d+) to (\d+)(?: holding (.+))?', lambda g: run(g)),
        (r'corner posts at ' + NUMS, lambda g: put(corners=_pairs(g[1]))),
        (r'end posts at ' + NUMS, lambda g: put(ends=_pairs(g[1]))),
        (r'steps at (.+)', lambda g: put(steps=[((int(a), int(c)), FACE[f]) for a, c, f in
                                                 re.findall(r'(\d+) (\d+) facing (front|back|left|right)', g[1])])),
        (r'strip (\d+) to (\d+)', lambda g: put(strip=(int(g[1]), int(g[2])))),
        (r'spine across (\d+) from front (\d+) to (\d+) (\d+) high',
         lambda g: put(spine=(int(g[1]), int(g[2]), int(g[3]), int(g[4])))),
        (r'spine (front|back) holding (.+)', lambda g: k.spine_holding.update({g[1]: _items(g[2])})),
        (r'vestibule wall (\d+) from front (\d+) to (\d+)', lambda g: put(vest_wall=(int(g[1]), int(g[2]), int(g[3])))),
        (r'vestibule stair (\d+) from front (\d+) to (\d+) turning at (\d+)',
         lambda g: put(vest_stair=(int(g[1]), int(g[2]), int(g[3])), turn=int(g[4]))),
        (r'iron door at (\d+)', lambda g: put(door=int(g[1]))),
        (r'lanterns at ' + NUMS, lambda g: put(lanterns=_pairs(g[1]))),
        (r'(.+?) walls', lambda g: put(walls=b(g[1]))),
    ], VAULT)
    if not k.runs:
        _err(src, n, f"say its chest runs, like '{VAULT}'")
    return k


def read_copper(src, n, value):
    got = {}
    _read(src, n, value, 'a copper chest', [
        (r'at (\d+) (\d+)', lambda g: got.update(at=(int(g[1]), int(g[2])))),
        (r'facing (front|back|left|right)', lambda g: got.update(facing=FACE[g[1]])),
        (r'golem at (\d+) (\d+)', lambda g: got.update(golem=(int(g[1]), int(g[2])))),
    ], COPPER)
    if len(got) < 3:
        _err(src, n, f"a copper chest is a place, a facing and its golem's place, like '{COPPER}'")
    return Copper(*got['at'], got['facing'], got['golem'])


class Canvas:
    """The few drawing calls the workshop needs, on a World, in the site's frame."""
    def __init__(self, w, roles):
        self.w, self.R = w, roles

    def put(self, x, y, z, role, **props):
        self.w.put(x, y, z, self.R.get(role, role), **props)

    def put_block(self, x, y, z, block, **props):
        self.w.put(x, y, z, block, **props)

    def door(self, x, y, z, role, facing='-z', hinge='left'):
        for half, dy in (('lower', 0), ('upper', 1)):
            self.put(x, y + dy, z, role, facing=facing, hinge=hinge, open=False, half=half)

    def get(self, x, y, z):
        return self.w.get(x, y, z)

    def is_role(self, x, y, z, role):
        b = self.w.get(x, y, z)
        return b is not None and b.name == self.R.get(role, role)

    def remove(self, x, y, z):
        self.w.remove(x, y, z)

    def fill(self, x0, y0, z0, x1, y1, z1, role, **props):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.put(x, y, z, role, **props)

    def clear(self, x0, y0, z0, x1, y1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.w.remove(x, y, z)


def columns(cells, spacer):
    """A straight run of cells -> (columns of 2, posts): with spacers a post
    between neighbouring columns and the cells left over at the ends."""
    n = len(cells)
    step = 3 if spacer else 2
    k = (n + 1) // 3 if spacer else n // 2
    used = 3 * k - 1 if spacer else 2 * k
    lead = (n - used) // 2
    cols, posts = [], []
    for i in range(k):
        j = lead + i * step
        cols.append(list(cells[j:j + 2]))
        if spacer and i < k - 1:
            posts.append(cells[j + 2])
    return cols, posts + list(cells[:lead]) + list(cells[lead + used:])


def _runs(v, w, d):
    out = []
    for bay, (side, a, b) in enumerate(v.runs, 1):
        face, wall, into = RUN[side]
        line = {'left': 1, 'front': 1, 'right': w - 2, 'back': d - 2}[side]
        rng = range(a, b + 1)
        cells = [(line, q) for q in rng] if side in ('left', 'right') else [(q, line) for q in rng]
        out.append(dict(bay=bay, cells=cells, face=face, wall=wall, into=into, side=side))
    return out


def _strip(v, runs, pillars):
    i0, i1 = v.strip
    vw, vu0, vu1 = v.vest_wall
    rows = {q for r in runs for q in r} | set(pillars)
    strip = set()
    for u, w_ in rows:
        for du, dv in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (u + du, w_ + dv)
            if i0 <= q[0] <= i1 and i0 <= q[1] <= i1 and q not in rows and not (q[0] <= vu1 and q[1] >= vw - 1):
                strip.add(q)
    strip |= {(i0, i0), (i1, i0), (i1, i1)}
    strip = {q for q in strip if q[0] in (i0, i1) or q[1] in (i0, i1)}
    return strip | {q for q, _ in v.steps}


def _column_items(items, cols, high, C, low):
    """A run's (or a spine face's) items, column by column in its cell order,
    each column's chests bottom up (the sunk row first when 3 high) ->
    {(column, y): item}."""
    rows = ([low] if high == 3 and low is not None else []) + [C, C + 1][:2 if high >= 2 else 1]
    it = iter(items)
    return {(tuple(cl), y): next(it, None) for cl in cols for y in rows}


def build_vault(c, v, coppers, w, d, C, column=None):
    """The vault's shell and its one room, walk at C -> the hopper column tops by bay
    (with a copper `column`, copper_column.py: bay 1's top is its line's first hopper)."""
    r0x, r1x, r0z, r1z = 0, w - 1, 0, d - 1
    for y in range(C - 2, -1):                                      # the ring
        role = 'vault_wall_base' if y == C else 'vault_wall'
        for az, ax in ((r0z, r0x), (r1z, r1x)):
            c.fill(r0x, y, az, r1x, y, az, role)
            c.fill(ax, y, r0z, ax, y, r1z, role)
    c.fill(r0x + 1, C - 2, r0z + 1, r1x - 1, C - 2, r1z - 1, 'vault_slab')
    c.fill(r0x + 1, C - 1, r0z + 1, r1x - 1, C - 1, r1z - 1, 'vault_floor')
    c.fill(r0x + 1, -2, r0z + 1, r1x - 1, -2, r1z - 1, 'vault_slab')
    fx0, fz0, fx1, fz1 = v.under
    c.fill(fx0, -1, fz0, fx1, -1, fz1, 'vault_floor')
    runs = _runs(v, w, d)
    pillars = [tuple(q) for q in v.corners] + [tuple(q) for q in v.ends]
    for r in runs:
        pillars += columns(r['cells'], v.spacer)[1]
    strip = _strip(v, [r['cells'] for r in runs], pillars) if v.high == 3 else set()
    vw, vu0, vu1 = v.vest_wall
    sv, su0, su1 = v.vest_stair
    high = v.high
    band, corn = C + v.band_up, C + v.cornice_up
    low = C - 1 if high == 3 else C
    solid = [(u, vw) for u in range(vu0, vu1 + 1)]
    for x, z in solid:                                              # the vestibule's wall
        for y in range(C, -2):
            c.put(x, y, z, 'vault_wall_base' if y == C else 'vault_wall')
    for y, role in ((band, 'vault_frame'), (corn, 'vault_trim')):
        for az, ax in ((r0z, r0x), (r1z, r1x)):
            c.fill(r0x + 1, y, az, r1x - 1, y, az, role)
            c.fill(ax, y, r0z + 1, ax, y, r1z - 1, role)
        for x, z in solid:
            c.put(x, y, z, role)
    for i, u in enumerate(range(su0, su1 + 1)):                     # the stair, solid under its treads
        y = C + i
        c.clear(u, y + 1, sv, u, -1, sv)
        c.put(u, y, sv, 'vault_stairs', facing='+x')
        for yy in range(C, y):
            c.put(u, yy, sv, 'vault_wall')
    du = v.door                                                     # the iron door and its buttons
    c.clear(du, C, vw, du, C + 1, vw)
    c.door(du, C, vw, 'iron_door', facing='+z', hinge='left')
    c.put(du, C + 2, vw - 1, 'vault_button', facing='+z')
    c.put(du, C + 1, sv, 'vault_button', facing='-x')
    runs2 = []
    for r in runs:
        cols, pil = columns(r['cells'], v.spacer)
        runs2.append(dict(r, cols=cols))
    if high == 3:                                                   # the sunk strip
        rows = {q for r in runs for q in r['cells']} | set(pillars)
        for u, w_ in strip | rows:
            c.remove(u, C - 1, w_)
            c.put(u, C - 2, w_, 'vault_floor_line' if (u, w_) in strip else 'vault_floor')
            c.put(u, C - 3, w_, 'vault_slab')
        for q, f in v.steps:
            c.put(q[0], C - 1, q[1], 'vault_stairs', facing=f)
    for u, w_ in pillars:
        for y in range(low, corn + 1):
            c.put(u, y, w_, 'vault_trim')
    labelled = bool(v.holding or v.spine_holding)                  # item frames with icons, else open frames

    def frame(x, y, z, wall, item, open_facing):
        if labelled:
            c.put_block(x, y, z, 'item_frame', wall=wall, item=item)
        else:
            c.put_block(x, y, z, 'item_frame', open=True, facing=open_facing)
    cu = {i: (cp.x, cp.z) for i, cp in enumerate(coppers, 1)}
    for r in runs2:                                                 # the chests, nearest the copper chest first
        cx, cz = (column.fed or column.cells[0]) if column else cu[r['bay']]
        order = sorted(r['cols'], key=lambda cl: abs((cl[0][0] + cl[1][0]) / 2 - cx) +
                       abs((cl[0][1] + cl[1][1]) / 2 - cz))
        lx, lz = LEFT_OF[r['wall']]
        seq = [(cl, y) for cl in order for y in (C, C + 1)]
        if high == 3:
            seq += [(cl, low) for cl in order]
        items = _column_items(v.holding.get(r['side'], ()), r['cols'], high, C, low)
        for cl, y in seq:
            for u, w_ in cl:
                c.put_block(u, y, w_, 'chest', facing=r['face'])
            left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
            if y == C:
                fa, fy, ff = left, band, r['wall']
            elif y == C + 1:
                fa, fy, ff = right, band, r['wall']
            else:
                fa = (left[0] + r['into'][0], left[1] + r['into'][1])
                fy, ff = low, DIRN[r['into']]
            frame(fa[0], fy, fa[1], r['wall'], items.get((tuple(cl), y)), ff)
    if v.spine:                                                     # the spine, chests both sides
        vm, u0, u1, sh = v.spine
        for y in range(C, band + 1):
            for u in range(u0, u1 + 1):
                c.put(u, y, vm, 'vault_frame' if y == band else 'vault_wall')
        for line, face, ff, side in ((vm - 1, '-z', '+z', 'front'), (vm + 1, '+z', '-z', 'back')):
            cols, pil = columns([(u, line) for u in range(u0, u1 + 1)], v.spacer)
            items = _column_items(v.spine_holding.get(side, ()), cols, sh, C, None)
            for q in pil:
                for y in range(C, band + 1):
                    c.put(q[0], y, q[1], 'vault_trim')
            lx, lz = LEFT_OF[ff]
            for cl in cols:
                left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
                for y, fa in ((C, left), (C + 1, right))[:sh]:
                    for a, bb in cl:
                        c.put_block(a, y, bb, 'chest', facing=face)
                    frame(fa[0], band, fa[1], ff, items.get((tuple(cl), y)), ff)
    tops = {}
    for bay, cp in enumerate(coppers, 1):                           # copper chest, hopper column, golem
        c.put_block(cp.x, C, cp.z, 'copper_chest', facing=cp.facing)
        for y in range(-1, C, -1):
            c.put_block(cp.x, y, cp.z, 'hopper', facing='-y')
        tops[bay] = (cp.x, -1, cp.z)
        if bay != 1:                                                # bay 1's barrel stands in the room's corner
            c.put_block(cp.x, 0, cp.z, 'barrel')
            c.put_block(cp.x, 1, cp.z, 'item_frame', wall='-y')
        gx, gz = cp.golem
        c.put_block(gx, C, gz, 'copper_golem', facing='-x' if gx > 7 else '+x')
    if column:                                                      # the one copper chest, fed from behind
        from .copper_column import fit, golem_bay
        got = fit(c.w, column, (low, C))
        got['bay'] = golem_bay(c.w, got['golem'])
        tops[1] = got['chain'][0]
        tops['copper'] = got
    for u, w_ in v.lanterns:
        c.put(u, corn, w_, 'lantern', hanging=True)
    if high == 3:                                                   # the ring down to the sunk slab
        for az, ax in ((r0z, r0x), (r1z, r1x)):
            c.fill(r0x, C - 3, az, r1x, C - 3, az, 'vault_wall')
            c.fill(ax, C - 3, r0z, ax, C - 3, r1z, 'vault_wall')
    return tops


def _door(c, xs, y, z, torches):
    for x in xs:
        c.remove(x, y, z)
        c.remove(x, y + 1, z)
    c.door(xs[0], y, z, 'door', facing='-z', hinge='left')
    c.door(xs[1], y, z, 'door', facing='-z', hinge='right')
    for x in xs:
        c.put(x, y + 2, z, 'feature')
    for x in (xs[0] - 1, xs[1] + 1):
        for yy in range(y, y + 3):
            c.put(x, yy, z, 'accent_a')
    for x in range(xs[0] - 1, xs[1] + 2):
        c.put(x, y + 3, z, 'accent_a')
    if torches:
        for x in (xs[0] - 2, xs[1] + 2):
            c.put(x, y + 2, z - 1, 'torch', wall='+z')


def steep_gable(c, x0, x1, z0, z1, y, eaves):
    """The steep gable along x (two rows a step), its ends of the walls,
    hanging `eaves` past the front and back walls -> the row over the ridge."""
    lo, hi, a0, a1 = z0, z1, x0, x1
    top = y
    for i in range(-eaves, (hi - lo) // 2 + 1):
        lft, rgt = lo + i, hi - i
        if lft > rgt:
            break
        rows = [(y + 2 * i + 1, True)] if i < 0 else [(y + 2 * i, False), (y + 2 * i + 1, True)]
        for yy, stair_row in rows:
            top = max(top, yy + 1)
            for v in range(a0, a1 + 1):
                on_gable = v in (a0, a1) and lo <= lft
                for u, f in ((lft, '+z'), (rgt, '-z')):
                    if on_gable:
                        c.put(v, yy, u, 'wall')
                    elif lft == rgt or not stair_row:
                        c.put(v, yy, u, 'roof')
                    else:
                        c.put(v, yy, u, 'roof_stairs', facing=f)
                if v in (a0, a1):
                    for u in range(max(lft + 1, lo), min(rgt - 1, hi) + 1):
                        c.put(v, yy, u, 'wall')
    return top


def build(w, box, k, bank, v, coppers, roles, site_w, site_d, column=None):
    """Lay the workshop over its vault in `w` -> its cells, for labels and checks."""
    c = Canvas(w, dict(roles, accent_a=k.trim, beam=k.beam, timber_planks=k.floor, timber_fence=k.rail, accent_b=k.edge,
                       feature=k.head))
    C = -k.storey
    top = k.tall - 1
    x0, x1, z0, z1 = box.x0, box.x1, box.z0, box.z1
    tops = build_vault(c, v, coppers, site_w, site_d, C, column)
    col_top = c.get(*tops[1])
    for x in range(site_w):                                         # the ground slab's top row
        for z in range(site_d):
            if not (x0 <= x <= x1 and z0 <= z <= z1):              # the ground over the vault: the site's
                with site_ground():
                    c.put(x, -1, z, 'base' if z < z0 else 'lane')
            elif x in (x0, x1) or z in (z0, z1):
                c.put(x, -1, z, 'wall')
            elif c.is_role(x, -1, z, 'vault_floor'):
                c.put(x, -1, z, 'timber_planks')
    c.fill(x0, 0, z0, x1, top, z0, 'wall')                          # the four walls
    c.fill(x0, 0, z1, x1, top, z1, 'wall')
    c.fill(x0, 0, z0, x0, top, z1, 'wall')
    c.fill(x1, 0, z0, x1, top, z1, 'wall')
    for x in range(x0, x1 + 1):                                     # the foot course
        for z in range(z0, z1 + 1):
            if (x in (x0, x1) or z in (z0, z1)) and c.is_role(x, 0, z, 'wall'):
                c.put(x, 0, z, 'base')
    ridge = steep_gable(c, x0, x1, z0, z1, top + 1, k.eaves)
    for x in k.ties:
        for z in range(z0 + 1, z1):
            c.put(x, top + 1, z, 'beam', axis='z')
    for x in (x0, x1):                                              # quoins
        for z in (z0, z1):
            for y in range(1, top + 1):
                c.put(x, y, z, 'accent_a')
    door = tuple(range(k.door_at, k.door_at + k.door_wide))
    _door(c, door, 0, z0, k.torches)
    wins = [(x, z0, 'x') for x in k.windows.get('front', ())] + \
           [(x, z1, 'x') for x in k.windows.get('back', ())] + \
           [(x1, z, 'z') for z in k.windows.get('right', ())] + \
           [(x0, z, 'z') for z in k.windows.get('left', ())]
    for x, z, ax in wins:
        for yy in range(k.win_up, k.win_up + k.win_tall):
            c.put(x, yy, z, 'glass', axis=ax)
        c.put(x, k.win_up + k.win_tall, z, 'accent_b')
    c.put_block(*tops[1], col_top.name, **col_top.props)
    # the furnace bank, its output line to bay 1's column, bay 1's deposit barrel
    bx, fx = bank.at, bank.fuel
    zl, zh = bank.start, bank.start + bank.count - 1
    hx, hz = bank.handover
    for z in range(zl, zh + 1):
        c.put_block(bx, 0, z, 'furnace', facing='+x', lit=True)
        c.put_block(bx, 1, z, 'hopper', facing='-y')
        c.put_block(bx, 2, z, 'barrel')
        c.put_block(bx, -1, z, 'hopper', facing='+z')
        c.put_block(fx, 0, z, 'hopper', facing='+x')
        c.put_block(fx, 1, z, 'barrel')
    c.put_block(hx, -1, hz, 'hopper', facing='-x')
    for x in k.ties:
        for z in k.lanterns:
            c.put(x, 3, z, 'lantern', hanging=True)
    c.put_block(bx, -1, zh + 1, 'hopper', facing='+z')
    c.put_block(bx, -1, tops[1][2], 'hopper', facing='-x')
    dx, dz = bank.deposit
    c.put_block(dx, -1, dz, 'hopper', facing='+z')
    c.put_block(dx, 0, dz, 'barrel')
    c.put_block(dx, 1, dz, 'item_frame', wall='-y')
    # the vestibule stair turned up under the back wall into the room
    t, (sv, s0, _) = v.turn, v.vest_stair
    vw = v.vest_wall[0]
    for x in (s0, s0 + 1):
        for y in range(-3 + (x - s0), -1):
            c.put(x, y, sv, 'wall')
    for x in range(5, t + 1):
        c.fill(x, -6, sv, x, -4, sv, 'vault_wall_base')
        c.clear(x, -3, sv, x, -2, sv)
    c.remove(4, -3, sv)
    c.remove(4, -2, sv)
    for x in range(s0, t):
        for y in (-4, -3):
            if c.get(x, y, vw) is None:
                c.put(x, y, vw, 'vault_wall_base')
    c.put(t, -3, vw, 'trim_stairs', facing='-z')
    c.clear(t, -2, vw, t, -1, vw)
    c.put(t, -2, vw - 1, 'trim_stairs', facing='-z')
    c.clear(t, -1, vw - 1, t, 0, vw - 1)
    for x in (t - 1, t + 1):
        c.put(x, 0, vw - 1, 'timber_fence')
    return dict(vault=C, ridge=ridge, door=door, tops=tops, bank=(bx, zl, zh), copper=tops.pop('copper', None))
