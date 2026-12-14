"""Workshop form 'vault_workshop': a 12 x 12 workshop over a 16 x 16 golem
vault on one plot (vision_modules.workshop12 with workshop_vault_kit's
'stone' variant and golem_house.u1_cellar, moved to roles block for block).

Frame: the plot's own: x, z 0..15 from its lane-side corner, y 0 = the
workshop's walking level (floor top), the vault's walking level one storey
down (y = -storey).

Vault (golem_house.u1_cellar, 'one room' model): a 1-thick perimeter ring
round the whole plot, floor and ceiling slabs, a stair vestibule at the back
left with an iron door and a button each side, one bay of double-chest
columns per wall (3 high over a sunken strip, a full-block spacer between
columns, L-pillars in the corners), an inner spine of chests, a copper chest
and a golem per bay, and a hopper column from each bay's copper chest up to a
deposit barrel in the workshop. Workshop (workshop_vault_kit.u_shell): walls
on the usable area, base band, accent quoins, a 2-wide door and windows, a
steep slate gable along x with tie beams, a furnace bank (4 furnaces, hopper
lines in the floor slab run to bay 1's column), the vestibule stair routed
under the back wall, and the stonemason fit-out: two stonecutters, a
crafting table and a 2-high stock barrel along the right wall, a work bench
and stock barrels by the door.

The slot and title bookkeeping of the old chain (which chest takes which
item) never drew a block and is left out: only the blocks are ported.
"""
from .. import parts as P

KIND = 'workshop'
NAME = 'vault_workshop'

LEFT_OF = {'+z': (-1, 0), '-z': (1, 0), '+x': (0, 1), '-x': (0, -1)}   # viewer looking that way
DIRN = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}


def footprint(m, p):
    x0, x1 = m['building_x']
    z0, z1 = m['building_z']
    return (x0, x1, z0, z1)


def _columns(cells, spacer):
    """Split a straight run of chest-row cells into double-chest columns (2
    cells each); with a spacer, 1 solid cell between neighbouring columns and
    the left-over cells become pillars (golem_house.u1_columns)."""
    n = len(cells)
    step = 3 if spacer else 2
    k = (n + 1) // 3 if spacer else n // 2
    used = 3 * k - 1 if spacer else 2 * k
    lead = (n - used) // 2
    cols, pillars = [], []
    for i in range(k):
        j = lead + i * step
        cols.append(list(cells[j:j + 2]))
        if spacer and i < k - 1:
            pillars.append(cells[j + 2])
    return cols, pillars + list(cells[:lead]) + list(cells[lead + used:])


def _vault_shell(c, m, p, C):
    """Perimeter ring, cellar floor slab, ceiling slab and the floor under the
    workshop (golem_house.u_cellar_shell)."""
    r0, r1 = m['vault_ring']
    i0, i1 = r0 + 1, r1 - 1
    for y in range(C - 2, -1):
        role = 'vault_wall_base' if y == C else 'vault_wall'
        for a in (r0, r1):
            c.fill(r0, y, a, r1, y, a, role)
            c.fill(a, y, r0, a, y, r1, role)
    c.fill(i0, C - 2, i0, i1, C - 2, i1, 'vault_slab')            # cellar floor slab
    c.fill(i0, C - 1, i0, i1, C - 1, i1, 'vault_floor')
    c.fill(i0, -2, i0, i1, -2, i1, 'vault_slab')                  # ceiling slab (lower row)
    fx0, fx1, fz0, fz1 = m['vault_floor_box']
    c.fill(fx0, -1, fz0, fx1, -1, fz1, 'vault_floor')


