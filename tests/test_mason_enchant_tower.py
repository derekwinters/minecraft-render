"""The enchanting bell tower written in Mason (scenes/greymantle/enchant_tower.mason):
it keeps the form of the Python tower (enchant_tower_spec.py, castlekit's
`enchant` building in the v10 ward), which is not changed. Both are in
the plot's frame; Mason's y 0 is the Python's walking level.

Shared blocks from the walking level up: 1623 of 1860 cells (0.87) hold a
block in both, 607 the same block (1620 cells, 604 the same, before step
127's finial; 1526 of 1924, 0.79, 457 the same, before step 124's spire
in stages).

    python -m pytest -q tests/test_mason_enchant_tower.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GM = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, GM)

from blockrender.mason import compile_file              # noqa: E402


class MasonEnchantingTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import mason_compare as M                     # scenes/greymantle: the comparison's Python world
        cls.b = compile_file(os.path.join(GM, 'enchant_tower.mason'))
        cls.py = M.enchant_tower()

    def test_the_octagon_where_the_pythons_stands(self):
        x = self.b.box
        self.assertEqual((x.shape, x.x0, x.x1, x.z0, x.z1), ('octagon', 2, 12, 3, 13))   # local 'octagon'
        for y in (2, 8, 14):                                                 # the same wall cells
            mine = {(a, c) for (a, yy, c) in self.b.world.blocks if yy == y}
            theirs = {(a, c) for (a, yy, c) in self.py.blocks if yy == y}
            self.assertGreater(len(mine & theirs) / len(mine | theirs), 0.75, y)

    def test_storeys_floors_and_the_top(self):
        x = self.b.box
        self.assertEqual([x.storey_base(i) for i in range(4)], [0, 6, 12, 18])   # the Python's levels
        self.assertEqual((x.height_of(3), x.top), (5, 24))                   # the enchanting room y 18..22, deck to 24
        self.assertEqual(self.b.world.get(7, 0, 3).name, 'dark_oak_door')     # its door at x 7, z 3

    def test_cells_in_common(self):
        a = {k for k, v in self.py.items() if k[1] >= 0}
        b = {k for k, v in self.b.world.items() if k[1] >= 0}
        self.assertGreater(len(a & b) / len(a | b), 0.78)


if __name__ == '__main__':
    unittest.main()
