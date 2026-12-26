"""The ward keep written in Mason (scenes/greymantle/ward-keep/keep.mason):
it keeps the tiers of the Python keep (keep_concept.py), which is not
changed. Both are in the keep's plot frame, y 0 the ground walking level.

    python -m pytest -q tests/test_mason_keep.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEEP = os.path.join(ROOT, 'scenes', 'greymantle', 'ward-keep')
sys.path.insert(0, ROOT)
sys.path.insert(0, KEEP)

import keep_concept as K                                 # noqa: E402
from blockrender.mason import compile_file              # noqa: E402


class MasonKeep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KEEP, 'keep.mason'))

    def test_the_plot_and_base(self):
        x, s = self.b.box, self.b.site
        self.assertEqual((s.width, s.depth), (K.PLOT, K.PLOT))
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.X0, K.X0 + K.BASE - 1, K.X0, K.X0 + K.BASE - 1))

    def test_the_tiers(self):
        x = self.b.box
        self.assertEqual(x.storeys, K.TIERS * K.STOREYS_PER_TIER)
        self.assertEqual((x.setback, x.setback_every), (K.SETBACK_STEP, K.STOREYS_PER_TIER))
        for k in range(K.TIERS):
            t = x.storey_box(k * K.STOREYS_PER_TIER)
            x0, x1, z0, z1, y0, _ = K.tier_box(k)
            self.assertEqual((t.x0, t.x1, t.z0, t.z1, x.storey_base(k * K.STOREYS_PER_TIER)), (x0, x1, z0, z1, y0))

    def test_the_storeys_walk_at_the_python_floors(self):
        x = self.b.box
        floors = [y for k in range(K.TIERS) for y in K.storey_floors(k)]
        self.assertEqual([x.storey_base(i) for i in range(x.storeys)], floors)   # 0, 12, 24, 36, 48, 60

    def test_the_walks_on_the_decks(self):
        b, x = self.b, self.b.box
        for k in (1, 2):
            lo = x.storey_box(k * K.STOREYS_PER_TIER - 1)
            y = K.tier_box(k)[4]                                  # the walking level on the deck
            self.assertEqual(b.world.get(lo.x0 + 1, y - 1, lo.z0 + 1).name, 'spruce_planks')   # the deck
            self.assertIsNotNone(b.world.get(lo.x0, y, lo.z0))                  # the parapet
            self.assertIsNotNone(b.world.get(lo.x0, y + 1, lo.z0))              # a corner merlon, as parapet_ring's
            self.assertIsNone(b.world.get(lo.x0 + 1, y + 1, lo.z0))             # the gap after it

    def test_the_top(self):
        r = self.b.roof
        self.assertEqual((r.style, r.parapet, r.crenellated), ('flat', True, True))
        self.assertEqual(r.ridge_y, K.SPIRE_Y - 1)                # the top deck's row, y 71

    def test_the_windows(self):
        w = self.b.windows
        self.assertEqual((w.wide, w.tall, w.arched), (K.WIN_W, K.WIN_REACH, True))


if __name__ == '__main__':
    unittest.main()
