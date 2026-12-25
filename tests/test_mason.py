"""Tests for the Mason build language (blockrender/mason), one class per step.

    python -m pytest -q tests/test_mason.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')


def names_at(world, y):
    """{(x, z): block name} of one layer."""
    return {(x, z): b.name for (x, yy, z), b in world.items() if yy == y}


class Step1Box(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step01_box.mason'))

    def test_site_is_one_chunk_of_grass(self):
        self.assertEqual((self.b.site.width, self.b.site.depth), (16, 16))
        ground = names_at(self.b.world, -1)
        self.assertEqual(len(ground), 16 * 16)
        self.assertEqual(ground[(0, 0)], 'grass_block')

    def test_box_footprint_is_centred(self):
        box = self.b.box
        self.assertEqual((box.width, box.depth, box.height), (7, 5, 4))
        self.assertEqual((box.x0, box.x1, box.z0, box.z1), (4, 10, 5, 9))

    def test_floor_and_walls(self):
        w, box = self.b.world, self.b.box
        floor = [p for p, n in names_at(w, -1).items() if n == 'stone_bricks']
        self.assertEqual(len(floor), 7 * 5)
        ring = 2 * 7 + 2 * 5 - 4
        for y in range(4):
            layer = names_at(w, y)
            self.assertEqual(len(layer), ring, f'wall layer y={y}')
            self.assertEqual(set(layer.values()), {'stone_bricks'})
        self.assertNotIn((box.x0 + 1, 0, box.z0 + 1), w)     # hollow inside
        self.assertEqual(names_at(w, 4), {})                  # nothing above the walls

    def test_two_by_one_site(self):
        b = compile_text('site: 2x1 chunks\nbox: 7 x 5, walls 4 high, stone bricks\n')
        self.assertEqual((b.site.width, b.site.depth), (32, 16))
        self.assertEqual((b.box.x0, b.box.z0), (12, 5))

    def test_same_file_same_blocks(self):
        again = compile_file(os.path.join(STEPS, 'step01_box.mason'))
        self.assertEqual(list(self.b.world.items()), list(again.world.items()))


class Errors(unittest.TestCase):
    def check(self, text, *expect):
        with self.assertRaises(MasonError) as cm:
            compile_text(text, 'house.mason')
        for e in expect:
            self.assertIn(e, str(cm.exception))

    def test_unknown_word_names_file_and_line(self):
        self.check('site: 1x1 chunks\n\ncolour: red\n', 'house.mason:3:', "unknown word 'colour'")

    def test_unknown_block_suggests(self):
        self.check('site: 1x1 chunks\nbox: 7 x 5, walls 4 high, stone brick\n',
                   'house.mason:2:', "no block called 'stone brick'", 'stone bricks')

    def test_missing_box(self):
        self.check('site: 1x1 chunks\n', "needs a 'box:' line")

    def test_box_too_big(self):
        self.check('site: 1x1 chunks\nbox: 20 x 5, walls 4 high, stone bricks\n',
                   'house.mason:2:', 'does not fit')

    def test_said_twice(self):
        self.check('site: 1x1 chunks\nsite: 2x1 chunks\n', 'house.mason:2:', 'already set on line 1')


if __name__ == '__main__':
    unittest.main()
