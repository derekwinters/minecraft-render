"""The tavern written in Mason (scenes/greymantle/tavern/tavern.mason): it keeps
the form of the Python tavern (tavern_kit.py), which is not changed. Mason's y 0
is the Python tavern's walking level, Y GROUND.

    python -m pytest -q tests/test_mason_tavern.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'tavern')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'greymantle'))
sys.path.insert(0, KIT)

import tavern_kit as K                                   # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

G = K.GROUND


class MasonTavern(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'tavern.mason'))

    def test_the_footprint_and_jetty(self):
        x = self.b.box
        self.assertEqual((self.b.site.width, self.b.site.depth), (K.PLOT, K.PLOT))
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (K.X0, K.X1, K.Z0, K.Z1))
        up = x.storey_box(1)
        self.assertEqual((x.jetty, up.z0, up.z1), (K.JETTY, K.UP_Z[0], K.UP_Z[1]))

    def test_the_heights(self):
        x = self.b.box
        self.assertEqual(x.base + G, K.GROUND)                        # the floor at the pad, Y 92
        self.assertEqual(x.height, K.STONE_ROWS)
        self.assertEqual(x.storey_base(1) + G, K.F_UPPER)             # the floor between at Y 98
        self.assertEqual(x.top + G, K.PLATE_Y)                        # the upper rows and the plate
        self.assertEqual(x.cellar, K.CELLAR_ROWS)
        self.assertEqual(x.cellar_floor + G, K.F_CELLAR - 1)          # the cellar's floor blocks, Y 87

    def test_the_roof(self):
        r = self.b.roof
        self.assertEqual((r.style, r.ridge_along, r.steep), ('gable', 'x', False))   # 45 degrees, along x
        self.assertEqual(r.ridge_y + G, K.RIDGE_Y)
        w = self.b.world
        self.assertEqual(w.get(K.X0 - K.VERGE, K.PLATE_Y - G, K.EAVE_Z0).name, 'deepslate_tile_stairs')   # eave and verge

    def test_the_walls_and_corners(self):
        b, w, x = self.b, self.b.world, self.b.box
        self.assertEqual((x.walls, x.foot, x.upstairs), ('stone_bricks', 'cobblestone', 'calcite'))
        self.assertTrue(x.weathered)
        self.assertEqual((x.corners, x.upper_corners), ('stone_bricks', 'dark_oak_log'))
        up = x.storey_box(1)
        self.assertEqual(w.get(up.x0, K.F_UPPER - 1 - G, up.z0).name, 'dark_oak_log')   # the sill beam's corner, Y 98
        self.assertEqual(w.get(K.X1, K.PLATE_Y - G, K.Z1).name, 'dark_oak_log')        # the back corner post at the plate
        self.assertEqual(w.get(K.X0, 0, K.Z0).name, 'cobblestone')                     # the stone corner's foot
        self.assertEqual(x.band, 'polished_diorite')                                    # the band at Y 97
        for bx, bz in ((K.X0, K.Z0), (K.X0 + 2, K.Z0), (K.X1, K.Z1 - 2)):
            self.assertEqual(w.get(bx, K.BAND_Y - G, bz).name, 'polished_diorite', (bx, bz))
        self.assertEqual(x.crown, 'dark_oak_log')                                       # the plate, the frame's top row
        self.assertEqual(x.top, K.PLATE_Y - G)
        for px, pz in ((K.X0 + 2, up.z0), (K.X0, K.Z1 - 2)):
            self.assertEqual(w.get(px, K.PLATE_Y - G, pz).name, 'dark_oak_log', (px, pz))

    def test_the_timber_posts(self):
        w, x = self.b.world, self.b.box
        self.assertEqual((x.posts, x.posts_every, x.posts_up), ('dark_oak_log', 3, True))
        zf, zb = K.UP_Z
        for y in range(K.F_UPPER, K.PLATE_Y):
            for px in K.POSTS_X:                                         # the front and back posts match
                for pz in (zf, zb):
                    self.assertEqual(w.get(px, y - G, pz).name, 'dark_oak_log', (px, y, pz))
            for pz in (7, 10):                                           # the sides: every 3, not the Python's z 9
                self.assertEqual(w.get(K.X0, y - G, pz).name, 'dark_oak_log', (y, pz))
        self.assertEqual(w.get(K.X0 + 3, K.GROUND - G + 1, K.Z0).name, 'stone_bricks')   # none on the stone storey

    def test_the_door_chimney_and_stairs(self):
        b = self.b
        self.assertEqual(b.door.at['front'][0], K.DOOR_X)
        self.assertEqual(b.door.block, 'dark_oak_door')
        c = b.chimney
        self.assertEqual(c.x, K.CHIMNEY_X)
        self.assertEqual(c.cells, [(K.CHIMNEY_X, z) for z in range(K.CHIMNEY_Z[0], K.CHIMNEY_Z[1] + 1)])   # 3 wide
        self.assertEqual(c.fire, (K.X0, 0, K.HEARTH_Z))
        self.assertEqual(c.top + G, K.CHIMNEY_TOP)                       # the Python stack's last row
        self.assertEqual({self.b.world.get(c.x, c.top + 1, z).name for z in (c.cells[0][1], c.cells[-1][1])},
                         {'stone_brick_slab'})                            # the Python's trim slabs at its ends
        self.assertEqual({z for _, _, z in b.stairs.cells}, set(K.STAIR_Z))   # along the back wall
        self.assertFalse(b.ladder)

    def test_the_front_windows(self):
        b, x = self.b, self.b.box
        front = sorted(c[0] for c in b.windows.cells if c[2] == K.Z0 and c[1] == 1)
        self.assertEqual(tuple(front), K.WIN_FRONT)
        upper = sorted(c[0] for c in b.windows.cells if c[2] == K.UP_Z[0])
        self.assertEqual(tuple(upper), K.UP_WIN_FRONT)
        self.assertEqual(b.windows.of(0, 'tall'), K.WIN_H)


    def test_the_lane_lawn_and_path(self):
        b, y = self.b, self.b.yard
        self.assertEqual((y.lane, y.lane_block, y.ground), (K.BORDER, 'gravel', 'grass_block'))
        self.assertEqual(sorted({x for x, _ in y.paths}), list(range(K.PATH_X[0], K.PATH_X[1] + 1)))
        self.assertEqual(sorted({z for _, z in y.paths}), list(range(K.USABLE_Z[0], K.Z0 - 1 + 1)))
        self.assertEqual(b.world.get(K.PATH_X[0], -1, K.USABLE_Z[0]).name, 'dirt_path')
        self.assertEqual(b.world.get(0, -1, 0).name, 'gravel')

if __name__ == '__main__':
    unittest.main()
