"""Corner tower form 'square_corner' (kit.corner_tower): a square tower at a
ring corner, at -proj..inn on both sides' frames, so it projects proj past
both field faces. n storeys (deck at n * storey) with floors and a ladder;
the walk of each wall passes through a 2 x walk_door_h door; a 1-wide ground
door in the inner corner block faces along the first wall's lane, with a
passage through the proud wall row beside it. Accents (A): the base batter
(a flush course plus an accent stair ring one block out) and merlon caps.
A banner hangs on the first wall's outer face.

Drawn in the ward frame (the kit's direction conventions are in ward axes);
positions along the walls use the kit's side frames (parts.side_frame).
The ward passes m['ring'] and m['walls'] = [(side, 'start' | 'end'), ...]."""
from .. import parts as P

KIND = 'corner_tower'
NAME = 'square_corner'

U_DIR = {(1, 'front'): '+x', (1, 'back'): '+x', (-1, 'front'): '-x', (-1, 'back'): '-x',
         (1, 'left'): '+z', (1, 'right'): '+z', (-1, 'left'): '-z', (-1, 'right'): '-z'}


def _face(n, end, inn):
    return inn if end == 'start' else n - 1 - inn


def footprint(m, p):
    side, end = m['walls'][0]
    xz, _, n = P.side_frame(m['ring'], side)
    inn, proj = m['inn'], m['proj']
    us = range(-proj, inn + 1) if end == 'start' else range(n - 1 - inn, n + proj)
    return P.bbox([xz(u, d) for u in (us[0], us[-1]) for d in (-proj, inn)])


def build(c, m, p):
    inn, ground_door = m['inn'], m['ground_door']
    box = footprint(m, p)
    x0, x1, z0, z1 = box
    P.foundation(c, [(x, z) for x in range(x0 - 1, x1 + 2) for z in range(z0 - 1, z1 + 2)],
                 batter_every=p.batter_every)
    side0, end0 = m['walls'][0]
    _, out, _ = P.side_frame(m['ring'], side0)
    top = P.tower_shell(c, box, 0, m['storeys'], p, out)
    LP, _, ln = P.side_frame(m['ring'], side0)      # the (lower) first wall: ground door
    luf = _face(ln, end0, inn)
    lst = 1 if end0 == 'start' else -1
    door_at = LP(luf, inn)
    step_in = LP(luf + lst, inn)                    # first lane block in front of it
    inner = LP(luf + lst, inn + 1)                  # the ward block diagonal to the corner
    P.band(c, x0, x1, z0, z1, 0, 'accent_a', only='wall')
    for x, z in P.perimeter(x0 - 1, x1 + 1, z0 - 1, z1 + 1):
        if c.get(x, 0, z) is not None or (x, z) == step_in or \
                (not ground_door and (x, z) == inner):
            continue
        f = '+z' if z == z0 - 1 else '-z' if z == z1 + 1 else '+x' if x == x0 - 1 else '-x'
        c.put(x, 0, z, 'accent_a_stairs', facing=f)
    P.crenellate_alt(c, x0, x1, z0, z1, top + 1, 'wall')
    P.cap_merlons(c, x0, x1, z0, z1, top + 1, 'accent_a_slab')
    walk = p.wall_walk
    doors = []
    for sd, en in m['walls']:
        xz, _, n = P.side_frame(m['ring'], sd)
        uf = _face(n, en, inn)
        P.walk_door(c, xz, uf, p, walk)
        st = 1 if en == 'start' else -1
        dx_, dz_ = xz(uf + 0.5 * st, sum(p.walk_rows) / 2)
        doors.append((dx_ + 0.5, walk + 1.5, dz_ + 0.5))
    lx, lz = door_at
    if ground_door:
        passage = LP(luf - lst, inn)
        for x, z in (door_at, passage):
            c.clear(x, 0, z, x, 1, z)
        c.door(lx, 0, lz, 'door', facing=U_DIR[(lst, side0)], hinge='left')
        c.put(lx, 2, lz, 'feature')                  # lintel stone
    fx, fz = {'-z': ((x0 + x1) // 2, z0 - 1), '+z': ((x0 + x1) // 2, z1 + 1),
              '-x': (x0 - 1, (z0 + z1) // 2), '+x': (x1 + 1, (z0 + z1) // 2)}[out]
    P.banner(c, fx, top - 2, fz, P.INV[out])
    ox, oz = P.OUT_VEC[out]
    xc, zc = (x0 + x1) / 2 + 0.5, (z0 + z1) / 2 + 0.5
    face = (xc + ox * (x1 - x0 + 1) / 2, zc + oz * (z1 - z0 + 1) / 2)
    acc = [('Merlon caps ({A})', (x0 + 0.5, top + 2.5, z0), 'left'),
           ('Base batter + base course ({A})', (x0 + 2.5, 0.5, z0 - 1), 'left'),
           ('Deck at g+12 (walls to g+11)', (x1 - 1.5, top + 1, z0 + 2), 'right'),
           ('Walk door 2 x 3 at g+6', doors[0], 'right')]
    if ground_door:
        acc.append(('Ground door 1 wide in the inner corner', (lx + 0.5, 1, lz + 0.5), 'right'))
    return dict(footprint=box, top=top, doors=doors, walk=walk,
                ground_door=(lx + 0.5, 1, lz + 0.5) if ground_door else None,
                lane=step_in if ground_door else None,
                at=(face[0], top - 3, face[1]), accents=acc)
