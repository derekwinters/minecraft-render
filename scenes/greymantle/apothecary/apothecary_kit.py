"""Apothecary: the build itself (constants + build()).

A standalone build in the greymantle style (NOT part of the castle ward),
designed as an OAST HOUSE so it reads apart from the tavern: an L of two joined
masses round a walled physic garden.

  * The DRYING KILN (the landmark): a round stone drum 9 wide, two storeys,
    under a steep conical roof of deepslate tiles topped by a white calcite
    oast cowl with a vane. Ground floor: the low vaulted stillroom, cauldrons
    ringed round a sunken fire pit, a copper still whose pipe runs out through
    the wall; upper floor: the slatted drying floor hung with herbs, reached by
    a curved stair that hugs the inside of the drum wall.
  * The SHOP RANGE: a low single-storey rectangular rubble-stone range (13 x 7)
    under a low hipped roof of deepslate-tile slabs: no timber frame, no
    plaster, no jetty, no gable. Polished-andesite quoins and window
    surrounds, a deep stone porch with a hanging sign and a soul lantern. The
    potion shop at the front, and at the back the cleric's corner: the one bed
    right beside the one brewing stand (the cleric's job block) in a stone
    alcove under an arch with a candle. A doorway at the back-east leads into
    the kiln.
  * The PHYSIC GARDEN in the crook of the L, behind the range and west of the
    kiln: a low stone wall, a glass cold frame leaning on the range with
    mushrooms on podzol under it, nether wart on soul sand, flower beds, sweet
    berries, a rain cauldron, paths and a gate.

Looking at the front: x runs left -> right along the front, y is up, z runs
INTO the building (z = 0 is the range's front face plane; the porch stands in
front of it, z -3..-1). In game x runs east and z south: the shop door faces
north, the garden lies to the south.

Materials come from the 'greymantle' style (scenes/greymantle/styles/
greymantle.json, the 'dark' colourway: deepslate-brick bands) through its Roles
resolver and the castlekit Canvas / parts. Build-specific roles (the rubble
mix, the copper still, the cowl, ...) are role overrides here; nothing in
castlekit changes.

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
The issue gave no measurements: every size is an ESTIMATE (the concept's
"about 9 wide" kiln and "roughly 13 x 7" range are the user's rough sizes,
tagged ESTIMATE). The one bed beside the one brewing stand is from the issue.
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

# ---------------------------------------------------------------- the site
GROUND = 64             # ESTIMATE: walking level outside, in the shop, the stillroom and the garden (grass y 63); parameter
SOIL_DEPTH = 3          # ESTIMATE: dirt rows under the grass (y 60..62); no cellar
SITE_X0, SITE_X1 = -5, 25    # ESTIMATE: context ground x range (31 wide)
SITE_Z0, SITE_Z1 = -9, 19    # ESTIMATE: context ground z range (front yard 9 deep, 3 behind the garden)

# ---------------------------------------------------------------- the shop range (low, hipped)
X0, X1 = 0, 12          # ESTIMATE: range x range (13 long, walls 1 thick; "roughly 13 x 7")
Z0, Z1 = 0, 6           # ESTIMATE: range z range (7 deep)
RANGE_ROWS = 5          # ESTIMATE: wall rows y 64..68, single storey
CEIL_Y = GROUND + RANGE_ROWS            # COUNT: ceiling / roof base y 69
PLINTH_ROWS = 1         # ESTIMATE: cobblestone rows at the foot of the range and the drum
HIP_OVERHANG = 1        # ESTIMATE: hip eaves one block past the walls (x -1..13, z -1..7)
HIP_RINGS = (min(X1 - X0, Z1 - Z0) + 2 * HIP_OVERHANG) // 2   # COUNT: 4 rings inside the eave ring, ridge line at z 3
# the low pitch: half a block up per block in (slabs, then full tiles): 26.5 degrees, against the tavern's 45
RIDGE_TOP = CEIL_Y + (HIP_RINGS + 1) / 2   # COUNT: top of the ridge slab, y 71.5

# ---------------------------------------------------------------- the drying kiln (round drum, conical roof)
KX, KZ = X1 + 4, 6      # ESTIMATE: drum centre (16, 6): its west wall shares the range's back-east corner
DRUM_ROWS = (3, 7, 7, 9, 9, 9, 7, 7, 3)   # ESTIMATE: 9-wide circle (as the round lighthouse), rows along x
CORE_ROWS = (3, 5, 7, 7, 7, 5, 3)         # COUNT: the 7-wide room inside the 1-thick wall
STILL_ROWS = 5          # ESTIMATE: stillroom rows y 64..68 (low, corbelled)
F_DRY = GROUND + STILL_ROWS + 1         # COUNT: drying floor walking level 70 (slats y 69)
DRY_ROWS = 6            # ESTIMATE: drying room rows y 70..75 (drum top y 75)
DRUM_TOP = F_DRY + DRY_ROWS - 1         # COUNT: last drum row y 75
BEAM_Y = DRUM_TOP       # COUNT: herb beams across the drum at y 75
# cone: (circle rows, how many block rows) bottom up from DRUM_TOP + 1: 11 wide eave ring, then
# each circle two rows high: a steep (63 degree) cone
CONE = (((3, 7, 9, 9, 11, 11, 11, 9, 9, 7, 3), 1),
        (DRUM_ROWS, 2),
        (CORE_ROWS, 2),
        ((3, 5, 5, 5, 3), 2),
        ((3, 3, 3), 2))                                  # ESTIMATE
CONE_Y0 = DRUM_TOP + 1                                   # COUNT: y 76
CONE_TOP = CONE_Y0 + sum(n for _, n in CONE) - 1         # COUNT: y 84
COWL_Y = CONE_TOP + 1   # COUNT: calcite cowl y 85..86, cap y 87
COWL_ROWS = 2           # ESTIMATE
COWL_CAP = COWL_Y + COWL_ROWS          # COUNT: y 87
VENT = ((KX + 1, COWL_Y, KZ), (KX + 1, COWL_Y + 1, KZ))   # ESTIMATE: the cowl's open side faces east (+x)
VANE_ROWS = 2           # ESTIMATE: spruce-fence vane post y 88..89

# the curved stair: (dx, dz) from the centre, rising one per tread round the back-east of the
# drum, every tread against the wall or one in at the circle's corners
STAIR = ((-1, 3), (0, 3), (1, 3), (1, 2), (2, 2), (2, 1))   # ESTIMATE
HEADROOM = 3            # ESTIMATE: clear rows over every tread
LANDING = (3, 1)        # ESTIMATE: (dx, dz) of the drying-floor cell at the top of the stair

# stillroom
CAULDRONS = ((-1, 0), (1, 0), (0, -1), (0, 1))   # ESTIMATE: four cauldrons ringed round the fire pit
STILL = (0, -3)         # ESTIMATE: the copper still against the front wall of the drum
PIPE_Y = GROUND + 2     # ESTIMATE: the still's pipe runs out through the wall at y 66 ...
DRIP = (KX, GROUND, KZ - 5)   # COUNT: ... over a cauldron outside, in front of the drum (16, 64, 1)

# ---------------------------------------------------------------- openings
DOOR_X = 5              # ESTIMATE: shop door, under the porch
BACK_DOOR_X = 7         # ESTIMATE: back door from the range into the garden
KILN_DOOR = (X1, KZ - 1)   # COUNT: open doorway range -> kiln at (12, 5), through the shared wall
WIN_ROWS = (GROUND + 1, GROUND + 2)      # ESTIMATE: windows y 65..66 (sill y 64, lintel y 67)
WIN_FRONT = ((2, 3), (7, 8))             # ESTIMATE: shop display windows either side of the door
WIN_BACK = ((9, 10),)                    # ESTIMATE: back window over the garden
WIN_WEST = ((4, 4),)                     # ESTIMATE: west window (z) over the cleric's bed
OCULUS_Y = F_DRY + 2    # ESTIMATE: purple-glass oculus (a plus of 5) centred at y 72 on the drum's front face

# ---------------------------------------------------------------- porch
PORCH_X = (3, 7)        # ESTIMATE: porch x 3..7 (piers at the ends)
PORCH_Z = -3            # ESTIMATE: porch front (piers) z -3; 3 deep
PORCH_ROWS = 3          # ESTIMATE: pier rows y 64..66, lintel y 67, tile deck y 68

# ---------------------------------------------------------------- range interior
SHOP_Z = (1, 2)         # ESTIMATE: shop floor between the front wall and the counter line
COUNTER_Z = 3           # ESTIMATE: the counter line
COUNTER_X = (4, 8)      # ESTIMATE: polished-andesite counter x 4..8
GAP_X = 9               # COUNT: the way behind the counter
SHELF_X = (10, 11)      # COUNT: potion shelves on the counter line east of the gap
# the cleric's corner (back-west), in a stone alcove
ALCOVE_X = (1, 2)       # ESTIMATE: alcove x 1..2, z 4..5, walled off from the shop at z 3
ARCH_X = 3              # COUNT: the arch on the alcove's east side, x 3, z 4..5
ARCH_Y = GROUND + 2     # ESTIMATE: arch soffit (upside-down stairs) y 66: 2 clear rows under it
BED_X = 1               # ESTIMATE: the bed along the west wall
BED_Z = (4, 5)          # ESTIMATE: foot z 4, head z 5 against the back wall
BREW = (2, 5)           # ESTIMATE: the brewing stand (job block) right beside the bed's head
CANDLE = (1, GROUND + 4, 4)   # ESTIMATE: candle on a stone bracket high over the bed's foot

# ---------------------------------------------------------------- the physic garden (in the crook)
GARDEN_X = (0, 15)      # ESTIMATE: garden wall x 0 (west) .. x 15 (east, meeting the drum)
GARDEN_Z1 = 15          # ESTIMATE: garden back wall z 15 (garden z 7..14 inside)
GARDEN_WALL_ROWS = 2    # ESTIMATE: a cobblestone row with a stone-brick wall coping
GARDEN_PATH_X = BACK_DOOR_X              # COUNT: path from the back door to the gate
GARDEN_CROSS_Z = 12     # ESTIMATE: cross path along x
FRAME_X = (1, 6)        # ESTIMATE: cold frame x 1..6 (glazed ends), leaning on the range's back wall
FRAME_Z = (7, 9)        # ESTIMATE: cold frame z 7..9 (podzol and mushrooms x 2..5, z 7..8)
WART_BED = (1, 5, 13, 14)               # ESTIMATE: nether wart on soul sand, x 1..5, z 13..14
FLOWER_BEDS = ((1, 6, 10, 11), (8, 11, 8, 10))   # ESTIMATE: two flower beds
BERRIES = (8, 11, 13, 14)               # ESTIMATE: sweet berry bushes x 8..11, z 13..14
RAIN = (12, 8)          # ESTIMATE: rain cauldron (x, z) in the corner against the drum
LIGHTS_MAX = 12         # ESTIMATE: cap on light sources (lanterns, candles, fires): glow stays subtle
PATH_X = (4, 6)         # ESTIMATE: 3-wide dirt path to the porch

INSIDE_X = (X0 + 1, X1 - 1)              # COUNT: range interior x 1..11
INSIDE_Z = (Z0 + 1, Z1 - 1)              # COUNT: range interior z 1..5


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
def build():
    """Returns (World, info)."""
    st = Style('greymantle')
    R = st.roles('dark', overrides={
        'soil': 'dirt',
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
        'lectern': 'lectern', 'pot': 'flower_pot', 'frame_item': 'item_frame',
        'candle': 'candle', 'fire': 'campfire',
        'still': 'copper_block', 'still_cap': 'waxed_cut_copper_stairs', 'pipe': 'weathered_cut_copper',
        'vent_grate': 'copper_grate',
        'cowl': 'calcite', 'vane': 'spruce_fence', 'vane_blade': 'spruce_trapdoor',
        'soul_lantern': 'soul_lantern', 'herbs': 'hanging_roots', 'cobweb': 'cobweb',
        'odd_glass': 'purple_stained_glass_pane', 'frame_glass': 'glass',
        'cleric_bed': 'white_bed',
        'soul_sand': 'soul_sand', 'wart': 'nether_wart', 'berries': 'sweet_berry_bush',
        'mush_bed': 'podzol', 'mush_red': 'red_mushroom', 'mush_brown': 'brown_mushroom',
        'composter': 'composter', 'garden_gate': 'spruce_fence_gate',
    })
    w = World()
    c = Canvas(w, roles=R)

    terrain(c)
    range_walls(c)
    hip_roof(c)
    porch(c)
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


def terrain(c):
    """Flat grass with dirt below; two oaks."""
    for x in range(SITE_X0, SITE_X1 + 1):
        for z in range(SITE_Z0, SITE_Z1 + 1):
            c.put(x, GROUND - 1, z, 'pad')
            for y in range(GROUND - 1 - SOIL_DEPTH, GROUND - 1):
                c.put(x, y, z, 'soil')
    for x, z, s in ((-3, -7, 4), (23, 16, 5)):
        parts.tree(c, x, GROUND, z, seed=s)
    for x in range(PATH_X[0], PATH_X[1] + 1):
        for z in range(SITE_Z0, PORCH_Z):
            c.put(x, GROUND - 1, z, 'path')


def range_walls(c):
    """Rubble-stone walls y 64..68 on a cobblestone plinth, polished-andesite
    quoins (long and short on alternate rows) and window surrounds; spruce
    floor y 63 and ceiling y 69; the doors."""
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
    for xa, xb in WIN_BACK:
        window(range(xa, xb + 1), Z1, True)
    for za, zb in WIN_WEST:
        window(range(za, zb + 1), X0, False)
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


def porch(c):
    """The deep stone porch over the shop door: rail piers with
    polished-andesite caps and lintels, a deck of deepslate tiles with a slab
    eave, the hanging sign under the front lintel and a soul lantern within."""
    xa, xb = PORCH_X
    zf = PORCH_Z
    yl = GROUND + PORCH_ROWS                          # lintel y 67
    for x in (xa, xb):
        for y in range(GROUND, yl):
            c.put(x, y, zf, 'rail' if y > GROUND else 'base')
    for x in range(xa, xb + 1):
        c.put(x, yl, zf, 'quoin')
    for x in (xa, xb):
        for z in range(zf + 1, Z0):
            c.put(x, yl, z, 'quoin')
    for x in range(xa - 1, xb + 2):                   # deck: tiles over, a slab eave round the front and sides
        for z in range(zf - 1, Z0):
            edge = x in (xa - 1, xb + 1) or z == zf - 1
            c.put(x, yl + 1, z, 'roof_slab' if edge else 'roof', **({'half': 'bottom'} if edge else {}))
    c.put(DOOR_X, yl - 1, zf, 'sign', facing='-z')    # hanging sign under the front lintel (2 clear rows below)
    c.put(DOOR_X, yl, zf + 2, 'soul_lantern', hanging=True)
    c.put(xa + 1, GROUND, zf + 1, 'pot', plant='red_mushroom')
    c.put(xb - 1, GROUND, zf + 1, 'pot', plant='allium')


def drum(c):
    """The kiln's round stone drum y 64..75: a cobblestone plinth, stone
    bricks (weathered), deepslate-brick bands at the drying floor and the
    top; the stillroom floor; slit windows; the purple-glass oculus; the open
    doorway from the range."""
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
    for x, z, dx, dz in ((KX + 4, KZ, 1, 0), (KX, KZ + 4, 0, 1)):   # slit windows, stillroom and drying floor
        for y in (GROUND + 1, GROUND + 2, F_DRY + 1, F_DRY + 2):
            c.put(x, y, z, 'glass', axis='x' if dz else 'z')
    for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):        # the oculus on the front face
        c.put(KX + dx, OCULUS_Y + dy, KZ - 4, 'odd_glass', axis='x')
    kx, kz = KILN_DOOR
    for y in (GROUND, GROUND + 1):
        c.remove(kx, y, kz)
    c.put(kx, GROUND + 2, kz, 'quoin')


def cone(c):
    """The steep cone: each circle two rows high, the wall rows full tiles,
    the steps stairs facing the axis; hollow inside, closed at the top by the
    calcite cowl (open only on its vent side), a spruce-fence vane on top."""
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


def stair(c):
    """The curved spruce stair round the back-east of the drum, barrels
    stacked under the higher treads, a railing on the drying floor."""
    for p in stair_clear():
        c.remove(*p)
    for x, y, z, f in flight():
        c.put(x, y, z, 'tread', facing=f, half='bottom')
        for yy in range(GROUND, min(y, GROUND + 2)):
            c.put(x, yy, z, 'barrel', facing='+y')
    for dx, dz in ((0, 2), (-1, 2), (1, 1)):
        c.put(KX + dx, F_DRY, KZ + dz, 'railing')


def stillroom(c):
    """The low vaulted stillroom: a sunken campfire in a deepslate-brick pit
    ringed by four cauldrons, a copper still against the front wall with its
    pipe out through the wall to a cauldron outside, corbels round the wall
    (the vault), herbs, a shelf of ingredients."""
    c.put(KX, GROUND - 2, KZ, 'pit')
    c.put(KX, GROUND - 1, KZ, 'fire', facing='-z')
    for (dx, dz), (lv, fill) in zip(CAULDRONS, ((3, 'water'), (2, 'potion'), (3, 'potion'), (1, 'water'))):
        c.put(KX + dx, GROUND, KZ + dz, 'cauldron', level=lv, fill=fill)
    sx, sz = KX + STILL[0], KZ + STILL[1]
    c.put(sx, GROUND, sz, 'still')
    c.put(sx, GROUND + 1, sz, 'still_cap', facing='+z')
    c.put(sx, PIPE_Y, sz, 'pipe')
    c.put(sx, PIPE_Y, sz - 1, 'pipe')                # through the drum wall
    c.put(sx, PIPE_Y, sz - 2, 'pipe')                # outside, over the drip cauldron
    c.put(*DRIP, 'cauldron', level=2, fill='water')
    keep = stair_clear() | {(x, y, z) for x, y, z, _ in flight()}
    for x, z in ring(CORE):                           # the vault: corbels round the wall
        y = F_DRY - 2
        if (x, y, z) in keep or (x, z) == (sx, sz) or (x, z) == (KILN_DOOR[0] + 1, KILN_DOOR[1]):
            continue
        c.put(x, y, z, 'trim_stairs', facing=_away(x, z), half='top')
    c.put(KX - 2, GROUND, KZ - 2, 'shelf')
    c.put(KX - 2, GROUND + 1, KZ - 2, 'pot', plant='brown_mushroom')
    c.put(KX + 2, GROUND, KZ - 2, 'barrel', facing='+y')
    c.put(KX + 2, GROUND + 1, KZ - 2, 'barrel', facing='+y')
    c.put(KX + 3, GROUND, KZ - 1, 'chest', facing='-x')
    for dx, dz in ((-1, -2), (1, -1)):
        c.put(KX + dx, F_DRY - 2, KZ + dz, 'herbs')  # hung from the slats


def _away(x, z):
    """Facing away from the axis: an upside-down stair's high side toward the wall."""
    f = to_centre(x, z)
    return {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]


