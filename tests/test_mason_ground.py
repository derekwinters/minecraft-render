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
        self.b = compile_file(os.path.join(STEPS, 'step102_cliff.mason.yaml'))

    def test_the_ground_as_read(self):
        g = self.b.site.ground
        self.assertEqual((g.cliff, g.back, g.water, g.block), (6, 12, 3, 'stone'))
        self.assertEqual(g.datum, 6)                                  # the house's ground: the clifftop
        self.assertEqual((level(self.b.site, 3, 20), level(self.b.site, 3, 5)), (0, -6))

    def test_the_clifftop_column(self):
        col = column(self.b.world, 2, 20)
        self.assertEqual(col[-1], 'grass_block')
        self.assertEqual(col[-2], 'dirt')
        self.assertEqual({col[y] for y in range(-10, -2)}, {'stone'})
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
        self.b = compile_file(os.path.join(STEPS, 'step103_stairs_cut_into_the_cliff.mason.yaml'))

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


class Step104Dock(unittest.TestCase):
    """A walkway on piles at the cliff's foot, slips at its right end, a rail and lantern posts."""
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step104_dock.mason.yaml'))
        self.d = self.b.dock

    def test_the_walkway_on_the_water_against_the_face(self):
        d, w = self.d, self.b.world
        self.assertEqual(d.y, 0)                                       # a block over the water's top row
        for x in (2, 15, 29):
            for z in (9, 10, 11):
                self.assertEqual(w.get(x, 0, z).name, 'spruce_planks', (x, z))
        self.assertEqual(w.get(2, -1, 10).name, 'water')

    def test_slips_between_fingers_at_its_right_end(self):
        d, w = self.d, self.b.world
        self.assertEqual(d.fingers, [(13, 14), (18, 19), (23, 24), (28, 29)])
        self.assertEqual(d.water, [(15, 17), (20, 22), (25, 27)])
        for x in (13, 14):
            self.assertEqual({z for (cx, z) in d.deck if cx == x}, set(range(1, 12)))
        self.assertNotIn((16, 0, 5), w)                                # open water in the slip
        self.assertEqual(w.get(16, -1, 5).name, 'water')

    def test_piles_on_the_bed(self):
        d, w = self.d, self.b.world
        self.assertIn((2, 9), d.piles)
        self.assertIn((5, 9), d.piles)
        self.assertIn((13, 1), d.piles)                                # each tip
        for y in (-3, -2, -1):
            self.assertEqual(w.get(5, y, 9).name, 'spruce_log')
        self.assertEqual(w.get(5, -4, 9).name, 'gravel')

    def test_posts_rail_and_lanterns(self):
        d, w = self.d, self.b.world
        self.assertEqual((d.rail[0], d.rail[-1]), ((3, 9), (11, 9)))   # 2 short of the first finger
        self.assertEqual([c for c in d.lanterns if c[1] == 9], [(2, 9), (6, 9), (11, 9)])
        self.assertEqual(w.get(6, 3, 9).name, 'lantern')
        self.assertEqual((w.get(13, 1, 1).name, w.get(13, 2, 1).name, w.get(13, 3, 1).name),
                         ('spruce_fence', 'spruce_fence', 'lantern'))
        self.assertEqual(w.get(19, 3, 1).name, 'lantern')              # the next finger's other corner
        self.assertEqual(w.get(14, 1, 4).name, 'spruce_fence')         # halfway along

    def test_the_stair_still_meets_the_walkway(self):
        w = self.b.world
        self.assertEqual(w.get(17, 0, 12).name, 'stone_bricks')
        self.assertEqual(w.get(17, 0, 11).name, 'spruce_planks')

    def test_errors(self):
        for text, says in (
                ('dock: 3 wide, 20 long, 2 from left\n', "a dock stands on water"),
                (CLIFF + 'dock: 3 wide, 2 from left\n', 'how wide and long'),
                (CLIFF + 'dock: 3 wide, 10 long, 2 from left, 4 slips 3 wide, 5 long\n', 'take 22 blocks'),
                (CLIFF + 'dock: 3 wide, 30 long, 2 from left, lantern posts every 4\n', "add 'railed'"),
                (CLIFF + 'dock: 3 wide, 30 long, 2 from left, 2 slips\n', 'each slip')):
            with self.subTest(says):
                with self.assertRaises(MasonError) as e:
                    compile_text(text)
                self.assertIn(says, str(e.exception))


if __name__ == '__main__':
    unittest.main()


RIVER = 'site: 3x1 chunks\nground: river 27 wide, 3 deep, banks 3 high\n'


