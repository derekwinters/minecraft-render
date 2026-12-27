"""Dyehouse checks: above ground it stands on 10 x 12 (ward x 34..43, z 18..29), one plot,
kept clear of the curtain; its cellar is the two full chunks of plots (2, 1) and (2, 2), each
a standard chunk vault (scenes/greymantle/vault/) that passes the kit's own rule checks,
joined by their hall, the outer hall row under the curtain sealed and the g-1 row there left
to the curtain; the storage counts (16 dyes, 16 wool, 16 concrete, the 10 inputs as double
chests; 16 carpets, 16 beds, 16 banners as single chests) in the colour order; every copper
chest fed by an unbroken hopper line from a deposit barrel inside the building; the yard
free above ground; no plain chest within the golems' vertical reach outside the vaults; loft
singles never joined; the stair and ladder have headroom; subtle glow; every block exports
to a vanilla block.

    python -m unittest scenes/greymantle/dyehouse/test_dyehouse.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dyehouse_kit as K                             # noqa: E402
import vault_kit as V                                # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

W, INFO = K.build(context=False)
G = K.GROUND
LIGHTS = ('lantern', 'soul_lantern', 'candle', 'campfire', 'torch', 'furnace')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


def walkable(start, box):
    """Floor cells reachable on foot at the walking level from `start` (x, z) inside box."""
    x0, x1, z0, z1 = box

    def ok(q):
        return W.blocks.get((q[0], G - 1, q[1])) is not None and all(
            W.blocks.get((q[0], y, q[1])) is None or W.blocks[(q[0], y, q[1])].name in ('item_frame', 'ladder')
            for y in (G, G + 1))
    seen, todo = {start}, [start]
    while todo:
        x, z = todo.pop()
        for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if x0 <= n[0] <= x1 and z0 <= n[1] <= z1 and n not in seen and ok(n):
                seen.add(n)
                todo.append(n)
    return seen


def touches(cell, seen):
    x, z = cell
    return any(q in seen for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)))


class TestDyehouse(unittest.TestCase):
    def test_footprint_and_clearance(self):
        self.assertEqual((K.W, K.DB), (10, 12))
        self.assertEqual(K.WARD_X0 + K.W - 1 + K.WALL_CLEARANCE + 1, 46)   # east curtain inner face
        walls = [p for p, b in W.blocks.items() if p[1] >= G and not b.name.endswith('_banner')]
        self.assertEqual((min(p[0] for p in walls), max(p[0] for p in walls)), (0, K.W - 1))
        self.assertEqual((min(p[2] for p in walls), max(p[2] for p in walls)), (0, K.DB - 1))
        banners = [p for p, b in W.blocks.items() if b.name.endswith('_banner')]
        self.assertEqual(len(banners), 16)
        self.assertTrue(all(p[0] == -1 or p[2] == -1 for p in banners))   # west wall, north gable
        self.assertTrue(all(p[1] - G >= 6 for p in banners))             # over the 4-row lane overhead

    def test_yard_free_above_ground(self):
        self.assertFalse([p for p in W.blocks if p[1] >= G and p[2] >= K.DB])
        for p in INFO['vaults'][1]['hatch']:                 # the (2, 2) stair head: closed, flush
            self.assertEqual(W.blocks[p].name, K.HATCH)
            self.assertEqual(p[1], G - 1)

    def test_cellar_is_the_full_chunks(self):
        below = [p for p in W.blocks if p[1] < G - 1]
        x0, x1, z0, z1 = K.chunk_area()
        self.assertEqual((x1 - x0 + 1, z1 - z0 + 1), (16, 32))           # plots (2, 1) + (2, 2)
        self.assertEqual((min(p[0] for p in below), max(p[0] for p in below)), (x0, x1))
        self.assertEqual((min(p[2] for p in below), max(p[2] for p in below)), (z0, z1))
        self.assertEqual((K.WARD_X0 + x0, K.WARD_Z0 + z0), (32, 16))     # the plots' corner
        self.assertEqual(min(p[1] for p in below), G + V.DIG[0])          # dug to g-9

    def test_standard_vaults(self):
        self.assertEqual(INFO['vault_problems'], [])
        self.assertEqual(len(INFO['vaults']), 2)
        for m in INFO['vaults']:
            self.assertEqual(len(m['columns']), 10)
            self.assertEqual(len(m['coppers']), 4)
        m0 = INFO['vaults'][0]
        ex, ez = m0['entry']
        self.assertTrue(0 < ex < K.W - 1 and 0 < ez < K.DB - 1)          # the stair comes up inside
        self.assertEqual(len(cells('iron_door')), 4)                      # one door per vault
        self.assertEqual(len(cells('polished_blackstone_button')), 4)
        self.assertFalse(cells('copper_button'))
        hall = [(x, z) for x in range(0, 10) for z in (K.DB + 1, K.DB + 2)]   # the joined hall
        for x, z in hall:
            for y in range(G + V.B, G + V.CORNICE + 1):
                b = W.blocks.get((x, y, z))
                self.assertTrue(b is None or b.name == 'lantern', (x, y, z))

    def test_ward_edge(self):
        x0, x1, z0, z1 = K.chunk_area()
        for (x, z) in K.under_curtain():
            self.assertIsNone(W.blocks.get((x, G - 1, z)), (x, z))         # the curtain's foundation row
        for x, z in INFO['sealed']:
            self.assertEqual(x, K.SEAL_X)
            for y in range(G + V.B, G + V.CORNICE + 1):
                self.assertIsNotNone(W.blocks.get((x, y, z)), (x, y, z))
        self.assertEqual(len(INFO['sealed']), z1 - z0 + 1)

    def test_storage_counts(self):
        s = K.storage_counts(INFO)
        for k, n in (('cellar_double', 60), ('dyes', 16), ('wool', 16), ('concrete', 16), ('inputs', 10),
                     ('spare', 2), ('carpets', 16), ('beds', 16), ('banners', 16), ('copper', 8),
                     ('golems', 8), ('deposits', 8)):
            self.assertEqual(s[k], n, k)
        self.assertEqual(len(cells('copper_golem')), 8)
        self.assertEqual(len(cells('copper_chest')), 8)
        self.assertEqual(len([p for p in cells('chest') if p[1] < G]), 120)   # 60 doubles
        labels = [c['label'] for c in INFO['cellar_chests']]
        for name, _ in K.INPUTS:
            self.assertIn(name, labels)

    def test_colour_order(self):
        cols = [c for c in INFO['columns'] if c['key'] != 'inputs']
        self.assertEqual(tuple(c['key'] for c in cols), K.COLOURS)
        self.assertEqual({c['vault'] for c in cols[:8]}, {0})               # white..yellow under the building
        self.assertEqual(tuple(c for _, _, c in K.loft_plan()), K.COLOURS)
        named = {p: b.name[:-len('_banner')] for p, b in W.blocks.items() if b.name.endswith('_banner')}
        west = [named[p] for p in sorted((p for p in named if p[0] == -1), key=lambda p: p[2])]
        gable = [named[p] for p in sorted((p for p in named if p[0] != -1), key=lambda p: p[0])]
        self.assertEqual(tuple(west + gable), K.COLOURS)

    def test_feeds(self):
        self.assertEqual(INFO['feed_problems'], [])
        for name, f in INFO['feeds'].items():
            bx, by, bz = f['barrel']
            self.assertTrue(0 <= bx < K.W and 0 <= bz < K.DB, name)        # inside the building
            self.assertEqual(W.blocks[f['barrel']].name, 'barrel')
            self.assertEqual(f['chain'][0], (bx, G - 1, bz))
        self.assertEqual(len({f['barrel'] for f in INFO['feeds'].values()}), 8)

    def test_no_plain_chest_in_golem_reach_outside_the_cellar(self):
        for p in cells('chest'):
            if p[1] >= G - 1:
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
                self.assertIsNone(W.blocks.get((x, y + dy, z)), (x, y, z, dy))
        ax, az = INFO['approach']
        for y in (G, G + 1):
            self.assertIsNone(W.blocks.get((ax, y, az)))
        lad = INFO['ladder']
        self.assertEqual(lad[0][1], G)
        self.assertGreaterEqual(lad[-1][1], K.LOFT)
        self.assertTrue(all(W.blocks[p].name == 'ladder' for p in lad))
        x, _, z = lad[-1]
        for y in (K.LOFT, K.LOFT + 1):                       # step off into the loft
            self.assertIsNone(W.blocks.get((x, y, z - 1)))

    def test_everything_within_reach(self):
        seen = walkable((K.DOOR_X[0], 1), (1, K.W - 2, 1, K.DB - 2))
        self.assertIn(INFO['approach'], seen)                       # the vault stair
        for name, f in INFO['feeds'].items():                            # every deposit barrel
            self.assertTrue(touches((f['barrel'][0], f['barrel'][2]), seen), name)
        self.assertIn(K.LADDER, seen)
        self.assertIn((1, K.SIDE_DOOR[1]), seen)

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
