"""Tall tower, floor 2 workshop: decorating options for the real (in-game) room.

The in-game tall tower (greymantle stone) differs from the ward model
(tall_tower_house_*.py): its second floor is a 6 x 6 workshop with windows on
two walls, the bedroom is on floor 3, floor 1 is misc. This scene models only
that one room, from the user's screenshot, and furnishes it five ways:

    current   as built (reference): one flat row of stations on the far wall
    smithy    A: forge under a stone-brick hood, anvil on a hearth, quench
              cauldron, armour stand, tool frames
    weaver    B: loom and crafting table between two banners, bookshelf wall
              with candles, rug, potted flowers on barrels
    storage   C: a 12-barrel cask wall in a spruce frame with labelled item
              frames, two double chests, a station bench on the window wall
    storage_cozy  D: C plus B's comforts: a 4 x 4 blue and white rug with a
              runner to the stair, red + blue banners, potted flowers and
              candles on the chests, two hanging lanterns, corner bookshelves;
              drawn with the stair opening at the far left of the stair wall
              (USER), the cask wall starting one block in from it

D is drawn with the stair as the user placed it (STAIR_OPEN, the far left);
the first studies keep the centred opening they were drawn with (OLD_STAIR_OPEN).

USER: things can move too, so the stations move. Every option keeps the
3 chests (or more storage), anvil, smithing table, loom and crafting table, a
clear path from the stair and only easy survival blocks. The furnishing is a
PROPOSAL. Room sizes: see the constants (USER / COUNT / ESTIMATE).

    python -m blockrender scenes/greymantle/tower_workshop_options.py [--current]

Writes out/tower_workshop_<option>_plan.png, _cutaway_right.png and _cutaway_left.png
for each option,
out/tower_workshop_compare.png (tiles in out/_tower_workshop/) and
scenes/greymantle/tower_workshop_options.md (materials lists).
With --current (as the docs site renders it) only the room as designed,
storage_cozy (D), is drawn: its plan and two cutaways, titled as the
workshop rather than as an option; the materials lists are still written.
"""
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

from blockrender import World, render, iso, ortho, L, Style
from blockrender.render import BG, INK, font

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = 'out'
TILES = 'out/_tower_workshop'

# ------------------------------------------------------------------ room (sources)
W = 6                    # USER: usable floor 6 wide (x 0..5)
D = 6                    # USER: usable floor 6 deep (z 0..5); the stair is behind the camera
H = 4                    # ESTIMATE (screenshot): 4 clear rows, ceiling blocks at y = 4
WIN_Y = (1, 2)           # COUNT: windows 1 wide x 2 tall, bottom 1 above the floor
FAR_WINDOWS = (1, 4)     # COUNT (approx.): far wall (z = 6) window columns
RIGHT_WINDOWS = (1, 4)   # COUNT (approx.): right wall (x = 6) window rows
TORCH_Y = 2              # COUNT: the wall torches between each pair of windows
DIORITE_FAR = (0, 5)     # COUNT: lighter stone columns at both ends of the far wall
DIORITE_RIGHT = (5,)     # COUNT: and at the far end of the right wall
STAIR_OPEN = (0, 1)      # USER (Dec 2026): "the stairs open all the way left, not in the
                         # middle": the opening in the front (stair-side) wall is at its far
                         # left end seen from inside facing the windows, x 0..1 (2 wide:
                         # ESTIMATE). The ward model agrees: tall_tower_house_stair.py's
                         # switchback lands at the west end of its south-wall lane, the left
                         # end seen from inside facing away from the stair.
STAIR_DEPTH = 2          # ESTIMATE: stair strip in front of the room (z -3..-2), shown simply
# The stair strip, as for D (the room as designed): a switchback as in the ward model, the
# floor landing behind the opening (x 0..1), 3 treads up east along the inner lane (z -2) to
# a half-landing at the east end (x 5), and the flight down east along the back lane (z -3).
FLIGHT_X = (2, 4)        # ESTIMATE: the 3 treads of each flight (x range)
UP_Z = -2                # ESTIMATE: inner lane, flight up (to floor 3)
DOWN_Z = -3              # ESTIMATE: back lane, flight down (to floor 1)
# The first studies (as built, A, B, C) were drawn before the user placed the opening: a
# centred opening with a flight down on the left and up on the right. They keep that stair.
OLD_STAIR_OPEN = (2, 3)  # ESTIMATE (superseded for D): centred opening
DOWN_X = (0, 1)          # ESTIMATE (old stair): flight down (to floor 1) at the left of the strip
UP_X = (4, 5)            # ESTIMATE (old stair): flight up (to floor 3) at the right of the strip

