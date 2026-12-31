"""Lothras: the armory of the west shoulder crown, with its smithy, archery range and lounge.

USER: "An armory/smithy/blacksmith with storage for each type of weapon with item frames to display what they
are. In that building there could be an archery range, and a lounge/library with seats and chairs and
fireplaces."

An archery range wants a long straight lane, and the west crown's house ring is only about 5 blocks deep
between its walks, so the armory takes the crown's hall instead: the round hall under the crown's second tier
(29 across inside its terrace wall, 11 high), where the west stairwell comes up. Its gateway gets three warped
doors, and the hall becomes one great armory round the stair house, an entrance court kept clear between them:

- **Smithy** (-x): a forge (a lava cauldron behind an iron grate in a blackstone forge, a blast furnace either
  side, a hood, and a flue up through the floor above to a chimney on the tier), two anvils, a smithing table,
  a grindstone, a quench cauldron and barrels of metal, each labelled by an item frame.
- **Weapon hall** (+x): a rack wall with a section 2 wide for each kind of weapon - swords, axes, bows, arrows,
  crossbows, tridents, shields - each a double chest under item frames that show what it holds; armour on
  armour stands along the north wall under chestplate frames.
- **Archery range** (+z): four lanes 15 to 18 blocks from a red shooting line to target blocks set in a
  backstop of hay bales, railed off from the walk.
- **Lounge and library**, one tier up, in the closed hall under the keep (15 across): two fireplaces (a campfire
  in a hearth, its chimney breast and flue outside the wall up past the tier above), armchairs and a table at
  each, a round reading table, bookshelves and lecterns round the walls.

Light: the forge (lava cauldron, lit blast furnaces), lanterns on chains, glowstone behind iron bars set in the
terrace wall; in the lounge the fires, a chandelier and candles. The houses on the crown's ring stay, as the
armourers' and guards' dwellings. Every size is an ESTIMATE.
"""
from __future__ import annotations

import math

import citykit as K
import lothras_interiors as I

PAL = I.PAL
# ------------------------------------------------------------------ the hall (ESTIMATES)
WELL = 4.65              # the stair house (lothras.WELL_R + 1): the armory stands round it
RING_WALK = 6.7          # a walk at least 2 wide round the stair house, kept clear
COURT = (-3, 4, -5)      # the entrance court from the gateway to the stair house door: x -3 to 4, z up to -5
FORGE = (-10, 2, 6, 4)   # the forge: its front at x -10, z 2 to 6, the flue at z 4 (solid from there to the wall)
RACK_X, RACK_Z = 11, (-9, 8)   # the weapon rack wall: x 11, z -9 to 8 (it closes the strip behind it)
SECTIONS = ('sword', 'axe', 'bow', 'arrow', 'crossbow', 'trident', 'shield')   # USER: "storage for each type of
                                                                               # weapon with item frames"
SECTION_Z0 = -7          # the first section's first cell (each section 2 wide)
ARMOUR = ((5, 8), -12)   # armour stands: x 5 to 8 at z -12, facing the hall, rack behind at z -13
LANES = (9, 12)          # the archery lanes: z 9 to 12
SHOOT_X = -8             # the shooting line (red carpet) at x -8
RAIL_Z = 8               # a fence rail along z 8 between the walk and the lanes
METALS = ('iron_ingot', 'gold_ingot', 'diamond', 'netherite_ingot', 'emerald')
FORGE_BLOCK = PAL['wall']                 # polished blackstone bricks
LOUNGE_R = 8             # the lounge: the hall under the keep tier, inside its terrace wall (radius 8)
LOUNGE_FIRES = ((-1, 0), (0, 1))          # fireplaces on the -x and +z walls (the -z side has the flight up)
FIRE_SEATS = 4           # the armchairs stand 4 in from the hearth: a rug 3 deep between, walked round 2 wide
CHIMNEY_TOP = 3          # the lounge chimneys rise this far over the keep tier's floor


def _hall(cx, cz, r):
    return K.disc(cx, cz, r) - K.perimeter(K.disc(cx, cz, r))


