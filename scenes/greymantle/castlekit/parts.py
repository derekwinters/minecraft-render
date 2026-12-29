"""Layer 1: reusable parts, style-agnostic.

Every part draws on a Canvas (castlekit.canvas) in the building's local frame
and names ROLES, never blocks: 'wall', 'base', 'floor', 'feature', 'roof',
'roof_stairs', 'accent_a', 'accent_a_stairs', 'accent_b_stairs', 'bars',
'glass', 'banner', 'torch', 'rail', ... The style (styles/<name>.json) says
which block each role is. Measurements come in as plain arguments; forms
(castlekit.forms) read them from the building spec and the style.

The geometry here is the castle kit's (kit.py, castle_site.py), moved
unchanged so existing designs rebuild block for block.
"""


# ---------------------------------------------------------------- footprints
def perimeter(x0, x1, z0, z1):
    """Rim cells of a rectangle, (x, z), in a fixed order."""
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
            if x in (x0, x1) or z in (z0, z1)]


def cells(x0, x1, z0, z1):
    return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]


# ---------------------------------------------------------------- masses
def shell(c, x0, x1, z0, z1, y0, y1, role='wall', deck=True):
    """Hollow walls y0..y1 with a solid deck at y1 (a closed, capped box)."""
    c.hollow(x0, y0, z0, x1, y1, z1, role)
    if x1 - x0 >= 2 and z1 - z0 >= 2 and y1 - y0 >= 1:
        c.clear(x0 + 1, y0, z0 + 1, x1 - 1, y1 - 1, z1 - 1)
    if deck:
        c.fill(x0, y1, z0, x1, y1, z1, role)


def floor_slabs(c, x0, x1, z0, z1, ys, role='floor'):
    """Floor slab rows inside a shell (x0..x1, z0..z1 are the walls)."""
    for y in ys:
        c.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, role)


def band(c, x0, x1, z0, z1, y, role, only='wall'):
    """Flush course on the rectangle's rim at y, replacing only `only` blocks."""
    for x, z in perimeter(x0, x1, z0, z1):
        if c.is_role(x, y, z, only):
            c.put(x, y, z, role)


def course(c, x0, x1, z0, z1, y, role, skip_taken=True):
    """Projecting upside-down stair ring one block out of a rectangle
    (corbel course, machicolation corbels)."""
    ring = [(x, z0 - 1, '+z') for x in range(x0 - 1, x1 + 2)] + \
           [(x, z1 + 1, '-z') for x in range(x0 - 1, x1 + 2)] + \
           [(x0 - 1, z, '+x') for z in range(z0, z1 + 1)] + \
           [(x1 + 1, z, '-x') for z in range(z0, z1 + 1)]
    for x, z, f in ring:
        if skip_taken and c.get(x, y, z) is not None:
            continue
        c.put(x, y, z, role, facing=f, half='top')


def crenellate(c, x0, x1, z0, z1, y, role='wall'):
    """Merlons on the rim, counted from the nearer corner of each edge
    (corners solid, then every other block): mirror-symmetric on every edge;
    an even-length edge gets a 2-wide merlon in its middle."""
    for x, z in perimeter(x0, x1, z0, z1):
        d = min(x - x0, x1 - x) if z in (z0, z1) else min(z - z0, z1 - z)
        if d % 2 == 0:
            c.put(x, y, z, role)


def machicolation(c, x0, x1, z0, z1, y, corbel='accent_a_stairs', parapet='wall'):
    """Corbel ring one block out at y, a parapet row on it at y + 1 and
    symmetric merlons at y + 2 (wall head of a tower or gate body)."""
    course(c, x0, x1, z0, z1, y, corbel)
    for x, z in perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if c.get(x, y + 1, z) is None:
            c.put(x, y + 1, z, parapet)
    crenellate(c, x0 - 1, x1 + 1, z0 - 1, z1 + 1, y + 2, parapet)


def rail_head(c, x0, x1, z0, z1, y, rail='rail_dark', post='post_dark', light='lantern',
              post_rows=2, foot=True, lamps=None, skip=()):
    """A railed wall head on the rim of x0..x1, z0..z1 at y (the wall-rail
    top of the curtain on a tower or gate body, in place of merlons): a
    continuous `rail` on every free rim cell, a `post` block at each corner
    and, at the corners in `lamps` (default all four), a lantern post on it:
    `post_rows` more `rail` blocks and a `light` on top, the post's `foot`
    (the parapet block under it, at y - 1) turned to `post` too, so the post
    reads as one column down to the corbels. Rim cells in `skip` (x, z), or
    taken at y, are left. Returns the lantern-post corners."""
    corners = [(x0, z0), (x1, z0), (x0, z1), (x1, z1)]
    lamps = corners if lamps is None else [q for q in corners if q in lamps]
    for x, z in perimeter(x0, x1, z0, z1):
        if (x, z) in skip or c.get(x, y, z) is not None:
            continue
        c.put(x, y, z, post if (x, z) in corners else rail)
    for x, z in lamps:
        if (x, z) in skip:
            continue
        if foot and c.get(x, y - 1, z) is not None:
            c.put(x, y - 1, z, post)
        for k in range(1, post_rows + 1):
            c.put(x, y + k, z, rail)
        c.put(x, y + post_rows + 1, z, light)
    return lamps


# ---------------------------------------------------------------- roofs
def hip_roof(c, x0, x1, z0, z1, y, stairs='roof_stairs', cap='roof', overhang=0):
    """Hipped / pyramid roof of stair rings over x0..x1, z0..z1 from y up.
    Square footprints give a spire; long ones a ridge. Returns top y."""
    x0, x1, z0, z1 = x0 - overhang, x1 + overhang, z0 - overhang, z1 + overhang
    yy = y
    while x0 <= x1 and z0 <= z1:
        if x1 - x0 <= 1 or z1 - z0 <= 1:
            c.fill(x0, yy, z0, x1, yy, z1, cap)
            break
        for x in range(x0, x1 + 1):
            c.put(x, yy, z0, stairs, facing='+z')
            c.put(x, yy, z1, stairs, facing='-z')
        for z in range(z0 + 1, z1):
            c.put(x0, yy, z, stairs, facing='+x')
            c.put(x1, yy, z, stairs, facing='-x')
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
        yy += 1
    return yy


# ---------------------------------------------------------------- openings
def slit(c, x, y, z, h=2):
    """Arrow slit: an open gap h rows tall."""
    for k in range(h):
        c.remove(x, y + k, z)


def window(c, x, y, z, h=2, axis='x', role='glass'):
    for k in range(h):
        c.put(x, y + k, z, role, axis=axis)


def arch(c, x0, x1, y0, h, z, ring='accent_a', key='feature', springer='accent_b_stairs',
         teeth='bars'):
    """Voussoir ring round an opening x0..x1, y0..y0+h-1 on the plane z:
    jambs, the head row over the opening and a pointed tip over the centre
    (1 block for an odd width, a pair for an even one), keystone(s) in the
    head row, springers in the top corners and portcullis teeth between.
    Returns the centre columns."""
    xm = (x0 + x1) // 2
    mid = sorted({xm, x0 + x1 - xm})
    pts = [(x0 - 1, y) for y in range(y0 + 1, y0 + h + 1)] + \
          [(x1 + 1, y) for y in range(y0 + 1, y0 + h + 1)] + \
          [(x, y0 + h) for x in range(x0, x1 + 1)] + \
          [(x, y0 + h + 1) for x in mid]
    for x, y in pts:
        c.put(x, y, z, ring)
    for x in mid:
        c.put(x, y0 + h, z, key)
    c.put(x0, y0 + h - 1, z, springer, facing='-x', half='top')
    c.put(x1, y0 + h - 1, z, springer, facing='+x', half='top')
    if teeth:
        for x in range(x0 + 1, x1):
            c.put(x, y0 + h - 1, z, teeth)
    return mid


def passage(c, x0, x1, z0, z1, y0, h, lintel='wall'):
    """Cut a passage x0..x1 through z0..z1, h rows from y0, with a solid
    lintel row over both side jambs along its whole depth."""
    c.clear(x0, y0, z0, x1, y0 + h - 1, z1)
    for z in range(z0, z1 + 1):
        for x in (x0 - 1, x1 + 1):
            c.put(x, y0 + h, z, lintel)


# ---------------------------------------------------------------- dressing
def banner(c, x, y, z, wall, role='banner'):
    """Banner hanging on the wall at side `wall` of cell (x, y, z)."""
    c.put(x, y, z, role, wall=wall)


def torch(c, x, y, z, wall, role='torch'):
    c.put(x, y, z, role, wall=wall)


def lantern_post(c, x, y, z, h=2, post='fence', light='lantern'):
    c.fill(x, y, z, x, y + h - 1, z, post)
    c.put(x, y + h, z, light)


# ---------------------------------------------------------------- towers
def tower(c, x0, x1, z0, z1, y0, y1, slit_ys=(), slit_h=2, slit_faces=(), base='base',
          role='wall'):
    """Square tower shell with a base course and arrow slits.
    slit_faces: (x, z) cells on the shell's rim that get a slit at every y in
    slit_ys."""
    shell(c, x0, x1, z0, z1, y0, y1, role)
    band(c, x0, x1, z0, z1, y0, base, only=role)
    for y in slit_ys:
        for x, z in slit_faces:
            slit(c, x, y, z, h=slit_h)


