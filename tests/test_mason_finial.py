"""Tests for a finial on a spire (blockrender/mason/roof.py; `roof: spire,
..., topped with polished diorite then amethyst block`, YAML `topped with:
[...]`): step 127, the ward keep's beacon and the enchanting tower's finial.

    python -m pytest -q tests/test_mason_finial.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
GREY = os.path.join(ROOT, 'scenes', 'greymantle')
HOUSE = 'site: 1x1 chunks\nbox: 7 wide, 7 deep, 4 tall\nwalls: stone bricks\n'


def layer(w, y):
    return sorted(((x, z), b.name) for (x, yy, z), b in w.items() if yy == y)


class Step127Finial(unittest.TestCase):
    def test_on_the_needle(self):
        b = compile_file(os.path.join(STEPS, 'step127_topped_with_a_finial.mason.yaml'))
        r, w = b.roof, b.world
        self.assertEqual(r.topped, ('polished_diorite', 'amethyst_block', 'amethyst_cluster'))
        self.assertEqual([layer(w, r.ridge_y + k) for k in (1, 2, 3)],
                         [[((7, 7), n)] for n in r.topped])
        self.assertEqual(r.finial_top, r.ridge_y + 3)

    def test_each_layer_a_block_in(self):
        b = compile_file(os.path.join(STEPS, 'step127b_beacon_on_the_spire.mason.yaml'))
        r, w = b.roof, b.world
        self.assertEqual(layer(w, r.spire_top + 1), [((7, 7), 'iron_block')])   # the 3 x 3 top, a block in
        self.assertEqual(layer(w, r.spire_top + 2), [((7, 7), 'beacon')])
        self.assertEqual(r.finial_top, r.spire_top + 2)

    def test_on_a_spires_point(self):
        b = compile_text(HOUSE + 'roof: spire, deepslate tiles, topped with lantern\n')
        self.assertEqual([n for _, n in layer(b.world, b.roof.ridge_y + 1)], ['lantern'])   # on the tile wall

    def test_refused(self):
        for line, words in (('roof: gable, oak, topped with lantern', 'tops a spire'),
                            ('roof: spire, oak, topped with lantern, capped with lantern', 'once'),
                            ('roof: spire, oak, topped with gold nugget', 'no block')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE + line + '\n')


class GreymantleTops(unittest.TestCase):
    def test_the_keeps_iron_and_beacons(self):
        b = compile_file(os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'keep_tiers.mason'))
        self.assertEqual(len([c for c in layer(b.world, 98) if c[1] == 'iron_block']), 16)   # SPIRE_TIP 4
        self.assertEqual(len([c for c in layer(b.world, 99) if c[1] == 'beacon']), 4)        # BEACON 2
        self.assertEqual(b.roof.finial_top, 99)

    def test_the_enchanting_towers_finial(self):
        b = compile_file(os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'enchant_tower_form.mason'))
        self.assertEqual([layer(b.world, y) for y in (42, 43, 44)],
                         [[((7, 8), n)] for n in ('polished_diorite', 'amethyst_block', 'amethyst_cluster')])


if __name__ == '__main__':
    unittest.main()
