"""Tests for Mason's ground that isn't flat (blockrender/mason/ground.py):
steps 102 to 104, one class per step.

    python -m pytest -q tests/test_mason_ground.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.ground import level                              # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
CLIFF = 'site: 2x2 chunks\nground: cliff 6 high, 12 back from the front, water 3 deep in front\n'


def column(w, x, z):
    """{y: block name} of every block in the column (x, z)."""
    return {y: b.name for (bx, y, bz), b in w.items() if (bx, bz) == (x, z)}


class Step102Cliff(unittest.TestCase):
    """A cliff with water in front, a cottage on the clifftop."""
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step102_cliff.mason'))

    def test_the_ground_as_read(self):
        g = self.b.site.ground
        self.assertEqual((g.cliff, g.back, g.water, g.block), (6, 12, 3, 'stone'))
        self.assertEqual(g.datum, 6)                                  # the house's ground: the clifftop
        self.assertEqual((level(self.b.site, 3, 20), level(self.b.site, 3, 5)), (0, -6))

    def test_the_clifftop_column(self):
        col = column(self.b.world, 2, 20)
        self.assertEqual(col[-1], 'grass_block')
        self.assertEqual((col[-2], col[-3]), ('dirt', 'dirt'))
        self.assertEqual({col[y] for y in range(-10, -3)}, {'stone'})
        self.assertEqual(min(col), -10)                               # down to the bed's row
        self.assertEqual(max(col), -1)

    def test_the_water_column(self):
        col = column(self.b.world, 2, 5)
        self.assertEqual(col, {-10: 'gravel', -9: 'water', -8: 'water', -7: 'water'})

    def test_the_house_builds_as_on_a_flat_site(self):
        flat = compile_text('site: 2x2 chunks\nat: 10 from left, 14 from front\nbox: 9 wide, 6 deep, 4 tall\n'
                            'door: front\nwindows: 2 per wall\nroof: gable\n')
        mine = {p: b.name for p, b in self.b.world.items() if p[1] >= 0}
        theirs = {p: b.name for p, b in flat.world.items() if p[1] >= 0}
        self.assertEqual(mine, theirs)
        self.assertEqual(self.b.box.base, flat.box.base)

    def test_no_ground_line_no_change(self):
        a = compile_text('box: 7 wide, 5 deep, 4 tall\n')
        self.assertIsNone(a.site.ground)
        self.assertEqual(min(y for _, y, _ in a.world.blocks), -1)

    def test_a_yard_part_stands_on_the_ground_where_it_is(self):
        b = compile_text(CLIFF + 'yard: grass\nlantern posts: at 3 from left, at 20 from front\n')
        w = b.world                                                   # no house: y 0 is the low ground
        self.assertEqual(level(b.site, 3, 20), 6)
        self.assertEqual((w.get(3, 6, 20).name, w.get(3, 8, 20).name), ('oak_fence', 'lantern'))

    def test_a_fence_ends_at_the_water(self):
        b = compile_text(CLIFF + 'at: 10 from left, 14 from front\nbox: 9 wide, 6 deep, 4 tall\n'
                         'yard: grass, oak fence\n')
        fence = {(x, z) for (x, y, z), blk in b.world.items() if blk.name == 'oak_fence'}
        self.assertTrue(fence)
        self.assertTrue(all(z >= 12 for _, z in fence))

    def test_errors(self):
        for text, says in (
                (CLIFF + 'at: 10 from left, 8 from front\nbox: 9 wide, 6 deep, 4 tall\n', "across the cliff's edge"),
                (CLIFF + 'at: 10 from left, 2 from front\nbox: 9 wide, 6 deep, 4 tall\n', 'in the water'),
                ('ground: cliff 6 high\nbox: 7 wide, 5 deep, 4 tall\n', 'how far back'),
                ('ground: hill 6 high, 3 from front\nbox: 7 wide, 5 deep, 4 tall\n', 'not a part of the ground'),
                ('ground: cliff 6 high, 3 from front\nshed ground: cliff 2 high, 3 from front\n'
                 'box: 7 wide, 5 deep, 4 tall\n', 'the ground is under every building')):
            with self.subTest(says):
                with self.assertRaises(MasonError) as e:
                    compile_text(text)
                self.assertIn(says, str(e.exception))


class Step103StairsCutIntoTheCliff(unittest.TestCase):
    """A path 2 wide down a cliff's face: cut in, flights and landings, a parapet, a tunnel at the foot."""
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step103_stairs_cut_into_the_cliff.mason'))

    def test_the_route_starts_on_the_clifftop(self):
        r = self.b.paths.routes[0]
        self.assertEqual(r.levels, [7, 7, 6, 5, 5, 5, 4, 3, 3, 3, 2, 1, 1])
        self.assertEqual(r.tunnels, {5})

    def test_two_wide_on_the_walkers_right(self):
        self.assertEqual({z for _, z in self.b.paths.cells}, {13, 14})

    def test_stairs_and_landings_cut_in(self):
        w = self.b.world
        for x, y in ((7, 6), (8, 5), (11, 4), (12, 3), (15, 2), (16, 1)):
            for z in (13, 14):
                blk = w.get(x, y, z)
                self.assertEqual((blk.name, blk.get('facing')), ('stone_brick_stairs', '-x'), (x, y, z))
                self.assertFalse([p for p in w.blocks if p[0] == x and p[2] == z and p[1] > y], (x, z))
        for x in (9, 10, 13, 14):
            self.assertEqual(w.get(x, {9: 4, 10: 4, 13: 2, 14: 2}[x], 13).name, 'stone_bricks')

    def test_the_face_a_parapet_a_block_high(self):
        w, hs = self.b.world, self.b.paths.heights
        for x in range(8, 17):
            h = hs[(x, 13)]
            self.assertEqual(w.get(x, h, 12).name, 'stone_brick_wall', x)
            self.assertIn(w.get(x, h - 1, 12).name, ('stone', 'dirt'), x)
            self.assertNotIn((x, h + 1, 12), w)
        self.assertEqual(w.get(7, 6, 12).name, 'grass_block')         # the clifftop row, not cut

    def test_the_tunnel_three_rows_clear_under_the_ground(self):
        w = self.b.world
        for x in (17, 18):
            for z in (12, 13, 14):                                     # the mouth on the face too
                self.assertEqual(w.get(x, 0, z).name, 'stone_bricks')
                for y in (1, 2, 3):
                    self.assertNotIn((x, y, z), w)
            self.assertEqual(w.get(x, 6, 13).name, 'grass_block')     # the ground over it
            self.assertEqual(w.get(x, 1, 15).name, 'stone')           # its back wall

    def test_a_path_on_a_flat_site_cuts_nothing(self):
        b = compile_text('paths: 3 wide, starting at 4 from left and 8 from front, then 6 to the right, rising 2\n')
        self.assertEqual(b.paths.cuts, [])

    def test_errors(self):
        with self.assertRaises(MasonError) as e:
            compile_text('paths: 3 wide, starting at 4 from left and 8 from front, in a tunnel\n')
        self.assertIn("is a leg's", str(e.exception))


if __name__ == '__main__':
    unittest.main()
