"""The Palespire store written in Mason (scenes/palespire/store/store.mason) in the
palespire theme (scenes/palespire/palespire.theme).

    python -m unittest tests/test_palespire_store.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'palespire')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402


class PalespireStore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'store', 'store.mason'))
        cls.blocks = {blk.name for _, blk in cls.b.world.items()}

    def test_the_hall(self):
        x = self.b.box
        self.assertEqual((x.width, x.depth, x.storeys), (9, 11, 2))
        self.assertEqual(x.height, 4)                    # USER: 4 blocks of open air a storey
        self.assertEqual(x.storey_base(1) - 1 - x.base, 4)   # the air between the floors
        self.assertEqual(sorted(self.b.door.at), ['back', 'front'])
        self.assertTrue(self.b.stairs.cells)

    def test_the_palespire_blocks(self):
        x, r = self.b.box, self.b.roof
        self.assertEqual((x.walls, x.foot, x.floor), ('stone', 'stone_bricks', 'spruce_planks'))
        self.assertTrue(r.steep)
        self.assertIn('deepslate_brick_stairs', self.blocks)
        self.assertFalse(x.weathered)                    # palespire weathers low down only, Mason up the whole wall

    def test_the_tower_is_slender_and_above_the_ridge(self):
        t, r = self.b.tower, self.b.roof
        self.assertEqual(t.place, 'front left')
        self.assertGreater(t.box.top, r.ridge_y)
        self.assertGreaterEqual((t.roof_y + 1) / t.wide, 5)   # at least the castle tower's 5 : 1

    def test_no_greymantle(self):
        for path in ('palespire.theme', os.path.join('store', 'store.mason')):
            with open(os.path.join(STYLE, path)) as f:
                self.assertNotIn('theme: greymantle', f.read())


if __name__ == '__main__':
    unittest.main()
