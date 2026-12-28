"""The enchanting bell tower in Mason
(scenes/greymantle/enchanting-tower/enchant_tower.mason.yaml): the octagon
of three storeys, the bell spire, the enchanting room and the winding
stair round the wall.

    python -m pytest -q tests/test_mason_enchanting_tower.py
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text        # noqa: E402
from blockrender.mason.reading import MasonError                # noqa: E402

FILE = os.path.join(ROOT, 'scenes', 'greymantle', 'enchanting-tower', 'enchant_tower.mason.yaml')


def name(w, x, y, z):
    blk = w.get(x, y, z)
    return blk.name if blk else None


class EnchantingTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.t = cls.b.enchanting_tower
        cls.w = cls.b.world

    def test_the_octagon_and_its_storeys(self):
        self.assertEqual(self.t['octagon'], (2, 12, 3, 13))          # 11 wide at left 2, front 3
        self.assertEqual(self.t['walk'], [0, 6, 12])                  # three storeys of 6 rows
        for z in (3, 13):                                             # the chamfers: the corner cells empty
            self.assertIsNone(self.w.get(2, 3, z))
            self.assertIsNone(self.w.get(12, 3, z))
        self.assertEqual(name(self.w, 7, 0, 3), 'dark_oak_door')
        self.assertEqual(name(self.w, 7, 2, 3), 'chiseled_stone_bricks')   # the door head

    def test_the_enchanting_room(self):
        c = Counter(blk.name for _, blk in self.w.items())
        self.assertEqual(name(self.w, *self.t['table']), 'enchanting_table')
        self.assertEqual(c['enchanting_table'], 1)
        self.assertGreaterEqual(c['bookshelf'], 15)                  # the ring's 15, and the shelves upstairs
        x, y, z = self.t['table']
        ring = [p for p, blk in self.w.items() if blk.name == 'bookshelf' and p[1] in (y, y + 1)
                and max(abs(p[0] - x), abs(p[2] - z)) == 2]
        self.assertEqual(len(ring), 15)                               # 2 out from the table, one gap at the front
        self.assertIsNone(self.w.get(x, y, z - 1))                    # the air between table and ring

    def test_the_bell_spire(self):
        self.assertEqual(name(self.w, *self.t['bell']), 'bell')
        top = max(p[1] for p, _ in self.w.items())
        self.assertEqual(top, 34)                                     # 35 rows from the walking level
        self.assertEqual(name(self.w, 7, top, 8), 'amethyst_cluster')   # the finial
        self.assertEqual(name(self.w, 7, top - 1, 8), 'amethyst_block')

    def test_the_winding_stair_climbs_a_row_at_a_time(self):
        st = self.t['stair']
        self.assertEqual(st[0][1], 0)
        self.assertEqual(st[-1][1], 12)                               # up to the enchanting room's floor
        for a, b in zip(st, st[1:]):
            self.assertLessEqual(b[1] - a[1], 1)                      # walkable: no step over a row
            self.assertLessEqual(abs(a[0][0] - b[0][0]) + abs(a[0][1] - b[0][1]), 1)   # each cell beside the last
        ring = {(x, z) for (x, y, z), blk in self.w.items() if blk.name == 'bookshelf' and y == 12}
        self.assertFalse(ring & {c for c, _, _ in st})                # clear of the enchanting ring

    def test_it_needs_its_spire_and_room(self):
        text = open(FILE).read()
        cut = text[:text.index('\n    bell spire:')] + text[text.index('\n    enchanting room:'):]
        with self.assertRaisesRegex(MasonError, 'bell spire'):
            compile_text(cut, 'enchant_tower.mason.yaml')


class Export(unittest.TestCase):
    def test_at_ward_1s_plot(self):
        from blockrender.mason.load import settings
        s = settings(FILE)
        self.assertEqual(s.name, 'enchant_short_spiral')
        self.assertEqual(tuple(s.placement['offset']), (2656, 93, -208))
        self.assertEqual(s.placement['folder'], 'enchant_spec_3d')
        self.assertFalse(s.placement['ground'])
        self.assertFalse(s.placement['earth'])


if __name__ == '__main__':
    unittest.main()
