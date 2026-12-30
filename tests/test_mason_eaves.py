"""Tests for Mason's eaves above the walls (blockrender/mason/roof.py;
`roof: gable, oak, eaves above the walls`): step 117.

    python -m pytest -q tests/test_mason_eaves.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nwalls: stone bricks\n'


class Step117EavesAboveTheWalls(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step117_eaves_above_the_walls.mason.yaml'))
        self.plain = compile_text(HOUSE + 'roof: gable, oak\n')

    def test_as_read(self):
        self.assertTrue(self.b.roof.eaves_up)
        self.assertFalse(self.plain.roof.eaves_up)

    def test_the_eaves_a_row_over_the_walls_top(self):
        x, w = self.b.box, self.b.world
        mid = x.x0 + 3
        self.assertIsNone(w.get(mid, x.top, x.z0 - 1))                    # nothing level with the walls' top
        self.assertEqual(w.get(mid, x.top + 1, x.z0 - 1).name, 'oak_stairs')   # the eave a row up
        self.assertEqual(self.plain.world.get(mid, x.top, x.z0 - 1).name, 'oak_stairs')
        self.assertEqual(w.get(mid, x.top + 1, x.z0).name, 'stone_bricks')      # the wall carried up to the next row
        self.assertEqual(self.b.roof.ridge_y, self.plain.roof.ridge_y + 1)

    def test_a_hip_roof_too(self):
        a = compile_text(HOUSE + 'roof: hip, oak, eaves above the walls\n')
        self.assertEqual(a.world.get(a.box.x0 - 1, a.box.top + 1, a.box.z0 + 2).name, 'oak_stairs')

    def test_refused(self):
        for line, words in (('roof: flat, oak, eaves above the walls', 'no eaves on the walls'),
                            ('roof: spire, oak, eaves above the walls', 'no eaves on the walls')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE.replace('7 wide, 5 deep', '7 wide, 7 deep') + line + '\n')
        with self.assertRaisesRegex(MasonError, 'half storey'):
            compile_text(HOUSE + 'storeys: 1 and a half\nroof: gable, oak, eaves above the walls\n')


if __name__ == '__main__':
    unittest.main()
