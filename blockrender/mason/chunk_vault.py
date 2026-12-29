"""The standard chunk vault: a golem storage vault that fills one chunk,
the same under every plot, its outer rows a hall that joins its
neighbours'. Read by the `chunk vault:`, `vault ground:` and `deposit
feed:` lines of a `vault house:` (vault_house.py).

    chunk vault: corner at -2 -2
    chunk vault: corner at -2 14, hatch spruce trapdoor
    chunk vault: corner at -2 -2, turned swap, slots 1 3 5 13

One chunk, 16 x 16, its places counted from the chunk's own corner
(x 0..15 left to right, z 0..15 front to back) and its levels from the
ground walk g (the house's walking level, row 0):

- the hall: each chunk's outer row (x or z 0 and 15), its walk at g-6 on
  stone bricks, 4 clear rows, natural stone under it; two neighbours'
  hall rows make one 2-wide hall on the chunk line;
- the ring: a 1-thick wall of deepslate bricks (a course of deepslate
  tiles at the walk) on x and z 1 and 14, from g-9 to g-2;
- the vault inside it, x and z 2..13: a 2-thick floor (stone bricks under
  polished deepslate), a 2-thick ceiling (stone bricks at g-2; the g-1 row
  is the ground's, `vault ground:`);
- the corner core: a 2 x 2 landing at the front-left corner, two open
  arches 2 high from it into the front and left halls, a straight stair of
  5 polished diorite treads climbing back along x 3 to the stair top at
  (3, 9), solid under every tread, the ceiling open over it; one iron door
  in the landing's right wall with a polished blackstone button either
  side (golems press only copper buttons);
- the chest runs (the golem house's one-room rules): double chests 3 high
  in columns along the right wall (bay A), the back wall (B), the front
  wall from x 7 (C) and the core's face at x 5 (D), a spacer pillar of
  deepslate tiles between two columns, L-pillars in the corners, a sunk
  strip of polished diorite in front of every run with a step up out of
  it at each end, a frame band of polished diorite at g-4 and a cornice
  of deepslate tiles at g-3; 30 double chests, an item frame on each;
- copper chests in wall slots (`slots`, by the standard's numbers; 1, 3,
  5 and 13 the default, the one set whose nearest 10 chests cover all 30):
  in a pillar the chest takes its foot and its hopper column fills the
  pillar above, in the core wall it stands on the walk; a copper golem
  waits in front of each; a lantern hung in each hall row.

`turned` turns the vault as drawn into one of its 8 turns (`as drawn`,
`mirror x`, `mirror z`, `rot180`, `swap` (x and z swapped: the stair
along the front wall climbing right), `swap mx`, `swap mz`, `swap rot`),
every facing, wall, axis and hinge with it. `hatch` lays a closed
trapdoor over a stair top that comes up outside the house (under a
yard). The places on these lines are the house's own (vault_house.py).
"""
import math

from ..world import World

CHUNK = 16
N = CHUNK - 1
USABLE = (2, 13)
B = -6                   # the vault's walk g-6
LOW = B - 1              # the bottom chest row and the sunk strip's walk
BAND = B + 2             # the frame band
CORNICE = B + 3          # the cornice; lanterns hang here
CEIL = (-2, -1)          # the ceiling slab; g-1 is the floor row over it
FLOOR = (-8, -7)
FLOOR_LOW = (-9, -8)     # stepped down under chests, pillars and strips
RING_Y = (-9, -2)
HALL_ROWS = (0, 15)
HALL_FLOOR_Y = -7
HALL_LAMPS = [(0, 4), (15, 10), (10, 0), (4, 15)]
RING = (1, 14)
VAULT = (2, 13)
ARCH_H = 2
RISE = 6
HEADROOM = 2
PAL = dict(wall='deepslate_bricks', wall_base='deepslate_tiles', frame='polished_diorite',
           trim='deepslate_tiles', floor='polished_deepslate', floor_line='polished_diorite',
           slab='stone_bricks')
