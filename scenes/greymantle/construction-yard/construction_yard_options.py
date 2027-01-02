"""Construction yard: two concept options for Järngård's builder's store on
chunk 169, -14, so the user can compare them and pick one (a concept round,
not the finished module; every layout number below is a PROPOSAL unless its
comment says otherwise).

The building is one reliable home for the materials used almost only for
building: chains, iron bars and gates, copper golem supplies (copper blocks,
carved pumpkins, shears), spare chests and barrels, item frames, lanterns and
the other bits (USER).

    Option 1  L-shaped shed round a yard: an open-fronted lean-to along the
              north and east curtain, chests 2 high with an item frame on
              each, the workshop and copper golem corner on the north wing,
              an open yard in the south-west corner with a timber crane and a
              scaffolding stack.
    Option 3  Open pavilion (the user's numbering): one low gable roof on
              timber posts, the storage as a back-to-back spine down the
              middle, open on all four sides.

Run: python -m blockrender scenes/greymantle/construction-yard/construction_yard_options.py
Writes out/construction_yard_opt1_{iso,plan,front,section}.png. The user picked option 1
(v2: the roof flipped, high on the yard side); with OPTION3 = True it also writes
out/construction_yard_opt3_{iso,plan,front}.png and out/construction_yard_compare.png.

Frame (so the open south side is the front, as the module will be):
    x runs WEST (x 0 = the chunk's east edge, world X 2719), z runs NORTH
    (z 0 = the chunk's south edge, world Z -209), y 0 = the walking level g.
    World X = 2719 - x, world Z = -209 - z, world Y = 93 + y: a 180 degree
    turn of the default export, not a mirror, so the pictures are world-true.
    Seen from the front (from the south) +x (west) is on the left, as in game.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.dirname(HERE)
sys.path.insert(0, GREY)

from blockrender import World, render, iso, ortho, L   # noqa: E402
from blockrender.render import BG, INK, font           # noqa: E402
from blockrender.world import site_ground              # noqa: E402

OUT = 'out'

# ---------------------------------------------------------------- site (sources)
CHUNK = (169, -14)        # USER: the plot, west of the stonemason (168, -14)
CHUNK_X_MIN = 2704        # CODE: chunk 169 = world X 2704..2719 (16 * 169)
CHUNK_Z_MIN = -224        # CODE: chunk -14 = world Z -224..-209
G_Y = 93                  # USER (jarngard/README.md): walking level Y 93, pad top Y 92
PLOT = 16                 # USER: one chunk plot
BORDER = 2                # USER (jarngard/README.md): every plot has a 2-block border
USE0, USE1 = BORDER, PLOT - 1 - BORDER   # usable x and z 2..13: 12 x 12 (derived)
WALL_THICK = 4            # USER (styles/greymantle.json wall_thick): the curtain is 4 thick
WALK_TOP = 7              # COUNT (curtain.mason.yaml, "walk at g + 7"): the walk surface,
#                           wall blocks y 0..6; world Y 100
RAIL_TOP = 9.5            # CODE (curtain.mason.yaml compiled): corbelled parapet block at
#                           y 7 and a deepslate brick wall rail at y 8 (a wall is 1.5 tall)
# The north curtain is ward 1's front-curtain line carried east (world Z -226..-223, CODE:
# the ring's outer faces, centred on the chunk seam Z -224); the east curtain is ASSUMED
# to follow the same rule on the 169 | 170 seam (world X 2718..2721), not yet measured.
N_WALL = (14, 17)         # z of the north curtain: inner face z 14 (Z -223), field face z 17
N_CORBEL = 18             # z of its corbelled parapet (Z -227)
E_WALL = (-2, 1)          # x of the east curtain: inner face x 1 (X 2718), field face x -2
E_CORBEL = -3             # x of its corbelled parapet (X 2722)
# Ward 1's NE corner tower (CODE: curtain.mason.yaml, 8 x 8 standing out 2; world
# X 2700..2707, Z -228..-221) reaches 2 x 2 into the plot's north-west corner.
TOWER = ((12, 19), (12, 19))   # its x and z here
# Ward 1's east curtain (world X 2702..2705) runs along the plot's west edge: the user is
# taking the walls between wards down (USER), so it is left out and marked with guides.
OLD_E_WALL = (14, 17)     # its x here
CRANE = True              # PROPOSAL: the yard crane; set False to drop it

# ---------------------------------------------------------------- materials (greymantle)
FOOT = 'stone_bricks'            # post footings and floors (style: stone base)
POST = 'dark_oak_log'            # style: dark oak timber (tavern, kitchen house)
PLANK = 'spruce_planks'
FENCE = 'dark_oak_fence'
ROOF = 'deepslate_tile_slab'     # CATALOG: deepslate tiles on every roof
FLOOR = 'stone_bricks'
YARD = 'gravel'
PAVE = 'polished_andesite'

# ---------------------------------------------------------------- option 1 (PROPOSAL)
WING = 4                  # lean-to depth, wall to post line (chest + 2 aisle + post)
E_WING = (2, 5)           # x of the east wing (chests at x 2, posts at x 5)
N_WING = (10, 13)         # z of the north wing (chests at z 13, posts at z 10)
N_WING_X1 = 11            # its west end, clear of ward 1's tower (x 12..13)
BEAM_Y = 3                # tie beams (wall to post) and, in option 3, every beam
FRONT_Y = 4               # option 1 v2: the front beam on the posts; clear height 4 under it
LOW_HH = 9                # option 1 v2 (USER: high side inside): roof surface at the wall, in
#                           half blocks (g+4.5), rising 1/2 a block per block to the yard eave
OPTION3 = False           # USER picked option 1; option 3 is kept in code but not rendered
VALLEY = 'polished_deepslate_slab'   # the valley line where the two wings meet
EAVE_HH = 9               # roof surface at the eave, in half blocks (4.5)
E_POSTS_Z = (2, 6, 10)    # east wing post line x 5
N_POSTS_X = (5, 8, 11)    # north wing post line z 10
# ---------------------------------------------------------------- option 3 (PROPOSAL)
PAV_X = (3, 12)           # roof, eave to eave (10 wide, ridge over x 7..8)
PAV_Z = (1, 11)           # roof, front to back (north end 2 clear of the curtain)
PAV_POSTS_X = (4, 11)
PAV_POSTS_Z = (2, 6, 10)
SPINE = (7, 8)            # the back-to-back storage spine
SPINE_Z = (4, 9)          # chest run of the spine
PAV_CRANE = (13, 10)      # crane mast on the west strip beside ward 1's tower, jib south

# Storage groups (USER, revision 2): a few broad shared groups rather than one per item,
# with a small visual cue by each where it fits. Frame icons are the nearest the palette has.
METAL = ('Metalwork: chains, bars, gates, doors', 'iron_ingot')
LIGHT = ('Lighting', 'glowstone')
CONTAIN = ('Containers and frames: chests, barrels, item frames, signs', 'oak_planks')
LADDER = ('Ladders and scaffolding', 'spruce_planks')
COPPER = ('Copper golem supplies: copper blocks, pumpkins, shears', 'copper_ingot')
MISC = ('Misc / current job', 'paper')
# option 1's east wall, south to north: (group, first z, last z), chests 2 high at x 2
E1_RUN = [(CONTAIN, 3, 6), (METAL, 7, 10), (LIGHT, 11, 12)]


# ---------------------------------------------------------------- helpers
def world_xyz(x, y, z):
    return CHUNK_X_MIN + 15 - x, G_Y + y, CHUNK_Z_MIN + 15 - z


def roof_at(w, x, z, hh, block=ROOF):
    """A deepslate tile slab whose top is at hh/2 (bottom slab on .5, top slab on whole)."""
    if hh % 2:
        w.put(x, hh // 2, z, block, half='bottom')
    else:
        w.put(x, hh // 2 - 1, z, block, half='top')


def roof_bottom(hh):
    """Lowest y the roof slab at hh fills (cells below it are free)."""
    return hh // 2 if hh % 2 else hh // 2 - 1


def post(w, x, z, top=BEAM_Y - 1):
    w.put(x, 0, z, FOOT)
    w.fill(x, 1, z, x, top, z, POST)


def chest(w, x, y, z, facing, icon):
    """A chest with an item frame on its face (the frame hangs in the cell in front)."""
    w.put(x, y, z, 'chest', facing=facing)
    dx, dz = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[facing]
    opp = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[facing]
    w.put(x + dx, y, z + dz, 'item_frame', wall=opp, item=icon)


TURN = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}


def copy_ward1_tower(w):
    """Ward 1's NE corner tower, stamped from the real curtain Mason file and turned
    into this frame (x = 103 - ward x, z = 39 - ward z)."""
    from blockrender.mason import compile_file
    src = compile_file(os.path.join(GREY, 'curtain.mason.yaml')).world
    for (wx, y, wz), b in list(src.items()):
        if y < 0 or not (84 <= wx <= 92 and 16 <= wz <= 27):
            continue
        props = dict(b.props)
        for k in ('facing', 'wall'):
            if props.get(k) in TURN:
                props[k] = TURN[props[k]]
        w.put(103 - wx, y, 39 - wz, b.name, **props)


def wall_column(w, x, z, outer, corbel, inner, post_here, lantern_here, facing):
    """One column of the railed curtain, after the compiled curtain.mason.yaml section."""
    w.put(x, -1, z, 'cobblestone')
    if corbel:
        w.put(x, 0, z, 'cobblestone')
        w.put(x, 5, z, 'polished_diorite_stairs', facing=facing, half='top')
        w.put(x, 6, z, 'polished_diorite_stairs', facing=facing, half='top')
        w.put(x, 7, z, 'stone_bricks')
        w.put(x, 8, z, 'deepslate_bricks' if post_here else 'deepslate_brick_wall')
        if lantern_here:
            w.put(x, 9, z, 'lantern')
        return
    w.fill(x, 0, z, x, 6, z, 'stone_bricks')
    if outer:
        w.put(x, 0, z, 'cobblestone')
        w.put(x, 1, z, 'polished_diorite')
    if inner:
        w.put(x, 7, z, 'stone_brick_wall')


def site(w):
    """Ground, the north and east curtain stubs, ward 1's NE tower."""
    with site_ground():
        w.fill(-6, -1, -3, 21, -1, 21, 'grass_block')
        w.fill(-6, -1, 0, 21, -1, 1, YARD)                        # the lane on the south border
        w.fill(OLD_E_WALL[0] - 1, -1, 0, 15, -1, 11, YARD)        # the old wall's line, opened
    # east curtain, z from the stub's south end to the corner
    for z in range(-3, N_CORBEL + 1):
        for x in range(E_CORBEL, E_WALL[1] + 1):
            in_corner = z >= N_WALL[0]
            corbel = x == E_CORBEL or (in_corner and z == N_CORBEL)
            post_here = (z % 5 == 1) if x == E_CORBEL else (x % 5 == 4)
            lant = (z % 10 == 1) if x == E_CORBEL else (x % 10 == 9)
            if x == E_CORBEL and z == N_CORBEL:
                post_here = lant = True
            wall_column(w, x, z, outer=(x == E_WALL[0] or (in_corner and z == N_WALL[1])),
                        corbel=corbel, inner=(x == E_WALL[1] and not in_corner),
                        post_here=post_here, lantern_here=lant,
                        facing='+x' if x == E_CORBEL else '-z')
    # north curtain, from the corner to ward 1's tower
    for x in range(E_WALL[1] + 1, TOWER[0][0]):
        for z in range(N_WALL[0], N_CORBEL + 1):
            wall_column(w, x, z, outer=(z == N_WALL[1]), corbel=(z == N_CORBEL),
                        inner=(z == N_WALL[0]), post_here=(x % 5 == 4),
                        lantern_here=(x % 10 == 9), facing='-z')
    copy_ward1_tower(w)


