"""The word `path network:`: a network of 5-wide paths laid from centreline
waypoints over shaped ground, a building of its own kind, with its
`route:`, `junction:`, `landing:`, `walk mix:`, `path posts:`, `mound:`,
`river:`, `gate stub:` and `path bridge:` lines.

    path network: 5 wide, walk 3 wide, finished, corner at -15 -12, stone bricks edges, weathered,
                  chiseled stone bricks inlays, chiseled stone bricks centres
    walk mix: chevron bands 2, dark polished andesite 50 then andesite 20 then ...,
              light ..., plain ..., at most 2 of a block in a row, at most 3 of a look in a row, salt my-path
    path posts: every 10, in pairs, 2 apart, stone bricks body, stone brick wall shaft 2 high
    route: through 2 24 then 2 4 then 8 -2 then 49 -2
    junction: cross at 2 16
    junction: tee at 32 -2, branch to the back
    landing: from -1 23 to 5 27, posts at -1 23 then 5 23
    mound: left edge 14, right edge 25, front edge -10, back edge 6, 3 high, 1 up every 2
    river: from x 62, 17 wide, 3 deep, surface at -8, gravel bed
    gate stub: 4 wide, from x 0, stairs from z 28, 6 high, gate 5 high
    path bridge: path_bridge.mason.yaml at 47 -8 -10

Every place on these lines is in game (x and z), not the site's: the
paths' rules go by the in-game lines (posts on the lines ending in 0,
inlays on those ending in 5, the walk's pattern by in-game position), and
`corner at -15 -12` says where the site's front-left corner is in game.
y 0 is the ground's level away from mounds and the river.

How a path is laid (see "Toward greymantle: the path" in docs/tools/mason.md):

1. Centreline. Each `route:` walks from waypoint to waypoint a block at a
   time, never diagonally: a 45-degree run is a staircase x, z, x, z.
2. Brush. At every centreline block, that block and half the width either
   side across the step that arrived at it; at every corner waypoint the
   square round it. The outermost block either side is the edge row, the
   rest the walk; where pieces overlap the walk wins.
3. Walk. `finished`: each walk block picked from the walk mix of its
   chevron band (`dark` or `light`, the band's number its distance along
   the centreline less its distance out, in bands of `chevron bands 2`;
   `plain` off the paths, on the landing's sides) by a checksum of its
   in-game place and the salt; then any run of more than `at most 2` of
   one block, or `at most 3` of one look (a block less its cracked_,
   mossy_ and polished_), along x or z re-picked. `rough dirt path` (or
   any block): every cell, edge rows too, of that block.
4. Heights. Every cell takes its ground's level; where the next cell along
   is a block higher the cell holds a slab (the block's own slab; the edge
   rows' block's slab on them; none where the block has no slab).
5. Posts. Where a run crosses an in-game line ending in 0 (x for runs
   heading left or right and at 45 degrees, z for runs heading back or
   front) a lantern post on each edge row (`in pairs`), none within 4 of
   a junction and `2 apart` from another post or the bridge's bank-end
   posts; a crossing's posts on the edge rows' four inner corners, a
   tee's on its branch mouth's corners and its far edge row, the
   landing's where it says. A rough stage stands a torch on the ground on
   each. `finished` lays the `inlays` block in the edge rows where a run
   crosses a line ending in 5, and the `centres` block at each junction's
   and the landing's middle.

`mound:` a terraced rise: from each edge it says, a block up every `run`
inwards, up to its height; an edge it leaves out is open (the rise runs
on to the site's edge). `river:` a channel `17 wide` from its left
column, its bed `3 deep` under the water's surface, gravel under the
water, the banks either side a block up a block from the surface to the
ground's level. `gate stub:` the flight of stairs up a hill (a mound) to
a gate in a stub of wall, the gate `5 high` and the wall 3 thick, its
stone bricks a little cracked. `path bridge:` another Mason file (a bridge
over the river) stamped with its corner at that place, its ground
included; the paths stop at its deck, which they meet row for row, and
keep 2 from its bank-end posts.
"""
import os
import random
import re
import zlib
from dataclasses import dataclass, field

from ..world import site_ground
from .reading import _block, _err, _phrases

