"""Farmhouse, CONCEPT C: "White farmhouse with a kitchen ell" (a PROPOSAL, an alternative
to the current farmhouse, which is unchanged; USER: "a modified two story instead of
ranch").

A story-and-a-half farmhouse: a front-gabled main block (9 wide, 9 deep) under a steep
full-pitch roof, with bedrooms in the roof storey, and a lower one-storey ell on the east
side holding the mudroom and the cellar stair. A covered porch runs the full width of the
main block's front, its shed roof sloping down from under the upstairs windows; a small
flower garden fills the corner in front of the ell. Downstairs: the parlour across the
front (entry, reading chairs, the farmer's kit), the keeping room across the back (the
hearth on the back wall, kitchen run, dining table), split by a straight stair that climbs
east along the middle of the house to a landing with a door to each bedroom: the master
bedroom over the parlour (one bed), the guest room over the keeping room (two beds, the
chimney breast). All storage in the basement (ranch_kit.basement), reached by the cellar
stair in the ell.

Materials: white-washed walls and gables (calcite) on a polished-granite plinth,
stripped-oak corner posts and a stripped-oak girt at the upper floor line, oak shutters,
a cherry-shingle roof (cherry stairs, cherry-plank ridge), oak floors, oak porch with
stripped-oak posts and oak railings, polished-granite chimney, calcite basement on an oak
floor.

Frame: the plot's (ranch_kit): x west -> east, z north (front, -z) -> south, y 0 the
yard's walking level. Inclusive ranges throughout.
"""
from ranch_kit import (FLOOR, WALL_TOP, CEILING, B, STAIR_X, HEADROOM, basement,  # noqa: F401
                       shell, outline_cells, window, door, bed, lantern, roof, stair,
                       stair_well, chimney, yard)
from castlekit import parts as P

NAME = 'concept_c'
TITLE = 'Concept C: white farmhouse with a kitchen ell'

# ---------------------------------------------------------------- dimensions (plot frame)
MAIN = (2, 10, 5, 13)        # PROPOSAL: main block walls x 2..10 (9 wide), z 5..13 (9 deep):
                             # 7 x 7 inside, two floors
ELL = (10, 13, 6, 13)        # PROPOSAL: one-storey ell, walls x 10..13 (shares x 10 with the main
                             # block), z 6..13: 2 x 6 inside (mudroom and the cellar stair)
PORCH = (2, 10, 2, 4)        # PROPOSAL: covered porch deck across the main block's front, 3 deep
STEPS = (5, 7)               # PROPOSAL: steps x 5..7 set into the deck's front row (z 2)
PORCH_POSTS = (2, 4, 8, 10)  # ESTIMATE: post columns on the porch's front edge (z 2)
PORCH_ROOF_Y = 4             # ESTIMATE: porch roof eave row at z 2 (3 clear rows over the deck);
                             # it climbs one row per row back to y 6 at z 4
GARDEN = (11, 13, 2, 5)      # PROPOSAL: flower garden in front of the ell
UP = 7                       # PROPOSAL: upper floor walking level: 4 clear rows downstairs (y 1..4),
                             # floor 2 thick (y 5 ceiling, y 6 floor; USER: floors 2 thick)
MAIN_ROOF0 = 8               # PROPOSAL: main roof eave level (level 0 on the side walls): a 1-row
                             # knee wall (y 7) upstairs, then the roof
ELL_ROOF0 = 5                # PROPOSAL: the ell's roof sits on its wall head (WALL_TOP 4)
GIRT_Y = 5                   # ESTIMATE: stripped-oak band at the upper floor line, outside
UP_STAIR_Z = 9               # PROPOSAL: the inside stair runs along the middle row z 9
UP_STAIR_X0 = 3              # PROPOSAL: its lowest tread at x 3, climbing +x to x 8 (6 treads),
                             # upper landing at x 9
BEDROOM_WALLS = (8, 10)      # PROPOSAL: upstairs partitions on z 8 and z 10 box the stair in
FRONT_DOOR = (6, 5)          # PROPOSAL: front door in the main block's front wall
ELL_DOOR = (10, 11)          # PROPOSAL: door from the keeping room into the ell (mudroom)
HEARTH = (6, 12)             # PROPOSAL: fireplace on the back wall, the stack through the ridge
WINDOWS = {                  # ESTIMATE: 1-wide windows, 2 rows tall
    'front': [4, 8],         # x on z 5, ground (y 2..3): parlour
    'front_up': [4, 8],      # x on z 5, upstairs (y 8..9): master bedroom
    'back': [4, 8],          # x on z 13, ground: keeping room
    'back_up': [4, 8],       # x on z 13, upstairs: guest room
    'west': [7, 11],         # z on x 2, ground: parlour, keeping room
    'ell_east': [8, 11],     # z on x 13
    'ell_front': [12],       # x on z 6
    'ell_back': [12],        # x on z 13
}

