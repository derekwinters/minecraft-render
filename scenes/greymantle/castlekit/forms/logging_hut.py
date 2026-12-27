"""Lumber store form 'logging_hut': a logging hut and lumber store for one
16 x 16 plot module (usable 12 x 12), a NEW DESIGN (proposal) in the same
greymantle style as the stable and the armory.

Frame: the module's own, as the stable and armory: x and z from the module's
-x / -z corner, y 0 = the walking level. The hut's door side is +z (the ward
side, "front"); its back wall (-z) is the quiet side. Everything stays inside
the plot's usable area (`usable`).

USER decision (Dec 2026): storage in a basement like the other ward buildings,
stairs not ladders, the main level decorative and functional.

Layout (default numbers, all in the style file):
  hut      x 2..10 by z 2..10 (9 x 9, interior 7 x 7): cobblestone base course,
           stone-brick walls (weathered by the style) to y 5, gable roof along
           x (deepslate tile, ridge on the centre row), open rafters over
           spruce tie beams and hanging lanterns, spruce plank floor.
  basement ALL the storage, one storey down, the ward's storage cellar built like the
           stonemason vault (USER Dec 2026, the user: 'I want the big stonemason basement
           everywhere'; castlekit/forms/workshop_vault, the golem house 'one room' cellar),
           by the shared builder parts.storage_cellar. A ring on the plot EDGE (x, z
           0..15, under the hut, both yards and the lane); the stair in a vestibule
           (walls x 1..2 and x 4, z 1..10) with ONE iron door off its foot and a
           polished-blackstone button each side, a lantern over the foot; one room
           round it: double chests 3 high in columns along the walls (north ring, the
           vestibule wall, east ring, south ring and a small annex) over a 1-row
           sunken strip, spacer and corner pillars, a polished-diorite frame band
           (floor + 2) and deepslate-tile cornice (floor + 3); the stonemason's inner
           chest spine (x 9..11, chests 2 high both sides); ONE COLUMN PER WOOD (logs,
           planks, stripped logs) with a frame per chest, spare columns unlabelled; a
           copper input chest and copper golem per group of at most 9 double chests,
           each fed by a hopper column from a deposit barrel on a free floor cell
           above (inside the hut by the sawmill, in the front yard, in the log yard);
           a tool chest in the annex.
  stair    the cellar stair (parts.cellar_stair, vault stairs) along the inside
           of the west wall, 6 treads climbing toward the front door, solid under
           every tread; a spruce fence round the stairwell.
  hearth   back wall: a fireplace (campfire nook, stone cheeks and mantel) with
           its stack up through the roof (the style's chimney fire), a rug and
           two chairs facing it.
  sawmill  east wall: two stonecutters (the saws, with saw item frames above),
           a crafting table, a fletching table (handles, sticks); a grindstone
           (axes and saw blades) in the corner by the stairwell; a stripped-log
           planing bench mid-floor.
  axe rack front wall inside: item frames with axes, an armour stand in the
           lumberjack's kit and a lectern for the tally book by the door.
  doors    front: single dark-oak door; east: LOADING double door onto the
           log yard aisle (straight across the floor to the cellar stair).
  log yard east lean-to (x 11..13, z 2..13), deepslate-tile roof falling to the
           outside, seven log stacks (one row per wood type, axis x, 2 long)
           against the east edge, an aisle along the hut wall to the cart bay
           at the south end (a hand cart on slab bed and trapdoor wheels).
  yard     front (z 11..13, x 2..10): chopping blocks, a sawbuck with logs
           being stripped, stripped-log offcuts, a water barrel, lantern posts.
"""
from .. import parts as P

KIND = 'lumber_store'
NAME = 'logging_hut'

# wood key -> (log, stripped log, planks); registered in blockrender/palette.py
WOODS = {
    'oak': ('oak_log', 'stripped_oak_log', 'oak_planks'),
    'spruce': ('spruce_log', 'stripped_spruce_log', 'spruce_planks'),
    'birch': ('birch_log', 'stripped_birch_log', 'birch_planks'),
    'jungle': ('jungle_log', 'stripped_jungle_log', 'jungle_planks'),
    'acacia': ('acacia_log', 'stripped_acacia_log', 'acacia_planks'),
    'dark_oak': ('dark_oak_log', 'stripped_dark_oak_log', 'dark_oak_planks'),
    'cherry': ('cherry_log', 'stripped_oak_log', 'cherry_planks'),
}
NAMES = {'oak': 'Oak', 'spruce': 'Spruce', 'birch': 'Birch', 'jungle': 'Jungle',
         'acacia': 'Acacia', 'dark_oak': 'Dark oak', 'cherry': 'Cherry'}


