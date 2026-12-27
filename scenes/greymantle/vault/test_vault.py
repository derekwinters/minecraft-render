"""Greymantle standard chunk vault: the rule checks and the approved counts.

Every core option builds with no rule problems (at most 9 double chests per golem, 2 clear
rows over every tread, solid under every tread, every column reachable from the door, no
vault cell touching the stair or landing); the counts are the approved ones (corner 30, in 2
36, in 4 / middle / deep 33, all 4 golems); every copper slot is in a wall line with an
unbroken hopper column; the recommended slots reach all 30 chests; both feeds stay within
the line limit; the farmhouse example fits with its own stair (36, 4 golems).

    python -m pytest scenes/greymantle/vault/test_vault.py -q
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import vault_kit as V                                   # noqa: E402

COUNTS = {   # USER (approved): double chests, golems
    'corner': (30, 4), 'out1': (30, 4), 'in2': (36, 4), 'in4': (33, 4), 'mid': (33, 4),
    'deep_straight': (33, 4), 'deep_u': (33, 4),
}


class TestCores(unittest.TestCase):
    def test_counts_and_rules(self):
        self.assertEqual(set(COUNTS), set(V.CORE_ORDER))
        for k, (dc, golems) in COUNTS.items():
            with self.subTest(core=k):
                double, need, bays, probs = V.summary(k)
                self.assertEqual(probs, [])
                self.assertEqual((double, need), (dc, golems))
                self.assertTrue(all(n <= V.MAX_PER_GOLEM for n in bays.values()), bays)

    def test_corner_has_two_arches_and_one_door(self):
        w, info = V.build('corner')
        self.assertEqual(len(info['core']['arches']), 2)
        doors = [p for p, b in w.blocks.items() if b.name == 'iron_door']
        self.assertEqual(len({(x, z) for x, _, z in doors}), 1)

    def test_halls_join_on_the_chunk_line(self):
        w, _ = V.build('corner')
        for x in range(V.CHUNK):            # both edge rows are hall floor at walk g-6
            for z in V.HALL_ROWS:
                self.assertEqual(w.blocks[(x, V.HALL_FLOOR_Y, z)].name, V.HALL_FLOOR)
                self.assertNotIn((x, V.B, z), w.blocks)


class TestCopper(unittest.TestCase):
    def test_every_slot_passes(self):
        w, info = V.build('corner', slots=[s[0] for s in V.SLOTS], golems=False)
        self.assertEqual(V.check(w, info), [])
        self.assertEqual(len(info['coppers']), 13)
        self.assertEqual(info['double'], 30)        # spacer and pillar slots cost no chest

    def test_recommended_set_reaches_every_chest(self):
        w, info = V.build('corner')
        self.assertEqual(sorted(info['coppers']), sorted(V.RECOMMENDED))
        self.assertEqual(len(V.reach(info, V.RECOMMENDED)), info['double'])

    def test_feeds(self):
        w, info = V.feed_build()
        self.assertEqual(V.check(w, info), [])
        hidden = info['coppers'][V.HIDDEN_FEED['slot']]['col']
        open_ = info['coppers'][V.OPEN_FEED['slot']]['col']
        self.assertEqual(len(hidden), 6)            # straight down: no line
        self.assertTrue(any(y == V.CEIL[0] for _, y, _ in open_[2:]))   # the g-2 ceiling line
        self.assertLessEqual(len(open_), V.FEED_MAX)


class TestFarmhouse(unittest.TestCase):
    def test_fits_with_its_own_stair(self):
        w, info = V.farm_build()
        self.assertEqual(V.check(w, info, headroom=3), [])
        self.assertEqual(info['double'], 36)
        self.assertEqual(len(info['coppers']), 4)


if __name__ == '__main__':
    unittest.main()