M = dict(                    # PROPOSAL: the material set (Concept C)
    base='polished_granite', wall='calcite', post='stripped_oak_log', plate='stripped_oak_log',
    partition='calcite', floor='oak_planks', ceiling='oak_planks', ceiling_slab='oak_planks',
    glass='glass_pane', door='dark_oak_door', gable='calcite', roof_stairs='cherry_stairs',
    roof_block='cherry_planks', shutter='oak_trapdoor', deck='oak_planks',
    porch_post='stripped_oak_log', porch_roof='cherry_stairs', rail='oak_fence',
    steps='oak_stairs', chimney='polished_granite', chimney_trapdoor='oak_trapdoor',
    seat='oak_stairs', table='oak_slab', cellar_wall='calcite', cellar_base='polished_granite',
    cellar_slab='calcite', cellar_floor='oak_planks', stair='cherry_stairs', stair_fill='calcite',
    up_stair='cherry_stairs', up_fill='cherry_planks')


def _main_levels():
    """Main roof: a steep full-pitch gable with the ridge along z (gable to the front),
    one row up per block across: level 0 on the side walls (x 2, x 10), the ridge on
    x 6; a 1-block eave over the west lane (x 1) and overhangs over the porch (z 4) and
    the back lane (z 14). The east eave stops at the wall: the ell's roof is there."""
    lv = {1: (-1, '+x'), 2: (0, '+x'), 3: (1, '+x'), 4: (2, '+x'), 5: (3, '+x'), 6: (4, None),
          7: (3, '-x'), 8: (2, '-x'), 9: (1, '-x'), 10: (0, '-x')}
    return {(x, z): lv[x] for x in lv for z in range(MAIN[2] - 1, MAIN[3] + 2)}


def _ell_levels():
    """Ell roof: a gable with the ridge along x (2 wide on z 9..10), its gable end to the
    east, eaves one block out at the front (z 5) and over the back lane (z 14)."""
    lv = {5: (-1, '+z'), 6: (0, '+z'), 7: (1, '+z'), 8: (2, '+z'), 9: (3, None), 10: (3, None),
          11: (2, '-z'), 12: (1, '-z'), 13: (0, '-z'), 14: (-1, '-z')}
    return {(x, z): lv[z] for x in range(ELL[0] + 1, ELL[1] + 1) for z in lv}


def up_treads():
    """The inside stair, lowest tread first: (x, y, z), climbing +x from FLOOR to UP."""
    return [(UP_STAIR_X0 + k, FLOOR + k, UP_STAIR_Z) for k in range(UP - FLOOR)]


