"""Nether portal hall with a Nether storage vault: the build itself (constants + build()).

A standalone greymantle module on one 16 x 16 plot (not placed in ward 1, and
separate from the lava house's "With the Nether portal room" variant): a
stone hall under a steep deepslate-tile gable that houses a working Nether
portal on its main floor, and below it a storage vault for Nether materials,
reached by a straight stair from the portal floor.

Frame (the repo's): x left -> right across the front, y up, z into the build,
z = 0 the plot's front edge. The plot is x, z 0..15; y = 0 is the main-floor
walking level (floor blocks at y = -1), as the watch tower.

The hall (outer walls x 1..13, z 3..14, 13 x 12; 11 x 10 inside):
    walls    cobblestone plinth (y 0..1), stone bricks weathered with cracked
             and mossy ones, diorite quoins, a diorite band on the wall top
             (y 7); a dark-oak door in diorite jambs on the front centre line
    roof     45-degree deepslate-tile gable, ridge along z (the gable faces the
             front), eaves overhang 1 all round; ridge y 15; a round window
             in each gable
    portal   obsidian frame 5 wide x 6 tall (inside 3 x 4: one size up from
             the smallest 2 x 3), plane along x at z 10, centred on x 7, its
             bottom row sunk in the floor (portal walks at y 0) on a pad of
             polished blackstone bricks; crying-obsidian corners (decorative:
             a portal frame does not need its corners); soul lanterns on two
             blackstone posts beside it
    stair    a straight 1-wide flight along the left wall (x 2): 6 treads
             from the main floor (top tread z 5, flush with the floor) down
             to the vault (bottom tread z 10, landing z 11); a stone-brick
             wall rail round its opening in the floor; in the vault a solid
             wall on its open side (x 3), so the flight runs in a slot
The vault (under the whole hall, the greymantle cellar: castlekit
parts.cellar, deepslate-brick walls on a deepslate-tile base row, polished
deepslate floor, stone-brick ceiling, the floor slab 2 thick):
    floor y -7, walking level y -6, 4 clear rows (y -6..-3), ceiling y -2
    storage  double chests 2 high along the right and back walls and a work
             row on the front wall (drop-off barrel, blast furnace for
             ancient debris, smithing table for netherite gear)
    display  a 5 x 3 island under the portal: a row of Nether blocks
             (netherrack, blackstone, quartz, glowstone, magma), a nether-wart
             bed on soul sand, and a row of polished basalt, nether bricks,
             ancient debris, a netherite block and gilded blackstone

Materials: the greymantle style (styles/greymantle.json, light colourway)
through castlekit's Style, Roles, Canvas and parts, as the watch tower and the
lighthouse. Nether blocks and furniture are literal block ids (put_block), not
style roles. Nothing in castlekit changes.

Every number is a named constant. Source tags:
    USER      stated by the user (the brief: a portal on the main floor, a
              Nether storage vault below, a stair between them)
    COUNT     derived from other constants
    ESTIMATE  a design proposal (change freely; the build re-derives from it)
Everything but the plot is a design proposal (ESTIMATE).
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
CONTEXT = 2             # ESTIMATE (view only): gravel strip shown outside the plot edge

# ---------------------------------------------------------------- hall footprint
HX0, HX1 = 1, 13        # ESTIMATE: outer walls x 1..13 (13 wide, odd: the door, portal and ridge on x 7)
HZ0, HZ1 = 3, 14        # ESTIMATE: outer walls z 3..14 (12 deep), a 3-deep forecourt in front
MID = (HX0 + HX1) // 2  # COUNT: 7, the centre line
IX0, IX1 = HX0 + 1, HX1 - 1   # COUNT: inside x 2..12 (11)
IZ0, IZ1 = HZ0 + 1, HZ1 - 1   # COUNT: inside z 4..13 (10)

# ---------------------------------------------------------------- hall heights
WALL_TOP = 7            # ESTIMATE: wall rows y 0..7 (7 clear rows inside, y 0..6): room for the 6-tall frame
BASE_ROWS = 2           # ESTIMATE: cobblestone plinth rows y 0..1
QUOIN_ROWS = 2          # ESTIMATE: diorite quoins on the corners, every other 2 rows
OVERHANG = 1            # ESTIMATE: roof eaves and verges overhang 1
ROOF_Y = WALL_TOP + 1   # COUNT: 8, the eaves row (at x HX0 - OVERHANG)
RIDGE_Y = ROOF_Y + MID - (HX0 - OVERHANG)   # COUNT: 15, the ridge (one row per block in: 45 degrees)
BEAM_ZS = (6, 12)       # ESTIMATE: dark-oak tie beams across the hall at the wall top, lanterns under them
BEAM_LANTERN_XS = (4, 10)   # ESTIMATE: hanging lanterns under each beam
WIN_ZS = (6, 9, 12)     # ESTIMATE: side-wall windows (glass panes 1 wide)
WIN_XS = (4, 10)        # ESTIMATE: front and back windows
WIN_Y, WIN_H = 2, 2     # ESTIMATE: windows y 2..3, a chiseled head above
GABLE_WIN = 10          # ESTIMATE: round gable window rows y 10..11 (a plus shape)

# ---------------------------------------------------------------- portal
PORTAL_IN_W, PORTAL_IN_H = 3, 4   # ESTIMATE: portal inside 3 x 4 (the smallest is 2 x 3; "standard or slightly larger")
FRAME_W = PORTAL_IN_W + 2         # COUNT: 5
FRAME_H = PORTAL_IN_H + 2         # COUNT: 6
PORTAL_Z = 10           # ESTIMATE: the frame's plane, 3 rows from the back wall for the arrival side
FX0 = MID - FRAME_W // 2          # COUNT: frame x 5..9
FX1 = FX0 + FRAME_W - 1
FY0 = -1                # ESTIMATE: bottom row sunk in the floor, so the portal walks at y 0
FY1 = FY0 + FRAME_H - 1           # COUNT: frame top row y 4
CORNERS = 'crying_obsidian'       # ESTIMATE: decorative corners (not part of a working frame); obsidian works too
PAD = (FX0 - 1, FX1 + 1, PORTAL_Z - 1, PORTAL_Z + 1)   # COUNT: polished blackstone brick pad x 4..10, z 9..11
POSTS = ((FX0 - 1, PORTAL_Z), (FX1 + 1, PORTAL_Z))     # COUNT: soul-lantern posts beside the frame
POST_H = 2              # ESTIMATE: post rows y 0..1, soul lantern on y 2

# ---------------------------------------------------------------- vault
VAULT_DEPTH = 6         # ESTIMATE: the style's storey: 4 clear rows over a 2-thick slab (parts.cellar)
VB = -VAULT_DEPTH       # COUNT: vault walking level y -6 (floor y -7, slab y -8)
VAULT_TOP = -3          # COUNT: last clear row; ceiling y -2, main floor y -1
CHEST_STACK = 2         # ESTIMATE: chests 2 high (y -6, -5)

# ---------------------------------------------------------------- stair
STAIR_X = IX0           # ESTIMATE: the flight runs along the left wall, x 2
STAIR_BOTTOM_Z = 10     # ESTIMATE: lowest tread z 10 (landing z 11); top tread z 5, landing z 4 by the door
STAIR_TREADS = VAULT_DEPTH        # COUNT: 6 treads, one per row (rise 1, run 1)
STAIR_TOP_Z = STAIR_BOTTOM_Z - STAIR_TREADS + 1   # COUNT: 5
HEADROOM = 3            # ESTIMATE: clear rows over every tread (parts.cellar_stair)

# ---------------------------------------------------------------- storage (vault)
# double chests (2 cells) 2 high; (first cell, second cell, facing, label)
CHESTS = (
    ((12, 5), (12, 6), '-x', 'Netherrack and blackstone'),
    ((12, 7), (12, 8), '-x', 'Basalt, soul sand and soul soil'),
    ((12, 9), (12, 10), '-x', 'Nether quartz and glowstone dust'),
    ((12, 11), (12, 12), '-x', 'Nether bricks and magma blocks'),
    ((4, 13), (5, 13), '-z', 'Nether wart and fungi'),
    ((6, 13), (7, 13), '-z', 'Blaze rods, magma cream, ghast tears'),
    ((8, 13), (9, 13), '-z', 'Gold nuggets and ingots (bartering)'),
    ((10, 13), (11, 13), '-z', 'Crimson and warped wood'),
    ((7, 4), (8, 4), '+z', 'Ancient debris, netherite scrap and ingots'),
    ((9, 4), (10, 4), '+z', 'Portal spares: obsidian, flint and steel'),
)                       # ESTIMATE: contents are suggestions
DROP_OFF = (4, 4)       # ESTIMATE: drop-off barrel by the stair foot's aisle
BLAST = (5, 4)          # ESTIMATE: blast furnace (ancient debris -> netherite scrap)
SMITHING = (6, 4)       # ESTIMATE: smithing table (netherite upgrades)
BARRELS = ((11, 4), (12, 4), (12, 13), (2, 13), (3, 13))   # ESTIMATE: overflow barrels in the corners
ISLAND = (5, 9, 8, 10)  # ESTIMATE: display island x 5..9, z 8..10, under the portal
DISPLAY_FRONT = ('netherrack', 'blackstone', 'quartz_block', 'glowstone', 'magma_block')   # ESTIMATE: z 8, left to right
DISPLAY_BACK = ('polished_basalt', 'nether_bricks', 'ancient_debris', 'netherite_block', 'gilded_blackstone')   # ESTIMATE: z 10
WART_Z = 9              # ESTIMATE: nether wart on soul sand sunk in the floor between the rows
VAULT_LANTERNS = ((4, 6), (10, 6), (4, 11), (10, 11), (7, 6))   # ESTIMATE: hanging lanterns (x, z) on the ceiling

# ---------------------------------------------------------------- main-floor fittings
KIT_CHESTS = ((12, 4), (12, 5))   # ESTIMATE: "going through" chest (fire resistance, gold armour), right wall
BREWING = (12, 7)       # ESTIMATE: brewing stand for fire-resistance potions
ARMOUR = (12, 8)        # ESTIMATE: armour stand (gold boots against piglins)
LAMP_POSTS = ((3, 1), (11, 1))    # ESTIMATE: lantern posts either side of the path, clear of the torches

ROLES = {'shadow': 'polished_blackstone'}   # render stand-in (not used in the design)


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


# ---------------------------------------------------------------- pieces
def ground(c, context=True):
    """Grass pad (y -1) on the plot, a dirt path to the door; with context a
    gravel strip outside the plot (view only)."""
    m = CONTEXT if context else 0
    for x in range(-m, PLOT + m):
        for z in range(-m, PLOT + m):
            inside = 0 <= x < PLOT and 0 <= z < PLOT
            c.put(x, -1, z, 'pad' if inside else 'lane')
    for x in (MID - 1, MID, MID + 1):
        for z in range(-m, HZ0):
            c.put(x, -1, z, 'path')
    for x, z in LAMP_POSTS:
        P.lantern_post(c, x, 0, z, h=2, post='timber_fence')


def vault(c):
    """The greymantle cellar under the whole hall (walls on the hall's wall
    line), then the stair down along the left wall."""
    b = P.cellar(c, HX0, HX1, HZ0, HZ1, VAULT_DEPTH)
    assert b == VB
    treads = P.cellar_stair(c, STAIR_X, STAIR_BOTTOM_Z, VAULT_DEPTH, '-z', headroom=HEADROOM)
    # close the open side of the flight in the vault: a solid wall at x 3 beside
    # the treads that stand 2 or more above the vault floor, a rail where it is lower
    for x, y, z in treads:
        if y - VB >= 2:
            c.fill(STAIR_X + 1, VB, z, STAIR_X + 1, VAULT_TOP, z, 'vault_wall')
        elif y - VB == 1:
            c.put(STAIR_X + 1, VB, z, 'vault_wall')
            c.put(STAIR_X + 1, VB + 1, z, 'rail')
    c.fill(STAIR_X, VB, STAIR_TOP_Z - 1, STAIR_X + 1, VAULT_TOP, STAIR_TOP_Z - 1, 'vault_wall')  # nook under the top landing
    return treads


def hall(c, treads):
    """Shell, floor, stair opening and rail, windows, door, beams, roof."""
    box = (HX0, HX1, HZ0, HZ1)
    for x, z in P.perimeter(*box):
        c.fill(x, 0, z, x, WALL_TOP, z, 'wall')
        c.fill(x, 0, z, x, BASE_ROWS - 1, z, 'base')
        c.put(x, WALL_TOP, z, 'accent_a')
    for x in (HX0, HX1):                                 # quoins
        for z in (HZ0, HZ1):
            for y in range(BASE_ROWS, WALL_TOP):
                if ((y - BASE_ROWS) // QUOIN_ROWS) % 2 == 0:
                    c.put(x, y, z, 'accent_a')
    on_stair = {(x, z) for x, y, z in treads if y == -1}
    for x in range(IX0, IX1 + 1):                        # main floor on the vault ceiling
        for z in range(IZ0, IZ1 + 1):
            if (x, z) not in on_stair:                   # the top tread is flush with the floor
                c.put(x, -1, z, 'floor')
    keep = set()
    for x, y, z in treads:                               # the stair's headroom cuts the floor
        for dy in range(1, HEADROOM + 1):
            keep.add((x, y + dy, z))
    for p in keep:
        c.remove(*p)
    open_z = sorted(z for x, y, z in keep if y == -1)
    for z in open_z:                                     # rail round the opening
        c.put(STAIR_X + 1, 0, z, 'rail')
    c.put(STAIR_X, 0, open_z[-1] + 1, 'rail')
    # windows
    for z in WIN_ZS:
        for x in (HX0, HX1):
            c.fill(x, WIN_Y, z, x, WIN_Y + WIN_H - 1, z, 'glass', axis='z')
            c.put(x, WIN_Y + WIN_H, z, 'feature')
    for x in WIN_XS:
        for z in (HZ0, HZ1):
            c.fill(x, WIN_Y, z, x, WIN_Y + WIN_H - 1, z, 'glass', axis='x')
            c.put(x, WIN_Y + WIN_H, z, 'feature')
    # the door: diorite jambs, chiseled head, torches either side
    for x in (MID - 1, MID + 1):
        c.fill(x, 0, HZ0, x, 2, HZ0, 'accent_a')
    c.put(MID, 2, HZ0, 'feature')
    c.door(MID, 0, HZ0, facing='-z', hinge='left')
    for x in (MID - 2, MID + 2):
        c.put(x, 2, HZ0 - 1, 'torch', wall='+z')
    # tie beams and hanging lanterns
    for z in BEAM_ZS:
        c.fill(IX0, WALL_TOP, z, IX1, WALL_TOP, z, 'beam', axis='x')
        for x in BEAM_LANTERN_XS:
            c.put(x, WALL_TOP - 1, z, 'lantern', hanging=True)
    roof(c)


def roof_y(x):
    """Walking surface row of the roof over column x (eaves to the ridge)."""
    return ROOF_Y + min(x - (HX0 - OVERHANG), (HX1 + OVERHANG) - x)


def roof(c):
    """45-degree gable along z: a stair per row from each eave up to a
    full-block ridge; the gable walls filled to the roof, a round window in
    each; the side walls topped up under the first roof row."""
    for x in range(HX0 - OVERHANG, HX1 + OVERHANG + 1):
        y = roof_y(x)
        for z in range(HZ0 - OVERHANG, HZ1 + OVERHANG + 1):
            if x == MID:
                c.put(x, y, z, 'roof')
            else:
                c.put(x, y, z, 'roof_stairs', facing='+x' if x < MID else '-x')
    for z in (HZ0, HZ1):                                 # gables
        for x in range(HX0, HX1 + 1):
            for y in range(WALL_TOP + 1, roof_y(x)):
                c.put(x, y, z, 'wall')
        for x, y in ((MID, GABLE_WIN), (MID, GABLE_WIN + 1), (MID - 1, GABLE_WIN), (MID + 1, GABLE_WIN)):
            c.put(x, y, z, 'glass', axis='x')
        c.put(MID, GABLE_WIN + 2, z, 'feature')
    for x in (HX0, HX1):                                 # wall plate under the first roof row
        for z in range(HZ0, HZ1 + 1):
            for y in range(WALL_TOP + 1, roof_y(x)):
                c.put(x, y, z, 'wall')


def portal(c):
    """Obsidian frame (plane along x) with crying-obsidian corners, portal
    blocks inside, the blackstone pad round it and two soul-lantern posts."""
    x0, x1, z0, z1 = PAD
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put_block(x, -1, z, 'polished_blackstone_bricks')
    for x in range(FX0, FX1 + 1):
        for y in range(FY0, FY1 + 1):
            edge_x, edge_y = x in (FX0, FX1), y in (FY0, FY1)
            if edge_x and edge_y:
                c.put_block(x, y, PORTAL_Z, CORNERS)
            elif edge_x or edge_y:
                c.put_block(x, y, PORTAL_Z, 'obsidian')
            else:
                c.put_block(x, y, PORTAL_Z, 'nether_portal', axis='x')
    for x, z in POSTS:
        for y in range(POST_H):
            c.put_block(x, y, z, 'polished_blackstone_bricks')
        c.put_block(x, POST_H, z, 'soul_lantern')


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
    c.put_block(*_at(BLAST, VB), 'blast_furnace', facing='+z')
    c.put_block(*_at(SMITHING, VB), 'smithing_table')
    for x, z in BARRELS:
        for k in range(CHEST_STACK):
            c.put_block(x, VB + k, z, 'barrel', facing='+y')
    x0, x1, z0, z1 = ISLAND
    for i, name in enumerate(DISPLAY_FRONT):
        c.put_block(x0 + i, VB, z0, name, **({'axis': 'y'} if name == 'polished_basalt' else {}))
    for i, name in enumerate(DISPLAY_BACK):
        c.put_block(x0 + i, VB, z1, name, **({'axis': 'y'} if name == 'polished_basalt' else {}))
    for x in range(x0, x1 + 1):
        c.put_block(x, VB - 1, WART_Z, 'soul_sand')
        c.put_block(x, VB, WART_Z, 'nether_wart')
    for x, z in VAULT_LANTERNS:
        c.put(x, VAULT_TOP, z, 'lantern', hanging=True)


def build(context=True):
    """The hall and vault. context: the gravel strip outside the plot (view
    only; the export builds without it). Returns (World, info)."""
    st, R = roles()
    w = World()
    c = Canvas(w, roles=R)
    ground(c, context)
    treads = vault(c)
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
APPROACH = ((MID, PORTAL_Z - 1), (MID, PORTAL_Z + 1))   # COUNT: the cells in front of and behind the portal


def _free(w, x, y, z):
    b = w.get(x, y, z)
    return b is None or b.name.endswith(PASSABLE)


def walk_check(w):
    """Walk as a player without jumping from the path outside the door: 2
    clear rows at every step, a step up of one only onto a stair block, a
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