def drying_floor(c):
    """The slatted drying floor y 69: spruce trapdoors and slabs in
    alternate rows, a copper grate over the fire; three spruce beams across
    the drum at y 75 hung with herb bundles; barrels, a chest, cobwebs in the
    nook behind the barrels, a soul lantern."""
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
            if z == KZ + dz and (x - KX) % 2 == 0 and (x, BEAM_Y - 1, z) not in keep:
                c.put(x, BEAM_Y - 1, z, 'herbs')
        for x, z in sorted(CORE):
            if z == KZ + dz and (x - KX) % 2 and abs(x - KX) < 3:
                c.put(x, BEAM_Y - 1, z, 'herbs')
    for dz in (-1, 0, 1):
        c.put(KX - 3, F_DRY, KZ + dz, 'barrel', facing='+y')
    c.put(KX - 2, F_DRY, KZ - 2, 'chest', facing='+x')
    c.put(KX - 3, F_DRY + 1, KZ, 'barrel', facing='+y')
    for x, y2, z in ((KX - 3, BEAM_Y - 1, KZ - 1), (KX - 3, BEAM_Y - 1, KZ + 1), (KX - 2, BEAM_Y - 1, KZ - 2),
                     (KX - 3, F_DRY + 2, KZ - 1)):
        c.put(x, y2, z, 'cobweb')
    c.put(KX + 1, BEAM_Y - 1, KZ - 2, 'soul_lantern', hanging=True)