def build(c):
    main = outline_cells([MAIN])
    ell = outline_cells([ELL])
    cel = basement(c, M)
    per_m, inner_m = shell(c, main, M)
    per_e, inner_e = shell(c, ell, M)
    mx0, mx1, mz0, mz1 = MAIN
    ex0, ex1, ez0, ez1 = ELL
    # ---- the upper floor: the ceiling (y 5) is its lower row, oak boards on top (y 6)
    for x, z in inner_m:
        c.put(x, UP - 1, z, M['floor'])
    # ---- roofs (gable walls filled up to them), then the band, posts and plates
    tops = roof(c, _main_levels(), M, 'full', base=MAIN_ROOF0, gable=per_m)
    tops.update(roof(c, _ell_levels(), M, 'full', base=ELL_ROOF0, gable=per_e - per_m))
    for x, z in per_m:
        c.put(x, GIRT_Y, z, M['plate'], axis='x' if z in (mz0, mz1) else 'z')
    for x, z in ((mx0, mz0), (mx1, mz0), (mx0, mz1), (mx1, mz1)):
        for y in range(FLOOR, UP + 1):
            c.put(x, y, z, M['post'], axis='y')
    for x, z in per_e - per_m:
        if (x, z) not in ((ex1, ez0), (ex1, ez1)):
            c.put(x, WALL_TOP, z, M['plate'], axis='x' if z in (ez0, ez1) else 'z')
    # ---- doors
    door(c, *FRONT_DOOR, '-z', M)
    door(c, *ELL_DOOR, '+x', M)
    # ---- windows (oak shutters on the front ones downstairs)
    wins = ([(x, mz0, FLOOR + 1) for x in WINDOWS['front']]
            + [(x, mz0, UP + 1) for x in WINDOWS['front_up']]
            + [(x, mz1, FLOOR + 1) for x in WINDOWS['back']]
            + [(x, mz1, UP + 1) for x in WINDOWS['back_up']]
            + [(mx0, z, FLOOR + 1) for z in WINDOWS['west']]
            + [(ex1, z, FLOOR + 1) for z in WINDOWS['ell_east']]
            + [(x, ez0, FLOOR + 1) for x in WINDOWS['ell_front']]
            + [(x, ez1, FLOOR + 1) for x in WINDOWS['ell_back']])
    for x, z, y in wins:
        window(c, x, z, None, M, y=y)
    for x in WINDOWS['front']:                          # (upstairs the roof overhang is there)
        for dx in (-1, 1):
            for y in (FLOOR + 1, FLOOR + 2):
                c.put(x + dx, y, mz0 - 1, M['shutter'], open=True, facing='+z', half='bottom')
    # ---- porch: deck, steps set into its front row, posts, railings, a sloping cherry roof
    qx0, qx1, qz0, qz1 = PORCH
    s0, s1 = STEPS
    for x in range(qx0, qx1 + 1):
        for z in range(qz0, qz1 + 1):
            c.put(x, 0, z, M['deck'])
    for x in range(s0, s1 + 1):
        c.put(x, 0, qz0, M['steps'], facing='+z')
    posts = [(x, qz0) for x in PORCH_POSTS]
    for x, z in posts:
        for y in range(FLOOR, PORCH_ROOF_Y):
            c.put(x, y, z, M['porch_post'], axis='y')
    for x in range(qx0, qx1 + 1):
        if (x, qz0) not in posts and not s0 <= x <= s1:
            c.put(x, FLOOR, qz0, M['rail'])
    for z in range(qz0 + 1, qz1 + 1):
        for x in (qx0, qx1):
            c.put(x, FLOOR, z, M['rail'])
    for x in range(qx0, qx1 + 1):
        for k, z in enumerate(range(qz0, qz1 + 1)):
            c.put(x, PORCH_ROOF_Y + k, z, M['porch_roof'], facing='+z')
    for x in (3, 9):                                    # rocking chairs, potted flowers
        c.put(x, FLOOR, qz1, M['seat'], facing='+z')
    for x, plant in ((4, 'red_tulip'), (8, 'pink_tulip')):
        c.put(x, FLOOR, qz0 + 1, 'flower_pot', plant=plant)
    porch_lamps = [(4, 3), (8, 3)]
    for x, z in porch_lamps:
        c.put(x, PORCH_ROOF_Y, z, 'lantern', hanging=True)
    # ---- garden in front of the ell: flower beds, a path, a bench and a lantern post
    gx0, gx1, gz0, gz1 = GARDEN
    yard(c, [(x, z) for x in range(gx0, gx1 + 1) for z in range(gz0, gz1 + 1)])
    for z in range(gz0, gz1 + 1):
        c.put(gx0, -1, z, 'dirt_path')
    flowers = {(12, 2): 'allium', (13, 2): 'pink_tulip', (12, 4): 'oxeye_daisy',
               (13, 4): 'azure_bluet', (12, 5): 'white_tulip', (13, 5): 'pink_tulip'}
    for (x, z), f in flowers.items():
        c.put(x, 0, z, f)
    c.put(13, 0, 3, 'oak_fence')
    c.put(13, 1, 3, 'lantern')
    c.put(12, 0, 3, M['seat'], facing='+x')
    # ---- the inside stair: 6 treads up the middle of the house, solid under every step
    P.stair_flight(c, UP_STAIR_Z, UP_STAIR_Z, UP_STAIR_X0, FLOOR, UP, '+x', step=M['up_stair'],
                   fill=M['up_fill'], headroom=HEADROOM)
    ut = up_treads()
    up_landing = (ut[-1][0] + 1, UP_STAIR_Z)
    # upstairs: partitions on z 8 and z 10 box the stair in; a door from the landing to each room
    for wz in BEDROOM_WALLS:
        for x in range(mx0 + 1, up_landing[0]):
            for y in range(UP, 20):
                if c.get(x, y, wz) is not None:
                    break
                c.put(x, y, wz, M['partition'])
    for y in range(UP, UP + 2):                         # the dead cell west of the flight's top
        c.put(mx0 + 1, y, UP_STAIR_Z, M['partition'])
    lx, lz = up_landing
    door(c, lx, BEDROOM_WALLS[0], '-z', M, y=UP)
    door(c, lx, BEDROOM_WALLS[1], '+z', M, y=UP)
    # ---- hearth on the back wall (keeping room), the stack up through the guest room and ridge
    hx, hz = HEARTH
    for dx in (-1, 0, 1):
        for y in range(FLOOR, WALL_TOP + 1):
            c.put(hx + dx, y, hz, M['chimney'])
    c.put(hx, FLOOR, hz, 'campfire', lit=True, facing='-z')
    c.remove(hx, FLOOR + 1, hz)
    stack_top = tops[(hx, hz)] + 2
    chimney(c, hx, hz, FLOOR + 2, stack_top, M['chimney'], M['chimney_trapdoor'])
    # ---- parlour (front, downstairs)
    for x, z in ((4, 7), (5, 7)):
        c.put(x, FLOOR, z, 'red_carpet')
    c.put(3, FLOOR, 7, M['seat'], facing='-x')            # reading chairs round a candle table
    c.put(4, FLOOR, 6, M['table'], half='top')
    c.put(4, FLOOR + 1, 6, 'candle', lit=True)
    c.put(5, FLOOR, 6, M['seat'], facing='+x')
    c.put(3, FLOOR, 6, 'bookshelf')
    c.put(3, FLOOR + 1, 6, 'flower_pot', plant='blue_orchid')
    c.put(8, FLOOR, 6, M['seat'], facing='-z')            # boot bench by the door
    c.put(7, FLOOR + 2, 6, 'item_frame', wall='-z', item='hoe')
    c.put(9, FLOOR, 7, 'armor_stand', facing='-x')        # the farmer's kit
    c.put(9, FLOOR, 6, 'flower_pot', plant='red_tulip')
    # ---- keeping room (back, downstairs): hearth, kitchen run, dining table
    kitchen = [(3, 12, 'cauldron', dict(level=3, fill='water')), (4, 12, 'crafting_table', {}),
               (8, 12, 'smoker', dict(facing='-z', lit=True)),
               (9, 12, 'furnace', dict(facing='-z', lit=True))]
    for x, z, blk, kw in kitchen:
        c.put(x, FLOOR, z, blk, **kw)
    for x in (5, 6, 7):
        c.put(x, FLOOR, 11, 'red_carpet')
    c.put(5, FLOOR, 11, M['seat'], facing='+x')
    c.put(7, FLOOR, 11, M['seat'], facing='-x')
    for x in (3, 4):
        c.put(x, FLOOR, 10, M['table'], half='top')
    c.put(3, FLOOR, 11, M['seat'], facing='+z')
    c.put(4, FLOOR, 11, M['seat'], facing='+z')
    c.put(3, FLOOR + 1, 10, 'cake')
    c.put(4, FLOOR + 1, 10, 'candle', lit=True)
    lamps = [(6, 7), (4, 11), (8, 11), (9, 9)]
    for x, z in lamps:
        lantern(c, x, z)
    # ---- the ell: mudroom with the cellar stair, its well railed
    treads = stair(c, M)
    walk, holes = stair_well(treads)
    for x, z in sorted(set(walk) | set(holes)):
        if (x, z) in inner_e:
            c.put(x - 1, FLOOR, z, M['rail'])
    c.put(12, FLOOR, 12, M['seat'], facing='+z')          # bench and coat pegs
    c.put(11, FLOOR + 2, 12, 'item_frame', wall='+z', item='shears')
    lantern(c, 11, 11)
    # ---- upstairs: master bedroom over the parlour, guest room over the keeping room
    beds = [(5, 7, 'red_bed', '-z'), (4, 11, 'blue_bed', '+z'), (8, 11, 'blue_bed', '+z')]
    for x, z, blk, f in beds:
        bed(c, x, z, blk, f, y=UP)
    c.put(4, UP, 6, M['table'], half='top')
    c.put(4, UP + 1, 6, 'candle', lit=True)
    c.put(7, UP, 6, 'lectern', facing='+z')               # the farm ledger
    c.put(8, UP, 6, 'loom', facing='+z')
    for x in (6, 7, 8):
        c.put(x, UP, 7, 'red_carpet')
    c.put(5, UP, 12, M['table'], half='top')
    c.put(5, UP + 1, 12, 'candle', lit=True)
    c.put(7, UP, 12, 'flower_pot', plant='orange_tulip')
    for x in (5, 6, 7):
        c.put(x, UP, 11, 'blue_carpet')
    up_lamps = [(6, 7), (6, 11)]
    for x, z in up_lamps:
        c.put(x, tops[(x, z)] - 2, z, 'lantern', hanging=True)
    return dict(
        name=NAME, title=TITLE, M=M, main=MAIN, ell=ELL, porch=PORCH, cells=main | ell,
        per=per_m | per_e, inner=inner_m | inner_e, treads=treads, well=(walk, holes),
        landing=(STAIR_X, treads[-1][2] + 1), up_treads=ut, up_landing=up_landing,
        beds=beds, hearth=HEARTH, kitchen=kitchen, front_door=FRONT_DOOR,
        ridge=max(tops.values()), tops=tops, stack_top=stack_top, porch_lamps=porch_lamps,
        posts=posts, cellar=cel, up=UP, footprint=(MAIN[0], ELL[1], PORCH[2], MAIN[3]))
