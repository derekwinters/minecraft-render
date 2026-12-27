"""The Palespire tower hall written in Mason (scenes/palespire/tower_hall/tower_hall.mason) in the
palespire theme (scenes/palespire/palespire.theme).

    python -m unittest tests/test_palespire_tower_hall.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'palespire')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402


class PalespireTowerHall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'tower_hall', 'tower_hall.mason'))
        cls.blocks = {blk.name for _, blk in cls.b.world.items()}

    def test_the_hall(self):
        x = self.b.box
        self.assertEqual((x.width, x.depth, x.storeys), (7, 9, 1))    # USER: one storey and a tower; 7 x 9 after "Try a smaller box"
        self.assertEqual(x.height, 5)                    # USER: 4 rows of air and a ceiling on row 5; no ceiling in Mason yet (#204)
        self.assertEqual(x.top - x.base + 1, 5)          # 5 rows of wall over the floor, all air inside
        cx, cz = (x.x0 + x.x1) // 2, (x.z0 + x.z1) // 2
        self.assertEqual(self.b.world.get(cx, x.base - 1, cz).name, 'spruce_planks')
        for y in range(x.base, x.top + 1):
            self.assertIsNone(self.b.world.get(cx, y, cz))
        self.assertEqual(sorted(self.b.door.at), ['back', 'front'])
        self.assertFalse(self.b.stairs.cells if self.b.stairs else None)   # one storey: no stairs
        self.assertEqual(self.b.roof.ridge_y, 8)          # the shallow ridge, one row up with the walls

    def test_the_palespire_blocks(self):
        x, r = self.b.box, self.b.roof
        self.assertEqual((x.walls, x.foot, x.floor), ('stone', 'stone_bricks', 'spruce_planks'))
        self.assertFalse(r.steep)                       # USER: "more shallow roof pitch": the tower hall turns the theme's steep off
        self.assertIn('deepslate_brick_stairs', self.blocks)
        self.assertFalse(x.weathered)                    # palespire weathers low down only, Mason up the whole wall

    def test_the_tower_is_two_storeys_and_above_the_ridge(self):
        t, r = self.b.tower, self.b.roof
        self.assertEqual(t.place, 'front left')
        self.assertEqual((t.wide, t.storeys), (3, 2))          # USER: "Try 2 storey tower not 3"
        self.assertGreater(t.box.top, r.ridge_y)               # its walls still rise above the ridge
        top = max(y for (_, y, _), _ in self.b.world.items())
        self.assertEqual(t.roof_y, top)                        # the tower roof is the hall's highest point

    def test_no_greymantle(self):
        for path in ('palespire.theme', os.path.join('tower_hall', 'tower_hall.mason')):
            with open(os.path.join(STYLE, path)) as f:
                self.assertNotIn('theme: greymantle', f.read())


if __name__ == '__main__':
    unittest.main()
