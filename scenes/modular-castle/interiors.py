"""Tower-house interiors: builder module (no renders here).

Fits out the concept-6 tower house (8 x 10 footprint, 1-block walls, so a
6 x 8 interior) with 2-block-thick floors, a stone newel stair, a stacked
fireplace and furnished rooms. Other scenes import it:

    import interiors as I
    info = I.tower_house(w, x0, z0, g, I.TALL_H)     # or I.SHORT_H
    print('\\n'.join(I.check(w, info)))

Vertical standard (all ESTIMATE, proposed for the user to confirm):
storey k walks at g + STOREY*k; its floor is SLAB = 2 solid blocks at
y = F-2 (lower, structural, seen as the ceiling below) and F-1 (walking
finish), leaving HEAD = 4 blocks clear. The top two wall rows are the
garret floor under the roof.

Local interior coordinates used below: ix 0..5 (left -> right), iz 0..7
(front -> back). World x = x0 + 1 + ix, z = z0 + 1 + iz. Ranges inclusive.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import castle_site as S                      # noqa: E402
import concept6_tower_house_cluster as C6    # noqa: E402
import tower_house_materials as R1           # noqa: E402  zone / mix helpers

# ---------------------------------------------------------------- vertical standard (ESTIMATE)
STOREY = 6                  # ESTIMATE: floor-to-floor height
SLAB = 2                    # USER: every floor is 2 blocks thick
HEAD = STOREY - SLAB        # 4 clear blocks of headroom per storey
TALL_H = 24                 # ESTIMATE: tall tower wall height = ground + 3 storeys + garret floor
SHORT_H = 18                # ESTIMATE: short tower = ground + 2 storeys + garret floor
TW, TD = C6.TW, C6.TD       # ESTIMATE (concept 6): 8 x 10 exterior footprint
IW, ID = TW - 2, TD - 2     # 6 x 8 interior
ROOF_AXIS = 'z'             # ESTIMATE: ridge front-to-back, gables on front and back

# ---------------------------------------------------------------- newel stair (ESTIMATE)
# 3x3 in the back-right corner, newel post in the middle, 8 ring cells
# walked anticlockwise seen from above (front -> right -> back -> left).
NEWEL = (4, 6)
RING = [(3, 5), (4, 5), (5, 5), (5, 6), (5, 7), (4, 7), (3, 7), (3, 6)]
STAIR_STEPS = STOREY - 1    # 5 treads per storey, the 6th rise lands on the floor
STAIR_START = 2             # ESTIMATE: ring index of the ground-floor landing (front-right)
# Landing length (ring cells at floor level) per storey from the ground up.
# A plain 8-cell ring advances 6 cells per storey, so every 4th landing falls
# in the back corner behind the newel, with no way into the room; the top
# storey of the tall tower takes a 3-cell landing to come round to the room
# side. Found by search; checked by check().
STAIR_LANDINGS = {3: (1, 1, 1), 2: (1, 1)}   # keyed by number of storeys below the garret
STAIR_LANDINGS[4] = (1, 1, 1, 3)
# (5, 5)'s own room cell (5, 4) is boxed in by the chimney breast, so the
# rail also stays open at (4, 4) beside it.
ROOM_SIDE = {(3, 5): [(2, 5), (3, 4)], (4, 5): [(4, 4)], (5, 5): [(5, 4), (4, 4)],
             (3, 7): [(2, 7)], (3, 6): [(2, 6)]}   # ring cell -> room cells beside it
BORDER = [(2, 5), (2, 6), (2, 7), (3, 4), (4, 4), (5, 4)]   # guard-rail line

# ---------------------------------------------------------------- chimney (ESTIMATE)
BREAST_X = 5                # chimney breast against the right wall ...
BREAST_Z = (1, 3)           # ... 3 wide (iz 1..3) x 1 deep
HEARTH_Z = 2                # fire opening in the middle of the breast
STACK_ABOVE_RIDGE = -1      # ESTIMATE: stack top relative to the ridge

# ---------------------------------------------------------------- windows (ESTIMATE)
# (face, local index along the face). Front/back index = ix, left/right = iz.
WINDOWS = [('front', 1), ('front', 4), ('left', 3), ('right', 4), ('back', 1)]
SLITS = [('front', 4), ('left', 3), ('right', 4)]       # ground floor store
GABLE_WINDOWS = (2, 3)      # garret: 2x2 window in each gable (ix)

# ---------------------------------------------------------------- materials
MAT = dict(
    body=R1.STONE_MIX,                    # ESTIMATE: 70 / 18 / 12 stone, cracked, mossy
    base='deepslate_bricks',              # base course, 2 rows
    band='deepslate_bricks',              # flush band at each upper floor (slab finish row)
    trim='polished_diorite',              # turrets, wall head, gable coping, lintels
    roof='deepslate_tile_stairs', slate='deepslate_tiles',
    ground_floor=('stone', 'smooth_stone'),            # (lower, upper) layers
    stone_slab=('stone_bricks', 'smooth_stone'),       # storey 1: fire-proof vault over the store
    timber_slab=('dark_oak_planks', 'spruce_planks'),  # storeys 2+ and the garret
    beam='dark_oak_log',                  # beams in the lower layer, across the 6-wide span
    newel='stone_bricks', tread='stone_brick_stairs',
    breast='deepslate_bricks', mantel='polished_deepslate', hearth='polished_deepslate',
    rail_stone='stone_brick_wall', rail_wood='spruce_fence',
)
BEAM_EVERY = 2              # ESTIMATE: a beam row every 2 blocks (iz 1, 3, 5, 7)

ROOMS_TALL = ['store', 'hall', 'chamber', 'study', 'garret']
ROOMS_SHORT = ['store', 'hall', 'chamber', 'garret']
ROOM_NAMES = dict(store='Store', hall='Hall', chamber="Lord's chamber",
                  study='Study / armoury', garret='Garret (bunks)')


# ================================================================ helpers
class T:
    """Tower frame: local <-> world coordinates and the key heights."""

    def __init__(self, x0, z0, g, h):
        self.x0, self.z0, self.g, self.h = x0, z0, g, h
        self.x1, self.z1 = x0 + TW - 1, z0 + TD - 1
        self.top = g + h - 1
        self.n = h // STOREY                     # storeys below the garret
        self.floors = [g + STOREY * k for k in range(self.n + 1)]   # last = garret

    def X(self, ix):
        return self.x0 + 1 + ix

    def Z(self, iz):
        return self.z0 + 1 + iz

    def at(self, ix, y, iz):
        return (self.X(ix), y, self.Z(iz))


def _put(w, t, ix, y, iz, name, **kw):
    w.put(t.X(ix), y, t.Z(iz), name, **kw)


def _dir(a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    return {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(dx, dz)]


def _solid_full(w, p):
    from blockrender import material
    b = w.blocks.get(p)
    if b is None:
        return False
    m = material(b.name)
    return m.opaque and b.get('shape', m.shape) == 'full'


# ================================================================ shell
def _paint(w, t, ridge_y):
    """Stone-mix body; deepslate base course and floor bands; diorite
    turrets, wall head and gable coping."""
    td = dict(x0=t.x0, x1=t.x1, z0=t.z0, z1=t.z1, g=t.g, h=t.h, top=t.top,
              ridge_y=ridge_y, wall='polished_diorite')
    zones = R1._zones(w, td)
    for (x, y, z), zone in zones.items():
        perim = x in (t.x0, t.x1) or z in (t.z0, t.z1)
        if zone == 'turret':
            continue                                    # stays diorite
        if zone == 'gable' and (x, y + 1, z) not in zones:
            continue                                    # coping stays diorite
        if zone == 'body' and y == t.top and perim:
            continue                                    # wall head stays diorite
        w.put(x, y, z, R1._pick(MAT['body'], (x, y, z), 'int'))
    for x in range(t.x0, t.x1 + 1):
        for z in range(t.z0, t.z1 + 1):
            if not (x in (t.x0, t.x1) or z in (t.z0, t.z1)):
                continue
            rows = [t.g, t.g + 1] + [f - 1 for f in t.floors[1:-1]]
            for y in rows:
                b = w.get(x, y, z)
                if b is not None and 'door' not in b.name:
                    w.put(x, y, z, MAT['base'] if y < t.g + 2 else MAT['band'])


def _hollow_roof(w, t):
    """Concept 6's roof is a solid wedge; clear it to a 1-block slate shell
    so the garret has room under it (axis 'z': courses step in along x)."""
    i, y = 0, t.top + 1
    while t.x0 + i <= t.x1 - i:
        l, r = t.x0 + i, t.x1 - i
        for yy in (y + 2 * i, y + 2 * i + 1):
            if r - l >= 2:
                w.clear(l + 1, yy, t.z0 + 1, r - 1, yy, t.z1 - 1)
        i += 1


def shell(w, x0, z0, g, h):
    """Concept-6 exterior (no windows, no back-gable chimney), repainted,
    hollow roof. Returns (T, ridge_y)."""
    t = T(x0, z0, g, h)
    p = dict(C6.PALETTE, harl='polished_diorite', base='polished_diorite',
             roof=MAT['roof'], slate=MAT['slate'], paint=None)
    ridge_y = C6.tower_house(w, x0, z0, g, h, ROOF_AXIS, p, windows=False, chimney=False)
    _paint(w, t, ridge_y)
    _hollow_roof(w, t)
    return t, ridge_y


# ================================================================ floors
def slabs(w, t):
    """Every floor 2 solid blocks thick across the whole interior."""
    for k, F in enumerate(t.floors):
        lo, hi = (MAT['ground_floor'] if k == 0 else
                  MAT['stone_slab'] if k == 1 else MAT['timber_slab'])
        for ix in range(IW):
            for iz in range(ID):
                beam = k >= 2 and iz % BEAM_EVERY == 1
                if beam:
                    _put(w, t, ix, F - 2, iz, MAT['beam'], axis='x')
                else:
                    _put(w, t, ix, F - 2, iz, lo)
                _put(w, t, ix, F - 1, iz, hi)


# ================================================================ stair
def stair_path(t):
    """[(ring cell, walking surface y, kind)] from the ground to the garret.
    kind: 'land<k>' (landing cell on storey k) or 'step'."""
    lands = STAIR_LANDINGS[t.n]
    out, i, s = [], STAIR_START, t.g
    for k, ln in enumerate(lands):
        for _ in range(ln):
            out.append((RING[i % 8], s, f'land{k}'))
            i += 1
        for _ in range(STAIR_STEPS):
            s += 1
            out.append((RING[i % 8], s, 'step'))
            i += 1
        s += 1
    out.append((RING[i % 8], s, f'land{t.n}'))
    return out


def stair(w, t):
    """Newel post, treads, headroom cut through the slabs, guard rails.
    Returns the path."""
    path = stair_path(t)
    nx, nz = NEWEL
    for y in range(t.g - 1, t.top + 1):
        _put(w, t, nx, y, nz, MAT['newel'])
    _put(w, t, nx, t.top + 1, nz, MAT['rail_stone'])          # post end in the garret
    for (c, s, kind), nxt in zip(path, path[1:] + [None]):
        if kind == 'step':
            _put(w, t, c[0], s - 1, c[1], MAT['tread'], facing=_dir(c, nxt[0]))
    for (c, s, kind) in path:                                  # 2 blocks headroom everywhere
        for y in (s, s + 1):
            b = w.get(*t.at(c[0], y, c[1]))
            if b is not None and b.name != MAT['tread']:
                w.remove(*t.at(c[0], y, c[1]))
    # tidy the opening: where the headroom cut took only one layer of a slab,
    # take the other too (unless something stands on it), so the floor is
    # either 2 blocks thick or open - never a 1-block shelf
    support = {(c, s - 1) for (c, s, kind) in path}
    for F in t.floors[1:]:
        for c in RING:
            have = [y for y in (F - 2, F - 1) if w.get(*t.at(c[0], y, c[1])) is not None]
            if len(have) == 1 and (c, have[0]) not in support:
                b = w.get(*t.at(c[0], have[0], c[1]))
                if b.name != MAT['tread']:
                    w.remove(*t.at(c[0], have[0], c[1]))
    # guard rails on the floor side: the border line, open beside the landing
    for k, F in enumerate(t.floors):
        land = [c for (c, s, kind) in path if kind == f'land{k}']
        exits = {e for c in land for e in ROOM_SIDE.get(c, [])}
        if k == t.n:
            _garret_rail(w, t, path, F, land)
            continue
        rail = MAT['rail_stone'] if k == 0 else MAT['rail_wood']
        for (ix, iz) in BORDER:
            if (ix, iz) not in exits:
                _put(w, t, ix, F, iz, rail)
    return path


def _garret_rail(w, t, path, F, land):
    """Garret: rails on the floor cells round the hole the last flight comes
    up through, leaving the landing and its way out free."""
    hole = {(c[0], c[1]) for c in RING if w.get(*t.at(c[0], F - 1, c[1])) is None}
    for c in RING:
        if c in land or c in hole:
            continue
        near = any((c[0] + dx, c[1] + dz) in hole for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if near:
            _put(w, t, c[0], F, c[1], MAT['rail_wood'])
    for (ix, iz) in BORDER:
        if any((ix + dx, iz + dz) in hole for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            _put(w, t, ix, F, iz, MAT['rail_wood'])


# ================================================================ chimney
def chimney(w, t, ridge_y, hearths):
    """Deepslate breast up every storey, fire openings on `hearths` (storey
    indices), stack through the right roof slope."""
    z0, z1 = BREAST_Z
    stack_top = ridge_y + STACK_ABOVE_RIDGE
    for iz in range(z0, z1 + 1):
        for y in range(t.g - 1, stack_top + 1):
            _put(w, t, BREAST_X, y, iz, MAT['breast'])
    for iz in range(z0, z1 + 1):
        _put(w, t, BREAST_X, stack_top + 1, iz, 'deepslate_brick_slab')
    for k in hearths:
        F = t.floors[k]
        for y in (F, F + 1):
            w.remove(*t.at(BREAST_X, y, HEARTH_Z))
        _put(w, t, BREAST_X, F, HEARTH_Z, 'campfire')
        for iz in range(z0, z1 + 1):
            _put(w, t, BREAST_X, F + 2, iz, MAT['mantel'])
            _put(w, t, BREAST_X - 1, F - 1, iz, MAT['hearth'])   # hearth stone in the floor


# ================================================================ windows
def _wall_cell(t, face, i):
    if face == 'front':
        return t.X(i), t.z0
    if face == 'back':
        return t.X(i), t.z1
    if face == 'left':
        return t.x0, t.Z(i)
    return t.x1, t.Z(i)


def windows(w, t):
    for k, F in enumerate(t.floors[:-1]):
        if k == 0:
            for face, i in SLITS:
                x, z = _wall_cell(t, face, i)
                w.put(x, F + 2, z, 'glass_pane')
            continue
        for face, i in WINDOWS:
            x, z = _wall_cell(t, face, i)
            for y in (F + 1, F + 2):
                w.put(x, y, z, 'glass_pane')
            w.put(x, F + 3, z, MAT['trim'])                     # lintel
    y = t.top + 2                                               # garret gable windows
    for z in (t.z0, t.z1):
        for ix in GABLE_WINDOWS:
            for yy in (y, y + 1):
                w.put(t.X(ix), yy, z, 'glass_pane')
        for ix in GABLE_WINDOWS:
            w.put(t.X(ix), y + 2, z, MAT['trim'])


# ================================================================ turret closets
# (turret centre = tower corner, step cell inside, two wall cells opened)
CLOSETS = {
    'front-left': dict(step=(0, 0), face='-z', cells=[(0, -1), (-1, 0), (-1, -1)]),
    'front-right': dict(step=(5, 0), face='-z', cells=[(5, -1), (6, 0), (6, -1)]),
    'back-left': dict(step=(0, 7), face='+z', cells=[(0, 8), (-1, 7), (-1, 8)]),
}


def closets(w, t):
    """The corbelled turrets start at top-3, two blocks above the top
    storey's floor (top-5): one step up from the room, then the turret
    floor. Each closet is the turret's corner cell plus the two wall cells
    beside it (behind the turret walls), 5 blocks tall to the turret deck."""
    F = t.floors[t.n - 1]
    ty = t.top - 3
    for name, c in CLOSETS.items():
        sx, sz = c['step']
        _put(w, t, sx, F, sz, MAT['tread'], facing=c['face'])
        for y in (F + 1, F + 2, F + 3):
            w.remove(*t.at(sx, y, sz))
        for (cx, cz) in c['cells']:
            _put(w, t, cx, ty - 1, cz, 'stone_bricks')          # closet floor
            for y in range(ty, t.top + 2):
                w.remove(*t.at(cx, y, cz))
        # the garret roof is hollowed after the turrets are built: close the
        # turret's inner corner again there, so the closet is shut off from it
        for y in (t.top + 1, t.top + 2):
            _put(w, t, sx, y, sz, MAT['trim'])
        # a small window low in each turret face, at the closet's eye level
        ccx, ccz = c['cells'][2]
        dx = -1 if ccx < 0 else 1
        dz = -1 if ccz < 0 else 1
        w.put(t.X(ccx) + dx, ty + 1, t.Z(ccz), 'glass_pane')
        w.put(t.X(ccx), ty + 1, t.Z(ccz) + dz, 'glass_pane')
        # a candle in each closet
        _put(w, t, ccx, ty, ccz, 'candle', lit=True)


# ================================================================ rooms
def _lantern(w, t, ix, F, iz):
    _put(w, t, ix, F + HEAD - 1, iz, 'lantern', hanging=True)


def room_store(w, t, F, top):
    for (ix, iz) in [(0, 5), (0, 6), (0, 7), (1, 7)]:                   # cask rack
        _put(w, t, ix, F, iz, 'barrel', axis='z' if ix == 0 else 'x')
        _put(w, t, ix, F + 1, iz, 'barrel', axis='z' if ix == 0 else 'x')
    for (ix, iz) in [(0, 0), (1, 0), (0, 1)]:
        _put(w, t, ix, F, iz, 'barrel')
    _put(w, t, 0, F + 1, 0, 'barrel')
    for ix in (4, 5):
        _put(w, t, ix, F, 0, 'chest', facing='+z')
    for iz in (2, 3):
        _put(w, t, 0, F, iz, 'hay_block')
    _put(w, t, 0, F + 1, 3, 'hay_block')
    _lantern(w, t, 2, F, 2)


def room_hall(w, t, F, top):
    for iz in (1, 2, 3, 4):                                              # long table
        _put(w, t, 1, F, iz, 'spruce_slab', half='top')
        _put(w, t, 0, F, iz, 'spruce_stairs', facing='-x')               # benches
        if iz < 4:
            _put(w, t, 2, F, iz, 'spruce_stairs', facing='+x')
    _put(w, t, 1, F, 5, 'spruce_stairs', facing='+z')                    # lord's seat at the head
    for iz in (1, 3):
        _put(w, t, 1, F + 1, iz, 'candle', lit=True)
    for iz in range(0, 4):                                               # runner: stair -> front
        _put(w, t, 3, F, iz, 'red_carpet')
    _put(w, t, 0, F, 6, 'chest', facing='+x')                            # sideboard
    _put(w, t, 0, F, 7, 'barrel')
    _put(w, t, 0, F + 1, 7, 'candle', lit=True)
    _lantern(w, t, 2, F, 2)
    _lantern(w, t, 1, F, 6)


def room_chamber(w, t, F, top):
    w.bed(t.X(1), F, t.Z(1), 'red_bed', '-x')                            # head at the left wall
    _put(w, t, 0, F, 2, 'barrel')                                        # night stand
    _put(w, t, 0, F + 1, 2, 'candle', lit=True)
    _put(w, t, 2, F, 1, 'chest', facing='+x')                            # chest at the foot
    for iz in (5, 6):                                                    # wardrobe
        for y in (F, F + 1):
            _put(w, t, 0, y, iz, 'spruce_planks')
            _put(w, t, 1, y, iz, 'spruce_trapdoor', open=True, facing='-x')
    for ix in (2, 3):                                                    # rug
        for iz in (2, 3):
            _put(w, t, ix, F, iz, 'red_carpet')
    _put(w, t, 3, F, 0, 'dark_oak_slab', half='top')                     # writing desk
    _put(w, t, 3, F + 1, 0, 'candle', lit=True)
    _put(w, t, 3, F, 1, 'dark_oak_stairs', facing='+z')                  # chair
    _lantern(w, t, 2, F, 2)


def room_study(w, t, F, top):
    for iz in (5, 6):                                                    # bookshelves
        for y in (F, F + 1, F + 2):
            _put(w, t, 0, y, iz, 'bookshelf')
    _put(w, t, 1, F, 0, 'crafting_table')
    _put(w, t, 2, F, 0, 'dark_oak_slab', half='top')                     # desk
    _put(w, t, 3, F, 0, 'dark_oak_slab', half='top')
    _put(w, t, 2, F + 1, 0, 'candle', lit=True)
    _put(w, t, 2, F, 1, 'dark_oak_stairs', facing='+z')                  # chair
    for iz in (2, 3):
        _put(w, t, 4, F, iz, 'armor_stand', facing='-x')                 # armoury
    _put(w, t, 4, F, 0, 'chest', facing='+z')
    _put(w, t, 0, F, 2, 'barrel')
    _lantern(w, t, 2, F, 3)


def room_garret(w, t, F, top):
    for foot, face in ((2, '-z'), (4, '-z'), (5, '+z')):                 # bunks along the eave
        w.bed(t.X(0), F, t.Z(foot), 'blue_bed', face)
    for (ix, iz) in [(1, 7), (2, 7)]:
        _put(w, t, ix, F, iz, 'hay_block')
    _put(w, t, 1, F + 1, 7, 'hay_block')
    _put(w, t, 1, F, 0, 'chest', facing='+z')
    _put(w, t, 4, F, 0, 'chest', facing='+z')
    _put(w, t, 3, F + 4, 3, 'lantern', hanging=True)


ROOM_FN = dict(store=room_store, hall=room_hall, chamber=room_chamber, study=room_study,
               garret=room_garret)
HEARTHS = ('hall', 'chamber')


# ================================================================ whole tower
def tower_house(w, x0, z0, g, h):
    """Fitted-out tower house at corner (x0, z0), ground floor walking at
    g, wall height h (TALL_H or SHORT_H). Returns an info dict for labels
    and check()."""
    t, ridge_y = shell(w, x0, z0, g, h)
    rooms = ROOMS_TALL if t.n == 4 else ROOMS_SHORT
    assert len(rooms) == t.n + 1, (h, rooms)
    slabs(w, t)
    windows(w, t)
    chimney(w, t, ridge_y, [k for k, r in enumerate(rooms) if r in HEARTHS])
    closets(w, t)
    path = stair(w, t)
    for k, r in enumerate(rooms):
        ROOM_FN[r](w, t, t.floors[k], k == t.n - 1)
    # keep the front door (concept 6 puts it at the front centre)
    return dict(t=t, ridge_y=ridge_y, rooms=rooms, path=path)


def pad(w, x0, x1, z0, z1, g, depth=3):
    """Flat grass pad with a stone-brick apron round the tower; the ground
    surface is at g."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.fill(x, g - depth, z, x, g - 2, z, 'dirt')
            w.put(x, g - 1, z, 'grass_block')