STAIRS = 'polished_diorite_stairs'
HALL_FLOOR = PAL['slab']
NATURAL = 'stone'
LANE_TOP = 'gravel'
BLDG_FLOOR_BLOCK = 'spruce_planks'
BUTTON = 'polished_blackstone_button'
SLOTS = {                # n: (kind, cell, facing into the room, golem cell)
    1: ('spacer', (13, 6), '-x', (12, 6)), 2: ('spacer', (13, 9), '-x', (12, 9)),
    3: ('spacer', (9, 13), '-z', (9, 12)), 4: ('spacer', (6, 13), '-z', (6, 12)),
    5: ('spacer', (9, 2), '+z', (9, 3)), 6: ('spacer', (5, 6), '+x', (6, 6)),
    7: ('corner', (13, 3), '-x', (12, 3)), 8: ('corner', (12, 2), '+z', (12, 3)),
    9: ('corner', (13, 12), '-x', (12, 12)), 10: ('corner', (12, 13), '-z', (12, 12)),
    11: ('corner', (3, 13), '-z', (3, 12)), 12: ('corner', (6, 2), '+z', (6, 3)),
    13: ('core', (4, 9), '+x', (5, 9)),
}
RECOMMENDED = (1, 3, 5, 13)

INTO = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
DIRN = {v: k for k, v in INTO.items()}
LEFT_OF = {'+z': (-1, 0), '-z': (1, 0), '+x': (0, 1), '-x': (0, -1)}
TURNS = {                # (swap x and z, mirror x, mirror z), in that order
    'as drawn': (False, False, False), 'mirror x': (False, True, False), 'mirror z': (False, False, True),
    'rot180': (False, True, True), 'swap': (True, False, False), 'swap mx': (True, True, False),
    'swap mz': (True, False, True), 'swap rot': (True, True, True),
}


def _add(a, b, k=1):
    return (a[0] + k * b[0], a[1] + k * b[1])


def _is_ring(x, z):
    return RING[0] <= x <= RING[1] and RING[0] <= z <= RING[1] and (x in RING or z in RING)


def _is_hall(x, z):
    return x in HALL_ROWS or z in HALL_ROWS


def _is_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def _in_vault(q):
    return VAULT[0] <= q[0] <= VAULT[1] and VAULT[0] <= q[1] <= VAULT[1]


def _core():
    """The corner core: its landing, arches, treads, walls, door and the
    ceiling cells opened over the stair."""
    sx = 3
    land = [(x, z) for x in (sx - 1, sx) for z in (2, 3) if x >= VAULT[0]]
    ax = min(x for x, _ in land)
    arches = [(ax, 1)] + ([(1, 2)] if ax == VAULT[0] else [])
    extra = [(x, 9) for x in (sx - 1, sx + 1) if x >= VAULT[0]]
    foot, d = (sx, 3), INTO['+z']
    treads = [(*_add(foot, d, i), B + i - 1, DIRN[d]) for i in range(1, RISE)]
    entry = _add(foot, d, RISE)
    c = dict(landing=land, passage=[], treads=treads, entry=entry, approach=_add(entry, d),
             door=((sx + 1, 3), '+x'), arches=arches)
    pub = set(c['landing'])
    stair = {(x, z) for x, z, _, _ in c['treads']}
    core = pub | stair | {c['entry']}
    walls = set(extra)
    for q in pub | stair:
        for v in INTO.values():
            n = _add(q, v)
            if n not in core and not _is_ring(*n) and _in_vault(n):
                walls.add(n)
    walls.discard(c['door'][0])
    c.update(walls=walls, public=pub, stair=stair | {c['entry']})
    c['slab_open'] = [(x, yy, z) for x, z, y, _ in c['treads']
                      for yy in range(y + 1, y + HEADROOM + 1) if CEIL[0] <= yy <= CEIL[1]]
    (dx, dz), f = c['door']
    v = INTO[f]
    pubc, room = (dx - v[0], dz - v[1]), (dx + v[0], dz + v[1])
    c['door_landing'] = room
    c['btn_landing'] = ((pubc[0], BAND, pubc[1]), f)
    c['btn_vault'] = ((room[0], BAND, room[1]), DIRN[(-v[0], -v[1])])
    return c


def _run(bay, cells, face):
    v = INTO[face]
    return (bay, list(cells), face, DIRN[(-v[0], -v[1])])


RUNS = [_run('A', [(13, z) for z in range(4, 12)], '-x'), _run('B', [(x, 13) for x in range(11, 3, -1)], '-z'),
        _run('C', [(x, 2) for x in range(7, 12)], '+z'), _run('D', [(5, z) for z in range(4, 9)], '+x')]
