"""Tower-house interiors on the kit shells: builder module (no renders here).

Fits out the kit tower houses (kit.py, catalog.md) with 2-block floors, a
stone newel stair, stacked fireplaces on the chimney breast and furnished
rooms. Other scenes import it:

    import interiors as I
    info = I.tower_house(w, x0, z0, g, 'tall')      # or 'short'
    print('\\n'.join(I.check_tower(w, info)))

The generic stair and slab helpers at the top (stair_path, cut_stair,
rail_cells, check_stair) work on any cycle of cells, so the bell tower
(bell_tower.py) uses them too.

Vertical standard (catalog.md): storey k walks at g + STOREY*k; its floor
is SLAB = 2 solid blocks at F-2 (structure, the ceiling seen from below)
and F-1 (walking finish), leaving CLEAR = 4 rows. The top two wall rows of
a tower house are the garret floor under the roof.

Local interior coordinates used below: ix 0..IW-1 (left -> right), iz
0..ID-1 (front -> back). World x = x0 + 1 + ix, z = z0 + 1 + iz, where
(x0, z0) is the tower's front-left wall corner. Ranges inclusive.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                              # noqa: E402
from castlekit import parts as _P            # noqa: E402
from castlekit.canvas import Canvas as _Canvas  # noqa: E402

# ---------------------------------------------------------------- vertical standard (catalog)
STOREY = K.STOREY           # AGREED: 6 rows floor to floor
SLAB = K.SLAB               # USER: every floor is 2 blocks thick
CLEAR = K.CLEAR             # AGREED: 4 clear rows per storey
STEPS = STOREY - 1          # 5 treads per storey; the 6th rise lands on the floor

# ---------------------------------------------------------------- materials
MAT = dict(
    ground_floor=('stone', 'smooth_stone'),            # (lower, upper) slab layers
    stone_slab=('stone_bricks', 'smooth_stone'),       # storey 1: fire-proof vault over the store
    timber_slab=('dark_oak_planks', 'spruce_planks'),  # storeys 2+ and the garret
    beam='dark_oak_log',                  # beams in the lower layer, across the 6-wide span
    # ESTIMATE: treads and newel in polished andesite, so the stair reads
    # apart from the stone-brick walls in the top-down plans
    newel='polished_andesite', tread='polished_andesite_stairs',
    breast='deepslate_bricks', mantel='polished_deepslate', hearth='polished_deepslate',
    rail_stone='stone_brick_wall', rail_wood='spruce_fence',
)
SLAB_MATS = {'stone', 'smooth_stone', 'stone_bricks', 'dark_oak_planks', 'spruce_planks',
             'dark_oak_log'}
BEAM_EVERY = 2              # ESTIMATE: a beam row every 2 blocks (odd iz)

# ---------------------------------------------------------------- the two towers
# Shells come from kit.TALL / kit.SHORT (catalog.md). Stair data found by
# search (every landing must open onto the room; the short tower's door cell
# must be the stair foot): see INTERIORS.md.
SIZES = {
    'tall': dict(
        kit=K.TALL, colourway='light',                  # catalog: tall = light
        # ESTIMATE: 3x3 newel stair in the back-right corner (ix 3..5, iz 5..7),
        # the corner with no turret; cycle clockwise on the plan
        cycle=[(3, 5), (3, 6), (3, 7), (4, 7), (5, 7), (5, 6), (5, 5), (4, 5)],
        newel=(4, 6), start=2,
        landings=(1, 1, 2, 3),      # landing cells per storey, ground first
        rooms=['store', 'hall', 'chamber', 'study', 'garret'],
    ),
    'short': dict(
        kit=K.SHORT, colourway='dark',                  # catalog: short = dark
        # ESTIMATE: 3x3 newel stair in the front-left corner (ix 0..2, iz 0..2).
        # Back-right would hit the chimney breast (iz 2..3) and back-left the
        # back-left turret step; front-left is free and starts at the door.
        cycle=[(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0)],
        newel=(1, 1), start=6,
        landings=(1, 1, 1),
        rooms=['store', 'hall', 'chamber', 'garret'],
    ),
}
HEARTHS = ('hall', 'chamber')
ROOM_NAMES = dict(store='Store', hall='Hall', chamber="Lord's chamber",
                  study='Study / armoury', garret='Garret (bunks)')

# turret closets: (step cell, step facing, closet cells) per kit turret corner
def _closet_cells(IW, ID):
    return {
        'fl': ((0, 0), '-z', [(0, -1), (-1, 0), (-1, -1)]),
        'fr': ((IW - 1, 0), '-z', [(IW - 1, -1), (IW, 0), (IW, -1)]),
        'bl': ((0, ID - 1), '+z', [(0, ID), (-1, ID - 1), (-1, ID)]),
    }


# ================================================================ generic helpers
# The stair helpers live in castlekit/parts.py (newel stair section), shared
# with the castlekit tower house form; these wrappers keep the World-based
# signatures the interiors scenes use (block ids instead of roles).
NB4 = _P.STAIR_NB4
nb = _P.stair_nb
_dir = _P.step_dir


def _wc(w):
    """A World as an unrotated Canvas whose role names are block ids."""
    return _Canvas(w, roles=str)


def solid_full(w, p):
    from blockrender import material
    b = w.blocks.get(p)
    if b is None:
        return False
    m = material(b.name)
    return m.opaque and b.get('shape', m.shape) == 'full'


AIR_LIKE = ('red_carpet', 'blue_carpet', 'candle', 'lantern')


def air_like(w, p):
    """Can a player's body occupy p? (air, carpet, candles, lanterns.)"""
    b = w.blocks.get(p)
    return b is None or b.name in AIR_LIKE