def _dims(m):
    x0, x1 = m['body_x']
    z0, z1 = m['body_z']
    ux0, ux1 = m['usable']
    ys = m['yard']
    if x0 < ux0 or z0 < ux0 or x1 + ys['depth_x'] > ux1 or z1 + ys['depth_z'] > ux1:
        raise ValueError(f'logging hut body x {x0}..{x1}, z {z0}..{z1} + yards does not fit '
                         f'the usable area {ux0}..{ux1}')
    n = len(m['woods'])
    iz0, iz1 = z0 + 1, z1 - 1
    if n > iz1 - iz0 + 1:
        raise ValueError(f'{n} wood bays do not fit the interior depth {iz1 - iz0 + 1}')
    return x0, x1, z0, z1


def footprint(m, p):
    x0, x1, z0, z1 = _dims(m)
    ys = m['yard']
    return (x0, x1 + ys['depth_x'], z0, z1 + ys['depth_z'])


def build(c, m, p):
    x0, x1, z0, z1 = _dims(m)
    ys = m['yard']
    ux0, ux1 = m['usable']
    g = 0
    H = m['wall_top']
    ix0, ix1, iz0, iz1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    woods = m['woods']
    if sorted(k for r in m['basement']['runs'] for k in r['woods'] if k) != sorted(woods):
        raise ValueError('every wood needs exactly one chest column in the basement runs')
    # ---- basement: the ward's storage cellar (shell first: it digs under the plot)
    bm = m['basement']
    B = _cellar_shell(c, bm)
    for x in range(x0, x1 + 1):                    # the hut's walls stand on the base course
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                c.put(x, g - 1, z, 'base')
    # ---- ground: spruce plank floor inside, paving apron, worn ground under the log yard
    c.fill(ix0, g - 1, iz0, ix1, g - 1, iz1, 'timber_planks')
    c.fill(ux0, g - 1, z1 + 1, ux1, g - 1, ux1, 'paving')
    ex0 = x1 + 1                                   # east lean-to: x ex0..ux1
    c.fill(ex0, g - 1, z0, ux1, g - 1, z1, 'worn_ground')
    c.fill(ex0, g - 1, z1 + 1, ux1, g - 1, ux1, 'worn_ground')
    # ---- shell
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            c.put(x, g, z, 'base')
            c.fill(x, g + 1, z, x, g + H, z, 'wall')
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            c.put(x, g, z, 'base')
            c.fill(x, g + 1, z, x, g + H, z, 'wall')
    # ---- roof: gable along x
    zr = (z0 + z1) // 2
    yr = g + H + 1 + (zr - z0)
    rows = P.gable_profile(c, x0, x1, z0, z1, zr, yr, 'roof_stairs', 'roof')
    P.gable_ends(c, (x0, x1), rows, z0, z1, g + H + 1, 'wall')
    # ---- doors: front (single) and east loading pair
    fx = m['front_door']
    c.clear(fx, g, z1, fx, g + 1, z1)
    c.door(fx, g, z1, 'door', facing='+z', hinge='left')
    c.put(fx, g - 1, z1, 'base')
    c.put(fx, g + 2, z1, 'feature')
    P.torch(c, fx - 1, g + 2, z1 + 1, '-z')
    P.torch(c, fx + 1, g + 2, z1 + 1, '-z')
    lz = m['loading_door']                         # first cell of the 2-wide pair
    P.door_pair(c, x1, g, lz, 'z', '+x', lintel='feature')
    c.fill(x1, g - 1, lz, x1, g - 1, lz + 1, 'base')
    P.torch(c, x1 + 1, g + 2, lz - 1, '-x')
    P.torch(c, x1 + 1, g + 2, lz + 2, '-x')
    # ---- windows
    for x in m['front_windows']:
        P.window(c, x, g + 2, z1, h=2, axis='x')
    for z in m['side_windows']:
        P.window(c, x0, g + 2, z, h=2, axis='z')
    # ---- tie beams and lanterns
    for x in m['beams']:
        c.fill(x, g + H, iz0, x, g + H, iz1, 'timber', axis='z')
        c.put(x, g + H - 1, zr, 'lantern', hanging=True)
    # ---- the cellar stair along the west wall (top tread by the front door)
    sq = m['stairs']
    sx, (sz0, sz1) = sq['x'], sq['z']
    if sz1 - sz0 + 1 != bm['depth']:
        raise ValueError(f'stairs z {sz0}..{sz1} must be {bm["depth"]} treads (the cellar depth)')
    treads = P.cellar_stair(c, sx, sz0, bm['depth'], '+z', step='vault_stairs', fill='vault_wall')
    for x, z in sq['rail']:
        c.put(x, g, z, 'timber_fence')
    # ---- hearth on the back wall: campfire nook, cheeks, mantel, the stack through the roof
    hm = m['hearth']
    hx = hm['x']
    for x in hm['cheeks']:
        c.fill(x, g, iz0, x, g + 2, iz0, 'wall')
    c.put(hx, g + 2, iz0, 'wall')
    c.put_block(hx, g, iz0, 'campfire')
    for y in range(g + 3, yr + 1):                    # the stack, up through the roof
        c.put(hx, y, iz0, 'wall')
    c.put(hx, yr, iz0, 'accent_a')
    P.chimney_fire(c, hx, iz0, yr + 1, P.chimney_opts(p, m))
    for x, z in hm['rug']:
        c.put_block(x, g, z, 'red_carpet')
    for x, z, f in hm['seats']:
        c.put(x, g, z, 'bench', facing=f)
    # ---- sawmill, east wall, z from the back
    sm = m['sawmill']
    smx = sm['x']
    for z in sm['stonecutters']:
        c.put_block(smx, g, z, 'stonecutter', axis='z')
        c.put_block(smx, g + 2, z, 'item_frame', wall='+x', item='saw')
    c.put_block(smx, g, sm['crafting'], 'crafting_table')
    c.put_block(smx, g, sm['fletching'], 'fletching_table')
    gx_, gz_ = m['grindstone']
    c.put_block(gx_, g, gz_, 'grindstone', axis='z')
    # ---- axe rack and lumberjack's corner, front wall inside (z = iz1)
    for x in m['axe_rack']:
        c.put_block(x, g + 2, iz1, 'item_frame', wall='+z', item='axe')
        c.put_block(x, g + 3, iz1, 'item_frame', wall='+z', item='axe')
    for x, z, f in m['armor_stands']:
        c.put_block(x, g, z, 'armor_stand', facing=f)
    lx, lzz = m['lectern']
    c.put_block(lx, g, lzz, 'lectern', facing='-z')
    # ---- planing bench mid-floor: stripped log on trestles
    for x in m['bench']:
        c.put_block(x, g, m['bench_z'], 'stripped_spruce_log', axis='x')
    # ---- basement: the one storage room behind the iron door
    cel = _cellar_room(c, bm, B)
    # ---- east lean-to: log yard under a falling roof
    ya, yb = ex0, ux1
    for k, (x, yy) in enumerate(((ex0, g + H), (ex0 + 1, g + H - 1), (ex0 + 2, g + H - 2))):
        if x > yb:
            break
        for z in range(z0, ux1 + 1):
            c.put(x, yy, z, 'roof_stairs', facing='-x')
    for z in (z0 + 1, ux1):                       # posts under the low roof edge
        c.fill(ux1, g, z, ux1, g + H - 3, z, 'timber')
    sx0 = ux1 - ys['stack_len'] + 1
    stack_z0 = m['stack_z0']
    for k, key in enumerate(woods):
        z = stack_z0 + k
        h = m['stack_heights'][k]
        for x in range(sx0, ux1 + 1):
            for yy in range(g, g + h):
                c.put_block(x, yy, z, WOODS[key][0], axis='x')
    # cart bay (south end of the aisle): hand cart, 2 wide x 3 long
    cx0, cz0 = m['cart']
    for dx in range(2):
        for dz in range(3):
            c.put_block(cx0 + dx, g + 1, cz0 + dz, 'spruce_slab', half='bottom')
    for dx in (0, 1):
        for dz in (0, 2):
            c.put_block(cx0 + dx, g, cz0 + dz, 'oak_fence')
    for dz in range(3):
        c.put_block(cx0, g + 2, cz0 + dz, 'spruce_fence')
    c.put_block(cx0 + 1, g + 2, cz0, 'spruce_fence')
    for dz in (0, 2):
        c.put_block(cx0 + 1, g + 2, cz0 + dz, 'spruce_fence')
    c.put_block(cx0 + 1, g + 2, cz0 + 1, 'oak_log', axis='z')
    c.put_block(cx0 + 1, g + 1, cz0 + 1, 'oak_log', axis='z')
    # ---- front yard: chopping, stripping, water, lamps
    for x, z in m['chopping_blocks']:
        c.put_block(x, g, z, 'chopping_block')
    for x, z in m['stripped_offcuts']:
        c.put_block(x, g, z, 'stripped_oak_log', axis='z')
    sb = m['sawbuck']
    for x in sb['posts']:
        c.put_block(x, g, sb['z'], 'oak_fence')
        c.put_block(x, g, sb['z'] + 1, 'oak_fence')
    for x in range(sb['posts'][0], sb['posts'][-1] + 1):
        c.put_block(x, g + 1, sb['z'], sb['log'], axis='x')
        c.put_block(x, g + 1, sb['z'] + 1, sb['stripped'], axis='x')
    wx, wz = m['water']
    c.put_block(wx, g, wz, 'cauldron', level=3, fill='water')
    for (a, b) in m['lamps']:
        P.lantern_post(c, a, g, b, h=2)
    # ---- info
    sax = sm['stonecutters'][0]
    return dict(
        footprint=(x0, ux1, z0, ux1), g=g, ridge=yr, box=(x0, x1, z0, z1),
        interior=(ix0, ix1, iz0, iz1), wall_top=g + H, stack_x=(sx0, ux1), stack_z0=stack_z0,
        basement=B, treads=treads, landings=((sx, sz1 + 1), tuple(bm['foot'])), hearth=(hx, iz0),
        cellar=cel, front_door=fx, loading=(x1, lz), cart=(cx0, cz0),
        at=((x0 + x1) / 2 + 0.5, g + 3.0, z1 + 1.0), stacks=sx0,
        accents=[
            ('Cellar stair down to the store', (sx + 0.5, -2.0, sz0 + 3.5), 'left'),
            ('Hearth: fireplace and chimney', (hx + 0.5, g + 1.0, iz0 + 0.5), 'left'),
            ('Stonecutters: the saws', (smx + 0.5, g + 0.8, sax + 0.5), 'right'),
            ('Crafting table', (smx + 0.5, g + 1.0, sm['crafting'] + 0.5), 'right'),
            ('Grindstone', (gx_ + 0.5, g + 1.0, gz_ + 0.5), 'left'),
            ('Axe rack: item frames', (m['axe_rack'][1] + 0.5, g + 2.5, iz1 + 0.9), 'left'),
            ('Loading doors to the log yard', (x1 + 0.5, g + 1.0, lz + 1.0), 'right'),
            ('Covered log yard: a stack per wood', (sx0 + 1.0, g + 3.0, stack_z0 + 3.5), 'right'),
            ('Hand cart in the cart bay', (cx0 + 1.0, g + 2.0, cz0 + 1.5), 'right'),
            ('Chopping blocks', (m['chopping_blocks'][0][0] + 0.5, g + 0.6, m['chopping_blocks'][0][1] + 0.5), 'left'),
            ('Sawbuck: logs being stripped', (sb['posts'][0] + 1.5, g + 1.5, sb['z'] + 1.0), 'left'),
            ('Front door', (fx + 0.5, g + 1.0, z1 + 1.0), 'left'),
            ('Deepslate-tile gable roof', (x0 + 2.0, yr - 0.5, zr + 0.5), 'right'),
        ])