class Step105River(unittest.TestCase):
    """A river across the site front to back under a bridge on piers, sheer banks either side."""
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step105_river.mason.yaml'))
        self.g = self.b.site.ground

    def test_the_river_as_read_and_laid_out(self):
        g = self.g
        self.assertEqual((g.river, g.water, g.banks, g.sloping, g.bed), (27, 3, 3, False, 'gravel'))
        self.assertEqual((g.left, g.right), (10, 36))                  # under the bridge's middle, x 7..39
        self.assertEqual(g.datum, 0)                                   # y 0 the water's surface
        self.assertEqual([level(self.b.site, x, 3) for x in (9, 10, 36, 37)], [3, 0, 0, 3])

    def test_the_water_and_the_bank(self):
        w = self.b.world
        self.assertEqual(column(w, 20, 1), {-4: 'gravel', -3: 'water', -2: 'water', -1: 'water'})
        self.assertEqual(column(w, 3, 1), {-4: 'stone', -3: 'stone', -2: 'stone', -1: 'stone', 0: 'dirt', 1: 'dirt',
                                           2: 'grass_block'})

    def test_the_piers_stand_on_the_riverbed(self):
        w, (p0, _) = self.b.world, self.b.piers.spans[0]
        self.assertEqual(w.get(p0, -4, 7).name, 'gravel')
        self.assertEqual({w.get(p0, y, 7).name for y in (-3, -2, -1)}, {'cobblestone'})   # the foot under the water
        self.assertEqual(w.get(p0, 1, 7).name, 'stone_bricks')
        self.assertIsNone(w.get(p0 - 1, 0, 7))                         # the bay open over the water
        self.assertEqual(w.get(p0 - 1, -1, 7).name, 'water')

    def test_the_ends_meet_the_banks(self):
        w, x = self.b.world, self.b.box
        self.assertEqual(w.get(x.x0, x.height - 1, 7).name, 'spruce_planks')   # the deck a row over the bank's grass
        self.assertEqual(w.get(x.x0 - 1, 2, 7).name, 'grass_block')
        self.assertEqual(w.get(x.x0, 2, 7).name, 'stone_bricks')
        self.assertEqual(w.get(x.x0, -3, 7).name, 'cobblestone')

    def test_said_where(self):
        b = compile_text(RIVER.replace('3 high', '3 high, 12 from left, sand bed') +
                         'bridge: 33 long, 5 wide, 4 high\npiers: 2\n')
        self.assertEqual((b.site.ground.left, b.site.ground.bed), (12, 'sand'))
        self.assertEqual(b.world.get(15, -4, 1).name, 'sand')

    def test_a_house_on_a_bank(self):
        b = compile_text(RIVER + 'at: 1 from left, 2 from front\nbox: 7 wide, 5 deep, 4 tall\n')
        self.assertEqual(b.site.ground.datum, 3)                       # the house's ground: the bank
        self.assertEqual(level(b.site, 20, 3), -3)

    def test_a_cliff_still_reads_as_before(self):
        g = compile_text(CLIFF + 'box: 7 wide, 5 deep, 4 tall\nat: 3 from left, 14 from front\n').site.ground
        self.assertEqual((g.river, g.left, g.banks, g.bed, g.earth), (0, None, 0, 'gravel', 1))

    def test_errors(self):
        for text, says in (
                ('ground: river 27 wide, banks 3 high\nbox: 7 wide, 5 deep, 4 tall\n', 'how deep'),
                ('ground: river 27 wide, 3 deep, banks 3 high, cliff 4 high\nbox: 7 wide, 5 deep, 4 tall\n',
                 'not both'),
                ('ground: cliff 4 high, 3 from front, sloping\nbox: 7 wide, 5 deep, 4 tall\n', "a river's"),
                (RIVER + 'box: 7 wide, 5 deep, 4 tall\n', 'in the river'),
                (RIVER + 'bridge: 25 long, 5 wide, 4 high\npiers: 1\n', "doesn't cross the river"),
                (RIVER.replace('3 high', '3 high, 40 from left') + 'yard: grass\n', 'runs off the site'),
                (CLIFF + 'bridge: 25 long, 5 wide, 4 high\npiers: 1\n', "a bridge's ground is a river"),
                (RIVER + 'dock: 3 wide, 20 long, 2 from left\n', 'a dock stands on water')):
            with self.subTest(says):
                with self.assertRaises(MasonError) as e:
                    compile_text(text)
                self.assertIn(says, str(e.exception))


class Step105bSlopingBanks(unittest.TestCase):
    """Banks climbing a block a block from the water's edge, under a bridge on arches."""
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step105b_sloping_banks.mason.yaml'))
        self.g = self.b.site.ground

    def test_the_slope(self):
        g, s = self.g, self.b.site
        self.assertEqual((g.left, g.right, g.sloping, g.bed), (15, 47, True, 'sand'))
        self.assertEqual([level(s, x, 1) for x in (14, 13, 10, 8, 7, 0)], [0, 1, 4, 6, 7, 7])
        self.assertEqual([level(s, x, 1) for x in (48, 49, 55, 63)], [0, 1, 7, 7])
        self.assertEqual(column(self.b.world, 14, 1), {-4: 'stone', -3: 'dirt', -2: 'dirt', -1: 'grass_block'})

    def test_the_body_in_the_slope_and_on_the_bed(self):
        w, x, a = self.b.world, self.b.box, self.b.arches
        for y in range(-3, 6):
            self.assertEqual(w.get(13, y, 7).name, 'stone_bricks', y)  # the end, through the bank
        p = a.spans[0][1] + 1                                          # the first pier
        self.assertEqual(w.get(p, -3, 7).name, 'stone_bricks')
        self.assertEqual(w.get(p, -4, 7).name, 'sand')
        mid = (a.spans[0][0] + a.spans[0][1]) // 2
        self.assertEqual(w.get(mid, -1, 7).name, 'water')              # the opening open to the water
        self.assertIsNone(w.get(mid, 0, 7))
