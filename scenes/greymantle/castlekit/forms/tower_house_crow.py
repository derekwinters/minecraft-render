"""Tower house form 'crow_stepped' (kit.tower_house): a stone tower house
with its accents on the QUOINS and the CROWN.

W x D walls `storeys` storeys of the style high (storeys walk at k *
storey; the top crown_rows wall rows are the garret floor), floor slabs,
a base course; long / short quoins (quoin_rows each) in accent A up to the
corbel course; windows on every upper storey (front and back at x0 + 2 and
x1 - 2, the sides flanking the chimney breast in the +x wall), slits on the
ground floor; a 2-wide door in the front ('-z', centred) or in the left side
wall ('-x', front half); corbelled turrets on the chosen corners; the crown
(a B corbel course, then the top rows in A); two banners on the front; a
steep crow-stepped roof along `axis` with garret windows in the gables that
do not carry the chimney; the chimney stack over the breast in the +x wall
(with the style's chimney fire, a lit campfire in its flue: parts.chimney_fire).

Optional `stair` measurement (null: none): a stair from the ground floor
through every slab to the garret, in interior cells (ix, iz from the
front-left inside corner). {cycle, start}: a landing (switchback) stair,
parts.landing_stair: one lap of the closed loop `cycle` per storey, treads
only on straight runs, every change of direction on a flat landing.
{cycle, newel, start, landings}: a newel stair winding round a post,
parts.newel_stair (the interiors.py stair). It only cuts the slab opening
and places the treads, landing blocks, post and guard rails (roles
stair_tread, stair_newel, rail, timber_fence); walls, windows, floors and
roof are untouched. The result's `stair` gives the path in the ward frame
for interiors.check_stair.

Optional `ground_floor` measurement (false: none, the ground storey walks
on whatever is under the tower, in the ward the plot's pad): true gives the
ground storey a 2-thick floor of its own over the whole interior, its top at
the walking level (rows g - 2 in role ground_floor_base and g - 1 in role
ground_floor, INTERIORS.md "Floors": stone under smooth stone). Nothing
else moves: the door, the stair's foot and the walking level stay.

Optional `fit_out` measurement (null: none): the name of a furniture table
in castlekit.fitouts (e.g. 'tall_switchback', the tall tower house's rooms
round its switchback), placed by parts.fit_out after the stair: furniture
only (roles such as cask, chest, bed, rug, hearth_fire), never walls,
windows, door, floors, stair or rails. The result's `fit_out` gives every
piece in the ward frame for fitouts.check_fit_out and the renders' labels.

Frame: the plot's own (x, z from the plot's -x / -z corner), y 0 = the
walking level; the tower's corner sits at `offset`."""
from .. import fitouts as FO
from .. import parts as P

KIND = 'tower_house'
NAME = 'crow_stepped'


def _box(m):
    x0, z0 = m['offset']
    return x0, x0 + m['width'] - 1, z0, z0 + m['depth'] - 1


def footprint(m, p):
    x0, x1, z0, z1 = _box(m)
    return (x0 - 1, x1 + 1, z0 - 1, z1 + 1)


