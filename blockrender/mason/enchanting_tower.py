"""The word `enchanting tower:`: an octagonal stone tower whose top storey is
an enchanting room, under a stepped spire with a bell chamber, a building
of its own kind, with its `bell spire:`, `enchanting room:` and `winding stair:`
lines.

    enchanting tower: 11 wide, chamfers of 3, 3 storeys of 6 rows, floors 2 thick,
                      polished diorite trim, polished diorite and smooth stone checkered floors,
                      enchanting room 4 tall under a dark oak planks ceiling,
                      quoins every 3 rows from row 1, windows 2 tall from row 1, sills on storeys 1 and 2,
                      chiseled stone bricks door head, diorite wall lantern posts 2 either side of the door,
                      purple stained glass between posts, amethyst block caps
    bell spire: stages of 2 then 3 then 3 then 3 then 3 rows, chamfers 3 then 3 then 2 then 2 then 1, eaves 1 out,
                bell chamber in the lowest 2 stages, bell 3 up on a spruce log beam,
                purple stained glass lucarnes, polished diorite then amethyst block then amethyst cluster finial
    enchanting room: table in the middle, bookshelves in a ring of 2, 15 bookshelves,
                     amethyst block corners with amethyst cluster, candles on the side and back shelves,
                     amethyst block inlay round the table
    winding stair: round the walls from 1 right of the middle at the back going right, rail kept off 2 in
                   from the door, polished andesite treads, polished andesite landings,
                   stone brick wall rails, spruce fence rails upstairs

The tower (`11 wide`, its corners cut `3`) stands where `at:` puts its
square, walls 1 thick of the walls line's block, a course of its foot at
the walking level, `3 storeys of 6 rows` on floors `2 thick`, the floors'
top row `checkered` (the first block on the cells whose x + z is odd).
The top storey is the enchanting room, `4 tall` under a `ceiling`; its
walls are glass between `posts` of the trim (the eight vertices and the
four face middles) with a trim course under it and on top, and each post
carries a `cap` one out. The `trim` is the tower's accent: a band at
every floor, quoins on the vertices `every 3 rows` (every other step),
the window `sills`, the door's jambs; a course of its upside-down stairs
runs round the eaves under a ring of the roof one out. Windows: a pane in
each flat face of every lower storey, `2 tall from row 1` (none over the
door). The door, the theme's, in the front face under its `head`, a
`lantern post` of the wall block 2 high with a lantern on it `2 either
side` in front.

`bell spire`: octagonal `stages` of the theme's roof, each pulled in one block
more than the last with its own `chamfers`, the edge of each stage's last
row of stairs facing in; the eave ring `1 out` under them; a `bell
chamber` hollowed in the lowest stages, the bell `3 up` from the spire's
foot hanging from a `beam` across it; a `lucarne` of glass on a trim sill
in each face of the second stage; a `finial` of blocks bottom up on the
point.

`enchanting room`: an enchanting table `in the middle` of the room with
its bookshelves `in a ring of 2` blocks out (every side cell but the front
middle, the way in, and the outer cells of the left and right sides once
more on top), checked by the game's rule (`15 bookshelves`, the air round
the table kept); `corners` of a block with a `cluster` on each, `candles`
on the side and back shelves, an `inlay` of the block round the trim
block under the table.

`winding stair`: a stair up the lower storeys' wall lane (the ring of
floor cells inside the walls), from a cell at the back `going` round,
3 treads up each flat face and a flat landing across each chamfer, every
floor reached on a straight cell; the floors cut open over it, two rows
clear over every step; `treads` of stairs, a block under each landing,
`rails` round the openings and the treads high over a floor (`upstairs`
the upper floors' own), none on the cell `kept off`.

Places are the site's (the room's things are `furniture:` lines, counted
from the inside of the rooms' front-left corner, `on storey 2`, `on storey
3`).
"""
import re
from dataclasses import dataclass, field

from ..palette import STAIRS_FOR
from ..world import chamfered, ring
from .reading import _block, _err, _phrases

