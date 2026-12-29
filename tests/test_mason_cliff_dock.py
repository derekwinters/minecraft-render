"""The cliff dock in Mason (scenes/greymantle/cliff-dock/cliff_dock.mason.yaml)
and its lettering variant (cliff_dock_lettering.mason.yaml): the
`cliff dock:` kind and its words (cliff stair, dock walk, dock slips,
boathouse, hoist, trees, lettering) build every block of the module, 12810
of them (14269 with the lettering): the cliff 7 high over the water, the
stair cut down its face, the walkway, fingers and boats, the boathouse and
its hoist, the clifftop's oaks. The site's x is in-game x + 6, y in-game
y - 70 (the clifftop), z in-game z + 16 (the face at z 16).

    python -m pytest -q tests/test_mason_cliff_dock.py
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCK = os.path.join(ROOT, 'scenes', 'greymantle', 'cliff-dock')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text, MasonError   # noqa: E402
from blockrender.mason.cliff_dock import letter_cells, word_width       # noqa: E402
from blockrender.mason.to_mason import to_mason                         # noqa: E402

FILE = os.path.join(DOCK, 'cliff_dock.mason.yaml')
LETTERED = os.path.join(DOCK, 'cliff_dock_lettering.mason.yaml')


class MasonCliffDock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.w, cls.c = cls.b.world, cls.b.cliff_dock
        dx, dy, dz = cls.c['frame']
        cls.at = staticmethod(lambda x, y, z: cls.w.get(x + dx, y + dy, z + dz))   # a place in the dock's frame

    def test_every_block(self):
        self.assertEqual(len(list(self.w.items())), 12810)
        self.assertEqual((self.b.site.width, self.b.site.depth), (58, 29))
        n = Counter(b.name for _, b in self.w.items())
        self.assertEqual(n['lantern'], 19)
        self.assertEqual({k for k in n if k in ('stone', 'andesite', 'cobblestone')}, {'stone', 'andesite', 'cobblestone'})

    def test_the_cliff_and_water(self):
        self.assertEqual(self.w.get(0, -1, 20).name, 'grass_block')          # the clifftop's walking level y 0
        self.assertEqual(self.w.get(0, -2, 20).name, 'dirt')
        self.assertEqual(self.w.get(3, -8, 5).name, 'water')                 # the surface, in-game y 63
        self.assertEqual(self.w.get(3, -11, 5).name, 'gravel')

    def test_the_stair(self):
        self.assertEqual(len(self.c['stairs']), 6)
        self.assertEqual(self.c['foot_x'], 21)
        for x, y in self.c['stairs']:
            b = self.at(x, y, 1)
            self.assertEqual((b.name, b.props['facing']), ('stone_brick_stairs', '-x'))
            self.assertEqual(self.at(x, y + 1, 0).name, 'stone_brick_wall')  # the parapet on the face
        for x in (21, 22):                                                   # the foot tunnel, 3 clear rows
            self.assertEqual(self.at(x, 63, 1).name, 'spruce_planks')
            self.assertIsNone(self.at(x, 64, 1))
            self.assertEqual(self.at(x, 66, 1).name, 'lantern')

    def test_the_dock(self):
        self.assertEqual(self.c['walk'], (0, 45))
        self.assertEqual(len(self.c['slips']), 4)
        for a, b in self.c['fingers']:
            self.assertEqual(self.at(a, 63, -12).name, 'spruce_planks')      # 9 long out from the walkway
            self.assertEqual(self.at(a, 62, -12).name, 'spruce_log')         # a pile under its tip
        for i in (0, 2):                                                     # boats in slips 1 and 3
            mid = sum(self.c['slips'][i]) // 2
            self.assertEqual(self.at(mid, 63, -7).name, 'oak_slab')
        self.assertIsNone(self.at(sum(self.c['slips'][1]) // 2, 63, -7))

    def test_the_boathouse_and_hoist(self):
        self.assertEqual(self.at(8, 70, 5).name, 'dark_oak_door')            # the right wall, 3 back
        self.assertIsNone(self.at(4, 71, 2))                                 # the loading bay
        self.assertEqual(self.at(7, 70, -3).name, 'chain')                   # the hook line, 3 out
        self.assertEqual(self.at(7, 66, -3).name, 'barrel')
        self.assertEqual(self.at(7, 74, 0).props.get('axis'), 'z')           # the arm

    def test_the_lettering(self):
        b = compile_file(LETTERED)
        self.assertEqual(len(list(b.world.items())), 14269)
        self.assertEqual(word_width('JÄRNGÅRD'), 32)
        dx, dy, dz = b.cliff_dock['frame']
        cells = set(letter_cells('JÄRNGÅRD', 25, 64))
        self.assertEqual(len(cells), 71)
        for x, y in cells:
            self.assertEqual(b.world.get(x + dx, y + dy, dz).name, 'polished_blackstone')
        self.assertEqual(b.world.get(23 + dx, 64 + dy, dz).name, 'stone')    # the flat panel round it

    def test_words_errors(self):
        text = to_mason(open(FILE).read())
        with self.assertRaises(MasonError) as e:
            compile_text(text.replace('58x29 blocks', '64x32 blocks'))
        self.assertIn("site: 58x29 blocks", str(e.exception))
        with self.assertRaises(MasonError) as e:                             # the stair must come down the cliff
            compile_text(text.replace('3 flights of 2', '2 flights of 2'))
        self.assertIn('make its flights and treads fit', str(e.exception))
        with self.assertRaises(MasonError) as e:                             # a word too long for the face
            compile_text(text + '\nlettering: JÄRNGÅRD, polished blackstone letters, on a stone panel\n')
        self.assertIn('run the cliff longer', str(e.exception))


if __name__ == '__main__':
    unittest.main()