# ---------------------------------------------------------------- foundations
def foundation(c, cols, ground=None, batter=None, batter_every=4, role='base',
               terrain=None):
    """Plinth under the columns `cols` (local (x, z)): built up in `role` from
    the terrain to y = -1, or the terrain cut down to y = 0. ground(x, z) ->
    local ground height (default flat at 0, the walking level). batter =
    (dx, dz): below -batter_every the plinth steps out 1, below
    -2 * batter_every out 2. Columns that already carry a block at y -1..1
    that is not terrain (the style's terrain list) are left alone."""
    gnd = ground or (lambda x, z: 0)
    terrain = c.R.style.terrain if terrain is None else terrain
    cols = [(x, z) for x, z in cols if not any(
        (b := c.get(x, y, z)) is not None and b.name not in terrain for y in (-1, 0, 1))]
    for x, z in cols:
        gr = gnd(x, z)
        if gr is None:
            continue
        if gr <= 0:
            c.fill(x, gr - 1, z, x, -1, z, role)
        else:
            c.clear(x, 0, z, x, gr - 1, z)
            c.put(x, -1, z, role)
    if not batter:
        return
    have = set(cols)
    dx, dz = batter
    for x, z in cols:
        for k in (1, 2):
            px, pz = x + dx * k, z + dz * k
            if (px, pz) in have:
                break
            gr = gnd(px, pz)
            top = -1 - batter_every * k
            if gr is None or gr - 1 > top:
                break
            c.fill(px, gr - 1, pz, px, top, pz, role)


# ---------------------------------------------------------------- walls
def wall_run(c, xs, p, phase=0, rail=True, coping='accent_a_slab'):
    """Curtain run on the local columns xs (a run, or a run with gaps):
    p.wall_thick rows from the field face (z 0) into the ward, solid to the walk at p.wall_walk; z 0 the field-side
    parapet with merlons on even columns ((x + phase) even), the walk on
    p.walk_rows, the inner railing on p.rail_row. Coping in `coping` on the
    merlons and crenels, a 'base' foot on the field face."""
    walk = p.wall_walk
    for x in xs:
        for z in range(p.wall_thick):
            c.fill(x, 0, z, x, walk - 1, z, 'wall')
        c.put(x, 0, 0, 'base')
        c.put(x, walk, 0, 'wall')
        if (x + phase) % 2 == 0:
            c.put(x, walk + 1, 0, 'wall')
            c.put(x, walk + 2, 0, coping)
        else:
            c.put(x, walk + 1, 0, coping)
        if rail:
            c.put(x, walk, p.rail_row, 'rail')
    return dict(walk=walk)


# ---------------------------------------------------------------- fences and stairs
def fence(c, cells, y, role='fence', gates=None, gate_role='fence_gate'):
    """Fence along the local cells [(x, z), ...] at y; gates = {(x, z): facing}
    puts a fence gate (the gate role) there instead."""
    gates = gates or {}
    for x, z in cells:
        if (x, z) in gates:
            c.put(x, y, z, gate_role, facing=gates[(x, z)])
        else:
            c.put(x, y, z, role)


def stair_flight(c, s0, s1, start, y_lo, y_hi, facing, step='trim_stairs', fill='base',
                 headroom=4):
    """Stair flight climbing toward `facing` from walking level y_lo to y_hi
    (kit.flight). (s0..s1) is the flight's width across, `start` the first
    (lowest) step's position along: for +z / -z facing s is x and start is z,
    for +x / -x s is z and start is x. Each step is filled solid under it
    down to y_lo - 1 and cleared `headroom` rows above."""
    d = {'+z': (0, 1), '-z': (0, -1), '+x': (1, 0), '-x': (-1, 0)}[facing]
    for k in range(y_hi - y_lo):
        y = y_lo + k
        for s in range(s0, s1 + 1):
            if facing in ('+z', '-z'):
                px, pz = s, start + d[1] * k
            else:
                px, pz = start + d[0] * k, s
            if k:
                c.fill(px, y_lo - 1, pz, px, y - 1, pz, fill)
            c.put(px, y, pz, step, facing=facing)
            c.clear(px, y + 1, pz, px, y + headroom, pz)


def cellar(c, x0, x1, z0, z1, depth, top='base', wall='vault_wall', wall_base='vault_wall_base',
           floor='vault_floor', slab='vault_slab', ceiling='vault_slab'):
    """Basement (storage cellar) under a building whose outer walls stand on
    x0..x1, z0..z1, in the stonemason vault's roles (workshop_vault): the
    cellar walks at y B = -depth on a 2-thick floor (`slab` at B - 2, `floor`
    at B - 1); a 1-thick perimeter ring on the wall line from B - 2 up to
    y -2 (`wall_base` on the walking row, `wall` above) and `top` at y -1
    under the walls; the inside cleared from B to y -3; the ceiling's lower
    row (y -2) in `ceiling`. y -1 inside (the ground floor's own floor) is
    left to the caller. depth = one storey (4 clear rows over a 2-thick
    slab) by default in the forms that use it. Returns B."""
    B = -depth
    for y in range(B - 2, 0):
        role = top if y == -1 else (wall_base if y == B else wall)
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                c.put(x, y, z, role)
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                c.put(x, y, z, role)
    c.fill(x0 + 1, B - 2, z0 + 1, x1 - 1, B - 2, z1 - 1, slab)
    c.fill(x0 + 1, B - 1, z0 + 1, x1 - 1, B - 1, z1 - 1, floor)
    c.clear(x0 + 1, B, z0 + 1, x1 - 1, -3, z1 - 1)
    c.fill(x0 + 1, -2, z0 + 1, x1 - 1, -2, z1 - 1, ceiling)
    return B


def cellar_stair(c, s, start, depth, facing, step='vault_stairs', fill='vault_wall', headroom=3):
    """The stair down to a cellar(): a straight flight 1 wide (s is the
    across coordinate, x for a +z / -z flight, z for a +x / -x flight),
    `depth` steps climbing toward `facing` from the cellar's walking level
    (-depth, the lowest tread at `start` along) to the ground floor (the top
    tread at y -1, flush with the floor; the ground-floor landing is the next
    cell on). Solid `fill` under every tread (stair_flight), `headroom` clear
    rows above each tread (through the ground floor slab where the flight
    passes under it). Returns the treads [(x, y, z)], lowest first."""
    stair_flight(c, s, s, start, -depth, 0, facing, step=step, fill=fill, headroom=headroom)
    d = {'+z': (0, 1), '-z': (0, -1), '+x': (1, 0), '-x': (-1, 0)}[facing]
    out = []
    for k in range(depth):
        if facing in ('+z', '-z'):
            out.append((s, -depth + k, start + d[1] * k))
        else:
            out.append((start + d[0] * k, -depth + k, s))
    return out


def check_stair(c, treads, facing, headroom=3, step=None, landings=None):
    """Assert a straight flight is walkable: consecutive treads rise by 1
    toward `facing`, each tread is a stair block facing that way, `headroom`
    rows above every tread are clear, and the cells one past the top and one
    before the bottom tread (the landings) are clear for 2 rows over a solid
    floor. landings = ((x, z) beside the top tread, (x, z) beside the bottom
    tread) names landings off to the side instead (a flight that turns).
    Returns the number of treads."""
    d = {'+z': (0, 1), '-z': (0, -1), '+x': (1, 0), '-x': (-1, 0)}[facing]
    for k, (x, y, z) in enumerate(treads):
        b = c.get(x, y, z)
        assert b is not None and b.name.endswith('_stairs') and b.props.get('facing') == facing, \
            f'tread {k} at {(x, y, z)}: {b}'
        if step is not None:
            assert c.is_role(x, y, z, step), f'tread {k}: not {step}'
        if k:
            px, py, pz = treads[k - 1]
            assert (x - px, y - py, z - pz) == (d[0], 1, d[1]), f'tread {k} does not follow {k - 1}'
        for dy in range(1, headroom + 1):
            assert c.get(x, y + dy, z) is None, f'headroom blocked over tread {k} at y {y + dy}'
    for k, ((x, y, z), sgn, dy) in enumerate(((treads[-1], 1, 1), (treads[0], -1, 0))):
        lx, lz = x + sgn * d[0], z + sgn * d[1]
        if landings and landings[k]:
            lx, lz = landings[k]
        assert c.get(lx, y + dy, lz) is None and c.get(lx, y + dy + 1, lz) is None, \
            f'landing at {(lx, y + dy, lz)} blocked'
        assert c.get(lx, y + dy - 1, lz) is not None, f'landing at {(lx, y + dy, lz)} has no floor'
    return len(treads)


# ---------------------------------------------------------------- newel stair
# A stair that winds round a newel post on a cycle of cells, one storey per
# lap or less: interiors.py's validated tower-house stair (INTERIORS.md
# "Newel stair"), moved here so the castlekit forms and the interiors
# fit-outs share one implementation. Cells are (x, z) in the canvas frame; a
# path is [((x, z), walking y, kind)], kind 'land<k>' (a landing on floor k)
# or 'step' (a tread, its block one row under the walking y).
STAIR_NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def stair_nb(cell):
    """The 4 cells beside `cell`."""
    return [(cell[0] + dx, cell[1] + dz) for dx, dz in STAIR_NB4]


