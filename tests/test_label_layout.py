"""Label layout: the leader-crossing measure, column order, sides and
hidden points (blockrender/render.py)."""
import os
import tempfile
import unittest

from blockrender.render import L, Leader, choose_sides, label_groups, leader_crossings, ortho, point_hidden, render
from blockrender.world import World


def leader(start, end):
    return Leader('', 'left', None, start, end)


class Crossings(unittest.TestCase):
    def test_an_x_is_one_crossing(self):
        self.assertEqual(leader_crossings([leader((0, 0), (10, 10)), leader((0, 10), (10, 0))]), 1)

    def test_parallel_and_shared_ends_do_not_count(self):
        self.assertEqual(leader_crossings([leader((0, 0), (10, 0)), leader((0, 5), (10, 5))]), 0)
        self.assertEqual(leader_crossings([leader((0, 0), (10, 5)), leader((0, 10), (10, 5))]), 0)   # one point
        self.assertEqual(leader_crossings([leader((0, 0), (10, 0)), leader((5, 0), (5, 10))]), 0)    # touching


def tower():
    w = World()
    w.fill(0, 0, 0, 9, 0, 9, 'stone')
    w.fill(0, 1, 0, 0, 12, 0, 'oak_log')
    return w


class Layout(unittest.TestCase):
    def draw(self, labels, camera=None):
        lay = []
        with tempfile.TemporaryDirectory() as d:
            render(tower(), camera or ortho('front'), os.path.join(d, 'a.png'), labels=labels, layout=lay,
                   min_long_side=900)
        return lay

    def test_points_far_from_the_column_do_not_cross(self):
        # near the column but low, far from it but high: by height alone their leaders would cross
        labs = [L(f'label {i}', (x, y, 0), side='right') for i, (x, y) in
                enumerate([(9.5, 0.5), (0.5, 12), (0.5, 11), (5, 0.5), (0.5, 6), (8, 0.5), (0.5, 1)])]
        lay = self.draw(labs)
        self.assertEqual(len(lay), len(labs))
        self.assertEqual(leader_crossings(lay), 0)

    def test_pieces_of_one_label_stay_together_in_order(self):
        labs = [L('a', (0.5, 12, 0), side='right'), L('b long label, part one,', (5, 0.5, 0), side='right'),
                L('part two', (5, 0.5, 0), side='right'), L('c', (0.5, 6, 0), side='right')]
        lay = {lb.text: lb for lb in self.draw(labs)}
        one, two = lay['b long label, part one,'], lay['part two']
        self.assertLess(one.box[1], two.box[1])
        self.assertTrue(all(not one.box[1] < lay[t].box[1] < two.box[1] for t in ('a', 'c')))

    def test_the_left_column_is_right_aligned(self):
        lay = self.draw([L('short', (0.5, 12, 0), side='left'), L('a much longer label', (0.5, 2, 0), side='left')])
        self.assertEqual(lay[0].start[0], lay[1].start[0])
        self.assertEqual(lay[0].box[2], lay[1].box[2])

    def test_groups(self):
        labs = [L('a', (1, 1, 1)), L('b', (1, 1, 1)), L('c', (2, 1, 1)), L('d', (1, 1, 1))]
        self.assertEqual(label_groups(labs), [[0, 1], [2], [3]])


class Sides(unittest.TestCase):
    def test_by_screen_x_and_given_sides_kept(self):
        cam = ortho('front')                                     # seen from the front, +x is on the left
        labs = [L('l', (10, 0, 0)), L('r', (0, 0, 0)), L('pinned', (10, 1, 0), side='right')]
        self.assertEqual(choose_sides(labs, cam, -5, 10), ['left', 'right', 'right'])

    def test_a_long_column_hands_its_middle_points_across(self):
        cam = ortho('front')
        labs = [L(f'{x}', (-x, 0, 0)) for x in (0, 1, 2, 3, 4, 5, 9)]   # screen x = x (+x drawn leftward)
        sides = choose_sides(labs, cam, 10, 10, slack=1)
        self.assertLessEqual(abs(sides.count('left') - sides.count('right')), 1)
        self.assertEqual(sides[0], 'left')                       # the farthest left stays left
        self.assertEqual(sides[-1], 'right')


class Hidden(unittest.TestCase):
    def test_a_wall_hides_a_point_behind_it(self):
        w = World()
        w.fill(0, 0, 0, 4, 4, 0, 'stone')                        # a wall at z = 0
        w.put(2, 0, 5, 'stone')
        cam = ortho('front')
        self.assertTrue(point_hidden(w, cam, (2.5, 1.0, 5.0), skip=1.5))
        self.assertFalse(point_hidden(w, cam, (2.5, 1.0, 0.0), skip=0.2))


if __name__ == '__main__':
    unittest.main()
