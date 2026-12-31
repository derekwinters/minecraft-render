"""The word `keep:`: a tall square keep in tiers, each set back from the one
below, with crenellated walks on the set-backs, a building of its own kind,
with its `keep gate:` and `beacon spire:` lines.

    keep: 24 wide, 3 tiers of 24 rows, set back 2 a tier, storeys of 12 rows on floors 2 thick,
          spruce planks storey floors, walls 3 thick, pilasters 3 wide with panels recessed 1,
          polished diorite trim, deepslate bricks edge, chiseled stone bricks heads, quoins every 3 rows, foot 2 high,
          arrow slits 3 tall at 4 and 8 and 15 and 19 from rows 6 and 12 and 18,
          gothic windows 2 wide 6 tall 2 up reaching 8, windows at 5 and 13 in tier 2,
          windows at 4 and 10 in tier 3,
          newel stairs of spruce stairs on a stone bricks newel in the back left corner, spruce fence stair railing
    keep gate: 12 wide, towers 3 wide 20 tall, wall 14 tall, tower slits at rows 6 and 12,
               passage 4 wide 4 tall, chiseled stone bricks keystones, deepslate brick springers,
               iron bars portcullis 1 in, doors 3 in, torches either side, smooth stone paving,
               dirt path 4 wide to the front
    beacon spire: drum 14 tall 6 in, belfry openings 8 tall at 5 and 6, 3 rows a ring,
                  iron block top 4 wide, beacons 2 wide

The keep's base (`24 wide`, square) stands where `at:` puts it, `3 tiers
of 24 rows`, each `set back 2` a side from the one below; every tier holds
`storeys of 12 rows`, each storey's clear rows under a slab `2 thick` of
the walls' block (the tier's top slab its deck), a floor of `storey
floors` on each slab inside, the ground storey's slab under the ground.
Walls `3 thick` of the walls line's block: on each face corner
`pilasters 3 wide` with the panels between them `recessed 1`, from the
tier's second row (the base tier's foot's top) to under its string
course; the base tier's `foot` (the theme's) `2 high`, the upper tiers a
row of the `edge` block on the walk; a string course of the `trim` and a
deck edge of the `edge` block on each tier's top two rows; `quoins` of
the trim on the pilasters' outer corners, every other `3 rows`. `arrow
slits` cut through the base tier's faces at the places along each face
`from rows` given; `gothic windows`, glass panes `2 wide 6 tall` from `2
up` over each storey's floor in the panel's plane, a sill of the trim's
slab before them and its block under them, a point of upside-down trim
stairs over them with glass behind, and the `heads`' block up to
`reaching 8` over the sill; `windows at 5 and 13 in tier 2` sets a pair
on each face of that tier, counted from its left corner. Each set-back's
walk is crenellated round its edge, a pinnacle with a lantern at each
corner. `newel stairs` climb from the ground floor to the spire drum's floor
round a newel in that inside corner of each tier, stepping in 2 along the
diagonal with the tiers (plan_newel_stairs), the `stair railing` round each
stairwell.

`keep gate`: a frontispiece flush with the base's pilasters in the middle
of its front, `12 wide`: `towers` at its ends, crenellated, the `wall`
between them under a crenellated parapet, `tower slits` up each tower's
middle; through it the `passage`, its `paving` in the ground row, under
an arch of the keep's trim with its `keystones`, `springers` and teeth of the
portcullis's block, the `portcullis` lowered `1 in`, double doors (the
theme's) `3 in`, `torches either side` of the arch, a `path` of the block
named from the gate to the site's front edge.

`beacon spire`: on the top tier's deck, set `in` from the base, a hollow
drum 2 thick `14 tall`, its corners and first row of the `edge` block, its
last row of the trim, `belfry openings` up each face at those places
along it (a trim slab sill, the `heads`' block over them); then a
stepped pyramid of the theme's roof, a ring in each `3 rows`, the last row
of each ring of stairs, up to a layer of the `top` block `4 wide` and the
`beacons` on it. A walk round the drum, crenellated, as the set-backs'.
"""
import re
from dataclasses import dataclass

from ..palette import STAIRS_FOR
from .reading import _block, _err, _phrases

EXAMPLE = 'keep: 24 wide, 3 tiers of 24 rows, set back 2 a tier, storeys of 12 rows on floors 2 thick'
KEEP_WORDS = ('theme', 'site', 'yard', 'at', 'keep', 'keep gate', 'beacon spire', 'walls')
CW = {'+x': '+z', '+z': '-x', '-x': '-z', '-z': '+x'}


