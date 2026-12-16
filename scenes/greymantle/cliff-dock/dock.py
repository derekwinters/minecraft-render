"""Cliffside dock and boathouse: the build itself (constants + build()).

A standalone build (NOT part of the castle ward). It stands on a small cliff
in front of the castle, a little away from it. Looking from the water at the
cliff face: x runs left -> right along the face, y is up, z runs INTO the
cliff (z = 0 is the cliff-face plane, negative z is the water side).

Materials come from the 'greymantle' ward style of the modular castle
(scenes/greymantle/styles/greymantle.json) through its Roles resolver and
the castlekit Canvas / parts. Build-specific roles (deck, piles, cliff rock,
...) are added as role overrides here; nothing in the castle folder changes.

Every number is a named constant. Source tags:
    USER      stated by the user
    COUNT     counted / derived from other constants
    ESTIMATE  a design guess (change freely; the build re-derives from it)
"""
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                        # noqa: E402
from castlekit import Style, Canvas, parts           # noqa: E402

# ---------------------------------------------------------------- the site
CLIFF_HEIGHT = 7        # USER: "7 blocks high off the water"
WATER_SURFACE = 63      # ESTIMATE: parameter. Water surface at y=63 (vanilla sea level):
                        # the top water blocks are at y = WATER_SURFACE - 1
TOP = WATER_SURFACE + CLIFF_HEIGHT   # COUNT: clifftop walking surface y (top grass blocks at TOP-1)
WATER_DEPTH = 3         # ESTIMATE: water blocks deep in front of the cliff
SEABED = WATER_SURFACE - WATER_DEPTH - 1   # COUNT: y of the gravel bed
CLIFF_X0, CLIFF_X1 = -6, 51   # ESTIMATE: cliff / water context, x range
CLIFF_DEPTH = 13        # ESTIMATE: cliff mass and clifftop land, z 0 .. CLIFF_DEPTH-1
WATER_REACH = 16        # ESTIMATE: water in front of the face, z -WATER_REACH .. -1
FACE_RECESS = 0.12      # ESTIMATE: share of the rock face cells recessed one block (texture)

# ---------------------------------------------------------------- stairway
STAIR_WIDTH = 2         # ESTIMATE: tread width (z 1..2), parapet wall on z 0
HEAD_X = 11             # ESTIMATE: x of the first (top) stair; the stair descends toward +x
RUN_STAIRS = 2          # ESTIMATE: stair blocks per run
RUNS = 3                # ESTIMATE: flights, with RUNS-1 landings between them
LANDING_LEN = 2         # ESTIMATE: landing length along x
RISE = CLIFF_HEIGHT - 1  # COUNT: top-to-deck drop = 6 = RUNS * RUN_STAIRS
FOOT_LEN = 2            # ESTIMATE: deck inside the foot tunnel at the bottom of the stair
FOOT_CLEAR = 3          # ESTIMATE: clear rows over the foot deck (rock roof above)
FOOT_X = HEAD_X + RUNS * RUN_STAIRS + (RUNS - 1) * LANDING_LEN   # COUNT: = 21

# ---------------------------------------------------------------- dock
DECK_TOP = WATER_SURFACE + 1       # COUNT: deck walking level (deck blocks at y = WATER_SURFACE)
WALK_X0 = 0             # ESTIMATE: main walkway starts under the hoist
WALK_W = 3              # ESTIMATE: main walkway width, z -WALK_W .. -1 along the cliff foot
SLIP_COUNT = 4          # ESTIMATE (proposal, the user left it open): boat slips
SLIP_WIDTH = 3          # ESTIMATE: water channel width between fingers
FINGER_WIDTH = 2        # ESTIMATE: finger pier width
SLIP_LENGTH = 9         # ESTIMATE: finger / slip length out from the walkway
SLIPS_X0 = FOOT_X + FOOT_LEN + 1   # COUNT: first finger x (one block clear of the foot) = 24
PITCH = FINGER_WIDTH + SLIP_WIDTH  # COUNT: x pitch of finger + slip
WALK_X1 = SLIPS_X0 + SLIP_COUNT * PITCH + FINGER_WIDTH - 1   # COUNT: walkway end = last finger
BOAT_SLIPS = (0, 2)     # ESTIMATE: which slips hold a boat (block hulls; the library has no boat entity)
BOAT_LEN = 5            # ESTIMATE: boat hull length along z
PILE_EVERY = 3          # ESTIMATE: spruce pile spacing under the decks
RAIL_X1 = FOOT_X + 1    # ESTIMATE: fence rail on the walkway's water edge, x 1 .. RAIL_X1
HOIST_BAY = (6, 8)      # ESTIMATE: gap in that rail under the hoist hook

