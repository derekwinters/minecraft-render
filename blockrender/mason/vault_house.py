"""The word `vault house:`: a stone house with a flush gable roof over one
or more standard chunk vaults (chunk_vault.py), a building of its own
kind, with its `chunk vault:`, `vault ground:`, `house doors:`, `house
windows:`, `gable windows:`, `storage stacks:`, `house things:` and
`deposit feed:` lines.

    vault house: 10 wide, 12 deep, walls 10 tall, ridge front to back, band on row 5,
                 loft on row 6, corner at 2 2, walking level y 93, stone bricks walls,
                 cobblestone base, polished andesite band, chiseled stone bricks quoins,
                 deepslate tiles roof, smooth stone floor, spruce planks loft floor,
                 stone bricks loft slab, weathered 70 stone bricks then 18 cracked stone bricks
                 then 12 mossy stone bricks, salt kit
    chunk vault: corner at -2 -2
    chunk vault: corner at -2 14, hatch spruce trapdoor
    vault ground: grass block yard from 0 0 to 11 27, gravel lanes, under the wall from x 12,
                  sealed at x 13, stone bricks seal
    house doors: dark oak door, front 2 wide at 4, left at 9
    house windows: glass pane, 2 tall from row 1, front at 2 then 7, left at 4 then 8
    gable windows: glass pane, at 4 then 5
    storage stacks: chest, 3 high from row 6, framed, +x at 1 1 then 1 3, spruce log posts at 1 2
    house things: water cauldron at 1 0 1 to 1 0 3, loom facing +x at 3 0 10, ...
    deposit feed: vault 2, slot 5, barrel at 5 11, line 5 -1 11 then 5 -2 11 then 5 -2 16

Every place is the house's own: x from its left wall's outer face (0) to
the right, z from its front wall (0) to the back, y the row up from its
walking level (0; -1 the floor row, -2 the vault's ceiling slab). `corner
at 2 2` puts the house's front-left corner on the site, and `walking
level Y 93` says where its walk is in game: the weathering is picked by
each block's place in game, so it stays the same wherever the site is
drawn.

The house: walls `10 tall` (rows 0 to 9) round its square, the bottom
row of the `base` block, the `band` row of the band block, the rest of the
walls' block, `quoins` at the four corners every other row from row 1
(never on the band), the floor row (-1) of the base block round the edge
and the `floor` block inside; a `loft` floor 2 thick under its row (the
`loft slab` block, the `loft floor` block on top); a gable roof of the
roof's stairs springing flush from the wall tops, its ridge `front to
back` (gables in the front and back walls) or `left to right`, the gable
walls filled in course by course, a ridge cap of the roof's slabs and the
walls' block under it at the gables. `weathered` mixes the walls' block
with its weathered blocks in those shares by a fixed hash of each block's
place in game (`salt`), over every block of the walls' block in the
file, the vaults' included.

`chunk vault:` sets a standard vault (chunk_vault.py) with its chunk's
corner at that place, `turned` and with its copper chests in `slots`;
its stair comes up through the house's floor, which is opened over it,
unless it has a `hatch` (a closed trapdoor over a stair top in the yard).
`vault ground:` lays the floor row (-1) over every vault's chunk: the
`yard` block inside its square, the `lanes` block round it; `under the
wall from x 12` (`from z 12`, `from 9 9`: both) leaves that row out where
a wall's foundation stands on the vault's ceiling, and `sealed at x 13`
fills that hall row with a 1-thick wall of the `seal` block over its
clear height.

`house doors:` hangs doors: a front door `2 wide` at x (a lintel of the
band block over each leaf), single doors in the side walls at z.
`house windows:` sets panes `2 tall from row 1` in the walls named, at
those places along each; `gable windows:` that block in both gable heads
on the first roof row. `storage stacks:` stands columns of a block (chests
or barrels) `3 high` from a row, each facing into the room as said, an
item frame on the face of each if `framed`, and posts of a block between
them. `house things:` sets blocks (a box with `to`, several places with
`then`; `air` clears them) facing, on a wall, along an axis, `top`,
`hanging` or `open`, in the order written; its label names the group.
`deposit feed:` sets a barrel on the walk with an item frame (on its room
face in a wall, else on its lid) and its line of hoppers from under it to
the copper chest in that vault's slot: straight down when it stands over
the chest's column, else along the corners of its `line`, which never
climbs and ends on the top of the column in the vault's ceiling.
"""
import re
import zlib
import random
from dataclasses import dataclass, field

