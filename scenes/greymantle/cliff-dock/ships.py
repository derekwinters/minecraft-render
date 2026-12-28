"""Ship options for the cliff dock: eight original ship designs moored at the
crane berth (the open water in front of the west walkway, under the boathouse
hoist at HOIST_X). Constants + builders; the renders are in ship_options.py.

Ship-local coordinates (see ship_kit.py): u along the length from the stern
(u = 0) to the bow, v across the beam (0 = centreline), h up from the water
(h = 0 is the first row above the water surface, world y = WATER_SURFACE).
Every ship lies along the walkway with its bow pointing west (-x) and its
dock side (+v, toward +z) one block of water off the walkway edge.

The user gave no ship dimensions: every number here is a design proposal.
Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dock as D                                     # noqa: E402
from blockrender import World                        # noqa: E402
from ship_kit import (ShipFrame, Hull, mast, square_sail, gaff_sail, jib,  # noqa: E402
                      pennant, castle, shields, lateen, pattern_sail)

WS = D.WATER_SURFACE    # COUNT: water surface y (from dock.py)

# ---------------------------------------------------------------- the berth (scene only)
BERTH_GAP = 1           # ESTIMATE: water rows between the walkway edge (z -WALK_W) and the hull
DOCK_SIDE_Z = -D.WALK_W - BERTH_GAP - 1   # COUNT: z of the hull side nearest the dock = -5
SHIP_WATER_DEPTH = 6    # ESTIMATE: water deepened to 6 blocks (from 3) in the ship scenes only,
                        # so the deepest keel (Option D, draught 4) floats clear of the bed
SHIP_SEABED = WS - SHIP_WATER_DEPTH - 1   # COUNT: gravel bed y in the ship scenes = 56
WEST_X = -14            # ESTIMATE: cliff and water extended west to this x in the ship scenes,
                        # so the longest bowsprit has water under it
BERTH_X1 = D.SLIPS_X0 - 2   # COUNT: east end of the berth = 22, one block clear of the first finger pier
GANGWAY_X = D.HOIST_X   # COUNT: the gangway lands in the rail gap under the hoist hook (x 7)

# ---------------------------------------------------------------- Option A: cutter
A_NAME = 'Option A: Greywater cutter'
A_LEN = 13              # ESTIMATE: hull length, stern to stem
A_HB = 2                # ESTIMATE: half-beam (beam 5)
A_DRAUGHT = 2           # ESTIMATE: rows under the water
A_DECK = 0              # ESTIMATE: deck row h (walking level y 64, level with the walkway)
A_GUNWALE = 1           # ESTIMATE: one bulwark row
A_BOW_LEN, A_STERN_LEN, A_STERN_HB = 5, 3, 1   # ESTIMATE: taper lengths, transom half-width
A_MAST_U = 8            # ESTIMATE: mast position from the stern
A_MAST_H = 12           # ESTIMATE: mast top above the deck walking level
A_BOOM_H = 3            # ESTIMATE: first sail row above the deck walking level (boom one below)
A_SAIL_LEN = 6          # ESTIMATE: mainsail length aft of the mast
A_LUFF = 9              # ESTIMATE: mainsail head at the mast, above the deck walking level
A_SPRIT = 3             # ESTIMATE: bowsprit length beyond the stem
A_JIB_HEAD = 8          # ESTIMATE: jib head on the mast, above the deck walking level
A_X_STERN = 13          # ESTIMATE: stern x at the berth (hold amidships under the hoist)

# ---------------------------------------------------------------- Option B: cog
B_NAME = 'Option B: Harbour cog'
B_LEN = 17              # ESTIMATE
B_HB = 4                # ESTIMATE: beam 9
B_DRAUGHT = 3           # ESTIMATE
B_DECK = 2              # ESTIMATE: deck row h (walking level y 66)
B_GUNWALE = 3           # ESTIMATE
B_BOW_LEN, B_STERN_LEN, B_STERN_HB = 5, 2, 3   # ESTIMATE: bluff bow, broad flat stern
B_CASTLE_U = (0, 4)     # ESTIMATE: stern castle length
B_FORE_U = (13, 16)     # ESTIMATE: forecastle length
B_CASTLE_ROWS = 3       # ESTIMATE: 2 rows of headroom under the castle deck, then its floor
B_MAST_U = 9            # ESTIMATE
B_MAST_H = 16           # ESTIMATE: mast top above the main deck walking level
B_SAIL = (6, 13)        # ESTIMATE: sail rows above the main deck walking level (bottom, top)
B_SAIL_HW = 4           # ESTIMATE: sail half-width (9 wide)
B_HATCH_U = (6, 8)      # ESTIMATE: cargo hatch under the hoist
B_X_STERN = 14          # ESTIMATE: puts the hatch's middle row (u 7) under the hoist (x 7)

# ---------------------------------------------------------------- Option C: longship
C_NAME = 'Option C: Oared longship'
C_LEN = 23              # ESTIMATE
C_HB = 2                # ESTIMATE: beam 5
C_DRAUGHT = 2           # ESTIMATE
C_DECK = 0              # ESTIMATE: walking level y 64
C_GUNWALE = 1           # ESTIMATE
C_END_LEN = 7           # ESTIMATE: taper length at both ends (double-ended)
C_POST_H = 5            # ESTIMATE: stem and stern posts curl up to this row above the deck
C_SHEER_LEN = 4         # ESTIMATE: the gunwale rises one row over this many rows at each end
C_MAST_U = 11           # ESTIMATE
C_MAST_H = 12           # ESTIMATE
C_SAIL = (4, 10)        # ESTIMATE: sail rows above the deck walking level
C_SAIL_HW = 3           # ESTIMATE: 7 wide, wider than the hull
C_SHIELD_U = (7, 9, 11, 13, 15)   # ESTIMATE: shields on both sides
C_OAR_U = 3             # ESTIMATE: steering oar row, near the stern on the side away from the dock
C_X_STERN = 17          # ESTIMATE: mast at x 6 and the sail at x 5, beside the hoist arm (x 7), not under it

# ---------------------------------------------------------------- Option D: carrack
D_NAME = 'Option D: Three-masted carrack'
D_LEN = 27              # ESTIMATE
D_HB = 4                # ESTIMATE: beam 9
D_DRAUGHT = 4           # ESTIMATE
D_DECK = 2              # ESTIMATE: main deck walking level y 66
D_GUNWALE = 3           # ESTIMATE
D_BOW_LEN, D_STERN_LEN, D_STERN_HB = 8, 3, 3   # ESTIMATE
D_CASTLE_U = (0, 7)     # ESTIMATE: stern castle (quarterdeck)
D_POOP_U = (0, 3)       # ESTIMATE: second tier on top of it (poop deck)
D_FORE_U = (21, 26)     # ESTIMATE: forecastle
D_CASTLE_ROWS = 3       # ESTIMATE: each tier: 2 rows of headroom and a floor
D_SPRIT = 5             # ESTIMATE: bowsprit length beyond the stem
D_MASTS = {             # ESTIMATE: u, top above the main deck walking level
    'fore': (22, 18), 'main': (14, 23), 'mizzen': (5, 16)}
D_MAIN_COURSE = (5, 11)   # ESTIMATE: main course rows above the main deck walking level
D_MAIN_TOP = (14, 19)     # ESTIMATE: main topsail rows
D_FORE_COURSE = (6, 10)   # ESTIMATE
D_FORE_TOP = (13, 16)     # ESTIMATE
D_GUNPORT_U = (9, 12, 17, 20)   # ESTIMATE: dark gun ports along the wale row
D_X_STERN = BERTH_X1    # COUNT: stern at the east end of the berth (x 22), bow at x -4

# ---------------------------------------------------------------- Option E: war galley
# The brief: between C and D in size (not B: too tall and short), with a few levels like
# B and D: long and low like C, castles fore and aft like D, no taller than about D's foremast.
E_NAME = 'Option E: Castled war galley'
E_LEN = 25              # ESTIMATE: between C (23) and D (27)
E_HB = 3                # ESTIMATE: beam 7, between C (5) and D (9)
E_DRAUGHT = 2           # ESTIMATE
E_DECK = 0              # ESTIMATE: main deck walking level y 64, level with the walkway (low, like C)
E_GUNWALE = 1           # ESTIMATE
E_BOW_LEN, E_STERN_LEN, E_STERN_HB = 7, 4, 1   # ESTIMATE: fine bow, narrow stern
E_CASTLE_U = (0, 5)     # ESTIMATE: stern castle tier 1 (cabin, walking level y 67)
E_POOP_U = (0, 2)       # ESTIMATE: tier 2 (quarterdeck, walking level y 70)
E_FORE_U = (20, 24)     # ESTIMATE: forecastle (walking level y 67)
E_CASTLE_ROWS = 3       # ESTIMATE: each tier: 2 rows of headroom and a floor
E_STEM_H = 6            # ESTIMATE: stem post top above the deck walking level
E_MAST_U = 12           # ESTIMATE
E_MAST_H = 15           # ESTIMATE: mast top above the main deck walking level
E_SAIL = (5, 12)        # ESTIMATE: sail rows above the main deck walking level
E_SAIL_HW = 4           # ESTIMATE: 9 wide, wider than the hull
E_SHIELD_U = (7, 9, 11, 15, 17, 19)   # ESTIMATE: shields both sides (none at the gangway)
E_PORT_U = (8, 10, 12, 16, 18)    # ESTIMATE: oar ports along the deck row (none at the gangway)
E_X_STERN = 21          # ESTIMATE: mast at x 9, sail at x 8, beside the hoist arm (x 7)
# Materials: the brief asks for materials that differ from the dock, so the ship does not blend
# into it. The dock and boathouse use spruce planks, logs, fences and
# stairs, so E and F use no spruce at all. E: near-black hull, red painted strake, pale deck.
E_HULL = 'dark_oak_planks'        # ESTIMATE (material)
E_WALE = 'red_terracotta'         # ESTIMATE (material): painted strake along the gunwale
E_DECK_WOOD = 'pale_oak_planks'   # ESTIMATE (material): light deck, well off the spruce walkway
E_CASTLE_MATS = dict(wall='dark_oak_planks', floor='pale_oak_planks', rail='pale_oak_fence',
                     post='dark_oak_log')   # ESTIMATE (material)
E_SPAR = 'dark_oak_log'           # ESTIMATE (material): mast and yard
E_SAIL_COLORS = ('red_wool', 'white_wool')   # ESTIMATE (material)

# ---------------------------------------------------------------- Option F: caravel trader
F_NAME = 'Option F: Two-masted caravel'
F_LEN = 26              # ESTIMATE
F_HB = 3                # ESTIMATE: beam 7
F_DRAUGHT = 3           # ESTIMATE
F_DECK = 1              # ESTIMATE: main deck walking level y 65
F_GUNWALE = 2           # ESTIMATE
F_BOW_LEN, F_STERN_LEN, F_STERN_HB = 8, 3, 2   # ESTIMATE
F_CASTLE_U = (0, 6)     # ESTIMATE: aftcastle tier 1 (cabin, walking level y 68)
F_POOP_U = (0, 3)       # ESTIMATE: tier 2 (poop deck, walking level y 71)
F_FORE_U = (22, 25)     # ESTIMATE: forecastle (walking level y 68)
F_CASTLE_ROWS = 3       # ESTIMATE
F_PORT_U = (9, 12, 16, 19)   # ESTIMATE: hold ports along the row above the water
F_MAIN_U = 13           # ESTIMATE: main mast (lateen)
F_MAIN_H = 17           # ESTIMATE: main mast top above the main deck walking level
F_LATEEN = (4, 6, 4)    # ESTIMATE: rows forward / aft of the mast, foot above the deck walking level
                        # (the yard rises one row per row: peak 14 above the deck at the aft end)
F_FORE_MU = 20          # ESTIMATE: foremast (square sail)
F_FORE_H = 14           # ESTIMATE
F_FORE_SAIL = (6, 12)   # ESTIMATE: fore sail rows above the main deck walking level
F_FORE_HW = 3           # ESTIMATE: 7 wide
F_SPRIT = 2             # ESTIMATE: bowsprit beyond the stem
F_X_STERN = BERTH_X1 - 1   # COUNT: stern at x 21 (rudder at 22, the berth end), bow at x -4
# Materials (no spruce, see E): F is warm and bright: red mangrove hull, pale strake with
# dark hold ports, yellow oak deck, pale castles framed in mangrove logs.
F_HULL = 'mangrove_planks'        # ESTIMATE (material)
F_WALE = 'pale_oak_planks'        # ESTIMATE (material): pale strake just above the water
F_DECK_WOOD = 'oak_planks'        # ESTIMATE (material)
F_CASTLE_MATS = dict(wall='pale_oak_planks', floor='oak_planks', rail='oak_fence',
                     post='mangrove_log')   # ESTIMATE (material)
F_SPAR = 'stripped_oak_log'       # ESTIMATE (material): masts, yards and bowsprit

# ---------------------------------------------------------------- Option G: F's body, E's sail
# The chosen combination is F's body with E's sail. Two readings: G1 = F's body with E's single mast
# and 9-wide striped square sail; G2 = F's body and two masts, both with E-style square sails.
# The body (hull, decks, castles, materials, bowsprit) is F's unchanged (caravel_body()).
G1_NAME = 'Option G1: Caravel, single square sail (pirate flag)'
G1_MAST_U = 12          # ESTIMATE: just aft of mid-deck (main deck u 7..21); mast at x 9 and the
                        # sail at x 8, beside the hoist arm (x 7) as on E, not under it
G1_SAIL_PATTERN = [      # USER (the chosen design): an original
    ".........",         # skull and crossbones, top row first, 9 wide x 15 tall ('#' white, '.' black);
    "..#####..",         # symmetric, so both faces of the sail read the same
    ".#######.",
    ".#..#..#.",
    ".#..#..#.",
    ".###.###.",
    "..#####..",
    "..#.#.#..",
    ".........",
    "##.....##",
    ".##...##.",
    "...###...",
    ".##...##.",
    "##.....##",
    ".........",
]
G1_SAIL_INKS = {'#': 'white_wool', '.': 'black_wool'}   # USER (the pirate flag)
G1_SAIL_HW = len(G1_SAIL_PATTERN[0]) // 2   # COUNT: 9 wide, as E's sail (z -4..-12, clear of the hoist arm at x 7)
G1_SAIL_BOTTOM = 2      # ESTIMATE: first sail row above the deck walking level (2 rows of headroom)
G1_MAST_H = G1_SAIL_BOTTOM + len(G1_SAIL_PATTERN) + 2   # COUNT: yard above the sail, banner on top = 19
G1_PENNANT = 'black_banner'   # USER (with the pirate flag): black banner at the masthead
G1_HULL = 'dark_oak_planks'      # USER (chosen from the hull-wood studies): hull planks and
                                 # rudder in dark oak instead of F's mangrove (no mangrove on hand yet)
G1_POST = 'dark_oak_log'         # USER (same choice): castle corner posts in dark oak logs

# ---------------------------------------------------------------- G1 decoration (rooms and deck)
# Decoration only: every block goes into a cell that is air in the undecorated G1, and no hull,
# wall, floor, roof, door or window changes (the ship may already be built). Cells are ship-local
# (u from the stern, h above the water, v across the beam, -v the water side, +v the dock side).
G1_DECOR = True         # ESTIMATE: G1 is drawn and exported decorated (False: the bare ship)
G1_LOWER_H = F_DECK + 1                  # COUNT: lower room (aftcastle tier 1) floor walking row h 2, y 65
G1_UPPER_H = F_GUNWALE + F_CASTLE_ROWS   # COUNT: upper room (poop cabin) and quarterdeck walking row h 5, y 68
G1_DECK_H = F_DECK + 1                   # COUNT: main deck walking row h 2, y 65
G1_LOWER_ROOM = ((2, 5), (-2, 2))   # COUNT (model) / USER: main part u 2..5 x v -2..2 = 4 deep x 5 wide
G1_LOWER_ALCOVE = ((1, 1), (-1, 1))  # COUNT (model) / USER: alcove at the stern end, u 1 x v -1..1 = 1 deep x 3 wide
G1_UPPER_ROOM = ((1, 2), (-1, 1))   # COUNT (model) / USER: u 1..2 x v -1..1 = 2 deep x 3 wide; in the model
                                    # the forward row (u 2) also has v -2 and +2 (5 wide), see G1_UPPER_SIDE
G1_UPPER_SIDE = ((2, -2), (2, 2))   # COUNT (model): the two extra cells of the upper room's forward row
# Each entry: (u, h, v, block, props). Bed entries give the foot cell; the head is one cell toward
# its facing. The door cells (lower room u 6, upper room u 3, forecastle u 22, all v 0) and the cell
# inside each door stay clear, and so does a path down the centreline (v 0) of each room.
G1_LOWER_DECOR = [      # ESTIMATE: the captain's cabin
    (1, 2, 0, 'red_bed', dict(facing='+v')),             # bunk across the stern alcove, under the windows
    (1, 2, -1, 'chest', dict(facing='+u')),              # treasure chest beside the bunk
    (2, 2, -2, 'bookshelf', {}),                         # charts and logbooks
    (2, 3, -2, 'lantern', {}),                           # lantern standing on the bookshelf
    (2, 2, 2, 'bookshelf', {}),
    (3, 2, -1, 'dark_oak_slab', dict(half='top')),       # chart table, 2 long
    (4, 2, -1, 'dark_oak_slab', dict(half='top')),
    (3, 3, -1, 'candle', dict(count=2)),                 # candles on the table
    (4, 3, -1, 'lantern', dict(hanging=True)),           # lantern hanging over the table (off the path)
    (3, 2, -2, 'oak_stairs', dict(facing='-v')),         # two chairs at the table, backs to the hull
    (4, 2, -2, 'oak_stairs', dict(facing='-v')),
    (5, 2, -2, 'lectern', dict(facing='+v')),            # the captain's log
    (3, 2, 2, 'barrel', {}),                             # sea chests and barrels along the dock side
    (4, 2, 2, 'chest', dict(facing='-v')),
    (5, 2, 2, 'barrel', {}),
    (2, 2, 0, 'blue_carpet', {}),                         # carpet runner from the door to the bunk
    (3, 2, 0, 'blue_carpet', {}),
    (4, 2, 0, 'blue_carpet', {}),
    (5, 2, 0, 'blue_carpet', {}),
]
G1_UPPER_DECOR = [      # ESTIMATE: the navigation room
    (1, 5, 0, 'cartography_table', {}),                  # map table under the stern windows
    (1, 6, 0, 'candle', dict(count=1)),
    (1, 5, -1, 'chest', dict(facing='+u')),              # charts
    (1, 5, 1, 'barrel', {}),                             # rope and spare canvas
    (2, 5, -1, 'lectern', dict(facing='+v')),            # the rutter (sailing directions)
    (2, 5, 1, 'blue_carpet', {}),
    (2, 5, 0, 'blue_carpet', {}),
    (2, 5, 2, 'barrel', {}),                             # side cells (model only, see G1_UPPER_SIDE)
    (2, 6, 2, 'lantern', {}),
    (2, 5, -2, 'barrel', {}),
]
G1_DECK_DECOR = [       # ESTIMATE: a few things on the decks
    (5, 5, 0, 'oak_fence', {}),                          # helm on the quarterdeck: post and an open
    (5, 6, 0, 'dark_oak_trapdoor', dict(open=True, facing='+u')),   # trapdoor as the wheel
    (8, 2, -2, 'barrel', {}),                            # cargo by the cabin door, water side
    (8, 3, -2, 'barrel', {}),
    (9, 2, -2, 'chest', dict(facing='+v')),
    (8, 2, 2, 'barrel', {}),                             # dock side
    (9, 2, 2, 'barrel', {}),
    (11, 2, -2, 'chest', dict(facing='+v')),
    (16, 2, -2, 'anvil', dict(axis='v')),                # deck guns (stand-ins: anvils pointing outboard)
    (16, 2, 2, 'anvil', dict(axis='v')),
    (19, 2, -2, 'barrel', {}),                           # powder and shot at the forecastle
    (19, 2, 2, 'chest', dict(facing='-v')),
    (10, 3, -3, 'lantern', {}),                          # lanterns on the bulwark top
    (10, 3, 3, 'lantern', {}),
    (18, 3, -3, 'lantern', {}),
    (18, 3, 3, 'lantern', {}),
    (24, 2, 0, 'barrel', {}),                            # forecastle store (inside the door at u 22)
    (24, 3, 0, 'barrel', {}),
    (24, 5, 0, 'bell', dict(axis='v')),                  # ship's bell on the forecastle roof
]
G1_KEEP_CLEAR = [       # COUNT: door cells and their swing / landing cells, the gangway, the deck centreline
    (6, 2, 0), (6, 3, 0), (5, 2, 0), (5, 3, 0), (7, 2, 0), (7, 3, 0),   # lower room door
    (3, 5, 0), (3, 6, 0), (2, 6, 0), (4, 5, 0), (4, 6, 0),               # upper room door
    (22, 2, 0), (22, 3, 0), (23, 2, 0), (23, 3, 0), (21, 2, 0), (21, 3, 0),   # forecastle door
    (14, 2, 3), (14, 3, 3), (14, 2, 2), (14, 3, 2), (14, 2, 1), (14, 3, 1),   # gangway
] + [(u, h, v) for u in range(7, 22) for h in (2, 3) for v in (-1, 0, 1) if (u, v) != (G1_MAST_U, 0)]
G2_NAME = 'Option G2: Caravel, two square sails'
G2_MAIN_SAIL = (4, 14)  # ESTIMATE: main square sail rows above the deck walking level, in the lateen's place
G2_MAIN_HW = 3          # ESTIMATE: 7 wide, inside the hull's beam: the main mast is at x 8, so a 9-wide
                        # sail would reach z -4 and hit the hoist arm

OPTIONS = ('a', 'b', 'c', 'd', 'e', 'f', 'g1', 'g2')


def _gangway(f, hull, u, walk_h, wood='spruce'):
    """Opening in the dock-side bulwark at u and a step from the walkway onto
    the deck. walk_h: the deck walking row (h). wood: slab / stairs wood."""
    v = hull.side_v(u)
    for h in range(hull.deck + 1, hull.gunwale + 1):
        f.remove(u, h, v)
        f.remove(u, h, v + 1)        # nothing hung outside the opening
    if walk_h == 1:              # level with the walkway: a plank across the gap
        f.put(u, 0, v + 1, f'{wood}_slab', half='top')
    else:                        # one step up from the walkway, then onto the deck
        f.put(u, 1, v + 1, f'{wood}_stairs', facing='-v', half='bottom')


def build_a(f):
    hull = Hull(f, A_LEN, A_HB, A_DRAUGHT, A_DECK, A_GUNWALE, A_BOW_LEN, A_STERN_LEN, A_STERN_HB,
                bow_pow=0.7, stern_pow=0.8, bilge=[1, 2])
    hull.build('spruce_planks', 'oak_planks', wale='dark_oak_planks', wale_h=A_GUNWALE)
    wk = A_DECK + 1
    bow = A_LEN - 1
    mast(f, A_MAST_U, wk, wk + A_MAST_H - 1)
    gaff_sail(f, A_MAST_U, wk + A_BOOM_H, A_SAIL_LEN, wk + A_LUFF - 1, 2)
    for u in range(bow + 1, bow + A_SPRIT + 1):
        f.put(u, A_GUNWALE, 0, 'spruce_log', axis='u')
    jib(f, A_MAST_U, bow + A_SPRIT, wk + 1, wk + A_JIB_HEAD - 1)
    f.put(-1, 0, 0, 'dark_oak_planks')                 # rudder
    f.put(-1, -1, 0, 'dark_oak_planks')
    f.put(0, A_GUNWALE + 1, 0, 'spruce_fence')         # tiller post and stern lantern
    f.put(0, A_GUNWALE + 2, 0, 'lantern')
    f.put(5, wk, -1, 'barrel')
    f.put(4, wk, -1, 'barrel')
    gu = A_X_STERN - GANGWAY_X
    _gangway(f, hull, gu, wk)
    top = wk + A_MAST_H - 1
    pennant(f, A_MAST_U, top, side='-v')
    return dict(hull=hull, length=A_LEN, beam=2 * A_HB + 1, draught=A_DRAUGHT, masts=1,
                mast_h=A_MAST_H, overall=A_LEN + A_SPRIT,
                pts=dict(mast=f.pt(A_MAST_U, top, 0), sail=f.pt(A_MAST_U - 3, wk + 6, 0),
                         jib=f.pt(bow, wk + 3, 0), sprit=f.pt(bow + A_SPRIT, A_GUNWALE, 0),
                         hull=f.pt(6, 0, -A_HB), gangway=f.pt(gu, 0, A_HB + 1),
                         stern=f.pt(0, A_GUNWALE + 2, 0), deck=f.pt(4, wk, -1)))


def build_b(f):
    hull = Hull(f, B_LEN, B_HB, B_DRAUGHT, B_DECK, B_GUNWALE, B_BOW_LEN, B_STERN_LEN, B_STERN_HB,
                bow_pow=0.5, stern_pow=1, rake_stern=0, bilge=[1, 2, 3])
    hull.build('dark_oak_planks', 'spruce_planks', wale='spruce_planks', wale_h=1)
    wk = B_DECK + 1
    cw = castle(f, hull, *B_CASTLE_U, B_GUNWALE, B_CASTLE_ROWS,
                windows=[(0, B_GUNWALE + 1, -1), (0, B_GUNWALE + 1, 1)])
    castle(f, hull, *B_FORE_U, B_GUNWALE, B_CASTLE_ROWS)
    cu = B_CASTLE_U[1]                                  # castle front: a door to the main deck
    f.remove(cu, wk, 0)
    f.remove(cu, wk + 1, 0)
    f.w.door(*f.xyz(cu, wk, 0), 'spruce_door', facing=f.dir('-u'))
    mast(f, B_MAST_U, wk, wk + B_MAST_H - 1)
    square_sail(f, B_MAST_U, wk + B_SAIL[0], wk + B_SAIL[1], B_SAIL_HW,
                colors=('red_wool', 'white_wool'), stripe=3)
    for u in range(B_HATCH_U[0], B_HATCH_U[1] + 1):     # hatch boards and barrels
        for v in (-1, 0, 1):
            f.put(u, B_DECK, v, 'spruce_trapdoor', half='top')
    for u, v in ((B_HATCH_U[0], -3), (B_HATCH_U[0] + 1, -3), (B_HATCH_U[1] + 2, -2), (B_HATCH_U[1] + 2, -3)):
        f.put(u, wk, v, 'barrel')
    f.put(B_HATCH_U[1] + 2, wk + 1, -3, 'barrel')
    for h in range(-B_DRAUGHT + 1, B_GUNWALE + 1):      # stern rudder
        f.put(-1, h, 0, 'dark_oak_planks')
    f.put(0, cw, 0, 'lantern')
    top = wk + B_MAST_H - 1
    pennant(f, B_MAST_U, top, side='-v')
    gu = B_X_STERN - GANGWAY_X
    _gangway(f, hull, gu, wk)
    return dict(hull=hull, length=B_LEN, beam=2 * B_HB + 1, draught=B_DRAUGHT, masts=1,
                mast_h=B_MAST_H, overall=B_LEN + 1,
                pts=dict(mast=f.pt(B_MAST_U, top, 0), sail=f.pt(B_MAST_U + 1, wk + 9, -B_SAIL_HW),
                         castle=f.pt(2, cw, -B_HB), fore=f.pt(14, cw - 1, -2),
                         hatch=f.pt(B_HATCH_U[0], B_DECK + 1, 0), hull=f.pt(9, 0, -B_HB),
                         gangway=f.pt(gu, 0, B_HB + 1), stern=f.pt(0, cw, 0)))


def build_c(f):
    hull = Hull(f, C_LEN, C_HB, C_DRAUGHT, C_DECK, C_GUNWALE, C_END_LEN, C_END_LEN, 0,
                bow_pow=0.7, stern_pow=0.7, bilge=[1, 2])
    hull.build('spruce_planks', 'spruce_planks', wale='dark_oak_planks', wale_h=C_GUNWALE)
    wk = C_DECK + 1
    bow = C_LEN - 1
    # stem and stern posts curling up and in
    for end, s in ((bow, 1), (0, -1)):
        for du, h in ((0, wk), (s, wk + 1), (s, wk + 2), (s, wk + 3)):
            f.put(end + du, h, 0, 'dark_oak_planks')
        f.put(end, C_POST_H, 0, 'dark_oak_stairs', facing='+u' if s > 0 else '-u', half='top')
    top_row = hull.top()                               # sheer: the gunwale rises at both ends
    for u, w in top_row.items():
        if u < C_SHEER_LEN or u > bow - C_SHEER_LEN:
            for v in {-w, w}:
                f.put(u, C_GUNWALE + 1, v, 'dark_oak_planks')
    shields(f, hull, C_GUNWALE, C_SHIELD_U)
    for u in C_SHIELD_U:                               # rowers' sea chests
        f.put(u, wk, -1, 'chest', facing='+v')
        f.put(u, wk, 1, 'chest', facing='-v')
    mast(f, C_MAST_U, wk, wk + C_MAST_H - 1)
    square_sail(f, C_MAST_U, wk + C_SAIL[0], wk + C_SAIL[1], C_SAIL_HW,
                colors=('blue_wool', 'white_wool'), yard_over=0)
    ov = -hull.row(0)[C_OAR_U] - 1                    # steering oar against the far side
    for h in range(-1, C_GUNWALE + 1):
        f.put(C_OAR_U, h, ov, 'spruce_log')
    top = wk + C_MAST_H - 1
    pennant(f, C_MAST_U, top, block='blue_banner', side='-v')
    gu = C_X_STERN - GANGWAY_X
    _gangway(f, hull, gu, wk)
    return dict(hull=hull, length=C_LEN, beam=2 * C_HB + 1, draught=C_DRAUGHT, masts=1,
                mast_h=C_MAST_H, overall=C_LEN + 2,
                pts=dict(mast=f.pt(C_MAST_U, top, 0), sail=f.pt(C_MAST_U + 1, wk + 7, -C_SAIL_HW),
                         stem=f.pt(bow + 1, wk + 3, 0), shields=f.pt(C_SHIELD_U[1], C_GUNWALE, -C_HB - 1),
                         oar=f.pt(C_OAR_U, 0, ov), chests=f.pt(C_SHIELD_U[-1], wk, -1),
                         gangway=f.pt(gu, 0, C_HB + 1), hull=f.pt(17, 0, -C_HB)))


def build_d(f):
    hull = Hull(f, D_LEN, D_HB, D_DRAUGHT, D_DECK, D_GUNWALE, D_BOW_LEN, D_STERN_LEN, D_STERN_HB,
                bow_pow=0.6, stern_pow=1, rake_stern=0, bilge=[0, 1, 2, 3])
    hull.build('dark_oak_planks', 'spruce_planks', wale='spruce_planks', wale_h=1)
    wk = D_DECK + 1
    g = D_GUNWALE
    for u in D_GUNPORT_U:
        for s in (1, -1):
            f.put(u, 1, hull.side_v(u, s, h=1), 'polished_blackstone')
    q = castle(f, hull, *D_CASTLE_U, g, D_CASTLE_ROWS,
               windows=[(0, g + 1, -1), (0, g + 1, 1)])
    p = castle(f, hull, *D_POOP_U, q, D_CASTLE_ROWS,
               windows=[(0, q + 1, -1), (0, q + 1, 1), (1, q + 1, -D_STERN_HB - 1), (1, q + 1, D_STERN_HB + 1),
                        (2, q + 1, -D_HB), (2, q + 1, D_HB)])
    fc = castle(f, hull, *D_FORE_U, g, D_CASTLE_ROWS)
    for cu, h in ((D_CASTLE_U[1], wk), (D_POOP_U[1], q)):   # doors in the castle fronts
        f.remove(cu, h, 0)
        f.remove(cu, h + 1, 0)
        f.w.door(*f.xyz(cu, h, 0), 'spruce_door', facing=f.dir('-u'))
    f.remove(D_FORE_U[0], wk, 0)
    f.remove(D_FORE_U[0], wk + 1, 0)
    f.w.door(*f.xyz(D_FORE_U[0], wk, 0), 'spruce_door', facing=f.dir('+u'))
    bow = D_LEN - 1
    for u in range(bow, bow + D_SPRIT + 1):
        f.put(u, fc - 1, 0, 'spruce_log', axis='u')
    tops = {}
    for k, (u, ht) in D_MASTS.items():
        mast(f, u, wk, wk + ht - 1)
        tops[k] = wk + ht - 1
    mu, fu, zu = D_MASTS['main'][0], D_MASTS['fore'][0], D_MASTS['mizzen'][0]
    square_sail(f, mu, wk + D_MAIN_COURSE[0], wk + D_MAIN_COURSE[1], D_HB,
                colors=('white_wool',) * 4 + ('red_wool',) + ('white_wool',) * 4)
    square_sail(f, mu, wk + D_MAIN_TOP[0], wk + D_MAIN_TOP[1], D_HB - 1)
    square_sail(f, fu, wk + D_FORE_COURSE[0], wk + D_FORE_COURSE[1], D_HB - 1)
    square_sail(f, fu, wk + D_FORE_TOP[0], wk + D_FORE_TOP[1], D_HB - 2)
    gaff_sail(f, zu, p + 1, 4, tops['mizzen'] - 3, 2)
    for v in (-D_STERN_HB, D_STERN_HB):                 # stern lanterns
        f.put(0, p + 1, v, 'lantern')
    for k in ('fore', 'main', 'mizzen'):
        pennant(f, D_MASTS[k][0], tops[k], side='-v')
    gu = D_X_STERN - GANGWAY_X
    _gangway(f, hull, gu, wk)
    return dict(hull=hull, length=D_LEN, beam=2 * D_HB + 1, draught=D_DRAUGHT, masts=3,
                mast_h=D_MASTS['main'][1], overall=D_LEN + D_SPRIT,
                pts=dict(main=f.pt(mu, tops['main'], 0), fore=f.pt(fu, tops['fore'], 0),
                         mizzen=f.pt(zu, tops['mizzen'], 0), poop=f.pt(1, p, -D_STERN_HB),
                         quarter=f.pt(5, q, -D_HB), forecastle=f.pt(23, fc, -2),
                         sprit=f.pt(bow + D_SPRIT, fc - 1, 0), gunports=f.pt(D_GUNPORT_U[1], 1, -D_HB),
                         course=f.pt(mu + 1, wk + 8, -D_HB), gangway=f.pt(gu, 0, D_HB + 1),
                         windows=f.pt(0, q + 1, -1)))


def _doors(f, cells, door='spruce_door'):
    """Doors in castle fronts: cells (u, h, facing)."""
    for u, h, d in cells:
        f.remove(u, h, 0)
        f.remove(u, h + 1, 0)
        f.w.door(*f.xyz(u, h, 0), door, facing=f.dir(d))


def build_e(f):
    hull = Hull(f, E_LEN, E_HB, E_DRAUGHT, E_DECK, E_GUNWALE, E_BOW_LEN, E_STERN_LEN, E_STERN_HB,
                bow_pow=0.7, stern_pow=0.8, bilge=[1, 2])
    hull.build(E_HULL, E_DECK_WOOD, wale=E_WALE, wale_h=E_GUNWALE)
    wk = E_DECK + 1
    g = E_GUNWALE
    bow = E_LEN - 1
    for u in E_PORT_U:                                  # oar ports in the deck row
        for s in (1, -1):
            f.put(u, E_DECK, hull.side_v(u, s, h=E_DECK), 'polished_blackstone')
    q = castle(f, hull, *E_CASTLE_U, g, E_CASTLE_ROWS, **E_CASTLE_MATS,
               windows=[(0, g, -1), (0, g, 1), (2, g, -E_HB), (2, g, E_HB), (4, g, -E_HB), (4, g, E_HB)])
    p = castle(f, hull, *E_POOP_U, q, E_CASTLE_ROWS, **E_CASTLE_MATS,
               windows=[(0, q, 0), (1, q, -hull.top()[1]), (1, q, hull.top()[1])])
    fc = castle(f, hull, *E_FORE_U, g, E_CASTLE_ROWS, **E_CASTLE_MATS)
    _doors(f, [(E_CASTLE_U[1], wk, '-u'), (E_POOP_U[1], q, '-u'), (E_FORE_U[0], wk, '+u')], door='dark_oak_door')
    for h in range(fc, wk + E_STEM_H):                  # stem post curling forward over the forecastle
        f.put(bow, h, 0, 'dark_oak_planks')
    f.put(bow + 1, wk + E_STEM_H - 1, 0, 'dark_oak_stairs', facing='-u', half='top')
    shields(f, hull, g, E_SHIELD_U, blocks=('dark_oak_trapdoor', 'pale_oak_trapdoor'))
    mast(f, E_MAST_U, wk, wk + E_MAST_H - 1, block=E_SPAR)
    square_sail(f, E_MAST_U, wk + E_SAIL[0], wk + E_SAIL[1], E_SAIL_HW,
                colors=E_SAIL_COLORS, yard=E_SPAR, yard_over=0)
    for v in (-hull.top()[0], hull.top()[0]):           # lanterns on the quarterdeck rail
        f.put(0, p + 1, v, 'lantern')
    f.put(E_FORE_U[1] - 1, fc + 1, 0, 'lantern')
    for h in range(-1, g + 1):                          # stern rudder
        f.put(-1, h, 0, 'dark_oak_planks')
    top = wk + E_MAST_H - 1
    pennant(f, E_MAST_U, top, side='-v')
    gu = E_X_STERN - GANGWAY_X
    _gangway(f, hull, gu, wk, wood='dark_oak')
    return dict(hull=hull, length=E_LEN, beam=2 * E_HB + 1, draught=E_DRAUGHT, masts=1,
                mast_h=E_MAST_H, overall=E_LEN + 1, levels=(wk, q, p, fc),
                pts=dict(mast=f.pt(E_MAST_U, top, 0), sail=f.pt(E_MAST_U + 1, wk + 9, -E_SAIL_HW),
                         poop=f.pt(1, p, -hull.top()[1]), cabin=f.pt(4, g, -E_HB),
                         fore=f.pt(22, fc, -2), stem=f.pt(bow, wk + E_STEM_H - 2, 0),
                         shields=f.pt(E_SHIELD_U[1], g, -hull.row(g)[E_SHIELD_U[1]] - 1),
                         ports=f.pt(E_PORT_U[-1], E_DECK, -hull.row(E_DECK)[E_PORT_U[-1]]), gangway=f.pt(gu, 0, E_HB + 1),
                         deck=f.pt(9, wk, 0)))


def caravel_body(f, hull_wood=F_HULL, post=F_CASTLE_MATS['post']):
    """F's body (hull, decks, castles, materials, bowsprit, rudder, lanterns,
    gangway), without masts or sails; shared by F, G1 and G2. hull_wood (hull
    planks and rudder) and post (castle corner posts) default to F's. Returns
    the deck levels, the hull and the body's label points."""
    hull = Hull(f, F_LEN, F_HB, F_DRAUGHT, F_DECK, F_GUNWALE, F_BOW_LEN, F_STERN_LEN, F_STERN_HB,
                bow_pow=0.6, stern_pow=1, rake_stern=0, bilge=[0, 1, 2])
    hull.build(hull_wood, F_DECK_WOOD, wale=F_WALE, wale_h=0)
    mats = dict(F_CASTLE_MATS, post=post)
    wk = F_DECK + 1
    g = F_GUNWALE
    bow = F_LEN - 1
    for u in F_PORT_U:                                  # hold ports in the wale row
        for s in (1, -1):
            f.put(u, 0, hull.side_v(u, s, h=0), 'polished_blackstone')
    q = castle(f, hull, *F_CASTLE_U, g, F_CASTLE_ROWS, **mats,
               windows=[(0, g, -1), (0, g, 1), (3, g, -F_HB), (3, g, F_HB), (5, g, -F_HB), (5, g, F_HB)])
    p = castle(f, hull, *F_POOP_U, q, F_CASTLE_ROWS, **mats,
               windows=[(0, q, -1), (0, q, 1), (2, q, -F_HB), (2, q, F_HB)])
    fc = castle(f, hull, *F_FORE_U, g, F_CASTLE_ROWS, **mats)
    _doors(f, [(F_CASTLE_U[1], wk, '-u'), (F_POOP_U[1], q, '-u'), (F_FORE_U[0], wk, '+u')], door='oak_door')
    for u in range(bow + 1, bow + F_SPRIT + 1):
        f.put(u, fc - 1, 0, F_SPAR, axis='u')
    for v in (-F_STERN_HB, F_STERN_HB):
        f.put(0, p + 1, v, 'lantern')
    for h in range(-F_DRAUGHT + 1, g + 1):              # stern rudder
        f.put(-1, h, 0, hull_wood)
    gu = F_X_STERN - GANGWAY_X
    _gangway(f, hull, gu, wk, wood='oak')
    return dict(hull=hull, length=F_LEN, beam=2 * F_HB + 1, draught=F_DRAUGHT,
                overall=F_LEN + F_SPRIT, levels=(wk, q, p, fc),
                pts=dict(poop=f.pt(1, p, -F_STERN_HB), cabin=f.pt(3, g, -F_HB),
                         forecastle=f.pt(23, fc, -2), ports=f.pt(F_PORT_U[1], 0, -F_HB),
                         sprit=f.pt(bow + F_SPRIT, fc - 1, 0), gangway=f.pt(gu, 1, F_HB + 1),
                         deck=f.pt(10, wk, 0), hull=f.pt(17, 1, -F_HB)))


