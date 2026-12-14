"""Gate form 'barbican' (NEW DESIGN, a proposal: no kit original): an outer
gate work in front of an arched gate in the curtain.

    curtain    runs straight across the form's width at full thickness with
               its walk over the inner arch (as plain_arch)
    side walls two walls project from the curtain's field face into the field,
               (width - opening_width) / 2 thick, solid to the walk; their
               tops carry the curtain's walk out to the outer gate, with a
               crenellated parapet on the field side and the railing on the
               passage side. Between them the passage is open to the sky (the
               killing ground).
    outer gate a gate block across the whole width at the field end, gate_depth
               deep, `storeys` storeys of the style: arched passage with a
               raised portcullis, slits, the walk enters its upper floor from
               both side walls, machicolations and a fighting deck on top
Measurements: width, opening_width, opening_height (None = storey_clear),
project (how far the barbican reaches past the field face), gate_depth,
storeys. Accents as the gatehouse: A on the arch voussoirs, machicolation
corbels and coping, B on the springers.
"""
from .. import parts as P

KIND = 'gate'
NAME = 'barbican'


def _dims(m, p):
    W, aw = m['width'], m['opening_width']
    ah = m['opening_height'] if m.get('opening_height') is not None else p.clear
    if (W - aw) % 2:
        raise ValueError(f'opening ({aw}) and barbican ({W}) widths must have the same parity')
    side = (W - aw) // 2
    if side < 3:
        raise ValueError(f'side walls {side} thick leave no walk (need 3: parapet, walk, rail)')
    L, G = m['project'], m['gate_depth']
    if L < G + 2:
        raise ValueError(f'project {L} leaves no killing ground behind a {G}-deep outer gate')
    if ah + 2 > p.wall_walk:
        raise ValueError(f'opening height {ah} leaves no room under the walk (g + {p.wall_walk})')
    return W, aw, ah, side, L, G


def footprint(m, p):
    W, _, _, _, L, _ = _dims(m, p)
    return (0, W - 1, -L, p.wall_thick - 1)


def build(c, m, p):
    W, aw, ah, side, L, G = _dims(m, p)
    zb = p.wall_thick - 1
    walk = p.wall_walk
    phase = m.get('merlon_phase', 0)
    ax0, ax1 = side, side + aw - 1
    gz0, gz1 = -L, -L + G - 1                      # outer gate block
    # ---- curtain across the width, inner arch through it
    P.wall_run(c, range(W), p, phase=phase)
    P.passage(c, ax0, ax1, 0, zb, 0, ah, lintel='wall')
    for zf in (0, zb):
        P.arch(c, ax0, ax1, 0, ah, zf, ring='accent_a', key='feature',
               springer='accent_b_stairs', teeth='bars')
    # ---- side walls from the outer gate back to the curtain's field face
    walls = [(0, ax0 - 1, 0, ax0 - 1), (ax1 + 1, W - 1, W - 1, ax1 + 1)]   # x0, x1, field, passage
    for x0, x1, xf, xp in walls:
        for x in range(x0, x1 + 1):
            for z in range(gz1 + 1, 0):
                c.fill(x, 0, z, x, walk - 1, z, 'wall')
        for z in range(gz1 + 1, 0):
            c.put(xf, 0, z, 'base')
            c.put(xp, 0, z, 'base')
            c.put(xf, walk, z, 'wall')                      # field-side parapet
            if (z + phase) % 2 == 0:
                c.put(xf, walk + 1, z, 'wall')
                c.put(xf, walk + 2, z, 'accent_a_slab')
            else:
                c.put(xf, walk + 1, z, 'accent_a_slab')
            c.put(xp, walk, z, 'rail')                      # passage-side railing
        # the walk turns out of the curtain onto the side wall
        for x in range(x0, x1 + 1):
            if x == xf:
                continue
            c.clear(x, walk, 0, x, walk + 2, 0)
            if x == xp:
                c.put(x, walk, 0, 'rail')
    # ---- outer gate block
    T = m['storeys'] * p.storey - 1
    P.shell(c, 0, W - 1, gz0, gz1, 0, T, 'wall')
    for k in range(1, m['storeys']):
        P.floor_slabs(c, 0, W - 1, gz0, gz1, p.slab_rows(k), 'floor')
    P.band(c, 0, W - 1, gz0, gz1, 0, 'base')
    P.passage(c, ax0, ax1, gz0, gz1, 0, ah, lintel='wall')
    for zf, out in ((gz0, -1), (gz1, 1)):
        P.arch(c, ax0, ax1, 0, ah, zf, ring='accent_a', key='feature',
               springer='accent_b_stairs', teeth='bars')
    for x in range(ax0, ax1 + 1):                   # raised portcullis
        c.put(x, ah - 1, gz0 + 1, 'bars')
    P.torch(c, ax0 - 1, 2, gz0 - 1, '+z')
    P.torch(c, ax1 + 1, 2, gz0 - 1, '+z')
    for x0, x1, xf, xp in walls:                    # walk doors into the upper floor
        for x in range(min(x0, x1), max(x0, x1) + 1):
            if x != xf:
                c.clear(x, walk, gz1, x, walk + p.walk_door_h - 1, gz1)
    yw = walk + p.win_up                            # slits in the field face and sides
    for x in (1, W - 2):
        P.slit(c, x, yw, gz0, h=p.win_h)
    for x in (0, W - 1):
        P.slit(c, x, yw, gz0 + G // 2, h=p.win_h)
    xm = (W - 1) // 2
    mid = sorted({xm, W - 1 - xm})
    for x in mid:
        P.banner(c, x, yw + p.win_h, gz0 - 1, '+z')
    P.machicolation(c, 0, W - 1, gz0, gz1, T, corbel='accent_a_stairs', parapet='wall')
    xc = W / 2
    return dict(
        footprint=(0, W - 1, gz0, zb), passage=(ax0, ax1, gz0, zb), opening=(aw, ah),
        passage_depth=L + p.wall_thick, wall_ends=(0, W - 1), walk=walk, T=T,
        outer=(0, W - 1, gz0, gz1), side_walls=[(w[0], w[1]) for w in walls],
        at=(xc, T, gz0 - 1),
        accents=[('Outer arch voussoirs ({A})', (ax0 - 0.5, ah + 0.5, gz0), 'left'),
                 ('Springers ({B})', (ax1 + 0.5, ah - 0.4, gz0), 'right'),
                 ('Machicolation corbels ({A})', (xc, T + 0.7, gz0 - 1), 'right'),
                 ('Killing ground: open passage between the side walls',
                  (xc, 0.5, (gz1 + 1) / 2), 'left'),
                 ('Walk on the side walls into the outer gate', (1.5, walk + 0.5, gz1 + 2.5),
                  'left'),
                 ('Inner arch in the curtain ({A})', (ax1 + 0.5, ah + 0.5, 0), 'right')])
