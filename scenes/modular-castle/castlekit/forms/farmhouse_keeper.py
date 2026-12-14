"""Farmhouse form 'farmhouse_keeper': the keeper's house and farm store for one
16 x 16 plot (usable 12 x 12), a NEW DESIGN (not a port of an older builder).

Frame: the plot's own: x and z from the plot's -x / -z corner, y 0 = the
walking level. The body fills the usable area (12 x 12, walls 1 thick, so a
10 x 10 interior). Front = -z (the door, as every plot building). Everything
stays inside the usable area, so a standalone placement trims nothing.

Ground floor (inside cells ix 0..9 left -> right, iz 0..9 front -> back):
  * hall (iz 0..3): the farm kitchen corner on the west and front wall (cauldron
    sink, crafting table, smoker, furnace, barrel, a counter and the fireplace in
    the chimney breast) and, on the east, the compost bay: two composters with a
    barrel of surplus on a hopper above each, a hopper under each feeding the one
    bone meal chest between them. Front door at `door_ix`, a farm door in the east
    wall, the ladder to the upper floor and the loft.
  * the seed and tool store fills the hall's back row and east wall: seed chests
    and barrels with item-frame labels, a tool chest, and tool racks (item frames
    stacked on the wall, no blocks to bump into).
  * the partition row iz 4 closes the two sorting cells behind it. Each cell is a
    copper golem cell (golem_house.md rules): a copper INPUT chest set in the
    partition (glass over it, an item frame over the glass on the hall side), an
    iron door with a stone button on each side, one copper golem inside, and the
    plain target chests on the floor along the back and one side wall, each with an
    item frame above it showing what it holds. West cell: crops and seeds. East
    cell: eggs, feathers, leather, wool and meat. A 2-thick wall keeps the cells
    apart.
Upper floor (sleeping and living): the keeper's room (bed, chest, lectern, loom,
bookshelves) in the west half and the guest room with two more beds and a chest
in the east half, a door between them: three beds. Loft: the feed store, hay and
barrels of bone meal and feed with frame labels, under the roof.

Roof: low gable along x (one row per step, a 2-wide ridge as the depth is even),
chimney on the west gable over the kitchen corner, with the style's chimney fire.
"""
from .. import parts as P

KIND = 'farmhouse'
NAME = 'farmhouse_keeper'


def _bed(c, x, y, z, block, facing='+z'):
    """2-long bed of the literal block id `block`: foot at (x, y, z), head one block
    toward `facing` (the pillow end)."""
    dx, dz = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[facing]
    c.put_block(x, y, z, block, facing=facing, part='foot')
    c.put_block(x + dx, y, z + dz, block, facing=facing, part='head')


def _box(m):
    x0, z0 = m['offset']
    return x0, x0 + m['width'] - 1, z0, z0 + m['depth'] - 1


def footprint(m, p):
    return _box(m)


