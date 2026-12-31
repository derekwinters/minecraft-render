"""Palespire mining quarry: a small stepped stone pit with a timber crane
tower standing in it, timber shoring on its walls, loose stone piles round
it, and a small stone quarry house on the rim.

    python -m blockrender scenes/palespire/quarry/quarry.py

    out/palespire_quarry_iso.png        from the front-left, labelled
    out/palespire_quarry_iso_back.png   from the back-right
    out/palespire_quarry_front.png      front elevation with block rulers
    out/palespire_quarry_plan.png       plan cut at y 1: the pit's steps and the house's walls
    out/palespire_quarry_section.png    section through the pit and the crane tower (z >= 6)
    out/palespire_quarry_cutaway.png    the quarry house cut away above y 2
    out/palespire_quarry_3d/            litematic, nbt, 3D viewer and placement note

The quarry house is a Mason file (quarry_house.mason.yaml, the workshop hall
words), stamped here with its hall's front-left corner at x 0, z 0; the pit,
the crane tower, the shoring and the piles are built here. Coordinates as
CLAUDE.md: x across the front, y up, z into the build; y 0 is the walking
surface (the grass at y -1).

Sources: USER = stated by the user, ESTIMATE = proposed here.
USER: a mining quarry for Palespire; the pit smaller, the crane tower kept,
the quarry building smaller; then the pit deeper and the crane on the same
side as the building. Every size below is an ESTIMATE within that.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.dirname(HERE)
sys.path.insert(0, STYLE)

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.mason.stamp import stamp                       # noqa: E402

HOUSE = os.path.join(HERE, 'quarry_house.mason.yaml')
HOUSE_SITE_CORNER = (3, 3)   # the hall's front-left corner in its Mason site (quarry_house.mason.yaml `at:`)
HOUSE_WIDE, HOUSE_DEEP = 7, 7   # ESTIMATE (USER: smaller than the workshops' 11 x 9): set in the Mason file
HOUSE_RIDGE = 9              # the house's ridge row (Mason's 45-degree roof on a 7-wide hall)

# ---- the pit (USER: smaller than a big quarry, then deeper; sizes ESTIMATE)
PIT_X0, PIT_W = 11, 15       # ESTIMATE: 15 across, starting 4 blocks right of the house's right wall
PIT_Z0, PIT_D = -3, 13       # ESTIMATE: 13 front to back, its front 3 blocks ahead of the house's front
RING_W = 2                   # ESTIMATE: each ledge 2 wide
LEVELS = (3, 6, 9, 12)       # USER: deeper; depths ESTIMATE: three ledges 3, 6 and 9 down the front and right sides,
#                              then the floor 12 below the grass; the left (house side) and back walls drop sheer
#                              the full 12 to the floor
JAG_EDGE = 0.30              # ESTIMATE (look): share of ledge-edge cells left standing a block higher
JAG_OUT = 0.12               # ESTIMATE (look): share of grass cells just outside the pit dug a block down
JAG_WALL = 0.35              # ESTIMATE (look): share of the sheer walls' columns notched a block deeper in
SEED = 366                   # any fixed number: the same jagged edges and stone patches every render

# ---- the ground round it (ESTIMATE)
GROUND_X = (-4, 28)          # ESTIMATE: the patch of ground shown
GROUND_Z = (-7, 13)
DIRT_DEEP = 1                # ESTIMATE: a row of dirt under the grass (y -2), stone below
BOTTOM = -13                 # ESTIMATE: one row of rock under the pit floor (the floor block y -13)
STONE_MIX = (('andesite', 0.16), ('diorite', 0.08), ('cobblestone', 0.05), ('gravel', 0.03))  # ESTIMATE (look)
RIM_BAND = 2                 # ESTIMATE: worn coarse dirt and gravel up to 2 blocks out from the pit
RIM_DIRT, RIM_GRAVEL = 0.45, 0.15   # ESTIMATE (look): shares of the band

# ---- shoring (ESTIMATE): on the sheer left and back walls, full-height posts tied by horizontal log walers
POST_EVERY = 4               # ESTIMATE: a post every 4 blocks along a sheer wall
WALERS = (-10, -6, -2)       # ESTIMATE: the rows of the three walers along the sheer walls
SHORE_LOG = 'spruce_log'
SHORE_HEADER = 'stripped_spruce_log'

# ---- the crane tower (USER: keep it; sizes ESTIMATE, to suit the smaller pit)
TOWER_X0, TOWER_Z0 = 12, 5   # USER: on the house side of the pit; ESTIMATE: a 3 x 3 timber tower on the pit floor
#                              against the sheer left wall (1 in from it), 2 in from the back wall
TOWER_SIZE = 3
TOWER_RINGS = (-8, -4, 0, 4)  # ESTIMATE: log rings round the tower every 4 rows
PLATFORM_Y = 6               # ESTIMATE: the platform's floor, 6 above the grass (18 above the pit floor)
PLATFORM_OVER = 1            # ESTIMATE: the platform 1 wider than the tower each side (5 x 5)
MAST_TOP = 10                # ESTIMATE: the mast from the platform to y 10, the jib on y 10
JIB_X = (10, 20)             # USER: the jib reaching out over the pit; ESTIMATE: 7 out to the right over the floor,
#                              a short tail left over the rim with a counterweight
HOIST_X = 19                 # ESTIMATE: the hoist over the floor's right edge, at the foot of the steps
LOAD_Y = -9                  # ESTIMATE: the load (a block of stone) 3 over the pit floor
COUNTERWEIGHT = 'cobblestone'   # ESTIMATE: a block under the jib's tail
LADDER_Z = 6                 # the tower's ladder on its left face, in the middle (from the rim by the path)
PIT_LADDER_Z = 7             # ESTIMATE: ladders down the right side of each step
WOOD = 'spruce'

# ---- loose stone piles (ESTIMATE): (x0, z0, x1, z1, seed); each stands on whatever is under it
PILES = (
    (13, -6, 15, -5, 1),     # in front of the pit, by the path
    (26, -1, 27, 1, 2),      # right of the pit
    (23, 11, 25, 12, 3),     # behind the pit
    (16, 7, 17, 8, 4),       # on the pit floor, right of the tower
    (18, 4, 18, 5, 5),       # on the pit floor, under the hoist
    (8, -5, 9, -4, 6),       # by the house's front
)
PILE_BLOCKS = ('stone', 'stone', 'cobblestone', 'andesite', 'stone', 'diorite')   # ESTIMATE (look)
STOCK = ((7, 5, 8, 6),)      # ESTIMATE: dressed stone bricks by the house's side door, 2 x 2, two high
PATH = (7, 3, PIT_X0 - 1)    # ESTIMATE: a dirt path from the side door (z 3) to the pit's rim ...
PATH_TURN = (3, LADDER_Z)    # ... and along the rim (x 10) to the top of the tower's ladder

# ---- placement in the world (ESTIMATE: no site given yet)
GROUND_Y = 64                # ESTIMATE: the walking surface at Y 64
EXPORT_OFFSET = (0, GROUND_Y, 0)

# ---- views (ESTIMATE, view only)
LABEL_SIZE = 24
ISO_YAW, ISO_PITCH = 38, 50   # pitched steeply to see down into the pit
SCALE_ISO = 34
SCALE_ELEV = 40
SCALE_PLAN = 38
SCALE_CUT = 60
CUT_Y = 2                    # the cutaway keeps the house's walls up to row 2
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30, sky=0.25, sky_full=14, sky_span=4)
OUT = 'out'
NAME = 'palespire_quarry'


def cam(view='front-left'):
    return iso(view, yaw=ISO_YAW, pitch=ISO_PITCH)


def ring(x, z):
    """How many blocks in from the pit's stepped front or right edge (x, z) is, or -1 outside
    the pit (the left and back edges are sheer: no steps)."""
    x1, z1 = PIT_X0 + PIT_W - 1, PIT_Z0 + PIT_D - 1
    if not (PIT_X0 <= x <= x1 and PIT_Z0 <= z <= z1):
        return -1
    return min(x1 - x, z - PIT_Z0)


def level(k):
    """The depth (blocks of air below the grass) at ring k."""
    return LEVELS[min(k // RING_W, len(LEVELS) - 1)]


def ground(w):
    """Grass over dirt over rock, the rock mixed in 2 x 2 x 2 patches."""
    rng = random.Random(SEED)
    patch = {}
    for x in range(GROUND_X[0], GROUND_X[1] + 1):
        for z in range(GROUND_Z[0], GROUND_Z[1] + 1):
            w.put(x, -1, z, 'grass_block')
            for y in range(-1 - DIRT_DEEP, -1):
                w.put(x, y, z, 'dirt')
            for y in range(BOTTOM, -1 - DIRT_DEEP):
                key = (x // 2, y // 2, z // 2)
                if key not in patch:
                    r, name = rng.random(), 'stone'
                    for blk, share in STONE_MIX:
                        if r < share:
                            name = blk
                            break
                        r -= share
                    patch[key] = name
                w.put(x, y, z, patch[key])


def pit(w):
    """Dig the pit: stepped down its front and right, sheer at its left and back -> {(x, z): depth}."""
    rng = random.Random(SEED + 1)
    x1, z1 = PIT_X0 + PIT_W - 1, PIT_Z0 + PIT_D - 1
    floor = RING_W * (len(LEVELS) - 1)            # the floor starts this far in from the front and right
    depth = {}
    for x in range(PIT_X0 - 1, x1 + 2):
        for z in range(PIT_Z0 - 1, z1 + 2):
            k = ring(x, z)
            if k < 0:
                sheer = (x == PIT_X0 - 1 and PIT_Z0 + floor <= z <= z1) or (z == z1 + 1 and PIT_X0 <= x <= x1 - floor)
                if (x, z) in path_cells():
                    continue                             # keep the rim whole under the path
                if sheer and rng.random() < JAG_WALL:      # a notch in a sheer wall
                    depth[(x, z)] = LEVELS[-1] - rng.choice((0, 1, 2, 3))
                elif rng.random() < JAG_OUT:             # the rim crumbling a block outside the cut
                    depth[(x, z)] = 1
                continue
            d = level(k)
            inner_edge = k % RING_W == RING_W - 1 and k < floor
            if inner_edge and rng.random() < JAG_EDGE:
                d -= 1
            depth[(x, z)] = d
    for (x, z), d in depth.items():
        for y in range(-d, 0):
            w.remove(x, y, z)
    return depth


def rim(w, depth):
    """Worn coarse dirt and gravel on the grass round the pit, and the path."""
    rng = random.Random(SEED + 2)
    x1, z1 = PIT_X0 + PIT_W - 1, PIT_Z0 + PIT_D - 1
    for x in range(PIT_X0 - RIM_BAND - 1, x1 + RIM_BAND + 2):
        for z in range(PIT_Z0 - RIM_BAND - 1, z1 + RIM_BAND + 2):
            if ring(x, z) >= 0 or (x, z) in depth:
                continue
            gap = max(PIT_X0 - x, x - x1, PIT_Z0 - z, z - z1)
            fade = 1.0 if gap <= 1 else 0.5
            r = rng.random()
            if r < RIM_GRAVEL * fade:
                w.put(x, -1, z, 'gravel')
            elif r < (RIM_GRAVEL + RIM_DIRT) * fade:
                w.put(x, -1, z, 'coarse_dirt')
    for x, z in path_cells():
        w.put(x, -1, z, 'dirt_path')


def path_cells():
    """The path's cells: from the side door to the rim, then along the rim to the tower's ladder."""
    x0, z, xe = PATH
    cells = [(x, z) for x in range(x0, xe + 1)]
    cells += [(xe, zz) for zz in range(PATH_TURN[0] + 1, PATH_TURN[1] + 1)]
    return cells


def shoring(w):
    """Full-height spruce posts tied by log walers along the sheer left and back walls
    (the steps' low walls stand unshored)."""
    x1, z1 = PIT_X0 + PIT_W - 1, PIT_Z0 + PIT_D - 1
    f0 = RING_W * (len(LEVELS) - 1)
    foot = -LEVELS[-1]
    for along_x, fixed, (r0, r1) in ((True, z1, (PIT_X0 + 1, x1 - f0)), (False, PIT_X0, (PIT_Z0 + f0, z1 - 1))):
        for u in range(r0, r1 + 1):
            x, z = (u, fixed) if along_x else (fixed, u)
            post = (u - r0) % POST_EVERY == 0 if along_x else (r1 - u) % POST_EVERY == 0
            for y in range(foot, 0):
                if post:
                    w.put(x, y, z, SHORE_LOG)
                elif y in WALERS:
                    w.put(x, y, z, SHORE_HEADER, axis='x' if along_x else 'z')


def ladders(w):
    """A ladder down the right wall of each step, at PIT_LADDER_Z."""
    for i in range(len(LEVELS)):
        x = PIT_X0 + PIT_W - 1 - i * RING_W
        top = -(LEVELS[i - 1] if i else 0)
        for y in range(-LEVELS[i], top):
            w.put(x, y, PIT_LADDER_Z, 'ladder', wall='+x')


def tower(w):
    """The crane tower: four log corner posts from the pit floor to the platform,
    log rings, a plank back for the ladder on the left face, a railed 5 x 5
    platform, the mast, the jib with its hoist chain and load, and the tail's
    counterweight -> {name: point} for labels."""
    log, x0, z0, n = f'{WOOD}_log', TOWER_X0, TOWER_Z0, TOWER_SIZE
    x1, z1 = x0 + n - 1, z0 + n - 1
    foot = -LEVELS[-1]
    for x in (x0, x1):
        for z in (z0, z1):
            for y in range(foot, PLATFORM_Y):
                w.put(x, y, z, log)
    for y in TOWER_RINGS:
        for x in range(x0 + 1, x1):
            for z in (z0, z1):
                w.put(x, y, z, f'stripped_{WOOD}_log', axis='x')
        for z in range(z0 + 1, z1):
            for x in (x0, x1):
                w.put(x, y, z, f'stripped_{WOOD}_log', axis='z')
    for x in range(x0 + 1, x1):                  # fence lattice in the middle of the front, back and right faces
        for y in range(foot, PLATFORM_Y):
            if y not in TOWER_RINGS:
                w.put(x, y, z0, f'{WOOD}_fence')
                w.put(x, y, z1, f'{WOOD}_fence')
    for z in range(z0 + 1, z1):
        for y in range(foot, PLATFORM_Y):
            w.put(x0, y, z, f'{WOOD}_planks')    # the ladder's back on the left face
            if y not in TOWER_RINGS:
                w.put(x1, y, z, f'{WOOD}_fence')
    for y in range(foot, PLATFORM_Y + 1):
        w.put(x0 - 1, y, LADDER_Z, 'ladder', wall='+x')
    o = PLATFORM_OVER
    px0, px1, pz0, pz1 = x0 - o, x1 + o, z0 - o, z1 + o
    for x in range(px0, px1 + 1):
        for z in range(pz0, pz1 + 1):
            w.put(x, PLATFORM_Y, z, f'{WOOD}_planks')
            if x in (px0, px1) or z in (pz0, pz1):
                w.put(x, PLATFORM_Y + 1, z, f'{WOOD}_fence')
    w.remove(x0 - 1, PLATFORM_Y, LADDER_Z)       # the ladder comes up through the platform's edge
    w.put(x0 - 1, PLATFORM_Y, LADDER_Z, 'ladder', wall='+x')
    w.remove(x0 - 1, PLATFORM_Y + 1, LADDER_Z)
    w.put(px1, PLATFORM_Y + 2, pz0, 'lantern')
    mx, mz = x0 + n // 2, z0 + n // 2
    for y in range(PLATFORM_Y + 1, MAST_TOP + 1):
        w.put(mx, y, mz, log)
    w.put(mx, MAST_TOP + 1, mz, f'{WOOD}_fence')
    for x in range(JIB_X[0], JIB_X[1] + 1):
        if x != mx:
            w.put(x, MAST_TOP, mz, log, axis='x')
    w.put(mx + 1, MAST_TOP - 1, mz, f'{WOOD}_stairs', facing='-x', half='top')   # knee braces under the jib
    w.put(mx - 1, MAST_TOP - 1, mz, f'{WOOD}_stairs', facing='+x', half='top')
    for y in range(LOAD_Y + 1, MAST_TOP):
        w.put(HOIST_X, y, mz, 'chain')
    w.put(HOIST_X, LOAD_Y, mz, 'stone')
    w.put(JIB_X[0], MAST_TOP - 1, mz, 'chain')     # the tail's counterweight
    w.put(JIB_X[0], MAST_TOP - 2, mz, COUNTERWEIGHT)
    return {'mast': (mx + 0.5, MAST_TOP - 1.5, mz + 0.5), 'jib': (JIB_X[1] + 0.5, MAST_TOP + 0.5, mz + 0.5),
            'chain': (HOIST_X + 0.5, LOAD_Y + 2.5, mz + 0.5), 'load': (HOIST_X + 0.5, LOAD_Y + 0.5, mz),
            'platform': (px1 + 1, PLATFORM_Y + 1, pz0 + 1), 'tail': (JIB_X[0] + 0.5, MAST_TOP - 1.5, mz + 0.5),
            'tower': (x0 + 1.5, 4.5, z0), 'tower_back': (x1 + 1, 2.5, z1 + 0.5), 'ladder': (x0 - 0.2, 1.5, LADDER_Z + 0.5),
            'top': PLATFORM_Y, 'mast_top': MAST_TOP}


def surface(w, x, z):
    """The lowest air row over (x, z) (the row a pile's first block goes in)."""
    y = 1                                        # from just over the grass down: under the platform
    while y > BOTTOM and w.get(x, y - 1, z) is None:
        y -= 1
    return y


def piles(w):
    for x0, z0, x1, z1, seed in PILES:
        rng = random.Random(SEED * 10 + seed)
        cells = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
        cells += [(x0 - 1, z0), (x1 + 1, z1)]               # a stray block each end
        for i, (x, z) in enumerate(cells):
            y = surface(w, x, z)
            w.put(x, y, z, rng.choice(PILE_BLOCKS))
            inner = x0 <= x <= x1 and z0 <= z <= z1
            if inner and rng.random() < 0.45:
                w.put(x, y + 1, z, rng.choice(PILE_BLOCKS))
    for x0, z0, x1, z1 in STOCK:
        w.fill(x0, 0, z0, x1, 0, z1, 'stone_bricks')
        w.fill(x0, 1, z0, x0, 1, z1, 'stone_bricks')
        w.put(x1, 1, z0, 'stone_brick_slab', type='bottom')


def build():
    """The quarry -> (World, crane label points)."""
    w = World()
    ground(w)
    depth = pit(w)
    rim(w, depth)
    hx, hz = HOUSE_SITE_CORNER
    stamp(w, HOUSE, at=(-hx, 0, -hz))
    shoring(w)
    ladders(w)
    t = tower(w)
    piles(w)
    return w, t


def main():
    w, t = build()
    x1, z1 = PIT_X0 + PIT_W - 1, PIT_Z0 + PIT_D - 1
    floor_y = -LEVELS[-1]
    note = (f'Pit {PIT_W} x {PIT_D}: ledges {LEVELS[0]}, {LEVELS[1]} and {LEVELS[2]} down the front and right, '
            f'the floor {LEVELS[-1]} below the grass; crane tower {TOWER_SIZE} x {TOWER_SIZE} on the house side, from the '
            f'pit floor to a platform at y {PLATFORM_Y}, jib at y {MAST_TOP}; quarry house {HOUSE_WIDE} x {HOUSE_DEEP}, '
            f'ridge y {HOUSE_RIDGE}. Deeper pit and crane by the house USER; sizes are proposals (ESTIMATE).')
    hm = HOUSE_WIDE / 2
    steps = f'Steps down the front and right: ledges {LEVELS[0]}, {LEVELS[1]} and {LEVELS[2]} down'
    render(w, cam(), f'{OUT}/{NAME}_iso.png', title='Palespire mining quarry, from the front-left', note=note,
           scale=SCALE_ISO, style=style, refine=True, labels=[
               L('Quarry house: stone walls, deepslate brick roof', (hm, HOUSE_RIDGE - 1, 3.5), side='right'),
               L('Chimney: stone bricks', (1.5, 11, 5.5), side='right'),
               L('Front door: spruce, stone brick frame', (3.5, 2, 0), side='right'),
               L('Worn rim: coarse dirt and gravel', (PIT_X0 - 1.5, 0, PIT_Z0 + 2.5), side='right'),
               L('Loose stone piles', (15.5, 1, -5.5), side='left'),
               L('Crane tower on the house side: spruce posts, log rings', t['tower'], side='right'),
               L('Tower ladder: up from the rim path', t['ladder'], side='right'),
               L('Counterweight under the jib\'s tail', t['tail'], side='right'),
               L('Platform: spruce planks, fence rail', t['platform'], side='left'),
               L('Crane jib: out over the pit', t['jib'], side='left'),
               L('Hoist chain holding a block of stone', t['chain'], side='left'),
               L(steps, (x1 - 2.5, -LEVELS[1], PIT_Z0 + 7.5), side='left'),
               L('Ladders down each step', (x1 + 0.8, -1.5, PIT_LADDER_Z + 0.5), side='left'),
           ])
    render(w, cam('back-right'), f'{OUT}/{NAME}_iso_back.png',
           title='Palespire mining quarry, from the back-right', note=note, scale=SCALE_ISO, style=style, refine=True, labels=[
               L('Crane tower: fence lattice between log rings', t['tower_back'], side='left'),
               L(steps, (PIT_X0 + 7.5, -LEVELS[1], PIT_Z0 + 4.5), side='right'),
               L('Crane jib: out over the pit', t['jib'], side='right'),
               L('Quarry house: side door to the pit', (HOUSE_WIDE, 1.5, 3.5), side='left'),
               L('Dressed stone stacked by the side door', (8, 1.5, 6.5), side='left'),
               L('Loose stone piles', (24.5, 1, 12.5), side='right'),
               L('Shoring posts along the sheer left wall', (PIT_X0 + 1, -4, z1 - 0.5), side='left'),
           ])
    render(w, ortho('front'), f'{OUT}/{NAME}_front.png', title='Palespire mining quarry: front elevation',
           note=note, scale=SCALE_ELEV, ruler=True, ruler_every=1, style=style, labels=[
               L(f'Jib: on y {MAST_TOP}', t['jib'], side='left'),
               L(f'Platform: y {PLATFORM_Y}', t['platform'], side='left'),
               L(f'Ridge: y {HOUSE_RIDGE}', (hm, HOUSE_RIDGE + 0.5, 3), side='right'),
               L('Grass: y -1 (the walking surface y 0)', (GROUND_X[0] + 1.5, -0.5, GROUND_Z[0]), side='right'),
               L('Rock under the dirt: stone, andesite, diorite', (GROUND_X[0] + 2.5, -9, GROUND_Z[0]), side='right'),
           ])
    render(w, ortho('top'), f'{OUT}/{NAME}_plan.png', clip={'y': (None, 1)},
           title='Palespire mining quarry: plan cut at y 1', note=note, scale=SCALE_PLAN, ruler=True, style=style,
           labels=[
               L(f'Quarry house: {HOUSE_WIDE} x {HOUSE_DEEP}', (1.5, 2, 1.5), side='right'),
               L('Stonecutter: the mason\'s job block', (2.5, 2, 4.5), side='right'),
               L('Side door and path to the tower', (HOUSE_WIDE + 1, 1, 3.5), side='right'),
               L(f'Crane tower: {TOWER_SIZE} x {TOWER_SIZE}, by the house', (TOWER_X0 + 1.5, 1, TOWER_Z0 + 1.5), side='right'),
               L('Shoring posts along the sheer walls', (PIT_X0 + 0.5, 1, z1 - 0.5), side='right'),
               L(f'Pit floor: {LEVELS[-1]} down', (PIT_X0 + 6.5, 1, PIT_Z0 + 11.5), side='right'),
               L(f'Pit {PIT_W} x {PIT_D}', (x1 + 0.5, 1, z1 + 0.5), side='left'),
               L(f'Rim ledge: {LEVELS[0]} down', (x1 - 0.5, 1, PIT_Z0 + 1.5), side='left'),
               L('Ladders down each step', (x1 - 0.5, 1, PIT_LADDER_Z + 0.5), side='left'),
               L(f'Ledge: {LEVELS[1]} down', (x1 - 2.5, 1, PIT_Z0 + 5.5), side='left'),
               L(f'Ledge: {LEVELS[2]} down', (x1 - 4.5, 1, PIT_Z0 + 3.5), side='left'),
           ])
    sz = TOWER_Z0 + TOWER_SIZE // 2
    render(w, ortho('front'), f'{OUT}/{NAME}_section.png', clip={'z': (sz, None)},
           title=f'Palespire mining quarry: section through the crane tower (z >= {sz})', note=note,
           scale=SCALE_ELEV, ruler=True, style=style, labels=[
               L('Quarry house beyond the cut', (HOUSE_WIDE / 2, 4.5, sz), side='right'),
               L(f'Platform: y {PLATFORM_Y}', (TOWER_X0 - 1, PLATFORM_Y + 0.5, sz), side='right'),
               L('Tower ladder: from the rim to the platform', (TOWER_X0 - 0.5, -3.5, sz), side='right'),
               L('Tower: 3 x 3 spruce, log rings every 4', (TOWER_X0 + 1.5, -6.5, sz), side='right'),
               L(f'Pit floor: {LEVELS[-1]} down (y {floor_y})', (PIT_X0 + 5.5, floor_y, sz), side='right'),
               L('Mast: spruce log', t['mast'], side='left'),
               L(f'Jib: on y {MAST_TOP}, braced off the mast', t['jib'], side='left'),
               L('Hoist chain', t['chain'], side='left'),
               L('Load: a block of stone', t['load'], side='left'),
               L('Shoring: walers along the sheer back wall', (PIT_X0 + 6.5, -5.5, sz), side='left'),
               L(f'Rim ledge: {LEVELS[0]} down', (x1 - 0.5, -LEVELS[0], sz), side='left'),
               L(f'Ledge: {LEVELS[1]} down', (x1 - 2.5, -LEVELS[1], sz), side='left'),
               L(f'Ledge: {LEVELS[2]} down', (x1 - 4.5, -LEVELS[2], sz), side='left'),
           ])
    render(w, cam(), f'{OUT}/{NAME}_cutaway.png', clip={'x': (-3, HOUSE_WIDE + 3), 'y': (-2, CUT_Y), 'z': (-3, HOUSE_DEEP + 2)},
           title=f'Palespire quarry house, cut away above y {CUT_Y}', scale=SCALE_CUT, style=style,
           note=f'A {HOUSE_WIDE} x {HOUSE_DEEP} stone hall, one storey (ceiling on row 5), spruce floor.',
           labels=[
               L('Stonecutter: the mason\'s job block', (2.5, 1.6, 4.5), side='right'),
               L('Grindstone', (1.5, 1.8, 2.5), side='right'),
               L('Barrels: stores', (1.5, 2, 5), side='right'),
               L('Floor: spruce', (4.5, 1, 4.5), side='right'),
               L('Front door', (3.5, 1.5, 0), side='right'),
               L('Dressed stone bricks waiting to go', (4.5, 2, 5.5), side='left'),
               L('Side door: to the pit', (HOUSE_WIDE - 0.5, 1.5, 3.5), side='left'),
               L('Stack of dressed stone outside', (8.5, 2, 5.5), side='left'),
           ])
    from blockrender.export import export, Placement
    export(w, f'{OUT}/{NAME}_3d/{NAME}', formats=('litematic', 'nbt', 'html'),
           placement=Placement(offset=EXPORT_OFFSET), name=NAME, title='Palespire mining quarry',
           note=('The Palespire mining quarry: a 15 x 13 stepped pit, 12 deep, a spruce crane tower on its floor on the house side '
                 'to a platform 6 above the grass and a jib at 10, and a 7 x 7 stone quarry house with a '
                 'stonecutter (mason). Sizes are proposals (ESTIMATE). No site is given yet: x and z are the '
                 'house\'s own frame (its front-left corner at X 0, Z 0) and the walking surface is at Y 64. '
                 'The front faces north.'))


if __name__ == '__main__':
    main()
