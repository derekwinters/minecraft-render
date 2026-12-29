"""The general words' cliff dock (tests/fixtures/mason/cliff_dock_form.mason:
ground with a cliff, a dock, a path down the face in a tunnel): its
pictures' labels for the parts below the clifftop; and a paths line that
says its width once.

    python -m pytest -q tests/test_mason_cliff_dock_compare.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.labels import labels, label_word   # noqa: E402
from blockrender.render import iso, point_hidden        # noqa: E402

FILE = os.path.join(HERE, 'fixtures', 'mason', 'cliff_dock_form.mason')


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
        b = compile_file(os.path.join(KIT, 'gate_court.mason.yaml'))
        lb = next(lb for lb in labels(b, 'iso') if lb.text.startswith('paths:'))
        self.assertEqual(lb.text.count('4 wide'), 1)


if __name__ == '__main__':
    unittest.main()
