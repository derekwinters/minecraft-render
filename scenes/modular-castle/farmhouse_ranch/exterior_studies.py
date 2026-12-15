"""Farmhouse EXTERIOR studies: four "modified two-storey" farmhouses (PROPOSALS; USER: "Can
we try a modified two story instead of ranch?", "Start with only the exterior. Show me a
few designs.", "Consider a smaller footprint too ... A little grass around the house ...
try first for single plot.", "Brick house should be brick structure and different roof,
not a brick roof.").

All four fit the farmhouse's single plot (wards/farmhouse_plot.json, 16 x 16, 2-block
lane border, usable 12 x 12): every wall, porch deck and post sits in the 8 x 8 box
x 4..11, z 4..11 (exterior_kit.HOUSE_BOX), leaving a ring of at least 2 grass blocks on
every side (only eaves, porch steps and the path reach into it; design 2's portico posts
stand one block out, leaving one grass row plus the path in front of the portico). The
current farmhouse fills the whole 12 x 12.

    1  Dormer cottage      1.5 storeys, two front dormers, full-width front porch;
                           spruce board-and-batten, birch trim, dark-oak roof.
    2  Brick gable-front   two storeys gable-to-the-road, one-storey side wing, small
                           portico; red brick walls and structure, calcite trim,
                           spruce-shingle roof (not brick).
    3  Saltbox             two storeys in front, a long lean-to roof down to one storey
                           at the back, wraparound corner porch; white walls, green
                           (oxidised-copper) shutters, mangrove roof, central brick chimney.
    4  Cross-gable T       two storeys, a front-gabled wing crossing the main block,
                           side porch in the corner; mud-brick ground storey, oak timber
                           upper storey, dark-oak frame, acacia roof.

Exterior only: the shells are hollow (a floor at y 0 inside), no rooms, no basement.
Frame: the plot's (exterior_kit): x west -> east, z north (front, -z) -> south, y 0 the
yard's walking level (grass blocks at y -1). Inclusive ranges throughout.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from exterior_kit import (FLOOR, box_walls, rect_cells, band, sym_profile,  # noqa: E402
                          roof, fill_under, window, door, path, plants, chimney)

F = FLOOR                    # ESTIMATE: ground floor one step above the yard (y 1)
STOREY_TOP = 4               # USER (style): 4 clear rows per storey -> ground-storey rows y 1..4
UPPER_BAND = 5               # ESTIMATE: the upper floor line (2-thick floor, y 5..6 inside)
TWO_STOREY_TOP = 9           # ESTIMATE: wall head of a full second storey (rows y 6..9)

# =============================================================== 1  Dormer cottage
D1_BODY = (4, 11, 6, 11)     # PROPOSAL: 8 wide x 6 deep (x 4..11, z 6..11)
D1_WALL_TOP = 7              # PROPOSAL: ground storey y 1..4, girt y 5, 2-row knee wall y 6..7
D1_GIRT_Y = 5                # PROPOSAL: stripped-spruce girt at the upper floor line
D1_ROOF_BASE = 7             # PROPOSAL: front/back eave stairs at y 7 (one block out), 45 degrees
                             # up to a 2-wide ridge at y 10 (top y 11)
D1_GABLE_OH = 1              # PROPOSAL: roof runs 1 past each gable wall
D1_DORMERS = (4, 9)          # PROPOSAL: two 3-wide gabled dormers, cheeks at x 4..6 and x 9..11
                             # (windows over the ground-floor windows),
                             # their faces on the eave line (z 5), standing on the porch roof
D1_DORMER_WIN_Y = 7          # PROPOSAL: dormer windows y 7..8
D1_PORCH = (4, 11, 4, 5)     # PROPOSAL: full-width front porch, 2 deep
D1_PORCH_POSTS = (4, 6, 9, 11)   # PROPOSAL: posts on the porch front (z 4), flanking the steps
D1_PORCH_EAVE = 4            # PROPOSAL: shed porch roof, eave y 4 at z 4, y 5 at z 5 (3 clear rows)
D1_DOOR_X = 8                # PROPOSAL: front door (z 6), steps at x 7..8 (z 3)
D1_STEPS = (7, 8)
D1_WIN_FRONT = (5, 10)       # PROPOSAL: ground-floor front windows (x)
D1_WIN_SIDE = (8, 9)         # PROPOSAL: side windows (z), ground floor and knee wall
D1_WIN_BACK = (5, 7, 10)     # PROPOSAL: back windows (x), ground floor
D1_BACK_DOOR_X = 8           # PROPOSAL: back door (z 11)
D1_CHIMNEY = (9, 9)          # PROPOSAL: inside chimney stack through the back slope
D1_BATTEN_EVERY = 2          # PROPOSAL: a batten (stripped spruce) every 2nd column
D1_PALETTE = dict(           # PROPOSAL (the baseline; USER liked it as "design 1"): spruce
                             # board-and-batten, birch porch, dark-oak roof. Every material of
                             # design 1 comes from a palette like this one (cottage_palettes.py
                             # holds the colour options); d1_materials() expands it.
    walls='spruce_planks',                 # boards between the battens, gables, dormer cheeks
    battens='stripped_spruce_log',         # a batten every D1_BATTEN_EVERY columns
    plinth='mud_bricks',                   # the one-step base course (y 0)
    trim='stripped_spruce_log',            # corner posts and the girt at the upper floor
    roof=('dark_oak_stairs', 'dark_oak_planks', 'dark_oak_slab'),   # stairs, ridge, dormer cap
    porch_roof='dark_oak_stairs',
    porch_deck='birch_planks',
    posts='oak_fence',                     # porch posts: stacked fence blocks (USER: "fence
                                           # posts stacked for the porch instead of stripped logs";
                                           # oak to match the oak railings, USER: "Original porch
                                           # posts should match its other color")
    railings='oak_fence',                  # porch rails and the picket fence along the lane
    steps='oak_stairs',                    # porch steps and the two rockers
    shutters='oak_trapdoor',
    door='dark_oak_door',
    window_frame='oak_slab',               # sills under the ground-floor windows
    chimney='bricks',
    chimney_cap='dark_oak_trapdoor',
    glass='glass_pane',
    floor='oak_planks')


def d1_materials(P):
    """Palette (D1_PALETTE keys) -> the material dict M design1() and the kit read."""
    stairs, block, slab = P['roof']
    return dict(base=P['plinth'], wall=P['walls'], batten=P['battens'], post=P['trim'],
                girt=P['trim'], gable=P['walls'], roof_stairs=stairs, roof_block=block,
                roof_slab=slab, glass=P['glass'], shutter=P['shutters'], door=P['door'],
                sill=P['window_frame'], deck=P['porch_deck'], porch_post=P['posts'],
                rail=P['railings'], steps=P['steps'], porch_roof=P['porch_roof'],
                chimney=P['chimney'], chimney_trapdoor=P['chimney_cap'], floor=P['floor'])


D1_M = d1_materials(D1_PALETTE)
D1_TITLE = 'Design 1: dormer cottage (1.5 storeys)'
D1_MATERIALS = 'Spruce board-and-batten, birch deck, oak porch fence, dark-oak roof'


def design1(c, palette=None, title=D1_TITLE, materials=D1_MATERIALS, fence=None):
    """Design 1 in a palette (D1_PALETTE keys; None = the baseline). fence: the lane picket
    (default: the palette's railings)."""
    M = d1_materials(palette) if palette else D1_M
    x0, x1, z0, z1 = D1_BODY
    walls = box_walls(c, M, D1_BODY, D1_WALL_TOP)
    for x, z in walls:                                   # board-and-batten: battens on even
        on_x = z in (z0, z1)                             # columns, boards between
        k = x if on_x else z
        if (x, z) not in {(x0, z0), (x1, z0), (x0, z1), (x1, z1)} and k % D1_BATTEN_EVERY == 0:
            for y in range(1, D1_WALL_TOP + 1):
                c.put(x, y, z, M['batten'], axis='y')
    band(c, walls, D1_GIRT_Y, M['girt'], lambda x, z: 'x' if z in (z0, z1) else 'z')
    tops = {}
    roof(c, M, 'x', (x0 - D1_GABLE_OH, x1 + D1_GABLE_OH), sym_profile(z0 - 1, z1 + 1),
         D1_ROOF_BASE, tops)
    fill_under(c, [(x, z) for x, z in walls if x in (x0, x1)], D1_WALL_TOP + 1, tops, M['gable'])
    # ---- dormers: pushed forward to the eave line (z 5), cheeks and a window, a pointed
    # little gable roof; they stand on the porch roof
    fz = z0 - 1
    for dx in D1_DORMERS:
        mid = dx + 1
        for z in range(fz, z0 + 2):                      # open the main roof behind the face
            for x in range(dx, dx + 3):
                c.remove(x, tops[(x, z)], z)
                tops.pop((x, z))
        for z in range(fz, z0 + 2):
            for x in (dx, dx + 2):
                for y in range(D1_DORMER_WIN_Y - 1 if z == fz else D1_WALL_TOP + 1,
                               D1_ROOF_BASE + 2):
                    c.put(x, y, z, M['gable'])
        c.put(mid, D1_DORMER_WIN_Y - 1, fz, M['gable'])
        for y in range(D1_DORMER_WIN_Y, D1_DORMER_WIN_Y + 2):
            c.put(mid, y, fz, M['glass'])
        for z in range(fz - 1, z0 + 2):
            y = D1_ROOF_BASE + 2
            c.put(dx, y, z, M['roof_stairs'], facing='+x')
            c.put(mid, y, z, M['roof_block'])
            c.put(mid, y + 1, z, M['roof_slab'])
            c.put(dx + 2, y, z, M['roof_stairs'], facing='-x')
            for x in (dx, mid, dx + 2):
                tops[(x, z)] = y
        c.put(mid, D1_ROOF_BASE + 2, fz, M['gable'])     # a board gable over the window
    # ---- openings
    door(c, M, D1_DOOR_X, z0, '-z')
    for x in D1_WIN_FRONT:
        window(c, M, x, z0, F + 1, '-z', sill=True)
    for z in D1_WIN_SIDE:
        for wx, face in ((x0, '-x'), (x1, '+x')):
            window(c, M, wx, z, F + 1, face, shutters=False, sill=True)
            window(c, M, wx, z, D1_GIRT_Y + 1, face, shutters=False)
    for x in D1_WIN_BACK:
        window(c, M, x, z1, F + 1, '+z', shutters=False, sill=True)
    door(c, M, D1_BACK_DOOR_X, z1, '+z')
    # ---- porch: deck, posts, rails, shed roof, steps
    px0, px1, pz0, pz1 = D1_PORCH
    for x, z in rect_cells(*D1_PORCH):
        c.put(x, 0, z, M['deck'])
    post_kw = {} if M['porch_post'].endswith('_fence') else dict(axis='y')
    for x in D1_PORCH_POSTS:                             # a stack of fences (or a log column)
        for y in range(1, D1_PORCH_EAVE):
            c.put(x, y, pz0, M['porch_post'], **post_kw)
    for x in range(px0, px1 + 1):
        if x not in D1_PORCH_POSTS and x not in D1_STEPS:
            c.put(x, F, pz0, M['rail'])
    for x in (px0, px1):
        c.put(x, F, pz1, M['rail'])
    for x in range(px0 - 1, px1 + 2):
        for k, z in enumerate(range(pz0, pz1 + 1)):
            c.put(x, D1_PORCH_EAVE + k, z, M['porch_roof'], facing='+z')
    for x in D1_STEPS:
        c.put(x, 0, pz0 - 1, M['steps'], facing='+z')
    for x in (5, 10):
        c.put(x, D1_PORCH_EAVE - 1, pz1, 'lantern', hanging=True)
    c.put(5, F, pz1, M['steps'], facing='+z')            # a rocker each side of the door
    c.put(10, F, pz1, M['steps'], facing='+z')
    # ---- chimney
    hx, hz = D1_CHIMNEY
    stack_top = tops[(hx, hz)] + 3
    chimney(c, hx, hz, 1, stack_top, M['chimney'], M['chimney_trapdoor'])
    # ---- yard: path, flower beds along the porch, two bushes, a picket by the path
    path(c, [(x, z) for x in D1_STEPS for z in range(2, 3)])
    plants(c, {(4, 3): 'oak_leaves', (11, 3): 'oak_leaves', (5, 3): 'red_tulip',
               (6, 3): 'oxeye_daisy', (9, 3): 'oxeye_daisy', (10, 3): 'red_tulip',
               (3, 7): 'azure_bluet', (3, 10): 'cornflower', (12, 7): 'poppy',
               (12, 12): 'oak_leaves', (3, 12): 'oak_leaves'})
    plants(c, {(x, 2): fence or M['rail'] for x in (3, 4, 5, 6, 9, 10, 11, 12)})
    return dict(title=title, materials=materials, M=M, tops=tops,
                body=(x1 - x0 + 1, z1 - z0 + 1), porch=f'front porch {px1 - px0 + 1} x {pz1 - pz0 + 1}',
                extent=(px0, px1, pz0, z1), ridge=max(tops.values()), stack_top=stack_top,
                chimney=D1_CHIMNEY, door=(D1_DOOR_X, z0), storeys='1.5 storeys')


# =============================================================== 2  Brick gable-front
D2_MAIN = (4, 8, 5, 11)      # PROPOSAL: main block 5 wide x 7 deep, two storeys, gable to the front
D2_WING = (8, 11, 7, 11)     # PROPOSAL: one-storey side wing on the east, 4 wide (shares x 8) x 5 deep
D2_WALL_TOP = TWO_STOREY_TOP  # PROPOSAL: main wall head y 9 (two storeys)
D2_WING_TOP = STOREY_TOP     # PROPOSAL: wing wall head y 4 (one storey)
D2_BAND_Y = UPPER_BAND       # PROPOSAL: the upper floor line (a header course of brick)
D2_ROOF_BASE = 9             # PROPOSAL: main eaves at y 9 (x 3 and x 9), ridge block y 12 on x 6
D2_WING_ROOF_BASE = 4        # PROPOSAL: wing eaves at y 4 (z 6 and z 12), ridge y 7 on z 9
D2_PORTICO = (5, 7, 3, 4)    # PROPOSAL: small gabled portico over the door: 3 wide, 2 deep (its
                             # posts on z 3, one block into the front grass)
D2_PORTICO_ROOF_Y = 4        # PROPOSAL: its roof (3 clear rows over the deck)
D2_DOOR = (6, 5)             # PROPOSAL: front door, centred in the gable front
D2_WIN_FRONT = (5, 7)        # PROPOSAL: front windows (x), upstairs (y 6..7); downstairs the
                             # portico posts stand there, so the ground floor shows only the door
D2_WIN_SIDE = (7, 10)        # PROPOSAL: west-side windows (z), both floors
D2_WIN_BACK = (5, 7)         # PROPOSAL: back windows (x), both floors
D2_WING_WIN = dict(front=(10,), east=(9,), back=(10,))   # PROPOSAL
D2_WING_DOOR = (11, 10)      # PROPOSAL: side door in the wing's east end
D2_CHIMNEY = (6, 10)         # PROPOSAL: brick stack on the ridge, at the back
D2_M = dict(                 # PROPOSAL: red brick walls and structure, calcite trim, spruce roof
    base='bricks', wall='bricks', post='bricks', gable='bricks', band='calcite', course='bricks',
    lintel='calcite', sill='brick_slab', roof_stairs='spruce_stairs', roof_block='spruce_planks',
    glass='glass_pane', shutter='dark_oak_trapdoor', door='dark_oak_door',
    deck='spruce_planks', porch_post='stripped_birch_log', steps='brick_stairs',
    chimney='bricks', chimney_trapdoor='spruce_trapdoor', floor='oak_planks')
D2_TITLE = 'Design 2: brick gable-front with a side wing'
D2_MATERIALS = 'Red brick walls and structure, calcite trim, spruce roof'


def design2(c):
    M = D2_M
    x0, x1, z0, z1 = D2_MAIN
    wx0, wx1, wz0, wz1 = D2_WING
    box_walls(c, M, D2_WING, D2_WING_TOP)
    main = box_walls(c, M, D2_MAIN, D2_WALL_TOP)
    band(c, main, D2_BAND_Y, M['course'])
    tops = {}
    roof(c, M, 'x', (wx0 + 1, wx1 + 1), sym_profile(wz0 - 1, wz1 + 1), D2_WING_ROOF_BASE, tops)
    fill_under(c, [(wx1, z) for z in range(wz0, wz1 + 1)], D2_WING_TOP + 1, tops, M['gable'])
    roof(c, M, 'z', (z0 - 1, z1 + 1), sym_profile(x0 - 1, x1 + 1), D2_ROOF_BASE, tops)
    fill_under(c, [(x, z) for x, z in main if z in (z0, z1)], D2_WALL_TOP + 1, tops, M['gable'])
    # ---- openings (calcite lintels and brick sills)
    door(c, M, *D2_DOOR, '-z')
    c.put(D2_DOOR[0], F + 2, z0, M['lintel'])
    for x in D2_WIN_FRONT:
        window(c, M, x, z0, D2_BAND_Y + 1, '-z', lintel=True, sill=True)
    mid = (x0 + x1) // 2
    c.put(mid, D2_WALL_TOP + 1, z0, M['glass'])           # attic light in the front gable
    c.put(mid, D2_WALL_TOP + 2, z0, M['lintel'])
    for z in D2_WIN_SIDE:
        window(c, M, x0, z, F + 1, '-x', lintel=True, sill=True)
        window(c, M, x0, z, D2_BAND_Y + 1, '-x', lintel=True, sill=True)
    for x in D2_WIN_BACK:
        window(c, M, x, z1, F + 1, '+z', shutters=False, lintel=True, sill=True)
        window(c, M, x, z1, D2_BAND_Y + 1, '+z', shutters=False, lintel=True, sill=True)
    for z in (wz0 + 2, wz0 + 3):                         # east wall of the main block over the wing
        window(c, M, x1, z, D2_BAND_Y + 1, '+x', shutters=False, lintel=True, sill=True)
    for x in D2_WING_WIN['front']:
        window(c, M, x, wz0, F + 1, '-z', lintel=True, sill=True)
    for z in D2_WING_WIN['east']:
        window(c, M, wx1, z, F + 1, '+x', shutters=False, lintel=True, sill=True)
    for x in D2_WING_WIN['back']:
        window(c, M, x, wz1, F + 1, '+z', shutters=False, lintel=True, sill=True)
    door(c, M, *D2_WING_DOOR, '+x')
    c.put(D2_WING_DOOR[0], F + 2, D2_WING_DOOR[1], M['lintel'])
    c.put(wx1 + 1, 0, D2_WING_DOOR[1], M['steps'], facing='-x')
    # ---- portico: deck, two posts, a small gable roof with a calcite pediment
    px0, px1, pz0, pz1 = D2_PORTICO
    for x in range(px0, px1 + 1):
        c.put(x, 0, pz1, M['deck'])
    c.put(D2_DOOR[0], 0, pz0, M['steps'], facing='+z')
    for x in (px0, px1):
        c.put(x, 0, pz0, M['base'])
        for y in range(1, D2_PORTICO_ROOF_Y):
            c.put(x, y, pz0, M['porch_post'], axis='y')
    for z in range(pz0 - 1, pz1 + 1):
        c.put(px0 - 1, D2_PORTICO_ROOF_Y - 1, z, M['roof_stairs'], facing='+x')
        c.put(px0, D2_PORTICO_ROOF_Y, z, M['roof_stairs'], facing='+x')
        c.put(px0 + 1, D2_PORTICO_ROOF_Y + 1, z, M['roof_block'])
        c.put(px1, D2_PORTICO_ROOF_Y, z, M['roof_stairs'], facing='-x')
        c.put(px1 + 1, D2_PORTICO_ROOF_Y - 1, z, M['roof_stairs'], facing='-x')
        c.put(px0 + 1, D2_PORTICO_ROOF_Y, z, M['band'])
    c.put(px0 + 1, D2_PORTICO_ROOF_Y - 1, pz1, 'lantern', hanging=True)
    # ---- chimney
    hx, hz = D2_CHIMNEY
    stack_top = tops[(hx, hz)] + 3
    chimney(c, hx, hz, 1, stack_top, M['chimney'], M['chimney_trapdoor'])
    # ---- yard: brick-edged path, flower beds by the portico, bushes, low fence to the wing
    path(c, [(D2_DOOR[0], z) for z in (2,)])
    path(c, [(x, z) for x in (12,) for z in range(9, 12)], 'dirt_path')
    plants(c, {(4, 3): 'pink_tulip', (4, 4): 'allium', (8, 3): 'pink_tulip', (8, 4): 'allium',
               (3, 5): 'oak_leaves', (3, 11): 'oak_leaves', (12, 6): 'oak_leaves',
               (9, 5): 'white_tulip', (10, 5): 'red_tulip', (11, 5): 'white_tulip',
               (12, 12): 'oak_leaves'})
    plants(c, {(x, 2): 'oak_fence' for x in (3, 4, 5, 7, 8, 9)})
    return dict(title=D2_TITLE, materials=D2_MATERIALS, M=M, tops=tops,
                body=(wx1 - x0 + 1, z1 - z0 + 1), porch=f'portico {px1 - px0 + 1} x {pz1 - pz0 + 1}',
                extent=(x0, wx1, pz0, z1), ridge=max(tops.values()), stack_top=stack_top,
                chimney=D2_CHIMNEY, door=D2_DOOR, storeys='2 storeys + 1-storey wing',
                body_note=f'main {x1 - x0 + 1} x {z1 - z0 + 1}, wing {wx1 - x1} x {wz1 - wz0 + 1}')


# =============================================================== 3  Saltbox
D3_BODY = (6, 11, 6, 11)     # PROPOSAL: 6 wide x 6 deep (x 6..11, z 6..11)
D3_FRONT_TOP = 9             # PROPOSAL: front wall head y 9 (two storeys: y 1..4, floor y 5, y 6..9)
D3_RIDGE_Z = 7               # PROPOSAL: ridge one block behind the front wall: short front slope,
                             # long back slope (the saltbox)
D3_ROOF_BASE = 9             # PROPOSAL: front eave stair at y 9 (z 5); ridge block y 11 (z 7);
                             # back slope down to the back eave y 6 (z 12): back wall head y 6
D3_GABLE_OH = 1              # PROPOSAL: roof 1 past each gable
D3_BAND_Y = UPPER_BAND       # PROPOSAL: spruce girt at the upper floor
D3_PORCH_FRONT = (4, 11, 4, 5)   # PROPOSAL: wraparound porch, front run 2 deep
D3_PORCH_SIDE = (4, 5, 4, 10)    # PROPOSAL: and the west run 2 wide, back to z 10
D3_PORCH_EAVE = 4            # PROPOSAL: hipped porch roof, eave y 4, y 5 against the walls
D3_PORCH_POSTS = [(4, 4), (8, 4), (11, 4), (4, 7), (4, 10)]   # PROPOSAL
D3_DOOR = (9, 6)             # PROPOSAL: front door
D3_SIDE_DOOR = (6, 9)        # PROPOSAL: kitchen door off the side porch
D3_STEPS = [(9, 3), (3, 7)]  # PROPOSAL: steps to the front and to the side run
D3_WIN_FRONT = dict(ground=(7,), up=(7, 10))  # PROPOSAL (x), ground floor / upstairs
D3_WIN_FRONT_WIDE = 10       # PROPOSAL: one ground window east of the door
D3_WIN_SIDE = (7,)           # PROPOSAL: (z) on both sides, ground floor; plus upstairs
D3_WIN_BACK = (8, 10)        # PROPOSAL: lean-to windows (x), ground floor
D3_CHIMNEY = (8, 9)          # PROPOSAL: central brick chimney, 2 wide (x 8..9) on the ridge z 7
D3_M = dict(                 # PROPOSAL: white walls, green shutters, mangrove roof
    base='bricks', wall='white_concrete', post='stripped_spruce_log', gable='white_concrete',
    band='stripped_spruce_log', roof_stairs='mangrove_stairs', roof_block='mangrove_planks',
    glass='glass_pane', shutter='oxidized_copper_trapdoor', door='dark_oak_door',
    sill='spruce_slab', deck='spruce_planks', porch_post='stripped_spruce_log',
    rail='spruce_fence', steps='spruce_stairs', porch_roof='mangrove_stairs',
    chimney='bricks', chimney_trapdoor='spruce_trapdoor', floor='oak_planks')
D3_TITLE = 'Design 3: saltbox with a wraparound porch'
D3_MATERIALS = 'White walls, green shutters, spruce trim, mangrove roof'


def design3(c):
    M = D3_M
    x0, x1, z0, z1 = D3_BODY
    walls = box_walls(c, M, D3_BODY, D3_FRONT_TOP)
    prof = {}                                            # front: eave z 5 (0), z 6 (1), ridge z 7
    for z in range(z0 - 1, z1 + 2):                      # (2); back: one row down per block
        if z < D3_RIDGE_Z:
            prof[z] = (z - (z0 - 1), 1)
        elif z == D3_RIDGE_Z:
            prof[z] = (D3_RIDGE_Z - (z0 - 1), 0)
        else:
            prof[z] = (D3_RIDGE_Z - (z0 - 1) - (z - D3_RIDGE_Z), -1)
    tops = {}
    roof(c, M, 'x', (x0 - D3_GABLE_OH, x1 + D3_GABLE_OH), prof, D3_ROOF_BASE, tops)
    for x, z in walls:                                   # every wall stops under the roof
        top = tops[(x, z)]
        for y in range(top + 1, D3_FRONT_TOP + 1):
            c.remove(x, y, z)
    fill_under(c, walls, 1, tops, M['wall'])
    for x, z in walls:                                   # corner posts to the roof
        if x in (x0, x1) and z in (z0, z1):
            for y in range(1, tops[(x, z)]):
                c.put(x, y, z, M['post'], axis='y')
    band(c, [(x, z) for x, z in walls if tops[(x, z)] > D3_BAND_Y + 1], D3_BAND_Y, M['band'])
    for x, z in walls:
        if c.get(x, D3_BAND_Y, z) is not None and c.get(x, D3_BAND_Y, z).name == M['band']:
            c.put(x, D3_BAND_Y, z, M['band'], axis='x' if z in (z0, z1) else 'z')
    # ---- openings
    door(c, M, *D3_DOOR, '-z')
    door(c, M, *D3_SIDE_DOOR, '-x')
    for x in D3_WIN_FRONT['ground']:
        window(c, M, x, z0, F + 1, '-z')
    window(c, M, D3_WIN_FRONT_WIDE, z0, F + 1, '-z')
    for x in D3_WIN_FRONT['up']:
        window(c, M, x, z0, D3_BAND_Y + 2, '-z', shutters=False, sill=True)
    for z in D3_WIN_SIDE:
        window(c, M, x0, z, F + 1, '-x', shutters=False)
        window(c, M, x1, z, F + 1, '+x', sill=True)
        window(c, M, x1, z, D3_BAND_Y + 2, '+x', shutters=False)
        window(c, M, x0, z, D3_BAND_Y + 2, '-x', shutters=False)
    window(c, M, x1, z1 - 2, F + 1, '+x', sill=True)
    for x in D3_WIN_BACK:
        window(c, M, x, z1, F + 1, '+z', sill=True)
    # ---- wraparound porch: deck, posts, rails, a hipped shed roof round the corner
    deck = rect_cells(*D3_PORCH_FRONT) | rect_cells(*D3_PORCH_SIDE)
    for x, z in deck:
        c.put(x, 0, z, M['deck'])
    for x, z in D3_PORCH_POSTS:
        for y in range(1, D3_PORCH_EAVE):
            c.put(x, y, z, M['porch_post'], axis='y')
    steps = set(D3_STEPS)
    for x, z in deck:
        edge = (z == D3_PORCH_FRONT[2] or x == D3_PORCH_SIDE[0]
                or (z == D3_PORCH_SIDE[3] and x <= D3_PORCH_SIDE[1]))
        near = {(x, z - 1), (x - 1, z)}
        if edge and (x, z) not in D3_PORCH_POSTS and not near & steps:
            c.put(x, F, z, M['rail'])
    for x, z in D3_STEPS:
        c.put(x, 0, z, M['steps'], facing='+z' if z == 3 else '+x')
    px0, pz0 = D3_PORCH_SIDE[0], D3_PORCH_FRONT[2]
    for x, z in deck | {(x, pz0 - 1) for x in range(px0 - 1, x1 + 2)} \
            | {(px0 - 1, z) for z in range(pz0, D3_PORCH_SIDE[3] + 2)}:
        dx, dz = x - (px0 - 1), z - (pz0 - 1)
        on_front = z <= D3_PORCH_FRONT[3]
        on_side = x <= D3_PORCH_SIDE[1]
        if on_front and on_side:
            lv = min(dx, dz)
            f = '+z' if dz < dx else '+x'
        elif on_front:
            lv, f = dz, '+z'
        else:
            lv, f = dx, '+x'
        if z > D3_PORCH_SIDE[3] + 1 or x > x1 + 1:
            continue
        c.put(x, D3_PORCH_EAVE - 1 + lv, z, M['porch_roof'], facing=f)
    for x, z in ((7, 5), (5, 8)):
        c.put(x, D3_PORCH_EAVE, z, 'lantern', hanging=True)
    c.put(10, F, 5, M['steps'], facing='+z')             # a rocker by the door, a bench on the side
    c.put(5, F, 6, M['steps'], facing='+x')
    # ---- central chimney (2 wide) through the ridge
    hx0, hx1 = D3_CHIMNEY
    stack_top = tops[(hx0, D3_RIDGE_Z)] + 3
    for hx in (hx0, hx1):
        chimney(c, hx, D3_RIDGE_Z, 1, stack_top, M['chimney'], M['chimney_trapdoor'])
    # ---- yard: path to the front steps, a lilac-ish hedge, flowers, a garden fence at the back
    path(c, [(9, 2)])
    path(c, [(2, 7), (3, 8)])
    plants(c, {(12, 4): 'oak_leaves', (12, 5): 'oak_leaves', (3, 4): 'cherry_leaves',
               (5, 3): 'allium', (6, 3): 'pink_tulip', (7, 3): 'allium', (11, 3): 'pink_tulip',
               (12, 9): 'blue_orchid', (12, 10): 'azure_bluet', (3, 11): 'oak_leaves',
               (5, 12): 'lily_of_the_valley', (6, 12): 'lily_of_the_valley'})
    plants(c, {(x, 13): 'spruce_fence' for x in range(4, 12)})
    return dict(title=D3_TITLE, materials=D3_MATERIALS, M=M, tops=tops,
                body=(x1 - x0 + 1, z1 - z0 + 1), porch='wraparound porch 2 deep',
                extent=(px0, x1, pz0, z1), ridge=max(tops.values()), stack_top=stack_top,
                chimney=(hx0, D3_RIDGE_Z), door=D3_DOOR, storeys='2 storeys front, 1 back')


# =============================================================== 4  Cross-gable T
D4_MAIN = (4, 10, 7, 11)     # PROPOSAL: main block 7 wide x 5 deep, ridge across (x)
D4_WING = (5, 9, 4, 7)       # PROPOSAL: front wing 5 wide, projecting 3 (z 4..6; shares z 7),
                             # front gable; the two ridges at the same height (a cross gable)
D4_WALL_TOP = TWO_STOREY_TOP  # PROPOSAL: wall head y 9 (two storeys)
D4_GROUND_TOP = STOREY_TOP   # PROPOSAL: mud-brick ground storey y 1..4
D4_BEAM_Y = UPPER_BAND       # PROPOSAL: dark-oak beam at the upper floor line
D4_ROOF_BASE = 9             # PROPOSAL: eaves y 9 one block out, ridges y 12 (main on z 9,
                             # wing on x 7)
D4_STUDS = 3                 # PROPOSAL: a dark-oak stud every 3rd column in the timber storey
D4_PORCH = (10, 11, 4, 6)    # PROPOSAL: side porch in the corner east of the wing, 2 x 3
D4_PORCH_POSTS = [(11, 4), (11, 6)]   # PROPOSAL
D4_PORCH_EAVE = 4            # PROPOSAL: shed roof sloping east, y 5 at x 10, y 4 at x 11
D4_DOOR = (9, 5)             # PROPOSAL: front door in the wing's east side, off the porch
D4_WIN_WING = dict(ground=(6, 8), up=(7,))      # PROPOSAL (x) in the wing's front
D4_WIN_SIDE = (9,)           # PROPOSAL (z), both gable ends, both floors
D4_WIN_BACK = (5, 7, 9)      # PROPOSAL (x), both floors
D4_WIN_WING_SIDE = 5         # PROPOSAL (z) west side of the wing, both floors
D4_CHIMNEY = (9, 9)          # PROPOSAL: mud-brick stack on the main ridge, east end
D4_M = dict(                 # PROPOSAL: mud-brick ground storey, oak timber upper, acacia roof
    base='packed_mud', wall='mud_bricks', upper='oak_planks', post='dark_oak_log',
    beam='dark_oak_log', gable='oak_planks', roof_stairs='acacia_stairs',
    roof_block='acacia_planks', glass='glass_pane', shutter='spruce_trapdoor',
    door='dark_oak_door', sill='mud_brick_slab', deck='oak_planks', porch_post='dark_oak_log',
    rail='oak_fence', steps='mud_brick_stairs', porch_roof='acacia_stairs', chimney='mud_bricks',
    chimney_trapdoor='dark_oak_trapdoor', floor='oak_planks')
D4_TITLE = 'Design 4: cross-gable T, two-tone'
D4_MATERIALS = 'Mud-brick ground storey, oak and dark-oak timber upper, acacia roof'


def design4(c):
    M = D4_M
    x0, x1, z0, z1 = D4_MAIN
    wx0, wx1, wz0, wz1 = D4_WING
    main = box_walls(c, M, D4_MAIN, D4_WALL_TOP)
    wing = box_walls(c, M, D4_WING, D4_WALL_TOP)
    walls = (main | wing) - {(x, wz1) for x in range(wx0 + 1, wx1)}
    for x in range(wx0 + 1, wx1):                        # open the wing into the main block
        for y in range(1, D4_WALL_TOP + 1):
            c.remove(x, y, wz1)
        c.put(x, 0, wz1, M['floor'])
    corners = {(x0, z0), (x1, z0), (x0, z1), (x1, z1), (wx0, wz0), (wx1, wz0)}
    for x, z in walls:                                   # timber storey: planks between studs
        on_x = z in (z0, z1, wz0) and not (x in (wx0, wx1) and wz0 < z < wz1)
        k = x if on_x else z
        for y in range(D4_BEAM_Y + 1, D4_WALL_TOP + 1):
            if (x, z) in corners or k % D4_STUDS == 0:
                c.put(x, y, z, M['post'], axis='y')
            else:
                c.put(x, y, z, M['upper'])
        c.put(x, D4_BEAM_Y, z, M['beam'], axis='x' if on_x else 'z')
        for y in range(1, D4_BEAM_Y):
            if (x, z) in corners:
                c.put(x, y, z, M['wall'])
    tops = {}
    roof(c, M, 'x', (x0 - 1, x1 + 1), sym_profile(z0 - 1, z1 + 1), D4_ROOF_BASE, tops)
    mz = (z0 + z1) // 2
    roof(c, M, 'z', (wz0 - 1, mz), sym_profile(wx0 - 1, wx1 + 1), D4_ROOF_BASE, tops)
    fill_under(c, [(x, z) for x, z in main if x in (x0, x1)], D4_WALL_TOP + 1, tops, M['gable'])
    fill_under(c, [(x, wz0) for x in range(wx0, wx1 + 1)], D4_WALL_TOP + 1, tops, M['gable'])
    # ---- openings
    door(c, M, *D4_DOOR, '+x')
    for x in D4_WIN_WING['ground']:
        window(c, M, x, wz0, F + 1, '-z', sill=True)
    for x in D4_WIN_WING['up']:
        window(c, M, x, wz0, D4_BEAM_Y + 1, '-z', h=3, shutters=False, sill=True)
    c.put((wx0 + wx1) // 2, D4_WALL_TOP + 1, wz0, M['glass'])
    for z in D4_WIN_SIDE:
        for gx, face in ((x0, '-x'), (x1, '+x')):
            window(c, M, gx, z, F + 1, face, sill=True)
            window(c, M, gx, z, D4_BEAM_Y + 1, face, shutters=False)
    window(c, M, wx0, D4_WIN_WING_SIDE, F + 1, '-x', shutters=False, sill=True)
    window(c, M, wx0, D4_WIN_WING_SIDE, D4_BEAM_Y + 1, '-x', shutters=False)
    window(c, M, wx1, D4_WIN_WING_SIDE, D4_BEAM_Y + 1, '+x', shutters=False)
    for x in D4_WIN_BACK:
        window(c, M, x, z1, F + 1, '+z', shutters=False, sill=True)
        window(c, M, x, z1, D4_BEAM_Y + 1, '+z', shutters=False)
    # ---- side porch: deck, posts, rail, a shed roof against the wing
    px0, px1, pz0, pz1 = D4_PORCH
    for x, z in rect_cells(*D4_PORCH):
        c.put(x, 0, z, M['deck'])
    for x, z in D4_PORCH_POSTS:
        for y in range(1, D4_PORCH_EAVE):
            c.put(x, y, z, M['porch_post'], axis='y')
    c.put(px1, F, pz0 + 1, M['rail'])
    for x in range(px0, px1):
        c.put(x, F, pz0, M['rail'])
    c.put(px1 + 1, 0, pz0 + 1, M['steps'], facing='-x')   # steps down to the east path
    c.remove(px1, F, pz0 + 1)
    for z in range(pz0 - 1, pz1 + 1):
        c.put(px0, D4_PORCH_EAVE + 1, z, M['porch_roof'], facing='-x')
        c.put(px1, D4_PORCH_EAVE, z, M['porch_roof'], facing='-x')
        c.put(px1 + 1, D4_PORCH_EAVE - 1, z, M['porch_roof'], facing='-x')
    c.put(px0, D4_PORCH_EAVE, pz0 + 1, 'lantern', hanging=True)
    c.put(px0, F, pz1, 'oak_stairs', facing='+z')
    # ---- chimney
    hx, hz = D4_CHIMNEY
    stack_top = tops[(hx, hz)] + 3
    chimney(c, hx, hz, 1, stack_top, M['chimney'], M['chimney_trapdoor'])
    # ---- yard: path from the lane round to the porch steps, flowers in front of the wing,
    # a bush each front corner, a short fence and gate on the east
    path(c, [(12, z) for z in range(2, 6)] + [(13, 5)])
    plants(c, {(5, 3): 'poppy', (6, 3): 'oxeye_daisy', (7, 3): 'poppy', (8, 3): 'oxeye_daisy',
               (9, 3): 'poppy', (4, 4): 'oak_leaves', (4, 5): 'cornflower', (4, 6): 'allium',
               (3, 9): 'oak_leaves', (11, 12): 'oak_leaves', (12, 8): 'red_tulip',
               (12, 9): 'orange_tulip'})
    plants(c, {(x, 7): 'oak_fence' for x in (12, 13)})
    return dict(title=D4_TITLE, materials=D4_MATERIALS, M=M, tops=tops,
                body=(x1 - x0 + 1, z1 - wz0 + 1), porch=f'side porch {px1 - px0 + 1} x {pz1 - pz0 + 1}',
                extent=(x0, px1, wz0, z1), ridge=max(tops.values()), stack_top=stack_top,
                chimney=D4_CHIMNEY, door=D4_DOOR, storeys='2 storeys',
                body_note=f'main {x1 - x0 + 1} x {z1 - z0 + 1}, wing {wx1 - wx0 + 1} x {wz1 - wz0}')


DESIGNS = {1: design1, 2: design2, 3: design3, 4: design4}