def apron(w, t, width=1):
    for x in range(t.x0 - width, t.x1 + width + 1):
        for z in range(t.z0 - width, t.z1 + width + 1):
            if not (t.x0 <= x <= t.x1 and t.z0 <= z <= t.z1):
                w.put(x, t.g - 1, z, 'stone_bricks')
    w.put((t.x0 + t.x1) // 2, t.g - 1, t.z0 - 1, 'smooth_stone')


# ================================================================ checks
def _is_air_like(w, p):
    """Can a player's body occupy p? (air, carpet, candles, lanterns.)"""
    b = w.blocks.get(p)
    return b is None or b.name in ('red_carpet', 'blue_carpet', 'candle', 'lantern')


def check(w, info):
    """Walk the stair from ground to garret; check rise and headroom; check
    every floor slab outside the stair opening is exactly 2 solid blocks.
    Returns report lines; raises AssertionError on a failure."""
    t, path = info['t'], info['path']
    lines, bad = [], []
    prev = None
    for n, (c, s, kind) in enumerate(path):
        p = t.at(c[0], s, c[1])
        below = w.blocks.get((p[0], s - 1, p[2]))
        if below is None:
            bad.append(f'#{n} {c} y={s}: nothing to stand on')
        head = [_is_air_like(w, (p[0], y, p[2])) for y in (s, s + 1)]
        if not all(head):
            bad.append(f'#{n} {c} y={s}: headroom < 2')
        free = 0
        while _is_air_like(w, (p[0], s + free, p[2])) and free < 8:
            free += 1
        if prev is not None:
            rise = s - prev[1]
            adj = abs(c[0] - prev[0][0]) + abs(c[1] - prev[0][1]) == 1
            if rise > 1 or rise < 0 or not adj:
                bad.append(f'#{n} {c}: rise {rise}, adjacent {adj}')
        lines.append(f'  {n:2d} {kind:6s} cell {c}  walk y={s:3d} (g{s - t.g:+d})  '
                     f'clear above {free}')
        prev = (c, s)
    # each landing below the garret must open onto the room floor
    for k, F in enumerate(t.floors[:-1]):
        land = [c for (c, s, kind) in path if kind == f'land{k}']
        ok = False
        for c in land:
            for e in ROOM_SIDE.get(c, []):
                q = t.at(e[0], F, e[1])
                if _is_air_like(w, q) and _is_air_like(w, (q[0], F + 1, q[2])) and \
                        w.blocks.get((q[0], F - 1, q[2])) is not None:
                    ok = True
        if not ok:
            bad.append(f'storey {k}: landing {land} does not open onto the floor')
    # slabs
    stair_cells = set(RING) | {NEWEL}
    breast = {(BREAST_X, iz) for iz in range(BREAST_Z[0], BREAST_Z[1] + 1)}
    slab_lines = []
    for k, F in enumerate(t.floors):
        n_ok, opening = 0, []
        for ix in range(IW):
            for iz in range(ID):
                if (ix, iz) in breast or (ix, iz) == NEWEL:
                    continue
                two = all(_solid_full(w, t.at(ix, y, iz)) for y in (F - 2, F - 1))
                if not two:
                    if (ix, iz) in stair_cells:
                        opening.append((ix, iz))
                        left = [w.get(*t.at(ix, y, iz)) for y in (F - 2, F - 1)]
                        if any(b is not None and b.name != MAT['tread'] for b in left):
                            bad.append(f'floor {k} cell {(ix, iz)}: 1-block shelf in the opening')
                        continue
                    bad.append(f'floor {k} cell {(ix, iz)} not 2 solid blocks')
                    continue
                if k > 0 and _solid_full(w, t.at(ix, F - 3, iz)) and \
                        w.get(*t.at(ix, F - 3, iz)).name in (MAT['stone_slab'] + MAT['timber_slab']):
                    bad.append(f'floor {k} cell {(ix, iz)} thicker than 2')
                    continue
                n_ok += 1
        slab_lines.append(f'  floor {k} (walk g{F - t.g:+d}, slab y={F - 2},{F - 1}): '
                          f'{n_ok} cells 2 thick; stair opening {sorted(opening)}')
    rises = [b[1] - a[1] for a, b in zip(path, path[1:])]
    head_min = min(int(l.split('clear above ')[1]) for l in lines)
    out = [f'Stair check, {t.h}-high tower ({t.n} storeys + garret): '
           f'{len(path)} cells, rises {sorted(set(rises))}, min clear headroom {head_min}']
    out += lines + ['Slab check:'] + slab_lines
    out.append('RESULT: ' + ('PASS' if not bad else 'FAIL'))
    out += ['  ' + b for b in bad]
    if bad:
        print('\n'.join(out))
        raise AssertionError('tower-house interior check failed')
    return out
