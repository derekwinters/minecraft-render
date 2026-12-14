"""Logging hut and lumber store: the storage is in the basement, the main
level is living and work space, and stairs (no ladders) lead down."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import logging_hut_site as S                     # noqa: E402
from castlekit import Canvas                     # noqa: E402
from castlekit import parts as P                 # noqa: E402

STORAGE = ('chest', 'trapped_chest', 'copper_chest', 'barrel', 'shulker_box')


def is_storage(name):
    return name in STORAGE or name.endswith('_shulker_box') or name.endswith('copper_chest')


class TestLoggingHut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.info, cls.b, cls.own = S.build()
        cls.c = Canvas(cls.w, (0, 0, 0), 0, cls.b.roles)
        cls.hut = {p: cls.w.blocks[p] for p in cls.own['hut']}

    def test_placement_is_module_frame(self):
        # standalone plot module, not in ward 1 (USER Dec 2026): no world site set
        from blockrender.export import Model
        m = Model(self.w, S.placement())
        self.assertEqual(m.min, (0, 85, 0))          # plot corner X, pad Y - 7, plot corner Z

    def test_basement_depth(self):
        self.assertEqual(self.info['basement'], -6)

    def test_no_ladders(self):
        self.assertFalse([p for p, b in self.w.blocks.items() if 'ladder' in b.name])

    def test_storage_only_in_the_basement(self):
        store = [(p, b.name) for p, b in self.hut.items() if is_storage(b.name)]
        above = [s for s in store if s[0][1] >= 0]
        self.assertEqual(above, [], 'storage on the main level')
        below = [s for s in store if s[0][1] < 0]
        self.assertGreaterEqual(sum(n == 'chest' for _, n in below), 8)
        self.assertGreaterEqual(sum(n == 'barrel' for _, n in below), 9)
        for wood in self.info['bays']:            # a sorting bay per wood, in the basement
            z = self.info['bays'][wood]
            self.assertTrue(any(p[1] < 0 and p[2] == z and is_storage(n) for p, n in below), wood)

    def test_stair_connects_main_level_and_basement(self):
        treads = self.info['treads']
        self.assertGreaterEqual(len(treads), 5)
        n = P.check_stair(self.c, treads, '+z', headroom=3, landings=self.info['landings'])
        self.assertEqual(n, len(treads))
        B = self.info['basement']
        self.assertEqual(treads[0][1], B)          # bottom tread on the basement floor row
        self.assertEqual(treads[-1][1] + 1, 0)     # top landing is the main walking level

    def test_main_level_is_living_and_work_space(self):
        names = {b.name for p, b in self.hut.items() if 0 <= p[1] <= 3}
        for want in ('campfire', 'stonecutter', 'crafting_table', 'grindstone', 'lectern'):
            self.assertIn(want, names)


if __name__ == '__main__':
    unittest.main()
