"""The kitchen house written in Mason (scenes/greymantle/kitchen_house/
kitchen_house.mason): it keeps the form of the Python kitchen house
(castlekit's kitchen_house_yard form, its sizes in styles/greymantle.json),
which is not changed. Both are in the plot's own frame, y 0 the walking level.

Shared blocks from the walking level up: 611 of 719 cells (0.85) hold a
block in both, 442 the same block (436 before Greymantle 74 put its back
and left windows at the Python's blocks).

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
        cls.b = compile_file(os.path.join(STYLE, 'kitchen_house', 'kitchen_house.mason'))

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
        self.assertEqual((r.style, r.ridge_along, r.steep), ('gable', 'x', True))
        self.assertEqual(r.ridge_y, 13)                 # the Python steep_gable's top row (its "ridge" 14 is the row above)
        self.assertEqual(r.ridge_y, STOREY + 1 + 2 * ((M['depth'] - 1) // 2))   # from y 7 on the wall, two rows up for each one in

    def test_the_roof_has_no_eaves(self):
        x, w = self.b.box, self.b.world                   # steep_gable with eaves 0, verge 0
        tiles = [p for p, blk in w.items() if blk.name.startswith('deepslate_tile')]
        self.assertTrue(self.b.roof.flush)
        self.assertEqual((min(p[0] for p in tiles), max(p[0] for p in tiles)), (X0, X1))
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
        self.assertEqual(c.top, self.b.roof.ridge_y + 2)                    # the Python's accent row, y 15
        self.assertEqual(self.b.world.get(c.x, c.top + 1, c.z).name, 'deepslate_brick_slab')   # its cap slab, y 16

    def test_the_ladder(self):
        self.assertEqual({(x, z) for x, _, z in self.b.ladder}, {(X0 + inside(0), Z1 - 1)})   # the Python's, the left wall's back


if __name__ == '__main__':
    unittest.main()