from ..palette import PALETTE
from ..world import World
from .reading import _block, _err
from . import chunk_vault as CV

EXAMPLE = 'vault house: 10 wide, 12 deep, walls 10 tall, ridge front to back, corner at 2 2, walking level y 93'
WORDS = ('theme', 'site', 'at', 'vault house', 'chunk vault', 'vault ground', 'house doors', 'house windows',
         'gable windows', 'storage stacks', 'house things', 'deposit feed')
N = r'-?\d+'
P3 = rf'{N} {N} {N}'
DIRS = r'[+-][xyz]'


@dataclass
class House:
    wide: int = 0
    deep: int = 0
    tall: int = 0
    along_z: bool = True
    band_row: int | None = None
    loft_row: int | None = None
    corner: tuple = (0, 0)
    level: int = 0
    walls: str = 'stone_bricks'
    base: str = 'cobblestone'
    band: str = 'polished_andesite'
    quoins: str = 'chiseled_stone_bricks'
    roof: str = 'deepslate_tiles'
    floor: str = 'smooth_stone'
    loft_floor: str = 'spruce_planks'
    loft_slab: str = 'stone_bricks'
    weathered: tuple = ()
    salt: str = ''


@dataclass
class Vault:
    corner: tuple = (0, 0)
    turn: str = 'as drawn'
    slots: tuple = CV.RECOMMENDED
    hatch: str = ''


@dataclass
class Ground:
    yard: str = 'grass_block'
    box: tuple = None
    lanes: str = 'gravel'
    under: list = field(default_factory=list)   # ('x', 12), ('z', 12), ('xz', (9, 9))
    sealed: list = field(default_factory=list)  # ('x', 13), ('z', 13)
    seal: str = 'stone_bricks'


@dataclass
class Doors:
    block: str = 'dark_oak_door'
    front: tuple = ()        # (wide, at)
    sides: list = field(default_factory=list)   # (side, z)


@dataclass
class Windows:
    block: str = 'glass_pane'
    tall: int = 2
    row: int = 1
    at: dict = field(default_factory=dict)      # side -> places


@dataclass
class Gable:
    block: str = 'glass_pane'
    at: tuple = ()


@dataclass
class Stacks:
    block: str = 'chest'
    high: int = 1
    row: int = 0
    framed: bool = False
    columns: list = field(default_factory=list)  # (facing, (x, z))
    post: str = ''
    posts: tuple = ()


@dataclass
class Feed:
    vault: int = 1
    slot: int = 1
    barrel: tuple = (0, 0)
    line: tuple = ()


def _parts(value):
    return [p.strip() for p in value.split(',') if p.strip()]


def _read(src, n, value, word, table, example):
    for p in _parts(value):
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def _ints(text):
    return tuple(int(v) for v in text.split())


def _then(text):
    return tuple(_ints(c) for c in text.split(' then '))


def read_vault_house(src, n, value):
    h = House()
    put = lambda **kw: h.__dict__.update(kw)           # noqa: E731
    blk = lambda key: lambda g: put(**{key: _block(src, n, g[1])})   # noqa: E731

    def weathered(g):
        mix = []
        for part in g[1].split(' then '):
            m = re.fullmatch(r'(\d+) (.+)', part)
            if not m:
                _err(src, n, f"'{part}': write each share like '18 cracked stone bricks'")
            mix.append((_block(src, n, m[2]), int(m[1]) / 100))
        put(weathered=tuple(mix))
    _read(src, n, value, 'a vault house', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'walls (\d+) tall', lambda g: put(tall=int(g[1]))),
        (r'ridge (front to back|left to right)', lambda g: put(along_z=g[1] == 'front to back')),
        (r'band on row (\d+)', lambda g: put(band_row=int(g[1]))),
        (r'loft on row (\d+)', lambda g: put(loft_row=int(g[1]))),
        (rf'corner at ({N}) ({N})', lambda g: put(corner=(int(g[1]), int(g[2])))),
        (rf'walking level y ({N})', lambda g: put(level=int(g[1]))),
        (r'weathered (.+)', weathered),
        (r'salt (\S+)', lambda g: put(salt=g[1])),
        (r'(.+?) loft floor', blk('loft_floor')),
        (r'(.+?) loft slab', blk('loft_slab')),
        (r'(.+?) walls', blk('walls')),
        (r'(.+?) base', blk('base')),
        (r'(.+?) band', blk('band')),
        (r'(.+?) quoins', blk('quoins')),
        (r'(.+?) roof', blk('roof')),
        (r'(.+?) floor', blk('floor')),
    ], EXAMPLE)
    if not (h.wide and h.deep and h.tall):
        _err(src, n, f"say how wide, deep and tall the house is, like '{EXAMPLE}'")
    for kind in ('stairs', 'slab'):
        if _roof_block(h, kind) not in PALETTE:
            _err(src, n, f"the roof's block needs its {kind}: there is no {_roof_block(h, kind).replace('_', ' ')}")
    return h


