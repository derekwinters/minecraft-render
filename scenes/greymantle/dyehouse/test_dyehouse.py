"""Dyehouse checks: above ground it stands on 10 x 12 (ward x 34..43, z 18..29), one plot;
the cellar keeps 10 x 28 (ward z 18..45) under the building and the yard behind; the
storage counts (16 dyes, 16 wool, 16 concrete, the 10 inputs as double
chests; 16 carpets, 16 beds, 16 banners as single chests) in the colour order; the golem
model's rules (no chest under a solid block, 7 bays of at most 10 chests, one copper chest
+ golem per bay fed by an unbroken hopper line from its deposit barrel inside the building,
no plain chest within the golems' vertical reach outside the cellar, polished-blackstone
buttons, an iron door); no two loft singles join into a double; the stair and the ladder
have headroom; subtle glow;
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
FACING = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z',
          (0, -1, 0): '-y'}
OK_ON_CHEST = ('chest', 'copper_chest', 'hopper', 'item_frame', 'air', 'lantern')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


class TestDyehouse(unittest.TestCase):
    def test_footprint_and_clearance(self):
        self.assertEqual((K.W, K.DB, K.D), (10, 12, 28))
        self.assertEqual(K.WARD_X0 + K.W - 1 + K.WALL_CLEARANCE + 1, 46)   # east curtain inner face
        walls = [p for p, b in W.blocks.items() if p[1] >= K.GROUND and not b.name.endswith('_banner')]
        self.assertEqual(min(p[0] for p in walls), 0)
        self.assertEqual(max(p[0] for p in walls), K.W - 1)
        self.assertEqual((min(p[2] for p in walls), max(p[2] for p in walls)), (0, K.DB - 1))
        banners = [p for p, b in W.blocks.items() if b.name.endswith('_banner')]
        self.assertEqual(len(banners), 16)
        self.assertTrue(all(p[0] == -1 or p[2] == -1 for p in banners))   # west wall, north gable
        self.assertTrue(all(p[1] - K.GROUND >= 6 for p in banners))      # over the 4-row lane overhead

    def test_yard_free_above_ground(self):
        yard = [p for p in W.blocks if p[1] >= K.GROUND and p[2] >= K.DB]
        self.assertFalse(yard)

    def test_cellar_under_the_building(self):
        below = [p for p in W.blocks if p[1] < K.GROUND - 1]
        self.assertEqual(min(p[0] for p in below), 0)
        self.assertEqual(max(p[0] for p in below), K.W - 1)
        self.assertEqual(min(p[2] for p in below), 0)
        self.assertEqual(max(p[2] for p in below), K.D - 1)

    def test_storage_counts(self):
        s = K.storage_counts(INFO)
        for k, n in (('dyes', 16), ('wool', 16), ('concrete', 16), ('inputs', 10), ('carpets', 16),
                     ('beds', 16), ('banners', 16), ('copper', 7), ('golems', 7), ('hoppers', 87)):
            self.assertEqual(s[k], n, k)
        labels = [c['label'] for c in INFO['cellar_chests']]
        for name, _ in K.INPUTS:
            self.assertIn(name, labels)

    def test_colour_order(self):
        cols = [cl for cl in INFO['columns'] if cl['kind'] == 'colour']
        west = [cl['key'] for cl in sorted(cols, key=lambda c: c['cells'][0][1]) if cl['cells'][0][0] == 1]
        east = [cl['key'] for cl in sorted(cols, key=lambda c: c['cells'][0][1]) if cl['cells'][0][0] == 8]
        self.assertEqual(tuple(west + east), K.COLOURS)
        self.assertEqual(tuple(c for _, _, c in K.loft_plan()), K.COLOURS)
        carpets = {c['cell'][::2]: c['colour'] for c in INFO['loft_chests'] if c['kind'] == 'carpet'}
        self.assertEqual(tuple(carpets[cell] for cell, _, _ in K.loft_plan()), K.COLOURS)
        named = {p: b.name[:-len('_banner')] for p, b in W.blocks.items() if b.name.endswith('_banner')}
        west = [named[p] for p in sorted((p for p in named if p[0] == -1), key=lambda p: p[2])]
        gable = [named[p] for p in sorted((p for p in named if p[0] != -1), key=lambda p: p[0])]
        self.assertEqual(tuple(west + gable), K.COLOURS)

    def test_chests_open(self):
        for p in cells('chest') + cells('copper_chest'):
            above = W.blocks.get((p[0], p[1] + 1, p[2]))
            self.assertTrue(above is None or above.name in OK_ON_CHEST or not PALETTE[above.name].opaque,
                            (p, above and above.name))

    def test_bays_and_golems(self):
        for bay, b in INFO['bays'].items():
            self.assertLessEqual(len(b['chests']), 10, bay)
            cx, cy, cz = b['copper']
            dx, dy, dz = b['deposit']
            self.assertEqual(cy, K.CELLAR)
            self.assertEqual(dy, K.GROUND)
            self.assertTrue(0 <= dx < K.W and 0 <= dz < K.DB, bay)          # inside the building
            self.assertEqual(W.blocks[b['deposit']].name, 'barrel')
            line = b['column']
            self.assertEqual(line[0], (dx, K.GROUND - 1, dz))
            self.assertEqual(line[-1], (cx, K.CELLAR + 1, cz))
            for here, nxt in zip(line, line[1:] + [b['copper']]):
                d = tuple(n - h for n, h in zip(nxt, here))
                self.assertEqual(sum(abs(v) for v in d), 1, (bay, here, nxt))
                self.assertEqual(W.blocks[here].name, 'hopper')
                self.assertEqual(W.blocks[here].props.get('facing'), FACING[d], (bay, here))
        self.assertEqual(len(cells('copper_golem')), 7)
        self.assertEqual(len(cells('iron_door')), 2)          # one door, two halves
        self.assertEqual(len(cells('polished_blackstone_button')), 2)
        self.assertFalse(cells('copper_button'))

    def test_no_plain_chest_in_golem_reach_outside_the_cellar(self):
        for p in cells('chest'):
            in_cellar = K.LOW <= p[1] <= K.CELLAR + 1
            if not in_cellar:
                self.assertGreater(p[1] - K.CELLAR, 8, p)    # ~8-row vertical search (RESEARCH)

    def test_loft_singles_never_join(self):
        loft = {c['cell']: c['facing'] for c in INFO['loft_chests']}
        for (x, y, z), f in loft.items():
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                other = loft.get((x + dx, y, z + dz))
                self.assertTrue(other is None or other != f, ((x, y, z), f, other))   # back to back only

    def test_stair_and_ladder_headroom(self):
        for x, y, z in INFO['stair']:
            for dy in (1, 2):
                self.assertNotIn((x, y + dy, z), W.blocks, (x, y, z, dy))
        lad = INFO['ladder']
        self.assertEqual(lad[0][1], K.GROUND)
        self.assertGreaterEqual(lad[-1][1], K.LOFT)
        self.assertTrue(all(W.blocks[p].name == 'ladder' for p in lad))
        x, _, z = lad[-1]
        for y in (K.LOFT, K.LOFT + 1):                       # step off into the loft
            self.assertNotIn((x, y, z - 1), W.blocks)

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
