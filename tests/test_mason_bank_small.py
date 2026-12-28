"""The small bank written in Mason (scenes/greymantle/bank/bank_small.mason):
it keeps the massing of the Python small bank (bank_small_kit.py, its sizes
the constants at its top), which is not changed. Both are in the plot's
frame; Mason's y 0 is the Python's walking level Y 93.

Shared blocks from the walking level up: 1845 of 2033 cells (0.91) hold a
block in both, 1221 the same block (1193 the same before Greymantle 74
put its barred windows at the Python's rows and its towers' slits; 1780 cells and 1163 the same before
step 115's solid towers; 983 before step 107b's quoins every
other row on the towers' corners, 1111 before step 108's column bases,
capitals, cornice and entablature band; 1740 cells and 1123 the same
before step 111's stone brick copings on the parapet and the merlons).

    python -m pytest -q tests/test_mason_bank_small.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BANK = os.path.join(ROOT, 'scenes', 'greymantle', 'bank')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'greymantle'))
sys.path.insert(0, BANK)

import bank_small_kit as K                              # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

G = K.GROUND                                            # Y 93: Mason's y 0


class MasonSmallBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(BANK, 'bank_small.mason'))

    def test_the_body_and_its_storeys(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.X0, K.X1, K.Z0, K.Z1))
        self.assertEqual([x.storey_base(i) + G for i in range(x.storeys)], [K.F0, K.F1, K.F2])
        self.assertEqual((x.thick, x.top + G), (K.SLAB, K.ROOF - 1))          # the roof slab's top row, Y 111
        self.assertEqual(self.b.plinth.block, 'deepslate_bricks')               # the podium's plinth role
        self.assertEqual(self.b.roof.ridge_y + G, K.ROOF - 1)                   # the deck: the roof slab's top row (#222)
        w = self.b.world
        self.assertTrue(w.get(x.x0 + 4, K.ROOF - G, x.z0).name.endswith('stone_bricks'))   # the parapet, Y 112
        self.assertIsNone(w.get(x.x0 + 4, K.ROOF - G, x.z0 + 4))                 # walked on, nothing laid over it

    def test_the_corner_towers_standing_out(self):
        t = self.b.tower
        self.assertTrue(t.out and t.crenellated)
        self.assertEqual(sorted((k.x0, k.z0) for k in t.boxes), sorted(K.TOWERS))
        self.assertEqual({(k.width, k.depth) for k in t.boxes}, {(K.TOWER, K.TOWER)})
        self.assertEqual(t.footprint(self.b.box), K.tower_cells())
        k = t.boxes[0]
        self.assertEqual(k.base + G, K.F0)                                      # from the podium
        self.assertEqual(k.top + G, K.TOWER_TOP)                                # the masonry to Y 116 (23 tall, #223)
        self.assertEqual(t.roof_y + G, K.TOWER_TOP + 1)                         # the corner merlons, Y 117
        self.assertEqual(t.tall, K.TOWER_TOP - K.F0 + 1)

    def test_the_bands_at_every_floor(self):
        x, w, k = self.b.box, self.b.world, self.b.tower.boxes[0]
        self.assertEqual((x.band, x.band_every, x.band_high), ('deepslate_bricks', True, 1))
        for y in (K.F1 - K.SLAB, K.F2 - K.SLAB, K.ROOF - K.SLAB):               # Y 98, 104, 110 (#224)
            self.assertEqual(w.get(x.x0 + 4, y - G, x.z0).name, 'deepslate_bricks', y)
            self.assertEqual(w.get(k.x0, y - G, k.z0 + 1).name, 'deepslate_bricks', y)   # round the towers

    def test_the_portico(self):
        p, w = self.b.patio, self.b.world
        self.assertEqual((p.x0, p.x1, p.z0), (K.COLUMNS[0], K.COLUMNS[1], K.COL_Z))   # x 6..9 at z 2 (#155)
        self.assertEqual(p.posts, [(x, K.COL_Z) for x in K.COLUMNS])
        for x in K.COLUMNS:                                                      # the shafts Y 94..102
            for y in range(K.F0, K.CAPITAL_Y):
                self.assertEqual(w.get(x, y - G, K.COL_Z).name, 'polished_diorite', y)
        self.assertEqual(p.roof_y[0] + G, K.ENTABLATURE_Y)                       # level with the vault floor, Y 104
        self.assertEqual({w.get(x, K.ENTABLATURE_Y + 1 - G, K.COL_Z).name for x in range(p.x0, p.x1 + 1)},
                         {'stone_bricks'})
        self.assertEqual({(x, y + G) for x, y, z in self.b.steps}, {(x, K.GROUND) for x in K.DOOR_X})   # on its row

    def test_the_door_and_windows(self):
        b = self.b
        self.assertEqual(sorted({c[0] for c in b.door.cells}), list(K.DOOR_X))
        sides = {(c[0], c[2]) for c in b.windows.cells if c[0] == K.X0}
        self.assertEqual({z for _, z in sides}, {7, 8})                         # the side pairs, z 7..8
        self.assertEqual({c[1] + G for c in b.windows.cells if c[1] < b.box.storey_base(1)}, {K.F0 + 1})


if __name__ == '__main__':
    unittest.main()