def stair_path(cycle, start, landings, floors, steps=STEPS):
    """[(cell, walking y, kind)] along a cycle of world (x, z) cells
    (castlekit.parts.stair_path)."""
    return _P.stair_path(cycle, start, landings, floors, steps)


def cut_stair(w, path, floors, tread):
    """Treads, headroom cut and a tidy slab opening (castlekit.parts.cut_stair)."""
    _P.cut_stair(_wc(w), path, floors, tread)


def holes(w, path, F):
    """Stair cells with no floor block under the walking level F."""
    return _P.stair_holes(_wc(w), path, F)


landing = _P.stair_landing


def rail_cells(w, path, k, F, room):
    """Room cells that need a guard rail on floor k (castlekit.parts.stair_rail_cells)."""
    return _P.stair_rail_cells(_wc(w), path, k, F, room, STOREY)


def check_turns(w, path):
    """Flat turns: wherever the walking direction changes (the cell before,
    this cell and the next not in a line) the cell is a landing (kind
    'land<k>' or 'turn', never a 'step'), walked level with the cell before
    it, on a solid full block; every tread is a stair block facing the way
    it is walked, onto it and off it. Returns (number of turns, failures)."""
    bad, turns = [], 0
    for n, (c, s, kind) in enumerate(path):
        x, z = c
        d_in = _dir(path[n - 1][0], c) if n else None
        d_out = _dir(c, path[n + 1][0]) if n + 1 < len(path) else None
        if kind == 'step':
            b = w.get(x, s - 1, z)
            face = b.props.get('facing') if b is not None else None
            if b is None or not b.name.endswith('_stairs') or \
                    face not in {d for d in (d_in, d_out) if d}:
                bad.append(f'#{n} {c} y={s}: tread is {b}, walked {d_in} -> {d_out}')
            elif d_in and face != d_in:
                bad.append(f'#{n} {c} y={s}: tread faces {face}, walked onto going {d_in}')
        if d_in is None or d_out is None or d_in == d_out:
            continue
        turns += 1
        if kind == 'step':
            bad.append(f'#{n} {c} y={s}: the stair turns {d_in} -> {d_out} on a tread')
        if s != path[n - 1][1]:
            bad.append(f'#{n} {c} y={s}: the stair turns {d_in} -> {d_out} on a rise '
                       f'(from y={path[n - 1][1]}), not on a flat landing')
        if not solid_full(w, (x, s - 1, z)):
            bad.append(f'#{n} {c} y={s}: turn landing not on a solid full block '
                       f'({w.get(x, s - 1, z)})')
    return turns, bad


