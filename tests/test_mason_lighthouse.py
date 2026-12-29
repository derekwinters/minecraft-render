"""The round lighthouse in Mason (scenes/greymantle/lighthouse/lighthouse_round.mason.yaml):
its headland, its round stages, the newel stair up to the lantern, the
rooms and the cottage, and the export's place in the world.

    python -m pytest -q tests/test_mason_lighthouse.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text        # noqa: E402
from blockrender.mason.headland import cells as headland_cells  # noqa: E402
from blockrender.mason.reading import MasonError                # noqa: E402

FILE = os.path.join(ROOT, 'scenes', 'greymantle', 'lighthouse', 'lighthouse_round.mason.yaml')


def name(b, x, y, z):
    blk = b.world.get(x, y, z)
    return blk.name if blk else None


def rows(b, y):
    """The widths of the tower's rows at row y, front to back (from each row's ends)."""
    cells = {(x, z) for (x, yy, z), blk in b.world.items() if yy == y and abs(x - 16) <= 6 and abs(z - 14) <= 6}
    zs = sorted({z for _, z in cells})
    return [max(x for x, zz in cells if zz == z) - min(x for x, zz in cells if zz == z) + 1 for z in zs]


class RoundLighthouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.t = cls.b.lighthouse

    def test_the_headland(self):
        h = self.b.site.headland
        ground = headland_cells(h)
        self.assertIn((16, 8), ground)                            # the point the tower stands on
        self.assertNotIn((0, 0), ground)                          # the sea in front
        self.assertEqual(name(self.b, 0, -8, 0), 'water')        # 2 deep over gravel, the surface at y -7
        self.assertEqual(name(self.b, 0, -10, 0), 'gravel')
        self.assertEqual(name(self.b, 2, -1, 30), 'grass_block')  # the clifftop, dirt under it
        self.assertEqual(name(self.b, 2, -2, 30), 'dirt')
        self.assertIn(name(self.b, 2, -5, 30), ('stone', 'andesite', 'cobblestone'))
        self.assertEqual(len(h.trees), 5)
        for x, z, _, wood in h.trees:
            self.assertEqual(name(self.b, x, 0, z), wood + '_log')

    def test_the_rock_is_fixed_to_the_world(self):
        """The same seed and world place give the same rock wherever the site starts."""
        text = open(FILE).read()
        moved = text.replace('seed: {seed: 11, at: -16 70 -21}', 'seed: {seed: 12, at: -16 70 -21}')
        other = compile_text(moved, 'lighthouse_round.mason.yaml')
        rock = [p for p, blk in self.b.world.items() if p[1] < -2 and blk.name in ('stone', 'andesite')]
        self.assertTrue(any(name(other, *p) != name(self.b, *p) for p in rock))   # another seed, other rock

    def test_the_round_stages(self):
        self.assertEqual(self.t['centre'], (16, 14))
        self.assertEqual(rows(self.b, 12), [3, 7, 7, 9, 9, 9, 7, 7, 3])         # stage 1, over the cottage
        self.assertEqual(rows(self.b, 20), [3, 5, 7, 7, 7, 5, 3])               # stage 2
        self.assertEqual(name(self.b, 16, self.t['sill'], 11), 'deepslate_bricks')
        self.assertEqual(name(self.b, 16, 9, 10), 'deepslate_bricks')            # the band at row 9
        self.assertEqual(name(self.b, 16, 22, 11), 'polished_diorite')           # the band at row 22
        self.assertEqual(name(self.b, 16, self.t['roof'] + 3, 14), 'deepslate_brick_wall')   # the finial

    def test_the_stair_climbs_to_the_lantern(self):
        hx = self.t['helix']
        treads = [h for h in hx if h[3] == 'tread']
        self.assertEqual(len(treads), 30)
        self.assertEqual(hx[0][1], 0)                                          # from the store floor
        self.assertEqual(hx[-1][1] + 1, self.t['sill'] + 1)                    # to the lantern floor
        for x, y, z, kind, _ in hx:
            blk = self.b.world.get(x, y, z)
            if kind == 'landing':
                self.assertEqual((blk.name, blk.props.get('half')), ('polished_andesite_slab', 'top'))
            else:
                self.assertEqual(blk.name, 'polished_andesite_stairs')
            if (x, y, z) != hx[-1][:3]:
                for up in (1, 2, 3):                                           # three clear rows over every step
                    self.assertIsNone(self.b.world.get(x, y + up, z), (x, y, z, up))
        self.assertFalse(any(blk.name == 'ladder' for blk in self.b.world.blocks.values()))

    def test_the_lamp_on_the_newel(self):
        cx, cz = self.t['centre']
        f = self.t['sill'] + 1
        self.assertEqual([name(self.b, cx, y, cz) for y in (f, f + 1, f + 2)],
                         ['polished_diorite', 'sea_lantern', 'sea_lantern'])
        self.assertEqual(name(self.b, cx, f - 5, cz), 'deepslate_bricks')

    def test_the_rooms_and_the_cottage(self):
        got = {blk.name for blk in self.b.world.blocks.values()}
        for thing in ('red_bed', 'lectern', 'cartography_table', 'bookshelf', 'smoker', 'crafting_table'):
            self.assertIn(thing, got)
        x0, x1, z0, z1 = self.t['cottage']
        self.assertEqual((x0, x1 - x0 + 1, z1 - z0 + 1), (20, 7, 5))            # on the tower's east flat
        self.assertTrue(name(self.b, self.t['cottage_door'], 0, z1).endswith('_door'))
        self.assertEqual(name(self.b, 16, -1, 30), 'dirt_path')                  # the path to the back

    def test_a_headland_needs_its_sizes(self):
        with self.assertRaises(MasonError):
            compile_text('theme: greymantle\nsite: 3x3 chunks\nheadland: 39 wide\n'
                         'buildings:\n  - name: house\n    box: {wide: 5, deep: 5, tall: 4}\n', 'h.mason.yaml')


if __name__ == '__main__':
    unittest.main()