EXAMPLE = 'enchanting tower: 11 wide, chamfers of 3, 3 storeys of 6 rows, floors 2 thick'
TOWER_WORDS = ('theme', 'site', 'yard', 'at', 'enchanting tower', 'bell spire', 'enchanting room', 'winding stair',
               'walls', 'furniture')
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
SIDES = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}


@dataclass
class Tower:
    wide: int = 0
    chamfer: int = 0
    storeys: int = 3
    rows: int = 6
    slab: int = 2
    trim: str = 'polished_diorite'
    checker: tuple = ()
    room_tall: int = 4
    ceiling: str = 'dark_oak_planks'
    quoin_rows: int = 3
    quoin_from: int = 1
    win_tall: int = 2
    win_up: int = 1
    sills: tuple = ()
    head: str = 'chiseled_stone_bricks'
    lantern_post: str = ''
    post_out: int = 2
    bays: str = 'purple_stained_glass'
    caps: str = 'amethyst_block'


@dataclass
class Spire:
    rows: tuple = ()
    chamfers: tuple = ()
    eaves: int = 1
    chamber: int = 0
    bell_up: int = 0
    beam: str = 'spruce_log'
    lucarnes: str = ''
    finial: tuple = ()


@dataclass
class Room:
    ring: int = 2
    shelves: int = 15
    corners: str = ''
    cluster: str = ''
    candles: bool = False
    inlay: str = ''


@dataclass
class Stair:
    start: int = 1                    # cells right of the middle, at the back
    going: str = 'right'
    keep_off: int = 0                 # cells in from the door kept free of a rail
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


def _ints(s):
    return tuple(int(k) for k in re.findall(r'\d+', s))


def read_enchanting_tower(src, n, value):
    t = Tower()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'an enchanting tower', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'chamfers of (\d+)', lambda g: put(chamfer=int(g[1]))),
        (r'(\d+) storeys of (\d+) rows', lambda g: put(storeys=int(g[1]), rows=int(g[2]))),
        (r'floors (\d+) thick', lambda g: put(slab=int(g[1]))),
        (r'(.+?) and (.+?) checkered floors', lambda g: put(checker=(b(g[1]), b(g[2])))),
        (r'(.+?) trim', lambda g: put(trim=b(g[1]))),
        (r'enchanting room (\d+) tall under an? (.+?) ceiling', lambda g: put(room_tall=int(g[1]), ceiling=b(g[2]))),
        (r'quoins every (\d+) rows from row (\d+)', lambda g: put(quoin_rows=int(g[1]), quoin_from=int(g[2]))),
        (r'windows (\d+) tall from row (\d+)', lambda g: put(win_tall=int(g[1]), win_up=int(g[2]))),
        (r'sills on storeys? ([\d and]+)', lambda g: put(sills=tuple(k - 1 for k in _ints(g[1])))),
        (r'(.+?) door head', lambda g: put(head=b(g[1]))),
        (r'(.+?) lantern posts (\d+) either side of the door', lambda g: put(lantern_post=b(g[1]), post_out=int(g[2]))),
        (r'(.+?) between posts', lambda g: put(bays=b(g[1]))),
        (r'(.+?) caps', lambda g: put(caps=b(g[1]))),
    ], EXAMPLE)
    if not (t.wide and t.chamfer) or t.wide % 2 == 0:
        _err(src, n, f"say how wide (an odd number: the door in the middle) and its chamfers, like '{EXAMPLE}'")
    return t


