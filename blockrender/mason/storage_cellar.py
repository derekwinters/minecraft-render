"""The storage cellar words: a golem storage room under a whole plot,
reached by a straight stair, its chests in labelled columns.

    storage cellar: 6 deep, chests 3 high, with spacers, band 2 up, cornice 3 up,
        stair at 12 from 12 to 7, railed at 12 11 and 11 10,
        vestibule 13 to 14 by 6 to 14 and 11 by 5 to 13, iron door at 11 13,
        posts at 10 14 and 1 14, strip 2 to 9 by 13 and 2 by 2 to 12,
        steps at 9 10 facing left, spine at 5 from 4 to 11 2 high sorted by copper chests 2 and 6,
        spine right holding spruce and birch,
        lanterns at 8 9 and 8 5, tool chest at 13 5 facing front holding axe then saw,
        lantern over the foot
    chest run: 9 14 to 2 14, facing front, holding oak and spruce and birch, sorted by copper chest 1
    copper chest: at 7 12, facing back, golem at 8 12

Every place is counted from the site's front-left corner, x from the left
and z from the front. `storage cellar:` digs a room under the whole site,
its walk `6 deep`: a ring of deepslate bricks on the site's edge (deepslate
tiles on the walk's row) from the floor slab up to the ground, a floor of
polished deepslate on a stone brick slab, a stone brick ceiling row under
the ground; a polished diorite `band` and a deepslate tile `cornice` that
many rows up from the walk round the ring and the vestibule. The `stair`
climbs a row a block along x 12 from z 12 (its lowest tread, on the walk)
to z 7 (its top step in the floor over it), solid under each tread and 3
rows clear over it, a spruce fence round its opening upstairs (`railed
at`); its foot is the cell past its lowest tread, with a lantern hung over
it (`lantern over the foot`). The `vestibule` is solid round the flight
(boxes `x0 to x1 by z0 to z1`, or one row `11 by 5 to 13`), with ONE `iron
door` beside the foot and a polished blackstone button either side of it,
over the door in the room and over the foot. Chests stand `3 high` (the
bottom one a row down, over a `strip` of the walk sunk a row in polished
diorite, `steps` of diorite stairs out of it) in columns of two, a post
of deepslate tiles between columns `with spacers`, more `posts` where
named. A `spine` is a core of the ring's block with the band on top, chests
`2 high` on both sides; `spine right holding oak and spare` gives that
face's columns, in order along the spine, a wood each (logs in the walk's
row, planks over them, a labelled frame each; `spare` or none: empty). `tool chest` sets a chest with a frame over it
on the band and one on the cornice, each holding a thing in turn.

Each `chest run:` line is a row of chest columns from one cell to another
along the ring or the vestibule, the chests `facing` the room, each column
`holding` a wood, a labelled frame for each chest (`spare` for an empty
column): 3 high, planks in the sunk row, logs in the walk's row and stripped
logs in the row over them, the third row, built later; 2 high, logs in the
walk's row and planks over them;
`sorted by copper chest 1` names the copper chest that sorts into it. Each
`copper chest:` line, in order, is a copper chest on the walk, its copper
golem beside it, a hopper column from the floor over it down into it and a
deposit barrel over that with a frame on its lid showing its first wood.
Or one `copper column:` line (copper_column.py) in place of the copper
chests: the cellar's one copper chest at the foot of a chest column, fed
from behind; every run's chests go nearest it, no `sorted by` needed.
"""
import re
from dataclasses import dataclass, field

from .keep import _read
from .reading import _block, _err

CELLAR = 'storage cellar: 6 deep, chests 3 high, with spacers, stair at 12 from 12 to 7, iron door at 11 13'
RUN = 'chest run: 9 14 to 2 14, facing front, holding oak and spruce, sorted by copper chest 1'
FACE = {'front': '-z', 'back': '+z', 'left': '-x', 'right': '+x'}
BACK = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
INTO = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
DIRN = {v: k for k, v in INTO.items()}
LEFT_OF = {'+z': (-1, 0), '-z': (1, 0), '+x': (0, 1), '-x': (0, -1)}   # a viewer facing that way
ROLES = dict(vault_wall='deepslate_bricks', vault_wall_base='deepslate_tiles', vault_slab='stone_bricks',
             vault_floor='polished_deepslate', vault_floor_line='polished_diorite', vault_frame='polished_diorite',
             vault_trim='deepslate_tiles', vault_stairs='polished_diorite_stairs',
             vault_button='polished_blackstone_button', lantern='lantern', rail='spruce_fence')


