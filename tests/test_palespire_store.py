"""Checks for the palespire store (scenes/palespire/store/store.py).

    python -m unittest tests/test_palespire_store.py
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'palespire')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(STYLE, 'store'))

import store as S   # noqa: E402


class PalespireStore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.info = S.build_store(with_ground=False)

    def name(self, x, y, z):
        b = self.w.get(x, y, z)
        return b.name if b else None

    def test_tower_is_slender_and_over_the_hall(self):
        t, h = self.info['tower'], self.info['hall']
        self.assertGreaterEqual((t['mid_tip'] + 1) / S.TOWER_W, 5.0)      # Palespire: about 5 : 1 or more
        self.assertGreaterEqual(t['mid_tip'] - h['ridge'], 15)

    def test_spiral_stair_links_shop_stockroom_and_belfry(self):
        t = self.info['tower']
        cells = {y: (x, z) for x, y, z in t['stair']}
        # one step up a cell, ending on the stockroom landing and the belfry floor
        self.assertEqual(sorted(cells), list(range(1, S.BELFRY_Y0)))
        self.assertEqual(cells[S.UPPER_FLOOR_Y], t['door_stock'])
        dx, dz = t['door_shop']
        self.assertIsNotNone(self.w.get(dx, S.FLOOR_Y, dz))       # the bottom landing stands on the floor
        # headroom: nothing in the two rows over any step but its own turn 8 higher
        for y, (x, z) in cells.items():
            for dy in (1, 2):
                self.assertIsNone(self.w.get(x, y + dy, z), (x, y + dy, z))
        # door passages open through the tower wall and the hall wall
        for (dx, dz), ys in ((t['door_shop'], (1, 2)), (t['door_stock'], (8, 9))):
            for x in range(dx + 1, S.INSIDE[0]):
                for y in ys:
                    self.assertIsNone(self.w.get(x, y, dz), (x, y, dz))

    def test_every_goods_line_has_its_bay(self):
        bays = self.info['bays']
        goods = sorted(b['goods'] for b in bays.values())
        self.assertEqual(goods, sorted(['netherite', 'netherrack', 'cobble_dirt', 'copper', 'future', 'future']))
        want = {'netherite': {'smithing_table', 'netherite_block', 'ancient_debris'},
                'netherrack': {'netherrack', 'barrel'},
                'cobble_dirt': {'cobblestone', 'dirt', 'barrel'},
                'copper': {'copper_block', 'exposed_copper', 'weathered_copper', 'oxidized_copper', 'lightning_rod'}}
        for b in bays.values():
            names = {self.name(x, y, z) for x in range(min(b['wall_x'], b['ctr_x']), max(b['wall_x'], b['ctr_x']) + 1)
                     for y in range(1, 7) for z in [b['z0']] + b['rows']}
            if b['goods'] == 'future':
                self.assertFalse(names & set().union(*want.values()), names)
            else:
                self.assertLessEqual(want[b['goods']], names, b['goods'])

    def test_no_window_sees_straight_through(self):
        fs = set(S.FRONT_HIGH_LANCETS)
        bs = {S.HALL_W - 1 - u for u in S.BACK_HIGH_LANCETS}
        self.assertFalse(fs & bs)
        for i in range(2):
            right = set(S.SIDE_WINDOWS['+x'][i][0])
            left = {4 - o for o in S.SIDE_WINDOWS['-x'][i][0]}   # the panels are mirrored across the hall
            ry, ly = S.SIDE_WINDOWS['+x'][i][1], S.SIDE_WINDOWS['-x'][i][1]
            if ry[0] <= ly[1] and ly[0] <= ry[1]:
                self.assertFalse(right & left)

    def test_no_greymantle_code(self):
        for root, _, files in os.walk(STYLE):
            for f in files:
                if f.endswith('.py'):
                    with open(os.path.join(root, f), encoding='utf-8') as fh:
                        src = fh.read()
                    self.assertIsNone(re.search(r'^\s*(from|import)\s+\S*(greymantle|castlekit)', src, re.M), f)

    def test_new_palette_blocks_exist(self):
        from blockrender.palette import PALETTE
        import roles
        for role, block in roles.palette().items():
            self.assertIn(block, PALETTE, role)


if __name__ == '__main__':
    unittest.main()
