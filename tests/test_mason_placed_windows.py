"""Tests for windows at chosen blocks and rows (blockrender/mason/windows.py,
geometry.py, tower.py; the YAML mapping in yaml_form.py): `windows: front
at 3 and 8, back at 5, 2 tall`, `2 up`, `between the columns`, `left at
rows 2 and 7`, `slits in the towers at rows 6, 11 and 16`, and `windows:
{front: [3, 8], back: [5], tall: 2}`: steps 120 to 123b.

    python -m pytest -q tests/test_mason_placed_windows.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.to_mason import to_mason   # noqa: E402
from blockrender.mason.words import parse                              # noqa: E402
from blockrender.mason.yaml_form import parse_yaml                     # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nbox: 11 wide, 6 deep, 4 tall\nstoreys: 2\nwalls: stone bricks\ndoor: front, oak\n'


def step(name):
    return compile_file(os.path.join(STEPS, name))


def glazed(b, z=None, x=None):
    """The (x, y, z) of every window block in a wall plane."""
    return sorted(k for k, v in b.world.items() if v.name in ('glass_pane', 'iron_bars')
                  and (z is None or k[2] == z) and (x is None or k[0] == x))


class Step120AtChosenBlocks(unittest.TestCase):
    def test_the_front_and_back_at_their_blocks(self):
        b = step('step120_windows_at_chosen_blocks.mason.yaml')
        x = b.box
        self.assertEqual(b.windows.at, {'front': [3, 8], 'back': [5]})
        self.assertEqual(sorted({c[0] - x.x0 for c in b.windows.cells if c[2] == x.z0}), [3, 8])
        self.assertEqual(sorted({c[0] - x.x0 for c in b.windows.cells if c[2] == x.z1}), [5])
        self.assertFalse([c for c in b.windows.cells if c[0] in (x.x0, x.x1)])      # none in the sides
        self.assertEqual(sorted({c[1] for c in b.windows.cells}), [x.base + 1, x.storey_base(1) + 1])

    def test_the_yaml_twin_says_the_same(self):
        b = step('step120b_windows_at_chosen_blocks_in_yaml.mason.yaml')
        line = compile_text(HOUSE.replace('11 wide', '11 wide').replace('box:', 'foundation: raised, 1 high, cobblestone\nbox:')
                            + 'corners: oak logs\nroof: gable, oak\nwindows: front at 3 and 8, back at 5, '
                              '1 on each side, 2 tall, front at 3 and 7 upstairs, 2 wide upstairs\n')
        self.assertEqual(sorted(b.windows.cells), sorted(line.windows.cells))
        up = sorted(c[0] - b.box.x0 for c in b.windows.cells if c[2] == b.box.z0 and c[1] > b.box.base + 1)
        self.assertEqual(up, [3, 4, 7, 8])                           # pairs at 3 and 7 upstairs

    def test_yaml_mapping_text(self):
        for mapping, text in (('{front: [3, 8], back: [5], tall: 2}', 'front at 3 and 8, back at 5, 2 tall'),
                              ('{front: 2, up: 2}', '2 at the front, 2 up'),
                              ('{front: [3, 8], front rows: [1, 9]}', 'front at 3 and 8 at rows 1 and 9'),
                              ('{left rows: [2, 7], per wall: 1}', '1 per wall, left at rows 2 and 7'),
                              ('{between the columns: yes, tall: 2}', 'between the columns, 2 tall'),
                              ('{towers: [6, 11], slits: yes, per wall: 1}',
                               '1 per wall, slits in the towers at rows 6 and 11'),
                              ('{per wall: 1, front upstairs: [3, 7]}', '1 per wall, front at 3 and 7 upstairs')):
            with self.subTest(mapping):
                got = parse_yaml(f'buildings:\n  - box: 11 wide, 6 deep, 4 tall\n    windows: {mapping}\n')
                self.assertEqual(got['']['windows'][2], text)

    def test_the_lists_keep_their_commas(self):
        a = parse(HOUSE + 'windows: front at 2, 5 and 8, back at 5\n')['']['windows'][1]
        self.assertEqual(a.at, {'front': [2, 5, 8], 'back': [5]})

    def test_refused(self):
        for line, words in (('windows: front at 10', 'off the wall'),
                            ('windows: front at 5', 'where a door'),
                            ('windows: front at 3, 2 at the front', 'already given'),
                            ('windows: at 3 and 8', 'which wall'),
                            ('windows: slits at 3', 'slits go in the towers'),
                            ('windows: back between the columns', 'in front of the front wall'),
                            ('windows: between the columns', 'no columns'),
                            ('windows: front at 3 and 3', 'said twice'),
                            ('windows: 1 per wall, left at rows 2 upstairs', "leave out 'upstairs'")):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE + line + '\n')
        with self.assertRaisesRegex(MasonError, 'is one value'):
            compile_text('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    windows: {tall: [2]}\n', 'h.mason.yaml')


class Step121Up(unittest.TestCase):
    def test_two_up(self):
        b = step('step121_windows_up_over_a_base_course.mason.yaml')
        x = b.box
        self.assertEqual(sorted({c[1] for c in b.windows.cells}), [x.base + 2, x.storey_base(1) + 2])
        self.assertEqual(b.world.get(x.x0 + 3, x.base, x.z0).name, 'polished_andesite')   # the course, a row under it
        b2 = compile_text(HOUSE + 'windows: 1 per wall, 2 up, 1 up upstairs\n')
        self.assertEqual(sorted({c[1] for c in b2.windows.cells}), [b2.box.base + 2, b2.box.storey_base(1) + 1])

    def test_trim_follows_it(self):
        b = compile_text(HOUSE + 'windows: front at 3, 2 up, 2 tall\ntrim: deepslate bricks\n')
        x, y = b.box.x0 + 3, b.box.base + 2
        self.assertEqual([b.world.get(x, yy, b.box.z0).name for yy in (y - 1, y + 2)], ['deepslate_bricks'] * 2)

    def test_refused(self):
        with self.assertRaisesRegex(MasonError, 'less far up'):
            compile_text(HOUSE + 'windows: 1 per wall, 3 tall, 2 up\n')


class Step122BetweenTheColumns(unittest.TestCase):
    def test_a_pair_in_each_gap_but_the_doors(self):
        b = step('step122_windows_between_the_columns.mason.yaml')
        cols = sorted(x for x, _ in b.patio.posts)
        door = {x for x, _, _ in b.door.cells}
        front = sorted({c[0] for c in b.windows.cells if c[2] == b.box.z0 and c[1] == b.box.base + 1})
        gaps = [range(a + 1, c) for a, c in zip(cols, cols[1:]) if not door & set(range(a + 1, c))]
        self.assertEqual(front, sorted(x for g in gaps for x in g))
        self.assertEqual([b.world.get(x, b.box.base + 1, b.box.z0).name for x in front], ['iron_bars'] * len(front))
        towers = [k for k in glazed(b) if k[2] < b.box.z0]
        self.assertFalse(towers)                                     # the towers get none from the front's blocks


class Step123AtRows(unittest.TestCase):
    def test_each_face_at_its_rows(self):
        b = step('step123_windows_at_rows.mason.yaml')
        x = b.box
        self.assertEqual(sorted(c[1] - x.base for c in b.windows.cells if c[2] == x.z0), [6, 11])
        self.assertEqual(sorted(c[1] - x.base for c in b.windows.cells if c[0] == x.x0), [2, 7])
        self.assertEqual(sorted(c[1] - x.base for c in b.windows.cells if c[0] == x.x1), [1, 10])

    def test_refused(self):
        with self.assertRaisesRegex(MasonError, 'runs into the floor'):
            compile_text(HOUSE + 'windows: 2 tall, left at rows 3\n')

    def test_slits_in_the_towers(self):
        b = step('step123b_slits_in_the_towers.mason.yaml')
        self.assertEqual(b.windows.rows, {'towers': [6, 11, 16]})
        for tb, place in zip(b.tower.boxes, b.tower.places):
            front = 'front' in place
            mid = tb.x0 + tb.width // 2
            z = tb.z0 if front else tb.z1
            got = sorted(y for (xx, y, zz), v in b.world.items() if (xx, zz) == (mid, z) and v.name == 'iron_bars')
            self.assertEqual(got, [b.box.base + r + k for r in (6, 11, 16) for k in (0, 1)], place)
        with self.assertRaisesRegex(MasonError, 'out of the tower'):
            path = os.path.join(STEPS, 'step123b_slits_in_the_towers.mason.yaml')
            compile_text(to_mason(open(path).read(), path).replace('rows 6, 11 and 16', 'rows 6 and 30'))


if __name__ == '__main__':
    unittest.main()
