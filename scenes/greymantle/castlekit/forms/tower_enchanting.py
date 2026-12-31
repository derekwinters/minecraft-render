"""Tower form 'enchanting_bell_tower' (enchant_tower_j11, option J on the
11 x 11 octagon): a stone-brick octagonal bell tower whose top storey is a
full enchanting room under a deepslate spire with a bell chamber.

Body: an octagon `width` wide (chamfer `chamfer`, walls 1 thick) of `storeys`
storeys (the style's storey, 2-thick floors), a cobblestone base course,
accent-A string courses at the floor bands, accent-A quoins on the 8 octagon
vertices (long and short stones every quoin_rows rows), one 1 x 2 glass-pane
window per flat face per storey on levels 1-3 with an accent-A sill, a front
door in a accent-A / chiseled surround with wall-and-lantern posts.
Level 4 (the enchanting room, top_headroom rows, a ceiling row over it): the
12 accent-A posts (8 vertices, 4 face middles), purple glass blocks in every
bay, a table with its bookshelf ring (15 shelves, checked), a lectern, chests,
amethyst ring corners and floor inlay, hanging lanterns. Levels 1-3 are
furnished as an entrance and worker's room, a potion room and a scriptorium
(lower_rooms: one room spec per storey under the enchanting room, so the
short variant's 3 storeys use 'level1' and 'workroom', the two merged).
One ladder column against the back wall runs through every 2-thick floor,
or, with the `stair` measurement, a landing stair (parts.landing_stair: a
switchback, or a wall-hugging winding stair round the octagon) in its place,
cut through the floors with guard rails (interiors.check_stair checks
one). The module itself is written in Mason
(enchanting-tower/enchant_tower.mason.yaml). `enchant_lectern` moves the
enchanting room's lectern off the stair's opening.
Roof: amethyst post caps, an accent-A corbel cornice, slate eaves, the
stepped octagonal spire with four purple lucarnes, a bell chamber hollowed
into its lowest stages (spruce beam, bell) and an amethyst finial.

Frame: the plot's own (x, z from the plot's -x / -z corner), y 0 = the ground
floor's walking level. Drawn without the plinth, yard, steps and grass
(enchant_tower.py's 16 x 16 cell); the ward's pad replaces them. The roles it
asks for beyond the style's are set in the building spec: amethyst,
amethyst_cluster, purple_glass, ceiling, timber_slab_dark, post_wall."""
from .. import parts as P

KIND = 'tower'
NAME = 'enchanting_bell_tower'


def _oct(m):
    x0, z0 = m['offset']
    return P.Octagon(x0, z0, m['width'], m['chamfer'])


def footprint(m, p):
    o = _oct(m)
    return (o.x0, o.x1, o.z0 - 1, o.z1)           # the door's lantern posts stand 1 in front


def _at(cell, y):
    return cell[0], y, cell[1]


