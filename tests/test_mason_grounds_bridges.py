"""Compare pictures of bridges and yards written in Mason: a long site
(the stone arch bridge's general-word form, a fixture) front to back, a
deep one (the pens yard) side by side, another Mason file beside one.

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

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.load import settings             # noqa: E402
from blockrender.mason.pictures import compare_view     # noqa: E402
from blockrender.render import _ruler_step              # noqa: E402

FORM = os.path.join(HERE, 'fixtures', 'mason', 'stone_arch_bridge_form.mason')


class MasonGroundsAndBridges(unittest.TestCase):
    def test_a_long_site_compares_front_to_back(self):
        b, s = compile_file(FORM), settings(FORM)
        w, labs = compare_view(b, s, s.title).make()
        zs = [z for (_, _, z), _ in w.items()]
        self.assertGreaterEqual(max(zs), 2 * b.site.depth)            # the Mason bridge behind the Python one
        self.assertLess(max(x for (x, _, _), _ in w.items()), b.site.width)
        self.assertLess(labs[0].at[0], b.site.width / 4)              # the other's label at its left end

    def test_a_deep_site_compares_side_by_side(self):
        path = os.path.join(HERE, 'fixtures', 'mason', 'pens_yard.mason')
        b, s = compile_file(path), settings(path)
        w, _ = compare_view(b, s, s.title).make()
        self.assertGreaterEqual(max(x for (x, _, _), _ in w.items()), b.site.width)


    def test_a_mason_compare_puts_the_other_file_beside_it(self):
        path = os.path.join(KIT, 'bridges', 'timber', 'timber_bridge.mason.yaml')
        b, s = compile_file(path), settings(path)
        other = compile_file(os.path.join(KIT, 'bridges', 'timber', 'timber_bridge_short.mason.yaml'))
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
