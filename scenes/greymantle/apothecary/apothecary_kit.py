"""Apothecary: the build itself (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward),
designed as an OAST HOUSE so it reads apart from the tavern, and fitted on ONE
16 x 16 plot (one chunk; the user's Realm runs a 4-chunk simulation distance):
everything above grade stands on the plot's usable 12 x 12 (x, z 2..13) inside
the 2-block gravel lane border, with grass left showing round it.

  * The DRYING KILN (the landmark), in the back-east corner: a round stone drum
    7 wide, two storeys, under a steep conical roof of deepslate tiles that
    springs flush from the wall, topped by a white calcite oast cowl with a
    vane. Ground floor: the low vaulted stillroom, four cauldrons ringed round
    a sunken fire pit, a copper still whose pipe runs out through the east
    wall; upper floor: the slatted drying floor hung with herbs, reached by a
    curved stair that hugs the inside of the drum wall.
  * The SHOP RANGE, at the front-west: a low single-storey rubble-stone range
    (7 x 5) under a low hipped roof of deepslate-tile slabs: no timber frame,
    no plaster, no jetty, no gable. Polished-andesite quoins and window
    surrounds, a stone door hood with a hanging sign (the porch, kept
    shallow). The potion shop, and in the back-west corner the cleric's
    corner under a stone arch: the one bed right beside the one brewing stand
    (the cleric's job block). Its back wall is the drum's front wall; a
    doorway there leads into the kiln.
  * The HERB GARDEN in the back-west corner, between the range, the drum and
    a low stone wall: a glass cold frame against the range with mushrooms on
    podzol under it, sweet berries, nether wart on soul sand, a rain cauldron
    and a composter.
  * Grass: a lawn on the east side in front of the kiln with a soul lantern
    on a post, a strip along the front under the eaves and round the kiln's
    foot, a few flowers.

The PLOT FRAME: x, z 0..15 from the plot's north-west corner. Looking at the
front: x runs left -> right along the front (east in game), y is up (world Y:
walking level 93 on the pad, grass at Y 92), z runs INTO the plot (south in
game): the shop door faces north onto the front lane.

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json, the 'dark' colourway: deepslate-brick bands) through its Roles
resolver and the castlekit Canvas / parts. Build-specific roles (the rubble
mix, the copper still, the cowl, ...) are role overrides here; nothing in
castlekit changes.

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
The plot, its border, the usable 12 x 12 and the walking level Y 93 are the
user's plot rules (USER); so is the one bed beside the one brewing stand.
Every other size is an ESTIMATE.
"""
import os
import sys
import zlib
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                        # noqa: E402
from castlekit import Style, parts, Canvas           # noqa: E402

# ---------------------------------------------------------------- the plot
PLOT = 16               # USER: one 16 x 16 plot (one chunk): the Realm runs a 4-chunk simulation distance
BORDER = 2              # USER: the 2-block lane border round every plot (gravel lane on the pad)
USABLE = (BORDER, PLOT - 1 - BORDER)    # USER: usable x, z 2..13 (12 x 12): everything above grade stays inside
CONTEXT = 0             # ESTIMATE (view only): ground drawn outside the plot edge (none: the pad's edge is the plot outline)
GROUND = 93             # USER: walking level Y 93 on the plot pad (grass Y 92), as every plot module
SITE_X0, SITE_X1 = -CONTEXT, PLOT - 1 + CONTEXT   # COUNT: ground drawn in the renders (x, z 0..15)
SITE_Z0, SITE_Z1 = -CONTEXT, PLOT - 1 + CONTEXT   # COUNT

# ---------------------------------------------------------------- the shop range (low, hipped)
X0, X1 = 3, 9           # ESTIMATE: range x range (7 long, walls 1 thick), front-left of the plot
Z0, Z1 = 3, 7           # ESTIMATE: range z range (5 deep); its back wall is the drum's front wall at x 8..9
RANGE_ROWS = 5          # ESTIMATE: wall rows y 93..97, single storey
CEIL_Y = GROUND + RANGE_ROWS            # COUNT: ceiling / roof base y 98
PLINTH_ROWS = 1         # ESTIMATE: cobblestone rows at the foot of the range and the drum
HIP_OVERHANG = 1        # ESTIMATE: hip eaves one block past the walls (x 2..10, z 2..8): on the usable edge
HIP_RINGS = (min(X1 - X0, Z1 - Z0) + 2 * HIP_OVERHANG) // 2   # COUNT: 3 rings inside the eave ring, ridge at z 5
# the low pitch: half a block up per block in (slabs, then full tiles): 26.5 degrees, against the tavern's 45
RIDGE_TOP = CEIL_Y + (HIP_RINGS + 1) / 2   # COUNT: top of the ridge tiles, y 100