def _roof_block(h, kind):
    return h.roof.removesuffix('s') + '_' + kind


def read_chunk_vault(src, n, value):
    v = Vault()
    put = lambda **kw: v.__dict__.update(kw)           # noqa: E731
    ex = 'chunk vault: corner at -2 -2, turned swap, slots 1 3 5 13'
    _read(src, n, value, 'a chunk vault', [
        (rf'corner at ({N}) ({N})', lambda g: put(corner=(int(g[1]), int(g[2])))),
        (r'turned (.+)', lambda g: put(turn=g[1])),
        (r'slots ((?:\d+ ?)+)', lambda g: put(slots=_ints(g[1]))),
        (r'hatch (.+)', lambda g: put(hatch=_block(src, n, g[1]))),
    ], ex)
    if v.turn not in CV.TURNS:
        _err(src, n, f"a chunk vault turns one of {', '.join(CV.TURNS)}, not '{v.turn}'")
    bad = [s for s in v.slots if s not in CV.SLOTS]
    if bad:
        _err(src, n, f'the standard vault has slots 1 to 13, not {bad[0]}')
    return v


def read_vault_ground(src, n, value):
    t = Ground()
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    ex = 'vault ground: grass block yard from 0 0 to 11 27, gravel lanes, under the wall from x 12, sealed at x 13'
    _read(src, n, value, 'the vault ground', [
        (rf'(.+?) yard from ({N}) ({N}) to ({N}) ({N})',
         lambda g: put(yard=_block(src, n, g[1]), box=(int(g[2]), int(g[4]), int(g[3]), int(g[5])))),
        (rf'under the wall from (x|z) ({N})', lambda g: t.under.append((g[1], int(g[2])))),
        (rf'under the wall from ({N}) ({N})', lambda g: t.under.append(('xz', (int(g[1]), int(g[2]))))),
        (rf'sealed at (x|z) ({N})', lambda g: t.sealed.append((g[1], int(g[2])))),
        (r'(.+?) lanes', lambda g: put(lanes=_block(src, n, g[1]))),
        (r'(.+?) seal', lambda g: put(seal=_block(src, n, g[1]))),
    ], ex)
    if t.box is None:
        _err(src, n, f"say where the yard is, like '{ex}'")
    return t


def read_house_doors(src, n, value):
    d = Doors()
    ex = 'house doors: dark oak door, front 2 wide at 4, left at 9'
    _read(src, n, value, 'the house doors', [
        (r'front (\d+) wide at (\d+)', lambda g: d.__dict__.update(front=(int(g[1]), int(g[2])))),
        (r'(left|right) at (\d+)', lambda g: d.sides.append((g[1], int(g[2])))),
        (r'(.+? door)', lambda g: d.__dict__.update(block=_block(src, n, g[1]))),
    ], ex)
    return d


def read_house_windows(src, n, value):
    t = Windows()
    ex = 'house windows: glass pane, 2 tall from row 1, front at 2 then 7, left at 4 then 8'
    _read(src, n, value, 'the house windows', [
        (r'(\d+) tall from row (\d+)', lambda g: t.__dict__.update(tall=int(g[1]), row=int(g[2]))),
        (r'(front|back|left|right) at (\d+(?: then \d+)*)',
         lambda g: t.at.update({g[1]: tuple(int(v) for v in g[2].split(' then '))})),
        (r'(.+)', lambda g: t.__dict__.update(block=_block(src, n, g[1]))),
    ], ex)
    return t


def read_gable_windows(src, n, value):
    t = Gable()
    ex = 'gable windows: glass pane, at 4 then 5'
    _read(src, n, value, 'the gable windows', [
        (r'at (\d+(?: then \d+)*)', lambda g: t.__dict__.update(at=tuple(int(v) for v in g[1].split(' then ')))),
        (r'(.+)', lambda g: t.__dict__.update(block=_block(src, n, g[1]))),
    ], ex)
    return t


