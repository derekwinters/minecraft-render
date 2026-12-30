"""The Greymantle buildings over standard chunk vaults in Mason (the
`vault house:` kind): the Dyehouse
(scenes/greymantle/dyehouse/dyehouse.mason.yaml, two vaults) and the
Kiln house (scenes/greymantle/kiln_house/kiln_house.mason.yaml).

The counts and fingerprints are those of the Python builders they
replaced, which they matched block for block, states too (switch-over
batch 17).

    python -m pytest -q tests/test_mason_vault_house.py
"""
import hashlib
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GREY = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text   # noqa: E402
from blockrender.mason import chunk_vault as CV            # noqa: E402
from blockrender.mason.reading import MasonError           # noqa: E402

FEED_NAMES = {(1, 0, 0): '+x', (-1, 0, 0): '-x', (0, 0, 1): '+z', (0, 0, -1): '-z', (0, -1, 0): '-y'}


def module(b):
    """The build in its module frame: x, z from the house's corner, y world Y."""
    vh = b.vault_house
    cx, cz = vh['corner']
    return {(x - cx, y + vh['level'], z - cz): blk for (x, y, z), blk in b.world.items()}


def fingerprint(w):
    return hashlib.sha1(repr(sorted((p, blk.name, tuple(sorted(blk.props.items())))
                                    for p, blk in w.items())).encode()).hexdigest()


