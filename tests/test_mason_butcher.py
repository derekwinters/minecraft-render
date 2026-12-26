"""The butcher written in Mason (scenes/greymantle/butcher/butcher.mason):
it keeps the form of the Python butcher (butcher_kit.py), which is not
changed. Both are in the plot frame; Mason's y 0 is the Python's walking
level, Y 93 (K.GROUND).

Shared blocks from the walking level up: 415 of 596 cells (0.70) hold a
block in both, 260 the same block (258 before Greymantle 74 put its west
window at the Python's block).

    python -m pytest -q tests/test_mason_butcher.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'butcher')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import butcher_kit as K                                  # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

G = K.GROUND


class MasonButcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'butcher.mason'))
        cls.s = cls.b.others['smokehouse']

    def test_the_shop(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.X0, K.X1, K.Z0, K.Z1))
        self.assertEqual(x.storey_base(1), K.F_LOFT - G)                       # the loft walking at 98
        self.assertEqual(x.top, K.PLATE_Y - 1 - G)                             # knee walls to y 99
        self.assertEqual(x.cellar_floor, K.F_CELLAR - 1 - G)                   # the cold store's floor, y 88
        self.assertEqual((x.floor, x.upper_floor), ('smooth_stone', 'dark_oak_planks'))
        self.assertEqual(self.b.world.get(K.X0 + 1, K.F_LOFT - 1 - G, K.Z0).name, 'polished_diorite')   # the band

    def test_the_shop_door_window_and_roof(self):
        b = self.b
        self.assertEqual(b.door.at['front'][0], K.DOOR_X)
        self.assertEqual(b.roof.ridge_y, K.RIDGE_Y - G)
        self.assertEqual(b.roof.ridge_along, 'z')
        self.assertEqual(b.world.get(K.X0, K.PLATE_Y - G, 5).name, 'deepslate_tile_stairs')   # eaves on the walls
        self.assertIsNone(b.world.get(K.X0 - 1, K.PLATE_Y - G, 5))            # flush at the sides
        for z in (K.Z0 - 1, K.Z1 + 1):                                          # the verges a block past the gables
            self.assertEqual(b.world.get(5, K.RIDGE_Y - G, z).name, 'deepslate_tile_slab')
        gable = sorted((c[0], c[2]) for c in b.windows.cells if c[1] > b.box.storey_base(1))
        self.assertEqual(gable, [(K.RIDGE_X, K.Z0), (K.RIDGE_X, K.Z1)])

    def test_the_smokehouse_against_the_shop(self):
        s, w = self.s.box, self.b.world
        self.assertEqual((s.x0, s.x1, s.z0, s.z1), (K.HX0, K.HX1, K.Z0, K.Z1))
        self.assertEqual(s.top, K.SMOKE_TOP - G)
        self.assertEqual(self.s.roof.ridge_y, K.HIP_TOP - G)
        self.assertEqual(self.s.door.at['back'][::2], K.BACK_DOOR)
        self.assertIn(w.get(K.X1, 1, 5).name, ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'))   # the shop's
        self.assertEqual(w.get(K.X1, 0, 6).name, 'dark_oak_door')                # the doorway through it

    def test_the_chimney_and_hearth(self):
        c = self.s.chimney
        self.assertEqual((c.top, c.fire[0], c.fire[2]), (K.CHIM_TOP - G, K.FIRE[0], K.FIRE[2]))
        self.assertEqual(sorted({z for _, z in c.cells}), list(range(K.STACK[2], K.STACK[3] + 1)))   # the breast z 6..8
        self.assertEqual({x for x, _ in c.cells}, {K.STACK[1]})                                     # on x 13

    def test_the_lane_and_path(self):
        yd, w = self.b.yard, self.b.world
        self.assertEqual(yd.lane, K.BORDER)
        self.assertEqual(w.get(0, -1, 0).name, 'gravel')
        self.assertEqual(sorted(yd.paths), [(K.DOOR_X, z) for z in range(K.USABLE[0], K.Z0)])


if __name__ == '__main__':
    unittest.main()
