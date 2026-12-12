"""Interiors for the larger kit modules: builder module (no renders here).

Fits out the kit shells (kit.py, catalog.md) of the gatehouse, great hall,
corner tower, interval tower and chapel. Every larger building gets a small
WORKER'S ROOM with a bed (sleep anywhere, set spawn), a chest, a crafting
table or barrel and a candle or lantern (INTERIORS.md, "Worker rooms").
Scene: interiors_modules_render.py.

    import interiors_modules as M
    info = M.gatehouse(w, cx0, cz0, g, p)        # same arguments as kit
    lines, bad = M.check(w, info)

Rules (catalog.md, storey standard): every floor 2 blocks thick (USER);
storey 6 = slab 2 + clear 4 (AGREED). The kit builds slabs solid; only
ladder holes are cut here. Every ladder and walked step is checked
(interiors.check_ladder / check_slabs / check_walk).

Coordinates: builders take the kit's cell origin (cx0, cz0) and walking
level g. Positions below are LOCAL to the cell (x, z from cx0, cz0), as in
catalog.md. Everything here is a PROPOSAL (ESTIMATE) unless marked USER or
AGREED.
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import interiors as I                        # noqa: E402
import kit as K                              # noqa: E402
import rooms as R                            # noqa: E402
from blockrender.world import chamfered, ring  # noqa: E402

# ---------------------------------------------------------------- standard
STOREY = K.STOREY           # AGREED: 6 rows floor to floor
SLAB = K.SLAB               # USER: every floor 2 blocks thick
CLEAR = K.CLEAR             # AGREED: 4 clear rows

# ---------------------------------------------------------------- materials (ESTIMATE)
GROUND = ('stone', 'smooth_stone')          # ground floors: (lower, upper) layer
GALLERY = ('dark_oak_planks', 'spruce_planks')   # timber gallery slab in the hall
PARTITION = 'stone_bricks'                  # guard-room walls beside the gate passage
SCREEN = 'spruce_planks'                    # hall screen under the gallery
RAIL = 'spruce_fence'                       # gallery rail
WORKER_BED = 'blue_bed'                     # every worker's room
PASSAGE_FLOOR = ('stone', 'cobblestone')    # gate passage

# ---------------------------------------------------------------- gatehouse (ESTIMATE)
GH_LEFT = (2, 4)            # left guard room x range (interior z 0..4): worker / gatekeeper
GH_RIGHT = (10, 12)         # right guard room x range: guardroom
GH_WALLS = (5, 9)           # partitions either side of the gate passage (x 6..8)
GH_DOOR_Z = 2               # doors from both rooms into the passage
GH_LADDER = (11, 4)         # right room, back wall: ladder up to the armory floor
# ---------------------------------------------------------------- great hall (ESTIMATE)
HALL_BAY = 3                # end bay depth at the door gable (x 2..4)
HALL_LADDER = (2, 7)        # ladder in the bay, against the west gable
HALL_DAIS = (11, 12)        # dais x range (1 block high), high table at x 11
HALL_FIRES = (5, 10)        # fire breasts on the back wall (z 7); the stacks are at x 4, 10
HALL_TABLES = ((6, 9), (3, 6))   # long tables: x range, table rows z
HALL_BEAMS = (6, 9)         # tie beams (chandeliers) at these x, row g + 11
# ---------------------------------------------------------------- wall towers (ESTIMATE)
CORNER_LADDER = (1, -3)     # kit: ladder in the tower's outer-face corner
INTERVAL_LADDER = (17, -2)  # kit: interval tower ladder
# ---------------------------------------------------------------- chapel (ESTIMATE)
CH_DOOR_Z = 4               # door nave -> tower through x 7 and x 8 (tower west face centre)
CH_LADDER = (10, 6)         # tower ladder on the back wall
CH_STEP_Z = (12, 13)        # altar step (1 high) across the nave's far end
CH_PEWS = (6, 8, 10)        # pew rows z (spruce stairs), aisle at x 4
CH_BELL = (11, 4)           # bell at the tower centre, hung under the deck slab


# ================================================================ helpers
def A(cx0, cz0):
    """Local -> world for one module."""
    return lambda x, z: (cx0 + x, cz0 + z)


def floor2(w, cells, F, mats):
    """Two-layer floor under walking level F over world cells."""
    lo, hi = mats
    for x, z in cells:
        w.put(x, F - 2, z, lo)
        w.put(x, F - 1, z, hi)


def ladder(w, col, y0, y1, wall):
    """Ladder rungs y0..y1 in world column col, on its `wall` side; clears
    any slab block in the way (the hatch)."""
    for y in range(y0, y1 + 1):
        w.remove(col[0], y, col[1])
        w.put(col[0], y, col[1], 'ladder', wall=wall)


def lantern(w, x, y, z):
    w.put(x, y, z, 'lantern', hanging=True)


def reach(w, cells, F, entry):
    """World cells of walking level F reachable on foot from `entry`."""
    cells = set(cells)
    seen, q = set(), deque([entry])
    while q:
        c = q.popleft()
        if c in seen or c not in cells:
            continue
        x, z = c
        b = w.blocks.get((x, F - 1, z))
        if b is None or not (R.passable(w, (x, F, z)) and R.passable(w, (x, F + 1, z))):
            continue
        seen.add(c)
        q.extend(I.nb(c))
    return seen


def check_room(w, name, cells, F, entry, targets):
    """Worker-room check: walkable cells from the entry; every target
    (name, world cell) has a reachable neighbour (or is itself walkable)."""
    ok = reach(w, cells, F, entry)
    bad = [n for n, c in targets if not any(e in ok for e in [c] + I.nb(c))]
    line = (f'  {name}: {len(ok)} walkable cells from {entry}; '
            f'{", ".join(n for n, _ in targets)}: '
            + ('all reachable' if not bad else f'UNREACHABLE {bad}'))
    return [line], [f'{name}: {b} unreachable' for b in bad]


def worker(info, name, F, cells, entry, targets, labels, clip, cam='front-left'):
    """Record a worker's room (for checks, labels and the comparison sheet)."""
    info.setdefault('workers', []).append(dict(
        name=name, F=F, cells=cells, entry=entry, targets=targets, labels=labels,
        clip=clip, cam=cam))


