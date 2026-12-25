"""Nether portal hall with a Nether storage vault: the build itself (constants + build()).

A standalone greymantle module on one 16 x 16 plot (not placed in ward 1, and
separate from the lava house's "With the Nether portal room" variant): a
cross-gabled stone hall whose taller portal bay at the back houses a working
Nether portal on a raised blackstone dais under a pointed blackstone arch, and
below it a storage vault for Nether materials, reached by a straight stair
from the portal floor.

Frame (the repo's): x left -> right across the front, y up, z into the build,
z = 0 the plot's front edge. The plot is x, z 0..15; y = 0 is the main-floor
walking level (floor blocks at y = -1), as the watch tower. As every
greymantle plot building (v4), everything above ground stays on the usable
12 x 12 (x, z 2..13) inside the plot's 2-block border, the walkway (v5: dirt
path on its outer block, grass on the rest).

Massing (a T in plan, two roofs crossing):
    border     the plot's 2-block border (the walkway round it): dirt path
               on the outer ring (x or z 0, 15; two plots make a 2-wide
               path), grass on the inner ring
    apron      cobbled (cobblestone, a polished-andesite path to the door,
               stone-brick ends), x 2..12, z 2, a lantern post on each end;
               the andesite path runs on across the grass ring (z 1) to the
               path ring
    hall       outer walls x 3..11, z 3..8 (9 x 6; 7 x 4 inside), walls
               y 0..6: cobblestone plinth, stone bricks, diorite quoins and a
               diorite band; a 45-degree deepslate-tile gable with its ridge
               along x (eaves to the front and back, gables to the sides),
               ridge y 10; a dark-oak door on the centre line (x 7) in a
               diorite surround under a small gabled deepslate hood
    portal bay outer walls x 4..10, z 8..12 (7 x 5; 5 x 3 inside), walls
               y 0..9 with a polished-blackstone-brick band on top; a
               45-degree gable with its ridge along z (y 14), crossing above
               the hall roof; a purple-glass round window in each gable;
               lancet windows in its sides; buttresses with blackstone caps
    portal     on a polished blackstone brick dais (one step up, y 0) in the
               bay: obsidian frame 5 wide x 6 tall (inside 3 x 4), plane
               along x at z 11 against the bay's back wall, centred on x 7,
               its bottom row sunk in the dais; crying-obsidian corners
               (decorative); a pointed polished-blackstone-brick arch round
               the frame with a gilded-blackstone keystone; soul lanterns on
               the dais, a lantern on a chain from the ridge
    stair      a straight 1-wide flight along the hall's left wall (x 4): 6
               treads from the main floor (top tread z 5, flush with the
               floor) down to the vault (bottom tread z 10, landing z 11)
The vault (under the whole plot, walls on x 0..15, z 0..15, 14 x 14 inside;
the greymantle cellar: castlekit parts.cellar, deepslate-brick walls on a
deepslate-tile base row, polished deepslate floor, stone-brick ceiling, the
floor slab 2 thick; its ceiling under the path ring, the grass and the apron):
    floor y -7, walking level y -6, 4 clear rows (y -6..-3), ceiling y -2
    stair    the flight in a walled slot (x 3 and x 5), a 3-thick wall
             (x 1..3) under the hall's left wall beside it
    storage  eighteen double-chest pairs 2 high along the front, right and
             back walls; overflow barrels in the corners; the work row
             (drop-off barrel, blast furnace, smithing table) on the left
             wall at the stair foot
    display  a 4 x 4 island in the middle: netherrack, blackstone, magma,
             nether bricks; nether wart on soul sand; quartz, glowstone,
             basalt, shroomlight; ancient debris, a netherite block, gilded
             blackstone, crying obsidian
    pillars  deepslate-brick pillars under the hall's front wall (centre
             and right corner)

Materials: the greymantle style (styles/greymantle.json, light colourway)
through castlekit's Style, Roles, Canvas and parts, as the watch tower and the
lighthouse. Nether blocks and furniture are literal block ids (put_block), not
style roles. Nothing in castlekit changes.

Every number is a named constant. Source tags:
    USER      stated by the user (the brief: a portal on the main floor, a
              Nether storage vault below, a stair between them; v2: "a little
              more flair but not extreme"; v3: "the vault is underground it
              should take the whole chunk"; v4: "shrink the building a
              little ... I have walkways around all my buildings"; v5: "the
              paths are only 2 blocks wide ... just grass except the outer
              block")
    COUNT     derived from other constants
    ESTIMATE  a design proposal (change freely; the build re-derives from it)
Everything but the plot, its border and path ring and the vault's extent is a design proposal (ESTIMATE).
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                        # noqa: E402
from castlekit import Style, Canvas, parts as P      # noqa: E402

# ---------------------------------------------------------------- plot
PLOT = 16               # USER (the style's plot module): one 16 x 16 plot, x, z 0..15
BORDER = 2              # USER (v4, walkway convention from scenes/jarngard/README.md and butcher/butcher_kit.py):
                        # the 2-block border round every plot, kept clear of building (4 blocks between two plots,
                        # USER v5: "we reserve 4 blocks for larger paths if desired")
USABLE = (BORDER, PLOT - 1 - BORDER)    # COUNT: usable x, z 2..13 (12 x 12): everything above grade stays inside
PATH_RING = 1           # USER (v5): "the paths are only 2 blocks wide": each plot gives its outer block (x or z 0, 15)
                        # to the path, so two neighbouring plots make the 2-wide path (as LANE in jarngard/ward2/ward2_kit.py)
PATH_ROLE = 'path'      # USER (via jarngard/ward2/ward2_kit.py PATH: "all paths dirt, 2 wide"): the style's 'path' role,
                        # dirt path, on the outer ring
BORDER_ROLE = 'pad'     # USER (v5): "just grass except the outer block": the rest of the border is the grass pad
DOOR_LINK = True        # ESTIMATE (v5): the andesite path from the door runs on across the grass ring (z 1) to the path
                        # ring, as the butcher's and the logging hut's door paths run out to the plot's path
CONTEXT = 2             # ESTIMATE (view only): ground shown outside the plot edge: the neighbour's path block, then grass

# ---------------------------------------------------------------- hall (front block)
HX0, HX1 = 3, 11        # ESTIMATE (v4, was 2..12): hall outer walls x 3..11 (9 wide, odd: door, portal and bay
                        # ridge on x 7); the verges (x 2, 12) stay on the usable 12 x 12
HZ0, HZ1 = 3, 8         # ESTIMATE (v4, was 3..10): hall outer walls z 3..8 (6 deep); z 8 is shared with the portal
                        # bay; the front eaves and the door hood (z 2) on the usable's front row
MID = (HX0 + HX1) // 2  # COUNT: 7, the centre line
IX0, IX1 = HX0 + 1, HX1 - 1   # COUNT: hall inside x 4..10 (7)
IZ0, IZ1 = HZ0 + 1, HZ1 - 1   # COUNT: hall inside z 4..7 (4)
WALL_TOP = 6            # ESTIMATE: hall wall rows y 0..6, diorite band on y 6 (6 clear rows inside)
BASE_ROWS = 2           # ESTIMATE: cobblestone plinth rows y 0..1
QUOIN_ROWS = 2          # ESTIMATE: diorite quoins on the corners, every other 2 rows
OVERHANG = 1            # ESTIMATE: eaves and verges overhang 1 (both roofs)
ROOF_Y = WALL_TOP + 1   # COUNT: 7, the hall's eaves row (at z HZ0 - OVERHANG)
RIDGE_Y = ROOF_Y + (HZ1 - HZ0 + 2 * OVERHANG - 1) // 2   # COUNT: 10, the hall ridge (two full rows, z 5 and 6)
BEAM_XS = (5, 9)        # ESTIMATE: dark-oak tie beams along z at the wall top, a lantern under each
BEAM_LANTERN_Z = 6      # ESTIMATE: the lanterns' row
FRONT_WIN_XS = (4, 10)  # ESTIMATE: front windows either side of the door
SIDE_WIN_ZS = (5, 6)    # ESTIMATE (v4, was 5 and 8): a 2-wide window in each hall side wall, under the gable window
WIN_Y, WIN_H = 2, 2     # ESTIMATE: hall windows y 2..3, a chiseled head above
GABLE_WIN_ZS = (5, 6)   # COUNT: a 2-wide window under each hall-gable's 2-wide ridge
GABLE_WIN_Y = 7         # ESTIMATE (v4, was 8): hall-gable windows y 7..8, chiseled heads on y 9 (ridge y 10)
DOOR_HOOD_Y = 3         # ESTIMATE: deepslate hood over the door (stairs y 3, slab y 4), one block out (z 2)

# ---------------------------------------------------------------- portal bay (back block)
BX0, BX1 = 4, 10        # ESTIMATE (v4, was 3..11): bay outer walls x 4..10 (7 wide), inside x 5..9 (5, the frame's
                        # width); the portal arch's jambs stand in its side walls
BZ0, BZ1 = HZ1, 12      # ESTIMATE (v4, was 10..14): bay outer walls z 8..12 (front wall = the hall's back wall), inside
                        # z 9..11; the back eaves and back buttresses (z 13) on the usable's last row
BAY_TOP = 9             # ESTIMATE: bay wall rows y 0..9, polished-blackstone-brick band on y 9 (taller than the hall)
BAY_ROOF_Y = BAY_TOP + 1                               # COUNT: 10, the bay's eaves row (at x BX0 - OVERHANG)
BAY_RIDGE_Y = BAY_ROOF_Y + MID - (BX0 - OVERHANG)      # COUNT: 14, the bay ridge (4 rows above the hall's 10)
BAY_GABLE_WIN = 12      # ESTIMATE (v4, was 13): purple-glass round (plus) window in each bay gable, centred on y 12
LANCET_Z = 10           # ESTIMATE (v4, was 12): lancet window in each bay side wall
LANCET_Y, LANCET_H = 2, 4   # ESTIMATE: lancets y 2..5, a chiseled head on y 6
ARCH_X0, ARCH_X1 = BX0 + 1, BX1 - 1   # COUNT: the opening from the hall into the bay, x 5..9
ARCH_H = 5              # ESTIMATE: diorite arch head on y 5 (parts.arch: springers y 4, tip y 6)
BUTTRESS_SIDE_Z = 11    # COUNT (v4, was 13): a two-step buttress on each bay side wall (x 2..3 and 11..12), at the portal
BUTTRESS_SIDE_H = (7, 4)   # ESTIMATE: step heights (inner, outer)
BUTTRESS_BACK_XS = (5, 9)  # ESTIMATE: one-step buttresses on the bay's back wall (z 13, the usable's last row)
BUTTRESS_BACK_H = 6     # ESTIMATE

# ---------------------------------------------------------------- portal
PORTAL_IN_W, PORTAL_IN_H = 3, 4   # ESTIMATE: portal inside 3 x 4 (the smallest is 2 x 3; "standard or slightly larger")
FRAME_W = PORTAL_IN_W + 2         # COUNT: 5
FRAME_H = PORTAL_IN_H + 2         # COUNT: 6
PORTAL_Z = BZ1 - 1      # COUNT: 11, the frame's plane, against the bay's back wall
FX0 = MID - FRAME_W // 2          # COUNT: frame x 5..9
FX1 = FX0 + FRAME_W - 1
DAIS = (ARCH_X0, ARCH_X1, BZ0 + 1, PORTAL_Z)   # COUNT: polished blackstone brick dais x 5..9, z 9..11
DAIS_Y = 0              # ESTIMATE: dais blocks on y 0 (one step up: walking level y 1)
STEP_Z = BZ0            # COUNT: 8, a row of blackstone stairs in the arch up onto the dais
FY0 = DAIS_Y            # COUNT: bottom row sunk in the dais, so the portal walks at y 1
FY1 = FY0 + FRAME_H - 1           # COUNT: frame top row y 5
CORNERS = 'crying_obsidian'       # ESTIMATE: decorative corners (not part of a working frame); obsidian works too
SURROUND_X = (FX0 - 1, FX1 + 1)   # COUNT: blackstone jambs x 4 and 10 beside the frame, in the bay's side walls
SURROUND_KEY_Y = FY1 + 3          # COUNT: 8, the gilded-blackstone keystone at the arch's point
DAIS_LANTERNS = ((ARCH_X0, BZ0 + 1), (ARCH_X1, BZ0 + 1))   # COUNT: soul lanterns on 1-high posts, dais front corners
CHAIN_LANTERN = (MID, BZ0 + 1, 9)  # ESTIMATE: (x, z, y) a lantern on a chain from under the bay ridge

# ---------------------------------------------------------------- vault
VX0, VX1, VZ0, VZ1 = 0, PLOT - 1, 0, PLOT - 1   # USER (stated by the user: whole chunk): vault walls on the plot edge,
                                                # x 0..15, z 0..15 (inside x 1..14, z 1..14, 14 x 14)
VAULT_DEPTH = 6         # ESTIMATE (kept from v2): the style's storey: 4 clear rows over a 2-thick slab (parts.cellar)
VB = -VAULT_DEPTH       # COUNT: vault walking level y -6 (floor y -7, slab y -8)
VAULT_TOP = -3          # COUNT: last clear row; ceiling y -2, main floor y -1
CHEST_STACK = 2         # ESTIMATE: chests 2 high (y -6, -5)

# ---------------------------------------------------------------- stair
STAIR_X = IX0           # ESTIMATE: the flight runs along the hall's left wall, x 4
STAIR_BOTTOM_Z = 10     # ESTIMATE: lowest tread z 10 (landing z 11, under the bay); top tread z 5, landing z 4 by the
                        # door; the flight passes under the hall's back wall (z 8), which closes the opening's far end
STAIR_TREADS = VAULT_DEPTH        # COUNT: 6 treads, one per row (rise 1, run 1)
STAIR_TOP_Z = STAIR_BOTTOM_Z - STAIR_TREADS + 1   # COUNT: 5
HEADROOM = 3            # ESTIMATE: clear rows over every tread (parts.cellar_stair)

# ---------------------------------------------------------------- storage (vault)
STAIR_WALL = (1, 3, STAIR_TOP_Z - 1, STAIR_BOTTOM_Z)   # ESTIMATE (v4, was x 1..2): x 1..3, z 4..10: a 3-thick wall
                        # under the hall's left wall (x 3), the stair slot's left side (a strip beside it would be dead space)
PILLARS = ((MID, HZ0), (HX1, HZ0))   # ESTIMATE (v4: the back right one dropped, it would stand in the island):
                        # deepslate-brick pillars under the hall's front wall (centre and right corner), diorite caps
# double chests (2 cells) 2 high; (first cell, second cell, facing, label)
CHESTS = (
    # right wall (x 14), front to back
    ((14, 2), (14, 3), '-x', 'Netherrack'),
    ((14, 4), (14, 5), '-x', 'Blackstone and polished blackstone'),
    ((14, 6), (14, 7), '-x', 'Basalt and smooth basalt'),
    ((14, 8), (14, 9), '-x', 'Soul sand and soul soil'),
    ((14, 10), (14, 11), '-x', 'Nether quartz and quartz blocks'),
    ((14, 12), (14, 13), '-x', 'Glowstone and glowstone dust'),
    # back wall (z 14), left to right
    ((2, 14), (3, 14), '-z', 'Nether bricks'),
    ((4, 14), (5, 14), '-z', 'Magma blocks and magma cream'),
    ((6, 14), (7, 14), '-z', 'Nether wart and wart blocks'),
    ((8, 14), (9, 14), '-z', 'Crimson and warped stems and planks'),
    ((10, 14), (11, 14), '-z', 'Fungi, roots, vines and shroomlights'),
    ((12, 14), (13, 14), '-z', 'Blaze rods and blaze powder'),
    # front wall (z 1), left to right
    ((2, 1), (3, 1), '+z', 'Ghast tears and fire charges'),
    ((4, 1), (5, 1), '+z', 'Gold nuggets and ingots (bartering)'),
    ((6, 1), (7, 1), '+z', 'Barter loot: pearls, string, crying obsidian'),
    ((8, 1), (9, 1), '+z', 'Ancient debris and netherite scrap'),
    ((10, 1), (11, 1), '+z', 'Netherite ingots and upgrade templates'),
    ((12, 1), (13, 1), '+z', 'Portal spares: obsidian, flint and steel'),
)                       # ESTIMATE: contents are suggestions
DROP_OFF = (1, 11)      # ESTIMATE: drop-off barrel on the left wall, beside the stair foot
BLAST = (1, 12)         # ESTIMATE: blast furnace (ancient debris -> netherite scrap)
SMITHING = (1, 13)      # ESTIMATE: smithing table (netherite upgrades)
BARRELS = ((1, 1), (14, 1), (1, 14), (14, 14))   # ESTIMATE: overflow barrels 2 high in the four corners
ISLAND = (8, 11, 6, 9)  # ESTIMATE (v4, was x 7..10): display island x 8..11, z 6..9 (2-wide aisles round it)
DISPLAY_ROWS = (        # ESTIMATE: (z, blocks left to right); the wart row is WART_Z
    (6, ('netherrack', 'blackstone', 'magma_block', 'nether_bricks')),
    (8, ('quartz_block', 'glowstone', 'polished_basalt', 'shroomlight')),
    (9, ('ancient_debris', 'netherite_block', 'gilded_blackstone', 'crying_obsidian')),
)
WART_Z = 7              # ESTIMATE: nether wart on soul sand sunk in the floor, the island's second row
VAULT_LANTERNS = ((5, 2), (10, 2), (13, 7), (7, 7), (5, 12), (10, 12))   # ESTIMATE: hanging lanterns (x, z) on the ceiling

# ---------------------------------------------------------------- main-floor fittings
KIT_CHESTS = ((IX1, 4), (IX1, 5))   # ESTIMATE: "going through" chest (fire resistance, gold armour), right wall x 10
BREWING = (IX1, 6)      # ESTIMATE: brewing stand for fire-resistance potions
ARMOUR = (IX1, 7)       # ESTIMATE: armour stand (gold boots against piglins)
COURT = (USABLE[0], USABLE[1] - 1, USABLE[0], HZ0 - 1)   # ESTIMATE (v4, was x 3..11, z 0..2): the forecourt cut to a
                        # cobbled apron x 2..12 on the usable's front row (z 2); the border in front is the walkway
LAMP_POSTS = ((COURT[0], COURT[2]), (COURT[1], COURT[2]))   # COUNT: lantern posts on the apron's ends, (2, 2), (12, 2)

ROLES = {'shadow': 'polished_blackstone'}   # render stand-in (not used in the design)
TRIM = 'polished_blackstone_bricks'         # ESTIMATE: the Nether trim block (bay band, dais, arch, posts)
TRIM_STAIRS = 'polished_blackstone_brick_stairs'


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


# ---------------------------------------------------------------- pieces
def in_usable(x, z):
    return USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1]


def on_path_ring(x, z):
    """The plot's outer block ring (x or z 0, 15): its half of the 2-wide path."""
    return min(x, z) < PATH_RING or max(x, z) > PLOT - 1 - PATH_RING


