"""Tests for a spire's rows a ring (blockrender/mason/roof.py; `roof: ...,
spire of deepslate tiles, drum 4 tall, 3 rows a ring`, `roof: spire, ...,
flush, 1 row a ring`): steps 119 and 119b.

    python -m pytest -q tests/test_mason_ring_rows.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.to_mason import to_mason   # noqa: E402
from blockrender.mason.roof import deck_spire_square                   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nbox: 7 wide, 7 deep, 4 tall\nwalls: stone bricks\n'


class Step119ThreeRowsARing(unittest.TestCase):
    def test_the_deck_spire_three_rows_a_ring(self):
        b = compile_file(os.path.join(STEPS, 'step119_three_rows_a_ring.mason.yaml'))
        r, w = b.roof, b.world
        self.assertEqual(r.ring_rows, 3)
        path = os.path.join(STEPS, 'step119_three_rows_a_ring.mason.yaml')
        two = compile_text(to_mason(open(path).read(), path).replace(', 3 rows a ring', ''))   # in Mason lines
        x0, z0, d = deck_spire_square(b.box.storey_box(b.box.storeys - 1), r)
        rings = d // 2 + 1                                   # 7 wide: rings 7, 5, 3 and the point
        self.assertEqual(r.spire_top - two.roof.spire_top, rings)   # a row more for each ring, the point too
        y = r.ridge_y + r.drum + 2                           # the first ring over the drum's walls, 3 rows
        self.assertEqual([w.get(x0, y + k, z0 + 3).name for k in range(3)],
                         ['deepslate_tiles', 'deepslate_tiles', 'deepslate_tile_stairs'])

    def test_a_cone_one_row_a_ring(self):
        b = compile_file(os.path.join(STEPS, 'step119b_one_row_a_ring.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual(b.roof.ring_rows, 1)
        top = x.storey_box(x.storeys - 1).top
        self.assertEqual(w.get(x.x0, top + 1, x.z0 + 4).name, 'deepslate_tile_stairs')   # the first ring, flush
        self.assertEqual(w.get(x.x0 + 1, top + 2, x.z0 + 4).name, 'deepslate_tile_stairs')   # the next a row up

    def test_refused(self):
        for line, words in (('roof: gable, oak, 3 rows a ring', 'only a spire'),
                            ('roof: spire, oak, 5 rows a ring', '1 to 4 rows'),
                            ('roof: spire, oak, 3 rows a ring, 2 rows a ring', 'once')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE + line + '\n')


if __name__ == '__main__':
    unittest.main()
