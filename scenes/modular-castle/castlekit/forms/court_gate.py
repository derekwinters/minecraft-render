"""Court form 'gate_court' (vision.court_plot): the court behind the
gatehouse: lantern posts symmetric about the gate, yard stores, a hitching
rail, and the main route painted from the gate passage back to the lane.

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
    P.paint_path(c, [(x0, za), (x0, zb)], width=width)
    return dict(footprint=footprint(m, p), at=(x0 + 1.5, 0, zb - 2.5),
                accents=[('Main route from the gate passage', (x0 + 1.5, 0, zb - 2.5), 'left')])
