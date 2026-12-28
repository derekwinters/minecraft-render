"""The words of switch-over batch 8: the `windmill:` kind (an octagonal
base under a sloped skirt, a tower stepping in on a course, its band and
curb, floors, windows, doors and the cap), its `sails:` and `machinery:`
lines and its rooms' furniture; and a sidecar's exports folder.

    python -m pytest -q tests/test_mason_words_batch8.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402

MILL = ('theme: greymantle\nsite: 1x1 chunks\nat: 3 from left, 3 from front\n'
        'windmill: base 9 across with chamfers of 2, 4 tall, raised 1, skirt of deepslate tiles, tower 7 across '
        'with chamfers of 1, stepping in to 5 across at row 11 on a course, polished andesite band, dark oak planks '
        'curb, floors at rows 1, 7, 13 and 19, windows 2 tall on the four faces of each storey, doors front and '
        'right, chiseled stone bricks lintels, cobblestone steps, cap 5 wide 6 deep 3 tall\n'
        'walls: cobblestone at the foot, not weathered\nfloor: stone bricks, 2 thick\n')
SAILS = 'sails: 4, 6 long, cloth 2 wide from 2 out, hub 2 in front of the cap, turning anticlockwise\n'
WORKS = ('machinery: upright shaft from row 7, millstones 1 in front of the axis under a hopper chute, '
         'ladder at 2 behind on a post behind\n')


def mill(extra='', body=MILL, sails=SAILS, works=WORKS):
    return compile_text(body + sails + works + extra)


def at(b, x, y, z):
    got = b.world.get(x, y, z)
    return got.name if got else None


class Windmill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = mill()

    def test_the_base_and_skirt(self):
        b = self.b
        self.assertEqual([at(b, 3, y, 7) for y in range(4)], ['cobblestone'] * 4)
        self.assertEqual(at(b, 3, 4, 7), 'deepslate_tile_stairs')
        self.assertEqual(at(b, 4, 4, 4), 'deepslate_tiles')                         # the hip closed
        self.assertEqual(at(b, 4, 5, 7), 'deepslate_tile_stairs')                   # round the tower's foot

    def test_the_tower_steps_in_to_its_curb(self):
        b = self.b
        self.assertEqual(at(b, 4, 6, 6), 'stone_bricks')
        self.assertEqual(at(b, 4, 11, 6), 'stone_brick_stairs')
        self.assertEqual([at(b, 5, y, 6) for y in (12, 17, 18)], ['stone_bricks', 'polished_andesite',
                                                                  'dark_oak_planks'])

    def test_the_doors_and_steps(self):
        b = self.b
        self.assertEqual([at(b, 7, y, 3) for y in (1, 2, 3)], ['dark_oak_door', 'dark_oak_door',
                                                               'chiseled_stone_bricks'])
        self.assertEqual(at(b, 7, 0, 2), 'cobblestone_stairs')
        self.assertEqual(at(b, 11, 1, 7), 'dark_oak_door')

    def test_the_cap_and_sails(self):
        b = self.b
        self.assertEqual(at(b, 5, 19, 5), 'dark_oak_log')                           # a corner post
        self.assertEqual(at(b, 7, 24, 5), 'deepslate_tile_slab')                    # the ridge
        self.assertEqual(at(b, 7, 21, 3), 'dark_oak_log')                           # the hub
        self.assertEqual(at(b, 7, 27, 3), 'spruce_log')                             # the top stock's tip
        self.assertEqual(at(b, 8, 25, 4), 'white_wool')                             # its cloth, east of it

    def test_the_works(self):
        b = self.b
        self.assertEqual([at(b, 7, y, 6) for y in (7, 8, 9, 12)], ['smooth_stone', 'smooth_stone_slab', 'hopper',
                                                                   'hopper'])
        self.assertEqual(at(b, 7, 13, 6), 'barrel')                                 # the bin
        self.assertEqual({at(b, 7, y, 9) for y in range(1, 7)}, {'ladder'})
        self.assertEqual(at(b, 7, 1, 10), 'dark_oak_log')                           # its post

    def test_furniture_in_a_floors_ring(self):
        b = mill('furniture: barrel, 2 from left, 0 from front, upstairs, facing up\n')
        self.assertEqual(at(b, 7, 7, 5), 'barrel')


class Checks(unittest.TestCase):
    def check(self, words, **kw):
        with self.assertRaises(MasonError) as e:
            mill(**kw)
        self.assertIn(words, str(e.exception))

    def test_the_tower_rises_out_of_the_base(self):
        self.check('less than 9 across', body=MILL.replace('tower 7 across', 'tower 9 across'))

    def test_a_windmill_has_its_sails(self):
        self.check("add a 'sails:' line", sails='')

    def test_four_sails(self):
        self.check('4 sails', sails=SAILS.replace('sails: 4', 'sails: 5'))

    def test_a_windmill_has_its_cap(self):
        self.check('its cap', body=MILL.replace(', cap 5 wide 6 deep 3 tall', ''))


if __name__ == '__main__':
    unittest.main()