def check_stair(w, path, floors, slab_floors, interior, solid_cells, title, local=None,
                flat_turns=False):
    """Walk the stair; check rise <= 1, >= 2 air over every walking cell,
    that each landing opens onto its floor, and that every slab cell outside
    the stair opening is exactly 2 solid blocks (a tread or a turn landing
    of the stair itself, and the block holding one up, may sit in a slab row
    of the opening). flat_turns:
    also check_turns (the stair changes direction only on flat landings).
    Returns report lines; raises AssertionError on failure.
    interior: world (x, z) cells inside the walls; solid_cells: cells that
    run solid through the slabs (newel, chimney breast) and are skipped.
    local: optional (x, z) -> cell label for the report."""
    lines, bad, prev = [], [], None
    loc = local or (lambda x, z: (x, z))
    support = {(c, s - 1) for c, s, _ in path}
    for n, (c, s, kind) in enumerate(path):
        x, z = c
        if w.blocks.get((x, s - 1, z)) is None:
            bad.append(f'#{n} {c} y={s}: nothing to stand on')
        if not all(air_like(w, (x, y, z)) for y in (s, s + 1)):
            bad.append(f'#{n} {c} y={s}: headroom < 2')
        free = 0
        while air_like(w, (x, s + free, z)) and free < 8:
            free += 1
        if prev is not None:
            rise = s - prev[1]
            adj = abs(x - prev[0][0]) + abs(z - prev[0][1]) == 1
            if rise > 1 or rise < 0 or not adj:
                bad.append(f'#{n} {c}: rise {rise}, adjacent {adj}')
        lines.append(f'  {n:2d} {kind:6s} cell {loc(*c)}  walk y={s:3d} (g{s - floors[0]:+d})  '
                     f'clear above {free}')
        prev = (c, s)
    cells = {c for c, _, _ in path}
    for k, F in enumerate(floors):
        land = landing(path, k)
        ok = False
        for c in land:
            for e in nb(c):
                if e not in interior or e in solid_cells or (e in cells and k < len(floors) - 1):
                    continue
                if air_like(w, (e[0], F, e[1])) and air_like(w, (e[0], F + 1, e[1])) and \
                        w.blocks.get((e[0], F - 1, e[1])) is not None:
                    ok = True
        if not ok:
            bad.append(f'floor {k}: landing {land} does not open onto the floor')
    slab_lines = []
    for k, F in enumerate(slab_floors):
        n_ok, opening = 0, []
        for c in sorted(interior):
            if c in solid_cells:
                continue
            x, z = c
            two = all(solid_full(w, (x, y, z)) for y in (F - 2, F - 1))
            if not two:
                if c in cells:
                    opening.append(c)
                    left = [(y, w.get(x, y, z)) for y in (F - 2, F - 1)]
                    if any(b is not None and b.get('shape', '') != 'stairs' and
                           'stairs' not in b.name and (c, y) not in support and
                           (c, y + 1) not in support for y, b in left):
                        bad.append(f'slab {k} cell {c}: 1-block shelf in the opening')
                    continue
                bad.append(f'slab {k} (walk y={F}) cell {c} not 2 solid blocks')
                continue
            below = w.get(x, F - 3, z)
            if k > 0 and below is not None and below.name in SLAB_MATS and \
                    solid_full(w, (x, F - 3, z)):
                bad.append(f'slab {k} cell {c} thicker than 2')
                continue
            n_ok += 1
        slab_lines.append(f'  slab under walk g{F - floors[0]:+d} (rows {F - 2},{F - 1}): '
                          f'{n_ok} cells 2 solid; stair opening {len(opening)} cells')
    rises = [b[1] - a[1] for a, b in zip(path, path[1:])]
    head_min = min(int(l.split('clear above ')[1]) for l in lines)
    out = [f'Stair check, {title}: {len(path)} cells, rises {sorted(set(rises))}, '
           f'min clear headroom {head_min}']
    if flat_turns:
        turns, tb = check_turns(w, path)
        bad += tb
        out.append(f'Turn check: {turns} changes of direction, '
                   f'{"all on flat landings" if not tb else f"{len(tb)} failures"}; '
                   f'{sum(k == "step" for _, _, k in path)} treads, each in a straight run')
    out += lines + ['Slab check:'] + slab_lines
    out.append('RESULT: ' + ('PASS' if not bad else 'FAIL'))
    out += ['  ' + b for b in bad]
    if bad:
        print('\n'.join(out))
        raise AssertionError(f'{title}: check failed')
    return out


# ================================================================ ladder, slab and walk checks
# Generic checks for modules that use ladders and straight flights (gatehouse,
# great hall, wall towers, chapel: interiors_modules.py). Each returns
# (report lines, list of failures); the caller decides when to raise.
DIRV = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def climbable(w, p):
    """Can a player's body be in p while climbing? (air-like or a ladder.)"""
    b = w.blocks.get(p)
    return air_like(w, p) or (b is not None and b.name == 'ladder')