def read_spire(src, n, value):
    s = Spire()
    b = lambda v: _block(src, n, v)                     # noqa: E731
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a bell spire', [
        (r'stages of ([\d then]+) rows', lambda g: put(rows=_ints(g[1]))),
        (r'chamfers ([\d then]+)', lambda g: put(chamfers=_ints(g[1]))),
        (r'eaves (\d+) out', lambda g: put(eaves=int(g[1]))),
        (r'bell chamber in the lowest (\d+) stages', lambda g: put(chamber=int(g[1]))),
        (r'bell (\d+) up on an? (.+?) beam', lambda g: put(bell_up=int(g[1]), beam=b(g[2]))),
        (r'(.+?) lucarnes', lambda g: put(lucarnes=b(g[1]))),
        (r'(.+?) finial', lambda g: put(finial=tuple(b(k) for k in g[1].split(' then ')))),
    ], 'bell spire: stages of 2 then 3 then 3 rows, chamfers 3 then 3 then 2')
    if not s.rows or len(s.rows) != len(s.chamfers):
        _err(src, n, "say each stage's rows and chamfer, as many of each, like "
                     "'stages of 2 then 3 then 3 rows, chamfers 3 then 3 then 2'")
    if s.chamber and not 0 < s.chamber < len(s.rows):
        _err(src, n, 'the bell chamber needs a stage over it: hollow fewer stages')
    return s


def read_enchanting_room(src, n, value):
    r = Room()
    b = lambda v: _block(src, n, v)                     # noqa: E731
    put = lambda **kw: r.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'an enchanting room', [
        (r'table in the middle', lambda g: None),
        (r'bookshelves in a ring of (\d+)', lambda g: put(ring=int(g[1]))),
        (r'(\d+) bookshelves', lambda g: put(shelves=int(g[1]))),
        (r'(.+?) corners with (.+)', lambda g: put(corners=b(g[1]), cluster=b(g[2]))),
        (r'candles on the side and back shelves', lambda g: put(candles=True)),
        (r'(.+?) inlay round the table', lambda g: put(inlay=b(g[1]))),
    ], 'enchanting room: table in the middle, bookshelves in a ring of 2, 15 bookshelves')
    return r


def read_winding_stair(src, n, value):
    s = Stair()
    b = lambda v: _block(src, n, v)                     # noqa: E731
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a winding stair', [
        (r'round the walls from (\d+) (right|left) of the middle at the back going (right|left)',
         lambda g: put(start=int(g[1]) * (1 if g[2] == 'right' else -1), going=g[3])),
        (r'rail kept off (\d+) in from the door', lambda g: put(keep_off=int(g[1]))),
        (r'(.+?) treads', lambda g: put(tread=b(g[1]) if b(g[1]).endswith('_stairs') else STAIRS_FOR[b(g[1])])),
        (r'(.+?) landings', lambda g: put(landing=b(g[1]))),
        (r'(.+?) rails upstairs', lambda g: put(rail_up=b(g[1]))),
        (r'(.+?) rails', lambda g: put(rail=b(g[1]))),
    ], 'winding stair: round the walls from 1 right of the middle at the back going right')
    return s


# ---------------------------------------------------------------- the octagon
class Octagon:
    """A width x width square at (x0, z0) with its corners cut: its cells,
    edge (the walls), inner cells (the floors), the 8 vertices where a flat
    face meets a chamfer and the 4 face middles."""

    def __init__(self, x0, z0, width, chamfer):
        self.x0, self.z0, self.width, self.chamfer = x0, z0, width, chamfer
        self.x1, self.z1 = x0 + width - 1, z0 + width - 1
        self.xm, self.zm = x0 + width // 2, z0 + width // 2
        self.cells = chamfered(self.x0, self.x1, self.z0, self.z1, chamfer)
        self.edge = set(ring(self.cells))
        self.inner = set(self.cells) - self.edge
        x0, x1, z0, z1, ch = self.x0, self.x1, self.z0, self.z1, chamfer
        self.verts = [(x0 + ch, z0), (x1 - ch, z0), (x0 + ch, z1), (x1 - ch, z1),
                      (x0, z0 + ch), (x0, z1 - ch), (x1, z0 + ch), (x1, z1 - ch)]
        self.faces = [(self.xm, z0), (self.xm, z1), (x0, self.zm), (x1, self.zm)]
        self.posts = self.verts + self.faces
        self.post_set = set(self.posts)

    def outward(self, cell):
        x, z = cell
        if z == self.z0:
            return 0, -1
        if z == self.z1:
            return 0, 1
        return (-1, 0) if x == self.x0 else (1, 0)

    def pane_axis(self, cell):
        x, z = cell
        return 'x' if z in (self.z0, self.z1) else 'z'


