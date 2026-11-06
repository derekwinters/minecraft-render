"""Front entrance of the dwarven deepslate castle.

Coordinates: x left->right across the front, y up, z INTO the castle
(z=0 = front face plane, negative z = outside). Ranges are inclusive.
Door/frame sizes are the user's numbers; the rest is estimated from an
in-game screenshot. Edit the constants below and re-run:

    python -m blockrender scenes/dwarven_castle/entrance.py
"""
from blockrender import World, render, iso, ortho, L, Style
from blockrender.palette import stairs_for, cracked_for

# ---------------------------------------------------------------- dimensions
# Given by the user
DOOR_H = 2                  # each door is 2 tall
DOOR_X = (3, 4)             # two doors side by side
FRAME_X = (2, 5)            # plank frame: doors + 1 block each side -> 4 wide
FRAME_Y = (2, 6)            # ... and 5 high (doors y 2..3, 3 rows above)
FRAME_BLOCK = 'spruce_planks'      # user-given: spruce, not dark oak
DOOR_BLOCK = 'iron_door'

# Facade (context only, not the final design)
FACADE_X = (-7, 14)
FACADE_TOP = 15             # estimate (context only): top row of the stand-in facade
FACADE_DEPTH = 8            # facade/side walls run z 0..FACADE_DEPTH (back wall at z 8)
BATTLEMENTS = True
CRACKED_FRACTION = 0.12

# Outer opening and recess
OPENING_X = (0, 7)          # 8 wide
# Depth layers seen from the side, front face inward (user-given):
#   z 0..1  polished tuff jamb / trim around the opening (2 deep)
#   z 2..4  deepslate recess (side walls, stepped overhang)
#   z 5     tuff stepped arch
#   z 6     deepslate layer with upside-down stair shoulders
#   z 7     spruce plank frame + doors;  z 8 solid wall behind
TRIM_DEPTH = 2              # user-given: jamb/trim 2 deep (z 0..1)
TRIM = 'polished_tuff'      # user-given
RECESS_Z = (0, 4)           # opening + recess in front of the arch (z 0..4)

# Floors and steps (y values are the walking surface, blocks sit one below)
PATH_X = (1, 6)             # user-given: walkway is 6 wide in total
PATH_Z = (-7, -2)
PATH_TOP = 0
STEP1_Z = -1                # polished deepslate stairs, top at y=1
RECESS_FLOOR_TOP = 1        # z 0..3
THRESHOLD_Z = 4             # estimate: just in front of the arch, top at y=2
INNER_FLOOR_TOP = 2         # z >= 5

# Tuff stepped arch (opening x-range per row; None = solid)
TUFF_Z = 5                  # user-given (was 4)
TUFF_Y = (2, 8)
ARCH_ROWS = {2: (1, 6), 3: (1, 6), 4: (1, 6), 5: (1, 6), 6: (2, 5), 7: (3, 4), 8: None}

# Stepped overhang above the doorway (replaces the old flat recess ceiling).
# Seen from the side it is an upside-down staircase rising toward the front:
# row k sits one step further forward (toward -z) than the row below it.
OVERHANG_ROWS = 2           # user-given
OVERHANG_ROW_H = 2          # user-given: each row is 2 blocks high
OVERHANG_STEP = 1           # estimate: each row steps 1 block forward (direction user-given)
# row 1: z 4, y 9-10; row 2: z 3, y 11-12 (solid behind each row); z 0..2 open to y 12
OPENING_TOP = TUFF_Y[1] + OVERHANG_ROWS * OVERHANG_ROW_H   # estimate: 12, open y 1..12
LINTEL_Y = OPENING_TOP + 1  # estimate: 13, polished trim row on the front face

# Door wall
# Deepslate brick layer between the tuff arch and the plank frame (user-given)
DS_LAYER_Z = 6                       # user-given (directly behind the arch)
DS_LAYER_Y = (2, 8)                  # user-given: x 0..7, y 2..8
DS_LAYER_OPENING_X = (2, 5)          # user-given: opening x 2..5 ...
DS_LAYER_OPENING_TOP = 6             # user-given: ... from y 2 up to y 6 (plank frame height)
# Upside-down deepslate brick stairs in the top two rows of that opening, one per
# side per row, facing inward toward the door centre (user-given). Facing uses the
# Minecraft convention: the side the stair's tall back is on.
DS_LAYER_STAIR_ROWS = (5, 6)         # user-given
DS_LAYER_STAIR_FACING = ('+x', '-x')  # user-given: x=2 faces +x, x=5 faces -x
DS_LAYER_STAIR = 'deepslate_brick_stairs'

