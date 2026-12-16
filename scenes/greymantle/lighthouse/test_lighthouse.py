"""Lighthouse checks: the newel stair is walkable from the door to the
gallery, every tread has 3 clear rows over it, the lamp sits on the newel
and the tower stays inside its brief (top 24..30 above the clifftop).

    python -m unittest scenes/greymantle/lighthouse/test_lighthouse.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lighthouse_kit as K                           # noqa: E402

W, INFO = K.build()


class TestLighthouse(unittest.TestCase):
    def test_helix(self):
        self.assertEqual(K.check_helix(W), K.F_LANTERN - K.F_STORE)

    def test_walk_door_to_gallery(self):
        route = INFO['walk']
        self.assertEqual(route[0][1], K.TOP)
        self.assertEqual(route[-1][1], K.F_LANTERN)
        for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
            self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
            self.assertLessEqual(abs(l1 - l0), 1)

    def test_every_floor_on_the_route(self):
        levels = {p[1] for p in INFO['walk']}
        for F in K.FLOORS:
            self.assertIn(F, levels)

    def test_lamp_on_newel(self):
        self.assertEqual(W.get(K.TX, K.DECK_Y, K.TZ).name, 'deepslate_bricks')
        self.assertEqual(W.get(K.TX, K.F_LANTERN + 1, K.TZ).name, 'sea_lantern')

    def test_height(self):
        self.assertTrue(24 <= K.FINIAL_Y + 1 - K.TOP <= 30)

    def test_lantern_closed(self):
        for x, z in K.LANTERN_RING:
            for y in range(K.F_LANTERN, K.ROOF_Y):
                self.assertIsNotNone(W.get(x, y, z), (x, y, z))


if __name__ == '__main__':
    unittest.main()