# ---------------------------------------------------------------- boathouse (clifftop)
BH_X0, BH_X1 = 0, 8     # ESTIMATE: footprint x (9 wide)
BH_Z0, BH_Z1 = 2, 8     # ESTIMATE: footprint z (7 deep), front wall 2 back from the edge
STONE_ROWS = 3          # ESTIMATE: stone base rows (cobble course + 2 stone brick)
TIMBER_ROWS = 2         # ESTIMATE: timber-frame rows above the stone
DOOR_Z = 5              # ESTIMATE: door in the east gable wall (faces the stair head)
BAY_X = (3, 5)          # ESTIMATE: loading bay in the front wall (x range, 3 high)
HOIST_X = 7             # ESTIMATE: x of the hoist post / hook
JIB_OUT = 5             # ESTIMATE: arm length beyond the post, z 0 .. -JIB_OUT+1 (hook at z -3)
HOOK_Z = -3             # ESTIMATE: hook line z (over the walkway centre)
ROOF_OVERHANG = 1       # ESTIMATE
SEED = 7                # ESTIMATE: rock texture seed


def _hash(*a, salt=''):
    return (zlib.crc32(f'{a}{salt}{SEED}'.encode()) % 10000) / 10000.0


def layout():
    """Derived positions, for the labels and the README."""
    stairs, landings = [], []
    x, y = HEAD_X, TOP - 1
    for run in range(RUNS):
        for _ in range(RUN_STAIRS):
            stairs.append((x, y))
            x += 1
            y -= 1
        if run < RUNS - 1:
            for _ in range(LANDING_LEN):
                landings.append((x, y))
                x += 1
    assert x == FOOT_X and y == WATER_SURFACE, (x, y)
    slips = [(SLIPS_X0 + FINGER_WIDTH + i * PITCH, SLIPS_X0 + FINGER_WIDTH + i * PITCH + SLIP_WIDTH - 1)
             for i in range(SLIP_COUNT)]
    fingers = [(SLIPS_X0 + i * PITCH, SLIPS_X0 + i * PITCH + FINGER_WIDTH - 1) for i in range(SLIP_COUNT + 1)]
    return dict(stairs=stairs, landings=landings, slips=slips, fingers=fingers)


