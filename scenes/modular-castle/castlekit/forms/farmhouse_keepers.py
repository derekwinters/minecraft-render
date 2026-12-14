"""Farmhouse form 'keepers_house': the keeper's house at the gate end of the
1 x 3 animal farm (plots (0, 1) + (0, 2) + (0, 3), one 16 x 48 module).

Frame: the module's own: x 0..15, z 0..47 from its -x / -z corner, y 0 = the
walking level; the 2-block lane border is left free. The house stands at
`offset`, its door and a front window row on the -z wall (toward the gate court
and the armory), a back door on the +z wall into the keeper's yard.

Shell (the kit's standard): stone-brick walls on a cobble base course, a
smooth-stone floor, one 2-thick floor at the loft (planks on top), windows at
floor + 1..2, a dark oak door front and back, a steep slate gable roof along x.
Inside: the keeper's room at the -x end (partition, door, bed, chest,
lantern), a feed store (barrels, hay, composter) on the left of the aisle
(inside column `door_ix`), a kitchen corner on the right (furnace, smoker,
barrel, sink, serving table) with a campfire in the chimney breast on the +x
gable, and a ladder up to a hay loft.

The yard behind it is fenced, with a crop bed (4 crops x 8 farmland in rows
along z, one water channel, every farmland block within 4 of water), a water
trough, composters, a feed-hay stack and a path from the back door to a fence
gate on the pens side. Everything past the yard (the rest of the 12 x 44
usable area) is left open for pens and fields.
"""
from .. import parts as P

KIND = 'farmhouse'
NAME = 'keepers_house'


def _box(m):
    x0, z0 = m['offset']
    return x0, x0 + m['width'] - 1, z0, z0 + m['depth'] - 1


def _yard(m):
    x0, x1, z0, z1 = _box(m)
    y = m['yard']
    return y['x'][0], y['x'][1], z1 + 1, y['z_end']


def footprint(m, p):
    x0, x1, z0, z1 = _box(m)
    return (x0, x1, z0, _yard(m)[3])


