"""Tests for Mason's walls more than 1 thick (blockrender/mason/walls.py,
`walls: stone bricks, 3 thick`): step 109.

    python -m pytest -q tests/test_mason_thick_walls.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')


class Step109ThickWalls(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step109_thick_walls.mason.yaml'))
        self.x, self.w = self.b.box, self.b.world

    def test_as_read(self):
        self.assertEqual(self.x.wall_thick, 2)

    def test_each_tier_three_thick(self):
        x, w = self.x, self.w
        for i in (0, 2):
            b, y = x.storey_box(i), x.storey_base(i) + 2
            row = [w.get(b.x0 + k, y, b.z0 + b.depth // 2 - 1) for k in range(3)]
            self.assertEqual([c is not None for c in row], [True, True, False], i)
            self.assertEqual(w.get(b.x0 + 1, y, b.z0 + 1).name, 'stone_bricks')   # not the corner post's

    def test_openings_through(self):
        x, w = self.x, self.w
        for c in self.b.windows.cells:
            cx, cy, cz = c
            if cz == x.z0 and cy < x.storey_base(1):
                for k in (1,):
                    self.assertIsNone(w.get(cx, cy, cz + k))
        for dx, dy, dz in self.b.door.cells:
            for k in (1,):
                self.assertIsNone(w.get(dx, dy, dz + k))
                self.assertIsNone(w.get(dx, dy + 1, dz + k))

    def test_the_floor_inside_and_the_ladder_on_the_inside_face(self):
        x, w = self.x, self.w
        y = x.storey_base(1) - 1
        self.assertEqual(w.get(x.x0 + 1, y, x.z0 + 5).name, 'stone_bricks')   # the floor's edge in the wall
        self.assertEqual(w.get(x.x0 + 2, y, x.z0 + 5).name, 'oak_planks')
        lx, _, lz = self.b.ladder[0]
        self.assertEqual(lz, x.z1 - 2)

    def test_only_the_walls_change_from_step_59b(self):
        a = compile_file(os.path.join(STEPS, 'step59b_tiers_of_two.mason.yaml')).world
        gone = {k for k, v in a.items() if self.w.get(*k) is None}
        self.assertLessEqual(len(gone), 20)             # the old ladder, and the openings' reveals


class ThickWording(unittest.TestCase):
    def test_mistakes(self):
        for text, says in (('box: 5 wide, 5 deep, 4 tall\nwalls: stone bricks, 3 thick', 'no room inside'),
                           ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\nstairs: oak\nwalls: 2 thick', 'stairs'),
                           ('box: 9 wide, 9 deep, 4 tall\nwalls: 0 thick', 'at least 1'),
                           ('box: 9 wide, 9 deep, 4 tall\nwalls: 2 thick, 3 thick', 'once'),
                           ('wall run: 12 long, 4 thick, 6 tall\nwalls: 2 thick', 'own line')):
            with self.assertRaises(MasonError, msg=text) as e:
                compile_text(text)
            self.assertIn(says, str(e.exception))

    def test_one_thick_builds_as_before(self):
        a = compile_text('box: 9 wide, 9 deep, 4 tall\nwalls: stone bricks').world
        b = compile_text('box: 9 wide, 9 deep, 4 tall\nwalls: stone bricks, 1 thick').world
        self.assertEqual(dict(a.items()).keys(), dict(b.items()).keys())


if __name__ == '__main__':
    unittest.main()
