"""Tavern checks: a player can walk from the front door to every guest room,
behind the bar and down into the cellar (stairs only, no jumping); both
flights rise one per tread with 3 clear rows over every tread; the cellar is
below the ground; each guest room has a bed; the bar has its counter, back
bar and brewing stands; the hearth fire sits in the west wall under a chimney
that clears the ridge; the hanging sign and the lanterns hang from something;
the upper storey juts out over the stone storey; the glow stays subtle; every
block exports to a vanilla block.

    python -m unittest scenes/greymantle/tavern/test_tavern.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tavern_kit as K                               # noqa: E402
from blockrender.states import Mapper                # noqa: E402

W, INFO = K.build()
LIGHTS = ('lantern', 'candle', 'campfire', 'torch')


class TestTavern(unittest.TestCase):
    def test_flights(self):
        self.assertEqual(K.check_flights(W), (K.UP_TREADS, K.CELLAR_TREADS))
        top = max(INFO['up'], key=lambda p: p[1])
        self.assertEqual(top[1] + 1, K.F_UPPER)
        low = min(INFO['down'], key=lambda p: p[1])
        self.assertEqual(low[1], K.F_CELLAR)          # last tread top = one above the cellar floor

    def test_scissor_stair_shares_the_strip(self):
        """The cellar flight runs under the up flight: same z strip, and every
        cellar tread has the up flight (or nothing) well above its headroom."""
        up = {(x, z): y for x, y, z in INFO['up']}
        for x, y, z in INFO['down']:
            self.assertIn(z, K.STAIR_Z)
            if (x, z) in up:
                self.assertGreater(up[(x, z)], y + K.HEADROOM)

    def test_routes(self):
        routes = INFO['walk']
        for name in ('A', 'B', 'C', 'D', 'E', 'cellar', 'behind the bar'):
            self.assertIn(name, routes)
        for name in 'ABCDE':
            self.assertEqual(routes[name][-1][1], K.F_UPPER, name)
        self.assertEqual(routes['cellar'][-1][1], K.F_CELLAR)
        for route in routes.values():
            self.assertEqual(route[0], (K.DOOR_X, K.GROUND, K.Z0 - 1))
            for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
                self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
                self.assertLessEqual(abs(l1 - l0), 1)
                if l1 > l0:                           # up only onto a stair
                    self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))
                for dy in (0, 1):
                    b = W.get(x1, l1 + dy, z1)
                    self.assertTrue(b is None or b.name.endswith('_door'), (x1, l1 + dy, z1, b))

    def test_behind_the_bar_through_the_gap(self):
        """The route behind the bar goes round the counter's end, not over it."""
        route = INFO['walk']['behind the bar']
        self.assertTrue(all(L == K.GROUND for _, L, _ in route))
        self.assertIn((K.BAR_X, K.GROUND, K.BAR_Z[1] + 1), route)

    def test_cellar_underground(self):
        for x in range(K.INSIDE_X[0], K.INSIDE_X[1] + 1):
            for z in range(K.INSIDE_Z[0], K.INSIDE_Z[1] + 1):
                self.assertIsNotNone(W.get(x, K.F_CELLAR - 1, z), (x, z))
        self.assertLess(K.F_CELLAR + K.CELLAR_ROWS, K.GROUND)
        barrels = sum(1 for (x, y, z), b in W.blocks.items() if b.name == 'barrel' and y < K.GROUND - 1)
        self.assertGreaterEqual(barrels, 60)

    def test_beds_one_per_room(self):
        rooms = K.room_cells()
        for name, cells in rooms.items():
            beds = [p for p, b in W.blocks.items() if b.name.endswith('_bed') and p[1] == K.F_UPPER
                    and (p[0], p[2]) in cells]
            self.assertEqual(len(beds), 2, name)      # foot and head

    def test_bar(self):
        for z in range(K.BAR_Z[0], K.BAR_Z[1] + 1):
            self.assertEqual(W.get(K.BAR_X, K.GROUND, z).name, 'stripped_spruce_log')
        self.assertIsNone(W.get(K.BAR_X, K.GROUND, K.BAR_Z[1] + 1))
        brewing = [p for p, b in W.blocks.items() if b.name == 'brewing_stand']
        self.assertGreaterEqual(len(brewing), 2)
        self.assertTrue(any(W.get(K.BACKBAR_X, K.GROUND, z).name == 'barrel' for z in range(1, 9)))

    def test_hearth_and_chimney(self):
        self.assertEqual(W.get(K.X0, K.GROUND, K.HEARTH_Z).name, 'campfire')
        self.assertIsNotNone(W.get(K.CHIMNEY_X, K.GROUND, K.HEARTH_Z))
        self.assertGreater(K.CHIMNEY_TOP, K.RIDGE_Y)
        for y in range(K.GROUND, K.CHIMNEY_TOP + 1):
            self.assertIsNotNone(W.get(K.CHIMNEY_X, y, K.HEARTH_Z), y)

    def test_things_hang_from_something(self):
        for (x, y, z), b in W.blocks.items():
            if b.name.endswith('_hanging_sign') or (b.name == 'lantern' and b.get('hanging')):
                above = W.get(x, y + 1, z)
                self.assertIsNotNone(above, (x, y, z, b.name))
        sign = [p for p, b in W.blocks.items() if b.name.endswith('_hanging_sign')]
        self.assertEqual(sign, [(K.SIGN_X, K.SIGN_Y, K.Z0 - 2)])
        self.assertTrue(W.get(K.SIGN_X, K.SIGN_Y + 1, K.Z0 - 2).name.endswith('_fence'))

    def test_jetty(self):
        for x in range(K.X0, K.X1 + 1):
            for z in K.UP_Z:
                self.assertIsNotNone(W.get(x, K.F_UPPER + 1, z), (x, z))
            for y in (K.GROUND, K.GROUND + 1):           # open under the jetty: walk along the front
                self.assertIsNone(W.get(x, y, K.Z0 - 1), (x, y))
        self.assertEqual(K.UP_Z, (K.Z0 - K.JETTY, K.Z1 + K.JETTY))

    def test_roof_closed(self):
        for z in range(K.EAVE_Z0, K.EAVE_Z1 + 1):
            for x in range(K.X0, K.X1 + 1):
                self.assertIsNotNone(W.get(x, K.roof_y(z), z), (x, z))

    def test_subtle_glow(self):
        lights = [b for b in W.blocks.values() if b.name in LIGHTS]
        self.assertLessEqual(len(lights), K.LIGHTS_MAX)

    def test_exports_as_vanilla(self):
        m = Mapper(W)
        for pos in W.blocks:
            st = m.state(pos)
            self.assertIsNotNone(st, (pos, W.get(*pos)))


if __name__ == '__main__':
    unittest.main()
