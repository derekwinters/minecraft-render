"""Apothecary checks: the one bed sits right beside the one brewing stand (the
cleric's job block); a player can walk from the front door behind the counter
(round its end, not over it), into the cleric's corner, to the hearth, up to
the loft and out through the back door into the garden (stairs only, no
jumping); the stair rises one per tread with 3 clear rows over every tread;
nether wart grows on soul sand, mushrooms on podzol in the shade; there are
cauldrons (some filled), shelves and ingredient storage; the hanging things
hang from something; the loft juts out over the stone storey; the roof is
closed; the glow stays subtle; every block exports to a vanilla block (item
frames are entities, placed by hand).

    python -m unittest scenes/greymantle/apothecary/test_apothecary.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apothecary_kit as K                           # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

W, INFO = K.build()
LIGHTS = ('lantern', 'soul_lantern', 'candle', 'campfire', 'torch')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


class TestApothecary(unittest.TestCase):
    def test_one_bed_beside_the_brewing_stand(self):
        beds = [p for p, b in W.blocks.items() if b.name.endswith('_bed')]
        self.assertEqual(len(beds), 2)                 # one bed: foot and head
        stands = cells('brewing_stand')
        self.assertEqual(stands, [(K.BREW[0], K.GROUND, K.BREW[1])])   # one job block, unambiguous
        head = next(p for p in beds if W.get(*p).get('part') == 'head')
        sx, sy, sz = stands[0]
        self.assertEqual(abs(head[0] - sx) + abs(head[2] - sz), 1)     # touching the bed's head
        self.assertEqual(head[1], sy)

    def test_cleric_corner_is_reachable(self):
        route = INFO['walk']["cleric's corner"]
        x, L, z = route[-1]
        self.assertEqual(L, K.GROUND)
        self.assertLessEqual(abs(x - K.BREW[0]) + abs(z - K.BREW[1]), 2)

    def test_flight(self):
        self.assertEqual(K.check_flight(W), K.UP_TREADS)
        top = max(INFO['up'], key=lambda p: p[1])
        self.assertEqual(top[1] + 1, K.F_UPPER)

    def test_routes(self):
        routes = INFO['walk']
        for name in ('behind the counter', "cleric's corner", 'hearth', 'loft', 'garden'):
            self.assertIn(name, routes)
        self.assertEqual(routes['loft'][-1][1], K.F_UPPER)
        for route in routes.values():
            self.assertEqual(route[0], (K.DOOR_X, K.GROUND, K.Z0 - 1))
            for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
                self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
                self.assertLessEqual(abs(l1 - l0), 1)
                if l1 > l0:                           # up only onto a stair
                    self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))

    def test_behind_the_counter_through_the_gap(self):
        route = INFO['walk']['behind the counter']
        self.assertIn((K.GAP_X, K.GROUND, K.COUNTER_Z), route)
        for x in range(K.COUNTER_X[0], K.COUNTER_X[1] + 1):
            self.assertEqual(W.get(x, K.GROUND, K.COUNTER_Z).name, 'stripped_spruce_log')

    def test_garden_through_the_back_door(self):
        route = INFO['walk']['garden']
        self.assertIn((K.BACK_DOOR_X, K.GROUND, K.Z1), route)
        self.assertTrue(W.get(K.BACK_DOOR_X, K.GROUND, K.Z1).name.endswith('_door'))

    def test_nether_wart_on_soul_sand(self):
        wart = cells('nether_wart')
        self.assertGreaterEqual(len(wart), 12)
        for x, y, z in wart:
            self.assertEqual(W.get(x, y - 1, z).name, 'soul_sand', (x, y, z))

    def test_garden_plants(self):
        self.assertGreaterEqual(len(cells('sweet_berry_bush')), 6)
        mush = cells('red_mushroom') + cells('brown_mushroom')
        self.assertGreaterEqual(len(mush), 6)
        for x, y, z in mush:
            self.assertEqual(W.get(x, y - 1, z).name, 'podzol')
            shaded = any(W.get(x, yy, z) is not None for yy in range(y + 1, K.F_UPPER + 1))
            self.assertTrue(shaded, (x, y, z))         # under the jetty or the pergola

    def test_brewing_fittings(self):
        cauldrons = [W.get(*p) for p in cells('cauldron')]
        self.assertGreaterEqual(len(cauldrons), 5)
        self.assertGreaterEqual(sum(1 for b in cauldrons if b.get('level', 0)), 4)
        self.assertGreaterEqual(len(cells('bookshelf')), 20)
        self.assertGreaterEqual(len(cells('barrel')), 12)
        self.assertGreaterEqual(len(cells('item_frame')), 15)
        self.assertEqual(W.get(K.X1, K.GROUND, K.HEARTH_Z).name, 'campfire')
        self.assertEqual(W.get(K.X1, K.GROUND + 1, K.HEARTH_Z).name, 'cauldron')

    def test_chimney_clears_the_ridge(self):
        self.assertGreater(K.CHIMNEY_TOP, K.RIDGE_Y)
        for y in range(K.GROUND, K.CHIMNEY_TOP + 1):
            self.assertIsNotNone(W.get(K.CHIMNEY_X, y, K.HEARTH_Z), y)

    def test_things_hang_from_something(self):
        for (x, y, z), b in W.blocks.items():
            if b.name.endswith('_hanging_sign') or b.name == 'hanging_roots' or \
                    (b.name.endswith('lantern') and b.get('hanging')):
                self.assertIsNotNone(W.get(x, y + 1, z), (x, y, z, b.name))
        self.assertGreaterEqual(len(cells('hanging_roots')), 10)

    def test_jetty(self):
        for x in range(K.X0, K.X1 + 1):
            for z in K.UP_Z:
                self.assertIsNotNone(W.get(x, K.F_UPPER + 1, z), (x, z))
        for y in (K.GROUND, K.GROUND + 1):             # open under the front jetty
            self.assertIsNone(W.get(0, y, K.Z0 - 1))

    def test_roof_closed(self):
        for z in range(K.EAVE_Z0, K.EAVE_Z1 + 1):
            for x in range(K.X0, K.X1 + 1):
                self.assertIsNotNone(W.get(x, K.roof_y(z), z), (x, z))

    def test_subtle_glow(self):
        lights = [b for b in W.blocks.values() if b.name in LIGHTS]
        self.assertLessEqual(len(lights), K.LIGHTS_MAX)

    def test_exports_as_vanilla(self):
        m = Mapper(W)
        for pos, b in W.blocks.items():
            if b.name in ENTITIES:
                continue
            self.assertIsNotNone(m.state(pos), (pos, b))


if __name__ == '__main__':
    unittest.main()
