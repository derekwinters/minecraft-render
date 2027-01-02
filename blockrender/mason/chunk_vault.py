"""The standard chunk vault: a golem storage vault that fills one chunk,
the same under every plot, its outer rows a hall that joins its
neighbours'. Read by the `chunk vault:`, `vault ground:` and `deposit
feed:` lines of a `vault house:` (vault_house.py).

    chunk vault: corner at -2 -2
    chunk vault: corner at -2 14, hatch spruce trapdoor
    chunk vault: corner at -2 -2, turned swap, copper column D2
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
- one copper chest a vault, in a chest column (`copper column D2`: the
  bay's letter and the column's number along its run, from 1): the
  building picks the column from where its main level puts the deposit
  barrel. A double copper chest takes the column's foot (the bottom row,
  g-7, the strip's walk: the row a golem on the strip reaches like every
  bottom chest), the column's other 2 double chests stay over it; its
  copper golem waits on the strip in front. Its hopper column replaces the
  column of wall directly behind it (the ring, or the core wall behind a
  core-face column), from g-1 down to the chest's row, the last hopper
  feeding sideways into the chest's back; `cell 2` puts it behind the
  column's second cell along the run (the first by default). A line
  (`line`, corners that never climb) joins it at g-1 or g-2 from the
  barrel. A vault with no copper column named gets none;
- copper chests in the old wall slots (`slots`, by the 13-slot numbers),
  kept for the buildings that list them: in a pillar the chest takes its
  foot and its hopper column fills the pillar above, in the core wall it
  stands on the walk; a copper golem waits in front of each;
- a lantern hung in each hall row.

`turned` turns the vault as drawn into one of its 8 turns (`as drawn`,
`mirror x`, `mirror z`, `rot180`, `swap` (x and z swapped: the stair
along the front wall climbing right), `swap mx`, `swap mz`, `swap rot`),
every facing, wall, axis and hinge with it. `hatch` lays a closed
trapdoor over a stair top that comes up outside the house (under a
yard). The places on these lines are the house's own (vault_house.py).
"""
import math
from dataclasses import dataclass, field

from ..world import World, site_ground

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
# USER: one copper chest a vault, in one of the standard chest columns, picked by the building's
# main level (`copper column`); SLOTS is the older wall-slot menu, fitted only where a line lists it.
GOLEM_CHECKS = 10          # RESEARCH: a golem checks about 10 containers a trip, nearest first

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


def _finish(c, extra_walls=(), headroom=HEADROOM, top_y=CEIL[1]):
    """A core's walls, ceiling openings and buttons from its cells: every
    cell beside the landing, passage or treads (inside the vault, not on
    the ring) is core wall, but the door."""
    pub = set(c['landing']) | set(c['passage'])
    stair = {(x, z) for x, z, _, _ in c['treads']}
    core = pub | stair | {c['entry']}
    walls = set(extra_walls)
    for q in pub | stair:
        for v in INTO.values():
            n = _add(q, v)
            if n not in core and not _is_ring(*n) and _in_vault(n):
                walls.add(n)
    walls.discard(c['door'][0])
    c.update(walls=walls, public=pub, stair=stair | {c['entry']})
    c['slab_open'] = [(x, yy, z) for x, z, y, _ in c['treads']
                      for yy in range(y + 1, y + headroom + 1) if CEIL[0] <= yy <= top_y]
    (dx, dz), f = c['door']
    v = INTO[f]
    pubc, room = (dx - v[0], dz - v[1]), (dx + v[0], dz + v[1])
    c['door_landing'] = room
    c['btn_landing'] = ((pubc[0], BAND, pubc[1]), f)
    c['btn_vault'] = ((room[0], BAND, room[1]), DIRN[(-v[0], -v[1])])
    return c


def _straight(foot, d, door, landing=(), arches=(), extra_walls=()):
    """A 1-wide straight stair: 5 treads climbing d from the landing cell
    `foot`, the stair top on the 7th cell."""
    d = INTO[d]
    treads = [(*_add(foot, d, i), B + i - 1, DIRN[d]) for i in range(1, RISE)]
    entry = _add(foot, d, RISE)
    c = dict(landing=list(landing) or [foot], passage=[], treads=treads, entry=entry,
             approach=_add(entry, d), door=door, arches=list(arches))
    return _finish(c, extra_walls)