@dataclass
class Cellar:
    deep: int = 6
    high: int = 3
    spacer: bool = False
    band_up: int = 2
    cornice_up: int = 3
    stair: tuple = None                  # (x, z from, z to): the flight along z, or ('across', z, x0, x1)
    rail: list = field(default_factory=list)
    vestibule: list = field(default_factory=list)   # (x0, x1, z0, z1)
    door: tuple = None
    posts: list = field(default_factory=list)
    strip: list = field(default_factory=list)       # (x0, x1, z0, z1)
    steps: list = field(default_factory=list)       # ((x, z), facing)
    spine: tuple = None                  # (along, at, lo, hi, high, (copper a, copper b))
    spine_woods: dict = field(default_factory=dict)  # a spine face ('+x' ...) -> a wood a column, None spare
    lanterns: list = field(default_factory=list)
    tool: tuple = None                   # (x, z, facing, items)
    foot_lantern: bool = False
    walls: str = 'deepslate_bricks'


@dataclass
class ChestRun:
    cells: list
    facing: str
    woods: list = field(default_factory=list)       # a wood a column, None for a spare one
    copper: int = 1


def _pairs(s):
    v = [int(k) for k in re.findall(r'\d+', s)]
    return [(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)]


def _boxes(s):
    """'13 to 14 by 6 to 14 and 11 by 5' -> [(13, 14, 6, 14), (11, 11, 5, 5)]."""
    out = []
    for part in s.split(' and '):
        m = re.fullmatch(r'(\d+)(?: to (\d+))? by (\d+)(?: to (\d+))?', part.strip())
        if not m:
            return None
        a, b, c, d = m.groups()
        out.append((int(a), int(b or a), int(c), int(d or c)))
    return out


def read_cellar(src, n, value):
    k = Cellar()
    put = lambda **kw: k.__dict__.update(kw)           # noqa: E731

    def boxes(g, what):
        got = _boxes(g[1])
        if got is None:
            _err(src, n, f"'{g[0]}': say each box as 'x0 to x1 by z0 to z1', like 'vestibule 13 to 14 by 6 to 14'")
        put(**{what: got})

    def spine(g):
        along = 'z' if g[1] == 'at' else 'x'
        put(spine=(along, int(g[2]), int(g[3]), int(g[4]), int(g[5]),
                   (int(g[6]), int(g[7])) if g[6] else None))

    def tool(g):
        put(tool=(int(g[1]), int(g[2]), FACE[g[3]], ['_'.join(i.split()) for i in g[4].split(' then ')]))
    _read(src, n, value, 'a storage cellar', [
        (r'(\d+) deep', lambda g: put(deep=int(g[1]))),
        (r'chests (\d+) high', lambda g: put(high=int(g[1]))),
        (r'with spacers', lambda g: put(spacer=True)),
        (r'band (\d+) up', lambda g: put(band_up=int(g[1]))),
        (r'cornice (\d+) up', lambda g: put(cornice_up=int(g[1]))),
        (r'stair at (\d+) from (\d+) to (\d+)', lambda g: put(stair=(int(g[1]), int(g[2]), int(g[3])))),
        (r'railed at (.+)', lambda g: put(rail=_pairs(g[1]))),
        (r'vestibule (.+)', lambda g: boxes(g, 'vestibule')),
        (r'iron door at (\d+) (\d+)', lambda g: put(door=(int(g[1]), int(g[2])))),
        (r'posts at (.+)', lambda g: put(posts=_pairs(g[1]))),
        (r'strip (.+)', lambda g: boxes(g, 'strip')),
        (r'steps at (.+)', lambda g: put(steps=[((int(a), int(c)), FACE[f]) for a, c, f in
                                                 re.findall(r'(\d+) (\d+) facing (front|back|left|right)', g[1])])),
        (r'spine (at|across) (\d+) from (\d+) to (\d+) (\d+) high(?: sorted by copper chests (\d+) and (\d+))?', spine),
        (r'spine (front|back|left|right) holding (.+)', lambda g: k.spine_woods.update(
            {FACE[g[1]]: [None if w.strip() == 'spare' else '_'.join(w.split()) for w in g[2].split(' and ')]})),
        (r'lanterns at (.+)', lambda g: put(lanterns=_pairs(g[1]))),
        (r'tool chest at (\d+) (\d+) facing (front|back|left|right) holding (.+)', tool),
        (r'lantern over the foot', lambda g: put(foot_lantern=True)),
        (r'(.+?) walls', lambda g: put(walls=_block(src, n, g[1]))),
    ], CELLAR)
    if k.stair is None or k.door is None:
        _err(src, n, f"a storage cellar has its stair and its iron door, like '{CELLAR}'")
    if abs(k.stair[1] - k.stair[2]) + 1 != k.deep:
        _err(src, n, f'the stair climbs from the walk to the floor over it: {k.deep} treads, as the cellar is deep')
    return k


