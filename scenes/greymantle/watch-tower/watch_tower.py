"""Watch tower: a frontier sentry outpost on one 16 x 16 plot (greymantle style).

    python -m blockrender scenes/greymantle/watch-tower/watch_tower.py

    out/watch_tower_iso.png           the outpost from the front-left
    out/watch_tower_iso_rear.png      the outpost from the back-right
    out/watch_tower_front.png         front elevation with a height ruler
    out/watch_tower_plan_ground.png   ground plan: the yard and the guard room
    out/watch_tower_plan_bunk.png     plan of the bunk room (storey 2)
    out/watch_tower_plan_armoury.png  plan of the armoury (storey 3)
    out/watch_tower_plan_lookout.png  plan of the lookout platform
    out/watch_tower_section.png       section through the tower: floors and the ladder
    out/watch_tower_cutaway.png       the back half in 3D: the storeys from inside

The 3D files (Litematica, structure .nbt, viewer) come from watch_tower_export.py.

A square stone tower (7 x 7, 1-thick walls, a battered cobblestone foot) with
a guard room, a bunk room and an armoury joined by one ladder, and a
crenellated lookout platform corbelled out 1 block on every side, under a
small deepslate-tile pyramid roof on four timber posts, with a bell and a
signal brazier. Round it a walled yard: a low crenellated stone wall with a
timber gate, a lean-to supply shed, a well, a water trough and a woodpile.

Materials: the greymantle style (light colourway: stone bricks weathered with
cracked and mossy ones, cobblestone base, polished diorite accent, deepslate
brick second accent, chiseled stone-brick heads, deepslate tile roof, spruce
and dark oak timber), through castlekit's Style, Roles, Canvas and parts, as
the ward keep does. Nothing in the castle folder changes.

Frame (the repo's): x left -> right across the front, y up, z into the build,
z = 0 the plot's front edge (negative z is outside the plot). The plot is
x, z 0..15; y = 0 is the ground walking level (ground blocks at y = -1).

Every number is a named constant. Source tags:
    USER        stated by the user
    COUNT       derived from other constants
    ESTIMATE    a design proposal (change freely; the build re-derives from it)
Everything here is a design proposal: the user asked for "a watch tower /
sentry outpost" and gave no sizes, so every size is an ESTIMATE except the
plot (the style's 16 x 16 plot module) and the roof posts' height (ROOF_CLEAR).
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
PLOT = 16               # USER (the style's plot module): one 16 x 16 plot, x, z 0..15
CONTEXT = 2             # ESTIMATE (view only): gravel strip shown outside the plot edge

# ---------------------------------------------------------------- tower footprint
TOWER_W = 7             # ESTIMATE: 7 x 7 shaft (brief: 7 x 7 to 9 x 9); odd, so the door,
                        # the bell and the roof's apex sit on a centre line
TOWER_X0 = 7            # ESTIMATE: shaft x 7..13, z 7..13: the back-right of the yard,
TOWER_Z0 = 7            # leaving the front and left of the plot for the yard
WALL_T = 1              # ESTIMATE: 1-thick shell, so each storey is 5 x 5 inside
BATTER = 1              # ESTIMATE: the battered foot steps out 1 block all round
BATTER_ROWS = 2         # ESTIMATE: batter rows: a full cobblestone row, then cobblestone stairs
BASE_ROWS = 3           # ESTIMATE: cobblestone rows at the foot of the shaft (y 0..2)
QUOIN_ROWS = 2          # ESTIMATE: diorite quoins on the shaft's corners, every other 2 rows

# ---------------------------------------------------------------- storeys
STOREY_CLEAR = 5        # ESTIMATE: clear rows in each storey (the style's 4 + 1: a tower room
                        # with a hanging lantern)
FLOOR_T = 2             # ESTIMATE (the style's floor slab, styles/greymantle.json): 2 thick
STOREY_H = STOREY_CLEAR + FLOOR_T        # COUNT: 7 floor to floor
STOREYS = 3             # ESTIMATE: guard room, bunk room, armoury
FLOORS = tuple(i * STOREY_H for i in range(STOREYS))   # COUNT: walking levels 0, 7, 14
DECK_Y = STOREYS * STOREY_H              # COUNT: 21, the lookout platform's walking level
STOREY_NAMES = ('Guard room', 'Bunk room', 'Armoury')

# ---------------------------------------------------------------- openings
DOOR_COL = 3            # ESTIMATE: the door in the middle of the front face (x 10)
SLIT_UP = 1             # ESTIMATE: arrow slits start 1 above the floor
SLIT_H = 3              # ESTIMATE: 1 wide, 3 tall
SLIT_COLS = {0: (3,), 1: (2, 4), 2: (2, 4)}   # ESTIMATE: slit columns along each 7-wide face
                        # per storey (the guard room has one per face, none over the door)

# ---------------------------------------------------------------- lookout
OVERHANG = 1            # ESTIMATE: the platform is corbelled out 1 block on every side (9 x 9)
PARAPET = 2             # ESTIMATE: merlons 2 rows plus a diorite slab coping; crenels 1 row
                        # plus the coping (chest high)
ROOF_CLEAR = 5          # USER (stated by the user: the posts one log higher than the first
                        # proposal's 4): clear rows under the lookout roof (posts y 21..25)
ROOF_W = TOWER_W        # ESTIMATE: the roof covers the walk inside the parapet (7 x 7) on
                        # four corner posts, leaving the parapet and the brazier open to the sky
ROOF_Y = DECK_Y + ROOF_CLEAR             # COUNT: 26, the eaves row
ROOF_RINGS = (ROOF_W + 1) // 2           # COUNT: 4 rings, 7, 5, 3, 1 wide, one row each
FINIAL = 1              # ESTIMATE: a spruce fence finial on the apex
TOP_Y = ROOF_Y + ROOF_RINGS - 1 + FINIAL  # COUNT: 30, the finial row (its top face at 31)

# ---------------------------------------------------------------- yard
YARD_WALL_H = 3         # ESTIMATE: yard wall rows y 0..2 (a cobblestone row, 2 stone rows),
                        # then merlons with diorite coping on y 3..4 (crenels 3.5 high)
GATE_X = (9, 11)        # ESTIMATE: gate opening x 9..11 in the front wall, on the door's line
GATE_POST_H = 4         # ESTIMATE: deepslate-brick gate posts y 0..3, a dark oak lintel on
                        # y 4 and a lantern on each post end
WELL = (2, 2)           # ESTIMATE: well 3 x 3 at x 2..4, z 2..4 (water in the middle)
WELL_DEPTH = 3          # ESTIMATE: water y -1..-3 over a cobblestone bottom
SHED = (1, 4, 12, 14)   # ESTIMATE: lean-to supply shed x 1..4, z 12..14 against the back wall
                        # (its roof overhangs to x 5, clear of the tower's batter at x 6)
SHED_FRONT_H = 3        # ESTIMATE: clear rows under the shed's front edge (posts y 0..2)
TROUGH = ((1, 9), (1, 10))      # ESTIMATE: two water cauldrons against the left wall
WOODPILE = (14, 1, 4, 2)        # ESTIMATE: logs at x 14, z 1..4, 2 high, against the right wall
LAMP_POSTS = ((7, 4), (13, 4))  # ESTIMATE: lantern posts beside the path

# ---------------------------------------------------------------- derived
TX0, TZ0 = TOWER_X0, TOWER_Z0                         # COUNT
TX1, TZ1 = TX0 + TOWER_W - 1, TZ0 + TOWER_W - 1        # COUNT: 13, 13
MID = TX0 + TOWER_W // 2                              # COUNT: 10, the tower's centre line
PX0, PX1 = TX0 - OVERHANG, TX1 + OVERHANG             # COUNT: platform rim 6..14
LADDER = (TX1 - 1, TZ1 - 1)                           # ESTIMATE: ladder in the back-right inner
                        # corner (12, 12) on the back wall, one shaft from the guard room to
                        # the platform
assert PX0 >= 0 and PX1 <= PLOT - 2, 'the platform must stay inside the yard wall'
assert TX1 + BATTER <= PLOT - 2, 'the batter must stay inside the yard wall'

ROLES = {'storey_floor': 'spruce_planks',   # ESTIMATE: plank finish on the storey floors
         'bed': 'red_bed',                  # ESTIMATE: the castle's red
         'timber_stairs': 'spruce_stairs',
         'shadow': 'polished_blackstone'}   # render stand-in (front elevation only)  # ESTIMATE: shed and well roofs (spruce, the style's timber)

# ---------------------------------------------------------------- view
OUT = 'out'
LABEL_SIZE = 24         # ESTIMATE (view only)
SCALE_ISO = 40          # ESTIMATE (view only): px per block, isos and cutaway
SCALE_FRONT = 34        # ESTIMATE (view only): px per block, front elevation and section
SCALE_PLAN = 56         # ESTIMATE (view only): px per block, ground plan
SCALE_TOWER_PLAN = 80   # ESTIMATE (view only): px per block, the tower plans
ISO_YAW = 38            # ESTIMATE (view only): turned a little toward the front face
ISO_PITCH = 26          # ESTIMATE (view only)
SECTION_Z = MID         # COUNT (view only): the section and cutaway keep z >= 10, the tower's
                        # centre line: through the bell, the lanterns and the beds
PLAN_CUT = 3            # ESTIMATE (view only): tower plans cut 3 above each floor, through the slits
GROUND_CUT = 2          # ESTIMATE (view only): the ground plan is cut at y 2, under the shed and
                        # well roofs
LOOKOUT_CUT = DECK_Y + ROOF_CLEAR - 1   # COUNT (view only): 25, under the roof's eaves
ROSE = {'-z': 'N', '+x': 'E', '+z': 'S', '-x': 'W'}   # ESTIMATE: compass with the export's
                        # placement (rotate 0): the gate faces north; no site chosen yet


def roles():
    st = Style('greymantle')
    return st, st.roles('light', overrides=ROLES)


# ---------------------------------------------------------------- ground and yard
def ground(c, context=True):
    """Grass pad (y -1) with a dirt path from outside the gate to the door;
    with context, a gravel strip outside the plot (view only)."""
    m = CONTEXT if context else 0
    for x in range(-m, PLOT + m):
        for z in range(-m, PLOT + m):
            inside = 0 <= x < PLOT and 0 <= z < PLOT
            c.put(x, -1, z, 'pad' if inside else 'lane')
    for x in range(GATE_X[0], GATE_X[1] + 1):
        for z in range(-m, TZ0 - BATTER):
            c.put(x, -1, z, 'path')
    c.put(MID, -1, TZ0 - BATTER, 'path')


def yard_wall(c):
    """A 1-thick wall on the plot edge: a cobblestone row, stone rows, then
    merlons (alternate cells) with diorite slab coping; a lantern pinnacle on
    each corner."""
    top = YARD_WALL_H
    for x, z in P.perimeter(0, PLOT - 1, 0, PLOT - 1):
        c.put(x, 0, z, 'base')
        c.fill(x, 1, z, x, top - 1, z, 'wall')
        corner = x in (0, PLOT - 1) and z in (0, PLOT - 1)
        along = x if z in (0, PLOT - 1) else z
        d = min(along, PLOT - 1 - along)
        if corner:
            c.put(x, top, z, 'wall')
            c.put(x, top + 1, z, 'accent_a')
            c.put(x, top + 2, z, 'lantern')
        elif d % 2 == 0:
            c.put(x, top, z, 'wall')
            c.put(x, top + 1, z, 'accent_a_slab', half='bottom')
        else:
            c.put(x, top, z, 'accent_a_slab', half='bottom')
    g0, g1 = GATE_X                                  # the gate
    c.clear(g0, 0, 0, g1, top + 1, 0)
    for x in (g0 - 1, g1 + 1):
        c.fill(x, 0, 0, x, GATE_POST_H - 1, 0, 'accent_b')
        c.put(x, GATE_POST_H + 1, 0, 'lantern')
    c.fill(g0 - 1, GATE_POST_H, 0, g1 + 1, GATE_POST_H, 0, 'beam', axis='x')
    for x in range(g0, g1 + 1):
        c.put(x, 0, 0, 'timber_gate', facing='-z')


def well(c):
    """A 3 x 3 cobblestone well head round a water shaft, two spruce posts and
    a small spruce gable roof."""
    x0, z0 = WELL
    cx, cz = x0 + 1, z0 + 1
    for x in range(x0, x0 + 3):
        for z in range(z0, z0 + 3):
            c.fill(x, -WELL_DEPTH - 1, z, x, 0, z, 'base')
    c.clear(cx, 0, cz, cx, 0, cz)
    c.fill(cx, -WELL_DEPTH, cz, cx, -1, cz, 'water')
    for x in (x0, x0 + 2):
        c.fill(x, 1, cz, x, 2, cz, 'timber_fence')
    for x in range(x0, x0 + 3):
        c.put(x, 3, z0, 'timber_stairs', facing='+z')
        c.put(x, 3, cz, 'timber_planks')
        c.put(x, 3, z0 + 2, 'timber_stairs', facing='-z')
        c.put(x, 4, cz, 'timber_slab', half='bottom')
    c.put_block(cx, 2, cz, 'chain')


def shed(c):
    """Lean-to supply shed against the back wall: dark oak posts, a spruce
    stair roof falling to the front, hay, a woodpile, barrels and a chest."""
    x0, x1, z0, z1 = SHED
    h = SHED_FRONT_H
    for x in (x0, x1):
        c.fill(x, 0, z0, x, h - 1, z0, 'beam')               # front posts
        c.fill(x, 0, z1, x, h, z1, 'beam')                   # back posts
    c.fill(x0, h + 1, z1, x1, h + 1, z1, 'beam', axis='x')   # back plate on the posts
    for i, z in enumerate(range(z1, z0 - 1, -1)):            # roof: one row down per block
        y = h + 2 - i
        for x in range(x0, x1 + 2):
            c.put(x, y, z, 'timber_stairs', facing='+z')
    for x in range(x0, x1 + 2):                              # eave slab over the front
        c.put(x, h - 1, z0 - 1, 'timber_slab', half='top')
    c.put(x0, 0, z1, 'hay')                                  # stores
    c.put(x0, 1, z1, 'hay')
    c.put(x0, 0, z1 - 1, 'hay')
    for z in (z1, z1 - 1):                                   # woodpile, log ends to the front
        for y in (0, 1):
            c.put(x0 + 1, y, z, 'timber', axis='z')
    c.put_block(x0 + 2, 0, z1, 'chest', facing='-z')
    c.put_block(x1, 0, z1, 'barrel')
    c.put_block(x1, 1, z1, 'barrel')
    c.put_block(x1, 0, z1 - 1, 'barrel')
    c.put(x0 + 2, h, z1 - 1, 'lantern', hanging=True)
    for x, z in TROUGH:
        c.put_block(x, 0, z, 'water_cauldron')


def yard_props(c):
    x, z0, z1, h = WOODPILE
    for z in range(z0, z1 + 1):
        for y in range(h):
            c.put(x, y, z, 'timber', axis='z')
    for x, z in LAMP_POSTS:
        P.lantern_post(c, x, 0, z, h=2, post='timber_fence')


# ---------------------------------------------------------------- the tower
def faces():
    return ('-z', '+x', '+z', '-x')


def tower(c):
    box = (TX0, TX1, TZ0, TZ1)
    top = DECK_Y - 1                                 # the shaft's last row (the deck, y 20)
    for x, z in P.perimeter(*box):                   # 1-thick shell
        c.fill(x, 0, z, x, top, z, 'wall')
        c.fill(x, 0, z, x, BASE_ROWS - 1, z, 'base')
    for fl in FLOORS:                                # floors: stone slab, plank finish
        if fl == 0:
            c.fill(TX0 + 1, -1, TZ0 + 1, TX1 - 1, -1, TZ1 - 1, 'storey_floor')
            continue
        c.fill(TX0 + 1, fl - FLOOR_T, TZ0 + 1, TX1 - 1, fl - 2, TZ1 - 1, 'floor')
        c.fill(TX0 + 1, fl - 1, TZ0 + 1, TX1 - 1, fl - 1, TZ1 - 1, 'storey_floor')
    c.fill(TX0 + 1, top - 1, TZ0 + 1, TX1 - 1, top, TZ1 - 1, 'floor')   # the deck slab
    # battered foot: a full cobblestone ring, then a ring of cobblestone stairs
    bx0, bx1, bz0, bz1 = TX0 - BATTER, TX1 + BATTER, TZ0 - BATTER, TZ1 + BATTER
    for x, z in P.perimeter(bx0, bx1, bz0, bz1):
        c.put(x, 0, z, 'base')
    P.course(c, TX0, TX1, TZ0, TZ1, 1, 'base_stairs', skip_taken=False)
    for x, z in P.perimeter(bx0, bx1, bz0, bz1):     # the course puts them upside down
        b = c.get(x, 1, z)
        c.put(x, 1, z, 'base_stairs', facing=b.props['facing'], half='bottom')
    # quoins and the floor-line bands
    for x in (TX0, TX1):
        for z in (TZ0, TZ1):
            for y in range(BASE_ROWS, top - 1):
                if ((y - BASE_ROWS) // QUOIN_ROWS) % 2 == 0:
                    c.put(x, y, z, 'accent_a')
    for fl in FLOORS[1:]:
        P.band(c, *box, fl - 1, 'accent_b')
    # arrow slits
    for k, fl in enumerate(FLOORS):
        for face in faces():
            f = P.face_canvas(c, box, face, y0=0)
            for col in SLIT_COLS[k]:
                if k == 0 and face == '-z' and col == DOOR_COL:
                    continue
                f.clear(col, fl + SLIT_UP, 0, col, fl + SLIT_UP + SLIT_H - 1, 0)
                f.put(col, fl + SLIT_UP + SLIT_H, 0, 'feature')
    # the door: diorite jambs, a chiseled head, torches either side
    c.clear(MID, 0, TZ0 - BATTER, MID, 1, TZ0 - BATTER)
    for x in (MID - 1, MID + 1):
        c.fill(x, 0, TZ0, x, 2, TZ0, 'accent_a')
    c.put(MID, 2, TZ0, 'feature')
    c.door(MID, 0, TZ0, facing='-z', hinge='left')
    for x in (MID - 2, MID + 2):
        c.put(x, 2, TZ0 - 1, 'torch', wall='+z')
    # the ladder, one shaft through every floor onto the deck
    lx, lz = LADDER
    c.clear(lx, 0, lz, lx, top, lz)
    for y in range(0, top + 1):
        c.put(lx, y, lz, 'ladder', wall='+z')
    return box


def lookout(c):
    """The platform corbelled out OVERHANG blocks, its crenellated parapet with
    a signal brazier and three lantern pinnacles on the corners, four timber
    posts carrying a deepslate-tile pyramid roof, and the bell under it."""
    y = DECK_Y
    P.course(c, TX0, TX1, TZ0, TZ1, y - 2, 'accent_b_stairs')        # corbels
    for x, z in P.perimeter(PX0, PX1, PX0, PX1):                    # deck edge
        c.put(x, y - 1, z, 'accent_b')
    for x, z in P.perimeter(PX0, PX1, PX0, PX1):                    # parapet
        corner = x in (PX0, PX1) and z in (PX0, PX1)
        along = (x - PX0) if z in (PX0, PX1) else (z - PX0)
        d = min(along, PX1 - PX0 - along)
        if corner:
            c.fill(x, y, z, x, y + PARAPET - 1, z, 'wall')
            if (x, z) == (PX0, PX0):                                 # signal brazier
                c.put(x, y + PARAPET, z, 'chimney_fire_base')
                c.put(x, y + PARAPET + 1, z, 'chimney_fire', facing='-z')
            else:
                c.put(x, y + PARAPET, z, 'accent_a')
                c.put(x, y + PARAPET + 1, z, 'lantern')
        elif d % 2 == 0:
            c.fill(x, y, z, x, y + PARAPET - 1, z, 'wall')
            c.put(x, y + PARAPET, z, 'accent_a_slab', half='bottom')
        else:
            c.put(x, y, z, 'wall')
            c.put(x, y + 1, z, 'accent_a_slab', half='bottom')
    rx0, rx1 = MID - ROOF_W // 2, MID + ROOF_W // 2
    for x in (rx0, rx1):                                             # roof posts
        for z in (rx0, rx1):
            c.fill(x, y, z, x, ROOF_Y - 1, z, 'beam')
    a, b = rx0, rx1
    for r in range(ROOF_RINGS):                                      # pyramid roof
        yy = ROOF_Y + r
        for x in range(a, b + 1):
            for z in range(a, b + 1):
                edge = x in (a, b) or z in (a, b)
                if edge and a < b:
                    fc = ('+z' if z == a else '-z' if z == b else '+x' if x == a else '-x')
                    c.put(x, yy, z, 'roof_stairs', facing=fc)
                else:
                    c.put(x, yy, z, 'roof')
        a, b = a + 1, b - 1
    c.put(MID, TOP_Y, MID, 'timber_fence')
    c.put_block(MID, ROOF_Y - 1, MID, 'bell', axis='x')
    return rx0, rx1


def furnish(c):
    """Fittings per storey (interior x, z 8..12; the ladder at (12, 12))."""
    w = c.world
    i0, i1 = TX0 + 1, TX1 - 1
    g, b, a = FLOORS
    # guard room
    c.put(i0, g, i0 + 1, 'bench', facing='-x')
    c.put(i0, g, i0 + 2, 'bench', facing='-x')
    c.put_block(i1, g, i0, 'crafting_table')
    c.put_block(i1, g, i0 + 1, 'furnace', facing='-x')
    c.put_block(i0, g, i1, 'chest', facing='-z')
    c.put_block(i0 + 1, g, i1, 'barrel')
    c.put(MID, g + STOREY_CLEAR - 1, MID, 'lantern', hanging=True)
    # bunk room: three beds, a chest at each foot
    for x in (i0, i0 + 1):
        w.bed(x, b, i1 - 1, ROLES['bed'], facing='+z')
        c.put_block(x, b, i1 - 2, 'chest', facing='-z')
    w.bed(i1, b, i0 + 1, ROLES['bed'], facing='-z')
    c.put_block(i1, b, i0 + 2, 'chest', facing='-z')
    c.put(MID, b + STOREY_CLEAR - 1, MID, 'lantern', hanging=True)
    # armoury
    c.put_block(i0, a, i0 + 1, 'armor_stand', facing='+x')
    c.put_block(i0, a, i0 + 3, 'armor_stand', facing='+x')
    c.put_block(i1, a, i0, 'anvil', axis='z')
    c.put_block(i1, a, i0 + 1, 'grindstone', axis='z')
    c.put_block(i0 + 1, a, i1, 'fletching_table')
    c.put_block(i0 + 2, a, i1, 'chest', facing='-z')
    c.put_block(i0 + 3, a, i1, 'barrel')
    c.put_block(i0 + 1, a, i0, 'chest', facing='+z')
    c.put(MID, a + STOREY_CLEAR - 1, MID, 'lantern', hanging=True)


def back_slit_shadows(c):
    """Render stand-in for the front elevation only: a dark block in each
    back-face slit, so the background does not show straight through the
    aligned front and back slits. Not part of the design or the 3D files."""
    f = P.face_canvas(c, (TX0, TX1, TZ0, TZ1), '+z', y0=0)
    for k, fl in enumerate(FLOORS):
        for col in SLIT_COLS[k]:
            f.fill(col, fl + SLIT_UP, 0, col, fl + SLIT_UP + SLIT_H - 1, 0, 'shadow')


def build(context=True, shadows=False):
    """The outpost. context: the gravel strip outside the plot (view only;
    the 3D export (watch_tower_export.py) builds without it). shadows: dark
    stand-ins in the back-face slits (front elevation only)."""
    st, R = roles()
    w = World()
    c = Canvas(w, roles=R)
    ground(c, context)
    yard_wall(c)
    well(c)
    shed(c)
    yard_props(c)
    tower(c)
    roof = lookout(c)
    furnish(c)
    if shadows:
        back_slit_shadows(c)
    tmp = World()                                    # weather the plain stone bricks
    for pos, bk in w.items():
        if pos[1] >= 0:
            tmp.blocks[pos] = bk
    st.weather(tmp)
    for pos, bk in tmp.items():
        w.put(*pos, bk.name, **bk.props)
    return w, dict(roof=roof)


# ---------------------------------------------------------------- views
def style():
    return RenderStyle(label_size=LABEL_SIZE, label_gap=12, ao=0.30, glow=0.40)


def note_for(w):
    return (f'{len(w)} blocks; one {PLOT} x {PLOT} plot. Tower {TOWER_W} x {TOWER_W}, '
            f'{STOREYS} storeys of {STOREY_H} ({STOREY_CLEAR} clear, {FLOOR_T}-thick floors), '
            f'lookout deck y={DECK_Y}, roof finial top y={TOP_Y + 1}. Design proposal: every size '
            f'but the plot and the roof posts\' height is an estimate')


def outside_labels():
    """Labels shared by the iso and the front elevation (front-left world points)."""
    zf = TZ0                                         # the tower's front face plane
    return [
        L(f'Pyramid roof, deepslate tiles, {ROOF_W} x {ROOF_W}, finial top y={TOP_Y + 1}',
          (MID + 0.5, ROOF_Y + 1.5, MID - 1), 'right'),
        L('Timber roof posts (dark oak) at the walk corners',
          (MID + ROOF_W // 2 + 0.5, DECK_Y + 1, MID - ROOF_W // 2), 'right'),
        L('Signal brazier: campfire on a hay bale (tall smoke)',
          (PX0 + 0.5, DECK_Y + PARAPET + 1.3, PX0 + 0.5), 'left'),
        L('Corner pinnacles with lanterns', (PX1 + 0.5, DECK_Y + PARAPET + 1.5, PX0 + 0.5), 'right'),
        L(f'Lookout platform y={DECK_Y}: crenellated parapet, {PX1 - PX0 + 1} x {PX1 - PX0 + 1}',
          (PX0 + 3.5, DECK_Y + 1, PX0), 'left'),
        L(f'Corbelled out {OVERHANG} on deepslate-brick corbels',
          (TX1 - 1.5, DECK_Y - 1.5, PX0), 'right'),
        L(f'Armoury, floor y={FLOORS[2]}: two arrow slits per face',
          (TX0 + 2.5, FLOORS[2] + 2.5, zf), 'left'),
        L(f'Bunk room, floor y={FLOORS[1]}', (TX0 + 4.5, FLOORS[1] + 2.5, zf), 'right'),
        L('Deepslate-brick band at each floor line', (TX0 + 1.5, FLOORS[1] - 0.5, zf), 'left'),
        L('Diorite quoins', (TX1 + 1, FLOORS[1] + 4.5, zf), 'right'),
        L('Guard room door (dark oak), diorite jambs, chiseled head', (MID + 0.5, 2.5, zf), 'right'),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = build()
    s = style()
    note = note_for(w)
    yard = [
        L(f'Yard wall: cobblestone row, stone, merlons with diorite coping (y 0..{YARD_WALL_H + 1})',
          (0, YARD_WALL_H, 5.5), 'left'),
        L('Gate: spruce fence gates, deepslate posts, dark oak lintel, lanterns',
          (GATE_X[0] + 1.5, 1, 0), 'left'),
        L(f'Well: water {WELL_DEPTH} deep under a spruce roof',
          (WELL[0] + 1.5, 3.5, WELL[1]), 'left'),
        L('Lean-to supply shed: hay, logs, chest, barrels', (SHED[0] + 3, SHED_FRONT_H + 0.5, SHED[2] - 1), 'left'),
    ]
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/watch_tower_iso.png',
           style=s, scale=SCALE_ISO, title='Watch tower: a frontier sentry outpost on one 16 x 16 plot (design proposal)',
           note=note, labels=outside_labels() + yard)
    front = outside_labels() + [
        L('Yard wall with merlons', (1.5, YARD_WALL_H + 1, 0), 'left'),
        L('Gate posts with lanterns', (GATE_X[0] - 0.5, GATE_POST_H + 1.5, 0), 'left'),
        L('Bell under the roof, on the centre line', (MID + 0.5, ROOF_Y - 0.5, MID + 0.5), 'right'),
    ]
    front = [lb for lb in front if not lb.text.startswith(('Corner pinnacles', 'Timber roof posts (dark oak) at'))]
    wf, _ = build(shadows=True)
    render(wf, ortho('front'), f'{OUT}/watch_tower_front.png', style=s, scale=SCALE_FRONT,
           clip={'y': (-1, None)}, ruler=True, grid=True,
           ruler_vtitle='height above ground', title='Watch tower: front elevation',
           note=note, labels=front)
    rear(w, s, note)
    plans(w, s, info)
    section(s)
    cutaway(s)


def rear(w, s, note):
    zb = TZ1 + 1                                     # the tower's back face plane
    labels = [
        L(f'Roof finial, top y={TOP_Y + 1}', (MID + 0.5, TOP_Y + 1, MID + 0.5), 'left'),
        L('Corner pinnacles with lanterns', (PX1 + 0.5, DECK_Y + PARAPET + 1.5, PX1 + 0.5), 'left'),
        L('Merlons and crenels, diorite slab coping', (PX0 + 2.5, DECK_Y + 2.5, PX1 + 1), 'right'),
        L('Corbel course under the platform', (PX1 + 1, DECK_Y - 1.5, TZ0 + 3.5), 'right'),
        L('Two arrow slits per face on the upper storeys', (TX1 - 1.5, FLOORS[2] + 2.5, zb), 'left'),
        L('Deepslate-brick bands at the floor lines', (TX1 + 1, FLOORS[1] - 0.5, TZ0 + 1.5), 'left'),
        L('Gate lintel and post lanterns (front wall)', (GATE_X[0] + 1.5, GATE_POST_H + 1, 0), 'left'),
        L('Shed roof falls to the front', (SHED[0] + 2.5, SHED_FRONT_H + 2.5, SHED[3]), 'right'),
        L('Corner lanterns on the yard wall', (PLOT - 0.5, YARD_WALL_H + 2.5, PLOT - 0.5), 'right'),
    ]
    render(w, iso('back-right', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/watch_tower_iso_rear.png',
           style=s, scale=SCALE_ISO, title='Watch tower: from the back-right', note=note, labels=labels)


def plans(w, s, info):
    kw = dict(style=s, ruler=True, grid=True, compass=ROSE, ruler_vfmt=lambda z: f'z{z}')
    i0, i1 = TX0 + 1, TX1 - 1
    lx, lz = LADDER
    g, b, a = FLOORS
    cut = g + GROUND_CUT
    render(w, ortho('top'), f'{OUT}/watch_tower_plan_ground.png', clip={'y': (None, cut)}, scale=SCALE_PLAN,
           title=f'Watch tower: ground plan, the yard and the guard room (cut at y={cut})',
           note='Front (gate) at the bottom; the yard wall on the plot edge', labels=[
               L(f'Guard room {TOWER_W - 2} x {TOWER_W - 2}: floor y=0, spruce planks',
                 (MID + 0.5, g, MID - 1.2), 'left'),
               L('Bench (spruce stairs)', (i0 + 0.5, g + 0.5, i0 + 2), 'left'),
               L('Crafting table and furnace', (i1 + 0.5, g + 1, i0 + 0.5), 'right'),
               L('Chest and barrel', (i0 + 1, g + 1, i1 + 0.5), 'left'),
               L('Ladder to every floor and the platform', (lx + 0.5, cut, lz + 0.5), 'right'),
               L('Door, torches either side', (MID + 0.5, 2, TZ0 + 0.5), 'right'),
               L('Arrow slit (one per side and back face)', (TX1 + 0.5, cut, MID + 0.5), 'right'),
               L(f'Battered foot, {BATTER} out', (TX1 + 1.5, 1, TZ0 - 0.5), 'right'),
               L('Gate: three spruce fence gates', (GATE_X[0] + 1.5, 1, 0.5), 'right'),
               L('Dirt path to the door', (MID + 0.5, 0, 4), 'right'),
               L(f'Well: water {WELL_DEPTH} deep in a cobblestone head', (WELL[0] + 1.5, 0, WELL[1] + 1.5), 'left'),
               L('Lean-to supply shed: hay, logs, chest, barrels', (SHED[0] + 2.5, 1, SHED[3] + 0.5), 'left'),
               L('Water trough', (TROUGH[1][0] + 0.5, 1, TROUGH[1][1] + 0.5), 'left'),
               L('Woodpile', (WOODPILE[0] + 0.5, 2, WOODPILE[1] + 1.5), 'right'),
               L('Lantern posts', (LAMP_POSTS[0][0] + 0.5, 2.5, LAMP_POSTS[0][1] + 0.5), 'left'),
               L(f'Yard wall, {PLOT} x {PLOT} on the plot edge', (0.5, cut, 7.5), 'left'),
           ], **kw)
    tower_clip = {'x': (TX0 - 2, TX1 + 2), 'z': (TZ0 - 2, TZ1 + 2)}
    cut = b + PLAN_CUT
    render(w, ortho('top'), f'{OUT}/watch_tower_plan_bunk.png', scale=SCALE_TOWER_PLAN,
           clip={'y': (None, cut), **tower_clip},
           title=f'Watch tower: bunk room plan (storey 2, floor y={b}, cut at y={cut})',
           note='The tower and its batter only; front at the bottom', labels=[
               L('Three beds, a chest at each foot', (i0 + 1, b + 0.5, i1), 'left'),
               L('Bed by the right wall', (i1 + 0.5, b + 0.5, i0 + 1), 'right'),
               L('Ladder hole: the ladder is on the back wall', (lx + 0.5, b, lz + 0.5), 'right'),
               L(f'Arrow slits: two per face, {SLIT_H} tall', (TX0 + 2.5, cut, TZ0 + 0.5), 'left'),
               L('Diorite quoin', (TX1 + 0.5, cut, TZ0 + 0.5), 'right'),
           ], **kw)
    cut = a + PLAN_CUT
    render(w, ortho('top'), f'{OUT}/watch_tower_plan_armoury.png', scale=SCALE_TOWER_PLAN,
           clip={'y': (None, cut), **tower_clip},
           title=f'Watch tower: armoury plan (storey 3, floor y={a}, cut at y={cut})',
           note='The tower and its batter only; front at the bottom', labels=[
               L('Armour stands', (i0 + 0.5, a + 1, i0 + 2.5), 'left'),
               L('Anvil and grindstone', (i1 + 0.5, a + 1, i0 + 1), 'right'),
               L('Fletching table, chest, barrel (arrows)', (i0 + 2.5, a + 1, i1 + 0.5), 'left'),
               L('Chest', (i0 + 1.5, a + 1, i0 + 0.5), 'left'),
               L('Ladder', (lx + 0.5, cut, lz + 0.5), 'right'),
               L(f'Arrow slits: two per face', (TX1 + 0.5, cut, TZ0 + 2.5), 'right'),
           ], **kw)
    cut = LOOKOUT_CUT
    rx0, rx1 = info['roof']
    render(w, ortho('top'), f'{OUT}/watch_tower_plan_lookout.png', scale=SCALE_TOWER_PLAN,
           clip={'y': (None, cut), **tower_clip},
           title=f'Watch tower: lookout platform plan (deck y={DECK_Y}, cut at y={cut}, under the roof)',
           note=f'The platform is {PX1 - PX0 + 1} x {PX1 - PX0 + 1}, corbelled {OVERHANG} out over the '
                f'{TOWER_W} x {TOWER_W} shaft; front at the bottom', labels=[
               L('Signal brazier: campfire on a hay bale', (PX0 + 0.5, cut, PX0 + 0.5), 'left'),
               L('Lantern pinnacles on the other corners', (PX1 + 0.5, cut, PX0 + 0.5), 'right'),
               L('Bell, hung from the roof', (MID + 0.5, cut, MID + 0.5), 'right'),
               L(f'Roof posts: the roof covers the {ROOF_W} x {ROOF_W} walk', (rx0 + 0.5, cut, rx1 + 0.5), 'left'),
               L('Ladder hatch from the armoury', (lx + 0.5, DECK_Y, lz + 0.5), 'right'),
               L('Parapet: merlons and crenels, diorite slab coping', (PX0 + 0.5, DECK_Y + 2, MID + 0.5), 'left'),
               L(f'Deck: stone bricks, walking level y={DECK_Y}', (MID - 1.5, DECK_Y, TZ0 + 1.5), 'right'),
           ], **kw)


def section(s):
    """Front view of the back part (z >= SECTION_Z): the floors cut through and
    the ladder on the back wall from the guard room to the platform."""
    w, info = build(context=False)
    zc = SECTION_Z
    lx, lz = LADDER
    labels = []
    for k, fl in enumerate(FLOORS):
        txt = (f'{STOREY_NAMES[k]}: floor y={fl}' + (', planks on the ground' if fl == 0 else
               f', slab y {fl - FLOOR_T}..{fl - 1}') + f', {STOREY_CLEAR} clear')
        labels.append(L(txt, (TX0 + 0.5, fl - 0.5, zc), 'left'))
    labels += [
        L(f'Lookout deck y={DECK_Y}, slab y {DECK_Y - FLOOR_T}..{DECK_Y - 1}',
          (TX0 - 0.5, DECK_Y - 0.5, zc), 'left'),
        L(f'Roof: {ROOF_CLEAR} clear over the deck, eaves y={ROOF_Y}', (MID - 2.5, ROOF_Y + 0.5, zc), 'left'),
        L('Bell', (MID + 0.5, ROOF_Y - 0.5, MID + 0.5), 'right'),
        L(f'Ladder: one shaft, y 0..{DECK_Y - 1}, through a hole in each floor',
          (lx + 0.5, FLOORS[1] + 2, lz + 0.9), 'right'),
        L('Ladder comes up through the deck', (lx + 0.5, DECK_Y - 0.5, lz + 0.9), 'right'),
        L('Beds against the back wall', (TX0 + 2, FLOORS[1] + 0.5, TZ1 - 1), 'left'),
        L('Fletching table, chest, barrel', (TX0 + 3, FLOORS[2] + 1, TZ1 - 1), 'left'),
        L('Chest and barrel', (TX0 + 2, 1, TZ1 - 1), 'left'),
        L('Back-face arrow slits', (MID + 0.5, FLOORS[2] + 2.5, TZ1), 'right'),
        L('Hanging lanterns', (MID + 0.5, FLOORS[0] + STOREY_CLEAR - 0.5, MID + 0.5), 'right'),
        L('Lean-to shed against the back yard wall', (SHED[0] + 3, SHED_FRONT_H + 1, zc), 'left'),
        L(f'Batter and {BASE_ROWS} cobblestone rows', (TX1 + 1.5, 1, zc), 'right'),
    ]
    note = (f'Section: the outpost cut at z={zc} (the tower centre line), seen '
            f'from the front. Storeys {STOREY_H} floor to floor ({STOREY_CLEAR} clear, {FLOOR_T}-thick floors)')
    render(w, ortho('front'), f'{OUT}/watch_tower_section.png', style=s, scale=SCALE_FRONT,
           clip={'z': (zc, None)}, ruler=True, grid=True, ruler_vtitle='height above ground',
           title='Watch tower: section through the tower, floors and the ladder', note=note,
           labels=labels)


def cutaway(s):
    """The back part (z >= SECTION_Z) in 3D from the front-left."""
    w, info = build(context=False)
    zc = SECTION_Z
    lx, lz = LADDER
    labels = [
        L('Bell under the pyramid roof', (MID + 0.5, ROOF_Y - 0.5, MID + 0.5), 'right'),
        L('Lookout: parapet, roof posts', (TX0 + 0.5, DECK_Y + 2, zc), 'left'),
        L(f'Armoury y={FLOORS[2]}: armour stand, fletching table, chests', (TX0 + 3.5, FLOORS[2] + 1, TZ1 - 0.5), 'left'),
        L(f'Bunk room y={FLOORS[1]}: beds, chests', (TX0 + 2, FLOORS[1] + 0.6, zc + 1), 'left'),
        L(f'Guard room y=0: chest, barrel, bench', (TX0 + 2, 1, TZ1 - 0.5), 'left'),
        L('Ladder through every floor', (lx + 0.5, FLOORS[1] + 1.5, lz + 0.9), 'right'),
        L(f'Floors {FLOOR_T} thick: stone, spruce plank finish', (TX1 - 0.5, FLOORS[2] - 1, zc), 'right'),
        L('Arrow slits from inside', (TX1, FLOORS[1] + 2.5, MID + 2.5), 'right'),
        L('Lean-to shed roof', (SHED[0] + 2, SHED_FRONT_H + 1.5, SHED[3] - 1), 'left'),
    ]
    note = f'Cutaway: the outpost behind z={zc}, from the front-left. Design proposal'
    render(w, iso('front-left', yaw=ISO_YAW, pitch=ISO_PITCH), f'{OUT}/watch_tower_cutaway.png',
           clip={'z': (zc, None)}, style=s, scale=SCALE_ISO,
           title='Watch tower: cutaway, the storeys from inside', note=note, labels=labels)


if __name__ == '__main__':
    main()
