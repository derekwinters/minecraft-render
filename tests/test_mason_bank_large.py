"""The large bank (scenes/greymantle/bank/bank_large.mason.yaml): a long
stone block on a deepslate brick podium across two plots, an attic
strongroom over the middle, a 5 x 5 tower at every corner (the back left
one the spiral stair, the others with rooms upstairs), buttresses at the
back, a six-column colonnade; the six-teller hall, the counting room and
storage, the vault behind a 2-thick wall, the strongroom with the beacon.
y 0 the walking level (Y 93), the plot frame.

    python -m pytest -q tests/test_mason_bank_large.py
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

BOX = (3, 28, 4, 12)          # ESTIMATE: the body's walls x 3..28, z 4..12
BLOCKS = 6422                 # COUNT: every block the file builds, the plots' ground too
BUTTRESS_X = (9, 13, 18, 22)  # ESTIMATE: against the back wall (z 13)
VAULT_PIER = (10, 15, 8)      # ESTIMATE: the vault door's pier in the wall's far leaf


class MasonBankLarge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'bank', 'bank_large.mason.yaml'))
        cls.names = Counter(blk.name for _, blk in cls.b.world.items())

    def test_the_plots_and_the_storeys(self):
        x = self.b.box
        self.assertEqual((self.b.site.width, self.b.site.depth), (32, 16))
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), BOX)
        self.assertEqual(x.storeys, 4)
        self.assertEqual(len(list(self.b.world.items())), BLOCKS)

    def test_three_block_lines(self):
        self.assertEqual(len(self.b.set_blocks), 3)                       # the porch lanterns, the attic panel

    def test_the_buttresses(self):
        w = self.b.world
        for x in BUTTRESS_X:
            self.assertEqual(w.get(x, 0, 13).name, 'deepslate_bricks')    # the foot
            self.assertEqual(w.get(x, 19, 13).name, 'stone_brick_stairs')  # the cap

    def test_the_door_head_and_its_lintel(self):
        w = self.b.world
        self.assertEqual(w.get(15, 3, 4).name, 'chiseled_stone_bricks')
        self.assertEqual(w.get(15, 4, 4).name, 'polished_andesite')

    def test_the_tellers_and_the_vault(self):
        self.assertEqual(self.names['villager'], 6)
        self.assertEqual(self.b.world.get(*VAULT_PIER).name, 'iron_block')
        self.assertEqual(self.names['iron_door'], 4)
        self.assertEqual(self.names['beacon'], 1)
        self.assertEqual(self.names['armor_stand'], 2)                    # the guard room's and the strongroom's

    def test_the_stair_tower(self):
        w = self.b.world
        treads = [p for p, blk in w.items() if blk.name == 'stone_brick_stairs' and 2 <= p[0] <= 6 and 9 <= p[2] <= 13
                  and 1 <= p[1] <= 14]
        self.assertEqual(len(treads), 14)                                 # up to the vault floor
        self.assertEqual(w.get(6, 0, 11).name, 'polished_andesite')       # its doorway's sill, the plain floor


if __name__ == '__main__':
    unittest.main()