def build(c, m, p):
    W, D = m['width'], m['depth']
    x0, x1, z0, z1 = _box(m)
    g = 0
    H = p.storey * m['storeys']
    top = g + H - 1
    IW, ID = W - 2, D - 2
    yd = m['yard']

    def X(ix):
        return x0 + 1 + ix

    def Z(iz):
        return z0 + 1 + iz

    def pb(ix, y, iz, block, **kw):
        c.put_block(X(ix), y, Z(iz), block, **kw)

    def pr(ix, y, iz, role, **kw):
        c.put(X(ix), y, Z(iz), role, **kw)

    # ---- shell
    c.hollow(x0, g, z0, x1, top, z1, 'wall')
    c.clear(x0 + 1, g, z0 + 1, x1 - 1, top, z1 - 1)
    c.fill(x0 + 1, g - 1, z0 + 1, x1 - 1, g - 1, z1 - 1, 'paving')
    rows = p.slab_rows(1)
    for y in rows:
        c.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1,
               'timber_planks' if y == rows[-1] else 'floor')
    P.band(c, x0, x1, z0, z1, g, 'base')
    wins = [('front', i) for i in m['windows']['front']] + \
           [('left', i) for i in m['windows']['left']] + \
           [('back', i) for i in m['windows']['back']]
    sills = []
    for face, i in wins:
        x, z = {'front': (X(i), z0), 'back': (X(i), z1), 'left': (x0, Z(i)),
                'right': (x1, Z(i))}[face]
        P.window(c, x, g + p.win_up, z, h=p.win_h, axis='z' if face in ('left', 'right') else 'x')
        sills.append((x, z))
    dx = X(m['door_ix'])
    for z, f in ((z0, '-z'), (z1, '+z')):
        c.door(dx, g, z, 'door', facing=f)
        c.put(dx, g + 2, z, 'feature')
    ridge = P.steep_gable(c, x0, x1, z0, z1, top + 1, 'x', 'wall')
    # ---- chimney breast on the +x gable, one campfire hearth
    hz, cz = m['hearth_iz'], m['chimney_iz']
    for iz in cz:
        for y in range(g - 1, ridge + 2):
            pr(IW - 1, y, iz, 'wall')
            c.put(x1, y, Z(iz), 'wall')
        c.put(x1, ridge + 2, Z(iz), 'trim_slab')
        pr(IW - 1, ridge + 2, iz, 'trim_slab')
    for y in (g, g + 1):
        c.remove(X(IW - 1), y, Z(hz))
    pb(IW - 1, g, hz, 'campfire')
    # ---- keeper's room at the -x end
    kr = m['keeper']
    px = kr['partition_ix']
    P.worker_room(c, X(0), Z(0), g, [(px, iz) for iz in range(ID)], tuple(kr['door']), '+x',
                  tuple(kr['bed']), kr['bed_facing'], tuple(kr['chest']), kr['chest_facing'],
                  tuple(kr['light']), True, clear=p.clear)
    pb(1, g, 0, 'barrel')                                     # keeper's own barrel and table
    pr(2, g, 0, 'timber_slab', half='top')
    pb(2, g + 1, 0, 'candle', lit=True)
    # ---- feed store left of the aisle
    st = m['store']
    for ix, iz, h in st['hay']:
        for k in range(h):
            pr(ix, g + k, iz, 'hay')
    for ix, iz, h in st['barrels']:
        for k in range(h):
            pb(ix, g + k, iz, 'barrel')
    pb(st['composter'][0], g, st['composter'][1], 'composter', level=3, fill='compost')
    # ---- kitchen corner right of the aisle
    k = m['kitchen']
    bz = k['bank_iz']
    pb(k['furnace_ix'], g, bz, 'furnace', facing='-z', lit=True)
    pb(k['smoker_ix'], g, bz, 'smoker', facing='-z', lit=True)
    pb(k['barrel_ix'], g, bz, 'barrel')
    pb(k['sink'][0], g, k['sink'][1], 'cauldron', level=3, fill='water')
    for ix in k['table_ix']:
        pr(ix, g, k['table_iz'], 'timber_slab', half='top')
    pb(k['table_ix'][0], g + 1, k['table_iz'], 'candle', lit=True)
    # ---- lanterns
    for ix, iz in m['lanterns']:
        pr(ix, g + p.clear - 1, iz, 'lantern', hanging=True)
    # ---- loft: ladder, hay, barrels
    loft = g + p.floor_level(1)
    lx, lz = m['ladder']
    for y in range(g, loft):
        pr(lx, y, lz, 'ladder', wall='-x')
    for y in rows:
        c.remove(X(lx), y, Z(lz))
    pr(lx, loft - 1, lz, 'ladder', wall='-x')
    pr(lx, loft - 2, lz, 'ladder', wall='-x')
    lf = m['loft']
    for ix, iz, h in lf['hay']:
        for kk in range(h):
            pr(ix, loft + kk, iz, 'hay')
    for ix, iz in lf['barrels']:
        pb(ix, loft, iz, 'barrel')
    pb(lf['lantern'][0], loft, lf['lantern'][1], 'lantern')
    # ---- accents: door surrounds (A), window sills (B), chimney cap (A)
    for z in (z0, z1):
        for x in (dx - 1, dx + 1):
            for y in (g, g + 1, g + 2):
                c.put(x, y, z, 'accent_a')
        c.put(dx, g + 2, z, 'accent_a')
    for x, z in sills:
        c.put(x, g, z, 'accent_b')
    cap = ridge + 2
    for iz in cz:
        for x in (x1, X(IW - 1)):
            c.put(x, cap, Z(iz), 'accent_a_slab')
            c.put(x, cap - 1, Z(iz), 'accent_a')
    P.chimney_fire(c, x1, Z(cz[0]), cap, P.chimney_opts(p, m))
    # ---- the keeper's yard behind the house
    yx0, yx1, yz0, yz1 = _yard(m)
    fence = [(x, yz1) for x in range(yx0, yx1 + 1)] + \
            [(yx0, z) for z in range(yz0, yz1)] + [(yx1, z) for z in range(yz0, yz1)]
    gate = (dx, yz1)
    P.fence(c, fence, g, gates={gate: '+z'}, gate_role='fence_gate')
    for gx in (dx - 1, dx + 1):                               # lantern posts either side of the gate
        c.remove(gx, g, yz1)
        P.lantern_post(c, gx, g, yz1, h=2)
    for z in range(z1 + 1, yz1):                              # path: back door -> gate
        c.put(dx, g - 1, z, 'path')
    cb = yd['crops']
    for name, x in cb['rows'].items():
        for z in range(cb['z'][0], cb['z'][0] + cb['length']):
            c.put_block(x, g - 1, z, 'farmland')
            c.put_block(x, g, z, name)
    for z in range(cb['z'][0], cb['z'][0] + cb['length']):    # water channel, sunk, level with the farmland
        c.put_block(cb['water_x'], g - 1, z, 'water')
    for x, z in yd['trough']:
        c.put_block(x, g, z, 'cauldron', level=3, fill='water')
    for x, z in yd['composters']:
        c.put_block(x, g, z, 'composter', level=3, fill='compost')
    for x, z, h in yd['hay']:
        for kk in range(h):
            c.put(x, g + kk, z, 'hay')
    for x, z in yd['barrels']:
        c.put_block(x, g, z, 'barrel')
    return dict(
        footprint=footprint(m, p), g=g, top=top, ridge=ridge, loft=loft, box=(x0, x1, z0, z1),
        yard=(yx0, yx1, yz0, yz1), door=(dx + 0.5, g + 1, z0), back_door=(dx + 0.5, g + 1, z1),
        gate=gate, chimney=(x1 + 0.5, cap, Z(cz[0]) + 1.0), windows=sills, crops=cb,
        at=(x0 + W / 2, g + 3.5, z0),
        accents=[('Door surrounds, chimney cap ({A})', (dx - 1 + 0.5, g + 1.5, z0), 'left'),
                 ('Window sills ({B})', (X(m['windows']['front'][0]) + 0.5, g + 0.5, z0), 'left'),
                 ('Big chimney on the gable', (x1 + 0.5, cap, Z(cz[0]) + 1.0), 'right'),
                 ('Back door onto the yard', (dx + 0.5, g + 1.0, z1), 'right'),
                 ('Crop bed: 4 crops x 8, one water channel', (cb['water_x'] + 0.5, g, cb['z'][0] + 3), 'left'),
                 ('Fence and gate to the pens', (gate[0] + 0.5, g + 1, gate[1] + 0.5), 'right')])