def prepare(w, n):
    """Before the door pass: the lounge's fireplaces and its building record (its door is found with the others)."""
    cx, cz = n['cx'], n['cz']
    lfy = n['tiers'][1][0]                    # 255
    kfy = n['tiers'][2][0]                    # 266 (the keep tier above)
    for ux, uz in LOUNGE_FIRES:
        fireplace(w, cx, cz, lfy, kfy, ux, uz)
    n['buildings'].append(dict(kind='lounge', fy=lfy, box=None, round=(cx, cz, LOUNGE_R), h=kfy - lfy - 1,
                               prefer=('+x', '-z', '+z')))


def fireplace(w, cx, cz, fy, kfy, ux, uz):
    """A hearth in the lounge wall at (ux, uz) * LOUNGE_R: a campfire in a recess, a chimney breast outside the wall
    3 wide and 2 deep with a flue up past the keep tier's parapet, a blackstone surround and mantel inside."""
    tx, tz = -uz, ux                          # along the wall
    rx, rz = cx + ux * LOUNGE_R, cz + uz * LOUNGE_R
    for s in (-1, 0, 1):
        for d in (1, 2):
            x, z = rx + ux * d + tx * s, rz + uz * d + tz * s
            for y in range(fy, kfy + CHIMNEY_TOP):
                w.put(x, y, z, FORGE_BLOCK if (y - fy) % 6 else PAL['keystone'])
        x, z = rx + tx * s, rz + tz * s       # the surround in the wall
        for y in range(fy, fy + 3):
            w.put(x, y, z, FORGE_BLOCK)
    w.remove(rx, fy + 1, rz)
    w.put(rx, fy, rz, 'campfire', facing=I.name_of((tx, tz)))
    w.put(rx, fy + 2, rz, PAL['keystone'])
    fx, fz = rx + ux, rz + uz                 # the flue: from over the fire up the breast's middle
    for y in range(fy + 1, kfy + CHIMNEY_TOP):
        w.remove(fx, y, fz)
    w.put(fx, fy, fz, FORGE_BLOCK)
    for s in (-1, 0, 1):                      # mantel over the hearth, inside the room
        w.put(rx - ux + tx * s, fy + 2, rz - uz + tz * s, PAL['base_stairs'], half='top',
              facing=I.name_of((ux, uz)))


def build(w, n, idx):
    """Build and furnish the armory (in the hall under the crown's second tier) and the lounge. Yields
    (plan, building)."""
    yield from armory(w, n, idx)
    yield from lounge(w, n, idx)