class Common:
    def test_every_feed_reaches_its_copper_chest(self):
        w = self.b.world
        cx, cz = self.b.vault_house['corner']
        for key, f in self.b.vault_house['feeds'].items():
            chain = [(x + cx, y, z + cz) for x, y, z in f['chain']]
            chest = (f['chest'][0] + cx, f['chest'][1], f['chest'][2] + cz)
            for a, nxt in zip(chain, chain[1:] + [chest]):
                d = tuple(j - i for i, j in zip(a, nxt))
                self.assertEqual(w.get(*a).name, 'hopper', key)
                self.assertEqual(w.get(*a).props.get('facing'), FEED_NAMES[d], (key, a))
            self.assertEqual(w.get(*chest).name, 'copper_chest', key)
            bx, _, bz = f['barrel']
            self.assertEqual(w.get(bx + cx, 0, bz + cz).name, 'barrel', key)

    def test_nothing_at_g1_under_the_wall(self):
        w = module(self.b)
        for x, z in self.b.vault_house['under']:
            self.assertNotIn((x, 92, z), w)

    def test_the_sealed_rows(self):
        w = module(self.b)
        for x, z in self.b.vault_house['sealed']:
            for y in range(87, 91):
                self.assertIn(w[(x, y, z)].name, ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'))

    def test_two_clear_of_the_curtain_above_ground(self):
        w = module(self.b)
        xs = [x for (x, y, z), blk in w.items() if y >= 93]
        self.assertEqual(max(xs), 9)                   # ward x 43: the curtain's inner face is x 46


class TheDyehouse(Common, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(GREY, 'dyehouse', 'dyehouse.mason.yaml'))

    def test_the_counts(self):
        w = self.b.world
        self.assertEqual(len(w), 4232)
        self.assertEqual(fingerprint(module(self.b)), 'c7b0f1203d4958997f6f6aba80e2d95865f18237')
        c = Counter(blk.name for blk in w.blocks.values())
        self.assertEqual((c['hopper'], c['chest'], c['copper_chest'], c['copper_golem'], c['barrel'], c['item_frame']),
                         (103, 168, 8, 8, 12, 116))

    def test_the_feeds(self):
        fd = self.b.vault_house['feeds']
        self.assertEqual(sum(len(f['chain']) for f in fd.values()), 103)
        self.assertEqual(sum(len(f['seen']) for f in fd.values()), 26)
        self.assertEqual(max(len(f['chain']) for f in fd.values()), 25)
        self.assertEqual([m['double'] for m in self.b.vault_house['vaults']], [30, 30])

    def test_the_yard_vault_has_its_hatch(self):
        w = module(self.b)
        hatch = self.b.vault_house['vaults'][1]['hatch']
        self.assertEqual(len(hatch), 2)
        for x, y, z in hatch:
            self.assertEqual(w[(x, y + 93, z)].name, 'spruce_trapdoor')

    def test_loft_singles_never_join(self):
        w = module(self.b)
        chests = {p: blk for p, blk in w.items() if blk.name == 'chest' and p[1] >= 99}
        self.assertEqual(len(chests), 48)
        for (x, y, z), blk in chests.items():
            for d in ((0, 0, 1), (0, 0, -1)):
                n = chests.get((x + d[0], y, z + d[2]))
                self.assertFalse(n is not None and n.props['facing'] == blk.props['facing'], (x, y, z))


class TheKilnHouse(Common, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(GREY, 'kiln_house', 'kiln_house.mason.yaml'))

    def test_the_counts(self):
        w = self.b.world
        self.assertEqual(len(w), 2075)
        self.assertEqual(fingerprint(module(self.b)), '3043f4f1adedb945774082315f5e106ac5a71a2d')
        c = Counter(blk.name for blk in w.blocks.values())
        self.assertEqual((c['hopper'], c['chest'], c['copper_chest'], c['copper_golem'], c['barrel'], c['furnace']),
                         (44, 60, 4, 4, 28, 2))

    def test_the_feeds(self):
        fd = self.b.vault_house['feeds']
        self.assertEqual(sum(len(f['chain']) for f in fd.values()), 40)
        self.assertEqual(sum(len(f['seen']) for f in fd.values()), 8)
        self.assertEqual(self.b.vault_house['vaults'][0]['double'], 30)

    def test_two_furnaces_and_their_four_hoppers(self):
        w = module(self.b)
        for x in (4, 5):
            self.assertEqual(w[(x, 93, 6)].name, 'furnace')
            self.assertEqual(w[(x, 94, 6)].props['facing'], '-y')
        self.assertEqual(w[(3, 93, 6)].props['facing'], '+x')
        self.assertEqual(w[(6, 93, 6)].props['facing'], '-x')

    def test_the_footprint_keeps_clear_of_the_tower(self):
        w = module(self.b)
        zs = [z for (x, y, z), blk in w.items() if y >= 93]
        self.assertEqual(max(zs), 7)                   # ward z 57: the tower's north face is z 60


class TheWords(unittest.TestCase):
    def test_a_line_that_climbs_is_refused(self):
        text = open(os.path.join(GREY, 'kiln_house', 'kiln_house.mason.yaml'), encoding='utf-8').read()
        bad = text.replace('line: [1 -1 7, 1 -2 7, 1 -2 11, 4 -2 11]', 'line: [1 -2 7, 1 -1 7, 1 -2 11, 4 -2 11]')
        with self.assertRaises(MasonError):
            compile_text(bad, 'x.mason.yaml', os.path.join(GREY, 'kiln_house'))

    def test_the_vault_turns(self):
        w, m = CV.placed('swap', (0, 0))
        self.assertEqual(m['entry'], (9, 3))
        self.assertEqual(len([b for b in w.blocks.values() if b.name == 'chest']), 60)

    def test_under_the_wall_to_leaves_the_row_out_at_and_below(self):
        from blockrender.mason.vault_house import read_vault_ground
        g = read_vault_ground('x', 1, 'grass block yard from 0 0 to 9 9, gravel lanes, under the wall to x -3')
        self.assertEqual(g.under, [('x<', -3)])
        b = compile_text(open(os.path.join(GREY, 'kiln_house', 'kiln_house.mason.yaml'), encoding='utf-8').read()
                         .replace('under the wall: [', 'under the wall: [to x 1, '), 'x.mason.yaml',
                         os.path.join(GREY, 'kiln_house'))
        under = set(b.vault_house['under'])
        self.assertTrue({(x, z) for x, z in under if x <= 1})
        self.assertTrue(all((x, z) in under for x in range(-2, 2) for z in range(-2, 14)))
