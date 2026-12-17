"""Apiary: a beekeeper's yard on one 16 x 16 plot (greymantle style).

    python -m blockrender scenes/greymantle/apiary/apiary.py

    out/apiary_iso.png          the apiary from the front-left (the gate side)
    out/apiary_iso_rear.png     from the back-right: the shed roof's slope and the honey house
    out/apiary_front.png        front elevation with a height ruler
    out/apiary_plan.png         plan: the hives, the flower beds, the paths and the honey house
    out/apiary_section.png      section through the middle hive column and the honey house
                                door: campfire, carpet, hive, the shed roof's heights
    out/apiary_honey_house.png  the honey house in 3D, its roof and front wall cut away

The 3D files (Litematica, structure .nbt, viewer) come from apiary_export.py.

Six beehives in two back-to-back rows of three under an open timber shelter
with a single-pitch deepslate-tile roof, tall at the front (the gate side)
and low at the back, each hive on a yellow carpet laid on a lit campfire (the
smoke keeps the bees calm when the honey is taken). Flower beds on grass ring
the shelter, tall flowers stand in the corners and two flowering azaleas
flank the gate. A spruce fence closes the 12 x 12 usable area, with a gate on
the front (north) lane side and a dirt path from the gate round the hives to
the honey house: a stone-brick house along the back fence line (inside floor
2 x 8) with a course of honeycomb blocks round its walls, a spruce door, a
water cauldron, a chest, barrels, a honey block on display, a honeycomb-block
counter and a bench.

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
other way, tall part in the front." Our reading: the honeycomb building is the
beekeeper's building (the lean-to), now a honey house along the back with an
inside floor of 2 x 8 (USER); the apiary roof is the hive shelter's, now a shed
roof high at the front (USER). Everything else is an ESTIMATE.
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
HIVE_XS = (6, 7, 8)     # ESTIMATE: three hive columns per row, x 6..8 (centre line x 7)
HIVE_ROWS = (('-z', 6), ('+z', 7))      # ESTIMATE: two back-to-back rows: z 6 faces north
                        # (the front beds), z 7 faces south -- entrances outward. One row
                        # further forward than the first proposal (z 7/8), to free z 9 as
                        # the path to the honey house door (USER review: bigger honey house)
MID = HIVE_XS[1]        # COUNT: 7, the centre line (gate, path, lanterns, honey house door)

# ---------------------------------------------------------------- shelter (shed roof, high front)
POST_X = (HIVE_XS[0] - 1, HIVE_XS[-1] + 1)     # COUNT: posts at x 5 and 9, beside the end hives
POST_Z = (HIVE_ROWS[0][1] - 1, HIVE_ROWS[1][1] + 1)   # COUNT: posts at z 5 and 8, so the
                        # cells in front of each hive row stay under the roof (the keeper's walk)
PIER_H = 1              # ESTIMATE: a stone-brick pier block at the foot of each post (y 0)
BACK_BEAM_Y = 5         # ESTIMATE (kept from the first proposal): the back beam at y 5, so the
                        # keeper's walk behind the back row keeps 5 clear rows (y 0..4)
EAVE = 1                # ESTIMATE: the roof overhangs the posts by 1 on every side
ROOF_X = (POST_X[0] - EAVE, POST_X[1] + EAVE)  # COUNT: roof x 4..10 (open sides)
ROOF_Z = (POST_Z[0] - EAVE, POST_Z[1] + EAVE)  # COUNT: roof z 4..9
ROOF_SLOPE = '-z'       # USER (review, Dec 2026: "slant the other way, tall part in the
                        # front"): a single-pitch (shed) roof rising to the FRONT (north, the
                        # gate side, low z) and falling to the back (south)
ROOF_PITCH = 1          # ESTIMATE: one row up per block toward the front (stairs)
BACK_EAVE_Y = BACK_BEAM_Y               # COUNT: 5, the back eave row (z 9) level with the back beam


def roof_y(z):
    """The shed roof's stair row over z (COUNT): y 5 at the back eave (z 9),
    one higher per block toward the front, y 10 at the front eave (z 4)."""
    return BACK_EAVE_Y + (ROOF_Z[1] - z) * ROOF_PITCH


FRONT_EAVE_Y = roof_y(ROOF_Z[0])        # COUNT: 10, the front (high) eave row at z 4
FRONT_BEAM_Y = roof_y(POST_Z[0]) - 1    # COUNT: 8, the front beam (z 5) under its roof row
assert FRONT_EAVE_Y > BACK_EAVE_Y, 'the shed roof must be higher at the front (USER)'

# ---------------------------------------------------------------- fence, gate, path
FENCE = (U0, U1)        # ESTIMATE: spruce fence on the usable area's edge (x, z 2 and 13)
GATE_X = MID            # ESTIMATE: one spruce fence gate on the front (north) side, x 7
GATE_LANTERNS = (GATE_X - 1, GATE_X + 1)   # ESTIMATE: lantern posts either side of the gate
LANTERN_POST_H = 2      # ESTIMATE: fence 2 high, lantern on top (y 2)
CORNER_LANTERN = (U1, U1)                  # ESTIMATE: a third lantern post, back-right corner
PATH_FRONT = (0, POST_Z[0])                # ESTIMATE: dirt path x 7 from the lane to the shelter

# ---------------------------------------------------------------- honey house
HOUSE_IN_W = 8          # USER (review, Dec 2026: "maybe 2x8"): the honey house's inside
HOUSE_IN_D = 2          # floor is 8 blocks along x by 2 deep (our reading of "2x8 honeycomb":
                        # the beekeeper's building, moved and made bigger)
HOUSE_X0 = U0           # ESTIMATE: the west wall stands on the west fence line (x 2)
HOUSE_Z1 = U1           # ESTIMATE: the back wall stands on the back (south) fence line (z 13)
HOUSE_X1 = HOUSE_X0 + HOUSE_IN_W + 1    # COUNT: 11, the east wall (inside x 3..10)
HOUSE_Z0 = HOUSE_Z1 - HOUSE_IN_D - 1    # COUNT: 10, the front wall (inside z 11..12)
HOUSE = (HOUSE_X0, HOUSE_X1, HOUSE_Z0, HOUSE_Z1)   # COUNT: x 2..11, z 10..13 (4 x 10 outside)
HOUSE_FRONT_H = 3       # ESTIMATE: front wall y 0..2; the roof's low edge at y 3
HOUSE_ROOF = 'timber_stairs'   # ESTIMATE: spruce stair roof falling to the front (the style's
                        # small-shed roof), y 3 over the front wall to y 6 over the back wall
HOUSE_DOOR_X = MID      # ESTIMATE: a spruce door in the front wall at x 7, on the centre line
DOOR_PATH_Z = HOUSE_Z0 - 1   # COUNT: 9, one path cell from the keeper's walk to the door
HONEYCOMB_Y = HOUSE_FRONT_H - 1   # ESTIMATE: a course of honeycomb blocks round the walls at
                        # y 2 (the front wall's top course), the house's sign
COUNTER_XS = (8, 10)    # ESTIMATE: a honeycomb-block counter along the back wall, x 8..10

# ---------------------------------------------------------------- planting
TALL_CORNERS = {(3, 3): 'lilac', (12, 3): 'peony', (12, 12): 'rose_bush',
                (12, 11): 'lilac', (12, 10): 'peony'}   # ESTIMATE: tall flowers in the corners
                        # (the back-right ones in the strip beside the honey house)
AZALEAS = ((GATE_X - 1, U0 + 1), (GATE_X + 1, U0 + 1))  # ESTIMATE: flowering azaleas either
                        # side of the path just inside the gate (x 6 and 8, z 3)
FLOWERS = ('dandelion', 'poppy', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy',
           'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'lily_of_the_valley',
           'torchflower')       # ESTIMATE: the bed mix; drawn in 2 x 2 clumps
CLUMP = 2               # ESTIMATE: each bed cell group of 2 x 2 is one flower kind
BEES = ((4, 1, 3), (10, 2, 3), (11, 1, 7), (3, 2, 7), (11, 2, 9))   # view only: a few bees
                        # (entities: not in the 3D files)

ROLES = {'timber_stairs': 'spruce_stairs',      # ESTIMATE: the honey house roof and the bench
         'post': 'spruce_log',                  # ESTIMATE: shelter posts (the style's timber)
         'pier': 'stone_bricks',                # ESTIMATE: shelter pier blocks
         'door': 'spruce_door'}                 # ESTIMATE: the honey house door

# ---------------------------------------------------------------- view
OUT = 'out'
LABEL_SIZE = 24         # ESTIMATE (view only)
SCALE_ISO = 62          # ESTIMATE (view only): px per block, isos
SCALE_FRONT = 64        # ESTIMATE (view only): px per block, front elevation
SCALE_PLAN = 76         # ESTIMATE (view only): px per block, plan
SCALE_SECTION = 110     # ESTIMATE (view only): px per block, the hive-column section
SCALE_CUT = 96          # ESTIMATE (view only): px per block, the honey house cutaway
ISO_YAW = 38            # ESTIMATE (view only)
ISO_PITCH = 28          # ESTIMATE (view only): a little steeper than the towers, to see the beds
SECTION_X = MID         # COUNT (view only): the section keeps x >= 7, cut through the middle
                        # hive column of both rows, seen from the left (west)
PLAN_CUT = HOUSE_FRONT_H - 1    # COUNT (view only): the plan is cut at y 2, under the honey
                        # house roof and the shelter beams (the hive tops show)
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # the gate faces north (as the export)


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


# ---------------------------------------------------------------- ground
def _in_house(x, z):
    return HOUSE[0] <= x <= HOUSE[1] and HOUSE[2] <= z <= HOUSE[3]


def ground(c):
    """Grass on the usable area, the ward's gravel lane round it, and the dirt
    path: in from the gate, round the hives under the shelter, one cell on to
    the honey house door, and the honey house floor."""
    for x in range(PLOT):
        for z in range(PLOT):
            inside = U0 <= x <= U1 and U0 <= z <= U1
            c.put(x, -1, z, 'pad' if inside else 'lane')
    for z in range(PATH_FRONT[0], PATH_FRONT[1] + 1):
        c.put(GATE_X, -1, z, 'path')
    for x in range(POST_X[0], POST_X[1] + 1):           # the keeper's walk round the hives
        for z in range(POST_Z[0], POST_Z[1] + 1):
            c.put(x, -1, z, 'path')
    for z in range(POST_Z[1] + 1, HOUSE_Z0 + 1):         # on to the door (z 9) and its sill
        c.put(HOUSE_DOOR_X, -1, z, 'path')
    for x in range(HOUSE_X0 + 1, HOUSE_X1):              # the honey house floor
        for z in range(HOUSE_Z0 + 1, HOUSE_Z1):
            c.put(x, -1, z, 'path')


def fence(c):
    """Spruce fence on the usable edge, a gate in the front, lantern posts;
    the honey house's west and back walls stand in for the fence there."""
    for x, z in P.perimeter(FENCE[0], FENCE[1], FENCE[0], FENCE[1]):
        if _in_house(x, z):
            continue
        if (x, z) == (GATE_X, FENCE[0]):
            c.put(x, 0, z, 'timber_gate', facing='-z')
        else:
            c.put(x, 0, z, 'timber_fence')
    for x in GATE_LANTERNS:
        P.lantern_post(c, x, 0, FENCE[0], h=LANTERN_POST_H, post='timber_fence')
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
    """Four posts (stone-brick pier, spruce logs) round the hive block: the
    front pair taller (to the front beam at y 8) than the back pair (to the
    back beam at y 5); dark oak side beams stepping down under the roof; a
    single-pitch deepslate-tile roof rising to the front (USER), open on every
    side; two lanterns hung under it between the rows."""
    x0, x1 = POST_X
    z0, z1 = POST_Z
    beam_y = {z0: FRONT_BEAM_Y, z1: BACK_BEAM_Y}
    for x in POST_X:
        for z in POST_Z:
            c.fill(x, 0, z, x, PIER_H - 1, z, 'pier')
            c.fill(x, PIER_H, z, x, beam_y[z] - 1, z, 'post', axis='y')
    for z in (z0, z1):                                    # front and back beams along x
        c.fill(x0, beam_y[z], z, x1, beam_y[z], z, 'beam', axis='x')
    for x in (x0, x1):                                    # side beams step under the roof
        for z in range(z0 + 1, z1):
            c.put(x, roof_y(z) - 1, z, 'beam', axis='z')
    for z in range(ROOF_Z[0], ROOF_Z[1] + 1):
        for x in range(ROOF_X[0], ROOF_X[1] + 1):
            c.put(x, roof_y(z), z, 'roof_stairs', facing=ROOF_SLOPE)
    for _, z in HIVE_ROWS:                                # a lantern over each centre hive
        c.put(MID, roof_y(z) - 1, z, 'lantern', hanging=True)