def _u(foot, d, s, door, arches=()):
    """A turned (U) stair, 2 x 4: 2 treads climbing d, a 2-wide turn
    landing at walk g-3, 2 treads back; the stair top beside the landing."""
    nd = (-d[0], -d[1])
    t = [(*_add(foot, d, 1), B, DIRN[d]), (*_add(foot, d, 2), B + 1, DIRN[d]), (*_add(foot, d, 3), B + 2, None)]
    l2 = _add(foot, s)
    t += [(*_add(l2, d, 3), B + 2, None), (*_add(l2, d, 2), B + 3, DIRN[nd]), (*_add(l2, d, 1), B + 4, DIRN[nd])]
    c = dict(landing=[foot], passage=[], treads=t, entry=l2, approach=_add(l2, nd), door=door,
             arches=list(arches))
    return _finish(c)


def _wall(sx):
    """The core on the front wall: a 2 x 2 landing at x sx-1..sx, z 2..3
    (cells on the ring dropped), the stair at x sx climbing back, the iron
    door in its right wall, an arch into the front hall and, at the
    corner, a second into the left hall."""
    land = [(x, z) for x in (sx - 1, sx) for z in (2, 3) if x >= VAULT[0]]
    ax = min(x for x, _ in land)
    arches = [(ax, 1)] + ([(1, 2)] if ax == VAULT[0] else [])
    walls = [(x, 9) for x in (sx - 1, sx + 1) if x >= VAULT[0]]
    return _straight((sx, 3), '+z', ((sx + 1, 3), '+x'), landing=land, arches=arches, extra_walls=walls)


def _core():
    """The corner core (the standard's)."""
    return _wall(3)


def _run(bay, cells, face):
    v = INTO[face]
    return (bay, list(cells), face, DIRN[(-v[0], -v[1])])


RUN_A = _run('A', [(13, z) for z in range(4, 12)], '-x')
RUN_B = _run('B', [(x, 13) for x in range(11, 3, -1)], '-z')
RUN_E = _run('E', [(2, z) for z in range(4, 12)], '+x')
L_FL, L_FR = [(2, 2), (3, 2), (2, 3)], [(12, 2), (13, 2), (13, 3)]
L_BR, L_BL = [(12, 13), (13, 13), (13, 12)], [(2, 13), (3, 13), (2, 12)]


def _run_c(x0, x1):
    return _run('C', [(x, 2) for x in range(x0, x1 + 1)], '+z')


def _run_d(x, z0=4, z1=8):
    return _run('D', [(x, z) for z in range(z0, z1 + 1)], '+x')


# The standard's core options, each drawn with its stair on the front wall
# at the left end, or deep; the hall ring is the same on all 4 sides, so
# each works in any of the 8 turns. (core, runs, pillars, solid cells)
CORES = {
    'corner': lambda: (_wall(3), [RUN_A, RUN_B, _run_c(7, 11), _run_d(5)],
                       L_FR + L_BR + L_BL + [(5, 2), (6, 2)], []),
    'out 1': lambda: (_wall(2), [RUN_A, RUN_B, _run_c(6, 11), _run_d(4)],
                      L_FR + L_BR + L_BL + [(4, 2), (5, 2)], []),
    'in 2': lambda: (_wall(5), [RUN_A, RUN_B, _run_c(9, 11), _run_d(7), RUN_E],
                     L_FR + L_BR + L_BL + [(7, 2), (8, 2)], [(2, 2), (2, 3)]),
    'in 4': lambda: (_wall(7), [RUN_A, RUN_B, _run_d(9), RUN_E],
                     L_FR + L_BR + L_BL + L_FL + [(4, 2), (9, 2), (10, 2), (11, 2)], []),
    'middle': lambda: (_wall(8), [RUN_A, RUN_B, _run_d(10), RUN_E],
                       L_FR + L_BR + L_BL + L_FL + [(4, 2), (5, 2), (10, 2), (11, 2)], []),
    'deep straight': lambda: (_straight((2, 12), '+x', ((2, 11), '-z'), arches=[(1, 12)]),
                              [RUN_A, _run('C', [(x, 2) for x in range(4, 12)], '+z'),
                               _run('E', [(2, z) for z in range(4, 9)], '+x'),
                               _run('F', [(x, 10) for x in range(3, 8)], '-z'),
                               _run('B', [(x, 13) for x in range(8, 12)], '-z')],
                              L_FL + L_FR + L_BR, []),
    'deep u': lambda: (_u((8, 13), (-1, 0), (0, -1), ((9, 13), '+x'), arches=[(8, 14)]),
                       [RUN_A, _run('C', [(x, 2) for x in range(4, 12)], '+z'), RUN_E,
                        _run('F', [(x, 10) for x in range(4, 9)], '-z')],
                       L_FL + L_FR + L_BR + L_BL, []),
}
RUNS = CORES['corner']()[1]
PILLARS = CORES['corner']()[2]


