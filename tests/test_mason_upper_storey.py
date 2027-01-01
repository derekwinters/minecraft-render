"""Tests for a storey over part of the plan (blockrender/mason/over.py;
`upper at: over the house, back right`): steps 114 and 114b.

    python -m pytest -q tests/test_mason_upper_storey.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.to_mason import to_mason   # noqa: E402
from blockrender.mason.over import Over, read_over                     # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
STEP114 = os.path.join(STEPS, 'step114_upper_storey_over_part_of_the_plan.mason.yaml')
TEXT = to_mason(open(STEP114, encoding='utf-8').read(), STEP114)   # the step in Mason lines
HOUSE = ('box: 9 wide, 6 deep, 4 tall\ndoor: front\nwindows: 2 per wall\nroof: gable, oak\n'
         'top box: 4 wide, 6 deep, 3 tall\ntop at: over the house, left\ntop windows: 1 per wall\ntop roof: gable, oak\n')


def name(w, x, y, z):
    b = w.get(x, y, z)
    return b.name if b else None


class Reading(unittest.TestCase):
    def test_corner_edge_and_middle(self):
        self.assertEqual(read_over('s', 1, 'over the house, back right'), Over('house', 'back', 'right'))
        self.assertEqual(read_over('s', 1, 'over the room, right back'), Over('room', 'back', 'right'))
        self.assertEqual(read_over('s', 1, 'over the house, the back wall'), Over('house', 'back', ''))
        self.assertEqual(read_over('s', 1, 'over the house'), Over('house', '', ''))

    def test_mistakes(self):
        for value in ('over the house, back up', 'over the house, left right', 'over, back'):
            with self.subTest(value), self.assertRaises(MasonError):
                read_over('s', 1, value)


class Step114UpperStorey(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(STEP114)
        self.u, self.w = self.b.others['upper'], self.b.world

    def test_over_the_room_and_the_strip_of_the_house(self):
        x = self.u.box
        self.assertEqual(self.u.at.under, ('house', 'room'))   # the room opens into the house: one plan
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (8, 12, 4, 11))
        r, h = self.b.others['room'].box, self.b.box
        self.assertEqual((x.x1, x.z1), (max(h.x1, r.x1), max(h.z1, r.z1)))   # the plan's back right corner

    def test_its_floor_where_a_second_storey_would_be(self):
        x = self.u.box
        self.assertEqual(x.base, self.b.box.storey_base(1))
        self.assertEqual(self.u.at.floor_y, self.b.box.top + 1)
        self.assertEqual(name(self.w, 10, x.base - 1, 7), x.floor or x.walls)   # its floor over the rooms below

    def test_walls_over_the_walls_below(self):
        y = self.u.at.floor_y
        self.assertEqual(name(self.w, 10, y, 4), 'stone_bricks')      # the house's front wall carried up
        self.assertEqual(name(self.w, 10, y, 11), 'cobblestone')      # the room's back wall
        self.assertEqual(name(self.w, 12, y, 8), 'oak_log')           # the house's back right corner post, carried up
        self.assertEqual(name(self.w, 10, self.u.box.base, 4), 'spruce_planks')   # then its own walls

    def test_the_roofs_below_stop_round_it(self):
        top = self.b.box.top
        for x in range(8, 14):                                        # over it, and its eaves where its edge is the plan's
            for z in range(3, 13):
                self.assertFalse([y for y in range(top + 1, self.u.box.base - 1) if name(self.w, x, y, z)
                                  and 'oak_stairs' in name(self.w, x, y, z) and not name(self.w, x, y, z).startswith(
                                      'dark')], (x, z))
        self.assertEqual(name(self.w, 7, top + 3, 6), 'oak_slab')    # the house's ridge, running into its wall
        self.assertEqual(name(self.w, 7, top, 3), 'oak_stairs')      # and its eaves beside it
        room = self.b.others['room']
        self.assertFalse([p for p in self.w.blocks if self.w.get(*p).name.startswith('dark_oak')])   # the room has no roof
        self.assertIsNone(room.roof)

    def test_a_ladder_up_from_the_room(self):
        lad = self.u.ladder
        self.assertEqual(lad[0], (9, self.b.box.base, 10))
        self.assertEqual(lad[-1][1], self.u.box.base - 1)            # through its floor
        for x, y, z in lad:
            self.assertEqual(self.w.get(x, y, z).name, 'ladder')
            self.assertEqual(self.w.get(x, y, z).props['wall'], '+z')
            self.assertIsNotNone(self.w.get(x, y, z + 1))             # a wall behind it

    def test_the_wall_between_house_and_room_still_open(self):
        self.assertTrue(self.b.openings)
        self.assertIsNone(self.w.get(10, self.b.box.base + 1, 8))


class Step114bTwoStoreys(unittest.TestCase):
    def test_its_ladder_goes_on_up(self):
        b = compile_file(os.path.join(STEPS, 'step114b_two_storeys_over_part_of_the_plan.mason.yaml'))
        u = b.others['upper']
        self.assertEqual(u.box.storeys, 2)
        cols = {(x, z) for x, _, z in u.ladder}
        self.assertEqual(cols, {(9, 10)})                            # one column, from the room to the top storey
        ys = sorted(y for _, y, _ in u.ladder)
        self.assertEqual(ys, list(range(ys[0], ys[-1] + 1)))
        self.assertEqual(ys[-1], u.box.storey_base(1) - 1)

    def test_same_as_mason_lines(self):
        mason = TEXT.replace('upper walls: spruce', 'upper storeys: 2\nupper walls: spruce')
        a = compile_text(mason, 's.mason')
        b = compile_file(os.path.join(STEPS, 'step114b_two_storeys_over_part_of_the_plan.mason.yaml'))
        key = lambda bd: sorted((k, v.name, sorted(v.props.items())) for k, v in bd.world.items())   # noqa: E731
        self.assertEqual(key(a), key(b))


class OverOneHouse(unittest.TestCase):
    def test_over_part_of_one_house(self):
        b = compile_text(HOUSE)
        t = b.others['top']
        self.assertEqual(t.at.rect, (b.box.x0, b.box.x0 + 3, b.box.z0, b.box.z1))
        self.assertEqual(t.box.base, b.box.storey_base(1))
        self.assertTrue(t.ladder)

    def test_a_window_onto_a_roof_is_wall(self):
        b = compile_text(HOUSE)
        t = b.others['top']
        for x, y, z in t.windows.cells:
            out = x + (1 if x == t.box.x1 else -1 if x == t.box.x0 else 0), z + (1 if z == t.box.z1 else -1 if z == t.box.z0 else 0)
            self.assertIsNone(b.world.get(out[0], y, out[1]))


class Mistakes(unittest.TestCase):
    def check(self, old, new, said):
        with self.assertRaises(MasonError) as cm:
            compile_text(TEXT.replace(old, new), 's.mason')
        self.assertIn(said, str(cm.exception))

    def test_bigger_than_the_plan(self):
        self.check('upper box: 5 wide, 8 deep', 'upper box: 8 wide, 8 deep', 'make it no bigger')

    def test_over_nothing(self):
        self.check('upper box: 5 wide, 8 deep', 'upper box: 7 wide, 8 deep', 'would stand over nothing at x = 6, z = 9')

    def test_buildings_under_it_as_tall(self):
        self.check('room box: 5 wide, 4 deep, 4 tall', 'room box: 5 wide, 4 deep, 3 tall', 'must be as tall')

    def test_not_over_a_flat_roof(self):
        self.check('roof: gable, oak', 'roof: flat, oak', "stand it on the deck")

    def test_no_such_building(self):
        self.check('over the house, back right', 'over the barn, back right', "no building called 'barn'")

    def test_no_door_or_foundation(self):
        self.check('upper walls: spruce', 'upper walls: spruce\nupper foundation: raised, 1 high', 'has no foundation so far')

    def test_room_for_a_ladder(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(HOUSE.replace('top box: 4 wide, 6 deep', 'top box: 3 wide, 3 deep')
                         .replace('over the house, left', 'over the house'))
        self.assertIn('no wall for a ladder', str(cm.exception))

    def test_not_against_it(self):
        self.check('upper roof:', 'shed box: 3 wide, 2 deep, 3 tall\nshed at: against the upper, front\nupper roof:',
                   'stand it against a building on the ground')


if __name__ == '__main__':
    unittest.main()
