"""Whole castle front: left tower, main face with the entrance, right tower.

Coordinates as everywhere (see CLAUDE.md): x left->right across the front,
y up, z INTO the castle, z=0 = main front face. Ranges are inclusive.
The entrance (opening, recess, arch, doors, path, lava) comes unchanged from
scenes/dwarven_castle/entrance.py via build_entrance().

Every constant is tagged "user-given" or "estimate"; the user corrects them.

    python -m blockrender scenes/dwarven_castle/castle_front.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, render, iso, ortho, L, Style, chamfered, ring  # noqa: E402
from blockrender.palette import stairs_for, cracked_for  # noqa: E402
import entrance as E  # noqa: E402

# ---------------------------------------------------------------- main face
MAIN_X = (-3, 10)            # estimate: 14 wide
MAIN_Z = (0, 6)              # estimate: solid wall depth
MAIN_TOP = 23                # user-given "around 22-25 tall"; 23 is the estimate
MERLON_Y = 24                # estimate: merlons on every other block
BAND_Y = 15                  # estimate: left tower's polished band row (also the cutout stair row)
# user-given: the main face has NO polished band at y 15 (plain deepslate bricks).
CRACKED = 0.08               # estimate

# Lavafalls start under the band; each is fed from a 2 x 2 cutout (lava + upside-
# down stairs, see entrance.build_fall_cutout) that breaks the band over it.
FALL_TOP = 14                # user-given: falls start at y 14

# ---------------------------------------------------------------- left tower
LT_FRONT_FACE_W = 5          # user-given: flat front-most face is 5 wide
LT_FRONT_FACE_X0 = -9        # estimate: x of the flat front face's left block
LT_CHAMFER = 1               # estimate
# overall width derived: chamfer + face + chamfer = 7 -> x -10..-4
LT_X = (LT_FRONT_FACE_X0 - LT_CHAMFER, LT_FRONT_FACE_X0 + LT_FRONT_FACE_W - 1 + LT_CHAMFER)
LT_Z = (-3, 3)               # estimate: projects 3 in front of the main face, 7 deep
LT_LOWER_Y = (0, 25)         # estimate
LT_LEDGE_Y = 26              # estimate: height of the transition ledge
# user-given: the transition ledge uses NORMAL (bottom-half) stairs that step
# down away from the tower (tall back toward the upper section). Only the crown
# cornice uses upside-down stairs.
LT_LEDGE_STAIR_HALF = 'bottom'   # user-given
LT_CROWN_STAIR_HALF = 'top'      # estimate (upside-down cornice)
LT_UPPER_Y = (27, 36)        # estimate: stepped in 1 block each side
LT_CROWN_Y = 37              # estimate: cornice ring of upside-down stairs, sticks out 1
LT_PARAPET_Y = 38            # estimate
LT_MERLON_Y = 39             # estimate: alternate blocks
LT_CORNER_TOP = 40           # estimate: corner merlons y 39..40
LT_GOLD_Y = 41               # user-given gold tops (height is an estimate)
# Upper-section window: user-given 1 wide x 5 tall, starting 2 blocks above the
# ledge (two wall rows y 27-28), so y 29..33; centred on the upper front face.
LT_WINDOW_H = 5                                   # user-given
LT_WINDOW_ROWS_ABOVE_LEDGE = 2                    # user-given
LT_WINDOW_Y = (LT_LEDGE_Y + 1 + LT_WINDOW_ROWS_ABOVE_LEDGE,
               LT_LEDGE_Y + LT_WINDOW_ROWS_ABOVE_LEDGE + LT_WINDOW_H)
# (no lower-section window: the user has not asked for one)
WINDOW = 'shroomlight'       # glowing fill reads better than a dark hole at this size

# ---------------------------------------------------------------- right tower
RT_X = (11, 17)              # estimate: 7 wide
RT_Z = (0, 6)                # estimate: flush with the main face
RT_CHAMFER = 1               # estimate
RT_TOP = MAIN_TOP + 6        # user-given: about 6 higher than the main face -> 29
# (plain for now: flat top with a 1-block parapet edge)

# ---------------------------------------------------------------- ground
GROUND_X = (-14, 21)         # estimate
GROUND_Z = (-9, 8)           # estimate

# ---------------------------------------------------------------- material roles
# build_castle_front(world, palette) builds with these roles. AS_BUILT reproduces
# the current in-game materials exactly. Doors, planks, candles, lava, window and
# ground are fixed. A None value means "as built" for that part.
AS_BUILT = {
    'foundation': None,             # y 0..2 of walls/towers + recess floors/threshold/step
    'foundation_y': (0, 2),
    'wall': 'deepslate_bricks',
    'cracked': CRACKED,             # ratio of cracked variant in the wall role
    'entrance_cracked': None,       # as built the entrance walls use their own 12% mix;
                                    # a palette that sets 'cracked' uses it there too
    'structure': 'polished_deepslate',  # corner columns, ledge deck+stairs, cornice, lintel trim
    'corner_cap': None,             # top block of each corner column (None = structure)
    'merlon_cap': None,             # top course of merlons/parapet (None = wall)
    'carved': 'polished_deepslate',     # left tower band (y 15)
    'arch': 'tuff_bricks',
    'arch_accent': 'chiseled_tuff',
    'path': 'deepslate_tiles',
    'metal': 'gold_block',
    'cutout_stairs': 'deepslate_brick_stairs',
    # walking surfaces (see apply_floor). None = as built. A block name, or a
    # ('checker', block_a, block_b) tuple alternating by (x + z) parity.
    'floor': None,
}

# ---------------------------------------------------------------- cameras
ISO_MIN_LONG = 2000
OUT = 'out'


def inward(cells, x0, x1, z0, z1):
    """facing toward the inside for each edge cell of an x0..x1/z0..z1 footprint."""
    out = {}
    for (x, z) in cells:
        if z == z0:
            out[(x, z)] = '+z'
        elif z == z1:
            out[(x, z)] = '-z'
        elif x == x0:
            out[(x, z)] = '+x'
        else:
            out[(x, z)] = '-x'
    return out


def _crack(w, P, seed, where):
    cr = cracked_for(P['wall'])
    if cr and P['cracked'] > 0:
        w.replace(P['wall'], cr, P['cracked'], seed=seed, where=where)


def build_main_face(w, P):
    x0, x1 = MAIN_X
    z0, z1 = MAIN_Z
    w.fill(x0, 0, z0, x1, MAIN_TOP, z1, P['wall'])
    for x in range(x0, x1 + 1):
        if (x - x0) % 2 == 0:
            w.fill(x, MERLON_Y, z0, x, MERLON_Y, z0 + 1, P['merlon_cap'] or P['wall'])
    _crack(w, P, 3, None)


def build_left_tower(w, P):
    x0, x1 = LT_X
    z0, z1 = LT_Z
    wall, struct = P['wall'], P['structure']
    lower = chamfered(x0, x1, z0, z1, LT_CHAMFER)
    upper = chamfered(x0 + 1, x1 - 1, z0 + 1, z1 - 1, LT_CHAMFER)
    edge = ring(lower)
    face_in = inward(edge, x0, x1, z0, z1)
    # front chamfer cells (the two front corner columns)
    front_corners = [(x, z) for (x, z) in edge
                     if min(x - x0, x1 - x) + (z - z0) == LT_CHAMFER]

    for y in range(LT_LOWER_Y[0], LT_LOWER_Y[1] + 1):
        w.put_cells(lower, y, wall)
    lower_set, upper_set = set(lower), set(upper)
    _crack(w, P, 5, lambda x, y, z: (x, z) in lower_set and y <= LT_LOWER_Y[1])
    w.put_cells(edge, BAND_Y, P['carved'])
    for y in range(LT_LOWER_Y[0], LT_LOWER_Y[1] + 1):
        w.put_cells(front_corners, y, struct)                 # user-given
    if P['corner_cap']:
        w.put_cells(front_corners, LT_LOWER_Y[1], P['corner_cap'])

    # transition ledge: deck, normal stairs around the edge stepping
    # down outward (facing = tall back side = toward the tower)
    w.put_cells(lower, LT_LEDGE_Y, struct)
    for (x, z), f in face_in.items():
        w.put(x, LT_LEDGE_Y, z, stairs_for(struct), facing=f, half=LT_LEDGE_STAIR_HALF)

    # upper section, stepped in 1
    for y in range(LT_UPPER_Y[0], LT_UPPER_Y[1] + 1):
        w.put_cells(upper, y, wall)
    _crack(w, P, 6, lambda x, y, z: (x, z) in upper_set and y >= LT_UPPER_Y[0])

    # crown: cornice of upside-down stairs one block out, parapet, merlons, metal caps
    w.put_cells(upper, LT_CROWN_Y, struct)
    for (x, z), f in face_in.items():
        w.put(x, LT_CROWN_Y, z, stairs_for(struct), facing=f, half=LT_CROWN_STAIR_HALF)
    w.put_cells(edge, LT_PARAPET_Y, wall)
    cap = P['merlon_cap'] or wall
    # one corner merlon per corner: the chamfer cell on the front/back face
    corners = {(x0 + LT_CHAMFER, z0), (x1 - LT_CHAMFER, z0),
               (x0 + LT_CHAMFER, z1), (x1 - LT_CHAMFER, z1)}
    for (x, z) in edge:
        if (x, z) in corners:
            w.fill(x, LT_MERLON_Y, z, x, LT_CORNER_TOP, z, wall)
            w.put(x, LT_CORNER_TOP, z, cap)
            w.put(x, LT_GOLD_Y, z, P['metal'])
        elif (x + z) % 2 == 0:
            w.put(x, LT_MERLON_Y, z, cap)

    # window centred on the upper section's front face (z0 + 1)
    cx = (x0 + x1) // 2
    w.fill(cx, LT_WINDOW_Y[0], z0 + 1, cx, LT_WINDOW_Y[1], z0 + 1, WINDOW)


def build_right_tower(w, P):
    x0, x1 = RT_X
    z0, z1 = RT_Z
    foot = chamfered(x0, x1, z0, z1, RT_CHAMFER)
    for y in range(0, RT_TOP + 1):
        w.put_cells(foot, y, P['wall'])
    _crack(w, P, 8, lambda x, y, z: x >= x0)
    w.put_cells(ring(foot), RT_TOP + 1, P['merlon_cap'] or P['wall'])


def apply_foundation(w, P):
    """Lowest courses of every wall/tower -> foundation, where they are plain wall."""
    if not P['foundation']:
        return
    wall = {P['wall'], cracked_for(P['wall'])} - {None}
    y0, y1 = P['foundation_y']
    for pos, b in list(w.items()):
        if y0 <= pos[1] <= y1 and b.name in wall:
            w.put(*pos, P['foundation'])


def floor_block(spec, x, z, on_edge=False):
    """Block for a floor cell. spec: block name, ('checker', a, b) by (x+z)
    parity, or ('border', field, edge): `edge` on the outer ring of each floor
    area, `field` (itself any spec, e.g. a checker) inside."""
    if isinstance(spec, tuple):
        kind = spec[0]
        if kind == 'checker':
            return floor_block(spec[1] if (x + z) % 2 == 0 else spec[2], x, z)
        if kind == 'border':
            return floor_block(spec[2], x, z) if on_edge else floor_block(spec[1], x, z)
        raise ValueError(f'unknown floor spec {spec!r}')
    return spec


FLOOR_AREAS = ('wallwalk', 'lt_deck', 'lt_ledge', 'rt_deck', 'path', 'step', 'recess',
               'threshold')


def area_spec(spec, area):
    """A floor spec may be a dict {area: spec, 'default': spec} for per-area floors."""
    if isinstance(spec, dict):
        return spec.get(area, spec.get('default'))
    return spec


def floor_cells(w):
    """(x, y, z, kind, area) for every walking-surface block.

    kind is 'block' or 'step'; area names the floor area the cell belongs to
    (used to find each area's edge for bordered floors).
    """
    out = []
    # main face wall-walk: top course at MAIN_TOP wherever no merlon sits on it
    for x in range(MAIN_X[0], MAIN_X[1] + 1):
        for z in range(MAIN_Z[0], MAIN_Z[1] + 1):
            if w.get(x, MAIN_TOP, z) and not w.get(x, MAIN_TOP + 1, z):
                out.append((x, MAIN_TOP, z, 'block', 'wallwalk'))
    # left tower: crown deck inside the parapet, and the flat ledge corner cells
    x0, x1 = LT_X
    z0, z1 = LT_Z
    lower = chamfered(x0, x1, z0, z1, LT_CHAMFER)
    upper = set(chamfered(x0 + 1, x1 - 1, z0 + 1, z1 - 1, LT_CHAMFER))
    edge = set(ring(lower))
    for (x, z) in upper:
        out.append((x, LT_CROWN_Y, z, 'block', 'lt_deck'))
    for (x, z) in lower:
        if (x, z) not in edge and (x, z) not in upper:
            out.append((x, LT_LEDGE_Y, z, 'block', 'lt_ledge'))
    # right tower roof deck inside its parapet
    foot = chamfered(RT_X[0], RT_X[1], RT_Z[0], RT_Z[1], RT_CHAMFER)
    redge = set(ring(foot))
    for (x, z) in foot:
        if (x, z) not in redge:
            out.append((x, RT_TOP, z, 'block', 'rt_deck'))
    # entrance: path + step, recess floor, threshold
    for x in range(E.PATH_X[0], E.PATH_X[1] + 1):
        for z in range(E.PATH_Z[0], E.PATH_Z[1] + 1):
            out.append((x, E.PATH_TOP - 1, z, 'block', 'path'))
        out.append((x, E.PATH_TOP, E.STEP1_Z, 'step', 'step'))
    for x in range(E.OPENING_X[0], E.OPENING_X[1] + 1):
        for z in range(E.RECESS_Z[0], E.THRESHOLD_Z):
            out.append((x, E.RECESS_FLOOR_TOP - 1, z, 'block', 'recess'))
        for y in range(E.RECESS_FLOOR_TOP - 1, E.INNER_FLOOR_TOP):
            out.append((x, y, E.THRESHOLD_Z, 'block', 'threshold'))
    return out


# Which neighbours count as "outside" an area when finding its edge ring.
# The path's front end (z = PATH_Z[0]) and its step side are open ends, not
# edges: the border runs along the long sides against the lava.
_EDGE_SKIP = {
    'path': lambda x, z, dx, dz: dz != 0,
    'recess': lambda x, z, dx, dz: dz != 0,
}


def floor_edges(cells):
    """Set of (x, y, z) floor cells on the edge of their area (4-neighbour test)."""
    by_area = {}
    for (x, y, z, kind, area) in cells:
        by_area.setdefault(area, set()).add((x, z))
    edges = set()
    for (x, y, z, kind, area) in cells:
        mine = by_area[area]
        skip = _EDGE_SKIP.get(area)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if skip and skip(x, z, dx, dz):
                continue
            if (x + dx, z + dz) not in mine:
                edges.add((x, y, z))
                break
    return edges


# Areas that take the edge material entirely in a bordered floor (step and
# threshold read as a single band when they match the border).
BORDER_WHOLE_AREAS = {'step', 'threshold', 'lt_ledge'}


# Floor blocks with no vanilla stair variant -> stairs used for the front step.
STEP_STAIRS_FALLBACK = {'deepslate': 'cobbled_deepslate_stairs'}


def step_stairs_for(name):
    try:
        return stairs_for(name)
    except KeyError:
        return STEP_STAIRS_FALLBACK.get(name, 'polished_deepslate_stairs')


def apply_floor(w, P):
    """Re-material every walking surface with the floor role (geometry unchanged)."""
    spec = P['floor']
    if not spec:
        return
    cells = floor_cells(w)
    edges = floor_edges(cells)
    for (x, y, z, kind, area) in cells:
        b = w.get(x, y, z)
        assert b is not None, f'floor cell {(x, y, z)} is empty'
        aspec = area_spec(spec, area)
        if aspec is None:
            continue
        on_edge = (x, y, z) in edges or area in BORDER_WHOLE_AREAS
        name = floor_block(aspec, x, z, on_edge)
        if kind == 'step':
            w.put(x, y, z, step_stairs_for(name), **b.props)
        else:
            w.put(x, y, z, name)


def build_castle_front(w, palette=None):
    """Build the whole castle front into `w` using material roles.

    `palette` maps role -> block name and overrides AS_BUILT. The geometry is
    identical for every palette.
    """
    palette = dict(palette or {})
    if 'cracked' in palette and 'entrance_cracked' not in palette:
        palette['entrance_cracked'] = palette['cracked']
    P = {**AS_BUILT, **palette}
    w.fill(GROUND_X[0], -1, GROUND_Z[0], GROUND_X[1], -1, GROUND_Z[1], 'grass_block')
    build_main_face(w, P)
    E.build_entrance(w, fall_top=FALL_TOP, roles={
        'wall': P['wall'], 'cracked': P['entrance_cracked'], 'structure': P['structure'],
        'foundation': P['foundation'], 'path': P['path'], 'arch': P['arch'],
        'arch_accent': P['arch_accent'], 'cutout_stairs': P['cutout_stairs']})
    build_left_tower(w, P)
    build_right_tower(w, P)
    apply_foundation(w, P)
    apply_floor(w, P)
    return w


def build(palette=None):
    return build_castle_front(World(), palette)


world = build()

if __name__ == '__main__':
    x0, x1 = LT_X
    z0, _ = LT_Z
    cx = (x0 + x1) / 2 + 0.5
    render(world, iso('front-left'), f'{OUT}/castle_front_iso.png', min_long_side=ISO_MIN_LONG,
           title='Castle front: 3D view from front-left',
           note='Left tower 7 x 7, main face 14 wide x 23 tall, right tower to y 29. '
                'Most sizes are estimates.',
           labels=[
               L('Crown: cornice, merlons, gold caps (y 37-41)', (x0 + 1.5, LT_GOLD_Y + 1, z0 + 0.5), side='left'),
               L('Upper section stepped in 1 (y 27-36)', (x0 + 1, 33, z0 + 2), side='left'),
               L('Transition ledge, normal stairs (y 26)', (x0 + 0.5, LT_LEDGE_Y + 0.5, z0 + 2.5), side='left'),
               L('Left tower (projects 3)', (x0, 8, -1.5), side='left'),
               L('Polished corner columns', (x0 + 1, 4, z0 + 0.5), side='left'),
               L('Polished band (y 15)', (x0, BAND_Y + 0.5, 0.5), side='left'),
               L('Main face battlements (y 23-24)', (6.5, MERLON_Y + 1, 0), side='right'),
               L('Right tower (plain, to y 29)', (RT_X[0] + 2.5, 22, RT_Z[0]), side='right'),
               L('Polished lintel trim (y 13)', (5, 13.5, 0), side='right'),
               L('Lavafall cutout: upside-down stairs', (9.5, BAND_Y + 0.6, 0), side='right'),
               L('Lavafalls (from y 14)', (8.5, 10, -1), side='right'),
               L('Entrance: 12-tall opening, stepped overhang', (4, E.OPENING_TOP, 1.5), side='right'),
               L('4-wide lava channels', (8.5, 0, -6), side='right'),
           ])
    render(world, ortho('front'), f'{OUT}/castle_front_elevation.png', ruler=True, grid=True,
           title='Castle front: front elevation (1 square = 1 block)', style=Style(glow=0.3))
    render(world, iso('front-right'), f'{OUT}/castle_front_iso_right.png',
           min_long_side=ISO_MIN_LONG, title='Castle front: 3D view from front-right')