@dataclass
class Own:
    """A core of the vault's own (a building's own stair taken as the
    core): its straight stair's cells from the landing up, each tread a
    row higher from the walk, and the rest of the vault's layout."""
    stair: tuple = ()            # ((x, z), (x, z)): the first and last tread
    top: int = CEIL[1]           # the highest row opened over the treads
    headroom: int = HEADROOM
    landing: tuple = ()
    door: tuple = ()             # ((x, z), facing into the room)
    arches: tuple = ()
    approach: tuple = None
    solid: tuple = ()
    runs: list = field(default_factory=list)    # (bay, facing, first cell, last cell)
    pillars: tuple = ()
    floor: tuple = None          # (x0, x1, z0, z1): the floor row's yard over the vault


@dataclass
class Copper:
    """A copper chest fitted after the vault is laid (not kept clear of
    the strip's steps): at the foot of a chest column (`column`: bay,
    number from 1, the cell its hoppers come in behind, 1 or 2), in a
    standard slot (`slot`), or at a cell of its own, with its feed line
    (corners) and barrel."""
    name: str = ''
    column: tuple = None
    slot: int = 0
    at: tuple = None
    face: str = ''
    golem: tuple = None
    line: tuple = ()
    barrel: tuple = None


def _own_core(o):
    (x0, z0), (x1, z1) = o.stair
    d = ((x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0))
    if (d[0] == 0) == (d[1] == 0):
        raise ValueError('a stair of its own runs straight along x or z')
    n = max(abs(x1 - x0), abs(z1 - z0)) + 1
    treads = [(*_add((x0, z0), d, i), B + i, DIRN[d]) for i in range(n)]
    c = dict(landing=list(o.landing), passage=[], treads=treads, entry=treads[-1][:2],
             approach=o.approach or _add(treads[-1][:2], d), door=o.door, arches=list(o.arches))
    c = _finish(c, headroom=o.headroom, top_y=o.top)
    c['stair'] = {(x, z) for x, z, _, _ in treads}
    runs = []
    for bay, face, a, b in o.runs:
        e = ((b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1]))
        k = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        runs.append(_run(bay, [_add(a, e, i) for i in range(k + 1)], face))
    return c, runs, list(o.pillars), list(o.solid)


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


