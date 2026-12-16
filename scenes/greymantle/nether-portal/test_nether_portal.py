"""Nether portal hall checks: the portal frame is a valid, lit Nether portal
(14 obsidian round a 3 x 4 sheet of portal blocks, corners only decorative)
with a clear cell to step into it from both sides; a player can walk from
the door down the stair into the vault (stairs only, no ladder) with 3 clear
rows over every tread; the stair opening is railed; every chest, the work
row and the display island stand in the vault; the display holds the Nether
materials the brief asks for.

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

    def test_portal_walks_at_the_floor(self):
        self.assertEqual(K.FY0, -1)                  # bottom row in the floor: step straight in
        self.assertEqual(W.get(K.MID, 0, K.PORTAL_Z).name, 'nether_portal')

    def test_both_sides_reachable(self):
        seen = {(x, z) for x, L, z in INFO['seen'] if L == 0}
        for cell in K.APPROACH:
            self.assertIn(cell, seen, cell)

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

    def test_vault_under_the_portal(self):
        """The vault's display island sits under the portal, and the main
        floor and vault ceiling are intact under the frame."""
        x0, x1, _, _ = K.ISLAND
        self.assertTrue(x0 <= K.MID <= x1)
        for x in range(K.FX0, K.FX1 + 1):
            self.assertIsNotNone(W.get(x, -2, K.PORTAL_Z))


if __name__ == '__main__':
    unittest.main()
