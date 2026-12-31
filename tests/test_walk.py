"""blockrender.walk: the walkability check (no jumping, 2 blocks of headroom, 2-wide paths)."""
import unittest

from blockrender import World
from blockrender.walk import Walker, stair_turns


def floor(x1=9, z1=9, y=9):
    w = World()
    w.fill(0, y, 0, x1, y, z1, 'calcite')
    return w


def terrace():
    """A floor (top y 10) and a terrace one block up from z 5 on (top y 11)."""
    w = floor()
    w.fill(0, 10, 5, 9, 10, 9, 'calcite')
    return w


class WalkTest(unittest.TestCase):
    def test_flat_floor(self):
        wk = Walker(floor())
        self.assertTrue(wk.connected((0, 10, 0), (9, 10, 9)))
        self.assertTrue(wk.connected((1, 10, 1), (8, 10, 8), wide=True))

    def test_a_full_block_step_needs_a_jump(self):
        self.assertFalse(Walker(terrace()).connected((5, 10, 0), (5, 11, 8)))

    def test_a_slab_step_is_walkable(self):
        w = terrace()
        w.fill(0, 10, 4, 9, 10, 4, 'smooth_quartz_slab', half='bottom')
        wk = Walker(w)
        self.assertTrue(wk.connected((5, 10, 0), (5, 11, 8)))
        self.assertTrue(wk.connected((5, 10, 0), (5, 11, 8), wide=True))

    def test_stairs_climb_only_the_way_they_face(self):
        w = terrace()
        w.fill(3, 10, 4, 5, 10, 4, 'smooth_quartz_stairs', facing='+z')
        self.assertTrue(Walker(w).connected((4, 10, 0), (4, 11, 8), wide=True))
        w = terrace()
        w.fill(3, 10, 4, 5, 10, 4, 'smooth_quartz_stairs', facing='-z')
        self.assertFalse(Walker(w).connected((4, 10, 0), (4, 11, 8)))

    def test_a_flight_of_stairs(self):
        w = World()
        w.fill(0, 9, 0, 1, 9, 3, 'calcite')
        for k in range(3):
            w.fill(0, 10 + k, 4 + k, 1, 10 + k, 4 + k, 'smooth_quartz_stairs', facing='+z')
        w.fill(0, 12, 7, 1, 12, 10, 'calcite')
        wk = Walker(w)
        self.assertTrue(wk.connected((0, 10, 0), (1, 13, 9)))
        self.assertTrue(wk.connected((0, 10, 1), (1, 13, 9), wide=True))
        self.assertTrue(wk.connected((1, 13, 9), (0, 10, 0)))          # and down again

    def test_a_one_wide_stair_is_not_a_two_wide_path(self):
        w = terrace()
        w.put(4, 10, 4, 'smooth_quartz_stairs', facing='+z')
        wk = Walker(w)
        self.assertTrue(wk.connected((4, 10, 0), (4, 11, 8)))
        self.assertFalse(wk.connected((4, 10, 0), (4, 11, 8), wide=True))

    def test_a_merlon_on_a_three_wide_deck(self):
        w = floor(x1=2)
        w.put(1, 10, 5, 'polished_blackstone_brick_wall')
        wk = Walker(w)
        self.assertTrue(wk.connected((1, 10, 0), (1, 10, 9)))          # squeeze past it
        self.assertFalse(wk.connected((1, 10, 0), (1, 10, 9), wide=True))
        w = floor(x1=4)                                                 # rails on the edges: clear
        w.fill(0, 10, 0, 0, 10, 9, 'polished_blackstone_brick_wall')
        w.fill(4, 10, 0, 4, 10, 9, 'polished_blackstone_brick_wall')
        self.assertTrue(Walker(w).connected((2, 10, 0), (2, 10, 9), wide=True))

    def test_a_gap(self):
        w = floor()
        for x in range(10):
            w.remove(x, 9, 5)
        self.assertFalse(Walker(w).connected((4, 10, 0), (4, 10, 9)))

    def test_headroom(self):
        w = floor()
        w.fill(0, 11, 5, 9, 11, 5, 'calcite')           # a beam 1 block over the floor: too low
        self.assertFalse(Walker(w).connected((4, 10, 0), (4, 10, 9)))
        w = floor()
        w.fill(0, 12, 5, 9, 12, 5, 'calcite')           # 2 blocks over it: fine
        self.assertTrue(Walker(w).connected((4, 10, 0), (4, 10, 9), wide=True))

    def test_doors_and_plants_are_passable_lanterns_are_not(self):
        w = floor(x1=0)
        w.door(0, 10, 5, 'warped_door')
        w.put(0, 10, 3, 'poppy')
        self.assertTrue(Walker(w).connected((0, 10, 0), (0, 10, 9)))
        w.put(0, 10, 7, 'soul_lantern', hanging=False)
        self.assertFalse(Walker(w).connected((0, 10, 0), (0, 10, 9)))

    def test_nearest(self):
        w = floor()
        w.fill(3, 10, 3, 5, 14, 5, 'calcite')           # a block of houses
        wk = Walker(w)
        self.assertFalse(wk.can_stand((4, 10, 4)))
        p = wk.nearest((4, 10, 4), 3)
        self.assertTrue(p and wk.can_stand(p))


    def test_a_flight_turning_a_corner_needs_a_landing(self):
        w = World()
        w.fill(-3, -1, -3, 8, -1, 8, 'stone')
        for k in range(3):                                   # up toward +x
            w.put(k, k, 0, 'smooth_quartz_stairs', facing='+x')
        self.assertEqual(stair_turns(w), [])
        w.put(2, 3, 1, 'smooth_quartz_stairs', facing='+z')  # then round the corner toward +z, no landing
        self.assertEqual(stair_turns(w), [((2, 2, 0), (2, 3, 1))])
        w.remove(2, 3, 1)
        w.fill(3, 2, 0, 4, 2, 1, 'stone')                   # a 2 x 2 landing, then on toward +z
        w.put(3, 3, 2, 'smooth_quartz_stairs', facing='+z')
        w.put(4, 3, 2, 'smooth_quartz_stairs', facing='+z')
        self.assertEqual(stair_turns(w), [])


if __name__ == '__main__':
    unittest.main()