def ground_role(x, z):
    """The ground row's (y -1) role on a plot cell: the dirt path on the outer
    ring, grass on the rest of the 2-block border (the walkway), the andesite
    door path across the grass ring, the cobbled apron (andesite path to the
    door, stone-brick ends under the lantern posts, cobbles) or the grass pad."""
    if on_path_ring(x, z):
        return PATH_ROLE
    x0, x1, z0, z1 = COURT
    if not in_usable(x, z):
        if DOOR_LINK and z < z0 and MID - 1 <= x <= MID + 1:
            return 'pave_band'                           # the door path on to the path ring
        return BORDER_ROLE
    if x0 <= x <= x1 and z0 <= z <= z1:
        if MID - 1 <= x <= MID + 1:
            return 'pave_band'                           # the path to the door
        if x in (x0, x1):
            return 'pave'                                # stone-brick ends under the posts
        return 'base'                                    # cobbles
    return 'pad'


def context_role(x, z):
    """Outside the plot (view only): the neighbouring plots' path ring next to
    the edge (completing the 2-wide path), grass beyond."""
    d = max(-x, x - (PLOT - 1), -z, z - (PLOT - 1))
    return PATH_ROLE if d <= PATH_RING else BORDER_ROLE


def ground(c, context=True):
    """Ground row (y -1): the dirt path ring and the grass round the plot's
    2-block border, the grass pad on the usable 12 x 12, the cobbled apron
    and its lantern posts; with context the neighbours' path ring and grass
    outside the plot (view only)."""
    m = CONTEXT if context else 0
    for x in range(-m, PLOT + m):
        for z in range(-m, PLOT + m):
            inside = 0 <= x < PLOT and 0 <= z < PLOT
            c.put(x, -1, z, ground_role(x, z) if inside else context_role(x, z))
    for x, z in LAMP_POSTS:
        P.lantern_post(c, x, 0, z, h=2, post='timber_fence')


