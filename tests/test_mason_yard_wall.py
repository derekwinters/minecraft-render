"""Tests for Mason's crenellated yard wall under a coping
(blockrender/mason/yard.py `top_of_wall`; `yard: ..., walled, 3 tall,
crenellated, polished diorite coping`): step 118.

    python -m pytest -q tests/test_mason_yard_wall.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
PLAIN = lambda b: b and b.name.removeprefix('cracked_').removeprefix('mossy_')   # noqa: E731


class Step118CrenellatedYardWall(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step118_crenellated_yard_wall.mason.yaml'))
        self.w = self.b.world

    def test_as_read(self):
        y = self.b.yard
        self.assertEqual((y.fence, y.tall, y.crenellated, y.coping), ('wall', 3, True, 'polished_diorite'))

    def test_merlons_from_each_corner(self):
        w = self.w
        self.assertEqual([x for x in range(16) if PLAIN(w.get(x, 3, 15)) == 'stone_bricks'],
                         [0, 2, 4, 6, 9, 11, 13, 15])        # the back wall, 16 long: two side by side in the middle
        self.assertEqual(PLAIN(w.get(0, 3, 0)), 'stone_bricks')   # each corner a merlon

    def test_a_coping_on_every_column(self):
        w = self.w
        self.assertEqual(w.get(0, 4, 15).name, 'polished_diorite_slab')   # on a merlon
        self.assertEqual(w.get(1, 3, 15).name, 'polished_diorite_slab')   # on the wall between
        self.assertIsNone(w.get(1, 4, 15))

    def test_refused_on_a_fence(self):
        text = 'site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nwalls: stone bricks\nyard: grass, oak fence, {}\n'
        for part in ('crenellated', 'polished diorite coping'):
            with self.subTest(part), self.assertRaisesRegex(MasonError, 'only a wall'):
                compile_text(text.format(part))


if __name__ == '__main__':
    unittest.main()
