"""Corner tower form 'railed_corner': ward 1's corner tower with the railed
wall's top (USER, Dec 2026: wall round 7). The square_corner footprint (at
-proj..inn on both sides' frames) and its floors, ladder, walk doors and
ground door, but:

- the body is `body_rows` rows (walls and a solid deck on the top row,
  COUNT: 13, one more than two storeys) on a light skirt 1 out: a `skirt`
  block at row 0 and a bottom `skirt_slab` over it (COUNT);
- plain stone corners (USER: no quoins, no deepslate or diorite on the
  corners); a flush accent A `band` row (the curtain's corbel line);
- on each outer face, centred, 1 x 2 slits at `slit_rows` with an accent A
  sill under each;
- the head: an accent A corbel ring 1 out at the deck row, a stone parapet
  ring on it and a railed top (parts.rail_head): the deepslate wall rail,
  a deepslate lantern post at each corner with its foot (the parapet block
  under it) deepslate too.

No banner and no merlons. Drawn in the ward frame as square_corner; the
ward passes m['ring'] and m['walls']."""
from .. import parts as P
from . import tower_corner as T

KIND = 'corner_tower'
NAME = 'railed_corner'


def footprint(m, p):
    return T.footprint(m, p)


def build(c, m, p):
    inn, ground_door = m['inn'], m['ground_door']
    body, band, slit_rows = m['body_rows'], m['band_row'], m['slit_rows']
    box = footprint(m, p)
    x0, x1, z0, z1 = box
    P.foundation(c, [(x, z) for x in range(x0 - 1, x1 + 2) for z in range(z0 - 1, z1 + 2)],
                 batter_every=p.batter_every)
    side0, end0 = m['walls'][0]
    _, out, _ = P.side_frame(m['ring'], side0)
    shell_top = P.tower_shell(c, box, 0, m['storeys'], p, out)
    top = body - 1                                   # the deck row
    for y in range(shell_top + 1, top + 1):          # the body up to body_rows, deck on top
        for x, z in P.perimeter(x0, x1, z0, z1):
            c.put(x, y, z, 'wall')
    c.fill(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1, 'floor')
    lx, lz = {'-x': (x0 + 1, z0 + 1), '+x': (x1 - 1, z1 - 1),
              '-z': (x1 - 1, z0 + 1), '+z': (x0 + 1, z1 - 1)}[out]
    for y in range(shell_top + 1, top + 1):          # the ladder on through the deck
        c.put(lx, y, lz, 'ladder', wall=out)
    LP, _, ln = P.side_frame(m['ring'], side0)      # the (lower) first wall: ground door
    luf = T._face(ln, end0, inn)
    lst = 1 if end0 == 'start' else -1
    door_at = LP(luf, inn)
    step_in = LP(luf + lst, inn)
    inner = LP(luf + lst, inn + 1)
    for x, z in P.perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):    # the skirt
        if c.get(x, 0, z) is not None or (x, z) == step_in or \
                (not ground_door and (x, z) == inner):
            continue
        c.put(x, 0, z, m['skirt'])
        c.put(x, 1, z, m['skirt_slab'], type='bottom')
    P.band(c, x0, x1, z0, z1, band, 'accent_a', only='wall')
    outs = [P.side_frame(m['ring'], sd)[1] for sd, _ in m['walls']]
    xm, zm = (x0 + x1) // 2, (z0 + z1) // 2
    face = {'-z': ((xm, z0), (0, 1)), '+z': ((xm, z1), (0, -1)),
            '-x': ((x0, zm), (1, 0)), '+x': ((x1, zm), (-1, 0))}
    slits = []
    for o in outs:
        (x, z), (ix, iz) = face[o]
        for r in slit_rows:
            for k in range(2):
                c.remove(x, r + k, z)
                if c.get(x + ix, r + k, z + iz) is not None and \
                        not c.is_role(x + ix, r + k, z + iz, 'ladder'):
                    c.remove(x + ix, r + k, z + iz)
            c.put(x, r - 1, z, 'accent_a')
            slits.append((x, r, z, o))
    P.course(c, x0, x1, z0, z1, top, 'accent_a_stairs')
    for x, z in P.perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if c.get(x, top + 1, z) is None:
            c.put(x, top + 1, z, 'wall')
    P.rail_head(c, x0 - 1, x1 + 1, z0 - 1, z1 + 1, top + 2, rail=m['rail'], post=m['post'],
                post_rows=m['post_rows'])
    walk = p.wall_walk
    doors = []
    for sd, en in m['walls']:
        xz, _, n = P.side_frame(m['ring'], sd)
        uf = T._face(n, en, inn)
        P.walk_door(c, xz, uf, p, walk)
        st = 1 if en == 'start' else -1
        dx_, dz_ = xz(uf + 0.5 * st, sum(p.walk_rows) / 2)
        doors.append((dx_ + 0.5, walk + 1.5, dz_ + 0.5))
    lx, lz = door_at
    if ground_door:
        passage = LP(luf - lst, inn)
        for x, z in (door_at, passage):
            c.clear(x, 0, z, x, 1, z)
        c.door(lx, 0, lz, 'door', facing=T.U_DIR[(lst, side0)], hinge='left')
        c.put(lx, 2, lz, 'feature')                  # lintel stone
    ox, oz = P.OUT_VEC[out]
    xc, zc = (x0 + x1) / 2 + 0.5, (z0 + z1) / 2 + 0.5
    fc = (xc + ox * (x1 - x0 + 1) / 2, zc + oz * (z1 - z0 + 1) / 2)
    pc = {'-z': (x0 - 1, z0 - 1), '+z': (x1 + 1, z1 + 1),
          '-x': (x0 - 1, z1 + 1), '+x': (x1 + 1, z0 - 1)}[out]
    sx, sr, sz, so = slits[0]
    sox, soz = P.OUT_VEC[so]
    acc = [(f'Corner lantern post, deepslate (rail at g+{top + 2})',
            (pc[0] + 0.5, top + 2 + m['post_rows'] + 1.4, pc[1] + 0.5), 'right'),
           ('Corbel ring ({A}) under a stone parapet', (fc[0], top + 0.5, fc[1]), 'right'),
           ('Band ({A})', (fc[0] + (0.5 if oz else 0), band + 0.5, fc[1] + (0.5 if ox else 0)),
            'right'),
           ('Slit 1 x 2 over a sill ({A})', (sx + 0.5 + 0.5 * sox, sr + 1, sz + 0.5 + 0.5 * soz),
            'right'),
           ('Smooth stone skirt', (x0 + 2.5, 1.25, z0 - 1), 'right'),
           (f'Walk door 2 x 3 at g+{walk}', doors[0], 'left')]
    if ground_door:
        acc.append(('Ground door 1 wide in the inner corner', (lx + 0.5, 1, lz + 0.5), 'left'))
    return dict(footprint=box, top=top, doors=doors, walk=walk,
                ground_door=(lx + 0.5, 1, lz + 0.5) if ground_door else None,
                lane=step_in if ground_door else None,
                at=(fc[0], top - 3, fc[1]), accents=acc)
