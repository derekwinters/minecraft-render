"""Apothecary: the build itself (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward): a
shop and workroom for brewing, with the resident cleric's corner, a herb-drying
loft above and a walled herb garden behind. A grey stone ground storey (the
shop at the front, the workroom behind the counter) under a jettied
timber-and-plaster loft and a steep deepslate-tile gable roof, a stone chimney
on the east wall over a simmering cauldron. The 'dark' colourway (deepslate-
brick band) sets it apart from the tavern (the 'light' one) and suits the
slightly eerie trade.
Looking at the front: x runs left -> right along the front, y is up, z runs
INTO the building (z = 0 is the stone front face plane; the loft juts out one
block in front of it, to z = -1, and one behind, to z = 11).

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json) through its Roles resolver and the castlekit Canvas / parts.
Build-specific roles (plaster, frame, counter, ...) are role overrides here;
nothing in castlekit changes.

The building (x 0..14, z 0..10 stone; the loft z -1..11):
    ground     y 63..68: spruce floor y 63, walking y 64; cobblestone plinth,
               stone-brick walls (weathered as the style), a deepslate-brick
               band at y 68.
               shop (z 1..3): display ledges in the front windows with potions
               in item frames, potion shelves (bookshelves with item frames)
               on the west wall, a customers' bench, a warm lantern.
               counter (z 4): stripped spruce x 2..9 with pots, a candle, a
               potion frame and an amethyst cluster on it; the gap at x 10
               leads behind it; shelves x 11..13 face the shop.
               workroom (z 5..9): three cauldrons (water, potion, empty), a
               work table and lectern, shelves, herbs hung to dry from the
               ceiling, a soul lantern, and the simmering cauldron over a
               campfire in the east-wall hearth.
               CLERIC'S CORNER (back-west, x 1..3, z 8..9): the bed (x 1, head
               against the back wall) under a low dark-oak canopy, the brewing
               stand (the cleric's job block) right beside the bed's head, a
               water cauldron next to it.
               Barrels of ingredients are stacked under the stair.
    jetty      y 69: the loft floor, its dark-oak sill beams jutting one block
               out over the front and the back on dark-oak corbels
    loft       y 70..73: timber frame (dark-oak posts, sill and plate) with
               calcite plaster infill; one open drying loft and store: herbs
               (hanging roots) hung from the ceiling, barrels and chests on the
               west wall, the ingredient library (bookshelves with labelled
               item frames, an amethyst cluster) on the east wall, a writing
               desk under the front windows, a soul lantern, cobwebs.
    roof       45-degree deepslate-tile gable, ridge along x at y 81, eaves at
               the plate (y 74) one block out past the jetty; plastered gables,
               a purple-glass window in the west gable (the odd accent)
    chimney    3 wide outside the east wall, up from the hearth to y 82, a
               campfire between two slabs on top (y 83)
    garden     walled kitchen garden behind (x 0..14, z 11..21): nether wart
               on soul sand, flower beds, sweet berry bushes, mushrooms on
               podzol in the shade of the back jetty and a slab pergola, a
               potting bench, a composter, a rain cauldron, a soul lantern on a
               post, a gate in the back wall.
The stair: one straight spruce flight along the back wall (z 9) rises west
from x 12 (approached from x 13) to the loft (top tread x 7, landing x 6).

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
The issue gave no measurements: every size here is an ESTIMATE. The one bed
near the brewing stand is from the issue (USER).
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                        # noqa: E402
from castlekit import Style, parts, Canvas           # noqa: E402

# ---------------------------------------------------------------- the site
GROUND = 64             # ESTIMATE: walking level outside, in the shop and the garden (grass at y 63); parameter
SOIL_DEPTH = 3          # ESTIMATE: dirt rows under the grass (y 60..62); no cellar
SITE_X0, SITE_X1 = -6, 20    # ESTIMATE: context ground x range (27 wide)
SITE_Z0, SITE_Z1 = -8, 24    # ESTIMATE: context ground z range (front yard 8 deep, 3 behind the garden)

# ---------------------------------------------------------------- footprint
X0, X1 = 0, 14          # ESTIMATE: stone storey x range (15 wide, walls 1 thick); smaller than the tavern
Z0, Z1 = 0, 10          # ESTIMATE: stone storey z range (11 deep, as the tavern)
JETTY = 1               # ESTIMATE: the loft juts this far out over the front and the back

# ---------------------------------------------------------------- heights (walking levels)
STONE_ROWS = 5          # ESTIMATE: stone storey rows y 64..68 (5 clear under the loft floor)
F_UPPER = GROUND + STONE_ROWS + 1       # COUNT: loft walking level = 70 (floor / jetty y 69)
UPPER_ROWS = 4          # ESTIMATE: loft wall rows y 70..73
PLATE_Y = F_UPPER + UPPER_ROWS          # COUNT: wall plate and ceiling y 74
PLINTH_ROWS = 1         # ESTIMATE: cobblestone rows at the foot of the stone storey
BAND_Y = GROUND + STONE_ROWS - 1        # COUNT: deepslate-brick band y 68, the top stone row
ROOF_OVERHANG = 1       # ESTIMATE: eaves one block past the jetty
EAVE_Z0 = Z0 - JETTY - ROOF_OVERHANG    # COUNT: front eave row z = -2
EAVE_Z1 = Z1 + JETTY + ROOF_OVERHANG    # COUNT: back eave row z = 12
RIDGE_Z = (EAVE_Z0 + EAVE_Z1) // 2      # COUNT: ridge row z = 5
RIDGE_Y = PLATE_Y + (RIDGE_Z - EAVE_Z0)   # COUNT: 45-degree roof, ridge y = 81
VERGE = 1               # ESTIMATE: roof runs one block past each gable

# ---------------------------------------------------------------- frame and openings
POSTS_X = (0, 5, 9, 14)      # ESTIMATE: loft posts on the front and back walls
POSTS_Z = (-1, 5, 11)        # ESTIMATE: loft posts on the gable walls
DOOR_X = 7              # ESTIMATE: front door (shop), centred
BACK_DOOR_X = 5         # ESTIMATE: back door from the workroom into the garden
WIN_H = 2               # ESTIMATE: window height, both storeys
WIN_FRONT = (2, 3, 4, 10, 11, 12)       # ESTIMATE: shop display windows, three either side of the door
WIN_BACK = (2,)                         # ESTIMATE: small window over the brewing stand
WIN_WEST = (2, 8)                       # ESTIMATE: west windows (z): shop, over the cleric's bed
WIN_EAST = (2, 9)                       # ESTIMATE: east windows (z): shop, stair foot
UP_WIN_FRONT = (2, 3, 7, 11, 12)        # ESTIMATE: loft front windows (x)
UP_WIN_BACK = (2, 3, 11, 12)            # ESTIMATE: loft back windows (x), over the garden
UP_WIN_WEST = (2, 8)                    # ESTIMATE: loft west windows (z)
UP_WIN_EAST = (9,)                      # ESTIMATE: loft east window (z), clear of the library shelves

# ---------------------------------------------------------------- shop and counter
SHOP_Z = (1, 3)         # ESTIMATE: shop floor between the front wall and the counter line
COUNTER_Z = 4           # ESTIMATE: the counter / shelf line dividing shop and workroom
COUNTER_X = (2, 9)      # ESTIMATE: stripped-spruce counter x 2..9 (8 long)
GAP_X = 10              # COUNT: the gap behind the counter (one cell)
SHELF_X = (11, 13)      # COUNT: bookshelves 2 high on the counter line, east of the gap, facing the shop
LEDGE_X = ((3, 4), (10, 12))            # ESTIMATE: display ledges in the front windows (dark-oak slabs)
BENCH_Z = (2, 3)        # ESTIMATE: customers' bench against the east wall (x 13)

# ---------------------------------------------------------------- workroom
WORK_Z = (COUNTER_Z + 1, Z1 - 1)        # COUNT: workroom z 5..9
CAULDRONS_X = (4, 5, 6)                 # ESTIMATE: three cauldrons at z 6 (water, potion, empty)
CAULDRON_Z = 6          # ESTIMATE
TABLE_X = (8, 9)        # ESTIMATE: work table (dark-oak top slabs) at z 6
LECTERN_X = 10          # ESTIMATE: recipe lectern at z 6
HEARTH_Z = 6            # ESTIMATE: simmering cauldron over a campfire in the east wall
CHIMNEY_X = X1 + 1      # COUNT: the stack stands against the east wall outside, x = 15
CHIMNEY_Z = (HEARTH_Z - 1, HEARTH_Z + 1)   # COUNT: 3 wide, z 5..7
CHIMNEY_TOP = RIDGE_Y + 1               # COUNT: last stack row y 82; campfire y 83

# ---------------------------------------------------------------- the cleric's corner
BED_X = 1               # ESTIMATE: the bed along the west wall
BED_Z = (8, 9)          # ESTIMATE: foot z 8, head z 9 against the back wall
BREW = (2, Z1 - 1)      # ESTIMATE: the brewing stand (job block) right beside the bed's head, (x, z) = (2, 9)
BREW_WATER_X = 3        # ESTIMATE: water cauldron beside the brewing stand
CANOPY_Y = GROUND + 2   # ESTIMATE: low dark-oak canopy (top slabs) over the nook, y 66
CANOPY_X = (1, 3)       # ESTIMATE: canopy x 1..3 over z 8..9

# ---------------------------------------------------------------- the stair (straight, along the back wall)
STAIR_Z = Z1 - 1        # COUNT: 1-wide stair strip z 9
UP_X = 12               # ESTIMATE: first tread (block y 64), approached from x 13; rises toward -x
UP_TREADS = F_UPPER - GROUND             # COUNT: 6 treads, x 12..7
LANDING_X = UP_X - UP_TREADS             # COUNT: loft landing x = 6
HEADROOM = 3            # ESTIMATE: clear rows over every tread

# ---------------------------------------------------------------- the walled garden
GARDEN_Z1 = 21          # ESTIMATE: garden back wall z 21 (garden z 11..20 inside, 10 deep)
GARDEN_WALL_ROWS = 2    # ESTIMATE: a cobblestone row with a stone-brick wall coping (y 64..65): low enough to see the beds over
GARDEN_PATH_X = BACK_DOOR_X              # COUNT: path from the back door straight to the gate
GARDEN_CROSS_Z = 16     # ESTIMATE: cross path along x
WART_BED = (1, 4, 12, 15)               # ESTIMATE: nether wart on soul sand, x 1..4, z 12..15
FLOWER_BEDS = (6, 9, 12, 15)            # ESTIMATE: flower beds x 6..9, z 12..15
SHADE = (10, 13, 11, 14)                # ESTIMATE: mushroom corner under the jetty and a slab pergola, x 10..13, z 11..14
PERGOLA_Y = GROUND + 3                  # ESTIMATE: pergola slabs y 67 (2 clear rows under, plus one)
BERRY_ROWS = ((1, 17), (1, 20))         # ESTIMATE: sweet berry bushes along x 1..4 at z 17..20 (west wall side)
LIGHTS_MAX = 16         # ESTIMATE: cap on light sources (lanterns, candles, fires): glow stays subtle

INSIDE_X = (X0 + 1, X1 - 1)              # COUNT: interior x 1..13
INSIDE_Z = (Z0 + 1, Z1 - 1)              # COUNT: ground interior z 1..9
UP_Z = (Z0 - JETTY, Z1 + JETTY)          # COUNT: loft walls z -1 and 11
SIGN_X = 9              # ESTIMATE: hanging sign on a fence arm right of the door
SIGN_Y = GROUND + 2     # ESTIMATE: sign block y 66 (arm y 67)
PATH_X = (6, 8)         # ESTIMATE: 3-wide dirt path to the front door


def roof_y(z):
    """Roof row height over row z (eaves at the plate, 45 degrees to the ridge)."""
    return RIDGE_Y - abs(z - RIDGE_Z)


def up_flight():
    """[(x, y, z)] of the treads, lowest first: block y GROUND .. F_UPPER-1,
    rising toward -x along z = STAIR_Z."""
    return [(UP_X - k, GROUND + k, STAIR_Z) for k in range(UP_TREADS)]


def stair_clear():
    """Cells that must stay empty: HEADROOM rows over every tread."""
    keep = set()
    for x, y, z in up_flight():
        for dy in range(1, HEADROOM + 1):
            keep.add((x, y + dy, z))
    return keep


# ---------------------------------------------------------------- build
def build():
    """Returns (World, info)."""
    st = Style('greymantle')
    R = st.roles('dark', overrides={
        'soil': 'dirt',
        'floor_boards': 'spruce_planks', 'ceiling': 'spruce_planks',
        'frame': 'dark_oak_log', 'plaster': 'calcite', 'corbel': 'dark_oak_stairs',
        'counter': 'stripped_spruce_log', 'table': 'dark_oak_slab', 'canopy': 'dark_oak_slab',
        'bench': 'spruce_stairs', 'tread': 'spruce_stairs', 'railing': 'spruce_fence',
        'sign': 'spruce_hanging_sign', 'arm': 'spruce_fence', 'shelf': 'bookshelf',
        'barrel': 'barrel', 'chest': 'chest', 'brewing': 'brewing_stand', 'cauldron': 'cauldron',
        'lectern': 'lectern', 'pot': 'flower_pot', 'frame_item': 'item_frame',
        'candle': 'candle', 'fire': 'campfire', 'hearth': 'deepslate_bricks',
        'soul_lantern': 'soul_lantern', 'herbs': 'hanging_roots', 'cobweb': 'cobweb',
        'amethyst': 'amethyst_cluster', 'odd_glass': 'purple_stained_glass_pane',
        'cleric_bed': 'white_bed',
        'soul_sand': 'soul_sand', 'wart': 'nether_wart', 'berries': 'sweet_berry_bush',
        'mush_bed': 'podzol', 'mush_red': 'red_mushroom', 'mush_brown': 'brown_mushroom',
        'composter': 'composter', 'garden_gate': 'spruce_fence_gate',
        'pergola': 'dark_oak_slab', 'pergola_post': 'spruce_fence',
    })
    w = World()
    c = Canvas(w, roles=R)

    terrain(c)
    ground_storey(c)
    upper_storey(c)
    roof(c)
    chimney(c)
    stairs(c)
    shop(c)
    workroom(c)
    cleric_corner(c)
    loft(c)
    garden(c)
    entrance(c)
    st.weather(w)

    walk, seen = walk_check(w)
    info = dict(walk=walk, seen=seen, count=len(w.blocks), up=up_flight())
    return w, info


def terrain(c):
    """Flat grass with dirt below; a few oaks round the plot."""
    for x in range(SITE_X0, SITE_X1 + 1):
        for z in range(SITE_Z0, SITE_Z1 + 1):
            c.put(x, GROUND - 1, z, 'pad')
            for y in range(GROUND - 1 - SOIL_DEPTH, GROUND - 1):
                c.put(x, y, z, 'soil')
    for x, z, s in ((-4, 19, 4), (18, -5, 5)):
        parts.tree(c, x, GROUND, z, seed=s)


def ground_storey(c):
    """Stone walls y 64..68, spruce floor y 63, the jetty / loft floor y 69."""
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in range(GROUND, GROUND + STONE_ROWS):
                    role = 'base' if y < GROUND + PLINTH_ROWS else 'accent_a' if y == BAND_Y else 'wall'
                    c.put(x, y, z, role)
            else:
                c.put(x, GROUND - 1, z, 'floor_boards')
    for y in range(GROUND + 1, GROUND + 1 + WIN_H):
        for x in WIN_FRONT:
            c.put(x, y, Z0, 'glass', axis='x')
        for x in WIN_BACK:
            c.put(x, y, Z1, 'glass', axis='x')
        for z in WIN_WEST:
            c.put(X0, y, z, 'glass', axis='z')
        for z in WIN_EAST:
            c.put(X1, y, z, 'glass', axis='z')
    c.door(DOOR_X, GROUND, Z0, facing='-z', hinge='left')
    c.put(DOOR_X, GROUND + 2, Z0, 'feature')
    c.door(BACK_DOOR_X, GROUND, Z1, facing='+z', hinge='right')
    c.put(BACK_DOOR_X, GROUND + 2, Z1, 'feature')
    y = F_UPPER - 1                                   # loft floor / jetty
    for x in range(X0, X1 + 1):
        for z in range(UP_Z[0], UP_Z[1] + 1):
            if z in UP_Z:
                c.put(x, y, z, 'frame', axis='x')
            elif x in (X0, X1):
                c.put(x, y, z, 'frame', axis='z')
            else:
                c.put(x, y, z, 'floor_boards')
    for x in POSTS_X:                                 # corbels under the jetty
        c.put(x, y - 1, UP_Z[0], 'corbel', facing='+z', half='top')
        c.put(x, y - 1, UP_Z[1], 'corbel', facing='-z', half='top')


def upper_storey(c):
    """Timber-framed loft walls y 70..73 (posts, plaster infill), plate and
    ceiling y 74, windows."""
    zf, zb = UP_Z
    for y in range(F_UPPER, PLATE_Y):
        for x in range(X0, X1 + 1):
            for z in (zf, zb):
                c.put(x, y, z, 'frame' if x in POSTS_X else 'plaster')
        for z in range(zf + 1, zb):
            for x in (X0, X1):
                c.put(x, y, z, 'frame' if z in POSTS_Z else 'plaster')
    for x in range(X0, X1 + 1):                      # plate
        for z in (zf, zb):
            c.put(x, PLATE_Y, z, 'frame', axis='x')
    for z in range(zf + 1, zb):
        for x in (X0, X1):
            c.put(x, PLATE_Y, z, 'frame', axis='z')
        for x in range(X0 + 1, X1):
            c.put(x, PLATE_Y, z, 'ceiling')
    for y in range(F_UPPER + 1, F_UPPER + 1 + WIN_H):
        for x in UP_WIN_FRONT:
            c.put(x, y, zf, 'glass', axis='x')
        for x in UP_WIN_BACK:
            c.put(x, y, zb, 'glass', axis='x')
        for z in UP_WIN_WEST:
            c.put(X0, y, z, 'glass', axis='z')
        for z in UP_WIN_EAST:
            c.put(X1, y, z, 'glass', axis='z')


def roof(c):
    """45-degree deepslate-tile gable, ridge along x; plastered gable ends
    with a centre post; the chimney stack keeps its cells; the west gable
    window has purple glass (the east one is behind the chimney)."""
    for z in range(EAVE_Z0, EAVE_Z1 + 1):
        y = roof_y(z)
        f = '+z' if z < RIDGE_Z else '-z' if z > RIDGE_Z else None
        for x in range(X0 - VERGE, X1 + VERGE + 1):
            if x == CHIMNEY_X and CHIMNEY_Z[0] <= z <= CHIMNEY_Z[1]:
                continue
            if f is None:
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing=f)
    for x in (X0, X1):
        for z in range(UP_Z[0] + 1, UP_Z[1]):
            for y in range(PLATE_Y + 1, roof_y(z)):
                c.put(x, y, z, 'frame' if z == RIDGE_Z else 'plaster', **({'axis': 'y'} if z == RIDGE_Z else {}))
    for y in (PLATE_Y + 3, PLATE_Y + 4):
        for z in (RIDGE_Z - 1, RIDGE_Z + 1):
            c.put(X0, y, z, 'odd_glass', axis='z')
            c.put(X1, y, z, 'glass', axis='z')


def chimney(c):
    """Stack outside the east wall from the ground to y 82, a campfire on
    top; the hearth in the wall: a campfire with a filled cauldron simmering
    on it, deepslate-brick jambs and lintel, a hearthstone and a mantel."""
    z0, z1 = CHIMNEY_Z
    for y in range(GROUND - 1, CHIMNEY_TOP + 1):
        for z in range(z0, z1 + 1):
            c.put(CHIMNEY_X, y, z, 'base' if y < GROUND + PLINTH_ROWS else 'wall')
    c.put(CHIMNEY_X, CHIMNEY_TOP + 1, z0, 'trim_slab')
    c.put(CHIMNEY_X, CHIMNEY_TOP + 1, z1, 'trim_slab')
    c.put(CHIMNEY_X, CHIMNEY_TOP + 1, HEARTH_Z, 'fire', facing='-x')
    c.put(X1, GROUND, HEARTH_Z, 'fire', facing='-x')
    c.put(X1, GROUND + 1, HEARTH_Z, 'cauldron', level=2, fill='potion')
    for z in (HEARTH_Z - 1, HEARTH_Z + 1):
        for y in (GROUND, GROUND + 1, GROUND + 2):
            c.put(X1, y, z, 'hearth')
    c.put(X1, GROUND + 2, HEARTH_Z, 'hearth')
    for z in (HEARTH_Z - 1, HEARTH_Z, HEARTH_Z + 1):
        c.put(X1 - 1, GROUND - 1, z, 'hearth')                        # hearthstone
        c.put(X1 - 1, GROUND + 2, z, 'trim_stairs', facing='+x', half='top')   # mantel


def stairs(c):
    """The spruce flight along the back wall; barrels of ingredients stacked
    under it (2 high where the tread allows); the loft floor cut away over
    it and a railing round the opening."""
    keep = stair_clear()
    for p in keep:
        c.remove(*p)
    for x, y, z in up_flight():
        c.put(x, y, z, 'tread', facing='-x', half='bottom')
        for yy in range(GROUND, min(y, GROUND + 2)):
            c.put(x, yy, z, 'barrel', facing='+y')
    for x in range(LANDING_X + 2, UP_X + 1):           # railing on the loft side of the opening
        c.put(x, F_UPPER, STAIR_Z - 1, 'railing')


def frame(c, x, y, z, wall, item):
    c.put(x, y, z, 'frame_item', wall=wall, item=item)


def shop(c):
    """Display ledges in the front windows with potions in item frames, the
    potion shelves on the west wall, the counter and the shelves facing the
    shop, a customers' bench, a warm lantern."""
    y = GROUND
    for (xa, xb), items in zip(LEDGE_X, (('potion', 'ghast_tear'), ('potion', 'glowstone', 'potion'))):
        for x, item in zip(range(xa, xb + 1), items):
            c.put(x, y, Z0 + 1, 'table', half='top')
            frame(c, x, y + 1, Z0 + 1, '-y', item)
    for z in range(SHOP_Z[0], COUNTER_Z + 1):         # west-wall potion shelves (and the counter's west end)
        c.put(X0 + 1, y, z, 'shelf')
        c.put(X0 + 1, y + 1, z, 'shelf')
    for z, item in zip(range(SHOP_Z[0], SHOP_Z[1] + 1), ('potion', 'blaze_powder', 'potion')):
        frame(c, X0 + 2, y + 1, z, '-x', item)
    for x in range(COUNTER_X[0], COUNTER_X[1] + 1):
        c.put(x, y, COUNTER_Z, 'counter', axis='x')
    c.put(3, y + 1, COUNTER_Z, 'pot', plant='red_mushroom')
    c.put(5, y + 1, COUNTER_Z, 'candle')
    frame(c, 6, y + 1, COUNTER_Z, '-y', 'potion')
    c.put(8, y + 1, COUNTER_Z, 'amethyst')
    c.put(9, y + 1, COUNTER_Z, 'pot', plant='allium')
    for x, item in zip(range(SHELF_X[0], SHELF_X[1] + 1), ('spider_eye', 'sugar', 'magma_cream')):
        c.put(x, y, COUNTER_Z, 'shelf')
        c.put(x, y + 1, COUNTER_Z, 'shelf')
        frame(c, x, y + 1, COUNTER_Z - 1, '+z', item)
    for z in range(BENCH_Z[0], BENCH_Z[1] + 1):
        c.put(X1 - 1, y, z, 'bench', facing='+x')
    c.put(X1 - 1, y, SHOP_Z[0], 'barrel', facing='+y')
    c.put(X1 - 1, y + 1, SHOP_Z[0], 'pot', plant='blue_orchid')
    c.put(5, F_UPPER - 2, 2, 'lantern', hanging=True)


