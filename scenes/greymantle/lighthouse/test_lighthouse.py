"""Lighthouse checks: a player can walk and climb from the door to the
gallery (newel stair, then the ladder through the hatch), every tread has 3
clear rows over it, each room can be stepped into from the stair, the lamp
sits on the newel, the lantern is closed, and the tower stays tall and thin
(top 34..40 above the clifftop, shaft at most 7 wide).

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
        self.assertEqual(K.check_helix(W), K.STAIR_TOP - K.F_STORE)
        self.assertEqual(K.STAIR_TOP, K.F_STORE + K.STAIR_TURNS * K.STAIR_RISE_PER_TURN)
        x, y, z, kind, _ = INFO['helix'][-1]
        self.assertEqual((kind, y + 1), ('landing', K.STAIR_TOP))

    def test_stair_stays_under_the_lantern_floor(self):
        for x, y, z, _, _ in INFO['helix']:
            self.assertLess(y + K.STAIR_RISE_PER_TURN - 1, K.DECK_Y)

    def test_ladder(self):
        lx, lz = K.LADDER
        for y in K.LADDER_Y:
            self.assertEqual(W.get(lx, y, lz).name, 'ladder')
        dx, dz = K.FACE_DIR[K.LADDER_WALL]
        for y in K.LADDER_Y:                     # every rung hangs on a solid block
            self.assertIsNotNone(W.get(lx + dx, y, lz + dz))
        # the ladder starts beside the top landing and ends in the lantern floor
        x, y, z, _, _ = INFO['helix'][-1]
        self.assertEqual(abs(x - lx) + abs(z - lz), 1)
        self.assertEqual((K.LADDER_Y[0], K.LADDER_Y[-1]), (y + 1, K.DECK_Y))

    def test_walk_door_to_gallery(self):
        route = INFO['walk']
        self.assertEqual(route[0][1], K.TOP)
        self.assertEqual(route[-1][1], K.F_LANTERN)
        for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
            self.assertLessEqual(abs(x1 - x0) + abs(z1 - z0) + abs(l1 - l0), 2)
            self.assertLessEqual(abs(l1 - l0), 1)
        # the route uses the ladder
        lx, lz = K.LADDER
        self.assertTrue(any((x, z) == (lx, lz) and L > K.STAIR_TOP for x, L, z in route))

    def test_headroom_on_route(self):
        for x, L, z in INFO['walk']:
            for dy in (0, 1):
                b = W.get(x, L + dy, z)
                self.assertTrue(b is None or b.name.endswith(K.PASSABLE), (x, L + dy, z, b))

    def test_every_room_reached(self):
        seen = INFO['seen']
        for F in (K.F_STORE, K.F_KEEPER, K.F_WATCH):
            self.assertTrue(any(L == F and (x, z) in K.ROOM for x, L, z in seen), F)

    def test_lamp_on_newel(self):
        self.assertEqual(W.get(K.TX, K.DECK_Y, K.TZ).name, 'deepslate_bricks')
        self.assertEqual(W.get(K.TX, K.F_LANTERN + 1, K.TZ).name, 'sea_lantern')

    def test_tall_and_thin(self):
        self.assertTrue(34 <= K.FINIAL_Y + 1 - K.TOP <= 40)
        self.assertLessEqual(K.BASE_W, 7)
        self.assertLessEqual(K.SHAFT_W, 5)
        self.assertLessEqual(K.GALLERY_W, K.SHAFT_W + 4)

    def test_lantern_closed(self):
        for x, z in K.LANTERN_RING:
            for y in range(K.F_LANTERN, K.ROOF_Y):
                self.assertIsNotNone(W.get(x, y, z), (x, y, z))


if __name__ == '__main__':
    unittest.main()
