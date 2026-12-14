"""Lumber store form 'logging_hut': a logging hut and lumber store for one
16 x 16 plot module (usable 12 x 12), a NEW DESIGN (proposal) in the same
greymantle style as the stable and the armory.

Frame: the module's own, as the stable and armory: x and z from the module's
-x / -z corner, y 0 = the walking level. The hut's door side is +z (the ward
side, "front"); its back wall (-z) is the quiet side. Everything stays inside
the plot's usable area (`usable`).

Layout (default numbers, all in the style file):
  hut      x 2..10 by z 2..10 (9 x 9, interior 7 x 7): cobblestone base course,
           stone-brick walls (weathered by the style) to y 5, gable roof along
           x (deepslate tile, ridge on the centre row), open rafters over
           spruce tie beams and hanging lanterns, spruce plank floor.
  back     the SORTING WALL on the interior back wall: one bay per wood type
           (oak, spruce, birch, jungle, acacia, dark oak, cherry), each a
           chest (planks) under a barrel (logs / offcuts), with a plank sample
           and a log sample above so a bay is readable at a glance.
  sawmill  west wall: two stonecutters (the saws, with saw item frames above),
           a crafting table, a grindstone (axes and saw blades), a fletching
           table (handles, sticks) and a barrel + chest of offcuts.
  stock    east wall: plank pallets (slab pallet under stacked planks).
  axe rack front wall inside: item frames with axes, an armour stand in the
           lumberjack's kit, a lectern for the tally book beside the door.
  doors    front: single dark-oak door; east: LOADING double door onto the
           log yard aisle.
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
    ix0, ix1, iz0 = x0 + 1, x1 - 1, z0 + 1
    if n > ix1 - ix0 + 1:
        raise ValueError(f'{n} wood bays do not fit the interior width {ix1 - ix0 + 1}')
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
    # ---- sorting wall: one bay per wood on the interior back wall
    bz = iz0
    bay_x = {}
    for k, key in enumerate(woods):
        log, strip, planks = WOODS[key]
        x = ix0 + k
        bay_x[key] = x
        c.put_block(x, g, bz, 'chest', facing='+z')
        c.put_block(x, g + 1, bz, 'barrel')
        c.put_block(x, g + 2, bz, planks)
        c.put_block(x, g + 3, bz, log, axis='z')
    # ---- sawmill, west wall (x = ix0), z from the back
    sm = m['sawmill']
    for z in sm['stonecutters']:
        c.put_block(ix0, g, z, 'stonecutter', axis='z')
        c.put_block(ix0, g + 2, z, 'item_frame', wall='-x', item='saw')
    c.put_block(ix0, g, sm['crafting'], 'crafting_table')
    c.put_block(ix0, g, sm['grindstone'], 'grindstone', axis='z')
    c.put_block(ix0, g, sm['fletching'], 'fletching_table')
    c.put_block(ix0, g, sm['offcuts'], 'barrel')
    c.put_block(ix0, g + 1, sm['offcuts'], 'barrel')
    # ---- plank pallets, east wall inside (x = ix1)
    for z, key, h in m['pallets']:
        c.put(ix1, g, z, 'timber_slab', half='bottom')
        for dy in range(h):
            c.put_block(ix1, g + 1 + dy, z, WOODS[key][2])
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
        bays=bay_x, bay_z=bz, front_door=fx, loading=(x1, lz), cart=(cx0, cz0),
        at=((x0 + x1) / 2 + 0.5, g + 3.0, z1 + 1.0), stacks=sx0,
        accents=[
            ('Sorting wall: a chest and barrel bay per wood', (bay_x['jungle'] + 0.5, g + 1.0, bz + 0.5), 'left'),
            ('Stonecutters: the saws', (ix0 + 0.5, g + 0.8, sax + 0.5), 'left'),
            ('Crafting table', (ix0 + 0.5, g + 1.0, sm['crafting'] + 0.5), 'left'),
            ('Grindstone', (ix0 + 0.5, g + 1.0, sm['grindstone'] + 0.5), 'left'),
            ('Axe rack: item frames', (m['axe_rack'][0] + 0.5, g + 2.5, iz1 + 0.9), 'left'),
            ('Plank pallets', (ix1 + 0.5, g + 2.0, m['pallets'][0][0] + 0.5), 'right'),
            ('Loading doors to the log yard', (x1 + 0.5, g + 1.0, lz + 1.0), 'right'),
            ('Covered log yard: a stack per wood', (sx0 + 1.0, g + 3.0, stack_z0 + 3.5), 'right'),
            ('Hand cart in the cart bay', (cx0 + 1.0, g + 2.0, cz0 + 1.5), 'right'),
            ('Chopping blocks', (m['chopping_blocks'][0][0] + 0.5, g + 0.6, m['chopping_blocks'][0][1] + 0.5), 'left'),
            ('Sawbuck: logs being stripped', (sb['posts'][0] + 1.5, g + 1.5, sb['z'] + 1.0), 'left'),
            ('Front door', (fx + 0.5, g + 1.0, z1 + 1.0), 'left'),
            ('Deepslate-tile gable roof', (x0 + 2.0, yr - 0.5, zr + 0.5), 'right'),
        ])
