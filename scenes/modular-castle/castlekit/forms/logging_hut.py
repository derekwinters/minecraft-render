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
  basement ALL the storage, one storey down, rebuilt (USER Dec 2026) to the ward's
           storage-cellar design: the golem house 'one room' cellar
           (golem_house.u1_room / forms.workshop_vault._vault_room) as the cottage kit
           basement copies it (farmhouse_ranch/cottage_kit.basement). A ring on the
           plot's usable 12 x 12 (x, z 2..13, under the hut and both yards); the stair
           in a vestibule behind a wall (x 5) with ONE iron door and a
           polished-blackstone button each side, a lantern over its foot; one room
           x 6..12, z 3..12: double chests 3 high in columns along the west, front
           and east walls over a 1-row sunken strip, spacer and corner pillars, a
           polished-diorite frame band (floor + 2) and deepslate-tile cornice
           (floor + 3); ONE COLUMN PER WOOD (logs, planks, stripped logs) with a
           frame per chest; two copper input chests and copper golems on the back
           wall with the tool chest (spare axes and saw blades) between them.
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
from .workshop_vault import DIRN, LEFT_OF, _columns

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
    if sorted(k for r in m['basement']['runs'] for k in r[5]) != sorted(woods):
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
    cel = _cellar_room(c, bm, B, woods)
    for z in range(sz1 + 1, bm['ring'][1]):                      # solid behind the flight's top
        for y in range(B, -2):
            c.put(sx, y, z, 'vault_wall_base' if y == B else 'vault_wall')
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
def _cellar_shell(c, bm):
    """Ring, slabs and the dig for the cellar (golem_house.u_cellar_shell as the cottage
    kit's basement draws it): a 1-thick ring on bm['ring'] from the lowered slab
    (bottom chest row - 2) up to y -2, deepslate tiles on the walking row; floor slab
    and floor; the ceiling slab at y -2 under the ground (y -1 is left to the ground
    above). Returns the walking level C."""
    C = -bm['depth']
    low = C - 1 if bm['chest_high'] == 3 else C
    r0, r1 = bm['ring']
    c.clear(r0, low - 2, r0, r1, -2, r1)
    for y in range(low - 2, -1):
        role = 'vault_wall_base' if y == C else 'vault_wall'
        for a in (r0, r1):
            c.fill(r0, y, a, r1, y, a, role)
            c.fill(a, y, r0, a, y, r1, role)
    c.fill(r0 + 1, C - 2, r0 + 1, r1 - 1, C - 2, r1 - 1, 'vault_slab')
    c.fill(r0 + 1, C - 1, r0 + 1, r1 - 1, C - 1, r1 - 1, 'vault_floor')
    c.fill(r0 + 1, -2, r0 + 1, r1 - 1, -2, r1 - 1, 'vault_slab')
    return C