def workroom(c):
    """Three cauldrons, the work table and lectern, shelves on the west wall,
    herbs hung to dry from the ceiling, a soul lantern over the cauldrons."""
    y = GROUND
    for x, (lv, fill) in zip(CAULDRONS_X, ((3, 'water'), (2, 'potion'), (0, 'water'))):
        c.put(x, y, CAULDRON_Z, 'cauldron', level=lv, fill=fill)
    for x in range(TABLE_X[0], TABLE_X[1] + 1):
        c.put(x, y, CAULDRON_Z, 'table', half='top')
    c.put(TABLE_X[0], y + 1, CAULDRON_Z, 'pot', plant='brown_mushroom')
    frame(c, TABLE_X[1], y + 1, CAULDRON_Z, '-y', 'nether_wart')
    c.put(LECTERN_X, y, CAULDRON_Z, 'lectern', facing='+z')
    for z in (WORK_Z[0], WORK_Z[0] + 1):              # west-wall shelves with ingredient frames
        c.put(X0 + 1, y, z, 'shelf')
        c.put(X0 + 1, y + 1, z, 'shelf')
    frame(c, X0 + 2, y + 1, WORK_Z[0], '-x', 'redstone')
    frame(c, X0 + 2, y + 1, WORK_Z[0] + 1, '-x', 'gunpowder')
    for x in (3, 5, 7, 9):                             # herbs drying from the ceiling
        c.put(x, F_UPPER - 2, CAULDRON_Z + 1, 'herbs')
    c.put(5, F_UPPER - 2, CAULDRON_Z, 'soul_lantern', hanging=True)
    c.put(9, GROUND + 2, STAIR_Z, 'cobweb')            # in the gap between the barrels and the tread