def vault(c):
    """The greymantle cellar under the whole plot, then the stair down along
    the hall's left wall in a walled slot, and the pillars."""
    b = P.cellar(c, VX0, VX1, VZ0, VZ1, VAULT_DEPTH)
    assert b == VB
    treads = P.cellar_stair(c, STAIR_X, STAIR_BOTTOM_Z, VAULT_DEPTH, '-z', headroom=HEADROOM)
    # close the open side of the flight in the vault: a solid wall at x 4 beside
    # the treads that stand 2 or more above the vault floor, a rail where it is lower
    for x, y, z in treads:
        if y - VB >= 2:
            c.fill(STAIR_X + 1, VB, z, STAIR_X + 1, VAULT_TOP, z, 'vault_wall')
        elif y - VB == 1:
            c.put(STAIR_X + 1, VB, z, 'vault_wall')
            c.put(STAIR_X + 1, VB + 1, z, 'rail')
    c.fill(STAIR_X, VB, STAIR_TOP_Z - 1, STAIR_X + 1, VAULT_TOP, STAIR_TOP_Z - 1, 'vault_wall')  # nook under the top landing
    x0, x1, z0, z1 = STAIR_WALL                          # the slot's left side, under the hall's left wall
    c.fill(x0, VB, z0, x1, VAULT_TOP, z1, 'vault_wall')
    c.fill(x0, VB, z0, x1, VB, z1, 'vault_wall_base')
    for x, z in PILLARS:
        c.put(x, VB, z, 'vault_wall_base')
        c.fill(x, VB + 1, z, x, VAULT_TOP - 1, z, 'vault_wall')
        c.put(x, VAULT_TOP, z, 'vault_frame')
    return treads


