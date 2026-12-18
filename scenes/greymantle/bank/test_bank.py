"""Bank checks, for both sizes: everything above grade on the usable area
(the small bank on one 16 x 16 plot's 12 x 12, the large bank on two whole
plots side by side, 28 x 12), the lane border clear; a player walks from the
lane up the steps, round the hall, to the trading desk, up to the storage
and counting room, through the redstone-locked vault door (lever thrown) and
into the vault (the large bank also: the stair tower, the tower stores, the
guard room and the attic strongroom), stairs only, no jumping; every tread
rises one with 3 clear rows over it; the vault door is two iron doors either
side of an iron-block pier, the lever on its outside face, a button inside;
the vault is the top floor, above the storage; every villager teller stands
beside its job block and cannot leave its pocket; the glow stays subtle;
every block exports to a vanilla block (villagers, item frames and armour
stands are entities, placed by hand).

    python -m unittest scenes/greymantle/bank/test_bank.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bank_common as B                              # noqa: E402
import bank_small_kit as S                           # noqa: E402
import bank_large_kit as LG                          # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

SMALL = S.build()
LARGE = LG.build()
BASE = ('iron_block', 'gold_block', 'diamond_block', 'emerald_block', 'netherite_block')
JOBS = ('lectern', 'smithing_table', 'blast_furnace', 'grindstone', 'brewing_stand', 'cartography_table')


def cells(w, name):
    return [p for p, b in w.blocks.items() if b.name == name]


class BankChecks:
    K = None
    BUILT = None
    ROUTES = ()

    @property
    def W(self):
        return self.BUILT[0]

    @property
    def INFO(self):
        return self.BUILT[1]

    def test_everything_above_grade_in_the_usable_area(self):
        above = [p for p in self.W.blocks if p[1] >= B.GROUND]
        self.assertTrue(above)
        for x, y, z in above:
            self.assertTrue(self.K.in_usable(x, z), (x, y, z, self.W.get(x, y, z).name))
        for x, y, z in self.W.blocks:
            self.assertTrue(self.K.in_plot(x, z), (x, y, z))

    def test_lane_border_clear(self):
        lane = [(x, z) for x, _, z in self.W.blocks if not self.K.in_usable(x, z)]
        self.assertTrue(lane)
        for x, z in set(lane):
            self.assertEqual(self.W.get(x, B.GROUND - 1, z).name, 'gravel', (x, z))
            for y in range(B.GROUND, B.GROUND + 4):
                self.assertIsNone(self.W.get(x, y, z), (x, y, z))

    def test_routes(self):
        routes = self.INFO['walk']
        for name in self.ROUTES:
            self.assertIn(name, routes)
        for route in routes.values():
            self.assertEqual(route[0], self.K.START)
            for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
                self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
                self.assertLessEqual(abs(l1 - l0), 1)
                if l1 > l0:                               # up only onto a stair
                    self.assertTrue(self.W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))
        self.assertEqual(routes['vault'][-1][1], self.K.F2)

    def test_vault_route_passes_the_iron_doors(self):
        doors = {(x, z) for x, _, z in self.INFO['door']['doors']}
        self.assertTrue(any((x, z) in doors for x, _, z in self.INFO['walk']['vault']))

    def test_treads(self):
        self.assertEqual(B.check_treads(self.W, self.INFO['treads']), len(self.INFO['treads']))
        self.assertGreaterEqual(len(self.INFO['treads']), 12)

    def test_vault_door_is_redstone_locked(self):
        d = self.INFO['door']
        for p in d['doors']:
            self.assertEqual(self.W.get(*p).name, 'iron_door', p)
            self.assertEqual(self.W.get(p[0], p[1] + 1, p[2]).name, 'iron_door', p)   # both halves
        px, py, pz = d['pier']
        self.assertEqual(self.W.get(px, py, pz).name, 'iron_block')
        self.assertEqual(self.W.get(px, py + 1, pz).name, 'iron_block')
        for p in d['doors']:                               # the pier sits between the two doors
            self.assertEqual(abs(p[0] - px) + abs(p[2] - pz), 1)
        lx, ly, lz = d['lever']
        self.assertEqual(self.W.get(lx, ly, lz).name, 'lever')
        self.assertEqual((abs(lx - px) + abs(lz - pz), ly), (1, py + 1))   # on the pier's face, upper row
        bx, by, bz = d['button']
        self.assertEqual(self.W.get(bx, by, bz).name, 'stone_button')
        self.assertEqual((abs(bx - px) + abs(bz - pz), by), (1, py + 1))
        self.assertNotEqual((lx, lz), (bx, bz))             # opposite faces: lock outside, release inside
        self.assertEqual(len(cells(self.W, 'iron_door')), 4)   # the vault door is the only iron door
        self.assertEqual(len(cells(self.W, 'lever')), 1)

    def test_vault_on_the_top_floor_above_storage(self):
        self.assertEqual(self.INFO['door']['pier'][1], self.K.F2)
        self.assertGreater(self.K.F2, self.K.F1)
        precious = ('diamond_block', 'emerald_block', 'netherite_block', 'ancient_debris', 'beacon')
        for name in precious:
            ys = [y for _, y, _ in cells(self.W, name)]
            self.assertTrue(ys, name)
            self.assertTrue(all(y >= self.K.F2 for y in ys), name)   # high-value only on the vault floor or above
        chests = [y for _, y, _ in cells(self.W, 'chest')]
        self.assertTrue(any(y == self.K.F1 for y in chests))       # lesser valuables on the storage floor below
        for x, y, z in cells(self.W, 'beacon'):
            self.assertIn(self.W.get(x, y - 1, z).name, BASE)   # a beacon stands on a beacon-base block

    def test_villager_tellers(self):
        vills = cells(self.W, 'villager')
        self.assertEqual(len(vills), len(self.K.TELLERS))
        for x, y, z in vills:
            self.assertEqual(y, self.K.F0)
            near = [self.W.get(x + dx, y, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            self.assertTrue(any(b is not None and b.name in JOBS for b in near), (x, y, z))   # beside its job block
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):            # cannot leave the pocket
                lo = self.W.get(x + dx, y, z + dz)
                self.assertTrue(lo is not None and not B.free(self.W, x + dx, y, z + dz), (x + dx, y, z + dz))
                if B.free(self.W, x + dx, y + 1, z + dz):                 # the teller window over the counter
                    self.assertFalse(B.free(self.W, x + dx, y + 2, z + dz))   # ... closed by the lintel rail

    def test_subtle_glow(self):
        self.assertLessEqual(len(B.lights(self.W)), B.LIGHTS_MAX)

    def test_exports_as_vanilla(self):
        m = Mapper(self.W)
        for pos, b in self.W.blocks.items():
            if b.name in ENTITIES:
                continue
            self.assertIsNotNone(m.state(pos), (pos, b))


class TestSmallBank(BankChecks, unittest.TestCase):
    K = S
    BUILT = SMALL
    ROUTES = ('hall', 'trading desk', 'display cases', 'first floor', 'counting room', 'storage',
              'antechamber', 'vault')

    def test_one_plot(self):
        self.assertEqual(S.PLOT, 16)
        self.assertEqual(S.USABLE, (2, 13))

    def test_unchanged(self):
        self.assertEqual(len(self.W.blocks), 2270)                      # the accepted design, block for block


class TestLargeBank(BankChecks, unittest.TestCase):
    K = LG
    BUILT = LARGE
    ROUTES = ('hall', 'trading desk', 'display cases', 'stair tower', 'first floor', 'counting room',
              'storage', 'tower stores', 'antechamber', 'guard room', 'vault', 'vault towers', 'strongroom')

    def test_two_whole_plots_side_by_side(self):
        self.assertEqual((LG.SITE_X, LG.SITE_Z), (32, 16))
        self.assertEqual((LG.USABLE_X, LG.USABLE_Z), ((2, 29), (2, 13)))   # 28 x 12, no seam inside

    def test_spiral_stops_at_each_floor(self):
        stands = self.INFO['stands']
        self.assertEqual(sorted(stands), list(LG.LEVELS))
        for level, (x, z) in stands.items():
            self.assertTrue(B.floor_ok(self.W.get(x, level - 1, z)), (x, level, z))

    def test_strongroom_above_the_vault(self):
        self.assertEqual(self.INFO['walk']['strongroom'][-1][1], LG.F3)
        self.assertGreater(LG.F3, LG.F2)
        for x, y, z in cells(self.W, 'beacon'):
            self.assertEqual(y, LG.F3 + 1)

    def test_towers_rise_highest(self):
        top = max(y for y in (p[1] for p in self.W.blocks))
        self.assertGreater(top, LG.ATTIC_ROOF + 2)

    def test_unchanged(self):
        self.assertEqual(len(self.W.blocks), 6422)                      # the accepted design, block for block


if __name__ == '__main__':
    unittest.main()