def armory(w, n, idx):
    cx, cz, fy = n['cx'], n['cz'], n['fy']
    nfy, nr, _ = n['tiers'][1]
    top = nfy - 2                             # last air row under the tier's floor (y nfy - 1)
    hall = _hall(cx, cz, nr)
    wall = K.perimeter(K.disc(cx, cz, nr))

    def at(u, v):
        return (cx + u, cz + v)

    def d(c):
        return math.hypot(c[0] - cx, c[1] - cz)

    def put(u, v, block, y=fy, **props):
        w.put(cx + u, y, cz + v, block, **props)

    # the gateway: three warped doors under a lintel
    gate = sorted((x, z) for x, z in wall if abs(x - cx) <= 1 and z < cz and w.get(x, fy, z) is None)
    for x, z in gate:
        w.door(x, fy, z, PAL['door'], facing='-z', hinge='left' if x < cx else 'right')
        w.put(x, fy + 2, z, PAL['trim'])
    gx, gz = cx, max(z for _, z in gate)
    b = dict(kind='armory', fy=fy, box=None, round=(cx, cz, nr), h=top - fy + 1, door=(gx, fy, gz),
             inside=(gx, fy, gz + 1), outside=(gx, fy, gz - 1), facing='-z', needle=n['name'], prefer=None)
    n['buildings'].append(b)

    # ---- the forge: a blackstone mass from its front to the wall, a lava cauldron behind a grate, a flue
    fu, fv0, fv1, fv = FORGE
    for x, z in hall:
        u, v = x - cx, z - cz
        if u <= fu and fv0 <= v <= fv1:
            for y in range(fy, top + 1):
                w.put(x, y, z, FORGE_BLOCK if (y - fy) % 5 != 3 else PAL['keystone'])
    put(fu, fv, 'lava_cauldron')
    w.remove(cx + fu, fy + 1, cz + fv)
    for y in range(fy + 1, nfy + 4):                       # the flue, up through the tier floor to a chimney
        w.remove(cx + fu, y, cz + fv)
    for du, dv in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        for y in range(nfy, nfy + 4):
            put(fu + du, fv + dv, FORGE_BLOCK if y < nfy + 3 else PAL['keystone'], y=y)
    put(fu + 1, fv, 'iron_bars')
    put(fu + 1, fv, 'iron_bars', y=fy + 1)
    for dv in (-1, 1):
        put(fu + 1, fv + dv, 'blast_furnace', facing='+x', lit=True)
    for dv in (-1, 0, 1):
        put(fu + 1, fv + dv, PAL['base_stairs'], y=fy + 2, half='top', facing='-x')

    # ---- the weapon rack wall (closes the strip behind it)
    for v in range(RACK_Z[0], RACK_Z[1] + 1):
        for y in range(fy, fy + 4):
            put(RACK_X, v, FORGE_BLOCK, y=y)
        put(RACK_X, v, PAL['trim'], y=fy + 4)
    # ---- the armour rack (north)
    (a0, a1), av = ARMOUR
    for u in range(a0, a1 + 1):
        if at(u, av - 1) in hall:
            for y in range(fy, fy + 4):
                put(u, av - 1, FORGE_BLOCK, y=y)

    # ---------------------------------------------------------------- the plan: the hall's floor, reached
    solid = {(x, z) for x, z in hall if w.get(x, fy, z) is not None and w.get(x, fy, z).name in
             (FORGE_BLOCK, PAL['keystone'], 'lava_cauldron', 'iron_bars', 'blast_furnace')}
    floor = {c for c in hall if d(c) > WELL} - solid
    cells = I.narrow_reach(floor, (b['inside'][0], b['inside'][2]))
    box = ((cx - nr, fy - 1, cz - nr), (cx + nr, top + 1, cz + nr))
    plan = I.Plan(w, 'armory', fy, cells, b['inside'], box, wide=True, name='the armory')
    plan.index = idx
    plan.occupy(solid & set(), fy)
    plan.keep[fy] |= {at(u, v) for u in range(COURT[0], COURT[1] + 1) for v in range(-nr, COURT[2] + 1)} & cells
    plan.keep[fy] |= {c for c in cells if d(c) <= RING_WALK}

    def item(u, v, block, use, what, **props):
        put(u, v, block, **props)
        plan.occupy([at(u, v)])
        plan.use(what, at(*use))

    # smithy
    item(fu + 1, fv - 1, 'blast_furnace', (fu + 2, fv - 1), 'blast furnace', facing='+x', lit=True)
    plan.occupy([at(fu + 1, fv - 1), at(fu + 1, fv), at(fu + 1, fv + 1)])
    plan.use('blast furnace', at(fu + 2, fv + 1))
    plan.use('forge', at(fu + 2, fv))
    item(-7, -2, 'anvil', (-7, -3), 'anvil', axis='z')
    item(-11, -2, 'anvil', (-10, -2), 'anvil', axis='z')
    item(-11, -6, 'smithing_table', (-10, -6), 'smithing table')
    item(-7, -6, 'grindstone', (-7, -5), 'grindstone', axis='x')
    item(-12, 1, 'cauldron', (-11, 1), 'quench cauldron', fill='water', level=3)
    for k, metal in enumerate(METALS):
        v = -4 + k - 1
        if at(-14, v) in cells:
            put(-14, v, PAL['barrel'], facing='+x')
            put(-14, v, PAL['barrel'], y=fy + 1, facing='+x')
            put(-13, v, 'item_frame', y=fy + 1, wall='-x', item=metal)
            plan.occupy([at(-14, v)])
            plan.use(metal, at(-13, v))
    plan.rooms['smithy'] = (cx - 9, fy, cz - 4)
    plan.labels += [('Forge: lava cauldron behind an iron grate, blast furnaces, flue to a chimney',
                     (cx + fu + 1.5, fy + 1.5, cz + fv + 0.5)),
                    ('Anvils, smithing table, grindstone', (cx - 10.5, fy + 1, cz - 1.5)),
                    ('Barrels of metal, labelled by item frames', (cx - 13, fy + 1.5, cz - 2.5))]

    # weapon hall: a section 2 wide per weapon, double chests under item frames that show it
    for k, weapon in enumerate(SECTIONS):
        for j in range(2):
            v = SECTION_Z0 + 2 * k + j
            put(RACK_X - 1, v, PAL['chest'], facing='-x')
            put(RACK_X - 1, v, 'item_frame', y=fy + 1, wall='+x', item=weapon)
            put(RACK_X - 1, v, 'item_frame', y=fy + 2, wall='+x', item=weapon)
            plan.occupy([at(RACK_X - 1, v)])
        plan.use(weapon + 's', at(RACK_X - 2, SECTION_Z0 + 2 * k))
        plan.labels.append((f'{weapon.capitalize()}s', (cx + RACK_X, fy + 2.5, cz + SECTION_Z0 + 2 * k + 1)))
    for u in range(a0, a1 + 1):
        if at(u, av) in cells:
            item(u, av, 'armor_stand', (u, av + 1), 'armour', facing='+z')
            put(u, av, 'item_frame', y=fy + 2, wall='-z', item='chestplate')
    plan.labels.append(('Armour on armour stands, chestplate frames', (cx + a0 + 1.5, fy + 2.5, cz + av)))
    plan.rooms['weapon hall'] = (cx + RACK_X - 3, fy, cz)

    # archery range
    l0, l1 = LANES
    lanes = {}
    for v in range(l0, l1 + 1):
        xs = [x - cx for x, z in cells if z - cz == v]
        if xs:
            lanes[v] = max(xs)
    for v, xmax in lanes.items():
        put(xmax, v, 'hay_block')
        put(xmax, v, 'hay_block', y=fy + 1)
        put(xmax, v, 'hay_block', y=fy + 2)
        put(xmax - 1, v, 'target')
        put(xmax - 1, v, 'target', y=fy + 1)
        put(xmax - 1, v, 'hay_block', y=fy + 2)
        plan.occupy([at(xmax, v), at(xmax - 1, v)])
        if at(SHOOT_X, v) in cells:
            put(SHOOT_X, v, 'red_carpet')
    for u in range(SHOOT_X + 1, RACK_X):
        if at(u, RAIL_Z) in cells:
            put(u, RAIL_Z, PAL['fence'])
            plan.occupy([at(u, RAIL_Z)])
    plan.keep[fy] |= {at(u, v) for v in lanes for u in range(SHOOT_X - 3, lanes[v] - 1)} & cells
    put(-11, l0, PAL['chest'], facing='+x')
    put(-11, l0, 'item_frame', y=fy + 1, wall='-x', item='bow')
    plan.occupy([at(-11, l0)])
    plan.use('bows for the range', at(-10, l0))
    near = min(lanes, key=lambda v: abs(v - (l0 + l1) / 2))
    plan.rooms['archery range'] = (cx + SHOOT_X, fy, cz + near)
    plan.uses.append(('target', (cx + lanes[near] - 2, fy, cz + near)))
    span = sorted(lanes[v] - 1 - SHOOT_X for v in lanes)
    plan.labels += [(f'Archery range: {len(lanes)} lanes, {span[0]} to {span[-1]} blocks to the targets',
                     (cx + 1.5, fy + 0.5, cz + near + 0.5)),
                    ('Target blocks in a hay bale backstop', (cx + lanes[near] - 1, fy + 1.5, cz + near + 0.5)),
                    ('Shooting line', (cx + SHOOT_X + 0.5, fy + 0.1, cz + l0 + 0.5))]
    plan.rooms['entrance court'] = (cx, fy, cz - 8)

    # ---- light: lanterns on chains, glowstone behind iron bars in the terrace wall
    cands = []
    for x, z in sorted(cells - plan.taken[fy]):
        if (x - cx) % 2 == 0 and (z - cz) % 2 == 0:
            cands.append(I.hanging(plan, x, z, top + 1, pref=0, drop=4))
    for x, z in sorted(wall):
        for dx, dz in I.DIR.values():
            ix, iz = x + dx, z + dz
            if (ix, iz) in cells and w.get(ix, fy + 2, iz) is None and w.get(x, fy + 2, z) is not None:
                cands.append(I.candidate((x, fy + 2, z), 'glowstone', 15, 0, extra=[((ix, fy + 2, iz), 'iron_bars', {})],
                                         replace=True, what='glowstone behind iron bars'))
                break
    I.light_up(plan, cands)
    yield plan, b