# Spruce plank frame + doors; solid wall behind at z 8
DOOR_WALL_Z = 7                      # user-given
DOOR_WALL_Y = (2, 8)

# Candles on the front of the plank frame
CANDLES = [(2, 3), (2, 4), (2, 5), (5, 3), (5, 4), (5, 5), (3, 6), (4, 6)]  # (x, y)

# Lavafalls and channels
# Given by the user: each 2-wide fall is centred on its 4-wide channel (one
# channel row each side), and the channels sit directly against the 6-wide path
# (no curb rows between path and lava).
LAVAFALL_X = [(-2, -1), (8, 9)]      # user-given
LAVAFALL_Z = -1
LAVAFALL_Y = (0, 14)                 # user-given: falls start at y 14 and run down to y 0
# Cutout at the top of each fall (no spout block, no extra polished row):
# a 2 x 2 notch in the front face (z = 0) directly above the fall's columns.
CUTOUT_W, CUTOUT_H = 2, 2            # user-given
# bottom row (y 14): lava source blocks in the wall, feeding the fall at z = -1.
# top row (y 15): two upside-down stairs, solid sides against the notch's
# outer edges, so the opening tapers to a point at the top centre.
CUTOUT_STAIR_HALF = 'top'            # user-given: upside-down stairs
CUTOUT_STAIRS_IN_BAND_ROW = True     # estimate: top row is the y 15 band row
BAND_Y = 15                          # estimate: row of the cutout stairs
# user-given: the main face has no polished band at y 15; that row is plain bricks.
CUTOUT_STAIR = 'deepslate_brick_stairs'      # user-given: deepslate brick stairs, matching the wall
CHANNEL_X = [(-3, 0), (7, 10)]       # user-given: 4 wide, centred on the falls
CHANNEL_Z = (-7, -1)
CHANNEL_RIM_X = [-4, 11]             # user-given: polished rims on the outer edges
GROUND_Z = (-7, -1)

# Camera: yaw < 45 turns the iso view toward the front face so the recess shows
ISO_YAW = 14
ISO_PITCH = 24     # degrees the camera looks down (35.26 = true isometric)
CUT_YAW = 32
CUT_PITCH = 28
CUT_X = 4          # cutaway hides x < CUT_X
CUT_TOP = 15       # ... and y > CUT_TOP (keeps the band row and fall cutouts)
CUT_X_MAX = 12     # ... and x > CUT_X_MAX (keeps the right lavafall and channel)

# Material roles used by build_entrance (see castle_front.py / palette_study.py).
# None means "as built" (the per-part blocks listed in the code).
ENTRANCE_ROLES = {
    'wall': 'deepslate_bricks',      # recess walls, overhang, lintel backing
    'cracked': None,                 # cracked ratio for the wall; None = CRACKED_FRACTION
    'structure': 'polished_deepslate',   # channel rims
    'trim': TRIM,                    # jamb / lintel trim around the outer opening (2 deep)
    'foundation': None,              # floors, threshold, step; None = as built (tiles/polished)
    'path': 'deepslate_tiles',
    'arch': 'tuff_bricks',
    'arch_accent': 'chiseled_tuff',
    'cutout_stairs': CUTOUT_STAIR,
}

# Doorway close-up from the walkway (player's eye, looking slightly up)
DOORWAY_YAW = 6        # estimate: almost straight in
DOORWAY_PITCH = -12    # estimate: negative = looking up
DOORWAY_CLIP = {'x': (-1, 8), 'y': (0, 13), 'z': (0, 9)}

OUT = 'out'