def crane(w, mast, jib_dir, jib_len, load='barrel'):
    """A small timber jib crane: stone foot, dark oak mast, jib at y 8, chain and load."""
    mx, mz = mast
    w.put(mx, 0, mz, 'stone_bricks')
    w.fill(mx, 1, mz, mx, 8, mz, POST)
    dz = 1 if jib_dir == '+z' else -1
    for i in range(1, jib_len + 1):
        w.put(mx, 8, mz + dz * i, POST, axis='z')
    w.put(mx, 7, mz + dz, 'dark_oak_stairs', facing='-z' if dz > 0 else '+z', half='top')
    w.put(mx, 8, mz - dz, 'cobblestone')                          # counterweight
    w.put(mx, 7, mz - dz, 'chain')
    ez = mz + dz * jib_len
    w.fill(mx, 5, ez, mx, 7, ez, 'chain')
    w.put(mx, 4, ez, load)
    w.put(mx, 9, mz, 'lantern')
    return (mx, 8, ez)


def scaffold(w, cells):
    for x, z, h in cells:
        w.fill(x, 0, z, x, h - 1, z, 'scaffolding')


# ---------------------------------------------------------------- option 1: L-shed
def hh_east(x):
    return LOW_HH + (x - E_WING[0])               # x 2 at the wall (g+4.5) .. x 6 yard eave (g+6.5)