def check_ladder(w, col, y0, y_top, title, exits=None):
    """Ladder in column col = (x, z) from rung y0 up to the walking level
    y_top. Every row y0..y_top-1 must hold a ladder, backed by a solid full
    block on its `wall` side; at every rung the player's 2-high body (y and
    y + 1) must be clear (air-like or ladder); at the top there must be a
    standing cell: the column itself (y_top, y_top + 1 clear, ladder or slab
    under it) or an `exits` cell next to it with floor at y_top - 1 and 2
    clear rows. Returns (lines, bad)."""
    x, z = col
    bad = []
    walls = set()
    for y in range(y0, y_top):
        b = w.blocks.get((x, y, z))
        if b is None or b.name != 'ladder':
            bad.append(f'{title}: no ladder at {(x, y, z)}')
            continue
        wall = b.get('wall', '+z')
        walls.add(wall)
        dx, dz = DIRV[wall]
        if not solid_full(w, (x + dx, y, z + dz)):
            bad.append(f'{title}: ladder at y={y} not backed by a solid block on {wall}')
        if not (climbable(w, (x, y, z)) and climbable(w, (x, y + 1, z))):
            bad.append(f'{title}: less than 2 clear at rung y={y}')
    top_ok = climbable(w, (x, y_top, z)) and climbable(w, (x, y_top + 1, z))
    off = []
    for e in (exits if exits is not None else nb(col)):
        ex, ez = e
        if w.blocks.get((ex, y_top - 1, ez)) is not None and \
                air_like(w, (ex, y_top, ez)) and air_like(w, (ex, y_top + 1, ez)):
            off.append(e)
    if not top_ok:
        bad.append(f'{title}: no 2-high space over the top rung at walk y={y_top}')
    if not off:
        bad.append(f'{title}: no floor cell to step off onto at y={y_top}')
    lines = [f'  {title}: ladder {col} rungs y {y0}..{y_top - 1} ({y_top - y0} rungs), '
             f'backed on {"/".join(sorted(walls))}, 2 clear at every rung, '
             f'steps off at walk y={y_top} onto {sorted(off)[:3]}' +
             ('' if not bad else '  <- FAIL')]
    return lines, bad


def check_slabs(w, cells, F, title, openings=(), walls_below=(), mats=None):
    """Floor under walking level F: every cell of `cells` outside `openings`
    is exactly 2 solid blocks (F - 2, F - 1). 'Exactly': the row under it
    (F - 3) is not more floor, i.e. not a solid full block of the slab's own
    materials (`mats`, default SLAB_MATS), unless the cell is in
    walls_below (a wall or partition the slab rests on). Openings must be
    really open (no 1-block shelf). Returns (lines, bad)."""
    mats = SLAB_MATS if mats is None else set(mats)
    bad, n_ok = [], 0
    for c in sorted(cells):
        x, z = c
        two = all(solid_full(w, (x, y, z)) for y in (F - 2, F - 1))
        if c in openings:
            left = [w.blocks.get((x, y, z)) for y in (F - 2, F - 1)]
            if any(b is not None and b.name != 'ladder' for b in left):
                bad.append(f'{title}: opening {c} not open (1-block shelf)')
            continue
        if not two:
            bad.append(f'{title}: cell {c} not 2 solid blocks')
            continue
        below = w.blocks.get((x, F - 3, z))
        if c not in walls_below and below is not None and below.name in mats and \
                solid_full(w, (x, F - 3, z)):
            bad.append(f'{title}: cell {c} thicker than 2')
            continue
        n_ok += 1
    lines = [f'  {title}: slab rows {F - 2},{F - 1}: {n_ok} cells exactly 2 solid, '
             f'{len(openings)} opening(s) {sorted(openings)}' + ('' if not bad else '  <- FAIL')]
    return lines, bad


def check_walk(w, path, title):
    """A walked route [(x, z, walking y)]: neighbours adjacent, rise 0 or 1
    (either way), something to stand on, 2 air-like rows over every cell.
    For straight stairs, dais steps, yard flights. Returns (lines, bad)."""
    bad = []
    for n, (x, z, s) in enumerate(path):
        if w.blocks.get((x, s - 1, z)) is None:
            bad.append(f'{title}: #{n} {(x, z)} y={s} nothing to stand on')
        if not (air_like(w, (x, s, z)) and air_like(w, (x, s + 1, z))):
            bad.append(f'{title}: #{n} {(x, z)} y={s} headroom < 2')
        if n:
            px, pz, ps = path[n - 1]
            if abs(x - px) + abs(z - pz) != 1 or abs(s - ps) > 1:
                bad.append(f'{title}: #{n} step from {(px, pz, ps)} to {(x, z, s)}')
    rises = sorted({b[2] - a[2] for a, b in zip(path, path[1:])})
    lines = [f'  {title}: {len(path)} cells, walk y {path[0][2]} -> {path[-1][2]}, '
             f'rises {rises}, 2 clear over every cell' + ('' if not bad else '  <- FAIL')]
    return lines, bad


