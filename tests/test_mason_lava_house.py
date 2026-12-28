"""The lava house written in Mason (scenes/greymantle/lava_house/
lava_house.mason): it keeps the form of the Python lava house (castlekit's
cauldron_hall form, its sizes in styles/greymantle.json), which is not
changed. Both are in the house's own frame (the Python's turn 0: the door at
the front), y 0 the walking level.

Shared blocks from the walking level up: 1038 of 1334 cells (0.78) hold a
block in both, 764 the same block (760 before Greymantle 74 put its upper
windows at the Python's blocks).

    python -m pytest -q tests/test_mason_lava_house.py
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

with open(os.path.join(STYLE, 'styles', 'greymantle.json')) as f:
    _style = json.load(f)
M = {k: v['value'] for k, v in _style['forms']['lava_house']['options']['cauldron_hall'].items()
     if isinstance(v, dict) and 'value' in v}
P = {k: v['value'] for k, v in _style['proportions'].items() if isinstance(v, dict)}
STOREY = P['storey_clear'] + P['floor_slab']      # 6 rows a storey
X0, X1 = M['body_x']
Z0, Z1 = M['body_z']


class MasonLavaHouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'lava_house', 'lava_house.mason'))

    def test_the_footprint(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (X0, X1, Z0, Z1))

    def test_the_storeys(self):
        x = self.b.box
        self.assertEqual(x.storeys, M['storeys'])
        self.assertEqual(x.storey_base(1), STOREY)                        # the gallery walks at y 6
        self.assertEqual(x.top, STOREY * M['storeys'] - 1)                 # y 11: the roof deck's top row
        self.assertEqual((x.thick, x.lid), (P['floor_slab'], 'stone_bricks'))   # the slab and the deck, 2 thick
        self.assertEqual((x.walls, x.foot, x.corners, x.floor), ('stone_bricks', 'cobblestone', 'stone_bricks',
                                                                 'stone_bricks'))
        self.assertTrue(x.weathered)
        self.assertEqual((x.band, x.band_at), ('polished_diorite', 'at'))  # accent A at the upper slab
        self.assertEqual(self.b.world.get(X0 + 3, 4, Z0).name, 'polished_diorite')   # both its rows, y 4..5
        self.assertEqual(self.b.world.get(X0 + 3, 5, Z0).name, 'polished_diorite')
        self.assertEqual((x.crown, x.crown_high), ('deepslate_bricks', 1))   # accent B's eaves course
        self.assertEqual(self.b.world.get(X0 + 3, 11, Z0).name, 'deepslate_bricks')

    def test_the_roof(self):
        r, x, w = self.b.roof, self.b.box, self.b.world
        self.assertEqual((r.style, r.steep, bool(r.flush)), ('hip', False, M['roof_overhang'] == 0))
        tiles = [p for p, blk in w.items() if blk.name.startswith('deepslate_tile')]
        self.assertEqual((min(p[0] for p in tiles), max(p[0] for p in tiles)), (X0, X1))
        self.assertEqual((min(p[2] for p in tiles), max(p[2] for p in tiles)), (Z0, Z1))
        self.assertEqual(r.ridge_y - (x.top + 1), (X1 - X0 + 1) // 2 - 1)   # one ring a row, as hip_roof

    def test_the_door(self):
        d = self.b.door
        self.assertEqual((d.at['front'][0], d.wide, d.block), (M['door_x'][0], 2, 'iron_door'))

    def test_the_windows(self):
        cells, x = self.b.windows.cells, self.b.box
        for side in (X0, X1):
            self.assertEqual(sorted(z for cx, y, z in cells if cx == side and y == 1), M['ground_win_z'])
            up = [z for cx, y, z in cells if cx == side and y == x.storey_base(1) + 1]
            for z0, z1 in M['up_win_side']:                                # Mason's pairs inside each Python run
                self.assertTrue([z for z in up if z0 <= z <= z1])
        front = sorted(cx for cx, y, z in cells if z == Z0)
        self.assertEqual(front, M['up_win_fb'])
        self.assertEqual({self.b.world.get(*c).name for c in cells}, {'iron_bars'})

    def test_the_vent_stack(self):
        c = self.b.chimney
        self.assertEqual(sorted(cx for cx, _ in c.cells), M['vent_x'])
        self.assertEqual({cz for _, cz in c.cells}, {Z1 - 1})              # the Python's vent_z 11 is a block further in
        self.assertEqual(c.top, M['vent_top'])                             # y 18, a row over the ridge
        self.assertEqual(self.b.world.get(c.x, c.top + 1, c.z).name, 'stone_brick_slab')   # the cap row, y 19

    def test_the_ladder_at_the_stair_foot(self):
        self.assertEqual({(x, z) for x, _, z in self.b.ladder}, {(X0 + 1, Z1 - 1)})   # the Python stair's foot (3, 12)


if __name__ == '__main__':
    unittest.main()