def _vault_room(c, m, p, C):
    """The one-room vault behind one iron door (golem_house.u1_room); also the
    ring taken down to the lowered slab (u1_cellar). Returns the hopper
    column tops by bay."""
    high, spacer = m['chest_high'], m['spacer']
    r0, r1 = m['vault_ring']
    i0, i1 = m['strip_range']
    band_up, corn_up = m['band_up'], m['cornice_up']
    low = C - 1 if high == 3 else C
    vw, vu0, vu1 = m['vest_wall']
    sv, su0, su1 = m['vest_stair']
    for y in range(C, -2):                                        # vestibule wall
        c.fill(vu0, y, vw, vu1, y, vw, 'vault_wall_base' if y == C else 'vault_wall')
    for y, role in ((C + band_up, 'vault_frame'), (C + corn_up, 'vault_trim')):
        for a in (r0, r1):
            c.fill(r0 + 1, y, a, r1 - 1, y, a, role)
            c.fill(a, y, r0 + 1, a, y, r1 - 1, role)
        c.fill(vu0, y, vw, vu1, y, vw, role)
    for i, u in enumerate(range(su0, su1 + 1)):                   # stair, solid under the treads
        y = C + i
        c.clear(u, y + 1, sv, u, -1, sv)
        c.put(u, y, sv, 'vault_stairs', facing='+x')
        for yy in range(C, y):
            c.put(u, yy, sv, 'vault_wall')
    du = m['vest_door_x']                                         # iron door and its buttons
    c.clear(du, C, vw, du, C + 1, vw)
    c.door(du, C, vw, 'iron_door', facing='+z', hinge='left')
    c.put(du, C + 2, vw - 1, 'vault_button', facing='+z')         # room side, over the door
    c.put(du, C + 1, sv, 'vault_button', facing='-x')             # vestibule, on the ring wall
    # wall runs -> columns and pillars
    runs, pillars = [], [tuple(q) for q in m['corners']] + [tuple(q) for q in m['ends']]
    for bay, cells, face, wall, into in m['runs']:
        cells = [tuple(q) for q in cells]
        cols, pil = _columns(cells, spacer)
        pillars += pil
        runs.append(dict(bay=bay, cols=cols, face=face, wall=wall, into=tuple(into), cells=cells))
    strip, steps = set(), {}
    if high == 3:                                                 # the sunken strip ("stair drop")
        rows = {q for r in runs for q in r['cells']} | set(pillars)
        for u, v in rows:
            for du_, dv_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (u + du_, v + dv_)
                if i0 <= q[0] <= i1 and i0 <= q[1] <= i1 and q not in rows and \
                        not (q[0] <= vu1 and q[1] >= vw - 1):
                    strip.add(q)
        strip |= {(i0, i0), (i1, i0), (i1, i1)}                   # corner diagonals join the runs
        strip = {q for q in strip if q[0] in (i0, i1) or q[1] in (i0, i1)}
        for q, f in m['step_stairs']:
            steps[tuple(q)] = f
            strip.add(tuple(q))
        for u, v in strip | rows:                                 # slab stepped down one row
            if c.get(u, C - 1, v) is not None:
                c.remove(u, C - 1, v)
            c.put(u, C - 2, v, 'vault_floor_line' if (u, v) in strip else 'vault_floor')
            c.put(u, C - 3, v, 'vault_slab')
        for q, f in steps.items():
            c.put(q[0], C - 1, q[1], 'vault_stairs', facing=f)
    for u, v in pillars:                                          # corner / end / spacer pillars
        for y in range(low, C + corn_up + 1):
            c.put(u, y, v, 'vault_trim')
    # chests: per bay, columns nearest the copper chest first; the two floor-level
    # rows take the first chests, then the bottom row (3 high)
    cu_of = {int(k): tuple(v) for k, v in m['copper_chest'].items()}
    rows_up = [C, C + 1]
    for r in runs:
        cu = cu_of[r['bay']]
        order = sorted(r['cols'], key=lambda cl: (abs((cl[0][0] + cl[1][0]) / 2 - cu[0]) +
                                                   abs((cl[0][1] + cl[1][1]) / 2 - cu[1])))
        lx, lz = LEFT_OF[r['wall']]
        seq = [(cl, y) for cl in order for y in rows_up]
        if high == 3:
            seq += [(cl, low) for cl in order]
        for cl, y in seq:
            for u, v in cl:
                c.put_block(u, y, v, 'chest', facing=r['face'])
            left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
            if y == C:                                            # band frame, left cell
                fa, fy, ff = left, C + band_up, r['wall']
            elif y == C + 1:                                      # band frame, right cell
                fa, fy, ff = right, C + band_up, r['wall']
            else:                                                 # bottom: on the strip's riser
                fa = (left[0] + r['into'][0], left[1] + r['into'][1])
                fy, ff = low, DIRN[r['into']]
            c.put_block(fa[0], fy, fa[1], 'item_frame', open=True, facing=ff)
    if m['inner_ring']:                                           # inner spine, chests both sides
        va, vm, vb = m['spine_z']
        u0, u1 = m['spine_x']
        for y in range(C, C + band_up + 1):
            c.fill(u0, y, vm, u1, y, vm, 'vault_frame' if y == C + band_up else 'vault_wall')
        for v, face, ff in ((va, '-z', '+z'), (vb, '+z', '-z')):
            cols, pil = _columns([(u, v) for u in range(u0, u1 + 1)], spacer)
            for u, vv in pil:
                for y in range(C, C + band_up + 1):
                    c.put(u, y, vv, 'vault_trim')
            lx, lz = LEFT_OF[ff]
            for cl in cols:
                left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
                for y, fa in ((C, left), (C + 1, right))[:m['inner_high']]:
                    for a, bb in cl:
                        c.put_block(a, y, bb, 'chest', facing=face)
                    c.put_block(fa[0], C + band_up, fa[1], 'item_frame', open=True, facing=ff)
    copper_face = {int(k): v for k, v in m['copper_facing'].items()}
    golem_at = {int(k): tuple(v) for k, v in m['golem'].items()}
    tops = {}
    for b in (1, 2, 3, 4):                                        # copper chest, column, golem
        cu, cv = cu_of[b]
        c.put_block(cu, C, cv, 'copper_chest', facing=copper_face[b])
        for y in range(-1, C, -1):                                # hopper column to the chest
            c.put_block(cu, y, cv, 'hopper', facing='-y')
        tops[b] = (cu, -1, cv)
        if b != 1:       # bay 1's barrel and frame stand in the workshop's wall corner: walled over
            c.put_block(cu, 0, cv, 'barrel')
            c.put_block(cu, 1, cv, 'item_frame', wall='-y')           # lies flat on the lid
        gx, gz = golem_at[b]
        c.put_block(gx, C, gz, 'copper_golem', facing='-x' if gx > 7 else '+x')
    for u, v in m['vault_lanterns']:
        c.put(u, C + corn_up, v, 'lantern', hanging=True)
    if high == 3:                                                 # ring down to the lowered slab
        for a in (r0, r1):
            c.fill(r0, C - 3, a, r1, C - 3, a, 'vault_wall')
            c.fill(a, C - 3, r0, a, C - 3, r1, 'vault_wall')
    return tops