# ================================================================ tower frame
class T:
    """Tower frame: local <-> world coordinates and the key heights."""

    def __init__(self, x0, z0, g, size):
        spec = SIZES[size]
        k = spec['kit']
        self.size, self.spec = size, spec
        self.x0, self.z0, self.g = x0, z0, g
        self.TW, self.TD, self.h = k['W'], k['D'], k['H']
        self.IW, self.ID = self.TW - 2, self.TD - 2
        self.x1, self.z1 = x0 + self.TW - 1, z0 + self.TD - 1
        self.top = g + self.h - 1
        self.n = k['storeys']                        # storeys below the garret
        self.floors = [K.floor_level(g, k_) for k_ in range(self.n + 1)]   # last = garret
        self.axis = k['axis']

    def X(self, ix):
        return self.x0 + 1 + ix

    def Z(self, iz):
        return self.z0 + 1 + iz

    def W(self, c):
        return (self.X(c[0]), self.Z(c[1]))

    def L(self, x, z):
        return (x - self.x0 - 1, z - self.z0 - 1)

    def at(self, ix, y, iz):
        return (self.X(ix), y, self.Z(iz))

    def interior(self):
        return [(ix, iz) for ix in range(self.IW) for iz in range(self.ID)]


def _put(w, t, ix, y, iz, name, **kw):
    w.put(t.X(ix), y, t.Z(iz), name, **kw)


# ================================================================ shell
def shell(w, x0, z0, g, size):
    """Kit tower house with its front-left wall corner at (x0, z0), stone
    mix applied. Returns (T, kit info)."""
    spec = SIZES[size]
    p = K.PALETTES[spec['colourway']]
    kinfo = K.tower_house(w, x0 - K.TOWER_OFF[0], z0 - K.TOWER_OFF[1], g, p, spec['kit'])
    K.weather(w)
    t = T(x0, z0, g, size)
    cx, cz0, cz1 = kinfo['chimney']
    t.breast = [(t.IW - 1, z - t.z0 - 1) for z in range(cz0, cz1 + 1)]   # inside the +x wall
    t.hearth = [(t.IW - 2, iz) for _, iz in t.breast]
    t.ridge = kinfo['ridge']
    t.kit = kinfo
    return t


# ================================================================ floors
def slabs(w, t):
    """Every floor 2 solid blocks across the whole interior (the kit's
    plain slabs are replaced): stone, stone-brick vault, then timber."""
    for k, F in enumerate(t.floors):
        lo, hi = (MAT['ground_floor'] if k == 0 else
                  MAT['stone_slab'] if k == 1 else MAT['timber_slab'])
        for ix, iz in t.interior():
            if k >= 2 and iz % BEAM_EVERY == 1:
                _put(w, t, ix, F - 2, iz, MAT['beam'], axis='x')
            else:
                _put(w, t, ix, F - 2, iz, lo)
            _put(w, t, ix, F - 1, iz, hi)


# ================================================================ chimney
def chimney(w, t, hearths):
    """Deepslate breast (1 deep x 2 wide, under the kit's stack) from the
    ground slab to the wall head; 2-wide fire openings with campfires,
    mantel and hearth stones on the `hearths` storeys."""
    for ix, iz in t.breast:
        for y in range(t.g - 2, t.top + 1):
            _put(w, t, ix, y, iz, MAT['breast'])
    for k in hearths:
        F = t.floors[k]
        for ix, iz in t.breast:
            w.remove(*t.at(ix, F, iz))
            w.remove(*t.at(ix, F + 1, iz))
            _put(w, t, ix, F, iz, 'campfire')
            _put(w, t, ix, F + 2, iz, MAT['mantel'])
        for ix, iz in t.hearth:
            _put(w, t, ix, F - 1, iz, MAT['hearth'])   # hearth stone in the floor