def in_bay(x, z):
    return BX0 <= x <= BX1 and BZ0 <= z <= BZ1


def walls(c, x0, x1, z0, z1, top, band, skip=()):
    """Perimeter walls y 0..top: plinth, stone bricks, `band` on the top row,
    diorite quoins on the corners (cells in skip are left alone)."""
    for x, z in P.perimeter(x0, x1, z0, z1):
        if (x, z) in skip:
            continue
        c.fill(x, 0, z, x, top, z, 'wall')
        c.fill(x, 0, z, x, BASE_ROWS - 1, z, 'base')
        if band == 'trim':
            c.put_block(x, top, z, TRIM)
        else:
            c.put(x, top, z, band)
    for x in (x0, x1):
        for z in (z0, z1):
            if (x, z) in skip:
                continue
            for y in range(BASE_ROWS, top):
                if ((y - BASE_ROWS) // QUOIN_ROWS) % 2 == 0:
                    c.put(x, y, z, 'accent_a')


def window(c, x, z, y, h, axis):
    c.fill(x, y, z, x, y + h - 1, z, 'glass', axis=axis)
    c.put(x, y + h, z, 'feature')


def hall(c, treads):
    """Hall and bay shells, floors, the stair opening and its rail, the arch
    into the bay, windows, door, beams."""
    # the bay first, then the hall: the shared wall (z 10) is the hall's back wall
    walls(c, BX0, BX1, BZ0, BZ1, BAY_TOP, 'trim')
    for x, z in P.perimeter(BX0, BX1, BZ0, BZ1):        # the bay walls' footing on the vault ceiling
        c.put(x, -1, z, 'base')
    walls(c, HX0, HX1, HZ0, HZ1, WALL_TOP, 'accent_a')
    for x, z in P.perimeter(HX0, HX1, HZ0, HZ1):        # the hall walls' footing on the vault ceiling
        c.put(x, -1, z, 'base')
    on_stair = {(x, z) for x, y, z in treads if y == -1}
    floor = [(x, z) for x in range(IX0, IX1 + 1) for z in range(IZ0, IZ1 + 1)]
    floor += [(x, z) for x in range(ARCH_X0, ARCH_X1 + 1) for z in range(BZ0, BZ1)]
    for x, z in floor:                                   # main floor on the vault ceiling
        if (x, z) not in on_stair:                       # the top tread is flush with the floor
            c.put(x, -1, z, 'floor')
    keep = set()
    for x, y, z in treads:                               # the stair's headroom cuts the floor
        for dy in range(1, HEADROOM + 1):
            keep.add((x, y + dy, z))
    for p in keep:
        c.remove(*p)
    open_z = sorted(z for x, y, z in keep if y == -1 and z <= IZ1)   # under the back wall (z 8) the wall covers it
    for z in open_z:                                     # rail round the opening
        c.put(STAIR_X + 1, 0, z, 'rail')
    if open_z[-1] + 1 <= IZ1:                            # else the hall's back wall closes the far end
        c.put(STAIR_X, 0, open_z[-1] + 1, 'rail')
    # the arch from the hall into the bay: diorite voussoirs, chiseled key
    c.clear(ARCH_X0, 0, BZ0, ARCH_X1, ARCH_H - 1, BZ0)
    P.arch(c, ARCH_X0, ARCH_X1, 0, ARCH_H, BZ0, teeth=None)
    # hall windows: front either side of the door, two in each side wall
    for x in FRONT_WIN_XS:
        window(c, x, HZ0, WIN_Y, WIN_H, 'x')
    for z in SIDE_WIN_ZS:
        for x in (HX0, HX1):
            window(c, x, z, WIN_Y, WIN_H, 'z')
    # bay lancets
    for x in (BX0, BX1):
        window(c, x, LANCET_Z, LANCET_Y, LANCET_H, 'z')
    # the door: diorite jambs and head round a chiseled key, a small gabled
    # deepslate hood one block out on two diorite corbels, torches either side
    for x in (MID - 1, MID + 1):
        c.fill(x, 0, HZ0, x, 1, HZ0, 'accent_a')
    c.put(MID - 1, 2, HZ0, 'accent_a')
    c.put(MID + 1, 2, HZ0, 'accent_a')
    c.put(MID, 2, HZ0, 'feature')
    for x in (MID - 1, MID + 1):                         # diorite corbels under the hood
        c.put(x, DOOR_HOOD_Y - 1, HZ0 - 1, 'accent_a_stairs', facing='+z', half='top')
    c.door(MID, 0, HZ0, facing='-z', hinge='left')
    c.put(MID - 1, DOOR_HOOD_Y, HZ0 - 1, 'roof_stairs', facing='+x')
    c.put(MID + 1, DOOR_HOOD_Y, HZ0 - 1, 'roof_stairs', facing='-x')
    c.put(MID, DOOR_HOOD_Y, HZ0 - 1, 'roof')
    c.put_block(MID, DOOR_HOOD_Y + 1, HZ0 - 1, 'deepslate_tile_slab', type='bottom')
    for x in (MID - 2, MID + 2):
        c.put(x, 2, HZ0 - 1, 'torch', wall='+z')
    # tie beams along z and hanging lanterns
    for x in BEAM_XS:
        c.fill(x, WALL_TOP, IZ0, x, WALL_TOP, IZ1, 'beam', axis='z')
        c.put(x, WALL_TOP - 1, BEAM_LANTERN_Z, 'lantern', hanging=True)
    buttresses(c)
    hall_roof(c)
    bay_roof(c)


def buttresses(c):
    """Stepped buttresses on the bay: two steps on each side wall, one on the
    back wall either side of the portal; stone bricks on a cobblestone foot,
    weathered with polished-blackstone-brick stairs."""
    def pier(x, z, h, toward):
        c.put(x, 0, z, 'base')
        for y in range(1, h - 1):
            c.put(x, y, z, 'wall')
        c.put_block(x, h - 1, z, TRIM_STAIRS, facing=toward)
    for sgn, x_wall, toward in ((-1, BX0, '+x'), (1, BX1, '-x')):
        for k, h in enumerate(BUTTRESS_SIDE_H):
            pier(x_wall + sgn * (k + 1), BUTTRESS_SIDE_Z, h, toward)
    for x in BUTTRESS_BACK_XS:
        pier(x, BZ1 + 1, BUTTRESS_BACK_H, '-z')


def hall_roof_y(z):
    """Walking surface row of the hall roof over row z (eaves to the ridge)."""
    return ROOF_Y + min(z - (HZ0 - OVERHANG), (HZ1 + OVERHANG) - z)


def bay_roof_y(x):
    return BAY_ROOF_Y + min(x - (BX0 - OVERHANG), (BX1 + OVERHANG) - x)


def hall_roof(c):
    """45-degree gable with its ridge along x (two full-block ridge rows, the
    depth being even); the side gables filled with a window in each; the
    front and back walls topped up under the first roof row. The bay's
    footprint behind the hall's back wall is left to the bay roof."""
    zr = (HZ0 + HZ1) / 2
    for z in range(HZ0 - OVERHANG, HZ1 + OVERHANG + 1):
        y = hall_roof_y(z)
        for x in range(HX0 - OVERHANG, HX1 + OVERHANG + 1):
            if in_bay(x, z) and z >= BZ0:
                continue
            if y == RIDGE_Y:
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing='+z' if z < zr else '-z')
    for x in (HX0, HX1):                                 # side gables
        for z in range(HZ0, HZ1 + 1):
            for y in range(WALL_TOP + 1, hall_roof_y(z)):
                c.put(x, y, z, 'wall')
        for z in GABLE_WIN_ZS:
            window(c, x, z, GABLE_WIN_Y, 2, 'z')
    for z in (HZ0, HZ1):                                 # wall plate under the first roof row
        for x in range(HX0, HX1 + 1):
            if not in_bay(x, z):
                for y in range(WALL_TOP + 1, hall_roof_y(z)):
                    c.put(x, y, z, 'wall')