EXAMPLE = 'path network: 5 wide, walk 3 wide, finished, corner at 0 0'
WORDS = ('theme', 'site', 'at', 'path network', 'walk mix', 'path posts', 'route', 'junction', 'landing',
         'mound', 'river', 'gate stub', 'path bridge')
N = r'-?\d+'
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
SIDES = {'front': (0, -1), 'back': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
MARKERS = ('yellow_wool', 'white_wool', 'red_wool')   # a marker plan: centreline, walk, edge rows


@dataclass
class Network:
    wide: int = 5
    walk: int = 3
    stage: str = 'finished'          # 'finished', 'rough <block>' or 'markers'
    rough: str = ''                  # a rough stage's one block
    corner: tuple = (0, 0)           # the site's front-left corner, in game
    edges: str = 'stone_bricks'
    weathered: bool = False
    inlays: str = ''
    centres: str = ''


@dataclass
class Mix:
    chevron: int = 2
    dark: tuple = ()
    light: tuple = ()
    plain: tuple = ()
    max_run: int = 2
    max_look: int = 3
    salt: str = 'path-walk'


@dataclass
class Posts:
    every: int = 10
    pairs: bool = False
    apart: int = 2
    body: str = 'stone_bricks'
    shaft: str = 'stone_brick_wall'
    high: int = 2


@dataclass
class Route:
    through: list = field(default_factory=list)


@dataclass
class Junction:
    at: tuple = (0, 0)
    kind: str = 'cross'
    branch: tuple = (0, 1)


@dataclass
class Landing:
    box: tuple = (0, 0, 0, 0)        # x0, x1, z0, z1
    posts: tuple = ()


@dataclass
class Mound:
    left: int | None = None
    right: int | None = None
    front: int | None = None
    back: int | None = None
    high: int = 1
    run: int = 1


@dataclass
class River:
    left: int = 0
    wide: int = 0
    deep: int = 3
    surface: int = -1
    bed: str = 'gravel'


@dataclass
class Gate:
    wide: int = 4
    left: int = 0
    front: int = 0
    rise: int = 6
    tall: int = 5


@dataclass
class Bridge:
    file: str = ''
    at: tuple = (0, 0, 0)


# ------------------------------------------------------------------ reading
def _read(src, n, value, word, table, example):
    for p in _phrases(value):
        for pattern, act in table:
            if g := re.fullmatch(pattern, p):
                act(g)
                break
        else:
            _err(src, n, f"'{p}' is not part of {word}: write it like '{example}'")


def _cell(text):
    x, z = text.split()
    return int(x), int(z)


def _weights(src, n, text, ex):
    out = []
    for item in text.split(' then '):
        g = re.fullmatch(r'(.+?) (\d+)', item.strip())
        if not g:
            _err(src, n, f"a walk mix is blocks and their weights, like '{ex}'")
        out.append((_block(src, n, g[1]), int(g[2])))
    return tuple(out)


def read_path_network(src, n, value):
    t = Network()
    put = lambda **kw: t.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a path network', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'walk (\d+) wide', lambda g: put(walk=int(g[1]))),
        (r'finished', lambda g: put(stage='finished')),
        (r'markers', lambda g: put(stage='markers')),
        (r'rough (.+)', lambda g: put(stage='rough', rough=_block(src, n, g[1]))),
        (rf'corner at ({N}) ({N})', lambda g: put(corner=(int(g[1]), int(g[2])))),
        (r'(.+?) edges', lambda g: put(edges=_block(src, n, g[1]))),
        (r'weathered', lambda g: put(weathered=True)),
        (r'(.+?) inlays', lambda g: put(inlays=_block(src, n, g[1]))),
        (r'(.+?) centres', lambda g: put(centres=_block(src, n, g[1]))),
    ], EXAMPLE)
    if t.wide % 2 == 0 or t.walk % 2 == 0 or not 1 <= t.walk < t.wide:
        _err(src, n, 'a path is an odd number wide, its walk an odd number narrower, so the centreline is a block')
    return t


