"""Kiln house checks: it stands on 10 x 8 (ward x 34..43, z 50..57), roof and chimney
inside, both cellar levels under the building; the storage counts (16 stained glass, 16
terracotta, 16 glazed terracotta) in the colour order; no chest under a solid block and no
chest in a corner; furnaces (not blast furnaces) fed by hopper lines into floor barrels;
the ladder reaches both levels; subtle glow; every block exports to a vanilla block.

    python -m unittest scenes/greymantle/kiln_house/test_kiln_house.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kiln_house_kit as K                           # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402
from blockrender.palette import PALETTE              # noqa: E402

W, INFO = K.build(context=False)
LIGHTS = ('lantern', 'soul_lantern', 'candle', 'campfire', 'torch')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


class TestKilnHouse(unittest.TestCase):
    def test_footprint_and_clearance(self):
        xs = [p[0] for p in W.blocks]
        zs = [p[2] for p in W.blocks]
        self.assertEqual((min(xs), max(xs), min(zs), max(zs)), (0, K.W - 1, 0, K.D - 1))
        x1, z1 = K.WARD_X0 + K.W - 1, K.WARD_Z0 + K.D - 1
        self.assertGreaterEqual(46 - x1 - 1, K.WALL_CLEARANCE)       # east curtain inner face x 46
        self.assertGreaterEqual(62 - z1 - 1, K.WALL_CLEARANCE)       # back curtain inner face z 62
        self.assertGreaterEqual(max(44 - x1, 60 - z1) - 1, K.WALL_CLEARANCE)   # tower corner (44, 60)

    def test_storage_counts(self):
        s = K.storage_counts(INFO)
        self.assertEqual((s['stained'], s['terracotta'], s['glazed']), (16, 16, 16))
        self.assertEqual(s['double'], 54)

    def test_colour_order(self):
        cols = [c for c in K.columns() if c['colour']]
        self.assertEqual(tuple(c['colour'] for c in cols), K.COLOURS)

    def test_chests_open_and_corners_solid(self):
        for p in cells('chest'):
            above = W.blocks.get((p[0], p[1] + 1, p[2]))
            self.assertTrue(above is None or above.name in ('chest', 'item_frame', 'lantern')
                            or not PALETTE[above.name].opaque, (p, above and above.name))
            self.assertNotIn((p[0], p[2]), {(1, 1), (8, 1), (1, 6), (8, 6)})

    def test_furnace_bank(self):
        self.assertEqual(len(cells('furnace')), 6)
        self.assertFalse(cells('blast_furnace'))
        for g in INFO['bank']['groups']:
            self.assertEqual(W.blocks[g['outlet']].name, 'barrel')

    def test_ladder_reaches_both_levels(self):
        lx, lz = K.LADDER
        for y in range(K.LEVELS[1], K.GROUND):
            self.assertEqual(W.blocks[(lx, y, lz)].name, 'ladder', y)

    def test_subtle_glow(self):
        self.assertLessEqual(len([b for b in W.blocks.values() if b.name in LIGHTS]), 8)

    def test_exports_as_vanilla(self):
        m = Mapper(W)
        for pos, b in W.blocks.items():
            if b.name in ENTITIES:
                continue
            self.assertIsNotNone(m.state(pos), (pos, b))


if __name__ == '__main__':
    unittest.main()
