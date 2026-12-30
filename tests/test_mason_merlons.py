"""Tests for Mason's merlons on the site's even or odd blocks
(blockrender/mason/reading.py `_merlons`, roof.py `crenellate`; `walk:
crenellated, merlons on even blocks`, also on the roof and tower lines):
step 116.

    python -m pytest -q tests/test_mason_merlons.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nat: 3 from left, 3 from front\nbox: 10 wide, 9 deep, 4 tall\nwalls: stone bricks\n'


class Step116MerlonsOnEvenBlocks(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step116_merlons_on_even_blocks.mason.yaml'))

    def test_as_read(self):
        self.assertEqual(self.b.walk.merlons, 0)

    def test_the_walks_merlons_on_even_blocks(self):
        x, w = self.b.box, self.b.world
        y = x.height + 1                                  # the merlons' row
        front = [xx for xx in range(x.x0 + 8, x.x1 - 7) if w.get(xx, y, x.z0)]   # between the corner towers
        self.assertTrue(front and all(xx % 2 == 0 for xx in front))
        self.assertEqual(front, list(range(front[0], front[-1] + 1, 2)))     # no gap 2 wide in the middle
        side = [z for z in range(x.z0 + 4, x.z0 + 11) if w.get(x.x0, y, z)]
        self.assertTrue(side and all(z % 2 == 0 for z in side))

    def test_on_the_roof_and_a_tower_line(self):
        w = compile_text(HOUSE + 'roof: flat, oak, parapet, crenellated, merlons on odd blocks\n').world
        self.assertEqual([x for x in range(3, 13) if w.get(x, 5, 3)], [3, 5, 7, 9, 11])
        w = compile_text(HOUSE + 'roof: flat, oak, parapet, crenellated\n').world
        self.assertEqual([x for x in range(3, 13) if w.get(x, 5, 3)], [3, 5, 7, 8, 10, 12])   # from each corner: two in the middle
        b = compile_text(HOUSE.replace('10 wide, 9 deep', '11 wide, 11 deep') + 'roof: flat, oak, parapet\n'
                         'tower: every corner, 4 wide, 3 storeys, standing out, crenellated, merlons on even blocks\n')
        tb = b.tower.boxes[0]
        self.assertEqual([x for x in range(tb.x0, tb.x1 + 1) if b.world.get(x, tb.top + 1, tb.z0)],
                         [x for x in range(tb.x0, tb.x1 + 1) if x % 2 == 0])

    def test_refused(self):
        for text, words in ((HOUSE + 'roof: flat, oak, parapet, merlons on even blocks\n', 'goes with merlons'),
                            (HOUSE + 'roof: flat, oak, parapet, crenellated, merlons on even blocks, merlons on odd '
                                     'blocks\n', 'say once')):
            with self.subTest(words), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


if __name__ == '__main__':
    unittest.main()
