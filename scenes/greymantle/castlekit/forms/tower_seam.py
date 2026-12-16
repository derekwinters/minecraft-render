"""Wall tower form 'seam_tower' (vision.seam_tower): a tower on a plot seam
of a ring side, `width` wide (the lane it closes: two borders) from proj past
the field face to the curtain's inner face. n storeys, deck with merlons and
trim caps; the walk passes through 2 x walk_door_h doors with accent (A)
surrounds; a 2-wide ground door in the inner face at the end of the lane
with an accent head; a secondary-accent (B) string course at the deck; a
banner on the outer face.

Drawn in the ward frame with the kit's side frame for positions along the
wall (see tower_corner). The ward passes m['ring'], m['side'] and m['u'],
the seam's position along the side."""
from .. import parts as P

KIND = 'wall_tower'
NAME = 'seam_tower'


def footprint(m, p):
    xz, _, _ = P.side_frame(m['ring'], m['side'])
    u, h = m['u'], m['width'] // 2
    return P.bbox([xz(uu, d) for uu in (u - h, u + h - 1)
                   for d in (-m['proj'], p.wall_thick - 1)])


def build(c, m, p):
    xz, out, _ = P.side_frame(m['ring'], m['side'])
    box = footprint(m, p)
    x0, x1, z0, z1 = box
    P.foundation(c, P.cells(x0, x1, z0, z1), batter=P.OUT_VEC[out],
                 batter_every=p.batter_every)
    top = P.tower_shell(c, box, 0, m['storeys'], p, out)
    P.band(c, x0, x1, z0, z1, 0, 'base', only='wall')
    P.band(c, x0, x1, z0, z1, top, 'accent_b', only='wall')
    P.crenellate_alt(c, x0, x1, z0, z1, top + 1, 'wall')
    P.cap_merlons(c, x0, x1, z0, z1, top + 1, 'trim_slab')
    u, h = m['u'], m['width'] // 2
    walk = p.wall_walk
    doors = []
    for uf, st in ((u - h, -1), (u + h - 1, 1)):
        P.walk_door(c, xz, uf, p, walk)
        jx, jz = xz(uf, 0)
        for y in range(walk, walk + p.walk_door_h):
            c.put(jx, y, jz, 'accent_a')
        for d in (0, 1, 2):
            hx, hz = xz(uf, d)
            c.put(hx, walk + p.walk_door_h, hz, 'accent_a')
        dx_, dz_ = xz(uf + 0.5 * st, 1.5)
        doors.append((dx_ + 0.5, walk + 1.5, dz_ + 0.5))
    inner = p.wall_thick - 1
    for uu, hinge in ((u - 1, 'left'), (u, 'right')):
        x, z = xz(uu, inner)
        c.clear(x, 0, z, x, 1, z)
        c.door(x, 0, z, 'door', facing=P.INV[out], hinge=hinge)
        c.put(x, 2, z, 'accent_a')
    ox, oz = P.OUT_VEC[out]
    fx, fz = xz(u, -m['proj'])
    P.banner(c, fx + ox, top - 2, fz + oz, P.INV[out])
    gx, gz = xz(u, inner)
    lx, lz = xz(u, inner + 1)
    side = m['side']
    return dict(footprint=box, top=top, doors=doors, side=side, walk=walk,
                ground_door=(gx + 0.5 - (0.5 if side in ('front', 'back') else 0), 1,
                             gz + 0.5 - (0.5 if side in ('left', 'right') else 0)),
                lane=(lx, lz), inward=(-ox, -oz), at=(fx + 0.5, top - 3, fz + 0.5),
                accents=[('Walk-door surrounds ({A})', doors[0], 'left'),
                         ('String course at the deck ({B})', (fx + 0.5, top + 0.5, fz), 'right'),
                         ('Ground door, ward side', (gx + 0.5, 1, gz + 0.5), 'right')])
