"""The armory and smithy (scenes/greymantle/armory/armory.mason.yaml) and its
textured variant (armory_textured.variant.toml): a one-storey stone hall on
one 16 x 16 plot, a flush gable, the forge hood over its lava pots with the
chimney rising from the eaves inside the back wall; the variant adds stone
brick corbels under the eaves, a cobblestone plinth and buttresses on the end
walls. y 0 the walking level (Y 93), the plot frame.

    python -m pytest -q tests/test_mason_armory.py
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
from blockrender.mason.variant import compile_variant  # noqa: E402

BOX = (3, 12, 4, 12)          # ESTIMATE: the hall's walls x 3..12, z 4..12
BLOCKS = 769                  # COUNT: every block the file builds, the plot's ground too
TEXTURED = 873                # COUNT: the textured variant's


class MasonArmory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'armory', 'armory.mason.yaml'))
        cls.t = compile_variant(os.path.join(STYLE, 'armory', 'armory_textured.variant.toml'))
        cls.names = Counter(blk.name for _, blk in cls.b.world.items())
        cls.tnames = Counter(blk.name for _, blk in cls.t.world.items())

    def test_the_plot_and_the_hall(self):
        x = self.b.box
        self.assertEqual((self.b.site.width, self.b.site.depth), (16, 16))
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), BOX)
        self.assertEqual(x.storeys, 1)
        self.assertEqual(len(list(self.b.world.items())), BLOCKS)

    def test_no_odd_blocks(self):
        self.assertFalse(self.b.set_blocks)

    def test_the_forge(self):
        self.assertEqual(self.names['lava_cauldron'], 2)                  # the lava pots under the hood
        self.assertEqual(self.names['furnace'], 2)
        self.assertEqual(self.names['smithing_table'], 2)
        self.assertEqual(self.names['campfire'], 2)                       # the forge's fires

    def test_the_kit(self):
        self.assertEqual(self.names['armor_stand'], 4)
        self.assertEqual(self.names['chest'], 2)

    def test_the_textured_variant(self):
        self.assertEqual(len(list(self.t.world.items())), TEXTURED)
        self.assertEqual(self.tnames['cobblestone_stairs'], 24)           # the plinth's stairs and the buttresses' caps
        self.assertGreater(self.tnames['stone_brick_stairs'], self.names['stone_brick_stairs'])   # the corbels
        self.assertEqual(self.tnames['lava_cauldron'], 2)                  # the same hall inside


if __name__ == '__main__':
    unittest.main()