def step_dir(a, b):
    """Facing from cell a to the next cell b ('+x', '-x', '+z', '-z')."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    return {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(dx, dz)]


def stair_path(cycle, start, landings, floors, steps):
    """[(cell, walking y, kind)] along a cycle of cells. Storey k:
    landings[k] cells at floors[k], then `steps` treads rising 1 each; the
    next rise lands on floors[k + 1]. kind: 'land<k>' or 'step'."""
    out, i, n = [], start, len(cycle)
    for k, ln in enumerate(landings):
        F = floors[k]
        for _ in range(ln):
            out.append((cycle[i % n], F, f'land{k}'))
            i += 1
        for j in range(1, steps + 1):
            out.append((cycle[i % n], F + j, 'step'))
            i += 1
    out.append((cycle[i % n], floors[len(landings)], f'land{len(landings)}'))
    return out


def cut_stair(c, path, floors, tread, landing=None):
    """Treads (role `tread`, facing up the stair), a full `landing` block
    under every 'turn' cell (a flat landing between flights, see
    landing_stair_path), a 2-block headroom cut over every walking cell, and
    a tidy opening: where the cut took only one layer of a slab, take the
    other too (unless it carries a tread or landing), so a floor is 2 thick
    or open."""
    for (cell, s, kind), nxt in zip(path, path[1:] + [None]):
        if kind == 'step':
            c.put(cell[0], s - 1, cell[1], tread, facing=step_dir(cell, nxt[0]))
        elif kind == 'turn':
            c.put(cell[0], s - 1, cell[1], landing)
    for (cell, s, kind) in path:
        for y in (s, s + 1):
            if c.get(cell[0], y, cell[1]) is not None and not c.is_role(cell[0], y, cell[1], tread):
                c.remove(cell[0], y, cell[1])
    support = {(cell, s - 1) for (cell, s, kind) in path}
    cells_ = {cell for cell, _, _ in path}
    for F in floors[1:]:
        for cell in cells_:
            have = [y for y in (F - 2, F - 1) if c.get(cell[0], y, cell[1]) is not None]
            if len(have) == 1 and (cell, have[0]) not in support:
                if not c.is_role(cell[0], have[0], cell[1], tread):
                    c.remove(cell[0], have[0], cell[1])


def stair_holes(c, path, F):
    """Stair cells with no floor block under the walking level F."""
    return {cell for cell, _, _ in path if c.get(cell[0], F - 1, cell[1]) is None}


def stair_landing(path, k):
    """The landing cells on floor k."""
    return [cell for (cell, s, kind) in path if kind == f'land{k}']


def stair_rail_cells(c, path, k, F, room, storey, openings=True):
    """Room cells that need a guard rail on floor k: next to an opening
    (unless openings is False: the ground floor, whose ground may not be
    drawn) or to a tread or turn landing 2+ above the floor, except the way
    off the landing."""
    land = stair_landing(path, k)
    exits = {e for cell in land for e in stair_nb(cell)}
    danger = (stair_holes(c, path, F) if openings else set()) | {cell for (cell, s, kind) in path
                                        if not kind.startswith('land') and F + 2 <= s < F + storey}
    return [e for e in room if e not in exits and e not in land and
            any(n in danger for n in stair_nb(e))]


def stair_rails(c, path, floors, interior, solid, storey, ground='rail', upper='timber_fence'):
    """Guard rails round the stair on every floor (`ground` on floor 0,
    `upper` above), only in empty cells. On the floors below the top the
    whole stair cycle is kept clear; on the top floor only its opening."""
    cyc = {cell for cell, _, _ in path}
    n = len(floors) - 1
    for k, F in enumerate(floors):
        skip = solid | (cyc if k < n else stair_holes(c, path, F))
        room = [cell for cell in interior if cell not in skip]
        for (x, z) in stair_rail_cells(c, path, k, F, room, storey, openings=k > 0):
            if c.get(x, F, z) is None:
                c.put(x, F, z, ground if k == 0 else upper)


def newel_stair(c, cycle, newel, start, landings, floors, newel_y, interior, solid=(),
                storey=6, tread='stair_tread', post='stair_newel', post_cap='rail',
                rail_ground='rail', rail='timber_fence'):
    """A newel stair: the `post` column at cell `newel` from newel_y[0] to
    newel_y[1] (capped with `post_cap` one row up), treads on `cycle` from
    index `start` (storey - 1 treads per storey, landings[k] landing cells on
    floor k, floors = walking levels ground first, the last one the top
    landing), the slab opening and guard rails (stair_rails). interior: the
    room's (x, z) cells; solid: cells that rails must keep off. Returns the
    path (stair_path)."""
    cycle = [tuple(cell) for cell in cycle]
    path = stair_path(cycle, start, landings, floors, storey - 1)
    nx, nz = newel
    c.fill(nx, newel_y[0], nz, nx, newel_y[1], nz, post)
    if post_cap:
        c.put(nx, newel_y[1] + 1, nz, post_cap)
    cut_stair(c, path, floors, tread)
    stair_rails(c, path, floors, list(interior), set(solid) | {(nx, nz)}, storey,
                rail_ground, rail)
    return path


# ---------------------------------------------------------------- landing stair
# A stair that only climbs on straight runs and changes direction only on
# flat landings: one lap of a closed loop of cells per storey. A cell of the
# loop where the walking direction changes (a corner) is a turn cell, walked
# level with the cell before it; every other cell rises 1. A 2 x 5 loop is
# a switchback (dogleg): 3 treads up one lane, a 2-cell half-landing across
# the end, 3 treads back down the other lane (the top one set in the next
# floor, flush with it), and a 2-cell landing on the floor at the other end
# to turn into the next flight.
def stair_turns(cycle):
    """Indices of the cells of a closed loop where the walking direction
    changes (the corners)."""
    n = len(cycle)
    return {i for i in range(n)
            if step_dir(cycle[i - 1], cycle[i]) != step_dir(cycle[i], cycle[(i + 1) % n])}


def landing_stair_path(cycle, start, floors):
    """[(cell, walking y, kind)] round a closed loop of cells from index
    `start`, walking at floors[0], up to the first turn cell at floors[-1].
    Turn cells (stair_turns) are level with the cell before them, every
    other cell rises 1 and is a tread, so one lap climbs len(cycle) - turns
    rows: that must be the storey (floors equally spaced), or a whole number
    of storeys (a loop that winds round the room over several floors, every
    floor reached on a straight cell followed by a turn). The last rise of
    each flight onto a floor is a tread too, its block in the floor's top
    slab row, flush with the floor; the turn cells after it are the floor
    landing. kind: 'land<k>' for a cell walked flat at floor k's level (the
    start and the turns on that floor), 'turn' for a flat landing between
    floors, 'step' for a tread."""
    n = len(cycle)
    turns = stair_turns(cycle)
    lap = n - len(turns)
    gaps = {b - a for a, b in zip(floors, floors[1:])}
    assert len(gaps) == 1 and lap % gaps.pop() == 0, (lap, floors)
    assert start % n not in turns, 'start on a straight cell (the floor arrival)'
    level = {F: k for k, F in enumerate(floors)}
    i, s = start, floors[0]
    out = [(cycle[i % n], s, 'land0')]
    while s < floors[-1] or out[-1][2] == 'step':
        i += 1
        turn = i % n in turns
        if not turn:
            s += 1
        assert s <= floors[-1], 'a tread rises past the top floor (no turn after the arrival)'
        kind = 'step' if not turn else f'land{level[s]}' if s in level else 'turn'
        out.append((cycle[i % n], s, kind))
    return out


def landing_stair(c, cycle, start, floors, interior, solid=(), storey=6, tread='stair_tread',
                  landing='stair_newel', rail_ground='rail', rail='timber_fence'):
    """A landing (switchback) stair: treads (role `tread`) on the straight
    cells of the loop `cycle` from index `start`, a full `landing` block
    under every turn cell between floors, the slab openings and guard rails
    (stair_rails), one lap per storey (floors = walking levels ground first,
    the last one the top floor). interior: the room's (x, z) cells; solid:
    cells that rails must keep off. Returns the path (landing_stair_path)."""
    cycle = [tuple(cell) for cell in cycle]
    path = landing_stair_path(cycle, start, floors)
    assert floors[1] - floors[0] == storey, (floors, storey)
    cut_stair(c, path, floors, tread, landing)
    stair_rails(c, path, floors, list(interior), set(solid), storey, rail_ground, rail)
    return path


# ---------------------------------------------------------------- fit-outs (furniture)
BED_STEP = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def fit_out(c, pieces, cell, floors):
    """Furniture into a finished shell: every piece of a fit-out table
    (castlekit.fitouts.Piece) on its floor. cell(ix, iz) -> local (x, z) of
    an interior cell; floors: the walking levels, ground first. A 'block'
    piece puts its role at every cell x row (row 0 = on the floor); a 'bed'
    piece's cell is the foot, the head one step toward props['facing'].
    Places only; never removes. Returns [(piece, [(x, y, z)] placed)]."""
    out = []
    for pc in pieces:
        F = floors[pc.floor]
        props = dict(pc.props or {})
        placed = []
        for q in pc.cells:
            x, z = cell(q)
            for r in pc.rows:
                if pc.kind == 'bed':
                    dx, dz = BED_STEP[props['facing']]
                    c.put(x, F + r, z, pc.role, part='foot', **props)
                    c.put(x + dx, F + r, z + dz, pc.role, part='head', **props)
                    placed += [(x, F + r, z), (x + dx, F + r, z + dz)]
                else:
                    c.put(x, F + r, z, pc.role, **props)
                    placed.append((x, F + r, z))
        out.append((pc, placed))
    return out


# ---------------------------------------------------------------- roofs (profiles)
def gable_profile(c, x0, x1, za, zb, zr, yr, stairs='roof_stairs', cap='roof'):
    """Low gable along x over x0..x1: one row per z from za to zb, the ridge
    row zr at yr in `cap`, each row away from it one lower in `stairs`
    facing up the slope. Returns [(z, y, facing or None)] per row."""
    rows = []
    for z in range(za, zb + 1):
        f = '+z' if z < zr else '-z' if z > zr else None
        rows.append((z, yr - abs(z - zr), f))
    for z, y, f in rows:
        for x in range(x0, x1 + 1):
            if f is None:
                c.put(x, y, z, cap)
            else:
                c.put(x, y, z, stairs, facing=f)
    return rows


def gable_ends(c, xs, rows, z0, z1, y_from, role='wall'):
    """Fill the gable triangles at the columns xs under a gable_profile's rows,
    from y_from up to the row under the roof, between z0 and z1."""
    for x in xs:
        for z, y, _ in rows:
            if z0 <= z <= z1:
                for yy in range(y_from, y):
                    c.put(x, yy, z, role)


# ---------------------------------------------------------------- trees
def _h(seed, lo, hi):
    return lo + (seed * 2654435761 >> 7) % (hi - lo + 1)


def _leaf(c, x, y, z, role):
    if c.get(x, y, z) is None:
        c.put(x, y, z, role)


def _blob(c, x0, x1, z0, z1, y, r, role, seed=0):
    for x in range(x0 - r, x1 + r + 1):
        for z in range(z0 - r, z1 + r + 1):
            dx = max(0, x0 - x, x - x1)
            dz = max(0, z0 - z, z - z1)
            if dx == r and dz == r and r > 0:
                if r == 1 or (x * 7 + z * 13 + y + seed) % 3:
                    continue
            _leaf(c, x, y, z, role)


def tree(c, x, y, z, seed=0, log='tree_log', leaves='tree_leaves', taller=0):
    """Broadleaf tree (farm_kit.grow 'oak'; taller=1 for 'birch'): trunk at
    (x, z) standing on y, ragged leaf layers seeded by `seed` and the local
    position. Returns the top y."""
    h = _h(seed, 4, 6) + taller
    c.fill(x, y, z, x, y + h - 1, z, log)
    for dy in range(h - 3, h + 1):
        _blob(c, x, x, z, z, y + dy, 2 if dy < h - 1 else 1, leaves, seed=seed)
    return y + h


# ---------------------------------------------------------------- ring pieces
OUT_VEC = {'-z': (0, -1), '+z': (0, 1), '-x': (-1, 0), '+x': (1, 0)}
INV = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}


def crenellate_alt(c, x0, x1, z0, z1, y, role='wall'):
    """Merlons on the rim at y: the corners and every block with (x + z) even
    (castle_site.crenellate; parity in the canvas frame)."""
    for x, z in perimeter(x0, x1, z0, z1):
        if (x in (x0, x1) and z in (z0, z1)) or (x + z) % 2 == 0:
            c.put(x, y, z, role)


def cap_merlons(c, x0, x1, z0, z1, y, role):
    """A cap (slab) on every merlon standing on the rim at y."""
    for x, z in perimeter(x0, x1, z0, z1):
        if c.get(x, y, z) is not None:
            c.put(x, y + 1, z, role)


def tower_shell(c, box, y0, n, p, ladder_wall, role='wall', floor='floor', ladder='ladder'):
    """Hollow tower box (x0, x1, z0, z1) from y0: n storeys of the style
    (walls to y0 + n * storey - 1), floor slabs at every storey (the top one
    the roof deck) and a ladder in the inner corner by `ladder_wall` up
    through every floor onto the deck (kit._tower_shell). Returns the top
    wall row."""
    x0, x1, z0, z1 = box
    top = y0 + p.storey * n - 1
    shell(c, x0, x1, z0, z1, y0, top, role)
    for k in range(1, n + 1):
        for y in p.slab_rows(k):
            c.fill(x0 + 1, y0 + y, z0 + 1, x1 - 1, y0 + y, z1 - 1, floor)
    lx, lz = {'-x': (x0 + 1, z0 + 1), '+x': (x1 - 1, z1 - 1),
              '-z': (x1 - 1, z0 + 1), '+z': (x0 + 1, z1 - 1)}[ladder_wall]
    for y in range(y0, top + 1):
        c.put(lx, y, lz, ladder, wall=ladder_wall)
    return top


def walk_door(c, xz, u, p, walk):
    """2 x walk_door_h opening for the wall walk through a tower face at u
    (xz(u, d) -> ward (x, z): a kit side frame)."""
    for d in p.walk_rows:
        x, z = xz(u, d)
        c.clear(x, walk, z, x, walk + p.walk_door_h - 1, z)


def side_frame(ring, side):
    """The kit's frame of one side of a ring (x0, x1, z0, z1 = the field
    faces): (u, d) -> ward (x, z), u along the side increasing with ward x
    (front, back) or z (left, right), d from the field face into the ward;
    plus the side's outward direction and length (kit.frame)."""
    rx0, rx1, rz0, rz1 = ring
    f = {'front': (lambda u, d: (rx0 + u, rz0 + d), '-z', rx1 - rx0 + 1),
         'back': (lambda u, d: (rx0 + u, rz1 - d), '+z', rx1 - rx0 + 1),
         'left': (lambda u, d: (rx0 + d, rz0 + u), '-x', rz1 - rz0 + 1),
         'right': (lambda u, d: (rx1 - d, rz0 + u), '+x', rz1 - rz0 + 1)}
    return f[side]