def read_walk_mix(src, n, value):
    m = Mix()
    put = lambda **kw: m.__dict__.update(kw)           # noqa: E731
    ex = 'walk mix: chevron bands 2, dark polished andesite 50 then andesite 20, light stone bricks 46 then ...'
    _read(src, n, value, 'the walk mix', [
        (r'chevron bands (\d+)', lambda g: put(chevron=int(g[1]))),
        (r'(dark|light|plain) (.+)', lambda g: put(**{g[1]: _weights(src, n, g[2], ex)})),
        (r'at most (\d+) of a block in a row', lambda g: put(max_run=int(g[1]))),
        (r'at most (\d+) of a look in a row', lambda g: put(max_look=int(g[1]))),
        (r'salt (\S+)', lambda g: put(salt=g[1])),
    ], ex)
    if not (m.dark and m.light and m.plain):
        _err(src, n, f"a walk mix says its dark, light and plain blocks, like '{ex}'")
    return m


def read_path_posts(src, n, value):
    p = Posts()
    put = lambda **kw: p.__dict__.update(kw)           # noqa: E731
    ex = 'path posts: every 10, in pairs, 2 apart, stone bricks body, stone brick wall shaft 2 high'
    _read(src, n, value, 'the path posts', [
        (r'every (\d+)', lambda g: put(every=int(g[1]))),
        (r'in pairs', lambda g: put(pairs=True)),
        (r'(\d+) apart', lambda g: put(apart=int(g[1]))),
        (r'(.+?) body', lambda g: put(body=_block(src, n, g[1]))),
        (r'(.+?) shaft (\d+) high', lambda g: put(shaft=_block(src, n, g[1]), high=int(g[2]))),
    ], ex)
    if p.every < 2 or p.every % 2:
        _err(src, n, 'path posts stand every so many blocks, an even number: the inlays go halfway between')
    return p


def read_route(src, n, value):
    r = Route()
    ex = 'route: through 2 24 then 2 4 then 8 -2'
    _read(src, n, value, 'a route', [
        (rf'through ({N} {N}(?: then {N} {N})+)', lambda g: r.through.extend(_cell(c) for c in g[1].split(' then '))),
    ], ex)
    if len(r.through) < 2:
        _err(src, n, f"a route runs through two places or more, like '{ex}'")
    return r


def read_junction(src, n, value):
    j = Junction()
    put = lambda **kw: j.__dict__.update(kw)           # noqa: E731
    ex = 'junction: tee at 32 -2, branch to the back'
    _read(src, n, value, 'a junction', [
        (rf'(cross|tee) at ({N} {N})', lambda g: put(kind=g[1], at=_cell(g[2]))),
        (r'branch to the (front|back|left|right)', lambda g: put(branch=SIDES[g[1]])),
    ], ex)
    return j


def read_landing(src, n, value):
    a = Landing()
    got = {}
    ex = 'landing: from -1 23 to 5 27, posts at -1 23 then 5 23'
    _read(src, n, value, 'the landing', [
        (rf'from ({N} {N})', lambda g: got.update(lo=_cell(g[1]))),
        (rf'to ({N} {N})', lambda g: got.update(hi=_cell(g[1]))),
        (rf'posts at ({N} {N}(?: then {N} {N})*)', lambda g: got.update(posts=tuple(_cell(c) for c in g[1].split(' then ')))),
    ], ex)
    if 'lo' not in got or 'hi' not in got:
        _err(src, n, f"say the landing's corners, like '{ex}'")
    (x0, z0), (x1, z1) = got['lo'], got['hi']
    a.box, a.posts = (min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)), got.get('posts', ())
    return a


def read_mound(src, n, value):
    m = Mound()
    put = lambda **kw: m.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a mound', [
        (rf'(left|right|front|back) edge ({N})', lambda g: put(**{g[1]: int(g[2])})),
        (r'(\d+) high', lambda g: put(high=int(g[1]))),
        (r'1 up every (\d+)', lambda g: put(run=int(g[1]))),
    ], 'mound: left edge 14, right edge 25, front edge -10, back edge 6, 3 high, 1 up every 2')
    return m


