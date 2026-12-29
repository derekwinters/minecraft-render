"""The animal pens in Mason (scenes/greymantle/animal-pens/
animal_pens.mason.yaml), the animal pens words: the chicken, sheep and cow
pens on ward 1's 1 x 3 west plot, in the plot's frame, y 0 the walking
level, x 0..15 from its west edge and z 0..47 from its north (gate) edge.

    python -m pytest -q tests/test_mason_animal_pens.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text        # noqa: E402
from blockrender.mason.reading import MasonError                # noqa: E402

PATH = os.path.join(ROOT, 'scenes', 'greymantle', 'animal-pens', 'animal_pens.mason.yaml')
USABLE = (2, 13, 2, 45)         # the usable square inside the 2-block border
NOTCH = (2, 3, 44, 45)          # the corner tower's notch, kept clear
SPUR_X = 2
GATE_X, FENCE_N_Z, AIRLOCK_X, ENTRY_Z = (7, 8), 2, 6, (3, 4)
MINIMUM = {'chicken': 3, 'sheep': 3, 'cow': 5}


class MasonAnimalPens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(PATH)
        cls.w = cls.b.world
        cls.info = cls.b.pen_yard

    def at(self, x, y, z):
        b = self.w.get(x, y, z)
        return b.name if b else None

    def pen(self, key):
        return [p for p in self.info['pens'] if p['key'] == key][0]

    def test_inside_the_usable_square_over_the_border_lanes(self):
        ux0, ux1, uz0, uz1 = USABLE
        for (x, y, z), blk in self.w.items():
            self.assertTrue(0 <= x <= 15 and 0 <= z <= 47 and -1 <= y <= 8, (x, y, z))
            if not (ux0 <= x <= ux1 and uz0 <= z <= uz1):
                self.assertEqual((y, blk.name), (-1, 'gravel'), (x, y, z))   # the lanes on the border
        for x in range(NOTCH[0], NOTCH[1] + 1):
            for z in range(NOTCH[2], NOTCH[3] + 1):
                for y in range(-1, 9):
                    self.assertIsNone(self.at(x, y, z), (x, y, z))

    def test_airlocks(self):
        gates = self.info['gates']
        self.assertEqual(len(self.info['vest']), 3)
        for v in self.info['vest']:
            (ox, oz), (ix, iz) = v['outer'], v['inner']
            self.assertIn((ox, oz), gates)
            self.assertIn((ix, iz), gates)
            self.assertTrue(ox != ix and oz != iz, 'outer and inner gate are in line')
            self.assertEqual(ox - 1, SPUR_X)                    # the outer gate opens onto the spur
            self.assertIn((ox + 1, oz), v['cells'])
        outer = {tuple(v['outer']) for v in self.info['vest']}
        for (x, z) in gates:
            if x == SPUR_X + 1:
                self.assertIn((x, z), outer)
        for z in range(5, 44):                                  # no pen floor touches the spur
            self.assertIn(self.at(SPUR_X + 1, 0, z), ('oak_fence', 'oak_fence_gate'))
        for z in ENTRY_Z:                                       # the main gate's second gate
            self.assertEqual(self.at(AIRLOCK_X, 0, z), 'oak_fence_gate')
        for x in GATE_X:
            self.assertEqual(self.at(x, 0, FENCE_N_Z), 'oak_fence_gate')
        for x in (GATE_X[0] - 1, GATE_X[1] + 1):                # its stone brick piers
            self.assertEqual([self.at(x, y, FENCE_N_Z) for y in range(4)], ['stone_bricks'] * 3 + ['lantern'])

    def test_cow_pen_one_trough_no_inner_fence(self):
        x0, x1, z0, z1 = self.pen('cow')['box']
        self.assertEqual((x1 - x0 + 1, z1 - z0 + 1), (9, 19))
        cells = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
        troughs = [c for c in cells if self.at(c[0], 0, c[1]) == 'water_cauldron']
        self.assertEqual(len(troughs), 2)
        for x, z in cells:
            if x0 <= x <= x0 + 2 and z0 <= z <= z0 + 1:         # the airlock in the corner
                continue
            self.assertNotIn(self.at(x, 0, z), ('oak_fence', 'oak_fence_gate'), (x, z))

    def test_floor_for_each_animal(self):
        counts = {'chicken': 12, 'sheep': 29, 'cow': 32}
        for p in self.info['pens']:
            x0, x1, z0, z1 = p['box']
            floor = sum(1 for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                        if self.at(x, -1, z) in ('grass_block', 'gravel', 'coarse_dirt')
                        and self.at(x, 0, z) not in ('oak_fence', 'oak_fence_gate'))
            self.assertEqual(p['n'], counts[p['key']])
            self.assertGreaterEqual(floor / p['n'], MINIMUM[p['key']], p['key'])
            self.assertEqual([self.at(c[0], 0, c[1]) for c in p['picks']], [p['key']] * p['n'])

    def test_fences_single_oak(self):
        for x, z in self.info['fence']:
            if (x, z) in self.info['gates']:
                self.assertEqual(self.at(x, 0, z), 'oak_fence_gate')
            elif self.at(x, 0, z) != 'stone_bricks':
                self.assertEqual(self.at(x, 0, z), 'oak_fence', (x, z))
                self.assertNotEqual(self.at(x, 1, z), 'oak_fence', (x, z))

    def test_coop_and_shade(self):
        x0, x1, z0, z1 = self.pen('chicken')['box']         # the coop in its back left corner
        for x, z in ((x0 + 1, z1 - 2), (x0 + 3, z1 - 2), (x0 + 1, z1), (x0 + 3, z1)):
            self.assertEqual(self.at(x, 0, z), 'oak_log')
        self.assertEqual([self.at(x, 0, z1 - 3) for x in range(x0 + 1, x0 + 4)], ['hopper', 'chest', 'hopper'])
        self.assertEqual(self.at(x0 + 1, 4, z1 - 2), 'spruce_stairs')
        for key in ('sheep', 'cow'):
            px0, _, _, pz1 = self.pen(key)['box']
            self.assertEqual([self.at(px0, y, pz1) for y in range(3)], ['oak_log'] * 3)
            self.assertEqual(self.at(px0 + 1, 3, pz1 - 1), 'oak_slab')

    def test_a_pen_needs_its_size_and_place(self):
        with open(PATH) as f:
            text = f.read()
        cut = text.replace('{animals: sheep, wide: 9, deep: 11, at: 4 14, shade: yes}', '{animals: sheep, wide: 9}')
        self.assertNotEqual(cut, text)
        with self.assertRaisesRegex(MasonError, 'an animal pen has its animals, its size and its corner'):
            compile_text(cut, 'animal_pens.mason.yaml')


if __name__ == '__main__':
    unittest.main()
