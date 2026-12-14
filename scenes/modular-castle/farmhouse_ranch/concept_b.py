"""Ranch farmhouse, CONCEPT B: "Brick courtyard ranch" (a PROPOSAL, an alternative to
the current farmhouse, which is unchanged).

An L-shaped single-storey house wrapped round a small front courtyard: a bedroom wing
(6 wide) runs from the front of the plot to the back along the west side, and the
main range (8 deep) runs across the back. The courtyard in the inside corner has
flower beds behind a low brick wall, a path and steps up to a covered veranda
(acacia posts and beam, slab roof) along the range's front, where the front door
is. Inside: the master bedroom at the front of the wing, a hall, the guest room
with two beds, and the great room in the range (hearth on the back wall, kitchen
run, a small table, the railed cellar stair well along the east wall). All storage
in the basement (ranch_kit.basement).

Materials: solid red-brick walls and gables on a tan mud-brick base course,
stripped-acacia corner posts and window lintels, mud-brick sills, acacia vigas (beam
ends) under the eaves, a dark-oak shingle roof (dark-oak stairs, full-pitch gables
meeting in a valley; no brick on the roof), acacia floors and veranda under a
dark-oak slab roof, brick chimney, mud-brick basement on a packed-mud floor.

Frame: the plot's (ranch_kit): x west -> east, z north (front, -z) -> south, y 0 the
yard's walking level. Inclusive ranges throughout.
"""
from ranch_kit import (FLOOR, WALL_TOP, B, STAIR_X, basement, shell,  # noqa: F401
                       outline_cells, window, door, bed, lantern, roof, stair, stair_well,
                       chimney, yard)

NAME = 'concept_b'
TITLE = 'Concept B: brick courtyard ranch'

# ---------------------------------------------------------------- dimensions (plot frame)
WING = (2, 7, 2, 13)         # PROPOSAL: bedroom wing, walls x 2..7 (6 wide), z 2..13 (front to back)
RANGE = (7, 13, 6, 13)       # PROPOSAL: main range across the back, walls x 7..13, z 6..13 (8 deep)
COURT = (8, 13, 2, 3)        # PROPOSAL: the open courtyard in the inside corner (6 x 2)
VERANDA = (8, 13, 4, 5)      # PROPOSAL: covered veranda deck (6 x 2), 1 block up, along the range front
VERANDA_POSTS = (8, 13)      # ESTIMATE: post columns on the veranda's front edge (z 4)
VERANDA_ROOF_Y = 4           # ESTIMATE: beam and slab roof row: 3 clear rows over the deck
COURT_STEPS = (10, 11)       # PROPOSAL: steps from the courtyard (row z 3) up to the veranda
FRONT_DOOR = (9, 6)          # PROPOSAL: front door in the range front, off the veranda
MASTER = dict(wall_z=6, door=(5, 6))           # PROPOSAL: master bedroom x 3..6, z 3..5; wall on z 6
GUEST = dict(wall_z=8, wall_x=6, door=(4, 8))  # PROPOSAL: guest room x 3..5, z 9..12; walls z 8, x 6
HEARTH = (9, 12)             # PROPOSAL: fireplace on the great room's back wall, stack through the roof
WINDOWS = {                  # ESTIMATE: 1-wide windows, 2 rows tall (y 2..3)
    'front': [4, 5],         # x on z 2 (the wing's front gable): master bedroom
    'court': [4],            # z on x 7 (the wing's courtyard side): master bedroom
    'range_front': [11],     # x on z 6: over the stair well
    'back': [4, 11],         # x on z 13: guest room, great room
    'west': [4, 7, 10],      # z on x 2: master, hall, guest room
    'east': [8, 11],         # z on x 13
}
VIGAS = {'west': [4, 6, 8, 10, 12], 'back': [3, 5, 7, 11], 'east': [8, 10, 12]}  # ESTIMATE

M = dict(                    # PROPOSAL: the material set (Concept B; USER: brick structure,
                             # a roof that is not brick)
    base='mud_bricks', wall='bricks', post='stripped_acacia_log', partition='bricks',
    floor='acacia_planks', ceiling='acacia_planks', ceiling_slab='acacia_planks',
    glass='glass_pane', door='dark_oak_door', gable='bricks', roof_stairs='dark_oak_stairs',
    roof_block='dark_oak_planks', roof_slab='dark_oak_slab', sill='mud_bricks',
    lintel='stripped_acacia_log', viga='acacia_log', deck='acacia_planks',
    porch_post='acacia_log', beam='stripped_acacia_log', porch_roof='dark_oak_slab',
    rail='acacia_fence', steps='acacia_stairs', garden_wall='brick_slab',
    chimney='bricks', chimney_trapdoor='oak_trapdoor', seat='acacia_stairs',
    table='acacia_slab', cellar_wall='mud_bricks', cellar_base='mud_bricks',
    cellar_slab='mud_bricks', cellar_floor='packed_mud', stair='acacia_stairs',
    stair_fill='mud_bricks')


