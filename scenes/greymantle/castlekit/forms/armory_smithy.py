"""Armory form 'armory_smithy': a compact armourer's and blacksmith's hall for
one 16 x 16 plot (usable 12 x 12), a NEW DESIGN (not a port of an older builder).

Frame: the module's own, as the stable: x and z from the module's -x / -z
corner, y 0 = the walking level. The body is `body_x` by `body_z` (walls 1
thick, interior one less each side), the door in the +z (ward) wall onto a small
yard, the forge on the -z wall (the curtain side). Everything stays inside the
plot's usable area (`usable`), so a standalone ward placement trims nothing.

Body: cobblestone base course (y 0), stone-brick walls (`wall` role, weathered
by the style) to y = wall_top, a gable roof along x (deepslate tile, ridge on
the centre row, open rafters over a 5-clear hall with spruce tie beams), gable
ends in the wall role. A double door (+z wall), glass windows, one chimney.

Forge (back wall): a stone hood over the whole hearth row, two blast furnaces and
a pair of campfires under the flue, and at each end a LAVA POT built as the
lava house's source module (lava_house.md): cauldron (lava) y 0, ONE pointed
dripstone hanging y 1, root block y 2, lava SOURCE y 3, all inside the hood's
masonry so the source is closed on every side (it never flows). The flue runs
up through the stack above the roof.

Hall: water quench cauldron and two anvils on the work floor, a row of
furnaces and smithing tables, grindstones, chests and barrels, armour stands,
sword / bow / crossbow / trident item frames as weapon racks, lanterns on the
tie beams. Yard: water trough, covered rack with armour, log pile (spruce logs), a
stripped-log chopping stump, an anvil, lantern posts.

Optional texture features (m['features'], off unless a spec / variant turns
them on, each drawn with the generic wall-face parts): corbelled_eaves,
plinth, buttresses, string_course. Documented in styles/README.md.
"""
from .. import parts as P
from ..specs import merge

KIND = 'armory'
NAME = 'armory_smithy'

FEATURES = {
    'corbelled_eaves': dict(on=False, role='trim_stairs'),
    'plinth': dict(on=False, rows=1, cap='base_stairs', faces=['-z', '-x', '+x']),
    'buttresses': dict(on=False, faces=['-x', '+x'], at=[2, 6], heights=[4],
                       cap='trim_stairs'),
    'string_course': dict(on=False, y=3, mode='projecting', role='trim_stairs',
                          faces=['-z', '-x', '+x']),
}


def features(m):
    """{name: options} of the features switched on in m['features']."""
    got = m.get('features') or {}
    unknown = set(got) - set(FEATURES)
    if unknown:
        raise KeyError(f'armory: no feature {sorted(unknown)}; have {sorted(FEATURES)}')
    return {k: merge(FEATURES[k], v) for k, v in got.items() if v.get('on')}


def _cauldron(c, x, y, z, fill='water'):
    c.put_block(x, y, z, 'cauldron', level=3, fill=fill)


def _dims(m):
    x0, x1 = m['body_x']
    z0, z1 = m['body_z']
    ux0, ux1 = m['usable']
    F = features(m)
    out = 1 if (F.keys() & {'corbelled_eaves', 'plinth', 'buttresses', 'string_course'}) else 0
    if x0 - out < ux0 or x1 + out > ux1 or z0 - out < ux0 or z1 + m['yard'] > ux1:
        raise ValueError(f'armory body x {x0}..{x1}, z {z0}..{z1} + yard {m["yard"]} does not fit '
                         f'the usable area {ux0}..{ux1}')
    return x0, x1, z0, z1


def footprint(m, p):
    x0, x1, z0, z1 = _dims(m)
    return (x0 - 1, x1 + 1, z0 - 1, z1 + m['yard'])