def cleric_corner(c):
    """The cleric's sleeping nook in the back-west corner: the bed, the
    brewing stand (job block) beside its head, a water cauldron, a low
    dark-oak canopy, a shelf with a candle at the foot."""
    y = GROUND
    c.world.bed(BED_X, y, BED_Z[0], c.R('cleric_bed'), facing='+z')
    bx, bz = BREW
    c.put(bx, y, bz, 'brewing')
    c.put(BREW_WATER_X, y, bz, 'cauldron', level=3, fill='water')
    for x in range(CANOPY_X[0], CANOPY_X[1] + 1):
        for z in BED_Z:
            c.put(x, CANOPY_Y, z, 'canopy', half='top')
    c.put(BED_X, y, BED_Z[0] - 1, 'shelf')
    c.put(BED_X, y + 1, BED_Z[0] - 1, 'candle')


def loft(c):
    """The drying loft and store: herbs from the ceiling, barrels and chests
    on the west wall, the ingredient library on the east wall, a writing
    desk under the front windows, a soul lantern, cobwebs."""
    y = F_UPPER
    zf, zb = UP_Z
    for z in (0, 1, 2):                               # west wall: barrels 2 high, chests, barrels
        c.put(X0 + 1, y, z, 'barrel', facing='+y')
        c.put(X0 + 1, y + 1, z, 'barrel', facing='+y')
    for z in (4, 5):
        c.put(X0 + 1, y, z, 'chest', facing='+x')
    for z in (8, 9, 10):
        c.put(X0 + 1, y, z, 'barrel', facing='+y')
    icons = ('blaze_powder', 'spider_eye', 'glowstone', 'sugar', 'ghast_tear', 'magma_cream', 'redstone')
    for z in range(0, 7):                             # east wall: the ingredient library
        c.put(X1 - 1, y, z, 'shelf')
        c.put(X1 - 1, y + 1, z, 'shelf')
        frame(c, X1 - 2, y + 1, z, '+x', icons[z])
    c.put(X1 - 1, y + 2, 3, 'amethyst')
    c.put(X1 - 1, y + 2, 1, 'pot', plant='azure_bluet')
    for x in range(5, 10):                            # writing desk under the front windows
        c.put(x, y, zf + 1, 'table', half='top')
    c.put(6, y, zf + 2, 'bench', facing='+z')
    c.put(8, y, zf + 2, 'bench', facing='+z')
    c.put(7, y + 1, zf + 1, 'candle')
    c.put(5, y + 1, zf + 1, 'pot', plant='lily_of_the_valley')
    frame(c, 9, y + 1, zf + 1, '-y', 'paper')
    for x in range(3, 12, 2):                         # herbs drying in two rows
        for z in (2, 6):
            c.put(x, PLATE_Y - 1, z, 'herbs')
    c.put(7, PLATE_Y - 1, 4, 'soul_lantern', hanging=True)
    for x, z in ((X0 + 1, zf + 1), (X1 - 1, zb - 1), (X0 + 1, zb - 1)):
        c.put(x, PLATE_Y - 1, z, 'cobweb')


