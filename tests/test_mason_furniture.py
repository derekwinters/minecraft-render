"""The words `furniture:` and `sign:` (furniture.py): things in a
building's rooms, placed in the room's own coordinates, and signs on its
walls outside; their YAML form, their round trip through to-yaml and
to-mason, their mistakes, and the room views a furnished building gets.

    python -m pytest -q tests/test_mason_furniture.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                    # noqa: E402
from blockrender.mason.furniture import read_furniture, read_sign          # noqa: E402
from blockrender.mason.load import load, settings                         # noqa: E402
from blockrender.mason.pictures import plan, select                       # noqa: E402
from blockrender.mason.to_mason import to_mason                           # noqa: E402
from blockrender.mason.words import parse                                 # noqa: E402
from blockrender.mason.yaml_form import parse_yaml                        # noqa: E402
from blockrender.mason.yaml_parts import split, text_of                   # noqa: E402

# a room x 1..7, z 1..5 inside the walls (box x 0..8, z 0..6), the door at x 4
HOUSE = ('box: 9 wide, 7 deep, 4 tall\nstoreys: 2\nat: 0 from left, 0 from front\ndoor: front\n'
         'roof: gable, oak\n')
BAKERY = os.path.join(ROOT, 'scenes', 'greymantle', 'bakery', 'bakery.mason.yaml')


def house(*lines):
    return compile_text(HOUSE + ''.join(line + '\n' for line in lines))


class Reading(unittest.TestCase):
    def test_an_oven(self):
        t = read_furniture('t', 1, 'oven, bricks, 0 from left, 2 from front, facing front, on polished andesite')
        self.assertEqual((t.what, t.block, t.left, t.front, t.facing, t.base),
                         ('oven', 'bricks', 0, 2, 'front', 'polished_andesite'))

    def test_a_bed_by_its_block(self):
        t = read_furniture('t', 1, 'red bed, 3 from left, 3 from front, upstairs, facing right')
        self.assertEqual((t.what, t.block, t.storey, t.facing), ('bed', 'red_bed', 1, 'right'))

    def test_a_row_of_blocks_topped(self):
        t = read_furniture('t', 1, 'barrels, 1 from left, 0 from front, 3 long, topped with cake and candle')
        self.assertEqual((t.what, t.block, t.long, t.topped), ('block', 'barrel', 3, ['cake', 'candle']))

    def test_a_lantern_standing(self):
        t = read_furniture('t', 1, 'lantern, 2 from left, 0 from front, floor +1, standing')
        self.assertEqual((t.what, t.up, t.standing), ('lantern', 1, True))

    def test_mistakes(self):
        for line, says in (('ovn, 0 from left, 0 from front', "Did you mean 'oven'"),
                           ('oven, 0 from left', 'from the left wall and from the front wall'),
                           ('oven, 0 from left, 0 from front, 3 long', 'its own size'),
                           ('bed, white wool, 0 from left, 0 from front', 'not a bed'),
                           ('barrel rack, 0 from left, 0 from front, 2 long, 2 deep', 'a row runs one way'),
                           ('chest, 0 from left, 0 from front, 2 times', 'how far apart'),
                           ('chest, 0 from left, 0 from front, 2 apart', 'say how many times')):
            with self.subTest(line), self.assertRaises(MasonError) as e:
                read_furniture('t', 1, line)
            self.assertIn(says, str(e.exception))

    def test_signs(self):
        s = read_sign('t', 1, 'hanging, spruce, front, 6 from left')
        self.assertEqual((s.kind, s.block, s.wall, s.at), ('hanging', 'spruce_hanging_sign', 'front', 6))
        s = read_sign('t', 1, 'banner, red, front, 3 from left, at row 2')
        self.assertEqual((s.kind, s.block, s.row), ('banner', 'red_banner', 2))
        with self.assertRaises(MasonError) as e:
            read_sign('t', 1, 'banner, rd, front, 3 from left')
        self.assertIn("Did you mean 'red'", str(e.exception))

    def test_the_words_other_names(self):
        """'furnishings:' is 'furniture:', a misspelt word is guessed, and
        each line of it is a thing of its own."""
        facts = parse(HOUSE + 'furnishings: chest, 0 from left, 0 from front\n'
                              'furniture: barrel, 1 from left, 0 from front\n')['']
        self.assertEqual({k for k in facts if k.startswith('furniture')}, {'furniture', 'furniture 2'})
        with self.assertRaises(MasonError) as e:
            parse(HOUSE + 'furnture: chest, 0 from left, 0 from front\n')
        self.assertIn("Did you mean 'furniture'", str(e.exception))


class Building(unittest.TestCase):
    def test_the_oven(self):
        """3 wide, 2 deep: the fire lit in the mouth, an upside-down stair
        over it, a chamber behind, a dome of stairs, the base's block."""
        b = house('furniture: oven, bricks, 2 from left, 3 from front, on polished andesite')
        w = b.world
        fire = w.get(4, 0, 4)                         # x 3..5, z 4..5; the mouth at x 4, z 4
        self.assertEqual((fire.name, fire.props.get('lit')), ('campfire', True))
        arch = w.get(4, 1, 4)
        self.assertEqual((arch.name, arch.props.get('half'), arch.props.get('facing')), ('brick_stairs', 'top', '+z'))
        self.assertIsNone(w.get(4, 0, 5))             # the chamber
        self.assertEqual(w.get(3, 0, 4).name, 'polished_andesite')
        self.assertEqual(w.get(3, 1, 4).name, 'bricks')
        self.assertEqual([w.get(x, 2, 4).props.get('facing') for x in (3, 4, 5)], ['+x', '+z', '-x'])

    def test_an_oven_facing_left(self):
        b = house('furniture: oven, 0 from left, 1 from front, facing left')
        fire = [p for p, blk in b.world.items() if blk.name == 'campfire']
        self.assertEqual(fire, [(1, 0, 3)])           # x 1..2, z 2..4: the mouth on its left, in the middle

    def test_bed_chest_lantern(self):
        b = house('furniture: red bed, 2 from left, 4 from front, upstairs, facing right',
                  'furniture: chest, 4 from left, 4 from front, upstairs, facing front',
                  'furniture: lantern, 3 from left, 2 from front')
        w, y = b.world, b.box.storey_base(1)
        self.assertEqual((w.get(3, y, 5).props['part'], w.get(4, y, 5).props['part']), ('foot', 'head'))
        self.assertEqual(w.get(5, y, 5).props['facing'], '-z')
        lamp = [p for p, blk in w.items() if blk.name == 'lantern']
        self.assertEqual(lamp, [(4, y - 2, 3)])       # under the floor above (its blocks at y - 1)
        self.assertTrue(w.get(4, y - 2, 3).props['hanging'])

    def test_the_counter_topped_in_turn(self):
        b = house('furniture: counter, 1 from left, 2 from front, 3 long, topped with cake and candle')
        self.assertEqual([b.world.get(x, 1, 3).name for x in (2, 3, 4)], ['cake', 'candle', 'cake'])
        self.assertEqual(b.world.get(2, 0, 3).name, 'spruce_planks')

    def test_signs_on_the_wall(self):
        b = house('sign: banner, red, front, 2 from left, at row 2', 'sign: hanging, spruce, front, 6 from left')
        w = b.world
        self.assertEqual((w.get(2, 2, -1).name, w.get(2, 2, -1).props['wall']), ('red_banner', '+z'))
        self.assertEqual(w.get(6, 3, -1).name, 'spruce_fence')
        self.assertEqual((w.get(6, 2, -1).name, w.get(6, 2, -1).props['facing']), ('spruce_hanging_sign', '-x'))

    def test_mistakes(self):
        for lines, says in ((['furniture: oven, 6 from left, 0 from front'], "doesn't fit in the room"),
                            (['furniture: chest, 3 from left, 0 from front'], 'just inside the front door'),
                            (['furniture: chest, 0 from left, 4 from front'], 'already ladder'),
                            (['furniture: barrels, 0 from left, 0 from front, 5 high'], 'too tall'),
                            (['furniture: chest, 0 from left, 0 from front, on storey 3'], 'has 2 storeys'),
                            (['furniture: chest, 0 from left, 4 from front, upstairs'], 'where the ladder comes up'),
                            (['furniture: chest, 1 from left, 1 from front',
                              'furniture: barrel, 1 from left, 1 from front'], 'already chest'),
                            (['furniture: chest, 1 from left, 1 from front, lit'], "'lit' lights"),
                            (['sign: banner, red, front, 9 from left'], 'say at most 8'),
                            (['sign: banner, red, front, 1 from left, at row 4'], 'say a row from 1 to 3')):
            with self.subTest(lines), self.assertRaises(MasonError) as e:
                house(*lines)
            self.assertIn(says, str(e.exception))
            self.assertIn("'furniture" if lines[0].startswith('furniture') else "'sign", str(e.exception))


