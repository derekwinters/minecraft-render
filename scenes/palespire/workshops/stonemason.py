"""Palespire stonemason: the builder.

A low workshop with its eaves to the street and an open front: two pointed
arches on a middle pier open the work bay, with the stonecutters (the
villager job block) just inside. A half-pitch deepslate brick roof, the
lowest of the three. To its right a stone yard on gravel behind a low stone
brick wall: stacks of stone, stone bricks, cobblestone and cobbled
deepslate, partly cut blocks (slabs and stairs) and a spruce gantry crane
whose hoist chain holds a block of stone bricks over the yard.

    build_stonemason() -> (World, info)

A villager workplace (USER: "Maybe villagers"): each stonecutter is a
mason's job site, just inside an arch with free floor in front of it.
Otherwise the interior stays plain (a spruce floor and ceiling and a few
blocks being worked) and can change if the user picks their own crafting and
storage instead.

Sources: USER = stated by the user, ESTIMATE = proposed here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workshop_kit as K                               # noqa: E402
import roles                                           # noqa: E402
from blockrender import World                          # noqa: E402

# ------------------------------------------------------------------ the workshop
W = 11                  # ESTIMATE: front width (USER: compact halls, roughly 7 x 9 to 11 x 13)
D = 9                   # ESTIMATE: depth
ROOF_AXIS = 'x'         # ESTIMATE: ridge along the street, eaves over the open front
ROOF_RUN = 2            # ESTIMATE: a half pitch of slabs (ridge y 8.5), the lowest roof of the three
ARCH_U = ((2, 4), (6, 8))   # ESTIMATE: two pointed arches, 3 wide, on a middle pier (u 5), the open work bay
ARCH_SPRING = 3         # ESTIMATE: full width y 1-3, pointed head y 4
SIDE_SLIT_U = (2, 6)    # ESTIMATE: open slits in each gable wall (u from that wall's left, seen from outside)
SLIT_Y = (2, 4)         # ESTIMATE: 3 tall, open (no glass)
BACK_DOOR_U = 5         # ESTIMATE: a door in the middle of the back wall
BACK_SLIT_U = (2, 8)    # ESTIMATE: slits either side of it
CUTTERS = ((3, 2), (7, 2))  # ESTIMATE: two stonecutters just inside the arches (x, z)
WORK = (((4, 2), 'stock_slab', {'half': 'bottom'}), ((6, 2), 'stock_stairs', {'facing': '+z'}),
        ((1, 6), 'stock_bricks', {}), ((1, 7), 'stock_bricks', {}), ((2, 7), 'stock_stone', {}),
        ((9, 7), 'stock_deepslate', {}), ((9, 6), 'stock_smooth', {}))   # ESTIMATE: blocks being worked inside

# ------------------------------------------------------------------ the stone yard (right of the workshop)
YARD_X = (12, 20)       # ESTIMATE: 9 wide beside the workshop's right pilaster
YARD_Z = (-1, 8)        # ESTIMATE: from the workshop's front pilaster line to its back
YARD_WALL_H = 1         # ESTIMATE: a low stone brick wall on the yard's right and back, open to the street
CRANE_X = 16            # ESTIMATE: the gantry's two posts stand on the yard's middle line ...
CRANE_Z = (1, 7)        # ESTIMATE: ... at the front and back of the yard
CRANE_TOP = 7           # ESTIMATE: posts y 0-6, the beam (a spruce log along z) on y 7, over the workshop's eaves
HOIST_Z = 4             # ESTIMATE: the hoist hangs from the middle of the beam
HOIST_LOAD_Y = 2        # ESTIMATE: the block it holds, at y 2; the chain y 3-6
# stacks: (x0, x1, z0, z1, height, role) on the yard floor, from the yard's front-left
STACKS = (
    (12, 13, 0, 1, 2, 'stock_stone'),           # ESTIMATE: raw stone, 2 x 2 x 2
    (12, 13, 3, 5, 1, 'stock_bricks'),          # ESTIMATE: cut stone bricks, 2 x 3, one high ...
    (12, 13, 3, 4, 2, 'stock_bricks'),          # ... and a second course on part
    (18, 19, 0, 1, 1, 'stock_cobble'),          # ESTIMATE: cobblestone
    (19, 19, 0, 0, 2, 'stock_cobble'),
    (18, 19, 5, 7, 1, 'stock_deepslate'),       # ESTIMATE: cobbled deepslate, 2 x 3
    (19, 19, 6, 7, 2, 'stock_deepslate'),
    (12, 13, 7, 7, 1, 'stock_smooth'),          # ESTIMATE: smooth stone blanks
    (15, 15, -1, 0, 1, 'stock_stone'),          # ESTIMATE: blocks by the street, waiting for the hoist
    (17, 18, -1, -1, 1, 'stock_bricks'),
)
CUT = (((14, 0), 'stock_slab', {'half': 'bottom'}), ((14, 1), 'stock_slab', {'half': 'bottom'}),
       ((13, 6), 'stock_stairs', {'facing': '-x'}), ((18, 3), 'stock_deep_slab', {'half': 'bottom'}),
       ((12, 2), 'stock_stairs', {'facing': '+z'}), ((16, 4), 'stock_bricks', {}))   # ESTIMATE: partly cut blocks;
#                                                 the last is the block waiting under the hoist


def build_stonemason(palette_name=roles.DEFAULT):
    """The stonemason at the origin: workshop x 0..W-1, z 0..D-1, the yard to
    its right. Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    hall = K.Hall(0, 0, W, D)
    K.build_hall(w, P, hall, corbel_faces=('-z', '+z'))
    for u0, u1 in ARCH_U:
        K.opening(w, P, hall, '-z', u0, u1, K.FLOOR_Y + 1, ARCH_SPRING, frame='ring')
        K.step(w, P, hall, '-z', u0, u1)
    for face in ('-x', '+x'):
        for u in SIDE_SLIT_U:
            K.opening(w, P, hall, face, u, u, SLIT_Y[0], SLIT_Y[1])
    for u in BACK_SLIT_U:
        K.opening(w, P, hall, '+z', u, u, SLIT_Y[0], SLIT_Y[1])
    K.opening(w, P, hall, '+z', BACK_DOOR_U, BACK_DOOR_U, K.FLOOR_Y + 1, K.FLOOR_Y + 2)
    K.door(w, P, hall, '+z', BACK_DOOR_U)
    ridge_top = K.gable_roof(w, P, hall, ROOF_AXIS, run=ROOF_RUN)
    for x, z in CUTTERS:
        w.put(x, K.FLOOR_Y + 1, z, P['cutter'], axis='x')
    for (x, z), role, props in WORK:
        w.put(x, K.FLOOR_Y + 1, z, P[role], **props)
    K.weather_low(w)                       # before the yard: its stock stays clean

    # the stone yard
    x0, x1 = YARD_X
    z0, z1 = YARD_Z
    w.fill(x0, -1, z0, x1, -1, z1, P['yard'])
    for z in range(z0, z1 + 1):
        for y in range(YARD_WALL_H):
            w.put(x1, y, z, P['yard_wall'])
    for x in range(x0, x1):
        for y in range(YARD_WALL_H):
            w.put(x, y, z1, P['yard_wall'])
    for sx0, sx1, sz0, sz1, h, role in STACKS:
        w.fill(sx0, 0, sz0, sx1, h - 1, sz1, P[role])
    for (x, z), role, props in CUT:
        w.put(x, 0, z, P[role], **props)
    # the gantry crane: two posts, knee braces, the beam, the hoist chain and its load
    for z in CRANE_Z:
        for y in range(0, CRANE_TOP):
            w.put(CRANE_X, y, z, P['timber'])
    for z in range(CRANE_Z[0], CRANE_Z[1] + 1):
        w.put(CRANE_X, CRANE_TOP, z, P['timber'], axis='z')
    w.put(CRANE_X, CRANE_TOP - 1, CRANE_Z[0] + 1, P['timber_stairs'], facing='-z', half='top')
    w.put(CRANE_X, CRANE_TOP - 1, CRANE_Z[1] - 1, P['timber_stairs'], facing='+z', half='top')
    for y in range(HOIST_LOAD_Y + 1, CRANE_TOP):
        w.put(CRANE_X, y, HOIST_Z, P['hoist'])
    w.put(CRANE_X, HOIST_LOAD_Y, HOIST_Z, P['stock_bricks'])

    top = max(y for (_, y, _), b in w.items())
    info = {'hall': hall, 'ridge_top': ridge_top, 'yard': (YARD_X, YARD_Z), 'crane_x': CRANE_X,
            'crane_top': CRANE_TOP, 'top': top, 'palette': palette_name}
    return w, info