# ------------------------------------------------------------------ render settings
STYLE = Style(label_size=22)
PLAN_CUT = 1             # plans keep rows up to y = 1 (pots and lanterns on top, under the hood)
WALL_TINT = (40, 38, 36, 120)   # plan: shade over wall tops so walls read apart from the floor
CUT_PITCH = 24           # cutaway camera pitch (degrees)
CUT_YAW = 38             # cutaway yaw: turned a little toward the far wall
MIN_SIDE = 1800
TILE_W = 760             # compare sheet column width (px)
SHEET_MARGIN = 40
SHEET_GAP = 24
SHEET_TITLE_H = 150

WALL = 'stone_bricks'
FLOOR = 'stone_bricks'
RUG_BORDER = 'blue_carpet'    # proposal: picks up the blue banner and cornflower
RUG_CENTRE = 'white_carpet'   # proposal: light centre reads clearly on the stone floor
STATIONS = ('chest', 'anvil', 'smithing_table', 'loom', 'crafting_table')
NOTE = ('Room 6 x 6 (USER); 4 rows clear and window spots counted from the screenshot '
        '(estimate). Every block is survival-easy.')


# ------------------------------------------------------------------ shell
def shell(left=False):
    """The room; left: the stair as placed by the user (opening at the far left,
    switchback strip), else the first studies' centred opening."""
    w = World()
    x0, x1, z0, z1 = -1, W, -1 - STAIR_DEPTH - 1, D
    w.fill(x0, -1, z0, x1, -1, z1, FLOOR)                       # floor (top at y = 0)
    w.fill(x0, H, z0, x1, H, z1, WALL)                          # ceiling
    for y in range(H):
        for x in range(x0, x1 + 1):
            w.put(x, y, z1, WALL)                               # far wall
            w.put(x, y, -1, WALL)                               # front wall (room side)
            w.put(x, y, z0, WALL)                               # back of the stair strip
        for z in range(z0, z1 + 1):
            w.put(x0, y, z, WALL)
            w.put(x1, y, z, WALL)
    for x in DIORITE_FAR:
        w.fill(x, 0, D, x, H - 1, D, 'diorite')
    for z in DIORITE_RIGHT:
        w.fill(W, 0, z, W, H - 1, z, 'diorite')
    for x in FAR_WINDOWS:
        for y in range(WIN_Y[0], WIN_Y[1] + 1):
            w.put(x, y, D, 'glass_pane')
    for z in RIGHT_WINDOWS:
        for y in range(WIN_Y[0], WIN_Y[1] + 1):
            w.put(W, y, z, 'glass_pane')
    # stair strip in front of the room (simplified): opening, down and up flights
    opening = STAIR_OPEN if left else OLD_STAIR_OPEN
    w.clear(opening[0], 0, -1, opening[1], 2, -1)
    w.clear(0, 0, -1 - STAIR_DEPTH, W - 1, H - 1, -2)
    if left:
        for i, x in enumerate(range(FLIGHT_X[0], FLIGHT_X[1] + 1)):
            w.put(x, i, UP_Z, 'stone_brick_stairs', facing='+x')         # up, rising east
            if i:
                w.fill(x, 0, UP_Z, x, i - 1, UP_Z, FLOOR)
            w.clear(x, -1, DOWN_Z, x, -1, DOWN_Z)
            w.put(x, -2 - i, DOWN_Z, 'stone_brick_stairs', facing='-x')  # down, rising west
        w.fill(FLIGHT_X[1] + 1, 0, UP_Z, W - 1, FLIGHT_X[1] - FLIGHT_X[0], UP_Z, FLOOR)  # half-landing
        w.clear(FLIGHT_X[0], H, UP_Z, W - 1, H, UP_Z)                    # stairwell opening above
        return w
    zs = range(-1 - STAIR_DEPTH, -1)
    for z in zs:
        w.clear(DOWN_X[0], -1, z, DOWN_X[1], -1, z)
        w.put(DOWN_X[1], -1, z, 'stone_brick_stairs', facing='+x')
        w.put(DOWN_X[0], -2, z, 'stone_brick_stairs', facing='+x')
        w.put(DOWN_X[0], -3, z, FLOOR)
        w.put(DOWN_X[1], -3, z, FLOOR)
        w.put(DOWN_X[1], -2, z, FLOOR)
        w.put(UP_X[0], 0, z, 'stone_brick_stairs', facing='+x')
        w.put(UP_X[1], 1, z, 'stone_brick_stairs', facing='+x')
        w.put(UP_X[1], 0, z, FLOOR)
        w.clear(UP_X[0], H, z, UP_X[1], H, z)                    # stairwell opening above
    return w


def torches(w, far=True, right=True):
    """The as-built torch pairs between the windows."""
    if far:
        for x in range(FAR_WINDOWS[0] + 1, FAR_WINDOWS[1]):
            w.put(x, TORCH_Y, D - 1, 'torch', wall='+z')
    if right:
        for z in range(RIGHT_WINDOWS[0] + 1, RIGHT_WINDOWS[1]):
            w.put(W - 1, TORCH_Y, z, 'torch', wall='+x')