# ---------------------------------------------------------------- honey house
def honey_house(c):
    """The honey house (USER: inside floor 2 x 8): stone-brick walls on a
    cobblestone course with a course of honeycomb blocks at y 2, a spruce door
    in the front wall, a spruce stair roof falling to the front; inside a
    water cauldron, a chest, barrels, a honey block on display, a
    honeycomb-block counter, a bench and two hanging lanterns."""
    x0, x1, z0, z1 = HOUSE
    h = HOUSE_FRONT_H

    def top(z):                         # the wall's top row under the roof at z
        return h - 1 + (z - z0)

    for x, z in P.perimeter(x0, x1, z0, z1):
        c.fill(x, 0, z, x, top(z), z, 'wall')
        c.put(x, 0, z, 'base')
        if top(z) >= HONEYCOMB_Y:
            c.put_block(x, HONEYCOMB_Y, z, 'honeycomb_block')
    c.door(HOUSE_DOOR_X, 0, z0, facing='-z', hinge='left')
    for z in range(z0, z1 + 1):                          # roof: one row up per block to the back
        for x in range(x0, x1 + 1):
            c.put(x, h + (z - z0), z, HOUSE_ROOF, facing='+z')
    # fittings (inside x 3..10, z 11..12): the back row holds the fittings, the
    # front row is the walk from the door
    zb, zf = z1 - 1, z0 + 1
    c.put_block(x0 + 1, 0, zb, 'water_cauldron')
    c.put_block(x0 + 2, 0, zb, 'chest', facing='-z')
    c.put_block(x0 + 3, 0, zb, 'barrel', facing='-z')
    c.put_block(x0 + 3, 1, zb, 'barrel', facing='-z')
    c.put_block(x0 + 4, 0, zb, 'barrel', facing='-z')
    for x in range(COUNTER_XS[0], COUNTER_XS[1] + 1):
        c.put_block(x, 0, zb, 'honeycomb_block')
    c.put_block(x0 + 1, 0, zf, 'honey_block')
    c.put(x1 - 1, 0, zf, 'timber_stairs', facing='+x')      # bench, seat to the west
    for x in (x0 + 3, x1 - 3):
        c.put(x, h, zf, 'lantern', hanging=True)
    return dict(cauldron=(x0 + 1, zb), chest=(x0 + 2, zb), barrel=(x0 + 3, zb),
                counter=(COUNTER_XS[0], zb), honey=(x0 + 1, zf), bench=(x1 - 1, zf),
                door=(HOUSE_DOOR_X, z0))


