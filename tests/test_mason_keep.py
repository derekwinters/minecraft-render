"""The ward keep in Mason (scenes/greymantle/ward-keep/keep.mason.yaml) and
its 75-block variant (keep75.variant.toml): the tiers set back, the storeys,
the keep gate, the beacon spire and the export's place in the world.

    python -m pytest -q tests/test_mason_keep.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason import variant as V              # noqa: E402

KEEP = os.path.join(ROOT, 'scenes', 'greymantle', 'ward-keep')
FILE = os.path.join(KEEP, 'keep.mason.yaml')
K75 = os.path.join(KEEP, 'keep75.variant.toml')


def name(w, x, y, z):
    blk = w.get(x, y, z)
    return blk.name if blk else None


class WardKeep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.k = cls.b.keep
        cls.w = cls.b.world

    def test_the_tiers_set_back(self):
        self.assertEqual(self.k['tiers'], [(4, 27, 4, 27, 0, 23), (6, 25, 6, 25, 24, 47), (8, 23, 8, 23, 48, 71)])
        for x0, x1, z0, z1, y0, y1 in self.k['tiers']:
            self.assertEqual(name(self.w, x0 + 1, y1 - 1, z0), 'polished_diorite')   # the string course
            self.assertEqual(name(self.w, x0 + 1, y1, z0), 'deepslate_bricks')       # the deck edge

    def test_the_storeys(self):
        for y in (12, 36, 60):                                  # the storey floors over slabs 2 thick
            self.assertEqual(name(self.w, 16, y - 1, 20), 'spruce_planks')
        self.assertIsNone(self.w.get(16, 5, 20))                # ten clear rows inside
        for d in range(3):                                      # the shell 3 thick at the back's pilaster
            self.assertIsNotNone(self.w.get(5, 5, 27 - d))
        self.assertIsNone(self.w.get(16, 5, 27))                # its panel recessed 1
        self.assertIsNotNone(self.w.get(16, 5, 26))
        self.assertIsNone(self.w.get(16, 5, 24))

    def test_the_gate(self):
        g = self.k['gate']
        self.assertEqual((g['gate'], g['passage']), ((10, 21), (14, 17)))
        self.assertEqual(name(self.w, 15, 2, 5), 'iron_bars')   # the portcullis 1 in from the face
        self.assertEqual(name(self.w, 15, 0, 7), 'dark_oak_door')   # the doors 3 in
        self.assertEqual(name(self.w, 15, -1, 1), 'dirt_path')  # the path across the ring

    def test_the_base_slits(self):
        for y in (6, 12, 18):
            for d in range(1, 3):
                self.assertIsNone(self.w.get(27 - d, y, 8))     # through the right wall's panel at 4 from its left
        self.assertIsNotNone(self.w.get(26, 5, 8))

    def test_the_spire_and_beacons(self):
        s = self.k['spire']
        self.assertEqual((s['drum'], s['base'], s['pyramid'], s['iron'], s['beacon']),
                         ((10, 21, 10, 21), 72, 86, 98, 99))
        self.assertEqual(self.k['top'], 99)                     # 100 blocks to the top
        for x in (15, 16):
            self.assertEqual(name(self.w, x, 99, 15), 'beacon')
            self.assertEqual(name(self.w, x, 98, 15), 'iron_block')
        self.assertIsNone(self.w.get(15, 76, 10))               # a belfry opening at 5 along the front


class NewelStairs(unittest.TestCase):
    """keep: newel stairs, stair railing: a stair round a newel in each
    tier's back-left corner, the way crossing to the next tier's ring 2 in
    along the diagonal, from the ground floor to the spire drum's floor."""

    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.st = cls.b.keep['stairs']
        cls.w = cls.b.world

    def test_one_tread_a_row_from_the_ground_to_the_spire_floor(self):
        tr = self.st['treads']
        self.assertEqual([y for _, y, _, _ in tr], list(range(72)))
        for (x0, _, z0, _), (x1, _, z1, _) in zip(tr, tr[1:]):
            self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)    # each tread beside the last
        for x, y, z, f in tr:
            self.assertEqual(name(self.w, x, y, z), 'spruce_stairs')
            for h in (1, 2, 3):                                 # 3 clear rows over every tread
                self.assertIsNone(self.w.get(x, y + h, z), (x, y, z, h))

    def test_a_way_off_at_every_floor(self):
        self.assertEqual(sorted(self.st['exits']), [12, 24, 36, 48, 60, 72])
        for F, (x, z) in self.st['exits'].items():
            self.assertIsNotNone(self.w.get(x, F - 1, z))       # a floor under it
            self.assertIsNone(self.w.get(x, F, z))
            self.assertIsNone(self.w.get(x, F + 1, z))
        self.assertEqual(self.st['exits'][72], (12, 16))        # in the spire drum

    def test_the_newels_step_in_with_the_tiers(self):
        self.assertEqual([(x, z) for x, z, _, _ in self.st['newels']], [(8, 23), (10, 21), (12, 19)])

    def test_railings_round_the_stairwells(self):
        self.assertIn((10, 12, 23), self.st['rails'])
        for x, y, z in self.st['rails']:
            self.assertEqual(name(self.w, x, y, z), 'spruce_fence')

    def test_cut_inside_the_walls_only(self):
        for x, y, z in self.st['cut']:
            t = min(y // 24, 2)
            self.assertTrue(7 + 2 * t <= x <= 24 - 2 * t and 7 + 2 * t <= z <= 24 - 2 * t, (x, y, z))

    def test_another_corner(self):
        import tempfile
        text = open(FILE).read().replace('corner: back left', 'corner: front right')
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'keep.mason.yaml')
            open(p, 'w').write(text)
            st = compile_file(p).keep['stairs']
        self.assertEqual([(x, z) for x, z, _, _ in st['newels']], [(23, 8), (21, 10), (19, 12)])
        self.assertEqual(len(st['treads']), 72)

    def test_a_railing_needs_the_stairs(self):
        import tempfile
        from blockrender.mason.reading import MasonError
        text = ''.join(ln for ln in open(FILE).read().splitlines(True) if 'newel stairs:' not in ln)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'keep.mason.yaml')
            open(p, 'w').write(text)
            with self.assertRaises(MasonError):
                compile_file(p)


class WardKeep75(unittest.TestCase):
    def test_two_tiers_under_a_bigger_spire(self):
        b = V.compile_variant(K75)
        self.assertEqual(len(b.keep['tiers']), 2)
        s = b.keep['spire']
        self.assertEqual((s['drum'], s['base'], s['pyramid'], s['rings'], s['beacon']),
                         ((8, 23, 8, 23), 48, 61, 6, 74))
        self.assertEqual(b.keep['top'], 74)                     # 75 blocks to the top
        self.assertIsNone(b.keep['stairs'])                     # its keep line says no stairs


class Export(unittest.TestCase):
    def test_the_plot_frame_at_world_y(self):
        from blockrender.mason.load import settings
        s = settings(FILE)
        self.assertEqual(tuple(s.placement['offset']), (0, 93, 0))
        self.assertFalse(s.placement['earth'])
        self.assertEqual(s.placement['folder'], 'ward_keep_3d')


if __name__ == '__main__':
    unittest.main()
