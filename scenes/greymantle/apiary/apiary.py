"""Apiary: a beekeeper's yard on one 16 x 16 plot (greymantle style).

    python -m blockrender scenes/greymantle/apiary/apiary.py

    out/apiary_iso.png          the apiary from the front-left (the gate side)
    out/apiary_iso_rear.png     from the back-right: the back hive row and the lean-to
    out/apiary_front.png        front elevation with a height ruler
    out/apiary_plan.png         plan: the hives, the walk, the fence, the flower beds and the lean-to
    out/apiary_section.png      section through a middle hive column: campfire, carpet, hive
    out/apiary_cutaway.png      the beekeeper's lean-to in 3D, its roof cut away

The 3D files (Litematica, structure .nbt, viewer) come from apiary_export.py.

Twelve beehives in two back-to-back rows of six under a small open
timber shelter (the "honeycomb building") with a low double-sided deepslate-tile gable that covers just
the hives and the walk round them, each hive on a yellow carpet laid on a lit
campfire (the smoke keeps the bees calm when the honey is taken). A spruce
fence closes a 12 x 10 yard, with a gate on the front (north) side between
two lantern posts; it runs into the two front corners of the beekeeper's
lean-to (the "apiary shed") and stops there, so the lean-to stands half out of the yard with its
open front facing in. A dirt path runs in through the gate to the walk round
the hives (the keeper's walk in front of each row, joined at both gable
ends) and on to the lean-to: a small open-fronted stone-brick shed in the
back-left corner, its spruce roof tall at the open front and falling to the
back wall, with a water cauldron, barrels, a chest, a honey block on display
and a bench. Flower beds fill the yard, tall flowers stand in its corners,
two flowering azaleas flank the gate and a back bed lies outside the fence
beside the lean-to; the gravel lane is the walk round the outside.

Materials: the greymantle style (light colourway) through castlekit's Style,
Roles and Canvas, as the watch tower does: stone-brick piers and walls
(weathered), cobblestone bases, dark oak beams, spruce posts, fence and gate,
deepslate-tile roofs.

Frame (the repo's): x left -> right across the front, y up, z into the build,
z = 0 the plot's front (north) edge. The plot is x, z 0..15 with the ward's
2-block gravel lane on its border (x, z 0..1 and 14..15) and the 12 x 12
usable area x, z 2..13. y = 0 is the walking level (ground blocks at y = -1);
in the world the walking level is Y 93 and the ground Y 92 (apiary_export.py).

Every number is a named constant. Source tags:
    USER        stated by the user
    RULE        a Minecraft game rule
    COUNT       derived from other constants
    ESTIMATE    a design proposal (change freely; the build re-derives from it)
The user asked for "a bee keeper area. Hives with campfires and carpet above.
Flowers around it." The hive stack (campfire, carpet on it, hive on the
carpet) and the flowers round the hives are USER; the plot rule is the ward's.
Review (USER, Dec 2026): "Try a different spot for the honeycomb building so it
can be a little bigger. Maybe 2x8 honeycomb. Make the apiary roof slant the
other way, tall part in the front." Correction (USER): "You made the apiary
shed bigger not the honeycomb building. Keep the shed the same just flip the
roof. Make the honeycomb building roof the way it was, double sided tile
stairs." Our reading: the "honeycomb building" is the hive shelter, now
holding 2 x 8 hives (two back-to-back rows of eight) in a new spot across the
yard, under the same double-sided tile gable; the "apiary shed" is the
beekeeper's lean-to, the same size and spot with its roof flipped, tall at
the open front. Review (USER): "Apiary is too big. The log posts and fence
mean we can't walk around it now." Our reading: keep the 2 x 8 hives, the
gable and the lean-to; drop the spruce fence and gate (our own estimate) and
open a dirt-path loop round the hive shelter. Review (USER): "I liked the fence.
I want the building smaller. Have the fence hit the shed, not surround it. The
honeycomb building itself could be connected to the fence." Our reading: the
fence and gate come back; the hive shelter shrinks to the hives and the walk
round them (no overhang, posts off the walk, touching the fence); the fence
runs into the lean-to's walls and stops, and the yard is smaller than the
12 x 12 usable area so the lane walks round it. Review (USER): "Keep the building.
Just reduce the hive count by a few." Our reading: the same honeycomb building, two
back-to-back rows of six hives instead of eight (12 hives), narrowed to match with the
same structure; the freed cells are flower beds. Review (USER): "Move x4z4 to x5z4 ... x4z4
is a position on apiary_plan. I wanted to see the whole behive moved one block over": the
whole honeycomb building moves one block east (HIVE_X0 = 6). Everything else is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World, render, iso, ortho, L, Style as RenderStyle   # noqa: E402
from castlekit import Style, Canvas, parts as P                             # noqa: E402

# ---------------------------------------------------------------- plot
PLOT = 16               # USER (the ward's plot rule): one 16 x 16 plot, x, z 0..15
LANE = 2                # USER (the ward's plot rule): gravel border lane x, z 0..1 and 14..15
U0, U1 = LANE, PLOT - 1 - LANE          # COUNT: usable area x, z 2..13 (12 x 12)

# ---------------------------------------------------------------- hives (USER stack)
CAMPFIRE_Y = 0          # USER: a lit campfire on the walking level under every hive
CARPET_Y = CAMPFIRE_Y + 1               # USER: a carpet placed on the campfire
HIVE_Y = CARPET_Y + 1                   # USER: the beehive directly on the carpet (y 2)
CARPET = 'yellow_carpet'                # ESTIMATE (the brief's colour)
SMOKE_REACH = 5         # RULE: a campfire calms a hive when it is at most 5 blocks below it
assert HIVE_Y - CAMPFIRE_Y <= SMOKE_REACH, 'the campfire must be within 5 blocks below the hive'
HIVE_ROW_N = 2          # USER (review: "Maybe 2x8 honeycomb"; our reading): two rows ...
HIVES_PER_ROW = 6       # USER ("Just reduce the hive count by a few", from 8): ... of six
                        # hives each, 12 in all
HIVE_X0 = 6             # USER ("Move x4z4 to x5z4 ... I wanted to see the whole behive moved one
                        # block over"): the whole honeycomb building one block east of its
                        # centred spot (x 5): hives x 6..11, the walk's ends (x 5, 12) beside
                        # them, a flower bed (x 3..4) west of it, the east end walk (x 12) next
                        # to the side fence (x 13)
HIVE_XS = tuple(range(HIVE_X0, HIVE_X0 + HIVES_PER_ROW))   # COUNT: x 6..11
HIVE_ROWS = (('-z', 6), ('+z', 7))      # ESTIMATE: two back-to-back rows: z 6 faces north
                        # (the front beds), z 7 faces south (the back beds) -- entrances outward;
                        # one row further forward than the first proposal (z 7/8) so a path row
                        # (z 10) stays free between the shelter's back eave and the lean-to
assert len(HIVE_ROWS) == HIVE_ROW_N
MID = 7                 # ESTIMATE: the entrance and path line, x 7 (the 12-wide usable area's
                        # middle is 7.5); it meets the keeper's walks at their second cell

# ---------------------------------------------------------------- shelter (smaller)
# USER review: "I want the building smaller." The shelter now covers only the hives and
# the walk round them: no roof overhang past the posts, lower beams and ridge.
WALK_Z = (HIVE_ROWS[0][1] - 1, HIVE_ROWS[1][1] + 1)   # COUNT: the keeper's walks, z 5 (in
                        # front of the north row) and z 8 (in front of the south row)
LOOP_END_X = (HIVE_XS[0] - 1, HIVE_XS[-1] + 1)        # COUNT: the walk's ends, x 5 and 12,
                        # right beside the end hives (under the open gable ends)
POST_X = LOOP_END_X     # COUNT: posts at x 5 and 12, in line with the walk's ends ...
POST_Z = (WALK_Z[0] - 1, WALK_Z[1] + 1)               # COUNT: ... on the eave lines z 4 and 9,
                        # outside the walk ring, so no post stands on a walk
PIER_H = 1              # ESTIMATE: a stone-brick pier block at the foot of each post (y 0)
POST_H = 4              # ESTIMATE: pier y 0, spruce posts y 1..3; beam ring on top at y 4
                        # (y 3 hid the hive fronts behind the front beam in the isos)
BEAM_Y = POST_H         # COUNT: 4, the dark oak beam ring on the posts (4 clear rows under
                        # it, at the walk's ends)
ROOF_X = POST_X         # COUNT: roof x 5..12, no overhang past the end posts
ROOF_Z = POST_Z         # COUNT: roof z 4..9, eaves on the front and back beams
ROOF = 'gable'          # USER (correction: "the way it was, double sided tile stairs"): a
                        # double-sided gable of deepslate-tile stairs, ridge along the rows (x)
ROOF_PITCH = 1          # ESTIMATE: one row up per block: a low gable, ridge along x
EAVE_Y = BEAM_Y + 1     # COUNT: 5, the eave stairs sit on the beams
RIDGE_Y = EAVE_Y + (ROOF_Z[1] - ROOF_Z[0] + 1) // 2 - 1   # COUNT: 7, ridge rows z 6 and 7
LANTERN_XS = (HIVE_XS[0], HIVE_XS[-1])   # ESTIMATE: lanterns hung under the ridge over the end
                        # hives of each row, x 6 and 11
WALK_HEADROOM = 2       # RULE: a player needs 2 free rows to walk through a cell

# ---------------------------------------------------------------- fence and gate
# USER review: "I liked the fence ... Have the fence hit the shed, not surround it. The
# honeycomb building itself could be connected to the fence." The spruce fence is back; it
# runs into the lean-to's two front corners and stops, so the lean-to stands half out of the
# yard (its back and east walls face the outside), its open front facing in.
FENCE_X = (U0, U1)      # ESTIMATE: fence sides on the usable edge, x 2 and 13; a flower
                        # bed (x 3..4) between the west fence and the shelter's west posts; the
                        # east end walk and posts (x 12) run right beside the east fence
LEANTO_Z0 = 11          # ESTIMATE (kept): the lean-to's open front line (it spans z 11..13)
FENCE_Z = (U0, LEANTO_Z0)   # COUNT: front fence z 2; the back fence on the lean-to's front
                        # line z 11, so the fenced yard is 12 x 10, not 12 x 12
GATE_X = MID            # ESTIMATE: one spruce fence gate on the front (north) side, x 7
GATE_LANTERNS = (GATE_X - 1, GATE_X + 1)   # ESTIMATE: lantern posts either side of the gate,
                        # in the fence line
LANTERN_POST_H = 2      # ESTIMATE: fence 2 high, lantern on top (y 2)
CORNER_LANTERN = (FENCE_X[1], FENCE_Z[1])   # ESTIMATE: a third lantern post on the fence's
                        # back-right corner (x 13, z 11)
PATH_FRONT = (0, WALK_Z[0])                # ESTIMATE: dirt path x 7 from the lane through the
                        # gate to the front walk
PATH_BACK_Z = POST_Z[1] + 1                # ESTIMATE: path along z 10 (behind the back posts)
                        # to the lean-to's open front (x 4..7), joined to the back walk at x 7

# ---------------------------------------------------------------- beekeeper's lean-to
LEANTO = (U0, 6, LEANTO_Z0, U1)   # ESTIMATE (kept, USER correction: "Keep the shed the
                        # same"): x 2..6, z 11..13 in the back-left corner; open front at z 11
LEANTO_SLOPE = '-z'     # USER (review and correction: "slant the other way, tall part in the
                        # front ... just flip the roof"): the roof rises to the open front
                        # (z 11) and falls to the back wall (z 13)
LEANTO_BACK_H = 2       # USER ("Shrink the small back shed 1 block shorter"; asked height or
                        # length: "4 high instead of 5 at the front"): the whole shed one block
                        # lower, 2 clear rows under the back (low) edge of the roof; back wall y 0..1
LEANTO_DEPTH = LEANTO[3] - LEANTO[2]    # COUNT: 2, the roof rises one row per block forward
LEANTO_FRONT_H = LEANTO_BACK_H + LEANTO_DEPTH   # COUNT: 4 clear rows under the front edge (USER: 4 high)
LEANTO_ROOF = 'timber_stairs'   # ESTIMATE: spruce stair roof (the style's small-shed roof, as
                        # the watch tower's shed)

# ---------------------------------------------------------------- planting
YARD = (FENCE_X[0] + 1, FENCE_X[1] - 1, FENCE_Z[0] + 1, FENCE_Z[1] - 1)   # COUNT: inside
                        # the fence, x 3..12, z 3..10
BACK_BED = (LEANTO[1] + 1, U1, FENCE_Z[1] + 1, U1)   # COUNT: the strip outside the back fence,
                        # beside the lean-to, x 7..13, z 12..13: a flower bed off the lane
TALL_FLOWERS = {(3, 3): 'lilac', (12, 3): 'peony', (12, 10): 'rose_bush',
                (13, 13): 'peony'}   # ESTIMATE: tall flowers in three of the yard's free
                        # corners (off every walk; the fourth, x 3, z 10, stays low in front
                        # of the lean-to) and the back bed's far corner
AZALEAS = ((GATE_X - 1, U0 + 1), (GATE_X + 1, U0 + 1))  # ESTIMATE: flowering azaleas either
                        # side of the path just inside the gate (x 6 and 8, z 3)
FLOWERS = ('dandelion', 'poppy', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy',
           'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'lily_of_the_valley',
           'torchflower')       # ESTIMATE: the bed mix, every kind inside the fence
CLUMP = 2               # ESTIMATE: each kind fills 2 neighbouring bed cells
BEES = ((4, 1, 3), (10, 2, 4), (11, 1, 8), (3, 2, 7), (10, 1, 12))   # view only: a few bees
                        # (entities: not in the 3D files)

ROLES = {'timber_stairs': 'spruce_stairs',      # ESTIMATE: the lean-to roof and the bench
         'timber_fence': 'spruce_fence',        # ESTIMATE: the yard fence and lantern posts
         'timber_gate': 'spruce_fence_gate',    # ESTIMATE: the gate
         'post': 'spruce_log',                  # ESTIMATE: shelter posts (the style's timber)
         'pier': 'stone_bricks'}                # ESTIMATE: shelter pier blocks

# ---------------------------------------------------------------- view
OUT = 'out'
LABEL_SIZE = 24         # ESTIMATE (view only)
SCALE_ISO = 62          # ESTIMATE (view only): px per block, isos
SCALE_FRONT = 64        # ESTIMATE (view only): px per block, front elevation
SCALE_PLAN = 76         # ESTIMATE (view only): px per block, plan
SCALE_SECTION = 110     # ESTIMATE (view only): px per block, the hive-column section
SCALE_CUT = 110         # ESTIMATE (view only): px per block, the lean-to cutaway
ISO_YAW = 38            # ESTIMATE (view only)
ISO_PITCH = 28          # ESTIMATE (view only): a little steeper than the towers, to see the beds
SECTION_X = MID         # COUNT (view only): the section keeps x >= 7, cut through a middle
                        # hive column of both rows, seen from the left (west)
PLAN_CUT = 2            # COUNT (view only): the plan is cut at y 2, under the shelter beams
                        # (the hive tops show); the lean-to's back roof row (y 2) shows over its back wall
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # the gate faces north (as the export)


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


# ---------------------------------------------------------------- ground
def ground(c):
    """Grass on the usable area, the ward's gravel lane round it, and the dirt
    path: in from the lane through the gate at x 7, the walk ring round the
    hives under the shelter, out at x 7 and along z 10 to the lean-to."""
    for x in range(PLOT):
        for z in range(PLOT):
            inside = U0 <= x <= U1 and U0 <= z <= U1
            c.put(x, -1, z, 'pad' if inside else 'lane')
    for z in range(PATH_FRONT[0], PATH_FRONT[1] + 1):
        c.put(GATE_X, -1, z, 'path')
    for x, z in walk_loop():
        c.put(x, -1, z, 'path')
    for z in range(WALK_Z[1] + 1, PATH_BACK_Z):
        c.put(MID, -1, z, 'path')
    for x in range(LEANTO[0] + 2, MID + 1):
        c.put(x, -1, PATH_BACK_Z, 'path')
    for x in range(LEANTO[0] + 1, LEANTO[1]):            # the lean-to floor
        for z in range(LEANTO[2], LEANTO[3]):
            c.put(x, -1, z, 'path')


def loop_cells():
    """The walk ring's end cells (COUNT): a column at each gable end, x 5
    and 12, z 5..8, beside the end hives and inside the posts."""
    return [(x, z) for x in LOOP_END_X for z in range(WALK_Z[0], WALK_Z[1] + 1)]


def walk_loop():
    """Every cell of the ring round the hives: the keeper's walks (z 5 and
    z 8, x 6..11) and the end cells."""
    return [(x, z) for z in WALK_Z for x in HIVE_XS] + loop_cells()


def fence_cells():
    """The fence line (COUNT): the front z 2 and the sides x 2 and 13 on the
    usable edge, the back z 11 from the east side to the lean-to. The west
    side stops at z 10 against the lean-to's west wall, the back at x 7
    against its east wall: the fence meets the shed and does not go round it."""
    (x0, x1), (z0, z1) = FENCE_X, FENCE_Z
    cells = [(x, z0) for x in range(x0, x1 + 1)]
    cells += [(x0, z) for z in range(z0 + 1, LEANTO[2])]
    cells += [(x1, z) for z in range(z0 + 1, z1 + 1)]
    cells += [(x, z1) for x in range(LEANTO[1] + 1, x1)]
    return cells


def fence(c):
    """Spruce fence and gate, lantern posts either side of the gate and on the
    back-right corner."""
    for x, z in fence_cells():
        if (x, z) == (GATE_X, FENCE_Z[0]):
            c.put(x, 0, z, 'timber_gate', facing='-z')
        else:
            c.put(x, 0, z, 'timber_fence')
    for x in GATE_LANTERNS:
        P.lantern_post(c, x, 0, FENCE_Z[0], h=LANTERN_POST_H, post='timber_fence')
    cx, cz = CORNER_LANTERN
    P.lantern_post(c, cx, 0, cz, h=LANTERN_POST_H, post='timber_fence')


# ---------------------------------------------------------------- hives and shelter
def hives(c):
    """Each column (USER): campfire on the walking level, a carpet on the
    campfire, the beehive on the carpet; entrances face outward."""
    cols = []
    for facing, z in HIVE_ROWS:
        for x in HIVE_XS:
            c.put_block(x, CAMPFIRE_Y, z, 'campfire', facing=facing, lit=True)
            c.put_block(x, CARPET_Y, z, CARPET)
            c.put_block(x, HIVE_Y, z, 'beehive', facing=facing)
            cols.append((x, z, facing))
    return cols


def shelter(c):
    """Four posts (stone-brick pier, spruce logs) on the eave lines at the
    corners of the walk ring, a dark oak beam ring, a low double-sided
    deepslate-tile gable roof (ridge along x) on the beams with no overhang,
    open on every side, and lanterns hung under the ridge over the rows."""
    for x in POST_X:
        for z in POST_Z:
            c.fill(x, 0, z, x, PIER_H - 1, z, 'pier')
            c.fill(x, PIER_H, z, x, BEAM_Y - 1, z, 'post', axis='y')
    x0, x1 = POST_X
    z0, z1 = POST_Z
    for z in (z0, z1):
        c.fill(x0, BEAM_Y, z, x1, BEAM_Y, z, 'beam', axis='x')
    for x in (x0, x1):
        c.fill(x, BEAM_Y, z0 + 1, x, BEAM_Y, z1 - 1, 'beam', axis='z')
    rz0, rz1 = ROOF_Z
    half = (rz1 - rz0 + 1) // 2
    for i in range(half):
        y = EAVE_Y + i * ROOF_PITCH
        for x in range(ROOF_X[0], ROOF_X[1] + 1):
            c.put(x, y, rz0 + i, 'roof_stairs', facing='+z')
            c.put(x, y, rz1 - i, 'roof_stairs', facing='-z')
    for x in LANTERN_XS:
        for _, z in HIVE_ROWS:
            c.put(x, RIDGE_Y - 1, z, 'lantern', hanging=True)


def roof_cells():
    """The roof's footprint in plan (COUNT)."""
    return [(x, z) for x in range(ROOF_X[0], ROOF_X[1] + 1) for z in range(ROOF_Z[0], ROOF_Z[1] + 1)]


