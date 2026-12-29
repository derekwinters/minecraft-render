"""The words that say the batch 4 buildings block for block (Greymantle 98):
stairs at their own rows and on stringers, the curved stair with fill under
it and a railing, the rubble's pattern, bands over the corners, a shared
wall of its own, corners left out, door heads and stairs for one place,
upside-down furniture, a base under a thing in the floor, garden
checkerboards and ground, a closed valley, an oast's cone and the sidecar's
iso corner and 3D earth.

    python -m pytest -q tests/test_mason_words_batch4b.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402

HOUSE = 'theme: greymantle\nsite: 1x1 chunks\nbox: 7 wide, 7 deep, 4 tall\n'
TWO = HOUSE + 'storeys: 2\n'
ROUND = ('theme: greymantle\nsite: 1x1 chunks\nbox: 7 wide, 7 deep, 4 tall\nplan: round\nstoreys: 2\n'
         'floor: smooth stone, spruce upstairs\ndoor: front\n')


def names(b):
    return [blk.name for _, blk in b.world.items()]


def at(b, x, y, z):
    got = b.world.get(x, y, z)
    return got.name if got else None


def treads(b, block):
    return sorted((p for p, blk in b.world.items() if blk.name == block), key=lambda p: p[1])


class StairsAtTheirRows(unittest.TestCase):
    def test_top_step_in_the_floor_adds_a_tread_in_the_floor_row(self):
        plain = treads(compile_text(TWO + 'stairs: spruce\n'), 'spruce_stairs')
        more = treads(compile_text(TWO + 'stairs: spruce, top step in the floor\n'), 'spruce_stairs')
        self.assertEqual(len(more), len(plain) + 1)
        b = compile_text(TWO + 'stairs: spruce, top step in the floor\n')
        self.assertEqual(more[-1][1], b.box.storey_base(1) - 1)           # in the floor's row

    def test_stringers_fill_under_the_treads(self):
        b = compile_text(TWO + 'stairs: spruce, on stringers of spruce planks\n')
        for x, y, z in treads(b, 'spruce_stairs'):
            for yy in range(b.box.base, y):
                self.assertEqual(at(b, x, yy, z), 'spruce_planks')

    def test_first_step_under_the_floor_is_one_tread_shorter(self):
        plain = treads(compile_text(HOUSE + 'cellar: 3 tall, stone brick stairs down\n'), 'stone_brick_stairs')
        low = treads(compile_text(HOUSE + 'cellar: 3 tall, stone brick stairs down, first step under the floor\n'),
                     'stone_brick_stairs')
        self.assertEqual(len(low), len(plain) - 1)
        self.assertEqual(max(p[1] for p in low), -2)                       # under the floor row

    def test_first_step_under_the_floor_needs_stairs_down(self):
        with self.assertRaises(MasonError):
            compile_text(HOUSE + 'cellar: 3 tall, first step under the floor\n')


class CurvedStairs(unittest.TestCase):
    LINE = 'stairs: spruce, curved, top step in the floor, with barrels under it, 2 high, railed with spruce fence\n'

    def test_a_stair_on_every_cell_facing_the_next(self):
        b = compile_text(ROUND + self.LINE)
        steps = treads(b, 'spruce_stairs')
        self.assertEqual([p[1] for p in steps], list(range(len(steps))))  # one row up each, no landings
        for a, c in zip(steps, steps[1:]):
            self.assertEqual(abs(a[0] - c[0]) + abs(a[2] - c[2]), 1)
        self.assertEqual(steps[-1][1], b.box.storey_base(1) - 1)          # its top in the floor

    def test_barrels_under_it_at_most_two_high(self):
        b = compile_text(ROUND + self.LINE)
        for x, y, z in treads(b, 'spruce_stairs'):
            for yy in range(0, min(y, 2)):
                self.assertEqual(at(b, x, yy, z), 'barrel')
            if y > 2:
                self.assertIsNone(at(b, x, 2, z))

    def test_the_railing_round_the_opening(self):
        b = compile_text(ROUND + self.LINE)
        self.assertGreater(names(b).count('spruce_fence'), 0)
        self.assertEqual(names(b).count('ladder'), 0)

    def test_straight_stairs_still_do_not_fit_a_round_plan(self):
        with self.assertRaises(MasonError):
            compile_text(ROUND + 'stairs: spruce\n')

    def test_curved_is_not_turning(self):
        with self.assertRaises(MasonError):
            compile_text(ROUND + 'stairs: spruce, curved, turning\n')

    def test_a_height_needs_a_block(self):
        with self.assertRaises(MasonError):
            compile_text(ROUND + 'stairs: spruce, curved, 2 high\n')


class Walls(unittest.TestCase):
    MIX = 'walls: cobblestone, cobblestone at the foot, mixed with stone, andesite and stone bricks'

    def test_a_pattern_number_changes_the_mix(self):
        a = compile_text(HOUSE + self.MIX + '\n')
        b = compile_text(HOUSE + self.MIX + ', pattern 93\n')
        self.assertNotEqual(sorted((p, k.name) for p, k in a.world.items()),
                            sorted((p, k.name) for p, k in b.world.items()))

    def test_no_mix_in_the_foot(self):
        b = compile_text(HOUSE + self.MIX + ', pattern 93\n')
        self.assertEqual({at(b, x, 0, b.box.z0) for x in range(b.box.x0 + 1, b.box.x1)} - {None, 'dark_oak_door'},
                         {'cobblestone'})

    def test_a_band_over_the_corners(self):
        b = compile_text(HOUSE + 'walls: stone bricks, deepslate bricks band 1 high at the top, band over the corners\n'
                                 'corners: polished andesite\n')
        x = b.box
        self.assertEqual(at(b, x.x0, x.top, x.z0), 'deepslate_bricks')

    def test_quoins_left_out_at_a_corner(self):
        b = compile_text(HOUSE + 'corners: polished andesite, quoins 1 high, none at the back right\n')
        x = b.box
        right_back = {at(b, x.x1, y, x.z1) for y in range(x.base, x.top + 1)}
        self.assertNotIn('polished_andesite', right_back)
        left_front = {at(b, x.x0, y, x.z0) for y in range(x.base, x.top + 1)}
        self.assertIn('polished_andesite', left_front)


class Doors(unittest.TestCase):
    def test_a_head_for_one_door_and_stairs_beside_it(self):
        b = compile_text(HOUSE + 'doors: front and back, chiseled stone bricks head, back polished andesite head, '
                                 'front polished andesite stairs beside the head\n')
        front, back = b.door.at['front'], b.door.at['back']
        self.assertEqual(at(b, front[0], front[1] + 2, front[2]), 'chiseled_stone_bricks')
        self.assertEqual(at(b, back[0], back[1] + 2, back[2]), 'polished_andesite')
        left = b.world.get(front[0] - 1, front[1] + 2, front[2])
        right = b.world.get(front[0] + 1, front[1] + 2, front[2])
        self.assertEqual((left.name, left.props['facing'], left.props['half']), ('polished_andesite_stairs', '+x', 'top'))
        self.assertEqual((right.name, right.props['facing']), ('polished_andesite_stairs', '-x'))
        self.assertNotEqual(at(b, back[0] - 1, back[1] + 2, back[2]), 'polished_andesite_stairs')

    def test_a_head_for_a_door_not_there(self):
        with self.assertRaises(MasonError):
            compile_text(HOUSE + 'doors: front, left polished andesite head\n')


class Furniture(unittest.TestCase):
    def test_upside_down(self):
        b = compile_text(HOUSE + 'furniture: stone brick stairs, 0 from left, 0 from front, floor +2, facing left, '
                                 'upside down\n')
        got = [blk for _, blk in b.world.items() if blk.name == 'stone_brick_stairs']
        self.assertEqual([(g.props['facing'], g.props['half']) for g in got], [('-x', 'top')])

    def test_upside_down_is_for_stairs_and_slabs(self):
        with self.assertRaises(MasonError):
            compile_text(HOUSE + 'furniture: barrel, 0 from left, 0 from front, upside down\n')

    def test_a_base_under_a_thing_in_the_floor(self):
        b = compile_text(HOUSE + 'furniture: campfire, 2 from left, 2 from front, in the floor, on deepslate bricks\n')
        (p,) = [p for p, blk in b.world.items() if blk.name == 'campfire']
        self.assertEqual(p[1], b.box.base - 1)
        self.assertEqual(at(b, p[0], p[1] - 1, p[2]), 'deepslate_bricks')

    def test_in_the_ground_in_the_yard(self):
        b = compile_text(HOUSE + 'things: dirt path, 0 from left, 12 from front, 3 deep, in the ground\n')
        self.assertEqual([at(b, 0, -1, z) for z in (12, 13, 14)], ['dirt_path'] * 3)


class Garden(unittest.TestCase):
    def test_a_checkerboard_on_grass(self):
        b = compile_text(HOUSE + 'garden: 2 wide, 2 deep, 13 from left, 13 from front, red mushroom, brown mushroom, '
                                 'in a checkerboard, on grass block\n')
        self.assertEqual([at(b, x, 0, z) for x, z in ((13, 13), (14, 13), (13, 14), (14, 14))],
                         ['red_mushroom', 'brown_mushroom', 'brown_mushroom', 'red_mushroom'])
        self.assertEqual({at(b, x, -1, z) for x in (13, 14) for z in (13, 14)}, {'grass_block'})


class Sidecar(unittest.TestCase):
    def test_iso_corner_and_earth(self):
        from blockrender.mason.load import MasonError as LoadError, settings
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, 'hut.mason')
            with open(src, 'w') as f:
                f.write(HOUSE)
            with open(os.path.join(d, 'hut.mason.toml'), 'w') as f:
                f.write('iso = "front-right"\n[placement]\nearth = false\n')
            s = settings(src)
            self.assertEqual(s.iso, 'front-right')
            self.assertIs(s.placement['earth'], False)
            with open(os.path.join(d, 'hut.mason.toml'), 'w') as f:
                f.write('iso = "back-right"\n')
            with self.assertRaises(LoadError):
                settings(src)


if __name__ == '__main__':
    unittest.main()
