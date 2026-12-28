"""The tavern (scenes/greymantle/tavern/tavern.mason.yaml): a 10 x 8 stone
storey over a barrel cellar, a calcite storey of guest rooms jettied over the
front, a gable roof and a stone chimney with its hearth, on one 16 x 16 plot;
y 0 the walking level (Y 93), the plot frame.

    python -m pytest -q tests/test_mason_tavern.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

BOX = (3, 12, 5, 12)          # ESTIMATE: the stone storey x 3..12, z 5..12
STAIR_Z = 11                  # ESTIMATE: the strip both flights share
CELLAR_FLOOR = -6             # COUNT: the cellar's floor row (Y 87)
BEDS = ('red_bed', 'blue_bed', 'green_bed')


class MasonTavern(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'tavern', 'tavern.mason.yaml'))
        cls.names = [blk.name for _, blk in cls.b.world.items()]

    def test_the_plot_and_the_storeys(self):
        x = self.b.box
        self.assertEqual((self.b.site.width, self.b.site.depth), (16, 16))
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), BOX)
        self.assertEqual(x.storeys, 2)
        self.assertEqual(x.jetty, 1)
        self.assertEqual(self.b.world.get(0, -1, 0).name, 'gravel')         # the lane
        self.assertEqual(min(p[1] for p, _ in self.b.world.items()), CELLAR_FLOOR)

    def test_no_odd_blocks(self):
        self.assertFalse(self.b.set_blocks)

    def test_the_scissor_stair(self):
        w = self.b.world
        up = [x for x in range(BOX[0], BOX[1]) if any(w.get(x, y, STAIR_Z) and w.get(x, y, STAIR_Z).name == 'spruce_stairs'
                                                     for y in range(0, 6))]
        down = [x for x in range(BOX[0], BOX[1]) if any(w.get(x, y, STAIR_Z) and w.get(x, y, STAIR_Z).name == 'stone_brick_stairs'
                                                       for y in range(-6, 0))]
        self.assertEqual(len(down), 4)                                     # the first under the floor
        self.assertEqual(len(up), 6)                                       # the top one in the upper floor
        self.assertTrue(set(down) <= set(up))                              # the cellar flight under the up flight

    def test_the_rooms(self):
        for bed in BEDS:
            self.assertEqual(self.names.count(bed), 2)
        self.assertGreaterEqual(self.names.count('barrel'), 30)            # the cellar's racks and the back bar
        self.assertEqual(self.names.count('smoker'), 1)
        self.assertEqual(self.names.count('spruce_hanging_sign'), 1)

    def test_the_hearth_and_the_cap(self):
        w = self.b.world
        self.assertEqual(w.get(3, 0, 9).name, 'campfire')                  # the fire in the west wall
        self.assertEqual(self.names.count('campfire'), 2)                  # and on the cap

    def test_the_jetty_on_corbels(self):
        w = self.b.world
        for x in (3, 6, 9):
            blk = w.get(x, 4, 4)
            self.assertEqual((blk.name, blk.props.get('half')), ('dark_oak_stairs', 'top'))


if __name__ == '__main__':
    unittest.main()