def build_f(f):
    info = caravel_body(f)
    wk = info['levels'][0]
    mast(f, F_MAIN_U, wk, wk + F_MAIN_H - 1, block=F_SPAR)
    mast(f, F_FORE_MU, wk, wk + F_FORE_H - 1, block=F_SPAR)
    fwd, aft, foot = F_LATEEN
    lateen(f, F_MAIN_U, fwd, aft, wk + foot, spar='oak_stairs')
    square_sail(f, F_FORE_MU, wk + F_FORE_SAIL[0], wk + F_FORE_SAIL[1], F_FORE_HW, yard=F_SPAR, yard_over=0)
    tm, tf = wk + F_MAIN_H - 1, wk + F_FORE_H - 1
    pennant(f, F_MAIN_U, tm, side='-v')
    pennant(f, F_FORE_MU, tf, side='-v')
    info.update(masts=2, mast_h=F_MAIN_H)
    info['pts'].update(mast=f.pt(F_MAIN_U, tm, 0), lateen=f.pt(F_MAIN_U - 4, wk + 6, 0),
                       fore=f.pt(F_FORE_MU + 1, wk + 9, -F_FORE_HW))
    return info


def g1_decorate(f):
    """Put G1's decoration (G1_LOWER_DECOR, G1_UPPER_DECOR, G1_DECK_DECOR) into air cells."""
    for u, h, v, name, props in G1_LOWER_DECOR + G1_UPPER_DECOR + G1_DECK_DECOR:
        if name.endswith('_bed'):
            f.w.bed(*f.xyz(u, h, v), name, facing=f.dir(props['facing']))
        else:
            f.put(u, h, v, name, **props)