class YamlForm(unittest.TestCase):
    def test_parts_round_trip(self):
        for word, text in (('furniture', 'oven, bricks, 0 from left, 2 from front, facing front, on polished andesite'),
                           ('furniture', 'counter, spruce planks, 1 from left, 2 from front, 3 long, topped with '
                                         'candle and cake'),
                           ('furniture', 'lantern, 2 from left, 3 from front, upstairs, floor +1, standing'),
                           ('sign', 'banner, red, front, 3 from left, at row 2')):
            with self.subTest(text):
                parts = split(word, text)
                self.assertIsNotNone(parts)
                self.assertEqual(text_of(word, parts), text)

    def test_a_list_of_mappings_and_lines(self):
        """In YAML a list, each thing a line's text or a mapping of its parts:
        the same facts as the Mason lines."""
        yaml = ('buildings:\n  - name: house\n    box: {wide: 9, deep: 7, tall: 4}\n    storeys: 2\n'
                '    door: front\n    furniture:\n'
                '      - {thing: oven, block: bricks, left: 2, front: 3}\n'
                '      - chest, 0 from left, 0 from front, upstairs\n')
        mason = ('box: 9 wide, 7 deep, 4 tall\nstoreys: 2\ndoor: front\n'
                 'furniture: oven, bricks, 2 from left, 3 from front\n'
                 'furniture: chest, 0 from left, 0 from front, upstairs\n')
        got = parse_yaml(yaml, 't.mason.yaml')['']
        want = parse(mason)['']
        self.assertEqual({k: v[2] for k, v in got.items()}, {k: v[2] for k, v in want.items()})
        self.assertEqual(to_mason(yaml, 't.mason.yaml').count('furniture: '), 2)

    def test_a_guessed_key(self):
        """A mapping's key the word lacks is said, with the word's keys."""
        with self.assertRaises(MasonError) as e:
            parse_yaml('buildings:\n  - name: house\n    box: {wide: 9, deep: 7, tall: 4}\n    furniture:\n'
                       '      - {thing: oven, lft: 2, front: 3}\n', 't.mason.yaml')
        self.assertIn('left', str(e.exception))