def c(x, y, z, dy=0.5):
    return (x + .5, y + dy, z + .5)


# ------------------------------------------------------------------ layouts
def current(w):
    """As built (screenshot): chest, anvil, smithing, loom, crafting, chest on
    the far wall; one more chest by the right wall near the stair."""
    torches(w)
    row = ['chest', 'anvil', 'smithing_table', 'loom', 'crafting_table', 'chest']
    for x, b in enumerate(row):
        kw = {'facing': '-z'} if b in ('chest', 'loom') else {'axis': 'x'} if b == 'anvil' else {}
        w.put(x, 0, D - 1, b, **kw)
    w.put(W - 1, 0, 0, 'chest', facing='-x')
    labels = [
        L('Chest', c(0, 0, 5), 'left'), L('Anvil', c(1, 0, 5, .9), 'left'),
        L('Smithing table', c(2, 0, 5, 1), 'left'), L('Loom', c(3, 0, 5, 1), 'right'),
        L('Crafting table', c(4, 0, 5, 1), 'right'), L('Chest', c(5, 0, 5), 'right'),
        L('Third chest, by the right wall', c(5, 0, 0), 'right'),
        L('Wall torches between the windows', c(2, 2, 5, .7), 'left'),
    ]
    return labels, {}


def smithy(w):
    """A: forge under a hood on the far wall, anvil on a hearth."""
    torches(w, far=False)
    F = D - 1
    # far wall: barrel + lantern, grindstone, blast furnace + furnace under a hood, smithing table, chest
    w.put(0, 0, F, 'barrel')
    w.put(0, 1, F, 'lantern')
    w.put(1, 0, F, 'grindstone', axis='z')
    w.put(2, 0, F, 'blast_furnace', facing='-z', lit=True)
    w.put(3, 0, F, 'furnace', facing='-z', lit=True)
    for x in (2, 3):
        w.put(x, 2, F, 'stone_brick_stairs', facing='+z', half='top')   # hood lip
        w.put(x, 3, F, 'chiseled_stone_bricks')                         # chimney breast
    w.put(4, 0, F, 'smithing_table')
    w.put(5, 0, F, 'chest', facing='-z')
    # hearth floor in front of the forge, anvil on it
    for x in (2, 3):
        for z in (3, 4):
            w.put(x, -1, z, 'polished_andesite')
    w.put(2, 0, 3, 'anvil', axis='x')
    # left wall: double chest with tool frames above, crafting table, loom
    w.put(0, 0, 4, 'chest', facing='+x')
    w.put(0, 0, 3, 'chest', facing='+x')
    w.put(0, 1, 4, 'item_frame', wall='-x', item='sword')
    w.put(0, 1, 3, 'item_frame', wall='-x', item='axe')
    w.put(0, 0, 2, 'crafting_table')
    w.put(0, 0, 1, 'loom', facing='+x')
    # right wall: barrel, quench cauldron, stonecutter, armour stand
    w.put(5, 0, 4, 'barrel')
    w.put(5, 1, 4, 'flower_pot', plant='red_tulip')
    w.put(5, 0, 3, 'water_cauldron')
    w.put(5, 0, 2, 'stonecutter')
    w.put(5, 0, 1, 'armor_stand', facing='-x')
    w.put(3, H - 1, 2, 'lantern', hanging=True)
    labels = [
        L('Barrel + lantern', c(0, 1, 5, .3), 'left'),
        L('Grindstone', c(1, 0, 5, .8), 'left'),
        L('Blast furnace + furnace', c(2, 0, 5, .6), 'left'),
        L('Stone-brick hood (stairs upside down)', c(2, 2, 5, .8), 'left'),
        L('Double chest', c(0, 0, 3, .8), 'left'),
        L('Tool item frames', c(0, 1, 4), 'left'),
        L('Crafting table', c(0, 0, 2, 1), 'left'),
        L('Loom', c(0, 0, 1, 1), 'left'),
        L('Smithing table', c(4, 0, 5, 1), 'right'),
        L('Chest', c(5, 0, 5, .8), 'right'),
        L('Anvil on a polished andesite hearth', c(2, 0, 3, 1), 'right'),
        L('Water cauldron (quench)', c(5, 0, 3, .9), 'right'),
        L('Stonecutter', c(5, 0, 2, .6), 'right'),
        L('Armour stand', c(5, 1, 1, .6), 'right'),
        L('Hanging lantern', c(3, 3, 2, .5), 'right'),
    ]
    return labels, {'hood': c(2, 2, 5)}