G1_DECOR_AREAS = (('Lower room (captain\'s cabin)', 'G1_LOWER_DECOR'),
                  ('Upper room (navigation room)', 'G1_UPPER_DECOR'),
                  ('Decks (main deck, quarterdeck, forecastle)', 'G1_DECK_DECOR'))


def g1_decor_materials(entries=None):
    """Items to bring for G1's decoration: {item: count}, most first. A bed is one
    item (its two cells), a candle block of count n is n candles."""
    from collections import Counter
    c = Counter()
    for _, _, _, name, props in (entries if entries is not None
                                 else G1_LOWER_DECOR + G1_UPPER_DECOR + G1_DECK_DECOR):
        c[name] += props.get('count', 1) if name == 'candle' else 1
    return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


def g1_decor_materials_text():
    """The decoration materials list as plain text (written next to G1's exports)."""
    lines = [f'{G1_NAME}: decoration materials (blocks and items to bring)', '',
             'Decoration only: no hull, wall, floor, roof, door or window changes.', '']
    for title, key in G1_DECOR_AREAS:
        lines.append(f'{title}:')
        for name, n in g1_decor_materials(globals()[key]).items():
            lines.append(f'  {name:<20} {n}')
        lines.append('')
    total = g1_decor_materials()
    lines.append(f'All decoration ({sum(total.values())} items):')
    for name, n in total.items():
        lines.append(f'  {name:<20} {n}')
    return '\n'.join(lines) + '\n'


