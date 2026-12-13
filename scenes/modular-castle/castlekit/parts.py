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
TERRAIN = {'stone', 'dirt', 'grass_block', 'dirt_path', 'gravel'}


def foundation(c, cols, ground=None, batter=None, batter_every=4, role='base',
               terrain=TERRAIN):
    """Plinth under the columns `cols` (local (x, z)): built up in `role` from
    the terrain to y = -1, or the terrain cut down to y = 0. ground(x, z) ->
    local ground height (default flat at 0, the walking level). batter =
    (dx, dz): below -batter_every the plinth steps out 1, below
    -2 * batter_every out 2. Columns that already carry a built block at
    y -1..1 are left alone."""
    gnd = ground or (lambda x, z: 0)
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