def read_storage_stacks(src, n, value):
    s = Stacks()
    ex = 'storage stacks: chest, 3 high from row 6, framed, +x at 1 1 then 1 3, spruce log posts at 1 2'
    _read(src, n, value, 'the storage stacks', [
        (r'(\d+) high from row (-?\d+)', lambda g: s.__dict__.update(high=int(g[1]), row=int(g[2]))),
        (r'framed', lambda g: s.__dict__.update(framed=True)),
        (rf'([+-][xz]) at ({N} {N}(?: then {N} {N})*)',
         lambda g: s.columns.extend((g[1], c) for c in _then(g[2]))),
        (rf'(.+?) posts at ({N} {N}(?: then {N} {N})*)',
         lambda g: s.__dict__.update(post=_block(src, n, g[1]), posts=_then(g[2]))),
        (r'(.+)', lambda g: s.__dict__.update(block=_block(src, n, g[1]))),
    ], ex)
    return s


THING = re.compile(rf'(?P<block>.+?)(?: facing (?P<facing>{DIRS}))?(?: on (?P<wall>{DIRS}))?'
                   r'(?: along (?P<axis>[xyz]))?(?P<top> top)?(?P<hanging> hanging)?(?P<open> open)?'
                   rf' at (?P<at>{P3}(?: (?:then|to) {P3})*)')


def read_house_things(src, n, value):
    things = []
    ex = 'house things: water cauldron at 1 0 1 to 1 0 3, loom facing +x at 3 0 10, lantern hanging at 4 3 2'
    for p in _parts(value):
        g = THING.fullmatch(p)
        if not g:
            _err(src, n, f"'{p}' is not a thing: write it like '{ex}'")
        name = None if g['block'] == 'air' else _block(src, n, g['block'])
        props = {k: g[k] for k in ('facing', 'wall', 'axis') if g[k]}
        if g['top']:
            props['half'] = 'top'
        if g['hanging']:
            props['hanging'] = True
        if g['open']:
            props['open'] = True
        boxes = []
        for chunk in g['at'].split(' then '):
            ends = [_ints(c) for c in chunk.split(' to ')]
            if len(ends) > 2:
                _err(src, n, f"'{p}': a box has two corners, 'at 1 0 1 to 1 0 3'")
            boxes.append((ends[0], ends[-1]))
        things.append((name, props, boxes))
    return things


def read_deposit_feed(src, n, value):
    f = Feed()
    ex = 'deposit feed: vault 2, slot 5, barrel at 5 11, line 5 -1 11 then 5 -2 11 then 5 -2 16'
    _read(src, n, value, 'a deposit feed', [
        (r'vault (\d+)', lambda g: f.__dict__.update(vault=int(g[1]))),
        (r'slot (\d+)', lambda g: f.__dict__.update(slot=int(g[1]))),
        (rf'barrel at ({N}) ({N})', lambda g: f.__dict__.update(barrel=(int(g[1]), int(g[2])))),
        (rf'line ({P3}(?: then {P3})*)', lambda g: f.__dict__.update(line=_then(g[1]))),
    ], ex)
    return f


# ================================================================= build
def _ring(w, y, x0, x1, z0, z1, mat):
    w.fill(x0, y, z0, x1, y, z0, mat)
    w.fill(x0, y, z1, x1, y, z1, mat)
    w.fill(x0, y, z0, x0, y, z1, mat)
    w.fill(x1, y, z0, x1, y, z1, mat)