def hh_north(z):
    return LOW_HH + (N_WING[1] - z)               # z 13 at the wall .. z 9 yard eave


def build_opt1():
    w = World()
    site(w)
    e0, e1 = E_WING
    n0, n1 = N_WING
    # floors: stone under the sheds, gravel yard
    with site_ground():
        w.fill(USE0, -1, USE0, USE1, -1, USE1, YARD)
    w.fill(e0, -1, USE0, e1, -1, USE1, FLOOR)
    w.fill(e0, -1, n0, N_WING_X1, -1, n1, FLOOR)
    # roof (v2, USER: high side inside): each wing rises from the curtain to its yard eave.
    # Where the wings meet the corner takes the LOWER of the two slopes, which makes a valley
    # from the inner corner down to the wall corner (marked in polished deepslate); the low
    # edge butts the curtain's inner face, so there is no gap along the walls.
    cells = {}
    for x in range(e0, e1 + 2):
        for z in range(1, n1 + 1):
            cells[(x, z)] = hh_east(x)
    valley = set()
    for x in range(e0, N_WING_X1 + 1):
        for z in range(n0 - 1, n1 + 1):
            if (x, z) in cells:
                if hh_north(z) == cells[(x, z)]:
                    valley.add((x, z))
                cells[(x, z)] = min(cells[(x, z)], hh_north(z))
            else:
                cells[(x, z)] = hh_north(z)
    for (x, z), hh in cells.items():
        roof_at(w, x, z, hh, VALLEY if (x, z) in valley else ROOF)
    # posts to the front beam (g+4), tie beams from the wall at g+3, struts under the roof
    for z in E_POSTS_Z:
        post(w, e1, z, top=FRONT_Y - 1)
        w.fill(e0, BEAM_Y, z, e1 - 1, BEAM_Y, z, POST, axis='x')
    for x in N_POSTS_X:
        post(w, x, n0, top=FRONT_Y - 1)
        w.fill(x, BEAM_Y, n0 + 1, x, BEAM_Y, n1, POST, axis='z')
    w.fill(e1, FRONT_Y, USE0, e1, FRONT_Y, n0, POST, axis='z')
    w.fill(e1 + 1, FRONT_Y, n0, N_WING_X1, FRONT_Y, n0, POST, axis='x')
    post(w, e0, USE0)                                  # back post at the east wing's south end
    for (x, z), hh in cells.items():                   # struts; planks close the two gable ends
        b = w.get(x, BEAM_Y, z)
        if b and b.name == POST and not (x == e1 or z == n0):
            end = z == USE0 or x == N_WING_X1
            for y in range(BEAM_Y + 1, roof_bottom(hh)):
                w.put(x, y, z, PLANK if end else FENCE)
    # east wing: the chest wall, 2 high (containers, metalwork, lighting, south to north)
    for (_, icon), za, zb in E1_RUN:
        for z in range(za, zb + 1):
            for y in (0, 1):
                chest(w, e0, y, z, '+x', icon)
    # cues: barrels by the containers, chains hanging from the roof over the metalwork,
    # a lantern standing on the lighting chests (non-full blocks: the chests still open)
    w.put(e1, 0, 3, 'barrel'); w.put(e1, 1, 3, 'barrel'); w.put(e1, 0, 4, 'barrel')   # on the post line
    w.fill(e0, 2, 8, e0, roof_bottom(hh_east(e0)) - 1, 8, 'chain')
    w.put(e0, 2, 11, 'lantern')
    # north wing along the wall, z 13: ladders and scaffolding with a ladder on the wall beside
    # them, crafting table, stonecutter, copper golem supplies
    for x in (3, 4):
        for y in (0, 1):
            chest(w, x, y, n1, '-z', LADDER[1])
    w.fill(5, 0, n1, 5, roof_bottom(cells[(5, n1)]) - 1, n1, 'ladder', wall='+z')
    w.put(6, 0, n1, 'crafting_table')
    w.put(7, 0, n1, 'stonecutter', axis='x')
    for x in (8, 9, 10, 11):
        for y in (0, 1):
            chest(w, x, y, n1, '-z', COPPER[1])
    # cues by the copper corner: a carved pumpkin on the floor and a copper golem in the yard
    # corner (the pumpkin stands on stone, not on a copper block, so no golem is made)
    w.put(N_WING_X1, 0, n1 - 1, 'carved_pumpkin', facing='-z')
    w.put(12, 0, n0 + 1, 'copper_golem', facing='-z')
    # misc / current job: one double by the yard on the post line, a lantern on it
    for x in (9, 10):
        chest(w, x, 0, n0, '-z', MISC[1])
    w.put(10, 1, n0, 'lantern')
    # hanging lanterns under the tie beams
    for x, z in ((3, 6), (3, 10), (8, 12), (11, 12)):
        w.put(x, BEAM_Y - 1, z, 'lantern', hanging=True)
    # yard: crane and scaffolding stack
    jib = crane(w, (11, 7), '-z', 4) if CRANE else None
    scaffold(w, [(9, 2, 4), (10, 2, 3), (9, 3, 2)])
    return w, jib, cells