# ================================================================ gatehouse
def gatehouse(w, cx0, cz0, g, p):
    """kit.gatehouse + the function-rooms armory (rooms.gatehouse_armory,
    upper floor, unchanged) + the ground floor: left guard room = WORKER /
    GATEKEEPER ROOM, right guard room = guardroom with the portcullis winch
    and a ladder up to the armory floor through a 1 x 1 hatch."""
    at = A(cx0, cz0)
    t, F, armory_items, kinfo = R.gatehouse_armory(w, cx0, cz0, g, p)
    K.weather(w)
    up = g + STOREY                                   # armory floor (= the wall walk)
    zs = range(0, K.GATE_D - 2)                       # interior z 0..4
    inner = [at(x, z) for x in range(2, 13) for z in zs]
    passage = [at(x, z) for x in range(6, 9) for z in range(-1, K.GATE_D - 1)]
    floor2(w, [c for c in inner if c not in passage], g, GROUND)
    floor2(w, passage, g, PASSAGE_FLOOR)
    # partitions either side of the passage, doors into it
    for xp, face in zip(GH_WALLS, ('-x', '+x')):
        for z in zs:
            x_, z_ = at(xp, z)
            w.fill(x_, g, z_, x_, g + CLEAR - 1, z_, PARTITION)
        dx, dz = at(xp, GH_DOOR_Z)
        w.clear(dx, g, dz, dx, g + 1, dz)
        w.door(dx, g, dz, K.DOOR, facing=face, hinge='left')

    def P(x, y, z, name, **kw):
        w.put(*at(x, z)[:1], y, at(x, z)[1], name, **kw)

    # ---- left: worker's (gatekeeper's) room, x 2..4, z 0..4
    w.bed(*at(2, 3)[:1], g, at(2, 3)[1], WORKER_BED, '+z')       # head at the back wall
    P(3, g, 4, 'barrel')
    P(3, g + 1, 4, 'candle', lit=True)
    P(4, g, 4, 'chest', facing='-z')
    P(2, g, 0, 'crafting_table')
    P(4, g, 0, 'barrel')
    lantern(w, *at(3, 2)[:1], g + CLEAR - 1, at(3, 2)[1])
    # ---- right: guardroom, x 10..12, z 0..4
    P(10, g, 0, 'grindstone', axis='z')                          # winch drum (stand-in)
    for y in range(g + 1, g + CLEAR):                            # chain up to the portcullis
        P(10, y, 0, 'chain')
    P(10, g + 1, 1, 'lever', wall='-x')                          # portcullis lever
    P(12, g, 0, 'chest', facing='-x')                            # weapon chest
    P(12, g, 1, 'chest', facing='-x')
    P(12, g, 2, 'spruce_slab')                                   # stool
    P(12, g, 3, 'armor_stand', facing='-x')
    lantern(w, *at(11, 1)[:1], g + CLEAR - 1, at(11, 1)[1])
    lx, lz = at(*GH_LADDER)
    ladder(w, (lx, lz), g, up - 1, '+z')                         # through the 2-block slab

    def pt(x, y, z):
        return (cx0 + x + .5, y, cz0 + z + .5)

    info = dict(kind='gatehouse', g=g, F=up, t=t, kit=kinfo, armory=armory_items,
                box=(cx0 + 1, cx0 + 13, cz0 + K.GATE_FRONT - 2, cz0 + K.GATE_FRONT + K.GATE_D - 1),
                ladders=[('ground -> armory', (lx, lz), g, up)],
                slabs=[('armory floor', inner, up, {(lx, lz)},
                        {at(x, z) for x in GH_WALLS for z in zs}),
                       ('roof deck', inner, g + 2 * STOREY, set(), set()),
                       ('ground floor', [c for c in inner if c not in passage], g, set(), set())],
                walks=[('yard stair to the armory door (function rooms)',
                        [(cx0 + 14, cz0 + 7, g)] +
                        [(cx0 + 14, cz0 + 6 - k, g + 1 + k) for k in range(STOREY - 1)] +
                        [(cx0 + 14, cz0 + 1, up), (cx0 + 14, cz0, up)])],
                pt=pt)
    left = [at(x, z) for x in range(GH_LEFT[0], GH_LEFT[1] + 1) for z in zs]
    right = [at(x, z) for x in range(GH_RIGHT[0], GH_RIGHT[1] + 1) for z in zs]
    worker(info, "Gatehouse: gatekeeper's room", g, left, at(4, GH_DOOR_Z),
           [('bed', at(2, 3)), ('chest', at(4, 4)), ('barrel', at(3, 4)),
            ('crafting table', at(2, 0))],
           [("Worker's room: bed (set spawn)", pt(2, g + .6, 3.5), 'left'),
            ('Chest', pt(4, g + .9, 4), 'right'),
            ('Barrel + candle', pt(3, g + 1.2, 4), 'right'),
            ('Crafting table', pt(2, g + 1, 0), 'left'),
            ('Lantern', pt(3, g + 3.3, 2), 'left'),
            ('Door to the gate passage', pt(5, g + 1, 2), 'right')],
           {'x': (cx0 + 2, cx0 + 5), 'z': (cz0, cz0 + 5), 'y': (g - 2, g + CLEAR - 1)})
    info['guard'] = dict(cells=right, entry=at(10, GH_DOOR_Z),
                         targets=[('weapon chest', at(12, 0)), ('lever', at(10, 1)),
                                  ('ladder', (lx, lz))])
    info['labels'] = [
        ("Worker's room (gatekeeper): bed, chest, barrel", pt(2, g + .6, 3.5), 'left'),
        ('Crafting table', pt(2, g + 1, 0), 'left'),
        ('Door into the gate passage', pt(5, g + 1, 2), 'left'),
        ('Gate passage (portcullis raised)', pt(7, g + 3.5, 0), 'left'),
        ('2-block floor (armory over the guard rooms)', pt(4, up - 1, 0), 'left'),
        ('Armory (function rooms): stands, banners, rack', pt(6, up + 1.6, 4), 'left'),
        ('Portcullis winch: drum, chain, lever', pt(10, g + 1, 0), 'right'),
        ('Guardroom: weapon chests, stool, armour stand', pt(12, g + 1, 1), 'right'),
        ('Ladder to the armory (1 x 1 hatch)', pt(11, g + 2.5, 4), 'right'),
        ('Hatch arrives in the armory', pt(11, up, 4), 'right'),
        ('Wall-walk door (curtain joins here)', (cx0 + 13.5, up + 1.5, cz0 + 1.5), 'right'),
        ('Armory door (yard stair outside, function rooms)', (cx0 + 13.3, up + 1, cz0 + .5),
         'right'),
    ]
    return info