def bay_roof(c):
    """45-degree gable over the bay with its ridge along z, the front gable
    rising out of the hall roof; a purple-glass round window in each gable."""
    for x in range(BX0 - OVERHANG, BX1 + OVERHANG + 1):
        y = bay_roof_y(x)
        for z in range(BZ0, BZ1 + OVERHANG + 1):
            if x == MID:
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing='+x' if x < MID else '-x')
    for z in (BZ0, BZ1):                                 # gables
        y_from = WALL_TOP + 1 if z == BZ0 else BAY_TOP + 1
        for x in range(BX0, BX1 + 1):
            for y in range(y_from, bay_roof_y(x)):
                c.put(x, y, z, 'wall')
        if z == BZ0:                                     # the band runs on across the front gable
            for x in range(BX0, BX1 + 1):
                c.put_block(x, BAY_TOP, z, TRIM)
        g = BAY_GABLE_WIN
        for x, y in ((MID, g - 1), (MID, g), (MID, g + 1), (MID - 1, g), (MID + 1, g)):
            c.put_block(x, y, z, 'purple_stained_glass_pane', axis='x')
    for x in (BX0, BX1):                                 # wall plate under the first roof row
        for z in range(BZ0, BZ1 + 1):
            for y in range(BAY_TOP + 1, bay_roof_y(x)):
                c.put(x, y, z, 'wall')