def frame(c, x, y, z, wall, item):
    c.put(x, y, z, 'frame_item', wall=wall, item=item)


def shop(c):
    """Display ledges in the front windows with potions in item frames,
    potion shelves (bookshelves with item frames) on both end walls and the
    counter line, the polished-andesite counter, stores behind it, a lantern
    and herbs from the ceiling."""
    y = GROUND
    items = ('potion', 'ghast_tear', 'glowstone', 'potion')
    k = 0
    for xa, xb in WIN_FRONT:
        for x in range(xa, xb + 1):
            c.put(x, y, Z0 + 1, 'ledge', half='top')
            frame(c, x, y + 1, Z0 + 1, '-y', items[k % len(items)])
            k += 1
    for z, item in zip(range(SHOP_Z[0], SHOP_Z[1] + 1), ('potion', 'blaze_powder')):
        for yy in (y, y + 1):
            c.put(X0 + 1, yy, z, 'shelf')
            c.put(X1 - 1, yy, z, 'shelf')
        if z != Z0 + 1:                               # z 1 has the ledge's frame in front of it
            frame(c, X0 + 2, y + 1, z, '-x', item)
        else:                                         # z 2 has the counter shelf's frame beside it
            frame(c, X1 - 2, y + 1, z, '+x', 'spider_eye')
    for x in range(COUNTER_X[0], COUNTER_X[1] + 1):
        c.put(x, y, COUNTER_Z, 'counter')
    c.put(COUNTER_X[0], y + 1, COUNTER_Z, 'pot', plant='red_mushroom')
    c.put(6, y + 1, COUNTER_Z, 'candle')
    frame(c, 7, y + 1, COUNTER_Z, '-y', 'potion')
    c.put(COUNTER_X[1], y + 1, COUNTER_Z, 'pot', plant='allium')
    for x, item in zip(range(SHELF_X[0], SHELF_X[1] + 1), ('sugar', 'magma_cream')):
        for yy in (y, y + 1):
            c.put(x, yy, COUNTER_Z, 'shelf')
        frame(c, x, y + 1, COUNTER_Z - 1, '+z', item)
    # behind the counter: stores along the back wall, clear of the back door and the kiln doorway
    c.put(4, y, Z1 - 1, 'barrel', facing='+y')
    c.put(4, y + 1, Z1 - 1, 'barrel', facing='+y')
    c.put(5, y, Z1 - 1, 'chest', facing='-z')
    c.put(9, y, Z1 - 1, 'lectern', facing='-z')
    c.put(DOOR_X, CEIL_Y - 1, 2, 'lantern', hanging=True)
    for x in (5, 8):
        c.put(x, CEIL_Y - 1, Z1 - 1, 'herbs')


