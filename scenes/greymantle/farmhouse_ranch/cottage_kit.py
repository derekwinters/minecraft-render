"""The dormer cottage as the farmhouse KIT design: the two approved exteriors (USER:
both designs, original and white, approved for the kit) with the settled interior program inside them.

    base  "Farmhouse cottage, spruce": the original spruce board-and-batten cottage
          (cottage_palettes.OPTIONS['base'], oak fence porch posts)
    a     "Farmhouse cottage, white pale oak": the white farmhouse
          (cottage_palettes.OPTIONS['a'])

Both share one plan; only the materials differ (EXTERIOR from the approved palette,
INTERIOR from INTERIORS below). The exterior is exterior_studies.design1 exactly as
approved: house 8 x 6 (x 4..11, z 6..11), full-width front porch 8 x 2 (z 4..5),
1.5 storeys with two dormers, on the single 16 x 16 farmhouse plot with its grass ring.
The interior only adds blocks inside the walls, opens the knee wall behind each dormer
window (hidden from outside) and digs the basement under the plot.

The settled requirements (USER, Dec 2026) and how they are met:
  * all storage in a BASEMENT reached by real stairs, no ladders, built like the castle's
    other storage cellars (USER: "Basement storage should look [like the] others. One section,
    not two, with the iron door entrance. Double chests along the walls"; "That doesn't look
    like the other basements"): the golem cellar's "one room" model in its own castle stone
    (deepslate bricks, diorite band, polished-deepslate floor). USER (Dec 2026): "I want the
    big stonemason basement everywhere": the cellar is the stonemason vault under the WHOLE
    16 x 16 plot (14 x 14 inside), built by the shared castlekit builder. The straight cellar
    stair of 7 steps (unchanged) runs down a vestibule along the east column; ONE iron door
    (a polished blackstone button each side) at its foot opens into the one storage room
    that wraps round the vestibule: 45 labelled double chests (33 in columns 3 high along
    the four rings over a sunken strip, spacer pillars between columns, solid corner
    pillars; 12 on the stonemason's inner spine, 2 high both faces), frames on the diorite
    band, ONE copper chest and its golem (the vault rule: the foot of the spine's east
    middle column, fed from behind), the reference's drop from the kitchen (a deposit
    barrel under the main stair, a hopper line in the subfloor and down the spine's core
    into the copper chest's back), the compost bay and the tool and feed store;
  * main level decorative and functional: kitchen run (sink, smoker, furnace, crafting
    table), the hearth in the existing chimney, a dining table with three chairs;
  * three beds upstairs in the half storey, under the dormers, reached by a straight
    stair of 5 steps;
  * welcoming, not industrial: wood floors and furniture, a brick hearth, no slate,
    deepslate or cobble in the house (the underground storage cellar is castle stone).

The two stairs share the back row (z 10): the main stair climbs east along the back wall,
from beside the dining table to the upper landing in the south-east corner (x 10, z 10);
the cellar stair starts under that landing, past the main stair's tall end, and runs down
toward the front along the east wall (x 10) to the iron door under the porch.

Frame: the plot's (exterior_kit / ranch_kit): x 0..15 west -> east, z 0..15 north (front,
-z) -> south, y 0 = the yard's walking level (grass top; grass blocks at y -1). Inclusive
ranges throughout.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import exterior_kit as X                                 # noqa: E402
import exterior_studies as S                             # noqa: E402
import cottage_palettes as CP                            # noqa: E402
import ranch_kit as K                                    # noqa: E402
from castlekit import parts as P                         # noqa: E402
import golem_house as GH                                 # noqa: E402
import vault_palettes as VP                              # noqa: E402

# ---------------------------------------------------------------- the two kit designs
DESIGNS = {                  # USER (approved): palette key in cottage_palettes.OPTIONS
    'base': dict(slug='spruce', name='Farmhouse cottage, spruce',
                 short='Spruce cottage'),
    'a': dict(slug='white-pale-oak', name='Farmhouse cottage, white pale oak',
              short='White pale-oak cottage'),
}

# ---------------------------------------------------------------- vertical frame
F = X.FLOOR                  # ESTIMATE (approved exterior): main level y 1, one step above the yard
UP = S.D1_GIRT_Y + 1         # PROPOSAL: upper floor walking level y 6: the loft floor is one board
                             # (y 5) on the girt line, so the main level keeps 4 clear rows (y 1..4)
                             # and the approved half-storey side windows (y 6..7) stay at sill height.
                             # (A 2-thick floor would leave 3 clear rows downstairs; see README)
B = -6                       # PROPOSAL: basement walking level y -6: 4 clear rows (y -6..-3), a
                             # stone-brick ceiling slab at y -2 under the yard's own ground (y -1,
                             # grass left in place), floor y -7 on a slab y -8; the sunken strip
                             # and the bottom chests one row lower (floor y -8, slab y -9)
HEADROOM = K.HEADROOM        # USER (settled, ranch_kit): 3 clear rows over every step

# ---------------------------------------------------------------- the house (from the approved exterior)
BODY = S.D1_BODY             # USER (approved): walls x 4..11, z 6..11
INNER = (BODY[0] + 1, BODY[1] - 1, BODY[2] + 1, BODY[3] - 1)   # DERIVED: x 5..10, z 7..10 (6 x 4)
CHIMNEY = S.D1_CHIMNEY       # USER (approved): stack at (9, 9), from the main floor up
DORMER_ALCOVES = [(dx + 1, BODY[2]) for dx in S.D1_DORMERS]    # DERIVED: knee wall opened behind
                             # each dormer window: (5, 6) and (10, 6), y 6..7 (hidden from outside)
FRONT_DOOR = (S.D1_DOOR_X, BODY[2])        # USER (approved): (8, 6)
BACK_DOOR = (S.D1_BACK_DOOR_X, BODY[3])    # USER (approved): (8, 11)

# ---------------------------------------------------------------- stairs
STAIR_ROW = INNER[3]         # PROPOSAL: the main stair climbs east along the back row z 10
UP_X0 = INNER[0]             # PROPOSAL: its lowest tread at x 5; 5 treads (y 1..5) to x 9,
                             # upper landing (10, 10) at y 6
UP_FOOT = (INNER[0], STAIR_ROW - 1)   # PROPOSAL: foot landing beside the first tread, (5, 9)
CELLAR_X = INNER[1]          # PROPOSAL: the cellar stair runs down the east column x 10
CELLAR_TOP_Z = STAIR_ROW     # PROPOSAL: top tread (10, 10) flush with the main floor (y 0), under
                             # the upper landing; 7 treads down toward the front to (10, 4) at y -6
CELLAR_TOP_LANDING = (CELLAR_X - 1, STAIR_ROW)   # PROPOSAL: step onto it from (9, 10), under the
                             # main stair's tall end (4 clear rows)

# ---------------------------------------------------------------- main level (all PROPOSAL)
KITCHEN = [(5, 7, 'cauldron', dict(level=3, fill='water')),     # sink under the front window
           (6, 7, 'smoker', dict(facing='+z', lit=True)),
           (7, 7, 'furnace', dict(facing='+z', lit=True)),
           (6, 10, 'crafting_table', {})]                        # tucked under the 2nd stair tread
TABLE = [(6, 8), (6, 9)]     # PROPOSAL: dining table (top slabs), a candle and a cake on it
CHAIRS = [(5, 8, '-x'), (7, 8, '+x'), (7, 9, '+x')]   # PROPOSAL: chairs (stairs, back to facing)
HALL_X = S.D1_DOOR_X         # DERIVED: the front and back doors line up: a runner down x 8
WELL_RAIL = [(9, 7)]         # PROPOSAL: fence between the hall and the cellar well (z 8 and z 9 are
                             # the chimney breast and the hearth)
HEARTH_BREAST = (9, 8)       # PROPOSAL: brick breast in front of the stack, main level only
MAIN_LAMPS = [(6, 8), (8, 7)]            # PROPOSAL: lanterns hung from the loft floor (y 4)

# ---------------------------------------------------------------- upper floor (all PROPOSAL)
BEDS = [(6, 7, '-x'), (7, 7, '+x'), (9, 7, '+x')]   # foot cell, pillow direction: three beds end
                             # to end along the front wall, heads under the two dormers
UP_RAIL = [(6, 9), (7, 9), (8, 9)]       # fence along the open stair well (z 10)
UP_SHELF = (5, 10)           # bookshelf closing the well's west end
UP_TABLE = (5, 9)            # bedside table with a candle
UP_LAMPS = [(7, 8), (10, 9)]             # lanterns hung under the roof (y 9)

# ---------------------------------------------------------------- basement (layout PROPOSAL)
# USER (Dec 2026): "Basement storage should look [like the] others. One section, not
# two, with the iron door entrance. Double chests along the walls." and, of the first try in
# cottage materials, "That doesn't look like the other basements". So the cellar is the
# castle's golem cellar, model "one room" (GOLEM_VARIANTS.md; golem_house.u1_room, ported
# block for block as castlekit/forms/workshop_vault._vault_room), in ITS materials (option B
# "deep vault", the greymantle vault_* roles: deepslate-brick walls on a deepslate-tile base
# course, polished-deepslate floor, polished-diorite frame band and sunken-strip floor,
# deepslate-tile pillars and cornice, stone-brick slabs, polished-diorite stairs) and ITS
# proportions: one room behind ONE iron door off the stair vestibule, a polished-blackstone
# button each side; double-chest columns 3 high along the walls over a 1-row sunken strip,
# a full-block spacer pillar between columns, solid corner pillars; item frames on the band
# (left = lower chest, right = upper chest) and on the bottom chest's front in the strip;
# a copper input chest and a golem per bay; lanterns hung from the cornice row. Underground,
# the castle stone is fine; the welcoming-materials rule is for the house above.
VAULT = VP.OPTIONS['B']      # HOUSE STYLE (golem_house OPT 'B' = greymantle vault_*): materials
VAULT_STAIRS = GH.stairs_for_floor(VAULT)   # HOUSE STYLE: polished diorite stairs (the vault's)
# USER (Dec 2026): "I want the big stonemason basement everywhere": the cellar runs under
# the WHOLE plot and is built like the stonemason vault (castlekit/forms/workshop_vault), by the
# same builder (castlekit parts.storage_cellar): wall runs of double-chest columns 3 high over the
# sunken strip, the stonemason's inner chest spine, ONE copper chest and golem (COPPER_COLUMN: the
# vault rule), the reference's drop (a deposit barrel on the floor above, a hopper line into the
# copper chest from behind) where the floor above has room. The stair, the iron door and the house above
# are unchanged.
CELLAR = (0, 15, 0, 15)      # USER ("the big stonemason basement everywhere"): the 1-thick ring on
                             # the plot EDGE (x, z 0..15), 14 x 14 inside, under the house, porch,
                             # grass ring and lanes (as the stonemason vault); the lanes' and the
                             # yard's ground (y -1) stays on top of the ceiling slab
VEST_WALL_X = CELLAR_X - 1   # HOUSE STYLE (unchanged): the vestibule wall x 9 (the iron door in it)
VEST_EAST_X = CELLAR_X + 1   # PROPOSAL: the flight's east wall x 11 (was the cellar's east ring)
VESTIBULE = ([(VEST_WALL_X, z) for z in range(1, 12)] +          # PROPOSAL: solid round the
             [(VEST_EAST_X, z) for z in range(1, 12)] +          # flight (x 10, z 4..10) and its
             [(CELLAR_X, 1), (CELLAR_X, 2), (CELLAR_X, 11)])     # foot (10, 3): walls x 9 and
                             # x 11 (z 1..11), the end past the foot (z 1..2) and behind the top
ROOM = (CELLAR[0] + 1, CELLAR[1] - 1, CELLAR[2] + 1, CELLAR[3] - 1)   # DERIVED: x, z 1..14: the
                             # ONE storage room wraps round the vestibule (west, back and east)
IRON_DOOR = (VEST_WALL_X, 3)  # HOUSE STYLE (unchanged): the iron door (9, 3), beside the stair's
                             # foot (10, 3); you step through west onto (8, 3)
BAND_UP = GH.BAND_UP         # HOUSE STYLE (golem_house): frame band at floor + 2 (y -4)
CORNICE_UP = GH.CORNICE_UP   # HOUSE STYLE (golem_house): cornice course at floor + 3 (y -3)
CHEST_HIGH = 3               # HOUSE STYLE (golem_house U1_HIGH, USER "3 high if I have a stair
                             # drop"): the bottom chest one row down (y -7) over the sunken strip
SPACER = True                # HOUSE STYLE (golem_house U1_SPACER): a full block between columns
LOW = B - 1 if CHEST_HIGH == 3 else B   # DERIVED: the bottom chest row (y -7)
CORNERS = [(1, 1), (2, 1), (1, 2), (1, 13), (1, 14), (2, 14), (13, 14), (14, 14), (14, 13),
           (8, 1)]           # HOUSE STYLE: solid corner and end pillars (the stonemason's L-pillars)
CROPS = ['wheat', 'carrot', 'potato', 'beetroot', 'wheat_seeds', 'beetroot_seeds',
         'pumpkin_seeds', 'sugar', 'paper']                      # PROPOSAL (unchanged program)
# USER (golem reach, Jan 2027): a vault starts 2 high (a column's third row is a later expansion),
# so the 10 double chests the golem walks to first, in those two rows, hold the crops, each
# labelled: the spine's east face round the copper column, the back run's two near columns (walk
# and sunk rows) and the spine's west face by the stair; after 10 misses the golem wanders and
# tries the rest (the third rows, a second chest of the busiest crops; the far chests), sorted slower
BACK_COLUMNS = [('sugar', 'wheat', 'paper'),                     # PROPOSAL: per column in cell
                ('beetroot_seeds', 'potato', 'pumpkin_seeds'),   # order (x 4..5, 7..8, 10..11):
                ('melon', 'carrot', 'hay_block')]                # (walk row, row over it, sunk row)
SPINE_ITEMS = [None, None, None, None, 'pumpkin', None,         # PROPOSAL: the west face, then the
               'potato', 'beetroot', None, 'wheat', 'wheat_seeds', 'carrot']   # east, column by
                             # column along z (5..6, 8..9, 11..12), walk row then the row over it
                             # (the east face's 8..9 walk row is the copper chest)
ANIMAL = ['egg', 'feather', 'leather', 'wool_white', 'raw_meat', 'raw_chicken']   # PROPOSAL
RUNS = [                     # PROPOSAL: wall runs (8-10 cells: 3 columns of 3 double chests, at
    # most 9 per golem); id, title, chest-row cells in order, chest facing, wall side, into the
    # room, copper chest, its facing, golem, frame icons in fill order (None: spare, unlabelled)
    dict(id='back', title='Crops and seeds (fed by the kitchen drop)', face='-z', wall='+z',
         into=(0, -1), run=[(x, 14) for x in range(3, 13)],     # back ring under the back yard
         copper=(7, 10), copper_face='+z', golem=(7, 11), items=CROPS, col_items=BACK_COLUMNS),
    dict(id='east', title='Animal products', face='-x', wall='+x', into=(-1, 0),
         run=[(14, z) for z in range(12, 4, -1)],                # east ring (z 5..12)
         copper=(12, 5), copper_face='+x', golem=(12, 6), items=ANIMAL + [None] * 3),
    dict(id='west', title='Spare (west ring)', face='+x', wall='-x', into=(1, 0),
         run=[(1, z) for z in range(3, 13)],                     # west ring
         copper=(3, 7), copper_face='-x', golem=(3, 6), items=[None] * 9),
    dict(id='front', title='Spare (front ring)', face='+z', wall='-z', into=(0, 1),
         run=[(x, 1) for x in range(3, 8)],                      # front ring, under the porch steps
         copper=(5, 3), copper_face='-z', golem=(6, 3), items=[None] * 6,
         col_items=[(None, None, None), ('bone_meal', None, 'wheat')]),   # PROPOSAL: x 6..7 as far
                             # as the bay's 10th (the golem's 7 steps): labelled so it is never empty
]
SPINE = dict(along='z', span=(5, 12), mid=5, high=2,        # HOUSE STYLE (the stonemason's inner
             sides=[(4, '-x', '+x'), (6, '+x', '-x')])       # spine): a wall x 5, z 5..12, band on
                             # top, chests 2 high both faces (3 columns a face, spacers z 7, 10;
                             # the drop's copper chest (7, 10) stands in front of a spacer)
SPINE_BAYS = [               # PROPOSAL: one golem per spine face (6 double chests each)
    dict(id='spine_west', title='Spare (spine, west face)', copper=(3, 3), copper_face='+z',
         golem=(3, 4)),
    dict(id='spine_east', title='Spare (spine, east face)', copper=(8, 6), copper_face='-x',
         golem=(7, 6)),
]
DROPS = {'back': dict(top=0, item='wheat')}   # PROPOSAL: the reference's drop where the floor
                             # above has room: the deposit barrel on the main floor at (7, 10)
                             # (y 1, under the main stair's 3rd step, beside the crafting table),
                             # a hopper column from the floor (y 0) into the crops' copper chest.
                             # Every other copper chest is under the porch, the house walls, the
                             # furniture or the approved yard: no drop (carry it down)
BAYS = RUNS + SPINE_BAYS
COPPER_COLUMN = dict(        # USER (vault rule): ONE copper chest per vault, inside the iron door,
    cells=((6, 8), (6, 9)),  # at the foot of a standard chest column, fed from behind. PROPOSAL:
    facing='+x',             # the spine's east-face middle column (x 6, z 8..9), its bottom row;
    fed=(6, 9),              # the hoppers come down the spine's core behind it (x 5, z 9), fed
    barrel=(7, 1, 10),       # from the kitchen's deposit barrel (the reference drop, DROPS) by a
    line=((7, 0, 10), (7, -1, 10), (7, -1, 9), (5, -1, 9)),   # line in the subfloor (y -1)
    item='wheat')            # None: a copper chest and golem per bay (BAYS)
STRIP = ([(2, z) for z in range(2, 14)] + [(x, 13) for x in range(3, 14)] +    # HOUSE STYLE: the
         [(13, z) for z in range(5, 13)] + [(x, 2) for x in range(3, 8)])     # sunken strip, 1
                             # wide in front of each run (floor y -8, diorite)
STEP_STAIRS = [((2, 9), '+x'), ((9, 13), '-z'), ((13, 10), '-x'), ((5, 2), '+z')]   # HOUSE
                             # STYLE (U1_STEP_STAIRS): a step stair out of each side of the strip
                             # up to the floor, each in front of a spacer pillar
COMPOST = dict(columns=(12, 14), chest=13, z=1)   # PROPOSAL: front-east corner: barrel > hopper >
                             # composter > hopper into the bone meal chest (13, 1)
BACK_STORE = dict(barrels=(14, 3, ('shears', 'wheat')), hay=(14, 4, 2),   # PROPOSAL: east ring,
                  racks=[((14, 3), '+x', ('axe', 'shovel')),   # front end: the tool barrel under
                         ((14, 4), '+x', ('pickaxe', 'hoe'))])  # the feed barrel, a 2-high hay
                             # stack, and the tool racks (frames on the band and the cornice)
CELLAR_LAMPS = [(3, 8), (7, 7), (9, 12), (12, 9), (12, 3), (5, 4)]   # PROPOSAL:
                             # lanterns hung at the cornice row over the aisles
VEST_LAMP = (CELLAR_X, IRON_DOOR[1])           # HOUSE STYLE: lantern over the stair's foot (y -3)
BUTTON = GH.BUTTON           # HOUSE STYLE: polished blackstone (golems press copper buttons only)

# ---------------------------------------------------------------- interior materials per design
INTERIORS = {
    # PROPOSAL: warm oak floors and dark-oak furniture against the spruce walls, spruce stairs,
    # red rugs; brick hearth (its chimney). The cellar is the castle's (VAULT), both designs
    'base': dict(floor='oak_planks', subfloor='spruce_planks', loft='oak_planks',
                 chair='dark_oak_stairs', table='dark_oak_slab', rail='oak_fence',
                 tread='spruce_stairs', carpet='red_carpet',
                 beds=('red_bed', 'blue_bed', 'red_bed'), hearth='bricks',
                 summary='Oak floors, dark-oak table and chairs, spruce stairs, red rugs, red and '
                         'blue beds; storage cellar in castle stone (deepslate-brick walls, '
                         'diorite band)'),
    # PROPOSAL: spruce floors (its spruce porch deck), pale-oak furniture and rails, dark-oak
    # stairs (its roof and door), green rugs (its green shutters), white and green beds;
    # red-brick hearth (its chimney)
    'a': dict(floor='spruce_planks', subfloor='spruce_planks', loft='spruce_planks',
              chair='pale_oak_stairs', table='pale_oak_slab', rail='pale_oak_fence',
              tread='dark_oak_stairs', carpet='green_carpet',
              beds=('white_bed', 'green_bed', 'white_bed'), hearth='bricks',
              summary='Spruce floors, pale-oak table, chairs and rails, dark-oak stairs, green '
                      'rugs, white and green beds; storage cellar in castle stone (deepslate-brick '
                      'walls, diorite band)'),
}
STORE_BLOCKS = K.STORE_BLOCKS
FRAME_WALL = K.FRAME_WALL


# ---------------------------------------------------------------- treads
def up_treads():
    """Main stair, lowest first: (x, y, z), climbing +x from F to UP along the back row."""
    return [(UP_X0 + k, F + k, STAIR_ROW) for k in range(UP - F)]


def cellar_treads():
    """Cellar stair, lowest first (climbing +z): from the basement (B) up to the main
    floor (top tread at y 0, flush with it, at (10, 10))."""
    n = 0 - B + 1
    return [(CELLAR_X, B + k, CELLAR_TOP_Z - (n - 1) + k) for k in range(n)]


def up_landing():
    x, y, z = up_treads()[-1]
    return (x + 1, z)


def cellar_foot():
    x, y, z = cellar_treads()[0]
    return (x, z - 1)


# ---------------------------------------------------------------- the design
def shell_builder(key):
    """The approved exterior alone (what cottage_palettes renders)."""
    return CP.builder(key)


def builder(key):
    """Exterior (approved) + interior + basement, for exterior_kit.assemble."""
    name, pal, cap = CP.OPTIONS[key]
    I = INTERIORS[key]

    def b(c):
        info = S.design1(c, pal, title=DESIGNS[key]['name'], materials=cap[0])
        info.update(interior(c, info, I))
        info.update(key=key, palette=pal, interior=I, design=DESIGNS[key])
        return info
    return b


WARD_ID = 'farmhouse'         # USER (Dec 2026, "put the farmhouse where the lava house was"): the
                             # cottage's placement id in ward 1 (wards/v10_ward.json, plot (3, 2))


def ward():
    """The cottage's own plot (wards/farmhouse_plot.json: pads, lanes, plot frame) set in the
    world where ward 1 places the farmhouse (its chunk, walking level and facing), so the
    cottage's renders and 3D files use the ward's world coordinates."""
    from castlekit import Ward
    wd = K.ward()
    v10 = Ward('v10_ward')
    x0, _, z0, _ = v10.module_box(WARD_ID)
    X0, Z0 = v10.xz(x0, z0)
    vw = v10.world()
    wd.data['world'].update(chunk=[X0 // 16, Z0 // 16], walk_y=vw['walk_y'], facing=vw['facing'])
    return wd


def assemble(key, wd=None):
    return X.assemble(builder(key), wd or ward())


def interior(c, info, I):
    x0, x1, z0, z1 = INNER
    M = info['M']
    # ---- main floor (y 0) and its subfloor (y -1) inside the walls, then the basement under
    # the plot (it digs below y -1; the drop's hopper column runs up through the floor), stairs
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.put(x, 0, z, I['floor'])
            c.put(x, -1, z, I['subfloor'])
    cel = basement(c, I)
    # loft floor: one board on the girt line (y 5)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) != CHIMNEY:
                c.put(x, UP - 1, z, I['loft'])
    # dormer alcoves: open the knee wall behind each dormer window
    for ax, az in DORMER_ALCOVES:
        for y in range(UP, S.D1_WALL_TOP + 1):
            c.remove(ax, y, az)
    # ---- the main stair: 5 treads along the back row, open underneath (the back door
    # passes under its 4th tread), HEADROOM clear over each (holes in the loft floor)
    ut = up_treads()
    for x, y, z in ut:
        c.put(x, y, z, I['tread'], facing='+x')
        c.clear(x, y + 1, z, x, y + HEADROOM, z)
    # ---- the cellar stair: 7 treads down the east column, solid under each, HEADROOM
    # clear over each; the vault's polished-diorite stairs below the main floor, the house's
    # own tread at the top (flush with the main floor, part of it) (the open well in the main floor, through the ceiling under the porch)
    ct = cellar_treads()
    for x, y, z in ct:
        if y > B:
            c.fill(x, B, z, x, min(y - 1, -2), z, VAULT['wall'])    # castle stone below the
            if y - 1 >= -1:                                         # house, its subfloor at y -1
                c.put(x, -1, z, I['subfloor'])
        c.put(x, y, z, VAULT_STAIRS if y < 0 else I['tread'], facing='+z')
        c.clear(x, y + 1, z, x, y + HEADROOM, z)
    # ---- hearth: breast in front of the stack, a campfire in its base, the opening over it
    hx, hz = CHIMNEY
    bx, bz = HEARTH_BREAST
    for y in range(F, UP - 1):
        c.put(bx, y, bz, I['hearth'])
    c.put(hx, F, hz, 'campfire', lit=True, facing='-x')
    c.remove(hx, F + 1, hz)
    # ---- rails
    for x, z in WELL_RAIL:
        c.put(x, F, z, I['rail'])
    # ---- kitchen, dining, hall runner, lights
    for x, z, blk, kw in KITCHEN:
        c.put(x, F, z, blk, **kw)
    for x, z in TABLE:
        c.put(x, F, z, I['table'], half='top')
    c.put(TABLE[0][0], F + 1, TABLE[0][1], 'candle', lit=True)
    c.put(TABLE[1][0], F + 1, TABLE[1][1], 'cake')
    for x, z, f in CHAIRS:
        c.put(x, F, z, I['chair'], facing=f)
    for z in range(z0, z1 + 1):
        c.put(HALL_X, F, z, I['carpet'])
    for x, z in MAIN_LAMPS:
        c.put(x, UP - 2, z, 'lantern', hanging=True)
    # ---- upstairs: three beds, rails round the well, a bedside table, lights, flowers
    beds = []
    for (x, z, f), blk in zip(BEDS, I['beds']):
        P.bed(c, x, UP, z, blk, f)
        beds.append((x, z, blk, f))
    for x, z in UP_RAIL:
        c.put(x, UP, z, I['rail'])
    c.put(UP_SHELF[0], UP, UP_SHELF[1], 'bookshelf')
    tx, tz = UP_TABLE
    c.put(tx, UP, tz, I['table'], half='top')
    c.put(tx, UP + 1, tz, 'candle', lit=True)
    for x in range(x0, x1 + 1):
        c.put(x, UP, z0 + 1, I['carpet'])
    for ax, az in DORMER_ALCOVES:
        c.put(ax, UP, az, 'flower_pot', plant='red_tulip' if ax < 8 else 'cornflower')
    for x, z in UP_LAMPS:
        c.put(x, info['tops'][(x, z)] - 1, z, 'lantern', hanging=True)
    return dict(up=UP, B=B, inner=INNER, up_treads=ut, up_landing=up_landing(),
                up_foot=UP_FOOT, treads=ct, landing=CELLAR_TOP_LANDING, foot=cellar_foot(),
                beds=beds, hearth=CHIMNEY, kitchen=KITCHEN, cellar=cel,
                front_door=FRONT_DOOR, back_door=BACK_DOOR)


def cellar_spec():
    """The basement as a castlekit parts.storage_cellar spec (the stonemason vault's builder)."""
    INTO = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
    x0, x1, z0, z1 = CELLAR
    vest = {(CELLAR_X, z) for z in range(IRON_DOOR[1], CELLAR_TOP_Z + 1)}
    room = {(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)} - set(VESTIBULE) - vest
    band_cells = [q for q in VESTIBULE if any((q[0] + a, q[1] + b) in room for a, b in INTO.values())]
    coppers = {}
    for r in ([] if COPPER_COLUMN else BAYS):
        d = DROPS.get(r['id'])
        coppers[r['id']] = dict(at=r['copper'], facing=r['copper_face'], golem=r['golem'],
                                golem_facing=r['copper_face'], drop=bool(d), barrel=bool(d),
                                **({'top': d['top'], 'barrel_item': d['item']} if d else {}))
    dx, dz = IRON_DOOR
    band = B + BAND_UP
    roles = {'vault_wall': VAULT['wall'], 'vault_wall_base': VAULT['wall_base'],
             'vault_slab': VAULT['slab'], 'vault_floor': VAULT['floor'],
             'vault_floor_line': VAULT['floor_line'], 'vault_frame': VAULT['frame'],
             'vault_trim': VAULT['trim'], 'vault_stairs': VAULT_STAIRS, 'vault_button': BUTTON,
             'lantern': 'lantern'}
    return dict(
        ring=CELLAR, chest_high=CHEST_HIGH, spacer=SPACER, band_up=BAND_UP, cornice_up=CORNICE_UP,
        solid=VESTIBULE, band_cells=band_cells, treads=[], door=(dx, dz, '+x', 'left'),
        buttons=[((dx - 1, band, dz), '+x'),                   # room side, over the door
                 ((CELLAR_X, band, dz), '-z')],                # at the foot, on the wall past it
        runs=[dict(bay=r['id'], cells=r['run'], face=r['face'], wall=r['wall'], into=r['into'],
                   items=r['items'], **({'col_items': r['col_items']} if COPPER_COLUMN and r.get('col_items')
                                        else {})) for r in RUNS],
        pillars=CORNERS, strip=set(STRIP), step_stairs=STEP_STAIRS,
        spines=[dict(SPINE, bays=[b['id'] for b in SPINE_BAYS], **({'items': SPINE_ITEMS} if COPPER_COLUMN else {}))],
        coppers=coppers,
        column=COPPER_COLUMN or None, lanterns=CELLAR_LAMPS + [VEST_LAMP], frames='labelled', roles=roles)


def basement(c, I):
    """The cellar under the whole plot, built like the stonemason vault by the shared
    castlekit builder (parts.storage_cellar_shell + storage_cellar, the golem house's 'one
    room' model): ring and slabs, the vestibule round the stair, band and cornice, the iron
    door and its buttons, wall runs split into columns and spacers, the sunken strip,
    pillars, chests and their frames, the inner spine, copper chests, golems and the drop,
    lanterns; then the compost bay and the tool and feed store. Call after the floors above
    (the drop's hopper column runs up through them). Returns info."""
    V = VAULT
    C = B
    band, corn = C + BAND_UP, C + CORNICE_UP
    S_ = cellar_spec()
    P.storage_cellar_shell(c, CELLAR, C, roles=S_['roles'], dig=True, low=LOW)
    out = P.storage_cellar(c, S_, C)

    def frame(x, y, z, w, item):
        c.put(x, y, z, 'item_frame', wall=w, item=item)

    columns = out['columns']
    bays = []
    for r in BAYS:
        cp = out['coppers'].get(r['id'], dict(drop=False, barrel=None))
        bays.append(dict(r, chests=[q for q in columns if q['bay'] == r['id']],
                         drop=cp['drop'], barrel=cp['barrel'],
                         items=[q['item'] for q in columns if q['bay'] == r['id']]))
    # ---- compost bay (front-east corner), tool and feed store (east ring, front end)
    store = []
    bz, bx = COMPOST['z'], COMPOST['chest']
    for cx in COMPOST['columns']:
        c.put(cx, C + 3, bz, 'barrel')
        c.put(cx, C + 2, bz, 'hopper', facing='down')
        c.put(cx, C + 1, bz, 'composter', level=3, fill='compost')
        c.put(cx, C, bz, 'hopper', facing='+x' if cx < bx else '-x')
    c.put(bx, C, bz, 'chest', facing='+z')
    frame(bx, band, bz, '-z', 'bone_meal')
    store.append((bx, bz, 'compost', 'bone_meal'))
    sx, sz, items = BACK_STORE['barrels']
    for k, item in enumerate(items):
        c.put(sx, C + k, sz, 'barrel')
        frame(sx - 1, C + k, sz, '+x', item)            # on the barrel's front
        store.append((sx, sz, 'tool' if k == 0 else 'feed', item))
    hx, hz, hh = BACK_STORE['hay']
    for k in range(hh):
        c.put(hx, C + k, hz, 'hay_block', axis='y')
    for (x, z), w, (lo, hi) in BACK_STORE['racks']:
        frame(x, band, z, w, lo)
        frame(x, corn, z, w, hi)
    sp = out['spines'][0] if out['spines'] else None
    return dict(box=CELLAR, room=ROOM, door=IRON_DOOR, buttons=out['buttons'], bays=bays,
                columns=columns, store=store, pillars=out['pillars'], strip=out['strip'],
                low=LOW, spacers=[q for r in out['runs'] for q in r['spacers']],
                spine=[q for s in out['spines'] for q in s['pillars']], coppers=out['coppers'],
                copper=out['copper'], tops=out['tops'], runs=out['runs'], spines=out['spines'])


# ---------------------------------------------------------------- the exterior zone (tests, docs)
def interior_zone(tops):
    """Positions the interior may change: inside the walls from the subfloor (y -1) up to
    just under the roof, the two dormer alcoves, and everything below the yard's ground
    (y <= -2). Everything else must match the approved exterior block for block."""
    x0, x1, z0, z1 = INNER
    zone = set()
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(-1, tops[(x, z)]):
                zone.add((x, y, z))
    for ax, az in DORMER_ALCOVES:
        for y in range(UP, S.D1_WALL_TOP + 1):
            zone.add((ax, y, az))
    for x, y, z in cellar_treads():                     # the stair's headroom under the front
        for yy in range(y + 1, y + HEADROOM + 1):       # wall's plinth (y -1, out of sight)
            if yy == -1:
                zone.add((x, yy, z))
    return zone