def _levels():
    """Roof levels: the wing's gable along z (2-wide ridge on x 4..5) and the range's
    along x (2-wide ridge on z 9..10); where they overlap the higher wins (the range on
    a tie), which leaves a valley where the two roofs meet."""
    wx = {2: (0, '+x'), 3: (1, '+x'), 4: (2, None), 5: (2, None), 6: (1, '-x'), 7: (0, '-x')}
    rz = {6: (0, '+z'), 7: (1, '+z'), 8: (2, '+z'), 9: (3, None), 10: (3, None),
          11: (2, '-z'), 12: (1, '-z'), 13: (0, '-z')}
    out = {}
    for x in range(WING[0], WING[1] + 1):
        for z in range(WING[2], WING[3] + 1):
            out[(x, z)] = wx[x]
    for x in range(WING[0], RANGE[1] + 1):
        for z in range(RANGE[2], RANGE[3] + 1):
            lv = rz[z]
            if (x, z) not in out or lv[0] >= out[(x, z)][0]:
                out[(x, z)] = lv
    return out


def build(c):
    cells = outline_cells([WING, RANGE])
    cel = basement(c, M)
    per, inner = shell(c, cells, M)
    wx0, wx1, wz0, wz1 = WING
    rx0, rx1, rz0, rz1 = RANGE
    # ---- partitions and doors
    for x in range(wx0 + 1, wx1):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(x, y, MASTER['wall_z'], M['partition'])
    for x in range(wx0 + 1, GUEST['wall_x']):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(x, y, GUEST['wall_z'], M['partition'])
    for z in range(GUEST['wall_z'], wz1):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(GUEST['wall_x'], y, z, M['partition'])
    door(c, *MASTER['door'], '+z', M)
    door(c, *GUEST['door'], '+z', M)
    door(c, *FRONT_DOOR, '-z', M)
    # ---- windows: mud-brick sill under, stripped-acacia lintel over
    wins = ([(x, wz0, 'x') for x in WINDOWS['front']] + [(wx1, z, 'z') for z in WINDOWS['court']]
            + [(x, rz0, 'x') for x in WINDOWS['range_front']]
            + [(x, rz1, 'x') for x in WINDOWS['back']]
            + [(wx0, z, 'z') for z in WINDOWS['west']] + [(rx1, z, 'z') for z in WINDOWS['east']])
    for x, z, axis in wins:
        window(c, x, z, axis, M)
        c.put(x, FLOOR, z, M['sill'])
        c.put(x, WALL_TOP, z, M['lintel'], axis=axis)
    # ---- vigas: acacia beam ends through the wall head, out over the lane (y 4 is clear of it)
    for z in VIGAS['west']:
        c.put(wx0 - 1, WALL_TOP, z, M['viga'], axis='x')
    for x in VIGAS['back']:
        c.put(x, WALL_TOP, rz1 + 1, M['viga'], axis='z')
    for z in VIGAS['east']:
        c.put(rx1 + 1, WALL_TOP, z, M['viga'], axis='x')
    # ---- roof: dark-oak shingles, two gables meeting in a valley
    tops = roof(c, _levels(), M, 'full', gable=per)
    # ---- veranda: deck, posts, beam and slab roof, rails, steps
    vx0, vx1, vz0, vz1 = VERANDA
    for x in range(vx0, vx1 + 1):
        for z in range(vz0, vz1 + 1):
            c.put(x, 0, z, M['deck'])
    for x in VERANDA_POSTS:
        for y in range(FLOOR, VERANDA_ROOF_Y):
            c.put(x, y, vz0, M['porch_post'], axis='y')
    for x in range(vx0, vx1 + 1):
        c.put(x, VERANDA_ROOF_Y, vz0, M['beam'], axis='x')
        for z in range(vz0 + 1, vz1 + 1):
            c.put(x, VERANDA_ROOF_Y, z, M['porch_roof'], half='top')
    s0, s1 = COURT_STEPS
    for x in range(vx0 + 1, vx1):
        if not s0 <= x <= s1:
            c.put(x, FLOOR, vz0, M['rail'])
    for x in range(s0, s1 + 1):
        c.put(x, 0, vz0 - 1, M['steps'], facing='+z')
    c.put(vx0, FLOOR, vz1, M['seat'], facing='-x')
    c.put(vx1, FLOOR, vz1, M['seat'], facing='+x')
    veranda_lamps = [(10, 5), (11, 5)]
    for x, z in veranda_lamps:
        c.put(x, VERANDA_ROOF_Y - 1, z, 'lantern', hanging=True)
    # ---- courtyard: flower beds behind a low brick wall, a path to the steps
    cx0, cx1, cz0, cz1 = COURT
    court = [(x, z) for x in range(cx0, cx1 + 1) for z in range(cz0, cz1 + 1)]
    yard(c, court)
    flowers = {(8, 3): 'poppy', (9, 3): 'cornflower', (12, 3): 'oxeye_daisy',
               (13, 3): 'dandelion'}
    for x in range(cx0, cx1 + 1):
        if s0 <= x <= s1:
            c.put(x, -1, cz0, 'dirt_path')
            continue
        c.put(x, 0, cz0, M['garden_wall'], half='bottom')
    for (x, z), f in flowers.items():
        c.put(x, 0, z, f)
    for x in (cx0, cx1):
        c.put(x, 1, cz0, 'lantern')                       # lanterns on the garden wall ends
    # ---- hearth on the great room's back wall, the stack through the range roof
    hx, hz = HEARTH
    for dx in (-1, 0, 1):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(hx + dx, y, hz, M['chimney'])
    c.put(hx, FLOOR, hz, 'campfire', lit=True, facing='-z')
    c.remove(hx, FLOOR + 1, hz)
    stack_top = max(tops.values()) + 1
    chimney(c, hx, hz, FLOOR + 2, stack_top, M['chimney'], M['chimney_trapdoor'])
    # ---- bedrooms
    beds = [(3, 4, 'red_bed', '+z'), (3, 11, 'blue_bed', '+z'), (5, 11, 'blue_bed', '+z')]
    for x, z, blk, f in beds:
        bed(c, x, z, blk, f)
    c.put(4, FLOOR, 5, M['table'], half='top')            # bedside table and candle
    c.put(4, FLOOR + 1, 5, 'candle', lit=True)
    c.put(6, FLOOR, 3, 'loom', facing='+z')
    c.put(5, FLOOR, 3, 'lectern', facing='+z')            # the farm ledger
    for x, z in ((4, 4), (5, 4), (4, 3)):
        c.put(x, FLOOR, z, 'red_carpet')
    c.put(4, FLOOR, 12, M['table'], half='top')
    c.put(4, FLOOR + 1, 12, 'candle', lit=True)
    for x, z in ((4, 10), (4, 11)):
        c.put(x, FLOOR, z, 'blue_carpet')
    c.put(3, FLOOR, 7, M['seat'], facing='-x')            # hall: a bench, a potted plant
    # ---- great room: kitchen run, hearth seats, table, the farmer's kit
    kitchen = [(7, 9, 'cauldron', dict(level=3, fill='water')), (7, 10, 'crafting_table', {}),
               (7, 11, 'smoker', dict(facing='+x', lit=True)),
               (7, 12, 'furnace', dict(facing='+x', lit=True))]
    for x, z, blk, kw in kitchen:
        c.put(x, FLOOR, z, blk, **kw)
    for x, z in ((9, 10), (9, 11)):
        c.put(x, FLOOR, z, 'red_carpet')
    c.put(8, FLOOR, 11, M['seat'], facing='-z')
    c.put(8, FLOOR, 10, M['seat'], facing='-x')
    c.put(10, FLOOR, 8, M['table'], half='top')
    c.put(10, FLOOR + 1, 8, 'cake')
    c.put(10, FLOOR, 7, M['seat'], facing='-z')
    c.put(10, FLOOR, 9, M['seat'], facing='+z')
    c.put(8, FLOOR, 7, 'armor_stand', facing='+z')
    c.put(8, FLOOR + 2, 7, 'item_frame', wall='-z', item='hoe')
    c.put(12, FLOOR, 12, 'bookshelf')
    c.put(12, FLOOR + 1, 12, 'flower_pot', plant='orange_tulip')
    lamps = [(9, 9), (4, 4), (4, 10), (5, 7), (8, 11)]
    for x, z in lamps:
        lantern(c, x, z)
    # ---- the cellar stair, its well and rail
    treads = stair(c, M)
    walk, holes = stair_well(treads)
    for x, z in sorted(set(walk) | set(holes)):
        if (x, z) in inner:
            c.put(x - 1, FLOOR, z, M['rail'])
    return dict(
        name=NAME, title=TITLE, M=M, wing=WING, range=RANGE, court=COURT, veranda=VERANDA,
        cells=cells, per=per, inner=inner, treads=treads, well=(walk, holes),
        landing=(STAIR_X, treads[-1][2] + 1), beds=beds, hearth=HEARTH, kitchen=kitchen,
        front_door=FRONT_DOOR, ridge=max(tops.values()), tops=tops, stack_top=stack_top,
        porch_lamps=veranda_lamps, cellar=cel, footprint=(WING[0], RANGE[1], WING[2], RANGE[3]))