# ================================================================ great hall
def great_hall(w, cx0, cz0, g, p, door='-x'):
    """kit.great_hall (door on the west gable, as in the ward) fitted out:
    end bay at the door gable (x 2..4): screens passage + buttery under a
    2-block gallery slab (g + 4, g + 5); above it, walking g + 6, the
    WORKER'S ROOM on the minstrels' gallery with a rail over the hall;
    ladder in the bay. Main hall x 5..12: dais with the high table, two long
    tables with benches, fires on the back wall, banners, chandeliers."""
    assert door == '-x', 'end bay is built at the west gable'
    at = A(cx0, cz0)
    kinfo = K.great_hall(w, cx0, cz0, g, p, door=door)
    K.weather(w)

    def P(x, y, z, name, **kw):
        X, Z = at(x, z)
        w.put(X, y, Z, name, **kw)

    def pt(x, y, z):
        return (cx0 + x + .5, y, cz0 + z + .5)

    zs = range(2, 8)
    inner = [at(x, z) for x in range(2, 13) for z in zs]
    top = kinfo['top']
    for x, z in inner:                  # open to the roof (catalog): drop the shell's
        w.remove(x, top, z)             # 1-row cap over the interior
    floor2(w, inner, g, GROUND)
    up = g + STOREY
    bay = [at(x, z) for x in range(2, 2 + HALL_BAY) for z in zs]
    floor2(w, bay, up, GALLERY)
    xs = 2 + HALL_BAY - 1                                       # x 4: screen + rail line
    for z in zs:                                                # screen, open at the passage
        if z not in (4, 5):
            P(xs, g, z, SCREEN)
            for y in range(g + 1, g + CLEAR):
                P(xs, y, z, SCREEN)
        P(xs, up, z, RAIL)                                      # minstrels' gallery rail
    lx, lz = at(*HALL_LADDER)
    ladder(w, (lx, lz), g, up - 1, '-x')
    # ---- ground of the bay: buttery (front) and pantry (back) either side of the passage
    for y in (g, g + 1):
        P(2, y, 2, 'barrel', axis='z')                          # cask rack
        P(2, y, 3, 'barrel', axis='z')
    P(3, g, 2, 'chest', facing='+z')
    P(3, g, 7, 'barrel')
    P(3, g + 1, 7, 'barrel')
    P(3, g, 6, 'chest', facing='-x')
    lantern(w, *at(3, 4)[:1], g + CLEAR - 1, at(3, 4)[1])
    # ---- worker's room on the gallery, x 2..3 (rail at x 4)
    P(2, up, 2, 'crafting_table')
    w.bed(*at(2, 4)[:1], up, at(2, 4)[1], WORKER_BED, '-z')     # head at z 3
    P(2, up, 5, 'chest', facing='+x')
    P(2, up, 6, 'barrel')
    P(2, up + 1, 6, 'candle', lit=True)
    P(xs, up + 1, 4, 'lantern')                                 # on a rail post
    # ---- main hall
    d0, d1 = HALL_DAIS
    for x in range(d0, d1 + 1):                                 # dais, 1 high
        for z in zs:
            P(x, g, z, 'spruce_planks')
    for z in range(3, 7):                                       # high table + chairs
        P(d0, g + 1, z, 'dark_oak_slab', half='top')
        P(d1, g + 1, z, 'dark_oak_stairs', facing='+x')
    for z in (3, 6):
        P(d0, g + 2, z, 'candle', lit=True)
    (tx0, tx1), rows = HALL_TABLES
    for zt in rows:
        side = -1 if zt < 5 else 1                              # bench on the wall side,
        for x in range(tx0, tx1 + 1):                           # so the middle (z 4..5,
            P(x, g, zt, 'spruce_slab', half='top')              # in line with the door)
            P(x, g, zt + side, 'spruce_stairs', facing='-z' if side < 0 else '+z')   # stays free
        for x in (tx0, tx1):
            P(x, g + 1, zt, 'candle', lit=True)
    for xf, xstack in zip(HALL_FIRES, (4, 10)):                 # fires on the back wall
        P(xf, g, 7, 'campfire')
        P(xf, g + 2, 7, 'polished_deepslate')                   # mantel
        for y in range(g + 3, top + 1):
            P(xf, y, 7, 'deepslate_bricks')                     # breast up to the stack
        if xf != xstack:                                        # corbel the flue over to
            P(xstack, top, 7, 'deepslate_bricks')               # the kit's stack
            P(xstack, top - 1, 7, 'deepslate_bricks')
        P(xf, g - 1, 6, 'polished_deepslate')                   # hearth stone
    for z in (3, 6):                                            # banners over the high table
        P(12, g + 5, z, K.BANNER, wall='+x')
    for x in (5, 9):                                            # and on the front wall
        P(x, g + 6, 2, K.BANNER, wall='-z')
    for xb in HALL_BEAMS:                                       # tie beams + chandeliers
        for z in zs:
            P(xb, top, z, 'dark_oak_log', axis='z')
        for z in (3, 6):
            P(xb, top - 1, z, 'chain')
            P(xb, top - 2, z, 'chain')
            P(xb, top - 3, z, 'lantern', hanging=True)
    info = dict(kind='great_hall', g=g, F=up, kit=kinfo, top=top, pt=pt,
                box=(cx0 + 1, cx0 + 13, cz0 + 1, cz0 + 8),
                ladders=[('bay -> gallery', (lx, lz), g, up)],
                slabs=[('gallery slab', bay, up, {(lx, lz)},
                        {at(xs, z) for z in zs if z not in (4, 5)}),
                       ('hall floor', inner, g, set(), set())],
                walks=[('door -> screens passage -> dais',
                        [(*at(x, 4), g) for x in range(2, d0)] +
                        [(*at(d0 - 1, 3), g), (*at(d0 - 1, 2), g), (*at(d0, 2), g + 1),
                         (*at(d1, 2), g + 1)])])
    room = [at(x, z) for x in (2, 3) for z in zs]
    worker(info, "Great hall: gallery worker's room", up, room, (lx, lz),
           [('bed', at(2, 3)), ('chest', at(2, 5)), ('barrel', at(2, 6)),
            ('crafting table', at(2, 2))],
           [("Worker's room: bed (set spawn)", pt(2, up + .6, 3.5), 'left'),
            ('Crafting table', pt(2, up + 1, 2), 'left'),
            ('Chest', pt(2, up + .9, 5), 'right'),
            ('Barrel + candle', pt(2, up + 1.2, 6), 'right'),
            ("Minstrels' gallery rail + lantern", pt(4, up + 1.2, 4), 'right'),
            ('Ladder up from the bay', pt(2, up - 1.5, 7), 'right'),
            ('2-block gallery slab', pt(3, up - 1, 2), 'left')],
           {'x': (cx0 + 2, cx0 + 4), 'z': (cz0 + 2, cz0 + 8), 'y': (up - 2, up + CLEAR - 1)})
    info['labels'] = [
        ("Worker's room on the gallery: bed, chest, barrel", pt(2, up + .6, 3.5), 'left'),
        ("Minstrels' gallery rail", pt(4, up + 1, 3), 'left'),
        ('2-block gallery slab (g+4, g+5)', pt(3, up - 1, 2), 'left'),
        ('Buttery: cask rack, chest', pt(2, g + 1.5, 2), 'left'),
        ('Screen, open at the passage', pt(4, g + 2, 2), 'left'),
        ('Ladder in the bay', pt(2, g + 2.5, 7), 'left'),
        ('Long tables with benches', pt(7, g + .5, 3), 'right'),
        ('Fireplace under the chimney stack', pt(10, g + .5, 7), 'right'),
        ('High table on a 1-block dais', pt(11, g + 1.5, 4), 'right'),
        ('Banners over the high table', pt(12, g + 5, 3), 'right'),
        ('Chandelier: lanterns on chains from a tie beam', pt(9, top - 2.6, 3), 'right'),
    ]
    return info