def portal(c):
    """The dais and its step, the obsidian frame (plane along x) with
    crying-obsidian corners and portal blocks inside, the pointed blackstone
    arch round it, soul lanterns and the chain lantern."""
    x0, x1, z0, z1 = DAIS
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put_block(x, DAIS_Y, z, TRIM)
        c.put_block(x, DAIS_Y, STEP_Z, TRIM_STAIRS, facing='+z')
    for x in range(FX0, FX1 + 1):
        for y in range(FY0, FY1 + 1):
            edge_x, edge_y = x in (FX0, FX1), y in (FY0, FY1)
            if edge_x and edge_y:
                c.put_block(x, y, PORTAL_Z, CORNERS)
            elif edge_x or edge_y:
                c.put_block(x, y, PORTAL_Z, 'obsidian')
            else:
                c.put_block(x, y, PORTAL_Z, 'nether_portal', axis='x')
    # pointed arch in the frame's plane: jambs beside the frame, a stepped
    # point over it (stairs on the outside, upside-down stairs inside), key on top
    sl, sr = SURROUND_X
    for x in (sl, sr):
        for y in range(DAIS_Y + 1, FY1 + 1):
            c.put_block(x, y, PORTAL_Z, TRIM)
    y = FY1 + 1
    c.put_block(sl, y, PORTAL_Z, TRIM_STAIRS, facing='+x')
    c.put_block(sr, y, PORTAL_Z, TRIM_STAIRS, facing='-x')
    for x in (FX0, FX1):
        c.put_block(x, y, PORTAL_Z, TRIM)
    c.put_block(FX0 + 1, y, PORTAL_Z, TRIM_STAIRS, facing='-x', half='top')
    c.put_block(FX1 - 1, y, PORTAL_Z, TRIM_STAIRS, facing='+x', half='top')
    y += 1
    c.put_block(FX0, y, PORTAL_Z, TRIM_STAIRS, facing='+x')
    c.put_block(FX1, y, PORTAL_Z, TRIM_STAIRS, facing='-x')
    c.put_block(FX0 + 1, y, PORTAL_Z, TRIM)
    c.put_block(FX1 - 1, y, PORTAL_Z, TRIM)
    y += 1
    assert y == SURROUND_KEY_Y
    c.put_block(FX0 + 1, y, PORTAL_Z, TRIM_STAIRS, facing='+x')
    c.put_block(FX1 - 1, y, PORTAL_Z, TRIM_STAIRS, facing='-x')
    c.put_block(MID, y, PORTAL_Z, 'gilded_blackstone')
    for x, z in DAIS_LANTERNS:
        c.put_block(x, DAIS_Y + 1, z, TRIM)
        c.put_block(x, DAIS_Y + 2, z, 'soul_lantern')
    x, z, y = CHAIN_LANTERN
    for yy in range(y + 1, bay_roof_y(x)):
        c.put_block(x, yy, z, 'chain', axis='y')
    c.put(x, y, z, 'lantern', hanging=True)