def build_context_facade(w, top=FACADE_TOP, x_range=FACADE_X, depth=FACADE_DEPTH,
                         battlements=BATTLEMENTS, ground=True):
    """Stand-in facade around the entrance (this scene's context only).

    Fills the wall beside and above the outer opening up to `top`, through
    z 0..depth, plus grass in front. castle_front.py builds its own
    facade instead and calls build_entrance() on top of it.
    """
    x0, x1 = x_range
    w.fill(x0, 0, 0, x1, top, depth, 'deepslate_bricks')    # build_entrance carves it
    if battlements:
        for x in range(x0, x1 + 1):
            if (x - x0) % 2 == 0:
                w.fill(x, top + 1, 0, x, top + 1, 1, 'deepslate_bricks')
    w.replace('deepslate_bricks', 'cracked_deepslate_bricks', CRACKED_FRACTION, seed=7)
    if ground:
        gz0, gz1 = GROUND_Z
        w.fill(x0, -1, gz0, x1, -1, gz1, 'grass_block')
    return w


def recess_open_top(z):
    """Highest open y inside the opening at depth z (x 0..7).

    z 0..1: up to OPENING_TOP. Each overhang row k sits at
    z = TUFF_Z - k*OVERHANG_STEP with its underside at y = TUFF top + 1 +
    (k-1)*row height, and everything behind a row is solid. z >= TUFF_Z
    (tuff layer, door wall) is opened up to the tuff top and rebuilt below.
    """
    if z >= TUFF_Z:
        return TUFF_Y[1]
    bottoms = [TUFF_Y[1] + 1 + (k - 1) * OVERHANG_ROW_H
               for k in range(1, OVERHANG_ROWS + 1) if TUFF_Z - k * OVERHANG_STEP <= z]
    return min(bottoms) - 1 if bottoms else OPENING_TOP


def build_fall_cutout(w, a, b, fall_top, stairs=CUTOUT_STAIR):
    """2 x 2 notch in the front face (z = 0) over a fall's columns x a..b.

    Bottom row: lava source blocks at y = fall_top. Top row (y = fall_top+1):
    upside-down stairs whose tall (solid) side faces the notch's outer
    edge: facing '-x' on the left cell and '+x' on the right cell. From the
    front, each cell shows a full top half and a lower quarter against its
    outer edge, so the opening steps in to a 1-wide point at the top centre.
    """
    assert b - a + 1 == CUTOUT_W, 'cutout assumes a 2-wide fall'
    w.fill(a, fall_top, 0, b, fall_top + CUTOUT_H - 2, 0, 'lava')
    y = fall_top + CUTOUT_H - 1
    w.put(a, y, 0, stairs, facing='-x', half=CUTOUT_STAIR_HALF)
    w.put(b, y, 0, stairs, facing='+x', half=CUTOUT_STAIR_HALF)


