"""The Mason logging hut against the Python form, block for block.

    python -m unittest discover -s scenes/greymantle -p 'test_mason*.py'
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import check_mason_identity as C                 # noqa: E402
import logging_hut_site as S                     # noqa: E402
from blockrender.mason import compile_file, compile_text   # noqa: E402


class TestMasonLoggingHut(unittest.TestCase):
    def test_identical_to_the_python_form(self):
        w0, *_ = S.build()
        r = compile_file(C.MASON)
        only_py, only_mason = C.diff(w0, r.world)
        self.assertEqual((len(only_py), len(only_mason)), (0, 0),
                         f'python only {only_py[:5]}, mason only {only_mason[:5]}')

    def test_market_stall_compiles_with_its_variant(self):
        path = os.path.join(HERE, 'market_stall.mason')
        a, b = compile_file(path), compile_file(path, variant='timber')
        self.assertNotEqual(a.hash(), b.hash())
        self.assertEqual(set(a.world.blocks), set(b.world.blocks))   # materials only

    def test_hashes_are_pinned(self):
        """Push 2 (positions) changed only words and label targets, never blocks."""
        hut = compile_file(C.MASON)
        stall = os.path.join(HERE, 'market_stall.mason')
        self.assertEqual(hut.hash(),
                         '4695968d10c91cded48d547d48db89278be9c496d6d8bb3ef255f84fe11620ec')
        self.assertEqual(compile_file(stall).hash(),
                         '1daa82c43e643921d8d0b265d289b5ef0f549116c0b753d99e60b663194c6b13')
        self.assertEqual(compile_file(stall, variant='timber').hash(),
                         '97833e29d84d1f65b1e6f82c6be21342f50c5ad58982f0920360ea49d98ece46')

    def test_cellar_plan_symbols_point_at_the_cellar_floor(self):
        r = compile_file(C.MASON)
        pts = {t: pt for t, pt, *_ in r.labels}
        self.assertEqual(pts['Iron door from the stair foot'], (4.5, -5.5, 2.5))
        self.assertEqual(pts['Tool chest'], (2.5, -5.5, 10.5))
        self.assertEqual(pts['Inner chest spine'], (10.5, -5.5, 8.0))
        # one label is left on bare numbers on purpose (the warning's example)
        self.assertEqual(len(r.warnings), 1)
        self.assertIn('Deposit barrels', r.warnings[0][1])

    def test_greymantle_walls_default_to_a_base_course_and_footing(self):
        head = 'title: t\nstyle: greymantle\nplot: 8 by 8\nroom hut: x 1..5, z 1..5\n'
        path = os.path.join(HERE, 'defaults_test.mason')         # finds the style folder
        w = compile_text(head + '  walls: height 3\n', path=path).world
        self.assertEqual([w.get(1, y, 1).name for y in (-1, 0, 1)],
                         ['cobblestone', 'cobblestone', 'stone_bricks'])
        w = compile_text(head + '  walls: height 3, footing none, base course wall\n',
                         path=path).world
        self.assertIsNone(w.get(1, -1, 1))
        self.assertEqual(w.get(1, 0, 1).name, 'stone_bricks')


if __name__ == '__main__':
    unittest.main()
