"""Workshop + golem vault: two layouts for each of three workshops.

The vaults are the storage quarter's store houses 1, 2 and 7, rebuilt as ONE
golem room per vault (USER).

U (underground), one 16 x 16 plot on a cut pad (level terrace at g): the
castle's golem cellar model "one room, 3 high with spacers" (USER, chosen in
the storage-vault thread: "agree, 3 high with spacers"), built by
golem_house.u1_cellar (see GOLEM_VARIANTS.md, "Model one room"): full-plot
cellar at g-6 inside the 1-thick perimeter wall, one iron door from a small
stair vestibule (back left), one bay per wall, corner L-pillars, full-block
spacer pillars, chests 3 high over a sunken strip, 4 copper chests + 4 golems
(one per bay) under hopper columns from 4 deposit barrels in the room above.
The workshop is that drop room: its furnace bank feeds bay 1's column (the
metals / stone / nether bay) through a hopper line in the floor slab.

S (same level), two plots side by side (32 x 16) on one terrace: workshop
x 2..18, room wall x 19, golem room x 20..29 with an outer ring of double
chests (and an optional inner ring), 2 copper chests in the room wall. S
keeps this room: see WORKSHOP_VAULTS.md for why the one-room cellar model
does not fit a same-level room.

Coordinates: x across the downhill front (left -> right), z into the hill,
y relative to g (the workshop's walking level). U uses golem_house's frame
(u = x, v = z, the same plot) and its g (golem_house.G).

Sources: USER = stated by the user, CATALOG = catalog.md / the connection
rules, SHEET = the storage quarter / old vault sheet (vault_plan.py,
storage_quarter.py), RESEARCH = player reports on golem / hopper behaviour,
ESTIMATE = a proposal of this module. Notes: WORKSHOP_VAULTS.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kit as K                              # noqa: E402
import storage_quarter as SQ                 # noqa: E402
import golem_house as GH                     # noqa: E402  (the castle's golem cellar model)
from vault_palettes import OPTIONS, ACCENT_BLOCKS   # noqa: E402
from blockrender import World                # noqa: E402

# ---------------------------------------------------------------- shared standard
PLOT = 16                   # USER: plots are 16 x 16
SLAB = K.SLAB               # USER: floors are 2 blocks thick
CLEAR = K.CLEAR             # CATALOG: 4 clear rows per storey
STOREY = K.STOREY           # CATALOG: 6 rows floor to floor; terraces step by whole storeys
WALL_UP = CLEAR - 1         # walls end at g + 3, roof from g + 4 (CATALOG)
DOOR_X = (7, 8)             # CATALOG (connections 4): door slots at local 7-8 of a plot edge
ROOF_EAVES = 1              # ESTIMATE: slate eaves 1 out over the front and back walls
CELL_MATS = OPTIONS['A']    # SHEET: storage quarter option A (castle standard) inside the cells
ISLE_OF = {'portal': 7, 'stone': 2, 'ore': 1}   # USER brief: houses 7, 2 and 1 of the quarter
GOLEM_RANGE_UP = 8          # RESEARCH: golem search about 8 rows up / down ...
GOLEM_RANGE_XZ = 32         # RESEARCH: ... and about 32 across
GOLEM_CHESTS_PER_TRIP = 10  # RESEARCH: a golem is said to check about 10 chests, then restart

# ---------------------------------------------------------------- S: the golem room
INNER_RING = True           # USER: optional ("if I needed it"); drawn, toggle here
RING_AISLE = SQ.AISLE       # SHEET: 3-wide aisle (storage quarter), all round the inner ring
INNER_DEPTH = 2             # ESTIMATE: inner ring = 2 rows of double chests back to back
GOLEMS = 2                  # ESTIMATE: 2 golems drawn in S (1 per copper chest / half of the
#                             ring); 1 is the minimum, as in the old cells

# ---------------------------------------------------------------- U: underground (one plot)
U_G = GH.G                  # U is built in golem_house's frame and levels (its g)
U_OPT = GH.OPT              # SHEET/sibling: cellar stone option B (deep vault), as the castle model
U_HIGH = 3                  # USER (storage-vault thread): chests 3 high over a sunken strip ...
U_SPACER = True             # USER: ... with full-block spacer pillars between columns
U_INNER = True              # USER ("if I needed it"): the optional inner spine (8 double chests)
#                             is drawn; the ore U vault plan is also drawn without it
U_VAULT = (0, PLOT - 1)     # USER: the underground storey fills the whole 16 x 16 cell inside
#                             a 1-thick perimeter wall (rows 0 and 15) = golem_house.U_RING
U_BX = (GH.HOUSE_U0, GH.HOUSE_U1)   # CATALOG/SHEET: workshop on the store-house footprint
U_BZ = (GH.FRONT_V, GH.BACK_V)      # x 1..14, z 2..15 (front inset 2)
U_FEED_BAY = 1              # ESTIMATE: the furnace bank feeds bay 1's column (H1 at x 2, z 13):
#                             blast furnaces -> 1.1 Metals & Gems, mason furnaces -> 2.1 Stone,
#                             portal-room furnaces -> 7.1 Nether (sibling: house 1's forge -> H1)
U_BANK_X = 3                # ESTIMATE (as the sibling's forge): furnaces along the left wall at
U_BANK_Z = (9, 10, 11, 12)  #   x 3, z 9..12, facing +x; output line at g-1 runs +z to z 13
U_FUEL_X = 2                # fuel row behind them (x 2): side hopper into the back + fuel barrel
U_HANDOVER = (3, 13)        # derived: 1 hand-over hopper at g-1 pointing -x into H1's column top
U_PORTAL_DROP = (4, 12)     # ESTIMATE: portal room only, the portal drop-off barrel beside the
#                             portal exit, on a hopper (g-1) pointing -x into the bank line -> H1
U_HOLDING = {               # USER (golem reach, Jan 2027): a vault starts 2 high (a column's
    # third row, g-5, is a later expansion), so the 10 double chests the golem walks to first, in
    # those two rows, hold the workshop's main goods, the furnace bank's output first, each in a
    # labelled frame; after 10 misses it wanders and tries the rest (later or further, sorted
    # slowly). PROPOSAL: slot code -> (title, short, frame icon); a slot not named keeps the
    # plan's title (its "Extra" slots later or further)
    'stone': {
        '2.1.1': ('Stone from the furnaces', 'Stone (furn.)', 'stone'),
        '2.1.2': ('Extra Stone & Smooth Stone', 'Extra Stone', 'stone'),
        '2.1.3': ('Smooth Stone from the furnaces', 'Smooth Stone', 'smooth_stone'),
        '2.1.4': ('Extra Cobblestone', 'Extra Cobblestone', 'cobblestone'),
        '2.1.5': ('Deepslate from the furnaces', 'Deepslate (furn.)', 'deepslate'),
        '2.1.6': ('Extra Deepslate', 'Extra Deepslate', 'deepslate'),
        '2.1.7': ('The copper chest H1 (its row)', 'Copper chest', None),
        '2.1.8': ('Cobblestone', 'Cobblestone', 'cobblestone'),
        '2.1.9': ('Cobbled Deepslate', 'Cobbled Deepslate', 'cobbled_deepslate'),
        '2.2.1': ('Mossy Cobblestone & Mossy Stone Bricks', 'Mossy Stone', 'mossy_stone_bricks'),
        '2.2.2': ('Cracked & Chiseled Stone Bricks', 'Cracked & Chiseled', 'chiseled_stone_bricks'),
        '2.2.3': ('Extra Cobbled Deepslate', 'Extra Cobbled Deepslate', 'cobbled_deepslate'),
        '2.2.4': ('Tuff, Calcite & Dripstone', 'Tuff & Dripstone', 'tuff_bricks'),
        '2.3.1': ('Extra Andesite', 'Extra Andesite', 'andesite'),
        '2.3.2': ('Extra Diorite', 'Extra Diorite', 'diorite'),
        '2.3.3': ('Extra Granite', 'Extra Granite', 'granite'),
        '2.3.4': ('Extra Stone', 'Extra Stone', 'stone'),
        '2.4.2': ('Extra Smooth Stone', 'Extra Smooth Stone', 'smooth_stone'),
        '2.in.1': ('Andesite', 'Andesite', 'andesite'),
        '2.in.2': ('Diorite', 'Diorite', 'diorite'),
        '2.in.3': ('Polished Andesite, Diorite & Granite', 'Polished A/D/G', 'polished_andesite'),
        '2.in.4': ('Stone Brick Slabs & Stairs', 'Brick Slabs', 'stone_brick_slab'),
        '2.in.5': ('Stone Bricks from the stonecutters', 'Stone Bricks', 'stone_bricks'),
        '2.in.6': ('Granite', 'Granite', 'granite'),
        '2.in.7': ('Polished Deepslate', 'Polished Deepslate', 'polished_deepslate'),
        '2.in.8': ('Deepslate Bricks & Tiles', 'Deepslate Bricks', 'deepslate_bricks'),
    },
    'ore': {
        '1.1.1': ('Iron from the blast furnaces', 'Iron (furn.)', 'iron_ingot'),
        '1.1.2': ('Extra Iron', 'Extra Iron', 'iron_block'),
        '1.1.3': ('Gold from the blast furnaces', 'Gold (furn.)', 'gold_ingot'),
        '1.1.4': ('Extra Gold', 'Extra Gold', 'gold_block'),
        '1.1.5': ('Copper ingots from the forge', 'Cu ingots', 'copper_ingot'),
        '1.1.7': ('The copper chest H1 (its row)', 'Copper chest', None),
        '1.1.8': ('Raw Iron & Raw Gold', 'Raw Ore', 'raw_iron'),
        '1.1.9': ('Netherite & Ancient Debris', 'Netherite', 'netherite_ingot'),
        '1.2.1': ('Waxed Copper', 'Waxed Copper', 'copper_block'),
        '1.2.2': ('Copper Decor', 'Copper Decor', 'copper_block'),
        '1.2.3': ('Extra Copper Blocks', 'Extra Copper', 'copper_block'),
        '1.2.4': ('Extra Raw Iron', 'Extra Raw Iron', 'raw_iron'),
        '1.3.1': ('Redstone Components', 'Redstone Parts', 'redstone'),
        '1.3.2': ('Hoppers, Chests & TNT', 'Hoppers & Chests', 'hopper'),
        '1.3.3': ('Extra Redstone', 'Extra Redstone', 'redstone'),
        '1.3.4': ('Raw Copper', 'Raw Copper', 'copper_ingot'),
        '1.4.1': ('Extra Raw Gold', 'Extra Raw Gold', 'raw_gold'),
        '1.4.2': ('Extra Gold Ingots', 'Extra Gold', 'gold_ingot'),
        '1.in.1': ('Redstone', 'Redstone', 'redstone'),
        '1.in.2': ('Coal & Charcoal (fuel)', 'Coal', 'coal'),
        '1.in.3': ('Iron & Gold Blocks', 'Metal Blocks', 'iron_block'),
        '1.in.4': ('Diamond & Emerald Blocks', 'Gem Blocks', 'diamond_block'),
        '1.in.5': ('Diamonds', 'Diamonds', 'diamond'),
        '1.in.6': ('Emeralds & Lapis', 'Emeralds & Lapis', 'emerald'),
        '1.in.7': ('Copper Blocks', 'Copper Blocks', 'copper_block'),
        '1.in.8': ('Amethyst', 'Amethyst', 'amethyst_block'),
    },
    'portal': {
        '7.1.1': ('Nether Bricks from the furnaces', 'Nether Bricks', 'nether_bricks'),
        '7.1.2': ('Extra Nether Bricks', 'Extra Nether Bricks', 'nether_bricks'),
        '7.1.3': ('Netherrack', 'Netherrack', 'netherrack'),
        '7.1.4': ('Extra Soul Sand', 'Extra Soul Sand', 'soul_sand'),
        '7.1.5': ('Quartz from the furnaces and the portal', 'Quartz (furn.)', 'quartz_block'),
        '7.1.7': ('The copper chest H1 (its row)', 'Copper chest', None),
        '7.1.8': ('Basalt & Smooth Basalt', 'Basalt', 'polished_basalt'),
        '7.1.9': ('Blackstone', 'Blackstone', 'blackstone'),
        '7.2.1': ('Quartz Blocks', 'Quartz Blocks', 'quartz_block'),
        '7.2.2': ('Obsidian', 'Obsidian', 'obsidian'),
        '7.2.3': ('End Stone & Purpur', 'End Stone', 'end_stone'),
        '7.2.4': ('Chorus & End Loot', 'End Loot', 'purpur_block'),
        '7.3.1': ('Common Mob Drops', 'Mob Drops', 'gunpowder'),
        '7.3.2': ('Rare Mob Drops', 'Rare Mob Drops', 'blaze_powder'),
        '7.3.3': ('Extra Netherrack', 'Extra Netherrack', 'netherrack'),
        '7.in.1': ('Magma Blocks', 'Magma', 'magma_block'),
        '7.in.2': ('Nether Wart', 'Nether Wart', 'nether_wart'),
        '7.in.3': ('Polished Blackstone', 'Pol. Blackstone', 'polished_blackstone_bricks'),
        '7.in.4': ('Crying Obsidian', 'Crying Obsidian', 'crying_obsidian'),
        '7.in.5': ('Soul Sand & Soul Soil', 'Soul Sand', 'soul_sand'),
        '7.in.6': ('Glowstone', 'Glowstone', 'glowstone'),
        '7.in.7': ('Gold from the piglins', 'Piglin Gold', 'gold_ingot'),
        '7.in.8': ('Ghast Tears & Blaze Rods', 'Ghast & Blaze', 'ghast_tear'),
    },
}
U_COPPER_COLUMN = dict(     # USER (vault rule): ONE copper chest per vault, in the golem room
    cells=((1, 9), (1, 10)),  # inside the iron door, at the foot of a standard chest column (the
    facing='+x',              # left run's back column, x 1, z 9..10: its bottom row), fed from
    fed=(1, 10),              # behind: the hoppers replace the ring cell behind it (x 0, z 10).
    line=((2, -1, 13),        # ESTIMATE: the line (y from g) starts at bay 1's old column top,
          (2, -2, 13),        # where the bank's hand-over and bay 1's deposit barrel already
          (2, -2, 10),        # feed, drops into the vault's ceiling slab (g-2), runs along it
          (0, -2, 10)),       # to the ring and down it. None: golem_house's 4 copper chests
    golems=2)                 # USER (busy vault): a second golem at the same chest, in the strip
#                             in front of its other cell; every store house has a furnace bank
#                             feeding the chest, the stonemason's turnaround
U_LEFT_WIN_Z = (5, 7)       # ESTIMATE: left-wall windows clear of the bank (z 9..12)
U_SIDE_WIN_Z = (6, 11)      # ESTIMATE: right-wall windows
U_SHOP_WIN_X = (4, 11)      # ESTIMATE: workshop windows front and back (g+1 .. g+2)
U_TIE_X = (5, 10)           # ESTIMATE: dark oak tie beams at g+4 carry the workshop lanterns
U_CUT_BACK = 2              # ESTIMATE (scene): cut-pad retaining wall 2 high, 3 rows behind the plot

# ---------------------------------------------------------------- S: same level (two plots)
S_W = 2 * PLOT              # ESTIMATE (fit, see the notes): 2 plots side by side along the terrace
S_BX = (1, 30)              # ESTIMATE: 1-row seam strips at both ends
S_BZ = (2, 15)              # CATALOG: front inset 2; back wall in the plot edge row
S_ROOMWALL_X = 19           # ESTIMATE: room wall x 19 -> room 10 x 12 (x 20..29, z 3..14);
#                             was x 20 with the cells (1 more depth for the inner ring)
S_ROOM_X = (S_ROOMWALL_X + 1, S_BX[1] - 1)       # 20..29
S_ROOM_Z = (S_BZ[0] + 1, S_BZ[1] - 1)            # 3..14
S_BANK_X = S_ROOMWALL_X - 1                      # 18: bank column, against the room wall
S_BANK_Z = (8, 9, 10, 11)   # ESTIMATE: 4 furnaces at g+1; z 11 is in front of copper chest A
S_COPPER_Z = {'A': 11, 'B': 6}  # ESTIMATE: A at the end of the bank line, B behind drop-off B
S_DOOR_Z = 5                # ESTIMATE: iron door beside copper chest B, clear of the bank
S_BUTTON_Z = 4              # ESTIMATE: both buttons on the wall block beside the door
S_FUEL_FEED_Z = 7           # ESTIMATE: fuel barrel (g+3) + feed hopper (g+2) beside the bank
S_DROP_A_Z = 12             # ESTIMATE: drop-off barrel A at g+1 on a hopper into the line
S_TIE_X = (6, 12, 17)       # ESTIMATE: tie beams over the workshop
S_SHOP_WIN_X = (4, 11, 14, 17)   # ESTIMATE: front windows of the workshop
S_BACK_WIN_X = (4, 11, 17)
S_SIDE_WIN_Z = (6, 11)
S_CEIL = CLEAR              # room gets a 2-thick ceiling slab at g+4, g+5 (SHEET: as the store houses)

# ---------------------------------------------------------------- terrain (scene only, ESTIMATE)
TER_SIDE = 4
TER_FRONT = 5
TER_BACK = 6
TER_DEPTH = 2               # rows of ground drawn under the lowest slab (U: under g-9)

# ---------------------------------------------------------------- exterior extras (ESTIMATE)
CHIMNEY = 2                 # blacksmith: 2 x 2 stack over the smoke hood, 2 above the ridge
LEANTO_X = (10, 13)         # stonemason: stone-yard lean-to on the front apron, x 10..13
GABLE_WIN_H = 7             # portal room: tall window in the left gable, g+1 .. g+7

STAIRS_TRIM = K.TRIM_STAIRS


# ================================================================ room frame
OPP = {'+a': '-a', '-a': '+a', '+b': '-b', '-b': '+b'}
STEP = {'+a': (1, 0), '-a': (-1, 0), '+b': (0, 1), '-b': (0, -1)}


class RoomFrame:
    """Local frame of the S golem room -> world. a runs along the room wall
    (left -> right seen from the workshop), b from the room wall inward
    (b = -1 is the room wall, b = -2 the workshop side):
    x = 20 + b, z = 14 - a (room wall x 19). "Left" seen from the door is +z."""

    def __init__(self, kind='S'):
        assert kind == 'S', 'U uses golem_house.u1_cellar'
        self.kind = kind
        self.A = S_ROOM_Z[1] - S_ROOM_Z[0] + 1          # 12
        self.B = S_ROOM_X[1] - S_ROOM_X[0] + 1          # 10
        self.dirs = {'+a': '-z', '-a': '+z', '+b': '+x', '-b': '-x'}

    def xz(self, a, b):
        return S_ROOM_X[0] + b, S_ROOM_Z[1] - a

    def a_of(self, z):
        """World z of a spot in the room wall -> a."""
        return S_ROOM_Z[1] - z

    def pt(self, a, y, b):
        """Continuous point (a, y, b) -> world point."""
        return (S_ROOM_X[0] + b, y, S_ROOM_Z[1] + 1 - a)

    def d(self, f):
        return self.dirs[f]

    def W(self, a, y, b):
        x, z = self.xz(a, b)
        return (x, y, z)

    def put(self, w, a, y, b, name, **p):
        x, z = self.xz(a, b)
        w.put(x, y, z, name, **p)


def axis_of(f):
    return 'x' if f in ('+x', '-x') else 'z'


# ================================================================ the S golem room
def ring_runs(F, gaps, door_a):
    """Outer ring of the room as runs of (a, b) in walking order round the
    room, starting at the door and going left: front row left of the door,
    left wall, back wall, right wall, front row right of the door. Each run
    is a list of cells plus the direction the chests face (into the room).
    The front row is broken at the gaps (door, button, copper chests)."""
    A, B = F.A, F.B
    runs = []

    def front(seq):
        cur = []
        for a in seq:
            if a in gaps:
                if cur:
                    runs.append((cur, '+b'))
                cur = []
            else:
                cur.append((a, 0))
        if cur:
            runs.append((cur, '+b'))
    front(range(door_a - 1, -1, -1))
    runs.append(([(0, b) for b in range(1, B - 1)], '+a'))
    runs.append(([(a, B - 1) for a in range(A)], '-b'))
    runs.append(([(A - 1, b) for b in range(B - 2, 0, -1)], '-a'))
    front(range(A - 1, door_a, -1))
    return runs


def golem_room(w, kind, n, y, button, inner=INNER_RING):
    """S only. The golem room of store house n at walking level y: room wall with
    the 2 copper input chests, the iron door and its 2 buttons; outer ring
    of double chests (barrels on top, frame band, cornice); optional inner
    ring; golems and lights. Returns the room dict (world positions, slot
    positions, counts)."""
    M = CELL_MATS
    F = RoomFrame(kind)
    A, B = F.A, F.B
    I = SQ.ISLE[n]
    cop = {k: F.a_of(z) for k, z in S_COPPER_Z.items()}
    door_a, btn_a = F.a_of(S_DOOR_Z), F.a_of(S_BUTTON_Z)
    gaps = {door_a: 'door', btn_a: 'button', cop['A']: 'copper A', cop['B']: 'copper B'}
    # room wall (b = -1) and floor
    for yy in range(y, y + CLEAR):
        for a in range(A):
            F.put(w, a, yy, -1, M['wall_base'] if yy == y else K.BODY)
    for a in range(A):
        for b in range(B):
            F.put(w, a, y - 1, b, M['floor'])
    copper = {}
    for k, a in cop.items():
        F.put(w, a, y, -1, 'copper_chest', facing=F.d('-b'))
        copper[k] = F.W(a, y, -1)
    dx, dz = F.xz(door_a, -1)
    w.door(dx, y, dz, 'iron_door', facing=F.d('-b'), hinge='left')
    b_out, b_in = F.W(btn_a, y + 1, -2), F.W(btn_a, y + 1, 0)
    w.put(*b_out, button, facing=F.d('+b'))
    w.put(*b_in, button, facing=F.d('-b'))
    # outer ring: pairs (double chests) and leftover singles (barrel stacks)
    runs = ring_runs(F, gaps, door_a)
    ring_cells = {c for cells, _ in runs for c in cells}
    pairs, singles = [], []
    for cells, f in runs:
        for i in range(0, len(cells) - 1, 2):
            pairs.append(dict(cells=cells[i:i + 2], f=f, inner=False))
        if len(cells) % 2:
            singles.append((cells[-1], f))
    for cells, f in runs:
        for (a, b) in cells:
            F.put(w, a, y + SQ.BAND_UP, b, M['frame'])
            F.put(w, a, y + SQ.CORNICE_UP, b, M['trim'])
    for p in pairs:
        for (a, b) in p['cells']:
            F.put(w, a, y, b, 'chest', facing=F.d(p['f']))
            F.put(w, a, y + 1, b, 'barrel', axis=axis_of(F.d(p['f'])))
    for (a, b), f in singles:
        for yy in (y, y + 1):
            F.put(w, a, yy, b, 'barrel', axis=axis_of(F.d(f)))
    # slots in bay order round the room: bays 1 + 2 from the start, bays 3 + 4
    # at the end, the spare positions between them are Open (future)
    first = [s for bay in I['bays'] if bay['n'] <= 2 for s in bay['slots']]
    last = [s for bay in I['bays'] if bay['n'] >= 3 for s in bay['slots']]
    assert len(first) + len(last) <= len(pairs), 'room too small for the slots'
    for p in pairs:
        p['slot'] = None
    for p, s in zip(pairs, first):
        p['slot'] = s
    for p, s in zip(pairs[len(pairs) - len(last):], last):
        p['slot'] = s
    for p in pairs:
        s = p['slot']
        if s is None or s['frame'] == '—':
            continue
        da, db = STEP[p['f']]
        for (a, b) in p['cells']:                       # frame where the aisle is free
            if (a + da, b + db) not in ring_cells:
                F.put(w, a + da, y + SQ.BAND_UP, b + db, 'item_frame', open=True,
                      facing=F.d(OPP[p['f']]))
                p['frame_at'] = F.W(a + da, y + SQ.BAND_UP, b + db)
                break
    # inner ring: island of back-to-back double chests, aisle RING_AISLE all round
    island = None
    inner_pairs = []
    a0, a1 = 1 + RING_AISLE, A - 2 - RING_AISLE
    b0 = 1 + RING_AISLE
    b1 = b0 + INNER_DEPTH - 1
    assert b1 == B - 2 - RING_AISLE, 'inner ring does not leave a 3-wide aisle all round'
    if inner:
        island = (a0, a1, b0, b1)
        for b, f in ((b0, '-b'), (b1, '+b')):
            for a in range(a0, a1, 2):
                inner_pairs.append(dict(cells=[(a, b), (a + 1, b)], f=f, inner=True, slot=None))
        for p in inner_pairs:
            for (a, b) in p['cells']:
                F.put(w, a, y, b, 'chest', facing=F.d(p['f']))
                F.put(w, a, y + 1, b, 'barrel', axis=axis_of(F.d(p['f'])))
                F.put(w, a, y + 2, b, M['frame'])
    # golems (one in front of each copper chest) and lights
    golems = []
    for k in ('A', 'B')[:GOLEMS]:
        golems.append(F.W(cop[k], y, 2))
        F.put(w, cop[k], y, 2, 'copper_golem', facing=F.d('-b'))
    for a, b in ((2, 2), (A - 3, 2), (2, B - 3), (A - 3, B - 3)):
        F.put(w, a, y + CLEAR - 1, b, 'lantern', hanging=True)
    for p in pairs + inner_pairs:
        p['world'] = [F.W(a, y, b) for a, b in p['cells']]
    n_slots = sum(1 for p in pairs if p['slot'] is not None)
    return dict(F=F, y=y, kind=kind, n=n, copper=copper, door=(dx, y, dz), b_out=b_out,
                b_in=b_in, pairs=pairs, inner_pairs=inner_pairs, singles=singles,
                island=island, golems=golems, gaps=gaps, first=len(first), last=len(last),
                slots=n_slots, outer=len(pairs), inner=len(inner_pairs),
                inner_cap=INNER_DEPTH * ((a1 - a0 + 1) // 2),
                size=(A, B), runs=runs)


def walls(w, x0, x1, z0, z1, y0, y1, mat):
    """Four 1-thick walls of the rectangle, rows y0..y1."""
    w.fill(x0, y0, z0, x1, y1, z0, mat)
    w.fill(x0, y0, z1, x1, y1, z1, mat)
    w.fill(x0, y0, z0, x0, y1, z1, mat)
    w.fill(x1, y0, z0, x1, y1, z1, mat)


def door_with_surround(w, x_pair, y, z, facing, a_full, feature=K.FEATURE, torches=True):
    """2-wide dark oak door in a wall at z, chiseled lintel, accent-A surround."""
    for x in x_pair:
        w.remove(x, y, z)
        w.remove(x, y + 1, z)
    w.door(x_pair[0], y, z, K.DOOR, facing=facing, hinge='left')
    w.door(x_pair[1], y, z, K.DOOR, facing=facing, hinge='right')
    for x in x_pair:
        w.put(x, y + 2, z, feature)
    for x in (x_pair[0] - 1, x_pair[1] + 1):
        for yy in range(y, y + 3):
            w.put(x, yy, z, a_full)
    for x in range(x_pair[0] - 1, x_pair[1] + 2):
        w.put(x, y + 3, z, a_full)
    if torches:
        dz = -1 if facing == '-z' else 1
        for x in (x_pair[0] - 2, x_pair[1] + 2):
            w.put(x, y + 2, z + dz, 'torch', wall=('+z' if facing == '-z' else '-z'))


def window(w, x, z, f, axis, b_full):
    for yy in (f + K.WIN_UP, f + K.WIN_UP + 1):
        w.put(x, yy, z, K.GLASS, axis=axis)
    w.put(x, f + K.LINTEL_UP, z, b_full)


def furnace_column(w, x, z, y, furnace, front, out_facing):
    """Furnace at y (lit, front toward `front`), input hopper + barrel above,
    output hopper under it pointing `out_facing`."""
    w.put(x, y, z, furnace, facing=front, lit=True)
    w.put(x, y + 1, z, 'hopper', facing='-y')
    w.put(x, y + 2, z, 'barrel')
    w.put(x, y - 1, z, 'hopper', facing=out_facing)


# ================================================================ U: terrain, cellar, shell, chain
def u_ground(g, x, z):
    """Terrain top (walking level) around the U plot: a cut pad at g, the
    hillside 2 higher behind the retaining wall."""
    return g + U_CUT_BACK if z > PLOT + 2 else g


def u_terrain(w, g):
    """Cut pad: the terrace is level at g over the whole cell (ground above
    the vault's ceiling everywhere, connections 9); a 2-high retaining wall
    3 rows behind the plot holds the hillside. Soil to g-4, stone below."""
    gl = g - STOREY
    base = gl - SLAB - 1 - TER_DEPTH                    # under the stepped slab (g-9)
    for x in range(-TER_SIDE, PLOT + TER_SIDE):
        for z in range(-TER_FRONT, PLOT + TER_BACK):
            if 0 <= x < PLOT and 0 <= z < PLOT:
                w.fill(x, base, z, x, gl - SLAB - 1, z, 'stone')
                continue
            h = u_ground(g, x, z)
            w.fill(x, base, z, x, g - 5, z, 'stone')
            w.fill(x, g - 4, z, x, h - 2, z, 'dirt')
            w.put(x, h - 1, z, 'grass_block')
    zr = PLOT + 3                                       # retaining wall, slab cap
    for x in range(-TER_SIDE, PLOT + TER_SIDE):
        w.fill(x, g, zr, x, g + U_CUT_BACK - 1, zr, K.BODY)
        w.put(x, g + U_CUT_BACK, zr, K.TRIM_SLAB, half='bottom')
        for z in range(PLOT, zr):
            w.put(x, g - 1, z, 'gravel')
    for x in DOOR_X:
        for z in range(-TER_FRONT, 0):
            w.put(x, g - 1, z, 'dirt_path')


def u_cellar(w, n, button, inner):
    """The castle's golem cellar of store house n, model one room, 3 high with
    spacers (golem_house.u1_cellar): ring, slabs, vestibule stair, iron door,
    the 4 bays' wall runs, copper chests, hopper columns, deposit barrels
    (at g, item frame on the lid), golems and the optional inner spine. The
    buttons become this workshop's button, the deposit frames lie flat on
    the barrel lids and the furnace-output extras get their titles
    (U_HOLDING)."""
    P = OPTIONS[U_OPT]
    info = GH.new_u1_info()
    GH.u1_cellar(w, P, n, info, inner=inner, high=U_HIGH, spacer=U_SPACER)
    for k in ('button', 'inner'):
        p = info['door'][k]
        b = w.get(*p)
        w.put(*p, button, facing=b.get('facing'))
    for cl in info['cells']:                       # deposit frames lie flat on the barrel lids
        w.put(*cl['deposit_frame'], 'item_frame', wall='-y')     # (before the copper column)
    key = {v: k for k, v in ISLE_OF.items()}[n]
    for s_ in info['slot_list']:
        t = U_HOLDING[key].get(s_['code'])
        if t:
            s_.update(title=t[0], short=t[1], icon=t[2])
        elif s_['title'].startswith('Extra (golem-sorted'):
            s_.update(title='Extra (later / further, sorted slowly or by hand)')
    info['P'] = P
    if U_COPPER_COLUMN:
        u_copper_column(w, info, P)
        u_label_frames(w, info)
    return info


def u_label_frames(w, info):
    """Every chest's frame shows its goods (the slot's icon; empty for a
    spare one): the item frame hung on the wall side, as castlekit
    parts.storage_cellar's labelled frames, in place of golem_house's
    open frames. Each slot is marked `sort`: 'golem' (the copper column's
    bay) or 'later' (a third row or a farther chest: sorted slowly or by hand)."""
    walls = {r['bay']: r['wall'] for r in info['u1']['runs']}
    bay = {(p[0], p[2], p[1]) for p in info['copper_column']['bay']}
    for s_ in info['slot_list']:
        cells = [tuple(q) for q in s_['cells']]
        s_['sort'] = 'golem' if any((x, z, s_['level']) in bay for x, z in cells) else 'later'
        fx, fz = s_['frame_at']
        b = w.get(fx, s_['frame_y'], fz)
        if b is None or b.name != 'item_frame':
            continue                                           # the copper chest's row
        wall = walls[s_['bay']] if s_.get('ring') == 'outer' else b.get('facing')
        w.put(fx, s_['frame_y'], fz, 'item_frame', wall=wall, item=s_.get('icon'))


def u_copper_column(w, info, P, cc=None):
    """The vault rule on golem_house's cellar: take out its 4 copper chests,
    their hopper columns, golems and bays 2..4's deposit barrels (the wall,
    slab and floor they stood in made good), then fit the ONE copper column
    (blockrender.mason.copper_column): a double copper chest at the foot of
    a chest column, its golem in front, its hoppers from bay 1's old column
    top (g-1) along the ceiling and down the wall behind it. Bay 1 keeps its
    deposit barrel over the line's first hopper; every bay's record points
    at the one copper chest (the runs stay as they are: the golem sorts the
    10 chests it walks to first in the two starting rows, its bay, U_HOLDING's
    main goods; after 10 misses it wanders and tries the rest, sorted slowly)."""
    from blockrender.mason.copper_column import column, fit, golem_bay
    cc = cc or U_COPPER_COLUMN
    g, C = GH.G, GH.CELLAR
    low = C - 1 if U_HIGH == 3 else C
    vw, (vu0, vu1) = GH.U1_VEST_WALL_V, GH.U1_VEST_U
    wall_row = {C: P['wall_base'], C + GH.BAND_UP: P['frame'], C + GH.CORNICE_UP: P['trim']}
    old = 0
    for cl in info['cells']:
        w.remove(*cl['golem'])
        in_wall = cl['cu'][2] == vw and vu0 <= cl['cu'][0] <= vu1
        for x, y, z in [cl['cu']] + list(cl['col']):
            if y == g - 1:
                w.put(x, y, z, P['floor'])
            elif y == g - 2:
                w.put(x, y, z, P['slab'])
            elif in_wall:
                w.put(x, y, z, wall_row.get(y, P['wall']))
            else:
                w.remove(x, y, z)
        old += len(cl['col'])
        if cl['bay'] != 1:
            w.remove(*cl['deposit'])
            w.remove(*cl['deposit_frame'])
    line = [(x, g + y, z) for x, y, z in cc['line']]
    got = fit(w, column(cc['cells'], cc['facing'], cc.get('fed'), line=line, golems=cc.get('golems', 1)), (low, C))
    got['bay'] = golem_bay(w, got['golem'])
    fed = got['fed']
    cu = (fed[0], got['cells'][0][1], fed[1])
    for cl in info['cells']:
        one = cl['bay'] == 1
        cl.update(cu=cu, golem=got['golem'], col=list(got['chain']) if one else [],
                  deposit=cl['deposit'] if one else None, deposit_frame=cl['deposit_frame'] if one else None)
    info['copper_column'] = got
    info['hoppers'] += len(got['chain']) - old
    info['col_hoppers'] = len(got['chain'])
    info['barrels'] -= len(info['cells']) - 1
    info['deposits'] = 1
    info['copper'], info['golems'] = 1, len(got['golems'])
    return got


def u_shell(w, g, p, key, P):
    """Ground storey over the cellar: the top row of the ground slab (apron in
    front, gravel seam strips, spruce planks inside the workshop, where the
    cellar left plain floor), the workshop walls on the store-house footprint
    with its front door at x 7-8, windows, quoins, the slate gable and tie
    beams. The cellar (u_cellar) must be built first."""
    a, b = p['a'], p['b']
    v0, v1 = U_VAULT
    x0, x1 = U_BX
    z0, z1 = U_BZ
    top = g + WALL_UP
    for x in range(v0, v1 + 1):
        for z in range(v0, v1 + 1):
            if not (x0 <= x <= x1 and z0 <= z <= z1):
                w.put(x, g - 1, z, K.BASE if z < z0 else 'gravel')
            elif x in (x0, x1) or z in (z0, z1):
                w.put(x, g - 1, z, K.BODY)
            else:
                blk = w.get(x, g - 1, z)
                if blk is not None and blk.name == P['floor']:
                    w.put(x, g - 1, z, 'spruce_planks')
    walls(w, x0, x1, z0, z1, g, top, K.BODY)                    # workshop
    K.band(w, x0, x1, z0, z1, g, K.BASE)
    ridge = K.steep_gable(w, x0, x1, z0, z1, top + 1, 'x', K.BODY, eaves=ROOF_EAVES)
    for x in U_TIE_X:
        for z in range(z0 + 1, z1):
            w.put(x, top + 1, z, 'dark_oak_log', axis='z')
    for x in (x0, x1):                                          # accent A: corner quoins
        for z in (z0, z1):
            for y in range(g + 1, top + 1):
                w.put(x, y, z, a['full'])
    door_with_surround(w, DOOR_X, g, z0, '-z', a['full'])
    wins = [(x, z0, g, 'x') for x in U_SHOP_WIN_X] + \
           [(x, z1, g, 'x') for x in U_SHOP_WIN_X + DOOR_X] + \
           [(x1, z, g, 'z') for z in U_SIDE_WIN_Z]
    if key != 'portal':                                          # portal room: tall gable window
        wins += [(x0, z, g, 'z') for z in U_LEFT_WIN_Z]
    for x, z, f, ax in wins:
        window(w, x, z, f, ax, b['full'])
    return ridge


def u_stair(w, g, cellar):
    """The cellar's vestibule stair (golem_house: treads x 2..6 along z 14,
    g-6 .. g-2, landing x 7, z 14 at g): a stone-brick wall rail along z 13
    on the workshop side of the opening (bay 1's deposit barrel at x 2 is
    part of it)."""
    st = GH.U1_STAIR_V
    deposits = {cl['deposit'] for cl in cellar['cells'] if cl['deposit']}
    rail = []
    for x in range(GH.U1_STAIR_U[0], GH.U1_STAIR_U[1] + 1):
        if (x, g, st - 1) not in deposits:
            w.put(x, g, st - 1, 'stone_brick_wall')
            rail.append((x, g, st - 1))
    return dict(treads=list(cellar['stair']), landing=cellar['landing'], rail=rail,
                opening=[(x, st) for x in range(GH.U1_STAIR_U[0], GH.U1_STAIR_U[1] + 1)])


def u_chain(w, g, furnace, cellar, key):
    """Bank of 4 furnaces along the left wall (x 3, z 9..12, fronts +x):
    input barrel g+2 -> hopper DOWN g+1 -> furnace g; fuel barrel g+1 on a
    side hopper (x 2, g) into the back. Output hoppers in the top row of the
    floor slab (g-1) run +z to z 13, where 1 hand-over hopper points -x into
    the top of bay 1's hopper column (x 2, z 13) -> copper chest H1. Portal
    room: a portal drop-off barrel on a hopper into the line. The 4 deposit
    barrels (one over each bay's column) are the other drop-offs."""
    cells = cellar['cells']
    top = cells[U_FEED_BAY - 1]['col'][0]
    hx, hz = U_HANDOVER
    assert top == (hx - 1, g - 1, hz), (top, U_HANDOVER)
    x = U_BANK_X
    for z in U_BANK_Z:
        furnace_column(w, x, z, g, furnace, '+x', '+z')
        w.put(U_FUEL_X, g, z, 'hopper', facing='+x')         # fuel into the back
        w.put(U_FUEL_X, g + 1, z, 'barrel')
    w.put(hx, g - 1, hz, 'hopper', facing='-x')
    sources = [(f'{furnace.replace("_", " ")} z {z}', (x, g, z), U_FEED_BAY) for z in U_BANK_Z]
    portal_drop = None
    if key == 'portal':
        px, pz = U_PORTAL_DROP
        w.put(px, g, pz, 'barrel')
        w.put(px, g - 1, pz, 'hopper', facing='-x')
        portal_drop = (px, g, pz)
        sources.append(('portal drop-off', portal_drop, U_FEED_BAY))
    for cl in cells:
        if cl['deposit']:
            sources.append((f'deposit barrel {cl["name"]}', cl['deposit'], cl['bay']))
    return dict(sources=sources, handover=(hx, g - 1, hz), portal_drop=portal_drop,
                line=[(x, g - 1, z) for z in U_BANK_Z])


def u_lights(w, g):
    for x in U_TIE_X:
        for z in (8, 12):
            w.put(x, g + WALL_UP, z, 'lantern', hanging=True)


# ================================================================ S: terrain, shell, chain
def s_ground(g, x, z):
    if z <= S_BZ[1] + 2:
        return g
    return g + min(STOREY, 2 * (z - S_BZ[1] - 2))


def s_terrain(w, g):
    base = g - SLAB - TER_DEPTH
    for x in range(-TER_SIDE, S_W + TER_SIDE):
        for z in range(-TER_FRONT, PLOT + TER_BACK):
            if S_BX[0] <= x <= S_BX[1] and S_BZ[0] <= z <= S_BZ[1]:
                w.fill(x, base, z, x, g - SLAB - 1, z, 'dirt')
                continue
            h = s_ground(g, x, z)
            w.fill(x, base, z, x, h - 2, z, 'dirt')
            w.put(x, h - 1, z, 'grass_block')
    for x in range(S_BX[0], S_BX[1] + 1):
        for z in range(0, S_BZ[0]):
            w.put(x, g - 1, z, K.BASE)
    for x in DOOR_X:
        for z in range(-TER_FRONT, 0):
            w.put(x, g - 1, z, 'dirt_path')
    for x in (0, S_W - 1):                                # seam strips
        for z in range(0, PLOT):
            w.put(x, g - 1, z, 'gravel')
    for x in range(-TER_SIDE, S_W + TER_SIDE):            # path along the back, under the bank
        for z in (S_BZ[1] + 1, S_BZ[1] + 2):
            w.put(x, g - 1, z, 'gravel')


def s_shell(w, g, p, key):
    a, b = p['a'], p['b']
    x0, x1 = S_BX
    z0, z1 = S_BZ
    top = g + WALL_UP
    cx = S_ROOMWALL_X
    w.fill(x0, g - SLAB, z0, x1, g - 1, z1, K.BODY)
    w.fill(x0 + 1, g - 1, z0 + 1, cx - 1, g - 1, z1 - 1, 'spruce_planks')
    walls(w, x0, x1, z0, z1, g, top, K.BODY)
    K.band(w, x0, x1, z0, z1, g, K.BASE)
    ridge = K.steep_gable(w, x0, x1, z0, z1, top + 1, 'x', K.BODY, eaves=ROOF_EAVES)
    w.fill(cx + 1, g + S_CEIL, z0 + 1, x1 - 1, g + S_CEIL + 1, z1 - 1, K.BODY)
    for x in S_TIE_X:
        for z in range(z0 + 1, z1):
            w.put(x, top + 1, z, 'dark_oak_log', axis='z')
    for x in (x0, x1):                                    # accent A: corner quoins g+1 .. g+3
        for z in (z0, z1):
            for y in range(g + 1, top + 1):
                w.put(x, y, z, a['full'])
    door_with_surround(w, DOOR_X, g, z0, '-z', a['full'])
    wins = [(x, z0, g, 'x') for x in S_SHOP_WIN_X] + [(x, z1, g, 'x') for x in S_BACK_WIN_X]
    if key != 'portal':
        wins += [(x0, z, g, 'z') for z in S_SIDE_WIN_Z]
    for x, z, f, ax in wins:
        window(w, x, z, f, ax, b['full'])
    return ridge


def s_chain(w, g, furnace):
    """Bank of 4 furnaces at g+1 against the cell wall: input barrel g+3 ->
    hopper g+2 -> furnace g+1 -> output hopper at g; the output line runs +z
    to z 11, whose hopper points +x through the wall into copper chest A.
    Fuel: barrel g+3 + feed hopper g+2 beside the bank -> fuel line in the
    wall (g+2) -> side hoppers in the wall (g+1) into the furnace backs.
    Drop-off A: barrel at g+1 on a hopper into the line. Drop-off B: barrel
    at g+1 on a hopper pointing +x into copper chest B."""
    x, cx = S_BANK_X, S_ROOMWALL_X
    za = S_COPPER_Z['A']                                  # 11: copper chest A
    zb = S_COPPER_Z['B']                                  # 6: copper chest B
    for z in S_BANK_Z:
        w.put(x, g + 1, z, furnace, facing='-x', lit=True)
        w.put(x, g + 2, z, 'hopper', facing='-y')
        w.put(x, g + 3, z, 'barrel')
        w.put(x, g, z, 'hopper', facing='+x' if z == za else '+z')
        w.put(cx, g + 1, z, 'hopper', facing='-x')          # fuel: into the furnace back
    for z in range(S_FUEL_FEED_Z, max(S_BANK_Z) + 1):       # fuel line in the wall
        w.put(cx, g + 2, z, 'hopper', facing='-y' if z == max(S_BANK_Z) else '+z')
    w.put(x, g + 3, S_FUEL_FEED_Z, 'barrel')
    w.put(x, g + 2, S_FUEL_FEED_Z, 'hopper', facing='+x')
    w.put(x, g + 1, S_DROP_A_Z, 'barrel')
    w.put(x, g, S_DROP_A_Z, 'hopper', facing='-z')
    w.put(x, g + 1, zb, 'barrel')
    w.put(x, g, zb, 'hopper', facing='+x')
    for z in (S_DROP_A_Z, zb):                              # item frame over each drop-off
        w.put(x, g + 2, z, 'item_frame', open=True, facing='+x')
    sources = [(f'furnace z {z}', (x, g + 1, z)) for z in S_BANK_Z] + \
              [('drop-off A', (x, g + 1, S_DROP_A_Z)), ('drop-off B', (x, g + 1, zb))]
    return dict(sources=sources, fuel=(x, g + 3, S_FUEL_FEED_Z))


def s_lights(w, g):
    for x in S_TIE_X:
        for z in (6, 11):
            w.put(x, g + WALL_UP, z, 'lantern', hanging=True)


# ================================================================ workshops (fittings + exterior)
def portal_room(w, g, kind, ridge):
    """Nether portal (4 x 5 obsidian frame, bottom row in the floor slab),
    blackstone thresholds, netherite corner; outside: a tall gable window with
    a blackstone surround and crying-obsidian keystone, blackstone quoins."""
    if kind == 'U':                    # ESTIMATE: portal x 5..8 at z 11, its back exit (z 12)
        px, pz, wall_x, rx = (5, 8), 11, U_BX[0], 13    # beside the portal drop-off (x 4, z 12)
        smith = [(rx, 8, 'smithing_table'), (rx, 9, 'crafting_table'), (rx, 10, 'barrel')]
        stand, bench = (13, 13), [(11, 14), (12, 14)]
        gz = (5, 6)
        bx, bz = U_BX, U_BZ
    else:
        px, pz, wall_x, rx = (4, 7), 10, S_BX[0], 2
        smith = [(rx, 4, 'smithing_table'), (rx, 5, 'crafting_table'), (rx, 6, 'barrel')]
        stand, bench = (13, 13), [(14, 14), (15, 14)]
        gz = (8, 9)
        bx, bz = S_BX, S_BZ
    for x in range(px[0], px[1] + 1):
        for y in range(g - 1, g + CLEAR):
            edge = x in px or y in (g - 1, g + CLEAR - 1)
            w.put(x, y, pz, 'obsidian' if edge else 'nether_portal', axis='x')
    for x in range(px[0], px[1] + 1):
        for z in (pz - 1, pz + 1):
            w.put(x, g - 1, z, 'polished_blackstone_bricks')
    for x, z, n in smith:
        w.put(x, g, z, n)
    w.put(smith[-1][0], g + 1, smith[-1][1], 'barrel')
    w.put(stand[0], g, stand[1], 'armor_stand', facing='-z' if kind == 'S' else '-x')
    for x, z in bench:
        w.put(x, g, z, 'polished_blackstone_stairs', facing='+z')
    # tall gable window in the left wall, blackstone surround, crying obsidian keystone
    for z in gz:
        for y in range(g + 1, g + GABLE_WIN_H + 1):
            w.put(wall_x, y, z, K.GLASS, axis='z')
    for z in (gz[0] - 1, gz[1] + 1):
        for y in range(g + 1, g + GABLE_WIN_H + 1):
            w.put(wall_x, y, z, 'polished_blackstone_bricks')
    for z in range(gz[0] - 1, gz[1] + 2):
        w.put(wall_x, g, z, 'polished_blackstone_bricks')
        w.put(wall_x, g + GABLE_WIN_H + 1, z, 'polished_blackstone_bricks')
    w.put(wall_x, g + GABLE_WIN_H + 2, gz[0], 'crying_obsidian')
    w.put(wall_x, g + GABLE_WIN_H + 2, gz[1], 'crying_obsidian')
    for x in bx:                                          # blackstone quoins on the workshop storey
        for z in bz:
            for y in range(g, g + WALL_UP + 1):
                w.put(x, y, z, 'polished_blackstone_bricks' if (y - g) % 2 == 0 else
                      'blackstone')
    return dict(portal=((px[0] + px[1]) / 2 + .5, g + 1.5, pz + .5),
                frame=(px[0] + .5, g + 2.5, pz + .5),
                threshold=(px[0] + 1.5, g, pz - .5),
                smith=(smith[0][0] + .5, g + 1, smith[0][1] + .5),
                craft=(smith[1][0] + .5, g + 1, smith[1][1] + .5),
                barrels=(smith[2][0] + .5, g + 2, smith[2][1] + .5),
                stand=(stand[0] + .5, g + 1.2, stand[1] + .5),
                bench=(bench[0][0] + 1, g + .5, bench[0][1] + .5),
                gable=(wall_x, g + 4.5, gz[0] + 1.0),
                keystone=(wall_x, g + GABLE_WIN_H + 2.5, gz[0] + 1.0))


def stonemason(w, g, kind, ridge):
    """Two stonecutters, a crafting table and stock barrels inside; outside:
    a stone-yard lean-to on the front apron with a third stonecutter and
    block piles."""
    if kind == 'U':
        rx, zs = 13, (8, 9, 10, 11)
        bench, stock = [(8, 8), (9, 8)], [(12, 14), (13, 14)]
        ay, x0 = g, LEANTO_X[0]
    else:
        rx, zs = 2, (5, 6, 7, 8)
        bench, stock = [(8, 9), (9, 9)], [(2, 13), (3, 13)]
        ay, x0 = g, LEANTO_X[0]
    w.put(rx, g, zs[0], 'stonecutter', axis='z')
    w.put(rx, g, zs[1], 'crafting_table')
    w.put(rx, g, zs[2], 'stonecutter', axis='z')
    w.put(rx, g, zs[3], 'barrel')
    w.put(rx, g + 1, zs[3], 'barrel')
    for x, z in bench:
        w.put(x, g, z, K.TRIM_SLAB, half='top')
    for x, z in stock:
        w.put(x, g, z, 'barrel')
    # stone-yard lean-to on the apron (z 0..1), against the front wall
    x1 = LEANTO_X[1]
    for x in (x0, x1):
        for y in range(ay, ay + 3):
            w.put(x, y, 0, K.TRIM_WALL)
    for x in range(x0 - 0, x1 + 1):
        for z in (0, 1):
            w.put(x, ay + 3, z, K.TRIM_SLAB, half='bottom')
    w.put(x0 + 1, ay, 1, 'stonecutter', axis='x')
    for x, z, n, h in ((x1 - 1, 1, 'cobblestone', 2), (x1, 1, 'cobblestone', 1),
                       (x1 - 1, 0, 'stone', 1), (x0 + 1, 0, 'cobbled_deepslate', 2),
                       (x0 + 2, 0, 'andesite', 1)):
        for y in range(ay, ay + h):
            w.put(x, y, z, n)
    return dict(cutter=(rx + .5, g + .8, zs[0] + .5), craft=(rx + .5, g + 1, zs[1] + .5),
                cutter2=(rx + .5, g + .8, zs[2] + .5), stock_r=(rx + .5, g + 2, zs[3] + .5),
                bench=(bench[0][0] + 1, g + 1, bench[0][1] + .5),
                stock=(stock[0][0] + 1, g + 1, stock[0][1] + .5),
                leanto=(x0 + 2, ay + 3.5, 0.5), yard_cutter=(x0 + 1.5, ay + .8, 1.5),
                piles=(x1 - .5, ay + 1.5, 1.0))


def blacksmith(w, g, kind, ridge):
    """Anvil, smithing table, grindstone, crafting table, quench cauldron,
    armour stand; a smoke hood over the blast furnaces and a 2 x 2 chimney
    stack through the roof."""
    if kind == 'U':
        rx, zs = 13, (8, 9, 10, 11)
        cauldron, stand, barrel = (6, 10), (13, 14), (12, 14)
        hood = [(U_BANK_X + 1, z) for z in U_BANK_Z]
        hood_solid = [(x, z) for x in (U_FUEL_X, U_BANK_X) for z in U_BANK_Z]
        stack = [(x, z) for x in (U_FUEL_X, U_BANK_X) for z in U_BANK_Z[1:3]]
        hood_f = '-x'
    else:
        rx, zs = 2, (5, 6, 7, 8)
        cauldron, stand, barrel = (9, 9), (13, 13), (14, 13)
        hood = [(S_BANK_X - 1, z) for z in range(S_FUEL_FEED_Z, S_DROP_A_Z + 1)]
        hood_solid = []                                     # the input barrels fill g+3
        stack = [(x, z) for x in (S_BANK_X - 1, S_BANK_X) for z in (9, 10)]
        hood_f = '+x'
    w.put(rx, g, zs[0], 'anvil', axis='z')
    w.put(rx, g, zs[1], 'smithing_table')
    w.put(rx, g, zs[2], 'grindstone', axis='z')
    w.put(rx, g, zs[3], 'crafting_table')
    w.put(*(cauldron[0], g, cauldron[1]), 'cauldron', level=3, fill='water')
    w.put(stand[0], g, stand[1], 'armor_stand', facing='-x' if kind == 'U' else '-z')
    w.put(barrel[0], g, barrel[1], 'barrel')
    hy = g + WALL_UP
    for x, z in hood:
        w.put(x, hy, z, STAIRS_TRIM, facing=hood_f, half='top')
    for x, z in hood_solid:
        w.put(x, hy, z, K.BASE)
    for x, z in stack:                                     # chimney: from the hood to above the ridge
        for y in range(hy + 1, ridge + CHIMNEY + 1):
            w.put(x, y, z, K.BASE)
    for x, z in stack:
        w.put(x, ridge + CHIMNEY + 1, z, K.TRIM_WALL)
    sx = sum(x for x, _ in stack) / 4 + .5
    sz = sum(z for _, z in stack) / 4 + .5
    return dict(anvil=(rx + .5, g + .9, zs[0] + .5), smith=(rx + .5, g + 1, zs[1] + .5),
                grind=(rx + .5, g + .9, zs[2] + .5), craft=(rx + .5, g + 1, zs[3] + .5),
                quench=(cauldron[0] + .5, g + .9, cauldron[1] + .5),
                stand=(stand[0] + .5, g + 1.2, stand[1] + .5),
                hood=(hood[2][0] + .5, hy + .5, hood[2][1] + .5),
                chimney=(sx, ridge + CHIMNEY, sz))


# ================================================================ variants
VARIANTS = {
    'portal': dict(
        title='Portal room', vault='nether vault (store house 7)', colourway='dark',
        furnace='furnace', room=portal_room, button='polished_blackstone_button',
        bank='4 furnaces -> copper chest A (bays 7.1 + 7.2): 2 netherrack > nether brick (7.1.2), '
             'nether quartz ore > quartz (7.2.1), basalt > smooth basalt (7.1.3)',
        drop_a='nether loot by the portal (netherrack, blackstone, quartz, glowstone, soul sand)',
        drop_b='mob drops and end loot that belong in 7.3 / 7.4',
        u_bank='4 furnaces -> H1 (bay 7.1 Nether): netherrack > nether brick (7.1.2), basalt > '
               'smooth basalt (7.1.3), nether quartz ore > quartz (7.2.1, lands in extra 7.1.5)',
        u_deposits={1: 'netherrack, blackstone, basalt, soul sand, magma (+ the bank and the '
                       'portal drop-off)',
                    2: 'quartz, glowstone, obsidian, end stone, purpur, chorus',
                    3: 'mob drops (rotten flesh, bones, string, blaze rods ...)',
                    4: 'open: future nether / end loot'}),
    'stone': dict(
        title='Stonemason', vault='stone vault (store house 2)', colourway='light',
        furnace='furnace', room=stonemason, button='stone_button',
        bank='4 furnaces -> copper chest A (bays 2.1 + 2.2): 2 cobble > stone (2.1.2), stone > smooth '
             'stone (2.1.2), cobbled deepslate > deepslate (2.2.2)',
        drop_a='stone bricks from the stonecutters, cobble, deepslate, tuff',
        drop_b='granite, diorite, andesite (2.3 / 2.4)',
        u_bank='4 furnaces -> H1 (bay 2.1 Stone): cobble > stone, stone > smooth stone (2.1.2), '
               'cobbled deepslate > deepslate (2.2.2, lands in extra 2.1.5)',
        u_deposits={1: 'cobblestone, stone, stone bricks from the stonecutters (+ the bank)',
                    2: 'cobbled deepslate, deepslate, tuff, calcite, dripstone',
                    3: 'granite, andesite, diorite',
                    4: 'overflow: extra granite, diorite and andesite'}),
    'ore': dict(
        title='Blacksmith', vault='ore vault (store house 1)', colourway='dark',
        furnace='blast_furnace', room=blacksmith, button='stone_button',
        bank='4 blast furnaces -> copper chest A (bays 1.1 + 1.2): raw iron > iron (1.1.2), raw gold > '
             'gold (1.1.4), raw copper > copper (1.2.3), ancient debris > netherite scrap (1.1.1)',
        drop_a='gems and metal blocks (diamonds, emeralds, lapis, copper blocks)',
        drop_b='redstone, hoppers, spare raw ore and gold (1.3 / 1.4)',
        u_bank='4 blast furnaces -> H1 (bay 1.1 Metals & Gems): raw iron > iron (1.1.2), raw gold > '
               'gold (1.1.4), ancient debris > netherite scrap (1.1.1), raw copper > copper '
               '(extra 1.1.5, "copper ingots from the forge")',
        u_deposits={1: 'iron, gold, diamonds, emeralds, lapis, netherite (+ the blast furnaces)',
                    2: 'copper blocks, waxed and decorative copper',
                    3: 'redstone, hoppers, chests, TNT',
                    4: 'overflow: spare raw ore and gold'}),
}


def build(key, kind, g, inner=None):
    """Build one design: key in VARIANTS, kind 'U' or 'S'. Returns (world, info).
    inner: the optional inner ring / spine (default U_INNER / INNER_RING)."""
    v = VARIANTS[key]
    p = K.PALETTES[v['colourway']]
    n = ISLE_OF[key]
    w = World()
    if kind == 'U':
        assert g == U_G, 'U is built at golem_house.G'
        inner = U_INNER if inner is None else inner
        gl = g - STOREY
        u_terrain(w, g)
        vault = u_cellar(w, n, v['button'], inner)
        ridge = u_shell(w, g, p, key, vault['P'])
        st = u_stair(w, g, vault)
        chain = u_chain(w, g, v['furnace'], vault, key)
        u_lights(w, g)
        vault_y = gl
    else:
        inner = INNER_RING if inner is None else inner
        s_terrain(w, g)
        ridge = s_shell(w, g, p, key)
        vault = golem_room(w, 'S', n, g, v['button'], inner)
        st = None
        chain = s_chain(w, g, v['furnace'])
        s_lights(w, g)
        vault_y = g
    room = v['room'](w, g, kind, ridge)
    K.weather(w)
    return w, dict(key=key, kind=kind, g=g, vault_y=vault_y, ridge=ridge, vault=vault,
                   stair=st, chain=chain, room=room, palette=p, variant=v, isle=n,
                   accent=ACCENT_BLOCKS[n - 1], inner_ring=inner)


# ================================================================ checks
DIRV = {'-y': (0, -1, 0), 'down': (0, -1, 0), '+x': (1, 0, 0), '-x': (-1, 0, 0),
        '+z': (0, 0, 1), '-z': (0, 0, -1)}


def follow(w, start):
    """From a hopper, follow the item path to the first block that is not a
    hopper. Returns (hops, block, pos)."""
    pos, hops = start, 0
    for _ in range(40):
        b = w.get(*pos)
        if b is None or b.name != 'hopper':
            return hops, b, pos
        d = DIRV[b.get('facing', '-y')]
        pos = (pos[0] + d[0], pos[1] + d[1], pos[2] + d[2])
        hops += 1
    return hops, None, pos


def room_box(info):
    """(x0, x1, z0, z1) of the S golem room including its room wall."""
    return S_ROOMWALL_X, S_ROOM_X[1], S_ROOM_Z[0], S_ROOM_Z[1]


STONE_LIKE = ('stone', 'cobble', 'mossy', 'cracked', 'polished', 'deepslate', 'smooth',
              'chiseled', 'andesite', 'tuff', 'calcite')


def solid_stone(b):
    return b is not None and b.name.startswith(STONE_LIKE) and not b.name.endswith(
        ('_stairs', '_slab', '_wall', '_button'))


def furnace_ok(w, s):
    """Input (barrel on a hopper DOWN into the top) and fuel (side hopper
    into the back) of the furnace at s. Returns (ok_in, ok_fuel)."""
    fb = w.get(*s)
    inp, top = w.get(s[0], s[1] + 1, s[2]), w.get(s[0], s[1] + 2, s[2])
    ok_in = fb is not None and fb.name in ('furnace', 'blast_furnace') and \
        inp is not None and inp.name == 'hopper' and inp.get('facing') == '-y' and \
        top is not None and top.name == 'barrel'
    if fb is None:
        return False, False, s
    f = DIRV[fb.get('facing')]
    fp = (s[0] - f[0], s[1], s[2] - f[2])                    # the cell behind the furnace
    fh = w.get(*fp)
    ok_fuel = fh is not None and fh.name == 'hopper' and fh.get('facing') == fb.get('facing')
    return ok_in, ok_fuel, fp


def check_u(w, info):
    """U: every chain ends in the right bay's copper chest, furnace input and
    fuel, every hopper leads into a copper chest or a furnace, the iron door
    and buttons, the room (chest count, a frame per chest, sunken strip,
    golem by each copper chest), no plain or copper chest outside the cellar
    room, stair headroom, the sealed perimeter, ceiling openings."""
    lines, bad = [], []
    g = info['g']
    C = g - STOREY
    R = info['vault']
    cells = {cl['bay']: cl for cl in R['cells']}
    for name, s, bay in info['chain']['sources']:
        start = (s[0], s[1] - 1, s[2])
        hops, b, pos = follow(w, start)
        ok = b is not None and b.name == 'copper_chest' and pos == cells[bay]['cu']
        extra = ''
        if 'furnace' in name:
            ok_in, ok_fuel, fp = furnace_ok(w, s)
            above = w.get(fp[0], fp[1] + 1, fp[2])
            ok_fuel = ok_fuel and above is not None and above.name == 'barrel'
            extra = f', input {"OK" if ok_in else "FAIL"}, fuel {"OK" if ok_fuel else "FAIL"}'
            ok = ok and ok_in and ok_fuel
        lines.append(f'  {name}: {hops} hoppers to copper chest H{bay} ({cells[bay]["name"]}) '
                     f'{"OK" if ok else "FAIL"}{extra}')
        if not ok:
            bad.append(name)
    stray_h = []                                            # every hopper leads somewhere useful
    for p, b in w.items():
        if b.name == 'hopper':
            _, end, _ = follow(w, p)
            if end is None or end.name not in ('copper_chest', 'furnace', 'blast_furnace'):
                stray_h.append(p)
    lines.append(f'  hopper facings: every hopper ends in a copper chest or a furnace '
                 f'{"OK" if not stray_h else "FAIL " + str(stray_h[:4])}')
    if stray_h:
        bad.append('hopper facings')
    D = R['door']
    d, bo, bi = w.get(*D['door']), w.get(*D['button']), w.get(*D['inner'])
    ok = d is not None and d.name == 'iron_door' and bo is not None and 'button' in bo.name \
        and bi is not None and 'button' in bi.name
    lines.append(f'  iron door + button each side {"OK" if ok else "FAIL"}')
    if not ok:
        bad.append('door')
    u1 = R['u1']
    n_chest = sum(1 for p, b in w.items() if b.name == 'chest')
    n_frames = sum(1 for (x, y, z), b in w.items() if b.name == 'item_frame' and y < g - 1)
    outer = R['slots'] - R['inner']
    per = [cells[b]['targets'] for b in (1, 2, 3, 4)]
    walk = (None, 'item_frame', 'copper_golem')              # frames hang on the strip's riser
    strip_ok = all((w.get(u, C - 1, v).name if w.get(u, C - 1, v) else None) in walk or
                   (u, v) in u1['steps'] for u, v in u1['strip']) \
        and all(solid_stone(w.get(u, C - 2, v)) for u, v in u1['strip'])
    golem_ok = all(w.get(*cl['golem']) is not None and w.get(*cl['golem']).name == 'copper_golem'
                   and w.get(*cl['cu']).name == 'copper_chest' for cl in R['cells'])
    one = bool(R.get('copper_column'))
    n_cu = 1 if one else 4
    n_g = len(R['copper_column']['golems']) if one else 4     # a busy vault: 2 golems at its one chest
    golem_ok = golem_ok and (not one or all(w.get(*p) is not None and w.get(*p).name == 'copper_golem'
                                            for p in R['copper_column']['golems']))
    lost = 1 if one else 0                                   # the copper chest takes a double chest
    n_fr = sum(1 for (x, y, z), b in w.items() if b.name == 'item_frame' and y < g - 1)
    ok = n_chest == 2 * (R['chests'] - lost) and n_fr == R['frames'] - lost and R['frames'] == R['chests'] \
        and strip_ok and golem_ok and R['copper'] == n_cu and R['golems'] == n_g
    lines.append(f'  golem room (one room, {u1["high"]} high, spacers {u1["spacer"]}): '
                 f'{outer} double chests round the walls (per bay {" / ".join(map(str, per))}), '
                 f'inner spine {R["inner"]}, total {R["slots"]}; {len(u1["pillars"])} pillar '
                 f'cells; frames {n_frames}; sunken strip {len(u1["strip"])} cells '
                 f'{"OK" if strip_ok else "FAIL"}; {n_cu} copper chest{"s" if n_cu > 1 else ""} + '
                 f'{n_g} golem{"s" if n_g > 1 else ""} '
                 f'{"OK" if golem_ok else "FAIL"}  {"OK" if ok else "FAIL"}')
    if not ok:
        bad.append('room')
    if one:                                                  # the golem bay: labelled, in reach
        cc = R['copper_column']
        slots = {(tuple(c), s['level']): s for s in R['slot_list'] for c in s['cells']}
        got = [slots.get(((p[0], p[2]), p[1])) for p in cc['bay']]
        from blockrender.mason.copper_column import later_row
        top = [p for p in cc['bay'] if later_row(w, p)]
        ok = len(got) == 10 and all(s and s.get('icon') for s in got) and not top and all(
            w.get(*s['frame_at'][:1], s['frame_y'], s['frame_at'][1]).get('item') == s['icon'] for s in got)
        if R['inner']:
            lines.append(f'  golem bay: {len(got)} double chests, every one labelled with its goods '
                         f'({", ".join(s["short"] for s in got if s)}), none a third row '
                         f'{"OK" if ok else "FAIL"}')
            if not ok:
                bad.append('bay')
        else:                                                # the design has the spine (U_INNER)
            lines.append(f'  note: without the inner spine the golem bay is '
                         f'{", ".join(s["short"] for s in got if s)}: relabel it before building so')
    over = [p for p in per if p > GOLEM_CHESTS_PER_TRIP]
    if over:
        lines.append(f'  note: a bay has {max(over)} double chests > ~{GOLEM_CHESTS_PER_TRIP} '
                     'per golem trip (RESEARCH)')
    v0, v1 = U_VAULT

    def inside(p):
        return v0 < p[0] < v1 and v0 < p[2] < v1 and C - 1 <= p[1] < C + CLEAR
    stray = [(p, b.name) for p, b in w.items() if b.name in ('chest', 'copper_chest')
             and not inside(p)]
    in_room = [p for p, b in w.items() if b.name in ('chest', 'copper_chest') and inside(p)]
    rows = (min(p[1] for p in in_room) - C, max(p[1] for p in in_room) - C)
    span = max(max(p[0] for p in in_room) - min(p[0] for p in in_room),
               max(p[2] for p in in_room) - min(p[2] for p in in_room))
    ok = not stray and rows[1] - rows[0] < GOLEM_RANGE_UP and span < GOLEM_RANGE_XZ
    lines.append(f'  golem isolation: plain/copper chests outside the cellar room: {len(stray)} '
                 f'(the workshop has barrels only); room chests on rows g{rows[0] - STOREY:+d}..'
                 f'g{rows[1] - STOREY:+d}, {span + 1} across  {"OK" if ok else "FAIL " + str(stray[:3])}')
    if not ok:
        bad.append('isolation')
    hb = [(x, y + k, z) for x, y, z in info['stair']['treads'] for k in (1, 2)
          if w.get(x, y + k, z) is not None]
    lx, ly, lz = info['stair']['landing']
    hb += [(lx, y, lz) for y in (ly, ly + 1) if w.get(lx, y, lz) is not None]
    lines.append(f'  stair: {len(info["stair"]["treads"])} treads x 2..6 along z 14, landing '
                 f'({lx}, {lz}) at g, headroom {"OK" if not hb else "BLOCKED " + str(hb)}')
    if hb:
        bad.append('stair')
    gaps = []                                               # ring C-3 .. g-2, floor under all
    line = set(R['copper_column']['chain']) if one else set()   # the copper line comes down the ring
    for x in range(v0, v1 + 1):
        for z in range(v0, v1 + 1):
            if x in U_VAULT or z in U_VAULT:
                for y in range(C - 3, g - 1):
                    if not solid_stone(w.get(x, y, z)) and (x, y, z) not in line:
                        gaps.append((x, y, z))
            elif not solid_stone(w.get(x, C - 2, z)) or not (
                    solid_stone(w.get(x, C - 3, z)) or solid_stone(w.get(x, C - 1, z)) or
                    w.get(x, C - 1, z) is not None):
                gaps.append((x, C - 2, z))
    lines.append(f'  perimeter wall (g-9 .. g-2) + floor slab (stepped under the strip)'
                 f'{", the copper line down it at x 0, z 10" if one else ""}: '
                 f'{"sealed OK" if not gaps else "GAPS " + str(gaps[:4])}')
    if gaps:
        bad.append('perimeter')
    cols = {(p[0], p[2]) for cl in R['cells'] for p in cl['col']}
    opening = set(info['stair']['opening'])
    holes = [(x, z) for x in range(v0 + 1, v1) for z in range(v0 + 1, v1)
             if not solid_stone(w.get(x, g - 2, z)) and (x, z) not in cols | opening]
    lines.append(f'  ceiling slab g-2: openings only the {"copper column line" if one else "4 hopper columns"} '
                 f'and the stair '
                 f'{"OK" if not holes else "FAIL " + str(holes[:4])}')
    if holes:
        bad.append('ceiling')
    n_h = sum(1 for _, b in w.items() if b.name == 'hopper')
    lines.append(f'  hoppers: {n_h} ({R["col_hoppers"]} in the '
                 f'{"copper column" if one else "4 columns"})')
    info['hoppers'] = n_h
    return lines, bad


def check(w, info):
    return check_u(w, info) if info['kind'] == 'U' else check_s(w, info)


def check_s(w, info):
    """S: hopper chains, room contents, golem isolation, door and buttons.
    Returns (lines, bad)."""
    lines, bad = [], []
    g, kind = info['g'], info['kind']
    R = info['vault']
    for name, s in info['chain']['sources']:
        target = 'B' if name.endswith('B') else 'A'
        hops, b, pos = follow(w, (s[0], s[1] - 1, s[2]))
        ok = b is not None and b.name == 'copper_chest' and pos == R['copper'][target]
        extra = ''
        if name.startswith('furnace'):
            fb = w.get(*s)
            inp, top = w.get(s[0], s[1] + 1, s[2]), w.get(s[0], s[1] + 2, s[2])
            ok_in = fb is not None and fb.name in ('furnace', 'blast_furnace') and \
                inp is not None and inp.name == 'hopper' and inp.get('facing') == '-y' and \
                top is not None and top.name == 'barrel'
            back = {'-z': (0, 0, 1), '-x': (1, 0, 0)}[fb.get('facing')]
            fp = (s[0] + back[0], s[1], s[2] + back[2])
            fh = w.get(*fp)
            want = {(0, 0, 1): '-z', (1, 0, 0): '-x'}[back]
            ok_fuel = fh is not None and fh.name == 'hopper' and fh.get('facing') == want
            above = w.get(fp[0], fp[1] + 1, fp[2])
            if kind == 'U':
                ok_fuel = ok_fuel and above is not None and above.name == 'barrel'
            else:                                           # fed by the fuel line above it
                ok_fuel = ok_fuel and above is not None and above.name == 'hopper'
            extra = f', input {"OK" if ok_in else "FAIL"}, fuel {"OK" if ok_fuel else "FAIL"}'
            ok = ok and ok_in and ok_fuel
        lines.append(f'  {name}: {hops} hoppers to copper chest {target} '
                     f'{"OK" if ok else "FAIL"}{extra}')
        if not ok:
            bad.append(name)
    # room: door + buttons, chests, slots, frames, golem access to the copper chests
    d = w.get(*R['door'])
    bo, bi = w.get(*R['b_out']), w.get(*R['b_in'])
    ok = d is not None and d.name == 'iron_door' and bo is not None and 'button' in bo.name \
        and bi is not None and 'button' in bi.name
    lines.append(f'  iron door + button each side {"OK" if ok else "FAIL"}')
    if not ok:
        bad.append('door')
    want_slots = R['first'] + R['last']
    n_chest = sum(1 for p, b in w.items() if b.name == 'chest')
    pair_ok = all(w.get(*c) is not None and w.get(*c).name == 'chest'
                  for p in R['pairs'] + R['inner_pairs'] for c in p['world'])
    frames_ok = all('frame_at' in p for p in R['pairs']
                    if p['slot'] is not None and p['slot']['frame'] != '—')
    F, y = R['F'], R['y']
    front_free = all(w.get(*F.W(F.a_of(c[0] if kind == 'U' else c[2]), y, 0)) is None
                     for c in R['copper'].values())
    ok = pair_ok and frames_ok and front_free and R['slots'] == want_slots and \
        n_chest == 2 * (R['outer'] + R['inner'])
    A, B = R['size']
    lines.append(f'  golem room {A} x {B}: outer ring {R["outer"]} double chests '
                 f'({R["slots"]} slots + {R["outer"] - R["slots"]} open), inner ring '
                 f'{R["inner"]}, total {R["outer"] + R["inner"]}; {len(R["singles"])} barrel '
                 f'stacks; frames {"OK" if frames_ok else "MISSING"}; copper chests reachable '
                 f'from inside {"OK" if front_free else "BLOCKED"}  {"OK" if ok else "FAIL"}')
    if not ok:
        bad.append('room')
    tot = R['outer'] + R['inner']
    if tot > GOLEM_CHESTS_PER_TRIP:
        lines.append(f'  note: {tot} double chests > ~{GOLEM_CHESTS_PER_TRIP} chests per golem '
                     'trip (RESEARCH): see the golem-range notes')
    # golem isolation: no plain or copper chest outside the room (and its wall)
    x0, x1, z0, z1 = room_box(info)
    vy = info['vault_y']

    def inside(p):
        return x0 <= p[0] <= x1 and z0 <= p[2] <= z1 and vy <= p[1] < vy + CLEAR
    stray = [(p, b.name) for p, b in w.items() if b.name in ('chest', 'copper_chest')
             and not inside(p)]
    in_room = [p for p, b in w.items() if b.name in ('chest', 'copper_chest') and inside(p)]
    rows = max(p[1] for p in in_room) - vy
    span = max(max(p[0] for p in in_room) - min(p[0] for p in in_room),
               max(p[2] for p in in_room) - min(p[2] for p in in_room))
    ok = not stray and rows < GOLEM_RANGE_UP and span < GOLEM_RANGE_XZ
    lines.append(f'  golem isolation: plain/copper chests outside the room: {len(stray)}; '
                 f'room chests on rows +0..+{rows}, {span + 1} across  '
                 f'{"OK" if ok else "FAIL " + str(stray[:3])}')
    if not ok:
        bad.append('isolation')
    n_h = sum(1 for _, b in w.items() if b.name == 'hopper')
    lines.append(f'  hoppers: {n_h}')
    info['hoppers'] = n_h
    return lines, bad