def vault(slots=(), core='corner', golems=None, coppers=(), own=None, holding=(), overflow=()):
    """One standard vault as drawn, in its chunk's own places, y from g ->
    (World, info). `core` names one of CORES (or `own`, an Own); `slots`
    the standard slots fitted with copper chests; `golems` the slots that
    get a golem (all when None); `coppers` Coppers fitted afterwards (a
    Copper with a `column` at the foot of that chest column)."""
    if own is not None:
        c, runs, pillar0, solid = _own_core(own)
    else:
        c, runs, pillar0, solid = CORES[core]()
    floor_box = own.floor if own is not None else None
    w = World()
    info = dict(core=c, treads=[], double=0, columns=[], pillars=list(pillar0), coppers={})
    public, stair = c['public'], c['stair']
    corew = set(c['walls']) | set(solid)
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
            inside = (floor_box[0] <= x <= floor_box[1] and floor_box[2] <= z <= floor_box[3]
                      if floor_box else _is_usable(x, z))
            if inside:
                w.put(x, CEIL[1], z, BLDG_FLOOR_BLOCK)
            else:                                       # the lane over the vault: the site's ground
                with site_ground():
                    w.put(x, CEIL[1], z, LANE_TOP)
    for x, z in corew:
        for y in range(B, CEIL[0] + 1):
            w.put(x, y, z, PAL['wall_base'] if y == B else PAL['wall'])
    for rx, rz in c['arches']:
        w.clear(rx, B, rz, rx, B + ARCH_H - 1, rz)
        w.put(rx, HALL_FLOOR_Y, rz, HALL_FLOOR)
    for x, z, y, f in c['treads']:
        for yy in range(B, y):
            w.put(x, yy, z, PAL['wall'])
        w.put(x, y, z, PAL['frame'] if f is None else STAIRS, **({} if f is None else {'facing': f}))
        info['treads'].append((x, y, z))
    ex, ez = c['entry']
    if max(y for _, _, y, _ in c['treads']) < CEIL[0]:
        for yy in range(B, CEIL[0] + 1):
            w.put(ex, yy, ez, PAL['wall'])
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
    for bay, cells, face, wall in runs:
        cols, pil = _columns(cells)
        info['pillars'] += pil
        rows |= set(cells)
        plan.append((bay, cols, face, wall))
    pillars = set(info['pillars'])
    strip = set()
    for bay, cells, face, wall in runs:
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
    info.update(strip=strip | {s for s, _ in steps}, pillar_set=pillars, main=main - {s for s, _ in steps},
                steps=steps, rows=rows)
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
        kind, at, face, golem = SLOTS[n]
        _fit(w, info, n, at, face, golem, golems is None or n in golems)
    for cp in coppers:
        if cp.column:
            _fit_column(w, info, cp)
            continue
        if cp.slot:
            _, at, face, golem = SLOTS[cp.slot]
        else:
            at, face, golem = cp.at, cp.face, cp.golem
        _fit(w, info, cp.name or cp.slot, at, face, golem, True, line=expand(cp.line) if cp.line else None,
             barrel=cp.barrel)
    for x, z in HALL_LAMPS:
        w.put(x, CORNICE, z, 'lantern', hanging=True)
    info['golems_needed'] = math.ceil(info['double'] / 9)
    for s in info['coppers'].values():
        if s.get('column'):
            s['sorts'] = golem_bay(info, s)
            info['holding'] = _holding(info, s, tuple(holding), tuple(overflow))
    if holding and 'holding' not in info:
        raise ValueError('a vault names its bay\'s goods only with a copper column')
    return w, info


def _fit_column(w, info, cp):
    """A copper chest at the foot of a chest column: a double copper chest
    in the column's bottom row, the 2 double chests over it kept; its
    hopper column in the wall cell behind (ring or core wall) from the top
    of its line (g-1 when none) down to the chest's row, the last hopper
    feeding sideways into the chest's back; its golem on the strip in
    front of the fed cell."""
    bay, k, cell = cp.column
    cols = [c for c in info['columns'] if c['bay'] == bay]
    if not cols:
        raise ValueError(f"copper column {bay}{k}: the vault has no bay {bay} (it has "
                         f"{', '.join(sorted({c['bay'] for c in info['columns']}))})")
    if not 1 <= k <= len(cols):
        raise ValueError(f'copper column {bay}{k}: bay {bay} has columns 1 to {len(cols)}')
    col = cols[k - 1]
    face, cells = col['face'], col['cells']
    v = INTO[face]
    at = cells[cell - 1]
    back = (at[0] - v[0], at[1] - v[1])
    for x, z in cells:
        w.put(x, LOW, z, 'copper_chest', facing=face)
        f = (x + v[0], LOW, z + v[1])
        if f in w.blocks and w.blocks[f].name == 'item_frame':
            w.remove(*f)
    info['double'] -= 1
    col['copper'] = True
    line = expand(cp.line) if cp.line else [(back[0], CEIL[1], back[1])]
    top = line[-1]
    if (top[0], top[2]) != back or top[1] not in CEIL:
        raise ValueError(f'copper column {bay}{k}: its line ends at {" ".join(map(str, top))}, not on the top of '
                         f'the wall behind it at {back[0]} {CEIL[0]} {back[1]} (or {CEIL[1]})')
    col3 = [(back[0], y, back[1]) for y in range(CEIL[1], LOW - 1, -1)]
    chain = list(line[:-1]) + [p for p in col3 if p[1] <= top[1]]
    for i, p in enumerate(chain):
        if i + 1 < len(chain):
            n = chain[i + 1]
            f = DIR3.get((n[0] - p[0], n[1] - p[1], n[2] - p[2]), '-y')
        else:
            f = face
        w.put(*p, 'hopper', facing=f)
    golem = (at[0] + v[0], at[1] + v[1])
    w.put(golem[0], LOW, golem[1], 'copper_golem', facing=DIRN[(-v[0], -v[1])])
    if cp.barrel:
        w.put(*cp.barrel, 'barrel')
    name = cp.name or f'{bay}{k}'
    info['coppers'][name] = dict(at=at, y=LOW, face=face, golem=golem, golem_y=LOW, col=chain, chain=chain,
                                 barrel=cp.barrel, column=(bay, k), cells=list(cells), back=back, last=face)


