"""Highneedle chapel: a small, tall nave with a steep warped roof, buttressed
lancet bays, a rose window over a pointed double door, an open belfry with a
needle spire on the ridge and a round apse at the back holding the altar.

    python -m blockrender scenes/highneedle/chapel/chapel.py

Every number is a proposal for the style study (ESTIMATE); materials are roles
(../roles.py), in the style's Nightstone Moon palette.

Writes out/highneedle_chapel_*.png and out/highneedle_chapel_3d/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import highneedle_kit as K                   # noqa: E402
import roles                                 # noqa: E402
from blockrender import World, L, iso, ortho  # noqa: E402

NAME = 'highneedle_chapel'
TITLE = 'Highneedle chapel'

# ------------------------------------------------------------------ dimensions (all ESTIMATE)
W = 9                 # nave width, x 0..8
D = 15                # nave length, z 0..14 (the apse beyond)
FLOOR_TOP = 1         # floor blocks y 0
WALL_TOP = 8          # last wall row: 8 rows of air under the eaves, open to the roof inside
WALL_LOW_TO = 4       # the nave's lower wall ('wall', dark in Nightstone Moon) to y 4, 'wall_smooth' above
ROOF_RISE = 2         # one in, two up (crest slab on y 18)
BAYS = (2, 6, 10)     # lancet windows along each side (z)
BUTTRESSES = (4, 8, 12)   # buttresses between the bays (z), capped at y 7
LANCET = (2, 5)       # lancet bottom row and height (y 2..6)
DOOR_W, DOOR_H = 3, 4  # the pointed front doorway, x 3..5, y 1..4
ROSE_Y = 11           # centre of the rose window in the front gable
APSE_D = 9            # the round apse: a disc 9 across on the back wall's line
APSE_CONE_H = 7       # its half cone of 'roof', under the nave ridge
BELFRY_Z = (2, 4)     # the belfry on the ridge: x 3..5, z 2..4
BELFRY_POSTS = 4      # post height over the ridge (y 17..20)
FLECHE_H = 5          # its needle spire: 3 x 3, a plus, then the stem (needle on y 30)
PINNACLE = 4          # front corner ribs run 4 rows past the walls, then a keystone and a needle
PEW_ROWS = (3, 5, 7, 9)   # pews (z), x 1..3 and 5..7 either side of the aisle


def build(P=None):
    P = P or roles.palette()
    w = World()
    x0, x1, z0, z1 = 0, W - 1, 0, D - 1
    xc = (x0 + x1) // 2                                     # 4: the axis
    front, back = K.Face('x', z0, '-z'), K.Face('x', z1, '+z')
    left, right = K.Face('z', x0, '-x'), K.Face('z', x1, '+x')
    y_eave = WALL_TOP + 1

    # plinth, floor and walls
    w.hollow(x0, 0, z0, x1, 0, z1, P['base'])
    w.fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, P['trim'])
    w.hollow(x0, 1, z0, x1, WALL_LOW_TO, z1, P['wall'])
    w.hollow(x0, WALL_LOW_TO + 1, z0, x1, WALL_TOP, z1, P['wall_smooth'])
    w.clear(x0 + 1, 1, z0 + 1, x1 - 1, WALL_TOP, z1 - 1)
    w.hollow(x0, WALL_TOP, z0, x1, WALL_TOP, z1, P['trim'])     # a quartz brick eave course
    w.clear(x0 + 1, WALL_TOP, z0 + 1, x1 - 1, WALL_TOP, z1 - 1)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        K.rib(w, P, x, z, 1, WALL_TOP)

    # the apse first (the nave roof then closes over its inner half)
    acx, acz = xc + 0.5, z1 + 0.5
    apse = [c for c in K.disc(APSE_D, acx, acz) if c[1] > z1]
    aring = set(K.ring(K.disc(APSE_D, acx, acz)))
    for (x, z) in apse:
        w.put(x, 0, z, P['base'] if (x, z) in aring else P['trim'])
        for y in range(1, WALL_TOP + 1):
            if (x, z) in aring:
                w.put(x, y, z, P['trim'] if y == WALL_TOP else P['wall_smooth'])
    K.spire(w, P, acx, acz, y_eave, APSE_D, APSE_CONE_H, power=1.0, keep=lambda x, z: z > z1,
            needle=False)
    # apse lancets: glass columns in the curved wall
    for (x, z) in apse:
        row17 = [c[0] for c in aring if c[1] == z1 + 3]
        if (x, z) in aring and ((z == max(c[1] for c in apse) and x == xc) or
                                (z == z1 + 3 and x in (min(row17), max(row17)))):
            for y in range(LANCET[0], LANCET[0] + LANCET[1] - 1):
                w.put(x, y, z, P['glass_holy'])
            w.put(x, LANCET[0] + LANCET[1] - 1, z, P['glass_warm'])
    # the chancel arch: the back wall opens into the apse
    K.arch(w, P, back, xc - 1, 1, 3, 6, frame=True)
    for x in (xc - 2, xc + 2):
        for y in range(1, 6):
            w.remove(x, y, z1)
        w.put(x, 6, z1, P['trim_stairs'], facing='-x' if x < xc else '+x', half='top')

    # roof and the belfry
    roof = K.steep_roof(w, P, x0, x1, z0, z1, y_eave, ridge='z', rise=ROOF_RISE, over=1,
                        gable_block='wall_smooth', finials=False)
    # front corner pinnacles: the ribs run on through the eaves to a needle
    for x in (x0, x1):
        K.rib(w, P, x, z0, WALL_TOP + 1, WALL_TOP + PINNACLE)
        w.put(x, WALL_TOP + PINNACLE + 1, z0, P['keystone'])
        w.put(x, WALL_TOP + PINNACLE + 2, z0, P['finial'])
    crest = max(roof.values()) + 1
    bz0, bz1 = BELFRY_Z
    for x in (xc - 1, xc + 1):
        for z in (bz0, bz1):
            K.rib(w, P, x, z, roof[x] + 1, crest + BELFRY_POSTS - 1)
    for x in range(xc - 1, xc + 2):
        for z in range(bz0, bz1 + 1):
            if x == xc or z == (bz0 + bz1) // 2:     # the posts keep their corners
                w.put(x, crest, z, P['trim_slab'])
            w.put(x, crest + BELFRY_POSTS, z, P['trim'])
    w.put(xc, crest + BELFRY_POSTS - 2, (bz0 + bz1) // 2, P['bell'], axis='x')
    K.spire(w, P, xc + 0.5, (bz0 + bz1) / 2 + 0.5, crest + BELFRY_POSTS + 1, 3, FLECHE_H,
            power=1.5, flare=True)

    # front: rose window and the pointed double door
    K.round_window(w, P, front, xc, ROSE_Y, fill='glass_warm')
    K.arch(w, P, front, xc - 1, 1, DOOR_W, DOOR_H, fill='glass_warm', door='door')
    for x in range(xc - 1, xc + 2):
        w.put(x, 0, -1, P['base_stairs'], facing='+z')
    K.planter(w, P, [(1, -1), (2, -1), (6, -1), (7, -1)], 0)
    K.vines(w, P, front, 0, WALL_TOP - 1, 4)
    K.vines(w, P, front, 8, WALL_TOP - 2, 3)

    # sides: lancet bays between buttresses
    for f in (left, right):
        for z in BAYS:
            K.arch(w, P, f, z, LANCET[0], 1, LANCET[1], fill='glass_holy', sill=True)
            w.put(*f.at(z, LANCET[0] + LANCET[1] - 1), P['glass_warm'])
        for z in BUTTRESSES:
            K.buttress(w, P, f, z, 0, WALL_TOP - 2)
    K.vines(w, P, left, 4, WALL_TOP - 3, 3)
    w.put(-1, 0, 6, P['bush'])

    # ---- interior
    f = FLOOR_TOP
    for z in range(z0 + 1, z1 + 1):
        w.put(xc, f, z, P['carpet'])
    for z in PEW_ROWS:
        for x in list(range(1, xc)) + list(range(xc + 1, x1)):
            w.put(x, f, z, P['wood_stairs'], facing='-z')
    # the chancel: a step up into the apse, the altar and its candles
    for (x, z) in apse:
        if (x, z) not in aring:
            w.put(x, f, z, P['base'])
    for x in range(xc - 2, xc + 3):
        w.put(x, f, z1, P['base'])
    for x in range(xc - 1, xc + 2):
        w.put(x, f, z1 - 1, P['base_stairs'], facing='+z')
    az = z1 + 2
    w.put(xc - 1, f + 1, az, P['keystone'])
    w.put(xc, f + 1, az, P['gold'])
    w.put(xc + 1, f + 1, az, P['keystone'])
    for x in (xc - 1, xc + 1):
        w.put(x, f + 2, az, P['candle'], count=3, lit=True)
    w.put(xc - 2, f, z1 - 1, P['lectern'], facing='-z')
    for x in (xc - 2, xc + 2):
        w.put(x, f + 1, z1 + 2, P['pot'], plant='azure_bluet')
    w.put(1, f, z1 - 1, P['bush'])
    w.put(x1 - 1, f, z1 - 1, P['bush'])
    w.remove(xc, f, z1 - 1)
    # hanging lanterns down the nave
    for z in (4, 9):
        for y in range(y_eave + 1, y_eave + 5):
            w.put(xc, y, z, P['chain'])
        w.put(xc, y_eave, z, P['light'], hanging=True)

    K.ground(w, P, -3, W + 2, -5, z1 + 6)
    for z in range(-5, -1):
        for x in range(xc - 1, xc + 2):
            w.put(x, -1, z, P['path'])
    return w


CREST_Y = WALL_TOP + 1 + ROOF_RISE * 4 + 1   # 18: the ridge crest (kicked roof)
NEEDLE_Y = CREST_Y + BELFRY_POSTS + 1 + FLECHE_H + 2   # 30: the fleche needle


def views(w, P=None):
    P = P or roles.palette()
    m = lambda r: K.mat(P, r)          # noqa: E731
    return [
        dict(view='iso', cam=iso('front-left'), title='from the front-left', labels=[
            L(f'Needle: {m("finial")} on a {m("gold")} collar', (4.5, NEEDLE_Y - 1.5, 3.5), side='right'),
            L('Fleche: a slender needle spire', (4.5, NEEDLE_Y - 5, 3.5), side='right'),
            L(f'Belfry: {m("rib")} posts and a bell', (3.5, CREST_Y + 2, 2), side='right'),
            L('Front pinnacles: rib, keystone, needle', (0.5, WALL_TOP + PINNACLE + 1.5, 0), side='right'),
            L(f'Steep nave roof: {m("roof")}', (0, 12, 7), side='right'),
            L(f'Lancets: {m("glass_holy")}, {m("glass_warm")} heads', (-0.2, 4, 10.5), side='right'),
            L(f'Buttress: {m("rib")} on {m("base")}', (-1, 3, 8.5), side='right'),
            L(f'Plinth: {m("base")}', (0, 0.5, 13), side='right'),
            L(f'Rose window: {m("glass_warm")}', (5.5, 11.5, 0), side='left'),
            L(f'Eave course: {m("trim")}', (8.5, 8.5, 1), side='left'),
            L(f'Pointed doorway: a double {m("door")}', (5.5, 2.5, 0), side='left'),
            L('Planters', (7.5, 1.5, -1), side='left'),
        ]),
        dict(view='iso_back', cam=iso('back-right'), title='from the back-right', labels=[
            L('Fleche over the front of the ridge', (4.5, NEEDLE_Y - 5, 3.5), side='right'),
            L(f'Gable: {m("wall_smooth")}', (4.5, 12, 14), side='right'),
            L(f'Apse: a half cone of {m("roof")}', (4.5, 12, 17), side='left'),
            L('Apse lancets', (4.5, 4, 19), side='left'),
            L('Buttresses between the bays', (9, 4, 8.5), side='left'),
        ]),
        dict(view='front', cam=ortho('front'), title='front elevation', ruler=True),
        dict(view='plan', cam=ortho('top'), title='plan cut at y 3', clip={'y': (None, 3)},
             labels=[
                 L(f'Pews: {m("wood_stairs")}', (2, 3, 5.5), side='right'),
                 L(f'Aisle: {m("carpet")}', (4.5, 3, 7.5), side='right'),
                 L(f'Apse: altar of {m("keystone")} and {m("gold")}', (4.5, 3, 16.5), side='right'),
                 L('Lectern', (2.5, 3, 13.5), side='left'),
                 L('Buttresses', (9.5, 3, 8.5), side='left'),
                 L('Doorway', (5.5, 3, 0.5), side='left'),
             ]),
        dict(view='cutaway', cam=iso('front-left'),
             title='cutaway: the left wall removed (x >= 2), up to the eaves',
             clip={'x': (2, None), 'y': (None, 12)}, labels=[
                 L(f'Altar: candles on {m("keystone")} and {m("gold")}', (4.5, 2.5, 16.5), side='right'),
                 L('Chancel arch into the apse', (4.5, 6.5, 14), side='right'),
                 L('Pews either side of the aisle', (2.5, 1.5, 5.5), side='right'),
                 L('Lanterns on chains', (4.5, 9.5, 9.5), side='left'),
                 L('Lectern', (2.5, 1.8, 13.5), side='left'),
                 L('Double door', (4.5, 2, 0), side='left'),
             ]),
        dict(view='section', cam=ortho('left'),
             title='long section on the axis (x >= 4), seen from the left',
             clip={'x': (4, None)}, ruler=True),
    ]


NOTE = """Highneedle chapel (style study, every size an ESTIMATE): a 9 x 15 nave, walls to y 8,
a steep warped roof (crest y 18), three buttressed lancet bays a side, a rose window over a
3-wide pointed double door, an open belfry with a bell and a needle spire on the ridge
(needle y 30), and a round apse 9 across with a half warped cone holding the altar. Nightstone
Moon palette (blackstone plinth, polished blackstone bricks to y 4 and smooth quartz above,
quartz bricks and pillars, warped planks, stairs and stems, gold, blue and yellow glass). The front faces north.
Ground surface at Y 64."""

if __name__ == '__main__':
    world = build()
    K.render_views(world, NAME, TITLE, views(world))
    K.export_module(world, NAME, TITLE, NOTE)