def garden(c):
    """Walled kitchen garden behind the building: nether wart on soul sand,
    flower beds, berry bushes, a shaded mushroom corner, paths, a potting
    bench, a composter, a rain cauldron and a soul lantern on a post."""
    z0, z1 = Z1 + 1, GARDEN_Z1
    roles = ('base', 'rail')
    for x in range(X0, X1 + 1):                        # back wall
        for k in range(GARDEN_WALL_ROWS):
            c.put(x, GROUND + k, z1, roles[k])
    for z in range(z0, z1):                            # side walls
        for x in (X0, X1):
            for k in range(GARDEN_WALL_ROWS):
                c.put(x, GROUND + k, z, roles[k])
    for k in range(GARDEN_WALL_ROWS):
        c.remove(GARDEN_PATH_X, GROUND + k, z1)
    c.put(GARDEN_PATH_X, GROUND, z1, 'garden_gate', facing='+z')
    g = GROUND - 1
    for z in range(z0, z1 + 1):                        # paths
        c.put(GARDEN_PATH_X, g, z, 'path')
    for x in range(X0 + 1, X1):
        c.put(x, g, GARDEN_CROSS_Z, 'path')
    for z in range(z1 + 1, SITE_Z1 + 1):
        c.put(GARDEN_PATH_X, g, z, 'path')
    xa, xb, za, zb = WART_BED                          # nether wart on soul sand
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            c.put(x, g, z, 'soul_sand')
            c.put(x, GROUND, z, 'wart', age=3 if (x + z) % 3 else 2)
    flowers = ('allium', 'azure_bluet', 'cornflower', 'lily_of_the_valley', 'oxeye_daisy', 'blue_orchid',
               'poppy', 'dandelion')
    xa, xb, za, zb = FLOWER_BEDS
    for i, x in enumerate(range(xa, xb + 1)):
        for j, z in enumerate(range(za, zb + 1)):
            if z == zb and x == xb:
                continue
            c.put_block(x, GROUND, z, flowers[(i * 2 + j) % len(flowers)])
    xa, xb, za, zb = SHADE                             # mushroom corner
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            c.put(x, g, z, 'mush_bed')
            if (x + z) % 2 == 0:
                c.put(x, GROUND, z, 'mush_red' if (x + 2 * z) % 3 == 0 else 'mush_brown')
    for x in range(xa, xb + 1):                        # pergola over the part beyond the jetty
        for z in range(Z1 + JETTY + 1, zb + 1):
            c.put(x, PERGOLA_Y, z, 'pergola', half='top')
    for y in range(GROUND, PERGOLA_Y):
        c.put(xa, y, zb, 'pergola_post')
    for x in range(1, 5):                              # sweet berry bushes along the west side
        for z in (BERRY_ROWS[0][1], BERRY_ROWS[1][1]):
            c.put(x, GROUND, z, 'berries', age=3 if x % 2 else 2)
    c.put(1, GROUND, 18, 'composter', level=5)
    c.put(1, GROUND, 19, 'composter', level=7)
    for x in range(10, 13):                            # potting bench along the back wall
        c.put(x, GROUND, z1 - 1, 'table', half='top')
    c.put(10, GROUND + 1, z1 - 1, 'pot', plant='red_tulip')
    c.put(12, GROUND + 1, z1 - 1, 'pot', plant='cornflower')
    c.put(13, GROUND, z1 - 1, 'cauldron', level=3, fill='water')   # rain cauldron
    for x in range(7, 10):                             # more herbs south of the cross path
        for z in (18, 19):
            c.put_block(x, GROUND, z, ('oxeye_daisy', 'allium', 'azure_bluet')[(x + z) % 3])
    parts.lantern_post(c, GARDEN_PATH_X + 1, GROUND, GARDEN_CROSS_Z + 1, h=2, post='timber_fence',
                       light='soul_lantern')