# ================================================================ wall towers
def corner_tower(w, cx0, cz0, g, p, n=K.TOWER_STOREYS):
    """kit.corner_tower at the front-left corner of ward cell (cx0, cz0),
    with curtain stubs on both sides (so the walk and lobby doors connect).
    Ground = store, storey 1 (walk level = wall walk g + 6) = guard post /
    WORKER'S BUNK; the kit's ladder is carried on through the deck slab."""
    at = A(cx0, cz0)
    box = K.corner_box(cx0, cz0, 'front', 'start')
    for side in ('front', 'left'):
        K.curtain(w, cx0, cz0, g, p, side, u0=0, u1=8, skip=[box])
    kinfo = K.corner_tower(w, [(cx0, cz0, 'front', 'start', g), (cx0, cz0, 'left', 'start', g)],
                           p, n=n)
    K.weather(w)
    x0, x1, z0, z1 = box
    inner = [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)]
    floor2(w, inner, g, GROUND)
    top = kinfo['top']
    deck = top + 1
    col = at(*CORNER_LADDER)
    ladder(w, col, g, deck - 1, '-z')

    def P(x, y, z, name, **kw):
        X, Z = at(x, z)
        w.put(X, y, Z, name, **kw)

    def pt(x, y, z):
        return (cx0 + x + .5, y, cz0 + z + .5)

    # ground: store
    for x, z in ((-3, -3), (-2, -3), (-3, -2)):
        P(x, g, z, 'barrel')
        P(x, g + 1, z, 'barrel')
    P(-3, g, 0, 'chest', facing='+x')
    P(-3, g, 1, 'chest', facing='+x')
    P(-1, g, -3, 'hay_block')
    lantern(w, *at(-1, -1)[:1], g + CLEAR - 1, at(-1, -1)[1])
    # storey 1: worker's bunk
    up = g + STOREY
    w.bed(*at(-2, -3)[:1], up, at(-2, -3)[1], WORKER_BED, '-x')  # head in the corner
    P(-3, up, -1, 'chest', facing='+x')
    P(-3, up, 0, 'barrel')
    P(-3, up + 1, 0, 'candle', lit=True)
    P(-1, up, -3, 'crafting_table')
    lantern(w, *at(-1, -1)[:1], up + CLEAR - 1, at(-1, -1)[1])
    floors = [g + STOREY * k for k in range(1, n + 1)]
    info = dict(kind='corner_tower', g=g, F=up, kit=kinfo, box=box, pt=pt, top=top,
                ladders=[(f'ground -> deck ({n} slabs)', col, g, deck)],
                slabs=[(f'floor g+{F - g}', inner, F, {col}, set()) for F in floors] +
                      [('ground floor', inner, g, set(), set())],
                walks=[])
    worker(info, "Corner tower: worker's bunk", up, inner, at(1, 1),
           [('bed', at(-2, -3)), ('chest', at(-3, -1)), ('barrel', at(-3, 0)),
            ('crafting table', at(-1, -3)), ('ladder', col)],
           [("Worker's bunk: bed (set spawn)", pt(-2.5, up + .6, -3), 'left'),
            ('Chest', pt(-3, up + .9, -1), 'left'),
            ('Barrel + candle', pt(-3, up + 1.2, 0), 'left'),
            ('Crafting table', pt(-1, up + 1, -3), 'right'),
            ('Lantern', pt(-1, up + 3.3, -1), 'right'),
            ('Ladder to the deck', pt(1, up + 2, -3), 'right'),
            ('Way in from both walk doors (walls cut away)', pt(1, up, 1), 'right')],
           {'x': (x0, x1 - 1), 'z': (z0, z1 - 1), 'y': (up - 2, up + CLEAR - 1)},
           cam='back-right')
    info['labels'] = [
        ("Worker's bunk (storey 1 = wall-walk level)", pt(-2.5, up + .6, -3), 'left'),
        ('Chest, barrel + candle', pt(-3, up + 1, -1), 'left'),
        ('2-block floor (g+4, g+5)', pt(-3, up - 1, -1), 'left'),
        ('Ground: store (barrels, chests, hay)', pt(-3, g + 1.5, -2), 'left'),
        ('Ladder in the outer corner', pt(1, g + 2, -3), 'right'),
        ('Hatch through the deck slab', pt(1, deck - 1, -3), 'right'),
        ('Way in from both walk doors (g+6, cut away)', pt(1, up, 1), 'right'),
        ('Way in from the ground door (cut away)', pt(1, g, 1), 'right'),
    ]
    return info


