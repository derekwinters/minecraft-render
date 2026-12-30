"""Tests for corner pinnacles on a parapet (blockrender/mason/roof.py;
`roof: flat, ..., parapet, crenellated, corner pinnacles of polished
diorite with lanterns`): step 128 and the ward keep's walks.

    python -m pytest -q tests/test_mason_pinnacles.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nbox: 9 wide, 9 deep, 4 tall\nwalls: stone bricks\n'


class Step128CornerPinnacles(unittest.TestCase):
    def test_every_parapets_corners(self):
        b = compile_file(os.path.join(STEPS, 'step128_corner_pinnacles.mason.yaml'))
        w, x = b.world, b.box
        lanterns = sorted(k for k, v in w.items() if v.name == 'lantern')
        self.assertEqual(len(lanterns), 12)                 # two terraces and the roof, four corners each
        x0, z0 = x.x0, x.z0
        y = x.storey_base(1)                                # the first terrace's walking level
        self.assertEqual([w.get(x0, y + k, z0).name for k in range(5)],
                         ['stone_bricks', 'stone_bricks', 'stone_bricks', 'polished_diorite', 'lantern'])

    def test_the_walls_block_and_no_lantern(self):
        b = compile_text(HOUSE + 'roof: flat, oak, parapet, crenellated, corner pinnacles\n')
        y = b.box.top + 1                                   # the parapet's first row
        self.assertEqual(b.world.get(b.box.x0, y + 3, b.box.z0).name, 'stone_bricks')
        self.assertIsNone(b.world.get(b.box.x0, y + 4, b.box.z0))

    def test_refused(self):
        for text, words in ((HOUSE + 'roof: flat, oak, parapet, corner pinnacles\n', 'crenellated'),
                            (HOUSE + 'plan: octagon\nroof: flat, oak, parapet, crenellated, corner pinnacles\n',
                             'square box')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


class KeepPinnacles(unittest.TestCase):
    def test_a_lantern_on_every_walks_corners(self):
        b = compile_file(os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'keep_tiers.mason'))
        ys = sorted({k[1] for k, v in b.world.items() if v.name == 'lantern'})
        self.assertEqual(ys, [28, 52, 76])                  # parapet_ring's y + 4 on the walks at 24, 48, 72


if __name__ == '__main__':
    unittest.main()
