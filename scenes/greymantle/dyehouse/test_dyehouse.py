"""Dyehouse checks: it stands on 10 x 28 (ward x 34..43, z 18..45), the cellar under the
building; the storage counts (16 dyes, 16 wool, 16 concrete, the 10 inputs as double
chests; 16 carpets, 16 beds, 16 banners as single chests) in the colour order; the golem
model's rules (no chest under a solid block, 7 bays of at most 10 chests, one copper chest
+ golem per bay under a straight 5-hopper column from its deposit barrel, no plain chest
within the golems' vertical reach outside the cellar, polished-blackstone buttons, an
iron door); no two loft singles side by side; the stairs have headroom; subtle glow;
every block exports to a vanilla block.

    python -m unittest scenes/greymantle/dyehouse/test_dyehouse.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dyehouse_kit as K                             # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402
from blockrender.palette import PALETTE              # noqa: E402

W, INFO = K.build(context=False)
LIGHTS = ('lantern', 'soul_lantern', 'candle', 'campfire', 'torch', 'furnace')
OK_ON_CHEST = ('chest', 'copper_chest', 'hopper', 'item_frame', 'air', 'lantern')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


class TestDyehouse(unittest.TestCase):
    def test_footprint_and_clearance(self):
        self.assertEqual((K.W, K.D), (10, 28))
        self.assertEqual(K.WARD_X0 + K.W - 1 + K.WALL_CLEARANCE + 1, 46)   # east curtain inner face
        walls = [p for p, b in W.blocks.items() if p[1] >= K.GROUND and not b.name.endswith('_banner')]
        self.assertEqual(min(p[0] for p in walls), 0)
        self.assertEqual(max(p[0] for p in walls), K.W - 1)
        self.assertEqual((min(p[2] for p in walls), max(p[2] for p in walls)), (0, K.D - 1))
        banners = cells('white_banner') + [p for p, b in W.blocks.items() if b.name.endswith('_banner')]
        self.assertTrue(all(p[0] == -1 for p in banners))              # west side, over the lane
        self.assertTrue(all(p[1] - K.GROUND >= 6 for p in banners))   # over the 4-row lane overhead

    def test_cellar_under_the_building(self):
        below = [p for p in W.blocks if p[1] < K.GROUND - 1]
        self.assertEqual(min(p[0] for p in below), 0)
        self.assertEqual(max(p[0] for p in below), K.W - 1)
        self.assertEqual(min(p[2] for p in below), 0)
        self.assertEqual(max(p[2] for p in below), K.D - 1)

    def test_storage_counts(self):
        s = K.storage_counts(INFO)
        for k, n in (('dyes', 16), ('wool', 16), ('concrete', 16), ('inputs', 10), ('carpets', 16),
                     ('beds', 16), ('banners', 16), ('copper', 7), ('golems', 7), ('hoppers', 35)):
            self.assertEqual(s[k], n, k)
        labels = [c['label'] for c in INFO['cellar_chests']]
        for name, _ in K.INPUTS:
            self.assertIn(name, labels)

    def test_colour_order(self):
        cols = [cl for cl in INFO['columns'] if cl['kind'] == 'colour']
        west = [cl['key'] for cl in sorted(cols, key=lambda c: c['cells'][0][1]) if cl['cells'][0][0] == 1]
        east = [cl['key'] for cl in sorted(cols, key=lambda c: c['cells'][0][1]) if cl['cells'][0][0] == 8]
        self.assertEqual(tuple(west + east), K.COLOURS)
        loft_w = [c['colour'] for c in sorted(INFO['loft_chests'], key=lambda c: c['cell'][2])
                  if c['cell'][0] == 1 and c['kind'] == 'carpet']
        self.assertEqual(tuple(loft_w), K.WEST_COLOURS)
        banners = sorted((p[2], b.name) for p, b in W.blocks.items() if b.name.endswith('_banner'))
        self.assertEqual(tuple(n[:-len('_banner')] for _, n in banners), K.COLOURS)

    def test_chests_open(self):
        for p in cells('chest') + cells('copper_chest'):
            above = W.blocks.get((p[0], p[1] + 1, p[2]))
            self.assertTrue(above is None or above.name in OK_ON_CHEST or not PALETTE[above.name].opaque,
                            (p, above and above.name))

    def test_bays_and_golems(self):
        for bay, b in INFO['bays'].items():
            self.assertLessEqual(len(b['chests']), 10, bay)
            cx, cy, cz = b['copper']
            self.assertEqual(cy, K.CELLAR)
            self.assertEqual([p[1] for p in b['column']], list(range(K.GROUND - 1, K.CELLAR, -1)))
            self.assertTrue(all((p[0], p[2]) == (cx, cz) for p in b['column']))
            self.assertEqual(W.blocks[b['deposit']].name, 'barrel')
        self.assertEqual(len(cells('copper_golem')), 7)
        self.assertEqual(len(cells('iron_door')), 2)          # one door, two halves
        self.assertEqual(len(cells('polished_blackstone_button')), 2)
        self.assertFalse(cells('copper_button'))

    def test_no_plain_chest_in_golem_reach_outside_the_cellar(self):
        for p in cells('chest'):
            in_cellar = K.LOW <= p[1] <= K.CELLAR + 1
            if not in_cellar:
                self.assertGreater(p[1] - K.CELLAR, 8, p)    # ~8-row vertical search (RESEARCH)

    def test_loft_singles_never_side_by_side(self):
        loft = [c['cell'] for c in INFO['loft_chests']]
        s = set(loft)
        for x, y, z in loft:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                self.assertNotIn((x + dx, y, z + dz), s)

    def test_stairs_headroom(self):
        for x, y, z in INFO['loft_stair']:
            for dy in (1, 2, 3):
                self.assertNotIn((x, y + dy, z), W.blocks, (x, y, z, dy))
        for x, y, z in INFO['stair']:
            for dy in (1, 2):
                self.assertNotIn((x, y + dy, z), W.blocks, (x, y, z, dy))

    def test_subtle_glow(self):
        self.assertLessEqual(len([b for b in W.blocks.values() if b.name in LIGHTS]), K.LIGHTS_MAX)

    def test_exports_as_vanilla(self):
        m = Mapper(W)
        for pos, b in W.blocks.items():
            if b.name in ENTITIES:
                continue
            self.assertIsNotNone(m.state(pos), (pos, b))


if __name__ == '__main__':
    unittest.main()