def interval_tower(w, cx0, cz0, g, p):
    """kit.interval_tower on the seam after cell (cx0, cz0) (front side), with
    curtain stubs on both sides. Ground = small store, storey 1 = tiny
    WORKER'S BUNK ROOM; ladder (kit) carried on through the deck slab."""
    at = A(cx0, cz0)
    box = K.interval_box(cx0, cz0, 'front')
    K.curtain(w, cx0, cz0, g, p, 'front', u0=8, u1=15, skip=[box])
    K.curtain(w, cx0 + K.MOD_N, cz0, g, p, 'front', u0=0, u1=7, skip=[box])
    kinfo = K.interval_tower(w, cx0, cz0, 'front', g, p)
    K.weather(w)
    x0, x1, z0, z1 = box
    inner = [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)]
    floor2(w, inner, g, GROUND)
    top = kinfo['top']
    deck = top + 1
    col = at(*INTERVAL_LADDER)
    ladder(w, col, g, deck - 1, '-z')

    def P(x, y, z, name, **kw):
        X, Z = at(x, z)
        w.put(X, y, Z, name, **kw)

    def pt(x, y, z):
        return (cx0 + x + .5, y, cz0 + z + .5)

    # ground: small store
    P(15, g, -2, 'barrel')
    P(15, g + 1, -2, 'barrel')
    P(16, g, -2, 'barrel')
    P(15, g, -1, 'chest', facing='+x')
    P(15, g, 0, 'hay_block')
    lantern(w, *at(16, 0)[:1], g + CLEAR - 1, at(16, 0)[1])
    # storey 1: bunk room
    up = g + STOREY
    w.bed(*at(15, -1)[:1], up, at(15, -1)[1], WORKER_BED, '-z')
    P(16, up, -2, 'chest', facing='+z')
    P(15, up, 0, 'barrel')
    P(15, up + 1, 0, 'candle', lit=True)
    lantern(w, *at(16, -1)[:1], up + CLEAR - 1, at(16, -1)[1])
    floors = [g + STOREY * k for k in range(1, kinfo['n'] + 1)]
    info = dict(kind='interval_tower', g=g, F=up, kit=kinfo, box=box, pt=pt, top=top,
                ladders=[('ground -> deck', col, g, deck)],
                slabs=[(f'floor g+{F - g}', inner, F, {col}, set()) for F in floors] +
                      [('ground floor', inner, g, set(), set())],
                walks=[])
    worker(info, "Interval tower: worker's bunk", up, inner, at(15, 1),
           [('bed', at(15, -1)), ('chest', at(16, -2)), ('barrel', at(15, 0)),
            ('ladder', col)],
           [("Worker's bunk: bed (set spawn)", pt(15, up + .6, -1.5), 'left'),
            ('Barrel + candle', pt(15, up + 1.2, 0), 'left'),
            ('Chest', pt(16, up + .9, -2), 'right'),
            ('Lantern', pt(16, up + 3.3, -1), 'right'),
            ('Ladder to the deck', pt(17, up + 2, -2), 'right'),
            ('Way in from the walk doors (cut away)', pt(17, up, 1), 'right')],
           {'x': (x0, x1 - 1), 'z': (z0, z1 - 1), 'y': (up - 2, up + CLEAR - 1)},
           cam='back-right')
    info['labels'] = [
        ("Worker's bunk room: bed, chest, barrel", pt(15, up + .6, -1.5), 'left'),
        ('2-block floor (g+4, g+5)', pt(15, up - 1, 1), 'left'),
        ('Ground: small store', pt(15, g + 1.5, -2), 'left'),
        ('Ladder (kit) through both slabs', pt(17, g + 2, -2), 'right'),
        ('Hatch through the deck slab', pt(17, deck - 1, -2), 'right'),
        ('Walk door (left side; right one cut away)', pt(14, up + 1.5, 1.5), 'right'),
        ('Way in from the ground door (cut away)', pt(16, g, 1), 'right'),
    ]
    return info