PILLARS = [(12, 2), (13, 2), (13, 3), (12, 13), (13, 13), (13, 12), (2, 13), (3, 13), (2, 12), (5, 2), (6, 2)]


def _columns(cells):
    """A straight run of cells -> its double-chest columns (2 cells each, a
    spacer between two) and its pillars (the spacers, the cells left over
    at the ends: half at each end, the odd one at the far end)."""
    n = len(cells)
    k = (n + 1) // 3
    used = 3 * k - 1
    lead = (n - used) // 2
    cols, pillars = [], []
    for i in range(k):
        j = lead + i * 3
        cols.append(list(cells[j:j + 2]))
        if i < k - 1:
            pillars.append(cells[j + 2])
    return cols, pillars + list(cells[:lead]) + list(cells[lead + used:])


def _chain(w, cells):
    """Hoppers along `cells`, each pointing at the next; the last down."""
    for i, p in enumerate(cells):
        nxt = cells[i + 1] if i + 1 < len(cells) else (p[0], p[1] - 1, p[2])
        d = (nxt[0] - p[0], nxt[1] - p[1], nxt[2] - p[2])
        f = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z'}.get(d, '-y')
        w.put(*p, 'hopper', facing=f)
    return list(cells)


def vault(slots=RECOMMENDED):
    """One standard vault as drawn, in its chunk's own places, y from g ->
    (World, info)."""
    c = _core()
    w = World()
    info = dict(core=c, treads=[], double=0, columns=[], pillars=list(PILLARS), coppers={})
    public, stair = c['public'], c['stair']
    corew = set(c['walls'])
    for x in range(CHUNK):
        for z in range(CHUNK):
            if _is_hall(x, z):
                w.put(x, HALL_FLOOR_Y, z, HALL_FLOOR)
                w.fill(x, FLOOR_LOW[0], z, x, FLOOR_LOW[1], z, NATURAL)
            elif _is_ring(x, z):
                for y in range(RING_Y[0], RING_Y[1] + 1):
                    w.put(x, y, z, PAL['wall_base'] if y == B else PAL['wall'])
            else:
                w.put(x, FLOOR[0], z, PAL['slab'])
                w.put(x, FLOOR[1], z, HALL_FLOOR if (x, z) in public else PAL['floor'])
            if not _is_ring(x, z):
                w.put(x, CEIL[0], z, PAL['slab'])
            w.put(x, CEIL[1], z, BLDG_FLOOR_BLOCK if _is_usable(x, z) else LANE_TOP)
    for x, z in corew:
        for y in range(B, CEIL[0] + 1):
            w.put(x, y, z, PAL['wall_base'] if y == B else PAL['wall'])
    for rx, rz in c['arches']:
        w.clear(rx, B, rz, rx, B + ARCH_H - 1, rz)
        w.put(rx, HALL_FLOOR_Y, rz, HALL_FLOOR)
    for x, z, y, f in c['treads']:
        for yy in range(B, y):
            w.put(x, yy, z, PAL['wall'])
        w.put(x, y, z, STAIRS, facing=f)
        info['treads'].append((x, y, z))
    for p in c['slab_open']:
        w.remove(*p)
    room = ({(x, z) for x in range(VAULT[0], VAULT[1] + 1) for z in range(VAULT[0], VAULT[1] + 1)}
            - corew - public - stair - {c['door'][0]})
    info['room'] = room
    walls = {(x, z) for x in range(1, 15) for z in range(1, 15) if _is_ring(x, z)} | corew | {c['entry']}
    for x, z in walls:
        if any(_add((x, z), v) in room for v in INTO.values()):
            w.put(x, BAND, z, PAL['frame'])
            w.put(x, CORNICE, z, PAL['trim'])
    (dx, dz), df = c['door']
    w.remove(dx, B, dz)
    w.remove(dx, B + 1, dz)
    w.door(dx, B, dz, 'iron_door', facing=df, hinge='left')
    w.put(*c['btn_landing'][0], BUTTON, facing=c['btn_landing'][1])
    w.put(*c['btn_vault'][0], BUTTON, facing=c['btn_vault'][1])
    rows, plan = set(), []
    for bay, cells, face, wall in RUNS:
        cols, pil = _columns(cells)
        info['pillars'] += pil
        rows |= set(cells)
        plan.append((bay, cols, face, wall))
    pillars = set(info['pillars'])
    strip = set()
    for bay, cells, face, wall in RUNS:
        strip |= {_add(q, INTO[face]) for q in cells}
    strip &= room
    strip -= rows | pillars
    edge = rows | pillars | walls

    def is_corner(q):
        nb = [v for v in INTO.values() if _add(q, v) in strip]
        perp = any(a[0] * b[0] + a[1] * b[1] == 0 for a in nb for b in nb)
        return perp and any(_add(q, v) in edge for v in INTO.values())
    strip |= {q for q in room - strip - rows - pillars if is_corner(q)}
    use = list(slots)
    reserved = {c['door_landing']} | {SLOTS[n][3] for n in use}
    main = room - strip - rows - pillars
    steps = []
    for q in sorted(strip):
        nb = [v for v in INTO.values() if _add(q, v) in strip]
        if len(nb) != 1:
            continue
        d = (-nb[0][0], -nb[0][1])
        s = _add(q, d)
        if s not in main or s in reserved:
            continue
        ups = [d] + [e for e in INTO.values() if e != d and e != (-d[0], -d[1])]
        up = next((e for e in ups if _add(s, e) in main - reserved), None)
        if up:
            steps.append((s, DIRN[up]))
    info.update(strip=strip | {s for s, _ in steps}, pillar_set=pillars)
    for x, z in info['strip'] | rows | pillars:
        w.remove(x, FLOOR[1], z)
        w.put(x, FLOOR_LOW[1], z, PAL['floor_line'] if (x, z) in info['strip'] else PAL['floor'])
        w.put(x, FLOOR_LOW[0], z, PAL['slab'])
    for (x, z), f in steps:
        w.put(x, LOW, z, STAIRS, facing=f)
    for x, z in pillars:
        for y in range(LOW, CORNICE + 1):
            w.put(x, y, z, PAL['trim'])
    for bay, cols, face, wall in plan:
        ix, iz = INTO[face]
        lx, lz = LEFT_OF[wall]
        for cl in cols:
            left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
            for y in (LOW, B, B + 1):
                for x, z in cl:
                    w.put(x, y, z, 'chest', facing=face)
                if y == B:
                    fa, fy, ff = left, BAND, wall
                elif y == B + 1:
                    fa, fy, ff = right, BAND, wall
                else:
                    fa, fy, ff = (left[0] + ix, left[1] + iz), LOW, face
                w.put(fa[0], fy, fa[1], 'item_frame', open=True, facing=ff)
                info['double'] += 1
            info['columns'].append(dict(bay=bay, cells=cl, face=face))
    for n in use:
        _, kind, at, face, golem = (n,) + SLOTS[n]
        x, z = at
        if at in pillars:
            cy = LOW
            for y in range(LOW, CORNICE + 1):
                w.remove(x, y, z)
        else:
            cy = B
        w.put(x, cy, z, 'copper_chest', facing=face)
        col = _chain(w, [(x, CEIL[1], z)] + [(x, y, z) for y in range(CEIL[1] - 1, cy, -1)])
        gx, gz = golem
        gy = LOW if golem in info['strip'] else B
        w.put(gx, gy, gz, 'copper_golem', facing=DIRN.get((x - gx, z - gz), '+z'))
        info['coppers'][n] = dict(at=at, y=cy, face=face, golem=golem, golem_y=gy, col=col)
    for x, z in HALL_LAMPS:
        w.put(x, CORNICE, z, 'lantern', hanging=True)
    info['golems_needed'] = math.ceil(info['double'] / 9)
    return w, info