def wall_lane(o, start, going):
    """The loop of floor cells along the inside of the walls, from the cell
    `start` along the back row, its first step `going` that way."""
    inner = o.inner
    lane = {(x, z) for x, z in inner if any((x + dx, z + dz) not in inner for dx in (-1, 0, 1) for dz in (-1, 0, 1))}
    first = (start[0] + (1 if going == 'right' else -1), start[1])
    assert start in lane and first in lane, (start, first)
    out, prev, cur = [start], start, first
    while cur != start:
        out.append(cur)
        nxt = [q for q in ((cur[0] + dx, cur[1] + dz) for dx, dz in NB4) if q in lane and q != prev]
        nxt = [q for q in nxt if q == start or q not in out]
        prev, cur = cur, (nxt[0] if len(nxt) == 1 else min(nxt, key=lambda q: q != start))
    return out


# ---------------------------------------------------------------- the stair round a loop
def _step_dir(a, b):
    return {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(b[0] - a[0], b[1] - a[1])]


def _turns(cycle):
    n = len(cycle)
    return {i for i in range(n) if _step_dir(cycle[i - 1], cycle[i]) != _step_dir(cycle[i], cycle[(i + 1) % n])}


def stair_path(cycle, floors):
    """[(cell, walking y, kind)] round the loop from its first cell: a turn
    cell is level with the one before it, every other cell rises 1."""
    n, turns = len(cycle), _turns(cycle)
    lap = n - len(turns)
    if lap % (floors[1] - floors[0]):
        raise ValueError(f'a lap of the loop climbs {lap} rows, not whole storeys')
    if 0 in turns:
        raise ValueError('the stair starts on a turn')
    level = {F: k for k, F in enumerate(floors)}
    i, s = 0, floors[0]
    out = [(cycle[0], s, 'land0')]
    while s < floors[-1] or out[-1][2] == 'step':
        i += 1
        turn = i % n in turns
        if not turn:
            s += 1
        if s > floors[-1]:
            raise ValueError('a tread rises past the top floor')
        out.append((cycle[i % n], s, 'step' if not turn else f'land{level[s]}' if s in level else 'turn'))
    return out


def _holes(w, path, F):
    return {cell for cell, _, _ in path if w.get(cell[0], F - 1, cell[1]) is None}


def _rail_cells(w, path, k, F, room, storey, openings=True):
    land = [cell for (cell, s, kind) in path if kind == f'land{k}']
    exits = {(c[0] + dx, c[1] + dz) for c in land for dx, dz in NB4}
    danger = (_holes(w, path, F) if openings else set()) | {cell for (cell, s, kind) in path
                                                            if not kind.startswith('land') and F + 2 <= s < F + storey}
    return [e for e in room if e not in exits and e not in land and
            any((e[0] + dx, e[1] + dz) in danger for dx, dz in NB4)]