# ================================================================ stair
def stair(w, t, newel_lo=None):
    """Newel post (from newel_lo, default the ground slab's lower row g - 2),
    treads, headroom cut. Returns the path in world cells."""
    sp = t.spec
    cyc = [t.W(c) for c in sp['cycle']]
    path = stair_path(cyc, sp['start'], sp['landings'], t.floors)
    nx, nz = sp['newel']
    for y in range(t.g - 2 if newel_lo is None else newel_lo, t.top + 1):
        _put(w, t, nx, y, nz, MAT['newel'])
    _put(w, t, nx, t.top + 1, nz, MAT['rail_stone'])          # post end in the garret
    cut_stair(w, path, t.floors, MAT['tread'])
    return path


def rails(w, t, path):
    """Guard rails round the stair (castlekit.parts.stair_rails): stone on the
    ground floor, spruce fence above, never over the breast or the newel."""
    solid = {t.W(c) for c in t.breast} | {t.W(t.spec['newel'])}
    _P.stair_rails(_wc(w), path, t.floors, [t.W(c) for c in t.interior()], solid, STOREY,
                   MAT['rail_stone'], MAT['rail_wood'])


# ================================================================ turret closets
def closets(w, t):
    """The kit's corbelled turrets start at top-3, two rows above the top
    storey's floor: a step up from the room, then the closet floor. Each
    closet is the turret's corner column plus the two wall cells beside it,
    5 rows tall to the turret deck."""
    F = t.floors[t.n - 1]
    ty = t.top - 3
    cells = _closet_cells(t.IW, t.ID)
    for name in t.spec['kit']['turrets']:
        (sx, sz), face, cl = cells[name]
        _put(w, t, sx, F, sz, MAT['tread'], facing=face)
        for y in (F + 1, F + 2, F + 3):
            w.remove(*t.at(sx, y, sz))
        for (cx, cz) in cl:
            _put(w, t, cx, ty - 1, cz, 'stone_bricks')          # closet floor
            for y in range(ty, t.top + 2):
                w.remove(*t.at(cx, y, cz))
        ccx, ccz = cl[2]
        _put(w, t, ccx, ty, ccz, 'candle', lit=True)


# ================================================================ rooms
def _lantern(w, t, ix, F, iz):
    _put(w, t, ix, F + CLEAR - 1, iz, 'lantern', hanging=True)


def _barrels(w, t, cells, F, high=1, axis=None):
    for (ix, iz) in cells:
        for y in range(F, F + high):
            if axis:
                _put(w, t, ix, y, iz, 'barrel', axis=axis)
            else:
                _put(w, t, ix, y, iz, 'barrel')


# ---- tall (interior 6 x 8; stair ix 3..5 iz 5..7; breast ix 5 iz 3..4)
def tall_store(w, t, F):
    _barrels(w, t, [(0, 6), (0, 7)], F, 2, axis='z')                     # cask rack
    _barrels(w, t, [(1, 7)], F, 2, axis='x')
    _barrels(w, t, [(0, 0), (1, 0), (0, 1)], F)
    _put(w, t, 0, F + 1, 0, 'barrel')
    _barrels(w, t, [(3, 6), (5, 1)], F)                                  # (3, 6): under the stair
    for ix in (4, 5):
        _put(w, t, ix, F, 0, 'chest', facing='+z')
    for iz in (3, 4):
        _put(w, t, 0, F, iz, 'hay_block')
    _put(w, t, 0, F + 1, 3, 'hay_block')
    _lantern(w, t, 2, F, 3)


def tall_hall(w, t, F):
    for iz in (1, 2, 3, 4):                                              # long table
        _put(w, t, 1, F, iz, 'spruce_slab', half='top')
        _put(w, t, 0, F, iz, 'spruce_stairs', facing='-x')               # benches
        if iz < 4:
            _put(w, t, 2, F, iz, 'spruce_stairs', facing='+x')
    _put(w, t, 1, F, 5, 'spruce_stairs', facing='+z')                    # lord's seat
    for iz in (1, 3):
        _put(w, t, 1, F + 1, iz, 'candle', lit=True)
    for iz in range(0, 4):                                               # runner
        _put(w, t, 3, F, iz, 'red_carpet')
    _put(w, t, 0, F, 6, 'chest', facing='+x')                            # sideboard
    _put(w, t, 0, F, 7, 'barrel')
    _put(w, t, 0, F + 1, 7, 'candle', lit=True)
    _lantern(w, t, 2, F, 2)
    _lantern(w, t, 1, F, 6)