# ---------------------------------------------------------------- the turns
_D = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
_ND = {v: k for k, v in _D.items()}


def tx(turn, x, z):
    sw, mx, mz = TURNS[turn]
    if sw:
        x, z = z, x
    if mx:
        x = N - x
    if mz:
        z = N - z
    return x, z


def tdir(turn, d):
    if d not in _D:
        return d
    sw, mx, mz = TURNS[turn]
    a, b = _D[d]
    if sw:
        a, b = b, a
    if mx:
        a = -a
    if mz:
        b = -b
    return _ND[(a, b)]


def _props(turn, props):
    p = dict(props)
    for k in ('facing', 'wall'):
        if k in p:
            p[k] = tdir(turn, p[k])
    if p.get('axis') in ('x', 'z') and TURNS[turn][0]:
        p['axis'] = 'z' if p['axis'] == 'x' else 'x'
    if 'hinge' in p and sum(TURNS[turn]) % 2 == 1:
        p['hinge'] = 'right' if p['hinge'] == 'left' else 'left'
    return p


def placed(turn, corner, slots=RECOMMENDED):
    """One vault turned and set with its chunk's corner at `corner` (x, z
    in the house's frame) -> (World in the house's frame, y from g, its
    cells: coppers {n: chest, face, golem, column}, columns, slab_open,
    treads, entry, door, chunk (x0, x1, z0, z1))."""
    w0, info = vault(slots)
    ox, oz = corner
    w = World()
    for (x, y, z), b in w0.blocks.items():
        a, c = tx(turn, x, z)
        w.put(a + ox, y, c + oz, b.name, **_props(turn, b.props))
    t2 = lambda q: (tx(turn, *q)[0] + ox, tx(turn, *q)[1] + oz)                          # noqa: E731
    t3 = lambda p: (tx(turn, p[0], p[2])[0] + ox, p[1], tx(turn, p[0], p[2])[1] + oz)    # noqa: E731
    core = info['core']
    m = dict(
        corner=corner, turn=turn, chunk=(ox, ox + N, oz, oz + N),
        coppers={n: dict(chest=t3((s['at'][0], s['y'], s['at'][1])), face=tdir(turn, s['face']),
                         golem=t2(s['golem']), golem_y=s['golem_y'], column=[t3(p) for p in s['col']],
                         slot=t2(s['at']))
                 for n, s in info['coppers'].items()},
        columns=[dict(bay=c['bay'], cells=[t2(q) for q in c['cells']], face=tdir(turn, c['face']))
                 for c in info['columns']],
        slab_open=[t3(p) for p in core['slab_open']], treads=[t3(p) for p in info['treads']],
        entry=t2(core['entry']), door=t2(core['door'][0]), double=info['double'])
    return w, m


