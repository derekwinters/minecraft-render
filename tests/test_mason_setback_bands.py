"""Tests for bands at every set-back (blockrender/mason/walls.py; `walls:
..., polished diorite then deepslate brick band at every set-back, with a
plinth`): step 132 and the ward keep's string courses and deck edges.

    python -m pytest -q tests/test_mason_setback_bands.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEEP = os.path.join(ROOT, 'scenes', 'greymantle', 'ward-keep')
sys.path.insert(0, ROOT)
sys.path.insert(0, KEEP)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.walls import setback_floors                     # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
TIERS = 'site: 1x1 chunks\nbox: 13 wide, 13 deep, 4 tall\nstoreys: 2, set back 2 every storey\nfloor: oak, 2 thick\n'


class Step132BandsAtEverySetBack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STEPS, 'step132_bands_at_every_set_back.mason.yaml'))

    def test_each_set_back_and_the_floor_under_the_roof(self):
        w, x = self.b.world, self.b.box
        self.assertEqual(setback_floors(x), [1, 2, 3])
        for i in (1, 2, 3):
            b, floor = x.storey_box(i - 1), x.storey_base(i) - x.thick
            self.assertEqual(w.get(b.x0 + 1, floor, b.z0).name, 'polished_diorite')
            self.assertEqual(w.get(b.x0 + 1, floor + 1, b.z0).name, 'deepslate_bricks')
            self.assertEqual(w.get(b.x1, floor, b.z0 + 5).name, 'polished_diorite')   # round every face
            if i < 3:                                       # the plinth round the tier above
                up = x.storey_box(i)
                self.assertEqual(w.get(up.x0 + 1, x.storey_base(i), up.z0).name, 'deepslate_bricks')
        self.assertNotEqual(w.get(x.x0 + 1, x.base + 2, x.z0).name, 'polished_diorite')
        self.assertNotEqual(w.get(x.x0 + 1, x.storey_base(1) - 2, x.z0 + 1).name, 'polished_diorite')   # the face alone

    def test_the_line_and_yaml_agree(self):
        line = compile_text(TIERS + 'walls: stone bricks, polished diorite then deepslate brick band at every '
                                    'set-back, with a plinth\n')
        yaml = compile_text('site: 1x1 chunks\nbuildings:\n  - box: 13 wide, 13 deep, 4 tall\n'
                            '    storeys: 2, set back 2 every storey\n    floor: oak, 2 thick\n'
                            '    walls: {block: stone bricks, set-back bands: [polished diorite, deepslate bricks], '
                            'plinth: yes}\n', src='h.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(yaml.world.items()))

    def test_refused(self):
        for text, words in (('site: 1x1 chunks\nbox: 9 wide, 9 deep, 4 tall\nwalls: stone bricks, polished diorite '
                             'band at every set-back\n', 'no set-back'),
                            (TIERS + 'walls: stone bricks, with a plinth\n', 'plinth goes with'),
                            (TIERS + 'walls: stone bricks, polished diorite band at every set-back, deepslate brick '
                                     'band at the upper floor\n', 'one band')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


class KeepBands(unittest.TestCase):
    def test_as_tier_builds_them(self):
        import keep_concept as K
        b = compile_file(os.path.join(KEEP, 'keep.mason'))
        w = b.world
        for k in range(K.TIERS):
            x0, x1, z0, z1, y0, y1 = K.tier_box(k)
            self.assertEqual(w.get(x0 + 1, y1 - 1, z0).name, 'polished_diorite')     # the string course
            self.assertEqual(w.get(x0 + 1, y1, z0).name, 'deepslate_bricks')         # the deck edge
            if k:
                self.assertEqual(w.get(x0 + 1, y0, z0).name, 'deepslate_bricks')     # the plinth on the walk


if __name__ == '__main__':
    unittest.main()
