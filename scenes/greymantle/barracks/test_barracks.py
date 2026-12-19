"""Barracks checks: everything above grade on the usable 28 x 12 of two
plots side by side, the lane border clear; a player walks from the lane
through the portal to the guard post, round the mess hall (both tables, the
hearth, the cook's corner), up to the bunk tier (the sergeant's room, the
bunk-room aisle and every footlocker), onto both terraces at both ends,
through the lever-locked kit door into the kit room, stairs only, no
jumping; the ladder climbs unbroken from terrace 2 to a gap in the watch
parapet; the silhouette steps in at every tier and is crowned by merlons;
every tread rises one with 3 clear rows over it; every bed has a chest at
its foot; the kit room holds armour stands and a weapon rack; the hearth is
a pair of campfires with a flue to the open air; the glow stays subtle;
every block exports to a vanilla block (item frames and armour stands are
entities, placed by hand).

    python -m unittest scenes/greymantle/barracks/test_barracks.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import barracks_common as B                          # noqa: E402
import barracks_kit as K                             # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

W, INFO = K.build()
ROUTES = ('hall', 'guard post', 'table 1', 'table 2', 'hearth', 'cook', 'tier 2', 'sergeant', 'bunk room',
          *(f'footlocker {k + 1}' for k in range(len(K.beds()))), 'terrace 1 west', 'terrace 1 east',
          'terrace 2 west', 'terrace 2 east', 'ladder foot', 'antechamber', 'kit room')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


def width(y):
    xs = [x for x, yy, _ in W.blocks if yy == y]
    return max(xs) - min(xs) + 1


class TestBarracks(unittest.TestCase):
    def test_two_whole_plots_side_by_side(self):
        self.assertEqual((K.SITE_X, K.SITE_Z), (32, 16))
        self.assertEqual((K.USABLE_X, K.USABLE_Z), ((2, 29), (2, 13)))   # 28 x 12, no seam inside

    def test_everything_above_grade_in_the_usable_area(self):
        above = [p for p in W.blocks if p[1] >= B.GROUND]
        self.assertTrue(above)
        for x, y, z in above:
            self.assertTrue(K.in_usable(x, z), (x, y, z, W.get(x, y, z).name))
        for x, y, z in W.blocks:
            self.assertTrue(K.in_plot(x, z), (x, y, z))

    def test_lane_border_clear(self):
        lane = {(x, z) for x, _, z in W.blocks if not K.in_usable(x, z)}
        self.assertTrue(lane)
        for x, z in lane:
            self.assertEqual(W.get(x, B.GROUND - 1, z).name, 'gravel', (x, z))
            for y in range(B.GROUND, B.GROUND + 4):
                self.assertIsNone(W.get(x, y, z), (x, y, z))

    def test_routes(self):
        routes = INFO['walk']
        for name in ROUTES:
            self.assertIn(name, routes)
        for route in routes.values():
            self.assertEqual(route[0], K.START)
            for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
                self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
                self.assertLessEqual(abs(l1 - l0), 1)
                if l1 > l0:                               # up only onto a stair
                    self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))
        self.assertEqual(routes['kit room'][-1][1], K.KIT_LEVEL)
        for side in ('west', 'east'):
            self.assertEqual(routes[f'terrace 1 {side}'][-1][1], K.F1)
            self.assertEqual(routes[f'terrace 2 {side}'][-1][1], K.F2)

    def test_kit_route_passes_the_iron_doors(self):
        doors = {(x, z) for x, _, z in INFO['door']['doors']}
        self.assertTrue(any((x, z) in doors for x, _, z in INFO['walk']['kit room']))

    def test_treads(self):
        self.assertEqual(B.check_treads(W, INFO['treads']), len(INFO['treads']))
        self.assertGreaterEqual(len(INFO['treads']), 12)

    def test_kit_door_is_lever_locked(self):
        d = INFO['door']
        for p in d['doors']:
            self.assertEqual(W.get(*p).name, 'iron_door', p)
            self.assertEqual(W.get(p[0], p[1] + 1, p[2]).name, 'iron_door', p)   # both halves
        px, py, pz = d['pier']
        self.assertEqual(W.get(px, py, pz).name, 'iron_block')
        self.assertEqual(W.get(px, py + 1, pz).name, 'iron_block')
        for p in d['doors']:
            self.assertEqual(abs(p[0] - px) + abs(p[2] - pz), 1)
        lx, ly, lz = d['lever']
        self.assertEqual(W.get(lx, ly, lz).name, 'lever')
        self.assertEqual((abs(lx - px) + abs(lz - pz), ly), (1, py + 1))
        self.assertLess(lx, px)                                       # the lock is on the antechamber side
        self.assertEqual(len(cells('iron_door')), 4)
        self.assertEqual(len(cells('lever')), 1)

    def test_ladder_to_the_watch(self):
        lx, lz = K.LADDER
        for y in range(K.F2, K.WATCH):
            b = W.get(lx, y, lz)
            self.assertEqual(b.name, 'ladder', (lx, y, lz))
            self.assertIsNotNone(W.get(lx - 1, y, lz), (lx - 1, y, lz))   # held by the kit block's east face
        x1 = K.KIT[1]
        self.assertTrue(B.floor_ok(W.get(x1, K.WATCH - 1, lz)))       # the ladder head steps onto the lid
        self.assertTrue(B.free(W, x1, K.WATCH, lz) and B.free(W, x1, K.WATCH + 1, lz))   # through a gap

    def test_stepped_and_crenellated(self):
        w = [width(K.F0 + 2), width(K.F1 + 2), width(K.F2 + 2)]
        self.assertEqual(w, sorted(set(w), reverse=True))             # every tier narrower than the one below
        top = max(y for _, y, _ in W.blocks)
        self.assertEqual(top, K.TOP)
        for y, box in ((K.F1 + 1, K.TIER1), (K.F2 + 1, K.TIER2), (K.TOP, K.KIT)):
            x0, x1, z0, _ = box
            front = [W.get(x, y, z0) is not None for x in range(x0, x1 + 1)]
            self.assertIn(True, front, y)
            self.assertIn(False, front, y)                            # merlons and embrasures alternate

    def test_kit_block_walls_two_thick(self):
        x0, x1, z0, z1 = K.KIT
        for y in range(K.F2, K.LID):
            for x in range(x0 + 2, x1 - 1):
                for z in (z1, z1 - 1):
                    self.assertIsNotNone(W.get(x, y, z), (x, y, z))

    def test_bunks_and_footlockers(self):
        beds = K.beds()
        self.assertEqual(len(beds), 10)
        for x, fz, f, cz in beds:
            foot, head = W.get(x, K.F1, fz), W.get(x, K.F1, fz + (1 if f == '+z' else -1))
            self.assertEqual((foot.name, foot.get('part')), ('red_bed', 'foot'), (x, fz))
            self.assertEqual((head.name, head.get('part')), ('red_bed', 'head'), (x, fz))
            self.assertEqual(W.get(x, K.F1, cz).name, 'chest', (x, cz))
            self.assertEqual(abs(cz - fz), 1)                       # the chest at the foot of the bed
        self.assertEqual(len(cells('blue_bed')), 2)                 # the sergeant's bed

    def test_kit_room(self):
        x0, x1, z0, z1 = K.KIT_IN
        inside = lambda p: K.KIT_WALL_X < p[0] <= x1 and z0 <= p[2] <= z1 and p[1] >= K.F2   # noqa: E731
        self.assertGreaterEqual(len([p for p in cells('armor_stand') if inside(p)]), 3)
        weapons = [W.get(*p).get('item') for p in cells('item_frame') if inside(p)]
        for item in ('sword', 'bow', 'crossbow', 'trident'):
            self.assertIn(item, weapons)
        for name in ('grindstone', 'anvil', 'fletching_table'):
            self.assertTrue([p for p in cells(name) if inside(p)], name)

    def test_mess_hall(self):
        for x0, x1, z in K.TABLES:
            for x in range(x0, x1 + 1):
                self.assertEqual(W.get(x, K.F0, z).name, 'spruce_slab')
                for dz in (-1, 1):
                    self.assertTrue(W.get(x, K.F0, z + dz).name.endswith('_stairs'), (x, z + dz))
        fires = cells('campfire')
        self.assertEqual(len(fires), 2)
        x = K.HALL[1]
        for z in K.HEARTH_Z:
            ys = [y for y in range(K.F0 + 2, K.F1 + 4) if W.get(x, y, z) is not None]
            self.assertEqual(ys[-1], K.F1 + 3)                        # the flue rises above terrace 1
            self.assertIsNone(W.get(x, ys[-1] + 1, z))                # to the open air

    def test_banners(self):
        banners = [p for p, b in W.blocks.items() if b.name.endswith('_banner')]
        self.assertGreaterEqual(len(banners), 12)

    def test_subtle_glow(self):
        self.assertLessEqual(len(B.lights(W)), B.LIGHTS_MAX)

    def test_exports_as_vanilla(self):
        m = Mapper(W)
        for pos, b in W.blocks.items():
            if b.name in ENTITIES:
                continue
            self.assertIsNotNone(m.state(pos), (pos, b))

    def test_unchanged(self):
        self.assertEqual(len(W.blocks), 3451)                         # the proposed design, block for block


if __name__ == '__main__':
    unittest.main()
