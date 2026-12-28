"""The barracks, the large bank, the path and the gate court written in
Mason, beside their Python originals (mason_compare.py builds each,
unchanged), and what their pictures needed: the ladder clear of a tower
standing out, a parapet's label on the top tier, the outside stairs
counted a flight a side, and a label for each path.

    python -m pytest -q tests/test_mason_town_compare.py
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

FILES = {                                               # compare function: (file, least share of Mason in the Python)
    'barracks': ('barracks/barracks.mason', 0.95),
    'bank_large': ('bank/bank_large.mason', 0.94),   # 0.944 since step 115's solid towers: the Python's back-left tower is hollow
    'path': ('path/path.mason', 0.95),
    'gate_court': ('gate_court.mason', 0.95),
}


def filled(w):
    return {k for k, _ in w.items() if k[1] >= 0}


class MasonTownCompare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = {f: (compile_file(os.path.join(KIT, p)), getattr(C, f)(), least)
                   for f, (p, least) in FILES.items()}

    def test_the_python_on_the_mason_site(self):
        for f, (b, py, _) in self.got.items():
            with self.subTest(f):
                self.assertTrue(all(0 <= x < b.site.width and 0 <= z < b.site.depth and y >= -1
                                    for (x, y, z), _ in py.items()))

    def test_the_mason_within_the_python(self):
        for f, (b, py, least) in self.got.items():
            with self.subTest(f):
                a, m = filled(py), filled(b.world)
                self.assertGreater(len(a & m) / len(m), least)

    def test_the_gate_court_with_its_ward_pad(self):
        _, py, _ = self.got['gate_court']
        names = {blk.name for (x, y, z), blk in py.items() if y == -1}
        self.assertTrue({'gravel', 'dirt_path', 'grass_block'} <= names)

    def test_the_ladder_clear_of_the_towers(self):
        b = self.got['bank_large'][0]
        self.assertTrue(all(b.world.get(*c).name == 'ladder' for c in b.ladder))
        for t in b.tower.boxes:
            self.assertFalse(any(t.x0 <= x <= t.x1 and t.z0 <= z <= t.z1 for x, _, z in b.ladder))

    def test_the_parapet_label_on_the_top_tier(self):
        b = self.got['barracks'][0]
        top = b.box.storey_box(b.box.storeys - 1)
        lab = next(lb for lb in labels(b, 'front') if lb.text.startswith('roof:'))
        self.assertTrue(top.x0 <= lab.at[0] <= top.x1)

    def test_the_outside_stairs_a_flight_a_side(self):
        from blockrender.mason.labels import section_labels
        b = self.got['barracks'][0]
        lab = next(lb for lb in section_labels(b) if lb.text.startswith('stairs:'))
        self.assertIn('6 up on each side', lab.text)

    def test_a_label_for_each_path(self):
        b = self.got['path'][0]
        labs = [lb for lb in labels(b, 'iso') if lb.text.startswith('Path ')]
        self.assertEqual(len(labs), len(b.paths.routes))
        for lb, r in zip(labs, b.paths.routes):
            self.assertEqual(label_word(b, lb), 'paths')
            self.assertIn((int(lb.at[0]), int(lb.at[2])), r.cells)


if __name__ == '__main__':
    unittest.main()