def ordered_columns(m):
    """The vault's columns round the room from the iron door: the front
    wall (C), the right wall (A), the back wall (B), the core's face (D)."""
    order = {'C': 0, 'A': 1, 'B': 2, 'D': 3}
    return sorted(m['columns'], key=lambda c: order.get(c['bay'], 9))


# ---------------------------------------------------------------- the feeds
def expand(waypoints):
    """A hopper line from its corners (x, y, z), joined by straight runs
    that never climb."""
    cells = [tuple(waypoints[0])]
    for a, b in zip(waypoints, waypoints[1:]):
        d = tuple((j > i) - (j < i) for i, j in zip(a, b))
        if sum(abs(v) for v in d) != 1 or d[1] > 0:
            raise ValueError(f'the line from {" ".join(map(str, a))} to {" ".join(map(str, b))} is not '
                             'a straight run that never climbs')
        p = tuple(a)
        while p != tuple(b):
            p = tuple(i + j for i, j in zip(p, d))
            cells.append(p)
    return cells


def lay(w, cells, column):
    """Hoppers along `cells` then down `column`, each pointing at the next;
    the last points down into the copper chest."""
    chain = list(cells) + [c for c in column if c not in cells]
    for i, p in enumerate(chain):
        if i + 1 < len(chain):
            n = chain[i + 1]
            d = (n[0] - p[0], n[1] - p[1], n[2] - p[2])
            f = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z'}.get(d, '-y')
        else:
            f = '-y'
        w.put(*p, 'hopper', facing=f)
    return chain


_SEE_THROUGH = ('hopper', 'lantern', 'item_frame', 'copper_golem', 'barrel', 'chest', 'copper_chest')


def hidden(w, p, roofed=()):
    """Is a hopper at p hidden from every room, hall and the ground? At g-1
    a solid block (or a barrel) over it; at g-2 a solid block under it and
    the g-1 row over it (or a cell in `roofed`, covered by something
    outside the file, such as a curtain's foundation)."""
    x, y, z = p

    def solid(q):
        b = w.blocks.get(q)
        return b is not None and b.name not in _SEE_THROUGH and not b.name.endswith(
            ('_door', '_trapdoor', '_button', '_wall'))
    if y == -1:
        b = w.blocks.get((x, 0, z))
        return b is not None and (solid((x, 0, z)) or b.name == 'barrel')
    return solid((x, -3, z)) and (w.blocks.get((x, -1, z)) is not None or (x, z) in roofed)
