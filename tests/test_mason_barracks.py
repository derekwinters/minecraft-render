"""The barracks written in Mason (scenes/greymantle/barracks/barracks.mason):
the form of the Python barracks (barracks/barracks_kit.py), which is not
changed.

Shared blocks in the plot frame from the lane's walking level up (Mason's
y 0 is the Python's GROUND, Y 93): 2407 of 3024 cells (0.80) hold a block
in both, 1199 the same block. Its three tiers, the battered base's course
of stairs, the outside stairs and the doors onto terrace 1 land cell for
cell; not written: the kit block's 2-thick walls, iron bands and straps
(Mason puts windows in it), the slits' lintels, the portal, the banners,
the ladder and the rooms.

    python -m pytest -q tests/test_mason_barracks.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'barracks')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import barracks_kit as K                                 # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

G = K.GROUND


class MasonBarracks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'barracks.mason'))
        cls.py, _ = K.build()

    def test_the_tiers(self):
        x = self.b.box
        self.assertEqual([(s.x0, s.x1, s.z0, s.z1) for s in map(x.storey_box, range(3))],
                         [K.TIER1, K.TIER2, K.KIT])
        self.assertEqual([x.storey_base(i) + G for i in (1, 2)], [K.F1, K.F2])
        self.assertEqual(x.top + G, K.LID + 1)                                   # the watch platform's floor

    def test_the_outside_stairs(self):
        mine = {c for c in self.b.stairs.cells if self.b.world.get(*c).name.endswith('_stairs')}
        self.assertEqual(mine, {(x, y - G, z) for x, y, z, _ in K.ext_treads()})
        for x in (K.TIER2[0], K.TIER2[1]):                                        # the doors onto terrace 1
            self.assertEqual(self.b.world.get(x, K.F1 - G, K.TERRACE_DOOR_Z).name,
                             self.py.get(x, K.F1, K.TERRACE_DOOR_Z).name)

    def test_the_battered_base(self):
        mine = {(x, z) for (x, y, z), v in self.b.world.items() if y == 2 and v.name == 'deepslate_brick_stairs'}
        python = {(x, z) for (x, y, z), v in self.py.items() if y == G + 2 and v.name == 'deepslate_brick_stairs'}
        self.assertGreater(len(mine & python) / len(python), 0.95)

    def test_shared_cells(self):
        a = {(x, y - G, z) for (x, y, z), v in self.py.items() if y >= G}
        m = {k for k, v in self.b.world.items() if k[1] >= 0}
        self.assertGreater(len(a & m) / len(a | m), 0.75)


if __name__ == '__main__':
    unittest.main()
