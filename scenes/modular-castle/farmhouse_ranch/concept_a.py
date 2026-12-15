"""Ranch farmhouse, CONCEPT A: "Birch porch ranch" (a PROPOSAL, an alternative to the
current farmhouse, which is unchanged).

A single-storey bar house, long and low across the front of the plot: 12 x 8 under a
shallow half-pitch roof (slabs: one row up for every two across) that sweeps down over a
full-length covered front porch (3 deep, posts, fence railings, two steps' worth of
stairs, lanterns, rocking chairs). Bedrooms in the west wing, a great room (hearth,
living, dining, kitchen run) in the middle and east, the cellar stair in a railed well
along the east wall. All storage in the basement (ranch_kit.basement).

Materials: birch-plank walls on a brick base course, dark-oak log corner posts, a
stripped-spruce wall plate, spruce porch, floors and shutters, spruce-slab roof, red
brick chimney (with the ward's trapdoor-housed chimney fire), brick basement.

Frame: the plot's (ranch_kit): x west -> east, z north (front, -z) -> south, y 0 the
yard's walking level. Inclusive ranges throughout.
"""
from ranch_kit import (FLOOR, WALL_TOP, CEILING, B, STAIR_X, basement, shell,  # noqa: F401
                       outline_cells, perimeter, window, door, bed, lantern, roof, stair,
                       stair_well, chimney, yard, USABLE)

NAME = 'concept_a'
TITLE = 'Concept A: birch porch ranch'

# ---------------------------------------------------------------- dimensions (plot frame)
BODY = (2, 13, 6, 13)        # PROPOSAL: house walls x 2..13 (12 long, the usable width) by
                             # z 6..13 (8 deep): 10 x 6 inside
PORCH = (2, 13, 3, 5)        # PROPOSAL: full-length covered porch deck, 3 deep, in front of the house
STEPS = (7, 8, 2)            # PROPOSAL: porch steps x 7..8 on row z 2 (the deck is 1 block up)
POSTS = (2, 6, 9, 13)        # ESTIMATE: porch post columns on the front edge (z 3), up to the roof
RIDGE_Z = 9                  # PROPOSAL: ridge row; the roof drops half a row per row to the back
                             # eave (z 14, over the lane at y 5) and to the porch eave (z 3)
ROOF_LEVEL_TOP = 5           # PROPOSAL: ridge level in half rows (ridge top at y 8: 3.5 over the wall)
PORCH_EAVE_Y = 4             # DERIVED: the porch eave (z 3, level -1) is a top slab at y 4
FRONT_DOOR_X = 8             # ESTIMATE: front door in the front wall (z 6)
PARTITION_X = 6              # PROPOSAL: wall between the bedroom wing (x 3..5) and the great room
BEDROOM_WALL_Z = 10          # PROPOSAL: wall between the two bedrooms in the wing
MASTER_DOOR_Z = 8            # ESTIMATE
GUEST_DOOR_Z = 12            # ESTIMATE (clear of the hearth breast at z 9..11)
HEARTH = (6, 10)             # PROPOSAL: fireplace in the partition, facing the great room (+x)
WINDOWS = {                  # ESTIMATE: 1-wide windows, 2 rows tall (y 2..3)
    'front': [4, 10],        # x on z 6: master bedroom, dining corner
    'back': [4, 8, 9],       # x on z 13: guest room, over the kitchen run
    'west': [8, 11],         # z on x 2: master, guest room
    'east': [8, 10],         # z on x 13: dining corner, stair well
}

M = dict(                    # PROPOSAL: the material set (Concept A)
    base='bricks', wall='birch_planks', post='dark_oak_log', plate='stripped_spruce_log',
    partition='birch_planks', floor='spruce_planks', ceiling='dark_oak_planks',
    ceiling_slab='dark_oak_planks', glass='glass_pane', door='dark_oak_door',
    gable='birch_planks', roof_slab='spruce_slab', roof_stairs='spruce_stairs',
    roof_block='spruce_planks', shutter='spruce_trapdoor', deck='spruce_planks',
    porch_post='dark_oak_log', rail='spruce_fence', steps='spruce_stairs',
    chimney='bricks', chimney_trapdoor='spruce_trapdoor', seat='spruce_stairs',
    table='spruce_slab', cellar_wall='bricks', cellar_base='bricks', cellar_slab='bricks',
    cellar_floor='spruce_planks', stair='spruce_stairs', stair_fill='bricks')