def leanto(c):
    """The beekeeper's lean-to: stone-brick back and side walls on a
    cobblestone row, an open front, a spruce stair roof tall at the open front
    and falling to the back wall (USER: the first proposal's roof flipped);
    a water cauldron, a chest, barrels, a honey block on display, a bench."""
    x0, x1, z0, z1 = LEANTO
    h = LEANTO_BACK_H
    for x in range(x0, x1 + 1):           # back wall, under the low edge
        c.fill(x, 0, z1, x, leanto_roof_y(z1) - 1, z1, 'wall')
        c.put(x, 0, z1, 'base')
    for x in (x0, x1):                    # side walls, stepped up to the front under the roof
        for z in range(z0, z1):
            c.fill(x, 0, z, x, leanto_roof_y(z) - 1, z, 'wall')
            c.put(x, 0, z, 'base')
    for z in range(z0, z1 + 1):           # roof: one row down per block to the back
        for x in range(x0, x1 + 1):
            c.put(x, leanto_roof_y(z), z, LEANTO_ROOF, facing=LEANTO_SLOPE)
    # fittings (interior x 3..5, z 11..12)
    c.put_block(x0 + 1, 0, z1 - 1, 'water_cauldron')
    c.put_block(x0 + 2, 0, z1 - 1, 'chest', facing='-z')
    c.put_block(x0 + 3, 0, z1 - 1, 'barrel', facing='-z')
    c.put_block(x0 + 3, 1, z1 - 1, 'barrel', facing='-z')
    c.put_block(x0 + 1, 0, z0, 'honey_block')
    c.put(x0 + 3, 0, z0, 'timber_stairs', facing='+z')        # bench, seat to the front
    c.put(x0 + 2, h, z1 - 1, 'lantern', hanging=True)
    return dict(cauldron=(x0 + 1, z1 - 1), chest=(x0 + 2, z1 - 1), barrel=(x0 + 3, z1 - 1),
                honey=(x0 + 1, z0), bench=(x0 + 3, z0))


