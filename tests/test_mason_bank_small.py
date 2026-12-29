"""The small bank (scenes/greymantle/bank/bank_small.mason.yaml): a
three-storey stone block on a deepslate brick podium, a solid 3 x 3 tower at
every corner, a two-column portico; the banking hall with its two tellers,
the storage and counting room, and the vault on the top floor behind a
lever-locked iron door. One 16 x 16 plot, y 0 the walking level (Y 93).

    python -m pytest -q tests/test_mason_bank_small.py
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

BOX = (3, 12, 3, 12)          # ESTIMATE: the body's walls x 3..12, z 3..12
BLOCKS = 2270                 # COUNT: every block the file builds, the plot's ground too


class MasonBankSmall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'bank', 'bank_small.mason.yaml'))
        cls.names = Counter(blk.name for _, blk in cls.b.world.items())

    def test_the_plot_and_the_storeys(self):
        x = self.b.box
        self.assertEqual((self.b.site.width, self.b.site.depth), (16, 16))
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), BOX)
        self.assertEqual(x.storeys, 3)
        self.assertEqual(len(list(self.b.world.items())), BLOCKS)
        self.assertEqual(self.b.world.get(0, -1, 0).name, 'gravel')         # the lane

    def test_one_block_line(self):
        self.assertEqual(len(self.b.set_blocks), 1)                       # the antechamber's rail

    def test_the_tellers(self):
        self.assertEqual(self.names['villager'], 2)
        self.assertEqual(self.names['smithing_table'], 1)

    def test_the_vault(self):
        self.assertEqual(self.names['iron_door'], 4)                      # two doors, two halves each
        self.assertEqual(self.names['lever'], 1)
        self.assertEqual(self.names['beacon'], 1)
        self.assertEqual(self.names['polished_deepslate'], 30)            # the vault's floor


if __name__ == '__main__':
    unittest.main()
