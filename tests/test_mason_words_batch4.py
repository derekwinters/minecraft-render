"""The words that describe the batch 4 buildings (Greymantle 97): the
tavern's scissor stair, guest rooms, taproom and hearth, the butcher's shop
front, cold store, smokehouse and back yard, and the apothecary's rubble
range, door hood, low hip, slatted kiln floor and cowl.

    python -m pytest -q tests/test_mason_words_batch4.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402

HOUSE = 'theme: greymantle\nsite: 1x1 chunks\nbox: 7 wide, 7 deep, 4 tall\n'
TWO = HOUSE + 'storeys: 2\n'
WIDE = 'theme: greymantle\nsite: 1x1 chunks\nbox: 10 wide, 8 deep, 5 tall\n'


def names(b):
    return [blk.name for _, blk in b.world.items()]


def at(b, x, y, z):
    got = b.world.get(x, y, z)
    return got.name if got else None


class CellarAndStairs(unittest.TestCase):
    def test_a_cellar_flight_along_the_left_wall(self):
        b = compile_text(HOUSE + 'cellar: 3 tall, stone brick stairs down, along the left wall, '
                                 'railed with spruce fence, closed with cobblestone\n')
        x = b.box
        steps = sorted(p for p, blk in b.world.items() if blk.name == 'stone_brick_stairs' and p[1] < 0)
        self.assertEqual({p[0] for p in steps}, {x.x0 + 1})               # beside the left wall
        top = max(steps, key=lambda p: p[1])
        self.assertEqual((top[1], top[2]), (-1, x.z0 + 2))                 # its top tread in the floor row, by the door
        self.assertEqual(sorted(p[2] for p in steps), list(range(x.z0 + 2, x.z0 + 2 + len(steps))))   # down toward the back
        self.assertIn('spruce_fence', names(b))
        self.assertEqual(at(b, x.x0 + 1, -4, x.z0 + 2), 'cobblestone')     # closed under the flight

    def test_a_cellar_flight_climbing_to_the_left_with_its_floor_courses_and_beams(self):
        b = compile_text(WIDE + 'cellar: 4 tall, stone brick stairs down, climbing to the left, smooth stone floor, '
                                 'cobblestone at the foot and top, dark oak beams at 2 and 4 from left\n')
        x = b.box
        self.assertIn('smooth_stone', names(b))
        self.assertEqual(at(b, x.x0 + 3, -2, x.z0 + 3), 'dark_oak_log')      # a beam under the floor, 2 from left
        steps = sorted((p, blk.props.get('facing')) for p, blk in b.world.items()
                       if blk.name == 'stone_brick_stairs' and p[1] < 0)
        self.assertTrue(steps)

    def test_stairs_over_the_stairs_down(self):
        b = compile_text(WIDE + 'storeys: 2\ncellar: 4 tall, stone brick stairs down, climbing to the left\n'
                               'stairs: spruce, climbing to the left, over the stairs down\n')
        up = {p[0] for p, blk in b.world.items() if blk.name == 'spruce_stairs'}
        down = {p[0] for p, blk in b.world.items() if blk.name == 'stone_brick_stairs' and p[1] < 0}
        zs = {p[2] for p, blk in b.world.items() if blk.name in ('spruce_stairs', 'stone_brick_stairs') and p[1] < 4}
        self.assertTrue(up & down)
        self.assertEqual(len(zs), 1)                                       # one strip


class RoomsAndFloors(unittest.TestCase):
    def test_partition_doors_and_posts_at_its_ends(self):
        b = compile_text(TWO + 'walls: calcite upstairs, dark oak log posts every 3 upstairs\n'
                               'partition: 3 from front, upstairs, spruce doors at 0 and 3 from left, calcite, posts at its ends\n')
        self.assertEqual(names(b).count('spruce_door'), 4)                 # two doors, two halves each

    def test_ceiling_at_the_plate_and_over_the_walls(self):
        b = compile_text(HOUSE + 'floor: spruce, ceiling over the walls\nroof: hip, deepslate tiles, pitch low\n')
        x = b.box
        self.assertIsNotNone(b.world.get(x.x0 + 3, x.top + 1, x.z0 + 3))

    def test_a_slatted_floor(self):
        b = compile_text(TWO + 'floor: smooth stone, spruce upstairs, slatted\n')
        x = b.box
        y = x.storey_base(1) - 1
        self.assertEqual((at(b, x.x0 + 1, y, x.z0 + 1), at(b, x.x0 + 1, y, x.z0 + 2)), ('spruce_trapdoor', 'spruce_slab'))

    def test_a_footing_under_the_walls(self):
        b = compile_text(HOUSE + 'floor: spruce, cobblestone under the walls\n')
        x = b.box
        self.assertEqual(at(b, x.x0, -1, x.z0 + 3), 'cobblestone')
        self.assertEqual(at(b, x.x0 + 3, -1, x.z0 + 3), 'spruce_planks')

    def test_walls_mixed_with(self):
        b = compile_text(HOUSE + 'walls: cobblestone, mixed with andesite, stone and mossy stone bricks\n')
        n = set(names(b))
        self.assertTrue({'andesite', 'stone', 'mossy_stone_bricks'} <= n)


class FrontsAndRoofs(unittest.TestCase):
    def test_lintel_and_pentice_across_the_front(self):
        b = compile_text(HOUSE + 'door: front\nwindows: 2 tall, front at 1 and 5, '
                                 'lintel of dark oak log across the front, '
                                 'pentice of deepslate tiles at the front on stone brick brackets\n')
        x = b.box
        self.assertIn('dark_oak_log', {at(b, xx, y, x.z0) for xx in range(x.x0 + 1, x.x1) for y in range(1, 4)})
        self.assertEqual({at(b, xx, 3, x.z0 - 1) for xx in range(x.x0, x.x1 + 1)}, {'deepslate_tile_slab'})
        brackets = [blk for p, blk in b.world.items() if blk.name == 'stone_brick_stairs' and p[2] == x.z0 - 1]
        self.assertTrue(brackets and all(blk.props.get('half') == 'top' for blk in brackets))

    def test_a_door_hood_over_the_door(self):
        b = compile_text(HOUSE + 'door: front\nwindows: 2 tall, front at 1, pentice of deepslate tiles at the front over the door '
                                 'on polished andesite brackets\n')
        slabs = sorted(p[0] for p, blk in b.world.items() if blk.name == 'deepslate_tile_slab')
        self.assertEqual(len(slabs), 3)                                     # the door and one each side

    def test_trim_round_the_windows(self):
        b = compile_text(HOUSE + 'windows: 2 tall, front at 3\ntrim: polished andesite round the windows\n')
        x = b.box
        self.assertEqual({at(b, x.x0 + 2, y, x.z0) for y in (1, 2)} | {at(b, x.x0 + 4, y, x.z0) for y in (1, 2)},
                         {'polished_andesite'})

    def test_windows_0_up_upstairs(self):
        b = compile_text(TWO + 'windows: 2 tall, 0 up upstairs, front at 3, front at 3 upstairs\n')
        x = b.box
        y = x.storey_base(1)
        self.assertEqual(at(b, x.x0 + 3, y, x.z0), 'glass_pane')

    def test_a_door_moved_on_its_own_and_left_open(self):
        b = compile_text(HOUSE + 'doors: front and left, left 1 back, left open, dark oak log head\n')
        self.assertEqual(b.door.moves['left'], (0, 1))
        self.assertEqual(names(b).count('dark_oak_door'), 2)               # the front door only

    def test_a_low_pitched_hip(self):
        low = compile_text(HOUSE + 'roof: hip, deepslate tiles, pitch low\n')
        steep = compile_text(HOUSE + 'roof: hip, deepslate tiles, pitch normal\n')
        self.assertEqual(low.roof.pitch, 'low')
        self.assertLess(max(p[1] for p, _ in low.world.items()), max(p[1] for p, _ in steep.world.items()))
        self.assertIn('deepslate_tile_slab', names(low))

    def test_low_pitched_only_on_a_hip_or_gable(self):
        with self.assertRaises(MasonError):
            compile_text(HOUSE + 'roof: shed, deepslate tiles, pitch low\n')

    def test_a_cowl_with_a_vane(self):
        b = compile_text(HOUSE + 'plan: round\nroof: spire, deepslate tiles, calcite cowl with a vane\n')
        self.assertEqual((b.roof.cowl, b.roof.vane), ('calcite', True))
        self.assertIn('calcite', names(b))

    def test_gable_posts_and_windows(self):
        b = compile_text('theme: greymantle\nbuildings:\n  - box: {wide: 7, deep: 7, tall: 4}\n'
               '    roof: {style: gable, gable posts: dark oak log, gable windows: right}\n', 'h.mason.yaml')
        self.assertEqual(b.roof.gable_post, 'dark_oak_log')
        self.assertEqual(b.roof.gable_windows, ('right',))

    def test_a_jetty_on_corbels(self):
        b = compile_text(TWO + 'walls: calcite upstairs, dark oak log posts every 3 upstairs\n'
                               'jetty: 1 block at the front, on dark oak corbels\n')
        x = b.box
        corbels = [blk for p, blk in b.world.items() if blk.name == 'dark_oak_stairs' and p[2] == x.z0 - 1]
        self.assertTrue(corbels and all(blk.props.get('half') == 'top' for blk in corbels))


class Chimneys(unittest.TestCase):
    def test_a_hearth_of_with_a_mantel_and_a_lit_cap(self):
        b = compile_text(HOUSE + 'roof: gable\nchimney: left, stone bricks, 3 wide, hearth of deepslate bricks, '
                                 'with a mantel, 1 above the ridge, capped, campfire between the slabs\n')
        ch = b.chimney
        self.assertTrue(ch.mantel)
        self.assertEqual(ch.hearth_block, 'deepslate_bricks')
        self.assertEqual(names(b).count('campfire'), 2)                   # the hearth and the cap

    def test_a_deep_stack_with_a_band_and_a_fire_on_hay(self):
        b = compile_text(HOUSE + 'roof: hip, flush\nchimney: right, stone bricks, 3 wide, with a hearth, with a hood, '
                                 '3 deep above the roof, deepslate brick band at the top, fire on hay\n')
        ch = b.chimney
        self.assertEqual((ch.deep, ch.band, ch.on), (3, 'deepslate_bricks', 'hay_block'))
        fx, fy, fz = ch.fire
        self.assertEqual(at(b, fx, fy - 1, fz), 'hay_block')
        self.assertIn('deepslate_bricks', names(b))


class Things(unittest.TestCase):
    def test_a_table_with_benches_and_a_barrel_rack_in_the_cellar(self):
        b = compile_text(HOUSE + 'cellar: 3 tall\nfurniture: dark oak table, 2 from left, 1 from front, 2 deep, benches\n'
                                 'furniture: barrel rack, 0 from left, 0 from front, 4 deep, in the cellar\n')
        n = names(b)
        self.assertEqual(n.count('dark_oak_slab'), 2)
        self.assertEqual(n.count('dark_oak_stairs'), 4)                   # a bench each side
        self.assertEqual(n.count('barrel'), 8)                            # 4 deep, 2 high
        self.assertTrue(all(p[1] < 0 for p, blk in b.world.items() if blk.name == 'barrel'))

    def test_hanging_on_a_chain_over_blue_ice(self):
        b = compile_text(TWO + 'furniture: nether wart block, hanging on a chain, 2 from left, 2 from front, floor +2, over blue ice\n')
        x = b.box
        px, pz = x.x0 + 3, x.z0 + 3
        self.assertEqual(at(b, px, 2, pz), 'nether_wart_block')
        self.assertEqual(at(b, px, 3, pz), 'chain')
        self.assertEqual(at(b, px, -1, pz), 'blue_ice')

    def test_in_the_floor_and_holding(self):
        b = compile_text(HOUSE + 'furniture: campfire, 2 from left, 2 from front, in the floor\n'
                                 'furniture: item frame, holding raw meat, 4 from left, 2 from front\n')
        x = b.box
        self.assertEqual(at(b, x.x0 + 3, -1, x.z0 + 3), 'campfire')
        frame = next(blk for _, blk in b.world.items() if blk.name == 'item_frame')
        self.assertEqual(frame.props.get('item'), 'raw_meat')

    def test_a_beam_ending_in_the_walls(self):
        b = compile_text(HOUSE + 'furniture: dark oak log, 0 from left, 2 from front, 5 long, lying left to right, '
                                 'ends in the walls, floor +3\n')
        x = b.box
        self.assertEqual({at(b, xx, 3, x.z0 + 3) for xx in range(x.x0, x.x1 + 1)}, {'dark_oak_log'})

    def test_a_sign_2_out(self):
        b = compile_text(HOUSE + 'sign: hanging, spruce, front, 3 from left, at row 3, 2 out\n')
        x = b.box
        sign = [p for p, blk in b.world.items() if blk.name == 'spruce_hanging_sign']
        self.assertEqual(sign[0][2], x.z0 - 2)


class Yards(unittest.TestCase):
    def test_a_back_wall_from_a_row_with_a_back_gate(self):
        b = compile_text('theme: greymantle\nsite: 1x1 chunks\nat: 2 from left, 3 from front\nbox: 7 wide, 5 deep, 4 tall\n'
                         'yard: grass, dirt path to the door, gravel lane 2 wide, walled with cobblestone along the back and sides, '
                         'from 10 from front, 1 tall, spruce gate 2 wide at the back, 6 from left\n')
        y = b.yard
        self.assertTrue(y.gate_back)
        self.assertEqual(sorted(y.gap), [(6, 13), (7, 13)])
        self.assertGreaterEqual(min(z for _, z in y.ring), 10)
        self.assertEqual(at(b, 6, 0, 13), 'spruce_fence_gate')


if __name__ == '__main__':
    unittest.main()
