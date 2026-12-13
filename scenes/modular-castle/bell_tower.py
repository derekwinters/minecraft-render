"""Larger bell tower with an enchanting room at the top: builder module.

USER request: "a larger bell tower option that could fit a full
enchantment room setup inside at the top ... amethyst or purple stained
glass ... diorite and purple glass with amethyst accents".

The EXTERIOR belongs to the exterior (catalogue) thread. The shell built
here is a STAND-IN, a PROPOSAL for that thread: every SHELL_* constant is
ESTIMATE. The interior follows the storey standard of catalog.md (storey 6
= 2-block slab + 4 clear rows).

    import bell_tower as B
    info = B.bell_tower(w, x0, z0, g)
    print('\\n'.join(B.check(w, info)))
    print('\\n'.join(B.check_enchanting(w, info)))

Local coordinates: lx, lz 0..SHELL_W-1 across the footprint from its
front-left corner (x0, z0); world x = x0 + lx, z = z0 + lz. The interior
is the footprint minus its edge ring (1-block walls).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import interiors as I                        # noqa: E402
import kit as K                              # noqa: E402
from blockrender.world import chamfered, ring  # noqa: E402

# ---------------------------------------------------------------- stand-in shell (PROPOSAL for the exterior thread)
SHELL_W = 11                # ESTIMATE (proposal): octagon 11 x 11 ...
SHELL_CH = 3                # ESTIMATE (proposal): ... with 3-block chamfers
SHELL_STOREYS = 4           # ESTIMATE (proposal): 4 storeys of 6 = 24 wall rows
SHELL_H = SHELL_STOREYS * K.STOREY
SHELL_WALL = 'polished_diorite'      # USER (material wish): diorite walls
SHELL_BASE = 'stone_bricks'          # ESTIMATE: 2-row stone-brick base course
SHELL_BASE_ROWS = 2
SHELL_GLASS = 'glass_pane'           # lower storeys: clear panes
SHELL_PURPLE = 'purple_stained_glass_pane'   # USER (material wish): enchanting-room glass
SHELL_ACCENT = 'amethyst_block'      # USER (material wish): amethyst accents
LANTERN = (3, 7)            # ESTIMATE: open belfry lantern, 5 x 5 (lx, lz 3..7) on the deck
LANTERN_POST_H = 5          # ESTIMATE: corner posts, deck + 0 .. + 4
SPIRE_STAGES = ((2, 8, 2, 2), (3, 7, 1, 3), (4, 6, 0, 3))   # ESTIMATE: (lo, hi, chamfer, rows)
DOOR_FACE = 'left'          # ESTIMATE: door on the -x face, towards the chapel nave

# ---------------------------------------------------------------- storeys (catalog standard)
ROOMS = ['vestry', 'library', 'ringers', 'enchanting']
ROOM_NAMES = dict(vestry='Vestry / entrance', library='Library / archive',
                  ringers="Bell-ringers' room / store", enchanting='Enchanting room')
# slab build-up per walking level (lower layer, upper layer); deck = roof of the
# enchanting room and floor of the belfry
SLAB_MAT = {0: ('stone', 'smooth_stone'), 1: ('dark_oak_planks', 'spruce_planks'),
            2: ('dark_oak_planks', 'spruce_planks'), 3: ('dark_oak_planks', 'dark_oak_planks'),
            4: ('dark_oak_planks', 'stone_bricks')}
BEAM_EVERY = 2              # ESTIMATE: dark oak beams across the span every 2nd row

# ---------------------------------------------------------------- stair (ESTIMATE)
# A stair hugging the octagon wall: one tread per cell round the interior's
# outer cells (32 cells), clockwise on the plan from the front-left. Found
# by search: every landing opens onto its floor, the door cell stays clear,
# the enchanting-room landing is at the front centre (outside the shelf ring).
CYCLE = [(3, 1), (4, 1), (5, 1), (6, 1), (7, 1), (7, 2), (8, 2), (8, 3),
         (9, 3), (9, 4), (9, 5), (9, 6), (9, 7), (8, 7), (8, 8), (7, 8),
         (7, 9), (6, 9), (5, 9), (4, 9), (3, 9), (3, 8), (2, 8), (2, 7),
         (1, 7), (1, 6), (1, 5), (1, 4), (1, 3), (2, 3), (2, 2), (3, 2)]
STAIR_START = 15            # ground landing at (7, 8)
STAIR_LANDINGS = (1, 1, 2)  # landing cells on the ground, library and ringers' floors

# ---------------------------------------------------------------- enchanting room (game rules)
TABLE = (5, 5)              # ESTIMATE: enchanting table at the centre
SHELF_R = 2                 # game rule: shelves sit 2 out from the table (5 x 5 ring) ...
SHELF_DY = (0, 1)           # ... at table level or one above, with air between
SHELF_GAP = (5, 3)          # ESTIMATE: entrance gap, front centre, facing the stair landing
SHELF_MAX = 15              # game rule: 15 shelves give the maximum (level 30)
ENCH_WIN = (4, 6)           # ESTIMATE: 3-wide purple windows on the 4 straight faces
ENCH_WIN_ROWS = (1, 3)      # ESTIMATE: floor + 1 .. + 3 (tall: 3 rows)


class BT:
    def __init__(self, x0, z0, g):
        self.x0, self.z0, self.g = x0, z0, g
        self.W = SHELL_W
        self.x1, self.z1 = x0 + SHELL_W - 1, z0 + SHELL_W - 1
        self.top = g + SHELL_H - 1
        self.floors = [K.floor_level(g, k) for k in range(SHELL_STOREYS)]   # rooms
        self.deck = K.floor_level(g, SHELL_STOREYS)                       # belfry deck walk
        cells = chamfered(0, SHELL_W - 1, 0, SHELL_W - 1, SHELL_CH)
        self.fp = set(cells)
        self.edge = set(ring(cells))
        self.inner = self.fp - self.edge

    def at(self, lx, y, lz):
        return (self.x0 + lx, y, self.z0 + lz)

    def W_(self, c):
        return (self.x0 + c[0], self.z0 + c[1])

    def L(self, x, z):
        return (x - self.x0, z - self.z0)


def _put(w, t, lx, y, lz, name, **kw):
    w.put(t.x0 + lx, y, t.z0 + lz, name, **kw)


def _face_cells(t):
    """Centre wall cell of each straight face and the axis of its pane."""
    m = SHELL_W // 2
    return {'front': ((m, 0), 'x'), 'back': ((m, SHELL_W - 1), 'x'),
            'left': ((0, m), 'z'), 'right': ((SHELL_W - 1, m), 'z')}


# ================================================================ shell (stand-in)
def shell(w, t):
    g = t.g
    for (lx, lz) in t.edge:
        for y in range(g, t.top + 1):
            _put(w, t, lx, y, lz, SHELL_BASE if y < g + SHELL_BASE_ROWS else SHELL_WALL)
    # door to the chapel side
    (dx, dz), _ = _face_cells(t)[DOOR_FACE]
    for y in (g, g + 1):
        w.remove(*t.at(dx, y, dz))
    w.door(t.x0 + dx, g, t.z0 + dz, K.DOOR, facing='-x')
    _put(w, t, dx, g + 2, dz, 'chiseled_stone_bricks')
    # windows: ground one row up (keeps the base course whole), storeys 1-2 at
    # floor + 1, + 2; enchanting room: tall purple windows
    for face, ((cx, cz), ax) in _face_cells(t).items():
        if face != DOOR_FACE:
            for y in (g + 2, g + 3):
                _put(w, t, cx, y, cz, SHELL_GLASS, axis=ax)
        for k in (1, 2):
            for y in (t.floors[k] + 1, t.floors[k] + 2):
                _put(w, t, cx, y, cz, SHELL_GLASS, axis=ax)
        F = t.floors[3]
        for i in range(ENCH_WIN[0], ENCH_WIN[1] + 1):
            wx, wz = (i, cz) if ax == 'x' else (cx, i)
            for y in range(F + ENCH_WIN_ROWS[0], F + ENCH_WIN_ROWS[1] + 1):
                _put(w, t, wx, y, wz, SHELL_PURPLE, axis=ax)
            _put(w, t, wx, F, wz, SHELL_ACCENT)                         # amethyst sill
            _put(w, t, wx, F + ENCH_WIN_ROWS[1] + 1, wz, SHELL_ACCENT)  # and head
    # amethyst panels on the four chamfer faces of the enchanting storey
    F = t.floors[3]
    for (lx, lz) in t.edge:
        if lx not in (0, SHELL_W - 1) and lz not in (0, SHELL_W - 1):
            for y in range(F + 1, F + 4):
                _put(w, t, lx, y, lz, SHELL_ACCENT)


def slabs(w, t):
    levels = t.floors + [t.deck]
    for k, F in enumerate(levels):
        lo, hi = SLAB_MAT[k]
        for (lx, lz) in t.inner:
            if lo == 'dark_oak_planks' and lz % BEAM_EVERY == 1:
                _put(w, t, lx, F - 2, lz, 'dark_oak_log', axis='x')
            else:
                _put(w, t, lx, F - 2, lz, lo)
            _put(w, t, lx, F - 1, lz, hi)


def belfry(w, t):
    """Open lantern on the deck: 4 corner posts, a ring beam, the bell on a
    timber beam, a slate skirt round the deck edge and a slate spire."""
    d = t.deck
    lo, hi = LANTERN
    # slate skirt: outer edge ring, then the next ring in, stairs facing in
    c = SHELL_W // 2
    for rng_cells, y in ((t.edge, d), (set(ring(chamfered(1, SHELL_W - 2, 1, SHELL_W - 2,
                                                             SHELL_CH - 1))), d + 1)):
        for (lx, lz) in rng_cells:
            ox, oz = lx - c, lz - c
            f = ('-x' if ox > 0 else '+x') if abs(ox) >= abs(oz) else ('-z' if oz > 0 else '+z')
            _put(w, t, lx, y, lz, K.ROOF, facing=f)
    # lantern posts and ring beam
    for (lx, lz) in ((lo, lo), (hi, lo), (lo, hi), (hi, hi)):
        for y in range(d, d + LANTERN_POST_H):
            _put(w, t, lx, y, lz, SHELL_WALL)
    yb = d + LANTERN_POST_H
    for lx in range(lo, hi + 1):
        for lz in range(lo, hi + 1):
            if lx in (lo, hi) or lz in (lo, hi):
                _put(w, t, lx, yb, lz, SHELL_WALL)
    for lx in range(lo + 1, hi):
        _put(w, t, lx, yb, c, 'dark_oak_log', axis='x')                 # bell beam
    _put(w, t, c, yb - 1, c, 'bell', axis='x')
    # slate spire, octagonal stages, chiseled + fence finial
    y = yb + 1
    for (a, b, ch, rows) in SPIRE_STAGES:
        for _ in range(rows):
            for (lx, lz) in chamfered(a, b, a, b, ch):
                _put(w, t, lx, y, lz, K.SLATE)
            y += 1
    _put(w, t, c, y, c, 'chiseled_stone_bricks')
    _put(w, t, c, y + 1, c, 'oak_fence')
    _put(w, t, c, y + 2, c, 'oak_fence')
    t.bell = (c, yb - 1, c)
    t.spire_top = y + 2


# ================================================================ stair
def stair(w, t):
    cyc = [t.W_(c) for c in CYCLE]
    path = I.stair_path(cyc, STAIR_START, STAIR_LANDINGS, t.floors)
    I.cut_stair(w, path, t.floors, I.MAT['tread'])
    return path


def room_cells(w, t, path, k):
    """Free floor cells on storey k: floor below, 2 air above, not a landing."""
    F = t.floors[k]
    land = set(I.landing(path, k))
    out = []
    for c in sorted(t.inner):
        x, z = t.W_(c)
        if (x, z) in land:
            continue
        if w.get(x, F - 1, z) is not None and w.get(x, F, z) is None and \
                w.get(x, F + 1, z) is None:
            out.append((x, z))
    return out


def rails(w, t, path):
    keep_clear = set()
    for dx in range(-SHELF_R, SHELF_R + 1):                 # shelf ring and inside it
        for dz in range(-SHELF_R, SHELF_R + 1):
            keep_clear.add(t.W_((TABLE[0] + dx, TABLE[1] + dz)))
    for k, F in enumerate(t.floors):
        room = [c for c in room_cells(w, t, path, k)
                if k < 3 or c not in keep_clear]
        mat = I.MAT['rail_stone'] if k == 0 else I.MAT['rail_wood']
        for (x, z) in I.rail_cells(w, path, k, F, room):
            w.put(x, F, z, mat)


# ================================================================ rooms
def _lantern(w, t, lx, F, lz):
    _put(w, t, lx, F + I.CLEAR - 1, lz, 'lantern', hanging=True)


def room_vestry(w, t, F):
    for lx in (3, 4):                                                    # vestment chests
        _put(w, t, lx, F, 1, 'chest', facing='+z')
    for lx in (6, 7):                                                    # vestment press
        for y in (F, F + 1):
            _put(w, t, lx, y, 1, 'spruce_planks')
            _put(w, t, lx, y, 2, 'spruce_trapdoor', open=True, facing='-z')
    for lz in (3, 4, 6, 7):                                              # bench along the wall
        _put(w, t, 9, F, lz, 'spruce_stairs', facing='+x')
    for lx in range(2, 7):                                               # runner from the door
        _put(w, t, lx, F, 5, 'red_carpet')
    _put(w, t, 9, F, 5, 'barrel')
    _put(w, t, 9, F + 1, 5, 'candle', lit=True)
    _lantern(w, t, 5, F, 5)


def room_library(w, t, F):
    for (lx, lz) in [(9, 3), (9, 4), (9, 6), (9, 7), (3, 1), (4, 1), (6, 1), (7, 1)]:
        for y in (F, F + 1, F + 2):                                      # bookshelves
            _put(w, t, lx, y, lz, 'bookshelf')
    _put(w, t, 5, F, 4, 'lectern')                                       # lectern
    for lx in (4, 5, 6):                                                 # reading desk
        _put(w, t, lx, F, 6, 'dark_oak_slab', half='top')
        _put(w, t, lx, F, 7, 'dark_oak_stairs', facing='+z')
    for lx in (4, 6):
        _put(w, t, lx, F + 1, 6, 'candle', lit=True)
    _put(w, t, 9, F, 5, 'chest', facing='-x')                            # archive chest
    _lantern(w, t, 5, F, 5)


def room_ringers(w, t, F):
    for lx in (4, 5, 6):                                                 # ringers' bench
        _put(w, t, lx, F, 9, 'spruce_stairs', facing='+z')
    for lz in (3, 4, 6, 7):                                              # stores
        _put(w, t, 9, F, lz, 'barrel')
        _put(w, t, 9, F + 1, lz, 'barrel')
    for (lx, lz) in [(8, 7), (8, 8), (7, 8)]:
        _put(w, t, lx, F, lz, 'hay_block')
    _put(w, t, 8, F + 1, 8, 'hay_block')
    for lx in (6, 7):
        _put(w, t, lx, F, 1, 'chest', facing='+z')
    _lantern(w, t, 4, F, 4)


def shelf_cells():
    """The 15 shelf cells: the 5 x 5 ring round the table minus the gap."""
    out = []
    for dx in range(-SHELF_R, SHELF_R + 1):
        for dz in range(-SHELF_R, SHELF_R + 1):
            if max(abs(dx), abs(dz)) == SHELF_R:
                c = (TABLE[0] + dx, TABLE[1] + dz)
                if c != SHELF_GAP:
                    out.append(c)
    return out


def room_enchanting(w, t, F):
    tx, tz = TABLE
    _put(w, t, tx, F, tz, 'enchanting_table')
    for (lx, lz) in shelf_cells():
        _put(w, t, lx, F, lz, 'bookshelf')                               # 15 at table level
    # on top of the ring (the upper shelf layer stays free of bookshelves:
    # 15 is already the maximum): candles on the corners, amethyst on the sides
    for dx in (-SHELF_R, SHELF_R):
        for dz in (-SHELF_R, SHELF_R):
            _put(w, t, tx + dx, F + 1, tz + dz, 'candle', lit=True)
    for (lx, lz) in [(tx - SHELF_R, tz), (tx + SHELF_R, tz), (tx, tz + SHELF_R)]:
        _put(w, t, lx, F + 1, lz, 'amethyst_cluster')
    for (lx, lz) in [(2, 2), (8, 2), (2, 8), (8, 8)]:                    # amethyst plinths
        if w.get(*t.at(lx, F, lz)) is None:
            _put(w, t, lx, F, lz, 'amethyst_block')
            _put(w, t, lx, F + 1, lz, 'amethyst_cluster')
    _put(w, t, 1, F, 5, 'lectern')
    _put(w, t, 9, F, 5, 'chest', facing='-x')                            # lapis chest
    _put(w, t, 5, F + I.CLEAR - 1, 7, 'lantern', hanging=True)


ROOM_FN = dict(vestry=room_vestry, library=room_library, ringers=room_ringers,
               enchanting=room_enchanting)


# ================================================================ whole tower
def bell_tower(w, x0, z0, g):
    t = BT(x0, z0, g)
    shell(w, t)
    slabs(w, t)
    belfry(w, t)
    path = stair(w, t)
    rails(w, t, path)
    for k, r in enumerate(ROOMS):
        ROOM_FN[r](w, t, t.floors[k])
    return dict(t=t, rooms=ROOMS, path=path)


def check(w, info):
    t = info['t']
    return I.check_stair(w, info['path'], t.floors, t.floors + [t.deck],
                         {t.W_(c) for c in t.inner}, set(),
                         f'bell tower ({SHELL_H}-row walls, {SHELL_STOREYS} storeys + deck)',
                         local=t.L)


def check_enchanting(w, info):
    """Game rules: a bookshelf counts if it is at (dx, dy, dz) from the table
    with max(|dx|, |dz|) == 2, dy in (0, 1), and the block halfway between
    (dx // 2, dy, dz // 2, rounded toward zero) is air. Asserts exactly 15
    valid shelves, every shelf of the ring valid, and air everywhere between
    the table and the ring. Returns report lines."""
    t = info['t']
    F = t.floors[3]
    tx, ty, tz = t.at(TABLE[0], F, TABLE[1])
    bad, valid, blocked = [], [], []
    assert w.get(tx, ty, tz).name == 'enchanting_table'
    for dy in SHELF_DY:
        for dx in range(-SHELF_R, SHELF_R + 1):
            for dz in range(-SHELF_R, SHELF_R + 1):
                if max(abs(dx), abs(dz)) != SHELF_R:
                    continue
                b = w.get(tx + dx, ty + dy, tz + dz)
                if b is None or b.name != 'bookshelf':
                    continue
                mid = (tx + int(dx / 2), ty + dy, tz + int(dz / 2))
                (valid if w.get(*mid) is None else blocked).append((dx, dy, dz))
    for dy in SHELF_DY:                                    # the 3 x 3 inside the ring
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) != (0, 0) and w.get(tx + dx, ty + dy, tz + dz) is not None:
                    bad.append(f'not air between table and shelves at {(dx, dy, dz)}')
    gx, gz = SHELF_GAP
    for y in (F, F + 1):
        if w.get(*t.at(gx, y, gz)) is not None:
            bad.append(f'entrance gap {SHELF_GAP} not open at y={y}')
    if len(valid) != SHELF_MAX:
        bad.append(f'{len(valid)} valid shelves, want exactly {SHELF_MAX}')
    if blocked:
        bad.append(f'blocked shelves {blocked}')
    land = I.landing(info['path'], 3)
    out = [f'Enchanting check: table at local {TABLE}, y={F} (g{F - t.g:+d}); '
           f'{len(valid)} valid bookshelves (dx, dy, dz): {sorted(valid)}',
           f'  air between table and every shelf: '
           f'{"yes" if not any("air" in b for b in bad) else "NO"}; entrance gap {SHELF_GAP}; '
           f'stair lands at {[t.L(*c) for c in land]} outside the ring',
           'RESULT: ' + ('PASS' if not bad else 'FAIL')] + ['  ' + b for b in bad]
    if bad:
        print('\n'.join(out))
        raise AssertionError('enchanting check failed')
    return out


def cut_open(w, t):
    """For cutaways: remove the near half of the walls (edge cells with
    lx + lz <= SHELL_W - 1: the front, front-left and left faces; the door
    stays as a marker), the near half of the slate skirt round the deck and
    the near lantern post and ring beam, which would hide the bell."""
    skirt = set(ring(chamfered(1, SHELL_W - 2, 1, SHELL_W - 2, SHELL_CH - 1)))
    for (lx, lz) in t.fp:
        if lx + lz > SHELL_W - 1:
            continue
        for y in range(t.g, t.deck + 2):
            b = w.get(*t.at(lx, y, lz))
            if b is None:
                continue
            if 'door' in b.name or b.name == 'chiseled_stone_bricks':
                continue                                     # keep the doorway as a marker
            if (lx, lz) in t.edge or ((lx, lz) in skirt and b.name == K.ROOF):
                w.remove(*t.at(lx, y, lz))
    lo = LANTERN[0]                                          # near lantern post: shows the bell
    for y in range(t.deck, t.deck + LANTERN_POST_H):
        w.remove(*t.at(lo, y, lo))
    yb = t.deck + LANTERN_POST_H                             # and the near ring beam
    for lx in range(lo, LANTERN[1] + 1):
        for lz in range(lo, LANTERN[1] + 1):
            if (lx == lo or lz == lo) and w.get(*t.at(lx, yb, lz)) is not None:
                w.remove(*t.at(lx, yb, lz))
