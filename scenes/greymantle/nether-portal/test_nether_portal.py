"""Nether portal hall checks: the portal frame is a valid, lit Nether portal
(14 obsidian round a 3 x 4 sheet of portal blocks, corners only decorative)
on the dais in the portal bay, reached from the door up the step, against
the bay's back wall; the pointed blackstone arch frames it; the bay rises
above the hall roof; a player can walk from the door down the stair into the
vault (stairs only, no ladder) with 3 clear rows over every tread; the stair
opening is railed; every chest, the work row and the display island stand
in the vault; the display holds the Nether materials the brief asks for.

    python -m unittest scenes/greymantle/nether-portal/test_nether_portal.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import nether_portal_kit as K                        # noqa: E402
from castlekit import Canvas, parts as P             # noqa: E402

W, INFO = K.build()


class TestNetherPortal(unittest.TestCase):
    def test_portal_frame(self):
        frame, sheet = [], []
        for x in range(K.FX0, K.FX1 + 1):
            for y in range(K.FY0, K.FY1 + 1):
                b = W.get(x, y, K.PORTAL_Z)
                corner = x in (K.FX0, K.FX1) and y in (K.FY0, K.FY1)
                edge = x in (K.FX0, K.FX1) or y in (K.FY0, K.FY1)
                if corner:
                    continue
                if edge:
                    frame.append(b.name)
                else:
                    sheet.append((b.name, b.get('axis')))
        self.assertEqual(frame, ['obsidian'] * 14)
        self.assertEqual(sheet, [('nether_portal', 'x')] * (K.PORTAL_IN_W * K.PORTAL_IN_H))
        self.assertGreaterEqual(K.PORTAL_IN_W, 2)
        self.assertGreaterEqual(K.PORTAL_IN_H, 3)

    def test_portal_on_the_dais(self):
        self.assertEqual(K.FY0, K.DAIS_Y)            # bottom row sunk in the dais: step straight in
        self.assertEqual(W.get(K.MID, K.DAIS_Y + 1, K.PORTAL_Z).name, 'nether_portal')
        for x in range(K.DAIS[0], K.DAIS[1] + 1):
            step = W.get(x, K.DAIS_Y, K.STEP_Z)
            self.assertTrue(step.name.endswith('_stairs') and step.props.get('facing') == '+z', (x, step))

    def test_front_reachable_back_walled(self):
        """The cell in front of the portal is reached on foot from the door
        (up the one step); behind the frame is the bay's back wall."""
        self.assertIn(K.APPROACH, INFO['seen'])
        for x in range(K.FX0, K.FX1 + 1):
            for y in range(K.FY0, K.FY1 + 1):
                self.assertIsNotNone(W.get(x, y, K.PORTAL_Z + 1), (x, y))

    def test_pointed_arch(self):
        """Blackstone jambs beside the frame and a gilded key on the point,
        with the opening under the point left clear."""
        for x in K.SURROUND_X:
            for y in range(K.DAIS_Y + 1, K.FY1 + 1):
                self.assertEqual(W.get(x, y, K.PORTAL_Z).name, K.TRIM, (x, y))
        self.assertEqual(W.get(K.MID, K.SURROUND_KEY_Y, K.PORTAL_Z).name, 'gilded_blackstone')
        for y in range(K.FY1 + 1, K.SURROUND_KEY_Y):
            self.assertIsNone(W.get(K.MID, y, K.PORTAL_Z), y)

    def test_cross_gable(self):
        """The bay ridge stands above the hall ridge, and the hall and bay
        roofs both stay inside the plot."""
        self.assertGreater(K.BAY_RIDGE_Y, K.RIDGE_Y)
        self.assertEqual(W.get(K.MID, K.BAY_RIDGE_Y, K.BZ1).name, 'deepslate_tiles')
        self.assertEqual(W.get(K.MID, K.RIDGE_Y, (K.HZ0 + K.HZ1) // 2).name, 'deepslate_tiles')
        xs = [x for x, y, z in W.blocks if y >= 0]
        zs = [z for x, y, z in W.blocks if y >= 0]
        self.assertGreaterEqual(min(xs), 0)
        self.assertLess(max(xs), K.PLOT)
        self.assertGreaterEqual(min(zs), 0)
        self.assertLess(max(zs), K.PLOT)

    def test_stair(self):
        c = Canvas(W)
        self.assertEqual(P.check_stair(c, INFO['treads'], '-z', headroom=K.HEADROOM), K.STAIR_TREADS)
        x, y, z = INFO['treads'][-1]
        self.assertEqual(y, -1)                      # top tread flush with the main floor
        x, y, z = INFO['treads'][0]
        self.assertEqual(y, K.VB)                    # bottom tread on the vault floor level

    def test_walk_door_to_vault(self):
        route = INFO['route']
        self.assertEqual(route[0][1], 0)
        self.assertEqual(route[-1][1], K.VB)
        for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
            self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
            self.assertLessEqual(abs(l1 - l0), 1)
        self.assertFalse(any(b.name in ('ladder', 'scaffolding', 'vine') for b in W.blocks.values()))

    def test_opening_railed(self):
        """Every main-floor cell next to the stair opening is a rail or the
        top of the flight: no edge to fall from on the portal floor."""
        opening = {(x, z) for x, z in [(K.STAIR_X, z) for z in range(K.IZ0, K.IZ1 + 1)]
                   if W.get(x, -1, z) is None}
        self.assertTrue(opening)
        for x, z in opening:
            for dx, dz in K.N4:
                n = (x + dx, z + dz)
                if n in opening or not (K.IX0 <= n[0] <= K.IX1):
                    continue
                b = W.get(n[0], 0, n[1])
                top = n == (K.STAIR_X, K.STAIR_TOP_Z)
                self.assertTrue(top or (b is not None and b.name.endswith('_wall')), (n, b))

    def test_vault_storage(self):
        for a, b, _, _ in K.CHESTS:
            for x, z in (a, b):
                for k in range(K.CHEST_STACK):
                    self.assertEqual(W.get(x, K.VB + k, z).name, 'chest', (x, z, k))
        self.assertEqual(W.get(K.BLAST[0], K.VB, K.BLAST[1]).name, 'blast_furnace')
        self.assertEqual(W.get(K.SMITHING[0], K.VB, K.SMITHING[1]).name, 'smithing_table')

    def test_nether_materials_on_display(self):
        names = {b.name for b in W.blocks.values()}
        for n in ('netherrack', 'quartz_block', 'blackstone', 'glowstone', 'nether_wart', 'soul_sand',
                  'ancient_debris', 'netherite_block'):
            self.assertIn(n, names)
        x0, x1, _, _ = K.ISLAND
        for x in range(x0, x1 + 1):
            self.assertEqual(W.get(x, K.VB - 1, K.WART_Z).name, 'soul_sand')
            self.assertEqual(W.get(x, K.VB, K.WART_Z).name, 'nether_wart')

    def test_island_aisles(self):
        """At least one clear row all round the display island."""
        x0, x1, z0, z1 = K.ISLAND
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if x0 <= x <= x1 and z0 <= z <= z1:
                    continue
                for y in (K.VB, K.VB + 1):
                    self.assertTrue(K._free(W, x, y, z), (x, y, z))


if __name__ == '__main__':
    unittest.main()
