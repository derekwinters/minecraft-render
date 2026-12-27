"""Palespire glassmaker: the builder.

A stone hall with its gable to the street, the one Palespire building with
glass: a pointed portal with a stained glass tympanum and sidelights, twin
stained glass lancets either side, a stained glass quatrefoil in the gable
and lancets down the right side and at the back. Two stone brick kilns
stand against the left wall, each with a lit stoking mouth (a blast furnace),
a domed shoulder and a tall stack round an open flue, smoke rising from
the fire walled in under it. A
deepslate finial on each end of the ridge.

    build_glassmaker() -> (World, info)

A villager workplace (USER: "Maybe villagers"): a librarian's lectern (the
librarian sells glass) just inside from the front door. Otherwise the interior
stays plain (a spruce floor and ceiling and two furnaces by the kilns) and
can change if the user picks their own crafting and storage instead.

Sources: USER = stated by the user, ESTIMATE = proposed here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import workshop_kit as K                               # noqa: E402
import roles                                           # noqa: E402
from blockrender import World                          # noqa: E402

# ------------------------------------------------------------------ the hall
W = 11                  # ESTIMATE: front width (USER: compact halls, "smaller box"; roughly 7 x 9 to 11 x 13)
D = 9                   # ESTIMATE: depth, front to back
ROOF_AXIS = 'z'         # ESTIMATE: ridge front to back, the gable (and its quatrefoil) to the street
ROOF_RUN = 1            # ESTIMATE: a 45-degree roof, the tower hall's accepted pitch (USER: "more shallow" than steep)
FINIAL_H = 2            # ESTIMATE: a deepslate brick wall post and a chain on each end of the ridge

# front (u across the 11-wide face from the left)
PORTAL_U = (4, 6)       # ESTIMATE: the pointed portal, 3 wide, in the middle
PORTAL_SPRING = 3       # ESTIMATE: full width y 1-3, the pointed head at y 4 (4 tall, frame on row 5)
LANCET_U = (2, 8)       # ESTIMATE: a stained glass lancet either side of the portal
LANCET_Y = (1, 4)       # ESTIMATE: 4 tall, frame on row 5 under the eave
QUATREFOIL = ((5, 7), (4, 8), (5, 8), (6, 8), (5, 9))   # ESTIMATE: (u, y) cells of the gable's glass quatrefoil
# the glass colours (ESTIMATE: the user's choice; several colours to show off the work)
PORTAL_GLASS = {(4, 1): 'glass_blue', (6, 1): 'glass_blue', (4, 2): 'glass_light_blue', (6, 2): 'glass_light_blue',
                (4, 3): 'glass_red', (5, 3): 'glass_yellow', (6, 3): 'glass_red', (5, 4): 'glass_purple'}
LANCET_GLASS = ('glass_green', 'glass_yellow', 'glass_red', 'glass_blue')     # bottom up, y 1-4
SIDE_LANCET_GLASS = ('glass_orange', 'glass_magenta', 'glass_light_blue', 'glass_yellow')
QUATREFOIL_GLASS = {(5, 7): 'glass_orange', (4, 8): 'glass_blue', (5, 8): 'glass_yellow',
                    (6, 8): 'glass_blue', (5, 9): 'glass_red'}
SIDE_LANCET_U = (2, 4, 6)   # ESTIMATE: three lancets down the right side (u from the front)
BACK_LANCET_U = (2, 8)      # ESTIMATE: two at the back, either side of the back door
BACK_DOOR_U = 5             # ESTIMATE: back door in the middle (1 x 2)
LEFT_LANCET_U = (4,)        # ESTIMATE: one lancet on the left side, between the kilns (u from the back)

# ------------------------------------------------------------------ the kilns
KILN_Z = (2, 6)         # ESTIMATE: centres of the two kilns along the left wall (z), clear of the corner pilasters
KILN_W = 3              # ESTIMATE: 3 x 3 kiln bodies, standing out 3 from the left wall
KILN_BODY = (0, 2)      # ESTIMATE: body rows y 0-2, the domed shoulder of stairs on y 3
KILN_MOUTH_Y = 1        # ESTIMATE: the lit stoking mouth (blast furnace) in the middle of the outer face
STACK_TOP = 10          # ESTIMATE: stack y 4-10, past the eaves and under the ridge (y 11): four stone brick arms
#                         (a plus in plan) round an open 1 x 1 flue straight up from the fire, open at the top
FURNACE_Z = (2, 6)      # ESTIMATE: a working furnace inside, behind each kiln
LECTERN = (4, 5)        # ESTIMATE: the librarian's lectern (librarians sell glass: the villager job site), one left
#                         of the line from the front door (x 5), facing the front, a free block in front (x 4, z 4)
#                         to stand on; clear of the back door's line


def build_glassmaker(palette_name=roles.DEFAULT):
    """The glassmaker at the origin: hall x 0..W-1, z 0..D-1. Returns (World, info)."""
    P = roles.palette(palette_name)
    w = World()
    hall = K.Hall(0, 0, W, D)
    K.build_hall(w, P, hall, corbel_faces=('-x', '+x'))

    def glass(colours):
        return lambda u, y: P[colours[y - LANCET_Y[0]]]

    # front: the portal and the twin lancets
    K.opening(w, P, hall, '-z', PORTAL_U[0], PORTAL_U[1], K.FLOOR_Y + 1, PORTAL_SPRING,
              fill=lambda u, y: P[PORTAL_GLASS[(u, y)]] if (u, y) in PORTAL_GLASS else None, frame='ring')
    K.door(w, P, hall, '-z', (PORTAL_U[0] + PORTAL_U[1]) // 2)
    for u in LANCET_U:
        K.opening(w, P, hall, '-z', u, u, LANCET_Y[0], LANCET_Y[1], fill=glass(LANCET_GLASS))
    # the sides and the back
    for u in SIDE_LANCET_U:
        K.opening(w, P, hall, '+x', u, u, LANCET_Y[0], LANCET_Y[1], fill=glass(SIDE_LANCET_GLASS))
    for u in LEFT_LANCET_U:
        K.opening(w, P, hall, '-x', u, u, LANCET_Y[0], LANCET_Y[1], fill=glass(SIDE_LANCET_GLASS))
    for u in BACK_LANCET_U:
        K.opening(w, P, hall, '+z', u, u, LANCET_Y[0], LANCET_Y[1], fill=glass(LANCET_GLASS))
    K.opening(w, P, hall, '+z', BACK_DOOR_U, BACK_DOOR_U, K.FLOOR_Y + 1, K.FLOOR_Y + 2)
    K.door(w, P, hall, '+z', BACK_DOOR_U)

    ridge_top = K.gable_roof(w, P, hall, ROOF_AXIS, run=ROOF_RUN)
    ridge_y = int(ridge_top) - 1
    # the quatrefoil in the front gable
    for u, y in QUATREFOIL:
        w.put(*hall.at('-z', u, y), P[QUATREFOIL_GLASS[(u, y)]])
    # finials on both ends of the ridge
    mx = hall.x0 + hall.mid('-z')
    for z in (hall.z0 - K.EAVE_OUT, hall.z1 + K.EAVE_OUT):
        w.put(mx, ridge_y + 1, z, P['roof_wall'])
        for k in range(1, FINIAL_H):
            w.put(mx, ridge_y + 1 + k, z, P['finial'])
    finial_top = ridge_y + FINIAL_H

    # the kilns against the left wall
    kilns = []
    for kz in KILN_Z:
        kx = hall.x0 - 1 - KILN_W // 2                  # body x -3..-1
        h = KILN_W // 2
        w.fill(kx - h, KILN_BODY[0], kz - h, kx + h, KILN_BODY[1], kz + h, P['kiln'])
        y = KILN_BODY[1] + 1
        for dx, dz, kind, props in K.disc_row(1.5):
            if kind == 'stairs':
                w.put(kx + dx, y, kz + dz, P['kiln_stairs'], half='bottom', **props)
            else:
                w.put(kx + dx, y, kz + dz, P['kiln'])
        # the stack: four stone brick arms round an open 1 x 1 flue that runs straight up from the
        # fire (closed in the kiln body, out of reach) to the open top, so the smoke rises in game
        for yy in range(y + 1, STACK_TOP + 1):
            for sx, sz in K.STEP.values():
                w.put(kx + sx, yy, kz + sz, P['kiln'])
        for yy in range(KILN_MOUTH_Y + 1, STACK_TOP + 1):
            w.remove(kx, yy, kz)
        w.put(kx - h, KILN_MOUTH_Y, kz, P['kiln_fire'], facing='-x', lit=True)
        K.smoke(w, P, kx, KILN_MOUTH_Y, kz, STACK_TOP)
        kilns.append((kx, kz))
    for fz in FURNACE_Z:
        w.put(hall.x0 + 1, K.FLOOR_Y + 1, fz, P['furnace'], facing='+x', lit=True)
    w.put(LECTERN[0], K.FLOOR_Y + 1, LECTERN[1], P['lectern'], facing='-z')

    K.weather_low(w)
    top = max(y for (_, y, _), b in w.items())
    info = {'hall': hall, 'ridge_y': ridge_y, 'finial_top': finial_top, 'kilns': kilns,
            'stack_top': STACK_TOP, 'top': top, 'palette': palette_name}
    return w, info

