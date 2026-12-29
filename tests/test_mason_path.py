"""The Greymantle path in Mason (scenes/greymantle/path/path.mason.yaml, a
path network), its two rough stages (path_dirt.variant.toml,
path_cobblestone.variant.toml) and its curve plan (path_layout.mason.yaml);
and the yard's paths laid leg by leg (tests/fixtures/mason/path_legs.mason).

The counts are those of the path's Python showcase it replaced, which it
matched block for block in every stage (switch-over batch 16).

    python -m pytest -q tests/test_mason_path.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'path')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.load import load                 # noqa: E402
from blockrender.mason.reading import MasonError        # noqa: E402
from blockrender.mason import path_network as PN        # noqa: E402


def in_game(b):
    cx, cz = b.path_network['corner']
    return {(x + cx, y, z + cz): blk for (x, y, z), blk in b.world.items()}


class ThePath(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = load(os.path.join(KIT, 'path.mason.yaml'))
        cls.c = cls.b.path_network
        cls.w = in_game(cls.b)
        cls.dirt = load(os.path.join(KIT, 'path_dirt.variant.toml'))
        cls.cobble = load(os.path.join(KIT, 'path_cobblestone.variant.toml'))

    def test_the_counts(self):
        self.assertEqual(len(self.b.world.blocks), 23835)
        self.assertEqual((len(self.c['cells']), len(self.c['edge']), len(self.c['posts']), len(self.c['inlays'])),
                         (618, 235, 23, 15))

    def test_five_wide_a_three_wide_walk(self):
        h = self.c['height']
        for x in range(-11, 1):                       # the crossing's straight west branch
            row = [self.w[(x, h(x, z) - 1, z)].name for z in range(14, 19)]
            self.assertTrue(row[0].endswith('stone_bricks') and row[4].endswith('stone_bricks'), (x, row))

    def test_posts_on_the_tens_inlays_on_the_fives(self):
        line = [p for p in self.c['posts'] if p[1] in (-4, 0) and 5 < p[0] < 14]
        self.assertEqual(sorted(line), [(10, -4), (10, 0)])
        for x, z in self.c['inlays']:
            self.assertEqual(self.w[(x, self.c['height'](x, z) - 1, z)].name, 'chiseled_stone_bricks')
        top = [self.w[(10, self.c['height'](10, 0) + k, 0)].name for k in range(4)]
        self.assertEqual(top[1:], ['stone_brick_wall', 'stone_brick_wall', 'lantern'])

    def test_no_straight_lines_in_the_walk(self):
        s = self.c['surface']
        walk = self.c['walk']
        for (x, z) in walk:
            for dx, dz in ((1, 0), (0, 1)):
                line = [(x + k * dx, z + k * dz) for k in range(3)]
                if all(c in walk for c in line) and s[line[0]] != 'chiseled_stone_bricks':
                    self.assertGreater(len({s[c] for c in line}), 1, line)

    def test_the_stages_lay_the_same_cells(self):
        for st, block, n in ((self.dirt, 'dirt_path', 23736), (self.cobble, 'cobblestone', 23766)):
            c = st.path_network
            self.assertEqual(c['cells'], self.c['cells'])
            self.assertEqual(c['torches'], self.c['posts'])
            self.assertEqual(set(c['surface'].values()), {block})
            self.assertEqual(len(st.world.blocks), n)

    def test_half_steps(self):
        w = in_game(self.cobble)
        h = self.cobble.path_network['height']
        slabs = [c for c in self.cobble.path_network['risers'] if w[(c[0], h(*c), c[1])].name == 'cobblestone_slab']
        self.assertEqual(len(slabs), 30)
        dirt = in_game(self.dirt)
        self.assertFalse([c for c in self.dirt.path_network['risers']
                          if (c[0], h(*c), c[1]) in dirt and dirt[(c[0], h(*c), c[1])].name.endswith('slab')])

    def test_the_bridge_is_stamped(self):
        self.assertEqual(self.w[(70, -1, -4)].name if (70, -1, -4) in self.w else None, 'stone_bricks')
        self.assertEqual(self.w[(70, -9, 20)].name, 'water')

    def test_the_curve_plan(self):
        b = compile_file(os.path.join(KIT, 'path_layout.mason.yaml'))
        names = {blk.name for _, blk in b.world.items()}
        self.assertEqual(names, {'grass_block', *PN.MARKERS})
        self.assertEqual(len(b.world.blocks), 28 * 34)


class Words(unittest.TestCase):
    def test_a_route_runs_through_two_places(self):
        with self.assertRaises(MasonError):
            PN.read_route('t', 1, 'through 2 4')

    def test_the_look_of_a_block(self):
        self.assertEqual({PN.look(n) for n in ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks')},
                         {'stone_bricks'})
        self.assertEqual(PN.look('polished_andesite'), PN.look('andesite'))

    def test_a_mound_with_open_edges(self):
        m = PN.read_mound('t', 1, 'right edge 16, front edge 28, 6 high, 1 up every 1')
        h = PN.heights(None, [m])
        self.assertEqual((h(16, 28), h(10, 40), h(17, 30), h(0, 27)), (1, 6, 0, 0))

    def test_a_slab_for_each_block(self):
        self.assertEqual((PN.slab_of('cracked_stone_bricks'), PN.slab_of('andesite'), PN.slab_of('dirt_path')),
                         ('stone_brick_slab', 'andesite_slab', None))


class PathsLegByLeg(unittest.TestCase):
    def test_the_legs(self):
        p = compile_file(os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'path_legs.mason')).paths
        self.assertEqual(len(p.heights), 628)
        self.assertEqual(sum(1 for k in p.steps.values() if k == 'stair'), 30)
        self.assertEqual(sum(1 for k in p.steps.values() if k == 'slab'), 30)
        self.assertEqual(len(p.lanterns), 21)


if __name__ == '__main__':
    unittest.main()