def _shell(w, h):
    x1, z1 = h.wide - 1, h.deep - 1
    top = h.tall - 1
    w.fill(0, -1, 0, x1, -1, z1, h.base)
    w.fill(1, -1, 1, x1 - 1, -1, z1 - 1, h.floor)
    for y in range(0, top + 1):
        _ring(w, y, 0, x1, 0, z1, h.base if y == 0 else h.band if y == h.band_row else h.walls)
    for x, z in ((0, 0), (x1, 0), (0, z1), (x1, z1)):
        for y in range(1, top + 1, 2):
            if y != h.band_row:
                w.put(x, y, z, h.quoins)
    if h.loft_row is not None:
        w.fill(1, h.loft_row - 2, 1, x1 - 1, h.loft_row - 2, z1 - 1, h.loft_slab)
        w.fill(1, h.loft_row - 1, 1, x1 - 1, h.loft_row - 1, z1 - 1, h.loft_floor)
    stairs, slab = _roof_block(h, 'stairs'), _roof_block(h, 'slab')
    y0 = top + 1
    if h.along_z:
        rows = h.wide // 2
        for k in range(rows):
            y = y0 + k
            w.fill(k, y, 0, k, y, z1, stairs, facing='+x')
            w.fill(x1 - k, y, 0, x1 - k, y, z1, stairs, facing='-x')
            if k:
                for z in (0, z1):
                    w.fill(k, y - 1, z, x1 - k, y - 1, z, h.walls)
        w.fill(rows - 1, y0 + rows, 0, h.wide - rows, y0 + rows, z1, slab)
        for z in (0, z1):
            w.fill(rows - 1, y0 + rows - 1, z, h.wide - rows, y0 + rows - 1, z, h.walls)
    else:
        rows = h.deep // 2
        for k in range(rows):
            y = y0 + k
            w.fill(0, y, k, x1, y, k, stairs, facing='+z')
            w.fill(0, y, z1 - k, x1, y, z1 - k, stairs, facing='-z')
            if k:
                for x in (0, x1):
                    w.fill(x, y - 1, k, x, y - 1, z1 - k, h.walls)
        w.fill(0, y0 + rows, rows - 1, x1, y0 + rows, h.deep - rows, slab)
        for x in (0, x1):
            w.fill(x, y0 + rows - 1, rows - 1, x, y0 + rows - 1, h.deep - rows, h.walls)


def _openings(w, h, doors, windows, gable):
    x1, z1 = h.wide - 1, h.deep - 1
    if doors:
        if doors.front:
            wide, at = doors.front
            for i in range(wide):
                w.door(at + i, 0, 0, doors.block, facing='-z', hinge='left' if i == 0 else 'right')
                w.put(at + i, 2, 0, h.band)
        for side, z in doors.sides:
            w.door(0 if side == 'left' else x1, 0, z, doors.block, facing='-x' if side == 'left' else '+x')
    if windows:
        pane = {'axis': None}
        for side, places in windows.at.items():
            for a in places:
                x, z, axis = {'front': (a, 0, 'x'), 'back': (a, z1, 'x'),
                              'left': (0, a, 'z'), 'right': (x1, a, 'z')}[side]
                for y in range(windows.row, windows.row + windows.tall):
                    pane['axis'] = axis
                    w.put(x, y, z, windows.block, **(pane if windows.block.endswith('_pane') else {}))
    if gable:
        for e in ((0, z1) if h.along_z else (0, x1)):
            for a in gable.at:
                x, z, axis = (a, e, 'x') if h.along_z else (e, a, 'z')
                w.put(x, h.tall, z, gable.block, **({'axis': axis} if gable.block.endswith('_pane') else {}))


def _things(w, things):
    for name, props, boxes in things:
        for (x0, y0, z0), (x1, y1, z1) in boxes:
            for x in range(min(x0, x1), max(x0, x1) + 1):
                for y in range(min(y0, y1), max(y0, y1) + 1):
                    for z in range(min(z0, z1), max(z0, z1) + 1):
                        if name is None:
                            w.remove(x, y, z)
                        else:
                            w.put(x, y, z, name, **props)


def _stacks(w, s):
    for face, (x, z) in s.columns:
        into = 1 if face == '+x' else -1 if face == '-x' else 0
        for r in range(s.high):
            y = s.row + r
            w.put(x, y, z, s.block, facing=face)
            if s.framed:
                w.put(x + into, y, z, 'item_frame', wall='-x' if into > 0 else '+x')
    for x, z in s.posts:
        for r in range(s.high):
            w.put(x, s.row + r, z, s.post)


def _barrel(w, h, x, z):
    w.put(x, 0, z, 'barrel')
    if x == h.wide - 1:
        w.put(x - 1, 0, z, 'item_frame', wall='+x')
    elif x == 0:
        w.put(x + 1, 0, z, 'item_frame', wall='-x')
    elif z == h.deep - 1:
        w.put(x, 0, z - 1, 'item_frame', wall='+z')
    elif z == 0:
        w.put(x, 0, z + 1, 'item_frame', wall='-z')
    else:
        w.put(x, 1, z, 'item_frame', wall='-y')


def _pick(mix, pos, salt):
    r = random.Random(zlib.crc32(f'{pos}{salt}'.encode())).random()
    acc = 0.0
    for name, f in mix:
        acc += f
        if r < acc:
            return name
    return mix[-1][0]


