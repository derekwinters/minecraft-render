"""The word `ship:`: a block ship afloat, a building of its own kind, with
its `ship castle:`, `ship doors:`, `hold ports:`, `bowsprit:`,
`stern lanterns:`, `rudder:`, `gangway:`, `mast:`, `pattern sail:`,
`pennant:`, `ship things:` and `berth:` lines.

    ship: 26 long, beam 7, draught 3, deck 1, gunwale 2, bow 8 long, bow power 0.6,
          stern 3 long, transom 5 wide, stern power 1, stern rake 0, bilge 0 then 1 then 2,
          dark oak planks hull, oak planks deck, pale oak planks wale on row 0,
          stern at 21 -8, bow to the west, corner at -14 63 -16
    ship castle: from 0 to 6, on row 2, 3 rows, pale oak planks walls, oak planks floor,
                 oak fence rail, dark oak log posts, windows at 0 2 -1 then 3 2 3
    ship doors: oak door, at 6 2 -u then 3 5 -u then 22 2 +u
    hold ports: polished blackstone, at 9 then 12 then 16 then 19, on row 0
    bowsprit: 2 long, on row 4, stripped oak log
    stern lanterns: on row 9, at 2 across
    rudder: rows -2 to 2, dark oak planks
    gangway: at 14, oak
    mast: at 12, rows 2 to 20, stripped oak log
    pattern sail: rows 4 up, stripped oak log yard, white wool w, black wool b,
                  bbbbbbbbb then bbwwwwwbb then ...
    pennant: black banner, on row 20, on the water side
    ship things: chest facing +u at 1 2 -1, red bed facing +v at 1 2 0, ...
    berth: cliff_dock.mason.yaml at -6 70 -16, west to -14, water 6 deep

A ship's own places are along it: u from the stern (0) to the bow, h up
from the water (0 the first row over its surface, -1 the top water row, the
keel at -draught), v across the beam (0 the middle; + toward the site's
back, the dock side, and - toward the front, the water side). Directions
are `+u` (toward the bow), `-u`, `+v`, `-v`. The `ship:` line puts its
stern at in-game x 21 on the centreline z -8, the water's surface at the
`corner`'s y, `corner at -14 63 -16` the site's front-left corner in game.

The hull: rows from the keel up to the `gunwale`, the `deck` row of the
deck block (the walking level a row over it), the bulwark above it; each
row's half-width the beam's, the bow tapering to a point over `bow 8 long`
(by `bow power`: under 1 bluff), the stern to the `transom` over `stern 3
long`; under the water each row a block shorter at each end by its `rake`
and narrower by its `bilge` number. The `wale` block on its row round the
hull. A `ship castle:` stands walls on the gunwale's outline from u to u,
`3 rows` from that row up, its floor the top row, a rail round it over
that, its corners `posts`, glass panes at its `windows`. Each of the other
lines puts what it says at those places; `ship things:` puts a block (a
bed two long toward its facing) at each, `along v` an axis, `top` a slab's
half, `x2` (two candles), `hanging`, `open`.

`berth:` stamps another Mason file (the cliff dock) with its corner at that
place in game, its cliff and water run on west to x -14 (the rock by the
dock's own pattern) and its water `6 deep` (the dock's piles carried down
to the bed), the ship moored in it.
"""
import math
import os
import re
import zlib
from contextlib import nullcontext
from dataclasses import dataclass, field

from ..world import site_ground
from .reading import _block, _err, _phrases

EXAMPLE = 'ship: 26 long, beam 7, draught 3, deck 1, gunwale 2, stern at 21 -8, corner at -14 63 -16'
WORDS = ('theme', 'site', 'at', 'ship', 'ship castle', 'ship doors', 'hold ports', 'bowsprit', 'stern lanterns',
         'rudder', 'gangway', 'mast', 'pattern sail', 'pennant', 'ship things', 'berth')
N = r'-?\d+'


@dataclass
class Ship:
    long: int = 0
    hb: int = 2
    draught: int = 2
    deck: int = 0
    gunwale: int = 1
    bow: int = 0
    bow_pow: float = 0.6
    stern: int = 0
    stern_hb: int = 0
    stern_pow: float = 0.6
    rake_bow: int = 1
    rake_stern: int = 1
    bilge: tuple = ()
    hull: str = 'spruce_planks'
    deck_block: str = 'spruce_planks'
    wale: str = ''
    wale_h: int = 0
    x_stern: int = 0
    zc: int = 0
    west: bool = True
    corner: tuple = (0, 0, 0)