def views_of(*lines):
    """{name: View} of HOUSE with these lines, from a file of its own."""
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'room.mason')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(HOUSE + ''.join(line + '\n' for line in lines))
        b = load(path)
        return {v.name: v for v in plan(b, settings(b.path))}


class RoomViews(unittest.TestCase):
    def test_a_furnished_house_shows_its_rooms(self):
        views = views_of('furniture: oven, 2 from left, 3 from front',
                         'furniture: red bed, 2 from left, 4 from front, upstairs, facing right')
        self.assertTrue(all(views[n].standard for n in ('rooms', 'rooms_plan', 'rooms_upstairs')))
        self.assertEqual(views['rooms'].options['clip'], {'y': (None, 3), 'z': (1, 6), 'x': (1, 8)})
        self.assertEqual(views['rooms_plan'].options['clip']['y'], (None, 1))
        self.assertEqual(views['rooms_upstairs'].options['clip']['y'], (4, 8))   # its floor, then its 4 rows
        self.assertTrue(any(lb.text.startswith('Oven') for lb in views['rooms'].labels))
        self.assertFalse(any('bed' in lb.text.lower() for lb in views['rooms'].labels))   # upstairs: its own view

    def test_no_furniture_no_room_views(self):
        self.assertFalse([n for n in views_of() if n.startswith('rooms')])

    def test_the_bakery(self):
        b = load(BAKERY)
        s = settings(b.path)
        views = {v.name: v for v in select(plan(b, s), 'standard')}   # the room views too (not published)
        texts = {n: {lb.text for lb in views[n].labels} for n in views}
        self.assertTrue(any(t.startswith('Oven') for t in texts['rooms_bakehouse']))   # each thing by name
        self.assertTrue(any(t.startswith('Red bed') for t in texts['rooms_upstairs']))
        self.assertTrue(any(t.startswith('Sign: hanging') for t in texts['iso'] | texts['front']))
        fires = [p for p, blk in b.world.items() if blk.name == 'campfire']
        self.assertEqual(fires, [(10, 0, 8)])         # in the oven's mouth, the chimney's foot behind


if __name__ == '__main__':
    unittest.main()