# ================================================================ chapel
def chapel(w, cx0, cz0, g, p):
    """kit.chapel fitted out. Nave: altar on a step at the far end with
    candles, lectern, pews (spruce stairs) with a centre aisle. Bell tower:
    door from the nave; ground = vestry, storey 1 = PRIEST'S / WORKER'S
    CELL, storey 2 = bell stage with the bell; ladder up through the slabs."""
    at = A(cx0, cz0)
    kinfo = K.chapel(w, cx0, cz0, g, p)
    K.weather(w)

    def P(x, y, z, name, **kw):
        X, Z = at(x, z)
        w.put(X, y, Z, name, **kw)

    def pt(x, y, z):
        return (cx0 + x + .5, y, cz0 + z + .5)

    # ---- nave, interior x 2..6, z 4..13
    nave = [at(x, z) for x in range(2, 7) for z in range(4, 14)]
    for x, z in nave:                   # open to the roof: drop the shell's 1-row cap
        w.remove(x, g + K.NAVE[2] - 1, z)
    floor2(w, nave, g, GROUND)
    for z in range(4, CH_STEP_Z[0]):
        P(4, g, z, 'red_carpet')                                # aisle
    for z in CH_STEP_Z:                                         # altar step, 1 high
        for x in range(2, 7):
            P(x, g, z, 'polished_andesite')
    P(4, g + 1, 13, 'chiseled_stone_bricks')                    # altar
    P(4, g + 2, 13, 'candle', lit=True)
    for x in (3, 5):
        P(x, g + 1, 13, 'candle', lit=True)
    P(4, g + 3, 13, K.BANNER, wall='+z')
    P(5, g + 1, 12, 'lectern')
    for z in CH_PEWS:
        for x in (2, 3, 5, 6):
            P(x, g, z, 'spruce_stairs', facing='-z')
    # door nave -> tower (through the nave wall x 7 and the tower's west face x 8)
    for x in (7, 8):
        X, Z = at(x, CH_DOOR_Z)
        w.clear(X, g, Z, X, g + 1, Z)
    X, Z = at(8, CH_DOOR_Z)
    w.door(X, g, Z, K.DOOR, facing='-x', hinge='left')
    # ---- tower
    cells = chamfered(cx0 + 8, cx0 + 14, cz0 + 1, cz0 + 7, K.CHAPEL_CH)
    inner = sorted(set(cells) - set(ring(cells)))
    floor2(w, inner, g, GROUND)
    col = at(*CH_LADDER)
    bell_floor = g + STOREY * (K.CHAPEL_STOREYS - 1)
    ladder(w, col, g, bell_floor - 1, '+z')
    up = g + STOREY
    # vestry (ground)
    P(13, g, 3, 'chest', facing='-x')
    P(13, g, 5, 'barrel')
    P(12, g, 6, 'armor_stand', facing='-z')                     # vestments
    P(11, g, 6, 'spruce_stairs', facing='+z')                   # bench
    lantern(w, *at(11, 4)[:1], g + CLEAR - 1, at(11, 4)[1])
    # priest's / worker's cell (storey 1)
    w.bed(*at(9, 4)[:1], up, at(9, 4)[1], WORKER_BED, '-z')     # head at z 3
    P(9, up, 5, 'chest', facing='+x')
    P(13, up, 3, 'crafting_table')
    P(12, up, 6, 'barrel')
    P(12, up + 1, 6, 'candle', lit=True)
    lantern(w, *at(11, 4)[:1], up + CLEAR - 1, at(11, 4)[1])
    # bell stage
    bx, bz = at(*CH_BELL)
    w.put(bx, bell_floor + CLEAR - 1, bz, 'bell', axis='x')
    floors = [g + STOREY * k for k in range(1, K.CHAPEL_STOREYS + 1)]
    info = dict(kind='chapel', g=g, F=up, kit=kinfo, pt=pt, bell_floor=bell_floor,
                box=(cx0 + 1, cx0 + 14, cz0 + 1, cz0 + 14), tower=inner, nave=nave,
                ladders=[('vestry -> cell -> bell stage', col, g, bell_floor)],
                slabs=[(f'tower floor g+{F - g}', inner, F,
                        {col} if F <= bell_floor else set(), set()) for F in floors] +
                      [('nave + tower ground floor', nave + inner, g, set(), set())],
                walks=[('nave door -> aisle -> altar step',
                        [(*at(4, z), g) for z in range(4, CH_STEP_Z[0])] +
                        [(*at(4, CH_STEP_Z[0]), g + 1)]),
                       ('nave -> tower door -> vestry',
                        [(*at(6, CH_DOOR_Z + 1), g), (*at(6, CH_DOOR_Z), g)])])
    worker(info, "Chapel tower: priest's cell", up, inner, col,
           [('bed', at(9, 3)), ('chest', at(9, 5)), ('crafting table', at(13, 3)),
            ('barrel', at(12, 6))],
           [("Priest's / worker's cell: bed (set spawn)", pt(9, up + .6, 3.5), 'left'),
            ('Chest', pt(9, up + .9, 5), 'left'),
            ('Crafting table', pt(13, up + 1, 3), 'right'),
            ('Barrel + candle', pt(12, up + 1.2, 6), 'right'),
            ('Ladder through the 2-block floors', pt(10, up + 2, 6), 'right'),
            ('Lantern', pt(11, up + 3.3, 4), 'right')],
           {'x': (cx0 + 9, cx0 + 14), 'z': (cz0 + 3, cz0 + 7), 'y': (up - 2, up + CLEAR - 1)})
    info['labels'] = [
        ('Altar on a step, candles, banner', pt(4, g + 1.5, 13), 'left'),
        ('Lectern', pt(5, g + 1.5, 12), 'left'),
        ('Pews (spruce stairs), centre aisle', pt(2, g + .5, 8), 'left'),
        ('Door nave -> tower', pt(7, g + 1, CH_DOOR_Z), 'left'),
        ('Bell stage: bell under the deck slab', pt(11, bell_floor + 3.4, 4), 'right'),
        ("Priest's / worker's cell: bed, chest, table", pt(9, up + .6, 3.5), 'right'),
        ('Vestry: chest, barrel, vestment stand', pt(12, g + 1.5, 6), 'right'),
        ('Ladder through the 2-block floors', pt(10, g + 8.5, 6), 'right'),
        ('2-block floors (g+4..5, g+10..11, g+16..17)', pt(13, up - 1, 4), 'right'),
    ]
    return info


