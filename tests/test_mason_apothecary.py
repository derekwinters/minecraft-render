"""The apothecary (scenes/greymantle/apothecary/apothecary.mason.yaml): a
7 x 5 rubble shop range under a low hipped roof, a round kiln 7 wide with a
stillroom and a slatted drying floor under a cone and a calcite cowl, and a
walled herb garden, on one 16 x 16 plot; y 0 the walking level (Y 93).

    python -m pytest -q tests/test_mason_apothecary.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

RANGE = (3, 9, 3, 7)          # ESTIMATE: the range x 3..9, z 3..7
KILN = (6, 12, 7, 13)         # ESTIMATE: the drum, 7 wide, x 6..12, z 7..13


class MasonApothecary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'apothecary', 'apothecary.mason.yaml'))
        cls.names = [blk.name for _, blk in cls.b.world.items()]

    def test_the_range_and_the_kiln(self):
        x, k = self.b.box, self.b.others['kiln']
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), RANGE)
        self.assertEqual((k.box.x0, k.box.x1, k.box.z0, k.box.z1), KILN)
        self.assertEqual(k.box.shape, 'round')
        self.assertEqual(self.b.roof.pitch, 'low')
        self.assertEqual((k.roof.cowl, k.roof.vane), ('calcite', True))

    def test_the_bed_beside_the_one_brewing_stand(self):
        w = self.b.world
        self.assertEqual(self.names.count('brewing_stand'), 1)
        self.assertEqual(w.get(5, 0, 6).name, 'brewing_stand')
        self.assertEqual(w.get(4, 0, 6).name, 'white_bed')

    def test_the_stillroom(self):
        w = self.b.world
        self.assertEqual(w.get(9, -1, 10).name, 'campfire')                # sunk in the floor
        self.assertEqual(self.names.count('cauldron'), 6)                  # four round the fire, two outside
        self.assertEqual(self.names.count('weathered_cut_copper'), 3)      # the still's pipe

    def test_the_drying_floor(self):
        self.assertTrue(self.b.others['kiln'].box.slatted)
        self.assertEqual(self.names.count('ladder'), 0)                    # a curved stair, not a ladder
        w = self.b.world
        treads = [(9, 0, 8), (10, 1, 8), (10, 2, 9), (11, 3, 9), (11, 4, 10)]
        self.assertEqual([w.get(*c).name for c in treads], ['spruce_stairs'] * 5)
        self.assertEqual([w.get(*c).props['facing'] for c in treads], ['+x', '+z', '+x', '+z', '+z'])
        self.assertEqual(sorted(p for p, blk in w.items() if blk.name == 'spruce_fence' and p[1] == 5),
                         [(9, 5, 8), (9, 5, 9), (10, 5, 10)])              # the railing round the opening
        self.assertEqual(w.get(9, 4, 10).name, 'copper_grate')            # over the fire
        self.assertEqual(w.get(9, -2, 10).name, 'deepslate_bricks')       # under it
        self.assertEqual(self.names.count('hanging_roots'), 13)
        self.assertEqual(self.names.count('cobweb'), 3)

    def test_the_cleric_arch_and_the_doors(self):
        w = self.b.world
        self.assertEqual((w.get(4, 2, 4).props['facing'], w.get(4, 2, 4).props['half']), ('-x', 'top'))
        self.assertEqual((w.get(5, 2, 4).props['facing'], w.get(5, 2, 4).props['half']), ('+x', 'top'))
        self.assertEqual(w.get(4, 3, 5).name, 'candle')
        self.assertEqual(w.get(6, 2, 3).name, 'chiseled_stone_bricks')   # the front door's head
        self.assertEqual({w.get(5, 2, 3).name, w.get(7, 2, 3).name}, {'polished_andesite_stairs'})
        self.assertEqual(w.get(6, 2, 7).name, 'polished_andesite')       # the back door's

    def test_the_cone_is_a_shell(self):
        w = self.b.world
        self.assertIsNone(w.get(9, 13, 10))
        self.assertEqual({w.get(x, 13, z).name for x in (8, 9, 10) for z in (9, 10, 11) if (x, z) != (9, 10)},
                         {'deepslate_tiles'})

    def test_calcite_only_in_the_cowl(self):
        self.assertEqual({p[1] for p, blk in self.b.world.items() if blk.name == 'calcite'} - {14, 15}, set())

    def test_the_garden(self):
        for crop in ('nether_wart', 'sweet_berry_bush', 'red_mushroom', 'brown_mushroom'):
            self.assertIn(crop, self.names)
        w = self.b.world
        self.assertEqual([w.get(x, 0, z).name for x, z in ((3, 8), (4, 8), (3, 9), (4, 9))],
                         ['red_mushroom', 'brown_mushroom', 'brown_mushroom', 'red_mushroom'])   # a checkerboard
        self.assertEqual(w.get(3, -1, 10).name, 'grass_block')            # the berries' ground
        self.assertEqual(w.get(5, -1, 9).name, 'dirt_path')               # the path from the back door
        self.assertEqual(len(self.b.set_blocks), 6)


if __name__ == '__main__':
    unittest.main()