def build_entrance(w, fall_top=LAVAFALL_Y[1], roles=None, shoulder_facing=None, cutout=True):
    """Add the entrance to world `w` (same coordinates as this scene).

    Carves the outer opening, recess and doorway out of whatever wall is
    there, then builds the trim, floors, step, path, lava channels,
    lavafalls, tuff arch, door wall, doors and candles. Expects the wall
    around the opening to exist already (see build_context_facade). Ground
    under the path/channels is overwritten. `roles` overrides ENTRANCE_ROLES.
    """
    R = {**ENTRANCE_ROLES, **(roles or {})}
    wall, struct, fnd = R['wall'], R['structure'], R['foundation']
    ox0, ox1 = OPENING_X
    # carve the opening, recess and doorway column by column (depth z), then
    # make everything above each column's open height solid: that leaves the
    # stepped overhang rows and the lintel.
    for z in range(0, DOOR_WALL_Z + 1):
        top = recess_open_top(z)
        w.clear(ox0, 0, z, ox1, top, z)
        w.fill(ox0, top + 1, z, ox1, LINTEL_Y, z, wall)
    # back wall behind the doors and recess side walls, up to the lintel
    w.fill(ox0, INNER_FLOOR_TOP, DOOR_WALL_Z + 1, ox1, LINTEL_Y, DOOR_WALL_Z + 1, wall)
    for x in (ox0 - 1, ox1 + 1):
        w.fill(x, 0, TRIM_DEPTH, x, LINTEL_Y, DOOR_WALL_Z + 1, wall)
    ratio = CRACKED_FRACTION if R['cracked'] is None else R['cracked']
    if cracked_for(wall) and ratio > 0:
        w.replace(wall, cracked_for(wall), ratio, seed=11, where=lambda x, y, z: ox0 - 1 <= x <= ox1 + 1 and y <= LINTEL_Y
                  and 0 <= z <= DOOR_WALL_Z + 1)

    # ---- polished tuff jamb / trim around the outer opening (z 0..TRIM_DEPTH-1)
    trim = R['trim']
    w.fill(ox0 - 1, RECESS_FLOOR_TOP, 0, ox0 - 1, LINTEL_Y, TRIM_DEPTH - 1, trim)
    w.fill(ox1 + 1, RECESS_FLOOR_TOP, 0, ox1 + 1, LINTEL_Y, TRIM_DEPTH - 1, trim)
    w.fill(ox0 - 1, LINTEL_Y, 0, ox1 + 1, LINTEL_Y, TRIM_DEPTH - 1, trim)

    # ---- floors
    # recess floor z 0..THRESHOLD_Z-1: polished at the lip, tiles behind
    w.fill(ox0, -1, RECESS_Z[0], ox1, RECESS_FLOOR_TOP - 2, THRESHOLD_Z, 'cobbled_deepslate')
    w.fill(ox0, RECESS_FLOOR_TOP - 1, 0, ox1, RECESS_FLOOR_TOP - 1, 0, fnd or 'polished_deepslate')
    w.fill(ox0, RECESS_FLOOR_TOP - 1, 1, ox1, RECESS_FLOOR_TOP - 1, THRESHOLD_Z - 1,
           fnd or 'deepslate_tiles')
    # threshold step
    w.fill(ox0, RECESS_FLOOR_TOP - 1, THRESHOLD_Z, ox1, INNER_FLOOR_TOP - 1, THRESHOLD_Z,
           fnd or 'deepslate_tiles')
    # inner floor z >= 4
    w.fill(ox0, -1, TUFF_Z, ox1, INNER_FLOOR_TOP - 1, DOOR_WALL_Z, 'cobbled_deepslate')
    w.fill(ox0, INNER_FLOOR_TOP - 1, TUFF_Z, ox1, INNER_FLOOR_TOP - 1, DOOR_WALL_Z,
           fnd or 'deepslate_tiles')

    # ---- outside: path, step, lava channels
    w.fill(PATH_X[0], PATH_TOP - 1, PATH_Z[0], PATH_X[1], PATH_TOP - 1, PATH_Z[1], R['path'])
    w.fill(PATH_X[0], -1, STEP1_Z, PATH_X[1], -1, STEP1_Z, fnd or 'polished_deepslate')
    step_stairs = stairs_for(fnd) if fnd else 'polished_deepslate_stairs'
    for x in range(PATH_X[0], PATH_X[1] + 1):
        w.put(x, PATH_TOP, STEP1_Z, step_stairs, facing='+z')
    for (a, b) in CHANNEL_X:
        w.fill(a, -1, CHANNEL_Z[0], b, -1, CHANNEL_Z[1], 'lava')
    for x in CHANNEL_RIM_X:
        w.fill(x, -1, CHANNEL_Z[0], x, -1, CHANNEL_Z[1], struct)

    # ---- lavafalls: fall at z = -1 from fall_top down, fed from a cutout in the wall
    for (a, b) in LAVAFALL_X:
        w.fill(a, LAVAFALL_Y[0], LAVAFALL_Z, b, fall_top, LAVAFALL_Z, 'lava')
        if cutout:
            build_fall_cutout(w, a, b, fall_top, R['cutout_stairs'])
        else:                                   # lava source only, no stair toppers
            w.fill(a, fall_top, 0, b, fall_top, 0, 'lava')

    # ---- tuff stepped arch
    ty0, ty1 = TUFF_Y
    for y in range(ty0, ty1 + 1):
        opening = ARCH_ROWS.get(y)
        for x in range(ox0, ox1 + 1):
            if opening and opening[0] <= x <= opening[1]:
                continue
            w.put(x, y, TUFF_Z, R['arch'])
    w.fill(ox0, ty1, TUFF_Z, ox1, ty1, TUFF_Z, R['arch_accent'])            # top row
    for y in (6, 7):                                                       # corbels
        a, b = ARCH_ROWS[y]
        w.put(a - 1, y, TUFF_Z, R['arch_accent'])
        w.put(b + 1, y, TUFF_Z, R['arch_accent'])
    a, b = ARCH_ROWS[5]                                                    # pillar caps
    w.put(a - 1, 5, TUFF_Z, R['arch_accent'])
    w.put(b + 1, 5, TUFF_Z, R['arch_accent'])

    # ---- door wall, plank frame, doors
    # deepslate brick layer with its stair shoulders (z = DS_LAYER_Z)
    w.fill(ox0, DS_LAYER_Y[0], DS_LAYER_Z, ox1, DS_LAYER_Y[1], DS_LAYER_Z, wall)
    w.clear(DS_LAYER_OPENING_X[0], DS_LAYER_Y[0], DS_LAYER_Z,
            DS_LAYER_OPENING_X[1], DS_LAYER_OPENING_TOP, DS_LAYER_Z)
    for y in DS_LAYER_STAIR_ROWS:
        for x, f in zip(DS_LAYER_OPENING_X, shoulder_facing or DS_LAYER_STAIR_FACING):
            w.put(x, y, DS_LAYER_Z, DS_LAYER_STAIR, facing=f, half='top')

    w.fill(ox0, DOOR_WALL_Y[0], DOOR_WALL_Z, ox1, DOOR_WALL_Y[1], DOOR_WALL_Z, wall)
    w.fill(FRAME_X[0], FRAME_Y[0], DOOR_WALL_Z, FRAME_X[1], FRAME_Y[1], DOOR_WALL_Z, FRAME_BLOCK)
    w.clear(DOOR_X[0], FRAME_Y[0], DOOR_WALL_Z, DOOR_X[1], FRAME_Y[0] + DOOR_H - 1, DOOR_WALL_Z)
    # panels sit at the back of the cell (recessed into the frame)
    w.door(DOOR_X[0], FRAME_Y[0], DOOR_WALL_Z, DOOR_BLOCK, facing='+z', hinge='left')
    w.door(DOOR_X[1], FRAME_Y[0], DOOR_WALL_Z, DOOR_BLOCK, facing='+z', hinge='right')

    # ---- candles in front of the planks
    # A candle cell already holding a block (e.g. a stair shoulder) is skipped
    # and reported: Minecraft cannot place both in one block.
    for (x, y) in CANDLES:
        if w.get(x, y, DOOR_WALL_Z - 1) is not None:
            print(f'warning: candle at {(x, y, DOOR_WALL_Z - 1)} skipped, cell holds '
                  f'{w.get(x, y, DOOR_WALL_Z - 1).name}')
            continue
        w.put(x, y, DOOR_WALL_Z - 1, 'candle', wall='+z', lit=True)
    return w