def build(c, m, p):
    W, D, n = m['width'], m['depth'], m['storeys']
    H = n * p.storey
    CR, QR, CW = m['crown_rows'], m['quoin_rows'], m['chimney_w']
    x0, x1, z0, z1 = _box(m)
    g = 0
    top = g + H - 1
    P.shell(c, x0, x1, z0, z1, g, top, 'wall')
    for k in range(1, n + 1):                              # 2-thick floor slabs
        P.floor_slabs(c, x0, x1, z0, z1, p.slab_rows(k), 'floor')
    if m.get('ground_floor'):                              # the ground storey's own floor
        P.floor_slabs(c, x0, x1, z0, z1, [g - 2], 'ground_floor_base')
        P.floor_slabs(c, x0, x1, z0, z1, [g - 1], 'ground_floor')
    P.band(c, x0, x1, z0, z1, g, 'base')
    for i, x in enumerate((x0, x1)):                       # quoins, long / short
        for j, z in enumerate((z0, z1)):
            dx, dz = (1 if i == 0 else -1), (1 if j == 0 else -1)
            for y in range(g + 1, top - CR):
                k = ((y - g) // QR) % 2
                for q in [(x, y, z), (x + dx, y, z) if k == 0 else (x, y, z + dz)]:
                    c.put(*q, 'accent_a')
    zc = z0 + D // 2                                       # chimney breast in the +x wall
    chim_z = list(range(zc - CW + 1, zc + 1))
    side_z = (zc - CW, zc + 1)
    xm = x0 + W // 2
    for k in range(1, n):
        y = p.floor_level(k) + p.win_up
        for x in (x0 + 2, x1 - 2):
            P.window(c, x, y, z0, h=p.win_h)
            P.window(c, x, y, z1, h=p.win_h)
        for z in side_z:
            P.window(c, x0, y, z, h=p.win_h, axis='z')
            P.window(c, x1, y, z, h=p.win_h, axis='z')
    for z in side_z:
        P.slit(c, x0, g + p.win_up, z, h=p.win_h)
        P.slit(c, x1, g + p.win_up, z, h=p.win_h)
    if m['door'] == '-z':
        P.door_pair(c, xm - 1, g, z0, 'x', '-z', ('left', 'right'))
        P.torch(c, xm - 2, g + 2, z0 - 1, '+z')
        P.torch(c, xm + 1, g + 2, z0 - 1, '+z')
        door_pt = (xm, g + 1, z0)
    else:                                                  # '-x': left side wall
        dz0 = z0 + 1
        P.door_pair(c, x0, g, dz0, 'z', '-x', ('right', 'left'))
        P.torch(c, x0 - 1, g + 2, dz0 + 2, '+x')
        door_pt = (x0, g + 1, dz0 + 1)
    feet = {'fl': (x0 - 1, z0 - 1), 'fr': (x1 - 1, z0 - 1),
            'bl': (x0 - 1, z1 - 1), 'br': (x1 - 1, z1 - 1)}
    for t in m['turrets']:
        P.turret(c, *feet[t], top - 3, m['turret'], m['turret_h'], CR)
    P.course(c, x0, x1, z0, z1, top - CR, 'accent_b_stairs')     # crown
    for y in range(top - CR + 1, top + 1):
        for x, z in P.perimeter(x0, x1, z0, z1):
            if c.is_role(x, y, z, 'wall') or c.is_role(x, y, z, 'accent_a'):
                c.put(x, y, z, 'accent_a')
    P.banner(c, xm - 1, top - 3, z0 - 1, '+z')
    P.banner(c, xm, top - 3, z0 - 1, '+z')
    ridge = P.steep_gable(c, x0, x1, z0, z1, top + 1, m['axis'], 'wall', crow='wall')
    gables = [('z', z0), ('z', z1)] if m['axis'] == 'z' else [('x', x0)]
    for ax, v in gables:
        if ax == 'z':
            for x in (xm - 1, xm):
                P.window(c, x, top + 2, v, h=p.win_h)
        else:
            for z in (zc - 1, zc):
                P.window(c, v, top + 2, z, h=p.win_h, axis='z')
    cx = x1 - 1
    fire = P.chimney_stack(c, [(cx, cz) for cz in chim_z], top + 1, ridge + 1,
                           P.chimney_opts(p, m))
    stair = None
    if m.get('stair'):
        stair = _stair(c, m['stair'], x0, x1, z0, z1, g, top, n, p, m['turrets'])
    fit = None
    if m.get('fit_out'):
        fit = _fit_out(c, m['fit_out'], x0, z0, g, n, p)
    return dict(
        stair=stair, fit_out=fit,
        footprint=footprint(m, p), at=(x0 + W / 2, top - 4, z0), top=top, ridge=ridge,
        box=(x0, x1, z0, z1), g=g, door=door_pt, chimney=(cx, chim_z[0], chim_z[-1]),
        side_z=side_z, fires=[fire] if fire else [],
        accents=[('Quoins ({A})', (x0, g + 6.5, z0), 'left'),
                 ('Crown = garret floor, top 2 rows ({A})', (x0 + W / 2, top + 0.5, z0), 'right'),
                 ('Turret heads ({A})', (x1 + 0.5, top + 1.5, z0 - 1), 'right'),
                 ('Corbel course ({B})', (x0 + 3.5, top - CR + 0.7, z0 - 1), 'right'),
                 ('Chimney stack, +x wall', (cx + 0.5, ridge + 1.5, chim_z[0]), 'right'),
                 ('Crow-stepped slate roof', (x0 + W / 2, ridge - 3, z0 + D / 2), 'left'),
                 ('Stone body + cobble base', (x1 - 1.5, g + 3.5, z0), 'right')])


def _stair(c, st, x0, x1, z0, z1, g, top, n, p, turrets):
    """The stair (parts.landing_stair, or parts.newel_stair when the spec
    names a newel) in the shell; returns it in the ward frame: path
    [((x, z), walking y, kind)], floors (walking y, ground first, the garret
    last), the interior cells, the newel cell (None without one), and
    `solid`: the cells that run solid through a slab (a newel, and the
    turrets' inner corner columns, which stand on the garret slab's rows)."""
    def cell(q):
        return (x0 + 1 + q[0], z0 + 1 + q[1])
    floors = [g + p.floor_level(k) for k in range(n + 1)]
    interior = [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)]
    cycle = [cell(q) for q in st['cycle']]
    if st.get('newel'):
        newel = cell(st['newel'])
        path = P.newel_stair(c, cycle, newel, st['start'], st['landings'], floors, (g, top),
                             interior, storey=p.storey)
    else:
        newel = None
        path = P.landing_stair(c, cycle, st['start'], floors, interior, storey=p.storey)

    def ward(q):
        X, _, Z = c.pos(q[0], 0, q[1])
        return (X, Z)
    oy = c.pos(0, 0, 0)[1]
    inner = {'fl': (x0 + 1, z0 + 1), 'fr': (x1 - 1, z0 + 1),
             'bl': (x0 + 1, z1 - 1), 'br': (x1 - 1, z1 - 1)}
    return dict(path=[(ward(q), s + oy, kind) for q, s, kind in path],
                floors=[F + oy for F in floors], interior={ward(q) for q in interior},
                newel=ward(newel) if newel else None,
                solid=({ward(newel)} if newel else set()) | {ward(inner[t]) for t in turrets})