def _door(c, x_pair, y, z, facing):
    """2-wide dark oak door in a wall at z, chiseled lintel, accent-A surround,
    torches either side (workshop_vault_kit.door_with_surround)."""
    for x in x_pair:
        c.remove(x, y, z)
        c.remove(x, y + 1, z)
    c.door(x_pair[0], y, z, 'door', facing=facing, hinge='left')
    c.door(x_pair[1], y, z, 'door', facing=facing, hinge='right')
    for x in x_pair:
        c.put(x, y + 2, z, 'feature')
    for x in (x_pair[0] - 1, x_pair[1] + 1):
        for yy in range(y, y + 3):
            c.put(x, yy, z, 'accent_a')
    for x in range(x_pair[0] - 1, x_pair[1] + 2):
        c.put(x, y + 3, z, 'accent_a')
    dz = -1 if facing == '-z' else 1
    for x in (x_pair[0] - 2, x_pair[1] + 2):
        c.put(x, y + 2, z + dz, 'torch', wall='+z' if facing == '-z' else '-z')


def _shell(c, m, p, top):
    """The workshop over the vault (workshop_vault_kit.u_shell). Returns the
    roof's ridge y (just above it)."""
    r0, r1 = m['vault_ring']
    x0, x1 = m['building_x']
    z0, z1 = m['building_z']
    for x in range(r0, r1 + 1):                                   # the ground slab's top row
        for z in range(r0, r1 + 1):
            if not (x0 <= x <= x1 and z0 <= z <= z1):
                c.put(x, -1, z, 'base' if z < z0 else 'lane')     # apron in front, gravel round
            elif x in (x0, x1) or z in (z0, z1):
                c.put(x, -1, z, 'wall')
            elif c.is_role(x, -1, z, 'vault_floor'):
                c.put(x, -1, z, 'timber_planks')
    c.fill(x0, 0, z0, x1, top, z0, 'wall')                        # the four walls
    c.fill(x0, 0, z1, x1, top, z1, 'wall')
    c.fill(x0, 0, z0, x0, top, z1, 'wall')
    c.fill(x1, 0, z0, x1, top, z1, 'wall')
    P.band(c, x0, x1, z0, z1, 0, 'base', only='wall')
    ridge = P.steep_gable(c, x0, x1, z0, z1, top + 1, 'x', 'wall', eaves=m['roof_eaves'])
    for x in m['tie_x']:
        for z in range(z0 + 1, z1):
            c.put(x, top + 1, z, 'beam', axis='z')
    for x in (x0, x1):                                            # accent A: corner quoins
        for z in (z0, z1):
            for y in range(1, top + 1):
                c.put(x, y, z, 'accent_a')
    _door(c, tuple(m['door_x']), 0, z0, '-z')
    wins = [(x, z0, 'x') for x in m['window_x']] + \
           [(x, z1, 'x') for x in list(m['window_x']) + list(m['door_x'])] + \
           [(x1, z, 'z') for z in m['window_side_z']] + \
           [(x0, z, 'z') for z in m['window_left_z']]
    for x, z, ax in wins:
        for yy in (p.win_up, p.win_up + 1):
            c.put(x, yy, z, 'glass', axis=ax)
        c.put(x, p.win_up + p.win_h, z, 'accent_b')               # lintel
    return ridge


