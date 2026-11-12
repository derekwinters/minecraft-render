"""Concept 7: steampunk factory.

A brick factory hall with a copper sawtooth roof (glazed north lights), a
big iron-and-copper flywheel gear on its side wall, three tall brick
smokestacks with a little smoke, a copper water tower fed by a pipe that
runs on posts down the terraces from the lake, and a second pipe to the
existing house, restyled as a brick-and-copper workshop. All dimensions
are ESTIMATE (proposal); the site comes from meadow_site.py.

    python -m blockrender scenes/lucas_meadow/concept7_steampunk_factory.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import L  # noqa: E402
import meadow_site as S  # noqa: E402

# ---------------------------------------------------------------- factory (all ESTIMATE, proposal)
HALL_X = (22, 38)          # ESTIMATE: 17 wide
HALL_Z = (5, 13)           # ESTIMATE: 9 deep = three sawtooth bays of 3
HALL_WALL_H = 7            # ESTIMATE
TOOTH = 3                  # ESTIMATE: sawtooth bay depth
STACKS = [(24, 18), (29, 22), (34, 18)]   # ESTIMATE: (x of a 2x2 stack, height above ground)
STACK_Z = 15               # ESTIMATE: stacks stand just behind the hall
GEAR_C = (9, 3)            # ESTIMATE: gear centre (z, height above ground) on the left wall
GEAR_R = 3.2               # ESTIMATE: gear rim radius (teeth stick out ~1 more)
TOWER = (41, 43, 4, 6)     # ESTIMATE: water tank x0, x1, z0, z1
TOWER_LEGS = 5             # ESTIMATE: tank bottom height above ground
LAKE_PIPE_X = 42           # ESTIMATE: lake pipe runs along z at this x
LAKE_PIPE_END = 45         # ESTIMATE: intake stands in the lake at this z
HOUSE_PIPE_Y = 12          # ESTIMATE: pipe to the workshop, height (world y), clears the gear
HOUSE_PIPE_X = 7           # ESTIMATE: drops beside the workshop door
POST_EVERY = 5             # ESTIMATE: pipe support spacing

WALL = 'bricks'
BASE = 'polished_blackstone'
TRIM = 'copper_block'
ROOF = 'oxidized_copper_stairs'
PIPE = 'copper_pipe'
POST = 'cobbled_deepslate_wall'


def hall(w, g):
    x0, x1 = HALL_X
    z0, z1 = HALL_Z
    top = g + HALL_WALL_H - 1
    w.fill(x0 - 1, g - 1, z0 - 1, x1 + 1, g - 1, z1 + 1, BASE)
    w.hollow(x0, g, z0, x1, top, z1, WALL)
    w.clear(x0 + 1, g, z0 + 1, x1 - 1, top, z1 - 1)
    w.fill(x0, g, z0, x1, g, z1, BASE)                  # plinth course
    w.clear(x0 + 1, g, z0 + 1, x1 - 1, g, z1 - 1)
    w.fill(x0, top, z0, x1, top, z0, TRIM)              # copper cornice band
    for x in range(x0, x1 + 1, 4):                       # copper pilasters
        w.fill(x, g + 1, z0, x, top, z0, TRIM)
    # big double doors and tall windows on the front
    xm = (x0 + x1) // 2
    w.clear(xm - 1, g, z0, xm + 1, g + 3, z0)
    w.door(xm - 1, g, z0, 'iron_door', facing='-z', hinge='left')
    w.door(xm + 1, g, z0, 'iron_door', facing='-z', hinge='right')
    w.fill(xm - 1, g + 2, z0, xm + 1, g + 3, z0, 'iron_bars')
    for x in range(x0 + 1, x1):
        if (x - x0) % 4 in (1, 3) and abs(x - xm) > 2:
            w.fill(x, g + 2, z0, x, g + 4, z0, 'glass_pane')
    # sawtooth roof: glazed vertical face to the front, copper slope behind
    for k in range((z1 - z0 + 1) // TOOTH):
        zs = z0 + k * TOOTH
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1)
            w.fill(x, top + 1, zs, x, top + 2, zs, WALL if edge else 'glass_pane')
            w.put(x, top + 1, zs + 1, WALL)
            w.put(x, top + 3, zs, ROOF, facing='-z')
            w.put(x, top + 2, zs + 1, ROOF, facing='-z')
            w.put(x, top + 1, zs + 2, ROOF, facing='-z')


def gear(w, g):
    """Flywheel gear in the y-z plane on the outside of the left wall."""
    x = HALL_X[0] - 1
    zc, hc = GEAR_C
    yc = g + hc
    for dz in range(-5, 6):
        for dy in range(-5, 6):
            r = math.hypot(dz, dy)
            ang = math.atan2(dy, dz)
            tooth = (math.cos(8 * ang) > 0.55) and GEAR_R + 0.3 < r <= GEAR_R + 1.2
            rim = GEAR_R - 0.9 <= r <= GEAR_R + 0.3
            spoke = r < GEAR_R - 0.9 and (dz == 0 or dy == 0)
            if rim or tooth:
                w.put(x, yc + dy, zc + dz, 'iron_block')
            elif spoke:
                w.put(x, yc + dy, zc + dz, 'copper_block')
    w.put(x, yc, zc, 'polished_blackstone')
    w.put(x - 1, yc, zc, PIPE, axis='x', flange=True)    # axle


def stack(w, x, z, g, h):
    w.fill(x - 1, g - 1, z - 1, x + 2, g, z + 2, BASE)
    w.fill(x, g, z, x + 1, g + h - 1, z + 1, WALL)
    for y in (g + h // 3, g + 2 * h // 3):
        w.fill(x, y, z, x + 1, y, z + 1, TRIM)
    w.fill(x, g + h, z, x + 1, g + h, z + 1, 'polished_blackstone_bricks')
    # a little drifting smoke
    for i, (dx, dz) in enumerate([(0, 0), (1, 0), (1, 1), (2, 1)]):
        w.put(x + dx, g + h + 1 + i, z + dz, 'smoke')


def pipe_run(w, ground, pts, y):
    """Copper pipe at height y through (x, z) points (x first then z), on
    deepslate posts every POST_EVERY blocks."""
    n = 0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        sx = 1 if bx >= ax else -1
        for x in range(ax, bx + sx, sx):
            if x != bx or bz == az:
                w.put(x, y, az, PIPE, axis='x')
                n += 1
                _post(w, ground, x, az, y, n)
        sz = 1 if bz >= az else -1
        for z in range(az, bz + sz, sz):
            if (bx, y, z) in w and z == az:
                w.put(bx, y, z, PIPE, axis='z', flange=True)
            else:
                w.put(bx, y, z, PIPE, axis='z')
            n += 1
            _post(w, ground, bx, z, y, n)


def _post(w, ground, x, z, y, n):
    g = ground.get((x, z))
    if n % POST_EVERY == 0 and g is not None and w.get(x, g, z) is None:
        w.fill(x, g, z, x, y - 1, z, POST)


def build():
    w, ground = S.build_site()
    g = S.TOP_GROUND
    x0, x1 = HALL_X
    z0, z1 = HALL_Z
    S.level(w, ground, x0 - 6, x1 + 6, z0 - 3, STACK_Z + 3, g)
    for x in range(x0 - 2, x1 + 3):
        for z in range(z0 - 3, z0 - 1):
            S.surface(w, ground, x, z, 'gravel')          # yard in front
    hall(w, g)
    gear(w, g)
    for sx, h in STACKS:
        stack(w, sx, STACK_Z, g, h)
    # water tower on iron legs
    tx0, tx1, tz0, tz1 = TOWER
    ty = g + TOWER_LEGS
    for x in (tx0, tx1):
        for z in (tz0, tz1):
            w.fill(x, g, z, x, ty - 1, z, 'iron_bars')
    w.fill(tx0, ty, tz0, tx1, ty + 2, tz1, 'oxidized_copper')
    w.fill(tx0, ty + 3, tz0, tx1, ty + 3, tz1, 'copper_slab')
    w.put((tx0 + tx1) // 2, ty + 3, (tz0 + tz1) // 2, 'copper_block')
    # pipes: tower -> hall, lake -> tower, hall -> workshop
    pipe_run(w, ground, [(tx0 - 1, (tz0 + tz1) // 2), (x1 + 1, (tz0 + tz1) // 2)], ty)
    lz = tz1 + 1
    pipe_run(w, ground, [(LAKE_PIPE_X, lz), (LAKE_PIPE_X, LAKE_PIPE_END)], ty)
    w.fill(LAKE_PIPE_X, S.LAKE_SURFACE, LAKE_PIPE_END, LAKE_PIPE_X, ty - 1, LAKE_PIPE_END,
           PIPE, axis='y')
    w.put(LAKE_PIPE_X, S.LAKE_SURFACE - 1, LAKE_PIPE_END, 'polished_blackstone')  # intake
    hz = z1 + 1
    pipe_run(w, ground, [(x0 - 1, hz), (HOUSE_PIPE_X, hz), (HOUSE_PIPE_X, S.HOUSE_Z[0] - 1)],
             HOUSE_PIPE_Y)
    hg = S.HOUSE_GROUND
    w.fill(HOUSE_PIPE_X, hg, S.HOUSE_Z[0] - 1, HOUSE_PIPE_X, HOUSE_PIPE_Y - 1,
           S.HOUSE_Z[0] - 1, PIPE, axis='y')
    w.put(HOUSE_PIPE_X, hg, S.HOUSE_Z[0] - 1, 'copper_block')       # valve box
    # existing house as a brick-and-copper workshop with a little chimney
    S.house(w, wall=WALL, post='oxidized_copper', roof='copper_stairs', roof_top='copper_slab',
            floor=BASE)
    cx, cz = S.HOUSE_X[1] - 1, S.HOUSE_Z[1] - 1
    w.fill(cx, hg + S.HOUSE_WALL_H, cz, cx, hg + S.HOUSE_WALL_H + 4, cz, WALL)
    w.put(cx, hg + S.HOUSE_WALL_H + 5, cz, 'smoke')
    S.sunflowers(w, ground, n=12, keep_out=[(x0 - 7, 46, 0, 46)])
    return w


world = build()

if __name__ == '__main__':
    g = S.TOP_GROUND
    S.render_concept(world, 'concept7_steampunk_factory', 'Concept 7: Steampunk factory', [
        L('Smokestacks', (STACKS[1][0] + 1, g + STACKS[1][1] - 3, STACK_Z), side='right'),
        L('Factory hall, sawtooth copper roof', (HALL_X[1] - 2.5, g + HALL_WALL_H + 1.5, HALL_Z[0]),
          side='right'),
        L('Water tower, pipe from the lake', (TOWER[1] + 1, g + TOWER_LEGS + 1.5, TOWER[2] + 0.5),
          side='right'),
        L('Flywheel gear', (HALL_X[0] - 1, g + GEAR_C[1] + 0.5, GEAR_C[0] + 0.5), side='left'),
        S.house_label(),
    ])