BUILDERS = dict(gatehouse=gatehouse, great_hall=great_hall, corner_tower=corner_tower,
                interval_tower=interval_tower, chapel=chapel)


# ================================================================ checks
def check(w, info):
    """Ladders, slabs, walked steps and worker rooms of one fitted module.
    Returns (report lines, failures)."""
    lines, bad = [f'{info["kind"]}:'], []
    for name, col, y0, y1 in info['ladders']:
        ln, b = I.check_ladder(w, col, y0, y1, name)
        lines += ln
        bad += b
    for name, cells, F, openings, walls in info['slabs']:
        ln, b = I.check_slabs(w, cells, F, name, openings=openings, walls_below=walls)
        lines += ln
        bad += b
    for name, path in info['walks']:
        ln, b = I.check_walk(w, path, name)
        lines += ln
        bad += b
    for wr in info.get('workers', []):
        ln, b = check_room(w, wr['name'], wr['cells'], wr['F'], wr['entry'], wr['targets'])
        lines += ln
        bad += b
    if 'guard' in info:
        gd = info['guard']
        ln, b = check_room(w, 'Gatehouse: guardroom', gd['cells'], info['g'], gd['entry'],
                           gd['targets'])
        lines += ln
        bad += b
    lines.append('  RESULT: ' + ('PASS' if not bad else 'FAIL'))
    lines += ['    ' + b for b in bad]
    return lines, bad