def labels_opt1(view, jib):
    n = lambda g, k: f'{g[0]} ({k} double{"s" if k > 1 else ""})'   # noqa: E731
    Ls = []
    if view == 'iso':
        Ls += [
            L('Curtain walk at g+7 (Y 100), rail to g+9.5', (5.5, WALK_TOP, 15.5), 'right'),
            L('Ward 1 NE corner tower (stays)', (12, 9, 14), 'left'),
            L('East wing: containers, metalwork, lighting; 20 chests, 2 high', (3, 1.5, 5.5), 'right'),
            L('Barrels by the containers chests', (5.5, 1.5, 3.5), 'right'),
            L('North wing: ladders and scaffolding, workshop, copper golem supplies', (9.5, 1.5, 12.9), 'left'),
            L('Copper golem by the supplies', (12.5, 1, 11.5), 'left'),
            L('Misc / current job chest', (10, 0.5, 10), 'left'),
            L('Lean-to roof: high eave g+6.5 on the yard side, down to g+4.5 at the curtain', (5.5, 6, 5.5), 'right'),
            L('Valley where the wings meet', (4, 5.5, 11), 'right'),
            L('Scaffolding stack', (9.5, 3, 2.5), 'left'),
        ]
        if jib:
            Ls.append(L('Mini timber crane (CRANE toggle)', (11.5, 8.5, 5.5), 'left'))
    elif view == 'plan':
        Ls += [
            L(n(CONTAIN, 4), (2.5, 2, 5), 'right'),
            L('Barrels: cue for containers', (5.5, 2, 3.5), 'right'),
            L(n(METAL, 4) + ', chains hanging over them', (2.5, 2, 9), 'right'),
            L(n(LIGHT, 2) + ', a lantern on top', (2.5, 2, 12), 'right'),
            L(n(LADDER, 2), (4, 2, 13.5), 'right'),
            L('Ladder on the wall', (5.5, 1, 13.9), 'right'),
            L('Crafting table and stonecutter', (7, 1, 13.5), 'left'),
            L(n(COPPER, 4), (10, 2, 13.5), 'left'),
            L('Carved pumpkin and copper golem (cues)', (11.5, 1, 12.5), 'left'),
            L(n(MISC, 1), (10, 1, 10.5), 'left'),
            L('Scaffolding stack', (9.5, 2, 2.5), 'left'),
            L('Ward 1 NE corner tower', (16, 2, 16), 'left'),
            L('Ward 1 east curtain (coming down)', (16, 0, 6), 'left'),
        ]
        if jib:
            Ls.append(L('Crane mast', (11.5, 2, 7.5), 'left'))
    else:   # front
        Ls += [
            L('Curtain walk g+7 (Y 100)', (9.5, WALK_TOP, 14), 'right'),
            L('Parapet rail top g+9.5', (6.5, RAIL_TOP, 18), 'right'),
            L('High eave g+6.5 on the yard side (Y 99.5)', (6.5, 6.5, 1), 'right'),
            L('Low edge g+4.5 against the curtain', (2.5, 4.5, 12), 'right'),
            L('Front beam g+4 to g+5: clear height 4', (5.5, 4.5, 2), 'right'),
            L('Ward 1 NE corner tower', (16, 11, 12), 'right'),
        ]
        if jib:
            Ls.append(L('Crane jib at g+8', (11.5, 8.5, 5), 'right'))
    return Ls