def build_stair(w, o, st, floors, storey):
    """The winding stair: treads, landing blocks, the floors cut open over
    it, rails -> its path."""
    start = (o.xm + st.start, o.z1 - 1)
    cycle = wall_lane(o, start, st.going)
    path = stair_path(cycle, floors)
    for (cell, s, kind), nxt in zip(path, path[1:] + [None]):
        if kind == 'step':
            w.put(cell[0], s - 1, cell[1], st.tread, facing=_step_dir(cell, nxt[0]))
        elif kind == 'turn':
            w.put(cell[0], s - 1, cell[1], st.landing)
    for cell, s, kind in path:
        for y in (s, s + 1):
            blk = w.get(cell[0], y, cell[1])
            if blk is not None and blk.name != st.tread:
                w.remove(cell[0], y, cell[1])
    support = {(cell, s - 1) for cell, s, kind in path}
    cells = {cell for cell, _, _ in path}
    for F in floors[1:]:                                # a floor 2 thick or open
        for cell in cells:
            have = [y for y in (F - 2, F - 1) if w.get(cell[0], y, cell[1]) is not None]
            if len(have) == 1 and (cell, have[0]) not in support and w.get(cell[0], have[0], cell[1]).name != st.tread:
                w.remove(cell[0], have[0], cell[1])
    interior = sorted(o.inner)
    solid = {(o.xm, o.z0 + st.keep_off)} if st.keep_off else set()
    last = len(floors) - 1
    for k, F in enumerate(floors):
        skip = solid | (cells if k < last else _holes(w, path, F))
        room = [cell for cell in interior if cell not in skip]
        for x, z in _rail_cells(w, path, k, F, room, storey, openings=k > 0):
            if w.get(x, F, z) is None:
                w.put(x, F, z, st.rail if k == 0 else st.rail_up)
    for k in range(1, len(floors)):                     # the kept-off cell is the ground floor's only
        for x, z in _rail_cells(w, path, k, floors[k], sorted(solid), storey):
            if w.get(x, floors[k], z) is None:
                w.put(x, floors[k], z, st.rail_up)
    return path


