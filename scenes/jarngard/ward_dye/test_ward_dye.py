"""Färgargården (dye ward) checks, read from the built World: the ring stamped from its Mason
files (ward_dye_curtain.mason.yaml, gatehouse_roofed.mason.yaml) with the counts of the
castle kit's ring they replaced, block for block; the curtain's inner faces and
the corner towers where the ring file puts them; the clearance rule (every building and the
sheep pens keep WALL_CLEARANCE open blocks to the curtain and every tower above ground); the
ward edge below ground (the buildings' full-chunk vaults reach under the curtain and the
back-east tower, whose foundations stop at g-1: no block of a vault lands on a curtain or
tower block, and the outer hall rows under them are sealed with a 1-thick wall; the hall
joins the Dyehouse's and the Kiln house's vaults under the lane); the whole-ward export
(export_ward_dye.py: paste corner from the front-left outer corner, only entities left out); 16 pens, one per colour, in the colour order, with their
an airlock vestibule (outer gate, vestibule, inner gate) for every pen; the 12 garden strips.

    python -m unittest scenes/jarngard/ward_dye/test_ward_dye.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                             # noqa: E402
from blockrender.shapes import _connects             # noqa: E402
from blockrender.states import Mapper                # noqa: E402

RES = K.build()
CL = K.clearances(RES)


RING_COUNTS = {'curtain': 6137, 'corner_fl': 610, 'corner_fr': 610, 'corner_br': 610, 'corner_bl': 610,
               'gatehouse': 1112}   # COUNT: the castle kit's ring (buttressed_wallrail, square_corner, roofed)


class TestWardDye(unittest.TestCase):
    def test_ring_from_mason(self):
        for k, n in RING_COUNTS.items():
            self.assertEqual(len(RES['own'][k]), n, k)
            self.assertTrue(RES['infos'][k]['mason'].endswith(
                'gatehouse_roofed.mason.yaml' if k == 'gatehouse' else 'ward_dye_curtain.mason.yaml'), k)
        w = RES['world'].blocks
        accents = {k: {w[p].name for p in RES['own'][k] if w[p].name.endswith('_slab')}
                   for k in ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl')}
        self.assertEqual(accents, {'corner_fl': {'polished_diorite_slab'}, 'corner_fr': {'deepslate_brick_slab'},
                                   'corner_br': {'polished_diorite_slab'}, 'corner_bl': {'deepslate_brick_slab'}})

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
        for name in ('Dyehouse', 'Kiln house'):
            self.assertGreaterEqual(CL[name]['gap'], K.WALL_CLEARANCE, name)
        self.assertGreaterEqual(CL['Sheep pens']['gap'], K.FENCE_CLEARANCE)        # the curtain
        self.assertGreaterEqual(CL['Sheep pens']['gap_tower'], K.FENCE_TOWER_GAP)  # never touching


    def test_ward_edge(self):
        w, g = RES['world'], RES['g']
        for name in ('Dyehouse', 'Kiln house'):
            c = CL[name]
            self.assertEqual(c['clash'], [], name)                   # nothing lands on the ring
            self.assertEqual(c['foundation'], -1)                    # curtain and towers stop at g-1
            self.assertTrue(c['under_ring'], name)                   # the vaults do reach under it
            for x, z in c['sealed']:                                 # the sealed outer hall rows
                for y in range(g - 6, g - 2):
                    b = w.blocks.get((x, y, z))
                    self.assertTrue(b is not None and b.name.endswith('stone_bricks'), (name, x, y, z))
        self.assertEqual(CL['Dyehouse']['cellar'], (32, 47, 16, 47))  # plots (2, 1) + (2, 2)
        self.assertEqual(CL['Kiln house']['cellar'], (32, 47, 48, 63))  # plot (2, 3)
        for z in (47, 48):                                           # the joined hall under the lane
            for x in range(32, 46):
                b = w.blocks.get((x, g - 6, z))
                self.assertTrue(b is None or b.name == 'lantern', (x, z))

    def test_pens(self):
        pg = RES['info']['pens']
        pens = [p for r in pg['rows'] for p in r['pens']]
        self.assertEqual(tuple(p['colour'] for p in pens), K.COLOURS)
        for p in pens:
            a, b, c, d = p['inside']
            self.assertEqual((b - a + 1, d - c + 1), (K.PEN_IN_X, K.PEN_PITCH - 1))
            self.assertGreaterEqual(K.PEN_PITCH - 1, 4)                       # 4 inside along z or more
            self.assertGreaterEqual(RES['info']['pen_grass'][p['colour']], 30)
        self.assertEqual(pg['walk'][1] - pg['walk'][0] + 1, K.WALK_W)

    def test_airlocks(self):
        """Every pen is entered through a vestibule: walkway -> outer gate -> vestibule -> inner
        gate -> pen, the vestibule closed on every other side, never two gates side by side on
        the walkway fence."""
        pg = RES['info']['pens']
        w, g = RES['world'], RES['g']
        name = lambda c: w.blocks[(c[0], g, c[1])].name if (c[0], g, c[1]) in w.blocks else None
        pens = {p['colour']: p for r in pg['rows'] for p in r['pens']}
        self.assertEqual(len(pg['vestibules']), 8)
        for v in pg['vestibules']:
            self.assertEqual(len(v['cells']), K.VESTIBULE[0] * K.VESTIBULE[1])
            self.assertEqual(name(v['outer']), K.FENCE_GATE)
            for c in v['inner']:
                self.assertEqual(name(c), K.FENCE_GATE)
            cells = set(v['cells'])
            for (x, z) in cells:
                self.assertIsNone(name((x, z)))
                for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    if c not in cells:
                        self.assertIn(name(c), (K.FENCE, K.FENCE_GATE), c)
            self.assertIn(v['outer'], {(x + dx, z) for (x, z) in cells for dx in (-1, 1)})
            for colour, c in zip(v['pens'], v['inner']):
                p = pens[colour]
                self.assertEqual(p['gate'], c)
                self.assertTrue(any((c[0], c[1] + dz) in p['cells'] for dz in (-1, 1)), colour)
        for p in pens.values():
            self.assertIn('vestibule', p)
        walkway_gates = sorted(v['outer'] for v in pg['vestibules'])
        for (x, z), (x2, z2) in zip(walkway_gates, walkway_gates[1:]):
            self.assertFalse(x == x2 and abs(z - z2) == 1)

    def test_lock_fences_connect(self):
        """Every fence and gate of the pens joins at least one neighbour, and every fence or
        gate round a lock joins two, so each lock is a closed, linked ring (renderer and
        exported blockstates agree)."""
        pg = RES['info']['pens']
        w, g = RES['world'], RES['g']
        m = Mapper(w)
        kinds = ('fence', 'fence_gate')
        dirs = ('-x', '+x', '-z', '+z')
        ring = set()
        for v in pg['vestibules']:
            for (x, z) in v['cells']:
                for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    if c not in v['cells']:
                        ring.add(c)
        for (x, z) in pg['fences'] | pg['gates']:
            pos = (x, g, z)
            links = [d for d in dirs if _connects(w, pos, d, kinds)]
            self.assertGreaterEqual(len(links), 2 if (x, z) in ring else 1, (x, z))
            if (x, z) in pg['fences']:
                self.assertEqual(links, [d for d in dirs if m.fence_side(pos, d, K.FENCE)], (x, z))

    def test_garden(self):
        strips = RES['info']['strips']
        self.assertEqual(len(strips), 12)
        self.assertEqual(sum(s['colour'] is not None for s in strips), 7)
        for s in strips:
            self.assertEqual((s['x'][1] - s['x'][0] + 1, s['z'][1] - s['z'][0] + 1), (K.STRIP_W, K.STRIP_L))

    def test_whole_ward_export(self):
        import export_ward_dye as E
        from blockrender.export import Model
        m = Model(RES['world'], E.placement(RES), name=E.NAME)
        (dx, dz), (cx, cz) = E.frame(RES)
        self.assertEqual((cx, cz), (-5, -5))           # the front-left tower's plinth corner
        self.assertEqual(m.min, (0, 84, -1))           # the gatehouse 1 out in front
        self.assertEqual(m.size, (58, 29, 75))
        left = {k.split(' ')[0] for k in m.unmapped}
        self.assertTrue(left <= {'item_frame', 'copper_golem'} | {n for n in left if n.endswith('sheep')}, left)
        self.assertEqual(sum(n for k, n in m.unmapped.items() if 'sheep' in k), 2 * 16)
        banners = {st[0].split(':')[1].replace('_wall_banner', '').replace('_banner', '')
                   for st in m.states.values() if st[0].endswith('banner')}
        self.assertEqual(len(banners), 16)             # the banners are blocks: all 16 colours in the files


if __name__ == '__main__':
    unittest.main()