def build():
    """This scene: context facade + entrance."""
    w = World()
    build_context_facade(w)
    build_entrance(w)
    return w


world = build()
ox0, ox1 = OPENING_X
mid = (ox0 + ox1 + 1) / 2

if __name__ == '__main__':
    # 1. isometric overview
    render(world, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/entrance_iso.png',
           title='Castle entrance: 3D view from front-left',
           note='Deepslate facade, 8-wide outer opening, 4-deep recess. 1 block = 1 m.',
           labels=[
               L(f'Outer opening (8 wide, {OPENING_TOP} tall)', (ox0 + 1.5, LINTEL_Y + 0.5, 0), side='left'),
               L('Lavafall cutout: upside-down stairs', (LAVAFALL_X[0][0] + 0.5, BAND_Y + 0.6, 0), side='left'),
               L('Lavafalls (2 wide, from y 14)', (LAVAFALL_X[0][0] + 0.5, 6, LAVAFALL_Z), side='left'),
               L('4-wide lava channels', (CHANNEL_X[0][0] + 1.5, 0, -4), side='left'),
               L(f'Polished tuff jamb (z 0..{TRIM_DEPTH - 1})', (ox1 + 1, 6, 1), side='right'),
               L(f'Deepslate recess (z {TRIM_DEPTH}..{TUFF_Z - 1})', (ox1 + 1, 6, 3.5), side='right'),
               L('Stepped overhang: 2 rows, 2 high each', (ox1 - 1.5, OPENING_TOP - 0.5, TUFF_Z - 2 * OVERHANG_STEP), side='right'),
               L(f'Tuff stepped arch (z {TUFF_Z})', (ox1 + 0.5, 4.5, TUFF_Z), side='right'),
               L(f'Spruce plank frame (4 x 5, z {DOOR_WALL_Z})', (FRAME_X[0] + 0.5, FRAME_Y[1] + 0.5, DOOR_WALL_Z), side='right'),
               L(f'Candles (z {DOOR_WALL_Z - 1}, on the planks)', (FRAME_X[1] + 0.5, 3.75, DOOR_WALL_Z - 0.2), side='right'),
               L(f'Deepslate layer, stair shoulders (z {DS_LAYER_Z})', (FRAME_X[1] + 0.5, 6.5, DS_LAYER_Z), side='right'),
               L('Double iron doors', (DOOR_X[0] + 1, 3, DOOR_WALL_Z + 0.8), side='right'),
               L(f'Threshold step (z {THRESHOLD_Z})', (ox0 + 5.5, INNER_FLOOR_TOP, THRESHOLD_Z + 0.5), side='right'),
           ])

    # 2. front elevation with rulers
    render(world, ortho('front'), f'{OUT}/entrance_front.png', ruler=True, grid=True,
           title='Castle entrance: front elevation (1 square = 1 block)',
           style=Style(glow=0.3))

    # 3. cutaway: left half and the top of the facade removed
    cx = CUT_X
    render(world, iso('front-left', yaw=CUT_YAW, pitch=CUT_PITCH), f'{OUT}/entrance_cutaway.png',
           clip={'x': (cx, CUT_X_MAX), 'y': (None, CUT_TOP)},
           title=f'Cutaway: x < {cx} removed, facade cut above y = {CUT_TOP}',
           note='Depth layers along z (into the castle). Cut face is x = 4, the door centre line.',
           labels=[
               L('z -1: step (stairs)', (cx, 0.5, STEP1_Z + 0.5), side='left'),
               L(f'z 0..{THRESHOLD_Z - 1}: recess floor (top y=1)', (cx, 0.5, 2.5), side='left'),
               L(f'z {THRESHOLD_Z}: threshold step (top y=2)', (cx, 1.5, THRESHOLD_Z + 0.5), side='left'),
               L(f'z 0..{TRIM_DEPTH - 1}: polished tuff jamb + lintel (y {LINTEL_Y})',
                 (ox1 + 1, LINTEL_Y + 0.5, 0.5), side='right'),
               L(f'Stepped overhang: {OVERHANG_ROWS} rows, {OVERHANG_ROW_H} high each',
                 (cx, TUFF_Y[1] + OVERHANG_ROW_H + 1, TUFF_Z - OVERHANG_STEP), side='right'),
               L(f'Overhang row 2: z {TUFF_Z - 2 * OVERHANG_STEP}, y 11-12',
                 (cx, OPENING_TOP - 0.5, TUFF_Z - 2 * OVERHANG_STEP + 0.5), side='left'),
               L(f'Overhang row 1: z {TUFF_Z - OVERHANG_STEP}, y 9-10',
                 (cx, TUFF_Y[1] + 1.5, TUFF_Z - OVERHANG_STEP + 0.5), side='left'),
               L(f'z {TUFF_Z}: tuff stepped arch', (ox1 + 0.5, 4.5, TUFF_Z), side='right'),
               L(f'z {TUFF_Z}: chiseled tuff corbels', (ox1 - 0.5, 6.5, TUFF_Z), side='right'),
               L(f'z {DS_LAYER_Z}: deepslate layer, stair shoulders', (FRAME_X[1] + 0.5, 6.5, DS_LAYER_Z), side='right'),
               L(f'z {DOOR_WALL_Z - 1}: candles on the planks', (FRAME_X[1] + 0.5, 3.75, DOOR_WALL_Z - 0.2), side='left'),
               L(f'z {DOOR_WALL_Z}: spruce plank frame', (cx, FRAME_Y[1] - 0.5, DOOR_WALL_Z + 0.5), side='left'),
               L(f'z {DOOR_WALL_Z}: iron door (recessed)', (cx, 2.7, DOOR_WALL_Z + 0.9), side='left'),
           ])

    # 4. doorway close-up, as seen standing on the walkway
    render(world, iso('front-left', yaw=DOORWAY_YAW, pitch=DOORWAY_PITCH),
           f'{OUT}/entrance_doorway.png', clip=DOORWAY_CLIP, scale=80,
           title='Doorway from the walkway (looking slightly up)',
           note=f'z 0..{TRIM_DEPTH - 1} tuff jamb, z {TRIM_DEPTH}..{TUFF_Z - 1} recess, z {TUFF_Z} tuff arch, '
                f'z {DS_LAYER_Z} deepslate stair layer, z {DOOR_WALL_Z} spruce frame + doors.')
