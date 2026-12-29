"""The palespire twin-tower castle and its tower in Mason
(scenes/palespire/castle/castle.mason.yaml and tower.mason.yaml): the
`gothic tower:`, `twin towers:`, `curtain wall:`, `low weathering:` and
`growth:` words, block for block the design the Python builder made before
the switch (its block maps' digests below, every block's name and state), and
the export's place in the world.

    python -m pytest -q tests/test_mason_palespire_castle.py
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

FOLDER = os.path.join(ROOT, 'scenes', 'palespire', 'castle')
TOWER = os.path.join(FOLDER, 'tower.mason.yaml')
CASTLE = os.path.join(FOLDER, 'castle.mason.yaml')

# The Python builder's block maps (castle.py, removed in the switch), in its own frame (the left
# tower's front-left corner at x 0, z 0): (blocks, sha256 of the sorted (x, y, z, name, state)).
# With the grass plot, and without it (the 3D files' blocks).
DESIGN = {
    'castle': (8230, 'ee986b3e012f9e2509cc99c9716079c9b741310995f65cbb31f5c9eff4f521e1'),
    'castle without grass': (7337, '320968128e58f33695d34eff85250933461597d4365b5afa1927a683172b8c6e'),
    'tower': (3456, '4c652cc0d38d6dc7118a54f55a23895656b54fb296dcc356a3cb6ee91b47b099'),
    'tower without grass': (3095, '19f9318d1c0655a7ebb898ddce6b549834b3ed74156c0d4ba40d601fd3966bf9'),
}


def digest(b, grass=True):
    """The Build's blocks in the builder's frame -> (count, sha256)."""
    x0, z0 = b.box.x0, b.box.z0
    items = sorted(((x - x0, y, z - z0), blk.name, tuple(sorted((k, str(v)) for k, v in blk.props.items())))
                   for (x, y, z), blk in b.world.items()
                   if grass or not (y == -1 and blk.name == 'grass_block'))
    return len(items), hashlib.sha256(repr(items).encode()).hexdigest()


def name(b, x, y, z):
    blk = b.world.get(b.box.x0 + x, y, b.box.z0 + z)
    return blk.name if blk else None


class BlockForBlock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tower, cls.castle = compile_file(TOWER), compile_file(CASTLE)

    def test_the_tower_is_the_design(self):
        self.assertEqual(digest(self.tower), DESIGN['tower'])
        self.assertEqual(digest(self.tower, grass=False), DESIGN['tower without grass'])

    def test_the_castle_is_the_design(self):
        self.assertEqual(digest(self.castle), DESIGN['castle'])
        self.assertEqual(digest(self.castle, grass=False), DESIGN['castle without grass'])


class GothicTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(TOWER)
        cls.t, cls.info = cls.b.gothic_tower, cls.b.gothic_info['tower']

    def test_its_heights(self):
        self.assertEqual((self.t.wide, self.t.deep), (11, 11))
        self.assertEqual((self.info['corner_tip'], self.info['central_tip'], self.info['mid_tip']), (42, 48, 53))
        self.assertEqual(max(y for (_, y, _), _ in self.b.world.items()), 53)
        self.assertEqual(name(self.b, 5, 53, 5), 'chain')          # the tallest spire's finial
        self.assertEqual(name(self.b, 5, 33, 3), 'deepslate_bricks')   # the eaves band

    def test_the_corner_slits_are_stair_pairs(self):
        low, high = self.b.world.get(self.b.box.x0 + 8, 6, self.b.box.z0 + 2), \
            self.b.world.get(self.b.box.x0 + 8, 7, self.b.box.z0 + 2)
        self.assertEqual((low.name, low.props['half']), ('stone_stairs', 'bottom'))
        self.assertEqual((high.name, high.props['half']), ('stone_stairs', 'top'))
        self.assertEqual(low.props['corner'][0], 'inner')

    def test_the_windows_are_open_but_the_belfry_lit(self):
        self.assertIsNone(name(self.b, 4, 12, 2))                  # a lancet
        self.assertEqual(name(self.b, 5, 30, 0), 'yellow_stained_glass')

    def test_weathered_low_down_only(self):
        mossy = [y for (_, y, _), blk in self.b.world.items() if blk.name.startswith(('mossy', 'cracked'))]
        self.assertTrue(mossy)
        self.assertLessEqual(max(mossy), 5)

    def test_a_word_it_doesnt_know(self):
        castle = open(CASTLE, encoding='utf-8').read()
        wall = castle[castle.index('    curtain wall:'):castle.index('    low weathering:')]
        text = open(TOWER, encoding='utf-8').read().replace('    growth:', wall + '    growth:')
        with self.assertRaisesRegex(MasonError, 'a gothic tower has no curtain wall'):
            compile_text(text, 'tower.mason.yaml', FOLDER)


class TwinTowers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(CASTLE)
        cls.info = cls.b.gothic_info

    def test_two_towers_of_the_tower_file(self):
        self.assertEqual(self.b.gothic_tower, compile_file(TOWER).gothic_tower)
        self.assertEqual(self.b.depends, [TOWER])
        self.assertEqual(self.info['wall_x'], (self.b.box.x0 + 11, self.b.box.x0 + 27))
        self.assertEqual(self.info['right']['x0'] - self.info['left']['x0'], 28)

    def test_a_doorway_onto_the_walk(self):
        # the walk's surface y 17; the left tower's right face, at the walk (z 3)
        self.assertIsNone(name(self.b, 10, 17, 3))
        self.assertIsNone(name(self.b, 10, 18, 3))
        self.assertEqual(name(self.b, 20, 17, 4), 'deepslate_bricks')   # the parapet along the walk's back

    def test_the_curtain_wall_top(self):
        self.assertEqual(name(self.b, 11, 16, 1), 'stone_bricks')       # the band
        self.assertEqual(name(self.b, 11, 17, 1), 'deepslate_bricks')   # the parapet's base
        self.assertEqual(name(self.b, 11, 18, 1), 'deepslate_bricks')   # a merlon
        self.assertIsNone(name(self.b, 12, 18, 1))

    def test_it_needs_its_curtain_wall(self):
        text = open(CASTLE, encoding='utf-8').read()
        cut = text[:text.index('    # every row below')] + text[text.index('    low weathering:'):]
        with self.assertRaisesRegex(MasonError, 'curtain wall'):
            compile_text(cut, 'castle.mason.yaml', FOLDER)


class Export(unittest.TestCase):
    def test_at_the_builders_place(self):
        from blockrender.mason.load import settings
        for path, stem in ((TOWER, 'palespire_tower'), (CASTLE, 'palespire_castle')):
            s = settings(path)
            self.assertEqual(s.name, stem)
            self.assertEqual(s.placement['folder'], stem + '_3d')
            self.assertEqual(tuple(s.placement['offset']), (-4, 64, -4))   # the shaft's corner at X 0, Z 0
            self.assertFalse(s.placement['ground'])


class WorkshopStreet(unittest.TestCase):
    def test_the_street_stamps_the_tower(self):
        from blockrender.mason.stamp import stamped
        w, b = stamped(TOWER)
        self.assertEqual(len(w), DESIGN['tower without grass'][0])  # the tower and its leaves, no grass


if __name__ == '__main__':
    unittest.main()
