"""The kitchen house (scenes/greymantle/kitchen_house/kitchen_house.mason.yaml),
its sizes in styles/greymantle.json (the kitchen house's measurements and
the style's proportions), in the plot's own frame, y 0 the walking level;
ward 1 stamps it on its plot (1, 2).

    python -m pytest -q tests/test_mason_kitchen_house.py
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
M = {k: v['value'] for k, v in _style['forms']['kitchen']['options']['kitchen_house_yard'].items()
     if isinstance(v, dict) and 'value' in v}
WIN = {k: v['value'] for k, v in _style['forms']['kitchen']['options']['kitchen_house_yard']['windows'].items()}
P = {k: v['value'] for k, v in _style['proportions'].items() if isinstance(v, dict)}
STOREY = P['storey_clear'] + P['floor_slab']      # 6 rows a storey
X0, Z0 = M['offset']
X1, Z1 = X0 + M['width'] - 1, Z0 + M['depth'] - 1


def inside(i):
    """The Python form's inside column or row i -> x (or z) from the corner."""
    return i + 1


class MasonKitchenHouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'kitchen_house', 'kitchen_house.mason.yaml'))

    def test_the_footprint(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (X0, X1, Z0, Z1))

    def test_the_walls_and_the_loft(self):
        x = self.b.box
        self.assertEqual((x.base, x.top), (0, STOREY * M['storeys'] - 1))      # walls y 0..5
        self.assertEqual(x.height, P['storey_clear'])                          # 4 clear rows
        self.assertEqual((x.thick, x.lid), (P['floor_slab'], 'spruce_planks'))   # the loft slab, 2 thick under the roof
        w, mx, mz = self.b.world, (X0 + X1) // 2, (Z0 + Z1) // 2
        self.assertEqual([w.get(mx, y, mz).name for y in (4, 5)], ['stone_bricks', 'spruce_planks'])   # slab_rows(1)
        self.assertEqual((x.walls, x.foot, x.corners), ('stone_bricks', 'cobblestone', 'stone_bricks'))
        self.assertTrue(x.weathered)
        self.assertEqual(x.floor, 'smooth_stone')

    def test_the_roof(self):
        r = self.b.roof
        self.assertEqual((r.style, r.ridge_along, r.pitch), ('gable', 'x', 'steep'))
        self.assertEqual(r.ridge_y, 13)                 # the Python steep_gable's top row (its "ridge" 14 is the row above)
        self.assertEqual(r.ridge_y, STOREY + 1 + 2 * ((M['depth'] - 1) // 2))   # from y 7 on the wall, two rows up for each one in

    def test_the_roof_has_no_eaves(self):
        x, w = self.b.box, self.b.world                   # steep_gable with eaves 0, verge 0
        tiles = [p for p, blk in w.items() if blk.name.startswith('deepslate_tile')]
        self.assertTrue(self.b.roof.flush)
        self.assertEqual((min(p[0] for p in tiles), max(p[0] for p in tiles)), (X0 + 1, X1 - 1))   # inside the gable walls
        self.assertEqual((min(p[2] for p in tiles), max(p[2] for p in tiles)), (Z0, Z1))
        self.assertEqual(min(p[1] for p in tiles), x.top + 1)   # a full block on the wall, then its stair

    def test_the_doors(self):
        d = self.b.door
        self.assertEqual(d.at['front'], (X0 + inside(M['door_ix']), 0, Z0))
        self.assertEqual(d.at['back'], (X0 + inside(M['door_ix']), 0, Z1))

    def test_the_windows(self):
        b = self.b
        self.assertEqual(b.windows.of(0, 'tall'), P['window_h'])
        front = sorted(x for x, _, z in b.windows.cells if z == Z0)
        self.assertEqual(front, [X0 + inside(i) for i in WIN['front']])
        left = sorted(z for x, _, z in b.windows.cells if x == X0)
        self.assertEqual(left, [Z0 + inside(i) for i in WIN['left']])       # the Python pair, placed (step 120)
        back = [x for x, _, z in b.windows.cells if z == Z1]
        self.assertEqual(back, [X0 + inside(i) for i in WIN['back']])
        self.assertFalse([c for c in b.windows.cells if c[1] > 0 and c[1] >= b.box.storey_base(1)])   # none in the loft

    def test_the_chimney_breast(self):
        c = self.b.chimney
        self.assertTrue(c.inside and c.hearth)
        self.assertEqual(c.cells, [(X1 - 1, Z0 + inside(i)) for i in M['chimney_iz']])   # against the east gable
        self.assertEqual(c.against, [(X1, Z0 + inside(i)) for i in M['chimney_iz']])
        self.assertEqual(c.fire, (X1 - 1, 0, Z0 + inside(M['hearth_iz'])))
        self.assertEqual(c.top, self.b.roof.ridge_y + 2)                    # the accent row, y 15
        w = self.b.world                                                    # the cap: a campfire in a ring of trapdoors
        self.assertEqual(w.get(X0 + 11, 16, Z0 + 3).name, 'campfire')
        self.assertEqual(sum(w.get(X0 + x, 16, Z0 + z).name == 'dark_oak_trapdoor'
                             for x, z in ((11, 2), (10, 3), (12, 3), (11, 4))), 4)

    def test_the_gable_walls_rise_to_the_slope(self):
        w = self.b.world                                                    # 'gable walls up': no verge past the ends
        self.assertTrue(self.b.roof.gable_walls)
        self.assertEqual(w.get(X0, 8, Z0 + 2).name.removeprefix('cracked_').removeprefix('mossy_'), 'stone_bricks')

    def test_the_door_surrounds_and_sills(self):
        w, dx = self.b.world, X0 + inside(M['door_ix'])
        for z in (Z0, Z1):
            self.assertEqual({w.get(x, y, z).name for x in (dx - 1, dx + 1) for y in range(3)} |
                             {w.get(dx, 2, z).name}, {'deepslate_bricks'})
        self.assertEqual(w.get(X0 + 2, 0, Z0).name, 'polished_diorite')     # under the first front window

    def test_the_kitchen_and_the_loft(self):
        names = lambda y: {blk.name for (x, yy, z), blk in self.b.world.items()   # noqa: E731
                           if yy == y and X0 < x < X1 and Z0 < z < Z1}
        self.assertTrue({'smoker', 'hopper', 'chest', 'spruce_stairs', 'water_cauldron', 'barrel'} <= names(0) | names(1))
        self.assertTrue({'red_bed', 'dark_oak_door', 'hay_block', 'barrel', 'chest'} <= names(6))   # the worker room and the stores

    def test_the_yard(self):
        w = self.b.world
        self.assertEqual(w.get(X0 + 1, -1, Z0 + 10).name, 'farmland')
        self.assertEqual(w.get(X0 + 1, 0, Z0 + 10).name, 'carrots')
        self.assertEqual(w.get(X0 + 8, 0, Z0 + 9).name, 'chopping_block')

    def test_the_ladder(self):
        self.assertEqual({(x, z) for x, _, z in self.b.ladder}, {(X0 + inside(0), Z1 - 1)})   # the Python's, the left wall's back


if __name__ == '__main__':
    unittest.main()