@dataclass
class Keep:
    wide: int = 0
    tiers: int = 0
    tier_rows: int = 0
    step: int = 2
    storey: int = 12
    slab: int = 2
    storey_floor: str = 'spruce_planks'
    thick: int = 3
    pilaster: int = 3
    recess: int = 1
    trim: str = 'polished_diorite'
    edge: str = 'deepslate_bricks'
    head: str = 'chiseled_stone_bricks'
    quoins: int = 3
    foot_high: int = 2
    slit_tall: int = 3
    slit_at: tuple = ()
    slit_rows: tuple = ()
    win_wide: int = 2
    win_tall: int = 6
    win_up: int = 2
    win_reach: int = 8
    windows: dict = None        # {tier index: (column, ...)}
    stairs: str = ''            # 'newel stairs of ...': the stairs block, '' for none
    newel: str = 'stone_bricks'
    stair_corner: str = 'back left'
    railing: str = ''           # 'spruce fence stair railing': round the stairwells, '' for none


@dataclass
class Gate:
    wide: int = 0
    tower_wide: int = 3
    tower_tall: int = 0
    wall_tall: int = 0
    slit_rows: tuple = ()
    passage_wide: int = 4
    passage_tall: int = 4
    keystones: str = 'chiseled_stone_bricks'
    springers: str = 'deepslate_brick_stairs'
    portcullis: str = 'iron_bars'
    portcullis_in: int = 1
    doors_in: int = 3
    torches: bool = False
    paving: str = 'smooth_stone'
    path: str = ''
    path_wide: int = 0


@dataclass
class Spire:
    drum: int = 0
    inset: int = 0
    belfry: int = 0
    belfry_at: tuple = ()
    steep: int = 3
    top: str = 'iron_block'
    top_wide: int = 4
    beacons: int = 2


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


def read_keep(src, n, value):
    k = Keep(windows={})
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a keep', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'(\d+) tiers of (\d+) rows', lambda g: put(tiers=int(g[1]), tier_rows=int(g[2]))),
        (r'set back (\d+) a tier', lambda g: put(step=int(g[1]))),
        (r'storeys of (\d+) rows on floors (\d+) thick', lambda g: put(storey=int(g[1]), slab=int(g[2]))),
        (r'(.+?) storey floors', lambda g: put(storey_floor=b(g[1]))),
        (r'walls (\d+) thick', lambda g: put(thick=int(g[1]))),
        (r'pilasters (\d+) wide with panels recessed (\d+)', lambda g: put(pilaster=int(g[1]), recess=int(g[2]))),
        (r'(.+?) trim', lambda g: put(trim=b(g[1]))),
        (r'(.+?) edge', lambda g: put(edge=b(g[1]))),
        (r'(.+?) heads', lambda g: put(head=b(g[1]))),
        (r'quoins every (\d+) rows', lambda g: put(quoins=int(g[1]))),
        (r'foot (\d+) high', lambda g: put(foot_high=int(g[1]))),
        (r'arrow slits (\d+) tall at ([\d and]+) from rows ([\d and]+)',
         lambda g: put(slit_tall=int(g[1]), slit_at=_ints(g[2]), slit_rows=_ints(g[3]))),
        (r'gothic windows (\d+) wide (\d+) tall (\d+) up reaching (\d+)',
         lambda g: put(win_wide=int(g[1]), win_tall=int(g[2]), win_up=int(g[3]), win_reach=int(g[4]))),
        (r'windows at ([\d and]+) in tier (\d+)', lambda g: k.windows.update({int(g[2]) - 1: _ints(g[1])})),
        (r'newel stairs of (.+?) on an? (.+?) newel in the (back left|back right|front left|front right) corner',
         lambda g: put(stairs=_stairs_block(b(g[1])), newel=b(g[2]), stair_corner=g[3])),
        (r'(.+?) stair railing', lambda g: put(railing=b(g[1]))),
    ], EXAMPLE)
    if not (k.wide and k.tiers and k.tier_rows):
        _err(src, n, f"say how wide, and its tiers, like '{EXAMPLE}'")
    if k.tier_rows % k.storey:
        _err(src, n, f'a tier of {k.tier_rows} rows is not whole storeys of {k.storey}')
    if any(t >= k.tiers for t in k.windows):
        _err(src, n, f'the keep has {k.tiers} tiers')
    if k.railing and not k.stairs:
        _err(src, n, "a stair railing goes round the stairwells: add 'newel stairs of stone brick stairs on a stone "
                     "bricks newel in the back left corner'")
    if k.stairs and k.step != 2:
        _err(src, n, "the newel stairs step in a corner with each tier: they need the tiers set back 2")
    if k.win_up + k.win_reach > k.storey - k.slab:
        _err(src, n, "the windows' heads reach into the slab over them: make them shorter")
    return k