def fittings(c):
    """Main floor: a "going through" chest pair, brewing stand and armour
    stand on the right wall."""
    for x, z in KIT_CHESTS:
        c.put_block(x, 0, z, 'chest', facing='-x')
    c.put_block(*_at(BREWING, 0), 'brewing_stand')
    c.put_block(*_at(ARMOUR, 0), 'armor_stand', facing='-x')


def _at(xz, y):
    return xz[0], y, xz[1]


def storage(c):
    """The vault's chests, work row, barrels, display island and lanterns."""
    for a, b, facing, _ in CHESTS:
        for x, z in (a, b):
            for k in range(CHEST_STACK):
                c.put_block(x, VB + k, z, 'chest', facing=facing)
    c.put_block(*_at(DROP_OFF, VB), 'barrel', facing='+y')
    c.put_block(*_at(BLAST, VB), 'blast_furnace', facing='+x')
    c.put_block(*_at(SMITHING, VB), 'smithing_table')
    for x, z in BARRELS:
        for k in range(CHEST_STACK):
            c.put_block(x, VB + k, z, 'barrel', facing='+y')
    x0, x1, z0, z1 = ISLAND
    for z, names in DISPLAY_ROWS:
        for i, name in enumerate(names):
            c.put_block(x0 + i, VB, z, name, **({'axis': 'y'} if name == 'polished_basalt' else {}))
    for x in range(x0, x1 + 1):
        c.put_block(x, VB - 1, WART_Z, 'soul_sand')
        c.put_block(x, VB, WART_Z, 'nether_wart')
    for x, z in VAULT_LANTERNS:
        c.put(x, VAULT_TOP, z, 'lantern', hanging=True)