def build(h, vaults, ground, doors, windows, gable, stacks_things, feeds):
    """The house, its vaults, things and feeds, in the house's frame ->
    (World, cells). stacks_things: ('stacks', Stacks) or ('things', [...])
    in the order written."""
    w = World()
    under = set()
    placed = [CV.placed(v.turn, v.corner, v.slots) for v in vaults]
    ms = [m for _, m in placed]
    cells = [(x, z) for m in ms for x in range(m['chunk'][0], m['chunk'][1] + 1)
             for z in range(m['chunk'][2], m['chunk'][3] + 1)]
    if ground:
        for x, z in cells:
            for axis, at in ground.under:
                if axis == 'x' and x >= at or axis == 'z' and z >= at or \
                        axis == 'xz' and x >= at[0] and z >= at[1]:
                    under.add((x, z))
    for vw, _ in placed:
        for (x, y, z), b in vw.blocks.items():
            if not (y == -1 and (x, z) in under):
                w.blocks[(x, y, z)] = b
    sealed = []
    if ground:
        x0, x1, z0, z1 = ground.box
        for m in ms:
            cx0, cx1, cz0, cz1 = m['chunk']
            for x in range(cx0, cx1 + 1):
                for z in range(cz0, cz1 + 1):
                    if (x, z) not in under:
                        w.put(x, -1, z, ground.yard if x0 <= x <= x1 and z0 <= z <= z1 else ground.lanes)
        xs = sorted({x for x, _ in cells})
        zs = sorted({z for _, z in cells})
        for axis, at in ground.sealed:
            sealed += [(at, z) for z in zs] if axis == 'x' else [(x, at) for x in xs]
        for x, z in dict.fromkeys(sealed):
            for y in range(CV.B, CV.CORNICE + 1):
                w.put(x, y, z, ground.seal)
    for v, m in zip(vaults, ms):
        if v.hatch:
            m['hatch'] = [p for p in m['slab_open'] if p[1] == -1]
            for p in m['hatch']:
                w.put(*p, v.hatch, half='top', facing='-z')
    _shell(w, h)
    _openings(w, h, doors, windows, gable)
    for v, m in zip(vaults, ms):
        if not v.hatch:
            for p in m['slab_open']:
                w.remove(*p)
    for kind, it in stacks_things:
        _stacks(w, it) if kind == 'stacks' else _things(w, it)
    out = {}
    for f in feeds:
        if not 1 <= f.vault <= len(ms):
            raise ValueError(f'deposit feed: there is no vault {f.vault}')
        cop = ms[f.vault - 1]['coppers'].get(f.slot)
        if cop is None:
            raise ValueError(f'deposit feed: vault {f.vault} has no copper chest in slot {f.slot}')
        col = cop['column']
        if not f.line:
            if tuple(f.barrel) != (col[0][0], col[0][2]):
                raise ValueError(f'deposit feed: vault {f.vault} slot {f.slot}: the barrel is not over its column; '
                                 'give its line')
            line, column = [], col
        else:
            line = CV.expand(f.line)
            if line[-1] != col[1]:
                raise ValueError(f'deposit feed: vault {f.vault} slot {f.slot}: the line ends at '
                                 f'{" ".join(map(str, line[-1]))}, not on the column at {" ".join(map(str, col[1]))}')
            line, column = line[:-1], col[1:]
        clash = [p for p in line if w.blocks.get(p) is not None and w.blocks[p].name in
                 ('hopper', 'chest', 'copper_chest', 'barrel')]
        if clash:
            raise ValueError(f'deposit feed: vault {f.vault} slot {f.slot}: the line runs into a '
                             f'{w.blocks[clash[0]].name.replace("_", " ")} at {" ".join(map(str, clash[0]))}')
        chain = CV.lay(w, line, column)
        _barrel(w, h, *f.barrel)
        seen = [p for p in line if not CV.hidden(w, p, roofed=under)]
        out[(f.vault, f.slot)] = dict(barrel=(f.barrel[0], 0, f.barrel[1]), line=line, chain=chain, seen=seen,
                                      chest=cop['chest'])
    if h.weathered:
        for (x, y, z), b in list(w.blocks.items()):
            if b.name == h.walls:
                w.put(x, y, z, _pick(h.weathered, (x, y + h.level, z), h.salt), **b.props)
    return w, dict(vaults=ms, sealed=list(dict.fromkeys(sealed)), under=sorted(under), feeds=out)