def tall_chamber(w, t, F):
    w.bed(t.X(1), F, t.Z(1), 'red_bed', '-x')                            # head at the left wall
    _put(w, t, 0, F, 0, 'barrel')                                        # night stand
    _put(w, t, 0, F + 1, 0, 'candle', lit=True)
    _put(w, t, 2, F, 1, 'chest', facing='+x')                            # chest at the foot
    for iz in (6, 7):                                                    # wardrobe
        for y in (F, F + 1):
            _put(w, t, 0, y, iz, 'spruce_planks')
            _put(w, t, 1, y, iz, 'spruce_trapdoor', open=True, facing='-x')
    for ix in (2, 3):                                                    # rug
        for iz in (2, 3):
            _put(w, t, ix, F, iz, 'red_carpet')
    _put(w, t, 3, F, 0, 'dark_oak_slab', half='top')                     # writing desk
    _put(w, t, 3, F + 1, 0, 'candle', lit=True)
    _put(w, t, 3, F, 1, 'dark_oak_stairs', facing='+z')                  # chair
    _lantern(w, t, 2, F, 4)


def tall_study(w, t, F):
    for iz in (3, 4):                                                    # bookshelves
        for y in (F, F + 1, F + 2):
            _put(w, t, 0, y, iz, 'bookshelf')
    _put(w, t, 1, F, 7, 'crafting_table')
    for ix in (2, 3):                                                    # desk
        _put(w, t, ix, F, 0, 'dark_oak_slab', half='top')
    _put(w, t, 2, F + 1, 0, 'candle', lit=True)
    _put(w, t, 2, F, 1, 'dark_oak_stairs', facing='+z')                  # chair
    for iz in (1, 2):
        _put(w, t, 5, F, iz, 'armor_stand', facing='-x')                 # armoury
    _put(w, t, 1, F, 0, 'chest', facing='+z')
    _lantern(w, t, 2, F, 3)


def tall_garret(w, t, F):
    for foot, face in ((2, '-z'), (4, '-z'), (5, '+z')):                 # bunks along the eave
        w.bed(t.X(0), F, t.Z(foot), 'blue_bed', face)
    for ix in (1, 2):
        _put(w, t, ix, F, 7, 'hay_block')
    _put(w, t, 1, F + 1, 7, 'hay_block')
    _put(w, t, 1, F, 0, 'chest', facing='+z')
    _put(w, t, 4, F, 0, 'chest', facing='+z')
    _put(w, t, 2, t.top + 6, 3, 'lantern', hanging=True)                # under the ridge


# ---- short (interior 6 x 6; stair ix 0..2 iz 0..2; breast ix 5 iz 2..3)
def short_store(w, t, F):
    _barrels(w, t, [(0, 5), (1, 5)], F, 2, axis='x')                     # cask rack
    _barrels(w, t, [(5, 5), (2, 2)], F)                                  # (2, 2): under the stair
    _put(w, t, 5, F + 1, 5, 'barrel')
    for ix in (4, 5):
        _put(w, t, ix, F, 0, 'chest', facing='+z')
    for ix in (3, 4):
        _put(w, t, ix, F, 5, 'hay_block')
    _put(w, t, 3, F + 1, 5, 'hay_block')
    _lantern(w, t, 3, F, 3)


def short_hall(w, t, F):
    for ix in (1, 2, 3):                                                 # table + bench
        _put(w, t, ix, F, 4, 'spruce_slab', half='top')
        _put(w, t, ix, F, 5, 'spruce_stairs', facing='+z')
    _put(w, t, 0, F, 4, 'spruce_stairs', facing='-x')                    # lord's seat
    for ix in (1, 3):
        _put(w, t, ix, F + 1, 4, 'candle', lit=True)
    for ix in (2, 3):
        _put(w, t, ix, F, 3, 'red_carpet')
    _put(w, t, 5, F, 5, 'chest', facing='-x')                            # sideboard
    _put(w, t, 5, F, 0, 'barrel')
    _put(w, t, 5, F + 1, 0, 'candle', lit=True)
    _lantern(w, t, 2, F, 4)