def _fit_out(c, name, x0, z0, g, n, p):
    """The fit-out table `name` (castlekit.fitouts) in the shell; returns it in
    the ward frame: pieces [{name, floor, role, cells (x, z), ys, access,
    label, at (label point), work, src}], free {floor: [(x, z)]} (cells kept
    clear) and blocks (every placed position)."""
    pieces, free = FO.table(name)
    floors = [g + p.floor_level(k) for k in range(n + 1)]

    def cell(q):
        return (x0 + 1 + q[0], z0 + 1 + q[1])

    def ward(xz):
        X, _, Z = c.pos(xz[0], 0, xz[1])
        return (X, Z)
    oy = c.pos(0, 0, 0)[1]
    out, blocks = [], set()
    for pc, placed in P.fit_out(c, pieces, cell, floors):
        cells = sorted({ward((x, z)) for x, _, z in placed})
        ys = sorted({y + oy for _, y, _ in placed})
        blocks |= {c.pos(*q) for q in placed}
        xz = sorted({(x, z) for x, _, z in placed})
        span = ((max(x for x, _ in xz) - min(x for x, _ in xz) + 1) *
                (max(z for _, z in xz) - min(z for _, z in xz) + 1))
        if span != len(xz):                 # cells apart (two night stands): label the first
            xz = [cell(pc.cells[0])]
        lx = sum(c.point(x + .5, 0, z + .5)[0] for x, z in xz) / len(xz)
        lz = sum(c.point(x + .5, 0, z + .5)[2] for x, z in xz) / len(xz)
        out.append(dict(name=pc.name, floor=pc.floor, role=pc.role, cells=cells, ys=ys,
                        access=[ward(cell(a)) for a in pc.access], label=pc.label,
                        at=(lx, max(ys) + .5, lz), work=pc.work, src=pc.src))
    return dict(name=name, pieces=out, blocks=blocks,
                free={k: [ward(cell(q)) for q in v] for k, v in free.items()})
