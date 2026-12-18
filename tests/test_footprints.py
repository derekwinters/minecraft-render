"""Footprint helpers in blockrender.world: rect, chamfered, ring, disc.

    python -m unittest tests.test_footprints
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import disc, ring, rect                             # noqa: E402


def rows(cells):
    zs = sorted({z for _, z in cells})
    return [sum(1 for _, z in cells if z == r) for r in zs]


class TestDisc(unittest.TestCase):
    def test_even_disc_centres_on_a_corner(self):
        c = disc(12, 8, 8)
        self.assertEqual(rows(c), [4, 8, 10, 10, 12, 12, 12, 12, 10, 10, 8, 4])
        self.assertEqual((min(x for x, _ in c), max(x for x, _ in c)), (2, 13))
        self.assertEqual((min(z for _, z in c), max(z for _, z in c)), (2, 13))

    def test_odd_disc_centres_on_a_block(self):
        c = disc(7, 8.5, 8.5)
        self.assertEqual(rows(c), [3, 5, 7, 7, 7, 5, 3])
        self.assertIn((8, 8), c)

    def test_symmetric_both_ways(self):
        for d in range(1, 20):
            c = set(disc(d, 0, 0) if d % 2 == 0 else disc(d, 0.5, 0.5))
            k = 0 if d % 2 == 0 else 1
            self.assertEqual({(z, x) for x, z in c}, c, d)                  # rows == columns
            self.assertEqual({(k - 1 - x, z) for x, z in c}, c, d)          # mirror left-right

    def test_small_discs(self):
        self.assertEqual(sorted(disc(1, 0.5, 0.5)), [(0, 0)])
        self.assertEqual(sorted(disc(2, 1, 1)), rect(0, 1, 0, 1))

    def test_ring_of_a_disc_is_its_edge(self):
        c = disc(10, 8, 8)
        wall = set(ring(c))
        inside = set(c) - wall
        self.assertEqual(set(disc(8, 8, 8)), inside)


if __name__ == '__main__':
    unittest.main()