def read_river(src, n, value):
    r = River()
    put = lambda **kw: r.__dict__.update(kw)           # noqa: E731
    ex = 'river: from x 62, 17 wide, 3 deep, surface at -8, gravel bed'
    _read(src, n, value, 'the river', [
        (rf'from x ({N})', lambda g: put(left=int(g[1]))),
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (rf'surface at ({N})', lambda g: put(surface=int(g[1]))),
        (r'(.+?) bed', lambda g: put(bed=_block(src, n, g[1]))),
    ], ex)
    if not r.wide or r.surface >= 0:
        _err(src, n, f"a river is some blocks wide, its surface under the ground's level, like '{ex}'")
    return r


def read_gate_stub(src, n, value):
    s = Gate()
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the gate stub', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (rf'from x ({N})', lambda g: put(left=int(g[1]))),
        (rf'stairs from z ({N})', lambda g: put(front=int(g[1]))),
        (r'(\d+) high', lambda g: put(rise=int(g[1]))),
        (r'gate (\d+) high', lambda g: put(tall=int(g[1]))),
    ], 'gate stub: 4 wide, from x 0, stairs from z 28, 6 high, gate 5 high')
    return s


def read_bridge_stamp(src, n, value):
    b = Bridge()
    put = lambda **kw: b.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'the bridge', [
        (r'([A-Za-z0-9_./-]+\.mason(?:\.yaml)?)', lambda g: put(file=g[1])),
        (rf'at ({N}) ({N}) ({N})', lambda g: put(at=(int(g[1]), int(g[2]), int(g[3])))),
    ], 'path bridge: path_bridge.mason.yaml at 47 -8 -10')
    if not b.file:
        _err(src, n, "say the bridge's Mason file, like 'path bridge: path_bridge.mason.yaml at 47 -8 -10'")
    return b


# ------------------------------------------------------------------ the walk
def _hash01(c, salt):
    return random.Random(zlib.crc32(f'{c}{salt}'.encode())).random()


def pick(mix, c, salt='', exclude=()):
    """A fixed choice from (name, weight) pairs by cell c's in-game place
    (and salt), leaving out the names in `exclude`."""
    mix = [(n, f) for n, f in mix if n not in exclude]
    r = _hash01(c, salt) * sum(f for _, f in mix)
    for name, f in mix:
        if r < f:
            return name
        r -= f
    return mix[-1][0]


def look(name):
    """What reads as the same block from a few blocks off: the block less
    its cracked_, mossy_ and polished_."""
    return re.sub(r'^(?:cracked_|mossy_|polished_)', '', name)


def _same(name):
    return name


def runs(blocks, cells, rules):
    """Every straight run (along x or z) in `cells` that breaks a rule (n
    cells in a row whose blocks have one key): [(first cell, step, key
    function, key)]."""
    out = []
    for key, n in rules:
        for (x, z) in sorted(cells):
            for dx, dz in ((1, 0), (0, 1)):
                line = [(x + k * dx, z + k * dz) for k in range(n)]
                if all(c in cells for c in line) and len({key(blocks[c]) for c in line}) == 1:
                    out.append(((x, z), (dx, dz), key, key(blocks[(x, z)])))
    return out


def _makes_run(blocks, c, name, rules):
    for key, n in rules:
        k = key(name)
        for dx, dz in ((1, 0), (0, 1)):
            for s in range(-(n - 1), 1):
                line = [(c[0] + (s + i) * dx, c[1] + (s + i) * dz) for i in range(n)]
                if all(q == c or (q in blocks and key(blocks[q]) == k) for q in line):
                    return True
    return False


def walk_blocks(cells, bands, mix, fixed=None):
    """{cell: block} for the walk cells: each picked from its band's mix,
    then the middle of every run that breaks a rule re-picked without a
    block that would still make one, until none is left."""
    fixed = fixed or {}
    mixes = {'dark': mix.dark, 'light': mix.light, 'plain': mix.plain}
    rules = ((_same, mix.max_run + 1), (look, mix.max_look + 1))
    out = {c: fixed.get(c) or pick(mixes[bands.get(c, 'plain')], c, mix.salt) for c in cells}
    for k in range(1, 50):
        found = runs(out, set(out), rules)
        if not found:
            return out
        for (x, z), (dx, dz), key, val in found:
            mid = (x + dx, z + dz)
            if mid in fixed or key(out[mid]) != val:
                continue
            m = mixes[bands.get(mid, 'plain')]
            ex = {n for n, _ in m if key(n) == val or _makes_run(out, mid, n, rules)}
            if len(ex) == len(m):
                ex = {n for n, _ in m if key(n) == val}
            out[mid] = pick(m, mid, f'{mix.salt}/{k}', exclude=ex)
    raise ValueError('the walk mix leaves runs after 50 passes: give it more blocks')


