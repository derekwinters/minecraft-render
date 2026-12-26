"""Tests for a roof on a flat roof's deck (blockrender/mason/roof.py;
`roof: flat, ..., parapet ..., hip of deepslate tiles`): step 126 and the
greymantle gatehouse.

    python -m pytest -q tests/test_mason_deck_roof.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nbox: 9 wide, 7 deep, 4 tall\nwalls: stone bricks\n'


def row(w, y, name):
    return sorted((x, z) for (x, yy, z), b in w.items() if yy == y and b.name.startswith(name))


class Step126HipOnTheDeck(unittest.TestCase):
    def test_behind_the_towers(self):
        b = compile_file(os.path.join(STEPS, 'step126_hip_roof_on_the_deck.mason.yaml'))
        x, w, d = b.box, b.world, b.roof.ridge_y
        ring = row(w, d + 1, 'deepslate_tile')
        self.assertEqual((ring[0], ring[-1]), ((x.x0, x.z0 + 1), (x.x1, x.z1)))   # 12 x 6, the front row clear
        self.assertEqual(len(ring), 32)
        self.assertEqual(len(row(w, d + 2, 'deepslate_tile')), 24)
        self.assertEqual(len(row(w, d + 3, 'deepslate_tile')), 16)
        self.assertEqual(b.roof.deck_roof_top, d + 3)

    def test_inside_a_plain_parapet_and_the_themes_block(self):
        b = compile_text('theme: greymantle\n' + HOUSE + 'roof: flat, stone bricks, parapet, hip on the deck\n')
        self.assertEqual(b.roof.deck_roof, 'hip')
        self.assertEqual(b.roof.deck_roof_block, 'deepslate_tile_stairs')
        ring = row(b.world, b.roof.ridge_y + 1, 'deepslate_tile')
        self.assertEqual((ring[0], ring[-1]), ((b.box.x0 + 1, b.box.z0 + 1), (b.box.x1 - 1, b.box.z1 - 1)))

    def test_refused(self):
        for line, words in (('roof: gable, oak, hip of oak', 'extra'),
                            ('roof: flat, oak, hip of oak', 'inside a flat roof'),
                            ('roof: flat, oak, parapet, spire, hip of oak', 'keep one')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE + line + '\n')


class Gatehouse(unittest.TestCase):
    def test_the_gatehouses_hip(self):
        b = compile_file(os.path.join(ROOT, 'scenes', 'greymantle', 'gatehouse.mason'))
        self.assertEqual(len(row(b.world, 12, 'deepslate_tile')), 32)
        self.assertEqual(b.roof.deck_roof_top, 14)


if __name__ == '__main__':
    unittest.main()
