"""Windmill checks: everything inside the one plot and everything at grade on
the usable 12 x 12, the lane clear to head height, the mill in the middle
with open grass all round (more than the old tower and granary left); a
player walks from the lane through the front door into the base, round the
store (every chest, the hay, the grain barrels, the meal sacks) and out of
the farm door onto the grass, up ladder A to the milling floor (the
millstones, the meal barrel, the grindstone), up ladder B to the bin floor
(the grain bin) and up ladder C to the cap floor, no jumping; each ladder
runs unbroken through its slab; the base is one low storey round the
tower's foot and holds the storage; the tower rising out of it is slender
(7 across, then 5, at least 3 times as tall as it is wide) and the cap
rides the curb; the four sails clear the ground, the base roof and the
tower, stand in front of the cap and form a pinwheel; the millstones are
fed by an unbroken hopper chute from the grain bin; the hoist chain hangs
unbroken from the cap roof to the base; the windshaft runs from the hub to
the back wall of the cap over the upright shaft; the glow stays subtle;
every block exports to a vanilla block.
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
ROUTES = ('base', 'farm door', *(f'chest {k + 1}' for k in range(len(K.CHESTS))), 'hay', 'meal sacks',
          'grain barrels', 'ladder A',
          'milling floor', 'millstone 1', 'meal 1', 'grindstone', 'ladder B', 'bin floor', 'grain bin 1',
          'ladder C', 'cap floor')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


def width(y):
    """The mill's width at row y (its own columns only: not the sails or the steps)."""
    xs = [x for x, yy, z in W.blocks if yy == y and (x, z) in K.footprint()]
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
        self.assertEqual(routes['bin floor'][-1][1], K.F2)
        self.assertEqual(routes['cap floor'][-1][1], K.F3)
        self.assertEqual(routes['farm door'][-1], K.FARM_OUT)          # on the lane outside

    def test_farm_route_through_the_base(self):
        route = INFO['walk']['farm door']
        fx, fz = K.FARM_DOOR
        self.assertIn((fx, K.F0, fz), route)                     # out of the base by the farm door
        for (x, z), f in ((K.FARM_DOOR, '+x'), (K.FRONT_DOOR, '-z')):
            self.assertEqual(W.get(x, K.F0, z).name, 'dark_oak_door')
            self.assertEqual(W.get(x, K.F0, z).get('facing'), f)
        for x, z in ((fx + 1, fz), (K.FRONT_DOOR[0], K.FRONT_DOOR[1] - 1)):   # a step outside each, on the grass
            self.assertTrue(W.get(x, B.GROUND, z).name.endswith('_stairs'))
            self.assertTrue(K.in_usable(x, z))

    def test_centred_with_open_grass(self):
        self.assertEqual((K.XC, K.ZC), (7, 7))
        foot = K.footprint()
        xs, zs = [x for x, _ in foot], [z for _, z in foot]
        self.assertEqual((min(xs), max(xs), min(zs), max(zs)), (3, 11, 3, 11))   # 9 across, in the middle
        open_ = [(x, z) for x in range(K.USABLE_X[0], K.USABLE_X[1] + 1)
                 for z in range(K.USABLE_Z[0], K.USABLE_Z[1] + 1)
                 if not any(W.get(x, y, z) for y in range(B.GROUND, K.HUB_Y - K.ARM))]
        self.assertEqual(len(open_), 73)            # the tower and granary left 54 of the 144 open
        self.assertEqual(len(foot), 69)

    def test_ladders(self):
        offs = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}
        for ((x, z), wall, _), lo, hi in zip(K.LADDERS, K.LEVELS, K.LEVELS[1:]):
            dx, dz = offs[wall]
            for y in range(lo, hi):
                self.assertTrue(B.is_ladder(W, x, y, z), (x, y, z))
                self.assertIsNotNone(W.get(x + dx, y, z + dz), (x, y, z))   # held by a post or the wall
            self.assertTrue(B.free(W, x, hi, z) and B.free(W, x, hi + 1, z))

    def test_tower_is_slender_and_cap_rides_the_curb(self):
        w = [width(y) for y in (K.F0 + 1, K.F1 + 1, K.F2 + 1, K.CURB)]
        self.assertEqual(w, [9, 7, 5, 5])                            # the base, then the tower
        self.assertTrue(all(W.get(x, K.COURSE, z).name.endswith('_stairs') for x, z in K.ring(K.R_LOW)))
        self.assertGreaterEqual(K.RIDGE - B.GROUND + 1, 3 * w[1])    # at least 3 times as tall as the tower is wide
        for x, z in K.cap_ring():
            self.assertIsNotNone(W.get(x, K.CURB, z), (x, z))
        self.assertEqual(max(y for x, y, z in W.blocks if z > K.CLOTH_Z), K.RIDGE)

    def test_base_is_one_low_storey(self):
        tower = K.oct_(K.R_LOW)
        skirt = K.footprint() - tower
        self.assertEqual(max(y for x, y, z in W.blocks if (x, z) in skirt and y < K.HUB_Y - K.ARM), K.SKIRT_HIGH)
        self.assertLessEqual(K.SKIRT_HIGH - B.GROUND + 1, 6)                 # one storey and its roof
        self.assertLess(K.SKIRT_HIGH - B.GROUND, (K.RIDGE - B.GROUND) // 4)  # under a quarter of the mill
        for x, z in K.base_ring():                                           # a sloped roof ring of tiles
            self.assertTrue(W.get(x, K.SKIRT_LOW, z).name.startswith('deepslate_tile'), (x, z))
        for x, z in skirt - K.base_ring():
            self.assertEqual(W.get(x, K.SKIRT_HIGH, z).name, 'deepslate_tile_stairs', (x, z))
        for x, z in K.ring(K.R_LOW):                                         # the tower rises out of it
            self.assertIn(W.get(x, K.TOWER_FOOT, z).name, ('stone_bricks', 'cracked_stone_bricks',
                                                          'mossy_stone_bricks', 'glass_pane'))
            for y in range(K.F0, K.SKIRT_LOW + 1):                           # and does not come down inside the base
                b = W.get(x, y, z)
                self.assertFalse(b is not None and b.name.endswith('stone_bricks'), (x, y, z))

    def test_base_closed_under_the_roof(self):
        """No gap at the hips: every cell of the base's top row (Y 97) is
        closed toward the outside (a full block, or a stair whose tall back
        faces the inside)."""
        for x, z in K.base_ring():
            b = W.get(x, K.SKIRT_LOW, z)
            if b.name.endswith('_stairs'):
                self.assertEqual(b.get('facing'), B.inward(K.XC, K.ZC, x, z))
                self.assertLess(min(abs(x - K.XC), abs(z - K.ZC)), K.R_BASE - 1)   # only on a straight side
            else:
                self.assertEqual(b.name, 'deepslate_tiles', (x, z))

    def test_materials(self):
        for x, z in K.base_ring():
            self.assertIn(W.get(x, B.GROUND, z).name, ('cobblestone', 'mossy_cobblestone'))
        for x, z in K.ring(K.R_LOW):
            self.assertIn(W.get(x, K.F1, z).name, ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'))
        self.assertTrue(all(W.get(x, K.CURB, z).name == 'dark_oak_planks' for x, z in K.ring(K.R_HIGH)))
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
        self.assertGreaterEqual(low, B.GROUND + 12)                 # the lowest tip clears the ground by 12+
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
        for x, y in K.wheel_cells():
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

    def test_storage_in_the_base(self):
        inside = K.base_inside()
        hay = cells('hay_block')
        self.assertGreaterEqual(len(hay), 8)
        self.assertTrue(all((x, z) in inside and y in (K.F0, K.F0 + 1) for x, y, z in hay))
        store = [p for p in cells('barrel') if (p[0], p[2]) in inside and p[1] < K.F1]
        self.assertGreaterEqual(len(store), 12)                        # grain, meal sacks, store barrels, the sack
        self.assertEqual(len([p for p in cells('chest') if (p[0], p[2]) in inside and p[1] == K.F0]),
                         len(K.CHESTS))
        self.assertLessEqual(len([p for p in cells('barrel') if p[1] >= K.F1]), 2)   # meal and bin only, upstairs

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
        self.assertEqual(len(W.blocks), 1039)                         # the proposed design, block for block


if __name__ == '__main__':
    unittest.main()
