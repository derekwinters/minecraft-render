"""Tests for recessed panels between corner pilasters and a foot more than
a row high (blockrender/mason/walls.py; `walls: stone bricks, cobblestone
2 high at the foot, 3 thick, panels recessed 1 between pilasters 3 wide`):
steps 129 and 129b and the ward keep's tiers.

    python -m pytest -q tests/test_mason_panels.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.yaml_form import parse_yaml                       # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
KEEP = os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'keep_tiers.mason')
HOUSE = 'site: 1x1 chunks\nbox: 11 wide, 11 deep, 5 tall\n'


class Step129RecessedPanels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STEPS, 'step129_recessed_panels.mason.yaml'))

    def test_the_panels_set_back_between_the_pilasters(self):
        w, x = self.b.world, self.b.box
        y = x.base + 3
        for i in range(3):                              # the pilaster, the corner in it, at the face
            self.assertIsNotNone(w.get(x.x0 + i, y, x.z0))
            self.assertIsNotNone(w.get(x.x1 - i, y, x.z1))
        self.assertIsNone(w.get(x.x0 + 3, y, x.z0))     # the panel a block back
        self.assertIsNotNone(w.get(x.x0 + 3, y, x.z0 + 1))
        self.assertIsNone(w.get(x.x0, y, x.z0 + 5))     # on the sides too
        self.assertIsNotNone(w.get(x.x0, x.base, x.z0 + 5))   # the foot row stays at the face

    def test_the_windows_set_back_with_the_panel(self):
        w, x = self.b.world, self.b.box
        y = x.base + 1                                  # the ground storey's windows' lowest row
        self.assertEqual(w.get(x.x0 + 4, y, x.z0 + 1).name, 'glass_pane')
        self.assertIsNone(w.get(x.x0 + 4, y, x.z0))
        self.assertIsNone(w.get(x.x0 + 4, y, x.z0 + 2))   # the opening on through the wall behind

    def test_the_door_set_back_whole(self):
        w = self.b.world
        cells = [(c[0], c[1], c[2]) for c in self.b.door.cells]
        for cx, cy, cz in cells:
            self.assertIsNone(w.get(cx, cy, cz))
            self.assertTrue(w.get(cx, cy, cz + 1).name.endswith('_door'))
            self.assertTrue(w.get(cx, cy + 1, cz + 1).name.endswith('_door'))

    def test_each_tier_its_own(self):
        w, x = self.b.world, self.b.box
        up = x.storey_box(1)
        y0 = x.storey_base(1)
        self.assertIsNotNone(w.get(up.x0 + 3, y0, up.z0))       # the tier's lowest row at the face
        self.assertIsNone(w.get(up.x0 + 3, y0 + 1, up.z0))      # its panel from the row above
        self.assertIsNotNone(w.get(up.x0 + 3, y0 + x.height_of(1), up.z0))   # the floor under the roof at the face

    def test_the_yaml_says_the_line(self):
        with open(os.path.join(STEPS, 'step129_recessed_panels.mason.yaml')) as f:
            facts = parse_yaml(f.read())
        self.assertEqual(facts['']['walls'][2],
                         'stone bricks, cobblestone at the foot, 3 thick, panels recessed 1 between pilasters 3 wide')

    def test_refused(self):
        for text, words in ((HOUSE + 'walls: stone bricks, panels recessed 1 between pilasters 2 wide\n', 'thicker'),
                            (HOUSE + 'walls: stone bricks, 3 thick, panels recessed 1\n', 'pilasters'),
                            (HOUSE + 'walls: stone bricks, 3 thick, panels recessed 1 between pilasters 6 wide\n',
                             'no panel'),
                            (HOUSE + 'walls: stone bricks, 3 thick, panels recessed 1 between pilasters 2 wide\n'
                                     'corners: oak logs, standing out\n', 'standing out'),
                            (HOUSE + 'walls: stone bricks, recessed\n', 'standing out')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


class Step129bFootTwoHigh(unittest.TestCase):
    def test_two_rows_of_cobblestone_and_the_panels_above(self):
        b = compile_file(os.path.join(STEPS, 'step129b_foot_two_high.mason.yaml'))
        w, x = b.world, b.box
        self.assertEqual(x.foot_rows, 2)
        for y in (x.base, x.base + 1):
            self.assertTrue(w.get(x.x0 + 3, y, x.z0).name.endswith('cobblestone'))
        self.assertIsNone(w.get(x.x0 + 3, x.base + 2, x.z0))

    def test_the_line_and_yaml_agree(self):
        line = compile_text(HOUSE + 'walls: stone bricks, cobblestone 2 high at the foot\n')
        yaml = compile_text('site: 1x1 chunks\nbuildings:\n  - box: 11 wide, 11 deep, 5 tall\n'
                            '    walls: {block: stone bricks, foot: cobblestone, foot rows: 2}\n',
                            src='house.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(yaml.world.items()))
        w, x = line.world, line.box
        self.assertEqual(w.get(x.x0 + 2, x.base + 1, x.z0).name, 'cobblestone')
        self.assertEqual(w.get(x.x0 + 2, x.base + 2, x.z0).name, 'stone_bricks')

    def test_refused(self):
        for text, words in ((HOUSE + 'walls: stone bricks, cobblestone 5 high at the foot\n', '1 to 4'),
                            (HOUSE + 'walls: stone bricks, cobblestone 2 high at the foot 3 high\n', 'once')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


class KeepPanels(unittest.TestCase):
    def test_the_base_tier_panels_and_base_course(self):
        b = compile_file(KEEP)
        w, x = b.world, b.box
        self.assertEqual((x.panels, x.pilasters, x.foot_rows), (1, 3, 2))
        self.assertIsNone(w.get(x.x0 + 10, 5, x.z1))     # as the ward keep: the back panel cleared y 2..21
        self.assertIsNotNone(w.get(x.x0 + 10, 5, x.z1 - 1))
        self.assertIsNotNone(w.get(x.x0 + 2, 5, x.z1))   # PILASTER_W 3
        self.assertTrue(w.get(x.x0 + 10, 1, x.z1).name.endswith('cobblestone'))   # BASE_COURSE 2


if __name__ == '__main__':
    unittest.main()
