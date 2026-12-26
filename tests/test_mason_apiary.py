"""The apiary written in Mason (scenes/greymantle/apiary/apiary.mason): it
keeps the form of the Python apiary (apiary.py), which is not changed.

    python -m pytest -q tests/test_mason_apiary.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'apiary')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import apiary as K                                       # noqa: E402
from blockrender.mason import compile_file              # noqa: E402


class MasonApiary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'apiary.mason'))

    def test_the_shelter_on_posts(self):
        x, w = self.b.box, self.b.world
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (*K.POST_X, *K.POST_Z))
        self.assertEqual(x.open, ('front', 'back', 'left', 'right'))
        for px in K.POST_X:
            for pz in K.POST_Z:
                self.assertEqual(w.get(px, 0, pz).name, K.ROLES['pier'])             # the pier, PIER_H 1
                self.assertEqual({w.get(px, y, pz).name for y in range(K.PIER_H, K.BEAM_Y)}, {K.ROLES['post']})
        ring = [(px, pz) for px in range(K.POST_X[0], K.POST_X[1] + 1) for pz in range(K.POST_Z[0], K.POST_Z[1] + 1)
                if px in K.POST_X or pz in K.POST_Z]
        self.assertEqual({w.get(px, K.BEAM_Y, pz).name for px, pz in ring}, {'dark_oak_log'})   # the beam ring, over the posts
        self.assertIsNone(w.get(K.MID, 1, K.POST_Z[0]))                      # open

    def test_the_low_gable(self):
        w, r = self.b.world, self.b.roof
        self.assertEqual(r.ridge_y, K.RIDGE_Y)
        self.assertEqual(w.get(K.MID, K.EAVE_Y, K.ROOF_Z[0]).name, 'deepslate_tile_stairs')   # on the beams
        self.assertIsNone(w.get(K.MID, K.EAVE_Y, K.ROOF_Z[0] - 1))                           # no overhang
        self.assertIsNone(w.get(K.ROOF_X[0] - 1, K.EAVE_Y, K.ROOF_Z[0]))

    def test_the_lean_to(self):
        o, w = self.b.others['lean-to'], self.b.world
        x0, x1, z0, z1 = K.LEANTO
        s = o.box
        self.assertEqual((s.x0, s.x1, s.z0, s.z1, s.open), (x0, x1, z0, z1, ('front',)))
        for z in range(z0, z1 + 1):                                          # its roof rows, high at the front
            self.assertEqual(w.get(x0 + 2, K.leanto_roof_y(z), z).name.removesuffix('_slab').removesuffix('_stairs'),
                             'spruce')
        self.assertEqual(w.get(x0 + 2, 0, z1).name.removeprefix('mossy_'), 'cobblestone')   # the back wall's foot
        self.assertIsNone(w.get(x0 + 2, 1, z0))                              # the open front

    def test_the_fence_meets_the_lean_to(self):
        y = self.b.yard
        mine = set(y.ring) | set(y.gap)
        self.assertEqual(mine, set(K.fence_cells()))
        self.assertEqual(y.gap, [(K.GATE_X, K.FENCE_Z[0])])                  # x 7, off the shelter's middle
        self.assertEqual({x for x, _ in y.paths}, {K.GATE_X})                # the path in through it
        self.assertEqual(y.fence_block, 'spruce_fence')
        self.assertEqual(y.lane, K.LANE)


if __name__ == '__main__':
    unittest.main()
