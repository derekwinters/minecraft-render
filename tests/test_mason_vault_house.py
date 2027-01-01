"""The Greymantle buildings over standard chunk vaults in Mason (the
`vault house:` kind): the Dyehouse
(scenes/greymantle/dyehouse/dyehouse.mason.yaml, two vaults) and the
Kiln house (scenes/greymantle/kiln_house/kiln_house.mason.yaml).

The counts and fingerprints were first those of the Python builders they
replaced (switch-over batch 17); they changed with the dye ward's layout v5
(the Kiln house on plot (0, 1), the Dyehouse's two vaults side by side),
with the Dyehouse shrunk to 10 x 11 (the user's size), and with the Kiln
house down to the standard's one copper chest (slot 13).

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
        self.assertEqual(max(xs), 9)                   # ward x 43 (Dyehouse; the curtain's inner face x 46),
        #                                                ward x 13 (Kiln house, its west wall x 4 at the west curtain's 1 + 3)


class TheDyehouse(Common, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(GREY, 'dyehouse', 'dyehouse.mason.yaml'))

    def test_the_counts(self):
        w = self.b.world
        self.assertEqual(len(w), 4148)
        self.assertEqual(fingerprint(module(self.b)), '257cc48b890f85d9e856c01ed141da67a7258394')
        c = Counter(blk.name for blk in w.blocks.values())
        self.assertEqual((c['hopper'], c['chest'], c['copper_chest'], c['copper_golem'], c['barrel'], c['item_frame']),
                         (96, 168, 8, 8, 12, 116))

    def test_the_feeds(self):
        fd = self.b.vault_house['feeds']
        self.assertEqual(sum(len(f['chain']) for f in fd.values()), 96)
        self.assertEqual(sum(len(f['seen']) for f in fd.values()), 32)
        self.assertEqual(max(len(f['chain']) for f in fd.values()), 20)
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
        self.assertEqual(len(w), 2047)
        self.assertEqual(fingerprint(module(self.b)), '4e4ea73a23d1da039fd15954ed45ecc12d702c75')
        c = Counter(blk.name for blk in w.blocks.values())
        self.assertEqual((c['hopper'], c['chest'], c['copper_chest'], c['copper_golem'], c['barrel'], c['furnace']),
                         (9, 60, 1, 1, 25, 2))

    def test_the_feeds(self):
        fd = self.b.vault_house['feeds']
        self.assertEqual(list(fd), [(1, 13)])       # one copper chest, the default slot 13
        self.assertEqual(len(fd[(1, 13)]['chain']), 5)   # straight down from the barrel at the stair top
        self.assertEqual(fd[(1, 13)]['seen'], [])
        self.assertEqual(self.b.vault_house['vaults'][0]['double'], 30)

    def test_two_furnaces_and_their_four_hoppers(self):
        w = module(self.b)
        for x in (4, 5):
            self.assertEqual(w[(x, 93, 6)].name, 'furnace')
            self.assertEqual(w[(x, 94, 6)].props['facing'], '-y')
        self.assertEqual(w[(3, 93, 6)].props['facing'], '+x')
        self.assertEqual(w[(6, 93, 6)].props['facing'], '-x')

    def test_the_footprint_keeps_clear_of_the_west_curtain(self):
        w = module(self.b)
        xs = [x for (x, y, z), blk in w.items() if y >= 93]
        self.assertEqual(min(xs), 0)                   # ward x 4: the west curtain's inner face is x 1


class TheWords(unittest.TestCase):
    def test_a_line_that_climbs_is_refused(self):
        text = open(os.path.join(GREY, 'kiln_house', 'kiln_house.mason.yaml'), encoding='utf-8').read()
        feed = '{vault: 1, slot: 13, barrel: 5 2}'
        self.assertIn(feed, text)
        good = text.replace(feed, '{vault: 1, slot: 13, barrel: 5 5, line: [5 -1 5, 5 -2 5, 5 -2 2]}')
        compile_text(good, 'x.mason.yaml', os.path.join(GREY, 'kiln_house'))   # the same line, not climbing, fits
        bad = text.replace(feed, '{vault: 1, slot: 13, barrel: 5 5, line: [5 -2 5, 5 -1 5, 5 -1 2, 5 -2 2]}')
        with self.assertRaisesRegex(MasonError, 'never climbs'):
            compile_text(bad, 'x.mason.yaml', os.path.join(GREY, 'kiln_house'))

    def test_the_vault_turns(self):
        w, m = CV.placed('swap', (0, 0))
        self.assertEqual(m['entry'], (9, 3))
        self.assertEqual(len([b for b in w.blocks.values() if b.name == 'chest']), 60)

    def test_under_the_wall_to_leaves_the_row_out_at_and_below(self):
        from blockrender.mason.vault_house import read_vault_ground
        g = read_vault_ground('x', 1, 'grass block yard from 0 0 to 9 9, gravel lanes, under the wall to x -3')
        self.assertEqual(g.under, [('x<', -3)])
        b = compile_file(os.path.join(GREY, 'kiln_house', 'kiln_house.mason.yaml'))   # under the wall: [to x -3]
        under = set(b.vault_house['under'])
        self.assertEqual(under, {(x, z) for x in (-4, -3) for z in range(-2, 14)})
