"""Tests for belfry openings in a spire's drum and the drum's rings and
corners (blockrender/mason/roof.py; `roof: flat, ..., spire, drum 14
tall, 2 thick, belfry openings 2 wide by 8 tall, polished diorite belfry
sills, chiseled stone brick belfry heads, deepslate brick drum corners,
deepslate brick drum foot, polished diorite drum band`): steps 131 and
131b and the ward keep's drum.

    python -m pytest -q tests/test_mason_belfry.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEEP = os.path.join(ROOT, 'scenes', 'greymantle', 'ward-keep')
FIXTURE = os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'keep_tiers.mason')
WARD_KEEP = os.path.join(KEEP, 'keep.mason.yaml')
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.roof import deck_spire_square                     # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = ('site: 1x1 chunks\nbox: 14 wide, 14 deep, 5 tall\nfloor: spruce, 2 thick, stone bricks under the roof\n'
         'roof: flat, stone bricks, parapet, spire, drum 10 tall, 2 thick, ')


def drum(b):
    """(x0, z0, width, the drum's lowest row) of b's drum."""
    x0, z0, d = deck_spire_square(b.box.storey_box(b.box.storeys - 1), b.roof)
    return x0, z0, d, b.roof.ridge_y + 1


class Step131BelfryOpenings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STEPS, 'step131_belfry_openings.mason.yaml'))

    def test_an_opening_in_each_face(self):
        w = self.b.world
        x0, z0, d, y0 = drum(self.b)
        self.assertEqual(d, 10)
        a = (d - 1) // 2                                   # columns 4 and 5 along each face
        for i in (a, a + 1):
            for y in range(y0 + 2, y0 + 8):                # 6 tall, from 2 rows over the foot
                for k in (0, 1):                           # through both blocks
                    self.assertIsNone(w.get(x0 + i, y, z0 + k))
                    self.assertIsNone(w.get(x0 + k, y, z0 + d - 1 - i))
            self.assertEqual(w.get(x0 + i, y0 + 1, z0).name, 'polished_diorite_slab')
            self.assertEqual(w.get(x0 + i, y0 + 8, z0).name, 'chiseled_stone_bricks')
        self.assertIsNotNone(w.get(x0 + a - 1, y0 + 4, z0))   # wall beside it

    def test_the_yaml_says_the_line(self):
        line = compile_text(HOUSE.replace('spire,', 'spire of stone bricks,') + 'belfry openings 2 wide by 6 tall, '
                            'polished diorite belfry sills\n')
        yaml = compile_text('site: 1x1 chunks\nbuildings:\n  - box: 14 wide, 14 deep, 5 tall\n'
                            '    floor: spruce, 2 thick, stone bricks under the roof\n'
                            '    roof: {style: flat, block: stone bricks, parapet: yes, spire: stone bricks, drum: 10, '
                            'drum thick: 2, belfry: 2 wide by 6 tall, belfry sills: polished diorite}\n',
                            src='h.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(yaml.world.items()))

    def test_refused(self):
        for text, words in ((HOUSE + 'belfry openings 2 wide\n', 'wide and tall'),
                            (HOUSE + 'belfry openings 7 wide by 4 tall\n', 'corners'),
                            (HOUSE + 'belfry openings 2 wide by 9 tall\n', 'at most 7'),
                            (HOUSE + 'polished diorite belfry sills\n', 'go with belfry openings'),
                            ('site: 1x1 chunks\nbox: 9 wide, 9 deep, 4 tall\nroof: flat, oak, parapet, spire, '
                             'belfry openings 1 wide by 2 tall\n', 'in a drum')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


class Step131bDrumRings(unittest.TestCase):
    def test_corners_foot_and_band(self):
        b = compile_file(os.path.join(STEPS, 'step131b_drum_rings.mason.yaml'))
        w = b.world
        x0, z0, d, y0 = drum(b)
        y1 = y0 + b.roof.drum - 1
        self.assertEqual(w.get(x0 + 2, y0, z0).name, 'deepslate_bricks')           # the foot
        self.assertEqual(w.get(x0 + 2, y1, z0 + d - 1).name, 'polished_diorite')   # the band
        self.assertEqual(w.get(x0 + d - 1, y0 + 4, z0).name, 'deepslate_bricks')   # a corner
        self.assertEqual(w.get(x0, y1, z0).name, 'polished_diorite')               # the band over it
        self.assertEqual(w.get(x0 + 2, y0 + 4, z0).name, 'stone_bricks')


class KeepBelfry(unittest.TestCase):
    def test_as_the_ward_keep_builds_it(self):
        # the ward keep's drum (keep.mason.yaml): 12 wide from x, z 10 and y 72,
        # its belfry openings 8 tall at 5 and 6 along each face, the pyramid from y 86
        x0, spire_y, belfry_h, pyr_y = 10, 72, 8, 86
        for f in (FIXTURE, WARD_KEEP):
            w = compile_file(f).world
            with self.subTest(os.path.basename(f)):
                for i in (5, 6):
                    for y in range(spire_y + 2, spire_y + 2 + belfry_h):
                        self.assertIsNone(w.get(x0 + i, y, x0))
                    self.assertEqual(w.get(x0 + i, spire_y + 1, x0).name, 'polished_diorite_slab')
                    self.assertEqual(w.get(x0 + i, spire_y + 2 + belfry_h, x0).name, 'chiseled_stone_bricks')
                self.assertEqual(w.get(x0 + 3, spire_y, x0).name, 'deepslate_bricks')
                self.assertEqual(w.get(x0 + 3, pyr_y - 1, x0).name, 'polished_diorite')

if __name__ == '__main__':
    unittest.main()
