"""Gate form 'twin_tower_gatehouse': a two-storey gate body in the curtain
with two square flanking towers projecting into the field.

Geometry (all measurements from the building spec / style defaults):
    body      width x depth, front `front` rows from the field face
              (negative = outside), `storeys` storeys of the style's standard
    towers    tower_width wide at both ends of the body, from tower_project
              outside the field face back into the body's front wall,
              tower_up_storeys storeys taller than the body
    passage   opening_width wide on the body's centre line, opening_height
              high (None = the style's clear storey height), through the body
    walk      the curtain's wall walk enters the upper floor through both
              side walls, in the curtain's walk rows
    top       'roof' (default): merlons on the machicolations and a hipped
              slate roof in the body parapet; 'railed' (ward 1, USER, Dec
              2026: wall round 7): no roof, the body's top slab a flat
              stone-brick deck (a second standing area), and on the body
              and both towers a plain parapet row on the corbels with the
              railed wall's top (parts.rail_head: `rail`, corner `post`s,
              lantern posts with deepslate feet; the body's two front
              corners, against the towers, a plain post)
Accents: primary (accent_a) on the arch voussoirs and the machicolation
corbels, secondary (accent_b) on the arch springers.
"""
from .. import parts as P

KIND = 'gate'
NAME = 'twin_tower_gatehouse'


def _dims(m, p):
    W, D = m['width'], m['depth']
    aw = m['opening_width']
    ah = m['opening_height'] if m.get('opening_height') is not None else p.clear
    if (W - aw) % 2:
        raise ValueError(f'passage ({aw}) and body ({W}) widths must have the same parity')
    bz0 = m['front']
    return dict(W=W, D=D, aw=aw, ah=ah, x0=0, x1=W - 1, bz0=bz0, bz1=bz0 + D - 1,
                tz0=-m['tower_project'], tw=m['tower_width'])


def footprint(m, p):
    d = _dims(m, p)
    return (d['x0'], d['x1'], d['tz0'], d['bz1'])