def leanto_roof_y(z):
    """The lean-to roof's stair row over z (COUNT): y 4 at the open front
    (z 11), one lower per block, y 2 over the back wall (z 13)."""
    return LEANTO_BACK_H + (LEANTO[3] - z)


assert leanto_roof_y(LEANTO[2]) > leanto_roof_y(LEANTO[3]), 'the lean-to roof is tall at the front'


# ---------------------------------------------------------------- planting
def _free(c, x, z):
    return c.get(x, 0, z) is None and c.get(x, -1, z) is not None and \
        c.get(x, -1, z).name == 'grass_block'


def _cells(box):
    x0, x1, z0, z1 = box
    return [(x, z) for z in range(z0, z1 + 1) for x in range(x0, x1 + 1)]


def planting(c):
    """Tall flowers in the yard's free corners and the back bed, flowering
    azaleas inside the gate, then every free grass cell a flower: the yard
    inside the fence first (all twelve kinds), then the back bed outside it,
    each kind on CLUMP neighbouring cells."""
    for (x, z), name in TALL_FLOWERS.items():
        c.put_block(x, 0, z, name)
        c.put_block(x, 1, z, name, half='upper')
    for x, z in AZALEAS:
        c.put_block(x, 0, z, 'flowering_azalea')
    n = 0
    for x, z in _cells(YARD) + _cells(BACK_BED):
        if not _free(c, x, z):
            continue
        c.put_block(x, 0, z, FLOWERS[(n // CLUMP) % len(FLOWERS)])
        n += 1
    return n


def bees(c):
    for k, (x, y, z) in enumerate(BEES):
        c.put_block(x, y, z, 'bee', facing=('-x', '+z', '-z', '+x')[k % 4])


def build(with_bees=True):
    """The apiary. with_bees: a few bees for the renders (entities: the 3D
    export (apiary_export.py) builds without them)."""
    st, R = roles()
    w = World()
    c = Canvas(w, roles=R)
    ground(c)
    cols = hives(c)
    shelter(c)
    lean = leanto(c)
    fence(c)
    flowers = planting(c)
    if with_bees:
        bees(c)
    tmp = World()                                    # weather the plain stone bricks
    for pos, bk in w.items():
        if pos[1] >= 0:
            tmp.blocks[pos] = bk
    st.weather(tmp)
    for pos, bk in tmp.items():
        w.put(*pos, bk.name, **bk.props)
    return w, dict(hives=cols, leanto=lean, flowers=flowers)


# ---------------------------------------------------------------- views
def style():
    return RenderStyle(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.40)


def note_for(w, info):
    return (f'{len(w)} blocks; one {PLOT} x {PLOT} plot, {U1 - U0 + 1} x '
            f'{U1 - U0 + 1} usable. {len(info["hives"])} hives, each on a {CARPET.replace("_", " ")} '
            f'on a lit campfire (hive {HIVE_Y - CAMPFIRE_Y} above the fire, max {SMOKE_REACH}). '
            f'Hive stack, "flowers around it", 2 x {HIVES_PER_ROW} hives, the gable, the apiary shed\'s front-high roof, '
            f'the smaller honeycomb building and the fence meeting the shed: the user; every other size an estimate')


def hive_label_point(row):
    facing, z = HIVE_ROWS[row]
    return (HIVE_XS[0] + 0.5, HIVE_Y + 0.5, z if facing == '-z' else z + 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = build()
    s = style()
    note = note_for(w, info)
    zf = HIVE_ROWS[0][1]
    lx0, lx1, lz0, lz1 = LEANTO
    front = [
        L(f'Honeycomb building: {HIVE_ROW_N} x {HIVES_PER_ROW} hives under a double-sided deepslate-tile gable, ridge y={RIDGE_Y}',
          (MID + 0.5, RIDGE_Y + 0.6, ROOF_Z[0] + 1.5), 'right'),
        L(f'{HIVES_PER_ROW} beehives a row, facing outward (front row faces north)',
          (HIVE_XS[-2] + 0.6, HIVE_Y + 0.3, zf), 'right'),
        L(f'Yellow carpet on a lit campfire under every hive (y {CAMPFIRE_Y}..{CARPET_Y})',
          (HIVE_XS[2] + 0.5, 0.3, zf), 'left'),
        L(f'Posts on the eave lines (stone-brick pier, spruce log), beam ring y={BEAM_Y}',
          (POST_X[1] + 0.5, 3.0, POST_Z[0]), 'right'),
        L(f'Spruce fence gate (x={GATE_X}), lantern posts either side',
          (GATE_X + 0.5, 0.6, FENCE_Z[0] + 0.5), 'right'),
        L('Spruce fence on the usable edge', (FENCE_X[1] + 0.5, 0.75, FENCE_Z[0] + 2.5), 'right'),
        L('Flowering azaleas at the entrance', (AZALEAS[1][0] + 0.5, 1, AZALEAS[1][1]), 'right'),
        L('Tall flowers in the corners: lilac, peony, rose bush', (3.5, 1.6, 3.5), 'left'),
        L('Flower beds round the hives', (10.5, 0.5, 3.5), 'right'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/apiary_iso.png',
           style=s, scale=SCALE_ISO, title='Apiary: a beekeeper\'s yard on one 16 x 16 plot (design proposal)',
           note=note, labels=front + [
               L(f'Apiary shed (back-left), roof tall at the front (y={leanto_roof_y(lz0)})',
                 (lx0 + 0.5, leanto_roof_y(lz0) + 1, lz0), 'left'),
               L(f'Walk round the hives: path at both gable ends (x {LOOP_END_X[0]}, {LOOP_END_X[1]})',
                 (LOOP_END_X[0] + 0.5, 0, WALK_Z[0] + 2.5), 'left'),
               L(f'Fence runs into the apiary shed\'s front corners (x {FENCE_X[0]}, z {LEANTO[2] - 1})',
                 (FENCE_X[0] + 0.5, 0.75, LEANTO[2] - 0.5), 'left'),
               L('Gravel lane (the ward\'s plot border)', (12.5, 0, 0.5), 'right'),
           ])
    elev = [lb for lb in front if not lb.text.startswith(('Flower beds', 'Tall flowers', 'Yellow carpet',
                                                         'Flowering azaleas',
                                                         'Spruce fence on'))]
    elev += [L(f'Hive on a carpet on a campfire (y {CAMPFIRE_Y}..{HIVE_Y})',
               (HIVE_XS[0] + 0.5, HIVE_Y + 0.5, zf), 'left'),
             L('Flowering azaleas at the entrance', (AZALEAS[0][0] + 0.5, 0.8, AZALEAS[0][1]), 'left'),
             L('Lilac', (3.5, 1.5, 3.5), 'left'), L('Peony', (12.5, 1.5, 3.5), 'right'),
             L(f'Apiary shed behind (x {lx0}..{lx1}): its roof, y={leanto_roof_y(lz0)} at the front, mostly behind the gable',
               (lx0 + 0.5, leanto_roof_y(lz0) + 0.5, lz0), 'left')]
    render(w, ortho('front'), f'{OUT}/apiary_front.png', style=s, scale=SCALE_FRONT,
           clip={'y': (-1, None)}, ruler=True, grid=True,
           ruler_vtitle='height above ground', title='Apiary: front elevation (north, the entrance side)',
           note=note, labels=elev)
    rear(w, s, note)
    plan(w, s, info)
    section(s)
    cutaway(s, info)


def rear(w, s, note):
    zb = HIVE_ROWS[1][1] + 1
    lx0, lx1, lz0, lz1 = LEANTO
    labels = [
        L(f'Back hive row ({HIVES_PER_ROW}) faces south, to the back beds',
          (HIVE_XS[-3] + 0.5, HIVE_Y + 0.5, zb), 'right'),
        L('Campfire under each hive, carpet on it', (HIVE_XS[2] + 0.5, 0.5, zb), 'right'),
        L(f'Honeycomb building: double-sided deepslate-tile gable, eaves y={EAVE_Y}, ridge y={RIDGE_Y}', (MID + 0.5, RIDGE_Y + 0.5, ROOF_Z[1] - 1.5), 'left'),
        L(f'Apiary shed roof: y={leanto_roof_y(lz0)} at the open front, falls to y={leanto_roof_y(lz1)} '
          f'at the back wall', (lx0 + 2.5, leanto_roof_y(lz1) + 0.9, lz1 + 0.5), 'right'),
        L('Lantern post on the fence\'s back-right corner', (CORNER_LANTERN[0] + 0.5, LANTERN_POST_H + 0.4,
                                                              CORNER_LANTERN[1] + 0.5), 'right'),
        L(f'Walk round the hives, east end: path x={LOOP_END_X[1]} under the open gable end',
          (LOOP_END_X[1] + 0.5, 0, WALK_Z[1] + 0.5), 'left'),
        L('Gable end open: the roof on a dark oak beam ring, no overhang',
          (ROOF_X[1] + 1, BEAM_Y + 0.5, POST_Z[0] + 2.5), 'left'),
        L(f'Back fence z={FENCE_Z[1]} meets the apiary shed\'s east wall',
          (LEANTO[1] + 1.5, 0.75, FENCE_Z[1] + 0.5), 'right'),
        L('Back bed outside the fence, off the lane', (BACK_BED[0] + 2.5, 0.3, BACK_BED[3] + 0.5), 'right'),
    ]
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/apiary_iso_rear.png',
           style=s, scale=SCALE_ISO, title='Apiary: from the back-right', note=note, labels=labels)


PLAN_ICON = {'lilac': 'allium', 'peony': 'pink_tulip', 'rose_bush': 'poppy'}   # view only:
                        # the tall flowers' icons in the plan (their blossoms' colours)


def plan_world(w):
    """Copy for the plan: every flower laid flat as an icon (a plant sprite
    stands edge-on and vanishes seen from above); tall flowers drawn with the
    icon of a flower of their colour, their upper halves left out."""
    out = World()
    out.blocks = dict(w.blocks)
    for (x, y, z), b in list(w.items()):
        if b.name in FLOWERS or b.name in PLAN_ICON:
            if b.get('half') == 'upper':
                out.remove(x, y, z)
            else:
                out.put(x, y, z, PLAN_ICON.get(b.name, b.name), shape='carpet')
    return out


LOOP_GUIDE = (40, 110, 200)     # view only: the walk ring's dashed line in the plan


def loop_guides(y=0.05):
    """The walk ring round the hives as a dashed line through its cell
    centres (view only)."""
    (xa, xb), (za, zb) = LOOP_END_X, WALK_Z
    pts = [(xa, za), (xb, za), (xb, zb), (xa, zb), (xa, za)]
    pts = [(x + 0.5, y, z + 0.5) for x, z in pts]
    return [(a, b, LOOP_GUIDE) for a, b in zip(pts, pts[1:])]


def plan(w, s, info):
    w = plan_world(build(with_bees=False)[0])
    kw = dict(style=s, ruler=True, grid=True, compass=ROSE, ruler_vfmt=lambda z: f'z{z}')
    cut = PLAN_CUT
    lean = info['leanto']
    fz, bz = HIVE_ROWS[0][1], HIVE_ROWS[1][1]
    yx0, yx1, yz0, yz1 = YARD
    render(w, ortho('top'), f'{OUT}/apiary_plan.png', clip={'y': (None, cut)}, scale=SCALE_PLAN,
           title=f'Apiary: plan (cut at y={cut}, under the honeycomb building\'s roof)',
           note=(f'Front (gate, north) at the bottom. Plot x, z 0..{PLOT - 1}: gravel lane '
                 f'0..{LANE - 1} and {U1 + 1}..{PLOT - 1}, usable {U0}..{U1}; fenced yard x '
                 f'{FENCE_X[0]}..{FENCE_X[1]}, z {FENCE_Z[0]}..{FENCE_Z[1]}. Roof (not shown) x '
                 f'{ROOF_X[0]}..{ROOF_X[1]}, z {ROOF_Z[0]}..{ROOF_Z[1]}. Flowers drawn flat as icons '
                 f'(tall ones by colour); no bees. Blue dashes: the walk round the hives'),
           guides=loop_guides(),
           labels=[
               L(f'Front hive row, z={fz}: {HIVES_PER_ROW} hives facing north', (HIVE_XS[0] + 0.5, HIVE_Y + 1, fz + 0.5), 'left'),
               L(f'Back hive row, z={bz}: {HIVES_PER_ROW} hives facing south', (HIVE_XS[-1] + 0.5, HIVE_Y + 1, bz + 0.5), 'right'),
               L(f'Honeycomb building posts x {POST_X[0]}, {POST_X[1]} / z {POST_Z[0]}, {POST_Z[1]} (off the walk)',
                 (POST_X[1] + 0.5, cut, POST_Z[0] + 0.5), 'right'),
               L(f'Keeper\'s walk z={WALK_Z[1]} (dirt path)', (HIVE_XS[-2] + 0.5, 0, WALK_Z[1] + 0.5), 'right'),
               L(f'Spruce fence gate x={GATE_X}: path in from the lane',
                 (GATE_X + 0.5, 0.5, FENCE_Z[0] + 0.5), 'left'),
               L('Lantern posts either side of the gate', (GATE_LANTERNS[1] + 0.5, cut, FENCE_Z[0] + 0.5), 'right'),
               L('Flowering azalea', (AZALEAS[1][0] + 0.5, 1, AZALEAS[1][1] + 0.5), 'right'),
               L('Lilac (tall)', (yx0 + 0.5, 0.1, yz0 + 0.5), 'left'),
               L('Peony (tall)', (yx1 + 0.5, 0.1, yz0 + 0.5), 'right'),
               L('Rose bush (tall)', (yx1 + 0.5, 0.1, yz1 + 0.5), 'right'),
               L(f'Flower beds inside the fence: all {len(FLOWERS)} kinds, in pairs',
                 (POST_X[0] - 0.5, 0.1, POST_Z[0] + 0.5), 'left'),
               L(f'Back bed outside the fence (x {BACK_BED[0]}..{BACK_BED[1]}, z {BACK_BED[2]}..{BACK_BED[3]})',
                 (BACK_BED[0] + 3.5, 0.1, BACK_BED[3] + 0.5), 'right'),
               L(f'Back fence z={FENCE_Z[1]} runs into the apiary shed\'s east wall',
                 (LEANTO[1] + 1.5, 0.5, FENCE_Z[1] + 0.5), 'right'),
               L(f'West fence x={FENCE_X[0]} runs into the apiary shed\'s west wall',
                 (FENCE_X[0] + 0.5, 0.5, LEANTO[2] - 1.5), 'left'),
               L('Apiary shed: water cauldron, chest, barrels, honey block, bench',
                 (lean['chest'][0] + 0.5, 1, lean['chest'][1] + 0.5), 'left'),
               L(f'Path to the apiary shed along z={PATH_BACK_Z}', (MID - 0.5, 0, PATH_BACK_Z + 0.5), 'right'),
               L(f'Walk round the hives, east end: x={LOOP_END_X[1]}, z {WALK_Z[0]}..{WALK_Z[1]}',
                 (LOOP_END_X[1] + 0.5, 0, 6.5), 'right'),
               L(f'Walk round the hives, west end: x={LOOP_END_X[0]}, z {WALK_Z[0]}..{WALK_Z[1]}',
                 (LOOP_END_X[0] + 0.5, 0, 7.5), 'left'),
               L('Gravel lane: the walk round the outside', (0.5, 0, 13.5), 'left'),
           ], **kw)


def section(s):
    """Side view of the part x >= SECTION_X: cut through a middle hive (x 7) of
    both rows, seen from the west, with the heights of the stack."""
    w, info = build(with_bees=False)
    x = SECTION_X
    fz, bz = HIVE_ROWS[0][1], HIVE_ROWS[1][1]
    labels = [
        L(f'Beehive y={HIVE_Y} (on the carpet), entrance north', (x, HIVE_Y + 0.5, fz + 0.5), 'right'),
        L(f'Carpet y={CARPET_Y}: laid on the campfire', (x, CARPET_Y + 0.05, fz + 0.5), 'right'),
        L(f'Lit campfire y={CAMPFIRE_Y}, on the walking level', (x, 0.25, fz + 0.5), 'right'),
        L(f'Measured: hive {HIVE_Y - CAMPFIRE_Y} above its campfire, calmed (max {SMOKE_REACH})',
          (x, 1.4, fz - 0.15), 'right'),
        L('Back-row hive, entrance south', (x, HIVE_Y + 0.5, bz + 0.5), 'left'),
        L('Campfire and carpet under it', (x, 0.5, bz + 0.5), 'left'),
        L(f'Dark oak beam y={BEAM_Y} on the back posts (z={POST_Z[1]})',
          (x, BEAM_Y + 0.5, POST_Z[1] + 0.5), 'left'),
        L(f'Roof: deepslate-tile stairs, eaves y={EAVE_Y}, ridge y={RIDGE_Y}',
          (x, RIDGE_Y + 0.5, ROOF_Z[0] + 2.5), 'right'),
        L('Lantern hung under the ridge', (x, RIDGE_Y - 0.5, bz + 0.5), 'left'),
        L(f'Keeper\'s walk: roof y={EAVE_Y + 1} over it, {EAVE_Y + 1} clear rows', (x, 0, WALK_Z[0] + 0.5), 'right'),
    ]
    note = (f'Section at x={x} (a middle hive column of both rows), seen from the west; north '
            f'(the entrance) on the right. Each column (user): campfire y {CAMPFIRE_Y}, carpet y '
            f'{CARPET_Y}, hive y {HIVE_Y}. Heights above the walking level (world Y 93)')
    zr = (ROOF_Z[0] - 1, ROOF_Z[1] + 1)
    guides = [((x, 0, fz - 0.15), (x, HIVE_Y, fz - 0.15), (190, 60, 40))]   # the measured rise
    render(w, ortho('left'), f'{OUT}/apiary_section.png', style=s, scale=SCALE_SECTION,
           clip={'x': (x, None), 'z': zr, 'y': (-1, None)}, ruler=True, grid=True,
           ruler_vtitle='height above ground', ruler_hfmt=lambda z: f'z{z}',
           title='Apiary: section through a hive column (campfire, carpet, hive)', note=note,
           labels=labels, guides=guides)


def cutaway(s, info):
    """The beekeeper's lean-to from the front-left with its roof cut off."""
    w, _ = build(with_bees=False)
    lean = info['leanto']
    x0, x1, z0, z1 = LEANTO
    labels = [
        L('Water cauldron (fill bottles, wash up)', (lean['cauldron'][0] + 0.5, 1, lean['cauldron'][1] + 0.5), 'left'),
        L('Chest: glass bottles, shears', (lean['chest'][0] + 0.5, 0.9, lean['chest'][1] + 0.2), 'left'),
        L('Barrels (honeycomb, honey bottles)', (lean['barrel'][0] + 0.5, 2, lean['barrel'][1] + 0.5), 'right'),
        L('Honey block on display', (lean['honey'][0] + 0.5, 1, lean['honey'][1]), 'left'),
        L('Bench (spruce stairs)', (lean['bench'][0] + 0.9, 0.5, lean['bench'][1] + 0.5), 'right'),
        L(f'Stone-brick back wall on a cobblestone row; open front, {LEANTO_FRONT_H} clear',
          (x0 + 2.5, 2, z1), 'left'),
        L('East side wall (the west wall is cut away)', (x1 + 1, 1.5, z0 + 0.5), 'right'),
        L('Path from the hives', (MID + 0.5, 0, PATH_BACK_Z + 0.5), 'right'),
        L(f'Back fence (z={FENCE_Z[1]}) runs into the east wall', (x1 + 1.5, 0.75, z0 + 0.5), 'right'),
    ]
    note = (f'Cutaway: the apiary shed (x {x0}..{x1}, z {z0}..{z1}) with its roof (y {leanto_roof_y(z0)} at '
            f'the open front, y {leanto_roof_y(z1)} over the back wall) cut off at '
            f'y {LEANTO_BACK_H - 1} and its west wall (x {x0}) cut away, from the front-left')
    render(w, iso('front-left', yaw=ISO_YAW, pitch=40), f'{OUT}/apiary_cutaway.png',
           clip={'x': (x0 + 1, MID + 1), 'z': (z0 - 1, z1 + 1), 'y': (-1, LEANTO_BACK_H - 1)},
           style=s, scale=SCALE_CUT, title='Apiary: cutaway, the apiary shed (the beekeeper\'s lean-to)',
           note=note, labels=labels)


if __name__ == '__main__':
    main()
