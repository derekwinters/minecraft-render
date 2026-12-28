"""The bridges and yards written in Mason (the stone arch bridge, the food
farm and the animal pens): each keeps to the Python build
it mirrors (mason_compare.py builds it, unchanged), and their pictures.

    python -m pytest -q tests/test_mason_grounds_bridges.py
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
from blockrender.mason.load import settings             # noqa: E402
from blockrender.mason.pictures import compare_view     # noqa: E402
from blockrender.render import _ruler_step              # noqa: E402

FILES = {                                               # compare function: (file, least share of Mason in the Python)
    'stone_arch_bridge': ('bridges/stone-arch/stone_arch_bridge.mason', 0.95),
    'food_farm': ('food_farm.mason', 0.6),              # crops of other heights; no berry bed or service bay
    'animal_pens': ('animal_pens.mason', 0.95),
}


TERRAIN = {'grass_block', 'dirt', 'stone', 'water', 'gravel', 'sand', 'dirt_path'}
RIVER = ('stone_arch_bridge',)          # on a river: the built cells, the banks left out


def filled(w, built=False):
    return {k for k, blk in w.items() if k[1] >= 0 and not (built and blk.name in TERRAIN)}


class MasonGroundsAndBridges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = {f: (compile_file(os.path.join(KIT, p)), getattr(C, f)(), least)
                   for f, (p, least) in FILES.items()}

    def test_the_python_on_the_mason_site(self):
        for f, (b, py, _) in self.got.items():
            with self.subTest(f):
                low = C.RIVERBED if f in RIVER else -1           # a bridge's river down to its bed
                self.assertTrue(all(0 <= x < b.site.width and 0 <= z < b.site.depth and y >= low
                                    for (x, y, z), _ in py.items()))

    def test_the_mason_within_the_python(self):
        for f, (b, py, least) in self.got.items():
            with self.subTest(f):
                a, m = filled(py), filled(b.world, built=f in RIVER)
                self.assertGreater(len(a & m) / len(m), least)

    def test_a_long_site_compares_front_to_back(self):
        path = os.path.join(KIT, FILES['food_farm'][0])
        b, s = self.got['food_farm'][0], settings(path)
        w, labs = compare_view(b, s, s.title).make()
        zs = [z for (_, _, z), _ in w.items()]
        self.assertGreaterEqual(max(zs), 2 * b.site.depth)            # the Mason farm behind the Python one
        self.assertLess(max(x for (x, _, _), _ in w.items()), b.site.width)
        self.assertLess(labs[0].at[0], b.site.width / 4)              # the Python label at its left end

    def test_a_deep_site_compares_side_by_side(self):
        path = os.path.join(KIT, FILES['animal_pens'][0])
        b, s = self.got['animal_pens'][0], settings(path)
        w, _ = compare_view(b, s, s.title).make()
        self.assertGreaterEqual(max(x for (x, _, _), _ in w.items()), b.site.width)


    def test_a_mason_compare_puts_the_other_file_beside_it(self):
        path = os.path.join(KIT, 'bridges', 'timber', 'timber_bridge.mason')
        b, s = compile_file(path), settings(path)
        other = compile_file(os.path.join(KIT, 'bridges', 'timber', 'timber_bridge_short.mason'))
        w, labs = compare_view(b, s, s.title).make()
        self.assertEqual({p for p, _ in other.world.items() if p[1] >= -4} - {p for p, _ in w.items()}, set())
        self.assertEqual(labs[-1].text, s.compare['mine'])            # its own label, from the sidecar
        self.assertTrue(labs[0].text.startswith('Short span'))


class RulerStep(unittest.TestCase):
    def test_numbers_that_fit_stay_every_block(self):
        self.assertEqual(_ruler_step(1, 40, 30), 1)

    def test_crowded_numbers_thin_out(self):
        self.assertEqual(_ruler_step(1, 9, 30), 5)
        self.assertEqual(_ruler_step(1, 5, 30), 10)
        self.assertEqual(_ruler_step(2, 9, 30), 4)