def build():
    """Returns (World, info). info: layout() plus counts."""
    st = Style('greymantle')
    R = st.roles('light', overrides={
        'deck': 'spruce_planks', 'pile': 'spruce_log', 'post': 'spruce_fence',
        'rock': 'stone', 'rock_b': 'andesite', 'rock_c': 'cobblestone',
        'soil': 'dirt', 'bed': 'gravel',
        'hull': 'oak_slab', 'hull_stairs': 'oak_stairs', 'mast': 'oak_fence',
        'chain': 'chain', 'crate': 'barrel', 'chest': 'chest',
        'beam': 'spruce_log', 'jib_brace': 'spruce_stairs', 'plank_stairs': 'spruce_stairs',
    })
    w = World()
    c = Canvas(w, roles=R)
    lay = layout()
    pl, pr = HEAD_X, FOOT_X + FOOT_LEN - 1   # notch x range (head .. foot deck)

    # ---- cliff mass, water, seabed -----------------------------------
    for x in range(CLIFF_X0, CLIFF_X1 + 1):
        for z in range(0, CLIFF_DEPTH):
            for y in range(SEABED, TOP):
                if y == TOP - 1:
                    c.put(x, y, z, 'pad')
                elif y >= TOP - 2:
                    c.put(x, y, z, 'soil')
                else:
                    r = _hash(x, y, z)
                    c.put(x, y, z, 'rock' if r < .66 else 'rock_b' if r < .86 else 'rock_c')
        for z in range(-WATER_REACH, 0):
            c.put(x, SEABED, z, 'bed')
            for y in range(SEABED + 1, WATER_SURFACE):
                c.put(x, y, z, 'water')
    # rock face texture: a few recessed cells (never in the notch or at the dock walkway)
    for x in range(CLIFF_X0, CLIFF_X1 + 1):
        if pl - 1 <= x <= pr + 1:
            continue
        for y in range(WATER_SURFACE + 1, TOP - 3):
            if _hash(x, y, 0, salt='face') < FACE_RECESS:
                c.remove(x, y, 0)
                c.put(x, y, 1, 'rock_b' if _hash(x, y, 1, salt='b') < .5 else 'rock_c')

    # ---- stairway notch cut into the face ---------------------------
    parapets = []
    for x, y in lay['stairs']:
        for z in range(1, 1 + STAIR_WIDTH):
            for yy in range(y, TOP):
                c.remove(x, yy, z)
            c.put(x, y, z, 'trim_stairs', facing='-x', half='bottom')
        for yy in range(y + 1, TOP):
            c.remove(x, yy, 0)
        parapets.append((x, y + 1))
    for x, y in lay['landings']:
        for z in range(1, 1 + STAIR_WIDTH):
            for yy in range(y, TOP):
                c.remove(x, yy, z)
            c.put(x, y, z, 'floor')
        for yy in range(y + 1, TOP):
            c.remove(x, yy, 0)
        parapets.append((x, y + 1))
    for x, y in parapets:
        c.put(x, y, 0, 'rail')
    # foot tunnel: deck inside the cliff, 3 clear rows, rock roof above
    for x in range(FOOT_X, FOOT_X + FOOT_LEN):
        for z in range(0, 1 + STAIR_WIDTH):
            c.remove(x, WATER_SURFACE, z)
            c.put(x, WATER_SURFACE, z, 'deck')
            for yy in range(WATER_SURFACE + 1, WATER_SURFACE + 1 + FOOT_CLEAR):
                c.remove(x, yy, z)
    for x in range(FOOT_X, FOOT_X + FOOT_LEN):
        c.put(x, WATER_SURFACE + FOOT_CLEAR, 1, 'lantern', hanging=True)
    # stair-head gateposts with lanterns
    for z in (0, 1 + STAIR_WIDTH):
        x = HEAD_X - 1
        c.put(x, TOP, z, 'base')
        c.put(x, TOP + 1, z, 'wall')
        c.put(x, TOP + 2, z, 'accent_a')
        c.put(x, TOP + 3, z, 'lantern')
    # lanterns on the landing parapets
    for x, y in lay['landings'][::LANDING_LEN]:
        c.put(x, y + 2, 0, 'lantern')

    # ---- dock ----------------------------------------------------------
    zs = range(-WALK_W, 0)
    for x in range(WALK_X0, WALK_X1 + 1):
        for z in zs:
            c.put(x, WATER_SURFACE, z, 'deck')
    for fx0, fx1 in lay['fingers']:
        for x in range(fx0, fx1 + 1):
            for z in range(-WALK_W - SLIP_LENGTH, -WALK_W):
                c.put(x, WATER_SURFACE, z, 'deck')
    # piles under the decks
    def pile(x, z):
        for y in range(SEABED + 1, WATER_SURFACE):
            c.put(x, y, z, 'pile')
    for x in range(WALK_X0, WALK_X1 + 1, PILE_EVERY):
        pile(x, -WALK_W)
    for fx0, fx1 in lay['fingers']:
        for z in range(-WALK_W - 1, -WALK_W - SLIP_LENGTH - 1, -PILE_EVERY):
            pile(fx0, z)
            pile(fx1, z)
        pile(fx0, -WALK_W - SLIP_LENGTH)
        pile(fx1, -WALK_W - SLIP_LENGTH)
    # fence rail along the water edge of the west walkway, gap under the hoist hook
    for x in range(1, RAIL_X1 + 1):
        if HOIST_BAY[0] <= x <= HOIST_BAY[1]:
            continue
        c.put(x, DECK_TOP, -WALK_W, 'post')
    for x in (WALK_X0, 12, RAIL_X1):          # lantern posts on the rail
        c.put(x, DECK_TOP, -WALK_W, 'post')
        c.put(x, DECK_TOP + 1, -WALK_W, 'post')
        c.put(x, DECK_TOP + 2, -WALK_W, 'lantern')
    # finger tips: mooring posts, a lantern on one post of each finger; cleats mid-finger
    tip = -WALK_W - SLIP_LENGTH
    mid = -WALK_W - SLIP_LENGTH // 2 - 1
    for i, (fx0, fx1) in enumerate(lay['fingers']):
        c.put(fx0, DECK_TOP, tip, 'post')
        c.put(fx1, DECK_TOP, tip, 'post')
        c.put(fx0, DECK_TOP + 1, tip, 'post')
        c.put(fx1, DECK_TOP + 1, tip, 'post')
        c.put(fx1 if i % 2 else fx0, DECK_TOP + 2, tip, 'lantern')
        c.put(fx0, DECK_TOP, mid, 'post')
        c.put(fx1, DECK_TOP, mid, 'post')
    # boats: block hulls in BOAT_SLIPS (1 wide, rising bow and stern, mast + lantern)
    for i in BOAT_SLIPS:
        sx0, sx1 = lay['slips'][i]
        bx = (sx0 + sx1) // 2
        z_stern = -WALK_W - 2
        z_bow = z_stern - BOAT_LEN + 1
        y = WATER_SURFACE
        for z in range(z_bow, z_stern + 1):
            if z == z_bow:
                c.put(bx, y, z, 'hull_stairs', facing='-z', half='bottom')
            elif z == z_stern:
                c.put(bx, y, z, 'hull_stairs', facing='+z', half='bottom')
            else:
                c.put(bx, y, z, 'hull', half='bottom')
        zm = (z_bow + z_stern) // 2
        c.put(bx, y + 1, zm, 'mast')
        c.put(bx, y + 2, zm, 'mast')
        c.put(bx, y + 3, zm, 'lantern')
    # cargo spot under the hook: crates on the deck
    c.put(HOIST_X, DECK_TOP, -WALK_W + 1, 'crate')
    c.put(HOIST_X - 1, DECK_TOP, -WALK_W + 1, 'crate')
    c.put(HOIST_X - 1, DECK_TOP + 1, -WALK_W + 1, 'crate')

    # ---- clifftop forecourt, path and trees ---------------------------
    for x in range(BH_X1 + 1, HEAD_X - 1):
        for z in range(1, BH_Z1):
            c.put(x, TOP - 1, z, 'paving')
    for z in range(1, 1 + STAIR_WIDTH + 1):
        c.put(HEAD_X - 1, TOP - 1, z, 'paving')
    for x, z, s in ((24, 8, 1), (30, 10, 2), (40, 7, 3), (46, 10, 4), (-4, 10, 5)):
        parts.tree(c, x, TOP, z, seed=s)

    boathouse(c)
    st.weather(w)
    info = dict(lay, parapets=parapets, count=len(w.blocks))
    return w, info


