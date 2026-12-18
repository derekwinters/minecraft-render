"""Windmill checks: everything inside the one plot and everything at grade on
the usable 12 x 12, the lane clear to head height; a player walks from the
lane through the front door round the grain store (every chest, the hay),
out of the farm door, up ladder A to the milling floor (both millstones,
both meal barrels, the grindstone) and up ladder B to the sack floor (both
grain bins), no jumping; each ladder runs unbroken through its slab; the
tower tapers (each storey narrower than the one below) and the cap rides
the curb; the four sails clear the ground and the tower, stand in front of
the cap and form a pinwheel; each millstone is fed by an unbroken hopper
chute from a grain bin; the hoist chain hangs unbroken from the cap roof to
the ground floor; the windshaft runs from the hub to the back wall of the
cap over the upright shaft; the glow stays subtle; every block exports to a
vanilla block.

    python -m unittest scenes/greymantle/windmill/test_windmill.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import windmill_common as B                          # noqa: E402
import windmill_kit as K                             # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

W, INFO = K.build()
ROUTES = ('grain store', 'farm door', *(f'chest {k + 1}' for k in range(len(K.CHESTS))), 'hay', 'ladder A',
          'milling floor', 'millstone 1', 'millstone 2', 'meal 1', 'meal 2', 'grindstone', 'ladder B',
          'sack floor', 'grain bin 1', 'grain bin 2')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


def width(y):
    xs = [x for x, yy, z in W.blocks if yy == y and z > K.CLOTH_Z]   # the tower, not the sails
    return max(xs) - min(xs) + 1


class TestWindmill(unittest.TestCase):
    def test_one_whole_plot(self):
        self.assertEqual((K.SITE_X, K.SITE_Z), (16, 16))
        self.assertEqual((K.USABLE_X, K.USABLE_Z), ((2, 13), (2, 13)))

    def test_inside_the_plot_and_lane_clear(self):
        for x, y, z in W.blocks:
            self.assertTrue(K.in_plot(x, z), (x, y, z))
            if not K.in_usable(x, z):
                if y == B.GROUND - 1:
                    self.assertEqual(W.get(x, y, z).name, 'gravel', (x, z))
                else:
                    self.assertGreaterEqual(y, B.GROUND + B.LANE_CLEAR, (x, y, z, W.get(x, y, z).name))

    def test_everything_below_the_sails_in_the_usable_area(self):
        for x, y, z in W.blocks:
            if B.GROUND <= y < K.HUB_Y - K.ARM:
                self.assertTrue(K.in_usable(x, z), (x, y, z))

    def test_routes(self):
        routes = INFO['walk']
        for name in ROUTES:
            self.assertIn(name, routes)
        for route in routes.values():
            self.assertEqual(route[0], K.START)
            for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
                step = abs(x1 - x0) + abs(z1 - z0)
                self.assertLessEqual(step, 1)
                self.assertLessEqual(abs(l1 - l0), 1)
                if step == 0:                             # straight up or down: only in a ladder column
                    self.assertTrue(B.is_ladder(W, x0, min(l0, l1), z0), (x0, l0, z0))
                elif l1 > l0:                             # up only onto a stair or off a ladder
                    self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs') or B.is_ladder(W, x0, l0, z0),
                                    (x1, l0, z1))
        self.assertEqual(routes['milling floor'][-1][1], K.F1)
        self.assertEqual(routes['sack floor'][-1][1], K.F2)
        self.assertEqual(routes['farm door'][-1], (K.FARM_DOOR[0] + 1, K.F0, K.FARM_DOOR[1]))   # on the step outside

    def test_farm_route_leaves_by_the_farm_door(self):
        fx, fz = K.FARM_DOOR
        self.assertIn((fx, K.F0, fz), INFO['walk']['farm door'])
        self.assertEqual(W.get(fx, K.F0, fz).name, 'dark_oak_door')
        self.assertEqual(W.get(fx, K.F0, fz).get('facing'), '+x')

    def test_ladders(self):
        for (x, z), lo, hi in ((K.LADDER_A, K.F0, K.F1), (K.LADDER_B, K.F1, K.F2)):
            for y in range(lo, hi):
                self.assertTrue(B.is_ladder(W, x, y, z), (x, y, z))
                self.assertIsNotNone(W.get(x, y, z + 1), (x, y, z + 1))   # held by the post, then the slab
            self.assertTrue(B.free(W, x, hi, z) and B.free(W, x, hi + 1, z))

    def test_tower_tapers_and_cap_rides_the_curb(self):
        w = [width(y) for y in (K.F0 + 1, K.F1 + 1, K.CURB)]
        self.assertEqual(w, [11, 9, 7])
        for y in (K.COURSE_1, K.COURSE_2):                   # a sloped course at each step in
            self.assertTrue(all(W.get(x, y, z).name.endswith('_stairs') for x, z in K.ring(
                K.R_BASE if y == K.COURSE_1 else K.R_BODY)))
        for x, z in K.cap_ring():
            self.assertIsNotNone(W.get(x, K.CURB, z), (x, z))
        self.assertEqual(max(y for x, y, z in W.blocks if z > K.CLOTH_Z), K.RIDGE)

    def test_materials(self):
        for x, z in K.ring(K.R_BASE):
            self.assertEqual(W.get(x, B.GROUND, z).name, 'cobblestone')
        self.assertTrue(all(W.get(x, K.CURB, z).name == 'dark_oak_planks' for x, z in K.ring(K.R_TOP)))
        self.assertGreater(len(cells('deepslate_tile_stairs')), 40)

    def test_sails(self):
        s = K.sail_cells()
        stocks = s['stock']
        self.assertEqual(len(stocks), 4 * K.ARM)
        self.assertEqual(W.get(K.XC, K.HUB_Y, K.SAIL_Z).name, 'dark_oak_log')
        for x, y, _ in stocks:
            self.assertEqual(W.get(x, y, K.SAIL_Z).name, 'spruce_log')
        for x, y in s['cloth']:
            self.assertEqual(W.get(x, y, K.CLOTH_Z).name, 'white_wool')
        for x, y in s['lattice']:
            self.assertEqual(W.get(x, y, K.SAIL_Z).name, 'spruce_fence')
        low = K.HUB_Y - K.ARM
        hub = {(K.XC, K.HUB_Y, K.SAIL_Z), (K.XC, K.HUB_Y, K.CLOTH_Z)}   # the hub and the windshaft's neck
        want = hub | {(x, y, K.SAIL_Z) for x, y, _ in stocks} | {(x, y, K.CLOTH_Z) for x, y in s['cloth']} | \
            {(x, y, K.SAIL_Z) for x, y in s['lattice']}
        self.assertEqual({p for p in W.blocks if p[2] <= K.CLOTH_Z and p[1] >= low}, want)   # nothing else up there
        self.assertGreaterEqual(low, B.GROUND + 8)                  # the lowest tip clears the ground by 8
        self.assertEqual(max(y for _, y, _ in want), K.HUB_Y + K.ARM)
        front = min(z for x, y, z in W.blocks if z > K.CLOTH_Z and y >= low)
        self.assertEqual(front, K.CAP[2])

    def test_sails_are_a_pinwheel(self):
        cloth = set(K.sail_cells()['cloth'])
        for x, y in cloth:                                   # a quarter turn maps the cloth onto itself
            dx, dy = x - K.XC, y - K.HUB_Y
            self.assertIn((K.XC - dy, K.HUB_Y + dx), cloth)

    def test_windshaft_and_upright_shaft(self):
        for z in range(K.SAIL_Z + 1, K.CAP[3]):
            b = W.get(K.XC, K.HUB_Y, z)
            self.assertEqual((b.name, b.get('axis')), ('dark_oak_log', 'z'), z)
        self.assertIsNotNone(W.get(K.XC, K.HUB_Y, K.CAP[3]))   # the tail bearing in the back wall
        sx, sz = K.SHAFT
        for y in range(K.F1, K.HUB_Y):
            self.assertEqual(W.get(sx, y, sz).name, 'dark_oak_log', y)
        rim, spokes = K.wheel_cells()
        for x, y in rim:
            self.assertEqual(W.get(x, y, K.WHEEL_Z).name, 'spruce_planks')

    def test_millstones_and_chutes(self):
        for x, z in K.STONES:
            self.assertEqual(W.get(x, K.F1, z).name, 'smooth_stone')
            self.assertEqual(W.get(x, K.F1 + 1, z).name, 'smooth_stone_slab')
            for y in range(K.F1 + 2, K.F2):
                self.assertEqual(W.get(x, y, z).name, 'hopper', (x, y, z))
            self.assertEqual(W.get(x, K.F2, z).name, 'barrel')        # the grain bin over the chute
        for x, z in K.MEAL:
            self.assertEqual(W.get(x, K.F1, z).name, 'barrel')
        self.assertEqual(len(cells('grindstone')), 1)

    def test_grain_store(self):
        self.assertGreaterEqual(len([p for p in cells('hay_block') if p[1] < K.F1]), 8)
        self.assertGreaterEqual(len([p for p in cells('barrel') if p[1] < K.F1]), 10)
        self.assertEqual(len([p for p in cells('chest') if p[1] < K.F1]), len(K.CHESTS))

    def test_hoist_chain(self):
        hx, hz = K.HOIST
        ys = sorted(y for x, y, z in cells('chain') if (x, z) == (hx, hz))
        self.assertEqual(ys, list(range(K.F0 + 1, K.RIDGE - 1)))   # unbroken through both slabs
        self.assertIsNotNone(W.get(hx, ys[-1] + 1, hz))             # hung from the roof
        self.assertEqual(W.get(hx, K.F0, hz).name, 'barrel')       # a sack on the hook

    def test_subtle_glow(self):
        self.assertLessEqual(len(B.lights(W)), B.LIGHTS_MAX)

    def test_exports_as_vanilla(self):
        m = Mapper(W)
        for pos, b in W.blocks.items():
            if b.name in ENTITIES:
                continue
            self.assertIsNotNone(m.state(pos), (pos, b))

    def test_unchanged(self):
        self.assertEqual(len(W.blocks), 1289)                         # the proposed design, block for block


if __name__ == '__main__':
    unittest.main()