def read_chest_run(src, n, value):
    got = {}

    def cells(g):
        a, b = (int(g[1]), int(g[2])), (int(g[3]), int(g[4]))
        if a[0] != b[0] and a[1] != b[1]:
            _err(src, n, f"'{g[0]}': a chest run is straight, along x or along z")
        steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        dx, dz = (b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1])
        got['cells'] = [(a[0] + dx * i, a[1] + dz * i) for i in range(steps + 1)]
    _read(src, n, value, 'a chest run', [
        (r'(\d+) (\d+) to (\d+) (\d+)', cells),
        (r'facing (front|back|left|right)', lambda g: got.update(facing=FACE[g[1]])),
        (r'holding (.+)', lambda g: got.update(woods=[None if w.strip() == 'spare' else '_'.join(w.split())
                                                      for w in g[1].split(' and ')])),
        (r'sorted by copper chest (\d+)', lambda g: got.update(copper=int(g[1]))),
    ], RUN)
    if 'cells' not in got or 'facing' not in got:
        _err(src, n, f"say where a chest run goes and which way its chests face, like '{RUN}'")
    return ChestRun(got['cells'], got['facing'], got.get('woods', []), got.get('copper', 1))


def columns(cells, spacer):
    """A straight run of cells -> (columns of 2, posts): with spacers a post
    between neighbouring columns, the cells left over at the ends posts."""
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


def _cells_of(boxes):
    return [(x, z) for x0, x1, z0, z1 in boxes for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]


