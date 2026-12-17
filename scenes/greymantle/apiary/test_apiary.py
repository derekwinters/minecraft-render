"""Apiary checks: every hive column is campfire, carpet, hive (USER) with the
hive within the campfire's reach; 16 hives in two back-to-back rows of 8
(USER: "2x8"); the hive entrances face outward with a walkable cell under
the roof in front; the shelter roof is a symmetric double-sided gable (USER)
over every hive; flowers fill the beds round the shelter; tall flowers have
both halves; the lean-to keeps its spot (x 2..6, z 11..13) and fittings,
with an open front and its roof higher at the front than the back (USER); the fence closes the usable area with a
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
        self.assertEqual(len(INFO['hives']), 16)
        for x, z, facing in INFO['hives']:
            self.assertEqual(name(x, K.CAMPFIRE_Y, z), 'campfire')
            self.assertEqual(name(x, K.CARPET_Y, z), 'yellow_carpet')
            self.assertEqual(name(x, K.HIVE_Y, z), 'beehive')
            self.assertEqual((K.CARPET_Y, K.HIVE_Y), (K.CAMPFIRE_Y + 1, K.CAMPFIRE_Y + 2))
            self.assertLessEqual(K.HIVE_Y - K.CAMPFIRE_Y, K.SMOKE_REACH)
            self.assertTrue(W.get(x, K.CAMPFIRE_Y, z).get('lit', True))

    def test_two_rows_of_eight(self):
        rows = {}
        for x, z, facing in INFO['hives']:
            rows.setdefault((z, facing), []).append(x)
        self.assertEqual(len(rows), 2)
        for xs in rows.values():
            self.assertEqual(sorted(xs), list(range(xs[0], xs[0] + 8)))
        (za, fa), (zb, fb) = sorted(rows)
        self.assertEqual((zb - za, fa, fb), (1, '-z', '+z'), 'back-to-back, facing outward')
        for p, b in W.items():
            if b.name == 'beehive':
                self.assertEqual(name(p[0], K.CAMPFIRE_Y, p[2]), 'campfire', 'every hive calmed')
        self.assertEqual(sum(b.name == 'beehive' for b in W.blocks.values()), 16)

    def test_hives_face_outward_onto_the_walk(self):
        mid = (K.HIVE_ROWS[0][1] + K.HIVE_ROWS[1][1]) / 2
        for x, z, facing in INFO['hives']:
            self.assertEqual(W.get(x, K.HIVE_Y, z).get('facing'), facing)
            dz = OUT[facing]
            self.assertGreater((z + dz - mid) * dz, 0, 'entrance must face away from the other row')
            for y in range(0, K.BEAM_Y):                 # the cell in front is open to walk in
                self.assertIsNone(name(x, y, z + dz), (x, y, z + dz))
            self.assertEqual(name(x, -1, z + dz), 'dirt_path')

    def test_gable_roof_is_symmetric(self):
        z0, z1 = K.ROOF_Z
        for x in range(K.ROOF_X[0], K.ROOF_X[1] + 1):
            for i in range((z1 - z0 + 1) // 2):
                y = K.EAVE_Y + i
                a, b = W.get(x, y, z0 + i), W.get(x, y, z1 - i)
                self.assertEqual((a.name, b.name), ('deepslate_tile_stairs',) * 2, (x, y))
                self.assertEqual((a.get('facing'), b.get('facing')), ('+z', '-z'), 'two sides')
        self.assertEqual(K.RIDGE_Y, K.EAVE_Y + 2)
        self.assertEqual(K.ROOF_X, (K.U0, K.U1), 'the gable spans the usable width')

    def test_roof_covers_the_hives(self):
        for x, z, _ in INFO['hives']:
            above = [y for y in range(K.HIVE_Y + 1, K.RIDGE_Y + 1)
                     if name(x, y, z) and name(x, y, z).endswith('_stairs')]
            self.assertTrue(above, (x, z))

    def test_flowers_round_the_shelter(self):
        self.assertGreater(INFO['flowers'], 36)
        kinds = {name(x, 0, z) for x in range(K.U0, K.U1 + 1) for z in range(K.U0, K.U1 + 1)}
        for f in K.FLOWERS:
            self.assertIn(f, kinds, f)
        for side in ((K.U0 + 1, K.HIVE_ROWS[0][1]), (K.U1 - 1, K.HIVE_ROWS[1][1]),
                     (K.MID - 2, K.U0 + 2), (K.MID + 3, K.U1 - 2)):
            self.assertIn(name(side[0], 0, side[1]), set(K.FLOWERS) | set(K.TALL_CORNERS.values()),
                          side)

    def test_tall_flowers_have_two_halves(self):
        for (x, z), n in K.TALL_CORNERS.items():
            self.assertEqual(name(x, 0, z), n)
            self.assertEqual(name(x, 1, z), n)
            self.assertEqual(W.get(x, 1, z).get('half'), 'upper')

    def test_leanto(self):
        x0, x1, z0, z1 = K.LEANTO
        self.assertEqual(K.LEANTO, (2, 6, 11, 13), 'the shed keeps its size and spot (USER)')
        front, back = K.leanto_roof_y(z0), K.leanto_roof_y(z1)
        self.assertGreater(front, back, 'the lean-to roof is tall at the front (USER)')
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                b = W.get(x, K.leanto_roof_y(z), z)
                self.assertEqual(b.name, 'spruce_stairs', (x, z))
                self.assertEqual(b.get('facing'), '-z')
            self.assertIn('stone_bricks', name(x, back - 1, z1), 'back wall under the low edge')
        for x in range(x0 + 1, x1):
            for y in range(0, front):
                self.assertNotIn('stone_bricks', name(x, y, z0) or '', 'open front')
        inside = {name(x, y, z) for x in range(x0 + 1, x1) for y in (0, 1) for z in range(z0, z1)}
        for n in ('water_cauldron', 'chest', 'barrel', 'honey_block', 'spruce_stairs'):
            self.assertIn(n, inside, n)
        free = [x for x in range(x0 + 1, x1) if name(x, 0, z0) is None and name(x, 1, z0) is None]
        self.assertTrue(free, 'the lean-to needs an open way in at the front')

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
