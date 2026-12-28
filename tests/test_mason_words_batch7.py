"""The words that say ward 1's railed wall and gatehouse block for block:
a field face with its foundation, plinth, band, buttresses under the
lantern posts, quoins, joins and slits; a gap in the wall for a gate
building; a walk corbelled in two tiers with posts of their own block
starting on a grid; railed towers with a skirt, a band, slits with sills,
floors, a ladder, a door and walk doors framed; the gatehouse kind with
its twin towers; and a passage framed by an arch of voussoirs.

    python -m pytest -q tests/test_mason_words_batch7.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402

BASE = ('theme: greymantle\nsite: 2x2 chunks\nat: 4 from left, 4 from front\n'
        'wall run: 20 wide, 12 deep, 4 thick, 7 tall\nwalls: cobblestone at the foot, not weathered\n'
        'floor: stone bricks, stone bricks upstairs, 2 thick\n')
FACE = ('field face: cobblestone foundation, plinth 1 high, polished diorite band over the foot, deepslate bricks '
        'buttresses under the lantern posts, slits 3 tall in every bay over the band, slits 2 deep, chiseled stone '
        'bricks slit heads\n')
WALK = ('walk: parapet, corbelled on polished diorite, in 2 tiers, railed, deepslate brick wall rail on the parapet, '
        'posts every 5, lantern posts every 10, deepslate bricks posts, starting 2 from the left and 0 from the front\n')
GAP = 'gap: 6 wide, 0 right of the middle\n'


def wall(extra=''):
    return compile_text(BASE + extra)


def at(b, x, y, z):
    got = b.world.get(x, y, z)
    return got.name if got else None


class FieldFaceAndWalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = wall(FACE + WALK + GAP)

    def test_a_buttress_under_each_lantern_post(self):
        b = self.b
        self.assertEqual([at(b, 6, y, 3) for y in range(1, 6)], ['deepslate_bricks'] * 5)
        self.assertEqual(at(b, 6, 1, 2), 'deepslate_brick_stairs')
        self.assertEqual([at(b, 6, y, 3) for y in (9, 10, 11)], ['deepslate_brick_wall'] * 2 + ['lantern'])

    def test_the_foundation_and_the_band_over_the_foot(self):
        self.assertEqual([at(self.b, 7, y, 4) for y in (-1, 0, 1)], ['cobblestone', 'cobblestone', 'polished_diorite'])

    def test_a_slit_in_the_bay_with_its_head(self):
        b = self.b
        self.assertEqual([at(b, 8, y, 4) for y in range(2, 6)], [None, None, None, 'chiseled_stone_bricks'])
        self.assertIsNone(at(b, 8, 3, 5))                                          # 2 deep
        self.assertEqual(at(b, 8, 3, 6), 'stone_bricks')

    def test_the_corbels_in_two_tiers(self):
        self.assertEqual([at(self.b, 10, y, 3) for y in (5, 6)], ['polished_diorite_stairs'] * 2)

    def test_posts_of_their_own_block_on_the_grid(self):
        posts = sorted(k for k, v in self.b.world.items() if v.name == 'lantern' and k[1] == 11 and k[2] == 3)
        self.assertEqual(posts, [(6, 11, 3)])                                     # 16 falls in the gap
        self.assertEqual(at(self.b, 11, 8, 16), 'deepslate_bricks')               # a post every 5 on the back

    def test_the_gap(self):
        self.assertEqual(sorted({x for x, _ in self.b.gap.cells}), list(range(11, 17)))
        self.assertEqual({at(self.b, 14, y, z) for y in range(0, 12) for z in range(3, 8)}, {None})


class FieldFaceChecks(unittest.TestCase):
    def check(self, extra, words):
        with self.assertRaises(MasonError) as e:
            wall(extra)
        self.assertIn(words, str(e.exception))

    def test_quoins_need_buttresses(self):
        self.check('field face: cobblestone foundation, polished diorite quoins over the band\n', 'buttresses')

    def test_slits_start_over_the_band(self):
        self.check('field face: slits 3 tall in every bay over the band\n', 'band')

    def test_the_tiers_are_the_corbels(self):
        self.check('walk: parapet, in 2 tiers\n', 'corbels')

    def test_posts_block_needs_posts(self):
        self.check('walk: parapet, deepslate bricks posts\n', 'posts')

    def test_a_gap_says_how_wide(self):
        self.check('gap: 8 right of the middle\n', 'how wide')


TOWER = ('tower: front left, 6 wide, 13 tall, standing 2 out, railed on polished diorite corbels, skirt of smooth '
         'stone, polished diorite band level with the corbels, slits 2 tall at rows 2 and 8, polished diorite sills, '
         'floors at 7 and 12, ladder in the front right corner on the front wall, door in the inner corner facing '
         'right, chiseled stone bricks lintel\n')


class RailedTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = wall(FACE + WALK + TOWER)
        cls.cells = {k for k, v in cls.b.world.items()}

    def test_it_stands_out_and_rises_over_the_walk(self):
        self.assertEqual(len(self.b.tower_cells), 1)
        top = max(k[1] for k, v in self.b.world.items() if k[0] < 4 and k[2] < 4)
        self.assertGreater(top, 13)

    def test_its_skirt_floors_and_ladder(self):
        names = {v.name for k, v in self.b.world.items() if k[0] < 8 and k[2] < 8}
        self.assertTrue({'smooth_stone', 'ladder', 'chiseled_stone_bricks', 'polished_diorite'} <= names)

    def test_railed_words_need_railed(self):
        with self.assertRaises(MasonError) as e:
            wall('tower: front left, 6 wide, 13 tall, standing 2 out, skirt of smooth stone\n')
        self.assertIn('railed', str(e.exception))


GATE = ('theme: greymantle\nsite: 1x1 chunks\nat: 2 from left, 5 from front\n'
        'gatehouse: 12 wide, 7 deep, 12 tall, floors at 7 and 12, towers 3 wide 2 out 18 tall, tower slits 2 tall '
        'at rows 1, 8 and 13, walk doors 2 wide at row 7 2 from the front, windows 2 tall over the jambs at row 8, '
        'red banners over the passage at row 10, railed on polished diorite corbels, deepslate brick wall rail, '
        'deepslate bricks posts, cobblestone foundation\nwalls: cobblestone at the foot, not weathered\n'
        'floor: stone bricks, 2 thick\n')
ARCH = ('passage: 4 wide, 4 tall, polished diorite voussoirs, chiseled stone bricks keystones, deepslate bricks '
        'springers, iron bars teeth, portcullis, torches either side\n')


class TheGatehouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_text(GATE + ARCH)

    def test_the_body_towers_and_passage(self):
        g = self.b.gatehouse
        self.assertEqual((g.wide, g.deep, g.tall, g.tower_tall), (12, 7, 12, 18))
        self.assertEqual(len(g.cells['towers']), 2)

    def test_the_arch_on_both_faces(self):
        names = [v.name for v in self.b.world.blocks.values()]
        for n in ('polished_diorite', 'chiseled_stone_bricks', 'deepslate_bricks', 'iron_bars', 'torch', 'red_banner'):
            self.assertIn(n, names)

    def test_towers_rise_over_the_body(self):
        with self.assertRaises(MasonError) as e:
            compile_text(GATE.replace('18 tall', '10 tall') + ARCH)
        self.assertIn('more than 12 tall', str(e.exception))

    def test_a_gatehouse_has_two_towers(self):
        with self.assertRaises(MasonError) as e:
            compile_text(GATE.replace('towers 3 wide 2 out 18 tall, ', '') + ARCH)
        self.assertIn('towers', str(e.exception))

    def test_voussoirs_in_place_of_arched(self):
        with self.assertRaises(MasonError) as e:
            compile_text(GATE + ARCH.replace('portcullis', 'arched, portcullis'))
        self.assertIn('arched', str(e.exception))


if __name__ == '__main__':
    unittest.main()
