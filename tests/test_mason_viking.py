"""The viking style's buildings in Mason (scenes/viking/*/*.mason.yaml): the
Norse words (`norse hall:`, `long fire:`, `palisade:`, `palisade gate:`,
`watchtower:`, `open water:`, `plank jetty:`, `longship:` and the yard's
`woodpile:`, `lantern pole:`, `drying rack:`, `spruce tree:`;
blockrender/mason/norse.py) with each file's `blocks:` lines, block for block
the designs the Python builders made before the switch (their block maps'
digests below, every block's name and state), and the village that stamps them.

    python -m pytest -q tests/test_mason_viking.py
"""
import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text        # noqa: E402
from blockrender.mason.reading import MasonError                # noqa: E402

VIKING = os.path.join(ROOT, 'scenes', 'viking')

# The Python builders' block maps (viking_kit.py and each module's place(), removed in the
# switch), with the yard's grass, in the Mason frame: x and z from the hall's front-left corner
# (the palisade's gate centre, the jetty's shoreline centre, the ring's centre), y from the
# footing course. (blocks, sha256 of the sorted (x, y, z, name, state)).
DESIGN = {
    'longhouse/longhouse': (2406, 'f0bf4e0d34a31e940614473203fd2acedadcd77146949b9aac6a6aec99167bf2'),
    'dwelling/dwelling': (1066, 'da5122e70a4ee8a45a7c3d55c128258bad5aed20c353a1bc03aac419c051de25'),
    'dwelling/dwelling_porch': (1106, '9d1783ffaa9492ff4e8f09f5274875c9e1cd8c8d68fa075e8dee1bbcccf0eabf'),
    'dwelling/dwelling_annex': (1201, '97eb2e09a7072680af709cb04ad5d0866bd29c0b896aa83a1fac65e3933a52b1'),
    'smithy/smithy': (633, 'f5568701af8c729427097d2c588a820cd687efc6e58053e45ba0329e3afccec0'),
    'palisade/palisade': (1118, '01bc75bd0949a12302c65bd3dab684d56fff2ea704e533d3939eeea9d77bc973'),
    'jetty/jetty': (4238, '1d8ee6b7ac21e313ee4151c1c4cbd8185f1bfad1d8b9b68bda4638dd217196d2'),
    'palisade/palisade_ring': (9003, '800ddcaa51e106c78e2ee83c329cfa3c9190a38544cdd2877f383fef95846a50'),
}


def digest(b):
    """The Build's blocks from its words' corner -> (count, sha256)."""
    x0, z0 = b.box.x0, b.box.z0
    items = sorted(((x - x0, y, z - z0), blk.name, tuple(sorted((k, str(v)) for k, v in blk.props.items())))
                   for (x, y, z), blk in b.world.items())
    return len(items), hashlib.sha256(repr(items).encode()).hexdigest()


def path(stem):
    return os.path.join(VIKING, stem + '.mason.yaml')


class BlockForBlock(unittest.TestCase):
    def test_every_file_is_the_design(self):
        for stem, want in DESIGN.items():
            with self.subTest(stem):
                self.assertEqual(digest(compile_file(path(stem))), want)


SMALL = '''theme: viking
site: 16x14 blocks
buildings:
  - name: house
    at: {left: 2, front: 3}
    norse hall:
      long: 9
      wide: 7
      walls: 3
      gable doors: left
      inner posts: no
'''


class Words(unittest.TestCase):
    def build(self, text):
        return compile_text(text, os.path.join(VIKING, 'scratch.mason.yaml'), VIKING)

    def test_a_hall_stands_on_its_footing_course(self):
        b = self.build(SMALL)
        h = b.norse['halls'][0]
        self.assertEqual((h['x0'], h['x1'], h['z0']), (0, 8, 0))
        self.assertIn(b.world.get(2, 0, 3).name, ('cobblestone', 'mossy_cobblestone'))   # the footing at the corner
        self.assertEqual(b.world.get(0, -1, 0).name, 'grass_block')

    def test_the_viking_theme_gives_the_builders_roles(self):
        from blockrender.mason import norse_kit as K
        self.build(SMALL)                                  # the compiler hands the builders the theme's roles
        self.assertEqual(K.P, K.ROLES)

    def test_a_swap_reaches_the_norse_blocks(self):
        b = self.build(SMALL.replace('theme: viking', 'theme: viking\nswap: cobblestone with stone bricks'))
        names = {blk.name for _, blk in b.world.items()}
        self.assertIn('stone_bricks', names)
        self.assertNotIn('cobblestone', names)

    def test_a_word_off_the_site_says_so(self):
        with self.assertRaises(MasonError):
            self.build(SMALL.replace('long: 9', 'long: 19'))

    def test_a_ring_palisade_has_its_gate_on_the_front_row(self):
        b = compile_file(path('palisade/palisade_ring'))
        cells = b.norse['palisade']['cells']
        self.assertEqual(b.norse['gate']['z'], min(z for x, z in cells if x == 0))
        self.assertEqual(b.norse['gate']['z'], -40)


class Village(unittest.TestCase):
    def test_the_village_stamps_the_modules(self):
        sys.path.insert(0, os.path.join(VIKING, 'village'))
        import importlib
        v = importlib.import_module('village')
        self.assertEqual(len(v.world.blocks), 27659)
        lh = v.info['lh']
        self.assertEqual((lh['x0'], lh['z0'], lh['x1']), (-14, -5, 14))
        # the western dwellings are mirrored: the door in the east gable
        self.assertEqual([d['door_gable_x'] == d['x1'] for d in v.info['dw']], [True, False, True, False])
        self.assertEqual(v.world.get(0, 0, v.info['zg']).name, 'dirt_path')


if __name__ == '__main__':
    unittest.main()