def build(c, m, p):
    o = _oct(m)
    X0, X1, Z0, Z1, XM, ZM = o.x0, o.x1, o.z0, o.z1, o.xm, o.zm
    n = m['storeys']
    ENCH = n - 1
    walk = [p.floor_level(k) for k in range(n)]        # walking level of each storey
    floor0 = [w - p.slab for w in walk]                # bottom row of each floor slab
    g = walk[0]
    EY = walk[ENCH]                                    # enchanting room walking level = table row
    CEIL = EY + m['top_headroom']
    TOP = CEIL + m['ceiling_rows'] - 1                 # top row of the walls
    band_y = floor0[ENCH] + 1                          # string course at the base of level 4
    table = (XM, ZM)
    lx, lz = o.x1 - m['ladder_in'][0], o.z1 - m['ladder_in'][1]
    ladder, access = (lx, lz), (lx, lz - 1)
    S = m['spire']
    rooms = m['rooms']
    stair = m.get('stair') or {'kind': 'ladder'}
    has_ladder = stair['kind'] == 'ladder'

    # ---- shell, 2-thick floors, ceiling, amethyst inlay, ladder
    for x, z in o.edge:
        c.fill(x, floor0[0], z, x, TOP, z, 'wall')
    for k in range(n):
        for x, z in o.inner:
            c.put(x, floor0[k], z, 'wall')
            c.put(x, floor0[k] + 1, z, 'accent_a' if (x + z) % 2 else 'paving')
    for x, z in o.inner:
        c.put(x, CEIL, z, 'ceiling')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            c.put(XM + dx, EY - 1, ZM + dz, 'amethyst' if (dx, dz) != (0, 0) else 'accent_a')
    if has_ladder:
        for y in range(g, EY + 1):
            c.put(lx, y, lz, 'ladder', wall='+z')

    # ---- facade: base course, window sills, windows, door, level 4, string courses, quoins
    for x, z in o.edge:
        c.put(x, g, z, 'base')
    face_win = {'front': (XM, Z0), 'back': (XM, Z1), 'left': (X0, ZM), 'right': (X1, ZM)}
    for k in range(ENCH):
        y0 = walk[k] + p.win_up
        for face, cell in face_win.items():
            if k == 0 and face == 'front':
                continue                              # the door is on this face
            for y in range(y0, y0 + p.win_h):
                c.put(cell[0], y, cell[1], 'glass', axis=o.pane_axis(cell))
    door_head = g + 2
    c.clear(XM, g, Z0, XM, g + 1, Z0)
    c.door(XM, g, Z0, 'door', facing='-z')
    for y in range(g, g + 3):
        c.put(XM - 1, y, Z0, 'accent_a')
        c.put(XM + 1, y, Z0, 'accent_a')
    c.put(XM, door_head, Z0, 'feature')
    for sx in (-2, 2):
        c.put(XM + sx, g + 2, Z0 - 1, 'lantern')
        c.put(XM + sx, g + 1, Z0 - 1, 'post_wall')
        c.put(XM + sx, g, Z0 - 1, 'post_wall')
    for x, z in o.edge:                                # level 4: string course and top course
        c.put(x, band_y, z, 'accent_a')
        c.put(x, TOP, z, 'accent_a')
    for cell in o.edge:
        if cell not in o.post_set:
            for y in range(EY, CEIL):
                c.put(cell[0], y, cell[1], 'purple_glass')
    for cell in o.posts:
        c.fill(cell[0], band_y + 1, cell[1], cell[0], TOP, cell[1], 'accent_a')
    bands = [floor0[k] + 1 for k in range(1, ENCH)]    # string courses of levels 2 and 3
    for y in bands:
        for x, z in o.edge:
            c.put(x, y, z, 'accent_a')
    qy0, qrows = g + m['quoin_from'], m['quoin_rows']
    for v in o.verts:                                  # vertex stone only, every other step
        for y in range(qy0, band_y):
            if y in bands or ((y - qy0) // qrows) % 2:
                continue
            c.put(v[0], y, v[1], 'accent_a')
    for k in m['sill_levels']:                         # window sills
        y0 = walk[k] + p.win_up
        for face, cell in face_win.items():
            if k == 0 and face == 'front':
                continue
            c.put(cell[0], y0 - 1, cell[1], 'accent_a')

    # ---- enchanting room
    gap = P.enchanting_ring(c, table, m['shelf_ring'], EY)
    for sx in (-2, 2):                                 # ring corners: amethyst + cluster
        for sz in (-2, 2):
            if (XM + sx, ZM + sz) == gap:
                continue
            c.put(XM + sx, EY, ZM + sz, 'amethyst')
            c.put(XM + sx, EY + 1, ZM + sz, 'amethyst_cluster')
    for sx in (-2, 2):
        c.put_block(XM + sx, EY + 1, ZM, 'candle')
    c.put_block(XM, EY + 1, ZM + 2, 'candle')
    c.put_block(*_at(m.get('enchant_lectern') or (XM, ZM + 4), EY), 'lectern')
    c.put_block(X0 + 2, EY, ZM + 4, 'chest', facing='+x')
    c.put_block(X0 + 2, EY, ZM - 3, 'chest', facing='+x')
    for x, z in ((XM - 3, ZM - 3), (XM + 3, ZM - 3), (XM - 3, ZM + 3), (XM + 3, ZM + 3),
                 (XM, ZM)):
        c.put(x, CEIL - 1, z, 'lantern', hanging=True)

    # ---- the lower rooms (one per storey under the enchanting room)
    _rooms(c, rooms, walk[:ENCH], p, m.get('lower_rooms', ROOMS_DEFAULT))

    # ---- the stair in place of the ladder (after the rooms: it cuts their floors)
    stair_info = None
    if not has_ladder:
        stair_info = _stair(c, stair, o, walk[:ENCH + 1], p)

    # ---- roof: caps, corbel cornice, eaves, spire, lucarnes, finial, bell chamber
    for cell in o.posts:
        ox, oz = o.outward(cell)
        c.put(cell[0] + ox, TOP, cell[1] + oz, 'amethyst')
    P.corbel_ring(c, o, TOP, 'accent_a_stairs', order=o.edge_order(m['edge_frame']))
    from blockrender.world import chamfered, ring
    y = TOP + 1
    for x, z in chamfered(X0 - 1, X1 + 1, Z0 - 1, Z1 + 1, o.chamfer + 1):
        c.put(x, y, z, 'roof')
    spire_base = y + 1
    stages = [tuple(s) for s in S['stages']]
    y = P.octagon_stages(c, o, spire_base, stages)
    k0 = stages[1][0]
    ly = spire_base + stages[0][2]
    for x, z in ((XM, Z0 + k0), (XM, Z1 - k0), (X0 + k0, ZM), (X1 - k0, ZM)):
        c.put(x, ly + 1, z, 'purple_glass')
        c.put(x, ly, z, 'accent_a')
    c.put(XM, y, ZM, 'accent_a')
    c.put(XM, y + 1, ZM, 'amethyst')
    c.put(XM, y + 2, ZM, 'amethyst_cluster')
    spire_top = y + 2
    nch = S['chamber_stages']                          # bell chamber inside the lowest stages
    k, ch, _ = stages[nch - 1]
    fp = chamfered(X0 + k, X1 - k, Z0 + k, Z1 - k, ch)
    chamber = sorted(set(fp) - set(ring(fp)))
    k, ch, _ = stages[nch]
    assert set(chamber) <= set(chamfered(X0 + k, X1 - k, Z0 + k, Z1 - k, ch)), \
        'bell chamber not covered by the next spire stage'
    ch_y1 = spire_base + sum(r for _, _, r in stages[:nch]) - 1
    for yy in range(spire_base, ch_y1 + 1):
        for x, z in chamber:
            c.remove(x, yy, z)
    bell = (XM, spire_base + S['bell_above_base'], ZM)
    for x, z in chamber:                               # spruce beam, wall to wall along x
        if z == bell[2]:
            c.put(x, bell[1] + 1, z, 'timber')
    c.put_block(*bell, 'bell')

    # ---- checks (enchant_tower_j11.check)
    if has_ladder:
        for yy in range(g, EY + 1):
            b = c.get(lx, yy, lz)
            assert b is not None and b.name == c.R('ladder'), f'ladder broken at y {yy}'
        for k in range(ENCH + 1):
            for dy in (0, 1):
                assert c.get(access[0], walk[k] + dy, access[1]) is None, \
                    f'ladder access blocked on level {k + 1}'
        assert max(abs(lx - XM), abs(lz - ZM)) > m['shelf_ring'], 'ladder inside the shelf ring'
    else:
        ring = m['shelf_ring']
        near = [cell for cell, _, _ in stair_info['path']
                if max(abs(cell[0] - XM), abs(cell[1] - ZM)) <= ring]
        assert not near, f'stair cells inside the enchanting ring: {near}'
    for dy in (0, 1):
        assert c.get(XM, g + dy, Z0 + 1) is None, 'door cell blocked'
    shelves = P.check_enchanting(c, table, m['shelf_ring'], EY, m['shelves'])

    cx = X0 + 1.5
    return dict(
        footprint=footprint(m, p), top=TOP, ridge=spire_top, g=g, levels=walk, table=(XM, EY, ZM),
        door=(XM + 0.5, g + 1, Z0), shelves=shelves, ladder=ladder if has_ladder else None,
        stair=stair_info, spire_base=spire_base,
        spire_top=spire_top, bell=bell, ceil=CEIL, octagon=(X0, X1, Z0, Z1),
        at=(XM + 0.5, TOP + 2, Z0 + 2),
        accents=[('Amethyst finial', (XM + 0.5, spire_top - 0.5, ZM + 0.5), 'left'),
                 (f'Polished {{A}} posts and purple glass: level {n}, the enchanting room',
                  (XM + 2, EY + 2.5, Z0), 'left'),
                 ('Deepslate-tile spire with the bell chamber', (XM + 0.5, spire_base + 9, Z0 + 4),
                  'right'),
                 ('String courses in {A} at each floor band',
                  (cx - 1, floor0[min(2, ENCH - 1)] + 1.5, Z0 + 3),
                  'right'),
                 ('Door: {A} jambs, chiseled head, lantern posts', (XM + 0.5, g + 1, Z0 - 1),
                  'right')])


def _stair(c, st, o, floors, p):
    """A landing stair from the ground floor to the enchanting room
    (parts.landing_stair) on the loop st['cycle'] (plot (x, z) cells) from
    index st['start'], every floor of `floors` (walking levels) a landing.
    A 2 x 5 loop is a switchback (one lap per storey); the wall lane round the
    octagon's flat faces and chamfers is a winding stair (one lap per two
    storeys: 3 treads per face, a flat landing across each chamfer).
    st['rail_skip']: ground-floor cells kept free of guard rails (the door's way
    in); on the upper floors they get their rail as usual.
    Returns {path, floors, interior, solid, kind} in the plot frame."""
    interior = sorted(o.inner)
    solid = {tuple(q) for q in st.get('rail_skip', ())}
    path = P.landing_stair(c, st['cycle'], st['start'], floors, interior, solid=solid,
                           storey=p.storey)
    for k in range(1, len(floors)):                    # rail_skip is for the ground floor only
        for x, z in P.stair_rail_cells(c, path, k, floors[k], sorted(solid), p.storey):
            if c.get(x, floors[k], z) is None:
                c.put(x, floors[k], z, 'timber_fence')
    return dict(path=path, floors=list(floors), interior=set(interior), solid=solid,
                kind=st['kind'])


ROOMS_DEFAULT = ('level1', 'level2', 'level3')   # entrance, potion room, scriptorium


def _rooms(c, r, walk, p, kinds=ROOMS_DEFAULT):
    """The lower rooms, one per storey: kinds[k] names the room spec (a key of
    r) furnished on storey k (measurements in the plot's frame)."""
    assert len(kinds) == len(walk), f'{len(walk)} lower storeys but rooms {kinds}'
    for g in walk:
        c.put(r['lantern'][0], g + p.clear - 1, r['lantern'][1], 'lantern', hanging=True)
    for kind, g in zip(kinds, walk):
        ROOM_BUILDERS[kind](c, r[kind], g)


def _entrance(c, l1, g0):
    """Level 1: entrance + worker's room."""
    (rx0, rx1), (rz0, rz1), rb = l1['rug_x'], l1['rug_z'], l1['rug_border']
    for x in range(rx0 - rb, rx1 + rb + 1):
        for z in range(rz0 - rb, rz1 + rb + 1):
            if not (rx0 <= x <= rx1 and rz0 <= z <= rz1):
                c.put_block(x, g0, z, 'blue_carpet')
    for x in range(rx0, rx1 + 1):
        for z in range(rz0, rz1 + 1):
            c.put_block(x, g0, z, 'red_carpet')
    head, foot, face = l1['bed_head'], l1['bed_foot'], l1['bed_facing']
    c.put_block(*_at(head, g0), 'bed', facing=face, part='head')
    c.put_block(*_at(foot, g0), 'bed', facing=face)
    bb = l1['bed_barrel']
    c.put_block(*_at(bb, g0), 'barrel')
    c.put_block(bb[0], g0 + 1, bb[1], 'candle')
    c.put_block(*_at(l1['bed_chest'], g0), 'chest', facing='+x')
    c.put_block(*_at(l1['craft'], g0), 'crafting_table')
    d = l1['desk']
    c.put(*_at(d, g0), 'timber_slab_dark', half='top')
    c.put_block(d[0], g0 + 1, d[1], 'candle')
    c.put(*_at(l1['chair'], g0), 'bench', facing=l1.get('chair_facing', '-x'))
    for b in l1['barrels']:
        c.put_block(*_at(b, g0), 'barrel')


def _potion(c, l2, g1):
    """Level 2: potion room."""
    for b in l2['counter']:
        c.put(*_at(b, g1), 'timber_slab_dark', half='top')
    for b in l2['brew']:
        c.put_block(b[0], g1 + 1, b[1], 'brewing_stand')
    c.put_block(*_at(l2['cauldron'], g1), 'cauldron', level=3, fill='water')
    for b in l2['wart']:
        c.put_block(*_at(b, g1), 'soul_sand')
        c.put_block(b[0], g1 + 1, b[1], 'nether_wart')
    for b in l2['potion_chests']:
        c.put_block(*_at(b, g1), 'chest', facing='+x')
        c.put_block(b[0], g1 + 1, b[1], 'potion_bottles')
    for b in l2['barrels']:
        c.put_block(*_at(b, g1), 'barrel')


def _scriptorium(c, l3, g2):
    """Level 3: scriptorium."""
    for b in l3['shelves']:
        c.put_block(*_at(b, g2), 'bookshelf')
        c.put_block(b[0], g2 + 1, b[1], 'bookshelf')
    c.put_block(*_at(l3['lectern'], g2), 'lectern', facing='+x')
    c.put_block(*_at(l3['carto'], g2), 'cartography_table')
    d = l3['desk']
    c.put(*_at(d, g2), 'timber_slab_dark', half='top')
    c.put_block(d[0], g2 + 1, d[1], 'candle')
    c.put(*_at(l3['chair'], g2), 'bench', facing='-x')
    for b in l3['chests']:
        c.put_block(*_at(b, g2), 'chest', facing='+x')


def _workroom(c, w, g):
    """Potion room and scriptorium merged on one storey (the short variant):
    a brewing counter, cauldron and nether wart with a lectern, desk and
    bookshelves."""
    for b in w['counter']:
        c.put(*_at(b, g), 'timber_slab_dark', half='top')
    for b in w['brew']:
        c.put_block(b[0], g + 1, b[1], 'brewing_stand')
    c.put_block(*_at(w['cauldron'], g), 'cauldron', level=3, fill='water')
    for b in w['wart']:
        c.put_block(*_at(b, g), 'soul_sand')
        c.put_block(b[0], g + 1, b[1], 'nether_wart')
    for b in w['shelves']:
        c.put_block(*_at(b, g), 'bookshelf')
        c.put_block(b[0], g + 1, b[1], 'bookshelf')
    c.put_block(*_at(w['lectern'], g), 'lectern', facing='+x')
    d = w['desk']
    c.put(*_at(d, g), 'timber_slab_dark', half='top')
    c.put_block(d[0], g + 1, d[1], 'candle')
    c.put(*_at(w['chair'], g), 'bench', facing=w.get('chair_facing', '-x'))
    for b in w['potion_chests']:
        c.put_block(*_at(b, g), 'chest', facing='+x')
        c.put_block(b[0], g + 1, b[1], 'potion_bottles')


ROOM_BUILDERS = {'level1': _entrance, 'level2': _potion, 'level3': _scriptorium,
                 'workroom': _workroom}
