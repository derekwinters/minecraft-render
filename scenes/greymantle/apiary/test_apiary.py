"""Apiary checks: every hive column is campfire, carpet, hive (USER) with the
hive within the campfire's reach; the hive entrances face outward with a
walkable cell under the roof in front; the roof covers every hive; flowers
fill the beds round the shelter; tall flowers have both halves; the honey
house has an inside floor of 2 x 8 (USER), its fittings and a door; the shelter
roof rises to the front (USER); the fence closes the usable area with a
gate on the front; the plot keeps the ward's lane; the glow stays subtle;
every block exports to a vanilla block with the right state.

    python -m unittest scenes/greymantle/apiary/test_apiary.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apiary as K                                   # noqa: E402
from blockrender.states import Mapper                # noqa: E402

W, INFO = K.build(with_bees=False)
OUT = {'-z': -1, '+z': 1}


def name(x, y, z):
    b = W.get(x, y, z)
    return b.name if b else None


class TestApiary(unittest.TestCase):
    def test_hive_stack(self):
        self.assertEqual(len(INFO['hives']), 6)
        for x, z, facing in INFO['hives']:
            self.assertEqual(name(x, K.CAMPFIRE_Y, z), 'campfire')
            self.assertEqual(name(x, K.CARPET_Y, z), 'yellow_carpet')
            self.assertEqual(name(x, K.HIVE_Y, z), 'beehive')
            self.assertEqual((K.CARPET_Y, K.HIVE_Y), (K.CAMPFIRE_Y + 1, K.CAMPFIRE_Y + 2))
            self.assertLessEqual(K.HIVE_Y - K.CAMPFIRE_Y, K.SMOKE_REACH)
            self.assertTrue(W.get(x, K.CAMPFIRE_Y, z).get('lit', True))

    def test_hives_face_outward_onto_the_walk(self):
        mid = (K.HIVE_ROWS[0][1] + K.HIVE_ROWS[1][1]) / 2
        for x, z, facing in INFO['hives']:
            self.assertEqual(W.get(x, K.HIVE_Y, z).get('facing'), facing)
            dz = OUT[facing]
            self.assertGreater((z + dz - mid) * dz, 0, 'entrance must face away from the other row')
            for y in range(0, K.BACK_BEAM_Y):                 # the cell in front is open to walk in
                self.assertIsNone(name(x, y, z + dz), (x, y, z + dz))
            self.assertEqual(name(x, -1, z + dz), 'dirt_path')

    def test_roof_covers_the_hives(self):
        for x, z, _ in INFO['hives']:
            above = [y for y in range(K.HIVE_Y + 1, K.FRONT_EAVE_Y + 1)
                     if name(x, y, z) and name(x, y, z).endswith('_stairs')]
            self.assertTrue(above, (x, z))

    def test_shed_roof_rises_to_the_front(self):
        # USER review: a single-pitch roof, tall part in the front (low z)
        def roof_top(z):
            ys = [y for y in range(0, 16) if name(K.MID, y, z) == 'deepslate_tile_stairs']
            self.assertEqual(len(ys), 1, (z, ys))
            return ys[0]
        tops = [roof_top(z) for z in range(K.ROOF_Z[0], K.ROOF_Z[1] + 1)]
        self.assertEqual(tops, sorted(tops, reverse=True))
        self.assertGreater(tops[0], tops[-1])
        self.assertEqual((tops[0], tops[-1]), (K.FRONT_EAVE_Y, K.BACK_EAVE_Y))
        for x in range(K.ROOF_X[0], K.ROOF_X[1] + 1):
            for z in range(K.ROOF_Z[0], K.ROOF_Z[1] + 1):
                self.assertEqual(W.get(x, K.roof_y(z), z).get('facing'), '-z', (x, z))
        # the front posts are taller than the back ones
        def post_top(z):
            return max(y for y in range(16) if name(K.POST_X[0], y, z) == 'spruce_log')
        self.assertGreater(post_top(K.POST_Z[0]), post_top(K.POST_Z[1]))

    def test_flowers_round_the_shelter(self):
        self.assertGreater(INFO['flowers'], 40)
        kinds = {name(x, 0, z) for x in range(K.U0, K.U1 + 1) for z in range(K.U0, K.U1 + 1)}
        for f in K.FLOWERS:
            self.assertIn(f, kinds, f)
        for side in ((K.U0 + 1, K.HIVE_ROWS[0][1]), (K.U1 - 1, K.HIVE_ROWS[1][1]),
                     (K.MID - 2, K.U0 + 2), (K.MID + 3, K.HOUSE_Z0 - 1)):
            self.assertIn(name(side[0], 0, side[1]), set(K.FLOWERS) | set(K.TALL_CORNERS.values()),
                          side)

    def test_tall_flowers_have_two_halves(self):
        for (x, z), n in K.TALL_CORNERS.items():
            self.assertEqual(name(x, 0, z), n)
            self.assertEqual(name(x, 1, z), n)
            self.assertEqual(W.get(x, 1, z).get('half'), 'upper')

    def test_honey_house(self):
        x0, x1, z0, z1 = K.HOUSE
        # USER review: the inside floor is 2 x 8
        floor = [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)]
        self.assertEqual((x1 - x0 - 1, z1 - z0 - 1), (K.HOUSE_IN_W, K.HOUSE_IN_D))
        self.assertEqual((K.HOUSE_IN_W, K.HOUSE_IN_D), (8, 2))
        self.assertEqual(len(floor), 16)
        for x in range(x0, x1 + 1):                       # walls closed round the floor
            for z in range(z0, z1 + 1):
                if (x, z) in floor or (x, z) == (K.HOUSE_DOOR_X, z0):
                    continue
                self.assertIsNotNone(name(x, 0, z), (x, z))
        inside = {name(x, y, z) for x, z in floor for y in (0, 1)}
        for n in ('water_cauldron', 'chest', 'barrel', 'honey_block', 'honeycomb_block',
                  'spruce_stairs'):
            self.assertIn(n, inside, n)
        self.assertEqual(name(K.HOUSE_DOOR_X, 0, z0), 'spruce_door')
        self.assertEqual(name(K.HOUSE_DOOR_X, 1, z0), 'spruce_door')
        self.assertIsNone(name(K.HOUSE_DOOR_X, 0, z0 + 1), 'a free cell inside the door')
        for z in range(K.POST_Z[1] + 1, z0):              # path from the keeper's walk to the door
            self.assertEqual(name(K.HOUSE_DOOR_X, -1, z), 'dirt_path')
            self.assertIsNone(name(K.HOUSE_DOOR_X, 0, z))
        self.assertEqual(name(x0 + 4, K.HONEYCOMB_Y, z1), 'honeycomb_block')
        for x in range(x0, x1 + 1):                       # roofed, inside the usable area
            for z in range(z0, z1 + 1):
                self.assertTrue(any(name(x, y, z) == 'spruce_stairs' for y in range(3, 8)), (x, z))
        self.assertTrue(K.U0 <= x0 and x1 <= K.U1 and K.U0 <= z0 and z1 <= K.U1)
        self.assertLess(K.ROOF_Z[1], z0, 'the shelter roof stays clear of the honey house')

    def test_fence_and_gate(self):
        self.assertEqual(name(K.GATE_X, 0, K.FENCE[0]), 'spruce_fence_gate')
        self.assertEqual(name(K.GATE_X, -1, 0), 'dirt_path')
        for x in range(K.FENCE[0], K.FENCE[1] + 1):
            self.assertIsNotNone(name(x, 0, K.FENCE[0]))

    def test_lane(self):
        for x in range(K.PLOT):
            for z in list(range(K.LANE)) + list(range(K.PLOT - K.LANE, K.PLOT)):
                if (x, z) != (K.GATE_X, 0) and (x, z) != (K.GATE_X, 1):
                    self.assertEqual(name(x, -1, z), 'gravel', (x, z))
                    self.assertEqual(name(z, -1, x), 'gravel', (z, x))
                self.assertIsNone(name(x, 0, z))

    def test_subtle_glow(self):
        lights = [p for p, b in W.items() if b.name in ('lantern', 'torch')]
        self.assertLessEqual(len(lights), 8)

    def test_vanilla_export(self):
        m = Mapper(W)
        for pos, b in W.items():
            self.assertIsNotNone(m.state(pos), (pos, b.name))
        self.assertFalse(m.unmapped)
        x, z, facing = INFO['hives'][0]
        mid, props = m.state((x, K.HIVE_Y, z))[:2]
        self.assertEqual(mid.split(':')[-1], 'beehive')
        self.assertEqual(props['facing'], {'-z': 'north', '+z': 'south'}[facing])
        mid, props = m.state((x, K.CAMPFIRE_Y, z))[:2]
        self.assertEqual(props['lit'], 'true')
        (tx, tz), tn = next(iter(K.TALL_CORNERS.items()))
        self.assertEqual(m.state((tx, 0, tz))[1]['half'], 'lower')
        self.assertEqual(m.state((tx, 1, tz))[1]['half'], 'upper')


if __name__ == '__main__':
    unittest.main()