def build(c, m, p):
    W, D = m['width'], m['depth']
    x0, x1, z0, z1 = _box(m)
    ux0, ux1 = m['usable']
    if x0 < ux0 or x1 > ux1 or z0 < ux0 or z1 > ux1:
        raise ValueError(f'farmhouse {x0}..{x1} x {z0}..{z1} does not fit the usable '
                         f'area {ux0}..{ux1}')
    g = 0
    S = p.storey
    H = S * m['storeys']
    top = g + H - 1                                  # wall top row
    IW, ID = W - 2, D - 2
    f1 = g + p.floor_level(1)                        # upper floor walking level
    loft = g + p.floor_level(m['storeys'])           # loft floor walking level

    def X(ix):
        return x0 + 1 + ix

    def Z(iz):
        return z0 + 1 + iz

    def pb(ix, y, iz, block, **kw):
        c.put_block(X(ix), y, Z(iz), block, **kw)

    def pr(ix, y, iz, role, **kw):
        c.put(X(ix), y, Z(iz), role, **kw)

    def frame(ix, y, iz, wall, item):
        pb(ix, y, iz, 'item_frame', wall=wall, item=item)

    def lantern(ix, y, iz):
        pr(ix, y + p.clear - 1, iz, 'lantern', hanging=True)

    def iron_door(ix, iz, facing):
        for half, dy in (('lower', 0), ('upper', 1)):
            pb(ix, g + dy, iz, 'iron_door', facing=facing, hinge='left', open=False, half=half)

    # ---- shell: walls (top row open inside), paving, the floor slabs, base course
    c.hollow(x0, g, z0, x1, top, z1, 'wall')
    c.clear(x0 + 1, g, z0 + 1, x1 - 1, top, z1 - 1)
    c.fill(x0 + 1, g - 1, z0 + 1, x1 - 1, g - 1, z1 - 1, 'paving')
    slabs = []
    for k in range(1, m['storeys'] + 1):
        rows = p.slab_rows(k)
        slabs.append(rows)
        for y in rows:
            c.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1,
                   'timber_planks' if y == rows[-1] else 'floor')
    P.band(c, x0, x1, z0, z1, g, 'base')
    for rows in slabs[:-1]:                          # a flush band at each floor line
        P.band(c, x0, x1, z0, z1, rows[-1], 'band')
    # ---- windows (panes) and their sill rows
    sills = []

    def win(face, ix, y):
        x, z = {'front': (X(ix), z0), 'back': (X(ix), z1), 'left': (x0, Z(ix)),
                'right': (x1, Z(ix))}[face]
        P.window(c, x, y, z, h=p.win_h, axis='z' if face in ('left', 'right') else 'x')
        sills.append((x, y - p.win_up, z))

    for i in m['windows']['ground_front']:
        win('front', i, g + p.win_up)
    for face in ('front', 'back', 'left', 'right'):
        for i in m['windows'][face]:
            win(face, i, f1 + p.win_up)
    # ---- doors: front (-z) and the farm door in the east wall
    dx = X(m['door_ix'])
    c.door(dx, g, z0, 'door', facing='-z')
    c.put(dx, g + 2, z0, 'feature')
    fz = Z(m['farm_door_iz'])
    c.door(x1, g, fz, 'door', facing='+x')
    c.put(x1, g + 2, fz, 'feature')
    # ---- roof: low gable along x, the 2-wide ridge on the middle two rows
    if D % 2:
        raise ValueError('farmhouse_keeper needs an even depth (2-wide ridge)')
    mid = (z0 + z1) // 2
    rows = []
    for z in range(z0, z1 + 1):
        d = min(z - z0, z1 - z)
        y = top + 1 + d
        rows.append((z, y))
        for x in range(x0, x1 + 1):
            if z in (mid, mid + 1):
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing='+z' if z <= mid else '-z')
    for x in (x0, x1):                               # gable ends in wall, up to the roof
        for z, y in rows:
            for yy in range(top + 1, y):
                c.put(x, yy, z, 'wall')
    ridge = max(y for _, y in rows) + 1              # just above the ridge row

    # ---- chimney breast on the west gable: the fire nook and the stack
    hz = m['hearth_iz']
    cz = m['chimney_iz']
    for iz in cz:
        for y in range(g - 1, ridge + 2):
            pr(0, y, iz, 'wall')
            c.put(x0, y, Z(iz), 'wall')
        c.put(x0, ridge + 2, Z(iz), 'trim_slab')
        pr(0, ridge + 2, iz, 'trim_slab')
    for y in (g, g + 1):
        c.remove(X(0), y, Z(hz))
    pb(0, g, hz, 'campfire')                         # the kitchen's cooking fire

    # ---- hall: the farm kitchen corner
    h = m['hall']
    pb(h['sink'][0], g, h['sink'][1], 'cauldron', level=3, fill='water')
    pb(h['crafting'][0], g, h['crafting'][1], 'crafting_table')
    pb(h['smoker'][0], g, h['smoker'][1], 'smoker', facing='+z', lit=True)
    pb(h['furnace'][0], g, h['furnace'][1], 'furnace', facing='+z', lit=True)
    pb(h['barrel'][0], g, h['barrel'][1], 'barrel')
    for ix, iz in h['counter']:
        pr(ix, g, iz, 'timber_slab', half='top')
    for ix, iz in h['lanterns']:
        lantern(ix, g, iz)
    # ---- seed and tool store: chests and barrels with frame labels, tool racks of frames
    st = m['store']
    store_items = []
    for ix, iz, face, item in st['chests']:
        pb(ix, g, iz, 'chest', facing=face)
        frame(ix, g + 1, iz, {'-z': '+z', '+x': '-x', '-x': '+x'}[face], item)
        store_items.append((ix, iz, item))
    ix, iz, face, item = st['tool_chest']
    pb(ix, g, iz, 'chest', facing=face)
    frame(ix, g + 1, iz, {'-z': '+z', '+x': '-x', '-x': '+x'}[face], item)
    store_items.append((ix, iz, item))
    for ix, iz, item in st['barrels']:
        pb(ix, g, iz, 'barrel')
        frame(ix, g + 1, iz, '-y', item)
        store_items.append((ix, iz, item))
    for ix, iz, wall, (lo_, hi_) in st['racks']:     # tool racks: frames on the wall
        frame(ix, g + 2, iz, wall, lo_)
        frame(ix, g + 3, iz, wall, hi_)
    # compost bay: surplus barrel -> hopper -> composter -> hopper -> bone meal chest
    cp = m['compost']
    bx = cp['bone_chest']
    for cx in cp['columns']:
        pb(cx, g + 3, 0, 'barrel')
        pb(cx, g + 2, 0, 'hopper', facing='down')
        pb(cx, g + 1, 0, 'composter', level=3, fill='compost')
        pb(cx, g, 0, 'hopper', facing='+x' if cx < bx else '-x')
    pb(bx, g, 0, 'chest', facing='+z')
    frame(bx, g + 1, 0, '-z', 'bone_meal')

    # ---- ladder shaft: ground -> upper floor -> loft, holes through every slab
    lx, lz = m['ladder']
    for rows_ in slabs:
        for y in rows_:
            c.remove(X(lx), y, Z(lz))
    for y in range(g, loft + p.clear - 1):
        pr(lx, y, lz, 'ladder', wall='+x')

    # ---- partition row: two golem cells behind it
    pi = m['partition_iz']
    info_cells = []
    for cell in m['cells']:
        a, b = cell['ix']
        cinfo = dict(id=cell['id'], title=cell['title'], chests=[], copper=cell['copper'],
                     door=cell['door'], golem=tuple(cell['golem']))
        for ix in range(a, b + 1):                   # the partition row: wall, copper chest, door
            for y in range(g, g + p.clear):
                pr(ix, y, pi, 'wall')
        ci = cell['copper']
        pb(ci, g, pi, 'copper_chest', facing='-z')
        pb(ci, g + 1, pi, 'glass')
        frame(ci, g + 2, pi - 1, '+z', cell['input_item'])
        di = cell['door']
        c.remove(X(di), g, Z(pi))
        c.remove(X(di), g + 1, Z(pi))
        iron_door(di, pi, '-z')
        pb(cell['button_out'], g + 1, pi - 1, m['button'], facing='+z')
        pb(cell['button_in'], g + 1, pi + 1, m['button'], facing='-z')
        gx, gz = cell['golem']
        pb(gx, g, gz, 'copper_golem', facing='-z')
        lantern(gx, g, gz)
        for ix, iz, face, item in cell['chests']:
            pb(ix, g, iz, 'chest', facing=face)
            # the frame hangs on the wall behind the chest, one row up
            fw = {'-z': '+z', '+x': '-x', '-x': '+x'}[face]
            frame(ix, g + 1, iz, fw, item)
            cinfo['chests'].append((ix, iz, face, item))
        info_cells.append(cinfo)
    # the 2-thick wall between the cells
    for ix in m['cell_wall']:
        for iz in range(pi, ID):
            for y in range(g, g + p.clear):
                pr(ix, y, iz, 'wall')

    # ---- upper floor: keeper's room (west), guest room with two beds (east)
    u = m['upper']
    for iz in range(0, ID):                          # partition between them, door in it
        for y in range(f1, f1 + p.clear):
            pr(u['wall_ix'], y, iz, 'wall')
    c.remove(X(u['wall_ix']), f1, Z(u['door_iz']))
    c.remove(X(u['wall_ix']), f1 + 1, Z(u['door_iz']))
    c.door(X(u['wall_ix']), f1, Z(u['door_iz']), 'door', facing='-x')
    for bx_, bz_, blk in u['beds']:
        _bed(c, X(bx_), f1, Z(bz_), blk, '+z')
    pb(u['chest'][0], f1, u['chest'][1], 'chest', facing='-z')
    pb(u['guest_chest'][0], f1, u['guest_chest'][1], 'chest', facing='-z')
    pb(u['lectern'][0], f1, u['lectern'][1], 'lectern', facing='+z')
    pb(u['loom'][0], f1, u['loom'][1], 'loom', facing='+z')
    for ix, iz in u['bookshelves']:
        pb(ix, f1, iz, 'bookshelf')
        pb(ix, f1 + 1, iz, 'bookshelf')
    for ix, iz in u['lamps']:
        lantern(ix, f1, iz)
    # ---- loft: hay and barrels under the roof
    lo = m['loft']
    for ix0_, ix1_, iz0_, iz1_, hh in lo['hay']:
        for ix in range(ix0_, ix1_ + 1):
            for iz in range(iz0_, iz1_ + 1):
                for k in range(hh):
                    if c.get(X(ix), loft + k, Z(iz)) is None:
                        pr(ix, loft + k, iz, 'hay')
    for ix, iz, item in lo['barrels']:               # the feed store: barrels with lid frames
        pb(ix, loft, iz, 'barrel')
        frame(ix, loft + 1, iz, '-y', item)
    for i in lo['windows']:                          # gable window east
        P.window(c, x1, loft + 1, Z(i), h=2, axis='z')
    lx_, lz_ = lo['lamp']
    pr(lx_, dict(rows)[Z(lz_)] - 1, lz_, 'lantern', hanging=True)

    # ---- accents: door surrounds (A), window sills (B), chimney cap (A)
    for x in (dx - 1, dx + 1):
        for y in (g, g + 1, g + 2):
            c.put(x, y, z0, 'accent_a')
    for z in (fz - 1, fz + 1):
        for y in (g, g + 1, g + 2):
            c.put(x1, y, z, 'accent_a')
    for x, y, z in sills:
        c.put(x, y, z, 'accent_b')
    cap = ridge + 2
    for iz in cz:
        for x in (x0, X(0)):
            c.put(x, cap, Z(iz), 'accent_a_slab')
            c.put(x, cap - 1, Z(iz), 'accent_a')
    P.chimney_fire(c, X(0), Z(cz[0]), cap, P.chimney_opts(p, m))
    accents = [
        ('Front door ({A} surrounds)', (dx + 0.5, g + 1.0, z0), 'left'),
        ('Low gable roof, 2-wide ridge', (x0 + 3.0, top + 3.0, z0 + 1.0), 'left'),
        ('Chimney on the west gable', (X(0) + 0.5, cap, Z(cz[0]) + 1.0), 'left'),
        ('Farm door (east wall)', (x1 + 1.0, g + 1.0, fz + 0.5), 'right'),
        ('Window sills ({B})', (X(m['windows']['ground_front'][0]) + 0.5, g + 0.5, z0), 'left')]
    return dict(
        footprint=footprint(m, p), g=g, top=top, ridge=ridge, loft=loft, f1=f1, box=(x0, x1, z0, z1),
        door=(dx + 0.5, g + 1, z0), cells=info_cells, cap=cap, store=store_items,
        at=(x0 + W / 2, g + 3.5, z0), accents=accents)
