"""Bank checks, for all four concepts: everything above grade on the usable
area (the small and tower banks on one 16 x 16 plot's 12 x 12, the large bank
on two whole plots side by side, 28 x 12, the courtyard bank on four plots two
by two, 28 x 28), the lane border clear; a player walks from the
lane up the steps, round the hall, to the trading desk, up to the storage
and counting room, through the redstone-locked vault door (lever thrown) and
into the vault (the large bank also: the stair tower, the tower stores, the
guard room and the attic strongroom; the tower bank every floor of its
turret stair; the courtyard bank the gate, courtyard, ranges and towers),
stairs only, no jumping; every tread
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
import bank_tower_kit as TW                          # noqa: E402
import bank_courtyard_kit as CY                      # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

SMALL = S.build()
LARGE = LG.build()
TOWER = TW.build()
COURTYARD = CY.build()
BASE = ('iron_block', 'gold_block', 'diamond_block', 'emerald_block', 'netherite_block')
JOBS = ('lectern', 'smithing_table', 'blast_furnace', 'grindstone', 'brewing_stand', 'cartography_table')


def vault_level(k):
    return getattr(k, 'VAULT_LEVEL', k.F2)


def store_level(k):
    return getattr(k, 'STORE_LEVEL', k.F1)


def top(w):
    return max(p[1] for p in w.blocks)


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
        self.assertEqual(routes['vault'][-1][1], vault_level(self.K))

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
        vault, store = vault_level(self.K), store_level(self.K)
        self.assertEqual(self.INFO['door']['pier'][1], vault)
        self.assertGreater(vault, store)
        precious = ('diamond_block', 'emerald_block', 'netherite_block', 'ancient_debris', 'beacon')
        for name in precious:
            ys = [y for _, y, _ in cells(self.W, name)]
            self.assertTrue(ys, name)
            self.assertTrue(all(y >= vault for y in ys), name)   # high-value only on the vault floor or above
        chests = [y for _, y, _ in cells(self.W, 'chest')]
        self.assertTrue(any(y == store for y in chests))       # lesser valuables on the storage floor below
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



class NewelStairChecks:
    """The tower and courtyard banks' turret stair: a landing on every floor."""

    def test_newel_stair_stops_at_every_floor(self):
        stands = self.INFO['stands']
        self.assertEqual(sorted(stands), list(self.K.LEVELS))
        for level, (x, z) in stands.items():
            self.assertTrue(B.floor_ok(self.W.get(x, level - 1, z)), (x, level, z))
        self.assertGreaterEqual(len(self.INFO['treads']), 6 * (len(self.K.LEVELS) - 1))

    def test_vault_at_the_top_of_the_tower(self):
        self.assertEqual(vault_level(self.K), max(self.K.LEVELS))
        self.assertGreater(top(self.W), top(SMALL[0]))         # the tower rises above the small bank


class TestTowerBank(BankChecks, NewelStairChecks, unittest.TestCase):
    K = TW
    BUILT = TOWER
    ROUTES = ('hall', 'trading desk', 'display cases', 'counting room', 'stair turret', 'storage',
              'block store', 'guard room', 'antechamber', 'vault')

    def test_one_plot(self):
        self.assertEqual(TW.PLOT, 16)
        self.assertEqual(TW.USABLE, (2, 13))

    def test_slim_tower_and_low_wing(self):
        x0, x1, z0, z1 = TW.TOWER
        self.assertEqual((x1 - x0 + 1, z1 - z0 + 1), (7, 7))
        self.assertGreater(TW.ROOF, TW.WING_ROOF + 3 * TW.STOREY)     # far taller than the wing
        self.assertEqual(TW.F0, B.GROUND)                            # the hall is level with the lane

    def test_counting_room_on_the_tower_ground_floor(self):
        route = self.INFO['walk']['counting room']
        x, level, z = route[-1]
        x0, x1, z0, z1 = TW.TOWER_IN
        self.assertEqual(level, TW.F0)
        self.assertTrue(x0 <= x <= x1 and z0 <= z <= z1, route[-1])


class TestCourtyardBank(BankChecks, NewelStairChecks, unittest.TestCase):
    K = CY
    BUILT = COURTYARD
    ROUTES = ('gate passage', 'courtyard', 'banking hall', 'trading desk', 'display cases', 'guard room',
              "porter's lodge", 'storage', 'stair turret', 'counting room', 'bulk storage', 'lesser valuables',
              'armoury', 'metal store', 'antechamber', 'vault')

    def test_four_plots_two_by_two(self):
        self.assertEqual((CY.SITE_X, CY.SITE_Z), (32, 32))
        self.assertEqual((CY.USABLE_X, CY.USABLE_Z), ((2, 29), (2, 29)))   # 28 x 28, no seam inside

    def test_portcullis_over_the_gate(self):
        bars = [(x, y, z) for x, y, z in cells(self.W, 'iron_bars')
                if CY.GATE_X[0] <= x <= CY.GATE_X[1] and z < CY.IN[0] and y < CY.F1]
        self.assertTrue(bars)
        route = self.INFO['walk']['gate passage']
        under = {(x, z) for x, _, z in bars}
        self.assertTrue(any((x, z) in under for x, _, z in route))      # the passage runs under it
        for x, y, z in bars:
            self.assertGreaterEqual(y, CY.F0 + 2)                      # 2 clear rows under the teeth

    def test_open_courtyard(self):
        lo, hi = CY.COURT
        for x in range(lo, hi + 1):
            for z in range(lo, hi + 1):
                if CY.VT[0] <= x <= CY.VT[1] and z >= CY.VT[2]:
                    continue                                          # the vault tower stands 1 into it
                for y in range(CY.F0, CY.F0 + 3):
                    self.assertTrue(B.free(self.W, x, y, z) or self.W.get(x, y, z).name != 'stone_bricks',
                                    (x, y, z))

    def test_vault_tower_rises_highest(self):
        self.assertGreater(CY.VT_ROOF, CY.CORNER_TOP + 2 * CY.STOREY)
        self.assertEqual(top(self.W), CY.TURRET_TOP + 3)


if __name__ == '__main__':
    unittest.main()
