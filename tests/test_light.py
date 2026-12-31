"""Tests for blockrender.light: block light from sources, spread and blocked as in the game."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blockrender import World                                     # noqa: E402
from blockrender.light import block_light, emission, feet_cell    # noqa: E402


class BlockLightTest(unittest.TestCase):
    def test_a_source_falls_off_one_per_step(self):
        w = World()
        w.put(0, 0, 0, 'sea_lantern')
        lit = block_light(w)
        self.assertEqual(lit[(0, 0, 0)], 15)
        self.assertEqual(lit[(1, 0, 0)], 14)
        self.assertEqual(lit[(2, 1, 0)], 12)               # Manhattan distance 3
        self.assertNotIn((15, 0, 0), lit)

    def test_bedrock_levels(self):
        w = World()
        w.put(0, 0, 0, 'soul_lantern')
        self.assertEqual(emission(w.get(0, 0, 0)), 10)
        w.put(5, 0, 0, 'candle', candles=3)
        self.assertEqual(emission(w.get(5, 0, 0)), 9)
        self.assertEqual(emission(w.get(0, 0, 0)), 10)

    def test_opaque_blocks_stop_light_and_it_goes_round(self):
        w = World()
        w.put(0, 0, 0, 'lantern')
        w.fill(1, -5, -5, 1, 5, 5, 'stone')                 # a wall beside it
        lit = block_light(w)
        self.assertNotIn((1, 0, 0), lit)
        self.assertEqual(lit[(2, 0, 0)], 15 - 14)           # the long way round: up 6, across 2, down 6
        w.put(0, 0, 0, 'lantern')
        self.assertEqual(lit[(0, 0, 1)], 14)

    def test_glass_and_leaves_let_light_through(self):
        w = World()
        w.put(0, 0, 0, 'lantern')
        w.put(1, 0, 0, 'glass')
        w.put(2, 0, 0, 'oak_leaves')
        lit = block_light(w)
        self.assertEqual(lit[(3, 0, 0)], 12)

    def test_slab_floor_stops_light_from_below(self):
        w = World()
        w.put(0, 0, 0, 'lantern')
        w.fill(-20, 2, -20, 20, 2, 20, 'smooth_quartz_slab', half='bottom')
        lit = block_light(w)
        self.assertEqual(lit[(0, 1, 0)], 14)
        self.assertNotIn((0, 3, 0), lit)                    # nothing comes up through the slabs
        self.assertNotIn((0, 2, 0), lit)                    # nor into them from below
        w2 = World()
        w2.put(0, 3, 0, 'lantern')
        w2.put(0, 2, 0, 'smooth_quartz_slab', half='bottom')
        self.assertEqual(block_light(w2)[(0, 2, 0)], 14)   # a slab cell is lit from its open top

    def test_stair_back_stops_light(self):
        w = World()
        w.put(0, 0, 0, 'lantern')
        w.put(1, 0, 0, 'smooth_quartz_stairs', facing='-x')  # its tall back toward the lantern
        lit = block_light(w)
        self.assertNotEqual(lit.get((1, 0, 0)), 14)
        w.put(1, 0, 0, 'smooth_quartz_stairs', facing='+x')  # its open front toward the lantern
        self.assertEqual(block_light(w)[(1, 0, 0)], 14)

    def test_box_and_feet(self):
        w = World()
        w.put(0, 0, 0, 'lantern')
        lit = block_light(w, box=((3, 0, 0), (5, 0, 0)))
        self.assertEqual(set(lit), {(3, 0, 0), (4, 0, 0), (5, 0, 0)})
        self.assertEqual(lit[(3, 0, 0)], 12)
        self.assertEqual(feet_cell(7, 4, 461), (3, 230, 2))


if __name__ == '__main__':
    unittest.main()
