"""The Nether portal hall (scenes/greymantle/nether-portal/nether_portal.mason.yaml):
a cross-gabled stone hall with a taller portal bay, a Nether portal on a
dais in the bay, and a storage vault under the whole plot. The plot frame,
y 0 the main floor's walking level (Y 93).

    python -m pytest -q tests/test_mason_nether_portal.py
"""
import os
import re
import sys
import unittest
from collections import Counter, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NP = os.path.join(ROOT, 'scenes', 'greymantle', 'nether-portal')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

PLOT, USABLE = 16, (2, 13)    # STATED BY THE USER: one plot, everything above ground inside the 2-block border
MID, PORTAL_Z = 7, 11         # COUNT: the centre line; the frame's plane against the bay's back wall
WALK = -6                     # COUNT: the vault's walking level
BLOCKS = {                    # COUNT: the 3D files' blocks, weathered bricks counted as bricks
    'ancient_debris': 1, 'armor_stand': 1, 'barrel': 9, 'blackstone': 1, 'blast_furnace': 1, 'brewing_stand': 1,
    'chain': 4, 'chest': 74, 'chiseled_stone_bricks': 14, 'cobblestone': 103, 'crying_obsidian': 5,
    'dark_oak_door': 2, 'dark_oak_log': 8, 'deepslate_brick_stairs': 2, 'deepslate_bricks': 472,
    'deepslate_tile_slab': 1, 'deepslate_tile_stairs': 102, 'deepslate_tiles': 112, 'dirt_path': 60,
    'gilded_blackstone': 2, 'glass_pane': 28, 'glowstone': 1, 'grass_block': 100, 'lantern': 11, 'magma_block': 1,
    'nether_bricks': 1, 'nether_portal': 12, 'nether_wart': 4, 'netherite_block': 1, 'netherrack': 1,
    'obsidian': 14, 'polished_andesite': 6, 'polished_basalt': 1, 'polished_blackstone_brick_stairs': 19,
    'polished_blackstone_bricks': 46, 'polished_deepslate': 187, 'polished_diorite': 64,
    'polished_diorite_stairs': 8, 'purple_stained_glass_pane': 10, 'quartz_block': 1, 'shroomlight': 1,
    'smithing_table': 1, 'soul_lantern': 2, 'soul_sand': 4, 'spruce_fence': 4, 'stone_brick_wall': 3,
    'stone_bricks': 627, 'torch': 2}
PASSABLE = ('_door', 'nether_wart', 'torch', 'lantern')


class MasonPortalHall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(NP, 'nether_portal.mason.yaml'))
        cls.w = cls.b.world

    def name(self, x, y, z):
        got = self.w.get(x, y, z)
        return re.sub('^(cracked_|mossy_)', '', got.name) if got else None

    def test_blocks(self):
        got = Counter(re.sub('^(cracked_|mossy_)', '', b.name) for _, b in self.w.items())
        self.assertEqual(dict(got), BLOCKS)

    def test_portal(self):
        frame = Counter(self.name(x, y, PORTAL_Z) for x in range(5, 10) for y in range(0, 6))
        self.assertEqual(frame, {'nether_portal': 12, 'obsidian': 14, 'crying_obsidian': 4})
        for x in range(6, 9):
            self.assertEqual(self.name(x, 1, PORTAL_Z), 'nether_portal')
            self.assertEqual(self.name(x, 0, 9), 'polished_blackstone_bricks')         # the dais
            self.assertEqual(self.name(x, 0, 8), 'polished_blackstone_brick_stairs')   # the step up in the arch
        self.assertEqual(self.name(MID, 8, PORTAL_Z), 'gilded_blackstone')
        self.assertIsNone(self.w.get(MID, 7, PORTAL_Z))                              # the point open under the key

    def test_ridges_and_usable(self):
        self.assertEqual(self.b.portal_hall['ridge'], 10)
        self.assertEqual(self.b.portal_hall['bay_ridge'], 14)
        for (x, y, z), _ in self.w.items():
            if y >= 0:
                self.assertTrue(USABLE[0] <= x <= USABLE[1] and USABLE[0] <= z <= USABLE[1], (x, y, z))

    def test_ground_and_vault(self):
        for x in range(PLOT):
            for z in range(PLOT):
                edge = min(x, z) == 0 or max(x, z) == PLOT - 1
                if edge:
                    self.assertEqual(self.name(x, -1, z), 'dirt_path')
                    self.assertEqual(self.name(x, -4, z), 'deepslate_bricks')
                self.assertIsNotNone(self.w.get(x, -8, z))                          # the slab whole

    def test_stair(self):
        treads = self.b.portal_hall['treads']
        self.assertEqual(len(treads), 6)
        self.assertEqual((treads[0], treads[-1]), ((4, -6, 10), (4, -1, 5)))
        for x, y, z in treads:
            self.assertEqual(self.name(x, y, z), 'polished_diorite_stairs')
            for dy in (1, 2, 3):
                self.assertIsNone(self.w.get(x, y + dy, z))

    def test_walk_to_the_vault(self):
        """A player walks from outside the door down to the stair foot: two
        clear rows at every step, up one only onto a stair, down at most one."""
        w = self.w

        def free(x, y, z):
            b = w.get(x, y, z)
            return b is None or b.name.endswith(PASSABLE)

        def ok(x, y, z):
            under = w.get(x, y - 1, z)
            return under is not None and not under.name.endswith(PASSABLE) and free(x, y, z) and free(x, y + 1, z)

        start, goal = (MID, 0, 2), (4, WALK, 11)
        seen, q = {start}, deque([start])
        while q:
            x, y, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for ny in (y, y - 1, y + 1):
                    n = (x + dx, ny, z + dz)
                    if ny == y + 1:
                        b = w.get(x + dx, y, z + dz)
                        if b is None or not b.name.endswith('_stairs') or not free(x, y + 2, z):
                            continue
                    if ny == y - 1 and not free(x + dx, y + 1, z + dz):
                        continue
                    if n not in seen and ok(*n):
                        seen.add(n)
                        q.append(n)
                        break
        self.assertIn(goal, seen)

    def test_storage(self):
        chests = [p for p, b in self.w.items() if b.name == 'chest' and p[1] < 0]
        self.assertEqual(len(chests), 72)                                         # eighteen pairs, 2 high
        self.assertEqual(self.name(1, WALK, 12), 'blast_furnace')
        self.assertEqual(self.name(1, WALK, 13), 'smithing_table')
        self.assertEqual([self.name(x, WALK, 6) for x in range(8, 12)],
                         ['netherrack', 'blackstone', 'magma_block', 'nether_bricks'])
        self.assertEqual([self.name(x, WALK - 1, 7) for x in range(8, 12)], ['soul_sand'] * 4)


if __name__ == '__main__':
    unittest.main()