# ---------------------------------------------------------------- the storage cellar
INTO = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
BACK = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}


def _cells(a, b):
    """Cells from a to b (inclusive) along a straight line, in order."""
    (x0, z0), (x1, z1) = a, b
    n = max(abs(x1 - x0), abs(z1 - z0))
    dx, dz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0)
    return [(x0 + dx * k, z0 + dz * k) for k in range(n + 1)]


def _boxes(boxes):
    return [(x, z) for x0, x1, z0, z1 in boxes for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]


def _cellar_shell(c, bm):
    """Ring, slabs and the dig for the cellar (parts.storage_cellar_shell, as the
    stonemason vault): the plot is cleared under the ring from the lowered slab up to
    y -2 first (the pad fills it). Returns the walking level C."""
    C = -bm['depth']
    r0, r1 = bm['ring']
    low = C - 1 if bm['chest_high'] == 3 else C
    return P.storage_cellar_shell(c, (r0, r1, r0, r1), C, dig=True, low=low)


def cellar_spec(bm, C):
    """The basement as a parts.storage_cellar spec (the stonemason vault's builder):
    the vestibule round the hut's stair, the wall runs (a column per wood), the inner
    spine, the copper chests with their drops."""
    r0, r1 = bm['ring']
    solid = _boxes(bm['vestibule'])
    inside = {(x, z) for x in range(r0 + 1, r1) for z in range(r0 + 1, r1)}
    room = inside - set(solid)
    band_cells = [q for q in solid if any((q[0] + a, q[1] + b) in room for a, b in INTO.values())]
    runs = []
    for r in bm['runs']:
        f = r['face']
        cells = _cells(r['from'], r['to'])
        runs.append(dict(bay=r['bay'], id=r['id'], cells=cells, face=f, wall=BACK[f], into=INTO[f],
                         woods=list(r['woods']),
                         col_items=[(WOODS[k][0], WOODS[k][2], f'stripped_{k}_log') if k else
                                    (None, None, None) for k in r['woods']]))
    sp = bm['spine']
    spine = dict(along=sp['along'], span=tuple(sp['span']), mid=sp['mid'], high=sp['high'],
                 sides=[(v, face, ff) for v, face, ff, _ in sp['sides']],
                 bays=[bay for *_, bay in sp['sides']])
    first = {}                                                    # a bay's first wood: its barrel's icon
    for r in runs:
        for k in r['woods']:
            if k:
                first.setdefault(r['bay'], WOODS[k][0])
    coppers = {bay: dict(at=tuple(q['at']), facing=q['facing'], golem=tuple(q['golem']),
                         golem_facing=q.get('golem_facing', q['facing']), drop=q.get('drop', True),
                         barrel=q.get('drop', True), barrel_item=first.get(bay))
               for bay, q in bm['copper'].items()}
    dx, dz = bm['door']
    fx, fz = bm['foot']
    side = (dx - fx, dz - fz)                                     # foot -> door: the room side
    face_out = {(1, 0): '-x', (-1, 0): '+x', (0, 1): '-z', (0, -1): '+z'}[side]
    band = C + bm['band_up']
    return dict(
        ring=(r0, r1, r0, r1), chest_high=bm['chest_high'], spacer=bm['spacer'],
        band_up=bm['band_up'], cornice_up=bm['cornice_up'], solid=solid, band_cells=band_cells,
        treads=[], door=(dx, dz, face_out, 'left'),
        buttons=[((dx + side[0], band, dz + side[1]), face_out),   # room side, over the door
                 ((fx, band, fz), bm['foot_button'])],             # vestibule, over the foot
        runs=runs, pillars=[tuple(q) for q in bm['pillars']], strip=set(_boxes(bm['strip'])),
        step_stairs=[(tuple(q), f) for q, f in bm['step_stairs']], spines=[spine],
        coppers=coppers, lanterns=[tuple(q) for q in bm['lanterns']], frames='labelled')