# ------------------------------------------------------------------ the centreline
def _line(a, b):
    """4-connected cells from a to b (a left out): one block a step, the step
    that keeps closest to the true line; ties alternate."""
    import math
    (x0, z0), (x1, z1) = a, b
    dx, dz = x1 - x0, z1 - z0
    sx, sz = (dx > 0) - (dx < 0), (dz > 0) - (dz < 0)
    n = math.hypot(dx, dz)
    out, x, z, last = [], x0, z0, None

    def off(px, pz):
        return abs((px - x0) * dz - (pz - z0) * dx) / n

    while (x, z) != (x1, z1):
        cands = []
        if x != x1:
            cands.append(('x', x + sx, z))
        if z != z1:
            cands.append(('z', x, z + sz))
        cands.sort(key=lambda c: (round(off(c[1], c[2]), 6), c[0] == last))
        last, x, z = cands[0]
        out.append((x, z))
    return out


def centreline(waypoints):
    cells = [tuple(waypoints[0])]
    for a, b in zip(waypoints, waypoints[1:]):
        cells += _line(tuple(a), tuple(b))
    return cells


def steps(cells):
    out = []
    for i in range(len(cells)):
        j = max(i, 1)
        out.append((cells[j][0] - cells[j - 1][0], cells[j][1] - cells[j - 1][1]))
    return out


def brush(cells, corners, half):
    out = {}
    for (x, z), (dx, dz) in zip(cells, steps(cells)):
        px, pz = -dz, dx
        for k in range(-half, half + 1):
            c = (x + k * px, z + k * pz)
            out[c] = min(out.get(c, 99), abs(k))
    for cx, cz in corners:
        for i in range(-half, half + 1):
            for k in range(-half, half + 1):
                c = (cx + i, cz + k)
                out[c] = min(out.get(c, 99), max(abs(i), abs(k)))
    return out