def entrance(c):
    """Dirt path to the door, a soul lantern hung under the jetty over the
    door, the hanging sign on a fence arm, potted plants by the door."""
    for x in range(PATH_X[0], PATH_X[1] + 1):
        for z in range(SITE_Z0, Z0):
            c.put(x, GROUND - 1, z, 'path')
    c.put(DOOR_X, F_UPPER - 2, UP_Z[0], 'soul_lantern', hanging=True)
    c.put(SIGN_X, SIGN_Y + 1, Z0 - 1, 'arm')
    c.put(SIGN_X, SIGN_Y + 1, Z0 - 2, 'arm')
    c.put(SIGN_X, SIGN_Y, Z0 - 2, 'sign', facing='-x')
    c.put(DOOR_X - 2, GROUND, Z0 - 1, 'pot', plant='red_mushroom')
    c.put(DOOR_X + 2, GROUND, Z0 - 1, 'pot', plant='allium')


# ---------------------------------------------------------------- checks
PASSABLE = ('_door', 'item_frame', 'hanging_roots')
NO_STAND = ('stripped_spruce_log', 'barrel', 'chest', 'cauldron', 'brewing_stand', 'candle', 'campfire',
            'lectern', 'flower_pot', 'composter', 'amethyst_cluster', 'soul_sand')