def _cellar_room(c, bm, C):
    """The one storage room, the stonemason vault's design (parts.storage_cellar): the
    vestibule round the flight, band and cornice, ONE iron door with a button each side,
    the wall runs (one column per wood: logs on the floor row, planks above, stripped
    logs in the bottom row), the sunken strip, pillars, the inner spine, a copper chest,
    golem, hopper column and deposit barrel per bay; then the tool chest and the
    lanterns. Call after the cellar stair and the floors above. Returns info."""
    S = cellar_spec(bm, C)
    out = P.storage_cellar(c, S, C)
    wood_of = {}
    for k, (log, _, planks) in WOODS.items():
        for item in (log, planks, f'stripped_{k}_log'):
            wood_of.setdefault(item, k)
    run_of = {}
    for r in out['runs']:
        for cl in r['cols']:
            run_of[tuple(map(tuple, cl))] = r['id']
    for q in out['columns']:
        q['wood'] = wood_of.get(q['item'])
        q['run'] = run_of.get(q['cells'], 'spine')
    tx, tz, tf, titems = bm['tool_chest']                         # spare axes and saw blades
    c.put_block(tx, C, tz, 'chest', facing=tf)
    for y, item in zip((out['band'], out['cornice']), titems):
        c.put_block(tx, y, tz, 'item_frame', wall=BACK[tf], item=item)
    lx_, lz_ = bm['vest_lantern']
    c.put(lx_, out['cornice'], lz_, 'lantern', hanging=True)
    r0, r1 = bm['ring']
    vx = bm['door'][0]
    return dict(out, box=(r0, r1, r0, r1), room=(r0 + 1, r1 - 1, r0 + 1, r1 - 1),
                golems=out['coppers'], tool_chest=(tx, C, tz), foot=tuple(bm['foot']),
                vestibule=S['solid'], vest_wall_x=vx)
