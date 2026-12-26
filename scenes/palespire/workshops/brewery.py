"""Palespire brewery: the builder.

A small brewhouse hall with its eaves to the street and a short round
tower on its front-left corner. The tower is two storeys of stone with
slit windows, a stepped corbel ring under its eave and a round deepslate
brick cone spire that ends in a stone brick flue: a campfire walled in at the
spire's top sends its smoke up the flue's open shaft (the smoking spire). A pointed open
doorway in the middle of the hall front; casks and a cauldron outside, the
brewing stand and two cauldrons in view through the doorway.

    build_brewery() -> (World, info)

A villager workplace (USER: "Maybe villagers"): the brewing stand is a
cleric's job site, reached on foot through the doorway with free floor in
front of it. Otherwise the interior stays plain (a spruce floor and ceiling,
the tower's upper floor, the cauldrons and casks; no stairs or ladders yet)
and can change if the user picks their own crafting and storage instead.

Sources: USER = stated by the user, ESTIMATE = proposed here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workshop_kit as K                               # noqa: E402
import roles                                           # noqa: E402
from blockrender import World, disc as fdisc, ring as fring   # noqa: E402

# ------------------------------------------------------------------ the brewhouse hall
W = 11                  # ESTIMATE: front width (USER: compact halls, roughly 7 x 9 to 11 x 13)
D = 9                   # ESTIMATE: depth
ROOF_AXIS = 'x'         # ESTIMATE: ridge along the street, the eaves to the front (the tower stands at the gable end)
ROOF_RUN = 1            # ESTIMATE: 45 degrees, the tower hall's accepted pitch; ridge y 10
DOOR_U = (6, 8)         # ESTIMATE: the pointed doorway, 3 wide, open (USER: interiors and their use still open), in
#                         the middle of the front the tower leaves (x 4-10); the tower's slits light the front
DOOR_SPRING = 3         # ESTIMATE: full width y 1-3, pointed head y 4
SLIT_Y = (2, 4)         # ESTIMATE: 3 tall, open holes (no glass: only the glassmaker has glass)
SIDE_SLIT_U = (2, 6)    # ESTIMATE: two slits in the right gable wall (u from the front)
BACK_SLIT_U = (2, 5, 8) # ESTIMATE: three at the back (u from the back's left, seen from behind)
BACK_DOOR_U = 3         # ESTIMATE: a goods door at the back, toward the right end (seen from the front)

# ------------------------------------------------------------------ the round tower
TOWER_D = 7             # ESTIMATE: 7 across (rows 3-5-7-7-7-5-3), centred on the hall's front-left corner block
TOWER_C = (0, 0)        # ESTIMATE: the axis block, the hall's corner, so the tower stands 3 out of the front and side
TOWER_TOP = 11          # ESTIMATE: walls y 0-11, two storeys (USER: "Try 2 storey tower not 3"), one row over the ridge
TOWER_FLOOR2 = 5        # ESTIMATE: the upper floor blocks at y 5 (walking surface y 6), level with the hall's ceiling,
#                         the loft floor: 5 rows of air on the upper storey (y 6-10)
TOWER_DOOR_XZ = (2, 2)  # ESTIMATE: the tower's way into the hall, its wall block on the diagonal into the hall
TOWER_DOOR_H = (3, 2)   # ESTIMATE: 3 tall on the ground floor, 2 into the loft (the roof slope above)
CORBEL_Y = TOWER_TOP    # ESTIMATE: a ring of upside-down stone brick stairs one out, on the top wall row
SPIRE = (4.5, 3.8, 3.2, 2.6, 2.0, 1.5, 1.0)   # ESTIMATE: row radii of the round cone (the castle's spire rule:
#                                              radii only shrink, edge cells stairs), y 12-18: overhangs the walls by 1
FLUE_H = 2              # ESTIMATE: stone brick flue on the cone's top row, y 19-20: four arms (a plus in plan) round an
#                         open 1 x 1 flue straight over the fire, open at the top, so the smoke rises in game
TOWER_SLITS = (('-z', (2, 4)), ('-x', (2, 4)), ('-z', (8, 10)), ('-x', (8, 10)))   # ESTIMATE: an open slit on each
#                                              storey toward the street and the side: (face, rows)

# ------------------------------------------------------------------ the trade, in view
CASKS = ((9, -1), (10, -2), (9, -2))        # ESTIMATE: barrels outside the front, right of the doorway (x, z)
CASK_TOP = ((9, -2),)                       # ESTIMATE: one more barrel on top of the stack
OUT_CAULDRON = (5, -1)                      # ESTIMATE: a water cauldron outside, left of the doorway
BREWING_STAND = (7, 3)                      # ESTIMATE: the job block, inside, in line with the doorway
IN_CAULDRONS = ((6, 4), (8, 4))             # ESTIMATE: cauldrons either side of it
BACK_CASKS = ((2, 7), (3, 7), (8, 7), (9, 7))   # ESTIMATE: casks along the back wall inside (lying, along x)


def build_brewery(palette_name=roles.DEFAULT):
    """The brewery at the origin: hall x 0..W-1, z 0..D-1, the tower round
    (0, 0). Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    hall = K.Hall(0, 0, W, D)
    cx, cz = TOWER_C
    tower = set(fdisc(TOWER_D, cx + 0.5, cz + 0.5))
    wall = set(fring(list(tower)))
    inside = tower - wall

    def in_tower(x, z):
        return (x, z) in tower

    K.build_hall(w, P, hall, pilasters=('fr', 'bl', 'br'), corbel_faces=('-z', '+z'), skip=in_tower)
    K.opening(w, P, hall, '-z', DOOR_U[0], DOOR_U[1], K.FLOOR_Y + 1, DOOR_SPRING, frame='ring')
    K.step(w, P, hall, '-z', DOOR_U[0], DOOR_U[1])
    for u in SIDE_SLIT_U:
        K.opening(w, P, hall, '+x', u, u, SLIT_Y[0], SLIT_Y[1])
    for u in BACK_SLIT_U:
        K.opening(w, P, hall, '+z', u, u, SLIT_Y[0], SLIT_Y[1])
    back_u = W - 1 - BACK_DOOR_U
    K.opening(w, P, hall, '+z', back_u, back_u, K.FLOOR_Y + 1, K.FLOOR_Y + 2)
    K.door(w, P, hall, '+z', back_u)
    ridge_top = K.gable_roof(w, P, hall, ROOF_AXIS, run=ROOF_RUN)

    # the round tower: clear its column (the hall's corner and roof inside it), then its walls and floors
    for x, z in tower:
        for y in range(K.FLOOR_Y, TOWER_TOP + 1):
            w.remove(x, y, z)
    for x, z in wall:
        for y in range(K.FLOOR_Y, TOWER_TOP + 1):
            w.put(x, y, z, P['base'] if y < K.FLOOR_Y + K.FOOT_ROWS else P['wall'])
    for x, z in inside:
        w.put(x, K.FLOOR_Y, z, P['floor'])
        w.put(x, TOWER_FLOOR2, z, P['floor'])
    # the tower opens into the hall through its wall block on the diagonal, on both storeys
    for y in list(range(K.FLOOR_Y + 1, K.FLOOR_Y + 1 + TOWER_DOOR_H[0])) + \
            list(range(TOWER_FLOOR2 + 1, TOWER_FLOOR2 + 1 + TOWER_DOOR_H[1])):
        w.remove(*TOWER_DOOR_XZ[:1], y, TOWER_DOOR_XZ[1])
    # slit windows: the wall cell on the tower's axis line toward the face
    r = TOWER_D // 2
    for face, (ya, yb) in TOWER_SLITS:
        sx, sz = {'-z': (cx, cz - r), '-x': (cx - r, cz)}[face]
        for y in range(ya, yb + 1):
            w.remove(sx, y, sz)
        w.put(sx, yb + 1, sz, P['frame'])
    # the stepped corbel ring and the spire
    ring_out = set(K.disc(SPIRE[0])) - {(x - cx, z - cz) for x, z in tower}
    for dx, dz in sorted(ring_out):
        facing = (('+x' if dx < 0 else '-x') if abs(dx) >= abs(dz) else ('+z' if dz < 0 else '-z'))
        w.put(cx + dx, CORBEL_Y, cz + dz, P['corbel'], facing=facing, half='top')
    for x, z in tower:
        w.put(x, TOWER_TOP, z, P['wall'])
    tip = K.spire(w, cx, cz, TOWER_TOP + 1, SPIRE, P)
    # the fire in the middle of the cone's top row (closed in on four sides by its stairs and below by the
    # cone: out of reach), and the flue over it: four stone brick arms round an open 1 x 1 shaft
    fire_y = tip
    for k in range(1, FLUE_H + 1):
        for sx, sz in K.STEP.values():
            w.put(cx + sx, tip + k, cz + sz, P['frame'])
    flue_top = tip + FLUE_H
    K.smoke(w, P, cx, fire_y, cz, flue_top)

    # the trade in view
    for x, z in CASKS:
        w.put(x, K.FLOOR_Y, z, P['barrel'], axis='z')
    for x, z in CASK_TOP:
        w.put(x, K.FLOOR_Y + 1, z, P['barrel'])
    w.put(OUT_CAULDRON[0], K.FLOOR_Y, OUT_CAULDRON[1], P['cauldron'])
    w.put(BREWING_STAND[0], K.FLOOR_Y + 1, BREWING_STAND[1], P['brewing'])
    for x, z in IN_CAULDRONS:
        w.put(x, K.FLOOR_Y + 1, z, P['cauldron'])
    for x, z in BACK_CASKS:
        w.put(x, K.FLOOR_Y + 1, z, P['barrel'], axis='x')

    K.weather_low(w)
    top = max(y for (_, y, _), b in w.items())
    info = {'hall': hall, 'ridge_y': int(ridge_top) - 1, 'tower_c': TOWER_C, 'tower_top': TOWER_TOP,
            'spire_tip': tip, 'flue_top': flue_top, 'fire_y': fire_y, 'top': top, 'palette': palette_name}
    return w, info