# ---------------------------------------------------------------- option 3: pavilion
def hh_pav(x):
    return EAVE_HH + min(x - PAV_X[0], PAV_X[1] - x)


def build_opt3():
    w = World()
    site(w)
    x0, x1 = PAV_X
    z0, z1 = PAV_Z
    with site_ground():
        w.fill(USE0, -1, USE0, USE1, -1, USE1, YARD)
    w.fill(x0, -1, z0, x1, -1, z1, FLOOR)
    w.fill(x0 + 1, -1, z0 + 1, x1 - 1, -1, z1 - 1, PAVE)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            roof_at(w, x, z, hh_pav(x))
    for x in PAV_POSTS_X:
        for z in PAV_POSTS_Z:
            post(w, x, z)
        w.fill(x, BEAM_Y, PAV_POSTS_Z[0], x, BEAM_Y, PAV_POSTS_Z[-1], POST, axis='z')
    for z in PAV_POSTS_Z:                               # tie beams with king posts and struts
        w.fill(PAV_POSTS_X[0] + 1, BEAM_Y, z, PAV_POSTS_X[1] - 1, BEAM_Y, z, POST, axis='x')
        for x in range(PAV_POSTS_X[0] + 1, PAV_POSTS_X[1]):
            fill = PLANK if z != PAV_POSTS_Z[1] else None   # closed gables at the two ends
            for y in range(BEAM_Y + 1, roof_bottom(hh_pav(x))):
                if fill:
                    w.put(x, y, z, fill)
                elif x in (5, 7, 8, 10):
                    w.put(x, y, z, FENCE)
    a, b = SPINE
    # front end: current job chest and crafting table, then stonecutter and a barrel
    chest(w, a, 0, 2, '-z', 'paper')
    w.put(b, 0, 2, 'crafting_table')
    w.put(a, 0, 3, 'stonecutter', axis='z')
    w.put(b, 0, 3, 'barrel')
    w.put(b, 1, 2, 'lantern')
    # the spine: x 7 faces east (-x), x 8 faces west (+x), z 4..9, 2 high; (group, icon) per pair
    east = [METAL, METAL, LIGHT]
    west = [CONTAIN, CONTAIN, LADDER]
    for i in range(3):
        for z in (SPINE_Z[0] + 2 * i, SPINE_Z[0] + 2 * i + 1):
            for y in (0, 1):
                chest(w, a, y, z, '-x', east[i][1])
                chest(w, b, y, z, '+x', west[i][1])
    # back end: copper golem supplies
    for x in (a, b):
        for y in (0, 1):
            chest(w, x, y, 10, '+z', COPPER[1])
    # cues: chains under the middle tie beam by the metalwork, a lantern on the lighting
    # chests, barrels on the west post line by the containers, a ladder on a post and the
    # scaffolding stack by the ladders chests, a carved pumpkin and a golem by the copper
    w.put(a - 1, BEAM_Y - 1, PAV_POSTS_Z[1], 'chain')
    w.put(a, 2, SPINE_Z[1], 'lantern')
    px = PAV_POSTS_X[1]
    w.put(px, 0, 4, 'barrel'); w.put(px, 1, 4, 'barrel'); w.put(px, 0, 5, 'barrel')
    w.fill(px + 1, 0, PAV_POSTS_Z[1], px + 1, BEAM_Y, PAV_POSTS_Z[1], 'ladder', wall='-x')
    w.put(b + 1, 0, 11, 'carved_pumpkin', facing='+z')
    w.put(a - 1, 0, 11, 'copper_golem', facing='+z')
    for x, z in ((5, 6), (10, 6), (5, 10), (10, 10)):
        w.put(x, BEAM_Y - 1, z, 'lantern', hanging=True)
    jib = crane(w, PAV_CRANE, '-z', 4) if CRANE else None
    scaffold(w, [(px + 1, 8, 3), (px + 1, 9, 2)])
    return w, jib, (east, west)