def weaver(w):
    """B: loom and crafting table between banners, bookshelf wall, rug."""
    torches(w, far=False)
    F = D - 1
    # far wall: barrel, barrel + pot, loom, crafting table, barrel + pot, chest
    w.put(0, 0, F, 'barrel')
    w.put(0, 1, F, 'barrel')
    w.put(1, 0, F, 'barrel')
    w.put(1, 1, F, 'flower_pot', plant='red_tulip')
    w.put(2, 0, F, 'loom', facing='-z')
    w.put(3, 0, F, 'crafting_table')
    w.put(4, 0, F, 'barrel')
    w.put(4, 1, F, 'flower_pot', plant='cornflower')
    w.put(5, 0, F, 'chest', facing='-z')
    w.put(2, 3, F, 'red_banner', wall='+z')
    w.put(3, 3, F, 'blue_banner', wall='+z')
    # left wall: bookshelves 2 high with candles, chest
    for z in (1, 2, 3):
        w.fill(0, 0, z, 0, 1, z, 'bookshelf')
    w.put(0, 2, 1, 'candle', lit=True)
    w.put(0, 2, 3, 'candle', lit=True)
    w.put(0, 0, 4, 'chest', facing='+x')
    w.put(0, 1, 4, 'flower_pot', plant='oxeye_daisy')
    # right wall: smithing table, anvil, chest, barrel + pot
    w.put(5, 0, 4, 'smithing_table')
    w.put(5, 0, 3, 'anvil', axis='z')
    w.put(5, 0, 2, 'chest', facing='-x')
    w.put(5, 0, 1, 'barrel')
    w.put(5, 1, 1, 'candle', lit=True)
    # rug: red border, yellow centre (x 1..4, z 1..4)
    for x in range(1, 5):
        for z in range(1, 5):
            edge = x in (1, 4) or z in (1, 4)
            w.put(x, 0, z, 'red_carpet' if edge else 'yellow_carpet')
    w.put(2, H - 1, 2, 'lantern', hanging=True)
    w.put(3, H - 1, 3, 'lantern', hanging=True)
    labels = [
        L('Wool / dye barrels', (0.5, 1.5, 5.0), 'left'),
        L('Barrel + potted tulip', c(1, 1, 5, .4), 'left'),
        L('Loom', c(2, 0, 5, 1), 'left'),
        L('Red + blue wall banners', c(2, 3, 5, .2), 'left'),
        L('Bookshelf wall (6) with candles', c(0, 1, 2, 1), 'left'),
        L('Chest + potted daisy', c(0, 0, 4, .8), 'left'),
        L('Carpet rug (red border)', c(1, 0, 2, .1), 'left'),
        L('Crafting table', c(3, 0, 5, 1), 'right'),
        L('Barrel + potted cornflower', c(4, 1, 5, .4), 'right'),
        L('Chest', c(5, 0, 5, .8), 'right'),
        L('Smithing table', c(5, 0, 4, 1), 'right'),
        L('Anvil', c(5, 0, 3, .9), 'right'),
        L('Chest', c(5, 0, 2, .8), 'right'),
        L('Barrel + candle', c(5, 0, 1, 1), 'right'),
        L('Two hanging lanterns', c(3, 3, 3, .5), 'right'),
    ]
    return labels, {}


def storage(w):
    """C: barrel cask wall in a spruce frame, double chests, station bench."""
    torches(w, far=False)
    F = D - 1
    # left wall: spruce log posts at z 0 and 5, beam on top, 12 barrels on their sides
    for z in (0, F):
        w.fill(0, 0, z, 0, H - 2, z, 'spruce_log')
    w.fill(0, H - 1, 0, 0, H - 1, F, 'spruce_log', axis='z')
    icons = ('iron_ingot', 'gold_ingot', 'diamond', 'redstone')
    for i, z in enumerate(range(1, 5)):
        for y in range(3):
            w.put(0, y, z, 'barrel', axis='x')
        w.put(1, 1, z, 'item_frame', wall='-x', item=icons[i])
    # far wall: two double chests under the windows, candles on top
    for x in (1, 2, 3, 4):
        w.put(x, 0, F, 'chest', facing='-z')
    w.put(2, 1, F, 'candle', lit=True)
    w.put(3, 1, F, 'flower_pot', plant='cornflower')
    w.put(5, 0, F, 'barrel')
    w.put(5, 1, F, 'lantern')
    w.put(2, 3, F, 'blue_banner', wall='+z')
    w.put(3, 3, F, 'blue_banner', wall='+z')
    # right wall: station bench (loom, smithing table, crafting table, anvil)
    w.put(5, 0, 4, 'loom', facing='-x')
    w.put(5, 0, 3, 'smithing_table')
    w.put(5, 0, 2, 'crafting_table')
    w.put(5, 0, 1, 'anvil', axis='z')
    # centre rug and lantern, armour stand by the stair
    for x in (2, 3):
        for z in (2, 3):
            w.put(x, 0, z, 'blue_carpet')
    w.put(2, H - 1, 3, 'lantern', hanging=True)
    w.put(5, 0, 0, 'armor_stand', facing='-x')
    labels = [
        L('Cask wall: 12 barrels on their sides', c(0, 2, 3, .9), 'left'),
        L('Item-frame labels', (0.95, 1.5, 2.5), 'left'),
        L('Spruce log frame', c(0, 3, 0, .5), 'left'),
        L('Double chest + candle', c(2, 0, 5, .9), 'left'),
        L('Blue wall banners', c(2, 3, 5, .2), 'left'),
        L('Carpet rug', c(3, 0, 2, .1), 'right'),
        L('Double chest + potted cornflower', c(3, 0, 5, .9), 'right'),
        L('Barrel + lantern', c(5, 1, 5, .3), 'right'),
        L('Loom', c(5, 0, 4, 1), 'right'),
        L('Smithing table', c(5, 0, 3, 1), 'right'),
        L('Crafting table', c(5, 0, 2, 1), 'right'),
        L('Anvil', c(5, 0, 1, .9), 'right'),
        L('Hanging lantern', c(2, 3, 3, .5), 'right'),
        L('Armour stand by the stair', c(5, 1, 0, .6), 'right'),
    ]
    return labels, {}