def _cellar_room(c, bm, C, woods):
    """The one storage room, the ward's storage-cellar design (golem_house.u1_room via
    castlekit/forms/workshop_vault._vault_room, as farmhouse_ranch/cottage_kit.basement
    copies it), step for step: vestibule wall and the solid beside / behind the flight,
    frame band and cornice, ONE iron door with a button each side, wall runs split into
    double-chest columns with spacers (workshop_vault._columns), the sunken strip,
    pillars, chests and a frame per chest, copper chests and golems, the tool chest,
    lanterns. One column per wood: logs on the floor row, planks above, stripped logs in
    the bottom row. Call after the cellar stair. Returns info."""
    r0, r1 = bm['ring']
    band, corn = C + bm['band_up'], C + bm['cornice_up']
    high = bm['chest_high']
    low = C - 1 if high == 3 else C
    vx, fx = bm['vest_wall_x'], bm['vest_fill_x']
    fox, foz = bm['foot']

    def wall(x, z, y0=C, y1=-3):
        for y in range(y0, y1 + 1):
            c.put(x, y, z, 'vault_wall_base' if y == C else 'vault_wall')

    for z in range(r0 + 1, r1):                                   # vestibule wall
        wall(vx, z)
    for z in range(foz + 1, r1):                                  # solid beside the flight
        wall(fx, z)
    for y, role in ((band, 'vault_frame'), (corn, 'vault_trim')):  # band and cornice
        for a in (r0, r1):
            c.fill(r0 + 1, y, a, r1 - 1, y, a, role)
            c.fill(a, y, r0 + 1, a, y, r1 - 1, role)
        c.fill(vx, y, r0 + 1, vx, y, r1 - 1, role)
    dx, dz = bm['door']                                           # the iron door, buttons
    c.clear(dx, C, dz, dx, C + 1, dz)
    c.door(dx, C, dz, 'iron_door', facing='-x', hinge='left')
    inner_b, outer_b = (dx + 1, band, dz), (fox, band, foz)
    c.put(*inner_b, 'vault_button', facing='-x')                  # room side, over the door
    c.put(*outer_b, 'vault_button', facing='-z')                  # at the foot, on the back ring
    # wall runs -> columns and pillars
    runs, pillars = [], [tuple(q) for q in bm['corners']]
    for rid, cells, face, wside, into, rwoods, bay in bm['runs']:
        cells = [tuple(q) for q in cells]
        cols, pil = _columns(cells, bm['spacer'])
        if len(cols) != len(rwoods):
            raise ValueError(f'run {rid}: {len(cols)} columns for {len(rwoods)} woods')
        pillars += pil
        runs.append(dict(id=rid, cells=cells, cols=cols, face=face, wall=wside,
                         into=tuple(into), woods=rwoods, bay=bay, spacers=pil))
    strip = {tuple(q) for q in bm['strip']}
    if high == 3:                                                 # the sunken strip
        rows = {q for r in runs for q in r['cells']} | set(pillars)
        for x, z in strip | rows:
            c.remove(x, C - 1, z)
            c.put(x, C - 2, z, 'vault_floor_line' if (x, z) in strip else 'vault_floor')
            c.put(x, C - 3, z, 'vault_slab')
        for (x, z), f in bm['step_stairs']:
            c.put(x, C - 1, z, 'vault_stairs', facing=f)
    for x, z in pillars:                                          # corner / end / spacer pillars
        for y in range(low, corn + 1):
            c.put(x, y, z, 'vault_trim')
    # chests: one column per wood, 3 double chests, a frame per chest (the vault's rule:
    # band frames left = floor-row chest, right = the chest above; the bottom chest's on
    # its front in the strip)
    columns = []
    for r in runs:
        lx, lz = LEFT_OF[r['wall']]
        for cl, key in zip(r['cols'], r['woods']):
            log, _, planks = WOODS[key]
            left, right = sorted(cl, key=lambda q: -(q[0] * lx + q[1] * lz))
            for y, item, (fa, fy, fw) in (
                    (C, log, (left, band, r['wall'])),
                    (C + 1, planks, (right, band, r['wall'])),
                    (low, f'stripped_{key}_log', ((left[0] + r['into'][0], left[1] + r['into'][1]),
                                                  low, r['wall']))):
                for x, z in cl:
                    c.put_block(x, y, z, 'chest', facing=r['face'])
                c.put_block(fa[0], fy, fa[1], 'item_frame', wall=fw, item=item)
                columns.append(dict(cells=tuple(cl), y=y, item=item, wood=key, run=r['id'],
                                    bay=r['bay'], frame=(fa[0], fy, fa[1])))
    golems = {}
    for bay, ((cx, cz), cf, (gx, gz)) in bm['copper'].items():    # copper chest and golem
        c.put_block(cx, C, cz, 'copper_chest', facing=cf)
        c.put_block(gx, C, gz, 'copper_golem', facing=cf)
        golems[bay] = dict(copper=(cx, C, cz), golem=(gx, C, gz))
    tx, tz, tf, titems = bm['tool_chest']                         # spare axes and saw blades
    c.put_block(tx, C, tz, 'chest', facing=tf)
    back = {'+z': '-z', '-z': '+z', '+x': '-x', '-x': '+x'}[tf]
    for y, item in zip((band, corn), titems):
        c.put_block(tx, y, tz, 'item_frame', wall=back, item=item)
    for x, z in bm['lanterns']:
        c.put(x, corn, z, 'lantern', hanging=True)
    lx_, lz_ = bm['vest_lantern']
    c.put(lx_, corn, lz_, 'lantern', hanging=True)
    return dict(box=(r0, r1, r0, r1), room=(vx + 1, r1 - 1, r0 + 1, r1 - 1), door=(dx, C, dz),
                buttons=[inner_b, outer_b], columns=columns, golems=golems, low=low,
                pillars=pillars, strip=strip, runs=runs, tool_chest=(tx, C, tz), band=band,
                cornice=corn, foot=(fox, foz))
