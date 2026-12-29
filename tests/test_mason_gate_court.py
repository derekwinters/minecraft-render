"""The gate court in Mason (scenes/greymantle/gate_court.mason.yaml): a
yard on its own, the court behind the gatehouse with its courtyard
fountain, stamped by ward 1 on plot (2, 0). Every block of the module,
the ward's pad under it included, comes from the file: 100 blocks over the
pad, the route, lantern posts, basin, stores laid cell by cell (`rows`)
and the hitching rail.

    python -m pytest -q tests/test_mason_gate_court.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
FILE = os.path.join(KIT, 'gate_court.mason.yaml')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text, MasonError   # noqa: E402


class MasonGateCourt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.w = cls.b.world

    def name(self, x, y, z):
        b = self.w.get(x, y, z)
        return b.name if b else None

    def test_the_posts(self):
        for x in (3, 12):
            for z in (5, 12):
                self.assertEqual(self.name(x, 2, z), 'lantern')

    def test_the_route(self):
        for x in range(6, 10):
            self.assertEqual(self.name(x, -1, 3), 'grass_block')          # from behind the gatehouse
            for z in range(4, 14):
                self.assertEqual(self.name(x, -1, z), 'dirt_path')
                self.assertIsNone(self.name(x, 0, z))

    def test_the_fountain(self):
        self.assertEqual(self.name(10, 1, 6), 'polished_diorite_slab')
        for x, z in ((11, 7), (12, 8)):
            self.assertEqual(self.name(x, 0, z), 'water')
            self.assertEqual(self.name(x, -1, z), 'stone')                # its floor

    def test_the_stores_cell_by_cell(self):
        got = {(x, y, z): self.name(x, y, z) for x in range(2, 4) for y in (0, 1) for z in range(8, 11)}
        self.assertEqual(got[(2, 0, 8)], 'barrel')
        self.assertEqual(got[(2, 1, 8)], 'barrel')                         # b2: two high
        self.assertEqual(got[(3, 0, 8)], 'hay_block')
        self.assertIsNone(got[(3, 0, 10)])                                 # -: nothing
        self.assertEqual((self.name(13, 1, 11), self.name(12, 1, 11)), ('hay_block', None))

    def test_the_hitching_rail(self):
        self.assertEqual({self.name(x, 0, 13) for x in (3, 4, 5)}, {'oak_fence'})

    def test_stores_words(self):
        head = 'site: 1x1 chunks\nyard: grass\n'
        b = compile_text(head + 'stores: 2 from left, 8 from front, rows b2 h, h -\n')
        self.assertEqual(b.world.get(2, 1, 8).name, 'barrel')
        self.assertIsNone(b.world.get(3, 0, 9))
        with self.assertRaises(MasonError):
            compile_text(head + 'stores: 2 from left, 8 from front, rows b2 x\n')


if __name__ == '__main__':
    unittest.main()
