"""The words of switch-over batch 8: the `windmill:` kind (an octagonal
base under a sloped skirt, a tower stepping in on a course, its band and
curb, floors, windows, doors and the cap), its `sails:` and `machinery:`
lines and its rooms' furniture; the `portal hall:` kind (a hall with a
taller portal bay, a Nether portal on a dais, a storage vault under the
whole site, its apron and display) and furniture `in the cellar`; and a
sidecar's exports folder.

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



class WindmillCellarAndChimney(unittest.TestCase):
    """A windmill's `cellar:` under its base (a flight down a side) and a chimney on its base's wall."""
    CELLAR = 'cellar: 3 tall, cobblestone, stone brick floor, stone brick stairs down, along the left wall, ' \
             'railed with spruce fence, closed with cobblestone\n'

    def test_the_cellar_and_its_stairs(self):
        b = mill(self.CELLAR + 'furniture: barrel, 3 from left, 3 from front, in the cellar\n')
        self.assertEqual(at(b, 7, -4, 7), 'stone_bricks')                          # the floor, 3 clear rows
        self.assertEqual([at(b, 6, y, 7) for y in (-3, -2, -1)], [None] * 3)
        self.assertEqual(at(b, 3, -2, 7), 'cobblestone')                           # walls under the base's
        self.assertEqual([at(b, 4, 0 - i, 5 + i) for i in range(4)], ['stone_brick_stairs'] * 4)
        self.assertEqual(at(b, 5, 1, 7), 'spruce_fence')
        self.assertEqual(at(b, 7, -3, 7), 'barrel')                                # its furniture on its floor

    def test_a_flight_that_does_not_fit(self):
        self.check('make the cellar lower', extra=self.CELLAR.replace('3 tall', '4 tall'))

    def test_things_in_the_cellar_need_one(self):
        self.check('no cellar under the windmill', extra='furniture: barrel, 3 from left, 3 from front, in the cellar\n')

    def test_the_chimney(self):
        b = mill(body=MILL.replace(', cap 5 wide', ', stone bricks chimney 4 right and 2 behind of the axis rising 5, '
                                                  'cap 5 wide'))
        self.assertEqual([at(b, 11, y, 9) for y in range(4, 9)], ['stone_bricks'] * 5)
        self.assertEqual(at(b, 11, 9, 9), 'stone_brick_wall')

    def test_a_chimney_in_the_tower(self):
        self.check('outside the tower', body=MILL.replace(', cap 5 wide', ', stone bricks chimney 1 right of the axis '
                                                                          'rising 5, cap 5 wide'))

    def check(self, words, **kw):
        with self.assertRaises(MasonError) as e:
            mill(**kw)
        self.assertIn(words, str(e.exception))

HALL = ('theme: greymantle\nsite: 1x1 chunks\nat: 3 from left, 3 from front\n'
        'portal hall: 9 wide, 6 deep, walls 7 tall, plinth 2 rows, front windows at 1 and 7, '
        'dark oak beams at 2 and 6 with lanterns 3 in\n'
        'portal bay: 7 wide, 5 deep, walls 10 tall, arch 5 tall on deepslate brick springers, '
        'back buttresses 6 tall at 1 and 5\n'
        'portal: 3 wide, 4 tall, crying obsidian corners, soul lanterns on the dais corners\n'
        'storage vault: 6 deep, stair at 3 9 climbing to the front, wall beside the stair 3 thick, pillars at 6 2\n'
        'apron: cobblestone, stone bricks ends, polished andesite path 3 wide on to the lane\n')


class PortalHall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_text(HALL + 'display: at 7 5, row of netherrack then glowstone, row of nether wart on soul sand\n'
                             'furniture: chest, 13 from left, 1 from front, 3 deep, facing left, in the cellar\n')

    def test_the_hall_and_bay(self):
        self.assertEqual(at(self.b, 7, 0, 3), 'dark_oak_door')
        self.assertEqual(at(self.b, 4, 2, 3), 'glass_pane')
        self.assertEqual(at(self.b, 5, 6, 5), 'dark_oak_log')                  # a tie beam on the top row
        self.assertEqual(at(self.b, 5, 9, 12).removeprefix('cracked_'), 'polished_blackstone_bricks')
        self.assertEqual(at(self.b, 5, 5, 13), 'polished_blackstone_brick_stairs')   # a back buttress's cap

    def test_the_portal(self):
        self.assertEqual(at(self.b, 7, 1, 11), 'nether_portal')
        self.assertEqual(at(self.b, 5, 0, 11), 'crying_obsidian')
        self.assertEqual(at(self.b, 5, 2, 9), 'soul_lantern')

    def test_the_vault_and_stair(self):
        self.assertEqual(at(self.b, 4, -6, 10), 'polished_diorite_stairs')
        self.assertEqual(at(self.b, 4, -1, 5), 'polished_diorite_stairs')
        self.assertEqual(at(self.b, 0, -4, 0), 'deepslate_bricks')
        self.assertEqual(at(self.b, 2, -4, 6), 'deepslate_bricks')             # the wall beside the stair
        self.assertEqual(at(self.b, 7, -3, 3), 'polished_diorite')             # a pillar's cap

    def test_the_apron_display_and_furniture(self):
        self.assertEqual(at(self.b, 7, -1, 1), 'polished_andesite')            # the path on to the lane
        self.assertEqual(at(self.b, 2, -1, 2), 'stone_bricks')
        self.assertEqual(at(self.b, 9, -6, 6), 'glowstone')
        self.assertEqual(at(self.b, 8, -7, 7), 'soul_sand')
        self.assertEqual(at(self.b, 14, -6, 4), 'chest')


class PortalHallChecks(unittest.TestCase):
    def test_a_portal_hall_has_its_bay(self):
        with self.assertRaisesRegex(MasonError, "has its portal bay"):
            compile_text(''.join(ln for ln in HALL.splitlines(True) if not ln.startswith('portal bay:')))

    def test_an_odd_width(self):
        with self.assertRaisesRegex(MasonError, 'odd number wide'):
            compile_text(HALL.replace('9 wide, 6 deep', '8 wide, 6 deep'))

    def test_a_working_portal_size(self):
        with self.assertRaisesRegex(MasonError, '2 wide and 3 tall'):
            compile_text(HALL.replace('portal: 3 wide, 4 tall', 'portal: 1 wide, 4 tall'))

    def test_unknown_part(self):
        with self.assertRaisesRegex(MasonError, 'not part of a portal bay'):
            compile_text(HALL.replace('walls 10 tall', 'walls 10 tall, spiral stair'))


if __name__ == '__main__':
    unittest.main()
