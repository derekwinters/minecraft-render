"""Färgargården (dye ward) checks, read from the built World: the curtain's inner faces and
the corner towers where the kits put them; Derek's clearance rule (every building and the
sheep pens keep WALL_CLEARANCE open blocks to the curtain and every tower above ground, and
no cellar reaches under them); 16 pens, one per colour, in the colour order, with their
2-wide gates on the walkway; the 12 garden strips.

    python -m unittest scenes/jarngard/ward_dye/test_ward_dye.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                             # noqa: E402

RES = K.build()
CL = K.clearances(RES)


class TestWardDye(unittest.TestCase):
    def test_ring_geometry(self):
        wall = K.ring_cells(RES)
        self.assertIn((46, 30), wall)
        self.assertNotIn((45, 30), wall)                 # east curtain inner face x 46
        self.assertIn((1, 30), wall)
        self.assertNotIn((2, 30), wall)                  # west curtain inner face x 1
        self.assertIn((20, 62), wall)
        self.assertNotIn((20, 61), wall)                 # back curtain inner face z 62
        towers = K.tower_cells(RES)
        self.assertIn((44, 60), towers)                  # back-east tower's inner corner
        self.assertIn((3, 60), towers)                   # back-west tower's inner corner

    def test_clearance_rule(self):
        for name in ('Dyehouse', 'Kiln house', 'Sheep pens'):
            self.assertGreaterEqual(CL[name]['gap'], K.WALL_CLEARANCE, name)
        for name in ('Dyehouse', 'Kiln house'):
            self.assertGreaterEqual(CL[name]['gap_below'], 0, name)   # never under the ring

    def test_pens(self):
        pg = RES['info']['pens']
        pens = [p for r in pg['rows'] for p in r['pens']]
        self.assertEqual(tuple(p['colour'] for p in pens), K.COLOURS)
        w, g = RES['world'], RES['g']
        for p in pens:
            for (x, z) in p['gate']:
                self.assertEqual(w.blocks[(x, g, z)].name, K.FENCE_GATE)
            a, b, c, d = p['inside']
            self.assertEqual((b - a + 1, d - c + 1), (K.PEN_IN_X, K.PEN_PITCH - 1))
        self.assertEqual(pg['walk'][1] - pg['walk'][0] + 1, K.WALK_W)

    def test_garden(self):
        strips = RES['info']['strips']
        self.assertEqual(len(strips), 12)
        self.assertEqual(sum(s['colour'] is not None for s in strips), 7)
        for s in strips:
            self.assertEqual((s['x'][1] - s['x'][0] + 1, s['z'][1] - s['z'][0] + 1), (K.STRIP_W, K.STRIP_L))


if __name__ == '__main__':
    unittest.main()
