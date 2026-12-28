"""The cliff dock written in Mason, beside the Python dock.py (mason_compare.py
builds it, unchanged, moved onto the Mason site with its cliff, water and
seabed whole), and its pictures' labels for the parts below the clifftop;
and a paths line that says its width once.

    python -m pytest -q tests/test_mason_cliff_dock_compare.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import mason_compare as C                               # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.labels import labels, label_word   # noqa: E402
from blockrender.render import iso, point_hidden        # noqa: E402

FILE = os.path.join(KIT, 'cliff-dock', 'cliff_dock.mason')


class CliffDockCompare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b, cls.py = compile_file(FILE), C.cliff_dock()

    def test_the_python_on_the_mason_site_down_to_the_seabed(self):
        s = self.b.site
        self.assertTrue(all(0 <= x < s.width and 0 <= z < s.depth for (x, _, z), _ in self.py.items()))
        self.assertEqual(min(y for (_, y, _), _ in self.py.items()), -11)      # the seabed, as Mason's
        self.assertEqual(min(y for (_, y, _), _ in self.b.world.items()), -11)

    def test_the_mason_within_the_python(self):
        inside = {k for k, _ in self.b.world.items() if k[0] < 58 and k[2] < 29}   # the Python's cliff
        py = {k for k, _ in self.py.items()}
        self.assertGreater(len(inside & py) / len(inside), 0.95)

    def test_the_dock_cell_for_cell(self):
        P = {k: blk.name for k, blk in self.py.items()}
        deck = [(x, self.b.dock.y, z) for x, z in self.b.dock.deck]
        self.assertTrue(all(P.get(c) == self.b.world.get(*c).name for c in deck))


class CliffDockLabels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.iso = labels(cls.b, 'iso')

    def test_the_iso_labels_each_part_below_the_clifftop(self):
        words = {label_word(self.b, lb) for lb in self.iso}
        self.assertTrue({'ground', 'dock', 'paths', 'lantern posts', 'lantern posts 2'} <= words)
        heads = [lb.text for lb in self.iso]
        for head in ('In a tunnel', 'The face: ', 'Falling 1 a block', 'Rail on the water'):
            self.assertTrue(any(t.startswith(head) for t in heads), head)
        self.assertFalse(any(t.startswith('Climbing') for t in heads))     # the stair falls

    def test_the_ground_label_at_the_end_the_iso_sees(self):
        lb = next(lb for lb in self.iso if lb.text.startswith('ground:'))
        self.assertFalse(point_hidden(self.b.world, iso('front-right'), lb.at, 1.5))

    def test_a_paths_line_says_its_width_once(self):
        b = compile_file(os.path.join(KIT, 'gate_court.mason'))
        lb = next(lb for lb in labels(b, 'iso') if lb.text.startswith('paths:'))
        self.assertEqual(lb.text.count('4 wide'), 1)


if __name__ == '__main__':
    unittest.main()
