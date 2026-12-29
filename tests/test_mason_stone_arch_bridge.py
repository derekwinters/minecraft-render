"""The stone arch bridge in Mason
(scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason.yaml): the
`arch bridge:` kind and its words (drawn arches, cutwaters, wall
buttresses, bridge posts, river banks) build every block of the module,
10785 of them: the castle-wall body on 20-block bays, 5 wide throughout,
three drawn arches 17 wide on piers 3 thick, over its river and banks.
The file's x is in-game x - 87, so its lines ending in 3 are in-game lines
ending in 0.

    python -m pytest -q tests/test_mason_stone_arch_bridge.py
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILE = os.path.join(ROOT, 'scenes', 'greymantle', 'bridges', 'stone-arch', 'stone_arch_bridge.mason.yaml')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text, MasonError   # noqa: E402
from blockrender.mason.arch_bridge import drawn_soffits                 # noqa: E402
from blockrender.mason.to_mason import to_mason                         # noqa: E402

BASE = {'cracked_stone_bricks': 'stone_bricks', 'mossy_stone_bricks': 'stone_bricks'}


def fam(b):
    return None if b is None else BASE.get(b.name, b.name)


class MasonStoneArchBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.w = cls.b.world
        cls.c = cls.b.arch_bridge

    def test_every_block(self):
        self.assertEqual(len(list(self.w.items())), 10785)
        self.assertEqual((self.b.site.width, self.b.site.depth), (87, 17))
        names = Counter(fam(b) for _, b in self.w.items())
        self.assertGreater(names['stone_bricks'], 2000)
        self.assertEqual(names['lantern'], 18)

    def test_the_deck(self):
        self.assertEqual((self.c['xa'], self.c['xb'], self.c['walk']), (3, 83, 8))
        self.assertEqual(fam(self.w.get(43, 7, 8)), 'stone_bricks')        # the paving, walking at 8
        self.assertIsNone(self.w.get(43, 8, 8))                            # the walk open above
        self.assertEqual(self.w.get(41, 8, 6).name, 'stone_brick_wall')     # the wall rail on the edge rows

    def test_lantern_posts_on_the_0s(self):
        xs = sorted({x for (x, _, _), b in self.w.items() if b.name == 'lantern'})
        self.assertEqual(xs, list(range(3, 84, 10)))                        # in-game 90 .. 170
        zs = sorted({z for (_, _, z), b in self.w.items() if b.name == 'lantern'})
        self.assertEqual(zs, [6, 10])                                       # both edge rows

    def test_block_posts_on_the_5s(self):
        for x in range(8, 84, 10):
            self.assertEqual(fam(self.w.get(x, 8, 6)), 'stone_bricks')      # a stone brick in the rail
            self.assertIsNone(self.w.get(x, 9, 6))

    def test_buttresses_on_the_20s(self):
        out = sorted({x for (x, y, z), b in self.w.items() if z == 5 and y == 2})
        self.assertTrue({13, 33, 53, 73} <= set(out))                       # in-game 100, 120, 140, 160
        self.assertEqual([x for x in out if 14 <= x <= 72], [33, 53])      # the piers' between the arches

    def test_the_drawn_arch(self):
        soff = drawn_soffits(0)
        self.assertEqual(len(soff), 17)
        self.assertEqual(soff[8], (5.5, 5.5))                               # the crown, half a block up
        self.assertEqual(self.w.get(23, 5, 8).name, 'stone_brick_slab')     # in the first opening
        self.assertIsNone(self.w.get(23, 4, 8))
        self.assertEqual(self.w.get(23, -1, 8).name, 'water')               # the river under it
        self.assertEqual(self.w.get(23, -4, 8).name, 'gravel')

    def test_solid_abutments(self):
        self.assertEqual({fam(self.w.get(11, y, 8)) for y in range(-3, 8)}, {'stone_bricks'})

    def test_words_errors(self):
        text = to_mason(open(FILE).read())
        with self.assertRaises(MasonError) as e:                           # the site must fit it exactly
            compile_text(text.replace('87x17 blocks', '88x17 blocks'))
        self.assertIn('87', str(e.exception))
        with self.assertRaises(MasonError) as e:                           # its banks place it
            compile_text(text.replace('\narch bridge:', '\nat: 3 from left, 6 from front\narch bridge:', 1))
        self.assertIn("leave out 'at:'", str(e.exception))
        with self.assertRaises(MasonError) as e:                           # only its own words
            compile_text(text + '\nchimney: left\n')
        self.assertIn('an arch bridge has no chimney', str(e.exception))


if __name__ == '__main__':
    unittest.main()