def boathouse(c):
    """Stone base, timber frame, pitched deepslate roof, hoist over the edge."""
    x0, x1, z0, z1 = BH_X0, BH_X1, BH_Z0, BH_Z1
    y0 = TOP                                     # first wall row (walking level)
    sr, tr = STONE_ROWS, TIMBER_ROWS
    zm = (z0 + z1) // 2
    # floor
    c.fill(x0, TOP - 1, z0, x1, TOP - 1, z1, 'timber_planks')
    # stone base
    for x, z in parts.perimeter(x0, x1, z0, z1):
        c.put(x, y0, z, 'base')
        for r in range(1, sr):
            c.put(x, y0 + r, z, 'wall')
    # timber frame rows: planks infill, logs at the posts, glass in the windows
    posts_x = (x0, (x0 + x1) // 2, x1)
    for x, z in parts.perimeter(x0, x1, z0, z1):
        for r in range(sr, sr + tr):
            on_x_wall = z in (z0, z1)
            if on_x_wall:
                is_post = x in posts_x
            else:
                is_post = z in (z0, z1)
            c.put(x, y0 + r, z, 'timber' if is_post else 'timber_planks')
    for x in (2, 6):                              # windows in the front and back timber row
        for z in (z0, z1):
            c.put(x, y0 + sr, z, 'glass')
    for z in (z0 + 2, z1 - 2):                    # gable-end windows
        c.put(x0, y0 + sr, z, 'glass')
    # timber corner posts run full height
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for r in range(sr):
            c.put(x, y0 + r, z, 'timber')
    # door in the east gable wall, facing the stair head
    c.clear(x1, y0, DOOR_Z, x1, y0 + 1, DOOR_Z)
    c.door(x1, y0, DOOR_Z, facing='+x', hinge='left')
    c.put(x1, y0 + 2, DOOR_Z, 'feature')
    # loading bay in the front wall: 3 wide, 3 high, timber jambs and lintel
    bx0, bx1 = BAY_X
    c.clear(bx0, y0, z0, bx1, y0 + 2, z0)
    for r in range(3):
        c.put(bx0 - 1, y0 + r, z0, 'timber')
        c.put(bx1 + 1, y0 + r, z0, 'timber')
    for x in range(bx0, bx1 + 1):
        c.put(x, y0 + sr, z0, 'timber')           # lintel beam = the first timber row
    c.fill(bx0, y0, z0 - 1, bx1, y0, z0 - 1, 'paving')
    # roof: gable along x, ridge over zm; stone-timber gable ends
    wall_top = y0 + sr + tr - 1
    ry = wall_top + 1
    rows = parts.gable_profile(c, x0 - ROOF_OVERHANG, x1 + ROOF_OVERHANG, z0 - 1, z1 + 1, zm,
                               ry + (z1 - z0) // 2 + 1)
    parts.gable_ends(c, (x0, x1), rows, z0, z1, ry, role='timber_planks')
    # beams, lantern, furnishing inside
    for z in range(z0 + 1, z1):
        c.put((x0 + x1) // 2, wall_top, z, 'beam', axis='z')
    c.put((x0 + x1) // 2, wall_top - 1, zm, 'lantern', hanging=True)
    c.put(x0 + 1, y0, z1 - 1, 'chest', facing='-z')
    c.put(x0 + 2, y0, z1 - 1, 'chest', facing='-z')
    for x in (x0 + 5, x0 + 6, x0 + 7):
        c.put(x, y0, z1 - 1, 'crate')
    c.put(x0 + 1, y0, zm, 'crate')
    c.put(x0 + 1, y0 + 1, zm, 'crate')
    # door lantern posts and stair-side lantern
    for z in (DOOR_Z - 2, DOOR_Z + 2):
        parts.lantern_post(c, x1 + 1, y0, z, h=2, post='post')
    # hoist: post in front of the wall, jib over the cliff edge, chain and hanging crate
    hx = HOIST_X
    c.fill(hx, y0, z0 - 1, hx, wall_top, z0 - 1, 'beam')           # post at z = z0 - 1
    for z in range(z0 - 1, HOOK_Z - 2, -1):
        c.put(hx, wall_top, z, 'beam', axis='z')
    c.put(hx, wall_top - 1, z0 - 2, 'jib_brace', facing='+z', half='top')
    for y in range(DECK_TOP + 3, wall_top):
        c.put(hx, y, HOOK_Z, 'chain')
    c.put(hx, DECK_TOP + 2, HOOK_Z, 'crate')
    # winch drum on the post
    c.put(hx - 1, wall_top - 1, z0 - 1, 'beam', axis='x')
    c.put(hx + 1, wall_top - 1, z0 - 1, 'beam', axis='x')


if __name__ == '__main__':
    w, info = build()
    print(len(w.blocks), 'blocks')