# ---------------------------------------------------------------- the drying kiln (round drum, conical roof)
KX, KZ = 9, 10          # ESTIMATE: drum centre: the drum fills x 6..12, z 7..13, the back-east corner of the usable 12 x 12
DRUM_ROWS = (3, 5, 7, 7, 7, 5, 3)       # ESTIMATE: 7-wide circle, rows along x
CORE_ROWS = (3, 5, 5, 5, 3)             # COUNT: the 5-wide room inside the 1-thick wall
STILL_ROWS = 4          # ESTIMATE: stillroom rows y 93..96 (low, corbelled)
F_DRY = GROUND + STILL_ROWS + 1         # COUNT: drying floor walking level 98 (slats y 97)
DRY_ROWS = 5            # ESTIMATE: drying room rows y 98..102 (drum top y 102)
DRUM_TOP = F_DRY + DRY_ROWS - 1         # COUNT: last drum row y 102
BEAM_Y = DRUM_TOP       # COUNT: herb beams across the drum at y 102
# cone: (circle rows, how many block rows) bottom up from DRUM_TOP + 1. The cone springs flush
# from the drum wall (no eave past the drum, as on real oast roundels), so the kiln stays inside
# the usable area; a steep cone (each step two rows high at the top)
CONE = ((DRUM_ROWS, 1),
        (CORE_ROWS, 2),
        ((3, 3, 3), 1))                                  # ESTIMATE
CONE_Y0 = DRUM_TOP + 1                                   # COUNT: y 103
CONE_TOP = CONE_Y0 + sum(n for _, n in CONE) - 1         # COUNT: y 106
COWL_Y = CONE_TOP + 1   # COUNT: calcite cowl y 107, cap y 108
COWL_ROWS = 1           # ESTIMATE
COWL_CAP = COWL_Y + COWL_ROWS          # COUNT: y 108
VENT = tuple((KX + 1, COWL_Y + k, KZ) for k in range(COWL_ROWS))   # ESTIMATE: the cowl's open side faces east (+x)
VANE_ROWS = 2           # ESTIMATE: spruce-fence vane post y 109..110

# the curved stair: (dx, dz) from the centre, rising one per tread round the front-east of the
# drum from the doorway, every tread against the wall or one in at the circle's corners
STAIR = ((0, -2), (1, -2), (1, -1), (2, -1), (2, 0))   # ESTIMATE
HEADROOM = 3            # ESTIMATE: clear rows over every tread
LANDING = (2, 1)        # ESTIMATE: (dx, dz) of the drying-floor cell at the top of the stair

# stillroom
CAULDRONS = ((-1, 0), (1, 0), (0, -1), (0, 1))   # ESTIMATE: four cauldrons ringed round the fire pit
STILL = (2, 1)          # ESTIMATE: the copper still against the east wall, under the stair's landing
PIPE_Y = GROUND + 2     # ESTIMATE: the still's pipe runs out east through the wall at y 95 ...
DRIP = (KX + STILL[0] + 2, GROUND, KZ + STILL[1])   # COUNT: ... over a cauldron outside (13, 93, 11), on x 13

# ---------------------------------------------------------------- openings
DOOR_X = 6              # ESTIMATE: shop door in the front wall (z 3), under the door hood
BACK_DOOR_X = 6         # ESTIMATE: back door from the range into the herb garden (z 7)
KILN_DOOR = (8, Z1)     # COUNT: open doorway range -> kiln at (8, 7), through the shared wall
WIN_ROWS = (GROUND + 1, GROUND + 2)      # ESTIMATE: windows y 94..95 (sill y 93, lintel y 96)
WIN_FRONT = ((4, 4), (8, 8))             # ESTIMATE: a window by the cleric's corner, the display window east of the door
WIN_WEST = ((5, 5),)                     # ESTIMATE: west window (z) over the cleric's bed
OCULUS_Y = F_DRY + 2    # ESTIMATE: purple-glass oculus (a plus of 5) centred at y 100 on the drum's east face
SLITS = ((KX - 3, KZ, True), (KX, KZ + 3, True), (KX + 3, KZ, False))   # ESTIMATE: slit windows (x, z, drying floor too):
                        # west and back on both floors, east on the stillroom only (the oculus is above it)

# ---------------------------------------------------------------- door hood (the porch, kept shallow)
HOOD_X = (DOOR_X - 1, DOOR_X + 1)       # ESTIMATE: hood x 5..7 on stone brackets, one deep (z 2, under the eaves)
HOOD_Y = GROUND + 3     # ESTIMATE: hood slabs y 96 over the door; brackets and the hanging sign y 95

# ---------------------------------------------------------------- range interior (inside x 4..8, z 4..6)
COUNTER_Z = 5           # ESTIMATE: the counter line
COUNTER_X = (8, 8)      # ESTIMATE: polished-andesite counter at x 8, z 5
LEDGE_X = (8, 8)        # ESTIMATE: display ledge in the front window
# the cleric's corner (back-west), under a stone arch
ALCOVE_X = (4, 5)       # ESTIMATE: alcove x 4..5, z 5..6
ARCH_Z = 4              # COUNT: the arch across the alcove's front, x 4..5 at z 4 (open below)
ARCH_Y = GROUND + 2     # ESTIMATE: arch soffit (upside-down stairs) y 95: 2 clear rows under it
BED_X = 4               # ESTIMATE: the bed along the west wall
BED_Z = (5, 6)          # ESTIMATE: foot z 5, head z 6 against the back wall
BREW = (5, 6)           # ESTIMATE: the brewing stand (job block) right beside the bed's head
CANDLE = (4, GROUND + 3, 5)   # ESTIMATE: candle on a stone bracket high over the bed's foot
NICHE = (7, Z1)         # ESTIMATE: potion shelves set into the back wall at x 7
EAST_SHELF_Z = (5, 6)   # ESTIMATE: potion shelves set into the east wall (x 9) beside the counter

