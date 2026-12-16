"""Court form 'gate_court' (vision.court_plot): the court behind the
gatehouse: lantern posts symmetric about the gate, yard stores, a hitching
rail, and the main route painted from the gate passage back to the lane.
Optional m['fountain'] (the building's "fountain" variant): a small basin
(x0, x1, z0, z1) beside the route, its rim in the wall role with an accent
slab coping and water inside.

Frame: the plot's own (x, z 0..15), y 0 = the walking level; drawn in place,
so the route is painted on the ward's pad."""
from .. import parts as P

KIND = 'court'
NAME = 'gate_court'


def footprint(m, p):
    return (2, 13, 2, 13)


def build(c, m, p):
    for x, z in m['posts']:
        P.lantern_post(c, x, 0, z)
    for x, z, pattern in m['stores']:
        P.stores(c, x, z, 0, pattern)
    for x, z in m['rail']:
        c.put(x, 0, z, 'fence')
    x0, width, za, zb = m['route']
    acc = [('Main route from the gate passage', (x0 + 1.5, 0, zb - 2.5), 'left')]
    info = {}
    if m.get('fountain'):
        info['fountain'] = fountain(c, m['fountain'], (x0, x0 + width - 1))
        fx0, fx1, fz0, fz1 = info['fountain']
        acc.append(('Fountain basin beside the route', ((fx0 + fx1 + 1) / 2, 1.0, (fz0 + fz1 + 1) / 2),
                    'right'))
    P.paint_path(c, [(x0, za), (x0, zb)], width=width)
    return dict(info, footprint=footprint(m, p), at=(x0 + 1.5, 0, zb - 2.5), accents=acc)


def fountain(c, box, route):
    """Basin box (x0, x1, z0, z1): rim = the wall role at y 0 with an accent slab
    coping at y 1, water at y 0 over the basin floor inside. Must stay off the
    route's columns `route` (x0, x1)."""
    x0, x1, z0, z1 = box
    if x1 - x0 < 2 or z1 - z0 < 2:
        raise ValueError(f'fountain basin {box} needs at least 3 x 3')
    if not (x1 < route[0] or x0 > route[1]):
        raise ValueError(f'fountain basin {box} blocks the route x {route[0]}..{route[1]}')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                c.put(x, 0, z, 'wall')
                c.put(x, 1, z, 'accent_a_slab')
            else:
                c.put(x, -1, z, 'basin_floor')
                c.put(x, 0, z, 'water')
    return tuple(box)