DIR3 = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z', (0, -1, 0): '-y'}


def _chest_order(info, s):
    """Every double chest of the vault by the golem's walking distance from
    its copper chest -> [(distance, bay, column number, row, in the bay)]:
    the distance on the vault walk from the golem's cell to the column's
    front (to the room floor beside it for a top row it reaches from
    there). Only the lower two rows can be in the golem bay (USER: a vault
    starts 2 high, built first; the third row is a later expansion, and
    over the strip a golem could not reach it anyway, RESEARCH: a golem
    uses a chest at most 1 block above its own)."""
    walk = info['main'] | info['strip']
    high = info['main'] | {q for q, _ in info['steps']}
    dist, todo = {s['golem']: 0}, [s['golem']]
    for q in todo:
        for v in INTO.values():
            m = _add(q, v)
            if m in walk and m not in dist:
                dist[m] = dist[q] + 1
                todo.append(m)
    num, got = {}, []
    for c in info['columns']:
        num[c['bay']] = num.get(c['bay'], 0) + 1
        v = INTO[c['face']]
        d = min((dist.get(_add(q, v), 999) for q in c['cells']), default=999)
        beside = [_add(q, e) for q in c['cells'] for e in INTO.values() if _add(q, e) in high]
        dtop = min((dist.get(q, 999) for q in beside), default=None)
        for y in ((B, B + 1) if c.get('copper') else (LOW, B, B + 1)):
            top = y == B + 1
            got.append((max(d, dtop) if top and dtop is not None else d, c['bay'], num[c['bay']], y,
                        not top))
    return sorted(got)


def golem_bay(info, s, n=GOLEM_CHECKS):
    """The golem bay of a copper chest: the `n` lower-row double chests
    nearest its golem, the ones it tries first (see _chest_order), nearest first ->
    [(bay, column number, chests)], each column once, in the order the
    golem first reaches it. The same rule as copper_column.golem_bay,
    which finds the bay in a built World for the other vaults (storage
    cellar, golem vault, chest spine)."""
    count = {}
    for _, bay, k, _, _ in [c for c in _chest_order(info, s) if c[4]][:n]:
        count[(bay, k)] = count.get((bay, k), 0) + 1
    return [(bay, k, c) for (bay, k), c in count.items()]