def storage_cozy(w):
    """D: C's storage wall with B's comforts: big rug and runner, banners,
    flowers, candles, two lanterns and a corner bookshelf stack. Drawn with
    the stair opening at the far left (STAIR_OPEN, x 0..1): the cask wall
    starts one block in from the stair wall so the way in stays clear."""
    torches(w, far=False)
    F = D - 1
    z_post = STAIR_OPEN[1] - STAIR_OPEN[0]      # 1: the frame's post, beside the way in
    casks = range(z_post + 1, D)                # z 2..5: 4 columns of 3, into the far corner
    # left wall: the cask wall, its post beside the way in, its last column in the far corner
    w.fill(0, 0, z_post, 0, H - 2, z_post, 'spruce_log')
    w.fill(0, H - 1, z_post, 0, H - 1, F, 'spruce_log', axis='z')
    icons = ('iron_ingot', 'gold_ingot', 'diamond', 'redstone')
    for i, z in enumerate(casks):
        for y in range(3):
            w.put(0, y, z, 'barrel', axis='x')
        w.put(1, 1, z, 'item_frame', wall='-x', item=icons[i])
    # far wall: two double chests (the left one under the last cask label), a flower,
    # a candle and a flower on top
    for x in (1, 2, 3, 4):
        w.put(x, 0, F, 'chest', facing='-z')
    w.put(2, 1, F, 'flower_pot', plant='red_tulip')
    w.put(3, 1, F, 'candle', lit=True)
    w.put(4, 1, F, 'flower_pot', plant='cornflower')
    w.put(2, 3, F, 'red_banner', wall='+z')
    w.put(3, 3, F, 'blue_banner', wall='+z')
    # far right corner: bookshelves 2 high with a candle on top
    w.fill(5, 0, F, 5, 1, F, 'bookshelf')
    w.put(5, 2, F, 'candle', lit=True)
    # right wall: the C station bench, a candle on the crafting table
    w.put(5, 0, 4, 'loom', facing='-x')
    w.put(5, 0, 3, 'smithing_table')
    w.put(5, 0, 2, 'crafting_table')
    w.put(5, 1, 2, 'candle', lit=True)
    w.put(5, 0, 1, 'anvil', axis='z')
    w.put(5, 0, 0, 'armor_stand', facing='-x')
    # rug (x 1..4, z 1..4): RUG_BORDER edge, RUG_CENTRE middle; runner to the stair
    for x in range(1, 5):
        for z in range(1, 5):
            edge = x in (1, 4) or z in (1, 4)
            w.put(x, 0, z, RUG_BORDER if edge else RUG_CENTRE)
    for x in range(STAIR_OPEN[0], STAIR_OPEN[1] + 1):
        w.put(x, 0, 0, RUG_BORDER)
    w.put(2, H - 1, 2, 'lantern', hanging=True)
    w.put(3, H - 1, 3, 'lantern', hanging=True)
    zc = (casks[0] + casks[-1]) / 2
    labels = [
        L(f'Cask wall: {3 * len(casks)} barrels on their sides', c(0, 2, round(zc), .9), 'left'),
        L('Item-frame labels', (0.95, 1.5, zc + .5), 'left'),
        L('Spruce log frame, its post beside the way in', c(0, 3, z_post, .5), 'left'),
        L('Double chest + potted tulip', (1.5, 0.9, 5.7), 'left'),
        L('Red + blue wall banners', c(2, 3, 5, .2), 'left'),
        L('Rug: blue border, white centre', c(2, 0, 2, .1), 'left'),
        L('Carpet runner to the stair (far left)', (0.4, 0.1, 0.35), 'left'),
        L('Double chest + candle, potted cornflower', (4.5, 0.9, 5.7), 'right'),
        L('Bookshelves (2) + candle', (5.5, 1.6, 5.25), 'right'),
        L('Loom', c(5, 0, 4, 1), 'right'),
        L('Smithing table', c(5, 0, 3, 1), 'right'),
        L('Crafting table + candle', c(5, 0, 2, 1), 'right'),
        L('Anvil', c(5, 0, 1, .9), 'right'),
        L('Two hanging lanterns', c(3, 3, 3, .5), 'right'),
        L('Armour stand, front-right corner', c(5, 0, 0, .9), 'right'),
    ]
    return labels, {}


