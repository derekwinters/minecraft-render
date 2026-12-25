"""Nether portal hall checks: the portal frame is a valid, lit Nether portal
(14 obsidian round a 3 x 4 sheet of portal blocks, corners only decorative)
on the dais in the portal bay, reached from the door up the step, against
the bay's back wall; the pointed blackstone arch frames it; the bay rises
above the hall roof; everything above ground stays on the usable 12 x 12
inside the plot's 2-block border (v4, the walkway; v5: dirt path on the
outer block, grass on the rest); a player can walk from the door down the stair into the
vault (stairs only, no ladder) with 3 clear rows over every tread; the stair
opening is railed; the vault takes the whole plot under the ground (v3)
with nothing poking through the grass or the forecourt; every chest, the
work row and the display island stand in the vault and every one is reached
on foot; the display holds the Nether materials the brief asks for.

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
        """The bay ridge stands above the hall ridge."""
        self.assertGreater(K.BAY_RIDGE_Y, K.RIDGE_Y)
        self.assertEqual(W.get(K.MID, K.BAY_RIDGE_Y, K.BZ1).name, 'deepslate_tiles')
        self.assertEqual(W.get(K.MID, K.RIDGE_Y, (K.HZ0 + K.HZ1) // 2).name, 'deepslate_tiles')

    def test_walkway_margin(self):
        """v4: everything above ground (walls, roofs and their overhangs,
        buttresses, the door hood, the lantern posts) stays on the usable
        12 x 12, x, z 2..13, so the plot's 2-block border is left to the
        walkway. v5: the border's ground row is the dirt path on the outer
        ring (x or z 0, 15: half of the 2-wide path) and grass on the inner
        ring, but for the andesite door path across it to the path ring."""
        u0, u1 = K.USABLE
        self.assertEqual((K.BORDER, u0, u1), (2, 2, K.PLOT - 3))
        above = [(x, z) for x, y, z in W.blocks if y >= 0]
        self.assertTrue(above)
        for x, z in above:
            self.assertTrue(u0 <= x <= u1 and u0 <= z <= u1, (x, z))
        self.assertEqual(min(z for x, z in above), u0)       # the eaves and the hood on the front row
        self.assertEqual(max(z for x, z in above), u1)       # the back eaves and buttresses on the last row
        self.assertEqual(K.PATH_RING, 1)
        door_link = 0
        for x in range(K.PLOT):
            for z in range(K.PLOT):
                if K.in_usable(x, z):
                    continue
                name = W.get(x, -1, z).name
                if x in (0, K.PLOT - 1) or z in (0, K.PLOT - 1):
                    self.assertEqual(name, 'dirt_path', (x, z))
                elif z == 1 and K.MID - 1 <= x <= K.MID + 1:
                    self.assertEqual(name, 'polished_andesite', (x, z))
                    door_link += 1
                else:
                    self.assertEqual(name, 'grass_block', (x, z))
                self.assertIsNone(W.get(x, 0, z), (x, z))             # nothing stands on the border
        self.assertEqual(door_link, 3)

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
        """Every main-floor cell next to the stair opening is a rail, the top
        of the flight or the hall's back wall (the flight runs on under it):
        no edge to fall from on the portal floor."""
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
                back_wall = n[1] == K.HZ1 and b is not None
                self.assertTrue(top or back_wall or (b is not None and b.name.endswith('_wall')), (n, b))

    def test_vault_storage(self):
        for a, b, _, _ in K.CHESTS:
            for x, z in (a, b):
                for k in range(K.CHEST_STACK):
                    self.assertEqual(W.get(x, K.VB + k, z).name, 'chest', (x, z, k))
        self.assertEqual(W.get(K.BLAST[0], K.VB, K.BLAST[1]).name, 'blast_furnace')
        self.assertEqual(W.get(K.SMITHING[0], K.VB, K.SMITHING[1]).name, 'smithing_table')

    def test_vault_whole_plot(self):
        """v3: the vault's walls stand on the plot edge (14 x 14 inside), at
        the style's depth; deepslate walls round a stone-brick ceiling (y -2)
        and slab, the inside clear but for what the plan puts there."""
        self.assertEqual((K.VX0, K.VX1, K.VZ0, K.VZ1), (0, K.PLOT - 1, 0, K.PLOT - 1))
        self.assertEqual((K.VB, K.VAULT_TOP), (-6, -3))
        for x in range(K.PLOT):
            for z in range(K.PLOT):
                edge = x in (0, K.PLOT - 1) or z in (0, K.PLOT - 1)
                for y in (-2, K.VB - 2):
                    b = W.get(x, y, z)
                    if edge:
                        self.assertTrue(b.name.startswith('deepslate'), (x, y, z, b))
                    elif not (x == K.STAIR_X and y == -2):          # the stair cuts the ceiling
                        self.assertTrue(b.name.endswith('stone_bricks'), (x, y, z, b))

    def test_vault_under_the_ground(self):
        """Outside the building the ground row (y -1) is the path ring, the grass
        pad or the apron (no vault masonry shows), and nothing stands on it
        but the apron's lantern posts and the bay's buttresses."""
        st, R = K.roles()
        for x in range(K.PLOT):
            for z in range(K.PLOT):
                if (K.HX0 <= x <= K.HX1 and K.HZ0 <= z <= K.HZ1) or K.in_bay(x, z):
                    continue
                b = W.get(x, -1, z)
                want = R(K.ground_role(x, z))
                self.assertTrue(b is not None and (b.name == want or b.name.split('_')[-1] == want.split('_')[-1]),
                                (x, z, b, want))
                for y in range(0, 3):
                    b = W.get(x, y, z)
                    if b is None:
                        continue
                    buttress = z in (K.BUTTRESS_SIDE_Z, K.BZ1 + 1)
                    self.assertTrue((x, z) in K.LAMP_POSTS or buttress or z == K.HZ0 - 1, (x, y, z, b))

    def test_vault_storage_reached(self):
        """Eighteen chest pairs; the cell in front of every chest, the work
        row and the corner barrels is walked to from the door."""
        self.assertEqual(len(K.CHESTS), 18)
        step = {'-x': (-1, 0), '+x': (1, 0), '-z': (0, -1), '+z': (0, 1)}
        for a, b, facing, _ in K.CHESTS:
            dx, dz = step[facing]
            for x, z in (a, b):
                self.assertIn((x + dx, K.VB, z + dz), INFO['seen'], (x, z))
        for x, z in (K.DROP_OFF, K.BLAST, K.SMITHING):
            self.assertIn((x + 1, K.VB, z), INFO['seen'], (x, z))
        self.assertEqual(W.get(K.DROP_OFF[0], K.VB, K.DROP_OFF[1]).name, 'barrel')
        for x, z in K.PILLARS:
            self.assertEqual(W.get(x, K.VAULT_TOP - 1, z).name, 'deepslate_bricks', (x, z))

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