@dataclass
class Castle:
    u0: int = 0
    u1: int = 0
    h0: int = 0
    rows: int = 3
    wall: str = 'dark_oak_planks'
    floor: str = 'spruce_planks'
    rail: str = 'spruce_fence'
    post: str = 'spruce_log'
    windows: tuple = ()
    window: str = 'glass_pane'


@dataclass
class Rig:
    """A mast, a bowsprit, a pennant, lanterns, a rudder, ports or a gangway: its numbers."""
    at: int = 0
    h0: int = 0
    h1: int = 0
    long: int = 0
    block: str = ''
    side: int = -1
    ats: tuple = ()
    wood: str = 'spruce'


@dataclass
class Sail:
    bottom: int = 0
    yard: str = 'spruce_log'
    inks: dict = field(default_factory=dict)
    rows: list = field(default_factory=list)


@dataclass
class Berth:
    file: str = ''
    at: tuple = (0, 0, 0)
    west: int | None = None
    deep: int = 0


def _read(src, n, value, word, table, example):
    for p in _phrases(value):
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def _cells(text):
    return tuple(tuple(int(v) for v in c.split()) for c in text.split(' then '))


def read_ship(src, n, value):
    t = Ship()
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a ship', [
        (r'(\d+) long', lambda g: put(long=int(g[1]))),
        (r'beam (\d+)', lambda g: put(hb=int(g[1]) // 2)),
        (r'draught (\d+)', lambda g: put(draught=int(g[1]))),
        (r'deck (\d+)', lambda g: put(deck=int(g[1]))),
        (r'gunwale (\d+)', lambda g: put(gunwale=int(g[1]))),
        (r'bow (\d+) long', lambda g: put(bow=int(g[1]))),
        (r'bow power ([\d.]+)', lambda g: put(bow_pow=float(g[1]))),
        (r'bow rake (\d+)', lambda g: put(rake_bow=int(g[1]))),
        (r'stern (\d+) long', lambda g: put(stern=int(g[1]))),
        (r'transom (\d+) wide', lambda g: put(stern_hb=int(g[1]) // 2)),
        (r'stern power ([\d.]+)', lambda g: put(stern_pow=float(g[1]))),
        (r'stern rake (\d+)', lambda g: put(rake_stern=int(g[1]))),
        (r'bilge (\d+(?: then \d+)*)', lambda g: put(bilge=tuple(int(v) for v in g[1].split(' then ')))),
        (r'(.+?) hull', lambda g: put(hull=_block(src, n, g[1]))),
        (r'(.+?) deck', lambda g: put(deck_block=_block(src, n, g[1]))),
        (rf'(.+?) wale on row ({N})', lambda g: put(wale=_block(src, n, g[1]), wale_h=int(g[2]))),
        (rf'stern at ({N}) ({N})', lambda g: put(x_stern=int(g[1]), zc=int(g[2]))),
        (r'bow to the (west|east)', lambda g: put(west=g[1] == 'west')),
        (rf'corner at ({N}) ({N}) ({N})', lambda g: put(corner=(int(g[1]), int(g[2]), int(g[3])))),
    ], EXAMPLE)
    if not t.long:
        _err(src, n, f"say how long the ship is, like '{EXAMPLE}'")
    t.bilge = tuple(t.bilge) + (0,) * max(0, t.draught - len(t.bilge))
    return t


def read_ship_castle(src, n, value):
    c = Castle()
    put = lambda **kw: c.__dict__.update(kw)           # noqa: E731
    ex = 'ship castle: from 0 to 6, on row 2, 3 rows, pale oak planks walls, oak planks floor, oak fence rail'
    _read(src, n, value, 'a ship castle', [
        (r'from (\d+) to (\d+)', lambda g: put(u0=int(g[1]), u1=int(g[2]))),
        (rf'on row ({N})', lambda g: put(h0=int(g[1]))),
        (r'(\d+) rows', lambda g: put(rows=int(g[1]))),
        (r'(.+?) walls', lambda g: put(wall=_block(src, n, g[1]))),
        (r'(.+?) floor', lambda g: put(floor=_block(src, n, g[1]))),
        (r'(.+?) rail', lambda g: put(rail=_block(src, n, g[1]))),
        (r'(.+?) posts', lambda g: put(post=_block(src, n, g[1]))),
        (rf'windows at ({N} {N} {N}(?: then {N} {N} {N})*)', lambda g: put(windows=_cells(g[1]))),
    ], ex)
    return c


def read_ship_doors(src, n, value):
    got = {}
    ex = 'ship doors: oak door, at 6 2 -u then 22 2 +u'
    _read(src, n, value, 'the ship doors', [
        (rf'at ((?:{N} {N} [+-]u)(?: then {N} {N} [+-]u)*)',
         lambda g: got.update(cells=tuple((int(a), int(b), d) for a, b, d in (c.split() for c in g[1].split(' then '))))),
        (r'(.+? door)', lambda g: got.update(block=_block(src, n, g[1]))),
    ], ex)
    if 'cells' not in got:
        _err(src, n, f"say where the doors are, like '{ex}'")
    return got.get('block', 'oak_door'), got['cells']


def _rig(src, n, value, word, table, example):
    r = Rig()
    _read(src, n, value, word, [(p, (lambda act: lambda g: act(r, g))(a)) for p, a in table], example)
    return r


def read_hold_ports(src, n, value):
    return _rig(src, n, value, 'the hold ports', [
        (r'at (\d+(?: then \d+)*)', lambda r, g: r.__dict__.update(ats=tuple(int(v) for v in g[1].split(' then ')))),
        (rf'on row ({N})', lambda r, g: r.__dict__.update(h0=int(g[1]))),
        (r'(.+)', lambda r, g: r.__dict__.update(block=_block(src, n, g[1]))),
    ], 'hold ports: polished blackstone, at 9 then 12, on row 0')


def read_bowsprit(src, n, value):
    return _rig(src, n, value, 'the bowsprit', [
        (r'(\d+) long', lambda r, g: r.__dict__.update(long=int(g[1]))),
        (rf'on row ({N})', lambda r, g: r.__dict__.update(h0=int(g[1]))),
        (r'(.+)', lambda r, g: r.__dict__.update(block=_block(src, n, g[1]))),
    ], 'bowsprit: 2 long, on row 4, stripped oak log')


def read_stern_lanterns(src, n, value):
    return _rig(src, n, value, 'the stern lanterns', [
        (rf'on row ({N})', lambda r, g: r.__dict__.update(h0=int(g[1]))),
        (r'at (\d+) across', lambda r, g: r.__dict__.update(at=int(g[1]))),
    ], 'stern lanterns: on row 9, at 2 across')


def read_rudder(src, n, value):
    return _rig(src, n, value, 'the rudder', [
        (rf'rows ({N}) to ({N})', lambda r, g: r.__dict__.update(h0=int(g[1]), h1=int(g[2]))),
        (r'(.+)', lambda r, g: r.__dict__.update(block=_block(src, n, g[1]))),
    ], 'rudder: rows -2 to 2, dark oak planks')


def read_gangway(src, n, value):
    return _rig(src, n, value, 'the gangway', [
        (r'at (\d+)', lambda r, g: r.__dict__.update(at=int(g[1]))),
        (r'([a-z_ ]+)', lambda r, g: r.__dict__.update(wood=g[1].replace(' ', '_'))),
    ], 'gangway: at 14, oak')


def read_mast(src, n, value):
    return _rig(src, n, value, 'the mast', [
        (r'at (\d+)', lambda r, g: r.__dict__.update(at=int(g[1]))),
        (rf'rows ({N}) to ({N})', lambda r, g: r.__dict__.update(h0=int(g[1]), h1=int(g[2]))),
        (r'(.+)', lambda r, g: r.__dict__.update(block=_block(src, n, g[1]))),
    ], 'mast: at 12, rows 2 to 20, stripped oak log')


def read_pennant(src, n, value):
    return _rig(src, n, value, 'the pennant', [
        (rf'on row ({N})', lambda r, g: r.__dict__.update(h0=int(g[1]))),
        (r'on the (water|dock) side', lambda r, g: r.__dict__.update(side=-1 if g[1] == 'water' else 1)),
        (r'(.+)', lambda r, g: r.__dict__.update(block=_block(src, n, g[1]))),
    ], 'pennant: black banner, on row 20, on the water side')


def read_pattern_sail(src, n, value):
    s = Sail()
    ex = 'pattern sail: rows 4 up, stripped oak log yard, white wool w, black wool b, bbbbbbbbb then bbwwwwwbb'
    _read(src, n, value, 'the pattern sail', [
        (r'rows (\d+) up', lambda g: s.__dict__.update(bottom=int(g[1]))),
        (r'(.+?) yard', lambda g: s.__dict__.update(yard=_block(src, n, g[1]))),
        (r'([a-z]+(?: then [a-z]+)+)', lambda g: s.rows.extend(g[1].split(' then '))),
        (r'(.+?) ([a-z])', lambda g: s.inks.update({g[2]: _block(src, n, g[1])})),
    ], ex)
    if not s.rows or len({len(r) for r in s.rows}) != 1 or len(s.rows[0]) % 2 == 0:
        _err(src, n, f"a pattern sail's rows are equal, an odd number of letters each, top row first, like '{ex}'")
    bad = sorted({c for r in s.rows for c in r} - set(s.inks))
    if bad:
        _err(src, n, f"the pattern sail says no block for '{bad[0]}': add one, like 'white wool {bad[0]}'")
    return s


THING = re.compile(rf'(?P<block>.+?)(?: x(?P<n>\d+))?(?: facing (?P<facing>[+-][uv]))?(?: (?P<half>top|bottom))?'
                   rf'(?: (?P<open>open))?(?: (?P<hanging>hanging))?(?: along (?P<axis>[uv]))? at (?P<u>{N}) (?P<h>{N}) (?P<v>{N})')


def read_ship_things(src, n, value):
    out = []
    for p in _phrases(value):
        g = THING.fullmatch(p)
        if not g:
            _err(src, n, f"'{p}' is not a ship's thing: write it like 'chest facing +u at 1 2 -1'")
        props = {}
        if g['facing']:
            props['facing'] = g['facing']
        if g['half']:
            props['half'] = g['half']
        if g['open']:
            props['open'] = True
        if g['hanging']:
            props['hanging'] = True
        if g['axis']:
            props['axis'] = g['axis']
        block = _block(src, n, g['block'])
        if g['n']:
            props['count'] = int(g['n'])
        out.append((int(g['u']), int(g['h']), int(g['v']), block, props))
    return tuple(out)


def read_berth(src, n, value):
    b = Berth()
    _read(src, n, value, 'the berth', [
        (r'([A-Za-z0-9_./-]+\.mason(?:\.yaml)?)', lambda g: b.__dict__.update(file=g[1])),
        (rf'at ({N}) ({N}) ({N})', lambda g: b.__dict__.update(at=(int(g[1]), int(g[2]), int(g[3])))),
        (rf'west to ({N})', lambda g: b.__dict__.update(west=int(g[1]))),
        (r'water (\d+) deep', lambda g: b.__dict__.update(deep=int(g[1]))),
    ], 'berth: cliff_dock.mason.yaml at -6 70 -16, west to -14, water 6 deep')
    if not b.file:
        _err(src, n, "say the berth's Mason file, like 'berth: cliff_dock.mason.yaml at -6 70 -16'")
    return b


# ------------------------------------------------------------------ the frame
class Frame:
    """Ship-local (u, h, v) to in-game (x, y, z)."""

    def __init__(self, w, t):
        self.w, self.t = w, t
        self.sx = -1 if t.west else 1
        self.ws = t.corner[1]

    def xyz(self, u, h, v):
        return self.t.x_stern + self.sx * u, self.ws + h, self.t.zc + v

    def pt(self, u, h, v):
        x, y, z = self.xyz(u, h, v)
        return x + 0.5, y + 0.5, z + 0.5

    def dir(self, d):
        if d is None or d[1] in 'xyz':
            return d
        if d[1] == 'u':
            bow = '-x' if self.t.west else '+x'
            return bow if d[0] == '+' else ('+x' if bow == '-x' else '-x')
        return '+z' if d[0] == '+' else '-z'

    def _props(self, props):
        p = dict(props)
        for k in ('facing', 'wall'):
            if k in p:
                p[k] = self.dir(p[k])
        if p.get('axis') in ('u', 'v'):
            p['axis'] = 'x' if p['axis'] == 'u' else 'z'
        return p

    def put(self, u, h, v, name, **props):
        self.w.put(*self.xyz(u, h, v), name, **self._props(props))

    def remove(self, u, h, v):
        self.w.remove(*self.xyz(u, h, v))


def halfwidth(u, u0, u1, hb, bow_len, stern_len, stern_hb, bow_pow, stern_pow):
    if u < u0 or u > u1:
        return None
    w = hb
    if bow_len and u1 - u < bow_len:
        w = min(w, round(hb * ((u1 - u) / bow_len) ** bow_pow))
    if stern_len and u - u0 < stern_len:
        w = min(w, stern_hb + round((hb - stern_hb) * ((u - u0) / stern_len) ** stern_pow))
    return max(w, 0)


class Hull:
    def __init__(self, f, t):
        self.f, self.t = f, t

    def row(self, h):
        t = self.t
        d = max(0, -h)
        u0, u1 = d * t.rake_stern, t.long - 1 - d * t.rake_bow
        inset = t.bilge[d - 1] if d else 0
        out = {}
        for u in range(u0, u1 + 1):
            w = halfwidth(u, u0, u1, t.hb, t.bow, t.stern, t.stern_hb, t.bow_pow, t.stern_pow)
            out[u] = min(w, max(0, t.hb - inset)) if h == -t.draught else max(0, w - inset)
        return out

    def top(self):
        return self.row(self.t.gunwale)

    def side_v(self, u, sign=1, h=None):
        return sign * self.row(self.t.gunwale if h is None else h)[u]

    def build(self):
        f, t = self.f, self.t
        rows = {h: self.row(h) for h in range(-t.draught, t.gunwale + 1)}
        for h, r in rows.items():
            below_row = rows.get(h - 1, {})
            plank = t.wale if (t.wale and h == t.wale_h) else t.hull
            for u, w in r.items():
                for v in range(-w, w + 1):
                    edge = (abs(v) == w or u - 1 not in r or u + 1 not in r
                            or abs(v) > r[u - 1] or abs(v) > r[u + 1])
                    under = h == -t.draught or u not in below_row or abs(v) > below_row[u]
                    if h > t.deck:
                        f.put(u, h, v, plank) if edge else f.remove(u, h, v)
                    elif h == t.deck:
                        f.put(u, h, v, plank if edge else t.deck_block)
                    elif edge or under:
                        f.put(u, h, v, plank)
                    else:
                        f.remove(u, h, v)


def castle(f, hull, c):
    """Walls on the gunwale's outline, the floor on the top row, a rail round
    it -> its walking level."""
    top = hull.top()
    hf = c.h0 + c.rows - 1
    cells = {(u, v) for u in range(c.u0, c.u1 + 1) for v in range(-top[u], top[u] + 1)}
    for (u, v) in cells:
        edge = any(nb not in cells for nb in ((u - 1, v), (u + 1, v), (u, v - 1), (u, v + 1)))
        for h in range(c.h0, hf):
            if edge:
                f.put(u, h, v, c.post if u in (c.u0, c.u1) and abs(v) == top[u] else c.wall)
            else:
                f.remove(u, h, v)
        f.put(u, hf, v, c.floor)
        if edge:
            f.put(u, hf + 1, v, c.rail)
    for (u, h, v) in c.windows:
        f.put(u, h, v, c.window)
    return hf + 1


# ------------------------------------------------------------------ the berth
def berth(w, b, folder, seed=7):
    """The berth's file stamped in game, its cliff and water run on west and
    its water deepened, the piles carried down."""
    from .stamp import stamped
    from ..world import World
    bw, bb = stamped(os.path.join(folder or '.', b.file), ground=True)
    bx, by, bz = b.at
    g = World()
    for (x, y, z), blk in bw.items():
        g.put_block(x + bx, y + by, z + bz, blk)
    d = bb.cliff_dock if getattr(bb, 'cliff_dock', None) else None
    if d is None:
        raise ValueError(f"{b.file}: a berth is a cliff dock's file so far")
    (x0, _, z0), _ = g.bounds()
    top = by                                          # the clifftop's walking level (the dock's y 0)
    face = min(z for (x, y, z), blk in g.items() if blk.name == 'grass_block')
    cliff_back = max(z for (x, y, z), blk in g.items() if blk.name == 'grass_block') + 1
    bed = min(y for (x, y, z), blk in g.items() if blk.name == 'gravel' and z < face)
    ws = max(y for (x, y, z), blk in g.items() if blk.name == 'water') + 1
    with site_ground():
        if b.west is not None:
            for x in range(b.west, x0):
                for z in range(face, cliff_back):
                    for y in range(bed, top):
                        if y == top - 1:
                            g.put(x, y, z, 'grass_block')
                        elif y >= top - 2:
                            g.put(x, y, z, 'dirt')
                        else:
                            r = (zlib.crc32(f'{(x, y, z)}{""}{seed}'.encode()) % 10000) / 10000.0
                            g.put(x, y, z, 'stone' if r < .66 else 'andesite' if r < .86 else 'cobblestone')
                for z in range(z0, face):
                    g.put(x, bed, z, 'gravel')
                    for y in range(bed + 1, ws):
                        g.put(x, y, z, 'water')
    if b.deep:
        new = ws - b.deep - 1
        cols = [(x, z) for (x, y, z), blk in g.items() if y == bed and z < face and blk.name == 'gravel']
        for x, z in cols:
            above = g.get(x, bed + 1, z)
            fill = 'spruce_log' if above is not None and above.name == 'spruce_log' else 'water'
            with site_ground() if fill == 'water' else nullcontext():   # the water and its bed: the site's
                for y in range(new + 1, bed + 1):
                    g.put(x, y, z, fill)
            with site_ground():
                g.put(x, new, z, 'gravel')
    for p, blk in g.items():
        w.put_block(*p, blk)
    return dict(bed=bed, surface=ws, face=face)


# ------------------------------------------------------------------ building
def build(w, t, castles, doors, ports, sprit, lanterns, rudder, gangway, mast, sail, pennant, things, b,
          folder, seed=7):
    """Build the ship (and its berth) in game into `w` -> its places, for labels."""
    if b:
        berth(w, b, folder, seed)
    f = Frame(w, t)
    hull = Hull(f, t)
    hull.build()
    if ports:
        for u in ports.ats:
            for s in (1, -1):
                f.put(u, ports.h0, hull.side_v(u, s, h=ports.h0), ports.block)
    levels = [castle(f, hull, c) for c in castles]
    if doors:
        block, cells = doors
        for u, h, d in cells:
            f.remove(u, h, 0)
            f.remove(u, h + 1, 0)
            w.door(*f.xyz(u, h, 0), block, facing=f.dir(d))
    bow = t.long - 1
    if sprit:
        for u in range(bow + 1, bow + sprit.long + 1):
            f.put(u, sprit.h0, 0, sprit.block, axis='u')
    if lanterns:
        for v in (-lanterns.at, lanterns.at):
            f.put(0, lanterns.h0, v, 'lantern')
    if rudder:
        for h in range(rudder.h0, rudder.h1 + 1):
            f.put(-1, h, 0, rudder.block)
    if gangway:                                       # an opening in the dock-side bulwark, a step onto the deck
        u = gangway.at
        v = hull.side_v(u)
        for h in range(t.deck + 1, t.gunwale + 1):
            f.remove(u, h, v)
            f.remove(u, h, v + 1)
        if t.deck + 1 == 1:
            f.put(u, 0, v + 1, f'{gangway.wood}_slab', half='top')
        else:
            f.put(u, 1, v + 1, f'{gangway.wood}_stairs', facing='-v', half='bottom')
    if mast:
        for h in range(mast.h0, mast.h1 + 1):
            f.put(mast.at, h, 0, mast.block)
    if sail and mast:
        rows, width = len(sail.rows), len(sail.rows[0])
        hw = width // 2
        h_top = sail.bottom + rows - 1
        for v in range(-hw, hw + 1):
            if v:
                f.put(mast.at, h_top + 1, v, sail.yard, axis='v')
        for r, row in enumerate(sail.rows):
            for c, ch in enumerate(row):
                f.put(mast.at + 1, h_top - r, c - hw, sail.inks[ch])
    if pennant and mast:
        v = pennant.side
        f.put(mast.at, pennant.h0, v, pennant.block, wall='-v' if v > 0 else '+v')
    for u, h, v, name, props in things:
        if name.endswith('_bed'):
            w.bed(*f.xyz(u, h, v), name, facing=f.dir(props['facing']))
        else:
            f.put(u, h, v, name, **props)
    return dict(frame=f, hull=hull, levels=levels)


def materials_text(title, groups):
    """The things to bring: [(group title, things)] -> text, most first."""
    from collections import Counter

    def count(entries):
        c = Counter()
        for _, _, _, name, props in entries:
            c[name] += props.get('count', 1) if name == 'candle' else 1
        return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))
    lines = [f'{title}: decoration materials (blocks and items to bring)', '',
             'Decoration only: no hull, wall, floor, roof, door or window changes.', '']
    for name, entries in groups:
        lines.append(f'{name}:')
        for item, k in count(entries).items():
            lines.append(f'  {item:<20} {k}')
        lines.append('')
    total = count([e for _, entries in groups for e in entries])
    lines.append(f'All decoration ({sum(total.values())} items):')
    for item, k in total.items():
        lines.append(f'  {item:<20} {k}')
    return '\n'.join(lines) + '\n'
