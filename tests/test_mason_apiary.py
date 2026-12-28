"""The apiary, written in Mason (scenes/greymantle/apiary/apiary.mason.yaml, its .mason
twin built). It replaced the Python apiary.py; the numbers here are that script's
constants, which the file's comments name.

When it was switched, every one of the Python's blocks from the ground layer up was in
place in the Mason build (jaccard 0.994), 97.9% of them the same block family.

    python -m pytest -q tests/test_mason_apiary.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'apiary')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

POST_X, POST_Z = (5, 12), (4, 9)     # the honeycomb building's posts (LOOP_END_X, the eave lines)
PIER_H, BEAM_Y = 1, 4
EAVE_Y, RIDGE_Y = 5, 7
MID = 7                              # the gate and path line
HIVE_XS = range(6, 12)               # HIVES_PER_ROW 6 from HIVE_X0 6 (USER: two rows of six)
HIVE_ROWS = (('-z', 6), ('+z', 7))   # back to back: z 6 faces north (USER: campfire y 0, carpet 1, hive 2)
LEANTO = (2, 6, 11, 13)              # x0, x1, z0, z1
FENCE_Z = (2, 11)
LANE = 2
FLOWERS = ('dandelion', 'poppy', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy', 'red_tulip',
           'orange_tulip', 'white_tulip', 'pink_tulip', 'lily_of_the_valley', 'torchflower')


class MasonApiary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'apiary.mason'))
        cls.y = compile_file(os.path.join(KIT, 'apiary.mason.yaml'))

    def get(self, x, y, z):
        return self.b.world.get(x, y, z)

    def test_the_twins_build_the_same(self):
        a = {p: (k.name, k.props) for p, k in self.b.world.items()}
        self.assertEqual(a, {p: (k.name, k.props) for p, k in self.y.world.items()})

    def test_the_shelter_on_posts(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (*POST_X, *POST_Z))
        for px in POST_X:
            for pz in POST_Z:
                self.assertEqual(self.get(px, 0, pz).name, 'stone_bricks')
                self.assertEqual({self.get(px, y, pz).name for y in range(PIER_H, BEAM_Y)}, {'spruce_log'})
                self.assertEqual(self.get(px, BEAM_Y, pz).name, 'dark_oak_log')
        self.assertEqual(self.b.roof.ridge_y, RIDGE_Y)
        self.assertEqual(self.get(MID, EAVE_Y, POST_Z[0]).name, 'deepslate_tile_stairs')

    def test_the_hive_stacks(self):
        for facing, z in HIVE_ROWS:
            for x in HIVE_XS:
                fire, carpet, hive = (self.get(x, y, z) for y in (0, 1, 2))
                self.assertEqual((fire.name, fire.props.get('lit')), ('campfire', True))
                self.assertEqual(carpet.name, 'yellow_carpet')
                self.assertEqual((hive.name, hive.props.get('facing')), ('beehive', facing))
        self.assertEqual(sum(k.name == 'beehive' for _, k in self.b.world.items()), 12)

    def test_the_lean_to_and_its_fittings(self):
        o = self.b.others['lean-to']
        x0, x1, z0, z1 = LEANTO
        self.assertEqual((o.box.x0, o.box.x1, o.box.z0, o.box.z1, o.box.open), (x0, x1, z0, z1, ('front',)))
        names = {k.name for (x, y, z), k in self.b.world.items() if x0 < x < x1 and z0 <= z < z1 and y >= 0}
        self.assertTrue({'water_cauldron', 'chest', 'barrel', 'honey_block', 'spruce_stairs', 'lantern'} <= names)
        self.assertEqual(self.get(x0 + 2, 4, z0).name, 'spruce_stairs')        # the roof, high at the front
        self.assertEqual(self.get(x0 + 2, 2, z1).name, 'spruce_stairs')

    def test_the_fence_gate_and_lanterns(self):
        y = self.b.yard
        self.assertEqual(y.gap, [(MID, FENCE_Z[0])])
        self.assertEqual((y.fence_block, y.lane), ('spruce_fence', LANE))
        for x in (MID - 1, MID + 1):                                          # a lantern post either side
            self.assertEqual(self.get(x, 2, FENCE_Z[0]).name, 'lantern')

    def test_the_flowers(self):
        w = self.b.world
        planted = {k.name for (x, y, z), k in w.items() if y == 0}
        self.assertTrue(set(FLOWERS) <= planted)                              # every kind in the beds
        for tall in ('lilac', 'peony', 'rose_bush'):                          # tall flowers: two halves
            cells = sorted(p for p, k in w.items() if k.name == tall)
            self.assertEqual(w.get(*cells[0]).props.get('half'), 'lower')
            self.assertEqual(w.get(*cells[1]).props.get('half'), 'upper')
        self.assertEqual(sorted(p for p, k in w.items() if k.name == 'flowering_azalea'), [(6, 0, 3), (8, 0, 3)])


if __name__ == '__main__':
    unittest.main()