def labels_opt3(view, jib, groups):
    n = lambda g, k: f'{g[0]} ({k} double{"s" if k > 1 else ""})'   # noqa: E731
    Ls = []
    if view == 'iso':
        Ls += [
            L('Curtain walk at g+7 (Y 100), rail to g+9.5', (4.5, WALK_TOP, 15.5), 'right'),
            L('Ward 1 NE corner tower (stays)', (12, 9, 14), 'left'),
            L('Storage spine: 24 chests back to back, 2 high', (9, 1.5, 5), 'right'),
            L('Misc / current job chest and crafting table', (7.5, 0.5, 1.9), 'right'),
            L('Ladder on a post by the ladders and scaffolding chests', (12.5, 1.5, 6.5), 'left'),
            L('Barrels by the containers chests', (11.5, 1.5, 4.5), 'left'),
            L('Gable roof, top g+6.5: half a block under the walk', (5.5, 6, 3), 'right'),
            L('Open on all four sides', (3.5, 0, 1.5), 'right'),
        ]
        if jib:
            Ls.append(L('Mini timber crane (CRANE toggle)', (PAV_CRANE[0] + .5, 8.5, PAV_CRANE[1] - 2), 'left'))
    elif view == 'plan':
        Ls += [
            L(n(METAL, 4) + ', a chain under the beam', (7, 2, 6), 'right'),
            L(n(LIGHT, 2) + ', a lantern on top', (7, 2, 9), 'right'),
            L(n(CONTAIN, 4), (9, 2, 6), 'left'),
            L('Barrels: cue for containers', (11.5, 2, 4.5), 'left'),
            L(n(LADDER, 2), (9, 2, 9), 'left'),
            L('Ladder on the post, scaffolding stack', (12.5, 2, 7.5), 'left'),
            L(n(COPPER, 2), (7.5, 2, 11), 'right'),
            L('Carved pumpkin and copper golem (cues)', (6.5, 1, 11.5), 'right'),
            L('Misc / current job chest (single)', (7.5, 1, 2.5), 'right'),
            L('Crafting table, stonecutter, barrel', (8.5, 1, 3), 'left'),
            L('Ward 1 NE corner tower', (16, 2, 16), 'left'),
            L('Ward 1 east curtain (coming down)', (16, 0, 3), 'left'),
        ]
        if jib:
            Ls.append(L('Crane mast', (PAV_CRANE[0] + .5, 2, PAV_CRANE[1] + .5), 'left'))
    else:
        Ls += [
            L('Curtain walk g+7 (Y 100)', (4.5, WALK_TOP, 14), 'right'),
            L('Parapet rail top g+9.5', (1.5, RAIL_TOP, 18), 'right'),
            L('Ridge top g+6.5 (Y 99.5)', (7.5, 6.5, 1), 'right'),
            L('Eave g+4.5, clear height 3 under the beams', (10.5, 3, 2), 'right'),
            L('Ward 1 NE corner tower', (16, 11, 12), 'right'),
        ]
        if jib:
            Ls.append(L('Crane jib at g+8', (PAV_CRANE[0] + .5, 8.5, PAV_CRANE[1] - 2), 'right'))
    return Ls