# ---------------------------------------------------------------- the tower
def build_tower(w, box, t, sp, rm, st, walls, foot, roof, door, glass, furnish, fail):
    """Lay the tower in its box (row 0 the walking level) -> its cells, for
    labels and checks. `furnish(walk)` stands the rooms' things (before
    the stair, which cuts the floors)."""
    o = Octagon(box.x0, box.z0, t.wide, t.chamfer)
    X0, X1, Z0, Z1, XM, ZM = o.x0, o.x1, o.z0, o.z1, o.xm, o.zm
    n, A = t.storeys, t.trim
    top_k = n - 1
    walk = [k * t.rows for k in range(n)]
    floor0 = [y - t.slab for y in walk]
    g = walk[0]
    EY = walk[top_k]
    CEIL = EY + t.room_tall
    TOP = CEIL
    band_y = floor0[top_k] + 1
    roof_stairs = STAIRS_FOR.get(roof, roof.removesuffix('s') + '_stairs')
    trim_stairs = STAIRS_FOR.get(A, A + '_stairs')
    # ---- shell, the floors, the ceiling, the inlay
    for x, z in o.edge:
        for y in range(floor0[0], TOP + 1):
            w.put(x, y, z, walls)
    for k in range(n):
        for x, z in o.inner:
            w.put(x, floor0[k], z, walls)
            if t.checker:
                w.put(x, floor0[k] + 1, z, t.checker[0] if (x + z) % 2 else t.checker[1])
    for x, z in o.inner:
        w.put(x, CEIL, z, t.ceiling)
    if rm.inlay:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                w.put(XM + dx, EY - 1, ZM + dz, rm.inlay if (dx, dz) != (0, 0) else A)
    # ---- the facade
    for x, z in o.edge:
        w.put(x, g, z, foot)
    faces = {'front': (XM, Z0), 'back': (XM, Z1), 'left': (X0, ZM), 'right': (X1, ZM)}
    for k in range(top_k):
        y0 = walk[k] + t.win_up
        for face, cell in faces.items():
            if k == 0 and face == 'front':
                continue
            for y in range(y0, y0 + t.win_tall):
                w.put(cell[0], y, cell[1], glass, axis=o.pane_axis(cell))
    w.remove(XM, g, Z0)
    w.remove(XM, g + 1, Z0)
    for half, dy in (('lower', 0), ('upper', 1)):
        w.put(XM, g + dy, Z0, door, facing='-z', hinge='left', open=False, half=half)
    for y in range(g, g + 3):
        w.put(XM - 1, y, Z0, A)
        w.put(XM + 1, y, Z0, A)
    w.put(XM, g + 2, Z0, t.head)
    if t.lantern_post:
        for sx in (-t.post_out, t.post_out):
            w.put(XM + sx, g + 2, Z0 - 1, 'lantern')
            w.put(XM + sx, g + 1, Z0 - 1, t.lantern_post)
            w.put(XM + sx, g, Z0 - 1, t.lantern_post)
    for x, z in o.edge:
        w.put(x, band_y, z, A)
        w.put(x, TOP, z, A)
    for cell in o.edge:
        if cell not in o.post_set:
            for y in range(EY, CEIL):
                w.put(cell[0], y, cell[1], t.bays)
    for cell in o.posts:
        for y in range(band_y + 1, TOP + 1):
            w.put(cell[0], y, cell[1], A)
    bands = [floor0[k] + 1 for k in range(1, top_k)]
    for y in bands:
        for x, z in o.edge:
            w.put(x, y, z, A)
    qy0 = g + t.quoin_from
    for v in o.verts:
        for y in range(qy0, band_y):
            if y in bands or ((y - qy0) // t.quoin_rows) % 2:
                continue
            w.put(v[0], y, v[1], A)
    for k in t.sills:
        y0 = walk[k] + t.win_up
        for face, cell in faces.items():
            if k == 0 and face == 'front':
                continue
            w.put(cell[0], y0 - 1, cell[1], A)
    # ---- the enchanting room
    r = rm.ring
    w.put(XM, EY, ZM, 'enchanting_table')
    gap = (XM, ZM - r)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if max(abs(dx), abs(dz)) == r and min(abs(dx), abs(dz)) < r and (XM + dx, ZM + dz) != gap:
                w.put(XM + dx, EY, ZM + dz, 'bookshelf')
    for sx in (-1, 1):
        for sz in (-1, 1):
            w.put(XM + sx * r, EY + 1, ZM + sz, 'bookshelf')
    if rm.corners:
        for sx in (-r, r):
            for sz in (-r, r):
                if (XM + sx, ZM + sz) != gap:
                    w.put(XM + sx, EY, ZM + sz, rm.corners)
                    w.put(XM + sx, EY + 1, ZM + sz, rm.cluster)
    if rm.candles:
        for x, z in ((XM - r, ZM), (XM + r, ZM), (XM, ZM + r)):
            w.put(x, EY + 1, z, 'candle')
    # ---- the rooms' things, then the stair (it cuts their floors)
    furnish(walk, (X0 + 1, Z0 + 1))
    path = build_stair(w, o, st, walk[:top_k + 1], t.rows) if st else None
    # ---- the roof: caps, corbels, eaves, the spire, lucarnes, finial, bell chamber
    for cell in o.posts:
        ox, oz = o.outward(cell)
        w.put(cell[0] + ox, TOP, cell[1] + oz, t.caps)
    cells = set(o.cells)
    shifted = set((x - 1, z - 1) for x, z in ring(o.cells))     # the corbels' order: each free cell to the
    for x, z in [(x + 1, z + 1) for x, z in shifted]:           # first wall cell that reaches it, in this order
        for dx, dz, f in ((0, -1, '+z'), (0, 1, '-z'), (-1, 0, '+x'), (1, 0, '-x')):
            q = (x + dx, z + dz)
            if q not in cells and w.get(q[0], TOP, q[1]) is None:
                w.put(q[0], TOP, q[1], trim_stairs, facing=f, half='top')
    y = TOP + 1
    for x, z in chamfered(X0 - sp.eaves, X1 + sp.eaves, Z0 - sp.eaves, Z1 + sp.eaves, o.chamfer + sp.eaves):
        w.put(x, y, z, roof)
    base = y + 1
    stages = [(k, ch, rows) for k, (rows, ch) in enumerate(zip(sp.rows, sp.chamfers))]
    y = base
    for k, ch, rows in stages:
        fp = chamfered(X0 + k, X1 - k, Z0 + k, Z1 - k, ch)
        edge = set(ring(fp))
        for i in range(rows):
            for x, z in fp:
                if i == rows - 1 and (x, z) in edge and len(fp) > 5:
                    dx, dz = XM - x, ZM - z
                    f = ('+x' if dx > 0 else '-x') if abs(dx) > abs(dz) else ('+z' if dz > 0 else '-z')
                    w.put(x, y, z, roof_stairs, facing=f)
                else:
                    w.put(x, y, z, roof)
            y += 1
    if sp.lucarnes and len(stages) > 1:
        k0, ly = stages[1][0], base + stages[0][2]
        for x, z in ((XM, Z0 + k0), (XM, Z1 - k0), (X0 + k0, ZM), (X1 - k0, ZM)):
            w.put(x, ly + 1, z, sp.lucarnes)
            w.put(x, ly, z, A)
    for i, blk in enumerate(sp.finial):
        w.put(XM, y + i, ZM, blk)
    point = y + len(sp.finial) - 1
    bell = None
    if sp.chamber:
        k, ch, _ = stages[sp.chamber - 1]
        fp = chamfered(X0 + k, X1 - k, Z0 + k, Z1 - k, ch)
        chamber = sorted(set(fp) - set(ring(fp)))
        k, ch, _ = stages[sp.chamber]
        if not set(chamber) <= set(chamfered(X0 + k, X1 - k, Z0 + k, Z1 - k, ch)):
            fail('bell spire', 'the bell chamber is wider than the stage over it')
        top = base + sum(r_ for _, _, r_ in stages[:sp.chamber]) - 1
        for yy in range(base, top + 1):
            for x, z in chamber:
                w.remove(x, yy, z)
        bell = (XM, base + sp.bell_up, ZM)
        for x, z in chamber:
            if z == ZM:
                w.put(x, bell[1] + 1, z, sp.beam)
        w.put(*bell, 'bell')
    # ---- checks: the shelves by the game's rule, the air round the table, the stair clear of the ring
    valid = 0
    for dy in (0, 1):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) != r:
                    continue
                s = w.get(XM + dx, EY + dy, ZM + dz)
                if s is None or s.name != 'bookshelf':
                    continue
                mx = XM + (dx // 2 if dx > 0 else -((-dx) // 2))
                mz = ZM + (dz // 2 if dz > 0 else -((-dz) // 2))
                if w.get(mx, EY + dy, mz) is None:
                    valid += 1
                    if abs(dx) == r and abs(dz) == r:
                        fail('enchanting room', 'a corner bookshelf counts: keep the corners for the trim')
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) != (0, 0) and w.get(XM + dx, EY + dy, ZM + dz) is not None:
                    fail('enchanting room', 'something stands between the table and its bookshelves')
    if valid != rm.shelves:
        fail('enchanting room', f'{valid} bookshelves count by the game, not {rm.shelves}')
    if path and [c for c, _, _ in path if max(abs(c[0] - XM), abs(c[1] - ZM)) <= r]:
        fail('winding stair', 'the stair runs into the enchanting ring')
    for dy in (0, 1):
        if w.get(XM, g + dy, Z0 + 1) is not None:
            fail('furniture', 'something stands inside the door')
    return dict(octagon=(X0, X1, Z0, Z1), mid=(XM, ZM), walk=walk, table=(XM, EY, ZM), ceil=CEIL, top=TOP,
                spire_base=base, point=point, bell=bell, stair=path, rooms=(X0 + 1, Z0 + 1), gap=gap, edge=set(o.edge))


def furnish(w, things, walk, origin, fail):
    """The `furniture:` lines, counted from `origin`, each on its storey's
    floor; a lantern hangs from what is over it."""
    from .furniture import thing_cells
    x0, z0 = origin
    for key, th in things:
        if not 0 <= th.storey < len(walk):
            fail(key, f'the tower has {len(walk)} storeys')
        y0 = walk[th.storey]
        x, z = x0 + th.left, z0 + th.front
        if th.what == 'lantern' and not th.standing:
            y = y0
            while w.get(x, y + 1, z) is None and y < y0 + 40:
                y += 1
            w.put(x, y, z, 'lantern', hanging=True)
            th.cells.append((x, y, z))
            continue
        for (px, py, pz), v in sorted(thing_cells(w, th, x, y0 + th.up, z, key, fail).items()):
            if v is not None:
                w.put(px, py, pz, v[0], **v[1])
                th.cells.append((px, py, pz))
