"""Kiln house checks: above ground it stands on 10 x 8 (ward x 34..43, z 50..57), roof and
chimney inside, clear of both curtains and the corner tower; its cellar is plot (2, 3)'s full
chunk, a standard chunk vault (scenes/greymantle/vault/) that passes the kit's rule checks,
turned so its stair comes up inside the kiln room, the outer hall rows under the curtains
sealed and the g-1 row under the curtains and the tower left to their foundations; the
storage (16 stained glass and 14 terracotta in the vault, 2 short; 16 glazed terracotta, the
last 2 terracotta and 6 raw stock in barrels in the room); every copper chest fed by an
unbroken hopper line from a deposit barrel in the room; 2 furnaces (not blast furnaces), each with
a hopper above and one on its outer side, loaded by hand, no output hopper; subtle glow; every block exports to a vanilla block.

    python -m unittest scenes/greymantle/kiln_house/test_kiln_house.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kiln_house_kit as K                           # noqa: E402
import vault_kit as V                                # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

W, INFO = K.build(context=False)
G = K.GROUND
LIGHTS = ('lantern', 'soul_lantern', 'candle', 'campfire', 'torch')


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


class TestKilnHouse(unittest.TestCase):
    def test_footprint_and_clearance(self):
        above = [p for p in W.blocks if p[1] >= G]
        xs = [p[0] for p in above]
        zs = [p[2] for p in above]
        self.assertEqual((min(xs), max(xs), min(zs), max(zs)), (0, K.W - 1, 0, K.D - 1))
        x1, z1 = K.WARD_X0 + K.W - 1, K.WARD_Z0 + K.D - 1
        self.assertGreaterEqual(46 - x1 - 1, K.WALL_CLEARANCE)       # east curtain inner face x 46
        self.assertGreaterEqual(62 - z1 - 1, K.WALL_CLEARANCE)       # back curtain inner face z 62
        self.assertGreaterEqual(max(44 - x1, 60 - z1) - 1, K.WALL_CLEARANCE)   # tower corner (44, 60)

    def test_cellar_is_the_full_chunk(self):
        below = [p for p in W.blocks if p[1] < G - 1]
        ox, oz = K.CHUNK['origin']
        self.assertEqual((min(p[0] for p in below), max(p[0] for p in below)), (ox, ox + 15))
        self.assertEqual((min(p[2] for p in below), max(p[2] for p in below)), (oz, oz + 15))
        self.assertEqual((K.WARD_X0 + ox, K.WARD_Z0 + oz), (32, 48))      # plot (2, 3)'s corner
        self.assertEqual(INFO['vault_problems'], [])
        ex, ez = INFO['vault']['entry']
        ax, az = INFO['vault']['approach']
        self.assertTrue(0 < ex < K.W - 1 and 0 < ez < K.D - 1)           # the stair comes up inside
        for y in (G, G + 1):                                           # walkable (a label frame is fine)
            for q in ((ax, y, az), (ex, y, ez)):
                b = W.blocks.get(q)
                self.assertTrue(b is None or b.name == 'item_frame', q)
        self.assertEqual(len([p for p in W.blocks if W.blocks[p].name == 'iron_door']), 2)

    def test_ward_edge(self):
        for x, z in K.chunk_cells():
            if K.under_edge(x, z):
                self.assertIsNone(W.blocks.get((x, G - 1, z)), (x, z))   # curtain / tower foundation row
        for x, z in INFO['sealed']:
            self.assertTrue(x == K.SEAL or z == K.SEAL)
            for y in range(G + V.B, G + V.CORNICE + 1):
                self.assertIsNotNone(W.blocks.get((x, y, z)), (x, y, z))
        for x, z in INFO['vault']['arches']:                           # the arches open into live halls
            self.assertTrue(x < K.SEAL and z < K.SEAL)

    def test_storage(self):
        s = K.storage_counts(INFO)
        self.assertEqual((s['double'], s['stained'], s['terracotta'], s['shortfall']), (30, 16, 14, 2))
        self.assertEqual((s['room_glazed'], s['room_terracotta'], s['raw']), (16, 2, 6))
        self.assertEqual(s['room_barrels'], 24)
        self.assertEqual((s['copper'], s['golems']), (4, 4))
        self.assertEqual(len([p for p in W.blocks if W.blocks[p].name == 'copper_golem']), 4)
        labels = [c['label'] for c in INFO['chests']] + [c['label'] for c in INFO['room_store']]
        for c in K.COLOURS:
            for kind in ('stained glass', 'terracotta', 'glazed terracotta'):
                self.assertEqual(labels.count(f'{K.nice(c)} {kind}'), 1, (c, kind))
        for c in INFO['room_store']:
            self.assertEqual(W.blocks[c['cell']].name, 'barrel')

    def test_colour_order(self):
        labels = [c['label'] for c in INFO['chests']]
        self.assertEqual(labels, K.VAULT_ORDER[:30])

    def test_feeds(self):
        self.assertEqual(INFO['feed_problems'], [])
        for name, f in INFO['feeds'].items():
            bx, by, bz = f['barrel']
            self.assertTrue(0 <= bx < K.W and 0 <= bz < K.D, name)
            self.assertEqual(f['chain'][0], (bx, G - 1, bz))

    def test_no_plain_chest_above_ground(self):
        self.assertFalse([p for p in W.blocks if W.blocks[p].name == 'chest' and p[1] >= G - 1])

    def test_two_furnaces_and_their_hoppers(self):
        furn = sorted(cells('furnace'))
        self.assertEqual(furn, sorted(INFO['furnaces']))
        self.assertEqual(len(furn), 2)
        self.assertFalse(cells('blast_furnace'))
        (ax, ay, az), (bx, by, bz) = furn                      # side by side along x
        want = {(ax, ay + 1, az): ('-y', (ax, ay, az)), (bx, by + 1, bz): ('-y', (bx, by, bz)),
                (ax - 1, ay, az): ('+x', (ax, ay, az)), (bx + 1, by, bz): ('-x', (bx, by, bz))}
        step = {'-y': (0, -1, 0), '+x': (1, 0, 0), '-x': (-1, 0, 0)}
        for p, (f, target) in want.items():                    # the items above, the fuel from the outer side
            b = W.blocks.get(p)
            self.assertEqual(b and b.name, 'hopper', p)
            self.assertEqual(b.props.get('facing'), f, p)
            d = step[f]
            self.assertEqual((p[0] + d[0], p[1] + d[1], p[2] + d[2]), target)
        m = Mapper(W)
        self.assertEqual({m.state(p)[1]['facing'] for p in want}, {'down', 'east', 'west'})
        for x, y, z in furn:                                   # no output hopper under a furnace
            self.assertNotEqual(W.blocks.get((x, y - 1, z)) and W.blocks[(x, y - 1, z)].name, 'hopper')
        feed = {c for f in INFO['feeds'].values() for c in f['chain']}
        above = {p for p in cells('hopper') if p[1] >= G - 1}
        self.assertEqual(above - feed, set(want))              # 4 furnace hoppers; the rest are vault feeds
        self.assertEqual(len(feed), 40)                        # the vault's feeds, unchanged
        self.assertEqual(W.blocks.get((K.CRAFT[0], G, K.CRAFT[1])).name, 'crafting_table')

    def test_everything_within_reach(self):
        seen = walkable((K.DOOR_X[0], 1), (1, K.W - 2, 1, K.D - 2))
        self.assertIn(INFO['vault']['approach'], seen)                       # the vault stair
        for name, f in INFO['feeds'].items():                            # every deposit barrel
            self.assertTrue(touches((f['barrel'][0], f['barrel'][2]), seen), name)
        for x, _, z in INFO['furnaces']:                                 # every furnace from the front
            self.assertIn((x, z - 1), seen)
        for (x, y, z), _ in INFO['furnace_hoppers']:                     # every furnace hopper, by hand
            self.assertTrue(touches((x, z), seen), (x, y, z))
        self.assertTrue(touches(K.CRAFT, seen))
        for c in INFO['room_store']:
            self.assertTrue(touches((c['cell'][0], c['cell'][2]), seen), c)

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
