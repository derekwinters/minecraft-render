"""The words that say the armory and the banks block for block: a plinth
and buttresses along named walls, corbels under the eaves, a chimney from
the eaves, a door's threshold and torches, a lintel over a door's head,
quoins over the bands and none on a set-back tier, a band below the
set-backs, floor lines, solid towers banded at the top with rooms and a
stair tower, switching-back stairs from a storey, a 2-thick partition with
a vault door and a floor beyond it, furniture in a patch and in a tower's
room, frames holding things in turn, and a [house] change in a variant.

    python -m pytest -q tests/test_mason_words_batch5.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402
from blockrender.mason.variant import compile_variant                 # noqa: E402

BARE = 'theme: greymantle\nsite: 1x1 chunks\nbox: 8 wide, 8 deep, 4 tall\n'
HOUSE = BARE + 'door: front\n'
BANK = ('theme: greymantle\nsite: 2x1 chunks\nbox: 20 wide, 11 deep, 6, 4 and 4 tall\nstoreys: 3\n'
        'walls: stone bricks, deepslate brick band 1 high at every floor\nfloor: polished andesite, stone bricks '
        'upstairs, 2 thick\ndoor: front\n'
        'tower: every corner, 5 wide, 23 tall, standing out, crenellated, solid, rooms on storeys 2 and 3, '
        'the back left one a stair tower to storey 2\n')


def names(b):
    return [blk.name for _, blk in b.world.items()]


def at(b, x, y, z):
    got = b.world.get(x, y, z)
    return got.name if got else None


class PlinthAndButtresses(unittest.TestCase):
    def test_a_plinth_steps_up_to_the_named_walls(self):
        b = compile_text(HOUSE + 'plinth: cobblestone, at the back and sides\n')
        x = b.box
        self.assertEqual(at(b, x.x0 + 3, x.base, x.z1 + 1), 'cobblestone')
        self.assertEqual(at(b, x.x0 + 3, x.base + 1, x.z1 + 1), 'cobblestone_stairs')
        self.assertIsNone(at(b, x.x0 + 2, x.base, x.z0 - 1))             # not at the front

    def test_buttresses_from_the_ground_with_a_foot(self):
        b = compile_text(HOUSE + 'buttresses: 4 high, from the ground, deepslate bricks 2 high at the foot, '
                                 'at 2 and 5 from the left, at the back\n')
        x = b.box
        for a in (2, 5):
            self.assertEqual(at(b, x.x0 + a, 0, x.z1 + 1), 'deepslate_bricks')
            self.assertEqual(at(b, x.x0 + a, 4, x.z1 + 1), 'stone_brick_stairs')

    def test_buttresses_need_a_place(self):
        with self.assertRaises(MasonError):
            compile_text(HOUSE + 'buttresses: 4 high, at the back\n')


class EavesAndDoors(unittest.TestCase):
    def test_corbels_under_the_eaves(self):
        plain = compile_text(HOUSE + 'roof: gable, stone bricks\n')
        b = compile_text(HOUSE + 'roof: gable, stone bricks, eaves on stone brick corbels\n')
        tops = [p for p, blk in b.world.items() if blk.name == 'stone_brick_stairs' and blk.props.get('half') == 'top']
        self.assertGreater(len(tops), len([p for p, blk in plain.world.items() if blk.name == 'stone_brick_stairs'
                                           and blk.props.get('half') == 'top']))

    def test_a_threshold_and_torches_beside_the_door(self):
        b = compile_text(BARE + 'door: front, polished andesite threshold, torches beside it\n')
        (x, y, z), = b.door.cells
        self.assertEqual(at(b, x, y - 1, z), 'polished_andesite')
        self.assertEqual(names(b).count('wall_torch') + names(b).count('torch'), 2)

    def test_the_lintel_over_the_door_head(self):
        b = compile_text(BARE + 'door: front, chiseled stone brick head\ntrim: polished andesite, over the door head\n')
        (x, y, z), = b.door.cells
        self.assertEqual(at(b, x, y + 2, z), 'chiseled_stone_bricks')
        self.assertEqual(at(b, x, y + 3, z), 'polished_andesite')

    def test_over_the_door_head_needs_a_head(self):
        with self.assertRaises(MasonError):
            compile_text(HOUSE + 'trim: polished andesite, over the door head\n')


class FloorsAndBands(unittest.TestCase):
    def test_floor_lines_skip_nothing_but_doorways(self):
        b = compile_text(HOUSE + 'floor: polished andesite, lines of polished diorite every 4\n')
        x = b.box
        lined = [(px, pz) for (px, py, pz), blk in b.world.items() if py == x.base - 1 and blk.name == 'polished_diorite']
        self.assertTrue(lined and all((px + pz) % 4 == 0 for px, pz in lined))

    def test_the_band_below_the_set_backs(self):
        text = ('theme: greymantle\nsite: 2x1 chunks\nbox: 20 wide, 9 deep, 4 tall\nstoreys: 3, set back 4 at the '
                'sides every 2 storeys\nwalls: stone bricks, deepslate brick band 1 high at every floor{}\n'
                'floor: 2 thick\n')
        up, below = compile_text(text.format('')), compile_text(text.format(', band below the set-backs'))
        x = below.box
        y = x.storey_base(2) - 2                                            # the set-back floor's lower row
        self.assertEqual(at(below, x.x0 + 1, y, x.z0), 'deepslate_bricks')   # round the tier below
        self.assertNotEqual(at(up, x.x0 + 1, y, x.z0), 'deepslate_bricks')

    def test_no_quoins_on_the_set_back_tier(self):
        text = ('theme: greymantle\nsite: 2x1 chunks\nbox: 20 wide, 9 deep, 4 tall\nstoreys: 3, set back 4 at the '
                'sides every 2 storeys\nfloor: 2 thick\ncorners: polished andesite, every other row{}\n')
        b = compile_text(text.format(', none on the set-back tiers'))
        top = b.box.storey_box(2)
        self.assertFalse(any(at(b, top.x0, y, top.z0) == 'polished_andesite' for y in range(b.box.storey_base(2), top.top)))
        self.assertTrue(any(at(b, b.box.x0, y, b.box.z0) == 'polished_andesite' for y in range(0, 6)))


class Towers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_text(BANK + 'stairs: stone bricks, switching back, from storey 2, 3 from the left, '
                                    'top step in the floor\n')

    def test_rooms_in_the_solid_towers(self):
        rooms = self.b.box.tower_rooms
        self.assertEqual(sorted(storey for _, storey in rooms), [1, 1, 1, 2, 2, 2])   # three towers, two storeys
        (x0, x1, z0, z1) = next(iter(rooms.values()))
        y = self.b.box.storey_base(1)
        self.assertTrue(all(at(self.b, x, y, z) is None for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)))

    def test_the_stair_tower_climbs_round_a_newel(self):
        treads = [p for p, blk in self.b.world.items() if blk.name == 'stone_brick_stairs'
                  and p[0] < self.b.box.x0 + 3 and p[2] > self.b.box.z1 - 3]
        self.assertEqual(len(treads), self.b.box.storey_base(1) - self.b.box.base)

    def test_switching_back_from_storey_2_only(self):
        x = self.b.box
        flight = [p for p, blk in self.b.world.items() if blk.name == 'stone_brick_stairs' and p[2] == x.z1 - 1
                  and x.x0 + 3 < p[0] < x.x1 - 3]
        self.assertEqual(len(flight), x.storey_base(2) - x.storey_base(1))   # the top one in the floor
        self.assertTrue(all(p[1] >= x.storey_base(1) for p in flight))
        self.assertFalse([p for p, blk in self.b.world.items() if blk.name == 'ladder'])

    def test_from_a_storey_the_house_has_not(self):
        with self.assertRaises(MasonError):
            compile_text(BANK + 'stairs: stone bricks, switching back, from storey 3\n')

    def test_a_stair_tower_is_5_wide(self):
        with self.assertRaises(MasonError):
            compile_text(BANK.replace('5 wide', '3 wide'))


class VaultsAndFurniture(unittest.TestCase):
    def test_a_2_thick_vault_wall_with_its_recess_and_floor(self):
        b = compile_text(BANK + 'partition: 5 from left, 2 thick, on storey 3, vault door 3 from front, entered from '
                                'the left, deepslate bricks, floored beyond with polished deepslate\n')
        x = b.box
        y = x.storey_base(2)
        near, far, pier = x.x0 + 1 + 5, x.x0 + 1 + 6, x.z0 + 1 + 3
        self.assertEqual(at(b, far, y, pier), 'iron_block')
        self.assertIsNone(at(b, near, y, pier))                             # the recess
        self.assertEqual(at(b, near, y - 1, pier), 'polished_deepslate')
        self.assertEqual(at(b, far + 3, y - 1, pier), 'polished_deepslate')  # the vault's floor
        self.assertEqual(at(b, near - 2, y - 1, pier), 'stone_bricks')        # not before it

    def test_a_patch_and_a_thing_in_a_tower_room(self):
        b = compile_text(BANK + 'furniture: polished deepslate, 2 from left, 1 from front, 3 long, 2 deep, in the floor, '
                                'upstairs\nfurniture: barrel, 0 from left, 0 from front, in the front right tower, upstairs\n')
        x = b.box
        y = x.storey_base(1) - 1
        self.assertEqual(sum(at(b, x.x0 + 1 + 2 + i, y, x.z0 + 1 + 1 + j) == 'polished_deepslate'
                             for i in range(3) for j in range(2)), 6)
        x0, _, z0, _ = b.box.tower_rooms[('front right', 1)]
        self.assertEqual(at(b, x0, x.storey_base(1), z0), 'barrel')

    def test_frames_holding_things_in_turn(self):
        b = compile_text(HOUSE + 'furniture: barrel, 1 from left, 1 from front, 3 long, 2 deep, topped with item frame, '
                                 'holding arrow then food then paper then wheat then lapis then leather\n')
        x = b.box
        got = [b.world.get(x.x0 + 2 + i, 1, x.z0 + 2 + j).props.get('item') for j in range(2) for i in range(3)]
        self.assertEqual(got, ['arrow', 'food', 'paper', 'wheat', 'lapis', 'leather'])

    def test_frames_in_turn_one_for_each(self):
        with self.assertRaises(MasonError) as e:
            compile_text(HOUSE + 'furniture: barrel, 1 from left, 1 from front, 3 long, topped with item frame, '
                                 'holding arrow then food\n')
        self.assertIn('one for each', str(e.exception))

    def test_a_tower_with_no_room_there(self):
        with self.assertRaises(MasonError):
            compile_text(BANK + 'furniture: barrel, 0 from left, 0 from front, in the front right tower\n')


class VariantHouse(unittest.TestCase):
    def test_a_variant_changes_a_house_line(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, 'hut.mason'), 'w') as f:
                f.write(HOUSE + 'roof: gable, stone bricks\n')
            with open(os.path.join(d, 'hut_b.variant.toml'), 'w') as f:
                f.write('of = "hut.mason"\nname = "hut_b"\n[house]\nplinth = "cobblestone, at the back and sides"\n')
            b = compile_variant(os.path.join(d, 'hut_b.variant.toml'))
            self.assertIn('cobblestone_stairs', names(b))


if __name__ == '__main__':
    unittest.main()
