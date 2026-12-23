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
from blockrender.mason import compile_file       # noqa: E402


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


if __name__ == '__main__':
    unittest.main()