# ---------------------------------------------------------------- the herb garden (back-west corner)
GARDEN_X0 = USABLE[0]   # COUNT: garden west wall on x 2
GARDEN_Z1 = USABLE[1]   # COUNT: garden back wall on z 13 (x 2..7, meeting the drum)
GARDEN_WALL_ROWS = 2    # ESTIMATE: a cobblestone row with a stone-brick wall coping
GARDEN_PATH_X = 5       # ESTIMATE: path along the drum side, x 5, z 8..11 (and (6, 8) from the back door)
GARDEN_PATH_Z = (8, 11)  # ESTIMATE
FRAME = (3, 4, 8, 9)    # ESTIMATE: cold frame x 3..4, z 8..9 against the range: mushrooms on podzol under a glass lid
BERRIES = (3, 4, 10, 10)                # ESTIMATE: sweet berry bushes
WART_BED = (3, 4, 11, 12)               # ESTIMATE: nether wart on soul sand
RAIN = (6, 12)          # ESTIMATE: rain cauldron against the drum
COMPOSTER = (5, 12)     # ESTIMATE: composter at the path's end
LAWN_FLOWERS = ((11, 7, 'allium'), (12, 8, 'azure_bluet'), (12, 12, 'cornflower'), (11, 13, 'oxeye_daisy'),
                (13, 5, 'lily_of_the_valley'))   # ESTIMATE: a few flowers in the grass at the kiln's foot
LAMP = (12, 3)          # ESTIMATE: soul lantern on a post in the front lawn
LIGHTS_MAX = 12         # ESTIMATE: cap on light sources (lanterns, candles, fires): glow stays subtle

INSIDE_X = (X0 + 1, X1 - 1)              # COUNT: range interior x 4..8
INSIDE_Z = (Z0 + 1, Z1 - 1)              # COUNT: range interior z 4..6