OPTIONS = {   # key: (title, builder, short description for the sheet)
    'current': ('As built today', current,
                ['One flat row of stations on the far wall,', 'torches between the windows.']),
    'smithy': ('A  Smithy', smithy,
               ['Forge under a stone-brick hood, anvil on', 'a hearth, quench cauldron, tool frames.']),
    'weaver': ('B  Weaver', weaver,
               ['Loom between banners, bookshelf wall with', 'candles, carpet rug, potted flowers.']),
    'storage': ('C  Storage wall', storage,
                ['12-barrel cask wall in a spruce frame,', '2 double chests, station bench.']),
    'storage_cozy': ('D  Storage wall + rug', storage_cozy,
                     ['C with B\'s comforts: 4 x 4 rug and runner,', 'banners, flowers, candles, bookshelves.']),
}


# ------------------------------------------------------------------ checks and counts
def check(key, w, opening=OLD_STAIR_OPEN):
    """Every option keeps the stations, 3 chests' worth of storage and a
    clear way in from the stair."""
    names = Counter()
    for x in range(W):
        for y in range(H):
            for z in range(D):
                b = w.get(x, y, z)
                if b is not None:
                    names[b.name] += 1
    for s in STATIONS:
        assert names[s] >= 1, (key, s)
    slots = 27 * names['chest'] + 27 * names['barrel']
    assert names['chest'] >= 3 or slots >= 81, (key, 'storage')
    free = {'lantern', 'torch'}
    for x in range(opening[0], opening[1] + 1):
        for y in (0, 1):
            b = w.get(x, y, 0)
            ok = b is None or b.name in free or b.name.endswith('_carpet')   # carpet is walkable
            assert ok, (key, 'path', x, y, b.name)
    return names


def materials(base, w):
    """Blocks the option adds or changes, by name (shell excluded)."""
    out = Counter()
    for x in range(-1, W + 1):
        for y in range(-1, H + 1):
            for z in range(-1, D + 1):
                b, b0 = w.get(x, y, z), base.get(x, y, z)
                if b is None or b.name == 'torch':        # torches are already in the room
                    continue
                if b0 is None or b0.name != b.name:
                    out[b.name] += 1
    return out


OWNED = {'chest': 3, 'anvil': 1, 'smithing_table': 1, 'loom': 1, 'crafting_table': 1}  # USER
NICE = {'water_cauldron': 'cauldron (filled with water)', 'flower_pot': 'flower pot',
        'item_frame': 'item frame', 'armor_stand': 'armour stand'}


def nice(name):
    return NICE.get(name, name.replace('_', ' '))


def write_md(results):
    lines = [
        '# Tall tower, floor 2 workshop: decorating options',
        '',
        'Generated by `tower_workshop_options.py` (do not edit by hand). The real tall '
        'tower, floor 2: a 6 x 6 workshop (USER) with two 1 x 2 windows on the far wall and '
        'two on the right wall, the stair up and down at the front. The furnishing is a '
        'proposal; every option keeps 3 chests (or more storage), the anvil, smithing table, '
        'loom and crafting table, keeps the way in from the stair clear and uses only easy '
        'survival blocks.',
        '',
        '"In the room" counts every block the option places; "New to get" leaves out what '
        'is already in the room (3 chests, anvil, smithing table, loom, crafting table). The two '
        'far-wall torches come down (the hood or banners take their place; reuse them '
        'elsewhere) and the two right-wall torches stay. Banners, flower pots, item frames and '
        'the armour stand are counted as one item each; each flower pot holds one flower '
        '(tulip, cornflower or oxeye daisy, as labelled). Option A\'s hearth replaces 4 '
        'floor stone bricks with polished andesite.',
    ]
    for key, (title, desc, mats) in results.items():
        lines += ['', f'## {title}', '', ' '.join(desc), '',
                  '| Block | In the room | New to get |', '|---|---|---|']
        for name, n in sorted(mats.items(), key=lambda kv: (-kv[1], kv[0])):
            lines.append(f'| {nice(name)} | {n} | {max(0, n - OWNED.get(name, 0))} |')
        new = sum(max(0, n - OWNED.get(k, 0)) for k, n in mats.items())
        lines += ['', f'New blocks to get: {new}.']
    path = os.path.join(HERE, 'tower_workshop_options.md')
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'wrote {path}')


