"""Tests for Mason's quoins (blockrender/mason/walls.py, `corners: polished
diorite, quoins 3 high`, `corners: polished andesite, every other row`):
steps 107 and 107b.

    python -m pytest -q tests/test_mason_quoins.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')


class Step107LongAndShort(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step107_quoins.mason.yaml'))
        self.x, self.w = self.b.box, self.b.world

    def test_as_read(self):
        x = self.x
        self.assertEqual((x.quoins, x.quoin_way, x.quoin_rows, x.corners),
                         ('polished_diorite', 'long and short', 3, 'stone_bricks'))

    def test_the_courses_turn_from_wall_to_wall(self):
        x, w = self.x, self.w
        for y in range(x.base, 12):
            k = (y - x.base) // 3
            self.assertEqual(w.get(x.x0, y, x.z0).name, 'polished_diorite')
            along_front = w.get(x.x0 + 1, y, x.z0).name == 'polished_diorite'
            along_side = w.get(x.x0, y, x.z0 + 1).name == 'polished_diorite'
            self.assertEqual((along_front, along_side), (k % 2 == 0, k % 2 == 1), y)
            self.assertEqual(w.get(x.x1 - 1, y, x.z1).name == 'polished_diorite', k % 2 == 0)   # inward at the back right

    def test_the_band_stays(self):
        x, w = self.x, self.w
        self.assertEqual(w.get(x.x0, x.top, x.z0).name, 'polished_diorite')   # the crown's own block
        self.assertEqual(w.get(x.x0 + 1, x.top - 1, x.z0).name, 'polished_diorite')

    def test_only_the_corners_change_from_step_80b(self):
        a = compile_file(os.path.join(STEPS, 'step80b_on_corbels.mason.yaml')).world
        changed = {k for k, v in self.w.items() if a.get(*k) is None or a.get(*k).name != v.name}
        self.assertTrue(changed)
        self.assertEqual({self.w.get(*k).name for k in changed}, {'polished_diorite'})


class Step107bEveryOtherRow(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step107b_quoins_every_other_row.mason.yaml'))
        self.x, self.w = self.b.box, self.b.world

    def test_each_towers_corners(self):
        w = self.w
        for tb in self.b.tower.boxes:
            for cx in (tb.x0, tb.x1):
                for cz in (tb.z0, tb.z1):
                    for y in range(tb.base, tb.top):
                        want = 'polished_andesite' if (y - tb.base) % 2 == 0 else 'stone_bricks'
                        self.assertEqual(w.get(cx, y, cz).name, want, (cx, y, cz))

    def test_not_beside_the_corner(self):
        tb = self.b.tower.boxes[0]
        self.assertEqual(self.w.get(tb.x0 + 1, tb.base, tb.z0).name, 'stone_bricks')


class QuoinWording(unittest.TestCase):
    BOX = 'box: 7 wide, 5 deep, 4 tall\n'

    def corners(self, line):
        return compile_text(self.BOX + 'corners: ' + line).box

    def test_spellings(self):
        for line in ('polished diorite, quoins', 'polished diorite quoins', 'polished diorite, long and short',
                     'polished diorite, long and short quoins', 'polished diorite, quoined'):
            x = self.corners(line)
            self.assertEqual((x.quoins, x.quoin_way, x.quoin_rows), ('polished_diorite', 'long and short', 2), line)
        self.assertEqual(self.corners('polished diorite, quoins 3 high').quoin_rows, 3)
        self.assertEqual(self.corners('polished diorite, quoins, 3 high').quoin_rows, 3)
        for line in ('polished andesite, every other row', 'polished andesite, alternate rows',
                     'polished andesite, quoins every other row'):
            self.assertEqual(self.corners(line).quoin_way, 'every other row', line)

    def test_every_other_few_rows_from_the_foot(self):
        c = self.corners('polished diorite, every other 2 rows, from the foot')
        self.assertEqual((c.quoin_way, c.quoin_rows, c.quoin_above), ('every other row', 2, True))

    def test_no_quoins_builds_as_before(self):
        self.assertEqual(self.corners('oak logs').quoins, '')

    def test_mistakes(self):
        for line, says in (('polished diorite, 3 high', 'course of quoins'),
                           ('polished diorite, every other 2 rows, 3 high', 'say once how high'),
                           ('polished diorite, from the foot', "'from the foot' counts the quoins"),
                           ('polished diorite, quoins, standing out', "leave out standing out"),
                           ('stone bricks, quoins', "the walls' block"),
                           ('polished diorite, quoins 0 high', 'a row high')):
            with self.assertRaises(MasonError, msg=line) as e:
                self.corners(line)
            self.assertIn(says, str(e.exception))
        with self.assertRaises(MasonError) as e:
            compile_text(self.BOX + 'corners: polished diorite, quoins\nwing: right, 4 wide, 3 deep')
        self.assertIn("box's corners so far", str(e.exception))


if __name__ == '__main__':
    unittest.main()