def build(c, m, p):
    x0, x1, z0, z1 = _dims(m)
    F = features(m)
    g = 0
    H = m['wall_top']
    ix0, ix1, iz0, iz1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1          # interior
    dx = m['door_x']                                             # left cell of the double door
    hz = iz0                                                      # the hearth row
    hd = m['hood_depth']
    root = m['hood_root_y']
    flue = m['flue_x']                                            # (x_a, x_b) 2 wide
    pots = m['lava_pots']                                         # x of the lava pots
    # ---- shell: base course, walls, floor
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            c.put(x, g, z, 'base')
            c.fill(x, g + 1, z, x, g + H, z, 'wall')
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            c.put(x, g, z, 'base')
            c.fill(x, g + 1, z, x, g + H, z, 'wall')
    c.fill(ix0, g - 1, iz0, ix1, g - 1, iz1, 'paving')
    # ---- roof: gable along x, ridge on the centre row
    zr = (z0 + z1) // 2
    yr = g + H + 1 + (zr - z0)
    over = 1 if 'corbelled_eaves' in F else 0
    rows = P.gable_profile(c, x0, x1, z0 - over, z1 + over, zr, yr, 'roof_stairs', 'roof')
    P.gable_ends(c, (x0, x1), rows, z0, z1, g + H + 1, 'wall')
    # ---- double door, lintel, steps
    cells = P.door_pair(c, dx, g, z1, 'x', '+z', lintel='feature')
    P.torch(c, dx - 1, g + 2, z1 + 1, '-z')                      # wall torches beside the door
    P.torch(c, dx + 2, g + 2, z1 + 1, '-z')
    # ---- windows (glass panes) in the long walls and the front wall
    for x in m['front_windows']:
        P.window(c, x, g + 2, z1, h=2, axis='x')
    for z in m['side_windows']:
        for x in (x0, x1):
            P.window(c, x, g + 2, z, h=2, axis='z')
    # ---- tie beams and lanterns (the hall is open to the rafters)
    for x in m['beams']:
        c.fill(x, g + H, hz + hd, x, g + H, iz1, 'timber', axis='z')
        c.put(x, g + H - 1, (hz + hd + iz1) // 2, 'lantern', hanging=True)
    # ---- the forge hood: masonry over the whole hearth row, y root..H
    c.fill(ix0, g + root, hz, ix1, g + H, hz + hd - 1, 'wall')
    for x in range(ix0, ix1 + 1):                                 # corbelled lower lip
        c.put(x, g + root, hz + hd - 1, 'trim_stairs', facing='-z', half='top')
    fa, fb = flue
    for x in (fa, fb):                                            # open flue over the fire
        c.clear(x, g + root, hz, x, g + H, hz)
    # ---- lava pots: the lava house's source module, closed in the hood
    for x in pots:
        c.put_block(x, g, hz, 'lava_cauldron', level=3, fill='fill')
        c.put_block(x, g + root - 1, hz, 'pointed_dripstone', direction='down')
        c.put_block(x, g + root, hz, 'dripstone_block')
        c.put_block(x, g + root + 1, hz, 'lava')
    # ---- hearth row: blast furnaces, campfires under the flue, barrels at the ends
    c.put_block(ix0, g, hz, 'barrel')
    c.put_block(ix1, g, hz, 'barrel')
    for x in m['blast_furnaces']:
        c.put_block(x, g, hz, 'blast_furnace', facing='+z')
    for x in (fa, fb):
        c.put_block(x, g - 1, hz, 'polished_blackstone')
        c.put_block(x, g, hz, 'campfire', lit=True)
    # ---- chimney stack through the roof over the flue
    ytop = g + H + 1 + (zr - z0) + m['stack_over']
    P.chimney(c, fa - 1, fb + 1, z0, z0 + hd, g + H + 1, ytop, [(fa, hz), (fb, hz)])
    # ---- work floor
    for x in m['anvils']:
        c.put_block(x[0], g, x[1], 'anvil', axis='x')
    qx, qz = m['quench']
    _cauldron(c, qx, g, qz)                                      # water, to quench hot steel
    # west wall: furnaces and smithing tables; east wall: grindstones, storage
    for z in m['furnaces']:
        c.put_block(ix0, g, z, 'furnace', facing='+x')
    for z in m['blast_west']:
        c.put_block(ix0, g, z, 'blast_furnace', facing='+x')
    for z in m['smithing']:
        c.put_block(ix1, g, z, 'smithing_table')
    for z in m['grindstones']:
        c.put_block(ix1, g, z, 'grindstone', axis='z')
    for z in m['chests']:
        c.put_block(ix1, g, z, 'chest', facing='-x')
    for z in m['barrels']:
        c.put_block(ix1, g, z, 'barrel')
        c.put_block(ix1, g + 1, z, 'barrel')
    for z in m['west_chests']:
        c.put_block(ix0, g, z, 'chest', facing='+x')
        c.put_block(ix0, g + 1, z, 'barrel')
    for x, z, f in m['armor_stands']:
        c.put_block(x, g, z, 'armor_stand', facing=f)
    # weapon racks: item frames (wall='-x': the wall is on the -x side of the cell)
    for z, item in m['rack_west']:
        c.put_block(ix0, g + 2, z, 'item_frame', wall='-x', item=item)
    for z, item in m['rack_east']:
        c.put_block(ix1, g + 2, z, 'item_frame', wall='+x', item=item)
    for x, item in m['rack_front']:
        c.put_block(x, g + 3, iz1, 'item_frame', wall='+z', item=item)
    # ---- the yard: apron, trough, covered armour rack, stores, lantern posts
    yz0, yz1 = z1 + 1, z1 + m['yard']
    c.fill(m['usable'][0], g - 1, yz0, m['usable'][1], g - 1, yz1, 'paving')
    for (a, b) in m['yard_lamps']:
        P.lantern_post(c, a, g, b, h=2)
    for x in m['trough']:
        _cauldron(c, x, g, yz1)
    rx0, rx1 = m['rack']
    for x in (rx0, rx1):
        c.fill(x, g, yz1, x, g + 1, yz1, 'timber_fence')
    c.fill(rx0, g + 2, yz1, rx1, g + 2, yz1, 'timber_slab')
    for x in range(rx0 + 1, rx1):
        c.put_block(x, g, yz1, 'armor_stand', facing='-z')
    for x in m['logs']:
        c.put_block(x, g, yz1, 'spruce_log', axis='z')
        c.put_block(x, g, yz1 - 1, 'spruce_log', axis='z')
    c.put_block(m['block'], g, yz0, 'stripped_oak_log')
    ax, az = m['yard_anvil']
    c.put_block(ax, g, az, 'anvil', axis='x')
    # ---- optional wall-face texture, on the outer faces within one block of the body
    box = (x0, x1, z0, z1)
    if 'plinth' in F:
        o = F['plinth']
        for face in o['faces']:
            fc = P.face_canvas(c, box, face)
            P.plinth(fc, range(P.face_length(box, face)), rows=o['rows'], cap=o['cap'])
    if 'buttresses' in F:
        o = F['buttresses']
        for face in o['faces']:
            fc = P.face_canvas(c, box, face)
            for u in o['at']:
                P.buttress(fc, u, list(o['heights']), cap=o['cap'])
    if 'string_course' in F:
        o = F['string_course']
        for face in o['faces']:
            fc = P.face_canvas(c, box, face)
            P.string_course(fc, range(P.face_length(box, face)), o['y'], mode=o['mode'],
                            role=o['role'])
    if 'corbelled_eaves' in F:
        o = F['corbelled_eaves']
        for face in ('-z', '+z'):
            fc = P.face_canvas(c, box, face)
            P.corbel_row(fc, range(P.face_length(box, face)), g + H - 1, role=o['role'])
    # ---- info
    return dict(
        footprint=(x0 - 1, x1 + 1, z0 - 1, yz1), g=g, ridge=yr, box=box, interior=(ix0, ix1, iz0, iz1),
        hearth_row=hz, yard=(x0, x1, yz0, yz1), stack_top=ytop, wall_top=g + H, door=cells[0],
        lava_pots=[(x, hz) for x in pots], flue=[(fa, hz), (fb, hz)],
        at=((x0 + x1) / 2 + 0.5, g + 3.0, z1 + 1.0),
        accents=[('Forge hood: blast furnaces, campfires under the flue', (fa + 1.0, g + 1.0, hz + 1.0), 'right'),
                 ('Lava pot (source module, closed in the hood)', (pots[0] + 0.5, g + 0.6, hz + 0.5), 'right'),
                 ('Chimney stack', (fa + 1.0, ytop - 0.5, z0 + 1.5), 'left'),
                 ('Anvils on the work floor', (m['anvils'][0][0] + 0.5, g + 1.0, m['anvils'][0][1] + 0.5), 'right'),
                 ('Water quench cauldron', (qx + 0.5, g + 0.8, qz + 0.5), 'right'),
                 ('Smithing tables', (ix1 + 0.5, g + 1.0, m['smithing'][0] + 0.5), 'left'),
                 ('Grindstone', (ix1 + 0.5, g + 1.0, m['grindstones'][0] + 0.5), 'left'),
                 ('Weapon rack: item frames', (ix0 + 0.1, g + 2.5, m['rack_west'][0][0] + 0.5), 'right'),
                 ('Armour stands', (m['armor_stands'][0][0] + 0.5, g + 1.2, m['armor_stands'][0][1] + 0.5), 'right'),
                 ('Chests and barrels', (ix1 + 0.5, g + 1.0, m['chests'][0] + 0.5), 'left'),
                 ('Double door onto the yard', (dx + 1.0, g + 1.0, z1 + 1.0), 'right'),
                 ('Deepslate-tile gable roof', (x0 + 2.0, yr - 0.5, zr + 0.5), 'left'),
                 ('Yard: trough, armour rack, logs', (rx0 + 1.5, g + 1.0, yz1 + 0.5), 'right')])
