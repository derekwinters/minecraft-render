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
columns, L-pillars in the corners), an inner spine of chests, and the one
copper column (the greymantle vault rule): a double copper chest at the foot
of the left run's back column, its golem in front, fed from behind by the
furnace bank's line along the vault ceiling and down the ring. Workshop (workshop_vault_kit.u_shell): walls
on the usable area, base band, accent quoins, a 2-wide door and windows, a
steep slate gable along x with tie beams, a furnace bank (4 furnaces, hopper
lines in the floor slab run to the copper column's line), the vestibule stair routed
under the back wall, and the stonemason fit-out: two stonecutters, a
crafting table and a 2-high stock barrel along the right wall, a work bench
and stock barrels by the door.

The slot and title bookkeeping of the old chain (which chest takes which
item) never drew a block and is left out: only the blocks are ported.
"""
from .. import parts as P

KIND = 'workshop'
NAME = 'vault_workshop'

LEFT_OF = P.VAULT_LEFT_OF          # viewer looking that way (kept for the forms that import it)
DIRN = P.VAULT_DIRN
_columns = P.vault_columns         # golem_house.u1_columns (shared: parts.vault_columns)


def footprint(m, p):
    x0, x1 = m['building_x']
    z0, z1 = m['building_z']
    return (x0, x1, z0, z1)


def _vault_shell(c, m, p, C):
    """Perimeter ring, cellar floor slab, ceiling slab (parts.storage_cellar_shell,
    golem_house.u_cellar_shell) and the floor under the workshop."""
    r0, r1 = m['vault_ring']
    P.storage_cellar_shell(c, (r0, r1, r0, r1), C)
    fx0, fx1, fz0, fz1 = m['vault_floor_box']
    c.fill(fx0, -1, fz0, fx1, -1, fz1, 'vault_floor')


def _strip(m, C, runs, pillars):
    """The sunken strip ("stair drop"): the floor cells beside the runs and pillars on the
    strip ring (strip_range), outside the vestibule, plus the corner diagonals and the step
    stairs (golem_house.u1_room)."""
    i0, i1 = m['strip_range']
    vw, vu0, vu1 = m['vest_wall']
    rows = {q for r in runs for q in r} | set(pillars)
    strip = set()
    for u, v in rows:
        for du_, dv_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (u + du_, v + dv_)
            if i0 <= q[0] <= i1 and i0 <= q[1] <= i1 and q not in rows and \
                    not (q[0] <= vu1 and q[1] >= vw - 1):
                strip.add(q)
    strip |= {(i0, i0), (i1, i0), (i1, i1)}                       # corner diagonals join the runs
    strip = {q for q in strip if q[0] in (i0, i1) or q[1] in (i0, i1)}
    return strip | {tuple(q) for q, _ in m['step_stairs']}


def vault_spec(m, C):
    """The stonemason vault as a parts.storage_cellar spec (golem_house.u1_room, 'one
    room' model): vestibule at the back left, the stair along the back ring, one bay per
    wall, the inner spine, the one copper column (its chest at the foot of the left
    run's back column, fed from behind by the bank's line)."""
    r0, r1 = m['vault_ring']
    vw, vu0, vu1 = m['vest_wall']
    sv, su0, su1 = m['vest_stair']
    du = m['vest_door_x']
    band_up = m['band_up']
    runs, pillars = [], [tuple(q) for q in m['corners']] + [tuple(q) for q in m['ends']]
    hold = m.get('vault_holding') or {}
    for bay, cells, face, wall, into in m['runs']:
        cells = [tuple(q) for q in cells]
        pillars += P.vault_columns(cells, m['spacer'])[1]
        runs.append(dict(bay=bay, cells=cells, face=face, wall=wall, into=tuple(into),
                         col_items=[tuple(c) for c in hold.get('runs', {}).get(str(bay), [])] or None))
    strip = _strip(m, C, [r['cells'] for r in runs], pillars) if m['chest_high'] == 3 else set()
    spines = []
    if m['inner_ring']:
        va, vm, vb = m['spine_z']
        spines.append(dict(along='x', span=tuple(m['spine_x']), mid=vm, high=m['inner_high'],
                           sides=[(va, '-z', '+z'), (vb, '+z', '-z')], items=hold.get('spine')))
    cc = m['copper_column']                                       # the vault's one copper chest
    column = dict(cells=cc['cells'], facing=cc['facing'], fed=cc.get('fed'), line=cc['line'],
                  golems=cc.get('golems', 1))
    return dict(
        ring=(r0, r1, r0, r1), chest_high=m['chest_high'], spacer=m['spacer'],
        band_up=band_up, cornice_up=m['cornice_up'],
        solid=[(u, vw) for u in range(vu0, vu1 + 1)],
        band_cells=[(u, vw) for u in range(vu0, vu1 + 1)],
        treads=[(u, C + i, sv, '+x') for i, u in enumerate(range(su0, su1 + 1))],
        door=(du, vw, '+z', 'left'),
        buttons=[((du, C + 2, vw - 1), '+z'),                     # room side, over the door
                 ((du, C + 1, sv), '-x')],                        # vestibule, on the ring wall
        runs=runs, pillars=pillars, strip=strip,
        step_stairs=[(tuple(q), f) for q, f in m['step_stairs']] if m['chest_high'] == 3 else [],
        spines=spines, coppers={}, column=column, lanterns=[tuple(q) for q in m['vault_lanterns']],
        frames='labelled' if hold else 'open')


def _vault_room(c, m, p, C):
    """The one-room vault behind one iron door (golem_house.u1_room, built by the shared
    parts.storage_cellar); also the ring taken down to the lowered slab (u1_cellar).
    Returns the hopper column tops by bay."""
    return P.storage_cellar(c, vault_spec(m, C), C)['tops']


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
                  'right'),
                 ('Corner quoins in {A}', (x1 + 1.0, 2.0, z0), 'left'),
                 ('Steep slate gable', ((x0 + x1) / 2 + .5, ridge - 1.0, z0), 'left'),
                 ('Furnace bank inside, feeding the vault', (x0, 1.5, m['bank_z'][0] + 1.0),
                  'right')])