# ---------------------------------------------------------------- planting
def _free(c, x, z):
    return c.get(x, 0, z) is None and c.get(x, -1, z) is not None and \
        c.get(x, -1, z).name == 'grass_block'


def planting(c):
    """Tall flowers in the corners, flowering azaleas at the gate, then every
    other free grass cell of the usable area a flower, in 2 x 2 clumps."""
    for (x, z), name in TALL_CORNERS.items():
        c.put_block(x, 0, z, name)
        c.put_block(x, 1, z, name, half='upper')
    for x, z in AZALEAS:
        c.put_block(x, 0, z, 'flowering_azalea')
    n = 0
    for x in range(U0 + 1, U1):
        for z in range(U0 + 1, U1):
            if not _free(c, x, z):
                continue
            k = (x // CLUMP) * 5 + (z // CLUMP) * 3   # every kind shows in the beds
            c.put_block(x, 0, z, FLOWERS[k % len(FLOWERS)])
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
    house = honey_house(c)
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
    return w, dict(hives=cols, house=house, flowers=flowers)


# ---------------------------------------------------------------- views
def style():
    return RenderStyle(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.40)


def note_for(w, info):
    return (f'{len(w)} blocks; one {PLOT} x {PLOT} plot, {U1 - U0 + 1} x '
            f'{U1 - U0 + 1} usable. {len(info["hives"])} hives, each on a {CARPET.replace("_", " ")} '
            f'on a lit campfire (hive {HIVE_Y - CAMPFIRE_Y} above the fire, max {SMOKE_REACH}). '
            f'Hive stack, "flowers around it", the {HOUSE_IN_D} x {HOUSE_IN_W} honey house and the '
            f'front-high roof: the user; every other size an estimate')


def hive_label_point(row):
    facing, z = HIVE_ROWS[row]
    return (HIVE_XS[0] + 0.5, HIVE_Y + 0.5, z if facing == '-z' else z + 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = build()
    s = style()
    note = note_for(w, info)
    zf = HIVE_ROWS[0][1]
    hx0, hx1, hz0, hz1 = HOUSE
    front = [
        L(f'Shed roof, deepslate tiles: tall at the front (y={FRONT_EAVE_Y}), '
          f'low at the back (y={BACK_EAVE_Y})',
          (MID + 0.5, FRONT_EAVE_Y + 1, ROOF_Z[0] + 0.5), 'right'),
        L('Beehives face outward (front row faces north)', (HIVE_XS[2] + 0.6, HIVE_Y + 0.5, zf), 'right'),
        L(f'Yellow carpet on the campfire (y={CARPET_Y})', (HIVE_XS[0] + 0.5, CARPET_Y + 0.06, zf), 'left'),
        L(f'Lit campfire under every hive (y={CAMPFIRE_Y})', (HIVE_XS[0] + 0.5, 0.3, zf), 'left'),
        L(f'Tall front posts (beam y={FRONT_BEAM_Y}) on stone-brick piers',
          (POST_X[1] + 0.5, 4.5, POST_Z[0]), 'right'),
        L('Spruce fence gate, lantern posts', (GATE_X + 0.5, 0.7, FENCE[0] + 0.5), 'right'),
        L('Flowering azaleas at the gate', (AZALEAS[1][0] + 0.5, 1, AZALEAS[1][1]), 'right'),
        L('Tall flowers in the corners: lilac, peony, rose bush', (3.5, 1.6, 3.5), 'left'),
        L('Flower beds round the hives', (10.5, 0.5, 5.5), 'right'),
        L(f'... stepping down to the low back eave (y={BACK_EAVE_Y})',
          (ROOF_X[0], BACK_EAVE_Y + 0.5, ROOF_Z[1] + 0.5), 'left'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/apiary_iso.png',
           style=s, scale=SCALE_ISO, title='Apiary: a beekeeper\'s yard on one 16 x 16 plot (design proposal)',
           note=note, labels=front + [
               L(f'Honey house behind (inside {HOUSE_IN_D} x {HOUSE_IN_W}), honeycomb course',
                 (hx0, HONEYCOMB_Y + 0.5, hz0 + 1.5), 'left'),
               L('Spruce fence round the 12 x 12 yard', (U1 + 1, 0.5, 5.5), 'right'),
               L('Gravel lane (the ward\'s plot border)', (12.5, 0, 0.5), 'right'),
           ])
    elev = [lb for lb in front if not lb.text.startswith(('Flower beds', 'Tall flowers', 'Yellow carpet',
                                                         'Lit campfire', 'Flowering azaleas', '...'))]
    elev += [L(f'Hive on a carpet on a campfire (y {CAMPFIRE_Y}..{HIVE_Y}, behind the fence)',
               (HIVE_XS[0] + 0.5, HIVE_Y + 0.5, zf), 'left'),
             L(f'Back beam y={BACK_BEAM_Y} ({BACK_BEAM_Y} clear rows over the back walk)',
               (POST_X[0] + 0.5, BACK_BEAM_Y + 0.5, POST_Z[1]), 'left'),
             L('Flowering azaleas at the gate', (AZALEAS[0][0] + 0.5, 0.8, AZALEAS[0][1]), 'left'),
             L('Lilac', (3.5, 1.5, 3.5), 'left'), L('Peony', (12.5, 1.5, 3.5), 'right'),
             L(f'Honey house behind: honeycomb course y={HONEYCOMB_Y}, roof y {HOUSE_FRONT_H}..'
               f'{HOUSE_FRONT_H + hz1 - hz0}', (hx0 + 0.5, HONEYCOMB_Y + 0.5, hz0), 'left')]
    render(w, ortho('front'), f'{OUT}/apiary_front.png', style=s, scale=SCALE_FRONT,
           clip={'y': (-1, None)}, ruler=True, grid=True,
           ruler_vtitle='height above ground', title='Apiary: front elevation (north, the gate side)',
           note=note, labels=elev)
    rear(w, s, note)
    plan(w, s, info)
    section(s)
    cutaway(s, info)


def rear(w, s, note):
    hx0, hx1, hz0, hz1 = HOUSE
    labels = [
        L(f'Tall front posts (front beam y={FRONT_BEAM_Y})', (POST_X[1] + 1, 6.0, POST_Z[0] + 0.5), 'left'),
        L(f'Shed roof rises to the front: y={BACK_EAVE_Y} at the back, y={FRONT_EAVE_Y} at the front',
          (ROOF_X[1] + 1, roof_y(ROOF_Z[0] + 2) + 1, ROOF_Z[0] + 2.5), 'right'),
        L(f'Honey house: inside {HOUSE_IN_D} x {HOUSE_IN_W}, spruce roof falling to the front',
          (hx0 + 2.5, HOUSE_FRONT_H + hz1 - hz0 + 0.5, hz1 + 0.5), 'left'),
        L(f'Honeycomb-block course at y={HONEYCOMB_Y} round the walls',
          (hx0 + 4.5, HONEYCOMB_Y + 0.5, hz1 + 1), 'left'),
        L('Stone-brick walls on a cobblestone course, on the fence line',
          (hx1 - 1.5, 0.6, hz1 + 1), 'right'),
        L('Back-right corner: rose bush, lilac, peony; a lantern post', (U1 - 0.5, 1.6, U1 - 1.5), 'right'),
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


def plan(w, s, info):
    w = plan_world(build(with_bees=False)[0])
    kw = dict(style=s, ruler=True, grid=True, compass=ROSE, ruler_vfmt=lambda z: f'z{z}')
    cut = PLAN_CUT
    hs = info['house']
    hx0, hx1, hz0, hz1 = HOUSE
    fz, bz = HIVE_ROWS[0][1], HIVE_ROWS[1][1]
    render(w, ortho('top'), f'{OUT}/apiary_plan.png', clip={'y': (None, cut)}, scale=SCALE_PLAN,
           title=f'Apiary: plan (cut at y={cut}, under the roofs)',
           note=(f'Front (gate, north) at the bottom. Plot x, z 0..{PLOT - 1}: gravel lane '
                 f'0..{LANE - 1} and {U1 + 1}..{PLOT - 1}, usable {U0}..{U1}. Flowers drawn flat as '
                 f'icons (tall ones by colour); no bees'),
           labels=[
               L(f'Front hive row, z={fz}: 3 hives facing north', (HIVE_XS[0] + 0.5, HIVE_Y + 1, fz + 0.5), 'left'),
               L(f'Back hive row, z={bz}: 3 hives facing south', (HIVE_XS[2] + 0.5, HIVE_Y + 1, bz + 0.5), 'right'),
               L(f'Shelter posts x {POST_X[0]}, {POST_X[1]} / z {POST_Z[0]}, {POST_Z[1]}; '
                 f'roof x {ROOF_X[0]}..{ROOF_X[1]}, z {ROOF_Z[0]}..{ROOF_Z[1]}',
                 (POST_X[1] + 0.5, cut, POST_Z[0] + 0.5), 'right'),
               L('Keeper\'s walk in front of each row (dirt path)', (HIVE_XS[2] + 0.5, 0, POST_Z[1] + 0.5), 'right'),
               L(f'Gate x={GATE_X}, path in to the hives', (GATE_X + 0.5, 1, FENCE[0] + 0.5), 'right'),
               L('Lantern posts', (GATE_LANTERNS[0] + 0.5, cut, FENCE[0] + 0.5), 'left'),
               L('Flowering azalea', (AZALEAS[0][0] + 0.5, 1, AZALEAS[0][1] + 0.5), 'left'),
               L('Lilac (tall)', (3.5, 0.1, 3.5), 'left'),
               L('Peony (tall)', (12.5, 0.1, 3.5), 'right'),
               L('Rose bush, lilac, peony (tall flowers, shown by colour)', (12.5, 0.1, 11.5), 'right'),
               L('Flower beds: dandelion, poppy, cornflower, allium, bluet, daisy',
                 (3.5, 0.1, 6.5), 'left'),
               L('... tulips (red, orange, white, pink), lily of the valley, torchflower',
                 (11.5, 0.1, 5.5), 'right'),
               L(f'Honey house x {hx0}..{hx1}, z {hz0}..{hz1}: inside {HOUSE_IN_D} x {HOUSE_IN_W}',
                 (hx0 + 0.5, cut + 1, hz1 - 0.5), 'left'),
               L('Cauldron, chest, barrels; honey block', (hs['chest'][0] + 0.5, 1, hs['chest'][1] + 0.5), 'left'),
               L('Honeycomb-block counter, bench', (hs['counter'][0] + 1.5, 1, hs['counter'][1] + 0.5), 'right'),
               L(f'Spruce door x={HOUSE_DOOR_X}, path from the hives', (HOUSE_DOOR_X + 0.5, 1, hz0 + 0.5), 'right'),
               L('Spruce fence on the usable edge', (U1 + 0.5, 1, 7.5), 'right'),
               L('Gravel lane (plot border)', (0.5, 0, 8.5), 'left'),
           ], **kw)


def section(s):
    """Side view of the part x >= SECTION_X: cut through the middle hive of
    both rows and the honey house door, seen from the west, with the heights
    of the stack and of the shed roof."""
    w, info = build(with_bees=False)
    x = SECTION_X
    fz, bz = HIVE_ROWS[0][1], HIVE_ROWS[1][1]
    hx0, hx1, hz0, hz1 = HOUSE
    labels = [
        L(f'Shed roof, front eave y={FRONT_EAVE_Y} (tall side, north)',
          (x, FRONT_EAVE_Y + 1, ROOF_Z[0] + 0.5), 'right'),
        L(f'Front beam y={FRONT_BEAM_Y} on the taller front posts',
          (x, FRONT_BEAM_Y + 0.5, POST_Z[0] + 0.5), 'right'),
        L(f'Beehive y={HIVE_Y} (on the carpet), entrance north', (x, HIVE_Y + 0.5, fz + 0.5), 'right'),
        L(f'Carpet y={CARPET_Y}: laid on the campfire', (x, CARPET_Y + 0.05, fz + 0.5), 'right'),
        L(f'Lit campfire y={CAMPFIRE_Y}, on the walking level', (x, 0.25, fz + 0.5), 'right'),
        L(f'Measured: hive {HIVE_Y - CAMPFIRE_Y} above its campfire, calmed (max {SMOKE_REACH})',
          (x, 1.4, fz - 0.15), 'right'),
        L('Keeper\'s walk (dirt path)', (x, 0, POST_Z[0] + 0.5), 'right'),
        L(f'Back eave y={BACK_EAVE_Y} (low side, south)', (x, BACK_EAVE_Y + 0.5, ROOF_Z[1] + 0.5), 'left'),
        L(f'Back beam y={BACK_BEAM_Y}: {BACK_BEAM_Y} clear rows over the back walk',
          (x, BACK_BEAM_Y + 0.5, POST_Z[1] + 0.5), 'left'),
        L('Lanterns hung under the roof', (x, roof_y(bz) - 0.6, bz + 0.5), 'left'),
        L('Back-row hive, entrance south', (x, HIVE_Y + 0.5, bz + 0.5), 'left'),
        L('Campfire and carpet under it', (x, 0.5, bz + 0.5), 'left'),
        L(f'Honey house: spruce roof y {HOUSE_FRONT_H}..{HOUSE_FRONT_H + hz1 - hz0}',
          (x, HOUSE_FRONT_H + hz1 - hz0 + 0.5, hz1 + 0.5), 'left'),
        L(f'Honeycomb course y={HONEYCOMB_Y}', (x, HONEYCOMB_Y + 0.5, hz0 + 0.5), 'left'),
        L(f'Spruce door in the front wall (x={HOUSE_DOOR_X})', (x, 1.0, hz0 + 0.1), 'left'),
        L('Honeycomb-block counter', (x + 1, 0.5, hz1 - 0.5), 'left'),
    ]
    note = (f'Section at x={x} (the middle hive column and the honey house door), seen from the '
            f'west; north (the gate) on the right. Each column (user): campfire y {CAMPFIRE_Y}, '
            f'carpet y {CARPET_Y}, hive y {HIVE_Y}. Heights above the walking level (world Y 93)')
    zr = (ROOF_Z[0] - 1, U1 + 1)
    guides = [((x, 0, fz - 0.15), (x, HIVE_Y, fz - 0.15), (190, 60, 40))]   # the measured rise
    render(w, ortho('left'), f'{OUT}/apiary_section.png', style=s, scale=SCALE_SECTION,
           clip={'x': (x, None), 'z': zr, 'y': (-1, None)}, ruler=True, grid=True,
           ruler_vtitle='height above ground', ruler_hfmt=lambda z: f'z{z}',
           title='Apiary: section through a hive column and the honey house', note=note,
           labels=labels, guides=guides)


def cutaway(s, info):
    """The honey house from the front-left, its roof cut off and its front
    wall cut away."""
    w, _ = build(with_bees=False)
    hs = info['house']
    x0, x1, z0, z1 = HOUSE
    labels = [
        L('Water cauldron (fill bottles, wash up)', (hs['cauldron'][0] + 0.5, 1, hs['cauldron'][1] + 0.5), 'left'),
        L('Chest: glass bottles, shears', (hs['chest'][0] + 0.5, 0.9, hs['chest'][1] + 0.2), 'left'),
        L('Barrels (honeycomb, honey bottles)', (hs['barrel'][0] + 1, 1.5, hs['barrel'][1]), 'left'),
        L('Honey block on display', (hs['honey'][0] + 0.5, 1, hs['honey'][1] + 0.5), 'left'),
        L('Honeycomb-block counter', (hs['counter'][0] + 1.5, 1, hs['counter'][1] + 0.3), 'right'),
        L('Bench (spruce stairs)', (hs['bench'][0] + 0.5, 0.5, hs['bench'][1] + 0.5), 'right'),
        L(f'Honeycomb course y={HONEYCOMB_Y} round the stone-brick walls',
          (x1 - 5.5, HONEYCOMB_Y + 0.5, z1), 'left'),
        L(f'Inside floor {HOUSE_IN_D} x {HOUSE_IN_W} (x {x0 + 1}..{x1 - 1}, z {z0 + 1}..{z1 - 1})',
          (x0 + 5.5, 0, z0 + 1.5), 'left'),
        L(f'Lanterns hung from the roof', (hs['bench'][0] - 1.5, HOUSE_FRONT_H + 0.4, z0 + 1.5), 'right'),
        L('Door in the front wall (cut away) at x=7', (HOUSE_DOOR_X + 0.5, 0, z0 + 1), 'right'),
    ]
    note = (f'Cutaway: the honey house (x {x0}..{x1}, z {z0}..{z1}) with its roof cut off at '
            f'y {HOUSE_FRONT_H}, its front wall (z {z0}, with the door) and west wall (x {x0}) cut away, '
            f'from the front-left')
    render(w, iso('front-left', yaw=ISO_YAW, pitch=40), f'{OUT}/apiary_honey_house.png',
           clip={'x': (x0 + 1, x1), 'z': (z0 + 1, z1), 'y': (-1, HOUSE_FRONT_H)},
           style=s, scale=SCALE_CUT, title='Apiary: cutaway, the honey house',
           note=note, labels=labels)


if __name__ == '__main__':
    main()
