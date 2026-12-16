"""Lighthouse checks: a player can walk from the door up the newel stair
into the lantern room (stairs only, no ladder), every tread has 3 clear rows
over it, every landing is a top slab, each room can be stepped into from the stair, the lamp sits on the
newel and stays out of the stair's headroom, the lantern is closed (no door in the glass), nothing rings
out past the shaft above the setback (no walkway, railing or fences), and the tower stays tall and thin (top 34..40 above the clifftop,
shaft at most 7 wide).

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
        self.assertEqual(K.check_helix(W), K.STAIR_TREADS)
        self.assertEqual(K.STAIR_TOP, K.F_LANTERN)
        x, y, z, kind, _ = INFO['helix'][-1]
        self.assertEqual((kind, y + 1), ('landing', K.F_LANTERN))
        self.assertEqual(y, K.SILL_Y)                # the top landing is in the lantern floor
        self.assertIn((x, z), K.LANTERN_IN)

    def test_slab_landings(self):
        """Every flat section of the stair (corner landings and the top
        landing) is a top-half slab: same walking level as a full block,
        half a block thinner underneath, so 3.5 clear rows under it."""
        lands = [h for h in INFO['helix'] if h[3] == 'landing']
        self.assertEqual(len(lands), K.STAIR_TREADS)          # one per tread, the top landing included
        for x, y, z, _, _ in lands:
            b = W.get(x, y, z)
            self.assertEqual((b.name, b.get('half')), ('polished_andesite_slab', 'top'), (x, y, z))
        self.assertFalse(any(b.name == 'polished_andesite' for b in W.blocks.values()))

    def test_no_ladder(self):
        self.assertFalse(any(b.name in ('ladder', 'scaffolding', 'vine') for b in W.blocks.values()))

    def test_lantern_standing_area(self):
        """At least 2 cells of the lantern room to stand on at walking level,
        with 2 clear rows over them."""
        stand = [p for p in K.LANTERN_IN - {K.NEWEL}
                 if W.get(p[0], K.SILL_Y, p[1]) is not None
                 and all(W.get(p[0], K.F_LANTERN + d, p[1]) is None for d in (0, 1))]
        self.assertGreaterEqual(len(stand), 2)

    def test_walk_door_to_lantern_room(self):
        route = INFO['walk']
        self.assertEqual(route[0][1], K.TOP)
        self.assertEqual(route[-1][1], K.F_LANTERN)
        self.assertIn(route[-1][::2], K.LANTERN_IN)
        for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
            self.assertLessEqual(abs(x1 - x0) + abs(z1 - z0) + abs(l1 - l0), 2)
            self.assertLessEqual(abs(l1 - l0), 1)
        # stairs only: every rise of one is onto a stair block
        for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
            if l1 > l0:
                self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))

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
        self.assertEqual(W.get(K.TX, K.SILL_Y, K.TZ).name, 'deepslate_bricks')
        for k in range(K.LAMP_ROWS):
            self.assertEqual(W.get(K.TX, K.F_LANTERN + 1 + k, K.TZ).name, 'sea_lantern')

    def test_lamp_clear_of_headroom(self):
        """No lamp, pedestal or chain stands in any stair cell's headroom or
        over the walking route."""
        lamp = {p for p, b in W.blocks.items()
                if b.name in ('sea_lantern', 'chain', 'polished_diorite') and p[1] >= K.F_LANTERN}
        self.assertTrue(lamp)
        self.assertFalse(lamp & K.stair_clear())
        route = {(x, L + d, z) for x, L, z in INFO['walk'] for d in (0, 1, 2)}
        self.assertFalse(lamp & route)

    def test_tall_and_thin(self):
        self.assertTrue(34 <= K.FINIAL_Y + 1 - K.TOP <= 40)
        self.assertLessEqual(K.BASE_W, 7)
        self.assertLessEqual(K.SHAFT_W, 5)
        self.assertEqual(K.LANTERN_W, K.SHAFT_W)    # the shaft runs straight up into the lantern

    def test_lantern_closed(self):
        for x, z in K.LANTERN_RING:
            for y in range(K.F_LANTERN, K.ROOF_Y):
                b = W.get(x, y, z)
                self.assertIsNotNone(b, (x, y, z))
                self.assertFalse(b.name.endswith('_door'), (x, y, z))

    def test_no_ring_past_the_shaft(self):
        """Above the setback ledge nothing at all stands outside the 5-wide
        shaft footprint: no deck, corbels, railing or fences."""
        near = 6
        for (x, y, z), b in W.blocks.items():
            if y <= K.LEDGE_Y or abs(x - K.TX) > near or abs(z - K.TZ) > near:
                continue
            self.assertIn((x, z), K.SHAFT, (x, y, z, b))
        for y in range(K.F_LANTERN, K.ROOF_Y):
            for (x, z), b in ((p, W.get(p[0], y, p[1])) for p in K.SHAFT):
                self.assertFalse(b is not None and b.name.endswith('_fence'), (x, y, z))

if __name__ == '__main__':
    unittest.main()
