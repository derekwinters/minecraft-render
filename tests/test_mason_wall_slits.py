"""Tests for slits of their own in a box's walls, beside its windows
(blockrender/mason/windows.py `slits_in`; `windows: ..., open slits 3 tall
in the front at 4, 8, 15 and 19 at rows 6, 12 and 18`, in YAML `slits:
{front: [4, 8, 15, 19], rows: [6, 12, 18], tall: 3, open: yes}` under
`windows:`): step 134, and the ward keep's base tier slits written with it.

    python -m pytest -q tests/test_mason_wall_slits.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEEP = os.path.join(ROOT, 'scenes', 'greymantle', 'ward-keep')
FIXTURE = os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'keep_tiers.mason')
WARD_KEEP = os.path.join(KEEP, 'keep.mason.yaml')
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.yaml_form import to_yaml                        # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'site: 1x1 chunks\nbox: 13 wide, 9 deep, 6 tall\nstoreys: 2\nwalls: stone bricks, 2 thick\ndoor: front\n'
LINE = ('windows: front at 3 and 8, 2 wide, 3 tall, open slits 2 tall in the front at 2, 5, 7 and 10 at rows 2 '
        'and 8, slits on each side at 4 at rows 1\n')


def name(w, x, y, z):
    b = w.get(x, y, z)
    return b.name if b else None


class Step134SlitsBesideTheWindows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STEPS, 'step134_slits_beside_the_windows.mason.yaml'))

    def test_open_through_the_wall_beside_each_pair(self):
        w, x = self.b.world, self.b.box
        for k in (4, 9, 11, 16):
            for r in (3, 4, 5, 15, 16, 17):
                for d in range(x.wall_thick):                    # front, back, left and right
                    for c in ((x.x0 + k, x.z0 + d), (x.x0 + k, x.z1 - d), (x.x0 + d, x.z0 + k), (x.x1 - d, x.z0 + k)):
                        self.assertIsNone(name(w, c[0], x.base + r, c[1]), (k, r, d, c))
            self.assertEqual(name(w, x.x0 + k, x.base + 2, x.z0 + 1), 'stone_bricks')   # wall under and over
            self.assertEqual(name(w, x.x0 + k, x.base + 6, x.z0 + 1), 'stone_bricks')
        self.assertEqual(name(w, x.x0 + 6, x.base + 3, x.z0 + 1), 'glass_pane')    # the pair, in the recess

    def test_the_slits_kept(self):
        s = self.b.windows.wall_slits
        self.assertEqual([sl.wall for sl in s], ['front', 'back', 'left', 'right'])
        self.assertTrue(all(sl.open and sl.tall == 3 and sl.rows == [3, 15] for sl in s))
        self.assertEqual(len(s[0].cells), 8)


class Wording(unittest.TestCase):
    def test_the_line_and_yaml_agree(self):
        line = compile_text(HOUSE + LINE)
        yaml = compile_text('site: 1x1 chunks\nbuildings:\n  - box: 13 wide, 9 deep, 6 tall\n    storeys: 2\n'
                            '    walls: stone bricks, 2 thick\n    door: front\n    windows:\n      front: [3, 8]\n'
                            '      wide: 2\n      tall: 3\n      slits:\n        - front: [2, 5, 7, 10]\n'
                            '          rows: [2, 8]\n          tall: 2\n          open: yes\n'
                            '        - each side: [4]\n          rows: [1]\n', src='h.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(yaml.world.items()))
        back = compile_text(to_yaml(HOUSE + LINE), src='h.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(back.world.items()))

    def test_open_or_the_windows_block_and_tall(self):
        b = compile_text(HOUSE + LINE)
        w, x = b.world, b.box
        self.assertIsNone(name(w, x.x0 + 2, x.base + 3, x.z0))          # open, 2 tall
        self.assertEqual(name(w, x.x0 + 2, x.base + 4, x.z0), 'stone_bricks')
        for r in (1, 2, 3):                                             # glass, as tall as the windows
            self.assertEqual(name(w, x.x0, x.base + r, x.z0 + 4), 'glass_pane')
            self.assertEqual(name(w, x.x1, x.base + r, x.z0 + 4), 'glass_pane')
        self.assertEqual(name(w, x.x0, x.base + 4, x.z0 + 4), 'stone_bricks')

    def test_same_words(self):
        a = compile_text(HOUSE + 'windows: 2 per wall, open slits 2 tall all round at 3 at rows 2\n')
        b = compile_text(HOUSE + 'windows: 2 per wall, open slits 2 high in each wall at 3 at rows 2\n')
        self.assertEqual(dict(a.world.items()), dict(b.world.items()))
        alone = compile_text(HOUSE + 'windows: open slits 2 tall in the back at 3 at rows 2\n')   # no windows
        self.assertEqual([sl.wall for sl in alone.windows.wall_slits], ['back'])

    def test_refused(self):
        w = HOUSE + 'windows: 2 per wall, '
        for text, words in ((w + 'open slits 2 tall in the front at 0 at rows 2\n', "off the wall's run"),
                            (w + 'open slits 4 tall in the front at 2 at rows 4\n', 'run into the floor'),
                            (w + 'open slits in the front at rows 2\n', 'where along the wall'),
                            (w + 'open slits 3 tall in the towers at rows 2\n', "a tower's slits"),
                            (w + 'slits in the front at 2 at rows 2 upstairs\n', "leave out 'upstairs'"),
                            (w + 'slits on the left at 2 at rows 2, slits on each side at 3 at rows 3\n',
                             'already given'),
                            (w + 'open slits 2 tall in the front at 6 at rows 0\n', 'runs into a door'),
                            (HOUSE + 'windows: front at 3, 3 tall, open slits in the front at 3 at rows 2\n',
                             'runs into a window'),
                            (w + 'open slits 2 tall in the front at 2 at rows 6\n', 'in a floor'),
                            (w + 'open slits 2 tall in the back at 2 at rows 2\n', 'shut inside the wall')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)
        bad = ('site: 1x1 chunks\nbuildings:\n  - box: 13 wide, 9 deep, 6 tall\n    windows:\n'
               '      per wall: 1\n      slits:\n        front: [2]\n        tall: 2\n')
        with self.assertRaisesRegex(MasonError, 'need their rows'):
            compile_text(bad, src='h.mason.yaml')


class KeepBaseSlits(unittest.TestCase):
    """The general words' base-tier slits (tests/fixtures/mason/keep_tiers.mason):
    every slit cell of the ward keep (keep.mason.yaml; each face's columns
    and rows, through the wall; glazed there) is open in the fixture too, but the front's
    outer row at 8 and 15, which the gatehouse covers in both (the keep
    gate, the fixture's frontispiece)."""

    def test_as_the_ward_keep_slits(self):
        pw, mw = compile_file(WARD_KEEP).world, compile_file(FIXTURE).world
        x0, x1, z0, z1 = 4, 27, 4, 27             # the base tier
        cells = []
        for c in (4, 8, 15, 19):                  # the columns: each face from its left as seen
            for d in range(3):                    # through the wall 3 thick
                for y0 in (6, 12, 18):
                    for y in range(y0, y0 + 3):
                        cells += [(x0 + c, y, z0 + d), (x1 - d, y, z0 + c), (x1 - c, y, z1 - d), (x0 + d, y, z1 - c)]
        self.assertEqual(len(cells), 4 * 4 * 3 * 3 * 3)
        gx0 = 10                                          # the keep gate (12 wide) stands over the front's
        hidden = [c for c in cells if c[2] == z0 and gx0 <= c[0] < gx0 + 12]   # 8 and 15
        self.assertEqual(len(hidden), 2 * 3 * 3)
        opening = lambda w, c: name(w, *c) in (None, 'glass_pane')   # noqa: E731  the ward keep's are glazed
        self.assertEqual([c for c in cells if not opening(pw, c)], hidden)
        self.assertEqual([c for c in cells if c not in hidden and name(mw, *c) is not None], [])
        self.assertEqual([c for c in hidden if name(mw, *c) is None], [])   # the frontispiece over them


if __name__ == '__main__':
    unittest.main()