# ---------------------------------------------------------------- renders
COMPASS = {'+x': 'W', '-x': 'E', '+z': 'N', '-z': 'S'}
ISO_PITCH = 24            # render setting: low enough to see under the eaves
ISO_YAW = 45              # render setting
PLAN_CLIP_Y = 2           # render setting: the plan cuts under the roofs
GUIDES = [((OLD_E_WALL[0], 0, 0), (OLD_E_WALL[0], 0, 12)),
          ((OLD_E_WALL[1] + 1, 0, 0), (OLD_E_WALL[1] + 1, 0, 12))]
PLOT_GUIDES = [((USE0, 0, USE0), (USE1 + 1, 0, USE0)), ((USE1 + 1, 0, USE0), (USE1 + 1, 0, USE1 + 1)),
               ((USE0, 0, USE0), (USE0, 0, USE1 + 1)), ((USE0, 0, USE1 + 1), (USE1 + 1, 0, USE1 + 1))]


def views(name, title, w, labels_fn, note):
    paths = {}
    p = f'{OUT}/construction_yard_{name}_iso.png'
    render(w, iso('front-right', yaw=ISO_YAW, pitch=ISO_PITCH), p, labels=labels_fn('iso'), title=title + ' (from the open south-west corner)',
           note=note, compass=COMPASS, refine='crossings')
    paths['iso'] = p
    p = f'{OUT}/construction_yard_{name}_plan.png'
    render(w, ortho('top'), p, labels=labels_fn('plan'), clip={'y': (None, PLAN_CLIP_Y)},
           title=title + ': plan, cut under the roof', compass=COMPASS, grid=True,
           guides=GUIDES + PLOT_GUIDES, refine='crossings',
           note='Dashed: the 12 x 12 usable plot (x and z 2..13) and the line of ward 1\'s east curtain, '
                'which the user is taking down. North is up; every chest is 2 high; a double is two chests side by side.')
    paths['plan'] = p
    p = f'{OUT}/construction_yard_{name}_front.png'
    render(w, ortho('front'), p, labels=labels_fn('front'), ruler=True,
           ruler_vfmt=lambda y: 'g' if y == 0 else f'g{y:+d}',
           title=title + ': front (south) elevation, with the curtain behind', refine='crossings',
           note='The ruler numbers block rows from g (the walking level, Y 93); the labels give surface '
                'heights, so the walk surface at g+7 is the top of row g+6.')
    paths['front'] = p
    return paths