# ---------------------------------------------------------------- geometry
def circle(rows, cx=KX, cz=KZ):
    """Cells (x, z) of a round footprint from its row widths (odd, along x),
    centred on (cx, cz)."""
    h = len(rows) // 2
    out = set()
    for i, wd in enumerate(rows):
        x = cx - h + i
        for z in range(cz - wd // 2, cz + wd // 2 + 1):
            out.add((x, z))
    return out


def ring(cells):
    """The cells of a footprint with a 4-neighbour outside it (the wall)."""
    return {(x, z) for x, z in cells
            if any((x + dx, z + dz) not in cells for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


DRUM = circle(DRUM_ROWS)                 # COUNT: 61 cells
CORE = DRUM - ring(DRUM)                 # COUNT: the 7-wide room
assert CORE == circle(CORE_ROWS), 'CORE_ROWS must be the drum minus its wall'


def to_centre(x, z):
    """Facing toward the drum's axis (dominant direction), for stairs round the cone."""
    dx, dz = KX - x, KZ - z
    if abs(dx) >= abs(dz):
        return '+x' if dx > 0 else '-x'
    return '+z' if dz > 0 else '-z'


def cone_layers():
    """[(y, cells)] of the cone footprint, bottom up, then the cowl (3 x 3)."""
    out, y = [], CONE_Y0
    for rows, n in CONE:
        for _ in range(n):
            out.append((y, circle(rows)))
            y += 1
    return out


def flight():
    """[(x, y, z, facing)] of the curved stair's treads, lowest first: block y
    GROUND .. F_DRY - 1. Each faces the way to the next tread (the last toward
    the landing)."""
    cells = [(KX + dx, KZ + dz) for dx, dz in STAIR] + [(KX + LANDING[0], KZ + LANDING[1])]
    out = []
    for k, ((x, z), (nx, nz)) in enumerate(zip(cells, cells[1:])):
        f = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+z', (0, -1): '-z'}[(nx - x, nz - z)]
        out.append((x, GROUND + k, z, f))
    return out


def stair_clear():
    """Cells that must stay empty: HEADROOM rows over every tread."""
    return {(x, y + dy, z) for x, y, z, _ in flight() for dy in range(1, HEADROOM + 1)}


def hip_cells():
    """[(x, z, k)] of the hipped roof, k = ring number from the eaves (0) in."""
    out = []
    xa, xb = X0 - HIP_OVERHANG, X1 + HIP_OVERHANG
    za, zb = Z0 - HIP_OVERHANG, Z1 + HIP_OVERHANG
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            out.append((x, z, min(x - xa, xb - x, z - za, zb - z)))
    return out


def hip_block(k):
    """(y, kind) of ring k: even rings bottom slabs, odd rings full tiles: half a block per ring."""
    return CEIL_Y + k // 2, ('slab' if k % 2 == 0 else 'full')


def _hash(*a):
    return zlib.crc32(repr(a).encode()) % 100


# ---------------------------------------------------------------- build
def build(context=True):
    """Returns (World, info). context: the neighbour's gravel lane drawn
    outside the plot edge (view only; the export leaves it out)."""
    st = Style('greymantle')
    R = st.roles('dark', overrides={
        'rubble': 'cobblestone', 'rubble_stone': 'stone', 'rubble_andesite': 'andesite',
        'rubble_moss': 'mossy_stone_bricks',
        'quoin': 'polished_andesite', 'quoin_slab': 'polished_andesite_slab',
        'quoin_stairs': 'polished_andesite_stairs',
        'roof_slab': 'deepslate_tile_slab',
        'floor_boards': 'spruce_planks', 'ceiling': 'spruce_planks', 'still_floor': 'smooth_stone',
        'pit': 'deepslate_bricks', 'slat': 'spruce_trapdoor', 'slat_slab': 'spruce_slab',
        'beam_x': 'spruce_log', 'railing': 'spruce_fence', 'tread': 'spruce_stairs',
        'counter': 'polished_andesite', 'ledge': 'spruce_slab',
        'sign': 'spruce_hanging_sign', 'shelf': 'bookshelf',
        'barrel': 'barrel', 'chest': 'chest', 'brewing': 'brewing_stand', 'cauldron': 'cauldron',
        'pot': 'flower_pot', 'frame_item': 'item_frame',
        'candle': 'candle', 'fire': 'campfire',
        'still': 'copper_block', 'still_cap': 'waxed_cut_copper_stairs', 'pipe': 'weathered_cut_copper',
        'vent_grate': 'copper_grate',
        'cowl': 'calcite', 'vane': 'spruce_fence', 'vane_blade': 'spruce_trapdoor',
        'soul_lantern': 'soul_lantern', 'herbs': 'hanging_roots', 'cobweb': 'cobweb',
        'odd_glass': 'purple_stained_glass_pane', 'frame_glass': 'glass',
        'cleric_bed': 'white_bed',
        'soul_sand': 'soul_sand', 'wart': 'nether_wart', 'berries': 'sweet_berry_bush',
        'mush_bed': 'podzol', 'mush_red': 'red_mushroom', 'mush_brown': 'brown_mushroom',
        'composter': 'composter',
    })
    w = World()
    c = Canvas(w, roles=R)

    terrain(c, context)
    range_walls(c)
    hip_roof(c)
    door_hood(c)
    drum(c)
    cone(c)
    stair(c)
    stillroom(c)
    drying_floor(c)
    shop(c)
    cleric_corner(c)
    garden(c)
    st.weather(w)

    walk, seen = walk_check(w)
    info = dict(walk=walk, seen=seen, count=len(w.blocks), flight=flight())
    return w, info


def in_plot(x, z):
    return 0 <= x < PLOT and 0 <= z < PLOT


def in_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def terrain(c, context=True):
    """The plot's pad layer (y GROUND - 1): grass on the usable 12 x 12, the
    gravel lane in the 2-block border; with context the neighbour's lane
    outside the plot edge; a dirt path from the lane to the shop door."""
    m = CONTEXT if context else 0
    for x in range(-m, PLOT + m):
        for z in range(-m, PLOT + m):
            c.put(x, GROUND - 1, z, 'pad' if in_usable(x, z) else 'lane')
    for z in range(USABLE[0], Z0):
        c.put(DOOR_X, GROUND - 1, z, 'path')


def range_walls(c):
    """Rubble-stone walls y 93..97 on a cobblestone plinth, polished-andesite
    quoins (long and short on alternate rows) and window surrounds; spruce
    floor y 92 and ceiling y 98; the doors; potion shelves set into the walls."""
    mix = ('rubble', 'rubble', 'rubble_stone', 'rubble_stone', 'rubble_andesite', 'rubble_moss', 'wall')
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            edge = x in (X0, X1) or z in (Z0, Z1)
            if not edge:
                c.put(x, GROUND - 1, z, 'floor_boards')
                c.put(x, CEIL_Y, z, 'ceiling')
                continue
            c.put(x, GROUND - 1, z, 'base')               # foundation course (and door thresholds)
            for y in range(GROUND, CEIL_Y):
                if y < GROUND + PLINTH_ROWS:
                    role = 'base'
                else:
                    role = mix[_hash(x, y, z) % len(mix)]
                c.put(x, y, z, role)
    # quoins: the corner stone every row, and alternately the stone beside it on one face or the other
    for cx, cz, sx, sz in ((X0, Z0, 1, 1), (X1, Z0, -1, 1), (X0, Z1, 1, -1)):
        for y in range(GROUND + PLINTH_ROWS, CEIL_Y):
            c.put(cx, y, cz, 'quoin')
            if (y - GROUND) % 2:
                c.put(cx + sx, y, cz, 'quoin')
            else:
                c.put(cx, y, cz + sz, 'quoin')

    def window(cells, fixed, along_x):
        lo, hi = min(cells), max(cells)
        for v in range(lo - 1, hi + 2):
            for y in range(WIN_ROWS[0] - 1, WIN_ROWS[1] + 2):
                p = (v, y, fixed) if along_x else (fixed, y, v)
                if lo <= v <= hi and y in WIN_ROWS:
                    c.put(*p, 'glass', axis='x' if along_x else 'z')
                else:
                    c.put(*p, 'quoin')
    for xa, xb in WIN_FRONT:
        window(range(xa, xb + 1), Z0, True)
    for za, zb in WIN_WEST:
        window(range(za, zb + 1), X0, False)
    for y in (GROUND, GROUND + 1):                        # potion shelves set into the walls
        c.put(NICHE[0], y, NICHE[1], 'shelf')
        for z in EAST_SHELF_Z:
            c.put(X1, y, z, 'shelf')
    c.door(DOOR_X, GROUND, Z0, facing='-z', hinge='left')
    c.put(DOOR_X - 1, GROUND + 2, Z0, 'quoin_stairs', facing='+x', half='top')   # a flat stone arch over the door
    c.put(DOOR_X, GROUND + 2, Z0, 'feature')
    c.put(DOOR_X + 1, GROUND + 2, Z0, 'quoin_stairs', facing='-x', half='top')
    c.door(BACK_DOOR_X, GROUND, Z1, facing='+z', hinge='right')
    c.put(BACK_DOOR_X, GROUND + 2, Z1, 'quoin')


def hip_roof(c):
    """Low hipped roof: deepslate-tile slab and tile rings, half a block up per
    ring, on all four sides (no gable); round the drum where they meet."""
    top = None
    for x, z, k in hip_cells():
        if (x, z) in DRUM:
            continue
        y, kind = hip_block(min(k, HIP_RINGS))
        if k > HIP_RINGS:
            continue
        c.put(x, y, z, 'roof_slab' if kind == 'slab' else 'roof', **({'half': 'bottom'} if kind == 'slab' else {}))
        top = y
    return top


def door_hood(c):
    """The porch, kept shallow: a stone door hood one deep under the eaves,
    deepslate-tile slabs on polished-andesite brackets, the hanging sign under
    it, flower pots either side of the door and a soul lantern hung from the
    eaves."""
    xa, xb = HOOD_X
    z = Z0 - 1
    for x in range(xa, xb + 1):
        c.put(x, HOOD_Y, z, 'roof_slab', half='bottom')
    c.put(xa, HOOD_Y - 1, z, 'quoin_stairs', facing='-x', half='top')
    c.put(xb, HOOD_Y - 1, z, 'quoin_stairs', facing='+x', half='top')
    c.put(DOOR_X, HOOD_Y - 1, z, 'sign', facing='-z')     # 2 clear rows below
    c.put(xa, GROUND, z, 'pot', plant='red_mushroom')
    c.put(xb, GROUND, z, 'pot', plant='allium')
    c.put(LEDGE_X[0], CEIL_Y - 1, z, 'soul_lantern', hanging=True)   # under the eave slab


def drum(c):
    """The kiln's round stone drum y 93..102: a cobblestone plinth, stone
    bricks (weathered), deepslate-brick bands at the drying floor and the
    top; the stillroom floor; slit windows; the purple-glass oculus on the
    east face; the open doorway from the range."""
    wall = ring(DRUM)
    for x, z in DRUM:
        if (x, z) in wall:
            c.put(x, GROUND - 1, z, 'base')               # foundation course
            for y in range(GROUND, DRUM_TOP + 1):
                role = 'base' if y < GROUND + PLINTH_ROWS else \
                    'accent_a' if y in (F_DRY - 1, DRUM_TOP) else 'wall'
                c.put(x, y, z, role)
        else:
            c.put(x, GROUND - 1, z, 'still_floor')
    for x, z, upper in SLITS:
        for y in (GROUND + 1, GROUND + 2) + ((F_DRY + 1, F_DRY + 2) if upper else ()):
            c.put(x, y, z, 'glass', axis='z' if z == KZ else 'x')
    for dz, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):        # the oculus on the east face
        c.put(KX + 3, OCULUS_Y + dy, KZ + dz, 'odd_glass', axis='z')
    kx, kz = KILN_DOOR
    for y in (GROUND, GROUND + 1):
        c.remove(kx, y, kz)
    c.put(kx, GROUND + 2, kz, 'quoin')


def cone(c):
    """The steep cone, springing flush from the drum wall: the wall rows full
    tiles, the steps stairs facing the axis; hollow inside, closed at the top
    by the calcite cowl (open only on its vent side), a spruce-fence vane on
    top."""
    layers = cone_layers()
    cowl = circle((3, 3, 3))
    for i, (y, cells) in enumerate(layers):
        above = layers[i + 1][1] if i + 1 < len(layers) else cowl
        core = above - ring(above)
        for x, z in cells - core:
            if (x, z) in above:
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing=to_centre(x, z))
    for y in range(COWL_Y, COWL_CAP):
        for x, z in ring(cowl):
            if (x, y, z) not in VENT:
                c.put(x, y, z, 'cowl')
    for x, z in cowl:
        c.put(x, COWL_CAP, z, 'cowl')
    for y in range(COWL_CAP + 1, COWL_CAP + 1 + VANE_ROWS):
        c.put(KX, y, KZ, 'vane')
    c.put(KX + 1, COWL_CAP + VANE_ROWS, KZ, 'vane_blade', open=True, facing='-x')


RAILING = ((0, -2), (0, -1), (1, 0))    # ESTIMATE: (dx, dz) of the railing round the stair opening
STILL_HERBS = ((-2, 0), (-1, 2))        # ESTIMATE: (dx, dz) of herbs hung from the slats over the stillroom


def stair(c):
    """The curved spruce stair round the front-east of the drum, barrels
    stacked under the higher treads, a railing on the drying floor."""
    for p in stair_clear():
        c.remove(*p)
    for x, y, z, f in flight():
        c.put(x, y, z, 'tread', facing=f, half='bottom')
        for yy in range(GROUND, min(y, GROUND + 2)):
            c.put(x, yy, z, 'barrel', facing='+y')
    for dx, dz in RAILING:
        c.put(KX + dx, F_DRY, KZ + dz, 'railing')


def stillroom(c):
    """The low vaulted stillroom: a sunken campfire in a deepslate-brick pit
    ringed by four cauldrons, a copper still against the east wall under the
    stair's landing with its pipe out through the wall to a cauldron outside,
    corbels round the wall (the vault), herbs hung from the slats."""
    c.put(KX, GROUND - 2, KZ, 'pit')
    c.put(KX, GROUND - 1, KZ, 'fire', facing='-z')
    for (dx, dz), (lv, fill) in zip(CAULDRONS, ((3, 'water'), (2, 'potion'), (3, 'potion'), (1, 'water'))):
        c.put(KX + dx, GROUND, KZ + dz, 'cauldron', level=lv, fill=fill)
    sx, sz = KX + STILL[0], KZ + STILL[1]
    c.put(sx, GROUND, sz, 'still')
    c.put(sx, GROUND + 1, sz, 'still_cap', facing='+x')
    c.put(sx, PIPE_Y, sz, 'pipe')
    c.put(sx + 1, PIPE_Y, sz, 'pipe')                # through the drum wall
    c.put(sx + 2, PIPE_Y, sz, 'pipe')                # outside, over the drip cauldron
    c.put(*DRIP, 'cauldron', level=2, fill='water')
    keep = stair_clear() | {(x, y, z) for x, y, z, _ in flight()}
    for x, z in ring(CORE):                           # the vault: corbels round the wall
        y = F_DRY - 2
        if (x, y, z) in keep or (x, z) == (sx, sz) or (x, z) == (KILN_DOOR[0], KILN_DOOR[1] + 1):
            continue
        c.put(x, y, z, 'trim_stairs', facing=_away(x, z), half='top')
    for dx, dz in STILL_HERBS:
        c.put(KX + dx, F_DRY - 2, KZ + dz, 'herbs')  # hung from the slats


def _away(x, z):
    """Facing away from the axis: an upside-down stair's high side toward the wall."""
    f = to_centre(x, z)
    return {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]


def drying_floor(c):
    """The slatted drying floor y 97: spruce trapdoors and slabs in
    alternate rows, a copper grate over the fire; three spruce beams across
    the drum at y 102 hung with herb bundles; barrels and a chest on the
    west side, cobwebs over them, a soul lantern."""
    keep = stair_clear()
    treads = {(x, y, z) for x, y, z, _ in flight()}
    y = F_DRY - 1
    for x, z in CORE:
        if (x, y, z) in keep or (x, y, z) in treads:
            continue
        if (x, z) == (KX, KZ):
            c.put(x, y, z, 'vent_grate')
        elif (z - KZ) % 2 == 0:
            c.put(x, y, z, 'slat', half='top')
        else:
            c.put(x, y, z, 'slat_slab', half='top')
    for dz in (-2, 0, 2):                             # beams, ends in the wall
        for x, z in DRUM:
            if z == KZ + dz:
                c.put(x, BEAM_Y, z, 'beam_x', axis='x')
        for x, z in sorted(CORE):
            if z == KZ + dz and (x, BEAM_Y - 1, z) not in keep:
                c.put(x, BEAM_Y - 1, z, 'herbs')
    for dz in (-1, 0, 1):
        c.put(KX - 2, F_DRY, KZ + dz, 'barrel', facing='+y')
    c.put(KX - 2, F_DRY + 1, KZ, 'barrel', facing='+y')
    c.put(KX - 1, F_DRY, KZ + 2, 'chest', facing='+x')
    for x, z in ((KX - 2, KZ - 1), (KX - 2, KZ + 1), (KX - 1, KZ + 2)):
        c.put(x, BEAM_Y - 1, z, 'cobweb')
    c.put(KX + 1, BEAM_Y - 1, KZ - 2, 'soul_lantern', hanging=True)


def frame(c, x, y, z, wall, item):
    c.put(x, y, z, 'frame_item', wall=wall, item=item)


def shop(c):
    """A display ledge in the front window with potions in item frames, the
    polished-andesite counter with potion shelves set into the east wall
    beside it and the back wall behind, a barrel, a lantern and herbs from
    the ceiling."""
    y = GROUND
    for x in range(LEDGE_X[0], LEDGE_X[1] + 1):
        c.put(x, y, Z0 + 1, 'ledge', half='top')
        frame(c, x, y + 1, Z0 + 1, '-y', 'potion')
    for x in range(COUNTER_X[0], COUNTER_X[1] + 1):
        c.put(x, y, COUNTER_Z, 'counter')
    c.put(COUNTER_X[0], y + 1, COUNTER_Z, 'candle')
    for z, item in zip(EAST_SHELF_Z, ('blaze_powder', 'ghast_tear')):
        if z != COUNTER_Z:
            frame(c, X1 - 1, y + 1, z, '+x', item)
    frame(c, NICHE[0], y + 1, NICHE[1] - 1, '+z', 'potion')
    frame(c, NICHE[0], y, NICHE[1] - 1, '+z', 'spider_eye')
    c.put(DOOR_X, CEIL_Y - 1, COUNTER_Z, 'lantern', hanging=True)
    for x, z in ((7, Z0 + 1), (7, Z1 - 1)):
        c.put(x, CEIL_Y - 1, z, 'herbs')


def cleric_corner(c):
    """The cleric's corner at the back-west under a stone arch across its
    front (upside-down stairs, a stone header over them to the ceiling): the
    bed along the west wall with the brewing stand (the job block, the only
    one) right beside its head; a candle on a stone bracket."""
    xa, xb = ALCOVE_X
    for x, f in ((xa, '-x'), (xb, '+x')):
        c.put(x, ARCH_Y, ARCH_Z, 'trim_stairs', facing=f, half='top')
        for yy in range(ARCH_Y + 1, CEIL_Y):
            c.put(x, yy, ARCH_Z, 'wall' if yy > ARCH_Y + 1 else 'feature')
    c.world.bed(BED_X, GROUND, BED_Z[0], c.R('cleric_bed'), facing='+z')
    c.put(BREW[0], GROUND, BREW[1], 'brewing')
    bx, by, bz = CANDLE
    c.put(bx, by - 1, bz, 'trim_slab', half='top')
    c.put(bx, by, bz, 'candle')


def garden_wall_cells():
    """(x, z) of the herb garden's low wall: the west side on x 2 and the
    back on z 13, up to the drum."""
    out = [(GARDEN_X0, z) for z in range(Z1, GARDEN_Z1 + 1)]
    out += [(x, GARDEN_Z1) for x in range(GARDEN_X0 + 1, KX) if (x, GARDEN_Z1) not in DRUM]
    return out


def garden(c):
    """The walled herb garden in the back-west corner, between the range,
    the drum and the low wall: a cold frame of glass against the range
    (mushrooms on podzol under it), sweet berries, nether wart on soul sand,
    a rain cauldron and a composter, a path from the back door; a few
    flowers in the grass at the kiln's foot and a soul lantern on a post in
    the front lawn."""
    g = GROUND - 1
    roles = ('base', 'rail')
    for x, z in garden_wall_cells():
        for k in range(GARDEN_WALL_ROWS):
            c.put(x, GROUND + k, z, roles[k])
    c.put(BACK_DOOR_X, g, Z1 + 1, 'path')
    for z in range(GARDEN_PATH_Z[0], GARDEN_PATH_Z[1] + 1):
        c.put(GARDEN_PATH_X, g, z, 'path')
    x0, x1, z0, z1 = FRAME                            # the cold frame: a glass lid over the mushroom bed
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, g, z, 'mush_bed')
            c.put(x, GROUND, z, 'mush_red' if (x + z) % 2 else 'mush_brown')
            c.put(x, GROUND + 1, z, 'frame_glass')
    x0, x1, z0, z1 = BERRIES
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, GROUND, z, 'berries', age=3 if (x + z) % 2 else 2)
    x0, x1, z0, z1 = WART_BED                         # nether wart on soul sand
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, g, z, 'soul_sand')
            c.put(x, GROUND, z, 'wart', age=3 if (x + z) % 3 else 2)
    c.put(RAIN[0], GROUND, RAIN[1], 'cauldron', level=3, fill='water')
    c.put(COMPOSTER[0], GROUND, COMPOSTER[1], 'composter', level=6)
    for x, z, name in LAWN_FLOWERS:
        c.put_block(x, GROUND, z, name)
    parts.lantern_post(c, LAMP[0], GROUND, LAMP[1], h=2, post='timber_fence', light='soul_lantern')