def bbox(pts):
    xs = [x for x, _ in pts]
    zs = [z for _, z in pts]
    return min(xs), max(xs), min(zs), max(zs)


def pad(c, x0, x1, z0, z1, ground=None, top='pad', fill='base', edge=None, retain='wall'):
    """Plot pad (castle_site.plinth without buttresses): every column of
    x0..x1, z0..z1 cleared above y 0 and filled in `fill` from the terrain
    (ground(x, z), default flat at 0) to y -2, with `top` at y -1 (`edge` on
    the rim, default the same); banks left above y 0 just outside are faced
    in `retain`."""
    gnd = ground or (lambda x, z: 0)
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x0 <= x <= x1 and z0 <= z <= z1:
                continue
            gr = gnd(x, z)
            if gr is not None and gr > 0:
                c.fill(x, 0, z, x, gr - 1, z, retain)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            gr = gnd(x, z)
            c.clear(x, 0, z, x, 40, z)
            c.fill(x, min(gr, 0) - 1, z, x, -2, z, fill)
            rim = x in (x0, x1) or z in (z0, z1)
            c.put(x, -1, z, (edge or top) if rim else top)


# ---------------------------------------------------------------- steep roofs, spires
def steep_gable(c, x0, x1, z0, z1, y, axis, gable='wall', eaves=0, verge=0, crow=None,
                cap='roof', stairs='roof_stairs'):
    """Steep roof (two rows per step) over x0..x1, z0..z1 from y (kit.steep_gable).
    axis = ridge direction. Gable ends are the `gable` role; with verge > 0
    the roof runs past the gables; with eaves > 0 it hangs past the side
    walls. crow = role for crow steps on the gables. Returns the y just above
    the ridge."""
    if axis == 'x':
        lo, hi, a0, a1 = z0, z1, x0, x1

        def at(u, yy, v):
            return (v, yy, u)
        up, dn = '+z', '-z'
    else:
        lo, hi, a0, a1 = x0, x1, z0, z1

        def at(u, yy, v):
            return (u, yy, v)
        up, dn = '+x', '-x'
    top = y
    for i in range(-eaves, (hi - lo) // 2 + 1):
        lft, rgt = lo + i, hi - i
        if lft > rgt:
            break
        rows = [(y + 2 * i + 1, True)] if i < 0 else [(y + 2 * i, False), (y + 2 * i + 1, True)]
        for yy, stair_row in rows:
            top = max(top, yy + 1)
            for v in range(a0 - verge, a1 + verge + 1):
                on_gable = v in (a0, a1) and not verge and lo <= lft
                for u, f in ((lft, up), (rgt, dn)):
                    if on_gable:
                        c.put(*at(u, yy, v), gable)
                    elif lft == rgt or not stair_row:
                        c.put(*at(u, yy, v), cap)
                    else:
                        c.put(*at(u, yy, v), stairs, facing=f)
                if v in (a0, a1):
                    for u in range(max(lft + 1, lo), min(rgt - 1, hi) + 1):
                        c.put(*at(u, yy, v), gable)
    if crow:
        for v in (a0, a1):
            for u in range(lo, hi + 1):
                d = min(u - lo, hi - u)
                yy = y + 2 * d + 2
                if yy <= top:
                    c.put(*at(u, yy, v), crow)
    return top


def spire(c, x0, x1, z0, z1, y, stairs='roof_stairs', cap='roof', steep=2, finial='fence'):
    """Steep pyramid: each stair ring repeated `steep` times with solid fill
    under it, a cap and a finial (castle_site.spire). Returns the top y."""
    yy = y
    while x1 - x0 >= 2 and z1 - z0 >= 2:
        for k in range(steep):
            last = k == steep - 1
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    edge = x in (x0, x1) or z in (z0, z1)
                    if not edge:
                        c.put(x, yy, z, cap)
                    elif last:
                        f = ('+z' if z == z0 else '-z' if z == z1 else
                             '+x' if x == x0 else '-x')
                        if x in (x0, x1) and z in (z0, z1):
                            f = '+z' if z == z0 else '-z'
                        c.put(x, yy, z, stairs, facing=f)
                    else:
                        c.put(x, yy, z, cap)
            yy += 1
        x0, x1, z0, z1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    c.fill(x0, yy, z0, x1, yy, z1, cap)
    c.put((x0 + x1) // 2, yy + 1, (z0 + z1) // 2, finial)
    return yy + 1


def turret(c, x0, z0, y0, size, h, crown_rows, corbel='accent_b_stairs', head='accent_a',
           role='wall'):
    """Corbelled corner turret size x size from (x0, z0), walls y0..y0+h-1
    on a corbel ring at y0 - 1, the top crown_rows in `head`, two windows and
    a spire (kit.turret)."""
    x1, z1 = x0 + size - 1, z0 + size - 1
    course(c, x0 + 1, x1 - 1, z0 + 1, z1 - 1, y0 - 1, corbel, skip_taken=False)
    c.put(x0 + 1, y0 - 1, z0 + 1, role)
    shell(c, x0, x1, z0, z1, y0, y0 + h - 1, role)
    for y in range(y0 + h - crown_rows, y0 + h):
        for x, z in perimeter(x0, x1, z0, z1):
            c.put(x, y, z, head)
    c.put(x0 + 1, y0 + 2, z0, 'glass')
    c.put(x0, y0 + 2, z0 + 1, 'glass', axis='z')
    spire(c, x0 - 1, x1 + 1, z0 - 1, z1 + 1, y0 + h, 'roof_stairs', 'roof', steep=2)


# ---------------------------------------------------------------- chimneys
# Defaults of the chimney options; a style's "chimney" section and a
# building's "chimney" measurement override them (chimney_opts).
CHIMNEY = dict(fire=False, signal_hay=False, fire_depth=1, facing='-z', housing='none',
               trapdoors={})
HOUSINGS = ('none', 'wide', 'trapdoor')
H4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
H8 = tuple((dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz)
DIR_OF = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


def chimney_opts(p, m=None):
    """The chimney options for one building: CHIMNEY, then the style's
    "chimney" section (p.chimney), then the building's "chimney" measurement
    (e.g. {"chimney": {"fire": false}} in a building spec)."""
    o = dict(CHIMNEY)
    o.update(getattr(p, 'chimney', None) or {})
    o.update((m or {}).get('chimney') or {})
    if o['housing'] not in HOUSINGS:
        raise ValueError(f'chimney housing {o["housing"]!r}: one of {HOUSINGS}')
    return o


def _solid(b):
    """True if the block hides the faces next to it: a full, opaque block."""
    from blockrender.palette import PALETTE
    d = b is not None and PALETTE.get(b.name)
    return bool(d) and d.shape == 'full' and d.opaque


def chimney_fire(c, x, z, top, opts, fire='chimney_fire', base='chimney_fire_base',
                 role='wall', cap='trim_slab', corbel='trim_stairs',
                 trapdoor='chimney_trapdoor'):
    """A lit campfire in the flue of a chimney whose top block (the cap) is at
    (x, top, z), so smoke comes out of it. Off (returns None) unless
    opts['fire']. Every cell above the campfire is cleared, because campfire
    smoke only rises through open space. opts['housing'] hides the campfire
    (and its hay) from the sides:

      'none'      the campfire opts['fire_depth'] rows under the top, the cells
                  above it cleared; nothing more (a 1-thick stack shows it, and
                  the hay, at its sides)
      'wide'      as 'none', and the stack's top widens to 3 x 3 round the
                  flue, from the hay (or campfire) row to the row under the
                  top: each of the 8 cells round the flue that is not already a
                  solid block gets the stack's masonry (`role`, or a copy of the
                  stack's own block on that row where it is not `role`, such as
                  an accent band), the top row gets `cap` slabs round the open
                  flue, and a corbel of upside-down `corbel` stairs carries
                  every new cell that has air under it
      'trapdoor'  ONE row: the campfire takes the cap's place, on the stack's
                  top masonry, and each horizontal neighbour of it that is not
                  a solid block gets an OPEN trapdoor, its panel against the
                  campfire (a full block tall, so it hides the 7/16-tall
                  campfire). opts['fire_depth'] is not used. The trapdoor is
                  opts['trapdoors'][<the stack block under the campfire>],
                  else the `trapdoor` role. A neighbour that is a roof stair
                  becomes `role` masonry; a slab (the next stack cell's cap)
                  becomes a trapdoor too.

    opts['signal_hay'] puts the `base` role (a hay bale: a much taller smoke
    column) under the campfire; with 'trapdoor' only where the stack's own
    blocks hide it on all 4 sides (never on a 1-thick stack).

    Returns the campfire's position."""
    if not opts.get('fire'):
        return None
    housing = opts.get('housing', 'none')
    if housing == 'trapdoor':
        _trapdoor_top(c, x, z, top, opts, fire, base, role, trapdoor)
        return (x, top, z)
    yf = top - opts['fire_depth']
    low = yf - (1 if opts.get('signal_hay') else 0)
    if housing == 'wide':
        _wide_top(c, x, z, low, top, role, cap, corbel)
    c.clear(x, yf + 1, z, x, top, z)
    c.put(x, yf, z, fire, lit=True, facing=opts.get('facing', '-z'))
    if opts.get('signal_hay'):
        c.put(x, yf - 1, z, base, axis='y')
    return (x, yf, z)


def _trapdoor_top(c, x, z, top, opts, fire, base, role, trapdoor):
    """chimney_fire 'trapdoor': the campfire on the cap row (x, top, z), one
    ring of open trapdoors round it on the same row, open sky above."""
    under = c.get(x, top - 1, z)
    door = (opts.get('trapdoors') or {}).get(under.name if under is not None else None)
    c.put(x, top, z, fire, lit=True, facing=opts.get('facing', '-z'))
    if opts.get('signal_hay') and _solid(under) and \
            all(_solid(c.get(x + dx, top - 1, z + dz)) for dx, dz in H4):
        c.put(x, top - 1, z, base, axis='y')
    for dx, dz in H4:
        b = c.get(x + dx, top, z + dz)
        if b is not None and (_solid(b) or not b.name.endswith('_slab')):
            if not _solid(b):                          # a roof stair: half open
                c.put(x + dx, top, z + dz, role)
            continue
        # library facing: the side of its cell the open panel stands against,
        # i.e. the campfire's side
        props = dict(facing=DIR_OF[(-dx, -dz)], half='bottom', open=True)
        if door:
            c.put_block(x + dx, top, z + dz, door, **props)
        else:
            c.put(x + dx, top, z + dz, trapdoor, **props)


def _wide_top(c, x, z, low, top, role, cap, corbel):
    """The 3 x 3 widened top of a stack round the flue (x, z), rows low..top-1,
    cap slabs on `top`, corbels under the new cells (chimney_fire 'wide').
    Each row takes the flue cell's own block on that row (read before the
    fire replaces it) when that is a solid block other than `role`, such as
    an accent band, else `role`; the top row likewise the flue's own cap
    slab, else `cap`."""
    new = set()
    for y in range(low, top):
        own = c.get(x, y, z)
        copy = own if _solid(own) and own.name != c.R(role) else None
        for dx, dz in H8:
            if _solid(c.get(x + dx, y, z + dz)):
                continue
            if copy is not None:
                c.world.blocks[c.pos(x + dx, y, z + dz)] = copy
            else:
                c.put(x + dx, y, z + dz, role)
            new.add((dx, dz))
    own = c.get(x, top, z)
    for dx, dz in H8:
        if c.get(x + dx, top, z + dz) is None:
            if own is not None and own.name.endswith('_slab'):
                c.world.blocks[c.pos(x + dx, top, z + dz)] = own
            else:
                c.put(x + dx, top, z + dz, cap)
    for dx, dz in sorted(new):
        if c.get(x + dx, low - 1, z + dz) is None:
            f = DIR_OF[(0, -dz)] if dz else DIR_OF[(-dx, 0)]   # back to the stack (as course)
            c.put(x + dx, low - 1, z + dz, corbel, facing=f, half='top')


def chimney_stack(c, cells, y0, y1, opts=None, role='wall', cap='trim_slab'):
    """Chimney stack: each (x, z) cell filled with `role` from y0 to y1 and
    capped with `cap` at y1 + 1; with opts['fire'], a lit campfire in the
    flue of the first cell (chimney_fire, with its housing). Returns the
    campfire's position or None."""
    for x, z in cells:
        c.fill(x, y0, z, x, y1, z, role)
        c.put(x, y1 + 1, z, cap)
    opts = opts or {}
    if opts.get('fire') and opts.get('housing') != 'trapdoor':
        low = y1 + 1 - opts['fire_depth'] - (1 if opts.get('signal_hay') else 0)
        if low < y0:
            raise ValueError(f'chimney fire_depth {opts["fire_depth"]} reaches below the '
                             f'stack (rows {y0}..{y1 + 1})')
    x, z = cells[0]
    return chimney_fire(c, x, z, y1 + 1, opts, role=role, cap=cap)


def door_pair(c, x, y, z, along, facing, hinges=('left', 'right'), lintel='feature'):
    """Double door at (x, y, z) and the next cell along `along` ('x' or 'z'),
    the wall opening cleared, a lintel row over it."""
    cells = [(x, z), (x + 1, z)] if along == 'x' else [(x, z), (x, z + 1)]
    (ax, az), (bx, bz) = cells
    c.clear(ax, y, az, bx, y + 1, bz)
    for (cx, cz), h in zip(cells, hinges):
        c.door(cx, y, cz, 'door', facing=facing, hinge=h)
    for cx, cz in cells:
        c.put(cx, y + 2, cz, lintel)
    return cells


# ---------------------------------------------------------------- yard dressing
def stores(c, x, z, y, pattern, hay='hay', barrel='barrel'):
    """Yard stores (kit.stores): pattern rows along z of 'h' hay, 'H' hay x 2,
    'b' barrel, 'B' barrel x 2, anything else empty."""
    for dz, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch in 'hH':
                c.put(x + dx, y, z + dz, hay)
                if ch == 'H':
                    c.put(x + dx, y + 1, z + dz, hay)
            elif ch in 'bB':
                c.put_block(x + dx, y, z + dz, barrel)
                if ch == 'B':
                    c.put_block(x + dx, y + 1, z + dz, barrel)


def paint_path(c, pts, width=2, role='path', over=('pad', 'path')):
    """Paint a path on open ground through local points (x, z), x first then
    z (castle_site.path): each step paints a width x width square at y -1
    where the ground is one of the `over` roles and nothing stands on it."""
    def paint(x, z):
        for dx in range(width):
            for dz in range(width):
                if any(c.is_role(x + dx, -1, z + dz, r) for r in over) and \
                        c.get(x + dx, 0, z + dz) is None:
                    c.put(x + dx, -1, z + dz, role)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        sx = 1 if bx >= ax else -1
        for x in range(ax, bx + sx, sx):
            paint(x, az)
        sz = 1 if bz >= az else -1
        for z in range(az, bz + sz, sz):
            paint(bx, z)


# ---------------------------------------------------------------- wall-face texture
# Parts for the field face of a wall run. Local frame as everywhere: x along
# the wall, the field face is the plane z = 0 (its outermost row of blocks),
# negative z is outside. "Toward the wall" is facing '+z'. Every part skips a
# cell that already holds a block when skip_taken is set, so features laid
# down earlier (a buttress) keep their blocks.

def _put_free(c, x, y, z, role, skip_taken=True, **props):
    if skip_taken and c.get(x, y, z) is not None:
        return False
    c.put(x, y, z, role, **props)
    return True


def corbel_row(c, xs, y, z=-1, role='trim_stairs', alt=None, every=1, phase=0,
               skip_taken=True):
    """Corbels: upside-down stairs at (x, y, z) facing the wall, carrying
    whatever projects above them. every > 1: a corbel only on columns with
    (x + phase) % every == 0; the others get `alt` as a top slab (a slab
    gap), or nothing if alt is None."""
    for x in xs:
        if (x + phase) % every == 0:
            _put_free(c, x, y, z, role, skip_taken, facing='+z', half='top')
        elif alt:
            _put_free(c, x, y, z, alt, skip_taken, type='top')


def parapet(c, xs, y, z, phase=0, role='wall', coping='accent_a_slab'):
    """A parapet row at y on the plane z with merlons on even (x + phase)
    columns at y + 1 and coping on the merlons and crenels (the parapet of
    wall_run, on any plane)."""
    for x in xs:
        c.put(x, y, z, role)
        if (x + phase) % 2 == 0:
            c.put(x, y + 1, z, role)
            c.put(x, y + 2, z, coping)
        else:
            c.put(x, y + 1, z, coping)


def buttress(c, x, heights, y0=0, role='wall', cap='trim_stairs', base='base', top_solid=False,
             width=1):
    """Stepped buttress against the field face at columns x..x+width-1:
    heights[k] rows at z = -(k + 1) from y0 (a deeper step is lower), the
    bottom row in `base`, the top row a `cap` stair facing the wall (a sloped
    weathering) or, with top_solid on the first step, solid (for a corbel to
    sit on). Returns the cells it filled."""
    out = []
    for dx in range(width):
        for k, h in enumerate(heights):
            z = -(k + 1)
            for i in range(h):
                y = y0 + i
                top = i == h - 1
                if i == 0 and h > 1:
                    c.put(x + dx, y, z, base)
                elif top and not (top_solid and k == 0):
                    c.put(x + dx, y, z, cap, facing='+z')
                else:
                    c.put(x + dx, y, z, role)
                out.append((x + dx, y, z))
    return out


def plinth(c, xs, rows=1, y0=0, z=-1, role='base', cap='base_stairs', skip_taken=True):
    """Battered foot: `rows` rows of `role` one block out of the face from y0
    with a `cap` stair on top facing the wall (rows = 0: the cap only; cap
    None: no stair)."""
    for x in xs:
        if skip_taken and c.get(x, y0, z) is not None:
            continue
        for i in range(rows):
            c.put(x, y0 + i, z, role)
        if cap:                                  # cap None: no stair on top
            _put_free(c, x, y0 + rows, z, cap, skip_taken, facing='+z')


def string_course(c, xs, y, mode='projecting', role='trim_stairs', band_role=None,
                  skip_taken=True):
    """Horizontal band at y. mode 'projecting': `role` stairs one out of the
    face (z = -1), upside down, facing the wall (a drip moulding); 'ledge':
    the same stairs right way up (a weathered ledge); 'flush': the face row
    (z = 0) replaced by `band_role`. band_role with a projecting mode also
    sets the face row behind it."""
    for x in xs:
        if mode in ('projecting', 'ledge'):
            _put_free(c, x, y, -1, role, skip_taken, facing='+z',
                      half='top' if mode == 'projecting' else 'bottom')
        if band_role:
            c.put(x, y, 0, band_role)


def recess(c, xs, y0, y1, depth=1):
    """Recessed panel: the face rows z 0..depth-1 cleared from y0 to y1."""
    for x in xs:
        c.clear(x, y0, 0, x, y1, depth - 1)


# ---------------------------------------------------------------- freestanding buildings
def face_canvas(c, box, face, y0=0):
    """A Canvas on the same world looking at one outer face of the box
    (x0, x1, z0, z1) (inclusive, in c's local frame): local z 0 is the wall
    plane of the face, local z -1 the first row outside it, local x runs along
    the face (face '-z': +x; '+x': +z; '+z': -x; '-x': -z), so the wall-face
    parts (corbel_row, plinth, buttress, string_course, ...) draw on any wall.
    Directions given to the sub-canvas ('+z' = toward the wall) are turned with
    it. The parent must be an unrotated building canvas."""
    from .canvas import Canvas
    if c.rotate or c.axes:
        raise ValueError('face_canvas needs an unrotated building canvas')
    x0, x1, z0, z1 = box
    ox, oy, oz = c.origin
    turns, (px, pz) = {'-z': (0, (x0, z0)), '+x': (1, (x1 + 1, z0)),
                       '+z': (2, (x1 + 1, z1 + 1)), '-x': (3, (x0, z1 + 1))}[face]
    return Canvas(c.world, (ox + px, oy + y0, oz + pz), turns, c.R)


def face_length(box, face):
    """Number of columns along a face of the box (x0, x1, z0, z1)."""
    x0, x1, z0, z1 = box
    return (x1 - x0 + 1) if face in ('-z', '+z') else (z1 - z0 + 1)


def chimney(c, x0, x1, z0, z1, y0, y1, flue, role='wall', cap='trim_slab'):
    """Chimney stack: solid role block over x0..x1 by z0..z1 from y0 to y1,
    the flue cells (a list of (x, z)) left open the whole way, and a `cap`
    slab on the top row round the flue. Returns the top y (the cap row)."""
    c.fill(x0, y0, z0, x1, y1, z1, role)
    for fx, fz in flue:
        c.clear(fx, y0, fz, fx, y1 + 1, fz)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) not in flue:
                c.put(x, y1 + 1, z, cap, type='bottom')
    return y1 + 1


# ---------------------------------------------------------------- octagonal towers
class Octagon:
    """An octagonal footprint: a width x width square at (x0, z0) with
    `chamfer`-block cut corners (blockrender.world.chamfered), its edge ring
    (walls), inner cells (floors), the 8 vertices where a flat face meets a
    chamfer, and the 4 flat-face middles. `edge` is a set built the same way
    as the enchant tower's own, so loops over it keep that order."""

    def __init__(self, x0, z0, width, chamfer):
        from blockrender.world import chamfered, ring
        self.x0, self.z0, self.width, self.chamfer = x0, z0, width, chamfer
        self.x1, self.z1 = x0 + width - 1, z0 + width - 1
        self.xm, self.zm = x0 + width // 2, z0 + width // 2
        self.cells = chamfered(self.x0, self.x1, self.z0, self.z1, chamfer)
        self.edge = set(ring(self.cells))
        self.inner = set(self.cells) - self.edge
        x0, x1, z0, z1, ch = self.x0, self.x1, self.z0, self.z1, chamfer
        self.verts = [(x0 + ch, z0), (x1 - ch, z0), (x0 + ch, z1), (x1 - ch, z1),
                      (x0, z0 + ch), (x0, z1 - ch), (x1, z0 + ch), (x1, z1 - ch)]
        self.faces = [(self.xm, z0), (self.xm, z1), (x0, self.zm), (x1, self.zm)]
        self.posts = self.verts + self.faces
        self.post_set = set(self.posts)

    def edge_order(self, shift=(0, 0)):
        """The edge cells in the iteration order of an edge set built in a frame
        moved by `shift` (a set of int tuples iterates by hash, so the order
        depends on the coordinates). It only matters where two edge cells
        compete for one free cell, as at the corbel ring's diagonals; a build
        that has to match another frame's picks passes that frame's shift."""
        from blockrender.world import ring
        sx, sz = shift
        return [(x - sx, z - sz) for x, z in set((x + sx, z + sz) for x, z in ring(self.cells))]

    def outward(self, cell):
        """Outward unit step of a flat-face cell (a vertex or a face middle)."""
        x, z = cell
        if z == self.z0:
            return 0, -1
        if z == self.z1:
            return 0, 1
        return (-1, 0) if x == self.x0 else (1, 0)

    def pane_axis(self, cell):
        """Axis of a glass pane in a flat-face cell (None on a chamfer)."""
        x, z = cell
        if z in (self.z0, self.z1):
            return 'x'
        if x in (self.x0, self.x1):
            return 'z'
        return None


def octagon_stages(c, o, y, stages, stairs='roof_stairs', cap='roof'):
    """Stepped octagonal roof from row y: stages (inset k, chamfer, rows), each
    the octagon pulled in k with its own chamfer; the edge cells of a stage's
    last row are stairs rising toward the centre (stages of 5 cells or fewer
    stay solid). Returns the next free row."""
    from blockrender.world import chamfered, ring
    for k, ch, rows in stages:
        fp = chamfered(o.x0 + k, o.x1 - k, o.z0 + k, o.z1 - k, ch)
        edge = set(ring(fp))
        for r in range(rows):
            for x, z in fp:
                if r == rows - 1 and (x, z) in edge and len(fp) > 5:
                    dx, dz = o.xm - x, o.zm - z
                    f = ('+x' if dx > 0 else '-x') if abs(dx) > abs(dz) else \
                        ('+z' if dz > 0 else '-z')
                    c.put(x, y, z, stairs, facing=f)
                else:
                    c.put(x, y, z, cap)
            y += 1
    return y


def corbel_ring(c, o, y, role='accent_a_stairs', order=None):
    """Upside-down stairs one block out round an octagon's edge in row y,
    facing the wall, on every free cell outside it (cells already taken in
    that row, such as post caps, are left alone). Where two edge cells reach
    the same free cell the first in `order` (default: the octagon's edge)
    wins."""
    cells = set(o.cells)
    for x, z in (o.edge if order is None else order):
        for dx, dz, f in ((0, -1, '+z'), (0, 1, '-z'), (-1, 0, '+x'), (1, 0, '-x')):
            q = (x + dx, z + dz)
            if q not in cells and c.get(q[0], y, q[1]) is None:
                c.put(q[0], y, q[1], role, facing=f, half='top')


def enchanting_ring(c, table, ring=2, y=0, table_block='enchanting_table',
                    shelf='bookshelf'):
    """An enchanting table at `table` (x, z; walking row y) with its bookshelf
    ring `ring` blocks away: every side cell of the ring (no corners, so it is
    valid however the corners are treated) except the entrance gap in the
    front middle, plus the outer cells of the left and right sides one block
    up. 15 shelves for ring 2. The 3 x 3 round the table stays air."""
    tx, tz = table
    c.put_block(tx, y, tz, table_block)
    gap = (tx, tz - ring)
    low = [(tx + dx, y, tz + dz) for dx in range(-ring, ring + 1)
           for dz in range(-ring, ring + 1)
           if max(abs(dx), abs(dz)) == ring and min(abs(dx), abs(dz)) < ring]
    low = [p for p in low if (p[0], p[2]) != gap]
    high = [(tx + sx * ring, y + 1, tz + sz) for sx in (-1, 1) for sz in (-1, 1)]
    for p in low + high:
        c.put_block(*p, shelf)
    return gap


def check_enchanting(c, table, ring=2, y=0, shelves=15, table_block='enchanting_table',
                     shelf='bookshelf'):
    """Count the valid shelves with the game rule (a shelf `ring` away, at the
    table's row or one up, counts if the block halfway to the table is air)
    and check the 3 x 3 x 2 block round the table is air, the entrance gap is
    walkable and nothing sits on the table. Returns the count."""
    tx, tz = table
    gap = (tx, tz - ring)
    b = c.get(tx, y, tz)
    assert b is not None and b.name == table_block
    valid = corner = 0
    for dy in (0, 1):
        for dx in range(-ring, ring + 1):
            for dz in range(-ring, ring + 1):
                if max(abs(dx), abs(dz)) != ring:
                    continue
                s = c.get(tx + dx, y + dy, tz + dz)
                if s is None or s.name != shelf:
                    continue
                mx = tx + (dx // 2 if dx > 0 else -((-dx) // 2))
                mz = tz + (dz // 2 if dz > 0 else -((-dz) // 2))
                if c.get(mx, y + dy, mz) is None:
                    valid += 1
                    corner += abs(dx) == ring and abs(dz) == ring
    for dy in (0, 1):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) != (0, 0):
                    assert c.get(tx + dx, y + dy, tz + dz) is None, 'block between table and shelves'
        assert c.get(gap[0], y + dy, gap[1]) is None, 'entrance gap blocked'
    assert valid == shelves, f'{valid} valid bookshelves, expected {shelves}'
    assert corner == 0, 'corner shelves used'
    assert c.get(tx, y + 2, tz) is None, 'block on top of the table'
    return valid


# ---------------------------------------------------------------- rooms inside a shell
def bed(c, x, y, z, block, facing='+z'):
    """2-long bed of the literal block id `block`: foot at (x, y, z), head one
    block toward `facing` (the pillow end), as World.bed."""
    dx, dz = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[facing]
    c.put_block(x, y, z, block, facing=facing, part='foot')
    c.put_block(x + dx, y, z + dz, block, facing=facing, part='head')


def worker_room(c, ox, oz, y, walls, door, door_facing, bed_at, bed_facing, chest, chest_facing,
                light, hanging, clear=4, rise=8, mat='wall', bed_block='red_bed'):
    """A small worker room on the floor at y (rooms.worker_room): (ox, oz) is
    the shell's inside cell (0, 0), cells below are inside coordinates.
    walls: partition cells, built up from y until they meet a block (at most
    `rise` rows) in role `mat`; door: a cell of `walls` that gets a 2-high
    door (role 'door'); bed: the foot cell, the head one step toward
    bed_facing; chest; light: a lantern, hung at y + clear - 1 or standing on
    the floor."""
    for ix, iz in walls:
        for yy in range(y, y + rise):
            if c.get(ox + ix, yy, oz + iz) is not None:
                break
            c.put(ox + ix, yy, oz + iz, mat)
    dx, dz = door
    c.clear(ox + dx, y, oz + dz, ox + dx, y + 1, oz + dz)
    c.door(ox + dx, y, oz + dz, 'door', facing=door_facing)
    bed(c, ox + bed_at[0], y, oz + bed_at[1], bed_block, bed_facing)
    c.put_block(ox + chest[0], y, oz + chest[1], 'chest', facing=chest_facing)
    if hanging:
        c.put(ox + light[0], y + clear - 1, oz + light[1], 'lantern', hanging=True)
    else:
        c.put(ox + light[0], y, oz + light[1], 'lantern')


# ---------------------------------------------------------------- storage cellar (vault)
# The ward's storage cellar: the golem store house 'one room' cellar
# (golem_house.u1_room) as the stonemason vault builds it
# (forms/workshop_vault), one builder for every building that has one (the
# stonemason vault, the farmhouse cottages; the logging hut's is in Mason). Each building
# gives its own box, vestibule, stair, runs, spines and copper chests (a spec
# dict, below); the rules and the order of the steps are the vault's.
VAULT_ROLES = ('vault_wall', 'vault_wall_base', 'vault_slab', 'vault_floor', 'vault_floor_line',
               'vault_frame', 'vault_trim', 'vault_stairs', 'vault_button', 'lantern')
VAULT_LEFT_OF = {'+z': (-1, 0), '-z': (1, 0), '+x': (0, 1), '-x': (0, -1)}   # viewer facing that way
VAULT_DIRN = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


def vault_columns(cells, spacer):
    """Split a straight run of chest-row cells into double-chest columns (2
    cells each); with a spacer, 1 solid cell between neighbouring columns and
    the left-over cells become pillars (golem_house.u1_columns). Returns
    (columns, pillars)."""
    n = len(cells)
    step = 3 if spacer else 2
    k = (n + 1) // 3 if spacer else n // 2
    used = 3 * k - 1 if spacer else 2 * k
    lead = (n - used) // 2
    cols, pillars = [], []
    for i in range(k):
        j = lead + i * step
        cols.append(list(cells[j:j + 2]))
        if spacer and i < k - 1:
            pillars.append(cells[j + 2])
    return cols, pillars + list(cells[:lead]) + list(cells[lead + used:])


def storage_cellar_shell(c, ring, C, roles=None, dig=False, low=None):
    """The cellar's shell (golem_house.u_cellar_shell): a 1-thick ring on
    ring = (x0, x1, z0, z1) from C - 2 up to y -2 (`vault_wall_base` on the
    walking row C), the floor slab (C - 2) and floor (C - 1), the ceiling
    slab's lower row (y -2); y -1 is left to the building above. dig: clear
    the box from `low` - 2 up to y -2 first (a plot whose pad fills the
    ground). Returns C."""
    R = dict({r: r for r in VAULT_ROLES}, **(roles or {}))
    x0, x1, z0, z1 = ring
    if dig:
        c.clear(x0, (C if low is None else low) - 2, z0, x1, -2, z1)
    for y in range(C - 2, -1):
        role = R['vault_wall_base'] if y == C else R['vault_wall']
        for az, ax in ((z0, x0), (z1, x1)):                        # (the vault's order)
            c.fill(x0, y, az, x1, y, az, role)
            c.fill(ax, y, z0, ax, y, z1, role)
    c.fill(x0 + 1, C - 2, z0 + 1, x1 - 1, C - 2, z1 - 1, R['vault_slab'])
    c.fill(x0 + 1, C - 1, z0 + 1, x1 - 1, C - 1, z1 - 1, R['vault_floor'])
    c.fill(x0 + 1, -2, z0 + 1, x1 - 1, -2, z1 - 1, R['vault_slab'])
    return C


def storage_cellar(c, S, C):
    """The one storage room of a storage cellar, on a storage_cellar_shell,
    walking level C. S (spec dict; cells are (x, z), ranges inclusive):

      ring         (x0, x1, z0, z1): the shell's ring
      chest_high   3 (bottom chest one row down over the sunken strip) or 2
      spacer       a full block between double-chest columns
      band_up, cornice_up   frame band and cornice rows above C (2, 3)
      solid        vestibule walls and fills, C .. -3 (base course on C)
      band_cells   cells besides the ring sides that carry band and cornice
      treads       [(x, y, z, facing)] the stair, built here (cleared to y -1
                   above, solid under), or [] when the building builds it
      door         (x, z, facing, hinge): the ONE iron door
      buttons      [((x, y, z), facing)]
      runs         [dict(bay, cells, face, wall, into, items=None)] wall runs:
                   the chest-row cells in order, chest facing, the wall side
                   behind, the step into the room; items: frame icons in fill
                   order (labelled frames), or col_items: per column in cell order,
                   (floor row, row above, bottom row) icons
      pillars      corner and end pillars (spacers are added from the runs)
      strip        sunken-strip cells; step_stairs [((x, z), facing)]
      spines       [dict(along 'x'|'z', span (lo, hi), mid, sides [(line, chest
                   facing, frame wall)], high, bay or (bay_a, bay_b), items)]:
                   an inner spine wall (band on top) with chests on both sides
      coppers      {bay: dict(at, facing, golem, golem_facing, drop, barrel)}:
                   copper chest and golem per bay; drop = a hopper column from
                   `top` (default y -1) down into the copper chest, barrel = a
                   deposit barrel on the floor above (top + 1) with a frame on
                   its lid (barrel_item: the frame's icon)
      lanterns     cells hung at the cornice row
      frames       'open' (the stonemason's plain frames) or 'labelled' (a
                   frame with an item icon, `wall` side)
      roles        role -> block or role (VAULT_ROLES), for a canvas without
                   the vault roles
    Returns info: runs, columns (one record per double chest), pillars,
    strip, coppers, hopper tops, door, buttons, band, cornice, low."""
    R = dict({r: r for r in VAULT_ROLES}, **(S.get('roles') or {}))
    high, spacer = S['chest_high'], S['spacer']
    r0x, r1x, r0z, r1z = S['ring']
    band, corn = C + S['band_up'], C + S['cornice_up']
    low = C - 1 if high == 3 else C
    labelled = S.get('frames', 'open') == 'labelled'
    for x, z in S['solid']:                                        # vestibule walls and fills
        for y in range(C, -2):
            c.put(x, y, z, R['vault_wall_base'] if y == C else R['vault_wall'])
    for y, role in ((band, R['vault_frame']), (corn, R['vault_trim'])):
        for az, ax in ((r0z, r0x), (r1z, r1x)):
            c.fill(r0x + 1, y, az, r1x - 1, y, az, role)
            c.fill(ax, y, r0z + 1, ax, y, r1z - 1, role)
        for x, z in S.get('band_cells', ()):
            c.put(x, y, z, role)
    for x, y, z, f in S.get('treads', ()):                         # stair, solid under the treads
        c.clear(x, y + 1, z, x, -1, z)
        c.put(x, y, z, R['vault_stairs'], facing=f)
        for yy in range(C, y):
            c.put(x, yy, z, R['vault_wall'])
    dx, dz, df, dh = S['door']                                     # the iron door and its buttons
    c.clear(dx, C, dz, dx, C + 1, dz)
    c.door(dx, C, dz, 'iron_door', facing=df, hinge=dh)
    for q, f in S['buttons']:
        c.put(*q, R['vault_button'], facing=f)
    runs, pillars = [], [tuple(q) for q in S.get('pillars', ())]
    for r in S['runs']:                                            # wall runs -> columns, pillars
        cells = [tuple(q) for q in r['cells']]
        cols, pil = vault_columns(cells, spacer)
        pillars += pil
        runs.append(dict(r, cells=cells, cols=cols, into=tuple(r['into']), spacers=pil))
    strip = {tuple(q) for q in S.get('strip', ())}
    if high == 3:                                                  # the sunken strip
        rows = {q for r in runs for q in r['cells']} | set(pillars)
        for u, v in strip | rows:                                  # slab stepped down one row
            c.remove(u, C - 1, v)
            c.put(u, C - 2, v, R['vault_floor_line'] if (u, v) in strip else R['vault_floor'])
            c.put(u, C - 3, v, R['vault_slab'])
        for q, f in S.get('step_stairs', ()):
            c.put(q[0], C - 1, q[1], R['vault_stairs'], facing=f)
    for u, v in pillars:                                           # corner / end / spacer pillars
        for y in range(low, corn + 1):
            c.put(u, y, v, R['vault_trim'])

    def frame(x, y, z, wall, item):
        if labelled:
            c.put_block(x, y, z, 'item_frame', wall=wall, item=item)
        else:
            c.put_block(x, y, z, 'item_frame', open=True, facing=wall)

    # chests: per bay, columns nearest the copper chest first; the two floor-level rows take
    # the first chests, then the bottom row (3 high)
    coppers = S['coppers']
    columns = []
    for r in runs:
        cu = tuple(coppers[r['bay']]['at'])
        order = sorted(r['cols'], key=lambda cl: (abs((cl[0][0] + cl[1][0]) / 2 - cu[0]) +
                                                   abs((cl[0][1] + cl[1][1]) / 2 - cu[1])))
        lx, lz = VAULT_LEFT_OF[r['wall']]
        seq = [(cl, y) for cl in order for y in (C, C + 1)]
        if high == 3:
            seq += [(cl, low) for cl in order]
        if r.get('col_items'):                                     # icons per column (run order)
            if len(r['col_items']) != len(r['cols']):
                raise ValueError(f'run {r["bay"]}: {len(r["col_items"])} icon sets for '
                                 f'{len(r["cols"])} columns')
            ci = {tuple(map(tuple, cl)): its for cl, its in zip(r['cols'], r['col_items'])}
            rows_ = {C: 0, C + 1: 1, low: 2}
            items = [ci[tuple(map(tuple, cl))][rows_[y]] for cl, y in seq]
        else:
            items = r.get('items') or [None] * len(seq)
        if len(items) != len(seq):
            raise ValueError(f'run {r["bay"]}: {len(items)} items for {len(seq)} chests')
        for (cl, y), item in zip(seq, items):
            for u, v in cl:
                c.put_block(u, y, v, 'chest', facing=r['face'])
            left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
            if y == C:                                             # band frame, left cell
                fa, fy, ff = left, band, r['wall']
            elif y == C + 1:                                       # band frame, right cell
                fa, fy, ff = right, band, r['wall']
            else:                                                  # bottom: on its front, in the strip
                fa = (left[0] + r['into'][0], left[1] + r['into'][1])
                fy, ff = low, (r['wall'] if labelled else VAULT_DIRN[r['into']])
            frame(fa[0], fy, fa[1], ff, item)
            columns.append(dict(cells=tuple(cl), y=y, item=item, bay=r['bay'], kind='run',
                                frame=(fa[0], fy, fa[1])))
    spines = []
    for sp in S.get('spines', ()):                                 # inner spine, chests both sides
        u0, u1 = sp['span']
        vm = sp['mid']
        P_ = (lambda u, v: (u, v)) if sp['along'] == 'x' else (lambda u, v: (v, u))
        for y in range(C, band + 1):
            for u in range(u0, u1 + 1):
                c.put(*_at(P_(u, vm), y), R['vault_frame'] if y == band else R['vault_wall'])
        bays = sp.get('bays') or [sp.get('bay')] * len(sp['sides'])
        items = list(sp.get('items') or [])
        for (v, face, ff), bay in zip(sp['sides'], bays):
            cols, pil = vault_columns([P_(u, v) for u in range(u0, u1 + 1)], spacer)
            for q in pil:
                for y in range(C, band + 1):
                    c.put(*_at(q, y), R['vault_trim'])
            lx, lz = VAULT_LEFT_OF[ff]
            for cl in cols:
                left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
                for y, fa in ((C, left), (C + 1, right))[:sp['high']]:
                    for a, bb in cl:
                        c.put_block(a, y, bb, 'chest', facing=face)
                    item = items.pop(0) if items else None
                    frame(fa[0], band, fa[1], ff, item)
                    columns.append(dict(cells=tuple(cl), y=y, item=item, bay=bay, kind='spine',
                                        frame=(fa[0], band, fa[1])))
            spines.append(dict(line=v, face=face, cols=cols, pillars=pil, bay=bay))
    tops, cps = {}, {}
    for bay, cp in coppers.items():                                # copper chest, column, golem
        cu, cv = cp['at']
        c.put_block(cu, C, cv, 'copper_chest', facing=cp['facing'])
        top = cp.get('top', -1)                                    # the column's top (y -1, or
        if cp.get('drop'):                                         # the floor of a raised floor)
            for y in range(top, C, -1):                            # hopper column to the chest
                c.put_block(cu, y, cv, 'hopper', facing='-y')
            tops[bay] = (cu, top, cv)
            if cp.get('barrel'):                                   # deposit barrel, frame on the lid
                c.put_block(cu, top + 1, cv, 'barrel')
                c.put_block(cu, top + 2, cv, 'item_frame', wall='-y', **(
                    {'item': cp['barrel_item']} if cp.get('barrel_item') else {}))
        gx, gz = cp['golem']
        c.put_block(gx, C, gz, 'copper_golem', facing=cp['golem_facing'])
        cps[bay] = dict(copper=(cu, C, cv), golem=(gx, C, gz), drop=bool(cp.get('drop')),
                        barrel=(cu, top + 1, cv) if cp.get('drop') and cp.get('barrel') else None)
    for u, v in S.get('lanterns', ()):
        c.put(u, corn, v, R['lantern'], hanging=True)
    if high == 3:                                                  # ring down to the lowered slab
        for az, ax in ((r0z, r0x), (r1z, r1x)):
            c.fill(r0x, C - 3, az, r1x, C - 3, az, R['vault_wall'])
            c.fill(ax, C - 3, r0z, ax, C - 3, r1z, R['vault_wall'])
    return dict(runs=runs, spines=spines, columns=columns, pillars=pillars, strip=strip,
                coppers=cps, tops=tops, door=(dx, C, dz), buttons=[q for q, _ in S['buttons']],
                band=band, cornice=corn, low=low, ring=tuple(S['ring']))


def _at(q, y):
    return q[0], y, q[1]
