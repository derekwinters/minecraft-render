"""Open-plot form 'staked' (vision_modules.open_plot): the pad left as it is,
a dashed path outline along the usable area's edge and a fence stake at
each usable corner. Corners under a ring tower (m['tower_cells'], local cells,
given by the ward) are left out.

Frame: the plot's own (x, z 0..15), y 0 = the walking level."""
KIND = 'open_plot'
NAME = 'staked'


def footprint(m, p):
    u0, u1 = m['usable']
    return (u0, u1, u0, u1)


def build(c, m, p):
    u0, u1 = m['usable']
    skip = {tuple(q) for q in m.get('tower_cells', ())}
    for x in range(u0, u1 + 1):
        for z in range(u0, u1 + 1):
            edge = x in (u0, u1) or z in (u0, u1)
            if edge and (x + z) % 2 == 0 and (x, z) not in skip:
                c.put(x, -1, z, 'path')
    stakes = []
    for x in (u0, u1):
        for z in (u0, u1):
            if (x, z) in skip:
                continue
            c.fill(x, 0, z, x, m['stake_h'] - 1, z, 'fence')
            stakes.append((x, z))
    return dict(footprint=footprint(m, p), stakes=stakes, at=(8.0, 0, 8.0), accents=[])