def _holding(info, s, bay, overflow, n=GOLEM_CHECKS):
    """What each double chest holds -> [dict(bay, k, y, good, golem)]: the
    golem bay (the `n` lower-row chests nearest the copper chest, the ones
    its golem tries first) the building's main goods `bay`, in order, one
    each; then the overflow, the further lower-row chests nearest first and
    the third row (a later expansion) last, the `overflow` goods in order,
    then 'further chest' or 'third row, later expansion'. The golem still
    sorts into further chests after 10 misses, only more slowly (USER)."""
    order = _chest_order(info, s)
    near = [c for c in order if c[4]][:n]
    rest = [c for c in order if c[4] and c not in near] + [c for c in order if not c[4]]
    if bay and len(bay) != len(near):
        raise ValueError(f'the golem bay is {len(near)} double chests: name {len(near)} main goods, one a chest '
                         f'(not {len(bay)})')
    if len(overflow) > len(rest):
        raise ValueError(f'{len(overflow)} overflow goods for {len(rest)} overflow chests')
    out = [dict(bay=b, k=k, y=y, good=bay[i] if bay else f'main goods {i + 1}', golem=True)
           for i, (_, b, k, y, _) in enumerate(near)]
    out += [dict(bay=b, k=k, y=y, good=overflow[i] if i < len(overflow) else
                 ('further chest' if low else 'third row, later expansion'), golem=False)
            for i, (_, b, k, y, low) in enumerate(rest)]
    return out


def _fit(w, info, name, at, face, golem, golem_on, line=None, barrel=None):
    """A copper chest in a wall slot: in a pillar it takes the pillar's
    foot and its hoppers fill the pillar above, in a core wall it stands
    on the walk; `line` (cells) feeds the top of its column."""
    x, z = at
    if at in info['pillar_set']:
        cy = LOW
        for y in range(LOW, CORNICE + 1):
            w.remove(x, y, z)
    else:
        cy = B
    w.put(x, cy, z, 'copper_chest', facing=face)
    line = list(line or [(x, CEIL[1], z)])
    col = _chain(w, line + [(x, y, z) for y in range(line[-1][1] - 1, cy, -1)])
    gx, gz = golem
    gy = LOW if golem in info['strip'] else B
    if golem_on:
        w.put(gx, gy, gz, 'copper_golem', facing=DIRN.get((x - gx, z - gz), '+z'))
    if barrel:
        w.put(*barrel, 'barrel')
    info['coppers'][name] = dict(at=at, y=cy, face=face, golem=golem, golem_y=gy, col=col, barrel=barrel)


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


def placed(turn, corner, slots=(), **more):
    """One vault turned and set with its chunk's corner at `corner` (x, z
    in the house's frame) -> (World in the house's frame, y from g, its
    cells: coppers {n: chest, face, golem, column}, columns, slab_open,
    treads, entry, door, chunk (x0, x1, z0, z1)). `more`: vault()'s core,
    golems, coppers and own."""
    w0, info = vault(slots, **more)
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
                         slot=t2(s['at']), barrel=s['barrel'] and t3(s['barrel']),
                         last=tdir(turn, s.get('last', '-y')), bay_column=s.get('column'),
                         cells=[t2(q) for q in s.get('cells', ())], sorts=s.get('sorts', []))
                 for n, s in info['coppers'].items()},
        columns=[dict(bay=c['bay'], cells=[t2(q) for q in c['cells']], face=tdir(turn, c['face']),
                      copper=c.get('copper', False))
                 for c in info['columns']],
        slab_open=[t3(p) for p in core['slab_open']], treads=[t3(p) for p in info['treads']],
        entry=t2(core['entry']), door=t2(core['door'][0]), approach=t2(core['approach']), double=info['double'])
    cols, num = {}, {}
    for c in info['columns']:
        num[c['bay']] = num.get(c['bay'], 0) + 1
        cols[(c['bay'], num[c['bay']])] = [t2(q) for q in c['cells']]
    m['holding'] = [dict(h, cells=cols[(h['bay'], h['k'])]) for h in info.get('holding', [])]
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


def lay(w, cells, column, last='-y'):
    """Hoppers along `cells` then down `column`, each pointing at the next;
    the last points into the copper chest (`last`: down, or sideways into
    a column's copper chest from the wall behind it)."""
    chain = list(cells) + [c for c in column if c not in cells]
    for i, p in enumerate(chain):
        if i + 1 < len(chain):
            n = chain[i + 1]
            d = (n[0] - p[0], n[1] - p[1], n[2] - p[2])
            f = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z'}.get(d, '-y')
        else:
            f = last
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