def _stairs_block(name):
    return name if name.endswith('_stairs') else STAIRS_FOR.get(name, name.removesuffix('s') + '_stairs')


def read_keep_gate(src, n, value):
    g_ = Gate()
    b = lambda s: _block(src, n, s)                     # noqa: E731
    put = lambda **kw: g_.__dict__.update(kw)          # noqa: E731
    _read(src, n, value, 'a keep gate', [
        (r'(\d+) wide', lambda g: put(wide=int(g[1]))),
        (r'towers (\d+) wide (\d+) tall', lambda g: put(tower_wide=int(g[1]), tower_tall=int(g[2]))),
        (r'wall (\d+) tall', lambda g: put(wall_tall=int(g[1]))),
        (r'tower slits at rows ([\d and]+)', lambda g: put(slit_rows=_ints(g[1]))),
        (r'passage (\d+) wide (\d+) tall', lambda g: put(passage_wide=int(g[1]), passage_tall=int(g[2]))),
        (r'(.+?) keystones', lambda g: put(keystones=b(g[1]))),
        (r'(.+?) springers', lambda g: put(springers=b(g[1]) if b(g[1]).endswith('_stairs') else STAIRS_FOR[b(g[1])])),
        (r'(.+?) portcullis (\d+) in', lambda g: put(portcullis=b(g[1]), portcullis_in=int(g[2]))),
        (r'doors (\d+) in', lambda g: put(doors_in=int(g[1]))),
        (r'torches either side', lambda g: put(torches=True)),
        (r'(.+?) paving', lambda g: put(paving=b(g[1]))),
        (r'(.+?) (\d+) wide to the front', lambda g: put(path=b(g[1]), path_wide=int(g[2]))),
    ], 'keep gate: 12 wide, towers 3 wide 20 tall, wall 14 tall, passage 4 wide 4 tall')
    if not (g_.wide and g_.tower_tall and g_.wall_tall):
        _err(src, n, "say how wide the gate is and how tall its towers and wall, like "
                     "'12 wide, towers 3 wide 20 tall, wall 14 tall'")
    return g_


def read_beacon_spire(src, n, value):
    s = Spire()
    b = lambda v: _block(src, n, v)                     # noqa: E731
    put = lambda **kw: s.__dict__.update(kw)           # noqa: E731
    _read(src, n, value, 'a beacon spire', [
        (r'drum (\d+) tall (\d+) in', lambda g: put(drum=int(g[1]), inset=int(g[2]))),
        (r'belfry openings (\d+) tall at ([\d and]+)', lambda g: put(belfry=int(g[1]), belfry_at=_ints(g[2]))),
        (r'(\d+) rows a ring', lambda g: put(steep=int(g[1]))),
        (r'(.+?) top (\d+) wide', lambda g: put(top=b(g[1]), top_wide=int(g[2]))),
        (r'beacons (\d+) wide', lambda g: put(beacons=int(g[1]))),
    ], 'beacon spire: drum 14 tall 6 in, belfry openings 8 tall at 5 and 6, 3 rows a ring')
    if not (s.drum and s.inset):
        _err(src, n, "say the drum's rows and how far in it stands, like 'drum 14 tall 6 in'")
    return s


class Face:
    """One outer face of a box, as the wall's own frame: x along the face
    (its left corner 0, seen from outside), z into the wall (0 its face
    plane), y the site's."""

    def __init__(self, w, box, face):
        x0, x1, z0, z1 = box
        self.w = w
        self.turns, self.origin = {'-z': (0, (x0, z0)), '+x': (1, (x1 + 1, z0)),
                                   '+z': (2, (x1 + 1, z1 + 1)), '-x': (3, (x0, z1 + 1))}[face]

    def pos(self, x, y, z):
        for _ in range(self.turns):
            x, z = -1 - z, x
        return x + self.origin[0], y, z + self.origin[1]

    def props(self, props):
        p = dict(props)
        for k in ('facing', 'wall'):
            if k in p:
                for _ in range(self.turns):
                    p[k] = CW.get(p[k], p[k])
        if self.turns % 2 and p.get('axis') in ('x', 'z'):
            p['axis'] = 'z' if p['axis'] == 'x' else 'x'
        return p

    def put(self, x, y, z, block, **props):
        self.w.put(*self.pos(x, y, z), block, **self.props(props))

    def remove(self, x, y, z):
        self.w.remove(*self.pos(x, y, z))


