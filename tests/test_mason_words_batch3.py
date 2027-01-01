"""The words that describe the batch 3 buildings (Greymantle 96): the storage
vault (vault.py), `garden:` (plots.py), `stalls:` (stalls.py), the fed
smoker and hay rack (furniture.py), shutters and sills (windows.py),
dormers standing out, a campfire on the chimney, a full ridge, a floor
inside the walls, the ladder in the front left, a lane along two sides
and a worn yard, plot mixes, walks, cocoa and cane water, loft and short
partitions, and stairs over the door.

    python -m pytest -q tests/test_mason_words_batch3.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402
from blockrender.mason.to_mason import to_mason                        # noqa: E402
from blockrender.mason.yaml_form import to_yaml                        # noqa: E402

VAULT = """site: 1x1 chunks
yard: grass
vault: 6 deep
chest walls: left 4 to 11, frames holding potato, wheat
chest spine: 5 from left, 5 to 12 from front
vault stair: 10 from left, 4 to 10 from front, door on the left
sorting: 3 3 facing back, golem on the left
sorting: 7 10 facing back, fed from above
vault lanterns: 3 8
"""
HOUSE = 'box: 7 wide, 5 deep, 4 tall\n'
TWO = 'box: 8 wide, 6 deep, 4 tall\nstoreys: 2\n'


def names(b):
    return [blk.name for blk in b.world.blocks.values()]


class Vault(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_text(VAULT)

    def test_the_ring_and_its_courses(self):
        w = self.b.world
        self.assertEqual(w.get(0, -6, 0).name, 'deepslate_tiles')         # the walk's course; corners stay walls
        self.assertEqual(w.get(0, -4, 5).name, 'polished_diorite')        # the band
        self.assertEqual(w.get(0, -3, 5).name, 'deepslate_tiles')         # the cornice
        self.assertEqual(w.get(5, -2, 3).name, 'stone_bricks')            # the ceiling slab
        self.assertEqual(self.b.vault.deep, 6)

    def test_chest_walls_pairs_and_posts(self):
        w = self.b.world
        col = [w.get(1, y, z).name for z in range(4, 12) for y in (-6,)]
        self.assertEqual(col[:3], ['chest', 'chest', 'deepslate_tiles'])  # a pair, then a post
        self.assertEqual({w.get(1, y, 4).name for y in (-7, -6, -5)}, {'chest'})   # 3 high from a row under the walk
        self.assertEqual(w.get(1, -6, 4).props.get('facing'), '+x')       # facing the room
        frames = [b for b in self.b.world.blocks.values() if b.name == 'item_frame']
        self.assertTrue(frames)

    def test_spine_stair_sorting_and_lanterns(self):
        w = self.b.world
        self.assertEqual(w.get(5, -6, 6).name, 'deepslate_bricks')       # the spine's core
        self.assertEqual(w.get(4, -6, 6).name, 'chest')
        self.assertIn('iron_door', names(self.b))
        self.assertEqual(w.get(3, -6, 3).name, 'copper_chest')
        self.assertIn('copper_golem', names(self.b))
        self.assertIn('hopper', names(self.b))                              # fed from above
        self.assertIn('lantern', names(self.b))

    def test_the_stair_climbs_the_vault_deep(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(VAULT.replace('4 to 10 from front', '4 to 8 from front'))
        self.assertIn('6', str(cm.exception))

    def test_needs_a_vault(self):
        with self.assertRaises(MasonError):
            compile_text('site: 1x1 chunks\nyard: grass\nchest walls: left 4 to 11\n')

    def test_yaml_round_trip(self):
        y = to_yaml(VAULT)
        self.assertIn('chest walls', y)
        self.assertEqual(dict(compile_text(to_mason(y)).world.blocks), dict(self.b.world.blocks))


class Yard(unittest.TestCase):
    def test_garden(self):
        b = compile_text('site: 1x1 chunks\nyard: grass\ngarden: 4 wide, 2 deep, 3 from left, 6 from front, '
                         'carrots, beetroots, oak hurdle, gap 1 from left\n')
        w = b.world
        self.assertEqual((w.get(3, 0, 6).name, w.get(4, 0, 6).name), ('carrots', 'beetroots'))
        self.assertEqual(w.get(3, -1, 6).name, 'farmland')
        self.assertEqual(w.get(2, 0, 5).name, 'oak_fence')                 # the hurdle's corner
        self.assertIsNone(w.get(3, 0, 5))                                   # the gap, 1 from its left end

    def test_plot_mixes_walks_cocoa_and_cane_water(self):
        b = compile_text('site: 2x1 chunks\nyard: grass\nplots: 2 wide, 4 deep, 3 from left, 2 from front, '
                         'water both sides of the cane, sugar cane, poppy + dandelion, path, cocoa\n')
        p, w = b.plots, b.world
        self.assertEqual(p.crops[1], ('poppy', 'dandelion'))
        self.assertIn((2, 2), p.water)                                     # the cane's outer channel
        self.assertTrue(p.paths)
        self.assertIn('jungle_log', names(b))
        self.assertIn('cocoa', names(b))
        plain = compile_text('site: 2x1 chunks\nyard: grass\nplots: 2 wide, 4 deep, 3 from left, 2 from front, '
                             'sugar cane, wheat\n')
        self.assertNotIn((2, 2), plain.plots.water)

    def test_lane_along_two_sides_and_worn(self):
        b = compile_text('site: 1x1 chunks\nyard: grass, gravel lane 2 wide along the front and left, '
                         'worn with coarse dirt\n')
        w = b.world
        self.assertEqual(w.get(8, -1, 0).name, 'gravel')
        self.assertEqual(w.get(0, -1, 8).name, 'gravel')
        self.assertNotEqual(w.get(15, -1, 8).name, 'gravel')               # not along the right
        self.assertIn('coarse_dirt', names(b))


class House(unittest.TestCase):
    def test_stalls(self):
        b = compile_text('box: 12 wide, 5 deep, 3 tall, 1 tall upstairs\nstoreys: 2\nwalls: open at the front\n'
                         'stalls: 3, 2 wide, 2 from left, on coarse dirt\n')
        n = names(b)
        self.assertEqual(n.count('spruce_fence_gate'), 6)
        self.assertEqual(n.count('hay_block'), 3)
        self.assertEqual(n.count('water_cauldron'), 3)
        with self.assertRaises(MasonError):
            compile_text(HOUSE + 'stalls: 2, 2 wide, 1 from left\n')         # needs an open front

    def test_fed_smoker_and_hay_rack(self):
        b = compile_text(HOUSE + 'furniture: fed smoker, 1 from left, 0 from front\n')
        self.assertEqual(names(b).count('hopper'), 3)
        self.assertEqual(names(b).count('chest'), 3)
        b = compile_text('site: 1x1 chunks\nyard: grass\nthings: hay rack, oak, 3 from left, 3 from front, 4 long\n')
        n = names(b)
        self.assertEqual(n.count('hay_block'), 2)
        self.assertIn('oak_fence', n)
        self.assertIn('oak_slab', n)

    def test_shutters_and_sills(self):
        b = compile_text('box: 9 wide, 5 deep, 4 tall\n'
                         'windows: 2 per wall, shutters oak at the front, sills oak slab at the sides and back\n')
        n = names(b)
        self.assertEqual(n.count('oak_trapdoor'), 4)                       # either side of the 2 front windows
        self.assertIn('oak_slab', n)

    def test_dormers_standing_out(self):
        base = TWO.replace('4 tall', '4 tall, 2 tall upstairs') + 'roof: gable, oak, pitch normal\n'
        flat = compile_text(base + 'dormers: 2 at the front\n')
        out = compile_text(base + 'dormers: 2 at the front, standing out\n')
        self.assertLess(min(z for (_, y, z) in out.world.blocks if y > 4),
                        min(z for (_, y, z) in flat.world.blocks if y > 4) + 1)

    def test_campfire_and_full_ridge(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nroof: gable, oak, full ridge\n'
                         'chimney: left, stone bricks, campfire on top\n')
        n = names(b)
        self.assertIn('campfire', n)
        self.assertIn('dark_oak_trapdoor', n)
        ridge = max(y for (_, y, _), blk in b.world.blocks.items() if blk.name.startswith('oak'))
        self.assertIn('oak_planks', {blk.name for (_, y, _), blk in b.world.blocks.items() if y == ridge})

    def test_floor_inside_the_walls(self):
        b = compile_text('box: 7 wide, 5 deep, 3 tall\nwalls: open at the front\nfloor: smooth stone, inside the walls\n')
        self.assertTrue(b.box.floor_inside)

    def test_ladder_front_left(self):
        b = compile_text(TWO + 'ladder: front left\n')
        ladders = [p for p, blk in b.world.blocks.items() if blk.name == 'ladder']
        self.assertTrue(ladders)
        self.assertEqual({(x, z) for x, _, z in ladders}, {(b.box.x0 + 1, b.box.z0 + 1)})

    def test_loft_and_short_partitions(self):
        b = compile_text('box: 9 wide, 6 deep, 4 tall\nfloor: 2 thick, under the roof\nroof: gable, oak\n'
                         'partition: 3 from left, in the loft, no doorway\n'
                         'partition: 2 from front, 0 to 3 from left, no doorway\n')
        loft, short = b.partitions[0][1], b.partitions[1][1]
        self.assertGreater(min(y for _, y, _ in loft.cells), b.box.top - 1)
        self.assertEqual(max(x for x, _, _ in short.cells) - b.box.x0, 4)

    def test_stairs_over_the_door(self):
        text = TWO + 'stairs: oak{}\ndoors: back, 1 right\n'
        with self.assertRaises(MasonError):
            compile_text(text.format(''))
        b = compile_text(text.format(', over the door'))
        self.assertTrue(b.stairs.over_door)
        with self.assertRaises(MasonError):
            compile_text(text.format(', turning, over the door'))


if __name__ == '__main__':
    unittest.main()