def cleric_corner(c):
    """The cleric's alcove in the back-west corner: walled off from the shop
    at z 3, open to the back room under a stone arch at x 3; the bed along the
    west wall with the brewing stand (the job block, the only one) right
    beside its head; a candle on a stone bracket."""
    y = GROUND
    for x in range(ALCOVE_X[0], ALCOVE_X[1] + 1):     # wall between the shop and the alcove
        for yy in range(GROUND, CEIL_Y):
            c.put(x, yy, COUNTER_Z, 'wall')
    for yy in range(GROUND, CEIL_Y):                  # the arch pier at the counter's end
        c.put(ARCH_X, yy, COUNTER_Z, 'quoin')
    for z, f in ((BED_Z[0], '-z'), (BED_Z[1], '+z')):  # the arch: upside-down stairs, wall over it
        c.put(ARCH_X, ARCH_Y, z, 'trim_stairs', facing=f, half='top')
        for yy in range(ARCH_Y + 1, CEIL_Y):
            c.put(ARCH_X, yy, z, 'wall' if yy > ARCH_Y + 1 else 'feature')
    c.world.bed(BED_X, y, BED_Z[0], c.R('cleric_bed'), facing='+z')
    c.put(BREW[0], y, BREW[1], 'brewing')
    bx, by, bz = CANDLE
    c.put(bx, by - 1, bz, 'trim_slab', half='top')
    c.put(bx, by, bz, 'candle')