def grass_cells(w):
    """(x, z) of the usable area where the grass shows: a grass block on the
    pad row with nothing on it (a flower in it still counts)."""
    out = set()
    for x in range(USABLE[0], USABLE[1] + 1):
        for z in range(USABLE[0], USABLE[1] + 1):
            b = w.get(x, GROUND - 1, z)
            top = w.get(x, GROUND, z)
            if b is not None and b.name == 'grass_block' and \
                    (top is None or top.name in tuple(n for _, _, n in LAWN_FLOWERS)):
                out.add((x, z))
    return out


# ---------------------------------------------------------------- checks
PASSABLE = ('_door', 'item_frame', 'hanging_roots', 'fence_gate')
NO_STAND = ('barrel', 'chest', 'cauldron', 'brewing_stand', 'candle', 'campfire', 'lectern', 'flower_pot',
            'composter', 'soul_sand', 'bookshelf', 'copper_block')


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def _floor(b):
    """Can a player stand on top of block b (a full surface at the top of its cell)?"""
    if b is None or b.name.endswith(PASSABLE) or b.name in NO_STAND:
        return False
    if b.name.endswith(('_fence', '_wall', 'lantern', '_sign', '_bed', '_pane', 'hanging_roots', 'cobweb')):
        return False
    if b.name.endswith(('_slab', '_trapdoor')):
        return b.get('half') == 'top' and not b.get('open')
    return True


