"""The ward keep written in Mason (scenes/greymantle/ward-keep/keep.mason):
it keeps the tiers of the Python keep (keep_concept.py), which is not
changed. Both are in the keep's plot frame, y 0 the ground walking level.

Shared blocks from the walking level up: 15597 of 16259 cells (0.96) hold a
block in both, 9938 the same block (15404 of 16588, 0.93, 9786 the same,
before step 133's frontispiece for the gatehouse and step 134's open
slits in the base tier, all 288 of the Python's slit cells; 15132 of
16580, 0.91, 9527 the same,
with steps 129 to 132 but before Greymantle 74 put its Gothic pairs at the
Python's blocks and rows; 15136 of 19926, 0.76, 9331 the same, with the
pairs but before step 129's recessed panels and 129b's base course 2
high, 131's belfry openings, 131b's drum rings and 132's set-back bands;
8935 the same before step 132's bands
at every set-back; 15132 of 16708, 8783 the same, before
step 131's belfry openings and 131b's drum rings and corners; 14632 of 19910, 0.73, 9025 the same,
before step 129's recessed panels and step 129b's base course 2 high: the
panels' own weathering differs from the Python's; 14608 cells, 8994 the same, before
step 128's corner pinnacles; 14588 cells, 8974 the same, before
step 127's iron and beacons; 14148 of 19846, 0.71, 8676 the same,
before step 125's drum 2 thick; 13988 of 19898, 0.70, 8416 the same,
before step 124's spire in stages; 13404 cells, 7832 the same, before
step 115's solid spire; before step 109's walls 3 thick: 7500
of 19442, 0.39, and 3844 the same; before step 111's polished diorite
coping on the walks: 13176 cells, 7616 the same).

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

    def test_the_spire_on_its_drum(self):
        b, r = self.b, self.b.roof
        x0 = K.X0 + K.SPIRE_INSET                                        # the drum: x, z 10..21
        x1 = x0 + K.SPIRE_W - 1
        self.assertEqual(r.drum, K.SPIRE_DRUM)
        for y in range(K.SPIRE_Y, K.PYR_Y):                              # its rows, y 72..85
            self.assertTrue(b.world.get(x0, y, x0).name.endswith(('stone_bricks', 'deepslate_bricks', 'diorite')))
            self.assertTrue(b.world.get(x1, y, x1).name.endswith(('stone_bricks', 'deepslate_bricks', 'diorite')))
        self.assertIsNone(b.world.get(x0 + 2, K.SPIRE_Y + 3, x0 + 2))    # hollow
        self.assertIsNone(b.world.get(x0 - 1, K.SPIRE_Y, x0))            # the walk round it
        self.assertTrue(b.world.get(x0, K.PYR_Y + 1, x0).name.startswith('deepslate_tile'))   # the pyramid from y 86
        self.assertEqual(r.spire_top, K.IRON_Y - 1)                      # in stages (step 124): its top under the iron layer
        for k in range(K.PYR_RINGS):                                     # each ring PYR_STEEP rows, a block in
            y = K.PYR_Y + k * K.PYR_STEEP
            xs = [c[0] for c in b.world.blocks if c[1] == y]
            self.assertEqual((min(xs), max(xs)), (x0 + k, x1 - k), y)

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
            self.assertEqual(b.world.get(lo.x0 + 1, y + 1, lo.z0).name, 'polished_diorite_slab')   # the gap after it, coped
            self.assertEqual(b.world.get(lo.x0 + 2, y + 2, lo.z0).name, 'polished_diorite_slab')   # and the next merlon
            self.assertTrue(b.world.get(lo.x0, y + 2, lo.z0).name.endswith('stone_bricks'))       # the corner a pinnacle
            self.assertEqual([b.world.get(lo.x0, y + i, lo.z0).name for i in (3, 4)],             # (step 128)
                             ['polished_diorite', 'lantern'])

    def test_the_top(self):
        r = self.b.roof
        self.assertEqual((r.style, r.parapet, r.crenellated), ('flat', True, True))
        self.assertEqual(r.ridge_y, K.SPIRE_Y - 1)                # the top deck's row, y 71

    def test_the_windows(self):
        w = self.b.windows
        self.assertEqual((w.wide, w.tall, w.arched), (K.WIN_W, K.WIN_REACH, True))


class MasonKeepSlits(unittest.TestCase):
    def test_the_base_slits_at_the_pythons_cells(self):
        """Every cell the Python keep's base-tier arrow slits open is open in
        Mason too (SLIT_COLS x SLIT_YS on each face, SLIT_H tall)."""
        def filled(w):
            return {k for k in w.blocks if k[1] >= 0}
        with_slits = filled(K.build(shadows=True, context=False)[0])
        ys, K.SLIT_YS = K.SLIT_YS, ()
        try:
            without = filled(K.build(shadows=True, context=False)[0])
        finally:
            K.SLIT_YS = ys
        slit = without - with_slits
        self.assertEqual(len(slit), 4 * len(K.SLIT_COLS) * len(ys) * K.SLIT_H * (K.WALL_T - 1))
        self.assertEqual(slit & filled(compile_file(os.path.join(KEEP, 'keep.mason')).world), set())


class MasonKeepWalls(unittest.TestCase):
    def test_the_walls_three_thick(self):
        b = compile_file(os.path.join(KEEP, 'keep.mason'))
        x, w = b.box, b.world
        self.assertEqual(x.wall_thick, K.WALL_T)
        for k in range(K.WALL_T):                       # the left wall at mid-depth, the ground storey, in the
            self.assertIsNotNone(w.get(x.x0 + k, 1, x.z0 + 11))   # base course under the recessed panel
        self.assertIsNone(w.get(x.x0 + K.WALL_T, 5, x.z0 + 11))
        self.assertIsNone(w.get(x.x0, 5, x.z0 + 11))    # the panel recessed 1 (step 129)
        for k in range(1, K.WALL_T):
            self.assertIsNotNone(w.get(x.x0 + k, 5, x.z0 + 11))


if __name__ == '__main__':
    unittest.main()