def build_g1(f, decor=None):
    """F's body in G1's hull wood with one mast and a 9-wide pirate-flag square sail,
    decorated inside and on deck when decor (default G1_DECOR) is true."""
    decor = G1_DECOR if decor is None else decor
    info = caravel_body(f, hull_wood=G1_HULL, post=G1_POST)
    wk = info['levels'][0]
    top = wk + G1_MAST_H - 1
    mast(f, G1_MAST_U, wk, top, block=F_SPAR)
    pattern_sail(f, G1_MAST_U, wk + G1_SAIL_BOTTOM, G1_SAIL_PATTERN, G1_SAIL_INKS, yard=F_SPAR)
    pennant(f, G1_MAST_U, top, block=G1_PENNANT, side='-v')
    if decor:
        g1_decorate(f)
    info.update(masts=1, mast_h=G1_MAST_H, decor=decor)
    info['pts'].update(mast=f.pt(G1_MAST_U, top, 0),
                       sail=f.pt(G1_MAST_U + 1, wk + G1_SAIL_BOTTOM + 3, -G1_SAIL_HW),
                       decor=f.pt(16, G1_DECK_H, -2))
    return info


def build_g2(f):
    """F's body and masts, both carrying E-style red and white square sails."""
    info = caravel_body(f)
    wk = info['levels'][0]
    tm, tf = wk + F_MAIN_H - 1, wk + F_FORE_H - 1
    mast(f, F_MAIN_U, wk, tm, block=F_SPAR)
    mast(f, F_FORE_MU, wk, tf, block=F_SPAR)
    square_sail(f, F_MAIN_U, wk + G2_MAIN_SAIL[0], wk + G2_MAIN_SAIL[1], G2_MAIN_HW,
                colors=E_SAIL_COLORS, yard=F_SPAR, yard_over=0)
    square_sail(f, F_FORE_MU, wk + F_FORE_SAIL[0], wk + F_FORE_SAIL[1], F_FORE_HW,
                colors=E_SAIL_COLORS, yard=F_SPAR, yard_over=0)
    pennant(f, F_MAIN_U, tm, side='-v')
    pennant(f, F_FORE_MU, tf, side='-v')
    info.update(masts=2, mast_h=F_MAIN_H)
    info['pts'].update(mast=f.pt(F_MAIN_U, tm, 0),
                       main=f.pt(F_MAIN_U + 1, wk + G2_MAIN_SAIL[1] - 3, -G2_MAIN_HW),
                       fore=f.pt(F_FORE_MU + 1, wk + F_FORE_SAIL[1] - 2, -F_FORE_HW))
    return info

