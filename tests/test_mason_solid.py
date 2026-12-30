"""Tests for Mason's solid towers and roofs (blockrender/mason/tower.py,
roof.py; `tower: ..., solid`, `roof: ..., spire, ..., solid`): steps 115
and 115b.

    python -m pytest -q tests/test_mason_solid.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.roof import deck_spire_square                   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = """site: 1x1 chunks
box: 11 wide, 11 deep, 4 tall
storeys: 2
walls: stone bricks
"""


class Step115SolidTowers(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step115_solid_towers.mason.yaml'))

    def test_as_read(self):
        self.assertTrue(self.b.tower.solid)
        self.assertFalse(self.b.roof.solid)

    def test_each_tower_filled_from_its_foot_to_its_top(self):
        w = self.b.world
        for tb in self.b.tower.boxes:
            for y in range(tb.base, tb.top + 1):
                self.assertEqual(w.get(tb.x0 + 1, y, tb.z0 + 1).name, 'stone_bricks', (tb.x0, y))
            self.assertIsNone(w.get(tb.x0 + 1, tb.top + 1, tb.z0 + 1))   # a gap between the merlons over it

    def test_no_windows_in_a_solid_tower(self):
        tbs = self.b.tower.boxes
        inside = lambda c: any(t.x0 <= c[0] <= t.x1 and t.z0 <= c[2] <= t.z1 for t in tbs)   # noqa: E731
        self.assertFalse([c for c in self.b.windows.cells if inside(c)])

    def test_a_hollow_tower_unchanged(self):
        text = HOUSE + 'tower: every corner, 3 wide, 3 storeys, standing out, crenellated\n'
        tb = compile_text(text).tower.boxes[0]
        self.assertIsNone(compile_text(text).world.get(tb.x0 + 1, tb.base + 1, tb.z0 + 1))

    def test_refused(self):
        for line, words in (('tower: front left, 3 wide, 3 storeys, outside, solid', 'doorways'),
                            ('tower: front left, 3 wide, 6 tall, corbelled, solid', 'corbelled'),
                            ('tower: every corner, 3 wide, 3 storeys, not solid', 'hollow already'),
                            ('roof: flat, oak, solid', 'one layer'),
                            ('roof: gable, oak, not solid', 'hollow already')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE + 'roof: gable, oak\n' * ('roof' not in line) + line + '\n')


class RefinementAfterStep115(unittest.TestCase):
    def test_the_spire_filled_down_to_the_drum(self):
        b = compile_file(os.path.join(STEPS, 'step115b_solid_spire.mason.yaml'))
        r, w = b.roof, b.world
        self.assertTrue(r.solid)
        top = b.box.storey_box(b.box.storeys - 1)
        x0, z0, d = deck_spire_square(top, r)
        y0 = r.ridge_y + r.drum + 1                       # the spire's first row, over the drum
        for y in range(y0, r.spire_top):
            self.assertEqual(w.get(x0 + d // 2, y, z0 + d // 2).name, 'deepslate_tiles', y)
        self.assertEqual(w.get(x0 + 1, y0, z0 + 1).name, 'deepslate_tiles')

    def test_a_solid_hip_roof_and_cone(self):
        w = compile_text(HOUSE + 'roof: hip, oak, solid\n').world
        self.assertEqual(w.get(5, 9, 5).name, 'oak_planks')           # no attic under the slopes
        self.assertIsNone(compile_text(HOUSE + 'roof: hip, oak\n').world.get(5, 9, 5))
        w = compile_text(HOUSE + 'plan: round\nroof: spire, deepslate tiles, solid\n').world
        self.assertEqual(w.get(5, 10, 5).name, 'deepslate_tiles')

    def test_yaml_form(self):
        b = compile_text('box: 11 wide, 11 deep, 4 tall\ntower: every corner, 3 wide, 3 storeys, standing out, '
                         'solid\n')
        y = compile_text('buildings:\n  - box: {wide: 11, deep: 11, tall: 4}\n    tower: every corner, 3 wide, '
                         '3 storeys, standing out, solid\n', 'x.mason.yaml')
        self.assertEqual(sorted(dict(b.world.items())), sorted(dict(y.world.items())))
        self.assertTrue(y.tower.solid)


if __name__ == '__main__':
    unittest.main()
