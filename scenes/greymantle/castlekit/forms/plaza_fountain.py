"""Plaza form 'fountain' (vision_modules.fountain_plot): the usable area
paved with a band round the basin; a basin with cut corners and an accent
(A) coping, water; a 2 x 2 pedestal with an upper bowl (A rim, water);
stair benches on three sides facing the fountain (the front is the route
in); lantern posts; raised flower beds in the corners.

Frame: the plot's own (x, z 0..15), y 0 = the walking level."""
from .. import parts as P

KIND = 'plaza'
NAME = 'fountain'


def footprint(m, p):
    u0, u1 = m['usable']
    return (u0, u1, u0, u1)


def build(c, m, p):
    u0, u1 = m['usable']
    b0, b1 = m['basin']
    p0, p1 = m['pedestal']
    for x in range(u0, u1 + 1):
        for z in range(u0, u1 + 1):
            band = b0 - 1 <= x <= b1 + 1 and b0 - 1 <= z <= b1 + 1
            c.put(x, -1, z, 'pave_band' if band else 'pave')
    for x in range(b0, b1 + 1):
        for z in range(b0, b1 + 1):
            if x in (b0, b1) or z in (b0, b1):
                c.put(x, 0, z, 'wall')
                c.put(x, 1, z, 'accent_a_slab')
            else:
                c.put(x, -1, z, 'basin_floor')
                c.put(x, 0, z, 'water')
    for x in (p0, p1):
        for z in (p0, p1):
            c.fill(x, 0, z, x, 1, z, 'wall')
            c.put(x, 2, z, 'feature')
            c.put(x, 3, z, 'water')
    for x in range(p0 - 1, p1 + 2):
        for z in range(p0 - 1, p1 + 2):
            if not (p0 <= x <= p1 and p0 <= z <= p1):
                c.put(x, 3, z, 'accent_a_slab')
    for x, z, f in m['benches']:
        c.put(x, 0, z, 'bench', facing=f)
    fl = m['flowers']
    for i, (x, z) in enumerate(m['planters']):
        for dx in (0, 1):
            for dz in (0, 1):
                c.put(x + dx, 0, z + dz, 'pad')
                c.put_block(x + dx, 1, z + dz, fl[(i + dx + 2 * dz) % len(fl)])
    for x, z in m['posts']:
        P.lantern_post(c, x, 0, z)
    bc = (b0 + b1) / 2 + 0.5
    return dict(footprint=footprint(m, p), at=(bc, 1, bc), basin=(bc, 1, bc),
                accents=[('Basin coping ({A})', (b0 + 1.5, 1.5, b0), 'right'),
                         ('Upper bowl rim ({A})', (p1 + 0.5, 3.5, p0 - 1), 'left'),
                         ('Stair benches', (2.5, 0.5, 7.5), 'right')])