BUILDERS = {'a': build_a, 'b': build_b, 'c': build_c, 'd': build_d, 'e': build_e, 'f': build_f,
            'g1': build_g1, 'g2': build_g2}
NAMES = {'a': A_NAME, 'b': B_NAME, 'c': C_NAME, 'd': D_NAME, 'e': E_NAME, 'f': F_NAME,
         'g1': G1_NAME, 'g2': G2_NAME}
HALF_BEAMS = {'a': A_HB, 'b': B_HB, 'c': C_HB, 'd': D_HB, 'e': E_HB, 'f': F_HB, 'g1': F_HB, 'g2': F_HB}
X_STERNS = {'a': A_X_STERN, 'b': B_X_STERN, 'c': C_X_STERN, 'd': D_X_STERN, 'e': E_X_STERN, 'f': F_X_STERN,
            'g1': F_X_STERN, 'g2': F_X_STERN}


def extend_west(w, x0):
    """Cliff, water and seabed for x0 .. CLIFF_X0 - 1, made as in dock.build()."""
    for x in range(x0, D.CLIFF_X0):
        for z in range(0, D.CLIFF_DEPTH):
            for y in range(D.SEABED, D.TOP):
                if y == D.TOP - 1:
                    w.put(x, y, z, 'grass_block')
                elif y >= D.TOP - 2:
                    w.put(x, y, z, 'dirt')
                else:
                    r = D._hash(x, y, z)
                    w.put(x, y, z, 'stone' if r < .66 else 'andesite' if r < .86 else 'cobblestone')
        for z in range(-D.WATER_REACH, 0):
            w.put(x, D.SEABED, z, 'gravel')
            for y in range(D.SEABED + 1, WS):
                w.put(x, y, z, 'water')


