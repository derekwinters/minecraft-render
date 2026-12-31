"""Highneedle house: a tall, narrow two-storey house with its steep gable to
the street, a balcony over the door and a round corner turret with a flared
needle spire.

    python -m blockrender scenes/highneedle/house/house.py

Every number is a proposal for the style study (ESTIMATE): the user asked for
"renders of small buildings to get the design more fleshed out" and gave no
sizes. Materials are roles (../roles.py), in the style's Nightstone Moon
palette.

Writes out/highneedle_house_*.png and out/highneedle_house_3d/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import highneedle_kit as K                   # noqa: E402
import roles                                 # noqa: E402
from blockrender import World, L, iso, ortho  # noqa: E402

NAME = 'highneedle_house'
TITLE = 'Highneedle house'

# ------------------------------------------------------------------ dimensions (all ESTIMATE)
W = 7                 # front width, x 0..6: narrow, so the gable reads tall
D = 9                 # depth, z 0..8
FLOOR1_TOP = 1        # ground floor walking surface (floor blocks y 0, the plinth course)
STOREY = 5            # floor to floor: 4 rows of air and the floor above
FLOOR2_TOP = FLOOR1_TOP + STOREY          # 6: upper floor surface (blocks y 5, a quartz band outside)
WALL_TOP = 9          # last wall row; the eaves sit on y 10
ROOF_RISE = 2         # each roof course one in, two up: the steep Highneedle gable (ridge y 18)
ROOF_OVER = 1         # eave and verge overhang
BALCONY_DEPTH = 2     # balcony deck z -1..-2 over the door, x 1..5
TURRET_D = 5          # round corner turret, 5 across, on the back-left corner
TURRET_C = (0.5, 8.5)                     # its axis: on the corner block (0, 8)
TURRET_FROM = 5       # corbelled out from the upper floor (y 4 corbels, y 5 floor)
TURRET_TOP = 13       # last turret wall row, above the eaves
SPIRE_H = 12          # turret spire layers, from y 15 (the needle on y 29)
GABLE_WINDOW_Y = 12    # centre of the round window in each gable
SPIRE_POWER = 0.9     # curve of the spire's sides (<1 a full cone, >1 flared)


def build(P=None):
    P = P or roles.palette()
    w = World()
    x0, x1, z0, z1 = 0, W - 1, 0, D - 1
    front, back = K.Face('x', z0, '-z'), K.Face('x', z1, '+z')
    left, right = K.Face('z', x0, '-x'), K.Face('z', x1, '+x')

    # plinth course and floors
    w.hollow(x0, 0, z0, x1, 0, z1, P['base'])
    w.fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, P['wood'])
    # ground storey: 'wall'; a 'trim' band at the upper floor; upper storey: 'wall_smooth'
    w.hollow(x0, 1, z0, x1, FLOOR2_TOP - 2, z1, P['wall'])
    w.clear(x0 + 1, 1, z0 + 1, x1 - 1, FLOOR2_TOP - 2, z1 - 1)
    w.hollow(x0, FLOOR2_TOP - 1, z0, x1, FLOOR2_TOP - 1, z1, P['trim'])
    w.fill(x0 + 1, FLOOR2_TOP - 1, z0 + 1, x1 - 1, FLOOR2_TOP - 1, z1 - 1, P['wood'])
    w.hollow(x0, FLOOR2_TOP, z0, x1, WALL_TOP, z1, P['wall_smooth'])
    w.clear(x0 + 1, FLOOR2_TOP, z0 + 1, x1 - 1, WALL_TOP, z1 - 1)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        K.rib(w, P, x, z, 1, WALL_TOP)

    # roof: steep gable to the front and back
    roof = K.steep_roof(w, P, x0, x1, z0, z1, WALL_TOP + 1, ridge='z', rise=ROOF_RISE, over=ROOF_OVER,
                 gable_block='wall_smooth')
    for f in (front, back):
        K.round_window(w, P, f, 3, GABLE_WINDOW_Y, fill='glass', frame=False)

    # front: the arched door, the balcony and its French window
    K.arch(w, P, front, 3, 1, 1, 3, fill='glass', door='door', hinge='left')
    w.put(3, 0, -1, P['base_stairs'], facing='+z')
    yb = FLOOR2_TOP - 1
    w.fill(1, yb, -BALCONY_DEPTH, 5, yb, -1, P['wood_slab'], half='top')
    for x in range(1, 6):
        w.put(x, FLOOR2_TOP, -BALCONY_DEPTH, P['fence'])
    for z in range(-BALCONY_DEPTH + 1, 0):
        w.put(1, FLOOR2_TOP, z, P['fence'])
        w.put(5, FLOOR2_TOP, z, P['fence'])
    for x in (1, 5):
        for z in range(-BALCONY_DEPTH, 0):
            w.put(x, yb - 1, z, P['wood_stairs'], facing='+z', half='top')
    w.put(3, yb - 1, -1, P['light'], hanging=True)
    K.arch(w, P, front, 2, FLOOR2_TOP, 3, 3, fill='glass', door='door', middle='glass')
    # planters either side of the door, vines from the band
    K.planter(w, P, [(1, -1), (5, -1)], 0)
    w.put(1, 0, -1, P['moss'])
    K.vines(w, P, front, 0, yb - 1, 3)

    # sides: arched windows with sills and vines
    for z in (2, 5):
        K.arch(w, P, left, z, 2, 1, 2, fill='glass', sill=True, vine=True, seed=z)
    K.arch(w, P, left, 2, FLOOR2_TOP, 1, 3, fill='glass', sill=True)
    for z in (2, 5):
        K.arch(w, P, right, z, FLOOR2_TOP, 1, 3, fill='glass', sill=True, vine=z == 5, seed=1)
    K.arch(w, P, right, 6, 2, 1, 2, fill='glass', sill=True)
    # back: a kitchen window and an upper window
    K.arch(w, P, back, 3, 2, 1, 2, fill='glass', sill=True, vine=True)
    K.arch(w, P, back, 4, FLOOR2_TOP, 1, 3, fill='glass', sill=True)

    # the round corner turret, corbelled out at the upper floor
    tcx, tcz = TURRET_C
    tcells = K.disc(TURRET_D, tcx, tcz)
    tring = set(K.ring(tcells))
    tin = [c for c in tcells if c not in tring]
    for (x, z) in tcells:                   # two corbel steps under the overhang
        if x0 <= x <= x1 and z0 <= z <= z1:
            continue
        f = '+x' if x < x0 else '-z'
        w.put(x, TURRET_FROM - 1, z, P['trim_stairs'], half='top', facing=f)
        if x >= x0 - 1 and z <= z1 + 1:
            w.put(x, TURRET_FROM - 2, z, P['trim_stairs'], half='top', facing=f)
    for y in range(TURRET_FROM, TURRET_TOP + 1):
        for (x, z) in tcells:
            if (x, z) in tring:
                w.put(x, y, z, P['trim'] if y == TURRET_FROM else P['wall_smooth'])
            else:
                w.remove(x, y, z)
    for (x, z) in tin:
        w.put(x, TURRET_FROM, z, P['wood'])
    # where the turret's wall stands inside the bedroom, open it (a lintel row left on top)
    for (x, z) in tring:
        if x0 < x < x1 and z0 < z < z1:
            for y in range(FLOOR2_TOP, WALL_TOP):
                w.remove(x, y, z)
    for (x, z) in tin:
        w.put(x, FLOOR2_TOP - 1, z, P['wood'])
    # a quartz brick ring and a ceiling under the spire
    for (x, z) in tcells:
        w.put(x, TURRET_TOP + 1, z, P['trim'] if (x, z) in tring else P['wood'])
    K.spire(w, P, tcx, tcz, TURRET_TOP + 2, TURRET_D, SPIRE_H, power=SPIRE_POWER)
    # turret windows: slim lancets on its three outer faces
    tw = K.Face('z', -2, '-x')
    K.arch(w, P, tw, 8, FLOOR2_TOP, 1, 3, fill='glass', frame=False)
    tb = K.Face('x', 10, '+z')
    K.arch(w, P, tb, 0, FLOOR2_TOP, 1, 3, fill='glass', frame=False)
    K.arch(w, P, tw, 8, 10, 1, 2, fill='glass', frame=False)
    K.arch(w, P, tb, 0, 10, 1, 2, fill='glass', frame=False)

    # ---- interior: ground floor (kitchen and living room)
    f1 = FLOOR1_TOP
    for k in range(5):                      # stairs up along the right wall, front-ward
        w.put(5, f1 + k, 6 - k, P['wood_stairs'], facing='-z')
    for z in range(3, 7):
        w.remove(5, FLOOR2_TOP - 1, z)
        w.put(4, FLOOR2_TOP, z, P['fence'])
    w.fill(1, f1, 3, 3, f1, 5, P['carpet'])
    w.put(1, f1, 7, P['stove'], facing='-z')
    w.put(2, f1, 7, P['craft'])
    w.put(4, f1, 7, P['barrel'])
    w.put(1, f1, 6, P['barrel'])
    w.put(1, f1, 1, P['chest'], facing='+x')
    w.put(1, f1, 2, P['shelf'])
    K.table(w, P, 2, f1, 4)
    w.put(2, f1 + 1, 4, P['pot'], plant='red_tulip')
    w.put(2, f1, 3, P['wood_stairs'], facing='-z')
    w.put(2, f1, 5, P['wood_stairs'], facing='+z')
    w.put(3, f1, 4, P['wood_stairs'], facing='+x')
    w.put(3, FLOOR2_TOP - 2, 3, P['light'], hanging=True)

    # ---- interior: upper floor (bedroom and the turret nook)
    f2 = FLOOR2_TOP
    w.fill(1, f2, 2, 3, f2, 4, P['carpet_alt'])
    w.bed(3, f2, 6, P['bed'], facing='+z')
    w.bed(4, f2, 6, P['bed'], facing='+z')
    w.put(2, f2, 6, P['chest'], facing='-z')
    w.put(5, f2, 7, P['lectern'], facing='-z')
    w.put(1, f2, 1, P['shelf'])
    w.put(1, f2 + 1, 1, P['shelf'])
    w.put(2, f2, 1, P['pot'], plant='blue_orchid')
    w.put(-1, f2, 8, P['wood_stairs'], facing='-x')      # a seat in the turret nook
    w.put(0, f2, 9, P['pot'], plant='azure_bluet')
    w.put(3, WALL_TOP, 4, P['light'], hanging=True)
    # the gable loft keeps open over the bedroom (no ceiling): the roof is seen from inside

    K.ground(w, P, -4, W + 2, -4, D + 3)
    for z in range(-4, 0):
        w.put(3, -1, z, P['path'])
    return w


RIDGE_Y = WALL_TOP + 1 + ROOF_RISE * 3 + 1      # the crest slab over x 3 (the kicked roof: y 17)
NEEDLE_Y = TURRET_TOP + 2 + SPIRE_H + 2   # the end rod (gold collar and one roof block under it)


def labels_front(P=None):
    P = P or roles.palette()
    m = lambda r: K.mat(P, r)          # noqa: E731
    return [
        L(f'Needle: {m("finial")} on a {m("gold")} collar', (0.5, NEEDLE_Y - 1.5, 8.5), side='left'),
        L(f'Spire: {m("roof")}, a {m("eave_stairs")} flare at its foot', (0.5, 19.5, 7), side='left'),
        L('Round turret: corbelled out from the upper floor', (-1.5, 8.5, 7), side='left'),
        L('Steep gable: one in, two up per course', (1, 13.5, -1), side='left'),
        L(f'Upper storey: {m("wall_smooth")}', (0, 8, 3), side='left'),
        L(f'Band: {m("trim")} at the floor', (0, 5.5, 4), side='left'),
        L(f'Ground storey: {m("wall")}', (0, 3, 4), side='left'),
        L(f'Plinth: {m("base")}', (0, 0.5, 6), side='left'),
        L('Round gable window', (4.5, GABLE_WINDOW_Y + 0.5, 0), side='right'),
        L(f'Ribs: {m("rib")} corners', (7, 8, 0), side='right'),
        L(f'Balcony: {m("wood")}, on stair brackets', (5.5, 6.5, -2), side='right'),
        L(f'Pointed arch: {m("trim_stairs")}', (2, 8.5, 0), side='right'),
        L(f'Keystone: {m("keystone")}', (3.5, 4.5, 0), side='right'),
        L(f'Door: {m("door")} under a glass transom', (3.5, 1.5, 0), side='right'),
        L(f'Planter: {m("bush")} on {m("moss")}', (5.5, 1.5, -1), side='right'),
        L(f'Eaves: {m("eave_stairs")}', (7.5, 10.5, 3), side='right'),
    ]


def labels_back(P=None):
    P = P or roles.palette()
    m = lambda r: K.mat(P, r)          # noqa: E731
    return [
        L('Turret spire over the ridge', (0.5, 21, 9.5), side='left'),
        L('Turret lancets', (0.5, 7.5, 10.5), side='left'),
        L(f'Corbels: upside-down {m("trim_stairs")}', (2, 4.5, 10), side='left'),
        L('Upper back window', (4.5, 7.5, 9), side='right'),
        L('Kitchen window: sill and vines', (3.5, 2.5, 9), side='right'),
        L(f'Ridge crest: {m("roof_slab")}', (3.5, RIDGE_Y + 0.5, 3), side='right'),
    ]


def views(w, P=None):
    P = P or roles.palette()
    m = lambda r: K.mat(P, r)          # noqa: E731
    return [
        dict(view='iso', cam=iso('front-left'), title='from the front-left',
             labels=labels_front(P)),
        dict(view='iso_back', cam=iso('back-right'), title='from the back-right',
             labels=labels_back(P)),
        dict(view='front', cam=ortho('front'), title='front elevation', ruler=True),
        dict(view='plan', cam=ortho('top'), title='plan cut at y 2 (ground floor)',
             clip={'y': (None, 2)}, labels=[
                 L('Kitchen: smoker, crafting table, barrels', (1.5, 2, 7.5), side='left'),
                 L('Table and chairs on a green rug', (2.5, 2, 4.5), side='left'),
                 L('Chest and bookshelf', (1.5, 2, 1.5), side='left'),
                 L('Stairs up along the right wall', (5.5, 2, 5.5), side='right'),
                 L('Door', (3.5, 2, 0.5), side='right'),
                 L('Planters', (5.5, 2, -0.5), side='right'),
             ]),
        dict(view='plan_upper', cam=ortho('top'), title='plan cut at y 7 (upper floor)',
             clip={'y': (None, 7)}, labels=[
                 L('Bed (double): green', (4, 7, 7), side='left'),
                 L('Turret nook: a seat by the lancets', (-0.5, 7, 8.5), side='left'),
                 L('Bookshelves', (1.5, 7, 1.5), side='left'),
                 L('Lectern', (4.5, 7, 7.5), side='right'),
                 L(f'Stair well, {m("fence")} rail', (4.5, 7, 4.5), side='right'),
                 L('Balcony', (3.5, 7, -1.5), side='right'),
             ]),
        dict(view='cutaway', cam=iso('front-left'),
             title='cutaway of the ground floor: front and left walls removed, cut at y 4',
             clip={'x': (1, None), 'y': (None, 4), 'z': (1, None)}, labels=[
                 L('Chest and bookshelf', (1.5, 1.5, 1.5), side='left'),
                 L('Table and chairs on a green rug', (2.5, 1.5, 4.5), side='left'),
                 L('Kitchen: smoker, crafting table, barrels', (1.5, 1.5, 7.5), side='left'),
                 L('Stairs up along the right wall', (5.5, 2.5, 4.5), side='right'),
                 L('Lantern', (3.5, 3.5, 3.5), side='right'),
                 L('Back window', (3.5, 2.5, 8), side='right'),
             ]),
        dict(view='cutaway_upper', cam=iso('front-right'),
             title='cutaway of the upper floor: front and right walls and the roof removed (y <= 9)',
             clip={'x': (None, 5), 'y': (None, WALL_TOP), 'z': (1, None)}, labels=[
                 L('Turret nook: a seat by the lancets', (-0.5, 6.5, 8.5), side='left'),
                 L('Bookshelves', (1.5, 7.5, 1.5), side='left'),
                 L('White rug', (2, 6.1, 3), side='left'),
                 L('Bed (double): green', (4, 6.5, 7), side='right'),
                 L('Lectern', (5.5, 6.8, 7.5), side='right'),
                 L(f'Stair well with a {m("fence")} rail', (4.5, 6.5, 4.5), side='right'),
             ]),
        dict(view='section', cam=ortho('left'), title='section through the stairs (x >= 4), seen from the left',
             clip={'x': (4, None)}, ruler=True),
    ]


NOTE = """Highneedle house (style study, every size an ESTIMATE): a 7 x 9 two-storey house with
its steep gable to the street (ridge y 18), a balcony over the door and a round turret 5 across
corbelled out at the back-left corner, its spire needle at about y 26. Nightstone Moon palette:
blackstone and polished blackstone bricks below, smooth quartz, quartz bricks and pillars above,
warped stems, planks and stairs for the timber and roofs, cyan glass, a gold collar. The front faces north. Ground surface at Y 64."""

if __name__ == '__main__':
    world = build()
    K.render_views(world, NAME, TITLE, views(world))
    K.export_module(world, NAME, TITLE, NOTE)
