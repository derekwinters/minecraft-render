"""Highneedle shop: a two-storey shop with its eaves to the street, two arched
shop windows either side of a pointed door, a half-timbered upper storey in
warped stems and smooth quartz jettied out over the street, a steep cross gable in the middle and
goods set out on barrels under the jetty.

    python -m blockrender scenes/highneedle/shop/shop.py

Every number is a proposal for the style study (ESTIMATE); materials are roles
(../roles.py), in the style's Nightstone Moon palette. The shop is
laid out as a florist and herbalist (pots, azaleas, barrels); its counters and
shelves suit any trade.

Writes out/highneedle_shop_*.png and out/highneedle_shop_3d/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import highneedle_kit as K                   # noqa: E402
import roles                                 # noqa: E402
from blockrender import World, L, iso, ortho  # noqa: E402

NAME = 'highneedle_shop'
TITLE = 'Highneedle shop'

# ------------------------------------------------------------------ dimensions (all ESTIMATE)
W = 11                # front width, x 0..10
D = 9                 # ground floor depth, z 0..8
FLOOR2_TOP = 6        # upper floor surface (floor blocks y 5, a 'wood' beam outside)
WALL_TOP = 9          # last upper wall row; eaves on y 10
JETTY = 1             # the upper storey stands 1 out over the street (front wall at z -1)
POSTS = (0, 3, 7, 10)  # 'post' posts of the half-timbered front (x)
SHOP_WINDOWS = (1, 7)  # 3-wide arched shop windows (left x), y 1..3 with glass
DORMER = (2, 8)       # the cross gable over x 2..8, its gable flush with the jettied front
DORMER_BACK = 3        # it runs back until the main roof stands over its ridge
ROOF_RISE = 2         # one in, two up, as every Highneedle roof
LADDER_AT = (9, 7)    # ladder up in the back-right corner


def build(P=None):
    P = P or roles.palette()
    w = World()
    x0, x1, z0, z1 = 0, W - 1, 0, D - 1
    zf = z0 - JETTY                                   # the upper storey's front plane
    front = K.Face('x', z0, '-z')
    up_front = K.Face('x', zf, '-z')
    left, right = K.Face('z', x0, '-x'), K.Face('z', x1, '+x')
    back = K.Face('x', z1, '+z')

    # ground storey: 'base' plinth, 'wall' walls, rib corners
    w.hollow(x0, 0, z0, x1, 0, z1, P['base'])
    w.fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, P['wood'])
    w.hollow(x0, 1, z0, x1, FLOOR2_TOP - 2, z1, P['wall'])
    w.clear(x0 + 1, 1, z0 + 1, x1 - 1, FLOOR2_TOP - 2, z1 - 1)
    # shop windows and the door
    for u in SHOP_WINDOWS:
        K.arch(w, P, front, u, 1, 3, 3, fill='glass')
    K.arch(w, P, front, 5, 1, 1, 3, fill='glass', door='door')
    w.put(5, 0, -1, P['base_stairs'], facing='+z')
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        K.rib(w, P, x, z, 1, FLOOR2_TOP - 2)

    # upper storey: jettied out over the street, half-timbered (posts with 'wall_smooth' infill)
    y5 = FLOOR2_TOP - 1
    w.fill(x0, y5, zf, x1, y5, z1, P['wood'])             # floor, its edge the beam outside
    for y in range(FLOOR2_TOP, WALL_TOP + 1):
        for x in range(x0, x1 + 1):
            w.put(x, y, zf, P['wall_smooth'])
            w.put(x, y, z1, P['wall_smooth'])
        for z in range(zf, z1 + 1):
            w.put(x0, y, z, P['wall_smooth'])
            w.put(x1, y, z, P['wall_smooth'])
    for x in POSTS:                                      # posts on the front and back
        for zz in (zf, z1):
            w.fill(x, FLOOR2_TOP, zz, x, WALL_TOP, zz, P['post'])
    for z in (zf, z1):
        w.fill(x0, WALL_TOP, z, x1, WALL_TOP, z, P['post'], axis='x')   # the top plate
    for x in (x0, x1):
        w.fill(x, WALL_TOP, zf, x, WALL_TOP, z1, P['post'], axis='z')
        w.fill(x, FLOOR2_TOP, 3, x, WALL_TOP - 1, 3, P['post'])
    for x in POSTS:                                      # jetty brackets
        w.put(x, y5 - 1, zf, P['wood_stairs'], facing='+z', half='top')
    # upper windows: paired lancets either side, the cross gable's window in the middle
    for u in (1, 8):
        K.arch(w, P, up_front, u, FLOOR2_TOP, 2, 3, fill='glass', frame=False)
    K.arch(w, P, up_front, 5, FLOOR2_TOP, 1, 3, fill='glass', frame=False)
    for f in (left, right):
        K.arch(w, P, f, 1, FLOOR2_TOP, 1, 3, fill='glass', frame=False)
        K.arch(w, P, f, 6, FLOOR2_TOP, 1, 3, fill='glass', frame=False)
        K.arch(w, P, f, 5, 2, 1, 2, fill='glass', sill=True, vine=True)
    K.arch(w, P, K.Face('x', z1, '+z'), 3, FLOOR2_TOP, 1, 3, fill='glass', frame=False)
    K.arch(w, P, back, 7, 2, 1, 2, fill='glass', sill=True)

    # roof: eaves to the street, gables left and right; then the cross gable
    y_eave = WALL_TOP + 1
    roof = K.steep_roof(w, P, zf, z1, x0, x1, y_eave, ridge='x', rise=ROOF_RISE, over=1,
                        gable_block='wall_smooth')
    for f in (left, right):
        K.round_window(w, P, f, (zf + z1) // 2, y_eave + 3, fill='glass', frame=False)
    dx0, dx1 = DORMER
    dormer = K.steep_roof(w, P, dx0, dx1, zf, DORMER_BACK, y_eave, ridge='z', rise=ROOF_RISE,
                          over=1, gable_block='wall_smooth', ends=(zf,))
    for x in range(dx0 + 1, dx1):            # open the main roof under the cross gable
        for z in range(zf + 1, DORMER_BACK + 1):
            for y in range(y_eave, dormer[x]):
                w.remove(x, y, z)
    K.arch(w, P, up_front, 5, y_eave, 1, 4, fill='glass', frame=False)
    w.put(5, y_eave - 1, zf, P['keystone'])
    for x in (dx0, dx1):                     # quartz brick verges up the cross gable's edges
        for y in range(y_eave, dormer[x]):
            w.put(x, y, zf, P['trim'])

    # under the jetty: the sign and goods on barrels
    w.put(5, y5 - 1, zf, P['sign'], facing='-z')
    for x in (1, 3, 7, 9):
        w.put(x, 0, -1, P['barrel'])
        w.put(x, 1, -1, P['pot'], plant=('red_tulip', 'azure_bluet', 'blue_orchid', 'allium')[x % 4])
    w.put(2, 0, -1, P['bush'])
    w.put(8, 0, -1, P['bush_plain'])
    w.put(2, y5 - 1, zf, P['light'], hanging=True)
    w.put(8, y5 - 1, zf, P['light'], hanging=True)

    # ---- interior: the shop
    f1 = 1
    w.fill(4, f1, 1, 6, f1, 5, P['carpet'])
    for x in list(range(1, 4)) + list(range(7, 10)):          # counters behind the windows
        K.table(w, P, x, f1, 2)
    for x, plant in ((1, 'red_tulip'), (3, 'pink_tulip'), (7, 'blue_orchid'), (9, 'oxeye_daisy')):
        w.put(x, f1 + 1, 2, P['pot'], plant=plant)
    for x in (1, 2, 3, 4, 6, 7):                              # shelves and stock on the back wall
        w.put(x, f1, z1 - 1, P['barrel'] if x % 3 else P['chest'], facing='-z')
        w.put(x, f1 + 1, z1 - 1, P['shelf'] if x % 2 else P['barrel'])
    w.put(1, f1, 4, P['bush'])
    w.put(1, f1, 5, P['bush_plain'])
    w.put(9, f1, 4, P['craft'])
    w.put(9, f1, 5, P['lectern'], facing='-x')
    w.put(5, FLOOR2_TOP - 2, 4, P['light'], hanging=True)
    # ladder to the upper floor
    lx, lz = LADDER_AT
    for y in range(f1, FLOOR2_TOP + 1):
        w.put(lx, y, lz, P['ladder'], wall='+z')
    w.remove(lx, y5, lz)
    w.put(lx, y5, lz, P['ladder'], wall='+z')
    # ---- interior: the living room upstairs
    f2 = FLOOR2_TOP
    w.bed(1, f2, 6, P['bed'], facing='+z')
    w.put(2, f2, 7, P['chest'], facing='-z')
    w.put(1, f2, 1, P['shelf'])
    w.put(1, f2, 0, P['shelf'])
    w.fill(3, f2, 2, 7, f2, 4, P['carpet_alt'])
    K.table(w, P, 5, f2, 3)
    w.put(4, f2, 3, P['wood_stairs'], facing='-x')
    w.put(6, f2, 3, P['wood_stairs'], facing='+x')
    w.put(5, f2 + 1, 3, P['candle'], count=2, lit=True)
    w.put(9, f2, 1, P['pot'], plant='azure_bluet')
    w.put(8, f2, 7, P['barrel'])
    w.put(5, WALL_TOP + 1, 3, P['light'], hanging=True)
    for x in (8, 9):
        w.put(x, f2, 6, P['fence'])       # rail by the ladder head

    K.ground(w, P, -3, W + 2, -5, D + 2)
    for z in range(-5, -1):
        w.put(5, -1, z, P['path'])
    return w


def views(P=None):
    P = P or roles.palette()
    m = lambda r: K.mat(P, r)          # noqa: E731
    return [
        dict(view='iso', cam=iso('front-left'), title='from the front-left', labels=[
            L('Finial: a needle on each gable', (-1, 19.5, 3.5), side='right'),
            L('Steep roof: eaves to the street', (1, 15, 0), side='right'),
            L('Round gable window', (0, 13.5, 3.5), side='right'),
            L(f'Half-timbered upper storey: {m("post")} and {m("wall_smooth")}', (0, 8, -1), side='right'),
            L(f'Jetty: one out, on {m("wood_stairs")} brackets', (0, 4.5, -1), side='right'),
            L('Shop window: a 3-wide pointed arch', (1.5, 2, 0), side='right'),
            L('Goods on barrels', (1.5, 1.5, -1), side='right'),
            L('Cross gable with a needle', (5.5, 18, -2), side='left'),
            L('Lancet in the gable', (5.5, 12.5, -1), side='left'),
            L('Paired lancets', (9, 7.5, -1), side='left'),
            L('Hanging sign', (5.5, 4, -1), side='left'),
            L(f'Door: {m("door")}', (5.5, 1.5, 0), side='left'),
            L('Lanterns under the jetty', (8.5, 3.6, -1), side='left'),
        ]),
        dict(view='iso_back', cam=iso('back-right'), title='from the back-right', labels=[
            L(f'Ridge crest: {m("roof_slab")}', (5.5, 19.5, 3.5), side='right'),
            L('Back lancet', (3.5, 7.5, 9), side='right'),
            L('Right gable: round window', (11, 13.5, 3.5), side='left'),
            L('Window with sill and vines', (11, 3, 5.5), side='left'),
            L(f'Plinth: {m("base")}', (10, 0.5, 8), side='left'),
        ]),
        dict(view='front', cam=ortho('front'), title='front elevation', ruler=True),
        dict(view='plan', cam=ortho('top'), title='plan cut at y 2: the shop', clip={'y': (None, 2)},
             labels=[
                 L('Counters with potted flowers', (2, 2, 2.5), side='right'),
                 L('Azaleas for sale', (1.5, 2, 4.5), side='right'),
                 L('Barrels, chests and shelves', (2.5, 2, 7.5), side='right'),
                 L('Lectern and crafting table', (9.5, 2, 4.5), side='left'),
                 L('Ladder up', (9.5, 2, 7.5), side='left'),
                 L('Goods outside', (9.5, 2, -0.5), side='left'),
             ]),
        dict(view='plan_upper', cam=ortho('top'), title='plan cut at y 7: the living room',
             clip={'y': (None, 7)}, labels=[
                 L('Bed', (1.5, 7, 6.5), side='right'),
                 L('Bookshelves', (1.5, 7, 0.5), side='right'),
                 L('Table, chairs and candles', (5.5, 7, 3.5), side='right'),
                 L('Ladder head with a rail', (9.5, 7, 7), side='left'),
                 L('Jettied front wall', (8.5, 7, -0.5), side='left'),
             ]),
        dict(view='cutaway', cam=iso('front-left'),
             title='cutaway of the shop: front and left walls removed, cut at y 4',
             clip={'x': (1, None), 'y': (None, FLOOR2_TOP - 2), 'z': (1, None)}, labels=[
                 L('Counters with potted flowers', (2, 2.5, 2.5), side='right'),
                 L('Azaleas for sale', (1.5, 1.5, 4.5), side='right'),
                 L('Stock: barrels, chests, bookshelves', (3, 2.5, 7.5), side='right'),
                 L('Lantern', (5.5, 4.4, 4.5), side='left'),
                 L('Ladder up', (9.5, 3, 7.9), side='left'),
                 L('Lectern and crafting table', (9.5, 1.8, 5), side='left'),
             ]),
        dict(view='cutaway_upper', cam=iso('front-left'),
             title='cutaway of the living room: front and left walls and the roof removed (y <= 9)',
             clip={'x': (1, None), 'y': (None, WALL_TOP), 'z': (0, None)}, labels=[
                 L('Bed', (1.5, 6.5, 6.5), side='right'),
                 L('Bookshelves', (1.5, 6.5, 0.5), side='right'),
                 L('Table, chairs and candles on a white rug', (5.5, 7, 3.5), side='right'),
                 L('Ladder head with a rail', (9.5, 6.5, 7), side='left'),
                 L('Half-timbered back wall', (6, 8, 8), side='left'),
             ]),
        dict(view='section', cam=ortho('left'), title='section through the door and cross gable (x >= 5), seen from the left',
             clip={'x': (5, None)}, ruler=True),
    ]


NOTE = """Highneedle shop (style study, every size an ESTIMATE): an 11 x 9 shop with two 3-wide
arched shop windows and a pointed door, a half-timbered warped and quartz upper storey jettied 1
over the street, a steep roof with its eaves to the street (gables left and right) and a cross
gable over the middle; laid out as a florist and herbalist. Nightstone Moon palette
(blackstone, polished blackstone bricks, smooth quartz, quartz bricks and pillars, warped
stems, planks and stairs). The front faces north. Ground surface at Y 64."""

if __name__ == '__main__':
    world = build()
    K.render_views(world, NAME, TITLE, views())
    K.export_module(world, NAME, TITLE, NOTE)