START = (DOOR_X, GROUND, 0)   # COUNT: where the walk checks start: on the lane in front of the door


def beside(box):
    """Cells 4-adjacent to the box (x0, x1, z0, z1), outside it."""
    x0, x1, z0, z1 = box
    inside = {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    return {(x + dx, z + dz) for x, z in inside for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))} - inside


def walk_check(w):
    """Walk from the lane in front of the shop door as a player without jumping:
    2 clear rows at every step (3 where a step up starts), a step up of one
    only onto a stair block, a step down of at most one; doors and gates are
    passable. Returns ({name: route from the path}, every position reached)
    or raises AssertionError."""
    start = START

    def ok(x, L, z):
        if not in_plot(x, z):
            return False
        return _floor(w.get(x, L - 1, z)) and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand on the path {start}'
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
        assert goal is not None, f'no route from the path to {sorted(goal_cells)[:3]}.. at {level}'
        out, g = [], goal
        while g:
            out.append(g)
            g = prev[g]
        return out[::-1]

    near_cauldron = {(KX + dx + ex, KZ + dz + ez) for dx, dz in CAULDRONS
                     for ex, ez in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    routes = {
        'behind the counter': route_to({(x, COUNTER_Z + 1) for x in range(COUNTER_X[0], COUNTER_X[1] + 1)}, GROUND),
        "cleric's corner": route_to({(BREW[0], BED_Z[0])}, GROUND),
        'stillroom': route_to(near_cauldron, GROUND),
        'drying floor': route_to({(x, z) for x, z in CORE if z < KZ}, F_DRY),
        'garden': route_to({(GARDEN_PATH_X, GARDEN_PATH_Z[1])}, GROUND),
        'nether wart': route_to(beside(WART_BED), GROUND),
    }
    return routes, set(prev)


def check_flight(w):
    """Every tread a stair facing the next, each one a rise of one from the
    last and a 4-neighbour of it, each tread against the drum wall or one in
    at a corner of the circle, HEADROOM clear rows over every tread. Returns
    the number of treads."""
    fl = flight()
    wall = ring(DRUM)
    for x, y, z, f in fl:
        b = w.get(x, y, z)
        assert b is not None and b.name.endswith('_stairs') and b.get('facing') == f, (x, y, z, b)
        for dy in range(1, HEADROOM + 1):
            assert _free(w, x, y + dy, z), f'headroom over {(x, y, z)}: {w.get(x, y + dy, z)}'
        near = sum((x + dx, z + dz) in wall for dx in (-1, 0, 1) for dz in (-1, 0, 1))
        assert near >= 1, f'tread {(x, z)} does not hug the drum wall'
        assert (x, z) in CORE
    for (xa, ya, za, _), (xb, yb, zb, _) in zip(fl, fl[1:]):
        assert abs(xa - xb) + abs(za - zb) == 1 and yb - ya == 1, (xa, ya, za, xb, yb, zb)
    assert fl[-1][1] + 1 == F_DRY
    return len(fl)


def cone_openings(w):
    """Flood the air inside the cone (y above the drum top) from the axis,
    6-connected, treating the cowl's VENT cells as open. Returns the set of
    cells where the flood leaves the cone's footprint: empty means the cone
    closes, apart from the vent (reported separately as the second value)."""
    foot = circle(CONE[0][0])
    start = (KX, CONE_Y0 + 1, KZ)
    seen, q, leaks, vents = {start}, deque([start]), set(), set()
    while q:
        x, y, z = q.popleft()
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (x + dx, y + dy, z + dz)
            if n[1] < CONE_Y0 or n in seen:
                continue
            if n in VENT:
                vents.add(n)
                continue
            if w.get(*n) is not None:
                continue
            if (n[0], n[2]) not in foot or n[1] > COWL_CAP + VANE_ROWS:
                leaks.add(n)
                continue
            seen.add(n)
            q.append(n)
    return leaks, vents


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks;', check_flight(w), 'treads;',
          {k: len(v) for k, v in info['walk'].items()}, 'steps from the path;', cone_openings(w))