def _fill(w, x0, y0, z0, x1, y1, z1, block, **props):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                w.put(x, y, z, block, **props)


def _clear(w, x0, y0, z0, x1, y1, z1):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                w.remove(x, y, z)


def _parapet(w, x0, x1, z0, z1, y, walls, trim, slab):
    """A crenellated parapet round a deck's rim at walking level y: merlons
    at even distances from the nearest corner under trim slabs, a pinnacle
    with a lantern at each corner."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            along = (x - x0) if z in (z0, z1) else (z - z0)
            n = (x1 - x0) if z in (z0, z1) else (z1 - z0)
            if x in (x0, x1) and z in (z0, z1):
                _fill(w, x, y, z, x, y + 2, z, walls)
                w.put(x, y + 3, z, trim)
                w.put(x, y + 4, z, 'lantern')
            elif min(along, n - along) % 2 == 0:
                _fill(w, x, y, z, x, y + 1, z, walls)
                w.put(x, y + 2, z, slab, half='bottom')
            else:
                w.put(x, y, z, walls)
                w.put(x, y + 1, z, slab, half='bottom')


def build_keep(w, box, k, gate, sp, walls, foot, roof, door, glass, site_front=0):
    """Lay the keep in its box (row 0 the walking level) -> its cells, for
    labels and checks."""
    A, B = k.trim, k.edge
    stairs = STAIRS_FOR.get(A, A + '_stairs')
    slab = stairs.replace('_stairs', '_slab')
    head = k.head
    roof_stairs = STAIRS_FOR.get(roof, roof.removesuffix('s') + '_stairs')
    y0s = [t * k.tier_rows for t in range(k.tiers)]

    def tier_box(t):
        i = t * k.step
        return box.x0 + i, box.x0 + k.wide - 1 - i, box.z0 + i, box.z0 + k.wide - 1 - i, y0s[t], \
            y0s[t] + k.tier_rows - 1

    def floors(t):
        return [y0s[t] + i * k.storey for i in range(k.tier_rows // k.storey)]
    clear = k.storey - k.slab
    tiers = []
    for t in range(k.tiers):
        x0, x1, z0, z1, ty0, ty1 = tier_box(t)
        n = x1 - x0 + 1
        for y in range(ty0, ty1 + 1):
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if min(x - x0, x1 - x, z - z0, z1 - z) < k.thick:
                        w.put(x, y, z, walls)
        for fl in floors(t):
            _fill(w, x0, fl + clear, z0, x1, fl + clear + k.slab - 1, z1, walls)
        for fl in floors(t):
            i = k.thick
            _fill(w, x0 + i, fl - 1, z0 + i, x1 - i, fl - 1, z1 - i, k.storey_floor)
            if fl == 0:
                _fill(w, x0 + i, -2, z0 + i, x1 - i, -2, z1 - i, walls)
        rec_lo = ty0 + (k.foot_high if t == 0 else 1)
        for face in ('-z', '+x', '+z', '-x'):
            f = Face(w, (x0, x1, z0, z1), face)
            for x in range(n):
                if t == 0:
                    for y in range(ty0, ty0 + k.foot_high):
                        f.put(x, y, 0, foot)
                else:
                    f.put(x, ty0, 0, B)
                f.put(x, ty1 - 1, 0, A)
                f.put(x, ty1, 0, B)
                if k.pilaster <= x < n - k.pilaster:
                    for y in range(rec_lo, ty1 - 1):
                        for z in range(k.recess):
                            f.remove(x, y, z)
            for x in (0, n - 1):
                for y in range(rec_lo, ty1 - 1):
                    if ((y - rec_lo) // k.quoins) % 2 == 0:
                        f.put(x, y, 0, A)
            if t == 0:
                for x in k.slit_at:
                    for y in k.slit_rows:
                        for yy in range(y, y + k.slit_tall):
                            for z in range(1, k.thick):
                                f.remove(x, yy, z)
            for x in k.windows.get(t, ()):
                for fl in floors(t):
                    _gothic(f, x, fl, k, glass, A, slab, stairs, head)
        if t > 0:
            px0, px1, pz0, pz1, _, _ = tier_box(t - 1)
            _parapet(w, px0, px1, pz0, pz1, ty0, walls, A, slab)
        tiers.append((x0, x1, z0, z1, ty0, ty1))
    g = _gate(w, box, k, gate, walls, foot, A, B, slab, door, head) if gate else None
    if gate and gate.path:
        px0 = box.x0 + (k.wide - gate.path_wide) // 2
        for x in range(px0, px0 + gate.path_wide):
            for z in range(site_front, box.z0):
                w.put(x, -1, z, gate.path)
    s = _spire(w, box, k, sp, walls, A, B, slab, roof, roof_stairs, head)
    _parapet(w, *tier_box(k.tiers - 1)[:4], k.tiers * k.tier_rows, walls, A, slab)
    st = build_newel_stairs(w, box, k, sp, k.newel) if k.stairs else None
    return dict(tiers=tiers, floors=[floors(t) for t in range(k.tiers)], gate=g, spire=s, stairs=st,
                top=max(y for _, y, _ in w.blocks) if w.blocks else 0)


def _gothic(f, x, fl, k, glass, A, slab, stairs, head):
    y = fl + k.win_up
    top = y + k.win_tall
    for i in range(k.win_wide):
        xx = x + i
        f.put(xx, y - 1, 0, slab, half='top')
        f.put(xx, y - 1, 1, A)
        for yy in range(y, top):
            f.put(xx, yy, 1, glass, axis='x')
            f.remove(xx, yy, 2)
        f.put(xx, top, 2, glass, axis='x')
        f.put(xx, top, 1, stairs, half='top', facing='-x' if i == 0 else '+x')
        for yy in range(top + 1, y + k.win_reach):
            f.put(xx, yy, 1, head)


def _gate(w, box, k, g, walls, foot, A, B, slab, door, head):
    z = box.z0
    mid = box.x0 + k.wide // 2                          # the site's middle line, between two columns
    gx0 = mid - g.wide // 2
    gx1 = gx0 + g.wide - 1
    towers = (range(gx0, gx0 + g.tower_wide), range(gx1 - g.tower_wide + 1, gx1 + 1))
    for x in range(gx0, gx1 + 1):
        tw = any(x in t for t in towers)
        top = g.tower_tall if tw else g.wall_tall
        for y in range(k.foot_high, top):
            w.put(x, y, z, walls)
        for y in range(k.foot_high):
            w.put(x, y, z, foot)
        if tw:
            w.put(x, top - 1, z, A)
            if x in (towers[0][0], towers[0][-1], towers[1][0], towers[1][-1]):
                w.put(x, top, z, walls)
                w.put(x, top + 1, z, slab, half='bottom')
            else:
                w.put(x, top, z, slab, half='bottom')
        else:
            w.put(x, top - 1, z, B)
    inner = range(gx0 + g.tower_wide, gx1 - g.tower_wide + 1)
    for i, x in enumerate(inner):
        w.put(x, g.wall_tall, z, walls)
        if i % 2 == 0 or x == inner[-1]:
            w.put(x, g.wall_tall + 1, z, walls)
            w.put(x, g.wall_tall + 2, z, slab, half='bottom')
        else:
            w.put(x, g.wall_tall + 1, z, slab, half='bottom')
    for t in towers:
        xm = t[1]
        for y in g.slit_rows:
            _clear(w, xm, y, z, xm, y + k.slit_tall - 1, z + k.thick - 1)
    ax0 = mid - g.passage_wide // 2
    ax1 = ax0 + g.passage_wide - 1
    _clear(w, ax0, 0, z, ax1, g.passage_tall, z + g.doors_in)
    for x in range(ax0, ax1 + 1):
        w.put(x, -1, z + 1, g.paving)
        w.put(x, -1, z + 2, g.paving)
    h = g.passage_tall + 1                              # the arch: jambs, head row, a pointed tip
    xm = (ax0 + ax1) // 2
    tip = sorted({xm, ax0 + ax1 - xm})
    pts = [(ax0 - 1, y) for y in range(1, h + 1)] + [(ax1 + 1, y) for y in range(1, h + 1)] + \
          [(x, h) for x in range(ax0, ax1 + 1)] + [(x, h + 1) for x in tip]
    for x, y in pts:
        w.put(x, y, z, A)
    for x in tip:
        w.put(x, h, z, g.keystones)
    w.put(ax0, h - 1, z, g.springers, facing='-x', half='top')
    w.put(ax1, h - 1, z, g.springers, facing='+x', half='top')
    for x in range(ax0 + 1, ax1):
        w.put(x, h - 1, z, g.portcullis)
    for x in range(ax0, ax1 + 1):
        for y in range(0, g.passage_tall + 1):
            w.put(x, y, z + g.portcullis_in, g.portcullis, axis='x')
    for i, x in enumerate(range(ax0, ax1 + 1)):
        for half, dy in (('lower', 0), ('upper', 1)):
            w.put(x, dy, z + g.doors_in, door, facing='-z', hinge='left' if i % 2 == 0 else 'right', open=False,
                  half=half)
    if g.torches:
        for x in (ax0 - 2, ax1 + 2):
            w.put(x, 3, z - 1, 'torch', wall='+z')
    return dict(gate=(gx0, gx1), passage=(ax0, ax1), towers=towers)


def _spire(w, box, k, sp, walls, A, B, slab, roof, roof_stairs, head):
    i = sp.inset
    x0, x1 = box.x0 + i, box.x0 + k.wide - 1 - i
    z0, z1 = box.z0 + i, box.z0 + k.wide - 1 - i
    y0 = k.tiers * k.tier_rows
    pyr = y0 + sp.drum
    for y in range(y0, pyr):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if min(x - x0, x1 - x, z - z0, z1 - z) < 2:
                    w.put(x, y, z, B if x in (x0, x1) and z in (z0, z1) else walls)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                w.put(x, y0, z, B)
                w.put(x, pyr - 1, z, A)
    for face in ('-z', '+x', '+z', '-x'):
        f = Face(w, (x0, x1, z0, z1), face)
        for x in sp.belfry_at:
            f.put(x, y0 + 1, 0, slab, half='bottom')
            for y in range(y0 + 2, y0 + 2 + sp.belfry):
                for z in (0, 1):
                    f.remove(x, y, z)
            f.put(x, y0 + 2 + sp.belfry, 0, head)
    a, b, az, bz, y = x0, x1, z0, z1, pyr
    rings = (x1 - x0 + 1 - sp.top_wide) // 2
    for _ in range(rings):
        for r in range(sp.steep):
            last = r == sp.steep - 1
            for x in range(a, b + 1):
                for z in range(az, bz + 1):
                    if (x in (a, b) or z in (az, bz)) and last:
                        fc = '+z' if z == az else '-z' if z == bz else '+x' if x == a else '-x'
                        w.put(x, y, z, roof_stairs, facing=fc)
                    else:
                        w.put(x, y, z, roof)
            y += 1
        a, b, az, bz = a + 1, b - 1, az + 1, bz - 1
    _fill(w, a, y, az, b, y, bz, sp.top)
    bo, bzo = a + (sp.top_wide - sp.beacons) // 2, az + (sp.top_wide - sp.beacons) // 2
    _fill(w, bo, y + 1, bzo, bo + sp.beacons - 1, y + 1, bzo + sp.beacons - 1, 'beacon')
    return dict(drum=(x0, x1, z0, z1), base=y0, pyramid=pyr, iron=y, beacon=y + 1, rings=rings,
                beacons=(bo, bzo))


MIRROR = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
STAIR_HEAD = 3                  # clear rows over every tread the newel stairs keep where they can (2 at the least)
STAIR_LANDINGS = 2              # flat steps the newel stairs may take to meet each floor


def plan_newel_stairs(box, k, sp):
    """The newel stairs' way up, worked out in the keep's back-left frame:
    a stair round a newel 3 x 3 in each tier's inside back-left corner, a
    stair on every cell (8 rows a lap), from the ground floor to the spire
    drum's floor. A tier set back 2 puts the next tier's newel 2 in along the
    diagonal, so the two rings share one corner cell: the way crosses there to
    the next ring, which turns the other way. Each floor is met by a tread
    level with it beside a cell of the room (its way off); the top one by a
    last tread out of the ring into the drum. A tread under the next tier's
    walls keeps STAIR_HEAD clear rows. -> dict(treads=[(x, y, z, facing)],
    newels=[(x, z, y0, y1)], exits={floor: (x, z)}, entry=(x, z), rings) in
    the keep's real corner, or None when no way fits."""
    T, R, S, th, st, W = k.tiers, k.tier_rows, k.storey, k.thick, k.step, k.wide
    x0, z0 = box.x0, box.z0

    def inner(t):
        if t >= T:
            return x0 + sp.inset + 2, x0 + W - 1 - sp.inset - 2
        return x0 + t * st + th, x0 + W - 1 - t * st - th

    def inside(c, t):
        a, b = inner(t)
        return a <= c[0] <= b and a <= c[1] <= b

    rings, newels = [], []
    for t in range(T):
        a, b = inner(t)
        nx, nz = a + 1, b - 1
        cw = [(nx - 1, nz + 1), (nx, nz + 1), (nx + 1, nz + 1), (nx + 1, nz), (nx + 1, nz - 1), (nx, nz - 1),
              (nx - 1, nz - 1), (nx - 1, nz)]
        rings.append(cw)
        newels.append((nx, nz))
    shaft = {c for r in rings for c in r} | set(newels)
    top = T * R

    def exit_of(c, F):
        t = min(F // R, T)
        for d in ((-1, 0), (0, -1), (1, 0), (0, 1)):
            e = (c[0] + d[0], c[1] + d[1])
            if inside(e, t) and e not in shaft:
                return e
        return None

    def stub(c):                               # a last tread out of the ring onto the drum's floor
        for d in ((0, -1), (1, 0), (-1, 0), (0, 1)):
            s1 = (c[0] + d[0], c[1] + d[1])
            e = (s1[0] + d[0], s1[1] + d[1])
            if inside(s1, T) and inside(e, T) and s1 not in shaft and e not in shaft:
                return s1, e
        return None

    best = []

    def dfs(path, senses, t, i, s, land, head):
        cell = (rings[t] if senses[t] > 0 else rings[t][::-1])[i]
        if s == top - 1 and inside(cell, T) and (got := stub(cell)):
            best.append((land, -sum(p[3] for p in path if p[4]), list(path), got, senses))
            return
        if s >= top:
            return
        steps = [(t, (i + 1) % 8, s + 1, land, False)]
        if land < most:
            steps.append((t, (i + 1) % 8, s, land + 1, False))
        if t + 1 < T and cell in rings[t + 1]:
            nxt = rings[t + 1] if senses[t + 1] > 0 else rings[t + 1][::-1]
            steps.append((t + 1, (nxt.index(cell) + 1) % 8, s + 1, land, True))
        for t2, i2, s2, l2, crossed in steps:
            c2 = (rings[t2] if senses[t2] > 0 else rings[t2][::-1])[i2]
            if not inside(c2, t2 + 1) and s2 > (t2 + 1) * R - head:
                continue
            if s2 % S == 0 and s2 != s and s2 < top and not exit_of(c2, s2):
                continue
            if s2 == top:
                continue
            path.append((c2, s2, t2, s2 if crossed else 0, crossed))
            dfs(path, senses, t2, i2, s2, l2, head)
            path.pop()

    most = 0
    for head, most in ((h, m) for h in (STAIR_HEAD, 2) for m in range(STAIR_LANDINGS + 1)):
        for first in (1, -1):
            senses = [first * (-1) ** t for t in range(T)]
            order = rings[0] if first > 0 else rings[0][::-1]
            for i, c in enumerate(order):
                prev = order[i - 1]
                if exit_of(prev, 0) or exit_of(c, 0):
                    dfs([(c, 1, 0, 0, False)], senses, 0, i, 1, 0, head)
        if best:
            break
    if not best:
        return None
    land, _, path, (last, out), senses = min(best, key=lambda b: (b[0], b[1]))
    cells = [p[0] for p in path] + [last]
    surf = [p[1] for p in path] + [top]
    treads = []
    for j, (c, s) in enumerate(zip(cells, surf)):
        nxt = cells[j + 1] if j + 1 < len(cells) else out
        d = (nxt[0] - c[0], nxt[1] - c[1])
        face = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[d]
        flat = j > 0 and s == surf[j - 1]
        treads.append((c[0], s - 1, c[1], None if flat else face))
    exits = {}
    for c, s in zip(cells, surf):
        if s % S == 0 and s not in exits and s < top:
            exits[s] = exit_of(c, s)
    exits[top] = out
    order = rings[0] if senses[0] > 0 else rings[0][::-1]
    i0 = order.index(cells[0])
    entry = order[i0 - 1] if exit_of(order[i0 - 1], 0) else cells[0]
    ring_of = [p[2] for p in path] + [T - 1]
    nw = []
    for t, (nx, nz) in enumerate(newels):
        ys = [y for (x, y, z, _), r in zip(treads, ring_of) if r == t]
        if not ys:
            continue
        lo, hi = min(ys), max(ys)
        F = lo // S * S
        nw.append((nx, nz, lo if lo >= F + S - k.slab else F, hi))
    spans = []
    for t in range(T):
        ys = [y for (x, y, z, _), r in zip(treads, ring_of) if r == t]
        spans.append((min(ys), max(ys) + STAIR_HEAD) if ys else None)
    plan = dict(treads=treads, newels=nw, exits=exits, entry=entry, rings=rings, spans=spans, landings=land,
                head=head)
    return _mirror(plan, box, k)


def _mirror(plan, box, k):
    """The plan worked out in the back-left corner -> in the keep's corner."""
    fx = 'right' in k.stair_corner
    fz = 'front' in k.stair_corner
    mx = lambda x: 2 * box.x0 + k.wide - 1 - x if fx else x        # noqa: E731
    mz = lambda z: 2 * box.z0 + k.wide - 1 - z if fz else z        # noqa: E731

    def face(f):
        if f and (fx and 'x' in f or fz and 'z' in f):
            return MIRROR[f]
        return f
    return dict(plan, treads=[(mx(x), y, mz(z), face(f)) for x, y, z, f in plan['treads']],
                newels=[(mx(x), mz(z), a, b) for x, z, a, b in plan['newels']],
                exits={F: (mx(x), mz(z)) for F, (x, z) in plan['exits'].items()},
                entry=(mx(plan['entry'][0]), mz(plan['entry'][1])),
                rings=[[(mx(x), mz(z)) for x, z in r] for r in plan['rings']])


def build_newel_stairs(w, box, k, sp, walls):
    """Lay the newel stairs (plan_newel_stairs) in the built keep: each tread
    a stair of the stairs block (a full block where it is flat), each ring's
    newel from the floor under its lowest tread to its highest, the storey
    slabs cut out STAIR_HEAD rows over every tread (never a wall), and the
    railing round each stairwell's hole on the floor over it, but at the way
    off. -> the plan with its cut cells and railings, for labels and checks."""
    p = plan_newel_stairs(box, k, sp)
    if p is None:
        return None
    T, R, S = k.tiers, k.tier_rows, k.storey
    top = T * R
    x0, W, th, st = box.x0, k.wide, k.thick, k.step

    def inner(t):
        if t >= T:
            return x0 + sp.inset + 2, x0 + W - 1 - sp.inset - 2
        return x0 + t * st + th, x0 + W - 1 - t * st - th

    def inside(x, z, y):
        a, b = inner(min(y // R, T))
        za, zb = a - box.x0 + box.z0, b - box.x0 + box.z0
        return a <= x <= b and za <= z <= zb

    for x, z, y0, y1 in p['newels']:
        for y in range(y0, y1 + 1):
            w.put(x, y, z, walls)
    cut = []
    taken = {(x, y, z) for x, y, z, _ in p['treads']} | \
        {(x, y, z) for x, z, y0, y1 in p['newels'] for y in range(y0, y1 + 1)}
    newel_at = {(x, z) for x, z, _, _ in p['newels']}
    for ring, span in zip(p['rings'], p['spans']):          # each ring's shaft open from its lowest tread up
        for x, z in (ring if span else ()):
            for yy in range(span[0], span[1] + 1):
                if (x, yy, z) in w.blocks and (x, yy, z) not in taken and (x, z) not in newel_at \
                        and inside(x, z, yy):
                    w.remove(x, yy, z)
                    cut.append((x, yy, z))
    for x, y, z, f in p['treads']:
        for yy in range(y + 1, y + 1 + STAIR_HEAD):
            if (x, yy, z) in w.blocks and (x, yy, z) not in taken and inside(x, z, yy):
                w.remove(x, yy, z)
                cut.append((x, yy, z))
    for x, y, z, f in p['treads']:
        if f:
            w.put(x, y, z, k.stairs, facing=f, half='bottom')
        else:
            w.put(x, y, z, next((b for b, s_ in STAIRS_FOR.items() if s_ == k.stairs), k.newel))
    heads = {(x, yy, z) for x, y, z, _ in p['treads'] for yy in range(y + 1, y + 1 + STAIR_HEAD)}
    for x, y, z, f in p['treads']:                 # under each tread an upside-down stair: one ribbon
        if f and (x, y - 1, z) not in w.blocks and (x, y - 1, z) not in heads:
            w.put(x, y - 1, z, k.stairs, facing=MIRROR[f], half='top')
            taken.add((x, y - 1, z))
    rails = []
    if k.railing:
        for F in range(S, top + 1, S):
            busy = {(x, z) for x, y, z, _ in p['treads'] if F - 1 <= y <= F + 1}
            for ring, span, (nx, nz, n0, n1) in zip(p['rings'], p['spans'], p['newels']):
                if span and span[0] <= F and span[1] >= F - 1:
                    busy |= set(ring) | {(nx, nz)}
            holes = {(x, z) for x, y, z in cut if y == F - 1 and (x, y, z) not in w.blocks}
            for hx, hz in sorted(holes):
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        x, z = hx + dx, hz + dz
                        if (x, z) in busy or (x, z) == p['exits'].get(F) or not inside(x, z, F):
                            continue
                        if (x, F - 1, z) in w.blocks and (x, F, z) not in w.blocks and (x, F + 1, z) not in w.blocks:
                            w.put(x, F, z, k.railing)
                            rails.append((x, F, z))
    return dict(p, cut=cut, rails=rails)
