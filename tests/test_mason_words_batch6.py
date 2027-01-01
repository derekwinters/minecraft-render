"""The words that say the barracks block for block: tier walls of their
own block with bands, corner straps and a lid; paving on the terraces;
merlons on the even or odd squares; a wall's slits at more than one row,
trimmed with lintels only; a portal before the front door; the plinth's
steps of their own block; a hearth with its hood and flue; a flight of
turning legs with a rail; a ladder up the outside of the top tier; and
furniture on the terraces and the roof deck, benches of their own wood,
barrels facing up, banners on a wall, frames holding things in turn along
a row said many times, and signs on an upper storey.

    python -m pytest -q tests/test_mason_words_batch6.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402

LINES = {'theme': 'greymantle', 'site': '2x1 chunks', 'box': '26 wide, 10 deep, 6, 4 and 5 tall',
         'storeys': '3, set back 4 then 3 at the sides, 1 at the front', 'walls': 'stone bricks',
         'floor': 'polished andesite, stone bricks upstairs, 2 thick, polished deepslate under the roof',
         'door': 'front, 2 wide', 'roof': 'flat, stone bricks, parapet, crenellated'}
KIT = 'tiers: storey 3, deepslate bricks, 2 thick, iron block bands at rows 1 and 4, ' \
      'iron block corners up to the merlons, polished deepslate lid over the walls\n'


def house(extra='', **over):
    lines = dict(LINES, **{k.replace('_', ' '): v for k, v in over.items()})
    return compile_text(''.join(f'{k}: {v}\n' for k, v in lines.items()) + extra)


def at(b, x, y, z):
    got = b.world.get(x, y, z)
    return got.name if got else None


class Tiers(unittest.TestCase):
    def test_bands_corners_and_a_lid(self):
        b = house(KIT)
        base = b.box.storey_base(2)
        self.assertEqual(at(b, 10, base, 8), 'deepslate_bricks')
        self.assertEqual([at(b, 10, base + r, 8) for r in (1, 4)], ['iron_block', 'iron_block'])
        self.assertEqual(at(b, 11, base + 2, 8), 'deepslate_bricks')                # 2 thick
        self.assertEqual(at(b, 10, b.box.top, 8), 'polished_deepslate')             # the lid over the walls
        self.assertEqual({at(b, 10, y, 5) for y in range(base, b.box.top + 2)}, {'iron_block'})

    def test_a_lid_needs_a_floor_under_the_roof(self):
        with self.assertRaises(MasonError):
            house(KIT, floor='polished andesite, stone bricks upstairs, 2 thick')


class TerracesAndMerlons(unittest.TestCase):
    def test_paving_on_the_terraces(self):
        b = house(floor='polished andesite, smooth stone on the terraces, stone bricks upstairs, 2 thick, '
                        'polished deepslate under the roof')
        self.assertEqual(at(b, 4, b.box.storey_base(1) - 1, 6), 'smooth_stone')
        self.assertEqual(at(b, 8, b.box.storey_base(2) - 1, 6), 'smooth_stone')

    def test_merlons_on_the_even_or_the_odd_squares(self):
        for which, first in (('even', 11), ('odd', 12)):
            with self.subTest(which):
                b = house(roof=f'flat, stone bricks, parapet, crenellated, merlons on the {which} squares')
                y = b.box.top + 2
                self.assertIsNotNone(at(b, first, y, 5))
                self.assertIsNone(at(b, first + 1, y, 5))
                self.assertIsNotNone(at(b, 10, y, 5))                               # every corner


class SlitsTrimAndDoor(unittest.TestCase):
    def test_slits_at_two_rows_with_lintels_only(self):
        b = house('trim: polished andesite, lintels only\nwindows: open slits 3 tall in the front at 2 and 5 at '
                  'row 1, open slits 2 tall in the front at 6 at row 9\n')
        self.assertEqual([at(b, 5, y, 3) for y in range(1, 5)], [None, None, None, 'polished_andesite'])
        self.assertEqual([at(b, 9, y, 4) for y in range(9, 12)], [None, None, 'polished_andesite'])
        self.assertNotEqual(at(b, 5, 0, 3), 'polished_andesite')                    # no sill

    def test_a_portal_before_the_front_door(self):
        b = house(door='front, 2 wide, dark oak, polished diorite portal 5 high')
        for x in (14, 17):
            self.assertEqual({at(b, x, y, 2) for y in range(5)}, {'polished_diorite'})
        self.assertEqual(at(b, 15, 5, 2), 'polished_diorite')
        self.assertEqual(at(b, 15, 6, 2), 'polished_diorite_slab')

    def test_the_plinths_steps_of_their_own_block(self):
        b = house('foundation: raised, 1 high, deepslate bricks, stone brick steps\n')
        self.assertEqual(at(b, 15, 0, 2), 'stone_brick_stairs')


class HearthFlightAndLadder(unittest.TestCase):
    def test_a_hearth_in_the_right_wall(self):
        b = house('hearth: right, 4 from front, 2 wide, deepslate bricks, polished deepslate hearthstone, hood, '
                  'flue 3 above the floor over it, capped\n')
        self.assertEqual([at(b, 27, 0, z) for z in (8, 9)], ['campfire', 'campfire'])
        self.assertEqual([at(b, 26, -1, z) for z in (8, 9)], ['polished_deepslate'] * 2)

    def test_a_flight_along_the_back_with_a_rail(self):
        b = house('flight: stone bricks, 0 from left, 7 from front, 8 to the right, railed with stone brick wall\n')
        treads = sorted(k for k, v in b.world.items() if v.name == 'stone_brick_stairs' and k[1] < 8)
        self.assertEqual(treads, [(4 + i, i, 11) for i in range(8)])
        self.assertEqual({b.world.get(*t).props['facing'] for t in treads}, {'+x'})
        self.assertTrue(any(v.name == 'stone_brick_wall' for _, v in b.world.items()))

    def test_a_ladder_up_the_outside_of_the_top_tier(self):
        b = house('ladder: outside, right, 4 from the front\n')
        top, base = b.box.top, b.box.storey_base(2)
        self.assertEqual({at(b, 22, y, 9) for y in range(base, top + 1)}, {'ladder'})
        self.assertIsNone(at(b, 22, top + 1, 9))                                    # the parapet opened

    def test_a_ladder_outside_needs_a_deck(self):
        with self.assertRaises(MasonError):
            house('ladder: outside, right, 4 from the front\n', floor='polished andesite, 2 thick')


class Furniture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f = 'furniture: '
        cls.b = house(f + 'hay bale, 0 from left, 5 from front, 2 deep, on the terrace over storey 1\n'
                      + f + 'red banner, 0 from left, 0 from front, 2 times, 9 apart, on the roof deck\n'
                      + f + 'table, spruce, 11 from left, 2 from front, 4 long, dark oak benches\n'
                      + f + 'barrel, 22 from left, 7 from front, facing up\n'
                      + f + 'red banner, 12 from left, 7 from front, floor +3, facing front\n'
                      + f + 'item frame, 6 from left, 0 from front, floor +2, facing back, 3 times, 2 apart, '
                            'holding shield then paper then arrow\n'
                      + 'sign: banner, red, front, 3 from left, at row 3, on storey 3\n')

    def get(self, x, y, z):
        return self.b.world.get(x, y, z)

    def test_on_the_terrace_and_the_roof_deck(self):
        y = self.b.box.storey_base(1)
        self.assertEqual([self.get(4, y, z).name for z in (9, 10)], ['hay_block'] * 2)
        self.assertEqual([self.get(x, self.b.box.top + 1, 6).name for x in (11, 20)], ['red_banner'] * 2)

    def test_benches_of_their_own_wood(self):
        self.assertEqual(self.get(15, 0, 5).name, 'dark_oak_stairs')

    def test_a_barrel_facing_up_and_a_banner_on_a_wall(self):
        self.assertEqual(self.get(26, 0, 11).props['facing'], '+y')
        self.assertEqual(self.get(16, 3, 11).props['wall'], '+z')

    def test_frames_holding_things_in_turn_along_the_times(self):
        self.assertEqual([self.get(x, 2, 4).props['item'] for x in (10, 12, 14)], ['shield', 'paper', 'arrow'])

    def test_a_sign_on_an_upper_storey(self):
        self.assertEqual(self.get(13, self.b.box.storey_base(2) + 3, 4).name, 'red_banner')

    def test_holdings_one_for_each(self):
        with self.assertRaises(MasonError):
            house('furniture: item frame, 6 from left, 0 from front, floor +2, facing back, 3 times, 2 apart, '
                  'holding shield then paper\n')


if __name__ == '__main__':
    unittest.main()