def regrass(c):
    """The cellar's top ring (y -1) runs round the plot edge, outside the
    building: it goes back under the path ring (the plot edge is all path)."""
    for x, z in P.perimeter(VX0, VX1, VZ0, VZ1):
        inside = (HX0 <= x <= HX1 and HZ0 <= z <= HZ1) or in_bay(x, z)
        if not inside:
            c.put(x, -1, z, ground_role(x, z))


def build(context=True):
    """The hall and vault. context: the ground strip outside the plot (view
    only; the export builds without it). Returns (World, info)."""
    st, R = roles()
    w = World()
    c = Canvas(w, roles=R)
    ground(c, context)
    treads = vault(c)
    regrass(c)
    hall(c, treads)
    portal(c)
    fittings(c)
    storage(c)
    st.weather(w)
    route, seen = walk_check(w)
    info = dict(treads=treads, route=route, seen=seen, count=len(w.blocks))
    return w, info


# ---------------------------------------------------------------- checks
PASSABLE = ('_door', 'nether_wart')
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
APPROACH = (MID, DAIS_Y + 1, PORTAL_Z - 1)   # COUNT: the cell on the dais in front of the portal (x, level, z)


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def walk_check(w):
    """Walk as a player without jumping from the apron outside the door:
    2 clear rows at every step, a step up of one only onto a stair block, a
    step down of at most one, never into the portal. Returns (route to the
    vault floor at the stair foot [(x, level, z)], every position reached)."""
    start = (MID, 0, HZ0 - 1)

    def ok(x, L, z):
        under = w.get(x, L - 1, z)
        solid = under is not None and not under.name.endswith(PASSABLE) and under.name != 'nether_portal'
        here = [w.get(x, L + d, z) for d in (0, 1)]
        if any(b is not None and b.name == 'nether_portal' for b in here):
            return False
        return solid and _free(w, x, L, z) and _free(w, x, L + 1, z)

    assert ok(*start), f'cannot stand outside the door {start}'
    prev = {start: None}
    q = deque([start])
    while q:
        p = q.popleft()
        x, L, z = p
        for dx, dz in N4:
            nx, nz = x + dx, z + dz
            for nL in (L, L - 1, L + 1):
                if nL == L + 1:
                    b = w.get(nx, L, nz)
                    if b is None or not b.name.endswith('_stairs') or not _free(w, x, L + 2, z):
                        continue
                if nL == L - 1 and not _free(w, nx, L + 1, nz):
                    continue
                n = (nx, nL, nz)
                if n in prev or not ok(*n):
                    continue
                prev[n] = p
                q.append(n)
                break
    goal = (STAIR_X, VB, STAIR_BOTTOM_Z + 1)
    assert goal in prev, 'the vault floor at the stair foot cannot be reached from the door'
    route = []
    p = goal
    while p is not None:
        route.append(p)
        p = prev[p]
    return route[::-1], set(prev)
