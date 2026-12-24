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
