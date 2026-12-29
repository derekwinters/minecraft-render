"""The Greymantle ship at the crane berth in Mason
(scenes/greymantle/cliff-dock/ship_g1.mason.yaml, a ship) and its berth
view (ship_g1_berth.variant.toml, the cliff dock stamped around it).

The counts are those of the ship's Python study it replaced, which it
matched block for block, alone and at the berth (switch-over batch 16).

    python -m pytest -q tests/test_mason_ship.py
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'cliff-dock')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.load import load                 # noqa: E402
from blockrender.mason.reading import MasonError        # noqa: E402
from blockrender.mason.ship import materials_text       # noqa: E402


def in_game(b):
    cx, cy, cz = b.ship['corner']
    return {(x + cx, y + cy, z + cz): blk for (x, y, z), blk in b.world.items()}


class TheShip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = load(os.path.join(KIT, 'ship_g1.mason.yaml'))
        cls.w = in_game(cls.b)
        cls.berth = load(os.path.join(KIT, 'ship_g1_berth.variant.toml'))
        cls.bw = in_game(cls.berth)

    def test_the_counts(self):
        self.assertEqual(len(self.b.world), 846)
        self.assertEqual(len(self.berth.world), 18162)

    def test_the_sail_is_the_pirate_flag(self):
        wool = Counter(blk.name for (x, y, z), blk in self.w.items() if x == 8 and blk.name.endswith('_wool'))
        self.assertEqual(wool, {'black_wool': 84, 'white_wool': 51})
        ys = {y for (x, y, z), blk in self.w.items() if x == 8 and blk.name.endswith('_wool')}
        self.assertEqual((min(ys), max(ys)), (67, 81))

    def test_the_hull_and_the_banner(self):
        names = Counter(blk.name for blk in self.w.values())
        self.assertGreater(names['dark_oak_planks'], 100)
        self.assertEqual(names['black_banner'] + names['black_wall_banner'], 1)
        xs = [x for (x, y, z) in self.w]
        self.assertEqual(max(xs), 22)                   # the rudder at the berth end, clear of the first finger pier

    def test_the_ship_stands_in_the_dock(self):
        for p, blk in self.w.items():                   # every ship block is a ship block at the berth too
            self.assertEqual(self.bw[p].name, blk.name, p)

    def test_the_materials(self):
        text = materials_text('The ship', self.b.materials)
        self.assertTrue(text.startswith('The ship: decoration materials'))
        for group in ("Lower room (captain's cabin):", 'Upper room (navigation room):', 'Decks (main deck'):
            self.assertIn(group, text)
        total = sum(n for _, entries in self.b.materials for n in [len(entries)])
        self.assertEqual(total, 48)

    def test_the_berth_is_the_cliff_dock(self):
        names = Counter(blk.name for blk in self.bw.values())
        self.assertGreater(names['water'], 1000)
        self.assertIn('spruce_planks', names)


class Wording(unittest.TestCase):
    def build(self, text, tmp='ship_try.mason.yaml'):
        p = os.path.join(HERE, tmp)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
        try:
            return compile_file(p)
        finally:
            os.remove(p)

    def test_a_ship_needs_its_length(self):
        text = open(os.path.join(KIT, 'ship_g1.mason.yaml'), encoding='utf-8').read()
        with self.assertRaises(MasonError):
            self.build(text.replace('      long: 26\n', ''))

    def test_an_unknown_ship_word(self):
        text = open(os.path.join(KIT, 'ship_g1.mason.yaml'), encoding='utf-8').read()
        with self.assertRaises(MasonError):
            self.build(text.replace('    gangway:', '    lighthouse lamp: {}\n    gangway:'))


if __name__ == '__main__':
    unittest.main()