def _bank(c, m, p, top_of_bay1):
    """Furnace bank along the left wall, its output line in the floor slab to
    bay 1's hopper column, bay 1's deposit barrel (u_chain + workshop12)."""
    bx, fx = m['bank_x'], m['fuel_x']
    z_lo, z_hi = m['bank_z']
    hx, hz = m['handover']
    assert top_of_bay1 == (hx - 1, -1, hz), (top_of_bay1, (hx, hz))
    for z in range(z_lo, z_hi + 1):
        c.put_block(bx, 0, z, 'furnace', facing='+x', lit=True)   # input: barrel > hopper > furnace
        c.put_block(bx, 1, z, 'hopper', facing='-y')
        c.put_block(bx, 2, z, 'barrel')
        c.put_block(bx, -1, z, 'hopper', facing='+z')             # output line, runs +z
        c.put_block(fx, 0, z, 'hopper', facing='+x')              # fuel into the back
        c.put_block(fx, 1, z, 'barrel')
    c.put_block(hx, -1, hz, 'hopper', facing='-x')
    for x in m['tie_x']:                                          # lanterns under the tie beams
        for z in m['lantern_z']:
            c.put(x, 3, z, 'lantern', hanging=True)
    c.put_block(bx, -1, z_hi + 1, 'hopper', facing='+z')          # the line runs on to the column
    c.put_block(bx, -1, top_of_bay1[2], 'hopper', facing='-x')
    dx, dz = m['deposit_1']                                       # bay 1's deposit barrel in the room
    c.put_block(dx, -1, dz, 'hopper', facing='+z')
    c.put_block(dx, 0, dz, 'barrel')
    c.put_block(dx, 1, dz, 'item_frame', wall='-y')


