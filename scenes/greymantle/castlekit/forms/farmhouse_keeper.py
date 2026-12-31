"""Farmhouse form 'farmhouse_keeper': the keeper's house and farm store for one
16 x 16 plot (usable 12 x 12), a NEW DESIGN (not a port of an older builder).

Frame: the plot's own: x and z from the plot's -x / -z corner, y 0 = the
walking level. The body fills the usable area (12 x 12, walls 1 thick, so a
10 x 10 interior). Front = -z (the door, as every plot building). Everything
stays inside the usable area, so a standalone placement trims nothing.

USER decision (Dec 2026): storage goes in a basement, like the stonemason's vault;
stairs, not ladders; the main level is decorative and functional living space.

Inside cells ix 0..9 run left -> right (west -> east), iz 0..9 front -> back.

Basement (walks one storey down, at y -basement['depth']; parts.cellar in the vault
roles): ALL the storage.
  * two copper-golem sorting cells at the front (iz 0..5), closed by the partition
    row iz 6: a copper INPUT chest set in the partition (glass over it, an item
    frame over the glass on the hall side), an iron door with a stone button on
    each side, one copper golem, the plain target chests along the walls each with
    an item frame above it. West cell: crops and seeds. East cell: eggs, feathers,
    leather, wool and meat. A 2-thick wall keeps the cells apart.
  * the hall behind (iz 7..9): the seed and tool store (seed chests and barrels,
    a tool chest, tool racks of item frames), the compost bay (two composters fed
    by surplus barrels, both emptying into one bone meal chest) and the feed store
    (labelled barrels, hay).
Stairs (no ladders): a stacked pair in a 1-wide stair hall along the east wall
(inside column `stairs.ix`, partition walls on ix - 1): the cellar stair goes
down toward the front (vault stairs), the stair to the upper floor runs straight
over it in the same direction (stone-brick stairs), so the cellar stair starts
at the farm door and the upper stair starts at the back of the room.
Ground floor (living): the farm kitchen and hearth (fireplace in the chimney
breast, a rug and two chairs), the kitchen run on the front wall (sink, crafting
table, smoker, furnace, counter), a dining table with benches, a lectern and
bookshelves, a window seat, an entry with a boot bench and the farmer's kit.
Upper floor (sleeping): the keeper's room (bed, lectern, loom, bookshelves) and
the guest room with two more beds: three beds.
Loft: the closed roof space over the upper floor (no access, nothing stored).

Roof: low gable along x (one row per step, a 2-wide ridge as the depth is even),
chimney on the west gable over the hearth, with the style's chimney fire.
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


FRAME_WALL = {'-z': '+z', '+z': '-z', '+x': '-x', '-x': '+x'}     # chest facing -> wall its label hangs on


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

    def iron_door(ix, y, iz, facing):
        for half, dy in (('lower', 0), ('upper', 1)):
            pb(ix, y + dy, iz, 'iron_door', facing=facing, hinge='left', open=False, half=half)

    # ---- basement: the vault-style cellar under the whole house (parts.cellar)
    bm = m['basement']
    B = P.cellar(c, x0, x1, z0, z1, bm['depth'])
    # ---- shell: walls (top row open inside), the ground floor, the floor slabs, base course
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
    for i in m['windows']['ground_back']:
        win('back', i, g + p.win_up)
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
    pb(0, g, hz, 'campfire')                         # the hearth: the kitchen's fire

    # ---- stairs: the cellar stair, and the upper-floor stair straight over it
    stq = m['stairs']
    sx, s_lo, s_hi = stq['ix'], stq['iz'][0], stq['iz'][1]
    n = bm['depth']
    if s_hi - s_lo + 1 != n or p.floor_level(1) != n:
        raise ValueError(f'stairs iz {s_lo}..{s_hi} must be {n} long (cellar depth = storey)')
    # the cellar flight climbs toward the front (-z): its lowest tread at the back
    down = P.cellar_stair(c, X(sx), Z(s_hi), n, '-z', step='vault_stairs', fill='vault_wall')
    up = []
    for k in range(n):                               # upper flight: one storey higher, same cells
        x, y, z = down[k]
        yu = y + n
        c.put(x, yu, z, 'trim_stairs', facing='-z')
        up.append((x, yu, z))
        for yy in range(y + 4, yu):                  # solid under the upper treads, above the
            c.put(x, yy, z, 'wall')                  # cellar flight's headroom
        c.clear(x, yu + 1, z, x, yu + 3, z)
    for iz in range(s_lo, s_hi + 1):                 # stair-hall partition, ground and upper floor
        for y in range(g, g + p.clear):
            pr(sx - 1, y, iz, 'wall')
    for iz in range(s_lo, ID):
        for y in range(f1, f1 + p.clear):
            pr(sx - 1, y, iz, 'wall')
    # rail on the upper floor where the stair hall's floor stops over the open flight
    for iz in range(s_lo + 1, ID):
        if c.get(X(sx), f1 - 1, Z(iz)) is not None and c.get(X(sx), f1 - 1, Z(iz - 1)) is None \
                and c.get(X(sx), f1, Z(iz)) is None:
            pr(sx, f1, iz, 'timber_fence')

    # ---- ground floor: kitchen and hearth, dining table, entry
    gm = m['ground']
    ix, iz = gm['sink']
    pb(ix, g, iz, 'cauldron', level=3, fill='water')
    ix, iz = gm['crafting']
    pb(ix, g, iz, 'crafting_table')
    ix, iz = gm['smoker']
    pb(ix, g, iz, 'smoker', facing='+z', lit=True)
    ix, iz = gm['furnace']
    pb(ix, g, iz, 'furnace', facing='+z', lit=True)
    for ix, iz in gm['counter']:
        pr(ix, g, iz, 'timber_slab', half='top')
        pb(ix, g + 1, iz, 'candle', lit=True)
    for ix, iz in gm['rug']:
        pb(ix, g, iz, 'red_carpet')
    for ix, iz, f in gm['chairs']:
        pr(ix, g, iz, 'bench', facing=f)
    tb = gm['table']
    for ix, iz in tb['top']:
        pr(ix, g, iz, 'timber_slab', half='top')
    for ix, iz, f in tb['benches']:
        pr(ix, g, iz, 'bench', facing=f)
    for ix, iz in tb['candles']:
        pb(ix, g + 1, iz, 'candle', lit=True)
    ix, iz = tb['cake']
    pb(ix, g + 1, iz, 'cake')
    ix, iz, f = gm['lectern']
    pb(ix, g, iz, 'lectern', facing=f)
    for ix, iz in gm['bookshelves']:
        pb(ix, g, iz, 'bookshelf')
        pb(ix, g + 1, iz, 'bookshelf')
    for ix, iz, f in gm['seats']:                    # window seat and boot bench
        pr(ix, g, iz, 'bench', facing=f)
    for ix, iz, wall, item in gm['frames']:          # everyday tools on pegs by the door
        frame(ix, g + 2, iz, wall, item)
    ix, iz, f = gm['kit']
    pb(ix, g, iz, 'armor_stand', facing=f)
    for ix, iz in gm['lanterns']:
        lantern(ix, g, iz)

    # ---- basement: two golem cells at the front, closed by the partition row
    pi = bm['partition_iz']
    side = '+z'                                      # the hall is behind the partition
    for ix in range(0, sx):                          # partition row: wall, copper chests, doors
        for y in range(B, B + p.clear):
            pr(ix, y, pi, 'vault_wall_base' if y == B else 'vault_wall')
    for ix in bm['cell_wall']:                       # the 2-thick wall between the cells
        for iz in range(0, pi):
            for y in range(B, B + p.clear):
                pr(ix, y, iz, 'vault_wall_base' if y == B else 'vault_wall')
    info_cells = []
    for cell in bm['cells']:
        cinfo = dict(id=cell['id'], title=cell['title'], chests=[], copper=cell['copper'],
                     door=cell['door'], golem=tuple(cell['golem']))
        ci = cell['copper']
        pb(ci, B, pi, 'copper_chest', facing=side)
        pb(ci, B + 1, pi, 'glass')
        frame(ci, B + 2, pi + 1, '-z', cell['input_item'])
        di = cell['door']
        c.remove(X(di), B, Z(pi))
        c.remove(X(di), B + 1, Z(pi))
        iron_door(di, B, pi, side)
        pb(cell['button_out'], B + 1, pi + 1, m['button'], facing='+z')
        pb(cell['button_in'], B + 1, pi - 1, m['button'], facing='-z')
        gx, gz = cell['golem']
        pb(gx, B, gz, 'copper_golem', facing='+z')
        lantern(gx, B, gz)
        for ix, iz, face, item in cell['chests']:
            pb(ix, B, iz, 'chest', facing=face)
            frame(ix, B + 1, iz, FRAME_WALL[face], item)
            cinfo['chests'].append((ix, iz, face, item))
        info_cells.append(cinfo)
    # ---- basement hall: seed and tool store, compost bay, feed store
    st = bm['store']
    store_items = []
    for ix, iz, face, item in st['chests'] + [st['tool_chest']]:
        pb(ix, B, iz, 'chest', facing=face)
        frame(ix, B + 1, iz, FRAME_WALL[face], item)
        store_items.append((ix, iz, item))
    for ix, iz, item in st['barrels']:
        pb(ix, B, iz, 'barrel')
        frame(ix, B + 1, iz, '-y', item)
        store_items.append((ix, iz, item))
    for ix, iz, wall, (lo_, hi_) in st['racks']:     # tool racks: frames on the wall
        frame(ix, B + 2, iz, wall, lo_)
        frame(ix, B + 3, iz, wall, hi_)
    cp = bm['compost']                               # barrel -> hopper -> composter -> hopper -> chest
    bx, bz = cp['bone_chest']
    for cx in cp['columns']:
        pb(cx, B + 3, bz, 'barrel')
        pb(cx, B + 2, bz, 'hopper', facing='down')
        pb(cx, B + 1, bz, 'composter', level=3, fill='compost')
        pb(cx, B, bz, 'hopper', facing='+x' if cx < bx else '-x')
    pb(bx, B, bz, 'chest', facing='-z')
    frame(bx, B + 1, bz, '+z', 'bone_meal')
    feed = bm['feed']
    for ix, iz, item in feed['barrels']:
        pb(ix, B, iz, 'barrel')
        frame(ix, B + 1, iz, '-y', item)
        store_items.append((ix, iz, item))
    for ix, iz, hh in feed['hay']:
        for k in range(hh):
            pr(ix, B + k, iz, 'hay')
    for ix, iz in bm['lanterns']:
        lantern(ix, B, iz)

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
    pb(u['lectern'][0], f1, u['lectern'][1], 'lectern', facing='+z')
    pb(u['loom'][0], f1, u['loom'][1], 'loom', facing='+z')
    for ix, iz in u['bookshelves']:
        pb(ix, f1, iz, 'bookshelf')
        pb(ix, f1 + 1, iz, 'bookshelf')
    for ix, iz, blk in u['rugs']:
        pb(ix, f1, iz, blk)
    for ix, iz in u['candles']:
        pb(ix, f1, iz, 'candle', lit=True)
    for ix, iz in u['lamps']:
        lantern(ix, f1, iz)
    # ---- loft: the closed roof space; only the east gable window
    for i in m['loft']['windows']:
        P.window(c, x1, loft + 1, Z(i), h=2, axis='z')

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
        ('Front door ({A} surrounds)', (dx + 0.5, g + 1.0, z0), 'right'),
        ('Low gable roof, 2-wide ridge', (x0 + 3.0, top + 3.0, z0 + 1.0), 'right'),
        ('Chimney on the west gable', (X(0) + 0.5, cap, Z(cz[0]) + 1.0), 'right'),
        ('Farm door (east wall)', (x1 + 1.0, g + 1.0, fz + 0.5), 'left'),
        ('Window sills ({B})', (X(m['windows']['ground_front'][0]) + 0.5, g + 0.5, z0), 'right')]
    return dict(
        footprint=footprint(m, p), g=g, top=top, ridge=ridge, loft=loft, f1=f1, box=(x0, x1, z0, z1),
        basement=B, down=down, up=up, stairs_ix=sx,
        door=(dx + 0.5, g + 1, z0), cells=info_cells, cap=cap, store=store_items,
        at=(x0 + W / 2, g + 3.5, z0), accents=accents)