def build(c):
    bx0, bx1, bz0, bz1 = BODY
    cells = outline_cells([BODY])
    cel = basement(c, M)
    per, inner = shell(c, cells, M)
    # wall plate: a stripped-spruce log course on the wall head (corners keep their posts)
    for x in range(bx0 + 1, bx1):
        for z in (bz0, bz1):
            c.put(x, WALL_TOP, z, M['plate'], axis='x')
    for z in range(bz0 + 1, bz1):
        for x in (bx0, bx1):
            c.put(x, WALL_TOP, z, M['plate'], axis='z')
    # ---- partitions
    px = PARTITION_X
    for z in range(bz0 + 1, bz1):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(px, y, z, M['partition'])
    for x in range(bx0 + 1, px):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(x, y, BEDROOM_WALL_Z, M['partition'])
    for z in (MASTER_DOOR_Z, GUEST_DOOR_Z):
        door(c, px, z, '+x', M)
    # ---- windows (and spruce shutters on the front)
    for x in WINDOWS['front']:
        window(c, x, bz0, 'x', M)
        for dx in (-1, 1):
            for y in (FLOOR + 1, FLOOR + 2):
                c.put(x + dx, y, bz0 - 1, M['shutter'], open=True, facing='+z', half='bottom')
    for x in WINDOWS['back']:
        window(c, x, bz1, 'x', M)
    for z in WINDOWS['west']:
        window(c, bx0, z, 'z', M)
    for z in WINDOWS['east']:
        window(c, bx1, z, 'z', M)
    door(c, FRONT_DOOR_X, bz0, '-z', M)
    # ---- porch: deck, posts to the roof, railings, steps
    qx0, qx1, qz0, qz1 = PORCH
    for x in range(qx0, qx1 + 1):
        for z in range(qz0, qz1 + 1):
            c.put(x, 0, z, M['deck'])
    post_top = PORCH_EAVE_Y                              # posts run up into the porch eave row
    posts = {(x, qz0) for x in POSTS}
    for x, z in posts:
        for y in range(FLOOR, post_top + 1):
            c.put(x, y, z, M['porch_post'], axis='y')
    sx0, sx1, sz = STEPS
    for x in range(qx0, qx1 + 1):
        if (x, qz0) not in posts and not sx0 <= x <= sx1:
            c.put(x, FLOOR, qz0, M['rail'])
    for z in range(qz0 + 1, qz1 + 1):
        for x in (qx0, qx1):
            c.put(x, FLOOR, z, M['rail'])
    for x in range(sx0, sx1 + 1):
        c.put(x, 0, sz, M['steps'], facing='+z')
    # porch furniture: rocking chairs, a bench, potted flowers, lanterns
    for x in (4, 5):
        c.put(x, FLOOR, qz1, M['seat'], facing='+z')
    for x in (11, 12):
        c.put(x, FLOOR, qz1, M['seat'], facing='+z')
    for x, plant in ((6, 'red_tulip'), (9, 'orange_tulip')):
        c.put(x, FLOOR, qz0 + 1, 'flower_pot', plant=plant)
    porch_lamps = [(5, 4), (10, 4)]
    for x, z in porch_lamps:
        c.put(x, 4, z, 'lantern', hanging=True)
    # ---- roof: shallow half pitch, ridge on RIDGE_Z, porch under the front slope
    levels = {}
    for x in range(bx0, bx1 + 1):
        for z in range(qz0, bz1 + 2):
            levels[(x, z)] = (ROOF_LEVEL_TOP - abs(z - RIDGE_Z), None)
    tops = roof(c, levels, M, 'half', gable=per, keep=posts)
    # ---- hearth and chimney: brick breast in the partition, the stack through the ridge
    hx, hz = HEARTH
    for dz in (-1, 0, 1):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(hx, y, hz + dz, M['chimney'])
    for y in range(FLOOR, WALL_TOP + 1):
        c.put(hx - 1, y, hz, M['chimney'])               # back of the firebox
    c.put(hx, FLOOR, hz, 'campfire', lit=True, facing='+x')
    c.remove(hx, FLOOR + 1, hz)
    stack_top = tops[(hx, hz)] + 2
    chimney(c, hx, hz, FLOOR + 2, stack_top, M['chimney'], M['chimney_trapdoor'])
    # ---- bedrooms: master (one bed), guest room (two beds)
    beds = [(4, 8, 'red_bed', '-x'), (4, 11, 'blue_bed', '-x'), (4, 12, 'blue_bed', '-x')]
    for x, z, blk, f in beds:
        bed(c, x, z, blk, f)
    c.put(5, FLOOR, 9, 'lectern', facing='-x')           # the farm ledger in the master bedroom
    c.put(3, FLOOR, 7, 'bookshelf')
    c.put(3, FLOOR + 1, 7, 'bookshelf')
    c.put(5, FLOOR, 7, 'flower_pot', plant='blue_orchid')
    c.put(5, FLOOR, 12, 'loom', facing='-x')
    for x, z in ((4, 9), (3, 9)):
        c.put(x, FLOOR, z, 'red_carpet')
    c.put(5, FLOOR, 11, 'blue_carpet')
    # ---- great room: hearth seats, dining corner, kitchen run, entry
    for x, z in ((7, 10), (7, 9), (7, 11)):
        c.put(x, FLOOR, z, 'red_carpet')
    for x, z, f in ((8, 9, '+x'), (8, 11, '+x')):
        c.put(x, FLOOR, z, M['seat'], facing=f)
    for z in (8, 9):
        c.put(10, FLOOR, z, M['table'], half='top')
        c.put(9, FLOOR, z, M['seat'], facing='-x')
    c.put(10, FLOOR, 7, M['seat'], facing='-z')
    c.put(10, FLOOR, 10, M['seat'], facing='+z')
    c.put(10, FLOOR + 1, 8, 'candle', lit=True)
    c.put(10, FLOOR + 1, 9, 'cake')
    kitchen = [(7, 12, 'crafting_table', {}), (8, 12, 'cauldron', dict(level=3, fill='water')),
               (9, 12, 'smoker', dict(facing='-z', lit=True)),
               (10, 12, 'furnace', dict(facing='-z', lit=True))]
    for x, z, blk, kw in kitchen:
        c.put(x, FLOOR, z, blk, **kw)
    c.put(7, FLOOR, 7, M['seat'], facing='-z')           # boot bench by the door
    c.put(7, FLOOR + 2, 7, 'item_frame', wall='-z', item='hoe')
    c.put(9, FLOOR, 7, 'armor_stand', facing='+z')       # the farmer's kit
    c.put(12, FLOOR, 12, 'bookshelf')
    c.put(12, FLOOR + 1, 12, 'flower_pot', plant='red_tulip')
    lamps = [(8, 10), (9, 8), (4, 8), (4, 11), (8, 7)]
    for x, z in lamps:
        lantern(c, x, z)
    # ---- the cellar stair, its well and rail
    treads = stair(c, M)
    walk, holes = stair_well(treads)
    for x, z in sorted(set(walk) | set(holes)):
        c.put(x - 1, FLOOR, z, M['rail'])
    # ---- yard: the step row in front of the porch
    yard(c, [(x, USABLE[0]) for x in range(USABLE[0], USABLE[1] + 1)])
    return dict(
        name=NAME, title=TITLE, M=M, body=BODY, porch=PORCH, cells=cells, per=per,
        inner=inner, treads=treads, well=(walk, holes), landing=(STAIR_X, treads[-1][2] + 1),
        beds=beds, hearth=HEARTH, kitchen=kitchen, front_door=(FRONT_DOOR_X, bz0),
        posts=sorted(posts), steps=STEPS, ridge=max(tops.values()), tops=tops,
        stack_top=stack_top, porch_lamps=porch_lamps, cellar=cel,
        footprint=(bx0, bx1, PORCH[2] - 1, bz1))