def _cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class Layout:
    """The network's cells: routes, junctions, the landing, the cells it
    stops at (`fixed`: stairs, a bridge deck) and posts already there."""

    def __init__(self, t, routes, junctions=(), landing=None, fixed=(), blockers=(), posts=None):
        self.half, self.walk_half = t.wide // 2, t.walk // 2
        self.routes = [(r.through, centreline(r.through)) for r in routes]
        self.junctions = {j.at: j for j in junctions}
        self.landing, self.fixed, self.blockers = landing, set(fixed), tuple(blockers)
        self.posts = posts or Posts()
        self.clear = self.half + 2                    # no line post or inlay within this of a junction
        self.off = self._offsets()

    def pad_cells(self):
        if not self.landing:
            return set()
        x0, x1, z0, z1 = self.landing.box
        return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}

    def _offsets(self):
        out = {}
        for way, cells in self.routes:
            for c, k in brush(cells, [tuple(c) for c in way[1:-1]], self.half).items():
                out[c] = min(out.get(c, 99), k)
        if self.landing:
            x0, x1, z0, z1 = self.landing.box
            for (x, z) in self.pad_cells():
                ring = x in (x0, x1) or z in (z0, z1)
                at_fixed = any((x + a, z + b) in self.fixed for a, b in DIRS)
                k = self.half if ring and not at_fixed else 0
                out[(x, z)] = min(out.get((x, z), 99), k)
        for c in self.fixed:
            out.pop(c, None)
        return out

    def edge_cells(self):
        return {c for c, k in self.off.items() if k > self.walk_half}

    def walk_cells(self):
        return {c for c, k in self.off.items() if k <= self.walk_half}

    def post_lines(self, every, at=0):
        out = []
        for way, _ in self.routes:
            for a, b in zip(way, way[1:]):
                a, b = tuple(a), tuple(b)
                axis = 0 if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else 1
                seen = set()
                for c in [a] + _line(a, b):
                    v = c[axis]
                    if v % every == at and v not in seen:
                        seen.add(v)
                        out.append((c, axis))
        return out

    def _across(self, c, axis, s, cells):
        for k in range(1, self.half + 1):
            t = list(c)
            t[1 - axis] += s * k
            if tuple(t) in cells:
                return tuple(t)
        return None

    def bands(self, chevron):
        best = {}
        wh = self.walk_half
        for way, cells in self.routes:
            idx = {c: i for i, c in enumerate(cells)}
            for i, ((x, z), (dx, dz)) in enumerate(zip(cells, steps(cells))):
                for k in range(-wh, wh + 1):
                    c = (x - k * dz, z + k * dx)
                    if abs(k) < best.get(c, (99,))[0]:
                        best[c] = (abs(k), i, k)
            for cx, cz in [tuple(c) for c in way[1:-1]]:
                i = idx[(cx, cz)]
                for a in range(-wh, wh + 1):
                    for b in range(-wh, wh + 1):
                        c, d = (cx + a, cz + b), max(abs(a), abs(b))
                        if d < best.get(c, (99,))[0]:
                            best[c] = (d, i, d)
        walk = self.walk_cells()
        return {c: ('dark', 'light')[((i - abs(k)) // chevron) % 2] for c, (_, i, k) in best.items() if c in walk}

    def junction_posts(self, j):
        cx, cz = j.at
        r = self.half
        if j.kind == 'cross':
            return [(cx + i * r, cz + k * r) for i in (-1, 1) for k in (-1, 1)]
        bx, bz = j.branch
        px, pz = -bz, bx
        mouth = [(cx + bx * r + s * px * r, cz + bz * r + s * pz * r) for s in (-1, 1)]
        return mouth + [(cx - bx * r, cz - bz * r)]

    def post_cells(self):
        p = self.posts
        edge = self.edge_cells()
        posts = set(self.landing.posts if self.landing else ())
        for j in self.junctions.values():
            posts |= set(self.junction_posts(j))
        posts &= edge
        for c, axis in self.post_lines(p.every):
            if any(_cheb(c, j) <= self.clear for j in self.junctions):
                continue
            tens = (c[axis] // p.every) % 2
            sides = (-1, 1) if p.pairs else ((-1,) if tens == 0 else (1,))
            for s in sides:
                q = self._across(c, axis, s, edge)
                if q and all(_cheb(q, o) > p.apart for o in posts | set(self.blockers)):
                    posts.add(q)
        return posts

    def inlay_cells(self, posts):
        edge, pad = self.edge_cells(), self.pad_cells()
        out = set()
        for c, axis in self.post_lines(self.posts.every, self.posts.every // 2):
            if any(_cheb(c, j) <= self.clear for j in self.junctions):
                continue
            for s in (-1, 1):
                q = self._across(c, axis, s, edge)
                if q and q not in pad and q not in posts and all(_cheb(q, o) > self.posts.apart for o in out):
                    out.add(q)
        return out


# ------------------------------------------------------------------ the ground
def _terrace(v, lo, hi, run):
    """A mound's level across one axis: 1 at an edge it says, +1 every `run`
    inwards; an open edge (None) adds no slope."""
    if lo is not None and v < lo or hi is not None and v > hi:
        return 0
    ups = [(v - lo) // run + 1] if lo is not None else []
    ups += [(hi - v) // run + 1] if hi is not None else []
    return min(ups) if ups else 99


def heights(river, mounds):
    """The walking level of every column, in game: the river's bed, its
    banks a block up a block to 0, then the first mound over the column."""
    def height(x, z):
        if river:
            if river.left <= x < river.left + river.wide:
                return river.surface - river.deep
            d = river.left - 1 - x if x < river.left else x - river.left - river.wide
            if 0 <= d < -river.surface:
                return min(river.surface + d, 0)
        for m in mounds:
            lv = min(m.high, _terrace(x, m.left, m.right, m.run), _terrace(z, m.front, m.back, m.run))
            if lv > 0:
                return lv
        return 0
    return height


def ground(w, x0, x1, z0, z1, height, skip=(), depth=2, floor=0):
    """Grass on top of every column, dirt under it down to `depth` under
    the lowest of it, its neighbours and `floor`: the site's."""
    with site_ground():
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, z) in skip:
                    continue
                h = height(x, z)
                lo = min([h, floor] + [height(x + a, z + b) for a, b in DIRS]) - depth
                if h - 2 >= lo:
                    w.fill(x, lo, z, x, h - 2, z, 'dirt')
                w.put(x, h - 1, z, 'grass_block')


def stair_cells(g):
    return {(x, z) for x in range(g.left, g.left + g.wide) for z in range(g.front, g.front + g.rise)}


def gate_stub(w, g):
    """The flight up the hill and the gate's stub of wall: stairs on
    cobblestone, a platform 2 deep, the wall 3 thick with merlons on every
    other block of its front, the gate cut through on a stone-brick sill,
    a polished andesite lintel course over it, a few stone bricks cracked."""
    for x, z in stair_cells(g):
        k = z - g.front
        if k > 0:
            w.fill(x, -2, z, x, k - 1, z, 'cobblestone')
        w.put(x, k, z, 'stone_brick_stairs', facing='+z', half='bottom')
    top, zp = g.rise, g.front + g.rise
    x0, x1 = g.left - 5, g.left + g.wide + 4
    stone = []
    w.fill(g.left - 1, top - 1, zp, g.left + g.wide, top - 1, zp + 1, 'stone_bricks')
    zw0, zw1 = zp + 2, zp + 4
    wall_top = top + g.tall + 3
    w.fill(x0, top - 1, zw0, x1, top, zw1, 'cobblestone')
    w.fill(x0, top + 1, zw0, x1, wall_top - 1, zw1, 'stone_bricks')
    for x in range(x0, x1 + 1, 2):
        w.put(x, wall_top, zw0, 'stone_bricks')
    w.clear(g.left, top, zw0, g.left + g.wide - 1, top + g.tall - 1, zw1)
    w.fill(g.left, top - 1, zw0, g.left + g.wide - 1, top - 1, zw1, 'stone_bricks')
    w.fill(g.left - 1, top + g.tall, zw0 - 1, g.left + g.wide, top + g.tall, zw0 - 1, 'polished_andesite')
    stone = [p for p, b in w.items() if b.name == 'stone_bricks']
    for p in stone:                                   # 6 in a hundred cracked, by a checksum of the place
        if zlib.crc32(repr(('gate', p)).encode()) % 100 < 6:
            w.put(*p, 'cracked_stone_bricks')


# ------------------------------------------------------------------ building
SLAB_OF = {'chiseled_stone_bricks': 'stone_brick_slab', 'cracked_stone_bricks': 'stone_brick_slab'}


def slab_of(block):
    """A block's slab, or None when it has none (dirt path)."""
    from ..palette import PALETTE
    name = SLAB_OF.get(block) or (block[:-1] if block.endswith('_bricks') else block) + '_slab'
    return name if name in PALETTE else None


def risers(cells, height):
    out = {}
    for (x, z) in cells:
        h = height(x, z)
        for d in DIRS:
            nb = (x + d[0], z + d[1])
            if nb in cells and height(*nb) == h + 1:
                out[(x, z)] = d
    return out


def lay(w, lay_, t, mix, height):
    """Lay the network `lay_` in its stage on a World whose ground is laid
    -> the cells (for labels and tests)."""
    from .walls import weather
    off = lay_.off
    edges = lay_.edge_cells()
    walk = set(off) - edges
    if t.stage == 'markers':                          # the plan of how it is laid, in marker colours
        for (x, z), k in off.items():
            w.put(x, -1, z, MARKERS[2] if k > lay_.walk_half else MARKERS[1])
        for _, cells in lay_.routes:
            for (x, z) in cells:
                w.put(x, -1, z, MARKERS[0])
        return dict(cells=set(off), edge=edges, walk=walk, posts=set(), torches=set(), inlays=set())
    finished = t.stage == 'finished'
    lit = lay_.post_cells()
    posts, torches = (lit, set()) if finished else (set(), lit)
    inlays = lay_.inlay_cells(posts) if finished and t.inlays else set()
    special = {}
    if finished and t.centres:
        special.update({c: t.centres for c in lay_.junctions if c in walk})
        if lay_.landing:
            x0, x1, z0, z1 = lay_.landing.box
            mid = ((x0 + x1) // 2, (z0 + z1) // 2)
            if mid in walk:
                special[mid] = t.centres
    if finished:
        laid = walk_blocks(walk, lay_.bands(mix.chevron), mix, special)
    else:
        laid = {c: t.rough for c in walk}
    for c in edges:
        laid[c] = t.inlays if c in inlays else t.edges if finished else t.rough
    for c in sorted(off):
        w.put(c[0], height(*c) - 1, c[1], laid[c])
        if finished and t.weathered and c in edges and c not in inlays:
            weather(w, c[0], height(*c) - 1, c[1], laid[c])
    rise = risers(set(off), height)
    for c in sorted(rise):
        slab = slab_of(t.edges) if finished and c in edges else slab_of(laid[c])
        if slab:
            w.put(c[0], height(*c), c[1], slab, half='bottom')
    p = lay_.posts
    for (x, z) in sorted(posts):                      # a lantern post: its body, its shaft, a lantern on top
        y = height(x, z)
        w.put(x, y, z, p.body)
        if t.weathered:
            weather(w, x, y, z, p.body)
        for k in range(p.high):
            w.put(x, y + 1 + k, z, p.shaft)
        w.put(x, y + 1 + p.high, z, 'lantern')
    for (x, z) in sorted(torches):
        w.put(x, height(x, z), z, 'torch')
    return dict(cells=set(off), edge=edges, walk=walk, posts=posts, torches=torches, inlays=inlays,
                surface=laid, risers=rise, centres=special)


def build(w, site, t, mix, posts, routes, junctions, landing, mounds, river, gate, bridge, folder):
    """Build the whole network in game into `w` (ground, gate stub, river,
    bridge, paths), then move it into the site's frame -> its cells."""
    from ..world import World
    cx, cz = t.corner
    x0, x1, z0, z1 = cx, cx + site.width - 1, cz, cz + site.depth - 1
    g = World()
    fixed, blockers = set(), []
    if t.stage == 'markers':
        height = lambda x, z: 0                       # noqa: E731
        with site_ground():
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    g.put(x, -1, z, 'grass_block')
    else:
        height = heights(river, mounds)
        ground(g, x0, x1, z0, z1, height, skip=stair_cells(gate) if gate else ())
        if gate:
            gate_stub(g, gate)
            fixed |= stair_cells(gate)
        if river:                                     # the river: the site's
            with site_ground():
                for x in range(river.left, river.left + river.wide):
                    for z in range(z0, z1 + 1):
                        bed = river.surface - river.deep
                        g.put(x, bed - 1, z, river.bed)
                        g.fill(x, bed, z, x, river.surface - 1, z, 'water')
        if bridge:
            from .stamp import stamped
            bw, bb = stamped(os.path.join(folder or '.', bridge.file), ground=True)
            bx, by, bz = bridge.at
            for (x, y, z), blk in bw.items():
                g.put_block(x + bx, y + by, z + bz, blk)
            box = bb.box
            xa, xb = bx + box.x0, bx + box.x0 + box.width - 1
            za, zb = bz + box.z0, bz + box.z0 + box.depth - 1
            fixed |= {(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1)}
            blockers = [(x, z) for x in (xa, xb) for z in (za, zb)]
    lay_ = Layout(t, routes, junctions, landing, fixed, blockers, posts)
    cells = lay(g, lay_, t, mix, height)
    for (x, y, z), blk in g.items():
        w.put_block(x - cx, y, z - cz, blk)
    aged = g.__dict__.get('aged', {})
    if aged:                                          # the weathered blocks, for a swap
        mine = w.__dict__.setdefault('aged', {})
        for put_, block, (x, y, z) in aged.values():
            got = w.blocks.get((x - cx, y, z - cz))
            if got is not None and got.name == put_.name:
                mine[id(got)] = (got, block, (x - cx, y, z - cz))
    cells.update(layout=lay_, height=height, corner=(cx, cz))
    return cells