def lounge(w, n, idx):
    cx, cz = n['cx'], n['cz']
    b = next(b for b in n['buildings'] if b['kind'] == 'lounge')
    fy = b['fy']
    top = n['tiers'][2][0] - 2
    cells = I.round_cells(w, cx, cz, LOUNGE_R, fy)
    box = ((cx - LOUNGE_R - 2, fy - 1, cz - LOUNGE_R - 2), (cx + LOUNGE_R + 2, top + 1, cz + LOUNGE_R + 2))
    plan = I.Plan(w, 'lounge', fy, cells, b['inside'], box, wide=True, name='the lounge and library')
    plan.index = idx
    I.keep_entry(plan, b)

    def at(u, v):
        return (cx + u, cz + v)

    def item(u, v, block, **props):
        w.put(cx + u, fy, cz + v, block, **props)
        plan.occupy([at(u, v)])
    # at each fire: two armchairs either side of a little table, facing the fire, a rug between
    for ux, uz in LOUNGE_FIRES:
        tx, tz = -uz, ux
        bu, bv = ux * (LOUNGE_R - FIRE_SEATS), uz * (LOUNGE_R - FIRE_SEATS)
        item(bu, bv, I.WOOD_SLAB, half='top')
        plan.tables.append((cx + bu, fy + 1, cz + bv))
        for s in (-1, 1):
            item(bu + tx * s, bv + tz * s, I.WOOD_STAIRS, facing=I.name_of((-ux, -uz)))
        for k in range(1, FIRE_SEATS):
            for s in (-1, 0, 1):
                c = at(bu + ux * k + tx * s, bv + uz * k + tz * s)
                if c in cells:
                    w.put(c[0], fy, c[1], 'red_carpet')
                    plan.keep[fy].add(c)
        plan.use('fireside', at(bu + ux, bv + uz))
        plan.labels.append(('Fireplace: campfire in a blackstone hearth, chimney outside',
                            (cx + ux * LOUNGE_R + 0.5, fy + 1, cz + uz * LOUNGE_R + 0.5)))
    plan.labels.append(('Armchairs and a table at each fire', (cx + (LOUNGE_R - FIRE_SEATS) * LOUNGE_FIRES[0][0] + 0.5,
                                                               fy + 1, cz + 0.5)))
    # a round reading table in the middle (2 x 2) with a chair at each side
    for u in (0, 1):
        for v in (-1, 0):
            item(u, v, I.WOOD_SLAB, half='top')
            plan.tables.append((cx + u, fy + 1, cz + v))
    for u, v, f in ((-1, -1, '-x'), (-1, 0, '-x'), (2, -1, '+x'), (2, 0, '+x'), (0, -2, '-z'), (1, -2, '-z'),
                    (0, 1, '+z'), (1, 1, '+z')):
        item(u, v, I.WOOD_STAIRS, facing=f)
    plan.use('reading table', at(0, 2))
    plan.labels.append(('Round reading table', (cx + 1, fy + 1, cz)))
    # bookshelves and lecterns round the walls (the packer keeps every walk 2 wide)
    I.pack(plan, [I.shelf_item(False), I.shelf_item(True), I.shelf_item(False), I.shelf_item(True),
                  I.shelf_item(False), I.storage_item('barrel')], cx * 7 + cz, budget=0.4)
    plan.labels.append(('Bookshelves and lecterns', _first_use(plan, 'books')))
    plan.rooms['lounge'] = plan.start
    cands = [I.hanging(plan, cx + u, cz + v, top + 1, pref=0, drop=4) for u in (0, 1) for v in (-1, 0)]
    cands += [I.candidate(p, PAL['candle'], 12, 0, {'candles': 4}, what='candles on the table') for p in plan.tables]
    cands += [I.candidate(p, 'lantern', 15, 1, what='lantern on a bookshelf') for p in plan.tops]
    for x, z in sorted(cells - plan.taken[fy]):
        cands.append(I.hanging(plan, x, z, top + 1, pref=2, drop=4))
    I.light_up(plan, cands)
    yield plan, b



def _first_use(plan, what):
    for w_, (x, y, z) in plan.uses:
        if w_ == what:
            return (x + 0.5, y + 1, z + 0.5)
    x, y, z = plan.start
    return (x + 0.5, y + 1, z + 0.5)