def garden(c):
    """The walled physic garden in the crook of the L: a cold frame of glass
    against the range (mushrooms on podzol under it), flower beds, nether
    wart on soul sand, sweet berries, a rain cauldron, paths, a gate and a
    soul lantern on a post."""
    za, zb = Z1 + 1, GARDEN_Z1
    xa, xb = GARDEN_X
    roles = ('base', 'rail')
    g = GROUND - 1

    def wall_at(x, z):
        if (x, z) in DRUM:
            return
        for k in range(GARDEN_WALL_ROWS):
            c.put(x, GROUND + k, z, roles[k])
    for x in range(xa, xb + 1):
        wall_at(x, zb)
    for z in range(za, zb):
        wall_at(xa, z)
        if z > KZ + 4:
            wall_at(xb, z)
    for k in range(GARDEN_WALL_ROWS):
        c.remove(GARDEN_PATH_X, GROUND + k, zb)
    c.put(GARDEN_PATH_X, GROUND, zb, 'garden_gate', facing='+z')
    for z in range(za, SITE_Z1 + 1):                 # paths
        c.put(GARDEN_PATH_X, g, z, 'path')
    for x in range(xa + 1, xb):
        if (x, GARDEN_CROSS_Z) not in DRUM:
            c.put(x, g, GARDEN_CROSS_Z, 'path')
    # the cold frame: cobblestone kerb, glass-pane sides, a stepped glass roof leaning on the range
    fx0, fx1 = FRAME_X
    fz0, fz1 = FRAME_Z
    for x in range(fx0, fx1 + 1):
        for z in range(fz0, fz1 + 1):
            side = x in (fx0, fx1) or z == fz1
            if side:
                c.put(x, GROUND, z, 'base')
                c.put(x, GROUND + 1, z, 'glass', axis='z' if x in (fx0, fx1) and z != fz1 else 'x')
                if z == fz0:
                    c.put(x, GROUND + 2, z, 'glass', axis='z')
            else:
                c.put(x, g, z, 'mush_bed')
                if (x + z) % 2 == 0 or z == fz0:
                    c.put(x, GROUND, z, 'mush_red' if (x + 2 * z) % 3 == 0 else 'mush_brown')
            c.put(x, GROUND + 2 + (z == fz0), z, 'frame_glass')
    # flower beds
    flowers = ('allium', 'azure_bluet', 'cornflower', 'lily_of_the_valley', 'oxeye_daisy', 'blue_orchid',
               'poppy', 'dandelion')
    for i, (x0, x1, z0, z1) in enumerate(FLOWER_BEDS):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, z) == (x1, z1) and i == 1:
                    continue
                if (x, z) not in DRUM:
                    c.put_block(x, GROUND, z, flowers[(x * 3 + z + i) % len(flowers)])
    x0, x1, z0, z1 = WART_BED                         # nether wart on soul sand
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, g, z, 'soul_sand')
            c.put(x, GROUND, z, 'wart', age=3 if (x + z) % 3 else 2)
    x0, x1, z0, z1 = BERRIES
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, GROUND, z, 'berries', age=3 if (x + z) % 2 else 2)
    c.put(RAIN[0], GROUND, RAIN[1], 'cauldron', level=3, fill='water')
    c.put(RAIN[0], GROUND, RAIN[1] + 1, 'composter', level=6)
    for x, z in ((13, 13), (14, 13), (13, 14), (14, 14)):     # herbs in the east corner
        c.put_block(x, GROUND, z, ('oxeye_daisy', 'allium', 'azure_bluet', 'lily_of_the_valley')[(x + z) % 4])
    parts.lantern_post(c, GARDEN_PATH_X + 1, GROUND, GARDEN_CROSS_Z - 1, h=2, post='timber_fence',
                       light='soul_lantern')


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


def walk_check(w):
    """Walk from the path in front of the porch as a player without jumping:
    2 clear rows at every step (3 where a step up starts), a step up of one
    only onto a stair block, a step down of at most one; doors and gates are
    passable. Returns ({name: route from the path}, every position reached)
    or raises AssertionError."""
    start = (DOOR_X, GROUND, PORCH_Z - 2)

    def ok(x, L, z):
        if not (SITE_X0 <= x <= SITE_X1 and SITE_Z0 <= z <= SITE_Z1):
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
        'garden': route_to({(x, z) for x in range(GARDEN_X[0] + 1, GARDEN_X[1])
                            for z in range(GARDEN_CROSS_Z, GARDEN_Z1)}, GROUND),
        'nether wart': route_to({(x, WART_BED[2] - 1) for x in range(WART_BED[0], WART_BED[1] + 1)}, GROUND),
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
