"""Tests for a drum more than a block thick (blockrender/mason/roof.py;
`roof: flat, ..., spire of deepslate tiles, drum 4 tall, 2 thick`): step
125 and the ward keep's drum.

    python -m pytest -q tests/test_mason_drum.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.roof import deck_spire_square                   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nbox: 11 wide, 11 deep, 4 tall\nwalls: stone bricks\n'


class Step125DrumTwoThick(unittest.TestCase):
    def test_two_rings_and_a_room_inside(self):
        b = compile_file(os.path.join(STEPS, 'step125_drum_two_thick.mason.yaml'))
        r, w = b.roof, b.world
        self.assertEqual(r.drum_thick, 2)
        x0, z0, d = deck_spire_square(b.box.storey_box(b.box.storeys - 1), r)
        y = r.ridge_y + 2
        self.assertEqual([bool(w.get(x0 + k, y, z0 + 3)) for k in range(d)],
                         [True, True, False, False, False, True, True])

    def test_one_thick_unless_said(self):
        b = compile_text(HOUSE + 'roof: flat, oak, parapet, spire, drum 3 tall\n')
        self.assertEqual(b.roof.drum_thick, 1)

    def test_refused(self):
        for line, words in (('roof: flat, oak, parapet, spire, 2 thick', 'only a drum'),
                            ('roof: flat, oak, parapet, spire, drum 3 tall, 4 thick', '1 to 3'),
                            ('roof: flat, oak, parapet, spire, drum 3 tall, 3 thick', 'no room inside')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE + line + '\n')


class KeepDrum(unittest.TestCase):
    def test_the_keeps_drum_two_thick(self):
        b = compile_file(os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'keep_tiers.mason'))
        row = [(x, z) for (x, y, z) in b.world.blocks if y == 78]
        self.assertEqual(len(row), 12 * 12 - 8 * 8 - 4 * 2 * 2)   # SPIRE_W 12, the walls 2 thick, less the belfry
                                                               # openings 2 wide through both (step 131)