def short_chamber(w, t, F):
    w.bed(t.X(3), F, t.Z(4), 'red_bed', '+z')                            # head at the back wall
    _put(w, t, 2, F, 5, 'barrel')                                        # night stand
    _put(w, t, 2, F + 1, 5, 'candle', lit=True)
    _put(w, t, 3, F, 3, 'chest', facing='-z')                            # chest at the foot
    for y in (F, F + 1):                                                 # wardrobe
        _put(w, t, 5, y, 5, 'spruce_planks')
        _put(w, t, 4, y, 5, 'spruce_trapdoor', open=True, facing='+x')
    for iz in (3, 4):                                                    # rug
        _put(w, t, 1, F, iz, 'red_carpet')
    _put(w, t, 5, F, 1, 'dark_oak_slab', half='top')                     # writing desk
    _put(w, t, 5, F + 1, 1, 'candle', lit=True)
    _put(w, t, 4, F, 1, 'dark_oak_stairs', facing='-x')                  # chair
    _lantern(w, t, 1, F, 4)


def short_garret(w, t, F):
    w.bed(t.X(2), F, t.Z(5), 'blue_bed', '-x')                           # bunks along the eave
    w.bed(t.X(3), F, t.Z(5), 'blue_bed', '+x')
    w.bed(t.X(3), F, t.Z(4), 'blue_bed', '+x')
    _put(w, t, 5, F, 5, 'hay_block')
    _put(w, t, 5, F, 4, 'hay_block')
    _put(w, t, 4, F, 0, 'chest', facing='+z')
    _put(w, t, 2, t.top + 6, 2, 'lantern', hanging=True)                # under the ridge


ROOM_FN = {('tall', 'store'): tall_store, ('tall', 'hall'): tall_hall,
           ('tall', 'chamber'): tall_chamber, ('tall', 'study'): tall_study,
           ('tall', 'garret'): tall_garret,
           ('short', 'store'): short_store, ('short', 'hall'): short_hall,
           ('short', 'chamber'): short_chamber, ('short', 'garret'): short_garret}


# ================================================================ whole tower
def tower_house(w, x0, z0, g, size):
    """Fitted-out kit tower house ('tall' or 'short') with its front-left
    wall corner at (x0, z0) and the ground floor walking at g. Returns an
    info dict for labels and check_tower()."""
    t = shell(w, x0, z0, g, size)
    rooms = t.spec['rooms']
    assert len(rooms) == t.n + 1, (size, rooms)
    slabs(w, t)
    chimney(w, t, [k for k, r in enumerate(rooms) if r in HEARTHS])
    closets(w, t)
    path = stair(w, t)
    rails(w, t, path)
    for k, r in enumerate(rooms):
        ROOM_FN[(size, r)](w, t, t.floors[k])
    return dict(t=t, rooms=rooms, path=path)


def check_tower(w, info):
    t = info['t']
    solid = {t.W(c) for c in t.breast} | {t.W(t.spec['newel'])}
    return check_stair(w, info['path'], t.floors, t.floors,
                       {t.W(c) for c in t.interior()}, solid,
                       f'{t.size} tower house ({t.h}-row walls, {t.n} storeys + garret)',
                       local=t.L)


# ================================================================ site
def pad(w, x0, x1, z0, z1, g, depth=3):
    """Flat grass pad; the ground surface is at g."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.fill(x, g - depth, z, x, g - 2, z, 'dirt')
            w.put(x, g - 1, z, 'grass_block')


def apron(w, x0, x1, z0, z1, g, width=1):
    """Stone-brick apron round a rectangle, at ground level."""
    for x in range(x0 - width, x1 + width + 1):
        for z in range(z0 - width, z1 + width + 1):
            if not (x0 <= x <= x1 and z0 <= z <= z1):
                w.put(x, g - 1, z, 'stone_bricks')


def open_roof(w, t, side):
    """For cutaways: take off the roof slope on `side` ('-x', '-z' or '+z')
    inside the walls, so the garret shows. Chimney stack and turrets stay."""
    keep = set()
    for name in t.spec['kit']['turrets']:
        fx = t.x0 - 1 if name[1] == 'l' else t.x1 - 1
        fz = t.z0 - 1 if name[0] == 'f' else t.z1 - 1
        keep |= {(x, z) for x in range(fx - 1, fx + 4) for z in range(fz - 1, fz + 4)}
    keep |= {t.W(c) for c in t.breast}
    for (x, y, z), b in list(w.items()):
        if y <= t.top or (x, z) in keep:
            continue
        if not (t.x0 < x < t.x1 and t.z0 < z < t.z1):
            continue
        near = {'-x': x < t.X(t.IW // 2), '-z': z < t.Z(t.ID // 2),
                '+z': z >= t.Z(t.ID // 2)}[side]
        if near and b.name in (K.SLATE, K.ROOF):
            w.remove(x, y, z)