def compare(a, b, path):
    ims = [Image.open(a), Image.open(b)]
    h = min(im.height for im in ims)
    ims = [im.resize((round(im.width * h / im.height), h)) for im in ims]
    gap, margin, head = 40, 40, 110
    W = sum(im.width for im in ims) + gap + 2 * margin
    sheet = Image.new('RGB', (W, h + head + margin), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, 30), 'Construction yard, chunk 169, -14: option 1 (L-shed round a yard) and '
           'option 3 (open pavilion)', fill=INK, font=font(34))
    x = margin
    for im in ims:
        sheet.paste(im, (x, head))
        x += im.width + gap
    sheet.save(path)


SECTION_Z = 6             # render setting: the east wing section cuts through a post and tie beam
SECTION_X1 = 9            # render setting: keep the section to the wing and a strip of yard


def section_opt1(w, path):
    """Section through the east wing at z = SECTION_Z, looking north: the curtain, the chests,
    the tie beam, the post and the roof rising from the wall to the yard."""
    z = SECTION_Z + .5
    render(w, ortho('front'), path, clip={'z': (SECTION_Z, SECTION_Z), 'x': (None, SECTION_X1)}, ruler=True,
           ruler_vfmt=lambda y: 'g' if y == 0 else f'g{y:+d}',
           title='Option 1 v2: section through the east wing, looking north',
           labels=[L('Curtain walk g+7 (Y 100)', (-0.5, WALK_TOP, z), 'right'),
                   L('Parapet rail top g+9.5', (-2.5, RAIL_TOP, z), 'right'),
                   L('Low edge g+4.5, tight to the curtain face', (2, 4.5, z), 'right'),
                   L('High eave g+6.5 over the yard', (6.5, 6.5, z), 'right'),
                   L('Tie beam g+3, strut to the roof', (3.5, 3.5, z), 'right'),
                   L('Post and front beam: clear height 4', (5.5, 2, z), 'right'),
                   L('Chests 2 high against the wall', (2.5, 1, z), 'right')],
           note='The roof slopes down toward the curtain (USER: high side inside) and stays under the '
                'walk. The ruler numbers block rows; the labels give surface heights.', refine='crossings')


def main():
    os.makedirs(OUT, exist_ok=True)
    w1, jib1, cells1 = build_opt1()
    top1 = max(hh for hh in cells1.values()) / 2
    low1 = min(hh for hh in cells1.values()) / 2
    assert top1 < WALK_TOP, top1
    n1 = sum(1 for _, b in w1.items() if b.name == 'chest')
    p1 = views('opt1', 'Option 1 v2: L-shaped shed round a yard', w1,
               lambda v: labels_opt1(v, jib1),
               f'PROPOSAL. Open-fronted lean-to along the north and east curtain, {n1} chests '
               f'(17 doubles: the misc / current job double by the yard included). The roof is high on the '
               f'yard side (g+{top1:g}) and slopes down to the curtain (g+{low1:g}), under the walk at g+7. '
               'The crane is one toggle (CRANE).')
    section_opt1(w1, f'{OUT}/construction_yard_opt1_section.png')
    print('option 1 chests', n1, 'roof high', top1, 'low', low1)
    if OPTION3:
        w3, jib3, groups = build_opt3()
        top3 = max(hh_pav(x) for x in range(PAV_X[0], PAV_X[1] + 1)) / 2
        assert top3 < WALK_TOP, top3
        n3 = sum(1 for _, b in w3.items() if b.name == 'chest')
        p3 = views('opt3', 'Option 3: open pavilion', w3, lambda v: labels_opt3(v, jib3, groups),
                   f'PROPOSAL. One gable roof on 6 posts over a storage spine, open on all sides, {n3} chests '
                   f'(14 doubles and the current job chest), ridge top g+{top3:g}, under the walk at g+7.')
        compare(p1['iso'], p3['iso'], f'{OUT}/construction_yard_compare.png')
    print('usable plot world X', world_xyz(USE1, 0, 0)[0], '..', world_xyz(USE0, 0, 0)[0],
          'Z', world_xyz(0, 0, USE1)[2], '..', world_xyz(0, 0, USE0)[2])


if __name__ == '__main__':
    main()