def build(c, m, p):
    d = _dims(m, p)
    x0, x1, bz0, bz1, tz0 = d['x0'], d['x1'], d['bz0'], d['bz1'], d['tz0']
    W, D, aw, ah = d['W'], d['D'], d['aw'], d['ah']
    storeys = m['storeys']
    T = storeys * p.storey - 1                      # top wall row; roof deck walks at T + 1
    TT = T + m['tower_up_storeys'] * p.storey
    xm = (x0 + x1) // 2
    mid = sorted({xm, x0 + x1 - xm})
    xc = (x0 + x1 + 1) / 2

    # body shell, floor slabs, base course
    P.shell(c, x0, x1, bz0, bz1, 0, T, 'wall')
    for k in range(1, storeys + 1):
        P.floor_slabs(c, x0, x1, bz0, bz1, p.slab_rows(k), 'floor')
    P.band(c, x0, x1, bz0, bz1, 0, 'base')

    # flanking towers, slits on the field face and the outer side face, one per storey
    towers = [(x0, x0 + d['tw'] - 1), (x1 - d['tw'] + 1, x1)]
    for tx0, tx1 in towers:
        P.tower(c, tx0, tx1, tz0, bz0, 0, TT,
                slit_ys=[p.floor_level(k) + p.win_up for k in range(storeys + 1)],
                slit_h=p.win_h,
                slit_faces=[(tx0 + 1, tz0), (tx0 if tx0 == x0 else tx1, tz0 + 1)])

    # wall walk enters the upper floor through both side walls (wall connection)
    walk = p.wall_walk
    for xs in (x0, x1):
        c.clear(xs, walk, p.walk_rows[0], xs, walk + p.walk_door_h - 1, p.walk_rows[1])

    # gate passage on the centre line, arch on both faces
    ax0 = x0 + (W - aw) // 2
    ax1 = ax0 + aw - 1
    P.passage(c, ax0, ax1, bz0, bz1, 0, ah, lintel='wall')
    for zf, out in ((bz0, -1), (bz1, 1)):
        P.arch(c, ax0, ax1, 0, ah, zf, ring='accent_a', key='feature',
               springer='accent_b_stairs', teeth='bars')
        wall = '+z' if out < 0 else '-z'
        P.torch(c, ax0 - 1, 2, zf + out, wall)
        P.torch(c, ax1 + 1, 2, zf + out, wall)
    for x in range(ax0, ax1 + 1):                   # raised portcullis
        c.put(x, ah - 1, bz0 + 1, 'bars')

    # upper-floor windows over the jambs, banner(s) over the gate front and back
    yw = p.floor_level(1) + p.win_up
    for zf in (bz0, bz1):
        for x in (ax0 - 1, ax1 + 1):
            P.window(c, x, yw, zf, h=p.win_h)
    for x in mid:
        P.banner(c, x, yw + p.win_h, bz0 - 1, '+z')
        P.banner(c, x, yw + p.win_h, bz1 + 1, '-z')

    # machicolations on the body and both towers, hipped roof in the body parapet
    heads = [(x0, x1, bz0, bz1, T)] + [(tx0, tx1, tz0, bz0, TT) for tx0, tx1 in towers]
    railed = m.get('top', 'roof') == 'railed'
    if railed:
        in_tower = {(x, z) for tx0, tx1 in towers for x in range(tx0, tx1 + 1)
                    for z in range(tz0, bz0 + 1)}
        for i, (cx0, cx1, cz0, cz1, yy) in enumerate(heads):
            P.course(c, cx0, cx1, cz0, cz1, yy, 'accent_a_stairs')
            ring = P.perimeter(cx0 - 1, cx1 + 1, cz0 - 1, cz1 + 1)
            skip = in_tower if i == 0 else set()
            for x, z in ring:
                if (x, z) not in skip and c.get(x, yy + 1, z) is None:
                    c.put(x, yy + 1, z, 'wall')
            front = {(cx0 - 1, cz0 - 1), (cx1 + 1, cz0 - 1)} if i == 0 else set()
            lamps = [q for q in ((cx0 - 1, cz0 - 1), (cx1 + 1, cz0 - 1), (cx0 - 1, cz1 + 1),
                                 (cx1 + 1, cz1 + 1)) if q not in front]
            P.rail_head(c, cx0 - 1, cx1 + 1, cz0 - 1, cz1 + 1, yy + 2, rail=m.get('rail', 'rail_dark'),
                        post=m.get('post', 'post_dark'), post_rows=m.get('post_rows', 2), lamps=lamps, skip=skip)
    else:
        for (cx0, cx1, cz0, cz1, yy) in heads:
            P.machicolation(c, cx0, cx1, cz0, cz1, yy, corbel='accent_a_stairs', parapet='wall')
        P.hip_roof(c, x0, x1, bz0 + 1, bz1, T + 1, 'roof_stairs', 'roof')

    return dict(
        footprint=(x0, x1, tz0, bz1), passage=(ax0, ax1, bz0, bz1), opening=(aw, ah),
        passage_depth=D, wall_ends=(x0, x1), walk=walk,
        T=T, TT=TT, mid=mid, xc=xc, towers=towers, body=(x0, x1, bz0, bz1),
        at=(xc, T, bz0 - 1),
        accents=[('Arch voussoirs ({A})', (ax0 - 0.5, ah + 0.5, bz0), 'right'),
                 ('Keystone (chiseled)' if len(mid) == 1 else 'Keystones (chiseled, a pair)',
                  (xc, ah + 0.5, bz0), 'left'),
                 ('Springers ({B})', (ax1 + 0.5, ah - 0.4, bz0), 'left'),
                 ('Machicolation corbels ({A})', (xc, T + 0.7, bz0 - 1), 'left'),
                 ('Tower machicolations ({A})', (x0 + 1.5, TT + 0.7, tz0 - 1), 'right'),
                 ('Wall walk enters the upper floor', (x0, walk + 1.5, p.walk_rows[1]), 'right'),
                 (('Deepslate rail round a flat stone-brick deck', (xc + 2, T + 2.5, bz0 - 1.5), 'right')
                  if railed else
                  ('Hipped slate roof', (xc + 3, T + 3.5, bz0 + D / 2), 'right'))])