def build(w, k, runs, coppers, site_w, site_d, roles=None, column=None):
    """Dig the cellar's shell (before what stands over it), lay the stair -> a
    function that lays its room (after the floors over it), giving its info.
    `column` is a copper column (copper_column.py) in place of the copper
    chests: every run's chests nearest it first."""
    R = dict(ROLES, vault_wall=k.walls, **(roles or {}))
    put = lambda x, y, z, role, **p: w.put(x, y, z, R.get(role, role), **p)   # noqa: E731
    C = -k.deep
    r0x, r1x, r0z, r1z = 0, site_w - 1, 0, site_d - 1
    low = C - 1 if k.high == 3 else C
    for x in range(r0x, r1x + 1):                                   # dug out under the ground row
        for z in range(r0z, r1z + 1):
            for y in range(low - 2, -1):
                w.remove(x, y, z)
    for y in range(C - 2, -1):                                      # the ring, floor slab and ceiling row
        role = 'vault_wall_base' if y == C else 'vault_wall'
        for az, ax in ((r0z, r0x), (r1z, r1x)):
            for x in range(r0x, r1x + 1):
                put(x, y, az, role)
            for z in range(r0z, r1z + 1):
                put(ax, y, z, role)
    for x in range(r0x + 1, r1x):
        for z in range(r0z + 1, r1z):
            put(x, C - 2, z, 'vault_slab')
            put(x, C - 1, z, 'vault_floor')
            put(x, -2, z, 'vault_slab')

    def stair():
        sx, za, zb = k.stair
        sgn = -1 if zb < za else 1
        treads = []
        for i in range(k.deep):                                     # solid under, 3 clear rows over
            y, z = C + i, za + sgn * i
            if i:
                for yy in range(C - 1, y):
                    put(sx, yy, z, 'vault_wall')
            put(sx, y, z, 'vault_stairs', facing='+z' if sgn > 0 else '-z')
            for yy in range(y + 1, y + 4):
                w.remove(sx, yy, z)
            treads.append((sx, y, z))
        for x, z in k.rail:
            put(x, 0, z, 'rail')
        return treads

    def room():
        band, corn = C + k.band_up, C + k.cornice_up
        sx, za, zb = k.stair
        foot = (sx, za + (1 if zb < za else -1))                   # the cell past the lowest tread
        solid = _cells_of(k.vestibule)
        inside = {(x, z) for x in range(r0x + 1, r1x) for z in range(r0z + 1, r1z)}
        open_ = inside - set(solid)
        band_cells = [q for q in solid if any((q[0] + a, q[1] + b) in open_ for a, b in INTO.values())]
        for x, z in solid:                                          # the vestibule, solid
            for y in range(C, -2):
                put(x, y, z, 'vault_wall_base' if y == C else 'vault_wall')
        for y, role in ((band, 'vault_frame'), (corn, 'vault_trim')):
            for az, ax in ((r0z, r0x), (r1z, r1x)):
                for x in range(r0x + 1, r1x):
                    put(x, y, az, role)
                for z in range(r0z + 1, r1z):
                    put(ax, y, z, role)
            for x, z in band_cells:
                put(x, y, z, role)
        dx, dz = k.door                                             # the iron door, a button either side
        side = (dx - foot[0], dz - foot[1])
        out = DIRN[(-side[0], -side[1])]
        for y in (C, C + 1):
            w.remove(dx, y, dz)
        for half, dy in (('lower', 0), ('upper', 1)):
            w.put(dx, C + dy, dz, 'iron_door', facing=out, hinge='left', open=False, half=half)
        put(dx + side[0], band, dz + side[1], 'vault_button', facing=out)            # in the room, over the door
        put(foot[0], band, foot[1], 'vault_button', facing=DIRN[(foot[0] - sx, foot[1] - za)])   # over the foot
        rows, posts = [], [tuple(q) for q in k.posts]
        for r in runs:                                              # the runs -> columns and posts
            cols, pil = columns(r.cells, k.spacer)
            posts += pil
            rows.append((r, cols, pil))
        strip = set(_cells_of(k.strip))
        if k.high == 3:                                             # the sunk strip
            under = {q for r, _, _ in rows for q in r.cells} | set(posts)
            for u, v in strip | under:
                w.remove(u, C - 1, v)
                put(u, C - 2, v, 'vault_floor_line' if (u, v) in strip else 'vault_floor')
                put(u, C - 3, v, 'vault_slab')
            for q, f in k.steps:
                put(q[0], C - 1, q[1], 'vault_stairs', facing=f)
        for u, v in posts:
            for y in range(low, corn + 1):
                put(u, y, v, 'vault_trim')
        cps = {} if column else {i: cp for i, cp in enumerate(coppers, 1)}
        columns_ = []
        for r, cols, pil in rows:                                   # chests nearest their copper chest first
            cp = cps.get(r.copper)
            if column:
                cx, cz = column.fed or column.cells[0]
            elif cp is None:
                raise ValueError(f'chest run sorted by copper chest {r.copper}: there are {len(coppers)}')
            else:
                cx, cz = cp.x, cp.z
            order = sorted(cols, key=lambda cl: abs((cl[0][0] + cl[1][0]) / 2 - cx) +
                           abs((cl[0][1] + cl[1][1]) / 2 - cz))
            wall, into = BACK[r.facing], INTO[r.facing]
            lx, lz = LEFT_OF[wall]
            seq = [(cl, y) for cl in order for y in (C, C + 1)] + ([(cl, low) for cl in order] if k.high == 3 else [])
            woods = list(r.woods) + [None] * (len(cols) - len(r.woods))
            wood_of = {tuple(cl): wd for cl, wd in zip(cols, woods)}
            for cl, y in seq:
                wd = wood_of[tuple(cl)]
                rows3 = {low: 1, C: 0, C + 1: 2}                    # 3 high: the third row (later) stripped
                item = None if wd is None else (f'{wd}_log', f'{wd}_planks', f'stripped_{wd}_log')[
                    rows3[y] if k.high == 3 else {C: 0, C + 1: 1}[y]]
                for u, v in cl:
                    w.put(u, y, v, 'chest', facing=r.facing)
                left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
                if y == C:
                    fa, fy = left, band
                elif y == C + 1:
                    fa, fy = right, band
                else:
                    fa, fy = (left[0] + into[0], left[1] + into[1]), low
                w.put(fa[0], fy, fa[1], 'item_frame', wall=wall, item=item)
                columns_.append(dict(cells=tuple(cl), y=y, item=item, wood=wd, kind='run', frame=(fa[0], fy, fa[1])))
        if k.spine:                                                 # the spine, chests both sides
            along, at, lo, hi, high, _ = k.spine
            P = (lambda u, v: (u, v)) if along == 'x' else (lambda u, v: (v, u))
            for y in range(C, band + 1):
                for u in range(lo, hi + 1):
                    x, z = P(u, at)
                    put(x, y, z, 'vault_frame' if y == band else 'vault_wall')
            plus, minus = ('+z', '-z') if along == 'x' else ('+x', '-x')
            for v, face in ((at + 1, plus), (at - 1, minus)):
                ff = BACK[face]
                cols, pil = columns([P(u, v) for u in range(lo, hi + 1)], k.spacer)
                for x, z in pil:
                    for y in range(C, band + 1):
                        put(x, y, z, 'vault_trim')
                lx, lz = LEFT_OF[ff]
                woods = list(k.spine_woods.get(face, [])) + [None] * len(cols)
                for cl, wd in zip(cols, woods):
                    left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
                    for y, fa in ((C, left), (C + 1, right))[:high]:
                        item = None if wd is None else f'{wd}_log' if y == C else f'{wd}_planks'
                        for a, bb in cl:
                            w.put(a, y, bb, 'chest', facing=face)
                        w.put(fa[0], band, fa[1], 'item_frame', wall=ff, item=item)
                        columns_.append(dict(cells=tuple(cl), y=y, item=item, wood=wd, kind='spine',
                                             frame=(fa[0], band, fa[1])))
        first = {}                                                  # each copper chest's first wood: its barrel's
        for r in runs:
            for wd in r.woods:
                if wd:
                    first.setdefault(r.copper, f'{wd}_log')
        golems = []
        for i, cp in cps.items():                                   # copper chest, hopper column, barrel, golem
            w.put(cp.x, C, cp.z, 'copper_chest', facing=cp.facing)
            for y in range(-1, C, -1):
                w.put(cp.x, y, cp.z, 'hopper', facing='-y')
            w.put(cp.x, 0, cp.z, 'barrel')
            w.put(cp.x, 1, cp.z, 'item_frame', wall='-y', **({'item': first[i]} if i in first else {}))
            gx, gz = cp.golem
            w.put(gx, C, gz, 'copper_golem', facing=cp.facing)
            golems.append(dict(copper=(cp.x, C, cp.z), golem=(gx, C, gz), barrel=(cp.x, 0, cp.z)))
        copper = None
        if column:                                                  # the one copper chest, fed from behind
            from .copper_column import fit, golem_bay
            if column.item is None and first:
                column.item = next(iter(first.values()))
            copper = fit(w, column, (low, C))
            cy = copper['cells'][0][1]                              # its double chest is gone
            columns_ = [q for q in columns_ if not (set(q['cells']) == set(column.cells) and q['y'] == cy)]
            golems.append(dict(copper=copper['cells'][0], golem=copper['golem'], barrel=copper['barrel']
                               or copper['chain'][0]))
            copper['bay'] = golem_bay(w, copper['golem'])
        for u, v in k.lanterns:
            put(u, corn, v, 'lantern', hanging=True)
        if k.high == 3:                                             # the ring down to the sunk slab
            for az, ax in ((r0z, r0x), (r1z, r1x)):
                for x in range(r0x, r1x + 1):
                    put(x, C - 3, az, 'vault_wall')
                for z in range(r0z, r1z + 1):
                    put(ax, C - 3, z, 'vault_wall')
        tool = None
        if k.tool:                                                  # the tool chest, its frames over it
            tx, tz, tf, items = k.tool
            w.put(tx, C, tz, 'chest', facing=tf)
            for y, item in zip((band, corn), items):
                w.put(tx, y, tz, 'item_frame', wall=BACK[tf], item=item)
            tool = (tx, C, tz)
        if k.foot_lantern:
            put(foot[0], corn, foot[1], 'lantern', hanging=True)
        return dict(walk=C, low=low, band=band, cornice=corn, foot=foot, door=(dx, C, dz), columns=columns_,
                    golems=golems, copper=copper, tool_chest=tool, vestibule=solid, runs=[r for r, _, _ in rows])
    return stair, room
