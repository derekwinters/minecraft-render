"""Wall tower form 'railed_seam': ward 1's seam tower with the railed wall's top
(USER, Dec 2026: the seam towers railed like the corner towers). The
seam_tower footprint, shell, floors, ladder, walk doors with their accent
surrounds, ground door and banner, but:

- the body is `body_rows` rows (walls and a solid deck on the top row), level
  with the railed corner towers' (ESTIMATE: the ring's tower tops at one
  height);
- no merlons and no string course at the deck: an accent A corbel ring 1 out
  at the deck row, a stone parapet ring on it and a railed top
  (parts.rail_head): the deepslate wall rail and a tall deepslate lantern post
  on a deepslate foot at each corner, as railed_corner.

A corner lantern post is left out (the corner keeps a plain post block) where
the curtain's own lantern post stands below it in the same column, or at the
side-frame (u, d) corners in `skip_lamps`. With the ward's proj 2 the head's
corners stand 3 out in the field and 1 into the lane, clear of the curtain,
so none is left out. The head ring's sides do cross the curtain's parapet
plane (d -1): a curtain lantern post right under one (its lantern touching
the corbel) loses its lantern and its rail runs up into the corbel.

Drawn in the ward frame as seam_tower; the ward passes m['ring'], m['side']
and m['u']."""
from .. import parts as P
from . import tower_seam as S

KIND = 'wall_tower'
NAME = 'railed_seam'


def footprint(m, p):
    return S.footprint(m, p)


def build(c, m, p):
    xz, out, _ = P.side_frame(m['ring'], m['side'])
    box = footprint(m, p)
    x0, x1, z0, z1 = box
    P.foundation(c, P.cells(x0, x1, z0, z1), batter=P.OUT_VEC[out],
                 batter_every=p.batter_every)
    shell_top = P.tower_shell(c, box, 0, m['storeys'], p, out)
    top = m['body_rows'] - 1                         # the deck row
    for y in range(shell_top + 1, top + 1):
        for x, z in P.perimeter(x0, x1, z0, z1):
            c.put(x, y, z, 'wall')
    c.fill(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1, 'floor')
    lx, lz = {'-x': (x0 + 1, z0 + 1), '+x': (x1 - 1, z1 - 1),
              '-z': (x1 - 1, z0 + 1), '+z': (x0 + 1, z1 - 1)}[out]
    for y in range(shell_top + 1, top + 1):          # the ladder on through the deck
        c.put(lx, y, lz, 'ladder', wall=out)
    P.band(c, x0, x1, z0, z1, 0, 'base', only='wall')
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
    P.banner(c, fx + ox, top - 3, fz + oz, P.INV[out])
    # the head: corbels, a stone parapet ring, the railed top. A curtain lantern post
    # standing right under the head ring (its lantern at top - 1, touching the corbel)
    # loses its lantern: its rail runs on up into the corbel, the post a column under
    # the head (the tower's corner lantern beside it lights the spot)
    capped = []
    for x, z in P.perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if c.is_role(x, top - 1, z, 'lantern'):
            c.put(x, top - 1, z, m['rail'])
            capped.append((x, z))
    P.course(c, x0, x1, z0, z1, top, 'accent_a_stairs')
    for x, z in P.perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if c.get(x, top + 1, z) is None:
            c.put(x, top + 1, z, 'wall')
    corners = [(x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x0 - 1, z1 + 1), (x1 + 1, z1 + 1)]
    skip = {xz(a, b) for a, b in m.get('skip_lamps') or ()}
    below = [q for q in corners if any(c.is_role(q[0], y, q[1], 'lantern')
                                       for y in range(walk, top))]
    lamps = [q for q in corners if q not in skip and q not in below]
    P.rail_head(c, x0 - 1, x1 + 1, z0 - 1, z1 + 1, top + 2, rail=m['rail'], post=m['post'],
                post_rows=m['post_rows'], lamps=lamps)
    gx, gz = xz(u, inner)
    lx, lz = xz(u, inner + 1)
    side = m['side']
    return dict(footprint=box, top=top, doors=doors, side=side, walk=walk,
                skipped_lamps=sorted(set(corners) - set(lamps)), capped_posts=capped,
                ground_door=(gx + 0.5 - (0.5 if side in ('front', 'back') else 0), 1,
                             gz + 0.5 - (0.5 if side in ('left', 'right') else 0)),
                lane=(lx, lz), inward=(-ox, -oz), at=(fx + 0.5, top - 3, fz + 0.5),
                accents=[('Walk-door surrounds ({A})', doors[0], 'left'),
                         ('Corbel ring ({A}), stone parapet, deepslate rail',
                          (fx + 0.5, top + 0.5, fz), 'right'),
                         ('Ground door, ward side', (gx + 0.5, 1, gz + 0.5), 'right')])
