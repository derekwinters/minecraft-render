"""Highneedle lookout turret: a slender round tower with a spiral stair round a
central quartz pillar, a corbelled lookout room with four open pointed arches
and a bell, under a tall flared warped needle spire.

    python -m blockrender scenes/highneedle/turret/turret.py

Every number is a proposal for the style study (ESTIMATE); materials are roles
(../roles.py), in the style's Nightstone Moon palette.

Writes out/highneedle_turret_*.png and out/highneedle_turret_3d/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import highneedle_kit as K                   # noqa: E402
import roles                                 # noqa: E402
from blockrender import World, L, iso, ortho  # noqa: E402

NAME = 'highneedle_turret'
TITLE = 'Highneedle lookout turret'

# ------------------------------------------------------------------ dimensions (all ESTIMATE)
SHAFT_D = 7           # round shaft, 7 across (x, z 0..6), rows 3-5-7-7-7-5-3
C = (3.5, 3.5)        # its axis, on the block (3, 3): the central pillar
BANDS = (5, 10)       # quartz brick bands round the shaft
CALCITE_TO = 4        # 'wall' below the first band (dark in Nightstone Moon), 'wall_smooth' above
LOOK_FLOOR = 16       # lookout floor blocks (walking surface y 17)
LOOK_D = 9            # the lookout room, corbelled out to 9 across
LOOK_TOP = 21         # last lookout wall row
ARCH = (18, 3)        # its four open arches: bottom row and height (y 18..20), 3 wide
SPIRE_H = 14          # spire layers from y 22 (needle on y 38)
SPIRE_POWER = 1.15    # a little concave
SLITS = [             # stair slits: (face axis, plane, out, u, bottom y), 2 tall, following the spiral
    ('z', 6, '+x', 3, 3), ('x', 6, '+z', 3, 7), ('z', 0, '-x', 3, 11), ('x', 0, '-z', 3, 8),
]
# the spiral: 8 cells round the pillar, one step up per cell (headroom 7)
SPIRAL = [(4, 2), (4, 3), (4, 4), (3, 4), (2, 4), (2, 3), (2, 2), (3, 2)]


def build(P=None):
    P = P or roles.palette()
    w = World()
    cx, cz = C
    shaft = K.disc(SHAFT_D, cx, cz)
    sring = set(K.ring(shaft))
    inner = [c for c in shaft if c not in sring]
    look = K.disc(LOOK_D, cx, cz)
    lring = set(K.ring(look))
    pc = (int(cx), int(cz))

    # shaft
    for (x, z) in shaft:
        w.put(x, 0, z, P['base'] if (x, z) in sring else P['trim'])
    for y in range(1, LOOK_FLOOR):
        blk = P['trim'] if y in BANDS else P['wall'] if y <= CALCITE_TO else P['wall_smooth']
        for (x, z) in sring:
            w.put(x, y, z, blk)
    # door with its step, slits up the stair
    front = K.Face('x', 0, '-z')
    K.arch(w, P, front, 3, 1, 1, 3, fill='glass', door='door')
    w.put(3, 0, -1, P['base_stairs'], facing='+z')
    for ax, plane, out, u, y0 in SLITS:
        K.arch(w, P, K.Face(ax, plane, out), u, y0, 1, 2, fill='glass', frame=False)

    # the central pillar and the spiral stair
    K.rib(w, P, pc[0], pc[1], 1, LOOK_FLOOR)
    steps = LOOK_FLOOR                       # steps y 1..16, the last one in the floor
    for k in range(steps):
        x, z = SPIRAL[k % 8]
        nx, nz = SPIRAL[(k + 1) % 8]
        f = ('+x' if nx > x else '-x') if nx != x else ('+z' if nz > z else '-z')
        w.put(x, 1 + k, z, P['wood_stairs'], facing=f)

    # corbels and the lookout floor
    K.corbel_ring(w, P, shaft, look, LOOK_FLOOR - 1)
    hole = {SPIRAL[k % 8] for k in range(steps - 5, steps - 1)}
    for (x, z) in look:
        if (x, z) in lring:
            w.put(x, LOOK_FLOOR, z, P['trim'])
        elif (x, z) not in hole and (x, z) != SPIRAL[(steps - 1) % 8] and (x, z) != pc:
            w.put(x, LOOK_FLOOR, z, P['wood'])
    # lookout walls and the four open arches
    for y in range(LOOK_FLOOR + 1, LOOK_TOP + 1):
        for (x, z) in lring:
            w.put(x, y, z, P['trim'] if y == LOOK_TOP else P['wall_smooth'])
    lo = min(x for x, _ in look)
    hi = max(x for x, _ in look)
    mid = pc[0]
    for f in (K.Face('x', lo, '-z'), K.Face('x', hi, '+z'),
              K.Face('z', lo, '-x'), K.Face('z', hi, '+x')):
        K.arch(w, P, f, mid - 1, ARCH[0], 3, ARCH[1], frame=False)
    # a rail round the stair hole, a lantern on the pillar, the bell, a map table and a chest
    for (x, z) in ((2, 1), (1, 2), (1, 3), (1, 4), (2, 5), (3, 5), (4, 5), (4, 4)):
        w.put(x, LOOK_FLOOR + 1, z, P['fence'])
    w.put(pc[0], LOOK_FLOOR, pc[1], P['rib'])
    w.put(pc[0], LOOK_FLOOR + 1, pc[1], P['light'])
    w.put(5, LOOK_FLOOR + 1, 2, P['map_table'])
    w.put(5, LOOK_FLOOR + 1, 4, P['chest'], facing='-x')
    # ceiling under the spire, the bell hung from it
    for (x, z) in look:
        if (x, z) not in lring:
            w.put(x, LOOK_TOP + 1, z, P['wood'])
    w.put(pc[0], LOOK_TOP, pc[1], P['chain'])
    w.put(pc[0], LOOK_TOP - 1, pc[1], P['bell'], axis='x')
    ytip = K.spire(w, P, cx, cz, LOOK_TOP + 1, LOOK_D, SPIRE_H, power=SPIRE_POWER)

    # ground floor: a barrel, a lantern, a chest by the door
    w.put(5, 1, 3, P['barrel'])
    w.put(1, 1, 3, P['light'])
    w.put(1, 1, 2, P['chest'], facing='+x')

    # greenery: planters round the foot, vines up the shaft
    K.planter(w, P, [(1, -1), (5, -1), (-1, 2), (7, 4), (2, 7), (5, 7)], 0)
    w.put(-1, 0, 4, P['bush_plain'])
    K.vines(w, P, K.Face('z', 0, '-x'), 2, 9, 5)
    K.vines(w, P, K.Face('x', 6, '+z'), 2, 12, 6)
    K.vines(w, P, K.Face('z', 6, '+x'), 4, 7, 4)

    K.ground(w, P, -3, 9, -5, 9)
    for z in range(-5, -1):
        w.put(3, -1, z, P['path'])
    w.put(3, -1, -1, P['path'])
    return w, ytip


def views(P=None):
    P = P or roles.palette()
    m = lambda r: K.mat(P, r)          # noqa: E731
    return [
        dict(view='iso', cam=iso('front-left'), title='from the front-left', labels=[
            L(f'Needle: {m("finial")} on a {m("gold")} collar', (3.5, 37.5, 3.5), side='right'),
            L(f'Spire: {m("roof")}, flared', (3.5, 29, 2), side='right'),
            L(f'Flare: {m("eave_stairs")}', (0, 22.5, 1), side='right'),
            L('Lookout: four open pointed arches', (-1, 19, 3.5), side='right'),
            L(f'Corbels: upside-down {m("trim_stairs")}', (2.5, 15.5, -1), side='right'),
            L('Vines', (-0.5, 7.5, 2.5), side='right'),
            L('Stair slits', (0, 11.5, 3.5), side='right'),
            L(f'Bands: {m("trim")}', (0.5, 5.5, 1.5), side='right'),
            L(f'Shaft: {m("wall_smooth")} over {m("wall")}', (4.5, 12.5, 0), side='left'),
            L(f'{m("wall").capitalize()} below the first band', (0, 2.5, 3.5), side='right'),
            L(f'Door: {m("door")}, pointed arch', (3.5, 2, 0), side='left'),
            L('Planters', (5.5, 1.5, -1), side='left'),
        ]),
        dict(view='iso_back', cam=iso('back-right'), title='from the back-right', labels=[
            L('Lookout arch to the back', (3.5, 19.5, 8), side='right'),
            L('Stair slit', (3.5, 8, 7), side='right'),
            L('Vines up the shaft', (3, 10, 7), side='left'),
            L('Planters round the foot', (7.5, 1.5, 4.5), side='left'),
        ]),
        dict(view='front', cam=ortho('front'), title='front elevation', ruler=True),
        dict(view='plan', cam=ortho('top'), title='plan cut at y 3: the spiral round the pillar',
             clip={'y': (None, 3)}, labels=[
                 L(f'Central pillar: {m("rib")}', (3.5, 3, 3.5), side='right'),
                 L('Chest', (1.5, 2, 2.5), side='right'),
                 L('Lantern', (1.5, 2, 3.5), side='right'),
                 L(f'Spiral stair: {m("wood_stairs")}, one up per cell', (4.5, 3, 2.5), side='left'),
                 L('Barrel', (5.5, 2, 3.5), side='left'),
                 L('Door', (3.5, 3, 0.5), side='left'),
             ]),
        dict(view='plan_lookout', cam=ortho('top'), title='plan cut at y 18: the lookout room',
             clip={'y': (None, 18)}, labels=[
                 L('Rail round the stair head', (1.5, 18, 3.5), side='right'),
                 L('Lantern on the pillar', (3.5, 18, 3.5), side='right'),
                 L('Stair arrives', (3.5, 17, 2.5), side='right'),
                 L('Map table', (5.5, 18, 2.5), side='left'),
                 L('Chest', (5.5, 18, 4.5), side='left'),
                 L('Arches: open', (7.5, 18, 3.5), side='left'),
             ]),
        dict(view='cutaway', cam=iso('front-left'), title='cutaway: the front half removed (z >= 3)',
             clip={'z': (3, None)}, labels=[
                 L('Bell under the spire', (3.5, 20.5, 3.5), side='right'),
                 L('Lookout floor', (1.5, 17, 4.5), side='right'),
                 L('Spiral stair round the pillar', (2.5, 7, 3.5), side='right'),
                 L('Central pillar', (3.5, 12, 3), side='left'),
                 L('Corbels', (7, 15.5, 3.5), side='left'),
                 L('Barrel', (5.5, 1.5, 3.5), side='left'),
             ]),
        dict(view='section', cam=ortho('front'), title='section on the axis (z >= 3), seen from the front',
             clip={'z': (3, None)}, ruler=True),
    ]


NOTE = """Highneedle lookout turret (style study, every size an ESTIMATE): a round shaft 7 across
with a warped spiral stair (one step per cell, 8 per turn) round a quartz pillar, a lookout room
corbelled out to 9 across (floor y 16, four open pointed arches, a bell, a map table) and a
flared warped spire with its needle on y 38. Nightstone Moon palette (blackstone, polished
blackstone bricks, smooth quartz, quartz bricks and pillar, warped planks and stairs, gold).
The door faces north. Ground surface at Y 64."""

if __name__ == '__main__':
    world, _ = build()
    K.render_views(world, NAME, TITLE, views())
    K.export_module(world, NAME, TITLE, NOTE)