def _stair(c, m, p, C):
    """Re-route the vault's vestibule stair under the back wall into the room
    (vision_modules._w12_stair): the border stays whole."""
    t, (v, s0, _) = m['stair_turn'], m['vest_stair']
    vw = m['vest_wall'][0]
    for x in range(s0, t + 1):                                     # close the old opening
        c.put(x, -1, v, 'wall')
    for x in (s0, s0 + 1):
        for y in range(-3 + (x - s0), -1):
            c.put(x, y, v, 'wall')
    for x in range(5, t + 1):                                     # corridor at -3 (floor -4)
        c.fill(x, -6, v, x, -4, v, 'vault_wall_base')
        c.clear(x, -3, v, x, -2, v)
    c.remove(4, -3, v)
    c.remove(4, -2, v)
    for x in range(s0, t):                                        # seal the vestibule from the room
        for y in (-4, -3):
            if c.get(x, y, vw) is None:
                c.put(x, y, vw, 'vault_wall_base')
    c.put(t, -3, vw, 'trim_stairs', facing='-z')
    c.clear(t, -2, vw, t, -1, vw)
    c.put(t, -2, vw - 1, 'trim_stairs', facing='-z')
    c.clear(t, -1, vw - 1, t, 0, vw - 1)
    for x in (t - 1, t + 1):                                      # rail either side of the opening
        c.put(x, 0, vw - 1, 'timber_fence')


def _stonemason(c, m, p):
    """Stonemason fit-out for the 12 x 12 room (vision_modules._stonemason12):
    stonecutter, crafting table, stonecutter and a 2-high stock barrel along
    the right wall, a work bench and stock barrels by the door."""
    rx, zs = m['mason_x'], m['mason_z']
    bench = [tuple(q) for q in m['mason_bench']]
    stock = [tuple(q) for q in m['mason_stock']]
    cells = [(rx, 0, z) for z in zs] + [(rx, 1, zs[3])] + [(x, 0, z) for x, z in bench + stock]
    taken = [q for q in cells if c.get(*q) is not None]
    if taken:
        raise ValueError(f'stonemason fit-out over existing blocks {taken}')
    c.put_block(rx, 0, zs[0], 'stonecutter', axis='z')
    c.put_block(rx, 0, zs[1], 'crafting_table')
    c.put_block(rx, 0, zs[2], 'stonecutter', axis='z')
    c.put_block(rx, 0, zs[3], 'barrel')
    c.put_block(rx, 1, zs[3], 'barrel')
    for x, z in bench:
        c.put(x, 0, z, 'trim_slab', half='top')
    for x, z in stock:
        c.put_block(x, 0, z, 'barrel')
    return dict(cutter=(rx + .5, .8, zs[0] + .5), craft=(rx + .5, 1, zs[1] + .5),
                bench=(bench[0][0] + 1, 1, bench[0][1] + .5),
                stock=(stock[0][0] + 1, 1, stock[0][1] + .5))


FITOUTS = {'stonemason': _stonemason}


def build(c, m, p):
    if m['fitout'] not in FITOUTS:
        raise ValueError(f'no fit-out {m["fitout"]!r} for the vault workshop; have {sorted(FITOUTS)}')
    C = -p.storey * m['storey_drop']
    top = p.clear - 1                                             # walls end at g + 3
    x0, x1 = m['building_x']
    z0, z1 = m['building_z']
    _vault_shell(c, m, p, C)
    tops = _vault_room(c, m, p, C)
    col_top = c.get(*tops[1])                                     # walls go over the old barrel,
    ridge = _shell(c, m, p, top)
    c.put_block(*tops[1], col_top.name, **col_top.props)          # the column top stays a hopper
    _bank(c, m, p, tops[1])
    _stair(c, m, p, C)
    room = FITOUTS[m['fitout']](c, m, p)
    fx = m['bank_x']
    return dict(
        footprint=(x0, x1, z0, z1), g=0, vault_y=C, ridge=ridge, box=(x0, x1, z0, z1),
        door=(sum(m['door_x']) / 2 + .5, 1, z0), room=room,
        at=((x0 + x1) / 2 + .5, 2.5, z0 - 1),
        accents=[('Door with {A} surround, chiseled lintel', (m['door_x'][0] + .5, 2.5, z0),
                  'left'),
                 ('Corner quoins in {A}', (x1 + 1.0, 2.0, z0), 'right'),
                 ('Steep slate gable', ((x0 + x1) / 2 + .5, ridge - 1.0, z0), 'right'),
                 ('Furnace bank inside, feeding the vault', (x0, 1.5, m['bank_z'][0] + 1.0),
                  'left')])
