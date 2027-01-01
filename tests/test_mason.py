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
from blockrender.world import World   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
BOX = 'site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nwalls: stone bricks\n'


def names_at(world, y):
    """{(x, z): block name} of one layer."""
    return {(x, z): b.name for (x, yy, z), b in world.items() if yy == y}


class Step1Box(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step01_box.mason.yaml'))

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
        b = compile_text('site: 2x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nwalls: stone bricks\n')
        self.assertEqual((b.site.width, b.site.depth), (32, 16))
        self.assertEqual((b.box.x0, b.box.z0), (12, 5))

    def test_same_file_same_blocks(self):
        again = compile_file(os.path.join(STEPS, 'step01_box.mason.yaml'))
        self.assertEqual(list(self.b.world.items()), list(again.world.items()))


class Step1Options(unittest.TestCase):
    """Words not used by the step files, but part of the language since step 1."""

    def test_any_order_and_spacing(self):
        b = compile_text('site: 2 x 1 chunk\nbox: 4 tall, 5 deep, 7 wide\nwalls: stone bricks\n')
        self.assertEqual((b.box.width, b.box.depth, b.box.height, b.site.width), (7, 5, 4, 32))

    def test_floor_block(self):
        b = compile_text(BOX + 'floor: oak planks\n')
        self.assertEqual(b.world.get(b.box.x0, -1, b.box.z0).name, 'oak_planks')
        self.assertEqual(b.world.get(b.box.x0, 0, b.box.z0).name, 'stone_bricks')

    def test_at(self):
        b = compile_text(BOX + 'at: 2 from left, 3 from front\n')
        self.assertEqual((b.box.x0, b.box.z0), (2, 3))
        self.assertEqual(compile_text(BOX + 'at: middle\n').box.x0, 4)

    def test_box_alone_needs_no_walls_line(self):
        b = compile_text('site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\n')
        self.assertEqual(list(b.world.items()), list(compile_text(BOX).world.items()))

    def test_comments_and_capitals(self):
        b = compile_text('# a note\nSite: 1x1 chunks  # one chunk\nBox: 7 wide, 5 deep, 4 tall\n'
                         'Walls: Stone Bricks\n')
        self.assertEqual(b.box.walls, 'stone_bricks')


class Step2Gable(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step02_gable.mason.yaml'))

    def test_box_is_unchanged_from_step1(self):
        one = compile_file(os.path.join(STEPS, 'step01_box.mason.yaml'))
        for p, blk in one.world.items():
            self.assertEqual(self.b.world.get(*p).name, blk.name, p)

    def test_ridge_runs_along_the_long_side_at_y6(self):
        r, w = self.b.roof, self.b.world
        self.assertEqual((r.ridge_along, r.ridge_y), ('x', 6))
        # 5 deep plus a 1-block overhang each side = a span of 7: odd, so a slab ridge at z = 7
        ridge = names_at(w, 6)
        self.assertEqual(set(ridge.values()), {'oak_slab'})
        self.assertEqual(sorted({z for _, z in ridge}), [7])
        self.assertEqual(sorted({x for x, _ in ridge}), list(range(3, 12)))   # 7 wide + overhang

    def test_slopes_climb_one_per_block(self):
        w = self.b.world
        for z, y, facing in ((4, 3, '+z'), (5, 4, '+z'), (6, 5, '+z'),
                             (10, 3, '-z'), (9, 4, '-z'), (8, 5, '-z')):
            blk = w.get(7, y, z)
            self.assertEqual((blk.name, blk.get('facing')), ('oak_stairs', facing), (z, y))

    def test_gable_ends_are_wall_block(self):
        w, box = self.b.world, self.b.box
        for x in (box.x0, box.x1):
            self.assertEqual(w.get(x, 5, 7).name, 'stone_bricks')    # under the ridge
            self.assertEqual(w.get(x, 4, 6).name, 'stone_bricks')
            self.assertNotIn((x, 5, 6), {p for p, b in w.items() if b.name == 'stone_bricks'})
        self.assertNotIn((7, 4, 7), w)                                   # open loft inside

    def test_deep_box_turns_the_ridge(self):
        b = compile_text('site: 1x1 chunks\nbox: 5 wide, 9 deep, 3 tall\nwalls: oak planks\n'
                         'roof: gable, spruce\n')
        self.assertEqual(b.roof.ridge_along, 'z')
        self.assertEqual(b.world.get(b.box.x0 - 1, 2, 8).get('facing'), '+x')

    def test_roof_needs_stairs(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'roof: gable, glass\n', 'r.mason')
        self.assertIn('r.mason:4:', str(cm.exception))
        self.assertIn('no stairs', str(cm.exception))

    def test_roof_block_spellings(self):
        for said, block in (('gable, oak', 'oak_stairs'), ('gable, oak stairs', 'oak_stairs'),
                            ('oak, gable', 'oak_stairs'), ('gable', 'oak_stairs'),
                            ('gable, oak planks', 'oak_stairs'),
                            ('gable, stone bricks', 'stone_brick_stairs')):
            self.assertEqual(compile_text(BOX + f'roof: {said}\n').roof.block, block, said)


class Step3Corners(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step03_corners.mason.yaml'))

    def test_four_corner_posts_full_height(self):
        w, box = self.b.world, self.b.box
        self.assertEqual(box.corners, 'oak_log')
        for x in (box.x0, box.x1):
            for z in (box.z0, box.z1):
                for y in range(box.height):
                    self.assertEqual(w.get(x, y, z).name, 'oak_log', (x, y, z))
        self.assertEqual(w.get(box.x0 + 1, 0, box.z0).name, 'stone_bricks')   # beside a post
        self.assertEqual(w.get(box.x0, -1, box.z0).name, 'stone_bricks')      # floor stays

    def test_only_the_corners_change_from_step2(self):
        two = compile_file(os.path.join(STEPS, 'step02_gable.mason.yaml'))
        box = self.b.box
        posts = {(x, y, z) for x in (box.x0, box.x1) for z in (box.z0, box.z1)
                 for y in range(box.height)}
        changed = {p for p, blk in two.world.items() if self.b.world.get(*p).name != blk.name}
        self.assertEqual(changed, posts)

    def test_no_corners_line_means_wall_block(self):
        self.assertEqual(compile_text(BOX).box.corners, 'stone_bricks')

    def test_plural_block_names(self):
        self.assertEqual(compile_text(BOX + 'corners: spruce logs\n').box.corners, 'spruce_log')
        self.assertEqual(compile_text(BOX + 'corners: spruce log\n').box.corners, 'spruce_log')


class Step4Raised(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step04_raised.mason.yaml'))

    def test_plinth_ring_and_floor_at_y0(self):
        w, box = self.b.world, self.b.box
        self.assertEqual(box.base, 1)
        layer = names_at(w, 0)
        for x in range(box.x0, box.x1 + 1):
            for z in range(box.z0, box.z1 + 1):
                inside = box.x0 < x < box.x1 and box.z0 < z < box.z1
                self.assertEqual(layer[(x, z)], 'stone_bricks' if inside else 'cobblestone', (x, z))
        self.assertEqual(w.get(box.x0, -1, box.z0).name, 'grass_block')    # ground untouched

    def test_walls_and_posts_start_one_up(self):
        w, box = self.b.world, self.b.box
        self.assertEqual(w.get(box.x0, 1, box.z0).name, 'oak_log')
        self.assertEqual(w.get(box.x0, 4, box.z0).name, 'oak_log')
        self.assertEqual(w.get(box.x0 + 1, 4, box.z0).name, 'stone_bricks')
        self.assertNotIn((box.x0 + 1, 1, box.z0 + 1), w)                   # room above the floor

    def test_everything_above_is_step3_lifted_by_one(self):
        three = compile_file(os.path.join(STEPS, 'step03_corners.mason.yaml'))
        for (x, y, z), blk in three.world.items():
            if y >= 0:
                self.assertEqual(self.b.world.get(x, y + 1, z).name, blk.name, (x, y, z))
        self.assertEqual(self.b.roof.ridge_y, three.roof.ridge_y + 1)

    def test_front_step(self):
        w, box = self.b.world, self.b.box
        step = w.get(7, 0, box.z0 - 1)
        self.assertEqual((step.name, step.get('facing')), ('cobblestone_stairs', '+z'))
        self.assertNotIn((6, 0, box.z0 - 1), w)

    def test_two_high_has_two_steps(self):
        b = compile_text(BOX + 'foundation: raised, 2 high\n')
        self.assertEqual((b.plinth.height, b.plinth.block, b.box.base), (2, 'cobblestone', 2))
        self.assertEqual(b.world.get(7, 1, 4).name, 'cobblestone_stairs')
        self.assertEqual(b.world.get(7, 0, 3).name, 'cobblestone_stairs')
        self.assertEqual(b.world.get(7, 0, 4).name, 'cobblestone')        # solid under the top step

    def test_foundation_spellings(self):
        for said in ('raised, 1 high, cobblestone', 'cobblestone, 1 high, raised', 'raised, 1 block, on cobblestone',
                     'type raised, height 1', 'raised, 1', 'raised, 1 high'):
            p = compile_text(BOX + f'foundation: {said}\n').plinth
            self.assertEqual((p.height, p.block), (1, 'cobblestone'), said)
        self.assertEqual(compile_text(BOX + 'foundation: raised, 2 high, stone bricks\n').plinth.block,
                         'stone_bricks')

    def test_plinth_without_stairs_uses_the_block(self):
        b = compile_text(BOX + 'foundation: raised, 1 high, glass\n')
        self.assertEqual(b.world.get(7, 0, 4).name, 'glass')


class Step5Sunk(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step05_sunk.mason.yaml'))

    def test_floor_one_below_the_grass(self):
        w, box = self.b.world, self.b.box
        self.assertEqual((self.b.sunk, box.base), (1, -1))
        floor = names_at(w, -2)
        for x in range(box.x0, box.x1 + 1):
            for z in range(box.z0, box.z1 + 1):
                self.assertEqual(floor[(x, z)], 'stone_bricks', (x, z))

    def test_walls_start_below_grade(self):
        w, box = self.b.world, self.b.box
        self.assertEqual(w.get(box.x0 + 1, -1, box.z0).name, 'stone_bricks')   # where grass was
        self.assertEqual(w.get(box.x0, -1, box.z0).name, 'oak_log')
        self.assertEqual(w.get(box.x0, 2, box.z0).name, 'oak_log')             # 4 tall: y -1..2
        self.assertEqual(w.get(box.x0, 3, box.z0).name, 'oak_stairs')        # roof on top
        self.assertNotIn((box.x0 + 1, -1, box.z0 + 1), w)                      # dug out inside

    def test_earth_around_and_grass_on_top(self):
        w, box = self.b.world, self.b.box
        self.assertEqual(w.get(0, -1, 0).name, 'grass_block')
        self.assertEqual(w.get(0, -2, 0).name, 'dirt')
        self.assertEqual(w.get(box.x0 - 1, -2, box.z0).name, 'dirt')
        self.assertNotIn((0, -3, 0), w)

    def test_everything_above_is_step3_lowered_by_one(self):
        three = compile_file(os.path.join(STEPS, 'step03_corners.mason.yaml'))
        for (x, y, z), blk in three.world.items():
            if y >= 0:
                self.assertEqual(self.b.world.get(x, y - 1, z).name, blk.name, (x, y, z))
        self.assertEqual(self.b.roof.ridge_y, three.roof.ridge_y - 1)


class Step6DoorAndWindows(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step06_door_and_windows.mason.yaml'))

    def test_door_in_the_middle_of_the_front_at_the_top_of_the_step(self):
        w, box, d = self.b.world, self.b.box, self.b.door
        self.assertEqual(d.at['front'], (7, 1, box.z0))
        for y, half in ((1, 'lower'), (2, 'upper')):
            blk = w.get(7, y, box.z0)
            self.assertEqual((blk.name, blk.get('half'), blk.get('facing')),
                             ('oak_door', half, '-z'), y)
        self.assertEqual(w.get(7, 3, box.z0).name, 'stone_bricks')         # wall over the door
        self.assertEqual(w.get(7, 0, box.z0 - 1).name, 'cobblestone_stairs')  # the step meets it

    def test_two_windows_in_every_wall(self):
        w, box = self.b.world, self.b.box
        panes = sorted(p for p, blk in w.items() if blk.name == 'glass_pane')
        self.assertEqual(panes, sorted(self.b.windows.cells))
        self.assertEqual(sorted(panes), sorted([
            (5, 2, 5), (9, 2, 5),            # front: either side of the door, one block clear
            (6, 2, 9), (8, 2, 9),            # back
            (4, 2, 6), (4, 2, 8),            # left
            (10, 2, 6), (10, 2, 8)]))        # right
        self.assertEqual(w.get(6, 2, box.z0).name, 'stone_bricks')          # beside the door

    def test_only_door_and_windows_change_from_step4(self):
        four = compile_file(os.path.join(STEPS, 'step04_raised.mason.yaml'))
        changed = {p for p, blk in four.world.items() if self.b.world.get(*p).name != blk.name}
        self.assertEqual(changed, {(7, 1, 5), (7, 2, 5)} | set(self.b.windows.cells))

    def test_sunk_door_gets_a_step_down(self):
        b = compile_text(BOX + 'foundation: sunk, 1 deep\ndoor: front\n')
        self.assertEqual(b.door.at['front'][:2], (7, -1))
        step = b.world.get(7, -1, 4)                       # where the grass was
        self.assertEqual((step.name, step.get('facing')), ('stone_brick_stairs', '-z'))
        self.assertEqual(b.world.get(6, -1, 4).name, 'grass_block')

    def test_two_blocks_sunk_two_steps(self):
        b = compile_text(BOX + 'foundation: sunk, 2 deep\ndoor: front\n')
        self.assertEqual(b.world.get(7, -2, 4).name, 'stone_brick_stairs')
        self.assertEqual(b.world.get(7, -1, 3).name, 'stone_brick_stairs')
        self.assertNotIn((7, -1, 4), b.world)               # dug out over the lower step

    def test_door_and_window_spellings(self):
        for said in ('front, oak', 'oak, front', 'oak', 'front', 'oak door', 'front, oak door'):
            self.assertEqual(compile_text(BOX + f'door: {said}\n').door.block, 'oak_door', said)
        self.assertEqual(compile_text(BOX + 'door: spruce\n').door.block, 'spruce_door')
        for said in ('2 per wall, glass panes', 'glass panes, 2 per wall', '2 per wall',
                     '2 in each wall'):
            win = compile_text(BOX + f'windows: {said}\n').windows
            self.assertEqual((win.per_wall, win.block), (2, 'glass_pane'), said)

    def test_one_window_is_centred(self):
        b = compile_text(BOX + 'windows: 1 per wall\n')
        self.assertIn((7, 1, 5), b.windows.cells)
        self.assertIn((4, 1, 7), b.windows.cells)


class Step7Chimney(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step07_chimney.mason.yaml'))

    def test_column_outside_the_right_wall_at_the_back(self):
        c, box, w = self.b.chimney, self.b.box, self.b.world
        self.assertEqual((c.x, c.z), (box.x1 + 1, box.z1))
        self.assertEqual(c.top, self.b.roof.ridge_y + 2)
        self.assertEqual(c.top, 9)
        for y in range(0, c.top + 1):
            self.assertEqual(w.get(c.x, y, c.z).name, 'bricks', y)
        self.assertNotIn((c.x, c.top + 1, c.z), w)
        self.assertEqual(w.get(c.x, -1, c.z).name, 'grass_block')          # stands on the ground

    def test_only_the_column_changes_from_step6(self):
        six = compile_file(os.path.join(STEPS, 'step06_door_and_windows.mason.yaml'))
        c = self.b.chimney
        column = {(c.x, y, c.z) for y in range(0, c.top + 1)}
        changed = {p for p, blk in self.b.world.items()
                   if six.world.get(*p) is None or six.world.get(*p).name != blk.name}
        self.assertEqual(changed, column)

    def test_other_corners(self):
        for said, spot in (('front left', (3, 5)), ('left front', (3, 5)), ('back-left', (3, 9)),
                           ('front right, stone bricks', (11, 5))):
            c = compile_text(BOX + f'chimney: {said}\n').chimney
            self.assertEqual((c.x, c.z), spot, said)
        b = compile_text(BOX + 'chimney: back right\n')                  # no roof: 2 above the walls
        self.assertEqual((b.chimney.block, b.chimney.top), ('bricks', 5))


class Step8TwoStoreys(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step08_two_storeys.mason.yaml'))

    def test_two_storeys_of_four_with_a_floor_between(self):
        box, w = self.b.box, self.b.world
        self.assertEqual((box.storeys, box.height, box.base, box.top), (2, 4, 1, 9))
        self.assertEqual(box.storey_base(1), 6)
        layer = names_at(w, 5)                                 # the floor between
        for x in range(box.x0 + 1, box.x1):
            for z in range(box.z0 + 1, box.z1):
                self.assertEqual(layer[(x, z)], 'ladder' if (x, z) == (5, 8) else 'oak_planks', (x, z))
        self.assertEqual(layer[(box.x0 + 1, box.z0)], 'stone_bricks')   # wall all round it
        self.assertEqual(w.get(box.x0, 9, box.z0).name, 'oak_log')      # posts full height
        self.assertNotIn((7, 6, 7), w)                                  # room upstairs

    def test_windows_repeat_on_each_storey(self):
        cells = self.b.windows.cells
        self.assertEqual(len(cells), 16)
        low = sorted((x, z) for x, y, z in cells if y == 2)
        high = sorted((x, z) for x, y, z in cells if y == 7)
        self.assertEqual(low, high)
        self.assertEqual(self.b.world.get(7, 6, 5).name, 'stone_bricks')   # no door upstairs

    def test_ladder_climbs_through_the_floor(self):
        self.assertEqual(self.b.ladder, [(5, y, 8) for y in range(1, 6)])
        self.assertEqual(self.b.world.get(5, 3, 8).get('wall'), '+z')

    def test_roof_and_chimney_move_up_by_one_storey(self):
        self.assertEqual((self.b.roof.ridge_y, self.b.chimney.top), (12, 14))

    def test_only_the_storey_ladder_and_chimney_change_from_step7(self):
        seven = compile_file(os.path.join(STEPS, 'step07_chimney.mason.yaml'))
        w, up = self.b.world, 5                          # one storey and a floor
        ladder = set(self.b.ladder)
        for (x, y, z), blk in seven.world.items():
            if y < seven.box.top and (x, y, z) not in ladder:
                self.assertEqual(w.get(x, y, z).name, blk.name, (x, y, z))
            if y >= seven.box.top:                       # wall top, roof, chimney top: lifted
                self.assertEqual(w.get(x, y + up, z).name, blk.name, (x, y, z))

    def test_floor_line_sets_every_floor(self):
        b = compile_text(BOX + 'storeys: 2\nfloor: spruce planks\n')
        self.assertEqual(b.world.get(7, -1, 7).name, 'spruce_planks')
        self.assertEqual(b.world.get(7, 4, 7).name, 'spruce_planks')

    def test_storey_spellings(self):
        for said in ('2', '2 storeys'):
            self.assertEqual(compile_text(BOX + f'storeys: {said}\n').box.storeys, 2, said)
        self.assertEqual(compile_text(BOX + 'storey: 1\n').box.storeys, 1)
        b = compile_text('box: 7 wide, 5 deep, 4 tall per storey\nstoreys: 3\n')
        self.assertEqual((b.box.height, b.box.top, len(b.ladder)), (4, 13, 10))

    def test_one_storey_is_the_same_as_none(self):
        self.assertEqual(list(compile_text(BOX + 'storeys: 1\n').world.items()),
                         list(compile_text(BOX).world.items()))


class Step9Patio(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step09_patio.mason.yaml'))

    def test_deck_across_the_front_level_with_the_floor(self):
        p, box, w = self.b.patio, self.b.box, self.b.world
        self.assertEqual((p.depth, p.block, p.z0), (3, 'oak_planks', 2))
        for x in range(box.x0, box.x1 + 1):
            for z in range(2, box.z0):
                self.assertEqual(w.get(x, 0, z).name, 'oak_planks', (x, z))
                self.assertNotIn((x, 1, z), w)                         # open above
                self.assertEqual(w.get(x, -1, z).name, 'grass_block')  # on the ground
        self.assertNotIn((box.x0 - 1, 0, 3), w)                        # no wider than the box

    def test_step_down_at_the_patios_middle(self):
        w = self.b.world
        self.assertEqual(self.b.steps, [(7, 0, 1)])
        step = w.get(7, 0, 1)
        self.assertEqual((step.name, step.get('facing')), ('cobblestone_stairs', '+z'))
        self.assertNotIn((6, 0, 1), w)

    def test_only_the_patio_and_step_change_from_step8(self):
        eight = compile_file(os.path.join(STEPS, 'step08_two_storeys.mason.yaml'))
        box = self.b.box
        deck = {(x, 0, z) for x in range(box.x0, box.x1 + 1) for z in range(2, box.z0)}
        changed = {p for p in set(eight.world.blocks) | set(self.b.world.blocks)
                   if (eight.world.get(*p) and eight.world.get(*p).name) !=
                   (self.b.world.get(*p) and self.b.world.get(*p).name)}
        self.assertEqual(changed, deck | {(7, 0, 1)})

    def test_on_flat_ground_the_deck_replaces_the_grass(self):
        b = compile_text(BOX + 'patio: 2 deep\n')
        self.assertEqual(b.world.get(4, -1, 3).name, 'oak_planks')
        self.assertEqual(b.world.get(4, -1, 2).name, 'grass_block')
        self.assertEqual(b.steps, [])

    def test_two_blocks_raised_deck_on_solid_plinth_two_steps(self):
        b = compile_text(BOX + 'foundation: raised, 2 high\npatio: 2 deep\n')
        self.assertEqual(b.world.get(4, 1, 3).name, 'oak_planks')
        self.assertEqual(b.world.get(4, 0, 3).name, 'cobblestone')
        self.assertEqual(b.steps, [(7, 1, 2), (7, 0, 1)])

    def test_sunk_patio_is_dug_out_with_steps_up(self):
        b = compile_text(BOX + 'foundation: sunk, 1 deep\npatio: 2 deep, spruce planks\n')
        self.assertEqual(b.world.get(4, -2, 3).name, 'spruce_planks')
        self.assertNotIn((4, -1, 3), b.world)                            # dug out
        step = b.world.get(7, -1, 2)
        self.assertEqual((step.name, step.get('facing')), ('stone_brick_stairs', '-z'))

    def test_patio_spellings(self):
        for said in ('front, 3 deep, oak planks', 'oak planks, 3 deep', '3 deep', 'front',
                     '3 blocks deep, oak planks', '3'):
            p = compile_text(BOX + f'patio: {said}\n').patio
            self.assertEqual((p.depth, p.block), (3, 'oak_planks'), said)


def changed(a, b):
    """Positions whose block name differs between two Worlds (or is in one only)."""
    def name(w, p):
        blk = w.get(*p)
        return blk and blk.name
    return {p for p in set(a.blocks) | set(b.blocks) if name(a, p) != name(b, p)}


class Step10Stairs(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step10_stairs.mason.yaml'))

    def test_a_straight_flight_along_the_back_wall(self):
        st, w = self.b.stairs, self.b.world
        self.assertEqual(st.along, 'back')
        self.assertEqual(st.cells, [(5, 1, 8), (6, 2, 8), (7, 3, 8), (8, 4, 8)])
        for p in st.cells:
            blk = w.get(*p)
            self.assertEqual((blk.name, blk.get('facing')), ('oak_stairs', '+x'), p)

    def test_floor_above_open_over_all_but_the_lowest_stair(self):
        w = self.b.world
        self.assertEqual(w.get(5, 5, 8).name, 'oak_planks')          # over the lowest stair
        for x in (6, 7, 8):
            self.assertNotIn((x, 5, 8), w)                             # open
        self.assertEqual(w.get(9, 5, 8).name, 'oak_planks')          # step off onto it

    def test_headroom_over_every_stair(self):
        w = self.b.world
        for x, y, z in self.b.stairs.cells:
            self.assertNotIn((x, y + 1, z), w)
            self.assertNotIn((x, y + 2, z), w)

    def test_no_ladder_and_only_the_stairs_change_from_step9(self):
        nine = compile_file(os.path.join(STEPS, 'step09_patio.mason.yaml'))
        self.assertEqual(self.b.ladder, [])
        expect = set(nine.ladder) | set(self.b.stairs.cells) | {(6, 5, 8), (7, 5, 8), (8, 5, 8)}
        expect.add((6, 2, 9))           # since step 13: the back window behind a stair stays wall
        self.assertEqual(changed(nine.world, self.b.world), expect)

    def test_along_the_left_wall_when_the_back_is_too_short(self):
        b = compile_text('box: 5 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: spruce\n')
        self.assertEqual(b.stairs.along, 'left')
        self.assertEqual([(x, z) for x, _, z in b.stairs.cells], [(6, 5), (6, 6), (6, 7), (6, 8)])
        self.assertEqual(b.world.get(6, 0, 5).get('facing'), '+z')
        self.assertEqual(b.world.get(6, 0, 5).name, 'spruce_stairs')

    def test_three_storeys_a_flight_each(self):
        b = compile_text(BOX + 'storeys: 3\nstairs: oak stairs\n')
        self.assertEqual(len(b.stairs.cells), 8)
        self.assertEqual(b.stairs.cells[4], (5, 5, 8))


class Step11RoofStyles(unittest.TestCase):
    def setUp(self):
        self.three = compile_file(os.path.join(STEPS, 'step03_corners.mason.yaml'))
        self.hip = compile_file(os.path.join(STEPS, 'step11_hip_roof.mason.yaml'))
        self.shed = compile_file(os.path.join(STEPS, 'step11b_shed_roof.mason.yaml'))

    def test_only_the_roof_changes_from_step3(self):
        for b in (self.hip, self.shed):
            for p in changed(self.three.world, b.world):
                self.assertGreaterEqual(p[1], b.box.top, p)               # nothing below the eaves
                self.assertFalse(b.box.x0 <= p[0] <= b.box.x1 and b.box.z0 <= p[2] <= b.box.z1
                                 and p[1] == b.box.top, p)                # the walls' top untouched

    def test_hip_slopes_on_all_four_sides(self):
        w, r = self.hip.world, self.hip.roof
        self.assertEqual((r.style, r.ridge_y), ('hip', 6))
        for p, facing in (((7, 3, 4), '+z'), ((7, 3, 10), '-z'), ((3, 3, 7), '+x'), ((11, 3, 7), '-x'),
                          ((4, 4, 7), '+x'), ((10, 4, 7), '-x'), ((5, 5, 7), '+x')):
            blk = w.get(*p)
            self.assertEqual((blk.name, blk.get('facing')), ('oak_stairs', facing), p)
        ridge = {p for p, n in names_at(w, 6).items()}
        self.assertEqual(ridge, {(6, 7), (7, 7), (8, 7)})               # a short slab ridge
        self.assertEqual(set(names_at(w, 6).values()), {'oak_slab'})

    def test_hip_has_no_gable_ends(self):
        walls = {p for p, b in self.hip.world.items() if b.name == 'stone_bricks'}
        self.assertEqual({p for p in walls if p[1] > self.hip.box.top}, set())

    def test_shed_rises_to_the_back(self):
        # Since step 13 a shed climbs 1 for every 2 back: stairs and slabs in turn.
        w, r, box = self.shed.world, self.shed.roof, self.shed.box
        self.assertEqual((r.style, r.ridge_y), ('shed', 6))
        for k, z in enumerate(range(4, 11)):                            # front overhang to back overhang
            blk = w.get(7, 3 + (k + 1) // 2, z)
            self.assertEqual(blk.name, 'oak_slab' if k % 2 else 'oak_stairs', z)
            if not k % 2:
                self.assertEqual(blk.get('facing'), '+z', z)
        self.assertEqual(w.get(7, 5, box.z1).name, 'stone_bricks')      # back wall filled up to it
        self.assertNotIn((7, 6, box.z1 - 1), w)
        self.assertEqual(w.get(box.x0, 4, 7).name, 'stone_bricks')      # sides filled under the slope
        self.assertEqual(w.get(box.x0, 5, 7).name, 'oak_slab')

    def test_square_box_hip_meets_at_a_point(self):
        b = compile_text('box: 5 wide, 5 deep, 3 tall\nroof: hip\n')
        self.assertEqual(names_at(b.world, b.roof.ridge_y), {(7, 7): 'oak_slab'})


class RefinementAfterStep7(unittest.TestCase):
    def test_site_may_be_left_out(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\n')
        self.assertEqual(list(b.world.items()), list(compile_text(BOX).world.items()))

    def test_singular_and_plural_words(self):
        b = compile_text(BOX + 'window: 1 per wall\ncorner: oak logs\ndoors: front\n')
        self.assertEqual((b.windows.per_wall, b.box.corners, b.door.block),
                         (1, 'oak_log', 'oak_door'))

    def test_each_line_is_kept_as_written(self):
        b = compile_file(os.path.join(STEPS, 'step07_chimney.mason.yaml'))
        self.assertEqual(b.said['windows'], '2 per wall, glass panes')
        self.assertEqual(b.said['chimney'], 'back right, bricks')

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class RefinementAfterStep9(unittest.TestCase):
    def test_american_spelling_of_storeys(self):
        for word in ('stories', 'story', 'Storeys'):
            self.assertEqual(compile_text(BOX + f'{word}: 2\n').box.storeys, 2, word)

    def test_singular_block_names(self):
        b = compile_text(BOX.replace('stone bricks', 'stone brick') + 'windows: 1 per wall, glass pane\n'
                         'patio: oak plank\n')
        self.assertEqual((b.box.walls, b.windows.block, b.patio.block),
                         ('stone_bricks', 'glass_pane', 'oak_planks'))

    def test_a_wood_alone_means_its_planks(self):
        b = compile_text(BOX + 'patio: front, 3 deep, oak\nfloor: spruce\n')
        self.assertEqual((b.patio.block, b.box.floor), ('oak_planks', 'spruce_planks'))

    def test_floor_number_points_to_storeys(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'floors: 2\n', 'h.mason')
        self.assertIn("write 'storeys: 2'", str(cm.exception))

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class Step12Wing(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step12_wing.mason.yaml'))

    def test_the_house_is_centred_and_the_wing_shares_the_right_wall(self):
        box, wb = self.b.box, self.b.wing.box
        self.assertEqual((box.x0, box.x1, box.z0, box.z1), (2, 8, 5, 9))   # 7 + 5 = 12 wide, centred
        self.assertEqual((wb.x0, wb.x1, wb.z0, wb.z1), (8, 13, 7, 9))      # back walls in line

    def test_wing_walls_corners_and_floor(self):
        w = self.b.world
        for x in range(9, 13):
            self.assertEqual(w.get(x, 0, 7).name, 'stone_bricks', x)       # its front wall
            self.assertEqual(w.get(x, -1, 8).name, 'stone_bricks', x)      # its floor
        for p in ((8, 0, 7), (13, 0, 7), (13, 0, 9)):
            self.assertEqual(w.get(*p).name, 'oak_log', p)                  # its corners
        self.assertNotIn((10, 0, 8), w)                                     # hollow

    def test_open_from_the_box_into_the_wing(self):
        w = self.b.world
        for y in range(4):
            self.assertNotIn((8, y, 8), w)                                  # the shared wall, opened
            self.assertEqual(w.get(8, y, 6).name, 'stone_bricks')           # the rest of it stays

    def test_wing_roof_is_lower_and_stops_at_the_box(self):
        w, r = self.b.world, self.b.roof
        self.assertEqual(r.ridge_y, 6)
        wing_ridge = {(x, z) for (x, z), n in names_at(w, 5).items() if n == 'oak_slab'}
        self.assertEqual(wing_ridge, {(x, 8) for x in range(9, 15)})        # 3 deep: a slab ridge at y = 5
        self.assertEqual(w.get(8, 5, 7).name, 'stone_bricks')               # the box's gable end, kept
        for x, y, z in ((9, 3, 6), (9, 4, 7), (14, 3, 10)):
            self.assertEqual(w.get(x, y, z).name, 'oak_stairs', (x, y, z))
        self.assertEqual(w.get(13, 4, 8).name, 'stone_bricks')              # the wing's own gable end

    def test_only_the_wing_changes_from_step3(self):
        three = compile_file(os.path.join(STEPS, 'step03_corners.mason.yaml'))
        moved = World()
        for (x, y, z), blk in three.world.items():                       # the house moved 2 left
            if y >= 0:
                moved.put(x - 2, y, z, blk.name)
        mine = World()
        for p, blk in self.b.world.items():
            if p[1] >= 0:
                mine.put(*p, blk.name)
        for x, y, z in changed(moved, mine):
            self.assertGreaterEqual(x, 8, (x, y, z))                        # the shared wall and east

    def test_left_wing(self):
        b = compile_text(BOX + 'wing: left, 4 wide, 5 deep\nroof: hip\n')
        self.assertEqual((b.wing.box.x0, b.wing.box.x1, b.box.x0), (2, 6, 6))
        self.assertNotIn((6, 0, 7), b.world)                                # opened on the left

    def test_wing_on_a_raised_two_storey_house(self):
        b = compile_text(BOX + 'foundation: raised, 1 high\nstoreys: 2\nwing: right, 4 wide, 5 deep\nwindows: 1 per wall\n')
        wb = b.wing.box
        self.assertEqual(b.world.get(wb.x1, 0, wb.z0).name, 'cobblestone')  # on the plinth
        self.assertEqual(b.world.get(wb.x0 + 2, 5, wb.z0 + 2).name, 'oak_planks')   # a floor between
        self.assertFalse([p for p in b.windows.cells if p[0] == b.box.x1])  # none in the shared wall


class RefinementAfterStep11(unittest.TestCase):
    def test_a_shed_says_which_side_is_high(self):
        plain = compile_text(BOX + 'roof: shed, oak\n')
        for said in ('shed, high at the back, oak', 'high at back, shed', 'shed, rising to the back'):
            b = compile_text(BOX + f'roof: {said}\n')
            self.assertEqual(list(b.world.items()), list(plain.world.items()), said)

    def test_other_names_for_roof_styles(self):
        for said, style in (('hipped', 'hip'), ('lean-to', 'shed'), ('Hipped, spruce', 'hip')):
            self.assertEqual(compile_text(BOX + f'roof: {said}\n').roof.style, style, said)

    def test_staircase_is_stairs(self):
        b = compile_text(BOX + 'storeys: 2\nstaircase: oak\n')
        self.assertEqual(b.stairs.block, 'oak_stairs')

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class RefinementAfterStep12(unittest.TestCase):
    def test_at_places_the_whole_house(self):
        b = compile_text(BOX + 'wing: left, 4 wide, 3 deep\nat: 1 from left, 2 from front\n')
        self.assertEqual((b.wing.box.x0, b.box.x0, b.box.z0), (1, 5, 2))
        b = compile_text(BOX + 'wing: right, 4 wide, 3 deep\nat: 1 from left, 2 from front\n')
        self.assertEqual((b.box.x0, b.wing.box.x1), (1, 11))

    def test_size_messages(self):
        for text, said in (('box: 7 wide, 5 deep\n', 'say how tall the box is'),
                           (BOX + 'wing: right, 3 tall\n', "a wing's storeys are as tall as the box's")):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class Step13WingDoorAndWindows(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step13_wing_door_and_windows.mason.yaml'))
        self.twelve = compile_file(os.path.join(STEPS, 'step12_wing.mason.yaml'))

    def test_a_door_in_the_front_and_one_in_the_wing_front(self):
        d, w = self.b.door, self.b.world
        self.assertEqual(d.places, ['front', 'wing front'])
        self.assertEqual(d.cells, [(5, 0, 5), (10, 0, 7)])
        for x, y, z in d.cells:
            self.assertEqual(w.get(x, y, z).name, 'oak_door')
            self.assertEqual(w.get(x, y + 1, z).name, 'oak_door')

    def test_windows_in_the_wing_walls_too(self):
        cells = set(self.b.windows.cells)
        self.assertEqual({p for p in cells if p[0] > 8},
                         {(12, 1, 7), (10, 1, 9), (12, 1, 9), (13, 1, 8)})   # front, back, side
        self.assertFalse([p for p in cells if p[0] == 8])                   # the shared wall: none
        self.assertEqual({p for p in cells if p[0] < 8},
                         {(3, 1, 5), (7, 1, 5), (4, 1, 9), (6, 1, 9), (2, 1, 6), (2, 1, 8)})

    def test_only_doors_and_windows_change_from_step12(self):
        upper = {(x, y + 1, z) for x, y, z in self.b.door.cells}
        self.assertEqual(changed(self.twelve.world, self.b.world),
                         set(self.b.door.cells) | upper | set(self.b.windows.cells))

    def test_a_short_wall_gets_as_many_as_fit(self):
        b = compile_text(BOX + 'door: front\nwindows: 3 per wall\n')
        front = [p for p in b.windows.cells if p[2] == b.box.z0]
        self.assertEqual(len(front), 2)                                     # 2 fit beside the door
        self.assertEqual(len([p for p in b.windows.cells if p[2] == b.box.z1]), 3)

    def test_no_window_behind_a_stair(self):
        b = compile_file(os.path.join(STEPS, 'step10_stairs.mason.yaml'))
        self.assertNotIn((6, 2, 9), b.windows.cells)                        # stair at (6, 2, 8)
        self.assertEqual(b.world.get(6, 2, 9).name, 'stone_bricks')
        self.assertIn((8, 2, 9), b.windows.cells)                           # its stair is 2 higher
        self.assertIn((6, 7, 9), b.windows.cells)                           # the upper storey keeps it

    def test_wing_door_on_a_raised_house_gets_a_step(self):
        b = compile_text(BOX + 'foundation: raised, 1 high\nwing: right, 4 wide, 3 deep\ndoors: wing front, spruce\n')
        self.assertEqual(b.door.cells, [(10, 1, 7)])
        self.assertEqual(b.world.get(10, 0, 6).name, 'cobblestone_stairs')
        self.assertEqual(b.world.get(5, 1, 5).name, 'stone_bricks')    # no front door: wall

    def test_label_quotes_the_word_as_written(self):
        self.assertEqual(self.b.words['door'], 'doors')
        self.assertEqual(self.b.said['door'], 'front and wing front, oak')

    def test_door_words(self):
        for said, places in (('oak', ['front']), ('wing, oak', ['wing front']),
                             ('wing front, front', ['wing front', 'front'])):
            b = compile_text(BOX + 'wing: right, 4 wide, 3 deep\n' + f'door: {said}\n')
            self.assertEqual(b.door.places, places, said)


class Step14FlatRoof(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step14_flat_roof.mason.yaml'))

    def test_one_layer_of_slabs_with_an_overhang(self):
        w, r, box = self.b.world, self.b.roof, self.b.box
        self.assertEqual((r.style, r.ridge_y), ('flat', 4))
        top = names_at(w, 4)
        self.assertEqual(set(top), {(x, z) for x in range(box.x0 - 1, box.x1 + 2)
                                    for z in range(box.z0 - 1, box.z1 + 2)})
        self.assertEqual(set(top.values()), {'oak_slab'})
        self.assertEqual(names_at(w, 5), {})                                 # nothing above it

    def test_only_the_roof_changes_from_step3(self):
        three = compile_file(os.path.join(STEPS, 'step03_corners.mason.yaml'))
        roof3 = {p for p, _ in three.world.items() if p[1] >= 3 and three.world.get(*p).name
                 in ('oak_stairs', 'oak_slab')} | {p for p, blk in three.world.items()
                                                   if p[1] > 3}
        roof14 = {(x, 4, z) for (x, z) in names_at(self.b.world, 4)}
        self.assertEqual(changed(three.world, self.b.world), roof3 | roof14)

    def test_flat_roof_on_a_wing_and_a_chimney(self):
        b = compile_text(BOX + 'wing: left, 4 wide, 3 deep\nroof: flat, spruce\nchimney: back right\n')
        self.assertEqual(b.world.get(b.wing.box.x0, 4, b.wing.box.z1).name, 'spruce_slab')
        self.assertEqual(b.chimney.top, 6)


class Step15Balcony(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step15_balcony.mason.yaml'))

    def test_the_upper_floor_carried_out_over_the_patio(self):
        w, box, p = self.b.world, self.b.box, self.b.patio
        self.assertEqual((box.x0, box.x1, p.z0, box.z0), (4, 10, 2, 5))
        for x in range(4, 11):
            for z in range(2, 5):
                self.assertEqual(w.get(x, 5, z).name, 'oak_planks', (x, z))   # level with y = 5
                for y in range(1, 5):
                    self.assertNotIn((x, y, z), w)                           # headroom on the patio

    def test_a_fence_round_its_edge(self):
        w = self.b.world
        fence = {(x, z) for (x, z), n in names_at(w, 6).items() if n == 'oak_fence'}
        self.assertEqual(fence, {(x, 2) for x in range(4, 11)} | {(4, 3), (4, 4), (10, 3), (10, 4)})

    def test_a_door_onto_it_above_the_front_door(self):
        w, bal = self.b.world, self.b.balcony
        self.assertEqual(bal.door, (7, 6, 5))
        self.assertEqual((w.get(7, 6, 5).name, w.get(7, 7, 5).name), ('oak_door', 'oak_door'))

    def test_only_the_balcony_changes_from_step10(self):
        ten = compile_file(os.path.join(STEPS, 'step10_stairs.mason.yaml'))
        expect = {(x, 5, z) for x in range(4, 11) for z in range(2, 5)}
        expect |= {(x, 6, z) for x, z in [(x, 2) for x in range(4, 11)] + [(4, 3), (4, 4), (10, 3), (10, 4)]}
        expect |= {(7, 6, 5), (7, 7, 5)}
        self.assertEqual(changed(ten.world, self.b.world), expect)

    def test_fence_follows_the_wood(self):
        b = compile_text(BOX + 'storeys: 2\npatio: front\nbalcony: spruce\n')
        self.assertEqual((b.balcony.block, b.balcony.fence), ('spruce_planks', 'spruce_fence'))
        self.assertEqual(b.world.get(*b.balcony.door).name, 'oak_door')     # no door line: oak

    def test_balcony_needs_storeys_and_a_patio(self):
        for text, said in ((BOX + 'patio: front\nbalcony: oak\n', "add 'storeys: 2'"),
                           (BOX + 'storeys: 2\nbalcony: oak\n', "add 'patio: front'"),
                           (BOX + 'storeys: 2\npatio: front\nbalcony: back\n', 'only go at the front')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep14(unittest.TestCase):
    def test_a_roof_block_may_be_named_as_slabs(self):
        plain = compile_text(BOX + 'roof: flat, oak\n')
        for said in ('flat, oak slabs', 'flat, oak slab', 'oak stairs, flat'):
            b = compile_text(BOX + f'roof: {said}\n')
            self.assertEqual(list(b.world.items()), list(plain.world.items()), said)
        self.assertEqual(compile_text(BOX + 'roof: gable, spruce slabs\n').roof.block, 'spruce_stairs')

    def test_front_of_the_wing(self):
        b = compile_text(BOX + 'wing: right, 4 wide, 3 deep\ndoor: front of the wing\n')
        self.assertEqual(b.door.places, ['wing front'])

    def test_count_lines(self):
        self.assertEqual(compile_text(BOX + 'foundation: sunk, 2 deep\nstoreys: 2 storeys\n').sunk, 2)
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'storeys: 2 floors\n')
        self.assertIn("like 'storeys: 2'", str(cm.exception))

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class RefinementAfterStep15(unittest.TestCase):
    def test_deck_is_patio(self):
        a = compile_text(BOX + 'deck: front, 3 deep, oak\n')
        b = compile_text(BOX + 'patio: front, 3 deep, oak\n')
        self.assertEqual(list(a.world.items()), list(b.world.items()))

    def test_balcony_alone_keeps_windows_clear_of_its_door(self):
        b = compile_text(BOX + 'storeys: 2\npatio: front\nbalcony: oak\nwindows: 2 per wall\n')
        bx = b.balcony.door[0]
        self.assertFalse([p for p in b.windows.cells if p[2] == b.box.z0 and abs(p[0] - bx) <= 1])

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class Step16BackDoor(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step16_back_door.mason.yaml'))

    def test_a_door_in_the_middle_of_the_back_wall(self):
        w, d = self.b.world, self.b.door
        self.assertEqual(d.at, {'front': (7, 1, 5), 'back': (7, 1, 9)})
        for y, half in ((1, 'lower'), (2, 'upper')):
            blk = w.get(7, y, 9)
            self.assertEqual((blk.name, blk.props['facing'], blk.props['half']), ('oak_door', '+z', half))

    def test_a_step_down_behind_it(self):
        step = self.b.world.get(7, 0, 10)
        self.assertEqual((step.name, step.props['facing']), ('cobblestone_stairs', '-z'))
        self.assertIn((7, 0, 10), self.b.steps)

    def test_only_the_back_door_changes_from_step6(self):
        six = compile_file(os.path.join(STEPS, 'step06_door_and_windows.mason.yaml'))
        door_and_step = {(7, 1, 9), (7, 2, 9), (7, 0, 10)}
        windows_move = {(6, 2, 9), (8, 2, 9), (5, 2, 9), (9, 2, 9)}   # out to keep clear of the door
        self.assertEqual(changed(six.world, self.b.world), door_and_step | windows_move)
        back = sorted(p for p in self.b.windows.cells if p[2] == 9)
        self.assertEqual(back, [(5, 2, 9), (9, 2, 9)])

    def test_sunk_back_door_has_a_step_cut_up(self):
        b = compile_text(BOX + 'foundation: sunk, 1 deep\ndoors: front, back\n')
        step = b.world.get(7, -1, 10)
        self.assertEqual((step.name, step.props['facing']), ('stone_brick_stairs', '+z'))
        self.assertEqual(b.world.get(7, -1, 11).name, 'grass_block')   # one step up to the grass

    def test_back_door_alone_and_spellings(self):
        for said in ('back', 'back, oak', 'oak, back'):
            self.assertEqual(compile_text(BOX + f'door: {said}\n').door.places, ['back'], said)

    def test_stairs_move_to_the_left_wall_or_say_why(self):
        b = compile_text('box: 7 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: oak\ndoors: front, back\n')
        self.assertEqual(b.stairs.along, 'left')
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'storeys: 2\nstairs: oak\ndoors: front, back\n')
        self.assertIn('block the back door', str(cm.exception))

    def test_no_room_behind(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'at: 2 from left, 11 from front\nfoundation: raised, 1 high\ndoors: front, back\n')
        self.assertIn('back step', str(cm.exception))


class Step17Parapet(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step17_parapet.mason.yaml'))

    def test_a_ring_of_wall_round_the_slabs(self):
        w, box = self.b.world, self.b.box
        self.assertTrue(self.b.roof.parapet)
        top = names_at(w, 4)
        ring = {(x, z) for x in range(4, 11) for z in range(5, 10) if x in (4, 10) or z in (5, 9)}
        inside = {(x, z) for x in range(5, 10) for z in range(6, 9)}
        self.assertEqual(set(top), ring | inside)                   # no overhang
        self.assertEqual({top[p] for p in ring}, {'stone_bricks'})
        self.assertEqual({top[p] for p in inside}, {'oak_slab'})
        self.assertEqual(names_at(w, 5), {})

    def test_only_the_roof_edge_changes_from_step14(self):
        f = compile_file(os.path.join(STEPS, 'step14_flat_roof.mason.yaml'))
        box = f.box
        overhang = {(x, 4, z) for x in range(3, 12) for z in range(4, 11)
                    if x in (3, 11) or z in (4, 10)}
        ring = {(x, 4, z) for x in range(4, 11) for z in range(5, 10) if x in (4, 10) or z in (5, 9)}
        self.assertEqual(changed(f.world, self.b.world), overhang | ring)

    def test_parapet_on_a_wing_and_a_chimney(self):
        b = compile_text(BOX + 'wing: right, 4 wide, 3 deep\nroof: flat, parapet\nchimney: back left\n')
        wb = b.wing.box
        self.assertEqual(b.world.get(wb.x1, 4, wb.z0).name, 'stone_bricks')
        self.assertEqual(b.world.get(wb.x1 - 1, 4, wb.z0 + 1).name, 'oak_slab')
        self.assertNotIn((wb.x1 + 1, 4, wb.z0), b.world)
        self.assertEqual(b.chimney.top, 6)

    def test_parapet_only_on_a_flat_roof(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'roof: gable, oak, parapet\n')
        self.assertIn('only a flat roof has a parapet', str(cm.exception))
        self.assertTrue(compile_text(BOX + 'roof: parapet, flat\n').roof.parapet)


class Step18RoofedPatio(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step18_roofed_patio.mason.yaml'))

    def test_a_lean_to_over_the_patio(self):
        w, p = self.b.world, self.b.patio
        self.assertEqual((p.roofed, p.z0, p.roof_y), (True, 2, (5, 6)))
        for x in range(4, 11):                          # down from the wall, stairs and slabs in turn
            self.assertEqual((w.get(x, 6, 4).name, w.get(x, 6, 4).props['facing']), ('oak_stairs', '+z'))
            self.assertEqual(w.get(x, 6, 3).name, 'oak_slab')
            self.assertEqual(w.get(x, 5, 2).name, 'oak_stairs')
        self.assertEqual(w.get(5, 7, 5).name, 'glass_pane')    # under the upper windows

    def test_on_two_fence_posts(self):
        w, p = self.b.world, self.b.patio
        self.assertEqual(p.posts, [(4, 2), (10, 2)])
        for x, z in p.posts:
            self.assertEqual({w.get(x, y, z).name for y in range(1, 5)}, {'oak_fence'})

    def test_only_the_patio_roof_changes_from_step9(self):
        nine = compile_file(os.path.join(STEPS, 'step09_patio.mason.yaml'))
        expect = {(x, y, z) for x in range(4, 11) for y, z in ((5, 2), (6, 3), (6, 4))}
        expect |= {(x, y, 2) for x in (4, 10) for y in range(1, 5)}
        self.assertEqual(changed(nine.world, self.b.world), expect)

    def test_one_storey_meets_the_eaves(self):
        b = compile_text(BOX + 'foundation: raised, 1 high\nroof: gable\npatio: front, 3 deep, roofed\n')
        self.assertEqual(b.patio.roof_y, (3, 4))        # the top row is the gable's front eave row
        self.assertEqual(b.world.get(7, 4, 4).name, 'oak_stairs')
        self.assertEqual(b.world.get(4, 1, 2).name, 'oak_fence')

    def test_spellings_and_wood(self):
        for said in ('roofed', 'covered, 3 deep', 'spruce, roofed'):
            self.assertTrue(compile_text(BOX + f'patio: {said}\n').patio.roofed, said)
        b = compile_text(BOX + 'patio: spruce, roofed\n')
        self.assertEqual(b.world.get(b.box.x0, 0, b.patio.z0).name, 'spruce_fence')

    def test_errors(self):
        for text, said in ((BOX + 'storeys: 2\npatio: roofed\nbalcony: oak\n', "can't have a balcony"),
                           (BOX + 'at: 4 from left, 8 from front\npatio: 6 deep, roofed\n', 'make the patio less deep')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep18(unittest.TestCase):
    def test_and_separates_parts(self):
        for a, b in (('doors: front and back, oak', 'doors: front, back, oak'),
                     ('at: 2 from left and 3 from front', 'at: 2 from left, 3 from front'),
                     ('patio: 3 deep and roofed', 'patio: 3 deep, roofed')):
            self.assertEqual(list(compile_text(BOX + a + '\n').world.items()),
                             list(compile_text(BOX + b + '\n').world.items()), a)

    def test_flag_spellings(self):
        self.assertTrue(compile_text(BOX + 'roof: flat, with a parapet\n').roof.parapet)
        self.assertTrue(compile_text(BOX + 'patio: with a roof\n').patio.roofed)

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class Step19SideDoor(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step19_side_door.mason.yaml'))

    def test_a_door_in_the_middle_of_the_left_wall(self):
        w, d = self.b.world, self.b.door
        self.assertEqual(d.at, {'front': (7, 1, 5), 'left': (4, 1, 7)})
        for y, half in ((1, 'lower'), (2, 'upper')):
            blk = w.get(4, y, 7)
            self.assertEqual((blk.name, blk.props['facing'], blk.props['half']), ('oak_door', '-x', half))

    def test_its_own_step_down_beside_the_house(self):
        step = self.b.world.get(3, 0, 7)
        self.assertEqual((step.name, step.props['facing']), ('cobblestone_stairs', '+x'))
        self.assertEqual(self.b.steps, [(3, 0, 7), (7, 0, 4)])     # the front step stays last

    def test_only_the_side_door_changes_from_step6(self):
        six = compile_file(os.path.join(STEPS, 'step06_door_and_windows.mason.yaml'))
        door_and_step = {(4, 1, 7), (4, 2, 7), (3, 0, 7)}
        windows_go = {(4, 2, 6), (4, 2, 8)}           # no room beside the door on a 5-deep wall
        self.assertEqual(changed(six.world, self.b.world), door_and_step | windows_go)
        self.assertFalse([p for p in self.b.windows.cells if p[0] == 4])

    def test_right_door_and_sunk_step(self):
        b = compile_text('box: 7 wide, 9 deep, 4 tall\nfoundation: sunk, 1 deep\ndoors: right\nwindows: 2 per wall\n')
        x, y, z = b.door.at['right']
        self.assertEqual((x, z), (b.box.x1, 7))
        self.assertEqual(b.world.get(x, 0, z).props['facing'], '+x')
        step = b.world.get(x + 1, -1, z)
        self.assertEqual((step.name, step.props['facing']), ('stone_brick_stairs', '+x'))
        right = sorted(p[2] for p in b.windows.cells if p[0] == x)
        self.assertFalse([zz for zz in right if abs(zz - z) <= 1])   # clear of the door
        self.assertEqual(len(right), 2)

    def test_stairs_keep_off_the_block_inside_a_door(self):
        b = compile_text('box: 7 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: oak\ndoors: front and left\n')
        self.assertEqual(b.stairs.along, 'back')
        b = compile_text('box: 7 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: oak\ndoors: back and right\n')
        self.assertEqual(b.stairs.along, 'left')
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: oak\ndoors: back and left\n')
        self.assertIn('block the back door', str(cm.exception))
        b = compile_text('box: 13 wide, 5 deep, 4 tall\nstoreys: 2\nstairs: oak\ndoors: back\n')
        self.assertEqual(b.stairs.along, 'back')       # the flight stops short of the door

    def test_errors(self):
        for text, said in ((BOX + 'wing: right, 4 wide, 3 deep\ndoors: right\n', 'shared with the wing'),
                           (BOX + 'at: 0 from left, 4 from front\nfoundation: raised, 1 high\ndoors: left\n', 'left step'),
                           (BOX + 'doors: wing left\n', 'front, back, left or right wall')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class Step20BalconyOnPosts(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step20_balcony_on_posts.mason.yaml'))

    def test_the_upper_floor_out_over_the_grass(self):
        w, bal = self.b.world, self.b.balcony
        self.assertEqual((bal.on_posts, bal.z0, bal.door), (True, 2, (7, 6, 5)))
        for x in range(4, 11):
            for z in range(2, 5):
                self.assertEqual(w.get(x, 5, z).name, 'oak_planks', (x, z))
        fence = {(x, z) for (x, z), n in names_at(w, 6).items() if n == 'oak_fence'}
        self.assertEqual(fence, {(x, 2) for x in range(4, 11)} | {(4, 3), (4, 4), (10, 3), (10, 4)})

    def test_a_post_at_each_outer_corner_from_the_ground(self):
        w, bal = self.b.world, self.b.balcony
        self.assertEqual(bal.posts, [(4, 2), (10, 2)])
        for x, z in bal.posts:
            self.assertEqual({w.get(x, y, z).name for y in range(0, 5)}, {'oak_fence'})
        self.assertEqual(w.get(4, -1, 2).name, 'grass_block')

    def test_only_the_balcony_and_posts_change_from_step8(self):
        eight = compile_file(os.path.join(STEPS, 'step08_two_storeys.mason.yaml'))
        expect = {(x, 5, z) for x in range(4, 11) for z in range(2, 5)}
        expect |= {(x, 6, z) for x, z in [(x, 2) for x in range(4, 11)] + [(4, 3), (4, 4), (10, 3), (10, 4)]}
        expect |= {(7, 6, 5), (7, 7, 5)}
        expect |= {(x, y, 2) for x in (4, 10) for y in range(0, 5)}
        self.assertEqual(changed(eight.world, self.b.world), expect)

    def test_over_the_patio_unchanged_and_posts_on_the_deck(self):
        base = BOX + 'foundation: raised, 1 high\nstoreys: 2\npatio: front\n'
        plain = compile_text(base + 'balcony: oak\n')
        self.assertEqual(plain.balcony.posts, [])
        posts = compile_text(base + 'balcony: oak, on posts\n')
        self.assertEqual(changed(plain.world, posts.world), {(x, y, 2) for x in (4, 10) for y in range(1, 5)})

    def test_errors(self):
        for text, said in ((BOX + 'storeys: 2\nbalcony: oak\n', "or write 'balcony: front, on posts'"),
                           (BOX + 'balcony: on posts\n', "add 'storeys: 2'"),
                           (BOX + 'at: 4 from left, 2 from front\nstoreys: 2\nbalcony: on posts\n',
                            'no room on the site for the balcony')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep20(unittest.TestCase):
    def test_a_place_may_say_wall_side_or_corner(self):
        for a, b in (('doors: the front wall and left side, oak', 'doors: front and left, oak'),
                     ('door: the back wall', 'door: back'),
                     ('chimney: the back right corner', 'chimney: back right'),
                     ('patio: the front, 3 deep', 'patio: front, 3 deep')):
            self.assertEqual(list(compile_text(BOX + a + '\n').world.items()),
                             list(compile_text(BOX + b + '\n').world.items()), a)

    def test_a_block_called_wall_is_still_a_block(self):
        self.assertEqual(compile_text(BOX + 'corners: cobblestone wall\n').box.corners, 'cobblestone_wall')

    def test_every_step_file_still_compiles(self):
        for name in sorted(os.listdir(STEPS)):
            if name.endswith('.mason'):
                compile_file(os.path.join(STEPS, name))


class Step21TimberUpstairs(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step21_timber_upstairs.mason.yaml'))

    def test_stone_below_spruce_above(self):
        w, box = self.b.world, self.b.box
        self.assertEqual((box.walls, box.upstairs), ('stone_bricks', 'spruce_planks'))
        self.assertEqual(w.get(5, 1, 5).name, 'stone_bricks')      # ground storey front wall
        self.assertEqual(w.get(5, 4, 5).name, 'stone_bricks')
        self.assertEqual(w.get(6, 6, 5).name, 'spruce_planks')     # upper storey front wall
        self.assertEqual(w.get(4, 7, 7).name, 'spruce_planks')     # upper storey left wall
        self.assertEqual(w.get(4, 7, 5).name, 'oak_log')           # the corner posts run on up

    def test_a_beam_of_the_corners_block_under_the_upper_walls(self):
        w = self.b.world
        self.assertEqual(w.get(6, 5, 5).name, 'oak_log')
        self.assertEqual(w.get(6, 5, 5).get('axis'), 'x')
        self.assertEqual(w.get(4, 5, 7).get('axis'), 'z')
        self.assertEqual(w.get(6, 5, 7).name, 'oak_planks')        # the floor inside

    def test_gable_ends_are_the_upper_walls_block(self):
        self.assertEqual(self.b.world.get(4, 10, 7).name, 'spruce_planks')

    def test_only_the_upper_walls_and_beam_change_from_step8(self):
        eight = compile_file(os.path.join(STEPS, 'step08_two_storeys.mason.yaml'))
        diff = changed(eight.world, self.b.world)
        self.assertEqual({self.b.world.get(*p).name for p in diff}, {'spruce_planks', 'oak_log'})
        self.assertEqual(min(y for _, y, _ in diff), 5)
        self.assertEqual(len([p for p in diff if p[1] == 5]), 16)   # the beam, between the posts

    def test_upstairs_may_come_first_or_alone(self):
        for walls in ('upstairs spruce, stone bricks', 'spruce planks upstairs, stone bricks'):
            b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwalls: ' + walls + '\n')
            self.assertEqual((b.box.walls, b.box.upstairs), ('stone_bricks', 'spruce_planks'))
        b = compile_text(BOX.replace('walls: stone bricks', 'walls: spruce upstairs') + 'storeys: 2\n')
        self.assertEqual((b.box.walls, b.box.upstairs), ('stone_bricks', 'spruce_planks'))

    def test_errors(self):
        for text, said in (('box: 7 wide, 5 deep, 4 tall\nwalls: stone bricks, spruce upstairs\n',
                            "there is no upstairs: add 'storeys: 2'"),
                           ('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwalls: stone bricks, spruce\n',
                            "'spruce' is extra: write it like 'walls: stone bricks, cobblestone at the foot, spruce upstairs'")):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep21(unittest.TestCase):
    def test_a_word_that_belongs_on_another_line_says_which(self):
        for text, said in (('upstairs: spruce planks', "'walls: stone bricks, spruce upstairs'"),
                           ('beam: oak logs', "set it with 'corners: oak logs'")):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + text + '\n', 'house.mason')
            self.assertIn('house.mason:4:', str(cm.exception))
            self.assertIn(said, str(cm.exception))


class Step22Jetty(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step22_jetty.mason.yaml'))

    def test_the_upper_storey_sticks_out_one_at_the_front(self):
        w, box = self.b.world, self.b.box
        self.assertEqual((box.jetty, box.jetty_sides), (1, False))
        up = box.storey_box(1)
        self.assertEqual((up.x0, up.x1, up.z0, up.z1), (4, 10, 4, 9))
        self.assertEqual(w.get(6, 6, 4).name, 'spruce_planks')     # the upper front wall, 1 out
        self.assertEqual(w.get(4, 6, 4).name, 'oak_log')           # its corner post
        self.assertEqual(w.get(5, 7, 4).name, 'glass_pane')        # its window
        self.assertNotIn((6, 6, 5), w)                             # inside the upper storey now
        self.assertNotIn((6, 4, 4), w)                             # nothing under the overhang

    def test_the_floor_shows_underneath(self):
        w = self.b.world
        self.assertEqual(w.get(6, 5, 4).name, 'oak_log')           # the beam, over the grass
        self.assertEqual(w.get(6, 5, 5).name, 'oak_planks')        # the floor, on the ground wall
        self.assertEqual(w.get(6, 4, 5).name, 'stone_bricks')      # the ground wall stays put

    def test_only_the_upper_storey_and_roof_change_from_step21(self):
        one = compile_file(os.path.join(STEPS, 'step21_timber_upstairs.mason.yaml'))
        diff = changed(one.world, self.b.world)
        self.assertEqual(min(y for _, y, _ in diff), 5)
        self.assertEqual(self.b.roof.ridge_y, one.roof.ridge_y)

    def test_front_and_sides(self):
        b = compile_text(BOX + 'storeys: 2\njetty: front and sides\n')
        up = b.box.storey_box(1)
        self.assertEqual((up.x0, up.x1, up.z0, up.z1), (3, 11, 4, 9))
        self.assertEqual(b.world.get(3, 5, 6).name, 'stone_bricks')   # the floor, out at the side

    def test_wordings(self):
        for text in ('jetty: front', 'jetty: 1 block', 'jetty: 1 at the front', 'jetty: the front wall, 1'):
            b = compile_text(BOX + 'storeys: 2\n' + text + '\n')
            self.assertEqual((b.box.jetty, b.box.jetty_sides), (1, False), text)

    def test_errors(self):
        for text, said in (('jetty: front\n', "add 'storeys: 2'"),
                           ('storeys: 2\njetty: back\n', 'at the front, or the front and sides'),
                           ('storeys: 2\njetty: front, oak\n', "'oak' is extra"),
                           ('storeys: 2\njetty: front and sides\nwing: right, 3 wide, 3 deep\n', "can't have a wing"),
                           ('storeys: 2\njetty: front\nbalcony: on posts\n', "can't have a balcony"),
                           ('storeys: 2\njetty: front, sides\nchimney: back right\n', "can't have a chimney"),
                           ('storeys: 2\njetty: front\npatio: front, roofed\n', "can't have a roofed patio"),
                           ('storeys: 2\nat: 4 from left, 0 from front\njetty: front\n', 'off the site')):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep22(unittest.TestCase):
    def test_overhang_is_jetty(self):
        a = compile_text(BOX + 'storeys: 2\noverhang: 1 block at the front\n')
        b = compile_text(BOX + 'storeys: 2\njetty: 1 block at the front\n')
        self.assertEqual(list(a.world.items()), list(b.world.items()))

    def test_a_chimney_at_the_front_is_fine_with_a_front_jetty(self):
        b = compile_text(BOX + 'storeys: 2\njetty: front\nchimney: front right\n')
        self.assertEqual(b.world.get(11, 6, 5).name, 'bricks')


class Step23Cellar(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step23_cellar.mason.yaml'))

    def test_a_storey_under_the_ground_floor(self):
        w, box = self.b.world, self.b.box
        self.assertEqual((box.cellar, box.cellar_floor), (3, -4))
        for y in (-3, -2, -1):                                     # 3 clear, inside
            self.assertNotIn((6, y, 7), w)
            self.assertEqual(w.get(4, y, 7).name, 'stone_bricks')  # the walls' block round it
        self.assertEqual(w.get(6, -4, 7).name, 'stone_bricks')     # its floor
        self.assertEqual(w.get(6, 0, 7).name, 'stone_bricks')      # the ground floor over it
        self.assertEqual(w.get(4, 0, 7).name, 'cobblestone')       # the plinth keeps its block

    def test_earth_round_it_and_no_windows(self):
        w = self.b.world
        self.assertEqual(w.get(0, -4, 0).name, 'dirt')
        self.assertEqual(w.get(0, -1, 0).name, 'grass_block')
        self.assertFalse([p for p in self.b.windows.cells if p[1] < 0])

    def test_a_ladder_down_in_the_back_right_corner(self):
        self.assertEqual(self.b.cellar_ladder, [(9, y, 8) for y in range(-3, 1)])
        self.assertEqual(self.b.world.get(9, 0, 8).name, 'ladder')   # through the ground floor
        self.assertEqual(self.b.ladder[0], (5, 1, 8))                # the ladder up stays put

    def test_only_what_is_under_the_floor_changes_from_step22(self):
        jetty = compile_file(os.path.join(STEPS, 'step22_jetty.mason.yaml'))
        diff = changed(jetty.world, self.b.world)
        self.assertEqual(max(y for _, y, _ in diff), 0)
        self.assertEqual([p for p in diff if p[1] == 0], [(9, 0, 8)])   # the hole for the ladder

    def test_with_stairs_and_on_the_ground(self):
        b = compile_text(BOX + 'storeys: 2\nstairs: oak\ncellar: 3\n')
        self.assertEqual(b.box.cellar_floor, -5)
        self.assertEqual(b.cellar_ladder[-1], (9, -1, 8))
        self.assertNotIn((9, 0, 8), b.world)                          # nothing in the way at the top
        self.assertEqual(compile_text(BOX + 'cellar: 2 blocks tall\n').box.cellar, 2)

    def test_errors(self):
        for text, said in (('foundation: sunk, 1 deep\ncellar: 3 tall\n', 'sunk or have a cellar, not both'),
                           ('cellar: deep\n', "like 'cellar: 3 tall'")):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep23(unittest.TestCase):
    def test_basement_is_cellar(self):
        self.assertEqual(list(compile_text(BOX + 'basement: 3 tall\n').world.items()),
                         list(compile_text(BOX + 'cellar: 3 tall\n').world.items()))

    def test_a_cellar_on_the_storeys_line_says_where_it_goes(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'storeys: 2 and a cellar\n')
        self.assertIn("a line of its own, like 'cellar: 3 tall'", str(cm.exception))


class Step24TileRoof(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step24_tile_roof.mason.yaml'))

    def test_a_deepslate_tile_roof_and_calcite_upstairs(self):
        w = self.b.world
        self.assertEqual(self.b.roof.block, 'deepslate_tile_stairs')
        self.assertEqual(self.b.roof.ridge_y, 12)
        self.assertEqual(w.get(7, 7, 4).name, 'calcite')            # the jettied upper front wall
        self.assertEqual(w.get(7, 3, 5).name, 'stone_bricks')       # the ground storey stays stone

    def test_only_the_roof_and_upper_walls_change_from_step23(self):
        cellar = compile_file(os.path.join(STEPS, 'step23_cellar.mason.yaml'))
        diff = changed(cellar.world, self.b.world)
        self.assertEqual({self.b.world.get(*p).name for p in diff}, {'deepslate_tile_stairs', 'calcite'})
        self.assertEqual({cellar.world.get(*p).name for p in diff}, {'oak_stairs', 'spruce_planks'})

    def test_every_style_takes_stone_stairs_and_slabs(self):
        for style in ('gable', 'hip', 'shed', 'flat'):
            names = {blk.name for _, blk in compile_text(BOX + f'roof: {style}, deepslate tiles\n').world.items()}
            self.assertIn('deepslate_tile_slab', names, style)    # 7 x 5: every style has slabs
            self.assertEqual(style == 'flat', 'deepslate_tile_stairs' not in names, style)
        self.assertEqual(compile_text(BOX + 'roof: flat, deepslate tile slabs\n').roof.block,
                         'deepslate_tile_stairs')
        self.assertEqual(compile_text(BOX + 'roof: hip, stone bricks\n').roof.block, 'stone_brick_stairs')

    def test_a_block_without_stairs_or_slabs(self):
        for text, said in (('roof: gable, stone\n', "no slabs of 'stone'"),
                           ('roof: gable, glass\n', "no stairs or slabs of 'glass'")):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep24(unittest.TestCase):
    def test_a_block_without_slabs_suggests_one_with_both(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'roof: gable, stone\n')
        self.assertIn("Did you mean 'stone brick'", str(cm.exception))
        self.assertEqual(compile_text(BOX + 'roof: gable, stone brick\n').roof.block, 'stone_brick_stairs')


class Step25BaseCourse(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step25_base_course.mason.yaml'))

    def test_the_bottom_row_of_wall_is_cobblestone(self):
        w, box = self.b.world, self.b.box
        self.assertEqual((box.foot, box.base), ('cobblestone', 1))
        for p in ((4, 1, 5), (5, 1, 5), (10, 1, 9), (4, 1, 7)):   # corners included: a band under the posts
            self.assertEqual(w.get(*p).name, 'cobblestone', p)
        self.assertEqual(w.get(4, 2, 5).name, 'oak_log')            # the posts start above it
        self.assertEqual(w.get(5, 3, 5).name, 'stone_bricks')
        self.assertEqual(w.get(7, 1, 5).name, 'oak_door')           # the door cuts through it

    def test_only_the_foot_changes_from_step24(self):
        tiles = compile_file(os.path.join(STEPS, 'step24_tile_roof.mason.yaml'))
        diff = changed(tiles.world, self.b.world)
        self.assertEqual({p[1] for p in diff}, {1})
        self.assertEqual(len(diff), 2 * 7 + 2 * 5 - 4 - 1)          # the ring, less the door
        self.assertEqual({self.b.world.get(*p).name for p in diff}, {'cobblestone'})

    def test_on_the_ground_with_a_wing(self):
        b = compile_text(BOX.replace('stone bricks', 'stone bricks, cobblestone at the bottom') +
                         'wing: right, 4 wide, 3 deep\n')
        self.assertEqual(b.world.get(b.wing.box.x1, 0, b.wing.box.z0).name, 'cobblestone')
        self.assertEqual(b.world.get(b.box.x0, 1, b.box.z0).name, 'stone_bricks')
        self.assertNotIn((b.box.x1, 0, b.box.z1 - 1), b.world)      # the opening into the wing stays open

    def test_words(self):
        for text, said in (('base course: cobblestone\n', "'walls: stone bricks, cobblestone at the foot'"),
                           ('walls: stone bricks, cobblestone at the foot, mossy stone bricks at the foot\n',
                            "is extra")):
            with self.assertRaises(MasonError) as cm:
                compile_text('box: 7 wide, 5 deep, 4 tall\n' + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep25(unittest.TestCase):
    def test_a_sunk_box_has_its_foot_at_the_grass(self):
        b = compile_text(BOX.replace('stone bricks', 'stone bricks, cobblestone at the foot') + 'foundation: sunk, 1 deep\n')
        self.assertEqual(b.world.get(4, 0, 5).name, 'cobblestone')    # the lowest row that shows
        self.assertEqual(b.world.get(4, -1, 5).name, 'stone_bricks')  # below the grass


class Step26SideChimney(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step26_side_chimney.mason.yaml'))

    def test_a_stone_chimney_in_the_middle_of_the_left_wall(self):
        c, w = self.b.chimney, self.b.world
        self.assertEqual((c.wall, c.x, c.z, c.top), ('left', 3, 7, 14))   # 2 above the ridge at y = 12
        self.assertEqual({w.get(3, y, 7).name for y in range(15)}, {'stone_bricks'})

    def test_a_fire_in_the_wall_at_floor_level(self):
        w = self.b.world
        self.assertEqual(self.b.chimney.fire, (4, 1, 7))
        self.assertEqual(w.get(4, 1, 7).name, 'campfire')
        self.assertEqual(w.get(4, 2, 7).name, 'stone_bricks')        # the wall over it
        self.assertNotIn((5, 1, 7), w)                               # nothing in front of it

    def test_windows_keep_clear_of_the_hearth(self):
        left = [p for p in self.b.windows.cells if p[0] == 4]
        self.assertEqual(left, [(4, 7, 5)])                          # only upstairs, by the jettied front

    def test_only_the_chimney_and_its_windows_change_from_step25(self):
        base = compile_file(os.path.join(STEPS, 'step25_base_course.mason.yaml'))
        diff = changed(base.world, self.b.world)
        self.assertEqual({p for p in diff if p[0] == 11}, {(11, y, 9) for y in range(15)})   # the old one
        self.assertEqual({p for p in diff if p[0] == 3}, {(3, y, 7) for y in range(15)})     # the new one
        self.assertEqual({p for p in diff if p[0] == 4},
                         {(4, 1, 7), (4, 2, 6), (4, 2, 8), (4, 7, 5), (4, 7, 6), (4, 7, 8)})

    def test_back_wall_and_stairs_keep_clear(self):
        b = compile_text('box: 7 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: oak\nchimney: back, with a hearth\n')
        self.assertEqual(b.chimney.fire, (7, 0, 10))
        self.assertEqual(b.stairs.along, 'left')                      # the hearth pushes them off the back wall
        with self.assertRaises(MasonError) as cm:                     # and on a 5-deep box, there's nowhere else
            compile_text(BOX + 'storeys: 2\nstairs: oak\nchimney: back, with a hearth\n')
        self.assertIn('the stairs would block the hearth', str(cm.exception))
        b = compile_text(BOX + 'chimney: right wall, bricks, with a fireplace\n')
        self.assertEqual((b.chimney.x, b.world.get(10, 0, 7).name), (11, 'campfire'))
        self.assertFalse(compile_text(BOX + 'chimney: left, bricks\n').chimney.fire)   # no hearth asked

    def test_errors(self):
        for text, said in (('chimney: back right, with a hearth\n', 'a hearth is in the middle of a wall'),
                           ('door: front and left\nchimney: left\n', 'the left wall has a door'),
                           ('wing: left, 3 wide, 3 deep\nchimney: left\n', 'inside the wing'),
                           ('storeys: 2\njetty: front\nchimney: front\n', "can't have a chimney")):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep26(unittest.TestCase):
    def test_a_hearth_line_says_where_it_goes(self):
        for word in ('hearth', 'fireplace'):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'{word}: left\n')
            self.assertIn("goes on the chimney line, like 'chimney: left, stone bricks, with a hearth'",
                          str(cm.exception))

    def test_places_read_the_same_for_a_chimney_as_a_door(self):
        for said in ('left', 'the left wall', 'left side'):
            self.assertEqual(compile_text(BOX + f'chimney: {said}\n').chimney.place, 'left')
        for said in ('back right', 'right back', 'the back-right corner'):
            self.assertEqual(compile_text(BOX + f'chimney: {said}\n').chimney.place, 'back right')


class Step27SteepRoof(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step27_steep_roof.mason.yaml'))

    def test_two_up_for_each_one_in(self):
        w, r = self.b.world, self.b.roof
        self.assertEqual((r.pitch, r.ridge_y, self.b.chimney.top), ('steep', 15, 17))   # 3 higher than step 26
        for z, y in ((3, 9), (4, 11), (5, 13), (6, 15)):              # the front slope's stairs, x = 7
            self.assertEqual(w.get(7, y, z).name, 'deepslate_tile_stairs', (z, y))
            if z > 3:                                                 # a full block under each, but the overhang
                self.assertEqual(w.get(7, y - 1, z).name, 'deepslate_tiles', (z, y))
        self.assertNotIn((7, 8, 3), w)
        self.assertEqual(w.get(4, 13, 6).name, 'calcite')              # the gable end, filled up

    def test_only_the_roof_and_chimney_change_from_step26(self):
        base = compile_file(os.path.join(STEPS, 'step26_side_chimney.mason.yaml'))
        diff = changed(base.world, self.b.world)
        self.assertEqual(min(p[1] for p in diff), 10)                 # all above the walls' top (y = 9)
        self.assertTrue({self.b.world.get(*p).name for p in diff if p in self.b.world}
                        <= {'deepslate_tile_stairs', 'deepslate_tiles', 'calcite', 'stone_bricks'})

    def test_every_sloping_style(self):
        hip = compile_text(BOX + 'roof: hip, oak, pitch steep\n')
        self.assertEqual(hip.roof.ridge_y, 3 + 6)                     # 3 rings in, 2 up each
        self.assertEqual([hip.world.get(4, y, 7).name for y in (4, 5)], ['oak_planks', 'oak_stairs'])   # a sloping end
        shed = compile_text(BOX + 'roof: shed, oak, pitch steep\n')        # a shed: 1 up for each 1 back, all stairs
        self.assertEqual(shed.roof.ridge_y, 3 + 6)
        self.assertNotIn('oak_slab', {blk.name for _, blk in shed.world.items()})
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'roof: flat, oak, pitch steep\n')
        self.assertIn("a flat roof doesn't slope", str(cm.exception))


class RefinementAfterStep27(unittest.TestCase):
    def test_the_pitch_may_come_before_the_style(self):
        a, b = (compile_text(BOX + f'roof: {said}\n') for said in ('pitch steep, gable, oak', 'gable, oak, pitch steep'))
        self.assertEqual(a.roof.pitch, 'steep')
        self.assertEqual(changed(a.world, b.world), set())


class Step28Trim(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step28_trim.mason.yaml'))

    def test_lintels_and_sills(self):
        w = self.b.world
        for p in ((7, 3, 5),                                  # over the front door
                  (5, 3, 5), (5, 1, 5),                       # over and under a window, the sill in the foot
                  (5, 8, 4), (5, 6, 4),                       # upstairs, in the calcite
                  (4, 2, 7)):                                 # over the hearth
            self.assertEqual(w.get(*p).name, 'deepslate_bricks', p)
        self.assertEqual(w.get(6, 3, 5).name, 'stone_bricks')    # beside the door's lintel: wall

    def test_only_the_trim_changes_from_step27(self):
        steep = compile_file(os.path.join(STEPS, 'step27_steep_roof.mason.yaml'))
        diff = changed(steep.world, self.b.world)
        self.assertEqual(diff, set(self.b.trim))
        self.assertEqual(len(diff), 13 * 2 + 1 + 1)           # 13 windows, the door and the hearth

    def test_never_over_a_post_beam_or_roof(self):
        b = compile_text(BOX.replace('4 tall', '2 tall') + 'windows: 1 per wall\ntrim: deepslate bricks\n'
                         'roof: gable, oak\n')
        self.assertEqual({p[1] for p in b.trim}, {0})          # windows in the top row: sills only
        self.assertEqual(b.world.get(7, 2, 5).name, 'oak_stairs')

    def test_words(self):
        for text, said in (('trim: deepslate bricks\n', 'nothing to trim'),
                           ('lintels: deepslate bricks\n', "are the trim: write it like 'trim: deepslate bricks'"),
                           ('sill: deepslate bricks\n', 'are the trim')):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class Step29WeatheredWalls(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step29_weathered_walls.mason.yaml'))

    def test_only_wall_blocks_change_from_step28_to_their_kinds(self):
        trim = compile_file(os.path.join(STEPS, 'step28_trim.mason.yaml'))
        kinds = {'stone_bricks': {'cracked_stone_bricks', 'mossy_stone_bricks'},
                 'cobblestone': {'mossy_cobblestone'}}
        diff = changed(trim.world, self.b.world)
        self.assertTrue(diff)
        for p in diff:
            self.assertIn(self.b.world.get(*p).name, kinds[trim.world.get(*p).name], p)
            self.assertTrue(p[0] in (4, 10) or p[2] in (4, 5, 9), p)   # the walls' edge, not the chimney (x = 3)

    def test_the_same_every_time(self):
        again = compile_file(os.path.join(STEPS, 'step29_weathered_walls.mason.yaml'))
        self.assertEqual(changed(again.world, self.b.world), set())

    def test_about_18_cracked_and_12_mossy_in_100(self):
        b = compile_text('site: 2x2 chunks\nbox: 25 wide, 25 deep, 12 tall\nwalls: stone bricks, weathered\n')
        names = [blk.name for (x, y, z), blk in b.world.items() if y >= 0]
        cracked, mossy = names.count('cracked_stone_bricks') / len(names), names.count('mossy_stone_bricks') / len(names)
        self.assertAlmostEqual(cracked, 0.18, delta=0.03)
        self.assertAlmostEqual(mossy, 0.12, delta=0.03)

    def test_blocks_without_kinds(self):
        b = compile_text(BOX.replace('stone bricks', 'calcite, cobblestone at the foot, weathered'))
        self.assertEqual({blk.name for (x, y, z), blk in b.world.items() if y == 1}, {'calcite'})
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX.replace('stone bricks', 'calcite, weathered'))
        self.assertIn("calcite can't weather: only", str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'weathering: yes\n')
        self.assertIn("'walls: stone bricks, weathered'", str(cm.exception))


class RefinementAfterStep29(unittest.TestCase):
    def test_a_marking_word_may_come_first(self):
        for a, b in (('walls: weathered stone bricks\n', 'walls: stone bricks, weathered\n'),
                     ('roof: pitch steep, hip, oak\n', 'roof: hip, oak, pitch steep\n'),
                     ('patio: front, roofed oak\n', 'patio: front, oak, roofed\n')):
            one = 'box: 7 wide, 5 deep, 4 tall\n'
            self.assertEqual(changed(compile_text(one + a).world, compile_text(one + b).world), set(), a)


class Step30TallWindows(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step30_tall_windows.mason.yaml'))

    def test_two_high_from_one_above_the_floor(self):
        w = self.b.world
        self.assertEqual(self.b.windows.tall, 2)
        for x, y, z in self.b.windows.cells:
            self.assertEqual((w.get(x, y, z).name, w.get(x, y + 1, z).name), ('glass_pane', 'glass_pane'))
        self.assertEqual((w.get(5, 2, 5).name, w.get(5, 3, 5).name), ('glass_pane', 'glass_pane'))
        self.assertEqual((w.get(5, 1, 5).name, w.get(5, 4, 5).name), ('deepslate_bricks', 'deepslate_bricks'))
        self.assertEqual(w.get(7, 3, 5).name, 'deepslate_bricks')    # the door's lintel stays put

    def test_only_the_windows_and_their_lintels_change_from_step29(self):
        old = compile_file(os.path.join(STEPS, 'step29_weathered_walls.mason.yaml'))
        diff = changed(old.world, self.b.world)
        tops = {(x, y + 1, z) for x, y, z in self.b.windows.cells}           # the old lintels: glass now
        lintels = {(x, y + 2, z) for x, y, z in self.b.windows.cells}
        self.assertEqual(self.b.windows.cells, old.windows.cells)
        self.assertEqual(diff, tops | lintels)

    def test_words_and_limits(self):
        for said in ('2 tall, 2 per wall', '2 per wall, 2 blocks tall', '2 per wall, glass panes, 2 high'):
            self.assertEqual(compile_text(BOX + f'windows: {said}\n').windows.tall, 2, said)
        self.assertEqual(compile_text(BOX + 'windows: 2 per wall\n').windows.tall, 1)
        self.assertEqual(len(compile_text(BOX + 'windows: 1 per wall, 3 tall\n').windows.cells), 4)
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'windows: 1 per wall, 4 tall\n')
        self.assertIn('a window 4 tall needs a storey at least 5 tall', str(cm.exception))

    def test_a_tall_window_keeps_clear_of_a_stair_beside_any_of_its_rows(self):
        text = 'box: 9 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: oak\nwindows: 4 per wall'
        short, tall = compile_text(text + '\n'), compile_text(text + ', 2 tall\n')
        self.assertIn((6, 2, 9), tall.stairs.cells)          # beside the upper row of the window at x = 6
        self.assertEqual(set(short.windows.cells) - set(tall.windows.cells), {(6, 1, 10)})


class RefinementAfterStep30(unittest.TestCase):
    def test_window_size_mistakes_say_what_to_write(self):
        for said, expect in (('2 per wall, 2 tall, 3 tall', "'3 tall' is extra: say it once"),
                             ('2 per wall, 3 wide', 'a window is 1 or 2 wide'),
                             ('2 per wall, tall', 'how tall, in blocks?'),
                             ('2 per wall, 0 tall', 'how tall, in blocks?')):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'windows: {said}\n')
            self.assertIn(expect, str(cm.exception), said)


class Step31DoubleDoor(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step31_double_door.mason.yaml'))

    def test_a_pair_left_of_the_middle_hinged_outside(self):
        w, d = self.b.world, self.b.door
        self.assertEqual((d.block, d.wide, d.cells), ('dark_oak_door', 2, [(6, 1, 5), (7, 1, 5)]))
        self.assertEqual([w.get(x, 1, 5).props['hinge'] for x in (6, 7)], ['left', 'right'])
        self.assertEqual(self.b.steps, [(6, 0, 4), (7, 0, 4)])           # a step under each
        self.assertEqual(w.get(6, 3, 5).name, 'deepslate_bricks')       # a lintel over each
        self.assertEqual(sorted(p for p in self.b.windows.cells if (p[2], p[1]) in ((5, 2), (4, 7))), [(9, 2, 5), (9, 7, 4)])

    def test_only_the_door_and_what_keeps_clear_of_it_change_from_step30(self):
        old = compile_file(os.path.join(STEPS, 'step30_tall_windows.mason.yaml'))
        diff = changed(old.world, self.b.world)
        door = {(x, y + k, 5) for x, y, _ in self.b.door.cells for k in (0, 1)}
        gone = {(5, y, z) for y, z in ((1, 5), (2, 5), (3, 5), (4, 5), (6, 4), (7, 4), (8, 4), (9, 4))}
        self.assertEqual(diff, door | gone | {(6, 0, 4), (6, 3, 5)})   # the window at x = 5, a step, a lintel

    def test_centred_on_an_even_wall_and_every_place(self):
        b = compile_text('box: 8 wide, 6 deep, 4 tall\nfoundation: raised, 1 high\ndoors: front, back and left, 2 wide\n')
        self.assertEqual(b.door.cells, [(7, 1, 5), (8, 1, 5), (7, 1, 10), (8, 1, 10), (4, 1, 7), (4, 1, 8)])
        self.assertEqual(len(b.steps), 6)
        self.assertEqual([b.world.get(4, 1, z).props['hinge'] for z in (7, 8)], ['right', 'left'])
        self.assertEqual([b.world.get(x, 1, 10).props["hinge"] for x in (7, 8)], ['right', 'left'])

    def test_with_a_patio_the_steps_are_under_the_pair(self):
        b = compile_text(BOX + 'foundation: raised, 1 high\npatio: front\ndoor: front, 2 wide\n')
        self.assertEqual(b.steps, [(6, 0, 1), (7, 0, 1)])

    def test_words(self):
        self.assertEqual(compile_text(BOX + 'door: 2 blocks wide\n').door.wide, 2)
        for text, said in (('door: front, 3 wide\n', 'a door is 1 or 2 wide'),
                           ('box: 3 wide, 5 deep, 4 tall\ndoor: front, 2 wide\n', 'too short for a door 2 wide')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep31(unittest.TestCase):
    def test_door_size_mistakes_say_what_to_write(self):
        for said, expect in (('front, 2 wide, 2 wide', "'2 wide' is extra: say how wide once"),
                             ('front, oak, double', 'for a pair of doors, say how wide'),
                             ('double doors, oak', 'for a pair of doors, say how wide'),
                             ('front, 3 tall', 'a door is always 2 high')):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'door: {said}\n')
            self.assertIn(expect, str(cm.exception), said)


class Step32FrontGable(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step32_front_gable.mason.yaml'))

    def test_the_ridge_runs_front_to_back(self):
        w, r = self.b.world, self.b.roof
        self.assertEqual((r.ridge, r.ridge_along, r.ridge_y), ('z', 'z', 17))
        self.assertEqual(w.get(7, 17, 3).name, 'deepslate_tile_slab')       # over the jetty's front edge
        self.assertEqual(w.get(5, 13, 6).props['facing'], '+x')              # the left slope climbs to the right
        self.assertEqual(w.get(7, 12, 4).name, 'calcite')                     # the gable over the front
        self.assertEqual(self.b.chimney.top, 19)

    def test_only_the_roof_and_what_rises_with_it_change_from_step31(self):
        old = compile_file(os.path.join(STEPS, 'step31_double_door.mason.yaml'))
        diff = changed(old.world, self.b.world)
        self.assertEqual(min(y for _, y, _ in diff), old.box.top)             # the eaves' row and up
        under = {p for p, blk in old.world.items() if p[1] < old.box.top}
        self.assertEqual({p: blk.name for p, blk in self.b.world.items() if p in under},
                         {p: blk.name for p, blk in old.world.items() if p in under})

    def test_words_and_styles(self):
        box = 'box: 5 wide, 9 deep, 3 tall\n'
        for said, along in (('gable, oak', 'z'), ('gable, oak, ridge side to side', 'x'),
                            ('gable, oak, ridge left to right', 'x'), ('hip, oak, the ridge runs front to back', 'z'),
                            ('gable, pitch steep, ridge back to front', 'z')):
            self.assertEqual(compile_text(box + f'roof: {said}\n').roof.ridge_along, along, said)
        turned = compile_text(BOX + 'roof: gable, oak, ridge front to back\n')
        same = compile_text(BOX.replace('7 wide, 5 deep', '5 deep, 7 wide') + 'roof: gable, oak\n')
        self.assertEqual(turned.roof.ridge_along, 'z')
        self.assertNotEqual(changed(turned.world, same.world), set())
        for said, expect in (('shed, ridge front to back', 'a shed roof has no ridge: it is high at the back'),
                             ('flat, ridge side to side', 'a flat roof has no ridge')):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'roof: {said}\n')
            self.assertIn(expect, str(cm.exception))


class RefinementAfterStep32(unittest.TestCase):
    def test_ridge_words(self):
        self.assertEqual(compile_text(BOX + 'roof: gable, ridge front-to-back\n').roof.ridge_along, 'z')
        for text, expect in (('ridge: front to back\n', "the ridge goes on the roof line"),
                             ('roof: gable, ridge north to south\n', 'say which way the ridge runs')):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(expect, str(cm.exception), text)


class Step33WindowsUpstairs(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step33_windows_upstairs.mason.yaml'))

    def test_one_window_in_the_middle_of_each_upper_wall(self):
        cells = self.b.windows.cells
        up = sorted(p for p in cells if p[1] == 7)
        self.assertEqual(up, [(4, 7, 5), (7, 7, 4), (7, 7, 9), (10, 7, 7)])   # left, front, back, right
        self.assertEqual(self.b.world.get(7, 8, 4).name, 'glass_pane')        # still 2 tall
        self.assertEqual(self.b.world.get(7, 9, 4).name, 'deepslate_bricks')  # its lintel
        self.assertEqual(self.b.world.get(7, 6, 4).name, 'deepslate_bricks')  # its sill

    def test_the_ground_storey_keeps_two_to_a_wall(self):
        old = compile_file(os.path.join(STEPS, 'step32_front_gable.mason.yaml'))
        self.assertEqual(sorted(p for p in self.b.windows.cells if p[1] == 2),
                         sorted(p for p in old.windows.cells if p[1] == 2))

    def test_only_the_upper_walls_change_from_step32(self):
        old = compile_file(os.path.join(STEPS, 'step32_front_gable.mason.yaml'))
        diff = changed(old.world, self.b.world)
        up = old.box.storey_base(1)
        self.assertTrue(diff)
        self.assertTrue(all(up <= y < up + old.box.height for _, y, _ in diff), diff)

    def test_words(self):
        two = BOX.replace('4 tall', '4 tall') + 'storeys: 2\n'
        b = compile_text(two + 'windows: 2 per wall, 1 tall upstairs, 2 tall\n')
        self.assertEqual((b.windows.of(0, 'tall'), b.windows.of(1, 'tall'), b.windows.of(1, 'per_wall')), (2, 1, 2))
        b = compile_text(two + 'windows: 3 per wall, upstairs 1 per wall\n')
        self.assertEqual((b.windows.of(0, 'per_wall'), b.windows.of(1, 'per_wall')), (3, 1))
        for text, expect in ((BOX + 'windows: 2 per wall, 1 per wall upstairs\n', "there is no upstairs"),
                             (two + 'windows: 2 per wall, upstairs\n', 'how many, how tall and how wide'),
                             (two + 'windows: 2 per wall, stained glass upstairs\n', 'how many, how tall and how wide'),
                             (two + 'windows: 2 per wall, 1 per wall upstairs, 3 per wall upstairs\n', 'is extra'),
                             (two + 'windows: 2 per wall, 4 tall upstairs\n', 'at least 5 tall')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep33(unittest.TestCase):
    def test_window_count_words(self):
        two = BOX + 'storeys: 2\n'
        self.assertEqual(compile_text(two + 'windows: 2 windows per wall\n').windows.per_wall, 2)
        b = compile_text(two + 'windows: 2 per wall, upstairs: 1 window per wall\n')
        self.assertEqual(b.windows.upstairs, {'per_wall': 1})
        for said, expect in (('2 per wall, 1 per wall downstairs', "what isn't marked 'upstairs'"),
                             ('2 per wall upstairs', 'how many on the ground storey')):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + f'windows: {said}\n')
            self.assertIn(expect, str(cm.exception), said)


class Step34LowerWing(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step34_lower_wing.mason.yaml'))

    def test_the_wing_is_one_storey_on_the_left(self):
        b, w = self.b, self.b.world
        wb = b.wing.box
        self.assertEqual((wb.x0, wb.x1, wb.z0, wb.z1, wb.storeys), (2, 7, 7, 9, 1))
        self.assertEqual(b.wing.roof_y, 6)
        self.assertEqual(w.get(4, 6, 8).name, 'oak_slab')                    # its ridge
        self.assertIsNone(w.get(7, 2, 8))                                      # open into it below
        self.assertEqual(w.get(7, 6, 8).name, 'spruce_planks')                 # the box's wall above it

    def test_the_upper_windows_over_the_wing_roof_stay(self):
        cells = sorted(p for p in self.b.windows.cells if p[0] == self.b.box.x0)
        self.assertEqual(cells, [(7, 7, 6), (7, 7, 8)])
        self.assertEqual(self.b.world.get(7, 7, 8).name, 'glass_pane')

    def test_only_the_wing_and_the_shared_wall_change_from_step21(self):
        old = compile_file(os.path.join(STEPS, 'step21_timber_upstairs.mason.yaml'))
        dx = self.b.box.x0 - old.box.x0                                       # the house moves to stay centred
        self.assertEqual(dx, 3)
        w = self.b.world
        for (x, y, z), blk in old.world.items():                              # right of the shared wall: the same
            if y >= 0 and x > old.box.x0:
                self.assertEqual(w.get(x + dx, y, z), blk, (x, y, z))

    def test_windows_behind_the_wing_roof_go(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwing: left, 5 wide, 3 deep, 1 storey\n'
                         'windows: 2 per wall, 2 tall\nroof: gable, oak, pitch steep\n')
        self.assertEqual(b.wing.roof_y, 7)
        self.assertEqual(sorted(p for p in b.windows.cells if p[0] == b.box.x0), [(7, 6, 6)])   # z = 8: behind it
        self.assertEqual(b.world.get(7, 6, 8).name, 'stone_bricks')

    def test_words(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        self.assertEqual(compile_text(two + 'wing: 1 storey, right, 4 wide, 3 deep\n').wing.box.storeys, 1)
        self.assertEqual(compile_text(two + 'wing: right, 4 wide, 3 deep\n').wing.box.storeys, 2)
        for said, expect in (('right, 4 wide, 3 deep, 3 storeys', 'no more'),
                             ('right, 4 wide, 3 deep, 1 storey, 2 storeys', 'is extra')):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + f'wing: {said}\n')
            self.assertIn(expect, str(cm.exception), said)
        compile_text(two + 'jetty: front\nwing: right, 4 wide, 3 deep\n')   # a front jetty and a wing: fine


class RefinementAfterStep34(unittest.TestCase):
    def test_wing_storey_words(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        self.assertEqual(compile_text(two + 'wing: left, 5 wide, 3 deep, 1-storey\n').wing.box.storeys, 1)
        for said in ('one storey', 'single storey', 'lower', '1 floor'):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + f'wing: left, 5 wide, 3 deep, {said}\n')
            self.assertIn("say how many storeys, like 'wing: right, 5 wide, 3 deep, 1 storey'", str(cm.exception), said)


class Step35PairedWindows(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(STEPS, 'step35_paired_windows.mason.yaml')
        self.b = compile_file(self.path)

    def test_pairs_either_side_of_the_door_and_centred_on_the_sides(self):
        cells = sorted(self.b.windows.cells)
        self.assertEqual([p for p in cells if p[2] == 5], [(4, 2, 5), (5, 2, 5), (9, 2, 5), (10, 2, 5)])   # front
        self.assertEqual([p for p in cells if p[2] == 10], [(5, 2, 10), (6, 2, 10), (8, 2, 10), (9, 2, 10)])
        self.assertEqual([p for p in cells if p[0] == 3], [(3, 2, 7), (3, 2, 8)])   # one pair: 4 blocks of wall
        self.assertEqual(self.b.world.get(7, 2, 10).name, 'stone_bricks')            # wall between the back pairs

    def test_only_the_windows_change_from_single_ones(self):
        with open(self.path) as f:
            single = compile_text(f.read().replace(', wide: 2', ''), self.path)
        diff = changed(single.world, self.b.world)
        self.assertTrue(diff)
        self.assertTrue(all(y == 2 for _, y, _ in diff), diff)

    def test_upstairs_and_short_walls(self):
        two = 'box: 9 wide, 6 deep, 4 tall\nstoreys: 2\n'
        b = compile_text(two + 'windows: 2 per wall, 2 wide, 1 wide upstairs\n')
        self.assertEqual((b.windows.of(0, 'wide'), b.windows.of(1, 'wide')), (2, 1))
        self.assertEqual(len([p for p in b.windows.cells if p[1] == 6 and p[2] == 5]), 2)   # two single panes
        b = compile_text(two + 'windows: 1 per wall, 2 wide\n')
        self.assertEqual(sorted(p for p in b.windows.cells if p[1] == 6 and p[2] == 5), [(7, 6, 5), (8, 6, 5)])   # odd wall: the tie goes right
        b = compile_text(BOX + 'door: front\nwindows: 2 per wall, 2 wide\n')       # 7 wide: no room by the door
        self.assertEqual([p for p in b.windows.cells if p[2] == b.box.z0], [])
        for said, expect in (('2 per wall, 3 wide', 'a window is 1 or 2 wide'),
                             ('2 per wall, 2 wide, 1 wide', 'is extra')):
            with self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'windows: {said}\n')
            self.assertIn(expect, str(cm.exception), said)


class RefinementAfterStep35(unittest.TestCase):
    def test_pair_words(self):
        box = 'box: 9 wide, 6 deep, 4 tall\n'
        self.assertEqual(compile_text(box + 'windows: 2 per wall, 2 blocks wide\n').windows.wide, 2)
        for said in ('paired', 'double windows', 'in pairs', 'pairs'):
            with self.assertRaises(MasonError) as cm:
                compile_text(box + f'windows: 2 per wall, {said}\n')
            self.assertIn('for paired windows, say how wide', str(cm.exception), said)


class Step36ShedOnTheWing(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step36_shed_on_the_wing.mason.yaml'))

    def test_the_shed_slopes_down_away_from_the_house(self):
        w, b = self.b.world, self.b
        self.assertEqual(b.wing.shed_y, (3, 6))
        rows = [(x, w.get(x, y, 8).name) for x, y in ((1, 3), (2, 4), (3, 4), (4, 5), (5, 5), (6, 6))]
        self.assertEqual(rows, [(1, 'oak_stairs'), (2, 'oak_slab'), (3, 'oak_stairs'), (4, 'oak_slab'),
                                (5, 'oak_stairs'), (6, 'oak_slab')])
        self.assertEqual(w.get(1, 3, 8).props['facing'], '+x')                 # up towards the house
        self.assertEqual(w.get(7, 7, 8).name, 'glass_pane')                   # the upper window above it

    def test_the_wing_walls_stop_under_it_or_rise_to_it(self):
        w = self.b.world
        self.assertEqual(w.get(2, 4, 7).name, 'oak_slab')                     # outer corner: cut to y = 3
        self.assertEqual(w.get(2, 3, 7).name, 'oak_log')
        self.assertEqual(w.get(6, 5, 7).name, 'stone_bricks')                 # by the house: built up to y = 5

    def test_only_the_wing_roof_changes_from_step34(self):
        old = compile_file(os.path.join(STEPS, 'step34_lower_wing.mason.yaml'))
        diff = changed(old.world, self.b.world)
        self.assertTrue(diff)
        self.assertTrue(all(x < old.box.x0 for x, _, _ in diff), diff)

    def test_words(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        b = compile_text(two + 'wing: right, 3 wide, 3 deep, 1 storey\nroof: hip, shed over the wing\n')
        self.assertEqual(b.wing.shed_y, (3, 5))
        self.assertEqual(b.world.get(b.box.x1 + 4, 3, b.wing.box.z0).props['facing'], '-x')
        for text, expect in ((two + 'roof: gable, shed on the wing\n', "no wing for the shed"),
                             (two + 'wing: left, 4 wide, 3 deep\nroof: gable, shed on the wing\n', 'fewer storeys'),
                             (two + 'wing: left, 7 wide, 3 deep, 1 storey\nroof: gable, shed on the wing\n',
                              'make the wing narrower')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep36(unittest.TestCase):
    def test_wing_roof_words_point_to_the_roof_line(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        for text in ('wing: left, 5 wide, 3 deep, 1 storey, shed roof\n', 'wing: left, 5 wide, 3 deep, shed\n',
                     'wing roof: shed\n'):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + text)
            self.assertIn("the wing's roof goes on the roof line", str(cm.exception), text)
        with self.assertRaises(MasonError) as cm:
            compile_text(two + 'wing: left, 5 wide, 3 deep, 1 storey\nroof: shed on the wing\n')
        self.assertIn('which roof for the house?', str(cm.exception))


class Step37CornerTower(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step37_corner_tower.mason.yaml'))

    def test_the_tower_rises_a_storey_above_the_eaves(self):
        b, w = self.b, self.b.world
        tb = b.tower.box
        self.assertEqual((tb.x0, tb.x1, tb.z0, tb.z1, tb.top, b.tower.roof_y), (4, 6, 5, 7, 14, 16))
        self.assertEqual(w.get(4, 14, 5).name, 'oak_log')                     # its outer corner post
        self.assertEqual(w.get(5, 10, 6).name, 'oak_planks')                  # its floor, at the eaves
        self.assertIsNone(w.get(5, 11, 6))                                     # the house's roof cleared inside
        self.assertEqual(w.get(5, 16, 6).name, 'oak_slab')                    # the top of its hip roof
        self.assertEqual(sorted(p for p in b.windows.cells if p[1] == 12),
                         [(4, 12, 6), (5, 12, 5), (5, 12, 7), (6, 12, 6)])     # one in each wall, above the roof

    def test_only_the_corner_changes_from_step21(self):
        old = compile_file(os.path.join(STEPS, 'step21_timber_upstairs.mason.yaml'))
        diff = changed(old.world, self.b.world)
        self.assertTrue(diff)
        self.assertTrue(all(y > old.box.top and x <= 7 and z <= 8 for x, y, z in diff), diff)

    def test_words(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nroof: gable, oak\n'
        b = compile_text(two + 'tower: 3 storeys, the back right corner, 3 wide\n')
        self.assertEqual((b.tower.box.x0, b.tower.box.z0), (b.box.x1 - 2, b.box.z1 - 2))
        for text, expect in (('tower: front left, 3 wide, 2 storeys', 'more storeys than the box'),
                             ('tower: front left, 4 wide, 3 storeys', 'here 3 to 3'),
                             ('tower: left, 3 wide, 3 storeys', 'which corner'),
                             ('tower: front left, 3 wide, 1 storey above', 'from the ground'),
                             ('tower: front left, 3 wide', 'how many storeys'),
                             ('tower: front left, 3 wide, 3 deep, 3 storeys', 'not a size'),
                             ('tower: back right, 3 wide, 3 storeys\nchimney: back right', 'chimney is in the back right'),
                             ('tower: back left, 3 wide, 3 storeys\nwing: left, 4 wide, 3 deep, 1 storey',
                              "wing's roof would run into the tower"),
                             ('tower: front left, 3 wide, 3 storeys\njetty: front', "can't have a tower")):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + text + '\n')
            self.assertIn(expect, str(cm.exception), text)
        with self.assertRaises(MasonError) as cm:
            compile_text(two.replace('gable, oak', 'gable, oak, pitch steep') + 'tower: front left, 3 wide, 3 storeys\n')
        self.assertIn("under the roof's ridge", str(cm.exception))
        compile_text(two + 'tower: front left, 3 wide, 3 storeys\nwing: right, 4 wide, 3 deep, 1 storey\n')   # the other side: fine


class RefinementAfterStep37(unittest.TestCase):
    def test_tower_words(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nroof: gable, oak\n'
        self.assertEqual(compile_text(two + 'turret: front right, 3 wide, 3 storeys\n').tower.place, 'front right')
        for said, expect in (('front left, 3 wide, 3 storeys, 4 storeys', "storeys once, from the ground"),
                             ('front left, front left, 3 wide, 3 storeys', "'front left' is extra"),
                             ('front left, 3 storeys', 'say how wide the tower is')):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + f'tower: {said}\n')
            self.assertIn(expect, str(cm.exception), said)


class Step38HalfStorey(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step38_half_storey.mason.yaml'))

    def test_a_knee_wall_under_the_roof(self):
        b, w, x = self.b, self.b.world, self.b.box
        self.assertEqual((x.height, x.upper, x.storey_base(1), x.top, b.roof.ridge_y), (4, 2, 6, 7, 10))
        self.assertEqual(w.get(x.x0 + 1, 5, x.z0).name, 'oak_log')          # the beam, as in step 21
        self.assertEqual(w.get(x.x0 + 1, 7, x.z0).name, 'spruce_planks')    # the knee wall's top row
        self.assertEqual(w.get(x.x0 + 1, 7, x.z0 - 1).name, 'oak_stairs')   # the eave, in front of it

    def test_windows_upstairs_only_in_the_gable_ends(self):
        b, x = self.b, self.b.box
        ups = sorted(p for p in b.windows.cells if p[1] > x.base + 1)
        self.assertEqual(ups, [(4, 7, 6), (4, 7, 8), (10, 7, 6), (10, 7, 8)])
        for wx, wy, wz in ups:                                                # wall over each
            self.assertEqual(b.world.get(wx, wy + 1, wz).name, 'spruce_planks')

    def test_a_tall_window_reaches_into_the_gable(self):
        path = os.path.join(STEPS, 'step38_half_storey.mason.yaml')
        text = open(path).read()
        b = compile_text(text.replace('glass panes}', 'glass panes, tall: 2}'), path)
        self.assertFalse([p for p in b.windows.cells if p[1] > b.box.base + 1])   # no wall over z 6 or 8
        b = compile_text(text.replace('glass panes}', 'glass panes, tall: 2, per wall upstairs: 1}'), path)
        ups = sorted(p for p in b.windows.cells if p[1] > b.box.base + 1)
        self.assertEqual(ups, [(4, 7, 7), (10, 7, 7)])                       # the middle has wall over it
        self.assertEqual(b.world.get(4, 8, 7).name, 'glass_pane')
        self.assertEqual(b.world.get(4, 9, 7).name, 'spruce_planks')

    def test_the_ground_storey_is_step21s(self):
        old = compile_file(os.path.join(STEPS, 'step21_timber_upstairs.mason.yaml'))
        self.assertTrue(all(y >= 6 for x, y, z in changed(old.world, self.b.world)))

    def test_words(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall, upstairs 2 tall\nstoreys: 2\n')
        self.assertEqual(b.box.upper, 2)
        for text, expect in (('box: 7 wide, 5 deep, 4 tall, 2 tall upstairs\n', "add 'storeys: 2'"),
                             ('box: 7 wide, 5 deep, 4 tall, 2 tall upstairs\nstoreys: 3\n', 'the top one'),
                             ('box: 7 wide, 5 deep, 4 tall, 4 tall upstairs\nstoreys: 2\n', 'less than 4 tall'),
                             ('box: 7 wide, 5 deep, 4 tall, 2 tall upstairs, 1 tall upstairs\nstoreys: 2\n', 'extra'),
                             ('box: 7 wide, 5 deep, 4 tall, 2 tall upstairs\nstoreys: 2\nroof: gable, oak\n'
                              'tower: front left, 3 wide, 3 storeys\n', 'half storey'),
                             ('box: 7 wide, 5 deep, 4 tall, 1 tall upstairs\nstoreys: 2\npatio: front\n'
                              'balcony: front\n', 'at least')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep38(unittest.TestCase):
    def test_half_storey_words_lead_to_the_box_line(self):
        box = 'box: 7 wide, 5 deep, 4 tall\n'
        for text, expect in ((box + 'storeys: 1.5\n', "write 'storeys: 2'"),
                             (box + 'storeys: 1 and a half\n', "write 'storeys: 2'"),
                             (box + 'knee wall: 2 tall\n', 'goes on the box line'),
                             (box + 'half storey: yes\n', 'goes on the box line'),
                             ('box: 7 wide, 5 deep, 4 tall, 2 tall knee wall\nstoreys: 2\n', 'how tall the half storey')):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(expect, str(cm.exception), text)


class Step39Dormers(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step39_dormers.mason.yaml'))

    def test_two_dormers_on_the_front_slope(self):
        b, w = self.b, self.b.world
        self.assertEqual(b.dormers.cells, [(5, 7, 5), (9, 7, 5)])   # over the ground storey's windows
        for x in (5, 9):
            self.assertEqual([w.get(x, y, 5).name for y in (7, 8)], ['glass_pane', 'glass_pane'])
            self.assertEqual(w.get(x, 9, 5).name, 'spruce_planks')              # the little gable
            self.assertEqual(w.get(x, 10, 5).name, 'oak_slab')                  # its ridge
            self.assertEqual(w.get(x - 1, 8, 5).name, 'spruce_planks')          # a cheek
            self.assertEqual(w.get(x - 1, 9, 4).name, 'oak_stairs')             # its roof, one out in front
            self.assertIsNone(w.get(x, 7, 4))                                    # the eave cut in front of it
        self.assertEqual(w.get(7, 7, 4).name, 'oak_stairs')                     # between them, the eave stays

    def test_only_the_front_slope_changes_from_step38(self):
        old = compile_file(os.path.join(STEPS, 'step38_half_storey.mason.yaml'))
        diff = changed(old.world, self.b.world)
        self.assertTrue(diff and all(y >= 7 and z <= 7 for x, y, z in diff), diff)

    def test_spacing(self):
        sys.path.insert(0, ROOT)
        from blockrender.mason.dormers import _starts
        self.assertEqual(_starts(8, 2), [0, 5])        # the cottage: cheeks on the corners, as the Python one
        self.assertEqual(_starts(7, 1), [2])           # one in the middle
        self.assertEqual(_starts(8, 1), [2])           # on a tie, left of the middle, as a door
        self.assertEqual(_starts(11, 3), [0, 4, 8])

    def test_words(self):
        half = 'box: 7 wide, 5 deep, 4 tall, 2 tall upstairs\nstoreys: 2\n'
        b = compile_text(half + 'roof: gable, oak\ndormer: 1\n')
        self.assertEqual(b.dormers.count, {'front': 1})
        b = compile_text(half + 'roof: gable, oak\ndormers: 2 at the front, 1 on the back slope\n')
        self.assertEqual(b.dormers.count, {'front': 2, 'back': 1})
        for text, expect in (('box: 7 wide, 5 deep, 4 tall\nroof: gable, oak\ndormers: 1\n', 'half storey'),
                             (half + 'dormers: 1\n', "add one, like 'roof: gable, oak'"),
                             (half + 'roof: hip, oak\ndormers: 1\n', 'not a hip roof'),
                             (half + 'roof: gable, oak\ndormers: 1 at the left\n', 'gable end'),
                             (half + 'roof: gable, oak\ndormers: 3\n', 'room for 2 dormers'),
                             (half + 'roof: gable, oak\nchimney: front\ndormers: 1\n', 'chimney'),
                             (half + 'roof: gable, oak\ndormers: front\n', 'how many'),
                             (half + 'roof: gable, oak\ndormers: 1, 2 at the front\n', 'already given'),
                             (half + 'roof: gable, oak\ndormers: 2 at the front, oak\n', "'oak' is extra")):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep39(unittest.TestCase):
    def test_dormer_messages(self):
        half = 'box: 7 wide, 5 deep, 4 tall, 2 tall upstairs\nstoreys: 2\nroof: gable, oak\n'
        for said, expect in (('2 at the front and back', "say how many at the back too"),
                             ('2 at the front, 2 tall', "leave out '2 tall'"),
                             ('the front', 'how many, and on which slope')):
            with self.assertRaises(MasonError) as cm:
                compile_text(half + f'dormers: {said}\n')
            self.assertIn(expect, str(cm.exception), said)


class Step40OffCentreDoor(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step40_off_centre_door.mason.yaml'))

    def test_the_door_and_what_follows_it(self):
        b, w = self.b, self.b.world
        self.assertEqual(b.door.at['front'], (8, 1, 5))
        self.assertEqual(w.get(8, 0, 4).name, 'cobblestone_stairs')           # the step under it
        self.assertEqual(sorted(p for p in b.windows.cells if p[2] == 5 and p[1] == 2), [(6, 2, 5)])   # clear of x 7 to 9

    def test_only_the_front_wall_changes_from_step39(self):
        old = compile_file(os.path.join(STEPS, 'step39_dormers.mason.yaml'))
        diff = changed(old.world, self.b.world)
        self.assertTrue(diff and all(z in (4, 5) and y <= 3 for x, y, z in diff), diff)

    def test_words(self):
        box = 'box: 8 wide, 6 deep, 4 tall\n'
        b = compile_text(box + 'doors: front and back, 1 right of the middle\n')
        self.assertEqual((b.door.at['front'][0], b.door.at['back'][0]), (b.box.x0 + 4, b.box.x0 + 4))
        b = compile_text(box + 'door: left, 2 blocks to the back\n')
        self.assertEqual(b.door.at['left'][2], b.box.z0 + 4)
        b = compile_text(box + 'storeys: 2\npatio: front\nbalcony: front\ndoor: front, 2 left of the middle\n')
        self.assertEqual(b.balcony.door[0], b.door.at['front'][0])              # the balcony's door over it
        for text, expect in (('door: left, 1 right', 'runs front to back'),
                             ('door: front, 1 back', 'runs left to right'),
                             ('door: front, 4 right of the middle', "past its wall's corner"),
                             ('door: front, 1 right, 1 left', 'say once how far')):
            with self.assertRaises(MasonError) as cm:
                compile_text(box + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep40(unittest.TestCase):
    def test_off_centre_words(self):
        box = 'box: 8 wide, 6 deep, 4 tall\n'
        self.assertEqual(compile_text(box + 'door: front, 1 right of centre\n').door.shift, (1, 0))
        for said in ('off centre', 'off-center', 'off middle'):
            with self.assertRaises(MasonError) as cm:
                compile_text(box + f'door: front, {said}\n')
            self.assertIn("which way and how far", str(cm.exception), said)


class Step41WindowsPerWall(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step41_windows_per_wall.mason.yaml'))

    def test_each_wall_its_own_number(self):
        cells = self.b.windows.cells
        self.assertEqual(sorted(p[0] for p in cells if p[2] == 9), [5, 7, 9])        # 3 at the back
        self.assertEqual(sorted(p[0] for p in cells if p[2] == 5), [6])              # 1 at the front
        self.assertEqual(len([p for p in cells if p[0] in (4, 10) and p[1] == 2]), 4)   # 2 a side

    def test_only_the_back_changes_from_step40(self):
        old = compile_file(os.path.join(STEPS, 'step40_off_centre_door.mason.yaml'))
        diff = changed(old.world, self.b.world)
        self.assertTrue(diff and all(z == 9 for x, y, z in diff), diff)

    def test_words(self):
        two = 'box: 8 wide, 6 deep, 4 tall\nstoreys: 2\n'
        b = compile_text(two + 'windows: 1 per wall, 3 at the back\n')
        self.assertEqual((b.windows.count(0, 'back'), b.windows.count(0, 'left')), (3, 1))
        b = compile_text(two + 'windows: 2 at the front, 1 at the front upstairs, 2 on the left side\n')
        self.assertEqual([b.windows.count(s, w) for s in (0, 1) for w in ('front', 'left', 'back')],
                         [2, 2, 0, 1, 2, 0])                  # what upstairs doesn't say is as below
        for text, expect in (('windows: 2 on each side, 1 on the left', 'the left is already given'),
                             ('windows: glass panes', 'how many?')):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep41(unittest.TestCase):
    def test_none_on_a_wall_and_per_side(self):
        box = 'box: 8 wide, 6 deep, 4 tall\n'
        b = compile_text(box + 'windows: 2 per wall, none at the front, no windows on the left\n')
        self.assertEqual([b.windows.count(0, w) for w in ('front', 'left', 'back')], [0, 0, 2])
        self.assertFalse([p for p in b.windows.cells if p[2] == b.box.z0])
        with self.assertRaises(MasonError) as cm:
            compile_text(box + 'windows: 2 per side\n')
        self.assertIn("'2 on each side'", str(cm.exception))


class Step42TurningStairs(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step42_turning_stairs.mason.yaml'))

    def test_up_the_left_wall_a_landing_then_along_the_back(self):
        st, w = self.b.stairs, self.b.world
        self.assertTrue(st.turning)
        self.assertEqual(st.way, 'turning in the back left corner')
        self.assertEqual(st.cells, [(5, 1, 6), (5, 2, 7), (5, 3, 8), (6, 4, 8)])
        self.assertEqual([w.get(*c).name for c in st.cells], ['oak_stairs', 'oak_stairs', 'oak_planks', 'oak_stairs'])
        self.assertEqual([w.get(*c).props.get('facing') for c in st.cells], ['+z', '+z', None, '+x'])
        up = self.b.box.storey_base(1) - 1
        self.assertEqual(w.get(7, up, 8).name, 'oak_planks')          # the floor above to step off onto
        for x, _, z in st.cells[1:]:
            self.assertNotIn((x, up, z), w)                            # open over all but the lowest
        self.assertIn((5, up, 6), w)

    def test_only_the_stairs_and_the_floor_above_change_from_step41(self):
        old = compile_file(os.path.join(STEPS, 'step41_windows_per_wall.mason.yaml'))
        diff = changed(old.world, self.b.world)
        ladder = set(old.ladder)
        up = self.b.box.storey_base(1) - 1
        cells = {(x, z) for x, _, z in self.b.stairs.cells}
        self.assertTrue(all(p in ladder or (p[0], p[2]) in cells for p in diff), diff)

    def test_where_it_goes(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        b = compile_text(two + 'stairs: oak, turning\ndoor: left\n')       # the left door: the back right corner
        self.assertEqual(b.stairs.way, 'turning in the back right corner')
        b = compile_text(two + 'stairs: oak, l-shaped\n')
        self.assertEqual(b.stairs.way, 'turning in the back left corner')
        self.assertEqual(compile_text(two + 'stairs: oak\n').stairs.way, 'along the back wall')

    def test_clear_of_the_cellar_ladder(self):
        house = 'box: 7 wide, 6 deep, 4 tall\nstoreys: 2\nstairs: oak, turning\ndoor: left\n'
        self.assertEqual(compile_text(house).stairs.way, 'turning in the back right corner')
        b = compile_text(house + 'cellar: 3 tall\n')                   # its ladder is in that corner
        self.assertEqual(b.stairs.way, 'turning in the front right corner')

    def test_errors(self):
        for text, expect in (('box: 5 wide, 4 deep, 4 tall\nstoreys: 2\nstairs: oak, turning\n',
                              'no room for turning stairs: a storey 4 tall needs 3 blocks along one inside wall '
                              'and 3 along the next'),
                             ('box: 5 wide, 5 deep, 4 tall\nstoreys: 2\nstairs: oak, turning\n'
                              'doors: left and right and back\n', 'would block the'),
                             ('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nstairs: oak, not turnin\n',
                              "'not' goes in front of a mark this line can have: turning")):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep42(unittest.TestCase):
    def test_a_straight_flight_that_wont_fit_points_to_turning(self):
        for text in ('box: 8 wide, 6 deep, 4 tall\nstoreys: 2\nstairs: oak\ndoors: back, 1 right\n',
                     'box: 5 wide, 5 deep, 4 tall\nstoreys: 2\nstairs: oak\n'):
            with self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn("add 'turning' to bend them round a corner", str(cm.exception))
        with self.assertRaises(MasonError) as cm:                     # no hint where turning won't fit either
            compile_text('box: 4 wide, 4 deep, 4 tall\nstoreys: 2\nstairs: oak\n')
        self.assertNotIn('turning', str(cm.exception))

    def test_a_corner_or_a_spiral(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        for said, expect in (('oak, turning, back left', "Mason picks where the stairs go"),
                             ('oak, in the back left corner', "leave out 'in the back left corner'"),
                             ('circular, oak', "'winding'")):   # since step 89: spiral is winding round a newel
            with self.assertRaises(MasonError) as cm:
                compile_text(two + f'stairs: {said}\n')
            self.assertIn(expect, str(cm.exception), said)


class Step43Porch(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step43_porch.mason.yaml'))

    def test_a_dark_oak_roof_against_the_half_storeys_floor(self):
        p, w = self.b.patio, self.b.world
        self.assertEqual(p.roof_y, (4, 5))                      # the floor of the half storey is at y = 5
        self.assertEqual((w.get(4, 4, 3).name, w.get(4, 5, 4).name), ('dark_oak_stairs', 'dark_oak_slab'))

    def test_four_posts_and_a_railing_open_at_the_step(self):
        p, w = self.b.patio, self.b.world
        self.assertEqual(p.posts, [(4, 3), (7, 3), (9, 3), (10, 3)])   # the corners, and either side of x = 8
        for x, z in p.posts:
            self.assertEqual([w.get(x, y, z).name for y in (1, 2, 3)], ['birch_fence'] * 3)
        self.assertEqual(sorted({x for x, _, z in p.rails if z == 3}), [4, 5, 6, 7, 9, 10])
        self.assertEqual(sorted(z for x, _, z in p.rails if x == 4), [3, 4])   # down the side to the wall
        self.assertNotIn((8, 1, 3), w)                          # open at the step
        self.assertEqual(self.b.steps, [(8, 0, 2)])

    def test_words(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nfoundation: raised, 1 high\n'
        b = compile_text(two + 'patio: 2 deep, oak, covered with spruce, railed with oak fence\n')
        self.assertEqual((b.patio.roof_block, b.patio.fence), ('spruce_stairs', 'oak_fence'))
        b = compile_text(two + 'patio: 2 deep, birch, roofed, fenced with spruce\n')
        self.assertEqual(b.world.get(b.box.x0, 1, b.patio.z0).name, 'spruce_fence')   # the posts are the fence
        b = compile_text(two + 'patio: 2 deep, spruce, railed\n')
        self.assertFalse(b.patio.roofed or b.patio.posts)
        self.assertEqual(b.patio.fence, 'spruce_fence')
        for text, expect in (('patio: oak, roofed, 1 post', '2 posts (its outer corners), 4'),
                             ('patio: oak, 4 posts', "add 'roofed'"),
                             ('patio: oak, roofed with stone', "no slabs of 'stone'"),
                             ('patio: oak, not roofed with oak', "write 'not roofed' alone"),
                             ('patio: oak, not railin', "'not' goes in front of a mark this line can have")):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep43(unittest.TestCase):
    def test_porch_is_patio(self):
        box = 'box: 7 wide, 5 deep, 4 tall\nfoundation: raised, 1 high\n'
        a, b = compile_text(box + 'porch: 2 deep, roofed\n'), compile_text(box + 'patio: 2 deep, roofed\n')
        self.assertEqual(list(a.world.items()), list(b.world.items()))
        self.assertTrue(compile_text(box + 'patio: oak, with a roof, with railings\n').patio.railed)

    def test_misplaced_and_misworded(self):
        box = 'box: 7 wide, 5 deep, 4 tall\n'
        for text, expect in (('posts: 4', "go on the patio line"), ('railing: oak', "go on the patio line"),
                             ('porch roof: dark oak', "go on the patio line"),
                             ('patio: oak, railing', "write 'railed'"), ('patio: oak, a roof', "write 'roofed'")):
            with self.assertRaises(MasonError) as cm:
                compile_text(box + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class Step44InsideChimney(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step44_inside_chimney.mason.yaml'))

    def test_a_stack_a_block_in_from_both_walls_up_through_the_roof(self):
        c, x, w = self.b.chimney, self.b.box, self.b.world
        self.assertTrue(c.inside and c.hearth)
        self.assertEqual((c.x, c.z), (x.x1 - 2, x.z1 - 2))
        self.assertEqual(c.top, self.b.roof.ridge_y + 2)
        self.assertEqual(w.get(c.x, x.base, c.z).name, 'campfire')        # the fire in its foot
        self.assertNotIn((c.x, x.base + 1, c.z), w)                        # open above it
        for y in range(x.base + 2, c.top + 1):                             # through the floor and the roof
            self.assertEqual(w.get(c.x, y, c.z).name, 'bricks', y)
        self.assertFalse([p for p, blk in w.items() if p[0] == x.x1 + 1 and blk.name == 'bricks'])   # none outside

    def test_clear_of_the_stairs_and_dormers(self):
        c = self.b.chimney
        cells = {(x, z) for x, _, z in self.b.stairs.cells}
        self.assertFalse(cells & {(c.x + dx, c.z + dz) for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))})
        self.assertNotIn((c.x, c.z), self.b.dormers.footprint)

    def test_errors(self):
        two = 'box: 7 wide, 5 deep, 4 tall, 2 tall upstairs\nstoreys: 2\nroof: gable, oak\n'
        for text, expect in ((two + 'dormers: 2 at the front\nchimney: inside, back right', 'up through a dormer'),
                             ('box: 4 wide, 5 deep, 4 tall\nchimney: inside, back left', 'at least 5 wide and 5 deep'),
                             ('box: 5 wide, 5 deep, 4 tall\nchimney: back right, with a hearth',
                              "chimney: inside, back right, with a hearth")):
            with self.assertRaises(MasonError) as cm:
                compile_text(text + '\n')
            self.assertIn(expect, str(cm.exception), text)

    def test_stairs_keep_off_the_hearth(self):
        b = compile_text('box: 7 wide, 6 deep, 4 tall\nstoreys: 2\nstairs: oak, turning\n'
                         'chimney: inside, back left, with a hearth\n')
        self.assertNotEqual(b.stairs.way, 'turning in the back left corner')


class RefinementAfterStep44(unittest.TestCase):
    def test_inside_with_no_corner(self):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nchimney: inside, bricks\n')
        self.assertIn("where? An inside chimney stands at a corner", str(cm.exception))
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nchimney: the back right corner, inside the house\n')
        self.assertTrue(b.chimney.inside and b.chimney.back and b.chimney.right)


class Step45OpenWindows(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step45_open_windows.mason.yaml'))

    def test_every_window_an_empty_hole(self):
        win, w = self.b.windows, self.b.world
        self.assertEqual(win.block, 'open')
        self.assertTrue(win.cells)
        self.assertEqual(len(win.holes), 2 * len(win.cells))           # 2 tall
        for cell in win.holes:
            self.assertNotIn(cell, w)
        self.assertFalse([p for p, blk in w.items() if 'glass' in blk.name])

    def test_spellings(self):
        for say in ('open', 'no glass', 'air'):
            b = compile_text(f'box: 7 wide, 5 deep, 4 tall\nwindows: 2 per wall, {say}\n')
            self.assertEqual(b.windows.block, 'open', say)

    def test_trim_still_frames_the_hole(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nwindows: 2 per wall, open\ntrim: deepslate bricks\n')
        x, y, z = b.windows.cells[0]
        self.assertEqual(b.world.get(x, y - 1, z).name, 'deepslate_bricks')   # sill
        self.assertEqual(b.world.get(x, y + 1, z).name, 'deepslate_bricks')   # lintel
        self.assertNotIn((x, y, z), b.world)

    def test_a_gable_window_stays_open_under_the_roof(self):
        b = compile_text('box: 8 wide, 6 deep, 4 tall, 2 tall upstairs\nstoreys: 2\nroof: gable, oak\n'
                         'windows: 2 per wall, 1 on each side upstairs, 2 tall, open\ndormers: 2 at the front\n')
        up = [c for c in b.windows.holes if c[1] > b.box.storey_base(1)]
        self.assertTrue(up)
        for cell in b.windows.holes + b.dormers.cells:
            self.assertNotIn(cell, b.world)


class RefinementAfterStep45(unittest.TestCase):
    def test_open_and_a_block_or_not_open(self):
        for say, expect in (('open, glass panes', "keep 'open' or the block"),
                            ('not open', "for glass, write the block")):
            with self.assertRaises(MasonError) as cm:
                compile_text(f'box: 7 wide, 5 deep, 4 tall\nwindows: 2 per wall, {say}\n')
            self.assertIn(expect, str(cm.exception))

    def test_more_spellings(self):
        for say in ('empty', 'open holes'):
            b = compile_text(f'box: 7 wide, 5 deep, 4 tall\nwindows: 2 per wall, {say}\n')
            self.assertEqual(b.windows.block, 'open', say)


class Step46Arches(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step46_arches.mason.yaml'))

    def test_each_window_steps_in_to_a_point(self):
        win, w = self.b.windows, self.b.world
        self.assertTrue(win.arched)
        self.assertEqual(win.arch, 'polished_andesite_stairs')            # the trim's block
        x, y, z = min(c for c in win.cells if c[2] == self.b.box.z0)
        for yy in (y, y + 1):                                              # open below the arch
            self.assertNotIn((x, yy, z), w)
            self.assertNotIn((x + 1, yy, z), w)
        left, right = w.get(x, y + 2, z), w.get(x + 1, y + 2, z)
        self.assertEqual((left.props, right.props), ({'facing': '-x', 'half': 'top'}, {'facing': '+x', 'half': 'top'}))
        self.assertEqual(w.get(x, y + 3, z).name, 'polished_andesite')    # the lintel, over the arch
        self.assertNotIn((x, y + 2, z), win.holes)

    def test_an_arch_over_the_doors_and_its_lintel_above(self):
        w, (x, y, z) = self.b.world, self.b.door.at['front']
        self.assertEqual(w.get(x, y + 2, z).props, {'facing': '-x', 'half': 'top'})
        self.assertEqual(w.get(x + 1, y + 2, z).props, {'facing': '+x', 'half': 'top'})
        self.assertEqual(w.get(x, y + 3, z).name, 'polished_andesite')

    def test_the_walls_block_with_no_trim(self):
        b = compile_text('box: 9 wide, 6 deep, 4 tall\nwindows: 2 per wall, 2 wide, 3 tall, arched\n')
        self.assertEqual(b.windows.arch, 'stone_brick_stairs')
        b = compile_text('box: 9 wide, 6 deep, 4 tall\nwindows: 2 per wall, 2 wide, 3 tall, pointed\n')
        self.assertTrue(b.windows.arched)

    def test_a_side_wall_arch_faces_along_z(self):
        b = compile_text('box: 9 wide, 6 deep, 4 tall\nwindows: 2 per wall, 2 wide, 3 tall, arched\n')
        x, y, z = min(c for c in b.windows.cells if c[0] == b.box.x0)
        self.assertEqual(b.world.get(x, y + 2, z).props['facing'], '-z')
        self.assertEqual(b.world.get(x, y + 2, z + 1).props['facing'], '+z')

    def test_errors(self):
        for text, expect in (('windows: 2 per wall, 3 tall, arched', "an arch spans a pair: add '2 wide'"),
                             ('windows: 2 per wall, 2 wide, arched', 'make it 2 tall or more'),
                             ('door: front, arched', "door: front, 2 wide, arched"),
                             ('walls: calcite\nwindows: 2 per wall, 2 wide, 3 tall, arched', "no stairs of 'calcite'")):
            with self.assertRaises(MasonError) as cm:
                compile_text('box: 9 wide, 6 deep, 4 tall\n' + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep46(unittest.TestCase):
    def check(self, text, expect):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 9 wide, 6 deep, 4 tall\n' + text + '\n')
        self.assertIn(expect, str(cm.exception), text)

    def test_round_arches_and_an_arch_line(self):
        self.check('windows: 2 per wall, 2 wide, 3 tall, round arch', "Mason's arch is a pointed one")
        self.check('door: front, 2 wide, rounded', "door: front, 2 wide, arched")
        self.check('arches: windows', "an arch goes on its opening's line")

    def test_with_arches(self):
        b = compile_text('box: 9 wide, 6 deep, 4 tall\nwindows: 2 per wall, 2 wide, 3 tall, with arches\n')
        self.assertTrue(b.windows.arched)


class Step47Spire(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step47_spire.mason.yaml'))

    def test_the_tower_steps_in_to_a_point(self):
        t, w = self.b.tower, self.b.world
        tb = t.box
        self.assertTrue(t.spire)
        cx, cz = tb.x0 + 1, tb.z0 + 1                                     # the middle of a 3-wide tower
        self.assertEqual(w.get(tb.x0 - 1, tb.top + 1, cz).props['facing'], '+x')   # the eave, one block out
        self.assertEqual(w.get(tb.x0, tb.top + 2, cz).name, 'deepslate_tiles')     # a ring over the walls:
        self.assertEqual(w.get(tb.x0, tb.top + 3, cz).name, 'deepslate_tile_stairs')   # a full block, a stair
        self.assertEqual(w.get(cx, tb.top + 4, cz).name, 'deepslate_tiles')       # the point
        self.assertEqual(w.get(cx, tb.top + 5, cz).name, 'deepslate_tile_wall')
        self.assertEqual(t.roof_y, tb.top + 5)
        self.assertFalse([p for p in w.items() if p[0][1] > t.roof_y])

    def test_a_square_box_under_a_spire(self):
        b = compile_file(os.path.join(STEPS, 'step47b_spire_roof.mason.yaml'))
        x = b.box
        self.assertEqual(b.roof.style, 'spire')
        self.assertEqual(b.roof.ridge_y, x.top + 1 + 2 * 5)              # the eave, 4 rings and the point
        mid = (x.x0 + x.x1) // 2
        self.assertEqual(b.world.get(mid, b.roof.ridge_y, mid - x.x0 + x.z0).name, 'deepslate_tile_wall')

    def test_cone_and_a_block_with_no_wall(self):
        b = compile_text('box: 7 wide, 7 deep, 4 tall\nroof: cone, oak\n')
        self.assertEqual(b.roof.style, 'spire')
        (_, top), = [(p, blk.name) for p, blk in b.world.items() if p[1] == b.roof.ridge_y]
        self.assertEqual(top, 'oak_planks')                               # no oak wall: a full block

    def test_errors(self):
        for text, expect in (('box: 7 wide, 5 deep, 4 tall\nroof: spire', 'stands on a square'),
                             ('box: 8 wide, 8 deep, 4 tall\nroof: spire', 'make the box 7 or 9 wide'),
                             ('box: 7 wide, 7 deep, 4 tall\nroof: spire, pitch steep', 'steep already'),
                             ('box: 7 wide, 7 deep, 4 tall\nroof: spire, ridge front to back', 'no ridge'),
                             ('box: 7 wide, 7 deep, 4 tall\nwing: right, 3 wide, 3 deep\nroof: spire', 'put the spire on a tower'),
                             ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nroof: gable\ntower: front left, 4 wide, 3 storeys, spire',
                              'make the tower 3 or 5 wide'),
                             ('box: 9 wide, 9 deep, 4 tall\ntower: front left, 3 wide, 3 storeys, spire', "add a 'roof:' line")):
            with self.assertRaises(MasonError) as cm:
                compile_text(text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep47(unittest.TestCase):
    def check(self, text, expect):
        with self.assertRaises(MasonError) as cm:
            compile_text(text + '\n')
        self.assertIn(expect, str(cm.exception), text)

    def test_a_spire_line_and_a_spire_beside_a_gable(self):
        self.check('box: 7 wide, 7 deep, 4 tall\nspire: deepslate tiles', 'a spire goes on the roof line')
        self.check('box: 7 wide, 7 deep, 4 tall\nroof: gable, spire', 'a spire is the whole roof')

    def test_spire_roof_on_the_tower(self):
        b = compile_text('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nroof: gable, oak\n'
                         'tower: front left, 3 wide, 4 storeys, spire roof\n')
        self.assertTrue(b.tower.spire)


class Step48Pilasters(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step48_pilasters.mason.yaml'))

    def test_each_corner_a_2_by_2_pilaster_a_block_out(self):
        x, w = self.b.box, self.b.world
        self.assertTrue(x.corners_out)
        for cx, dx in ((x.x0, -1), (x.x1, 1)):
            for cz, dz in ((x.z0, -1), (x.z1, 1)):
                for px, pz in ((cx, cz), (cx + dx, cz), (cx, cz + dz), (cx + dx, cz + dz)):
                    self.assertEqual(w.get(px, 0, pz).name, 'stone_bricks', (px, pz))   # from the ground
                self.assertEqual(w.get(cx + dx, x.top - 1, cz + dz).name, 'stone_bricks')
        self.assertEqual(w.get(x.x0 - 1, x.top, x.z0 - 1).name, 'oak_stairs')  # under the roof's eave
        self.assertEqual(w.get(x.x0 + 1, 2, x.z0).name, 'stone')               # the wall stays in its plane

    def test_the_foot_wraps_the_pilaster_and_words(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nwalls: stone, cobblestone at the foot\n'
                         'corners: stone bricks, 2 wide, sticking out\n')
        x = b.box
        self.assertEqual(b.world.get(x.x0 - 1, 0, x.z0 - 1).name, 'cobblestone')
        self.assertEqual(b.world.get(x.x0 - 1, 1, x.z0 - 1).name, 'stone_bricks')

    def test_the_theme_gives_the_block(self):
        b = compile_text('theme: greymantle\nbox: 7 wide, 5 deep, 4 tall\ncorners: standing out\n',
                         folder=os.path.join(ROOT, 'scenes', 'greymantle'))
        self.assertEqual((b.box.corners, b.themed['corners']), ('dark_oak_log', 'dark oak logs'))
        b = compile_text('box: 7 wide, 5 deep, 4 tall\ncorners: standing out\n')
        self.assertEqual(b.box.corners, 'stone_bricks')                         # plain: the walls' block

    def test_errors(self):
        for text, expect in (('corners: stone bricks, 2 wide', 'or 2 x 2 when it stands out'),
                             ('corners: stone bricks, 3 wide, standing out', 'or 2 x 2 when it stands out'),
                             ('corners: oak logs, standing out\nwing: right, 3 wide, 3 deep', 'with a wing so far'),
                             ('corners: oak logs, standing out\nat: 0 from left, 3 from front', 'no room on the site')):
            with self.assertRaises(MasonError) as cm:
                compile_text('box: 7 wide, 5 deep, 4 tall\n' + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep48(unittest.TestCase):
    def check(self, text, expect):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\n' + text + '\n')
        self.assertIn(expect, str(cm.exception), text)

    def test_panels_set_back_and_a_pilaster_line(self):
        self.check('walls: stone, panels set back 1', "write 'corners: stone bricks, standing out'")
        self.check('pilasters: stone bricks', 'pilasters are the corner posts standing out')

    def test_standing_out_in_a_theme(self):
        sys.path.insert(0, HERE)
        from test_mason_themes import compile_with
        for theme in ('corners: standing out\n', 'corners: stone bricks, standing out\n'):
            with self.assertRaises(MasonError) as cm:
                compile_with(theme, 'theme: mine\nbox: 7 wide, 5 deep, 4 tall\n')
            self.assertIn("'standing out' goes in the house's own 'corners:' line", str(cm.exception))


class Step49DoorUpstairs(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step49_door_upstairs.mason.yaml'))

    def test_a_pair_upstairs_in_the_back_wall_on_a_ledge(self):
        d, w, x = self.b.door, self.b.world, self.b.box
        self.assertEqual(list(d.at), ['front'])
        (place, i), (dx, dy, dz) = next(iter(d.up_at.items()))
        self.assertEqual((place, i, dy, dz), ('back', 1, x.storey_base(1), x.z1))
        for cx in (dx, dx + 1):
            self.assertEqual(w.get(cx, dy, dz).name, 'oak_door')
            self.assertEqual(w.get(cx, dy, dz).props['facing'], '+z')
            self.assertEqual(w.get(cx, dy - 1, dz + 1).name, x.upper_floor)       # the ledge
            self.assertNotIn((cx, dy - 2, dz + 1), w)                             # nothing under it
        self.assertEqual(w.get(dx, dy + 2, dz).props['half'], 'top')              # its arch
        self.assertIn((dx, dy, dz), d.cells)

    def test_only_upstairs_and_more_storeys(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 3\ndoor: upstairs at the front\n')
        self.assertEqual(b.door.at, {})                                           # no door on the ground
        self.assertEqual(sorted(i for _, i in b.door.up_at), [1, 2])              # every storey above
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwindows: 2 per wall\ndoors: left upstairs\n')
        x, y, z = b.door.up_at[('left', 1)]
        self.assertEqual(b.world.get(x - 1, y - 1, z).name, 'oak_planks')
        self.assertFalse([c for c in b.windows.cells if c[0] == x and abs(c[2] - z) <= 1])   # windows clear of it

    def test_errors(self):
        for text, expect in (('door: back upstairs', "add 'storeys: 2'"),
                             ('storeys: 2\ndoor: upstairs', "'upstairs' goes on the place it marks"),
                             ('storeys: 2\ndoor: wing upstairs', "'upstairs' goes on the place it marks"),
                             ('box: 7 wide, 5 deep, 4 tall, 2 tall upstairs\nstoreys: 2\ndoor: back upstairs',
                              'not a half storey'),
                             ('storeys: 2\npatio: front\nbalcony: front\ndoor: front upstairs', 'leave out'),
                             ('storeys: 2\nwing: right, 3 wide, 3 deep\ndoor: right upstairs', 'shared with the wing'),
                             ('storeys: 2\nchimney: back, bricks\ndoor: back upstairs', 'has a door in its middle'),
                             ('storeys: 2\nat: 4 from left, 11 from front\ndoor: back upstairs', 'room on the site')):
            with self.assertRaises(MasonError) as cm:
                compile_text(('' if text.startswith('box') else 'box: 7 wide, 5 deep, 4 tall\n') + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep49(unittest.TestCase):
    def check(self, text, expect):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n' + text + '\n')
        self.assertIn(expect, str(cm.exception), text)

    def test_upstairs_on_its_own_a_floor_and_a_loading_door_line(self):
        self.check('door: back, upstairs', "'upstairs' goes on the place it marks, like 'door: back upstairs'")
        self.check('door: back, second floor', "is marked 'upstairs'")
        self.check('door: back, on the first storey', "is marked 'upstairs'")
        self.check('loading door: back', 'a door upstairs goes on the door line')


class Step50TowerOutside(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step50_tower_outside.mason.yaml'))

    def test_beside_the_left_wall_from_the_ground_with_a_doorway(self):
        b, w = self.b, self.b.world
        x, t = b.box, b.tower
        tb = t.box
        self.assertTrue(t.outside)
        self.assertEqual((tb.x1, tb.z0, tb.width, tb.base), (x.x0 - 1, x.z0, 5, x.base))   # against it, in line
        self.assertEqual(tb.x0, (16 - 9 - 5) // 2)                                # the house, tower and all, centred
        self.assertEqual(w.get(tb.x0, x.base, tb.z0).name, 'stone_bricks')         # its own corner post
        self.assertEqual(w.get(tb.x0, 0, tb.z0 + 2).name, 'cobblestone')          # on the plinth
        bx, tx, z = t.doorway
        self.assertEqual((bx, tx, z), (x.x0, tb.x1, tb.z0 + 2))
        for i in range(x.storeys):                                                 # a doorway on each storey
            for yy in (x.storey_base(i), x.storey_base(i) + 1):
                self.assertNotIn((bx, yy, z), w)
                self.assertNotIn((tx, yy, z), w)
        self.assertFalse([c for c in b.windows.cells if c[0] == x.x0])           # none in the wall behind it
        self.assertEqual(w.get(x.x0 - 1, 1, x.z0 - 1), None)                      # no pilaster at its corner
        self.assertEqual(t.roof_y, tb.top + 7)                                     # its spire

    def test_on_the_right_at_the_back(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nroof: gable, oak\ntower: back right, 3 wide, 2 storeys, outside\n')
        x, tb = b.box, b.tower.box
        self.assertEqual((tb.x0, tb.z1), (x.x1 + 1, x.z1))
        self.assertEqual(x.x0, (16 - 7 - 3) // 2)
        self.assertEqual(b.tower.doorway, (x.x1, tb.x0, x.z1 - 2))               # clear of the box's corner

    def test_errors(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nroof: gable, oak\n'
        for text, expect in (('tower: front left, 3 wide, 2 storeys, outside', 'more storeys than the box'),
                             ('tower: front left, 6 wide, 3 storeys, outside', 'no deeper than the box'),
                             ('wing: left, 3 wide, 3 deep\ntower: front left, 3 wide, 3 storeys, outside', 'the wing is on the left'),
                             ('chimney: front left\ntower: front left, 3 wide, 3 storeys, outside', 'the chimney stands where'),
                             ('door: left\ntower: front left, 5 wide, 3 storeys, outside', 'left door would open into the tower'),
                             ('at: 7 from left, 3 from front\ntower: front right, 3 wide, 3 storeys, outside', 'no room on the site'),
                             ('tower: front left, 3 wide, 3 storeys, outside, not spir', "'not spir'")):
            with self.assertRaises(MasonError) as cm:
                compile_text(two + text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep50(unittest.TestCase):
    def check(self, text, expect):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nroof: gable, oak\n' + text + '\n')
        self.assertIn(expect, str(cm.exception), text)

    def test_against_a_wall_and_a_doorway(self):
        self.check('tower: against the left wall, 3 wide, 3 storeys, outside', 'name the corner')
        self.check('tower: front left, 3 wide, 3 storeys, outside, with a door', 'has a doorway into the house')


class Step51CornersUpstairs(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step51_corners_upstairs.mason.yaml'))

    def test_stone_corners_below_and_oak_posts_upstairs(self):
        x, w = self.b.box, self.b.world
        up = x.storey_box(1)
        self.assertEqual((x.corners, x.upper_corners), ('stone_bricks', 'oak_log'))
        for y in range(x.base, x.storey_base(1) - 1):                      # the ground storey's corner
            self.assertEqual(w.get(x.x0, y, x.z0).name, 'stone_bricks')
        for y in range(x.storey_base(1) - 1, x.top + 1):                    # the jettied storey's post
            self.assertEqual(w.get(up.x0, y, up.z0).name, 'oak_log')
        self.assertEqual(w.get(up.x0 + 2, x.storey_base(1) - 1, up.z0).name, 'oak_log')   # the beam: the posts' block

    def test_part_by_part_over_a_theme(self):
        two = 'theme: greymantle\nbox: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        b = compile_text(two + 'corners: spruce logs upstairs\n')
        self.assertEqual((b.box.corners, b.box.upper_corners), ('dark_oak_log', 'spruce_log'))
        b = compile_text(two)
        self.assertEqual(b.box.corners_of(1), 'dark_oak_log')                  # left out: the same all the way up

    def test_errors(self):
        for text, expect in (('box: 7 wide, 5 deep, 4 tall\ncorners: oak logs upstairs', "add 'storeys: 2'"),
                             ('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\ncorners: oak logs upstairs, standing out',
                              'one post from the ground to the eaves'),
                             ('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\ncorners: oak logs upstairs, spruce logs upstairs',
                              "'spruce logs upstairs' is extra")):
            with self.assertRaises(MasonError) as cm:
                compile_text(text + '\n')
            self.assertIn(expect, str(cm.exception), text)


class RefinementAfterStep51(unittest.TestCase):
    def check(self, text, expect):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n' + text + '\n', 'house.mason')
        self.assertIn(expect, str(cm.exception), text)

    def test_storeys_said_another_way_point_to_upstairs(self):
        self.check('corners: oak logs on the upper storey', "are marked 'upstairs'")
        self.check('corners: oak logs on the second floor', "are marked 'upstairs'")
        self.check('corners: oak logs upstairs only', 'so say both')
        self.check('corners: stone bricks downstairs, oak logs upstairs', 'so say both')

    def test_other_words_for_the_posts(self):
        self.check('corner posts: oak logs', 'house.mason:3: the posts at the corners go on the corners line')
        self.check('quoins: stone bricks', 'go on the corners line')
        self.check('beam: oak logs', "'corners: stone bricks, oak logs upstairs'")


class Step52WideChimney(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step52_wide_chimney.mason.yaml'))

    def test_a_stack_three_blocks_along_the_left_wall(self):
        c, w = self.b.chimney, self.b.world
        self.assertEqual((c.wall, c.wide, c.cells), ('left', 3, [(3, 6), (3, 7), (3, 8)]))
        self.assertEqual((c.x, c.z, c.top), (3, 7, 14))                 # the middle block: step 26's column
        for z in (6, 7, 8):
            self.assertEqual({w.get(3, y, z).name for y in range(15)}, {'stone_bricks'})

    def test_the_hearth_in_front_of_the_middle_block(self):
        self.assertEqual(self.b.chimney.fire, (4, 1, 7))
        self.assertEqual(self.b.world.get(4, 1, 7).name, 'campfire')

    def test_no_window_behind_the_stack(self):
        self.assertEqual([p for p in self.b.windows.cells if p[0] == 4], [(4, 7, 5)])   # beside it, upstairs
        b = compile_text('box: 7 wide, 9 deep, 4 tall\nwindows: 3 per wall\nchimney: left, 3 wide\n')
        self.assertEqual(sorted(z for x, _, z in b.windows.cells if x == b.box.x0), [5, 9])   # the middle one, z 7, would open onto it

    def test_only_the_stack_changes_from_step26(self):
        base = compile_file(os.path.join(STEPS, 'step26_side_chimney.mason.yaml'))
        diff = changed(base.world, self.b.world)
        self.assertEqual({p for p in diff if p[0] == 3}, {(3, y, z) for y in range(15) for z in (6, 8)})
        self.assertFalse({p for p in diff if p[0] != 3})

    def test_centred_as_a_door_pair_and_on_any_wall(self):
        b = compile_text('box: 10 wide, 9 deep, 6 tall\nchimney: back, 4 wide, with a hearth\n')
        self.assertEqual(b.chimney.cells, [(x, b.box.z1 + 1) for x in range(6, 10)])   # x 6..9 on x 3..12
        self.assertEqual(b.chimney.fire[0], 7)                               # the 1-wide chimney's block
        one = compile_text('box: 10 wide, 9 deep, 6 tall\nchimney: back, 1 wide, with a hearth\n')
        self.assertEqual(one.world.blocks, compile_text('box: 10 wide, 9 deep, 6 tall\n'
                                                        'chimney: back, with a hearth\n').world.blocks)

    def test_errors(self):
        for text, said in (('chimney: back right, 3 wide\n', 'against the middle of a wall'),
                           ('chimney: inside, back right, 2 wide\n', 'against the middle of a wall'),
                           ('chimney: left, 4 wide\n', 'too short for a chimney 4 wide'),
                           ('chimney: left, 2 wide, 3 wide\n', 'say how wide once'),
                           ('chimney: left, 0 wide\n', 'at least 1 wide')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep52(unittest.TestCase):
    def test_a_chimney_moves_along_its_wall(self):
        b = compile_text('box: 10 wide, 8 deep, 5 tall\nchimney: left, 3 wide, 1 back of the middle, with a hearth\n')
        self.assertEqual(b.chimney.cells, [(2, 7), (2, 8), (2, 9)])
        self.assertEqual(b.chimney.fire, (3, 0, 8))
        self.assertEqual(compile_text(BOX + 'chimney: back, 1 right\n').chimney.x, 8)   # 1 wide too

    def test_pointers(self):
        for text, said in (('chimney: left, 3 wide, 1 right\n', 'move the chimney to the front or back'),
                           ('chimney: left, 3 wide, 2 back\n', "moved past the left wall's corner"),
                           ('chimney: back right, 1 back\n', 'only a chimney in the middle of a wall moves'),
                           ('chimney: left, 1 back, 1 front\n', 'say once how far from the middle'),
                           ('chimney: left, 3 deep\n', 'one block deep'),
                           ('chimney: left, forge hood\n', 'a chimney breast is a chimney inside'),
                           ('chimney breast: left\n', "the chimney's stack goes on the chimney line"),
                           ('hood: left\n', "the chimney's stack goes on the chimney line")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class Step53ChimneyBreast(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step53_chimney_breast.mason.yaml'))

    def test_a_breast_two_wide_against_the_left_wall_in_the_room(self):
        c, x, w = self.b.chimney, self.b.box, self.b.world
        self.assertTrue(c.inside and c.hearth)
        self.assertEqual((c.wall, c.cells, c.against), ('left', [(5, 6), (5, 7)], [(4, 6), (4, 7)]))
        self.assertEqual(c.top, self.b.roof.ridge_y + 2)
        self.assertEqual(w.get(5, x.base, 6).name, 'campfire')             # the fire in its foot
        self.assertNotIn((5, x.base + 1, 6), w)                             # open above it
        for y in range(x.base + 2, c.top + 1):                              # through the floor and the roof
            self.assertEqual(w.get(5, y, 6).name, 'stone_bricks', y)
        for y in range(x.base, c.top + 1):
            self.assertEqual(w.get(5, y, 7).name, 'stone_bricks', y)
        for y in range(x.top + 1, c.top + 1):                               # the wall behind, carried up
            self.assertEqual(w.get(4, y, 6).name, 'stone_bricks', y)
        self.assertEqual(w.get(4, x.top, 6).name, 'calcite')                # the wall itself unchanged

    def test_no_window_onto_it_and_stairs_keep_clear(self):
        self.assertFalse([p for p in self.b.windows.cells if p[0] == 4 and p[2] in (6, 7)])
        b = compile_text('box: 9 wide, 7 deep, 4 tall\nstoreys: 2\nstairs: oak\n'
                         'chimney: inside, back, 3 wide, with a hearth\n')
        self.assertFalse({(x, z) for x, _, z in b.stairs.cells} & set(b.chimney.cells + [(7, 8)]))

    def test_moved_and_corner_unchanged(self):
        b = compile_text(BOX + 'chimney: inside, right, 1 front of the middle\n')
        self.assertEqual(b.chimney.cells, [(9, 6)])
        corner = compile_text(BOX + 'chimney: inside, back right\n').chimney
        self.assertEqual((corner.cells, corner.against), ([(8, 7)], []))


class RefinementAfterStep53(unittest.TestCase):
    def test_a_breast_keeps_clear_of_a_tower_and_dormers(self):
        for text, said in (('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nroof: gable\n'
                            'tower: front left, 4 wide, 3 storeys\nchimney: inside, left, 2 wide\n',
                            'the chimney breast stands where the tower rises'),
                           ('box: 8 wide, 6 deep, 4 tall, 2 tall upstairs\nstoreys: 2\nroof: gable\n'
                            'dormers: 2 at the front\nchimney: inside, front, 2 wide\n',
                            'put the dormers on another slope')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))
        compile_text('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nroof: gable\n'
                     'tower: front left, 3 wide, 3 storeys\nchimney: inside, right, 2 wide\n')   # far apart: fine


class Step54Band(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step54_band.mason.yaml'))

    def test_a_row_round_the_walls_at_the_upper_floor(self):
        b, x, w = self.b, self.b.box, self.b.world
        y = x.storey_base(1) - 1
        self.assertEqual((x.band, x.band_at, y), ('polished_diorite', 'at', 5))
        ring = {(i, z) for i in range(x.x0, x.x1 + 1) for z in range(x.z0, x.z1 + 1)
                if i in (x.x0, x.x1) or z in (x.z0, x.z1)}
        corners = {(i, z) for i in (x.x0, x.x1) for z in (x.z0, x.z1)}
        for i, z in ring:
            self.assertEqual(w.get(i, y, z).name, 'oak_log' if (i, z) in corners else 'polished_diorite', (i, z))

    def test_only_the_band_changes_from_step8(self):
        base = compile_file(os.path.join(STEPS, 'step08_two_storeys.mason.yaml'))
        self.assertEqual({p[1] for p in changed(base.world, self.b.world)}, {5})

    def test_under_the_upper_floor_and_round_a_jetty(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\njetty: 1\ncorners: oak logs\n'
                         'walls: stone bricks, spruce upstairs, andesite band under the upper floor\n')
        x = b.box
        self.assertEqual(b.world.get(x.x0 + 2, x.storey_base(1) - 2, x.z0).name, 'andesite')   # the top row below
        self.assertEqual(b.world.get(x.x0 + 2, x.storey_base(1) - 1, x.z0 - 1).name, 'oak_log')    # the beam stays
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\njetty: 1\nwalls: andesite band at the upper floor\n')
        self.assertEqual(b.world.get(b.box.x0 + 2, b.box.storey_base(1) - 1, b.box.z0 - 1).name, 'andesite')

    def test_logs_lie_along_the_wall(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
                         'walls: oak, stripped oak logs band at the upper floor\n')
        w, x = b.world, b.box
        self.assertEqual(w.get(x.x0 + 2, 4, x.z0).props.get('axis'), 'x')
        self.assertEqual(w.get(x.x0, 4, x.z0 + 2).props.get('axis'), 'z')

    def test_errors(self):
        two = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\n'
        for text, said in (('box: 7 wide, 5 deep, 4 tall\nwalls: andesite band at the upper floor\n',
                            'no upper floor for the band'),
                           (two + 'walls: andesite band\n', "say the band's block and where it runs"),
                           (two + 'walls: andesite band at the middle\n', "say the band's block and where it runs"),
                           (two + 'walls: andesite band at the upper floor, granite band under the upper floor\n',
                            'one band so far'),
                           (two + 'walls: stone bricks, spruce upstairs, andesite band at the upper floor\n',
                            "put the band 'under the upper floor'"),
                           (two + 'band: andesite\n', 'the band goes on the walls line'),
                           (two + 'girt: spruce\n', 'the band goes on the walls line')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep54(unittest.TestCase):
    def test_a_band_said_other_ways(self):
        for said, want in (('a polished diorite band at the upper floor', ('polished_diorite', 'at')),
                           ('band of polished diorite under the upper floor', ('polished_diorite', 'under')),
                           ('an andesite band below the first floor', ('andesite', 'under'))):
            b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwalls: ' + said + '\n')
            self.assertEqual((b.box.band, b.box.band_at), want, said)


class Step55Posts(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step55_posts.mason.yaml'))

    def test_posts_every_3_upstairs_between_the_corners(self):
        b, x, w = self.b, self.b.box, self.b.world
        self.assertEqual((x.posts, x.posts_every, x.posts_up), ('oak_log', 3, True))
        up = x.storey_box(1)
        y = x.storey_base(1) + 1
        logs = {(i, z) for (i, yy, z), blk in w.items() if yy == y and blk.name == 'oak_log'}
        corners = {(i, z) for i in (up.x0, up.x1) for z in (up.z0, up.z1)}
        self.assertEqual(logs - corners, {(up.x0 + 3, up.z0), (up.x0 + 3, up.z1), (up.x0, up.z0 + 3), (up.x1, up.z0 + 3)})
        self.assertFalse({p for p, blk in w.items() if p[1] < x.storey_base(1) - 1 and blk.name == 'oak_log'
                          and (p[0], p[2]) not in corners})   # none on the stone storey

    def test_only_the_posts_change_from_step51(self):
        base = compile_file(os.path.join(STEPS, 'step51_corners_upstairs.mason.yaml'))
        diff = changed(base.world, self.b.world)
        self.assertTrue(diff)
        self.assertEqual({self.b.world.get(*p).name for p in diff}, {'oak_log'})

    def test_battens_on_every_storey_and_windows_stay(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwindows: 3 per wall\n'
                         'walls: spruce, cobblestone at the foot, stripped spruce log battens every 2\n')
        w, x = b.world, b.box
        self.assertEqual(w.get(x.x0 + 2, 1, x.z0).name, 'stripped_spruce_log')
        self.assertEqual(w.get(x.x0 + 2, 0, x.z0).name, 'cobblestone')          # posts stand on the foot
        self.assertEqual(w.get(x.x0 + 2, x.storey_base(1) + 1, x.z0).name, 'stripped_spruce_log')
        for px, py, pz in b.windows.cells:                                         # windows keep their glass
            self.assertEqual(w.get(px, py, pz).name, 'glass_pane')

    def test_a_band_runs_over_the_posts(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwalls: spruce, stripped spruce log battens every 2, '
                         'stripped oak logs band at the upper floor\n')
        self.assertEqual(b.world.get(b.box.x0 + 2, b.box.storey_base(1) - 1, b.box.z0).name, 'stripped_oak_log')

    def test_errors(self):
        for text, said in (('box: 7 wide, 5 deep, 4 tall\nwalls: oak posts every 3 upstairs\n', 'no upstairs for the posts'),
                           (BOX.replace('walls: stone bricks', 'walls: oak posts every 1'), 'at least 2 apart'),
                           (BOX.replace('walls: stone bricks', 'walls: oak posts'), "say the posts' block and how far apart"),
                           (BOX.replace('walls: stone bricks', 'walls: timber framed'), "say the posts' block"),
                           (BOX.replace('walls: stone bricks', 'walls: oak posts every 2, birch posts every 3'),
                            'say the posts once'),
                           (BOX + 'timber frame: oak\n', 'posts along the walls go on the walls line'),
                           (BOX + 'battens: oak\n', 'posts along the walls go on the walls line')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep55(unittest.TestCase):
    def test_posts_said_other_ways(self):
        for said in ('a dark oak log post every 3 upstairs', 'posts of dark oak log every 3 upstairs',
                     'dark oak log posts upstairs every 3', 'dark oak log studs every 3 blocks upstairs'):
            b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwalls: spruce, ' + said + '\n')
            self.assertEqual((b.box.posts, b.box.posts_every, b.box.posts_up), ('dark_oak_log', 3, True), said)

    def test_a_stray_post_or_band_word_after_another_mark_points_to_its_form(self):
        for said, msg in (('dark oak posts upstairs', "say the posts' block and how far apart"),
                          ('cobblestone band at the foot', "say the band's block and where it runs")):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwalls: spruce, ' + said + '\n')
            self.assertIn(msg, str(cm.exception))


class Step56FlushEaves(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step56_flush_eaves.mason.yaml'))

    def test_no_overhang_and_the_same_ridge(self):
        b, x = self.b, self.b.box
        base = compile_file(os.path.join(STEPS, 'step11_hip_roof.mason.yaml'))
        self.assertTrue(b.roof.flush)
        self.assertEqual(b.roof.ridge_y, base.roof.ridge_y)
        roof = [p for p, blk in b.world.items() if blk.name.startswith('oak_s')]
        self.assertEqual((min(p[0] for p in roof), max(p[0] for p in roof)), (x.x0, x.x1))
        self.assertEqual((min(p[2] for p in roof), max(p[2] for p in roof)), (x.z0, x.z1))
        self.assertEqual(min(p[1] for p in roof), x.top + 1)         # on the walls' top
        self.assertEqual(changed(base.world, b.world) - {p for p, _ in base.world.items()
                                                          if base.world.get(*p).name.startswith('oak_s')}, set())

    def test_every_style_but_a_spire(self):
        for roof in ('gable, flush', 'gable, pitch steep, flush', 'shed, flush', 'flat, flush', 'flush hip'):
            b = compile_text(BOX + 'roof: ' + roof + '\n')
            xs = [p[0] for p, blk in b.world.items() if 'stairs' in blk.name or 'slab' in blk.name]
            self.assertEqual((min(xs), max(xs)), (b.box.x0, b.box.x1), roof)

    def test_said_other_ways(self):
        for said in ('no overhang', 'no eaves', 'flush eaves', 'flush with the walls'):
            self.assertTrue(compile_text(BOX + 'roof: hip, ' + said + '\n').roof.flush, said)

    def test_errors(self):
        for text, said in (('roof: flat, parapet, flush', 'no overhang already'),
                           ('roof: spire, flush at the sides', 'its own eave'),
                           ('roof: gable, flush, no eaves', 'said twice')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text('box: 7 wide, 7 deep, 4 tall\n' + text + '\n')
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep56(unittest.TestCase):
    def test_a_flush_steep_gable_keeps_its_ridge_and_chimney(self):
        a = compile_file(os.path.join(STEPS, 'step27_steep_roof.mason.yaml'))
        b = compile_file(os.path.join(STEPS, 'step56b_flush_gable.mason.yaml'))
        self.assertEqual((b.roof.ridge_y, b.chimney.top), (a.roof.ridge_y, a.chimney.top))
        tiles = [p for p, blk in b.world.items() if blk.name.startswith('deepslate_tile')]
        self.assertEqual(min(p[2] for p in tiles), b.box.storey_box(1).z0)   # the jettied front, no further

    def test_eaves_said_as_there_point_to_flush(self):
        for said in ('with eaves', '1 block overhang', 'overhang of 2', 'eaves'):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + 'roof: gable, ' + said + '\n')
            self.assertIn("for none, write it like 'roof: gable, oak, flush'", str(cm.exception))
        for line in ('eaves: none', 'verge: flush'):
            with self.subTest(line), self.assertRaises(MasonError) as cm:
                compile_text(BOX + line + '\n')
            self.assertIn('the eaves go on the roof line', str(cm.exception))


class Step57ChimneyCap(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step57_chimney_cap.mason.yaml'))

    def test_a_slab_on_every_column_and_nothing_else_changes(self):
        b, c = self.b, self.b.chimney
        base = compile_file(os.path.join(STEPS, 'step52_wide_chimney.mason.yaml'))
        self.assertTrue(c.capped)
        self.assertEqual(c.top, base.chimney.top)
        caps = {(x, z) for (x, y, z), blk in b.world.items() if y == c.top + 1}
        self.assertEqual(caps, set(c.cells))
        self.assertEqual({b.world.get(x, c.top + 1, z).name for x, z in c.cells}, {'stone_brick_slab'})
        self.assertEqual(changed(base.world, b.world), {(x, c.top + 1, z) for x, z in c.cells})

    def test_a_cap_of_another_block_and_a_lower_top(self):
        b = compile_text(BOX + 'roof: gable, oak\nchimney: left, stone bricks, capped with deepslate bricks, '
                               '1 above the ridge\n')
        c = b.chimney
        self.assertEqual(c.top, b.roof.ridge_y + 1)
        self.assertEqual(b.world.get(c.x, c.top + 1, c.z).name, 'deepslate_brick_slab')

    def test_a_breast_caps_the_wall_behind_it_too(self):
        b = compile_text(BOX + 'roof: gable, oak\nchimney: inside, left, 2 wide, capped\n')
        c = b.chimney
        caps = {(x, z) for (x, y, z), blk in b.world.items() if y == c.top + 1}
        self.assertEqual(caps, set(c.cells + c.against))

    def test_said_other_ways(self):
        for said in ('with a cap', 'a cap of stone bricks', 'capped in stone bricks'):
            self.assertTrue(compile_text(BOX + 'chimney: left, stone bricks, ' + said + '\n').chimney.capped, said)
        for said in ('top 1 above the ridge', '1 block over the roof'):
            self.assertEqual(compile_text(BOX + 'chimney: left, ' + said + '\n').chimney.above, 1, said)

    def test_errors(self):
        for text, said in (('chimney: left, stone, capped', "no slabs of 'stone'"),
                           ('chimney: left, capped, capped with oak', 'say it once'),
                           ('chimney: left, 0 above the ridge', 'at least 1 above'),
                           ('chimney: left, 1 above the ridge, 2 above the ridge', 'say it once')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text + '\n')
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep57(unittest.TestCase):
    def test_the_cap_stands_where_step_57s_top_was(self):
        a = compile_file(os.path.join(STEPS, 'step57_chimney_cap.mason.yaml'))
        b = compile_file(os.path.join(STEPS, 'step57b_cap_above_the_ridge.mason.yaml'))
        self.assertEqual(b.chimney.top + 1, a.chimney.top)
        c = b.chimney
        self.assertEqual({b.world.get(x, c.top + 1, z).name for x, z in c.cells}, {'deepslate_brick_slab'})

    def test_a_cap_line_points_to_the_chimney_line(self):
        for line in ('cap: bricks', 'chimney cap: stone bricks', 'chimney pot: yes'):
            with self.subTest(line), self.assertRaises(MasonError) as cm:
                compile_text(BOX + line + '\n')
            self.assertIn('the cap goes on the chimney line', str(cm.exception))


class Step58Crenellations(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step58_crenellations.mason.yaml'))

    def test_merlons_every_other_block_from_each_corner(self):
        b, x = self.b, self.b.box
        y = b.roof.ridge_y + 1
        merlons = {(p[0], p[2]) for p in b.world.blocks if p[1] == y}
        self.assertEqual({mx for mx, mz in merlons if mz == x.z0}, {x.x0, x.x0 + 2, x.x1 - 2, x.x1})
        self.assertEqual({mz for mx, mz in merlons if mx == x.x0}, {x.z0, x.z0 + 2, x.z1})
        self.assertEqual({b.world.get(mx, y, mz).name for mx, mz in merlons}, {'stone_bricks'})
        base = compile_file(os.path.join(STEPS, 'step17_parapet.mason.yaml'))
        self.assertEqual(changed(base.world, b.world), {(mx, y, mz) for mx, mz in merlons})

    def test_an_even_wall_is_the_same_from_either_end(self):
        for wide, want in ((6, [0, 2, 3, 5]), (8, [0, 2, 5, 7])):    # a merlon, or a gap, 2 wide in the middle
            b = compile_text(f'box: {wide} wide, 5 deep, 4 tall\nroof: flat, parapet, crenellated\n')
            x, y = b.box, b.roof.ridge_y + 1
            front = sorted(p[0] - x.x0 for p in b.world.blocks if p[1] == y and p[2] == x.z0)
            self.assertEqual(front, want, wide)

    def test_a_wing_gets_merlons_on_its_own_parapet(self):
        b = compile_text('box: 9 wide, 7 deep, 4 tall\nwing: right, 4 wide, 4 deep\nroof: flat, parapet, crenellated\n')
        wb, y = b.wing.box, b.wing.roof_y + 1
        self.assertTrue([p for p in b.world.blocks if p[1] == y and p[0] > b.box.x1])
        self.assertIsNotNone(b.world.get(wb.x1, y, wb.z1))                # its outer corner

    def test_said_other_ways(self):
        for said in ('crenellated parapet', 'parapet, battlemented', 'parapet, with battlements', 'castellated parapet'):
            self.assertTrue(compile_text(BOX + 'roof: flat, ' + said + '\n').roof.crenellated, said)

    def test_errors(self):
        for text, said in (('roof: flat, crenellated', 'the merlons stand on a parapet'),
                           ('roof: gable, crenellated', "only a flat roof's parapet is crenellated")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text + '\n')
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep58(unittest.TestCase):
    def test_a_keep_and_its_lower_wing_each_crenellated(self):
        b = compile_file(os.path.join(STEPS, 'step58b_crenellated_wing.mason.yaml'))
        x, wb = b.box, b.wing.box
        self.assertIsNotNone(b.world.get(x.x0, b.roof.ridge_y + 1, x.z0))     # the keep's corner merlon
        self.assertIsNotNone(b.world.get(wb.x0, b.wing.roof_y + 1, wb.z0))    # the wing's
        self.assertLess(b.wing.roof_y, b.roof.ridge_y)

    def test_a_battlements_line_points_to_the_roof_line(self):
        for line in ('battlements: stone bricks', 'crenellations: yes', 'parapet: stone bricks', 'merlons: every 2'):
            with self.subTest(line), self.assertRaises(MasonError) as cm:
                compile_text(BOX + line + '\n')
            self.assertIn('the parapet and its merlons go on the roof line', str(cm.exception))


class Step59SetBack(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step59_set_back.mason.yaml'))

    def test_each_storey_2_in_on_every_side(self):
        x = self.b.box
        self.assertEqual((x.storeys, x.setback, x.setback_every), (3, 2, 1))
        for i in range(3):
            s = x.storey_box(i)
            self.assertEqual((s.x0, s.z0, s.width, s.depth), (x.x0 + 2 * i, x.z0 + 2 * i, 11 - 4 * i, 11 - 4 * i))

    def test_a_terrace_with_a_crenellated_parapet_round_each_tier(self):
        b, x = self.b, self.b.box
        y = x.storey_base(1) - 1                                  # the floor under the second storey
        self.assertEqual(b.world.get(x.x0, y, x.z0).name, 'stone_bricks')     # the terrace's edge
        self.assertEqual(b.world.get(x.x0 + 1, y, x.z0 + 1).name, 'oak_planks')   # its floor
        self.assertEqual(b.world.get(x.x0, y + 1, x.z0).name, 'stone_bricks')     # the parapet
        self.assertEqual(b.world.get(x.x0, y + 2, x.z0).name, 'stone_bricks')     # a corner merlon
        self.assertIsNone(b.world.get(x.x0 + 1, y + 2, x.z0))                     # a gap
        self.assertIsNone(b.world.get(x.x0 + 1, y + 1, x.z0 + 1))                 # open over the terrace

    def test_the_ladder_climbs_each_tier_on_a_pier(self):
        b, x = self.b, self.b.box
        for i in (1, 2):
            s = x.storey_box(i)
            rungs = [c for c in b.ladder if c[1] in range(x.storey_base(i - 1), x.storey_base(i))]
            self.assertEqual({(cx, cz) for cx, _, cz in rungs}, {(s.x0 + 1, s.z1 - 1)})
            for cx, cy, cz in rungs:
                self.assertIsNotNone(b.world.get(cx, cy, cz + 1))    # a wall or a pier behind each rung

    def test_tiers_of_two_storeys_and_a_hip_roof_on_the_top_one(self):
        b = compile_text('box: 11 wide, 11 deep, 4 tall\nstoreys: 4, set back 1 every 2 storeys\nroof: hip\n')
        x = b.box
        self.assertEqual([x.storey_box(i).x0 for i in range(4)], [x.x0, x.x0, x.x0 + 1, x.x0 + 1])
        tiles = [p for p, blk in b.world.items() if blk.name.startswith('oak_stairs')]
        self.assertEqual(min(p[0] for p in tiles), x.x0)                    # the top tier's eave, a block out

    def test_said_other_ways(self):
        for said, want in (('set back 2 each storey', (3, 2, 1)), ('stepping in 2 every 2 storeys', (4, 2, 2)),
                           ('stepped in 1 block all round every storey', (3, 1, 1)), ('set back 2', (3, 2, 1))):
            n = 4 if want[0] == 4 else 3
            b = compile_text(f'box: 13 wide, 13 deep, 4 tall\nstoreys: {n}, {said}\n')
            self.assertEqual((b.box.storeys, b.box.setback, b.box.setback_every), want, said)

    def test_errors(self):
        big = 'box: 11 wide, 11 deep, 4 tall\n'
        for text, said in (('storeys: 2, set back 2 every 2 storeys', 'nothing above it to set back'),
                           ('storeys: 3, set back 4', 'the top tier would be'),
                           ('storeys: 3, tiers of 2', "say how far each tier stands in"),
                           ('storeys: 3, set back 0', 'no set-back'),
                           ('storeys: 3, set back 1\nchimney: left', "can't have a chimney so far"),
                           ('storeys: 3, set back 1\nstairs: oak', "can't have stairs"),
                           ('storeys: 3, set back 1\njetty: 1 block at the front', "can't have a jetty")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(big + text + '\n')
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep59(unittest.TestCase):
    def test_two_tiers_of_two_and_a_plain_terrace(self):
        b = compile_file(os.path.join(STEPS, 'step59b_tiers_of_two.mason.yaml'))
        x = b.box
        self.assertEqual([x.storey_box(i).width for i in range(4)], [11, 11, 7, 7])
        y = x.storey_base(2) - 1
        self.assertEqual(b.world.get(x.x0 + 1, y, x.z0 + 1).name, 'oak_planks')   # the terrace
        self.assertIsNone(b.world.get(x.x0, y + 1, x.z0))                          # no parapet: the roof has none

    def test_a_tier_line_points_to_the_storeys_line(self):
        for line in ('tiers: 3', 'setback: 2', 'terrace: 2 wide'):
            with self.subTest(line), self.assertRaises(MasonError) as cm:
                compile_text(BOX + line + '\n')
            self.assertIn('a set-back goes on the storeys line', str(cm.exception))


class Step60Yard(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step60_yard.mason.yaml'))

    def test_a_gravel_lane_round_the_site_and_grass_inside(self):
        w = self.b.world
        self.assertEqual({w.get(x, -1, z).name for x in (0, 1, 14, 15) for z in range(16)}, {'gravel'})
        self.assertEqual({w.get(x, -1, z).name for x in range(16) for z in (0, 1, 14, 15)}, {'gravel'})
        self.assertEqual(w.get(3, -1, 12).name, 'grass_block')

    def test_a_dirt_path_from_the_lane_to_the_front_step(self):
        b = self.b
        (sx, sy, sz), = b.steps
        self.assertEqual(b.yard.paths, [(sx, z) for z in range(2, sz)])
        self.assertEqual({b.world.get(x, -1, z).name for x, z in b.yard.paths}, {'dirt_path'})

    def test_an_oak_fence_round_the_yard_and_a_gate_where_the_path_comes_in(self):
        w, yd = self.b.world, self.b.yard
        ring = {(x, z) for x in range(2, 14) for z in range(2, 14) if x in (2, 13) or z in (2, 13)}
        self.assertEqual(set(yd.ring) | set(yd.gap), ring)
        self.assertEqual({w.get(x, 0, z).name for x, z in yd.ring}, {'oak_fence'})
        self.assertEqual([w.get(x, 0, z).name for x, z in yd.gap], ['oak_fence_gate'])
        self.assertEqual(yd.gap, [(self.b.door.at['front'][0], 2)])

    def test_the_house_is_the_step_6_house(self):
        a = compile_file(os.path.join(STEPS, 'step06_door_and_windows.mason.yaml')).world
        b = self.b.world
        self.assertEqual({p: k.name for p, k in a.items() if p[1] >= 0 and 2 < p[0] < 13 and 2 < p[2] < 13},
                         {p: k.name for p, k in b.items() if p[1] >= 0 and 2 < p[0] < 13 and 2 < p[2] < 13})

    def test_said_other_ways(self):
        for said in ('grass, path of dirt path to the door, lane of gravel 2 wide, fence of oak with a gate',
                     'oak fence and gate, 2-wide gravel lane round the edge, dirt path up to the door',
                     'fenced with oak, gated, a gravel lane, a dirt path'):
            b = compile_text(BOX + 'door: front\n' + f'yard: {said}\n')
            y = b.yard
            self.assertEqual((y.path, y.path_block, y.lane, y.lane_block, y.fence_block, y.gate),
                             (True, 'dirt_path', 2, 'gravel', 'oak_fence', True), said)

    def test_a_3_wide_path_and_the_fence_of_the_theme_patio_wood(self):
        b = compile_text('theme: greymantle\n' + BOX + 'door: front\nyard: 3 wide path to the door, fence, gate\n')
        x = b.door.at['front'][0]
        self.assertEqual(sorted({px for px, _ in b.yard.paths}), [x - 1, x, x + 1])
        self.assertEqual((b.yard.fence_block, b.yard.gate_block), ('spruce_fence', 'spruce_fence_gate'))
        self.assertEqual(len(b.yard.gap), 3)

    def test_errors(self):
        for text, said in (('yard: gravel lane 6 wide', 'the house stands in the lane'),
                           ('yard: grass, cobblestone', "is extra"),
                           ('yard: gate', 'a gate hangs in'),
                           ('yard: fence, walled', 'not both'),
                           ('yard: path to the back door', 'to the front door so far'),
                           ('yard: fence, 2 wide', 'say what is 2 wide'),
                           ('yard: path 2 tall', 'so many wide'),
                           ('yard: stone fence', "no fence of 'stone'"),
                           ('yard: fence, birch gate', "no gate of 'birch'")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + 'door: front\n' + text + '\n')
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep60(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step60b_walled_yard.mason.yaml'))

    def test_a_paved_yard_walled_round_the_site_in_the_house_walls(self):
        w, yd = self.b.world, self.b.yard
        self.assertEqual((yd.lane, yd.fence, yd.tall), (0, 'wall', 3))
        self.assertEqual(w.get(3, -1, 12).name, 'cobblestone')
        self.assertEqual({w.get(x, 0, z).name for x, z in yd.ring} - {'mossy_cobblestone'}, {'cobblestone'})   # the foot
        self.assertEqual({w.get(x, 2, z).name.split('_stone')[0] for x, z in yd.ring} - {'stone_bricks'},
                         {'cracked', 'mossy'})                                    # weathered with the house

    def test_a_3_wide_path_through_3_gates(self):
        w, yd = self.b.world, self.b.yard
        self.assertEqual(yd.gap, [(6, 0), (7, 0), (8, 0)])
        self.assertEqual({w.get(x, 0, z).name for x, z in yd.gap}, {'oak_fence_gate'})
        self.assertIsNone(w.get(7, 1, 0))                                         # open above the gate

    def test_a_wall_of_its_own_block(self):
        b = compile_text(BOX + 'door: front\nyard: walled with mossy cobblestone\n')
        self.assertEqual({b.world.get(x, y, z).name for x, z in b.yard.ring for y in (0, 1)}, {'mossy_cobblestone'})

    def test_a_yard_part_line_points_to_the_yard_line(self):
        for line in ('path: gravel', 'fence: oak', 'lane: 2 wide', 'lawn: grass', 'gate: spruce'):
            with self.subTest(line), self.assertRaises(MasonError) as cm:
                compile_text(BOX + line + '\n')
            self.assertIn('goes on the yard line', str(cm.exception))


class Step61SpireOnTheDeck(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step61_spire_on_the_deck.mason.yaml'))

    def test_a_hollow_drum_in_the_middle_of_the_deck(self):
        b, x, r = self.b, self.b.box, self.b.roof
        top = x.storey_box(1)
        self.assertEqual((r.ridge_y, r.drum, r.spire_block), (9, 4, 'deepslate_tile_stairs'))
        x0, x1 = top.x0 + 2, top.x1 - 2                                    # 7 x 7: the deck less a walk
        self.assertEqual(x1 - x0 + 1, 7)
        for y in range(9, 14):
            self.assertEqual(b.world.get(x0, y, top.z0 + 2).name, 'stone_bricks')
        self.assertIsNone(b.world.get(x0 + 1, 11, top.z0 + 3))             # hollow
        self.assertEqual(b.world.get(top.x0 + 1, 9, top.z0 + 1).name, 'oak_slab')   # the walk round it

    def test_the_spire_from_its_eave_to_a_point(self):
        b, x, r = self.b, self.b.box, self.b.roof
        mid = x.x0 + x.width // 2
        self.assertTrue(b.world.get(mid - 4, 14, mid).name.startswith('deepslate_tile_stairs'))   # the eave, a block out
        self.assertEqual(r.spire_top, 22)
        self.assertEqual(b.world.get(mid, 22, mid).name, 'deepslate_tile_wall')
        self.assertIsNone(b.world.get(mid, 23, mid))

    def test_a_spire_on_an_even_deck_ends_in_2_by_2(self):
        b = compile_text('box: 12 wide, 12 deep, 4 tall\nroof: flat, stone bricks, parapet, spire\n')
        r = b.roof
        tips = sorted((x, z) for (x, y, z), k in b.world.items() if y == r.spire_top)
        self.assertEqual(len(tips), 4)
        self.assertEqual(r.spire_block, 'oak_stairs')                      # the theme's roof block: plain's oak

    def test_said_other_ways(self):
        for said in ('spire of deepslate tiles, drum 4 tall', 'deepslate tile spire on a drum 4 tall',
                     'a 4-tall drum, spire of deepslate tile stairs'):
            b = compile_text(f'box: 15 wide, 15 deep, 4 tall\nroof: flat, oak, parapet, {said}\n')
            self.assertEqual((b.roof.spire, b.roof.drum, b.roof.spire_block), (True, 4, 'deepslate_tile_stairs'), said)

    def test_a_theme_gives_the_spire_its_roof_block(self):
        b = compile_text('theme: greymantle\nbox: 15 wide, 15 deep, 4 tall\nroof: flat, stone bricks, parapet, spire\n')
        self.assertEqual(b.roof.spire_block, 'deepslate_tile_stairs')

    def test_errors(self):
        for text, said in (('roof: flat, oak, drum 4 tall', 'the drum carries a spire'),
                           ('roof: flat, oak, spire, drum', 'how tall the drum is'),
                           ('roof: gable, spire of deepslate tiles', "stands on a flat roof's deck")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text + '\n')
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep61(unittest.TestCase):
    def test_an_8_wide_spire_on_the_deck_itself(self):
        b = compile_file(os.path.join(STEPS, 'step61b_even_spire.mason.yaml'))
        r, x = b.roof, b.box
        self.assertEqual((r.drum, r.spire_top), (0, 13))
        tips = sorted((p[0], p[2]) for p, k in b.world.items() if p[1] == r.spire_top)
        mid = x.x0 + x.width // 2
        self.assertEqual(tips, [(mid - 1, mid - 1 + x.z0 - x.x0), (mid - 1, mid + x.z0 - x.x0),
                                (mid, mid - 1 + x.z0 - x.x0), (mid, mid + x.z0 - x.x0)])

    def test_a_spire_too_wide_for_the_deck(self):
        for text, said in (('box: 7 wide, 5 deep, 4 tall\nroof: flat, oak, parapet, spire 9 wide', 'make it 2 to 3 wide'),
                           ('box: 3 wide, 3 deep, 4 tall\nroof: flat, oak, spire', 'too small for a spire'),
                           (BOX + 'drum: 4 tall', 'a spire goes on the roof line'),
                           (BOX + 'top: spire', 'a spire goes on the roof line')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text + '\n')
            self.assertIn(said, str(cm.exception))


class Step62TwoBuildings(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step62_two_buildings.mason.yaml'))

    def test_a_shed_of_its_own_beside_the_house(self):
        o = self.b.others['shed']
        x, w = o.box, self.b.world
        self.assertEqual((x.x0, x.x1, x.z0, x.z1, x.height), (3, 5, 3, 4, 3))
        self.assertEqual(w.get(3, 1, 3).name, 'spruce_planks')                 # its own walls
        self.assertEqual(w.get(4, 0, 3).name, 'spruce_door')                   # its own door
        self.assertEqual(w.get(4, -1, 4).name, 'spruce_planks')                # its floor, over the grass
        self.assertEqual((o.roof.style, o.roof.ridge_y), ('shed', 4))
        self.assertEqual(o.said['box'], '3 wide, 2 deep, 3 tall')
        self.assertEqual(o.words['roof'], 'shed roof')

    def test_the_house_is_the_step_60_house_moved(self):
        a = compile_file(os.path.join(STEPS, 'step60_yard.mason.yaml'))
        dx, dz = self.b.box.x0 - a.box.x0, self.b.box.z0 - a.box.z0
        x = a.box
        for (px, py, pz), k in a.world.items():
            if py >= 0 and x.x0 - 1 <= px <= x.x1 + 1 and x.z0 - 2 <= pz <= x.z1 + 1:
                self.assertEqual(self.b.world.get(px + dx, py, pz + dz).name, k.name, (px, py, pz))

    def test_one_site_and_one_yard_for_both(self):
        self.assertEqual(self.b.others['shed'].yard, None)
        self.assertEqual(self.b.world.get(2, 0, 3).name, 'oak_fence')          # the fence round both
        self.assertNotIn('site', self.b.others['shed'].said)

    def test_said_other_ways(self):
        for line in ('the shed box: 3 wide, 2 deep, 3 tall', 'shed box: 3 deep, 3 wide, 3 tall'):
            b = compile_text(BOX + line + '\nshed at: 1 from left, 1 from front\n')
            self.assertEqual(b.others['shed'].box.width, 3, line)
        b = compile_text(BOX + 'shed box: 3 wide, 3 deep, 3 tall\nshed at: 1 from left, 1 from front\n'
                         'shed window: 1 per wall\n')
        self.assertEqual(b.others['shed'].windows.of(0, 'per_wall'), 1)     # 'window' is 'windows' here too

    def test_errors(self):
        for text, said in (('shed roof: gable', "there is no 'shed box:' line"),
                           ('shed box: 3 wide, 3 deep, 3 tall', 'say where the shed stands'),
                           ('shed box: 3 wide, 3 deep, 3 tall\nshed at: 1 from left, 1 from front\nshd roof: gable',
                            "Did you mean 'shed'?"),
                           ('shed site: 2x1 chunks', 'the site is shared'),
                           ('shed yard: grass', 'the yard is the ground round every building'),
                           ('shed theme: greymantle', "the whole file's look"),
                           ('shed box: 3 wide, 3 deep, 3 tall\nshed at: 6 from left, 6 from front',
                            'the shed runs into the house'),
                           ('shed box: 3 wide, 3 deep, 3 tall\nshed at: 1 from left, 1 from front\nshed cellar: 3 tall',
                            "can't have a cellar so far"),
                           ('shed box: 3 wide, 3 deep, 3 tall\nshed at: 1 from left, 1 from front\n'
                            'shed box: 4 wide, 3 deep, 3 tall', "'shed box' is already set on line 4")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text + '\n')
            self.assertIn(said, str(cm.exception))

    def test_a_theme_line_is_for_every_building(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, 'mine.theme'), 'w') as f:
                f.write('shed roof: oak\n')
            with open(os.path.join(d, 'h.mason'), 'w') as f:
                f.write('theme: mine\n' + BOX)
            with self.assertRaises(MasonError) as cm:
                compile_file(os.path.join(d, 'h.mason'))
        self.assertIn('for every building', str(cm.exception))


class RefinementAfterStep62(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step62b_shared_wall.mason.yaml'))

    def test_right_of_the_house_shares_its_wall(self):
        h, o = self.b.box, self.b.others['smokehouse'].box
        self.assertEqual((o.x0, o.z0, o.x1), (h.x1, h.z0, 12))

    def test_the_shared_wall_is_the_houses_with_the_door_through_it(self):
        w, x = self.b.world, self.b.box.x1
        self.assertEqual(w.get(x, 1, 8).name, 'spruce_door')
        self.assertEqual(w.get(x, 1, 7).name, 'stone_bricks')
        self.assertEqual({w.get(x, 2, z).name for z in (7, 9)}, {'stone_bricks'})   # its windows closed
        self.assertEqual(w.get(11, 1, 6).name, 'cobblestone')                     # the smokehouse's own wall

    def test_the_house_eaves_stop_at_the_smokehouse_walls(self):
        w = self.b.world
        self.assertEqual(w.get(10, 5, 6).name, 'cobblestone')
        self.assertIsNone(w.get(10, 5, 8))                                        # inside it, open

    def test_said_other_ways(self):
        for said, x0 in (('left of the house', -1), ('against the house\'s right wall', 9),
                         ('behind the house', 3)):
            b = compile_text('box: 7 wide, 5 deep, 4 tall\nat: 5 from left, 3 from front\n'
                             f'shed box: 3 wide, 3 deep, 3 tall\nshed at: {said}\n')
            o = b.others['shed'].box
            self.assertEqual(o.x0, {-1: 3, 9: 11, 3: 5}[x0], said)

    def test_errors(self):
        for text, said in (('box: 7 wide, 5 deep, 4 tall\nat: right of the house', 'the house stands on its own'),
                           ('box: 7 wide, 5 deep, 4 tall\nshed: 3 wide', "a shed of its own is a second building")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text + '\n')
            self.assertIn(said, str(cm.exception))


class Step63OpenOnPosts(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step63_open_on_posts.mason.yaml'))

    def test_posts_at_the_corners_and_a_beam_on_top(self):
        w, x = self.b.world, self.b.others['shed'].box
        self.assertEqual(x.open, ('front', 'back', 'left', 'right'))
        for px in (x.x0, x.x1):
            for pz in (x.z0, x.z1):
                self.assertEqual({w.get(px, y, pz).name for y in range(0, 3)}, {'oak_log'})
        self.assertEqual(w.get(x.x0 + 1, 2, x.z0).name, 'oak_log')               # the beam
        self.assertEqual(w.get(x.x0 + 1, 2, x.z0).props.get('axis'), 'x')
        self.assertIsNone(w.get(x.x0 + 1, 1, x.z0))                              # open under it

    def test_on_the_ground_with_no_floor_or_foot(self):
        w, x = self.b.world, self.b.others['shed'].box
        self.assertEqual(w.get(x.x0 + 1, -1, x.z0).name, 'grass_block')
        self.assertEqual((x.floor, x.foot), ('', ''))

    def test_its_roof_on_the_beams_the_high_side_open(self):
        o = self.b.others['shed']
        self.assertEqual(o.roof.ridge_y, 4)
        b = compile_text('box: 5 wide, 4 deep, 3 tall\nwalls: open\ncorners: oak logs\nroof: shed, oak, pitch steep\n')
        x, w = b.box, b.world
        self.assertEqual([w.get(x.x0, y, x.z1).name for y in (3, 4, 5)], ['oak_log', 'oak_log', 'oak_log'])   # carried up
        self.assertIsNone(w.get(x.x0, 4, x.z1 - 1))                              # no wall under the slope

    def test_said_other_ways(self):
        for said, sides in (('open', 4), ('none', 4), ('no walls', 4), ('open, on posts', 4),
                            ('stone bricks, open at the front', 1), ('open at the front and back', 2),
                            ('open on the sides', 2), ('open at the front and the left', 2)):
            b = compile_text(f'box: 5 wide, 4 deep, 3 tall\nwalls: {said}\nroof: gable\n')
            self.assertEqual(len(b.box.open), sides, said)

    def test_one_open_wall_keeps_the_floor_and_the_rest(self):
        b = compile_text('theme: greymantle\nbox: 5 wide, 4 deep, 3 tall\nwalls: open at the front\nroof: shed\n')
        x, w = b.box, b.world
        self.assertEqual((x.floor, x.foot), ('smooth_stone', 'cobblestone'))
        self.assertIsNone(w.get(x.x0 + 2, 0, x.z0))                              # the front, open
        self.assertIsNotNone(w.get(x.x0 + 2, 0, x.z1))                           # the back, a wall

    def test_errors(self):
        for text, said in (('walls: open\ndoor: front', 'the front wall is open: it needs no door'),
                           ('walls: open at the top', 'say which walls are open'),
                           ('walls: open\nchimney: left', "an open building can't have a chimney"),
                           ('walls: open, cobblestone at the foot', 'no walls to stand a foot under')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text('box: 5 wide, 4 deep, 3 tall\n' + text + '\n')
            self.assertIn(said, str(cm.exception))

    def test_a_theme_gives_no_open_walls(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, 'mine.theme'), 'w') as f:
                f.write('walls: open\n')
            with open(os.path.join(d, 'h.mason'), 'w') as f:
                f.write('theme: mine\n' + BOX)
            with self.assertRaises(MasonError) as cm:
                compile_file(os.path.join(d, 'h.mason'))
        self.assertIn("'open' goes in the house's own", str(cm.exception))


class RefinementAfterStep63(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step63b_open_front.mason.yaml'))

    def test_open_at_the_front_on_posts_every_2(self):
        w, x = self.b.world, self.b.others['shed'].box
        self.assertEqual(x.open, ('front',))
        self.assertEqual([w.get(px, 0, x.z0).name if w.get(px, 0, x.z0) else None for px in range(x.x0, x.x1 + 1)],
                         ['oak_log', None, 'oak_log', None, 'oak_log'])
        self.assertEqual({w.get(px, 2, x.z0).name for px in range(x.x0, x.x1 + 1)}, {'oak_log'})   # the beam
        self.assertEqual(w.get(x.x0 + 1, 1, x.z1).name, 'spruce_planks')         # the back, a wall
        self.assertEqual(w.get(x.x0 + 1, -1, x.z0).name, 'spruce_planks')        # its floor

    def test_a_box_2_deep_keeps_its_walls(self):
        b = compile_text('box: 5 wide, 2 deep, 3 tall\n')
        self.assertEqual(b.world.get(b.box.x0 + 2, 1, b.box.z1).name, 'stone_bricks')

    def test_an_open_line_points_to_the_walls_line(self):
        for line in ('open: front', 'open sides: all'):
            with self.subTest(line), self.assertRaises(MasonError) as cm:
                compile_text(BOX + line + '\n')
            self.assertIn('open walls go on the walls line', str(cm.exception))


class Step64PostsInTheOpenFront(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step64_posts_in_the_open_front.mason.yaml'))

    def test_posts_in_the_open_front_only(self):
        w, x = self.b.world, self.b.others['shed'].box
        self.assertEqual(x.posts_at, ('front',))
        self.assertEqual(w.get(x.x0 + 2, 0, x.z0).name, 'oak_log')                # a post in the open front
        self.assertEqual({w.get(px, 1, x.z1).name for px in range(x.x0, x.x1 + 1)}, {'stone_bricks'})   # none at the back

    def test_the_beam_is_the_posts_timber(self):
        w, x = self.b.world, self.b.others['shed'].box
        self.assertEqual(x.corners, 'stone_bricks')
        self.assertEqual({w.get(px, 2, x.z0).name for px in range(x.x0 + 1, x.x1)}, {'oak_log'})

    def test_said_other_ways(self):
        for said, at in (('in the open front', ('front',)), ('at the front', ('front',)),
                         ('along the front wall', ('front',)), ('at the front and back', ('front', 'back')),
                         ('on the sides', ('left', 'right')), ('', ())):
            b = compile_text(f'box: 7 wide, 5 deep, 3 tall\nwalls: stone bricks, oak log posts every 2 {said}\n')
            self.assertEqual(b.box.posts_at, at, said)

    def test_an_open_storey_upstairs_keeps_the_one_below(self):
        b = compile_text('box: 7 wide, 5 deep, 3 tall, 1 tall upstairs\nstoreys: 2\n'
                         'walls: open at the front, oak log posts every 3 at the front\nroof: gable\n')
        x, w = b.box, b.world
        self.assertEqual(w.get(x.x0 + 1, 2, x.z0).name, 'oak_log')                # the ground storey's beam stays
        self.assertIsNone(w.get(x.x0 + 1, 1, x.z0))

    def test_a_post_in_an_open_wall_stands_from_the_floor(self):
        b = compile_text('theme: greymantle\nbox: 7 wide, 5 deep, 3 tall, 1 tall upstairs\nstoreys: 2\n'
                         'walls: open at the front, oak log posts every 3 at the front\nroof: gable\n')
        x, w = b.box, b.world
        self.assertEqual([w.get(x.x0 + 3, y, x.z0).name for y in range(0, 4)], ['oak_log'] * 4)   # foot row, floor edge
        self.assertEqual(w.get(x.x0 + 3, 2, x.z0).props.get('axis'), 'x')        # under the beam

    def test_errors(self):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 3 tall\nwalls: stone bricks, oak log posts every 2 in the roof\n')
        self.assertIn('say which walls the posts stand in', str(cm.exception))


class RefinementAfterStep64(unittest.TestCase):
    def test_posts_counted_from_the_right(self):
        b = compile_file(os.path.join(STEPS, 'step64b_posts_from_the_right.mason.yaml'))
        w, x = b.world, b.others['shed'].box
        self.assertEqual(x.posts_from, 'right')
        self.assertEqual([px for px in range(x.x0 + 1, x.x1) if w.get(px, 0, x.z0)], [x.x1 - 3])

    def test_from_the_back_along_the_sides(self):
        b = compile_text('box: 7 wide, 7 deep, 3 tall\nwalls: stone bricks, oak log posts every 4 from the back '
                         'on the sides\n')
        x, w = b.box, b.world
        self.assertEqual([z for z in range(x.z0 + 1, x.z1) if w.get(x.x0, 1, z).name == 'oak_log'], [x.z1 - 4])

    def test_errors(self):
        for said in ('stone bricks from the right', 'stone bricks, oak log posts every 3 from the left'):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(f'box: 7 wide, 5 deep, 3 tall\nwalls: {said}\n')
            self.assertIn("'from the right'", str(cm.exception))


class Step65FenceIntoTheHouse(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step65_fence_into_the_house.mason.yaml'))

    def test_on_the_front_and_left_only(self):
        y = self.b.yard
        self.assertEqual(y.sides, ('front', 'left'))
        self.assertEqual({z for x, z in y.ring if x != 2}, {2})                   # the front, x 3..13
        self.assertNotIn((13, 3), y.ring)                                        # no right side

    def test_it_ends_where_it_meets_the_house(self):
        y, x = self.b.yard, self.b.box
        self.assertEqual(max(z for px, z in y.ring if px == 2), x.z0 - 1)        # up to the house's front
        self.assertFalse([c for c in y.ring if c[1] > x.z1])                     # nothing behind it

    def test_a_ring_round_the_yard_runs_into_a_house_and_stops(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nat: 2 from left, 9 from front\ndoor: front\n'
                         'yard: grass, gravel lane 2 wide, oak fence, gate\n')
        ring = set(b.yard.ring)
        self.assertIn((13, 13), ring)                                            # round the right and back
        self.assertNotIn((2, 13), ring)                                          # behind the house, past it
        self.assertIn((9, 13), ring)

    def test_said_other_ways(self):
        for said, sides in (('along the front and left', ('front', 'left')),
                            ('at the front and the left side', ('front', 'left')),
                            ('along the sides', ('left', 'right')), ('across the front', ('front',)),
                            ('round the yard', ())):
            b = compile_text(BOX + f'yard: oak fence {said}\n')
            self.assertEqual(b.yard.sides, sides, said)

    def test_a_gate_needs_the_front(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'yard: oak fence along the left, gate\n')
        self.assertIn("'along the front' too", str(cm.exception))


class RefinementAfterStep65(unittest.TestCase):
    def test_walled_along_the_front_and_left(self):
        b = compile_file(os.path.join(STEPS, 'step65b_walled_along_the_sides.mason.yaml'))
        y = b.yard
        self.assertEqual((y.fence, y.tall, y.sides), ('wall', 2, ('front', 'left')))
        self.assertEqual(max(z for x, z in y.ring if x == 2), b.box.z0 - 1)
        self.assertEqual(b.world.get(2, 1, 5).name, 'stone_bricks')

    def test_fenced_along_a_side(self):
        b = compile_text(BOX + 'yard: fenced with oak along the front\n')
        self.assertEqual((b.yard.fence_block, b.yard.sides), ('oak_fence', ('front',)))

    def test_a_paddock_line_points_to_the_yard_line(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'paddock: oak fence\n')
        self.assertIn('a paddock is the yard', str(cm.exception))


class Step66FenceToTheShed(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step66_fence_to_the_shed.mason.yaml'))

    def test_its_back_edge_along_the_sheds_front(self):
        y, o = self.b.yard, self.b.others['shed'].box
        self.assertEqual(y.to, 'shed')
        self.assertEqual(max(z for _, z in y.ring), o.z0)                         # no fence behind z 11
        self.assertEqual(sorted(x for x, z in y.ring if z == o.z0), list(range(o.x1 + 1, 14)))   # from the shed's corner
        self.assertEqual(max(z for x, z in y.ring if x == y.lane), o.z0 - 1)      # the left side, into its corner

    def test_said_other_ways(self):
        for said in ('oak fence to the shed', 'oak fence up to the shed', 'oak fence running to the shed',
                     'oak fence, to the shed', 'fenced with oak as far as the shed'):
            b = compile_text(BOX + 'at: 4 from left, 4 from front\n'
                             f'yard: gravel lane 2 wide, {said}\nshed box: 4 wide, 3 deep, 3 tall\n'
                             'shed at: 2 from left, 11 from front\n')
            self.assertEqual((b.yard.to, max(z for _, z in b.yard.ring)), ('shed', 11), said)

    def test_the_path_still_goes_to_the_door(self):
        b = compile_text(BOX + 'door: front\nyard: dirt path to the door, oak fence\n')
        self.assertEqual(b.yard.to, '')

    def test_errors(self):
        for text, said in (('yard: oak fence to the barn\n', 'no building called barn'),
                           ('yard: grass, to the house\n', 'say what runs to the house')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep66(unittest.TestCase):
    def test_a_lean_to_high_at_the_front(self):
        b = compile_file(os.path.join(STEPS, 'step66b_high_at_the_front.mason.yaml'))
        o, w = b.others['shed'], b.world
        x = o.box
        self.assertEqual(o.roof.high, 'front')
        self.assertEqual(w.get(x.x0 + 1, 3, x.z1).name, 'spruce_slab')            # low over the back wall
        self.assertEqual(w.get(x.x0 + 1, 3, x.z0 + 1).props.get('facing'), '-z')  # climbing to the front
        self.assertEqual(w.get(x.x0 + 1, 4, x.z0).name, 'spruce_slab')            # high over the open front
        self.assertEqual([w.get(x.x0, y, x.z0).name for y in range(4)], ['stone_bricks'] * 4)   # the side wall up to it

    def test_still_not_on_the_sides(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'roof: shed, oak, high at the left\n')
        self.assertIn("'high at the front'", str(cm.exception))


class Step67LookoutOnTheRoof(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step67_lookout_on_the_roof.mason.yaml'))

    def test_it_stands_on_the_deck(self):
        o, x = self.b.others['lookout'], self.b.box
        self.assertTrue(o.on_roof)
        self.assertEqual((o.box.x0, o.box.z0, o.box.base), (x.x0, x.z0, self.b.roof.ridge_y + 1))

    def test_its_posts_take_the_corner_merlons(self):
        w, o = self.b.world, self.b.others['lookout'].box
        self.assertEqual({w.get(o.x0, y, o.z0).name for y in range(o.base, o.top)}, {'oak_log'})
        self.assertEqual(w.get(o.x0 + 2, o.base, o.z0).name, 'stone_bricks')     # a merlon between
        self.assertIsNone(w.get(o.x0 + 3, o.base + 1, o.z0))                     # open over the parapet

    def test_its_roof(self):
        o = self.b.others['lookout']
        self.assertEqual((o.roof.style, o.roof.ridge_y), ('hip', o.box.top + 4))

    def test_said_other_ways(self):
        for said in ('on the roof', "on the house's roof", 'on the deck', 'on top of the house', 'on the roof deck'):
            b = compile_text('box: 7 wide, 7 deep, 4 tall\nroof: flat, parapet\n'
                             f'lookout box: 5 wide, 5 deep, 3 tall\nlookout at: {said}\nlookout walls: open\n')
            self.assertEqual((b.others['lookout'].box.x0, b.others['lookout'].box.base), (5, 5), said)

    def test_errors(self):
        for text, said in (('roof: gable\n', "give the house 'roof: flat', not gable"),
                           ('roof: flat, parapet, spire\n', 'a spire on it already'),
                           ('roof: flat\nlookout box: 9 wide, 3 deep, 3 tall\n', 'make it no bigger')):
            box = '' if 'lookout box' in text else 'lookout box: 3 wide, 3 deep, 3 tall\n'
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text('box: 7 wide, 7 deep, 4 tall\n' + text + box + 'lookout at: on the roof\n')
            self.assertIn(said, str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 7 deep, 4 tall\nroof: flat\nat: on the roof\n')
        self.assertIn("'on the roof' are for a second building", str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 7 deep, 4 tall\nlookout: yes\n')
        self.assertIn("a building of its own on the roof", str(cm.exception))


class RefinementAfterStep67(unittest.TestCase):
    def test_the_roof_on_its_posts_alone(self):
        b = compile_file(os.path.join(STEPS, 'step67b_no_beam.mason.yaml'))
        o, w = b.others['lookout'].box, b.world
        self.assertFalse(o.beam)
        self.assertIsNone(w.get(o.x0 + 3, o.top, o.z0))                          # no beam: open to the roof
        self.assertEqual(w.get(o.x0, o.top, o.z0).name, 'oak_log')               # the posts to the top
        self.assertEqual(w.get(o.x0 + 3, o.top + 1, o.z0).name, 'spruce_stairs') # the eaves on nothing between

    def test_no_beam_needs_an_open_wall(self):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nwalls: stone bricks, no beam\n')
        self.assertIn("'walls: open, no beam'", str(cm.exception))


class Step68InFromTheEdge(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step68_in_from_the_edge.mason.yaml'))

    def test_grass_to_the_edge_and_the_fence_where_it_was(self):
        b, y = self.b, self.b.yard
        a = compile_file(os.path.join(STEPS, 'step65_fence_into_the_house.mason.yaml'))
        self.assertEqual(sorted(y.ring), sorted(a.yard.ring))                    # the fence 2 in, as inside the lane
        self.assertEqual({b.world.get(x, -1, z).name for x in (0, 1, 14, 15) for z in range(16)}, {'grass_block'})
        self.assertEqual((y.lane, y.lane_block), (2, ''))

    def test_said_other_ways(self):
        for said in ('2 in from the edge', "2 blocks in from the site's edge", 'set 2 in from the edges'):
            b = compile_text(BOX + f'yard: grass, {said}, oak fence\n')
            self.assertEqual((b.yard.lane, min(z for _, z in b.yard.ring)), (2, 2), said)

    def test_errors(self):
        for text, said in (('yard: gravel lane 2 wide, 2 in from the edge, oak fence\n', 'not both'),
                           ('at: 1 from left, 5 from front\nyard: 2 in from the edge\n', 'stands outside the yard')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep68(unittest.TestCase):
    def test_walled_in_from_the_edge(self):
        b = compile_file(os.path.join(STEPS, 'step68b_walled_in_from_the_edge.mason.yaml'))
        y = b.yard
        self.assertEqual((y.fence, y.lane, y.lane_block), ('wall', 2, ''))
        self.assertEqual(b.world.get(2, 1, 5).name, 'stone_bricks')
        self.assertEqual(b.world.get(0, -1, 0).name, 'grass_block')

    def test_misplaced_edge_points_to_its_part(self):
        for text, said in (('yard: oak fence 2 in from the edge\n', "'oak fence, 2 in from the edge'"),
                           ('site: 1x1 chunks, 2 in from the edge\n', 'goes on the yard line')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text + 'box: 7 wide, 5 deep, 4 tall\n')
            self.assertIn(said, str(cm.exception))


class Step69GatePlaced(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step69_gate_placed.mason.yaml'))

    def test_two_gates_9_from_left(self):
        y, w = self.b.yard, self.b.world
        self.assertEqual(y.gap, [(9, 2), (10, 2)])
        self.assertEqual([w.get(x, 0, 2).name for x in (8, 9, 10, 11)],
                         ['oak_fence', 'oak_fence_gate', 'oak_fence_gate', 'oak_fence'])

    def test_said_other_ways(self):
        for said, gap in (('gate 2 wide, 9 from left', [9, 10]), ('2 wide gate 9 from the left', [9, 10]),
                          ('gate, 2 wide, 9 from left', [9, 10]), ('gate 3 from right', [12]),
                          ('gate, 3 blocks from the right edge', [12])):
            b = compile_text(BOX + f'yard: oak fence, {said}\n')
            self.assertEqual([x for x, _ in b.yard.gap], gap, said)

    def test_the_path_comes_in_through_the_gate(self):
        b = compile_text(BOX + 'door: front\nyard: dirt path to the door, oak fence, gate 4 from left\n')
        self.assertEqual({x for x, _ in b.yard.paths}, {4})
        b = compile_text(BOX + 'door: front\nyard: dirt path to the door, oak fence, gate 3 wide\n')
        self.assertEqual(([x for x, _ in b.yard.gap], {x for x, _ in b.yard.paths}), ([6, 7, 8], {7}))

    def test_errors(self):
        for text, said in (('oak fence, 9 from left', "like 'gate, 9 from left'"),
                           ('oak fence, gate 0 from left', 'between its corners'),
                           ('3 wide path, oak fence, gate 2 wide', 'make the gate 3 wide'),
                           ('oak fence, gate 2 tall', 'a path, lane or gate is so many wide')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'door: front\nyard: {text}\n')
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep69(unittest.TestCase):
    def test_a_wide_gate_round_the_path(self):
        b = compile_file(os.path.join(STEPS, 'step69b_wide_gate_round_the_path.mason.yaml'))
        y = b.yard
        self.assertEqual([x for x, _ in y.gap], [4, 5, 6])
        self.assertEqual({x for x, _ in y.paths}, {5})                            # through its middle
        self.assertEqual({b.world.get(x, 0, 2).name for x in (4, 5, 6)}, {'oak_fence_gate'})
        self.assertEqual(b.world.get(3, 1, 2).name, 'stone_bricks')

    def test_counted_from_the_front_points_to_left_or_right(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'yard: oak fence, gate 3 from front\n')
        self.assertIn('from the left or right edge', str(cm.exception))


class Step70FlushAtTheSides(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step70_flush_at_the_sides.mason.yaml'))

    def test_only_the_front_overhangs(self):
        b, x = self.b, self.b.box
        roof = [(px, pz) for (px, y, pz) in b.world.blocks if y >= x.top]
        self.assertEqual(min(pz for _, pz in roof), x.z0 - 1)                    # the front eave
        self.assertEqual(max(pz for _, pz in roof), x.z1)                        # the back flush
        self.assertEqual((min(px for px, _ in roof), max(px for px, _ in roof)), (x.x0, x.x1))   # the gable ends
        self.assertEqual(b.roof.ridge_y, compile_file(os.path.join(STEPS, 'step02_gable.mason.yaml')).roof.ridge_y)

    def test_said_other_ways(self):
        for said, sides in (('flush at the back and sides', ('back', 'left', 'right')),
                            ('overhang at the front', ('back', 'left', 'right')),
                            ('overhang only at the front', ('back', 'left', 'right')),
                            ('flush at the sides', ('left', 'right')),
                            ('flush on the left side and the back', ('back', 'left')),
                            ('overhanging at the front and back', ('left', 'right')),
                            ('flush', ('front', 'back', 'left', 'right'))):
            self.assertEqual(compile_text(BOX + f'roof: gable, oak, {said}\n').roof.flush, sides, said)

    def test_a_flush_box_is_the_same_as_before(self):
        a = compile_text(BOX + 'roof: hip, oak, flush\n')
        b = compile_text(BOX + 'roof: hip, oak, flush at the front and back and sides\n')
        self.assertEqual(a.world.blocks.keys(), b.world.blocks.keys())

    def test_errors(self):
        for said, msg in (('flush, flush at the sides', "'flush' is every side"),
                          ('overhang at the front and back and sides', 'overhangs every side already'),
                          ('flat, parapet, flush at the sides', 'no overhang already')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'roof: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep70(unittest.TestCase):
    def test_the_sides_are_the_boxs_whichever_way_the_ridge_runs(self):
        b = compile_file(os.path.join(STEPS, 'step70b_turned_flush_at_the_sides.mason.yaml'))
        x = b.box
        roof = [(px, pz) for (px, y, pz) in b.world.blocks if y >= x.top]
        self.assertEqual(b.roof.ridge_along, 'z')
        self.assertEqual((min(px for px, _ in roof), max(px for px, _ in roof)), (x.x0, x.x1))   # the eaves flush
        self.assertEqual((min(pz for _, pz in roof), max(pz for _, pz in roof)), (x.z0 - 1, x.z1 + 1))   # the verges out

    def test_an_eave_word_points_to_the_sides(self):
        for text in ('roof: gable, oak, overhang of 2\n', 'eaves: flush\n'):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(BOX + text)
            self.assertIn("flush at the sides'", str(cm.exception))


class Step71PostsOnPiers(unittest.TestCase):
    def test_spruce_posts_on_stone_piers(self):
        b = compile_file(os.path.join(STEPS, 'step71_posts_on_piers.mason.yaml'))
        x, w = b.others['shed'].box, b.world
        for px in (x.x0, x.x1):
            for pz in (x.z0, x.z1):
                self.assertEqual(w.get(px, 0, pz).name, 'stone_bricks')
                self.assertEqual(w.get(px, 1, pz).name, 'spruce_log')
        self.assertEqual(w.get(x.x0 + 1, x.top, x.z0).name, 'spruce_log')       # the beam, the posts' block

    def test_said_other_ways(self):
        for said in ('spruce logs on stone bricks', 'spruce logs on stone brick piers',
                     'spruce logs on piers of stone bricks', 'spruce logs on a stone brick pier'):
            b = compile_text(BOX.replace('stone bricks', 'open') + f'corners: {said}\n')
            self.assertEqual((b.box.corners, b.box.pier), ('spruce_log', 'stone_bricks'), said)

    def test_errors(self):
        for said, msg in (('stone bricks on cobblestone, standing out', 'leave out the pier'),
                          ('oak logs on the upper storey', "marked 'upstairs'")):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'corners: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep71(unittest.TestCase):
    def test_a_beam_of_another_wood(self):
        b = compile_file(os.path.join(STEPS, 'step71b_beam_of_another_wood.mason.yaml'))
        x, w = b.others['shed'].box, b.world
        self.assertEqual(x.beam_block, 'dark_oak_log')
        self.assertEqual(w.get(x.x0 + 1, x.top, x.z0).name, 'dark_oak_log')
        self.assertEqual(w.get(x.x0, 1, x.z0).name, 'spruce_log')                # the posts stay spruce

    def test_said_other_ways(self):
        for said in ('open, dark oak log beam', 'open, beam of dark oak logs', 'open, a dark oak log plate'):
            b = compile_text(BOX.replace('walls: stone bricks\n', '') + f'walls: {said}\n')
            self.assertEqual(b.box.beam_block, 'dark_oak_log', said)

    def test_errors(self):
        for said, msg in (('stone bricks, oak beam', "'walls: open, dark oak log beam'"),
                          ('open, no beam, oak beam', "'no beam' too")):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX.replace('walls: stone bricks\n', '') + f'walls: {said}\n')
            self.assertIn(msg, str(cm.exception))


class Step72CorbelledDeck(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step72_corbelled_deck.mason.yaml'))

    def test_the_deck_a_block_out_on_corbels(self):
        b, x, w = self.b, self.b.box, self.b.world
        self.assertEqual(b.roof.corbel, 1)
        self.assertEqual(w.get(x.x0 - 1, x.top, x.z0 + 2).name, 'stone_bricks')            # the deck's edge
        corbel = w.get(x.x0 - 1, x.top - 1, x.z0 + 2)
        self.assertEqual((corbel.name, corbel.props), ('stone_brick_stairs', {'facing': '+x', 'half': 'top'}))
        self.assertEqual(w.get(x.x1 + 1, x.top + 1, x.z1 + 1).name, 'stone_bricks')         # the parapet on the ring
        self.assertEqual(w.get(x.x0 - 1, x.top + 2, x.z0 - 1).name, 'stone_bricks')         # a corner merlon
        self.assertEqual(w.get(x.x0, x.top + 1, x.z0).name, 'oak_slab')                     # the deck over the walls
        self.assertIsNone(w.get(x.x0 - 1, x.top - 2, x.z0 + 2))

    def test_said_other_ways(self):
        for said, block in (('corbelled 1 out', ''), ('corbelled out 1', ''), ('corbelled', ''),
                            ('corbelled out 1 on deepslate bricks', 'deepslate_bricks'),
                            ('corbelled 1 out, on deepslate brick corbels', 'deepslate_bricks')):
            r = compile_text(BOX + f'roof: flat, parapet, {said}\n').roof
            self.assertEqual((r.corbel, r.corbel_block), (1, block), said)

    def test_errors(self):
        for said, msg in (('flat, corbelled 1 out', 'carry the deck'), ('flat, parapet, corbelled 2 out', 'one block'),
                          ('flat, parapet, on deepslate brick corbels', 'how far'),
                          ('flat, parapet, corbelled 1 out\nwing: right, 3 wide, 3 deep', 'round the box alone')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'roof: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep72(unittest.TestCase):
    def test_the_lookouts_posts_clear_of_the_merlons(self):
        b = compile_file(os.path.join(STEPS, 'step72b_lookout_on_a_corbelled_deck.mason.yaml'))
        o, x, w = b.others['lookout'].box, b.box, b.world
        self.assertEqual((o.x0, o.z0), (x.x0, x.z0))                               # on the walls' corners
        self.assertEqual(w.get(o.x0, o.base, o.z0).name, 'oak_log')
        self.assertEqual(w.get(x.x0 - 1, o.base, x.z0 - 1).name, 'stone_bricks')    # the merlon outside it
        self.assertEqual(w.get(x.x0 - 1, x.top, x.z0 + 2).name, 'deepslate_bricks')
        self.assertEqual(w.get(x.x0 - 1, x.top - 1, x.z0 + 2).name, 'deepslate_brick_stairs')

    def test_a_corbels_line_points_to_the_roof(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'corbels: deepslate bricks\n')
        self.assertIn("'roof: flat, stone bricks, parapet, corbelled 1 out'", str(cm.exception))


class Step73CellarUnderTheSite(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step73_cellar_under_the_site.mason.yaml'))

    def test_dug_under_the_whole_site(self):
        b, x, w = self.b, self.b.box, self.b.world
        self.assertEqual((x.cellar, x.cellar_whole, x.cellar_floor), (3, True, -5))
        for y in (-4, -3, -2):
            self.assertEqual(w.get(0, y, 7).name, 'stone_bricks')         # its walls on the site's edge
            self.assertEqual(w.get(15, y, 15).name, 'stone_bricks')
            self.assertIsNone(w.get(1, y, 1))                             # clear under the yard
            self.assertIsNone(w.get(x.x0, y, x.z0))                       # and under the house's walls
        self.assertEqual(w.get(1, -5, 1).name, 'stone_bricks')            # its floor
        self.assertEqual(w.get(1, -1, 1).name, 'gravel')                  # the lane over it, its ceiling
        self.assertEqual(w.get(x.x0 - 2, -1, 7).name, 'grass_block')
        self.assertEqual(b.cellar_ladder, [(x.x1 - 1, y, x.z1 - 1) for y in range(-4, 0)])
        self.assertFalse([p for p, blk in w.items() if blk.name == 'dirt'])

    def test_said_other_ways(self):
        for said in ('3 tall, under the whole site', '3, under the whole plot', 'under the site, 3 tall',
                     '3 tall and under the plot'):
            self.assertTrue(compile_text(BOX + f'cellar: {said}\n').box.cellar_whole, said)
        self.assertFalse(compile_text(BOX + 'cellar: 3 tall\n').box.cellar_whole)

    def test_errors(self):
        for said, msg in (('3 tall, under the whole yard', "like 'cellar: 4 tall, under the whole site"), ('3 tall, 2 wide', "no block called '2 wide'"), ('under the whole site', 'how many blocks tall'),
                          ('3 tall, the whole plot below', 'under the whole site')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'cellar: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep73(unittest.TestCase):
    def test_a_cellar_of_its_own_block(self):
        b = compile_file(os.path.join(STEPS, 'step73b_cellar_of_its_own_block.mason.yaml'))
        w, x = b.world, b.box
        self.assertEqual(x.cellar_walls, 'deepslate_bricks')
        self.assertEqual(w.get(0, -3, 7).name, 'deepslate_bricks')
        self.assertEqual(w.get(1, x.cellar_floor, 1).name, 'deepslate_bricks')        # its floor too
        self.assertEqual(w.get(x.x0 + 1, x.base - 1, x.z0 + 1).name, 'stone_bricks')   # not the house's
        self.assertEqual(w.get(x.x0, 3, x.z0 + 1).name, 'stone_bricks')     # the house's walls stay
        under = compile_text(BOX + 'cellar: 3 tall, of deepslate bricks\n')
        self.assertEqual(under.world.get(under.box.x0, -2, under.box.z0 + 1).name, 'deepslate_bricks')
        self.assertEqual(compile_text(BOX + 'cellar: 3 tall\n').box.cellar_walls, 'stone_bricks')

    def test_undercroft_is_cellar(self):             # since Greymantle 96 `vault:` is the storage vault
        want = list(compile_text(BOX + 'cellar: 3 tall\n').world.items())
        for word in ('undercroft', 'basement'):
            self.assertEqual(list(compile_text(BOX + f'{word}: 3 tall\n').world.items()), want, word)


class Step74PatioAtASide(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step74_patio_at_a_side.mason.yaml'))

    def test_a_deck_along_the_left_wall_under_a_lean_to(self):
        b, x, w = self.b, self.b.box, self.b.world
        p = b.patio
        self.assertEqual((p.side, p.depth, p.roof_y), ('left', 3, (2, 3)))
        for z in (x.z0, x.z1):
            self.assertEqual(w.get(x.x0 - 3, -1, z).name, 'spruce_planks')        # the deck, 3 out, the wall's length
        self.assertEqual(w.get(x.x0 - 4, -1, x.z0).name, 'grass_block')
        self.assertEqual(w.get(x.x0 - 3, -1, x.z0 - 1).name, 'grass_block')
        low = w.get(x.x0 - 3, 2, x.z0 + 2)
        self.assertEqual((low.name, low.props.get('facing')), ('spruce_stairs', '+x'))   # climbing to the wall
        self.assertEqual(w.get(x.x0 - 2, 3, x.z0 + 2).name, 'spruce_slab')
        self.assertEqual(w.get(x.x0 - 1, 3, x.z0 + 2).name, 'spruce_stairs')
        self.assertEqual(p.posts, [(x.x0 - 3, x.z0), (x.x0 - 3, x.z1)])
        self.assertEqual(w.get(x.x0 - 3, 1, x.z1).name, 'spruce_fence')
        self.assertEqual(w.get(x.x0, 0, (x.z0 + x.z1) // 2).name, 'oak_door')    # a door onto it

    def test_on_the_right_and_railed(self):
        b = compile_text(BOX + 'patio: right, 2 deep, oak, railed\n')
        x, w = b.box, b.world
        self.assertEqual(w.get(x.x1 + 2, -1, x.z0).name, 'oak_planks')
        self.assertEqual(w.get(x.x1 + 2, 0, x.z0).name, 'oak_fence')              # round its outer edge
        self.assertIsNone(w.get(x.x1 + 2, 0, (x.z0 + x.z1) // 2))                   # open in the middle
        self.assertEqual(w.get(x.x1 + 1, 0, x.z1).name, 'oak_fence')               # and its ends to the wall
        self.assertIsNone(w.get(x.x1 + 1, 0, x.z0 + 1))

    def test_front_is_unchanged(self):
        self.assertEqual(list(compile_text(BOX + 'patio: 3 deep, oak\n').world.items()),
                         list(compile_text(BOX + 'patio: front, 3 deep, oak\n').world.items()))

    def test_errors(self):
        for said, msg in (('back', 'at the front or at one side'), ('left and right', 'at one side'),
                          ('left, 3 deep\nfoundation: raised, 1 high', 'a raised box'), ('left\nwing: left, 3 wide, 3 deep', 'the wing'),
                          ('right\nchimney: right', 'the chimney'), ('left, 9 deep', 'no room on the site')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'patio: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep74(unittest.TestCase):
    def test_a_patio_roof_at_the_normal_pitch(self):
        b = compile_file(os.path.join(STEPS, 'step74b_steep_patio_roof.mason.yaml'))
        x, w, p = b.box, b.world, b.patio
        self.assertEqual(p.pitch, 'normal')
        self.assertEqual(p.roof_y, (2, 4))
        for k, y in enumerate((2, 3, 4)):                                   # all stairs, a block up for each
            blk = w.get(x.x0 - 3 + k, y, x.z0 + 2)
            self.assertEqual((blk.name, blk.props.get('facing')), ('spruce_stairs', '+x'))
        self.assertEqual(w.get(x.x0 - 3, 1, x.z0).name, 'spruce_fence')     # posts 2 high
        front = compile_text(BOX.replace('4 tall', '5 tall') + 'patio: 3 deep, oak, roofed, pitch normal\n')
        self.assertEqual(front.patio.roof_y, (2, 4))
        one = compile_text(BOX.replace('4 tall', '5 tall') + 'patio: 3 deep, oak, roofed, pitch 1\n')
        self.assertEqual(changed(one.world, front.world), set())             # its rise names it too

    def test_the_default_is_the_low_pitch(self):
        a = compile_text(BOX + 'patio: left, 3 deep, spruce, roofed\n')
        for said in ('pitch low', 'pitch 1/2'):
            b = compile_text(BOX + f'patio: left, 3 deep, spruce, roofed, {said}\n')
            self.assertEqual((b.patio.pitch, changed(a.world, b.world)), ('low', set()), said)
        self.assertIn('spruce_slab', {blk.name for _, blk in a.world.items()})

    def test_the_pitch_needs_a_roof(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'patio: left, pitch normal\n')
        self.assertIn("add 'roofed'", str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'patio: left, 3 deep, roofed, pitch normal\n')
        self.assertIn('make the patio less deep', str(cm.exception))

    def test_a_patio_has_no_steep_pitch(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX.replace('4 tall', '5 tall') + 'patio: left, 3 deep, roofed, pitch steep\n')
        self.assertIn("write 'pitch normal'", str(cm.exception))

    def test_the_old_steep_says_its_new_spelling(self):
        for said, new in (('steep', 'pitch normal'), ('not steep', 'pitch low'), ('steep roof', 'pitch normal')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'patio: left, 3 deep, roofed, {said}\n')
            self.assertIn(f"'{said}' is now '{new}', like 'patio: left, 3 deep, roofed, {new}'", str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text('buildings:\n  - box: {wide: 7, deep: 5, tall: 5}\n    patio: {wall: left, deep: 3, roofed: yes, '
                         'steep: yes}\n', 'h.mason.yaml')
        self.assertIn("'steep: yes' is now 'pitch: normal'", str(cm.exception))


class Step75TowersAtEveryCorner(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step75_towers_at_every_corner.mason.yaml'))

    def test_a_tower_in_each_corner(self):
        b, x, w = self.b, self.b.box, self.b.world
        t = b.tower
        self.assertEqual(t.places, ('front left', 'front right', 'back left', 'back right'))
        self.assertEqual([(k.x0, k.z0) for k in t.boxes],
                         [(x.x0, x.z0), (x.x1 - 2, x.z0), (x.x0, x.z1 - 2), (x.x1 - 2, x.z1 - 2)])
        for k in t.boxes:
            self.assertEqual(k.top, 13)
            self.assertIsNotNone(w.get(k.x0 + 1, t.roof_y, k.z0 + 1))        # its hip roof's top
        self.assertEqual(w.get(x.x0 + 5, 9, x.z0).name, 'stone_bricks')     # the parapet between them
        self.assertIsNone(w.get(x.x0 + 5, 11, x.z0))

    def test_said_other_ways(self):
        two = 'box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nroof: flat, oak, parapet\n'
        for said, places in (('every corner', 4), ('each corner', 4), ('all four corners', 4), ('the four corners', 4),
                             ('front left and back right', 2), ('back right, front left', 2)):
            t = compile_text(two + f'towers: {said}, 3 wide, 3 storeys\n').tower
            self.assertEqual(len(t.places), places, said)
        self.assertEqual(compile_text(two + 'tower: back right, front left, 3 wide, 3 storeys\n').tower.place,
                         'front left')                                        # in the corners' order

    def test_errors(self):
        two = 'box: 6 wide, 9 deep, 4 tall\nstoreys: 2\nroof: flat, oak, parapet\n'
        for said, msg in (('every corner, 3 wide, 3 storeys', 'front left and front right corners would meet'),
                          ('front left and front left, 3 wide, 3 storeys', "'front left' is extra"),
                          ('every corner, 3 wide, 3 storeys, outside', 'one corner so far')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(two + f'tower: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep75(unittest.TestCase):
    def test_the_front_corners(self):
        b = compile_file(os.path.join(STEPS, 'step75b_towers_at_the_front_corners.mason.yaml'))
        x, t = b.box, b.tower
        self.assertEqual(t.places, ('front left', 'front right'))
        self.assertEqual([(k.x0, k.z0) for k in t.boxes], [(x.x0, x.z0), (x.x1 - 2, x.z0)])
        self.assertTrue(t.spire)

    def test_pairs_said_other_ways(self):
        two = 'box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nroof: flat, oak, parapet\n'
        for said, places in (('front corners', ('front left', 'front right')),
                             ('the back corners', ('back left', 'back right')),
                             ('at the left corners', ('front left', 'back left')),
                             ('both right corners', ('front right', 'back right')),
                             ('at every corner', ('front left', 'front right', 'back left', 'back right')),
                             ('in the front left', ('front left',))):
            t = compile_text(two + f'tower: {said}, 3 wide, 3 storeys\n').tower
            self.assertEqual(t.places or (t.place,), places, said)


class Step76CrossWing(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step76_cross_wing.mason.yaml'))

    def test_the_wing_behind_the_middle_of_the_back_wall(self):
        b, x = self.b, self.b.box
        wb = b.wing.box
        self.assertTrue(b.wing.cross)
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (3, 11, 3, 8))            # the T in the middle of the site
        self.assertEqual((wb.x0, wb.x1, wb.z0, wb.z1), (5, 9, 8, 12))
        for xx in range(wb.x0 + 1, wb.x1):                                     # the shared wall opened
            self.assertIsNone(b.world.get(xx, 1, x.z1))
        self.assertEqual(b.world.get(wb.x0, 1, x.z1).name, 'oak_log')          # the wing's corner posts

    def test_the_roofs_cross(self):
        b, x, w = self.b, self.b.box, self.b.world
        self.assertEqual((b.roof.ridge_along, b.roof.ridge_y, b.wing.roof_y), ('x', 6, 6))
        self.assertEqual(w.get(7, 6, 12).name, 'oak_slab')                    # the wing's ridge, along z
        self.assertEqual(w.get(4, 3, 9).name, 'oak_stairs')                   # its eave over the side wall
        self.assertIsNone(w.get(7, 3, 9))                                      # no box eave inside the wing
        self.assertEqual(w.get(3, 3, 9).name, 'oak_stairs')                   # the box's eave beside it

    def test_no_windows_into_the_wing(self):
        b = self.b
        self.assertFalse([c for c in b.windows.cells if c[2] == b.box.z1])
        self.assertTrue([c for c in b.windows.cells if c[2] == b.wing.box.z1])

    def test_said_other_ways_and_errors(self):
        two = 'box: 9 wide, 6 deep, 4 tall\nroof: gable, oak\n'
        self.assertTrue(compile_text(two + 'wing: the back wall, 5 wide, 4 deep\n').wing.cross)
        for said, msg in (('wing: front, 5 wide, 3 deep', 'the left, the right or the back so far'),
                          ('wing: back, 11 wide, 3 deep', 'no wider'),
                          ('wing: back, 5 wide, 11 deep', 'do not fit'),
                          ('wing: back, 5 wide, 3 deep\ndoor: back', "opens into the wing"),
                          ('wing: back, 5 wide, 3 deep\nchimney: back', 'inside the wing'),
                          ('wing: back, 5 wide, 3 deep\nroof: gable, oak, shed on the wing', 'side wall so far')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text((two if 'roof' not in said else two.split('roof')[0]) + said + '\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep76(unittest.TestCase):
    def test_a_taller_cross_wing(self):
        b = compile_file(os.path.join(STEPS, 'step76b_taller_cross_wing.mason.yaml'))
        x, wb, w = b.box, b.wing.box, b.world
        self.assertEqual((wb.x0, wb.x1, wb.top, x.top), (4, 10, 6, 3))
        self.assertEqual((b.roof.ridge_y, b.wing.roof_y), (6, 10))
        for y in range(x.top + 1, wb.top + 1):                                 # its walls up through the hall's roof
            self.assertEqual(w.get(7, y, x.z1).name, 'stone_bricks')
        self.assertEqual(w.get(7, 9, x.z1).name, 'stone_bricks')              # its front gable over the hall's ridge
        self.assertEqual(w.get(7, 10, x.z1).name, 'oak_slab')
        self.assertIsNone(w.get(7, x.top, x.z1 + 1))                           # no hall eave inside it

    def test_errors(self):
        two = 'box: 9 wide, 6 deep, 4 tall\n'
        for said, msg in (('wing: right, 5 wide, 3 deep, 7 tall', 'Only a wing at the back'),
                          ('storeys: 2\nwing: back, 5 wide, 3 deep, 7 tall', 'one storey so far'),
                          ('wing: back, 5 wide, 3 deep, 7 tall, 8 tall', 'extra'),
                          ('wing: back, 5 wide, 3 deep, 2 tall\nwindows: 1 per wall, 2 tall', 'at least 3 tall')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(two + said + '\n')
            self.assertIn(msg, str(cm.exception))


class Step77CrowSteppedGables(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step77_crow_stepped_gables.mason.yaml'))

    def test_each_gable_a_block_above_the_roof(self):
        b, x, w = self.b, self.b.box, self.b.world
        r = b.roof
        self.assertTrue(r.crow)
        self.assertEqual((r.ridge_along, r.ridge_y), ('z', 16))
        for z in (x.z0, x.z1):
            for xx, step in ((x.x0, x.top + 3), (x.x0 + 1, x.top + 5), (x.x0 + 3, r.ridge_y + 1)):
                self.assertEqual(w.get(xx, step, z).name, 'stone_bricks')       # a step over the slope
                self.assertIsNone(w.get(xx, step + 1, z))
        self.assertIsNone(w.get(x.x0 + 3, r.ridge_y, x.z0 - 1))                 # no verge
        self.assertEqual(w.get(x.x0 - 1, x.top, x.z0 + 3).name, 'deepslate_tile_stairs')   # the eaves stay

    def test_said_other_ways_and_errors(self):
        box = 'box: 7 wide, 9 deep, 4 tall\n'
        for said in ('crow stepped', 'with crow steps', 'stepped gables', 'corbie-stepped'):
            self.assertTrue(compile_text(box + f'roof: gable, oak, {said}\n').roof.crow, said)
        self.assertFalse(compile_text(box + 'roof: gable, oak\n').roof.crow)
        for said, msg in (('hip, oak, crow-stepped', 'only a gable'), ('gable, oak, not crowstepped', "'not' goes")):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(box + f'roof: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep77(unittest.TestCase):
    def test_steps_of_their_own_block(self):
        b = compile_file(os.path.join(STEPS, 'step77b_crow_steps_of_their_own_block.mason.yaml'))
        x, w, r = b.box, b.world, b.roof
        self.assertEqual(r.crow_block, 'polished_diorite')
        self.assertEqual(w.get(x.x0, x.top + 3, x.z0).name, 'polished_diorite')      # the step
        self.assertEqual(w.get(x.x0, x.top + 2, x.z0).name, 'stone_bricks')          # the gable under it
        for said in ('crow-stepped of polished diorite', 'with crow steps in polished diorite'):
            self.assertEqual(compile_text('box: 7 wide, 9 deep, 4 tall\nroof: gable, oak, ' + said + '\n')
                             .roof.crow_block, 'polished_diorite', said)


class Step78CorbelledTurrets(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step78_corbelled_turrets.mason.yaml'))

    def test_a_turret_off_each_front_corner(self):
        b, x, w = self.b, self.b.box, self.b.world
        t = b.tower
        self.assertTrue(t.corbelled)
        self.assertEqual([(k.x0, k.z0, k.x1, k.z1) for k in t.boxes],
                         [(x.x0 - 1, x.z0 - 1, x.x0 + 1, x.z0 + 1), (x.x1 - 1, x.z0 - 1, x.x1 + 1, x.z0 + 1)])
        k = t.boxes[0]
        self.assertEqual((k.base, k.top), (x.top - 3, x.top + 2))                # from 3 under the wall head, as parts.turret
        c = w.get(x.x0, k.base - 1, x.z0 - 1)
        self.assertEqual((c.name, c.props.get('half')), ('stone_brick_stairs', 'top'))   # its corbels
        self.assertIsNone(w.get(x.x0, k.base - 2, x.z0 - 1))                    # nothing under them
        self.assertEqual(w.get(x.x0 - 1, k.top, x.z0 - 1).name, 'stone_bricks')
        self.assertEqual(t.roof_y, 15)

    def test_said_other_ways_and_errors(self):
        two = 'box: 7 wide, 9 deep, 4 tall\nstoreys: 2\nroof: gable, oak\n'
        for said, block in (('on corbels', ''), ('corbelled out', ''), ('on deepslate brick corbels', 'deepslate_bricks'),
                            ('corbelled on deepslate bricks', 'deepslate_bricks')):
            t = compile_text(two + f'tower: front left, 3 wide, 6 tall, {said}\n').tower
            self.assertEqual((t.corbelled, t.corbel_block), (True, block), said)
        for said, msg in (('front left, 3 wide, 3 storeys, corbelled', 'say how tall its walls are'),
                          ('front left, 3 wide, corbelled', 'how tall'),
                          ('front left, 3 wide, 6 tall, corbelled, outside', 'not both'),
                          ('front left, 6 wide, 6 tall, corbelled', 'leaves 2 blocks')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(two + f'tower: {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep78(unittest.TestCase):
    def test_windows_in_each_turrets_outer_walls(self):
        b = compile_file(os.path.join(STEPS, 'step78b_turret_windows.mason.yaml'))
        x, w, t = b.box, b.world, b.tower
        self.assertEqual(t.places, ('front left', 'front right', 'back left'))
        k = t.boxes[0]                                                          # front left: its front and left faces
        y = k.base + 2
        self.assertEqual(w.get(k.x0 + 1, y, k.z0).name, 'glass_pane')
        self.assertEqual(w.get(k.x0, y, k.z0 + 1).name, 'glass_pane')
        self.assertEqual(w.get(k.x1, y, k.z0 + 1).name, 'stone_bricks')         # not on its inner side
        b2 = t.boxes[2]                                                         # back left: its back and left
        self.assertEqual(w.get(b2.x0 + 1, y, b2.z1).name, 'glass_pane')


class Step79FloorsTwoThick(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step79_floors_two_thick.mason.yaml'))

    def test_each_floor_two_rows_and_the_storeys_six_apart(self):
        b, x, w = self.b, self.b.box, self.b.world
        self.assertEqual(x.thick, 2)
        self.assertEqual([x.storey_base(i) for i in range(3)], [0, 6, 12])
        self.assertEqual(x.top, 15)                                             # 4 rows over the top floor
        mx, mz = x.x0 + 3, x.z0 + 2
        self.assertEqual([w.get(mx, y, mz).name for y in (4, 5, 10, 11)],
                         ['stone_bricks', 'spruce_planks', 'stone_bricks', 'spruce_planks'])
        self.assertIsNone(w.get(mx, 6, mz))

    def test_the_stairs_climb_five_to_each_floor(self):
        st, w = self.b.stairs, self.b.world
        self.assertEqual(len(st.cells), 10)
        self.assertEqual([c[1] for c in st.cells[:5]], [0, 1, 2, 3, 4])
        x, y, z = st.cells[4]
        self.assertEqual(w.get(x, y, z).name, 'spruce_stairs')                 # the top stair, in the floor's lower row
        self.assertIsNone(w.get(x, y + 1, z))                                   # open over it

    def test_said_other_ways_and_errors(self):
        two = 'box: 7 wide, 6 deep, 4 tall\nstoreys: 2\n'
        for said in ('2 thick', '2 blocks thick', '2 rows thick'):
            self.assertEqual(compile_text(two + f'floor: oak, {said}\n').box.thick, 2, said)
        self.assertEqual(compile_text(two).box.thick, 1)
        for text, msg in (('box: 7 wide, 6 deep, 4 tall\nfloor: oak, 2 thick\n', "add 'storeys: 2'"),
                          (two + 'floor: oak, 2 thick, 3 thick\n', 'say once'),
                          (two + 'floor: oak, 0 thick\n', 'say once')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep79(unittest.TestCase):
    def test_a_floor_under_the_roof(self):
        b = compile_file(os.path.join(STEPS, 'step79b_floor_under_the_roof.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual((x.lid, x.top), ('stone_bricks', 17))                 # the walls up round it
        mx, mz = x.x0 + 3, x.z0 + 2
        self.assertEqual([w.get(mx, y, mz).name for y in (16, 17)], ['stone_bricks', 'stone_bricks'])
        self.assertEqual(w.get(x.x0, 17, x.z0 + 2).name, 'stone_bricks')        # wall
        self.assertEqual(b.roof.ridge_y, 20)

    def test_its_block_and_the_ladder_through_it(self):
        one = 'box: 7 wide, 6 deep, 4 tall\nroof: gable, oak\n'
        b = compile_text(one + 'floor: oak, under the roof\n')
        self.assertEqual((b.box.lid, b.box.top), ('oak_planks', 4))
        self.assertEqual(b.ladder[-1][1], 4)                                    # up through it
        b = compile_text(one + 'floor: oak, 2 thick, spruce under the roof\n')
        self.assertEqual((b.box.lid, b.box.top), ('spruce_planks', 5))
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 6 deep, 4 tall, 2 tall upstairs\nstoreys: 2\nfloor: oak, under the roof\n')
        self.assertIn('half storey', str(cm.exception))


class Step80BandAtTheTop(unittest.TestCase):
    def test_the_walls_top_two_rows(self):
        b = compile_file(os.path.join(STEPS, 'step80_band_at_the_top.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual((x.crown, x.crown_high, x.corbels), ('polished_diorite', 2, ''))
        for y in (16, 17):
            self.assertEqual(w.get(x.x0 + 2, y, x.z0).name, 'polished_diorite')
            self.assertEqual(w.get(x.x0, y, x.z0 + 2).name, 'polished_diorite')
        self.assertEqual(w.get(x.x0 + 2, 15, x.z0).name, 'stone_bricks')
        self.assertEqual(w.get(x.x0 + 2, 17, x.z0 + 2).name, 'stone_bricks')           # the floor inside stays

    def test_said_other_ways(self):
        one = 'box: 7 wide, 5 deep, 4 tall\nroof: gable, oak\n'
        for said, want in (('oak log band at the top', ('oak_log', 1)), ('oak log plate', ('oak_log', 1)),
                           ('a wall plate of oak logs', ('oak_log', 1)), ('band of andesite 2 high at the eaves', ('andesite', 2)),
                           ('andesite band 3 rows high at the top of the walls', ('andesite', 3))):
            x = compile_text(one + f'walls: stone bricks, {said}\n').box
            self.assertEqual((x.crown, x.crown_high), want, said)
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nwalls: stone bricks, andesite band at the upper floor, '
                         'oak log plate\n')
        self.assertEqual((b.box.band, b.box.crown), ('andesite', 'oak_log'))            # one of each
        self.assertEqual(b.world.get(b.box.x0 + 2, b.box.top, b.box.z0).name, 'oak_log')
        self.assertEqual(compile_text(one + 'walls: open, oak log plate\n').box.beam_block, 'oak_log')   # open: the beam
        for said, msg in (('andesite band at the top, oak log plate', 'one band at the top'),
                          ('on andesite corbels', 'the corbels carry a band'),
                          ('andesite band 0 high at the top', 'at least 1 high')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(one + f'walls: stone bricks, {said}\n')
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep80(unittest.TestCase):
    def test_a_course_of_corbels_under_it(self):
        b = compile_file(os.path.join(STEPS, 'step80b_on_corbels.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual(x.corbels, 'deepslate_bricks')
        c = w.get(x.x0 + 2, 15, x.z0 - 1)
        self.assertEqual((c.name, c.props.get('half'), c.props.get('facing')), ('deepslate_brick_stairs', 'top', '+z'))
        self.assertEqual(w.get(x.x0 - 1, 15, x.z0 - 1).name, 'deepslate_brick_stairs')   # round the corner
        self.assertIsNone(w.get(x.x0 + 2, 16, x.z0 - 1))
        one = 'box: 7 wide, 5 deep, 4 tall\n'
        for said in ('andesite band at the top, on corbels', 'andesite band at the top on corbels'):
            self.assertEqual(compile_text(one + f'walls: stone bricks, {said}\n').box.corbels, 'stone_bricks', said)

    def test_a_turret_takes_the_band(self):
        b = compile_text('box: 7 wide, 9 deep, 4 tall\nstoreys: 2\nwalls: stone bricks, andesite band 2 high at the top\n'
                         'roof: gable, oak\ntower: front left, 3 wide, 6 tall, corbelled\n')
        k = b.tower.box
        self.assertEqual([b.world.get(k.x0, y, k.z0).name for y in (k.top - 2, k.top - 1, k.top)],
                         ['stone_bricks', 'andesite', 'andesite'])


class Step81TowersStandingOut(unittest.TestCase):
    def test_a_block_out_of_both_walls_from_the_ground(self):
        b = compile_file(os.path.join(STEPS, 'step81_towers_standing_out.mason.yaml'))
        x, w, t = b.box, b.world, b.tower
        self.assertTrue(t.out)
        self.assertEqual([(k.x0, k.z0, k.x1, k.z1) for k in t.boxes],
                         [(x.x0 - 1, x.z0 - 1, x.x0 + 1, x.z0 + 1), (x.x1 - 1, x.z0 - 1, x.x1 + 1, x.z0 + 1),
                          (x.x0 - 1, x.z1 - 1, x.x0 + 1, x.z1 + 1), (x.x1 - 1, x.z1 - 1, x.x1 + 1, x.z1 + 1)])
        k = t.boxes[0]
        self.assertEqual((k.base, k.top), (0, 13))
        self.assertEqual(w.get(k.x0, 0, k.z0).name, 'oak_log')                 # its corner post, from the ground
        self.assertEqual(w.get(k.x0 + 1, 3, k.z0).name, 'stone_bricks')         # its front, a block out
        self.assertFalse([c for c in b.windows.cells if (c[0], c[2]) in t.footprint(x) and c[1] <= x.top])

    def test_said_other_ways_and_errors(self):
        two = 'box: 11 wide, 11 deep, 4 tall\nstoreys: 2\nroof: flat, oak, parapet\n'
        for said in ('standing out', 'sticking out', 'standing proud'):
            self.assertTrue(compile_text(two + f'tower: every corner, 3 wide, 3 storeys, {said}\n').tower.out, said)
        for text, msg in ((two + 'tower: front left, 3 wide, 3 storeys, standing out, outside\n', 'keep one'),
                          (two + 'tower: front left, 3 wide, 3 storeys, crenellated, spire\n', 'keep one'),
                          (two + 'tower: front left, 9 wide, 3 storeys, standing out\n', 'a block of the wall beside it'),
                          (two + 'at: 0 from left, 2 from front\ntower: front left, 3 wide, 3 storeys, standing out\n',
                           'no room on the site')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep81(unittest.TestCase):
    def test_crenellated_towers(self):
        b = compile_file(os.path.join(STEPS, 'step81b_crenellated_towers.mason.yaml'))
        w, k = b.world, b.tower.boxes[0]
        self.assertTrue(b.tower.crenellated)
        self.assertEqual(b.tower.roof_y, k.top + 1)
        self.assertEqual([w.get(x, k.top + 1, z) is not None for x, z in
                          ((k.x0, k.z0), (k.x0 + 1, k.z0), (k.x1, k.z0), (k.x0 + 1, k.z0 + 1))],
                         [True, False, True, False])                               # merlons at its corners only
        self.assertIsNone(w.get(k.x0 + 1, k.top + 2, k.z0 + 1))                   # no roof


class Step82ByTheLotCorner(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step82_by_the_lot_corner.mason.yaml'))

    def test_a_shed_in_the_back_left_corner_inside_the_lane(self):
        x = self.b.others['shed'].box                    # the lane 2, the eaves 1
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (3, 5, 11, 12))

    def test_a_room_against_the_houses_back_wall_at_its_right_end(self):
        h, x = self.b.box, self.b.others['room'].box
        self.assertEqual((x.x1, x.z0), (h.x1, h.z1))       # sharing the wall, its right side in line
        self.assertEqual((x.x0, x.z1), (h.x1 - 3, h.z1 + 2))
        self.assertEqual(self.b.world.get(h.x1 - 2, 2, h.z1).name, 'stone_bricks')   # the house's wall, shared

    def test_every_corner_and_side_of_the_plot(self):
        for spot, want in (('front left', (1, 1)), ('front right', (11, 1)), ('back left', (1, 11)),
                           ('back right', (11, 11)), ('front', (6, 1)), ('back', (6, 11)), ('left', (1, 6)),
                           ('right', (11, 6)), ('the back right corner', (11, 11)),
                           ('back right of the site', (11, 11)), ('right back', (11, 11))):
            b = compile_text(f'box: 4 wide, 4 deep, 3 tall\nroof: gable\nat: {spot}\n')
            self.assertEqual((b.box.x0, b.box.z0), want, spot)
        b = compile_text('box: 4 wide, 4 deep, 3 tall\nat: back right\nyard: grass, gravel lane 2 wide\n')
        self.assertEqual((b.box.x0, b.box.z0), (10, 10))           # no roof, no eaves: on the lane's edge

    def test_room_for_a_patio_steps_and_a_chimney(self):
        b = compile_text('box: 4 wide, 4 deep, 3 tall\nfoundation: raised, 1 high\npatio: front, 2 deep\nchimney: left\n'
                         'at: front left\n')
        self.assertEqual((b.box.x0, b.box.z0), (1, 3))             # the chimney; the patio and a step

    def test_every_wall_and_end_of_another_building(self):
        base = 'box: 7 wide, 5 deep, 4 tall\nat: 5 from left, 5 from front\nshed box: 3 wide, 2 deep, 3 tall\n'
        for said, want in (('back right', (9, 9)), ('back left', (5, 9)), ('back', (7, 9)),
                           ('front left', (5, 4)), ('front right', (9, 4)), ('right front', (11, 5)),
                           ('right back', (11, 8)), ('left back', (3, 8)), ('left', (3, 6)),
                           ('right', (11, 6)), ('the back wall, at the right end', (9, 9))):
            b = compile_text(base + f'shed at: against the house, {said}\n')
            o = b.others['shed'].box
            self.assertEqual((o.x0, o.z0), want, said)

    def test_errors(self):
        base = 'box: 7 wide, 5 deep, 4 tall\nat: 5 from left, 5 from front\nshed box: 3 wide, 2 deep, 3 tall\n'
        for text, said in ((base + 'shed at: against the house\n', 'say which wall of the house'),
                           (base + 'shed at: against the house, back front\n', 'its left or right'),
                           (base + 'shed at: against the house, left right\n', 'its front or back'),
                           (base + 'shed at: against the hose, back\n', "Did you mean 'house'?"),
                           (base + 'shed at: against the shed, back\n', "can't stand against itself"),
                           (base + 'shed at: against, back\n', 'say which building'),
                           ('box: 7 wide, 5 deep, 4 tall\nat: against the house, back\n', 'the house stands on its own')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep82(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step82b_against_another_building.mason.yaml'))

    def test_a_log_store_against_the_sheds_right_wall(self):
        s, x = self.b.others['shed'].box, self.b.others['log store'].box
        self.assertEqual((s.x0, s.z0), (2, 3))                     # the front left, its sides flush
        self.assertEqual((x.x0, x.z0, x.x1, x.z1), (s.x1, s.z0, s.x1 + 1, s.z1))
        self.assertEqual(self.b.others['log store'].said['at'], 'shed, right')

    def test_against_is_at_against_in_any_order(self):
        tail = 'shed box: 3 wide, 3 deep, 3 tall\nshed at: 1 from left, 1 from front\n'
        lean = 'lean-to box: 2 wide, 3 deep, 2 tall\nlean-to {0}\n'
        for line in ('against: shed, right', 'at: against the shed, right', "at: against the shed's, right wall"):
            for text in (BOX + tail + lean.format(line), BOX + lean.format(line) + tail):
                o = compile_text(text).others['lean-to'].box
                self.assertEqual((o.x0, o.z0), (3, 1), text)

    def test_errors(self):
        tail = 'shed box: 3 wide, 3 deep, 3 tall\nshed at: against the lean-to, left\n'
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + tail + 'lean-to box: 2 wide, 3 deep, 2 tall\nlean-to against: shed, right\n')
        self.assertIn('each stand against the other', str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'shed box: 3 wide, 3 deep, 3 tall\nshed at: 1 from left, 1 from front\n'
                         'shed against: house, back\n')
        self.assertIn('is already set on line', str(cm.exception))


class Step83OpenToTheHouse(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step83_open_to_the_house.mason.yaml'))

    def test_the_shared_wall_open_between_the_corners_under_a_lintel(self):
        w, h, r = self.b.world, self.b.box, self.b.others['room'].box
        self.assertEqual(self.b.openings, [('room', 'house', [(9, h.z1), (10, h.z1), (11, h.z1)], [(1, 2)])])
        for x in (9, 10, 11):
            self.assertEqual([w.get(x, y, h.z1) for y in (1, 2)], [None, None], x)
            self.assertEqual(w.get(x, 3, h.z1).name, 'stone_bricks')            # the lintel
            self.assertEqual(w.get(x, 0, h.z1).name, 'cobblestone')             # the floor under it
        self.assertEqual(w.get(r.x0, 1, h.z1).name, 'stone_bricks')             # the room's corner, the house's wall
        self.assertEqual(w.get(h.x1, 1, h.z1).name, 'oak_log')                  # the corner post they share
        self.assertEqual(w.get(7, 1, h.z1).name, 'stone_bricks')                # the house's wall past the room

    def test_only_that_wall_changes(self):
        a = self.b
        path = os.path.join(STEPS, 'step83_open_to_the_house.mason.yaml')
        text = open(path).read().replace('    open to: house\n', '')
        shut = compile_text(text, path)
        gone = {p for p in shut.world.blocks if p not in a.world.blocks}
        self.assertEqual(gone, {(x, y, 10) for x in (9, 10, 11) for y in (1, 2)})
        self.assertFalse({p for p in a.world.blocks if p not in shut.world.blocks})

    def test_said_other_ways(self):
        base = ('box: 7 wide, 5 deep, 4 tall\nat: 5 from left, 5 from front\n'
                'room box: 5 wide, 3 deep, 4 tall\nroom at: against the house, back right\n')
        for line in ('room open to: house', 'room open to: the house', 'room joined to: house',
                     'room opens into: the house', 'open to: room', 'the room open into: house'):
            b = compile_text(base + line + '\n')
            self.assertEqual([o[2] for o in b.openings], [[(8, 9), (9, 9), (10, 9)]], line)
        b = compile_text(base + 'room open to: house\nopen to: room\n')
        self.assertEqual(len(b.openings), 1)                                    # said twice: one opening

    def test_beside_a_side_wall_and_between_two_others(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nat: 3 from left, 5 from front\n'
                         'shed box: 4 wide, 5 deep, 4 tall\nshed at: right of the house\n'
                         'lean-to box: 3 wide, 4 deep, 4 tall\nlean-to at: against the shed, back\n'
                         'lean-to open to: shed\nshed open to: house\n')
        self.assertEqual([(o[0], o[1], o[2]) for o in b.openings],
                         [('shed', 'house', [(9, z) for z in (6, 7, 8)]), ('lean-to', 'shed', [(10, 9)])])
        self.assertIsNone(b.world.get(9, 1, 7))

    def test_errors(self):
        base = 'box: 7 wide, 5 deep, 4 tall\nat: 5 from left, 5 from front\nroom box: 5 wide, 3 deep, 4 tall\n'
        for text, said in ((base + 'room at: 0 from left, 0 from front\nroom open to: house\n', 'share no wall'),
                           (base + 'room at: against the house, back\nroom open to: hose\n', "Did you mean 'house'?"),
                           (base + 'room at: against the house, back\nroom open to: room\n', "can't open into itself"),
                           (base + 'room at: against the house, back\nroom foundation: raised, 1 high\nroom open to: house\n',
                            'must be level'),
                           (base + 'room at: against the house, back\nroom open to:\n', 'needs something'),
                           ('box: 7 wide, 5 deep, 4 tall\nat: 5 from left, 5 from front\nchimney: back, with a hearth\n'
                            'room box: 7 wide, 3 deep, 4 tall\nroom at: against the house, back\nroom open to: house\n',
                            'chimney stands in the wall')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(said, str(cm.exception))


class RefinementAfterStep83(unittest.TestCase):
    def test_open_on_every_storey_the_floor_between_kept(self):
        b = compile_file(os.path.join(STEPS, 'step83b_open_on_every_storey.mason.yaml'))
        w, z = b.world, b.box.z1
        self.assertEqual(b.openings[0][3], [(1, 3), (6, 8)])
        for y in (1, 2, 3, 6, 7, 8):
            self.assertIsNone(w.get(10, y, z), y)
        self.assertEqual([w.get(10, y, z).name for y in (4, 5, 9)], ['stone_bricks'] * 3)   # lintels and the floor's row

    def test_storeys_at_other_levels_stay_shut(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nstoreys: 2\nat: 5 from left, 5 from front\n'
                         'room box: 5 wide, 3 deep, 3 tall\nroom storeys: 2\nroom at: against the house, back\n'
                         'room open to: house\n')
        self.assertEqual(b.openings[0][3], [(0, 1)])


class Step84DeckOnTheFloorUnderTheRoof(unittest.TestCase):
    def test_the_floor_under_the_roof_is_the_deck(self):
        b = compile_file(os.path.join(STEPS, 'step84_deck_on_the_floor_under_the_roof.mason.yaml'))
        x, r, w = b.box, b.roof, b.world
        self.assertEqual((x.top, r.ridge_y), (17, 17))                          # the deck: the floor's top row
        mx, mz = x.x0 + 3, x.z0 + 2
        self.assertEqual([w.get(mx, y, mz).name for y in (16, 17)], ['stone_bricks'] * 2)
        self.assertIsNone(w.get(mx, 18, mz))                                    # walked on: nothing laid over it
        self.assertEqual(w.get(x.x0 + 1, 18, x.z0).name, 'stone_bricks')         # the parapet on the walls
        self.assertEqual(w.get(x.x0, 19, x.z0).name, 'stone_bricks')             # a corner merlon on it
        self.assertIsNone(w.get(x.x0 + 1, 19, x.z0))
        self.assertIsNone(w.get(x.x0 - 1, 18, x.z0))                            # no overhang

    def test_without_a_floor_under_the_roof_the_slabs_stay(self):
        b = compile_text('box: 8 wide, 6 deep, 4 tall\nstoreys: 2\nfloor: spruce, 2 thick\n'
                         'roof: flat, stone bricks, parapet\n')
        self.assertEqual(b.roof.ridge_y, b.box.top + 1)
        self.assertEqual(b.world.get(b.box.x0 + 3, b.roof.ridge_y, b.box.z0 + 2).name, 'stone_brick_slab')

    def test_a_lookout_stands_on_the_deck(self):
        b = compile_text('site: 1x1 chunks\nbox: 8 wide, 8 deep, 4 tall\nstoreys: 2\n'
                         'floor: spruce, 2 thick, stone bricks under the roof\nroof: flat, stone bricks, parapet\n'
                         'lookout box: 3 wide, 3 deep, 2 tall\nlookout at: on the roof\n')
        self.assertEqual(b.others['lookout'].box.base, b.box.top + 1)


class Step85TowerInRows(unittest.TestCase):
    def test_the_towers_walls_in_rows_from_their_foot(self):
        b = compile_file(os.path.join(STEPS, 'step85_tower_in_rows.mason.yaml'))
        t, w = b.tower, b.world
        self.assertEqual((t.tall, t.storeys), (13, 3))                           # the third storey cut off
        for k in t.boxes:
            self.assertEqual((k.base, k.top), (0, 12))
        x0, z0 = t.boxes[0].x0, t.boxes[0].z0
        self.assertEqual(w.get(x0, 12, z0 + 1).name, 'stone_bricks')
        self.assertEqual(w.get(x0, 13, z0).name, 'stone_bricks')                # a corner merlon
        self.assertIsNone(w.get(x0, 13, z0 + 1))
        self.assertIsNone(w.get(x0, 14, z0))
        self.assertEqual(t.roof_y, 13)

    def test_in_a_corner_or_outside_too(self):
        for where in ('front left', 'front left, outside'):
            b = compile_text('site: 1x1 chunks\nbox: 9 wide, 7 deep, 4 tall\nat: 3 from left, 4 from front\n'
                             f'roof: gable, oak\ntower: {where}, 3 wide, 9 tall\n')
            self.assertEqual((b.tower.box.top, b.tower.storeys), (8, 2), where)

    def test_storeys_or_rows_once_and_above_the_box(self):
        for text, msg in (('tower: front left, 3 wide, 3 storeys, 13 tall\n', 'once'),
                          ('tower: front left, 3 wide, 4 tall\n', 'more than 4 tall')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text('box: 9 wide, 7 deep, 4 tall\nroof: flat, oak\n' + text)
            self.assertIn(msg, str(cm.exception))


class Step86BandAtEveryFloor(unittest.TestCase):
    def test_a_band_at_each_floor_and_the_floor_under_the_roof(self):
        b = compile_file(os.path.join(STEPS, 'step86_band_at_every_floor.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual((x.band, x.band_at, x.band_every, x.band_high), ('polished_diorite', 'at', True, 0))
        for y in (4, 5, 10, 11, 16, 17):
            self.assertEqual(w.get(x.x0 + 2, y, x.z0).name, 'polished_diorite', y)
        for y in (3, 6, 9, 12, 15):
            self.assertEqual(w.get(x.x0 + 2, y, x.z0).name, 'stone_bricks', y)

    def test_said_other_ways_and_errors(self):
        two = 'box: 7 wide, 6 deep, 4 tall\nstoreys: 3\n'
        b = compile_text(two + 'walls: stone bricks, band of andesite under each floor\n')
        self.assertEqual([b.box.storey_base(i) - 2 for i in (1, 2)], [3, 8])
        self.assertEqual([b.world.get(b.box.x0 + 2, y, b.box.z0).name for y in (3, 8)], ['andesite'] * 2)
        one = compile_text('box: 7 wide, 6 deep, 4 tall\nfloor: oak, under the roof\n'
                           'walls: stone bricks, andesite band at every floor\n')
        self.assertEqual(one.world.get(one.box.x0 + 2, 4, one.box.z0).name, 'andesite')   # the floor under the roof
        for text, msg in (('box: 7 wide, 6 deep, 4 tall\nwalls: stone bricks, andesite band at every floor\n',
                           'no floor for the band'),
                          (two + 'walls: stone bricks, andesite band 0 high at every floor\n', 'at least 1 high')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep86(unittest.TestCase):
    def test_one_high_and_round_the_towers(self):
        b = compile_file(os.path.join(STEPS, 'step86b_band_one_high_round_the_towers.mason.yaml'))
        x, w, t = b.box, b.world, b.tower
        self.assertEqual(x.band_high, 1)
        for y in (4, 10, 16):
            self.assertEqual(w.get(x.x0 + 3, y, x.z0).name, 'deepslate_bricks', y)
            self.assertEqual(w.get(x.x0 + 3, y + 1, x.z0).name, 'stone_bricks', y)
            k = t.boxes[0]
            self.assertEqual(w.get(k.x0, y, k.z0 + 1).name, 'deepslate_bricks', y)   # round the tower too
        self.assertEqual(w.get(t.boxes[0].x0, 17, t.boxes[0].z0 + 1).name, 'stone_bricks')


class Step87PorchInTheMiddle(unittest.TestCase):
    def test_a_porch_3_wide_at_the_door(self):
        b = compile_file(os.path.join(STEPS, 'step87_porch_in_the_middle.mason.yaml'))
        p, x, w = b.patio, b.box, b.world
        door_x = min(c[0] for c in b.door.cells)
        self.assertEqual((p.wide, p.x0, p.x1), (3, door_x - 1, door_x + 1))
        self.assertEqual(p.posts, [(p.x0, p.z0), (p.x1, p.z0)])
        for xx in (p.x0 - 1, p.x1 + 1):                                         # the deck stops at its ends
            self.assertIsNone(w.get(xx, x.base, p.z0))
            self.assertNotEqual(getattr(w.get(xx, x.base - 1, p.z0), 'name', ''), 'oak_planks')
        self.assertEqual(w.get(p.x0, x.base - 1, p.z0).name, 'oak_planks')

    def test_errors(self):
        house = 'box: 7 wide, 5 deep, 4 tall\ndoor: front, 2 wide\n'
        for text, msg in ((house + 'patio: front, 2 deep, 8 wide\n', 'wider than the box'),
                          (house + 'patio: front, 2 deep, 3 wide, roofed\n', 'on the front steps'),
                          (house + 'patio: left, 2 deep, 3 wide\n', 'whole depth'),
                          (house + 'patio: front, 2 deep, flat\n'.replace('flat', 'polished diorite columns'),
                           "add 'roofed'")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep87(unittest.TestCase):
    def test_a_portico_flat_on_columns_two_storeys_tall(self):
        b = compile_file(os.path.join(STEPS, 'step87b_portico.mason.yaml'))
        p, x, w = b.patio, b.box, b.world
        self.assertTrue(p.flat and p.tall == 2)
        self.assertEqual(p.roof_y, (x.storey_base(2) - 1, x.storey_base(2)))   # level with the floor over storey 2
        for px, pz in p.posts:
            self.assertEqual({w.get(px, y, pz).name for y in range(x.base, p.roof_y[0])}, {'polished_diorite'})
        self.assertEqual(w.get(p.x0 + 1, p.roof_y[0], p.z0).name, 'stone_bricks')
        self.assertEqual(w.get(p.x0 + 1, p.roof_y[1], p.z0).name, 'stone_brick_slab')
        self.assertTrue(p.ground)                                                # the deck on the ground,
        self.assertEqual(w.get(p.x0 + 1, -1, p.z0).name, 'oak_planks')
        sx, sy, sz = b.steps[0]
        self.assertEqual((sy, sz), (0, x.z0 - 1))                               # the step up on it, at the wall
        self.assertEqual([px for px, _ in p.posts], [p.x0, p.x1])

    def test_said_other_ways(self):
        base = 'box: 9 wide, 5 deep, 4 tall\nstoreys: 2\ndoor: front\npatio: front, 1 deep, 5 wide, '
        for said in ('roofed flat with stone bricks, columns of andesite', 'flat roofed with stone bricks, andesite posts',
                     'roofed with stone bricks, flat, on andesite pillars'):
            p = compile_text(base + said + '\n').patio
            self.assertEqual((p.flat, p.post_block, p.roof_block), (True, 'andesite', 'stone_brick_stairs'), said)


class Step88RoundPlan(unittest.TestCase):
    def test_a_round_tower_9_wide(self):
        b = compile_file(os.path.join(STEPS, 'step88_round_plan.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual(x.shape, 'round')
        row = lambda z, y: [xx - x.x0 for xx in range(x.x0, x.x1 + 1) if w.get(xx, y, z)]
        self.assertEqual([len(row(z, 3)) for z in range(x.z0, x.z1 + 1)], [5, 2, 2, 2, 2, 2, 2, 3, 5])   # the ladder in the 8th
        self.assertIsNone(w.get(x.x0, 3, x.z0))                              # no corner
        self.assertEqual(w.get(x.x0 + 2, 1, x.z0).name, 'cobblestone')       # the foot round the circle
        self.assertEqual(w.get(x.x0 + 1, 5, x.z0 + 1).name, 'polished_diorite')   # the band, on a slant
        self.assertEqual(w.get(x.x0 + 4, 5, x.z0 + 4).name, 'spruce_planks')   # the floor between, inside
        self.assertEqual(w.get(x.x0 + 4, 1, x.z0).name, 'oak_door')         # in the front's flat face
        self.assertEqual(w.get(x.x0 + 2, 3, x.z1 - 1).name, 'ladder')        # at the back face's left end
        self.assertEqual(b.roof.ridge_y, 20)

    def test_a_flush_spire_springs_from_the_walls(self):
        a = compile_text('box: 7 wide, 7 deep, 4 tall\nroof: spire, oak\n')
        b = compile_text('box: 7 wide, 7 deep, 4 tall\nroof: spire, oak, flush\n')
        x = b.box
        self.assertIsNone(b.world.get(x.x0 - 1, x.top + 1, x.z0 + 3))
        self.assertEqual(b.world.get(x.x0, x.top + 1, x.z0 + 3).name, 'oak_planks')
        self.assertEqual(b.roof.ridge_y, a.roof.ridge_y - 1)

    def test_the_cone_rings_follow_the_plan(self):
        b = compile_file(os.path.join(STEPS, 'step88_round_plan.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual(w.get(x.x0 - 1, 10, x.z0 + 4).name, 'deepslate_tile_stairs')   # the eave, a block out
        self.assertIsNone(w.get(x.x0 - 1, 10, x.z0))
        self.assertEqual(w.get(x.x0 + 4, 20, x.z0 + 4).name, 'deepslate_tile_wall')

    def test_said_other_ways_and_square_is_the_box(self):
        base = 'box: 7 wide, 7 deep, 4 tall\nroof: flat, oak\n'
        a = compile_text(base + 'plan: circle\n')
        self.assertEqual(a.box.shape, 'round')
        self.assertEqual(compile_text(base + 'shape: octagonal\n').box.shape, 'octagon')
        sq, plain = compile_text(base + 'plan: square\n'), compile_text(base)
        self.assertEqual(dict(sq.world.items()), dict(plain.world.items()))

    def test_octagon_cut(self):
        from blockrender.mason.plan import cut, shape_cells
        self.assertEqual([cut(w) for w in (5, 7, 9, 11)], [1, 2, 3, 3])
        rows = lambda c: [sum(1 for _, z in c if z == k) for k in range(11)]
        self.assertEqual(rows(shape_cells('octagon', 0, 0, 11, 11)), [5, 7, 9, 11, 11, 11, 11, 11, 9, 7, 5])
        self.assertEqual(rows(shape_cells('round', 0, 0, 7, 7))[:7], [3, 5, 7, 7, 7, 5, 3])

    def test_errors(self):
        box = 'box: 7 wide, 7 deep, 4 tall\nplan: round\n'
        for text, msg in (('box: 7 wide, 5 deep, 4 tall\nplan: round\n', 'as wide as it is deep'),
                          ('box: 3 wide, 3 deep, 4 tall\nplan: round\n', 'at least 5 wide'),
                          (box + 'roof: gable, oak\n', 'flat roof or a spire'),
                          (box + 'corners: oak logs\n', 'no corners'),
                          (box + 'wing: right, 3 wide, 3 deep\n', "can't have a wing"),
                          (box + 'chimney: left, bricks\n', "can't have a chimney"),
                          (box + 'door: front, 2 right\n', 'off its flat face'),
                          (box + 'storeys: 2\nstairs: oak\n', "straight stairs don't fit"),
                          ('box: 7 wide, 7 deep, 4 tall\nplan: octagon, corners cut 2\n', 'regular octagon'),
                          ('box: 7 wide, 7 deep, 4 tall\nplan: hexagon\n', 'round, octagon or square')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep88(unittest.TestCase):
    def test_an_octagon_set_back_with_a_crenellated_parapet(self):
        b = compile_file(os.path.join(STEPS, 'step88b_octagon_set_back.mason.yaml'))
        x, w = b.box, b.world
        lo, up = x.storey_box(1), x.storey_box(2)
        self.assertEqual((up.width, up.shape), (9, 'octagon'))
        y = x.storey_base(2) - 1                                            # the terrace round the top tier
        self.assertEqual(w.get(lo.x0 + 5, y, lo.z0).name, 'stone_bricks')   # its edge
        self.assertEqual(w.get(lo.x0 + 5, y + 1, lo.z0).name, 'stone_bricks')   # its parapet
        self.assertIsNone(w.get(lo.x0, y, lo.z0))                            # a cut corner
        r = b.roof
        self.assertEqual(w.get(up.x0 + 4, r.ridge_y, up.z0).name, 'stone_bricks')   # the parapet round the top
        self.assertEqual(w.get(up.x0 + 4, r.ridge_y, up.z0 + 4).name, 'stone_brick_slab')
        self.assertEqual(w.get(up.x0 + 4, r.ridge_y + 1, up.z0).name, 'stone_bricks')   # a merlon mid-face
        self.assertIsNone(w.get(up.x0 + 3, r.ridge_y + 1, up.z0))


class Step89WindingStairs(unittest.TestCase):
    def test_round_and_round_inside_the_wall(self):
        b = compile_file(os.path.join(STEPS, 'step89_winding_stairs.mason.yaml'))
        x, st, w = b.box, b.stairs, b.world
        self.assertTrue(st.winding)
        self.assertEqual(st.way, 'winding round the walls')
        self.assertEqual(b.ladder, [])
        dx, dy, dz = b.door.cells[0]
        first = next(c for c in st.cells if c[1] >= x.base)
        self.assertEqual(first, (dx + 1, x.base, dz + 1))                 # beside the front door, going right
        self.assertEqual(w.get(*first).name, 'stone_brick_stairs')
        top = x.storey_base(2)
        self.assertEqual(max(y for _, y, _ in st.cells), top - 2)           # the last stair under the top floor
        for cx, cy, cz in st.cells:                                         # no floor over a stair, a storey up
            for yy in range(cy + 1, cy + 1 + x.height):
                got = w.get(cx, yy, cz)
                self.assertFalse(got and got.name == 'spruce_planks', (cx, cy, cz, yy))

    def test_a_flat_landing_where_it_turns(self):
        b = compile_file(os.path.join(STEPS, 'step89_winding_stairs.mason.yaml'))
        names = [b.world.get(*c).name for c in b.stairs.cells if c[1] >= b.box.base]
        self.assertIn('stone_bricks', names)
        self.assertEqual((names.count('stone_brick_stairs'), names.count('stone_bricks')), (8, 8))   # 4 up to each floor, landings on the slants

    def test_in_a_square_box_too_and_errors(self):
        b = compile_text('box: 7 wide, 7 deep, 4 tall\nstoreys: 2\ndoor: front\nstairs: oak, winding\n')
        self.assertEqual(b.stairs.way, 'winding round the walls')
        for text, msg in (('box: 4 wide, 4 deep, 4 tall\nstoreys: 2\nstairs: oak, winding\n', 'a lap round this room'),
                          ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nstairs: oak, winding, turning\n', "keep 'winding'"),
                          ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nstairs: oak, helical\n', "'winding'")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep89(unittest.TestCase):
    def test_round_a_newel(self):
        b = compile_file(os.path.join(STEPS, 'step89b_round_a_newel.mason.yaml'))
        x, st, w = b.box, b.stairs, b.world
        self.assertTrue(st.newel)
        cx, cz = st.newel_at
        self.assertEqual((cx, cz), (x.x0 + 4, x.z0 + 4))
        for y in range(x.base, x.storey_base(2)):
            self.assertEqual(w.get(cx, y, cz).name, 'stone_bricks', y)       # the newel up to the top floor
        self.assertTrue(all(max(abs(c[0] - cx), abs(c[2] - cz)) == 1 for c in st.cells))
        treads = [c for c in st.cells if w.get(*c).name == 'stone_brick_stairs']
        self.assertEqual(len({c[1] for c in treads}), len(treads))           # one stair a row: 4 a lap
        self.assertEqual(compile_text('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nstairs: oak, spiral\n').stairs.newel, True)

    def test_errors(self):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 8 wide, 8 deep, 4 tall\nstoreys: 2\nstairs: oak, winding round a newel\n')
        self.assertIn('middle block', str(cm.exception))


class Step90TopStoreyOfItsOwn(unittest.TestCase):
    def test_the_top_storey_6_tall(self):
        b = compile_file(os.path.join(STEPS, 'step90_top_storey_of_its_own.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual((x.height, x.last), (4, 6))
        self.assertEqual([x.height_of(i) for i in range(3)], [4, 4, 6])
        self.assertEqual(x.top, x.storey_base(2) + 5)
        self.assertEqual(w.get(x.x0 + 4, x.top, x.z0).name, 'stone_bricks')
        self.assertEqual(b.roof.ridge_y, 27)                              # step 89's 25, two rows up

    def test_said_other_ways_and_errors(self):
        b = compile_text('box: 7 wide, 7 deep, 4 tall, top storey 6 tall\nstoreys: 2\nroof: flat, oak\n')
        self.assertEqual(b.box.last, 6)
        for text, msg in (('box: 7 wide, 7 deep, 4 tall, 6 tall at the top\nroof: flat, oak\n', 'the only one'),
                          ('box: 7 wide, 7 deep, 4 tall, 6 tall at the top, 2 tall upstairs\nstoreys: 2\n', 'half storey')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep90(unittest.TestCase):
    """Winding stairs up to the roof, through a storey set back."""
    def test_up_through_the_deck(self):
        b = compile_file(os.path.join(STEPS, 'step90b_stairs_up_to_the_roof.mason.yaml'))
        x, s, w = b.box, b.stairs, b.world
        self.assertTrue(s.to_roof and s.newel)
        self.assertEqual(max(y for _, y, _ in s.cells), x.top - 1)          # a stair under the deck's row
        hole = [c for c in s.opened if c[1] == x.top]
        self.assertTrue(hole)
        for c in hole:                                                    # open to the sky over it
            self.assertTrue(all(w.get(c[0], y, c[2]) is None for y in range(x.top, x.top + 3)))
        cx, cz = s.newel_at
        self.assertIsNotNone(w.get(cx, x.top, cz))                        # the newel's top in the deck
        top = x.storey_box(2)                                            # round the tier set back, inside it
        self.assertTrue(all(top.x0 < cx_ < top.x1 for cx_, y, _ in s.cells if y >= x.storey_base(2) - 1))

    def test_errors(self):
        house = 'box: 7 wide, 7 deep, 4 tall\nplan: round\nstoreys: 2\nfloor: oak, stone under the roof\n'
        for text, msg in ((house + 'stairs: oak, to the roof\nroof: flat, oak\n', 'only winding'),
                          (house + 'stairs: winding, oak, to the roof\nroof: spire, oak\n', "flat roof's deck"),
                          ('box: 7 wide, 7 deep, 4 tall\nplan: round\nstoreys: 2\n'
                           'stairs: winding, oak, to the roof\nroof: flat, oak\n', 'under the roof'),
                          ('box: 9 wide, 9 deep, 4 tall\nstoreys: 3, set back 1 every 2 storeys\n'
                           'stairs: oak\nroof: flat, oak\n', 'set back')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class Step91WallRun(unittest.TestCase):
    """A building that is a wall: solid, a walk on top, towers at its ends."""
    def test_a_solid_wall_with_a_walk(self):
        b = compile_file(os.path.join(STEPS, 'step91_wall_run.mason.yaml'))
        x, w, r = b.box, b.world, b.run
        self.assertEqual((r.width, r.depth, r.height, r.thick, r.ring), (24, 4, 6, 4, False))
        self.assertIsNone(b.roof)
        mid = x.x0 + 12
        self.assertEqual([w.get(mid, y, x.z0 + 1).name for y in range(6)], ['stone_bricks'] * 6)   # solid
        self.assertEqual(w.get(mid, 0, x.z0).name, 'cobblestone')           # the foot on the field face
        self.assertEqual(w.get(mid, 0, x.z1).name, 'stone_bricks')          # not inside
        self.assertEqual(w.get(mid, 6, x.z0).name, 'stone_bricks')          # the parapet
        self.assertIsNone(w.get(mid, 6, x.z0 + 1))                          # the walk
        self.assertEqual(w.get(mid, 6, x.z1).name, 'stone_brick_wall')      # the rail
        merlons = [w.get(xx, 7, x.z0) is not None for xx in range(x.x0 + 5, x.x1 - 4)]
        self.assertTrue(any(merlons) and not all(merlons))

    def test_towers_at_both_ends(self):
        b = compile_file(os.path.join(STEPS, 'step91_wall_run.mason.yaml'))
        x, w = b.box, b.world
        (left, t), (right, _) = b.towers
        self.assertEqual((left.x0, left.z0, left.width, left.depth), (x.x0, x.z0 - 1, 5, 5))
        self.assertEqual(right.x1, x.x1)
        self.assertEqual(left.top, 11)
        self.assertIsNone(w.get(left.x0 + 2, 1, left.z0 + 2))                # hollow
        self.assertEqual(w.get(left.x0 + 2, 5, left.z0 + 2).name, 'spruce_planks')   # its floor, 2 thick
        self.assertEqual(w.get(left.x0 + 2, 4, left.z0 + 2).name, 'stone_bricks')
        for y in (6, 7, 8):                                                 # the walk goes through by a doorway
            self.assertIsNone(w.get(left.x1, y, x.z0 + 1), y)
        self.assertIsNotNone(w.get(left.x1, 9, x.z0 + 1))
        self.assertIsNotNone(w.get(left.x0, 6, x.z0 + 1))                   # not out the far side

    def test_said_other_ways_and_errors(self):
        a = compile_text('wall run: 10 long, 3 thick, 4 high\nwalk: crenellated parapet, railed with spruce fence\n')
        self.assertEqual(a.walk.rail, 'spruce_fence')
        self.assertTrue(a.walk.parapet and a.walk.crenellated)
        for text, msg in (('wall run: 10 long, 3 thick\n', 'how tall'),
                          ('wall run: 10 long, 10 wide, 3 thick, 4 tall\n', 'straight'),
                          ('wall run: 10 long, 3 thick, 4 tall\nroof: flat, oak\n', 'has no roof'),
                          ('wall run: 10 long, 3 thick, 4 tall\nbox: 5 wide, 5 deep, 4 tall\n', 'not both'),
                          ('wall run: 10 long, 3 thick, 4 tall\nwalk: moat\n', 'not part of a walk'),
                          ('wall run: 10 long, 3 thick, 4 tall\ntower: front left, 3 wide, 2 storeys\n', 'ends, not corners'),
                          ('wall run: 10 long, 3 thick, 4 tall\ntower: both ends, 3 wide, 1 storey\n', 'rises above'),
                          ('box: 7 wide, 7 deep, 4 tall\ntower: left, 3 wide, 3 storeys\n', 'which corner'),
                          ('wall run: 10 long, 3 thick, 4 tall\ntower: both ends, 3 wide, 2 storeys, standing 1 out, '
                           '2 out at the front\n', 'field face only'),
                          ('box: 9 wide, 9 deep, 4 tall\ntower: front left, 3 wide, 3 storeys\n'
                           'tower: back right, 3 wide, 3 storeys\n', 'one tower line')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep91(unittest.TestCase):
    """The wall round a square, towers at its corners and in its sides' middles."""
    def test_a_ring_round_a_yard(self):
        b = compile_file(os.path.join(STEPS, 'step91b_round_a_square.mason.yaml'))
        x, w, r = b.box, b.world, b.run
        self.assertTrue(r.ring)
        self.assertIsNotNone(w.get(x.x0 + 12, 3, x.z0 + 3))                 # the wall, 4 thick
        self.assertEqual(w.get(x.x0 + 12, -1, x.z0 + 4).name, 'grass_block')   # the yard inside
        self.assertIsNone(w.get(x.x0 + 12, 0, x.z0 + 4))
        self.assertEqual(w.get(x.x0 + 12, 6, x.z1).name, 'stone_bricks')    # the parapet on the back's outside
        self.assertEqual(w.get(x.x0 + 12, 6, x.z1 - 3).name, 'stone_brick_wall')   # its rail inside

    def test_corner_and_side_towers(self):
        b = compile_file(os.path.join(STEPS, 'step91b_round_a_square.mason.yaml'))
        x = b.box
        boxes = [(t.x0, t.z0, t.width, t.depth) for t, _ in b.towers]
        self.assertEqual(len(boxes), 6)
        self.assertIn((x.x0 - 2, x.z0 - 2, 6, 6), boxes)                    # front left, standing 2 out
        self.assertIn((x.x0 - 2, x.z0 + 10, 6, 4), boxes)                   # the left side's middle, to the inner face
        self.assertIn((x.x1 - 3, x.z0 + 10, 6, 4), boxes)
        self.assertEqual(set(b.said), {'site', 'wall run', 'walls', 'floor', 'walk', 'tower', 'tower 2'})


class Step92GatePassage(unittest.TestCase):
    """A way through a wall run, arched, with a portcullis."""
    def test_through_the_wall(self):
        b = compile_file(os.path.join(STEPS, 'step92_gate_passage.mason.yaml'))
        x, w, p = b.box, b.world, b.passage
        xs = sorted({c[0] for c in p.cells})
        self.assertEqual(xs, [x.x0 + 10, x.x0 + 11, x.x0 + 12, x.x0 + 13])   # in the middle, 4 wide
        for z in range(x.z0, x.z1 + 1):
            self.assertIsNone(w.get(xs[1], 0, z))
            self.assertIsNotNone(w.get(xs[1], 4, z))                        # the wall over it, the walk on top
        self.assertEqual(w.get(xs[0], 3, x.z0).name, 'stone_brick_stairs')   # the arch's corners, both faces
        self.assertEqual(w.get(xs[-1], 3, x.z1).name, 'stone_brick_stairs')
        self.assertEqual(w.get(xs[1], 3, x.z0 + 1).name, 'iron_bars')       # the portcullis, a block in
        self.assertIsNone(w.get(xs[1], 3, x.z0))

    def test_said_other_ways_and_errors(self):
        a = compile_text('wall run: 12 long, 3 thick, 5 tall\ngateway: 2 wide, 3 high, 2 left of the middle\n')
        self.assertEqual(sorted({c[0] for c in a.passage.cells})[0], a.box.x0 + 3)
        for text, msg in (('wall run: 12 long, 3 thick, 5 tall\npassage: 4 wide\n', 'how wide and how tall'),
                          ('wall run: 12 long, 3 thick, 5 tall\npassage: 4 wide, 5 tall\n', 'at most 4 tall'),
                          ('wall run: 12 long, 3 thick, 5 tall\npassage: 12 wide, 3 tall\n', 'runs off its wall'),
                          ('wall run: 12 long, 3 thick, 5 tall\npassage: 4 wide, 3 tall, back\n', 'through the front'),
                          ('box: 9 wide, 5 deep, 4 tall\ndoor: front\npassage: 3 wide, 3 tall\n', 'leave out the front door'),
                          ('wall run: 12 long, 3 thick, 5 tall\npassage: 4 wide, 3 tall, moat\n', 'not part of a passage')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep92(unittest.TestCase):
    """A passage through a box: its front and back walls opened, the gate hall between."""
    def test_through_a_box(self):
        b = compile_file(os.path.join(STEPS, 'step92b_through_a_box.mason.yaml'))
        x, w, p = b.box, b.world, b.passage
        xs = sorted({c[0] for c in p.cells})
        self.assertEqual(xs, list(range(x.x0 + 4, x.x0 + 8)))
        for z in (x.z0, x.z1):
            self.assertIsNone(w.get(xs[1], 0, z))
        self.assertEqual(w.get(xs[1], 4, x.z0 + 2).name, 'stone_bricks')    # the floor over the gate hall
        for wx, wy, wz in b.windows.cells:                                  # no window by it below
            self.assertFalse(wy < x.storey_base(1) and wz == x.z0 and xs[0] - 1 <= wx <= xs[-1] + 1)

    def test_a_ring_passage_on_any_side(self):
        b = compile_text('site: 2x2 chunks\nwall run: 20 wide, 20 deep, 3 thick, 5 tall\npassage: 2 wide, 3 tall, left\n')
        self.assertEqual({c[0] for c in b.passage.cells}, {b.box.x0, b.box.x0 + 1, b.box.x0 + 2})

    def test_front_torches_go_on_the_field_face_of_any_side(self):
        b = compile_text('site: 2x2 chunks\nwall run: 20 wide, 20 deep, 3 thick, 5 tall\n'
                         'passage: 2 wide, 3 tall, right, torches either side in front\n')
        torches = [p for p, blk in b.world.items() if blk.name == 'torch']
        self.assertEqual({x for x, y, z in torches}, {b.box.x1 + 1})          # outside the right wall


class Step93Buttresses(unittest.TestCase):
    """Stepped buttresses along a wall run's field face."""
    def test_along_the_field_face(self):
        b = compile_file(os.path.join(STEPS, 'step93_buttresses.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual((x.buttresses, x.buttress_every), ('stone_bricks', 6))
        bx = x.x0 + 6
        self.assertEqual(w.get(bx, 0, x.z0 - 1).name, 'cobblestone')        # its foot
        self.assertEqual(w.get(bx, 3, x.z0 - 1).name, 'stone_bricks')       # a block out to the row under the top
        self.assertEqual(w.get(bx, 5, x.z0 - 1).name, 'stone_brick_stairs')  # the corbel over it
        self.assertEqual(w.get(bx, 1, x.z0 - 2).name, 'stone_brick_stairs')  # 2 out at its foot, capped
        self.assertIsNone(w.get(bx, 2, x.z0 - 2))
        self.assertIsNone(w.get(bx + 1, 1, x.z0 - 1))                       # 1 wide
        self.assertIsNone(w.get(x.x0 + 12, 1, x.z0 - 1))                     # none in front of the passage

    def test_errors(self):
        for text, msg in (('box: 9 wide, 5 deep, 4 tall\nwalls: stone bricks, buttresses\n', 'how far apart'),
                          ('box: 9 wide, 9 deep, 4 tall\nplan: round\nwalls: buttresses every 3\nroof: flat, oak\n',
                           "square box"),):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep93(unittest.TestCase):
    """Buttresses along a box's walls, where the wall is whole."""
    def test_on_a_box(self):
        b = compile_file(os.path.join(STEPS, 'step93b_buttresses_on_a_box.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual(w.get(x.x0 + 3, 2, x.z0 - 1).name, 'stone_bricks')   # beside the door
        self.assertEqual(w.get(x.x0 + 3, x.top - 1, x.z0 - 1).name, 'stone_brick_stairs')
        for wx, wy, wz in b.windows.cells:                                  # none in front of a window
            out = {x.z0: (0, -1), x.z1: (0, 1)}.get(wz) or ((-1, 0) if wx == x.x0 else (1, 0))
            self.assertIsNone(w.get(wx + out[0], wy, wz + out[1]))
        plain = compile_text('box: 10 wide, 7 deep, 5 tall\nwalls: stone bricks\n')
        self.assertEqual(plain.box.buttresses, '')


class Step94BatteredFoot(unittest.TestCase):
    """A battered foot a block out round a box's walls."""
    def test_round_the_box(self):
        b = compile_file(os.path.join(STEPS, 'step94_battered_foot.mason.yaml'))
        x, w = b.box, b.world
        self.assertEqual(x.batter, 2)
        self.assertEqual(w.get(x.x0, 0, x.z0 - 1).name, 'cobblestone')      # a full row
        top = w.get(x.x0, 1, x.z0 - 1)
        self.assertEqual((top.name, top.props), ('cobblestone_stairs', {'facing': '+z', 'half': 'bottom'}))
        self.assertEqual(w.get(x.x1 + 1, 1, x.z0 + 2).props['facing'], '-x')  # its back to the right wall
        self.assertIsNone(w.get(x.x0, 2, x.z0 - 1))
        for dx, _, dz in b.door.cells:                                      # none in front of the door
            self.assertIsNone(w.get(dx, 0, dz - 1))

    def test_reading(self):
        from blockrender.mason.walls import read_walls
        for text, rows in (('battered', 2), ('battered 3 high', 3), ('a battered foot 1 high', 1),
                           ('with a battered plinth', 2), ('stone bricks, batter 2 high', 2)):
            self.assertEqual(read_walls('t', 1, text)[11], rows, text)
        self.assertIsNone(read_walls('t', 1, 'stone bricks')[11])

    def test_errors(self):
        for text, msg in (('box: 9 wide, 5 deep, 4 tall\nwalls: battered, battered 3 high\n', 'once'),
                          ('box: 9 wide, 9 deep, 4 tall\nplan: round\nwalls: battered\nroof: flat, oak\n',
                           'square box'),
                          ('box: 9 wide, 5 deep, 4 tall\nfoundation: sunk, 1 deep\nwalls: battered\n', 'on the ground'),
                          ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\ntower: front left, 3 wide, 3 storeys, '
                           'battered\n', "tower's foot")):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep94(unittest.TestCase):
    """A battered field face, clear of the towers and the passage, and towers ringed by a stair."""
    def test_field_face_and_towers(self):
        b = compile_file(os.path.join(STEPS, 'step94b_battered_wall_and_towers.mason.yaml'))
        x, w = b.box, b.world
        (left, tw), (right, _) = b.towers
        self.assertEqual(tw.batter, 1)
        z = x.z0 - 1
        self.assertIsNone(w.get(left.x1 + 1, 1, z))                         # a block clear of the tower
        self.assertEqual(w.get(left.x1 + 3, 1, z).name, 'cobblestone_stairs')
        self.assertEqual(w.get(left.x1 + 3, 0, z).name, 'cobblestone')
        for px, pz in b.passage.cells:                                      # none in front of the passage
            if pz == x.z0:
                self.assertIsNone(w.get(px, 0, z))
        ring = w.get(left.x0 - 1, 0, left.z0 + 2)                           # the tower's ring: its stair alone
        self.assertEqual((ring.name, ring.props['facing']), ('cobblestone_stairs', '+x'))
        self.assertIsNone(w.get(left.x0 - 1, 1, left.z0 + 2))


class Step95Bridge(unittest.TestCase):
    """A bridge: a deck on a solid body with arches through it."""
    def test_on_arches(self):
        b = compile_file(os.path.join(STEPS, 'step95_bridge_on_arches.mason.yaml'))
        x, w, a = b.box, b.world, b.arches
        self.assertEqual((x.width, x.depth, x.height), (41, 5, 7))
        self.assertEqual(a.spans, [(x.x0 + 4, x.x0 + 12), (x.x0 + 16, x.x0 + 24), (x.x0 + 28, x.x0 + 36)])
        self.assertEqual(w.get(x.x0 + 3, 6, x.z0 + 2).name, 'smooth_stone')     # the deck's row
        self.assertEqual(w.get(x.x0 + 3, 2, x.z0 + 2).name, 'stone_bricks')     # a solid end
        mid = x.x0 + 8
        self.assertIsNone(w.get(mid, 3, x.z0 + 2))                              # open to its crown, 3 under the walk
        self.assertEqual(w.get(mid, 4, x.z0).name, 'polished_diorite')          # its ring on the face
        self.assertEqual(w.get(mid, 4, x.z0 + 2).name, 'stone_bricks')
        st = w.get(x.x0 + 4, 2, x.z0 + 2)                                       # a step of the soffit
        self.assertEqual((st.name, st.props), ('stone_brick_stairs', {'facing': '-x', 'half': 'top'}))
        self.assertEqual(w.get(x.x0, 7, x.z0).name, 'stone_brick_wall')          # the rail on both edges
        self.assertEqual(w.get(x.x0, 7, x.z1).name, 'stone_brick_wall')

    def test_arch_top(self):
        from blockrender.mason.bridge import arch_top
        self.assertEqual([arch_top(17, 4, i) for i in range(9)], [1, 2, 3, 4, 4, 4, 4, 4, 4])
        self.assertEqual([arch_top(17, 4, i) for i in range(17)], [arch_top(17, 4, 16 - i) for i in range(17)])

    def test_errors(self):
        for text, msg in (('site: 2x1 chunks\nbridge: 20 long, 5 wide, 6 high\n', 'what carries'),
                          ('site: 2x1 chunks\nbridge: 20 long, 5 wide, 6 high\narches: 2, 12 wide\n', 'at least'),
                          ('site: 2x1 chunks\nbridge: 20 long, 5 wide, 6 high\narches: 1, 9 wide\npiers: 1\n', 'keep one'),
                          ('site: 2x1 chunks\nbridge: 20 long, 5 wide, 6 high\narches: 1, 9 wide\nroof: gable, oak\n', 'no roof'),
                          ('box: 9 wide, 5 deep, 4 tall\npiers: 2\n', "'bridge:' line"),
                          ('bridge: 20 long, 5 wide\n', 'how high')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep95(unittest.TestCase):
    """A covered bridge: piers, and a building open on posts standing on the deck."""
    def test_on_piers_covered(self):
        b = compile_file(os.path.join(STEPS, 'step95b_covered_bridge_on_piers.mason.yaml'))
        x, w, p = b.box, b.world, b.piers
        self.assertEqual(p.spans, [(x.x0 + 10, x.x0 + 12), (x.x0 + 20, x.x0 + 22)])   # bays of 7, ends 3
        self.assertEqual(p.ends, [(x.x0, x.x0 + 2), (x.x1 - 2, x.x1)])
        self.assertIsNone(w.get(x.x0 + 6, 1, x.z0 + 2))                        # a bay, open under the deck
        self.assertEqual(w.get(x.x0 + 11, 0, x.z0).name, 'cobblestone')         # a pier's foot
        self.assertEqual(w.get(x.x0 + 11, 2, x.z0 + 2).name, 'stone_bricks')
        cover = b.others['cover']
        self.assertEqual((cover.box.x0, cover.box.z0, cover.box.base), (x.x0, x.z0, 4))
        self.assertEqual(w.get(x.x0 + 4, 5, x.z0).name, 'stripped_spruce_log')   # a post every 4
        self.assertEqual(w.get(x.x0 + 2, 4, x.z0).name, 'spruce_fence')          # the rail between
        self.assertEqual(w.get(x.x0 + 2, 7, x.z0).name, 'dark_oak_log')          # the beam

    def test_piers_apart(self):
        b = compile_text('site: 2x1 chunks\nbridge: 30 long, 5 wide, 4 high\npiers: 1, 2 thick, 10 apart\n')
        x = b.box
        self.assertEqual(b.piers.spans, [(x.x0 + 14, x.x0 + 15)])
        self.assertEqual(b.piers.ends, [(x.x0, x.x0 + 3), (x.x1 - 3, x.x1)])


class Step96CropPlots(unittest.TestCase):
    """A yard on its own, with crop plots in pairs round water."""
    def test_the_strip(self):
        b = compile_file(os.path.join(STEPS, 'step96_crop_plots.mason.yaml'))
        w, p = b.world, b.plots
        self.assertEqual(len(p.cells), 8)
        self.assertEqual(sorted({x for x, _ in p.water}), [5, 10, 16, 21])          # a channel in each pair
        self.assertEqual(sorted({x for x, _ in p.paths}), [13])                     # after the fourth plot
        self.assertEqual((w.get(3, -1, 4).name, w.get(3, 2, 4).name), ('sand', 'sugar_cane'))   # 3 tall
        self.assertIsNone(w.get(3, 3, 4))
        self.assertEqual((w.get(8, -1, 4).name, w.get(8, 0, 4).name), ('farmland', 'wheat'))
        self.assertEqual(w.get(6, 0, 4).name, 'cactus')                             # every other block
        self.assertIsNone(w.get(7, 0, 4))
        self.assertEqual(w.get(22, -1, 9).name, 'soul_sand')
        self.assertEqual(b.yard.gap, [(15, 1), (16, 1)])
        self.assertEqual(w.get(15, 0, 1).name, 'oak_fence_gate')

    def test_errors(self):
        for text, msg in (('yard: grass\nplots: 2 wide, 4 deep\n', 'crop'),
                          ('yard: grass\nplots: 2 wide, wheat\n', 'how wide and deep'),
                          ('yard: grass\nplots: 2 wide, 4 deep, a path every 3 plots, wheat\n', 'even'),
                          ('yard: grass, path to the door\nplots: 2 wide, 4 deep, wheat\n', "'paths:'"),
                          ('yard: grass\nplots: 2 wide, 4 deep, 15 from left, wheat, oats\n', "oats"),
                          ('yard: grass\nplots: 2 wide, 4 deep, 14 from left, wheat, carrots\n', 'off the site'),
                          ('box: 7 wide, 5 deep, 4 tall\nplots: 2 wide, 4 deep, 5 from left, 6 from front, wheat\n',
                           'run into')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep96(unittest.TestCase):
    """Fenced pens one behind the other, and paths, in a yard."""
    def test_pens(self):
        b = compile_file(os.path.join(STEPS, 'step96b_pens.mason.yaml'))
        w, pe = b.world, b.pens
        self.assertEqual(pe.boxes, [(5, 11, 6, 9), (5, 11, 11, 15), (5, 11, 17, 22)])   # sharing a fence row
        self.assertEqual(pe.gate_cells, [(4, 6), (4, 11), (4, 17)])
        self.assertEqual(w.get(4, 0, 11).name, 'oak_fence_gate')
        self.assertEqual(w.get(8, 0, 10).name, 'oak_fence')                          # the shared row
        self.assertEqual(w.get(8, -1, 8).name, 'grass_block')
        self.assertEqual(w.get(2, -1, 20).name, 'dirt_path')                         # the path down the left
        pen = compile_text('yard: grass\npens: 3 wide, 2 deep, 4 from left, 4 from front, gates at the front\n').pens
        self.assertEqual(pen.gate_cells, [(6, 4)])


class Step97Paths(unittest.TestCase):
    """Straight paths with edge rows and lantern posts."""
    def test_crossing(self):
        b = compile_file(os.path.join(STEPS, 'step97_paths.mason.yaml'))
        w, pa = b.world, b.paths
        self.assertEqual(w.get(5, -1, 16).name, 'polished_andesite')                # the walk
        self.assertEqual(w.get(5, -1, 14).name, 'stone_bricks')                     # an edge row
        self.assertEqual(w.get(16, -1, 14).name, 'polished_andesite')               # the crossing, all walk
        self.assertEqual((w.get(10, 0, 14).name, w.get(10, 2, 14).name), ('stone_brick_wall', 'lantern'))
        self.assertEqual(w.get(10, 0, 18).name, 'stone_brick_wall')                 # its pair across
        self.assertFalse([c for c in pa.lanterns if 13 <= c[0] <= 19 and 13 <= c[1] <= 19])   # none at the crossing
        self.assertTrue(all(x % 10 == 0 or z % 10 == 0 for x, z in pa.lanterns))

    def test_errors(self):
        for text, msg in (('paths: 3 wide\n', 'where each runs'), ('paths: across 3 from front\n', 'how wide'),
                          ('paths: 3 wide, across 3 from front, lantern posts every 1\n', 'at least 2')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class Step98SetBackBySide(unittest.TestCase):
    """Tiers set back by side, each storey its own height."""
    def test_tiers(self):
        b = compile_file(os.path.join(STEPS, 'step98_set_back_by_side.mason.yaml'))
        x = b.box
        self.assertEqual(x.heights, (5, 4, 4))
        self.assertEqual(x.setback_sides, {'left': (4, 3), 'right': (4, 3), 'front': (1,)})
        boxes = [x.storey_box(i) for i in range(3)]
        self.assertEqual([(s.x0 - x.x0, x.x1 - s.x1, s.z0 - x.z0, x.z1 - s.z1) for s in boxes],
                         [(0, 0, 0, 0), (4, 4, 1, 0), (7, 7, 2, 0)])
        self.assertEqual([x.storey_base(i) for i in range(3)], [0, 7, 13])
        w = b.world
        self.assertEqual(w.get(x.x0, 7, x.z0 + 5).name, 'stone_bricks')         # a terrace's parapet

    def test_errors(self):
        for text, msg in (('box: 9 wide, 9 deep, 4 and 3 tall\nstoreys: 3\n', 'one height for each'),
                          ('box: 9 wide, 9 deep, 4, 3 tall, 2 tall upstairs\nstoreys: 2\n', 'in turn'),
                          ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2, set back 0 at the sides\n', 'no set-back'),
                          ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2, set back 1 at the left, 2 at the left\n',
                           'twice')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep98(unittest.TestCase):
    """Outside stairs up the sides of a tier, from terrace to terrace."""
    def test_outside(self):
        b = compile_file(os.path.join(STEPS, 'step98b_outside_stairs.mason.yaml'))
        x, w, st = b.box, b.world, b.stairs
        self.assertEqual(st.outside, ('left', 'right'))
        up = x.storey_box(1)
        treads = [c for c in st.cells if c[0] == up.x0 - 1 and w.get(*c).name == 'stone_brick_stairs']
        self.assertEqual([(y, z) for _, y, z in treads], [(7 + k, up.z0 + 7 - k) for k in range(6)])
        self.assertEqual(w.get(up.x0 - 1, 7, up.z0 + 2).name, 'stone_bricks')      # solid under
        self.assertEqual(w.get(up.x0 - 1, 12, up.z0 + 1).name, 'stone_bricks')     # the landing
        self.assertIsNone(w.get(up.x0, 13, up.z0 + 1))                             # the parapet open
        self.assertEqual(w.get(up.x0, 7, up.z0 + 1).name, 'oak_door')              # a door under it
        self.assertFalse(b.ladder == [])                                           # the ladder inside stays

    def test_errors(self):
        for text, msg in (('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nstairs: oak, outside\n', 'terrace'),
                          ('site: 2x1 chunks\nbox: 20 wide, 8 deep, 4 tall\nstoreys: 3, set back 1 at the sides\nstairs: oak, outside\n',
                           'no terrace'),
                          ('site: 2x1 chunks\nbox: 20 wide, 6 deep, 4 tall\nstoreys: 3, set back 3 at the sides\nstairs: oak, outside\n',
                           'deeper'),
                          ('site: 2x1 chunks\nbox: 20 wide, 8 deep, 4 tall\nstoreys: 3, set back 3 at the sides\n'
                           'stairs: oak, outside, turning\n', 'straight')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class Step99TowersOutBySide(unittest.TestCase):
    """Towers standing out of each wall by its own amount."""
    def test_towers(self):
        b = compile_file(os.path.join(STEPS, 'step99_towers_out_by_side.mason.yaml'))
        x, t = b.box, b.tower
        self.assertEqual(t.out_at, {'front': 2})
        fl = next(tb for tb in t.boxes if tb.x0 < x.x0 and tb.z0 < x.z0)
        br = next(tb for tb in t.boxes if tb.x1 > x.x1 and tb.z1 > x.z1)
        self.assertEqual((x.x0 - fl.x0, x.z0 - fl.z0), (1, 2))                      # 1 out of the side, 2 of the front
        self.assertEqual((br.x1 - x.x1, br.z1 - x.z1), (1, 1))
        self.assertEqual(b.world.get(fl.x0, fl.top, fl.z0).name, 'stone_bricks')

    def test_flush(self):
        b = compile_text('site: 2x1 chunks\nbox: 20 wide, 9 deep, 4 tall\nroof: flat, oak\n'
                         'tower: front left and front right, 4 wide, 2 storeys, standing 2 out, flush at the sides\n')
        tb = b.tower.boxes[0]
        self.assertEqual((tb.x0, tb.z0), (b.box.x0, b.box.z0 - 2))

    def test_errors(self):
        for text, msg in (('box: 9 wide, 9 deep, 4 tall\ntower: every corner, 3 wide, 2 storeys, 2 out at the front\n',
                           "'standing out'"),
                          ('box: 9 wide, 9 deep, 4 tall\ntower: every corner, 3 wide, 2 storeys, standing out, '
                           '2 out at the front, 1 out at the front\n', 'twice')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep99(unittest.TestCase):
    """A colonnade of six columns, and an attic set back at the sides."""
    def test_colonnade_and_attic(self):
        b = compile_file(os.path.join(STEPS, 'step99b_colonnade_and_attic.mason.yaml'))
        x, p, w = b.box, b.patio, b.world
        self.assertEqual([c for c, _ in p.posts], [8, 11, 14, 17, 20, 23])           # even, the door's opening between
        self.assertEqual(w.get(14, 0, p.z0).name, 'polished_diorite')
        attic = x.storey_box(2)
        self.assertEqual((attic.x0 - x.x0, x.x1 - attic.x1, attic.z0, attic.z1), (8, 8, x.z0, x.z1))
        self.assertEqual(p.roof_y[0], x.storey_base(2) - 2)                          # level with the floor under the attic

    def test_errors(self):
        for text, msg in (('box: 9 wide, 5 deep, 4 tall\npatio: front, 2 deep, roofed flat, 6 oak columns\n', 'fewer'),
                          ('box: 9 wide, 5 deep, 4 tall\npatio: left, 2 deep, roofed, 3 posts\n', 'at the front')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class Step100PathBendsAndClimbs(unittest.TestCase):
    """A path laid leg by leg: a 45 degree bend, a climb and a descent."""
    def test_route(self):
        b = compile_file(os.path.join(STEPS, 'step100_path_bends_and_climbs.mason.yaml'))
        pa, w = b.paths, b.world
        r = pa.routes[0]
        self.assertEqual([leg[0] for leg in r.legs][:2], ['right', 'front right'])
        self.assertEqual(r.cells[4:8], [(8, 24), (9, 24), (9, 23), (10, 23)])           # the 45: a staircase
        lv = dict(zip(r.cells, r.levels))
        self.assertEqual([lv[(x, 18)] for x in range(18, 32)], [0, 1, 1, 2, 2, 3, 3, 3, 3, 2, 2, 1, 1, 0])
        self.assertEqual(pa.steps[(18, 18)], 'slab')
        self.assertEqual(w.get(18, 0, 18).name, 'polished_andesite_slab')
        self.assertEqual((w.get(21, 0, 18).name, w.get(21, 1, 18).name), ('dirt', 'polished_andesite'))
        self.assertEqual(w.get(21, 1, 16).name, 'stone_bricks')                          # the edge row, up there
        self.assertEqual(w.get(20, 1, 16).name, 'stone_brick_wall')                       # a post on the slope
        self.assertEqual(w.get(20, 3, 16).name, 'lantern')

    def test_errors(self):
        for text, msg in (('paths: 5 wide, then 4 to the right\n', 'starts'),
                          ('paths: 5 wide, starting at 4 from left and 4 from front\n', 'which way'),
                          ('paths: 5 wide, starting at 4 from left and 4 from front, then 4 to the right, rising 5\n',
                           'at most 4'),
                          ('paths: 5 wide, rising 2\n', 'after one')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep100(unittest.TestCase):
    """A flight of stairs where a path climbs a block a block, and paths that meet."""
    def test_stairs_and_junctions(self):
        b = compile_file(os.path.join(STEPS, 'step100b_path_stairs_and_junctions.mason.yaml'))
        pa, w = b.paths, b.world
        self.assertEqual(w.get(20, 0, 21).name, 'polished_andesite_stairs')               # the first tread
        self.assertEqual(w.get(20, 0, 21).props['facing'], '+z')
        self.assertEqual(w.get(18, 5, 26).name, 'stone_brick_stairs')                    # the edge, the top tread
        self.assertEqual(pa.heights[(20, 26)], 6)
        self.assertNotIn((20, 21), [c for c, k in pa.steps.items() if k == 'slab'])
        for q in ((18, 12), (22, 12), (18, 16), (22, 16)):                               # the crossing's corners
            self.assertIn(q, pa.lanterns)
        for q in ((34, 16), (38, 16), (36, 12)):                                         # the tee's
            self.assertIn(q, pa.lanterns)


class Step101Fountain(unittest.TestCase):
    """A fountain in a paved yard."""
    def test_fountain(self):
        b = compile_file(os.path.join(STEPS, 'step101_fountain.mason.yaml'))
        f, w = b.yard_things[0], b.world
        self.assertEqual(len(f.water), 9)                                               # 3 x 3 inside the rim
        self.assertEqual((w.get(6, 0, 6).name, w.get(6, 1, 6).name), ('stone_bricks', 'polished_diorite_slab'))
        self.assertEqual((w.get(8, -1, 8).name, w.get(8, 0, 8).name), ('stone_bricks', 'water'))
        self.assertEqual(w.get(3, -1, 9).name, 'stone_bricks')                          # the paved yard

    def test_errors(self):
        for text, msg in (('yard: grass\nfountain: 4 wide, 4 deep\n', 'where it stands'),
                          ('yard: grass\nfountain: 2 wide, 4 deep, 3 from left, 3 from front\n', 'at least 3'),
                          ('yard: grass\npaths: 3 wide, across 4 from front\n'
                           'fountain: 4 wide, 4 deep, 3 from left, 3 from front\n', 'run into'),
                          ('box: 5 wide, 5 deep, 4 tall\nshed fountain: 3 wide, 3 deep, 1 from left, 1 from front\n',
                           'in the yard')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class RefinementAfterStep101(unittest.TestCase):
    """Yard stores and lantern posts, each line said more than once if need be."""
    def test_stores_and_posts(self):
        b = compile_file(os.path.join(STEPS, 'step101b_stores_and_lantern_posts.mason.yaml'))
        w = b.world
        first, second = [t for t in b.yard_things if hasattr(t, 'blocks')]
        self.assertEqual((w.get(2, 0, 11).name, w.get(3, 0, 11).name), ('barrel', 'hay_block'))   # in turn
        self.assertEqual(second.high, 2)
        self.assertEqual(w.get(12, 1, 7).name, 'barrel')
        posts = next(t for t in b.yard_things if hasattr(t, 'xs'))
        self.assertEqual(sorted(posts.cells), [(3, 5), (3, 13), (12, 5), (12, 13)])
        self.assertEqual((w.get(3, 1, 5).name, w.get(3, 2, 5).name), ('oak_fence', 'lantern'))

    def test_errors(self):
        for text, msg in (('yard: grass\nstores: 2 wide, 2 deep, 3 from left, 3 from front\n', 'what is stored'),
                          ('yard: grass\nlantern posts: at 3 from left\n', 'from the front')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_text(text)
            self.assertIn(msg, str(cm.exception))


class StepLabels(unittest.TestCase):
    """The pictures label the site, the box and what each step adds."""
    def test_a_step_labels_only_its_new_lines(self):
        from blockrender.mason import labels as ms
        path = os.path.join(STEPS, 'step32_front_gable.mason.yaml')
        b = compile_file(path)
        parent = compile_file(ms.parent_of(path))
        self.assertEqual(ms.new_lines(b, parent), {'roof'})
        words = {ms.label_word(b, lb) for lb in ms.only_new(b, ms.labels(b, 'iso'), {'roof'})}
        self.assertEqual(words - {''}, {'site', 'box', 'roof'})   # '': the roof's fact, split under it
        first = os.path.join(STEPS, 'step01_box.mason.yaml')
        self.assertIsNone(ms.parent_of(first))
        self.assertEqual(ms.new_lines(compile_file(first)), {'site', 'box', 'walls'})

    def steps(self):
        from blockrender.mason import labels as ms
        return ms

    def test_a_wall_may_have_no_windows(self):
        """The labels of a building whose windows are all in one wall that
        no view looks at head on (once: max() of nothing)."""
        ms = self.steps()
        b = compile_file(os.path.join(HERE, 'fixtures', 'mason', 'addition_back_windows.mason'))
        for view in ('iso', 'front', 'top'):
            ms.labels(b, view)
            ms._labels(b.others['addition'], view)
        ms.rear_labels(b)
        for wall in ('front', 'back'):
            h = compile_text(f'site: 1x1 chunks\nbox: 9 wide, 7 deep, 4 tall\nwindows: 1 at the {wall}\n')
            for view in ('iso', 'front', 'top'):
                said = [lb for lb in ms.labels(h, view) if lb.text.startswith('windows:')]
                self.assertEqual(len(said), 1 if wall == 'front' else 0, (wall, view))

    def test_a_label_points_only_at_what_the_view_shows(self):
        """A second building's label points at a part of it the view shows,
        not through the house: hidden, it moves to its other side or goes."""
        from blockrender import iso, ortho
        ms = self.steps()
        cases = [(os.path.join(HERE, 'fixtures', 'mason', 'addition_back_windows.mason'), 'addition'),
                 (os.path.join(STEPS, 'step66_fence_to_the_shed.mason.yaml'), 'shed'),
                 (os.path.join(STEPS, 'step62b_shared_wall.mason.yaml'), 'smokehouse')]
        for path, title in cases:
            b = compile_file(path)
            o, cells = b.others[title], ms.occluders(b, b.others[title])
            for view, cam in (('iso', iso('front-' + ms.iso_side(b))), ('front', ortho('front'))):
                for lb in ms.labels(b, view):
                    if lb.text.startswith(title + ' '):
                        at = lb.at if view == 'iso' or lb.side == 'right' else None
                        if at:                        # (on_edges moves a left label's point to a whole y)
                            self.assertTrue(ms.seen(at, cam, cells), (path, view, lb.text, lb.at))
        b = compile_file(cases[0][0])
        corners = [lb for lb in ms.labels(b, 'front') if lb.text.startswith('addition corners')]
        self.assertEqual([(lb.at[0], lb.side) for lb in corners], [(14.5, 'right')])   # the corner clear of the eaves
        sheds = [lb.text for lb in ms.labels(compile_file(cases[1][0]), 'front') if lb.text.startswith('shed ')]
        self.assertEqual(sheds, ['shed box: 5 wide, 3 deep, 3 tall'])   # its roof and walls behind the house


class Errors(unittest.TestCase):
    def check(self, text, *expect):
        with self.assertRaises(MasonError) as cm:
            compile_text(text, 'house.mason')
        for e in expect:
            self.assertIn(e, str(cm.exception))

    def test_unknown_word_names_file_and_line(self):
        self.check('site: 1x1 chunks\n\ncolour: red\n', 'house.mason:3:', "unknown word 'colour'")

    def test_unknown_block_suggests(self):
        self.check('site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nwalls: stone brik\n',
                   'house.mason:3:', "no block called 'stone brik'", 'stone bricks')

    def test_missing_box(self):
        self.check('site: 1x1 chunks\n', "needs a 'box:' line")

    def test_box_too_big(self):
        self.check('site: 1x1 chunks\nbox: 20 wide, 5 deep, 4 tall\nwalls: stone bricks\n',
                   'house.mason:2:', 'does not fit')

    def test_box_size_words(self):
        self.check('site: 1x1 chunks\nbox: 7 x 5\n', 'house.mason:2:', "'7 x 5' is not a size")
        self.check('site: 1x1 chunks\nbox: 7 wide, 5 deep\n', 'house.mason:2:', 'how tall')

    def test_off_the_site(self):
        self.check(BOX + 'at: 12 from left, 0 from front\n', 'house.mason:4:', 'runs off the site')

    def test_unknown_roof_style(self):
        self.check(BOX + 'roof: gabel, oak\n', 'house.mason:4:', "Did you mean 'gable'")

    def test_raised_needs_a_height(self):
        self.check(BOX + 'foundation: raised, cobblestone\n', 'house.mason:4:', 'how high')

    def test_no_room_for_the_step(self):
        self.check(BOX + 'at: 2 from left, 0 from front\nfoundation: raised, 1 high\n', 'house.mason:5:', 'front step')

    def test_one_foundation(self):
        self.check(BOX + 'foundation: raised, 1 high\nfoundation: sunk, 1 deep\n', 'house.mason:5:', 'already set')

    def test_sunk_words(self):
        self.check(BOX + 'foundation: sunk, deep\n', 'house.mason:4:', "no block called 'deep'")

    def test_door_only_in_front(self):
        self.check(BOX + 'door: wing back, oak\n', 'house.mason:4:', 'front, back, left or right wall')

    def test_no_such_door(self):
        self.check(BOX + 'door: stone\n', 'house.mason:4:', "no door of 'stone'")

    def test_windows_need_a_count(self):
        self.check(BOX + 'windows: glass panes\n', 'house.mason:4:', 'how many')


    def test_chimney_needs_a_corner(self):
        self.check(BOX + 'chimney: bricks\n', 'house.mason:4:', 'where? Write a wall')

    def test_chimney_off_the_site(self):
        self.check(BOX + 'at: 0 from left, 3 from front\nchimney: back left\n', 'house.mason:5:',
                   'no room on the site')

    def test_storeys_words(self):
        self.check(BOX + 'storeys: two\n', 'house.mason:4:', "like 'storeys: 2'")
        self.check('box: 7 wide, 5 deep per storey, 4 tall\n', 'house.mason:1:', 'not a size')

    def test_patio_words(self):
        self.check(BOX + 'patio: back\n', 'house.mason:4:', 'at the front or at one side')
        self.check(BOX + 'patio: 3 deep, 2 deep\n', 'house.mason:4:', "'2 deep' is extra")
        self.check(BOX + 'at: 2 from left, 2 from front\npatio: 3 deep\n', 'house.mason:5:',
                   'no room on the site for the patio')

    def test_stairs_need_storeys_and_room(self):
        self.check(BOX + 'stairs: oak\n', 'house.mason:4:', "add 'storeys: 2'")
        self.check('box: 5 wide, 5 deep, 4 tall\nstoreys: 2\nstairs: oak\n', 'house.mason:3:',
                   'no room for stairs', 'needs 5 blocks')
        self.check(BOX + 'storeys: 2\nstairs: glass\n', 'house.mason:5:', 'no stairs')

    def test_high_side_only_for_a_shed_at_the_back(self):
        self.check(BOX + 'roof: shed, high at the left\n', 'house.mason:4:', 'high at the back or the front')
        self.check(BOX + 'roof: gable, high at the back\n', 'house.mason:4:', 'only a shed roof')
        self.check(BOX + 'roof: flat, high at the back\n', 'house.mason:4:', 'only a shed roof')

    def test_wing_words(self):
        self.check(BOX + 'wing: 5 wide, 3 deep\n', 'house.mason:4:', 'which side')
        self.check(BOX + 'wing: left, 3 deep\n', 'house.mason:4:', 'how wide')
        self.check(BOX + 'wing: right, 5 wide, 3 deep, 3 tall\n', 'house.mason:4:', "as tall as the box's")
        self.check(BOX + 'wing: right, 5 wide, 6 deep\n', 'house.mason:4:', 'no deeper')
        self.check(BOX + 'wing: right, 10 wide, 3 deep\n', 'house.mason:4:', 'do not fit')
        self.check(BOX + 'wing: right, 3 wide, 3 deep\nchimney: back right\n', 'house.mason:5:',
                   'inside the wing')

    def test_wing_door_words(self):
        self.check(BOX + 'door: wing front\n', 'house.mason:4:', 'no wing')
        self.check(BOX + 'wing: right, 4 wide, 3 deep\ndoor: wing back\n', 'house.mason:5:',
                   'or the wing front')

    def test_said_twice(self):
        self.check('site: 1x1 chunks\nsite: 2x1 chunks\n', 'house.mason:2:', 'already set on line 1')


if __name__ == '__main__':
    unittest.main()
