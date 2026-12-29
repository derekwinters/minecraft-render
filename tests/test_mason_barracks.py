"""The barracks (scenes/greymantle/barracks/barracks.mason.yaml): the
garrison's quarters on two plots, three crenellated tiers set back on a
battered deepslate base; the mess hall with its hearth and long tables,
the bunk tier with the sergeant's room, the iron-banded kit room on top
whose lid is the watch platform, a ladder up its outside. y 0 the walking
level (Y 93), the plot frame.

    python -m pytest -q tests/test_mason_barracks.py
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
from blockrender.mason.labels import labels, section_labels   # noqa: E402

TIERS = [(3, 28, 3, 12), (7, 24, 4, 12), (10, 21, 5, 12)]   # ESTIMATE: each tier's walls
FLOORS = [9, 15]              # ESTIMATE: the bunk tier's and the kit room's floors (Y 102, Y 108)
DECK = 21                     # ESTIMATE: the watch platform's floor (Y 114)
BLOCKS = 3451                 # COUNT: every block the file builds, the plots' ground too
LADDER = (22, 9)              # ESTIMATE: up the kit room's right face
PORTAL = (14, 17, 2)          # ESTIMATE: the portal's jambs, a block out from the door


class MasonBarracks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'barracks', 'barracks.mason.yaml'))
        cls.names = Counter(blk.name for _, blk in cls.b.world.items())

    def test_the_tiers(self):
        x = self.b.box
        self.assertEqual((self.b.site.width, self.b.site.depth), (32, 16))
        self.assertEqual([(s.x0, s.x1, s.z0, s.z1) for s in map(x.storey_box, range(3))], TIERS)
        self.assertEqual([x.storey_base(i) for i in (1, 2)], FLOORS)
        self.assertEqual(x.top, DECK)
        self.assertEqual(len(list(self.b.world.items())), BLOCKS)

    def test_no_block_lines(self):
        self.assertEqual(len(self.b.set_blocks), 0)

    def test_the_kit_room_walls(self):
        w = self.b.world
        self.assertEqual(w.get(10, 16, 8).name, 'iron_block')           # a band at row 1
        self.assertEqual(w.get(10, 19, 8).name, 'iron_block')           # and at row 4
        self.assertEqual(w.get(11, 17, 8).name, 'deepslate_bricks')     # 2 thick
        self.assertEqual(w.get(10, 23, 5).name, 'iron_block')           # a corner strap up to the merlons

    def test_the_ladder_to_the_watch_platform(self):
        w = self.b.world
        x, z = LADDER
        self.assertEqual({w.get(x, y, z).name for y in range(FLOORS[1], DECK + 1)}, {'ladder'})
        self.assertIsNone(w.get(x, DECK + 1, z))                        # the parapet's gap at its head

    def test_the_portal(self):
        w = self.b.world
        for x in PORTAL[:2]:
            self.assertEqual(w.get(x, 1, PORTAL[2]).name, 'polished_diorite')
        self.assertEqual(w.get(PORTAL[0], 6, PORTAL[2]).name, 'polished_diorite_slab')

    def test_the_rooms(self):
        n = self.names
        self.assertEqual((n['red_bed'], n['blue_bed']), (20, 2))
        self.assertEqual((n['item_frame'], n['armor_stand'], n['red_banner']), (36, 6, 14))
        self.assertEqual((n['campfire'], n['iron_door'], n['lever']), (2, 4, 1))

    def test_the_parapet_label_on_the_top_tier(self):
        top = self.b.box.storey_box(self.b.box.storeys - 1)
        lab = next(lb for lb in labels(self.b, 'front') if lb.text.startswith('roof:'))
        self.assertTrue(top.x0 <= lab.at[0] <= top.x1)

    def test_the_outside_stairs_a_flight_a_side(self):
        lab = next(lb for lb in section_labels(self.b) if lb.text.startswith('stairs:'))
        self.assertIn('6 up on each side', lab.text)


if __name__ == '__main__':
    unittest.main()