# ------------------------------------------------------------------ renders
def wall_cells(left=False):
    base = shell(left)
    cells = []
    for x in range(-1, W + 1):
        for z in range(-2 - STAIR_DEPTH, D + 1):
            b = base.get(x, PLAN_CUT, z)
            if b is not None and b.name != 'stone_brick_stairs':
                cells.append((x, z))
    return cells


def stair_arrows(left):
    """[(from, to)] in plan (x, z): each flight drawn as an arrow, uphill or downhill."""
    if left:
        x0, x1 = FLIGHT_X[0] + .2, FLIGHT_X[1] + .8
        return [((x0, UP_Z + .5), (x1, UP_Z + .5)), ((x0, DOWN_Z + .5), (x1, DOWN_Z + .5))]
    zm = -1 - STAIR_DEPTH / 2
    return [((DOWN_X[1] + .8, zm), (DOWN_X[0] + .2, zm)), ((UP_X[0] + .2, zm), (UP_X[1] + .8, zm))]


def plan_overlay(left=False):
    return lambda canvas, to_canvas: _plan_overlay(canvas, to_canvas, left)


def _plan_overlay(canvas, to_canvas, left):
    """Shade the wall tops; arrows up and down the two stair flights."""
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = PLAN_CUT + 1
    for x, z in wall_cells(left):
        d.polygon([to_canvas((x, y, z)), to_canvas((x + 1, y, z)),
                   to_canvas((x + 1, y, z + 1)), to_canvas((x, y, z + 1))], fill=WALL_TINT)
    for (xa, za), (xb, zb) in stair_arrows(left):
        a, b = to_canvas((xa, y, za)), to_canvas((xb, y, zb))
        d.line([a, b], fill=(30, 30, 30, 255), width=6)
        s = 1 if b[0] > a[0] else -1
        d.polygon([b, (b[0] - s * 28, b[1] - 16), (b[0] - s * 28, b[1] + 16)],
                  fill=(30, 30, 30, 255))
    canvas.alpha_composite(layer)


def plan(key, w, labels, title, left=False):
    path = f'{OUT}/tower_workshop_{key}_plan.png'
    keep = [l for l in labels if l.at[1] <= PLAN_CUT + 1.01]
    if left:
        extra = [L('Stair down (to floor 1)', (FLIGHT_X[1] + .5, PLAN_CUT + 1, DOWN_Z + .5), 'right'),
                 L('Stair up (to floor 3)', (FLIGHT_X[1] + .5, PLAN_CUT + 1, UP_Z + .5), 'right'),
                 L('Stair landing', (STAIR_OPEN[0] + 1, PLAN_CUT + 1, -1 - STAIR_DEPTH / 2), 'left'),
                 L('Way in from the stair, at the far left: keep clear',
                   (STAIR_OPEN[1] + .5, 0, -0.5), 'left')]
        note = NOTE + ' The stair opens at the far left of the stair wall (USER). Shaded = walls.'
    else:
        extra = [L('Stair down (to floor 1)', (DOWN_X[0] + .5, PLAN_CUT + 1, -1 - STAIR_DEPTH / 2),
                   'left'),
                 L('Stair up (to floor 3)', (UP_X[1] + .5, PLAN_CUT + 1, -1 - STAIR_DEPTH / 2),
                   'right'),
                 L('Way in from the stair: keep clear', (OLD_STAIR_OPEN[0] + 1, 0, 0.5), 'left')]
        note = NOTE + ' Shaded = walls.'
    render(w, ortho('top'), path, labels=keep + extra, clip={'y': (None, PLAN_CUT)},
           title=f'Tower workshop, floor 2: {title} (plan, cut at 2 blocks up, front at the bottom)',
           note=note, grid=True, overlay=plan_overlay(left),
           min_long_side=MIN_SIDE, style=STYLE)
    return path


CUT_VIEWS = {   # view: (camera, clip of x, keeps labels whose x is in this range, walls shown)
    'right': ('front-left', (1, None), (1, W + 1), 'far and right walls'),
    'left': ('front-right', (-1, W - 2), (-1, W - 1), 'far and left walls'),
}


def without_floating_frames(w, xclip):
    """A copy without item frames whose backing block is cut away by xclip."""
    lo, hi = xclip
    out = World()
    for (x, y, z), b in w.items():
        if b.name == 'item_frame':
            wall = b.props.get('wall')
            if (wall == '-x' and lo is not None and x - 1 < lo) or \
               (wall == '+x' and hi is not None and x + 1 > hi):
                continue
        out.blocks[(x, y, z)] = b
    return out


