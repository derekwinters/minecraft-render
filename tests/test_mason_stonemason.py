"""The stonemason written in Mason (scenes/greymantle/stonemason/
stonemason.mason): it keeps the form of the Python stonemason (castlekit's
vault_workshop form, its sizes in styles/greymantle.json), which is not
changed. Both are in the plot's own frame, y 0 the walking level.

Shared blocks from the walking level up: 608 of 673 cells (0.90) hold a
block in both, 459 the same block (446 before Greymantle 74 put its
windows at the Python's blocks).

    python -m pytest -q tests/test_mason_stonemason.py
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
M = {k: v['value'] for k, v in _style['forms']['workshop']['options']['vault_workshop'].items()
     if isinstance(v, dict) and 'value' in v}
P = {k: v['value'] for k, v in _style['proportions'].items() if isinstance(v, dict)}
ROLES = _style['roles']


class MasonStonemason(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'stonemason', 'stonemason.mason'))

    def test_the_footprint(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (*M['building_x'], *M['building_z']))

    def test_the_walls(self):
        x = self.b.box
        self.assertEqual((x.base, x.top), (0, P['storey_clear'] - 1))         # walls y 0..3 (p.clear - 1)
        self.assertEqual((x.walls, x.foot), (ROLES['wall'], ROLES['base']))
        self.assertEqual(x.corners, 'polished_diorite')                       # accent A quoins, light colourway
        self.assertTrue(x.weathered)
        self.assertEqual(self.b.world.get(x.x0, 0, x.z0).name, ROLES['base'])   # the quoins start on the foot

    def test_the_vault_under_the_whole_plot(self):
        x, w = self.b.box, self.b.world
        r0, r1 = M['vault_ring']
        self.assertTrue(x.cellar_whole)
        self.assertEqual(x.cellar, P['storey_clear'])                          # 4 clear rows
        for y in range(x.cellar_floor + 1, -1):
            self.assertEqual(w.get(r0, y, 7).name, ROLES['vault_wall'])         # the ring on the plot's edge
            self.assertEqual(w.get(7, y, r1).name, ROLES['vault_wall'])
            self.assertIsNone(w.get(r0 + 1, y, 7))
        self.assertEqual(w.get(7, x.cellar_floor, 7).name, ROLES['vault_wall'])

    def test_the_door_and_windows(self):
        b = self.b
        self.assertEqual([c[0] for c in b.door.cells], M['door_x'])
        front = sorted(c[0] for c in b.windows.cells if c[2] == b.box.z0)
        right = sorted(c[2] for c in b.windows.cells if c[0] == b.box.x1)
        self.assertEqual(front, M['window_x'])
        self.assertEqual(right, M['window_side_z'])
        self.assertEqual({c[1] for c in b.windows.cells}, {P['window_up']})
        self.assertEqual(b.windows.tall, P['window_h'])

    def test_the_roof(self):
        r, x, w = self.b.roof, self.b.box, self.b.world
        self.assertEqual((r.style, r.ridge_along, r.steep), ('gable', 'x', True))
        self.assertEqual(r.ridge_y, 15)                 # the Python steep_gable's top row (its "ridge" 16 is the row above)
        self.assertIsNotNone(w.get(7, x.top, x.z0 - M['roof_eaves']))              # eaves over the front
        self.assertIsNone(w.get(x.x0 - 1, x.top + 1, 7))                           # none at the gable ends


if __name__ == '__main__':
    unittest.main()
