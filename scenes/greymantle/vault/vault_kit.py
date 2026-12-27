"""Greymantle standard chunk vault: the builder, every design constant and the rule checks.

The style's plot is one chunk (16 x 16); a city built in greymantle digs each chunk out
before its building goes up. Each
chunk gets the same vault: its outermost row on all 4 sides is hall, so 2 neighbours' edge
rows join into one 2-wide hall on every chunk line (under the lanes); a 1-thick vault ring
seals a 12 x 12 vault under the usable 12 x 12, built on the golem house "Model one room"
chest rules (3 high, spacers, sunken strips, L-pillars, frame band). A parametric service
core holds the stair, the landing with open arches into the halls and the one iron door.
Copper chests sit in wall slots with their hoppers flush in the wall; a deposit barrel can
stand anywhere on the building floor (hidden feed where possible, otherwise a hopper line
seen in the vault ceiling). The rules are written up in README.md.

Frame: plot-local x 0..15 west -> east (the ward's design frame, as every greymantle kit),
z 0..15 from the front (north, z 0) to the back, y relative to the ground walking level g
(g = 0; every level here is relative to g, so the kit is city-neutral. Järngård sets
g = world Y 93, see scenes/jarngard/README.md). Inclusive ranges. "Walk g-6" = floor block
at g-7. Renders mirror x
for the view only (castlekit/handed.py), so they read as the world.

Sources: USER = stated or approved by the user; MODEL = golem house "Model one room"
(GOLEM_VARIANTS.md, golem_house.u1_room); RESEARCH = copper golem behaviour (minecraft.wiki
"Copper Golem", read Dec 2026); CODE = read from another kit (cottage kit); ESTIMATE =
chosen here.
"""
import math
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
GM = os.path.join(REPO, 'scenes', 'greymantle')
FR = os.path.join(GM, 'farmhouse_ranch')
for _p in (FR, GM, REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from blockrender import World                                    # noqa: E402
from blockrender.palette import stairs_for                       # noqa: E402
from golem_house import u1_columns, BUTTON                       # noqa: E402
from vault_palettes import OPTIONS as VAULT_PALETTES             # noqa: E402

# ---------------------------------------------------------------- plot and levels
G_WORLD_Y = 93           # USER (Järngård): g = world Y 93; used only for the world Y labels on
#                          the section ruler. Another city sets its own g.
CHUNK = 16               # USER: every plot is exactly one chunk
USABLE = (2, 13)         # USER: 2-block lane border, usable 12 x 12 at x, z 2..13
DIG = (-9, -1)           # USER: dig the whole chunk from g-9 to g-1 (Järngård: Y 84..92)
B = -6                   # MODEL: vault walk g-6 (4 clear rows g-6..g-3)
LOW = B - 1              # MODEL: bottom chest row and sunken strip walk g-7
BAND = B + 2             # MODEL: frame band (item frames) g-4
CORNICE = B + 3          # MODEL: cornice g-3; lanterns hang here
CEIL = (-2, -1)          # MODEL: 2-thick ceiling slab; g-1 is the building floor row
FLOOR = (-8, -7)         # MODEL: 2-thick floor slab
FLOOR_LOW = (-9, -8)     # MODEL: slab stepped down 1 under chest rows, pillars and strips
RING_Y = (-9, -2)        # USER: vault ring g-9..g-2 (MODEL depth)

# ---------------------------------------------------------------- hall and ring
HALL_ROWS = (0, 15)      # USER: each chunk's outer row (x/z 0 and 15) is hall
HALL_FLOOR_Y = -7        # USER: hall walk g-6, solid ground below
HALL_LAMPS = [(0, 4), (15, 10), (10, 0), (4, 15)]   # ESTIMATE: 1 lantern per hall row; on a
#                          joined 2-wide hall they alternate sides every 6 blocks
RING = (1, 14)           # USER: 1-thick vault ring at x, z 1 and 14
VAULT = (2, 13)          # USER: vault inside x, z 2..13 (12 x 12)
ARCH_H = 2               # USER: open arches from the landing into the halls, 2 high
RISE = 6                 # MODEL: landing walk g-6 up to the entry at walk g
HEADROOM = 2             # MODEL: clear rows over every tread

# ---------------------------------------------------------------- copper golems
MAX_PER_GOLEM = 9        # MODEL: at most 9 double chests per copper chest / golem
CHECK_LIMIT = 10         # RESEARCH: a golem gives up after 10 chests, so a delivery goes into
#                          the ~10 chests nearest the copper chest it was taken from
REACH_UP, REACH_DOWN = 1, 2   # RESEARCH: it uses chests at most 1 above / 2 below its block
FEED_MAX = 20            # ESTIMATE: practical hoppers per feed line (one wall + a turn)
HOPPER_IRON = 5          # game fact: 1 hopper = 5 iron ingots

# ---------------------------------------------------------------- materials
PAL = dict(VAULT_PALETTES['B'])  # MODEL: vault palette option B (deep vault)
STAIRS = stairs_for(PAL['frame'])
HALL_FLOOR = PAL['slab']         # ESTIMATE: stone bricks, so halls and landings read apart
NATURAL = 'stone'                # natural ground left under the hall rows
LANE_TOP = 'gravel'              # USER: gravel lanes
BLDG_FLOOR_BLOCK = 'spruce_planks'   # ESTIMATE: stands for any building's floor
BLDG_WALL_BLOCK = 'spruce_planks'    # ESTIMATE: stands for any building's wall (feed view)

INTO = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
DIRN = {v: k for k, v in INTO.items()}
LEFT_OF = {'+z': (-1, 0), '-z': (1, 0), '+x': (0, 1), '-x': (0, -1)}   # looking that way


def add(a, b, k=1):
    return (a[0] + k * b[0], a[1] + k * b[1])


def is_ring(x, z):
    return RING[0] <= x <= RING[1] and RING[0] <= z <= RING[1] and (x in RING or z in RING)


def is_hall(x, z):
    return x in HALL_ROWS or z in HALL_ROWS


def is_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def in_vault(q):
    return VAULT[0] <= q[0] <= VAULT[1] and VAULT[0] <= q[1] <= VAULT[1]


# ---------------------------------------------------------------- service core
def finish(c, extra_walls=(), headroom=HEADROOM, top_y=CEIL[1]):
    """Derive a core's walls, ceiling openings and buttons from its cells. Every cell next to
    the landing, passage or treads (inside the vault, not on the ring) becomes core wall,
    except the door."""
    pub = set(c['landing']) | set(c['passage'])
    stair = {(x, z) for x, z, _, _ in c['treads']}
    core = pub | stair | {c['entry']}
    walls = set(extra_walls)
    for q in pub | stair:
        for v in INTO.values():
            n = add(q, v)
            if n not in core and not is_ring(*n) and in_vault(n):
                walls.add(n)
    walls.discard(c['door'][0])
    c.update(walls=walls, public=pub, stair=stair | {c['entry']})
    c['slab_open'] = [(x, yy, z) for x, z, y, _ in c['treads']
                      for yy in range(y + 1, y + headroom + 1) if CEIL[0] <= yy <= top_y]
    (dx, dz), f = c['door']
    v = INTO[f]
    pubc, room = (dx - v[0], dz - v[1]), (dx + v[0], dz + v[1])
    c['door_landing'] = room
    c['btn_landing'] = ((pubc[0], BAND, pubc[1]), f)              # USER: blackstone buttons,
    c['btn_vault'] = ((room[0], BAND, room[1]), DIRN[(-v[0], -v[1])])   # MODEL: over the door
    return c


def straight_core(foot, d, door, landing=(), arches=(), passage=(), extra_walls=()):
    """1-wide straight stair: 5 treads climbing direction d from the landing cell `foot`,
    the top entry on the 7th cell. Extra landing cells and passage cells are public."""
    d = INTO[d] if isinstance(d, str) else d
    treads = [(*add(foot, d, i), B + i - 1, DIRN[d]) for i in range(1, RISE)]
    entry = add(foot, d, RISE)
    c = dict(kind='straight', landing=list(landing) or [foot], passage=list(passage),
             treads=treads, entry=entry, approach=add(entry, d), door=door,
             arches=list(arches))
    return finish(c, extra_walls)


def u_core(foot, d, s, door, arches=()):
    """Turned (U) stair, 2 x 4: 2 treads climbing d, a 2-wide turn landing at walk g-3, 2
    treads back; the entry sits beside the landing (side s)."""
    nd = (-d[0], -d[1])
    t = [(*add(foot, d, 1), B, DIRN[d]), (*add(foot, d, 2), B + 1, DIRN[d]),
         (*add(foot, d, 3), B + 2, None)]
    l2 = add(foot, s)
    t += [(*add(l2, d, 3), B + 2, None), (*add(l2, d, 2), B + 3, DIRN[nd]),
          (*add(l2, d, 1), B + 4, DIRN[nd])]
    c = dict(kind='u', landing=[foot], passage=[], treads=t, entry=l2, approach=add(l2, nd),
             door=door, arches=list(arches))
    return finish(c)


def wall_core(sx):
    """The standard template on the front wall: 2 x 2 landing at x sx-1..sx, z 2..3 (cells on
    the ring dropped), stair at x sx climbing +z (treads z 4..8, entry z 9, approach z 10),
    iron door in the east flight wall at (sx+1, 3). Arch into the front hall; at the corner a
    second arch into the side hall. Slid in along the wall it needs no passage."""
    land = [(x, z) for x in (sx - 1, sx) for z in (2, 3) if x >= VAULT[0]]
    ax = min(x for x, _ in land)
    arches = [(ax, 1)] + ([(1, 2)] if ax == VAULT[0] else [])
    walls = [(x, 9) for x in (sx - 1, sx + 1) if x >= VAULT[0]]     # beside the top entry
    return straight_core((sx, 3), '+z', ((sx + 1, 3), '+x'), landing=land, arches=arches,
                         extra_walls=walls)


# ---------------------------------------------------------------- chest runs (MODEL rules)
def run(bay, cells, face):
    """A chest run: cells along a wall, chests facing `face` into the room."""
    v = INTO[face]
    return (bay, list(cells), face, DIRN[(-v[0], -v[1])])


RUN_A = run('A', [(13, z) for z in range(4, 12)], '-x')        # ESTIMATE: east wall, 3 columns
RUN_B = run('B', [(x, 13) for x in range(11, 3, -1)], '-z')    # ESTIMATE: back wall, 3 columns
RUN_E = run('E', [(2, z) for z in range(4, 12)], '+x')         # ESTIMATE: west wall, 3 columns
L_FL = [(2, 2), (3, 2), (2, 3)]          # MODEL: L-pillars in the room corners
L_FR = [(12, 2), (13, 2), (13, 3)]
L_BR = [(12, 13), (13, 13), (13, 12)]
L_BL = [(2, 13), (3, 13), (2, 12)]


def run_c(x0, x1):
    return run('C', [(x, 2) for x in range(x0, x1 + 1)], '+z')


def run_d(x, z0=4, z1=8):
    return run('D', [(x, z) for z in range(z0, z1 + 1)], '+x')


# ---------------------------------------------------------------- core options (USER approved)
# Every option is drawn with its stair on the front (north) wall at the west end, or deep;
# the hall ring is the same on all 4 sides, so each one works in any of the 8 rotations and
# mirrors. Layouts ESTIMATE on MODEL rules (scratch v2 / v3, approved by the user).
CORES = {
    'corner': dict(
        title='Corner (standard)', short='Corner', core=wall_core(3),
        runs=[RUN_A, RUN_B, run_c(7, 11), run_d(5)],
        pillars=L_FR + L_BR + L_BL + [(5, 2), (6, 2)], solid=[],
        note='2 arches; the west wall carries no chests'),
    'out1': dict(
        title='Out 1 (the ring is the flight wall)', short='Out 1', core=wall_core(2),
        runs=[RUN_A, RUN_B, run_c(6, 11), run_d(4)],
        pillars=L_FR + L_BR + L_BL + [(4, 2), (5, 2)], solid=[],
        note='the stair-side building wall must stand off the stair row'),
    'in2': dict(
        title='In 2 along the wall', short='In 2', core=wall_core(5),
        runs=[RUN_A, RUN_B, run_c(9, 11), run_d(7), RUN_E],
        pillars=L_FR + L_BR + L_BL + [(7, 2), (8, 2)], solid=[(2, 2), (2, 3)],
        note='the west wall gains a bay; front bay down to 1 column'),
    'in4': dict(
        title='In 4 along the wall', short='In 4', core=wall_core(7),
        runs=[RUN_A, RUN_B, run_d(9), RUN_E],
        pillars=L_FR + L_BR + L_BL + L_FL + [(4, 2), (9, 2), (10, 2), (11, 2)], solid=[],
        note='front bay lost'),
    'mid': dict(
        title='Middle of the wall', short='Middle', core=wall_core(8),
        runs=[RUN_A, RUN_B, run_d(10), RUN_E],
        pillars=L_FR + L_BR + L_BL + L_FL + [(4, 2), (5, 2), (10, 2), (11, 2)], solid=[],
        note='front bay lost'),
    'deep_straight': dict(
        title='Deep: straight stair from the side arch', short='Deep straight',
        core=straight_core((2, 12), '+x', ((2, 11), '-z'), arches=[(1, 12)]),
        runs=[RUN_A, run('C', [(x, 2) for x in range(4, 12)], '+z'),
              run('E', [(2, z) for z in range(4, 9)], '+x'),
              run('F', [(x, 10) for x in range(3, 8)], '-z'),
              run('B', [(x, 13) for x in range(8, 12)], '-z')],
        pillars=L_FL + L_FR + L_BR, solid=[],
        note='stair top (8, 12) deep under a small building'),
    'deep_u': dict(
        title='Deep: U-stair against the back ring', short='Deep U-stair',
        core=u_core((8, 13), (-1, 0), (0, -1), ((9, 13), '+x'), arches=[(8, 14)]),
        runs=[RUN_A, run('C', [(x, 2) for x in range(4, 12)], '+z'), RUN_E,
              run('F', [(x, 10) for x in range(4, 9)], '-z')],
        pillars=L_FL + L_FR + L_BR + L_BL, solid=[],
        note='stair top beside its landing, anywhere along a wall'),
}
CORE_ORDER = ['corner', 'out1', 'in2', 'in4', 'mid', 'deep_straight', 'deep_u']


# ---------------------------------------------------------------- copper chest slots (USER approved)
# Every copper chest and its hoppers sit in a wall line, flush with the chest fronts, never on
# the floor. 'spacer': the chest replaces the foot (g-7) of a spacer pillar, so it costs no
# chest; 'corner': the end cell of an L-pillar or end pillar (g-7); 'core': a core wall cell
# (g-6). (n, kind, cell, facing into the room, golem cell)          ESTIMATE on MODEL rules
SLOTS = [
    (1, 'spacer', (13, 6), '-x', (12, 6)),
    (2, 'spacer', (13, 9), '-x', (12, 9)),
    (3, 'spacer', (9, 13), '-z', (9, 12)),
    (4, 'spacer', (6, 13), '-z', (6, 12)),
    (5, 'spacer', (9, 2), '+z', (9, 3)),
    (6, 'spacer', (5, 6), '+x', (6, 6)),
    (7, 'corner', (13, 3), '-x', (12, 3)),
    (8, 'corner', (12, 2), '+z', (12, 3)),
    (9, 'corner', (13, 12), '-x', (12, 12)),
    (10, 'corner', (12, 13), '-z', (12, 12)),
    (11, 'corner', (3, 13), '-z', (3, 12)),
    (12, 'corner', (6, 2), '+z', (6, 3)),
    (13, 'core', (4, 9), '+x', (5, 9)),
]
RECOMMENDED = (1, 3, 5, 13)   # USER (approved): the only 4-slot set whose nearest-10 chests
#                               cover all 30 double chests of the corner vault
COLUMN_CHEST_COST = 3         # USER: a chest column used as the copper column costs 3 doubles

# Full-size building (walls on x/z 2 and 13): a barrel set into the wall straight over a
# wall slot needs no line (hidden). Slot 13 is fed from the floor beside the stair top.
FULL_FEEDS = {1: (13, 0, 6), 3: (9, 0, 13), 5: (9, 0, 2), 13: (4, 0, 9)}   # ESTIMATE

# The user's open-room feed (USER): "the ceilings are all 2 blocks high, so we could have the
# upper floor in tact while the hopper chain is visible from underneath." First hopper at
# g-1 under the barrel, the line sideways at g-2 (a strip in the vault ceiling), then down
# the pillar into the slot. Example: a barrel in the middle of the room feeding slot 1.
OPEN_FEED = dict(barrel=(6, 0, 6), slot=1)    # ESTIMATE (example position)
HIDDEN_FEED = dict(barrel=(9, 0, 13), slot=3)  # ESTIMATE: barrel in the back wall over slot 3


def slot(n):
    return next(s for s in SLOTS if s[0] == n)


# ---------------------------------------------------------------- builder
def build(opt='corner', ceiling=True, natural=True, slots=None, golems=True, lamps=True):
    """One chunk in plot-local coords. opt: a CORES key or an option dict. slots: slot
    numbers to fit copper chests into (default: RECOMMENDED for the corner, none otherwise).
    Returns (world, info)."""
    o = CORES[opt] if isinstance(opt, str) else opt
    c = o['core']
    w = World()
    info = dict(opt=o, core=c, treads=[], double=0, bays={}, columns=[],
                pillars=list(o['pillars']), coppers={}, hoppers=[])
    public, stair = c['public'], c['stair']
    corew = set(c['walls']) | set(o['solid'])
    floor_box = o.get('floor_box')
    for x in range(CHUNK):
        for z in range(CHUNK):
            if is_hall(x, z):
                w.put(x, HALL_FLOOR_Y, z, HALL_FLOOR)
                if natural:
                    w.fill(x, FLOOR_LOW[0], z, x, FLOOR_LOW[1], z, NATURAL)
            elif is_ring(x, z):
                for y in range(RING_Y[0], RING_Y[1] + 1):
                    w.put(x, y, z, PAL['wall_base'] if y == B else PAL['wall'])
            else:
                w.put(x, FLOOR[0], z, PAL['slab'])
                w.put(x, FLOOR[1], z, HALL_FLOOR if (x, z) in public else PAL['floor'])
            if ceiling:
                if not is_ring(x, z):
                    w.put(x, CEIL[0], z, PAL['slab'])
                inside = (floor_box[0] <= x <= floor_box[1] and floor_box[2] <= z <= floor_box[3]
                          if floor_box else is_usable(x, z))
                w.put(x, CEIL[1], z, BLDG_FLOOR_BLOCK if inside else LANE_TOP)
    for x, z in corew:
        for y in range(B, CEIL[0] + 1):
            w.put(x, y, z, PAL['wall_base'] if y == B else PAL['wall'])
    for rx, rz in c['arches']:
        w.clear(rx, B, rz, rx, B + ARCH_H - 1, rz)
        w.put(rx, HALL_FLOOR_Y, rz, HALL_FLOOR)
    for x, z, y, f in c['treads']:                             # solid under every tread
        for yy in range(B, y):
            w.put(x, yy, z, PAL['wall'])
        w.put(x, y, z, PAL['frame'] if f is None else STAIRS, **({} if f is None else {'facing': f}))
        info['treads'].append((x, y, z))
    ex, ez = c['entry']
    top = max(y for _, _, y, _ in c['treads'])
    if top < CEIL[0]:
        for yy in range(B, CEIL[0] + 1):
            w.put(ex, yy, ez, PAL['wall'])
    if ceiling:
        for p in c['slab_open']:
            w.remove(*p)
    room = ({(x, z) for x in range(VAULT[0], VAULT[1] + 1) for z in range(VAULT[0], VAULT[1] + 1)}
            - corew - public - stair - {c['door'][0]})
    info['room'] = room
    walls = {(x, z) for x in range(1, 15) for z in range(1, 15) if is_ring(x, z)} | corew | {c['entry']}
    for x, z in walls:
        if any(add((x, z), v) in room for v in INTO.values()):
            w.put(x, BAND, z, PAL['frame'])
            w.put(x, CORNICE, z, PAL['trim'])
    (dx, dz), df = c['door']
    w.remove(dx, B, dz)
    w.remove(dx, B + 1, dz)
    w.door(dx, B, dz, 'iron_door', facing=df, hinge='left')
    w.put(*c['btn_landing'][0], BUTTON, facing=c['btn_landing'][1])
    w.put(*c['btn_vault'][0], BUTTON, facing=c['btn_vault'][1])

    # runs -> columns + spacers; strip = the cell in front of every run cell + inside corners
    rows, plan = set(), []
    for bay, cells, face, wall in o['runs']:
        cols, pil = u1_columns(cells, True)
        info['pillars'] += pil
        rows |= set(cells)
        plan.append((bay, cols, face, wall))
    pillars = set(info['pillars'])
    strip = set()
    for bay, cells, face, wall in o['runs']:
        strip |= {add(q, INTO[face]) for q in cells}
    strip &= room
    strip -= rows | pillars
    edge = rows | pillars | walls

    def is_corner(q):
        nb = [v for v in INTO.values() if add(q, v) in strip]
        perp = any(a[0] * b[0] + a[1] * b[1] == 0 for a in nb for b in nb)
        return perp and any(add(q, v) in edge for v in INTO.values())
    strip |= {q for q in room - strip - rows - pillars if is_corner(q)}
    use = list(RECOMMENDED if slots is None and opt == 'corner' else (slots or []))
    if 'slots' in o and slots is None:
        use = []
    reserved = {c['door_landing']} | {slot(n)[4] for n in use if isinstance(n, int)}
    main = room - strip - rows - pillars
    steps = []                                                   # a step at each strip end
    for q in sorted(strip):
        nb = [v for v in INTO.values() if add(q, v) in strip]
        if len(nb) != 1:
            continue
        d = (-nb[0][0], -nb[0][1])
        s = add(q, d)
        if s not in main or s in reserved:
            continue
        ups = [d] + [e for e in INTO.values() if e != d and e != (-d[0], -d[1])]
        up = next((e for e in ups if add(s, e) in main - reserved), None)
        if up:
            steps.append((s, DIRN[up]))
    info.update(strip=strip | {s for s, _ in steps}, steps=steps,
                main=main - {s for s, _ in steps}, rows=rows, pillar_set=pillars)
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
        nb = 0
        for cl in cols:
            left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
            for y in (LOW, B, B + 1):
                for x, z in cl:
                    w.put(x, y, z, 'chest', facing=face)
                if y == B:
                    fa, fy, ff = left, BAND, wall
                elif y == B + 1:
                    fa, fy, ff = right, BAND, wall
                else:                                            # bottom chest: on the riser
                    fa, fy, ff = (left[0] + ix, left[1] + iz), LOW, face
                w.put(fa[0], fy, fa[1], 'item_frame', open=True, facing=ff)
                info['double'] += 1
                nb += 1
            info['columns'].append(dict(bay=bay, cells=cl, face=face))
        info['bays'][bay] = nb
    info['golems_needed'] = math.ceil(info['double'] / MAX_PER_GOLEM)

    for n in use:
        _, kind, at, face, golem = slot(n)
        fit_copper(w, info, n, at, face, golem, golems=golems)
    for spec in o.get('slots', {}).items():
        name, s = spec
        fit_copper(w, info, name, s['at'], s['face'], s['golem'], golems=golems,
                   line=s.get('line'), barrel=s.get('barrel'))
    if lamps:
        for x, z in HALL_LAMPS:
            w.put(x, CORNICE, z, 'lantern', hanging=True)
    return w, info


def fit_copper(w, info, name, at, face, golem, golems=True, line=None, barrel=None):
    """A copper chest in a wall slot: in a pillar the chest takes its foot (g-7) and the
    hoppers fill the pillar above; in a core wall the chest stands at g-6. `line` is an
    optional ordered list of feed hoppers ending over the slot; the column below is added."""
    x, z = at
    if at in info['pillar_set']:
        cy = LOW
        for y in range(LOW, CORNICE + 1):
            w.remove(x, y, z)
    else:
        cy = B
    w.put(x, cy, z, 'copper_chest', facing=face)
    line = list(line or [(x, CEIL[1], z)])
    chain = place_chain(w, line + [(x, y, z) for y in range(line[-1][1] - 1, cy, -1)])
    info['hoppers'] += chain
    gx, gz = golem
    gy = LOW if golem in info['strip'] else B
    if golems:
        w.put(gx, gy, gz, 'copper_golem', facing=DIRN.get((x - gx, z - gz), '+z'))
    if barrel:
        w.put(*barrel, 'barrel')
    info['coppers'][name] = dict(at=at, y=cy, face=face, golem=golem, golem_y=gy, col=chain,
                                 barrel=barrel)


def place_chain(w, cells):
    """Hoppers along `cells`, each pointing at the next; the last points down."""
    for i, p in enumerate(cells):
        nxt = cells[i + 1] if i + 1 < len(cells) else (p[0], p[1] - 1, p[2])
        d = (nxt[0] - p[0], nxt[1] - p[1], nxt[2] - p[2])
        f = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z'}.get(d, '-y')
        w.put(*p, 'hopper', facing=f)
    return list(cells)


def open_feed_line(barrel, n):
    """The user's open-room feed: hopper at g-1 under the barrel, then a line at g-2 (x first,
    then z) to the top of slot n's pillar. The column down to the chest is added by
    fit_copper."""
    bx, _, bz = barrel
    sx, sz = slot(n)[2]
    cells = [(bx, CEIL[1], bz), (bx, CEIL[0], bz)]
    x, z = bx, bz
    while x != sx:
        x += 1 if sx > x else -1
        cells.append((x, CEIL[0], z))
    while z != sz:
        z += 1 if sz > z else -1
        cells.append((x, CEIL[0], z))
    return cells


def feed_build(ceiling=True):
    """The corner vault with the hidden wall feed (slot 3) and the user's open-room feed
    (slot 1), for the feed view."""
    w, info = build('corner', ceiling=ceiling, slots=[])
    n = HIDDEN_FEED['slot']
    hx, _, hz = HIDDEN_FEED['barrel']
    fit_copper(w, info, n, slot(n)[2], slot(n)[3], slot(n)[4],
               line=[(hx, CEIL[1], hz)], barrel=HIDDEN_FEED['barrel'])
    n = OPEN_FEED['slot']
    fit_copper(w, info, n, slot(n)[2], slot(n)[3], slot(n)[4],
               line=open_feed_line(OPEN_FEED['barrel'], n), barrel=OPEN_FEED['barrel'])
    return w, info


# ---------------------------------------------------------------- nearest-chest reach
def chest_points(info):
    """Every double chest: (bay, column index, centre point)."""
    out = []
    for i, cl in enumerate(info['columns']):
        (x0, z0), (x1, z1) = cl['cells']
        for y in (LOW, B, B + 1):
            out.append((cl['bay'], i, ((x0 + x1) / 2 + .5, y + .5, (z0 + z1) / 2 + .5)))
    return out


def nearest(info, golem, golem_y, k=CHECK_LIMIT):
    """The k double chests nearest a golem standing at (golem, golem_y): (bay, column, y)."""
    g = (golem[0] + .5, golem_y + .5, golem[1] + .5)
    d = sorted((math.dist(g, p), b, i, p[1]) for b, i, p in chest_points(info))
    return [(b, i, y) for _, b, i, y in d[:k]]


def reach(info, picks):
    """Double chests covered by the nearest-10 sets of the copper chests in `picks`."""
    got = set()
    for n in picks:
        golem = slot(n)[4]
        gy = LOW if golem in info['strip'] else B
        got |= {(i, y) for _, i, y in nearest(info, golem, gy)}
    return got


# ---------------------------------------------------------------- the farmhouse example
# A greymantle module example: the farmhouse cottage (the cottage module, white pale oak) as
# placed on Järngård ward 1 (placement 'farmhouse' in wards/v10_ward.json), plot
# (3, 2). Its own position is kept; its own cellar stair is the core (CODE, cottage kit).
# Drawn here as a worked example only: the cottage kit's cellar is not replaced.
FARM_DESIGN = 'a'                # CODE: variant white-pale-oak = cottage_kit design 'a'
FARM_FLOOR_Y = 0                 # CODE: main floor blocks y 0 (walk y 1), subfloor y -1
FARM_LANDING = [(10, 2), (10, 3)]   # CODE foot (10, 3) + ESTIMATE (10, 2)
FARM_ARCH = (10, 1)              # ESTIMATE (standard): arch into the front hall
FARM_SOLID = [(9, 11), (11, 11)]   # CODE (kit vestibule corners): square off the core
# Copper slots under the house (bay: chest cell, facing, golem, barrel, feed line). Lines run
# in the raised subfloor (y -1), hidden. ESTIMATE on the slot rules (scratch v5).
FARM_SLOTS = {
    'E': dict(at=(11, 8), face='+x', golem=(12, 8), barrel=(9, 0, 10),
              line=[(9, -1, 10), (10, -1, 10), (11, -1, 10), (11, -1, 9), (11, -1, 8)]),
    'K': dict(at=(9, 11), face='+z', golem=(9, 12), barrel=(8, 0, 10),
              line=[(8, -1, 10), (8, -1, 11), (9, -1, 11)]),
    'CD': dict(at=(9, 7), face='-x', golem=(8, 7), barrel=(9, 1, 7),
               line=[(9, 0, 7), (9, -1, 7)]),
    'W': dict(at=(2, 9), face='+x', golem=(3, 9), barrel=(5, 1, 9),
              line=[(5, 0, 9), (5, -1, 9), (4, -1, 9), (3, -1, 9), (2, -1, 9)]),
}
FARM_YARD_COVER = [(3, 0, 9), (2, 0, 9)]   # ESTIMATE: a path block over each yard hopper

_CK = {}


def cottage():
    """The cottage kit modules (imported on first use)."""
    if not _CK:
        import cottage_kit as CK
        import cottage_palettes as CP
        import exterior_studies as S
        import ranch_kit as K
        _CK.update(CK=CK, CP=CP, S=S, K=K)
    return _CK


def farm_option():
    CK = cottage()['CK']
    treads = [(x, z, y, '+z') for x, y, z in CK.cellar_treads()]
    c = dict(kind='straight', landing=list(FARM_LANDING), passage=[], treads=treads,
             entry=treads[-1][:2], approach=CK.CELLAR_TOP_LANDING,
             door=(CK.IRON_DOOR, '-x'), arches=[FARM_ARCH])
    c = finish(c, headroom=CK.HEADROOM, top_y=FARM_FLOOR_Y)
    c['stair'] = {(x, z) for x, z, _, _ in treads}
    return dict(
        title='Farmhouse cottage, its own stair as the core', short='Farmhouse', core=c,
        runs=[run('W', [(2, z) for z in range(4, 12)], '+x'),
              run('K', [(x, 13) for x in range(4, 12)], '-z'),
              run('E', [(13, z) for z in range(4, 12)], '-x'),
              run('F', [(x, 2) for x in range(4, 8)], '+z'),
              run('C', [(8, 4), (8, 5), (8, 6)], '-x'),
              run('D', [(8, 8), (8, 9)], '-x')],
        pillars=L_FL + L_FR + L_BR + L_BL + [(8, 2)], solid=FARM_SOLID,
        floor_box=tuple(CK.INNER), slots=FARM_SLOTS)


def farm_build(ceiling=True):
    return build(farm_option(), ceiling=ceiling)


def house_world():
    """The real cottage (approved exterior + kit interior) in plot-local coords, without the
    kit's own cellar (the cottage kit is not changed)."""
    m = cottage()
    CK, CP, S, K = m['CK'], m['CP'], m['S'], m['K']
    w = World()
    c = K.Canvas(w, (0, 0, 0), 0, K.roles)
    keep = CK.basement
    CK.basement = lambda c_, I: {}
    try:
        name, pal, cap = CP.OPTIONS[FARM_DESIGN]
        info = S.design1(c, pal, title=CK.DESIGNS[FARM_DESIGN]['name'], materials=cap[0])
        info.update(CK.interior(c, info, CK.INTERIORS[FARM_DESIGN]))
    finally:
        CK.basement = keep
    w.blocks = {p: b for p, b in w.blocks.items() if p[1] >= -1}
    for s in FARM_SLOTS.values():                    # the barrels displace furniture
        w.blocks.pop(s['barrel'], None)
    return w, info


# ---------------------------------------------------------------- rule checks
def _flood(start, walk):
    seen, dq = {start}, deque([start])
    while dq:
        q = dq.popleft()
        for v in INTO.values():
            n = add(q, v)
            if n in walk and n not in seen:
                seen.add(n)
                dq.append(n)
    return seen


def check(w, info, headroom=HEADROOM):
    """Rule checks for a built vault; returns a list of problems (empty = passes)."""
    probs = []
    c = info['core']
    if info['golems_needed'] > 4 and info['opt'].get('short') != 'Farmhouse':
        probs.append(f"{info['double']} double chests need {info['golems_needed']} golems > 4")
    for (x, y, z) in info['treads']:
        for yy in range(y + 1, y + headroom + 1):
            if (x, yy, z) in w.blocks:
                probs.append(f'tread {(x, y, z)} blocked at y {yy}')
        for yy in range(B, y):
            if (x, yy, z) not in w.blocks:
                probs.append(f'hole under tread {(x, y, z)}')
    room = info['room']
    treads = {(x, z) for x, z, _, _ in c['treads']}           # the entry cell is solid below g
    for q in c['public'] | treads:                           # golems stay behind the door
        for v in INTO.values():
            if add(q, v) in room:
                probs.append(f'vault cell {add(q, v)} touches the stair / landing at {q}')
    for a in c['arches']:
        if not (is_ring(*a) and any(add(a, v) in c['public'] for v in INTO.values())):
            probs.append(f'arch {a} does not join the landing to a hall')
    walk = info['main'] | info['strip']
    if c['door_landing'] not in walk:
        probs.append(f"door landing {c['door_landing']} not walkable")
    seen = _flood(c['door_landing'], walk)
    for cl in info['columns']:
        v = INTO[cl['face']]
        if not any(add(q, v) in seen for q in cl['cells']):
            probs.append(f"column {cl['cells']} (bay {cl['bay']}) not reachable from the door")
    wall_cells = info['pillar_set'] | set(c['walls']) | set(info['opt']['solid'])
    for n, s in info['coppers'].items():
        if s['at'] not in wall_cells:
            probs.append(f"copper chest {n} {s['at']} not in a wall line")
        if s['golem'] not in seen:
            probs.append(f"copper chest {n}: golem cell {s['golem']} not reachable")
        if not (s['golem_y'] - REACH_DOWN <= s['y'] <= s['golem_y'] + REACH_UP):
            probs.append(f'copper chest {n} out of its golem\'s vertical reach')
        col = s['col']
        for a, b in zip(col, col[1:]):
            if sum(abs(i - j) for i, j in zip(a, b)) != 1:
                probs.append(f'copper chest {n}: hopper chain gap {a} -> {b}')
        if any(w.blocks.get(p) is None or w.blocks[p].name != 'hopper' for p in col):
            probs.append(f'copper chest {n}: hopper chain broken')
        last = col[-1]
        if (last[0], last[1] - 1, last[2]) != (s['at'][0], s['y'], s['at'][1]):
            probs.append(f'copper chest {n}: chain does not end on the chest')
        if len(col) > FEED_MAX:
            probs.append(f'copper chest {n}: {len(col)} hoppers > {FEED_MAX}')
    for p, b in w.blocks.items():
        if b.name in ('hopper', 'copper_chest') and p[1] < CEIL[0] and (p[0], p[2]) in info['main']:
            probs.append(f'free-standing {b.name} at {p}')
    return probs


def summary(opt):
    """(double chests, golems, bays, problems) for a core option."""
    w, info = build(opt)
    return info['double'], info['golems_needed'], dict(info['bays']), check(w, info)


if __name__ == '__main__':
    for k in CORE_ORDER:
        print(k, summary(k))
    w, info = build('corner', slots=[s[0] for s in SLOTS], golems=False)
    print('slot menu', check(w, info))
    w, info = build('corner')
    print('recommended reach', len(reach(info, RECOMMENDED)), 'of', info['double'])
    w, info = feed_build()
    print('feed', check(w, info), {n: len(s['col']) for n, s in info['coppers'].items()})
    w, info = farm_build()
    print('farmhouse', info['double'], info['bays'], check(w, info, headroom=3))
