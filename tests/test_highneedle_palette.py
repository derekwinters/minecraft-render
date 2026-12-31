"""The Highneedle style's palette (Nightstone Moon, picked by the user) and the
role tables it is built from: every block named exists in the library."""
import importlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = os.path.join(os.path.dirname(HERE), 'scenes', 'highneedle')


def _load(name):
    if STYLE not in sys.path:
        sys.path.insert(0, STYLE)
    return importlib.import_module(name)


class HighneedlePaletteTest(unittest.TestCase):
    def setUp(self):
        self.roles = _load('roles')
        self.palettes = _load('palettes')

    def test_default_is_nightstone_moon(self):
        self.assertEqual(self.roles.DEFAULT, 'nightstone_moon')
        self.assertEqual(self.roles.palette(), self.roles.palette('nightstone_moon'))

    def test_verdigris_kept_by_name(self):
        self.assertEqual(self.roles.palette('verdigris')['roof'], 'oxidized_cut_copper')

    def test_matches_the_warped_study(self):
        self.assertEqual(self.roles.palette(), self.palettes.warped_palette('nightstone_moon'))

    def test_every_block_exists(self):
        from blockrender.palette import PALETTE
        for name in self.roles.PALETTES:
            for role, block in self.roles.palette(name).items():
                self.assertIn(block, PALETTE, f'{name}.{role} = {block}')


if __name__ == '__main__':
    unittest.main()