def furniture_cells():
    """(x, y, z) of benches, chairs and table slabs: not floor (a player
    could hop onto them, but no route should need to)."""
    out = {(X1 - 1, GROUND, z) for z in range(BENCH_Z[0], BENCH_Z[1] + 1)}
    out |= {(6, F_UPPER, UP_Z[0] + 2), (8, F_UPPER, UP_Z[0] + 2)}
    return out


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def walk_check(w):
    """Walk from the path outside the front door as a player without jumping:
    2 clear rows at every step (3 where a step up starts), a step up of one
    only onto a stair block, a step down of at most one; doors are passable.
    Returns ({name: route from the door}, every position reached) or raises
    AssertionError."""
    start = (DOOR_X, GROUND, Z0 - 1)
    furniture = furniture_cells()

    def ok(x, L, z):
        if not (SITE_X0 <= x <= SITE_X1 and SITE_Z0 <= z <= SITE_Z1):
            return False
        under = w.get(x, L - 1, z)
        on_floor = under is not None and not under.name.endswith(PASSABLE) \
            and not under.name.endswith(('_fence', '_wall', 'lantern', '_sign', '_slab', '_bed', '_gate')) \
            and under.name not in NO_STAND and (x, L - 1, z) not in furniture
        return on_floor and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand at the door step {start}'
    prev = {start: None}
    q = deque([start])
    while q:
        x, L, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for nL in (L, L + 1, L - 1):
                if nL == L + 1:
                    b = w.get(nx, L, nz)
                    if b is None or not b.name.endswith('_stairs') or not _free(w, x, L + 2, z):
                        continue
                if nL == L - 1 and not _free(w, nx, L + 1, nz):
                    continue
                n = (nx, nL, nz)
                if n not in prev and ok(*n):
                    prev[n] = (x, L, z)
                    q.append(n)

    def route_to(goal_cells, level):
        goal = next((p for p in prev if p[1] == level and (p[0], p[2]) in goal_cells), None)
        assert goal is not None, f'no route from the front door to {sorted(goal_cells)[:3]}.. at {level}'
        out, g = [], goal
        while g:
            out.append(g)
            g = prev[g]
        return out[::-1]

    bx, bz = BREW
    routes = {
        'behind the counter': route_to({(x, WORK_Z[0]) for x in range(COUNTER_X[0], COUNTER_X[1] + 1)}, GROUND),
        "cleric's corner": route_to({(bx, BED_Z[0]), (BREW_WATER_X, BED_Z[0])}, GROUND),
        'hearth': route_to({(X1 - 1, HEARTH_Z)}, GROUND),
        'loft': route_to({(x, z) for x in range(INSIDE_X[0], INSIDE_X[1] + 1) for z in range(0, 4)}, F_UPPER),
        'garden': route_to({(x, z) for x in range(X0 + 1, X1) for z in range(GARDEN_CROSS_Z, GARDEN_Z1)}, GROUND),
    }
    return routes, set(prev)


def check_flight(w):
    """Every tread a stair facing the way up (-x), each one a rise of one
    from the last, HEADROOM clear rows over every tread. Returns the number
    of treads."""
    flight = up_flight()
    for x, y, z in flight:
        b = w.get(x, y, z)
        assert b is not None and b.name.endswith('_stairs') and b.get('facing') == '-x', (x, y, z, b)
        for dy in range(1, HEADROOM + 1):
            assert w.get(x, y + dy, z) is None, f'headroom over {(x, y, z)}: {w.get(x, y + dy, z)}'
    for (xa, ya, _), (xb, yb, _) in zip(flight, flight[1:]):
        assert (xa - xb, yb - ya) == (1, 1), (xa, ya, xb, yb)
    return len(flight)


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', check_flight(w), 'treads;',
          {k: len(v) for k, v in info['walk'].items()}, 'steps from the door')