def deepen(w, bed):
    """Lower the seabed in front of the cliff from D.SEABED to `bed`, carrying
    the dock piles down with it."""
    cols = [(x, z) for (x, y, z), b in w.blocks.items() if y == D.SEABED and z < 0 and b.name == 'gravel']
    for x, z in cols:
        above = w.get(x, D.SEABED + 1, z)
        fill = 'spruce_log' if above is not None and above.name == 'spruce_log' else 'water'
        for y in range(bed + 1, D.SEABED + 1):
            w.put(x, y, z, fill)
        w.put(x, bed, z, 'gravel')


def place(w, key, x_stern, zc, ws=WS, **build):
    """Build option `key` into world w (build: keyword arguments for its builder,
    e.g. decor=False for a bare G1); returns (frame, info)."""
    f = ShipFrame(w, x_stern, zc, ws, bow='-x')
    info = BUILDERS[key](f, **build)
    info.update(name=NAMES[key], x_stern=x_stern, zc=zc,
                x_bow=x_stern - info['length'] + 1)
    return f, info


def ship_world(key, **build):
    """Option `key` alone, at its berth coordinates (for the 3D export).
    Returns (world, ship info)."""
    w = World()
    _, info = place(w, key, X_STERNS[key], DOCK_SIDE_Z - HALF_BEAMS[key], **build)
    return w, info


def berth_world(key):
    """The cliff dock (extended west, water deepened) with option `key` moored
    at the crane berth. Returns (world, dock info, ship info)."""
    w, dinfo = D.build()
    extend_west(w, WEST_X)
    deepen(w, SHIP_SEABED)
    zc = DOCK_SIDE_Z - HALF_BEAMS[key]
    _, info = place(w, key, X_STERNS[key], zc)
    return w, dinfo, info


if __name__ == '__main__':
    for k in OPTIONS:
        w, _, info = berth_world(k)
        print(k, info['name'], len(w.blocks), 'blocks', info['length'], 'x', info['beam'])