def cutaway(key, w, labels, title, view='right', path=None, bare=False):
    cam, xclip, xr, walls = CUT_VIEWS[view]
    path = path or f'{OUT}/tower_workshop_{key}_cutaway_{view}.png'
    keep = [L(l.text, l.at, 'auto') for l in labels if xr[0] <= l.at[0] < xr[1]]
    kw = {} if bare else dict(labels=keep, title=f'Tower workshop, floor 2: {title}: '
                                                 f'cutaway onto the {walls}', note=NOTE)
    yaw = CUT_YAW if cam == 'front-left' else 90 - CUT_YAW
    w = without_floating_frames(w, xclip)
    render(w, iso(cam, yaw=yaw, pitch=CUT_PITCH), path,
           clip={'x': xclip, 'y': (-1, H - 1), 'z': (0, None)},
           min_long_side=MIN_SIDE, style=STYLE, **kw)
    return path


def trim(im, pad=16):
    """Crop a tile to its drawn content (anything not background)."""
    from PIL import ImageChops
    diff = ImageChops.difference(im, Image.new('RGB', im.size, BG)).convert('L')
    box = diff.point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad),
                    min(im.height, y1 + pad)))


def sheet(rows):
    """rows: [(title, desc lines, cutaway tile, plan tile)]."""
    tiles = []
    for title, desc, cut, pl in rows:
        a = trim(Image.open(cut).convert('RGB'))
        a = a.resize((TILE_W, round(a.height * TILE_W / a.width)), Image.LANCZOS)
        b = trim(Image.open(pl).convert('RGB'))
        b = b.resize((TILE_W, round(b.height * TILE_W / b.width)), Image.LANCZOS)
        tiles.append((title, desc, a, b))
    n = len(tiles)
    head = 80
    ch = max(t[2].height for t in tiles)
    ph = max(t[3].height for t in tiles)
    Wpx = 2 * SHEET_MARGIN + n * TILE_W + (n - 1) * SHEET_GAP
    Hpx = 2 * SHEET_MARGIN + head + SHEET_TITLE_H + ch + SHEET_GAP + ph + 20
    im = Image.new('RGB', (Wpx, Hpx), BG)
    d = ImageDraw.Draw(im)
    d.text((SHEET_MARGIN, SHEET_MARGIN),
           'Tall tower, floor 2 workshop: decorating options (6 x 6, stair at the front)',
           font=font(44), fill=INK)
    for i, (title, desc, a, b) in enumerate(tiles):
        x = SHEET_MARGIN + i * (TILE_W + SHEET_GAP)
        y = SHEET_MARGIN + head
        d.rounded_rectangle((x - 6, y - 6, x + TILE_W + 6, Hpx - SHEET_MARGIN + 6), 14,
                            fill=BG, outline=(200, 196, 188), width=2)
        d.text((x + 14, y + 8), title, font=font(34), fill=INK)
        for j, line in enumerate(desc):
            d.text((x + 14, y + 58 + j * 30), line, font=font(24, bold=False), fill=INK)
        im.paste(a, (x, y + SHEET_TITLE_H + ch - a.height))
        im.paste(b, (x, y + SHEET_TITLE_H + ch + SHEET_GAP))
    path = f'{OUT}/tower_workshop_compare.png'
    im.save(path)
    print(f'wrote {path}  {Wpx}x{Hpx}')


CURRENT = 'storage_cozy'       # USER: the design chosen for the room (option D)
LEFT_STAIR = {'storage_cozy'}  # USER: drawn with the stair opening at the far left (D only)
CURRENT_TITLE = 'storage wall and rug'


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    current = '--current' in args
    os.makedirs(TILES, exist_ok=True)
    results, rows = {}, []
    for key, (title, build, desc) in OPTIONS.items():
        left = key in LEFT_STAIR
        base, w = shell(left), shell(left)
        labels, _ = build(w)
        names = check(key, w, STAIR_OPEN if left else OLD_STAIR_OPEN)
        mats = materials(base, w)
        print(f'{key}: chests {names["chest"]}, barrels {names["barrel"]}; '
              + ', '.join(f'{nice(k)} {v}' for k, v in sorted(mats.items())))
        if key != 'current':
            results[key] = (title, desc, mats)
        if current:
            if key == CURRENT:
                plan(key, w, labels, CURRENT_TITLE, left)
                for view in CUT_VIEWS:
                    cutaway(key, w, labels, CURRENT_TITLE, view)
            continue
        plan(key, w, labels, title, left)
        for view in CUT_VIEWS:
            cutaway(key, w, labels, title, view)
        tile_cut = cutaway(key, w, [], title, path=f'{TILES}/{key}_cut.png', bare=True)
        tile_plan = f'{TILES}/{key}_plan.png'
        render(w, ortho('top'), tile_plan, clip={'y': (None, PLAN_CUT)}, overlay=plan_overlay(left),
               min_long_side=1000, style=STYLE)
        rows.append((title, desc, tile_cut, tile_plan))
    if not current:
        sheet(rows)
    write_md(results)


if __name__ == '__main__':
    main()
