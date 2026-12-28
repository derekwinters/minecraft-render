"""The timber covered bridge, written in Mason (scenes/greymantle/bridges/timber/:
timber_bridge.mason.yaml the long span, timber_bridge_short.mason.yaml the short span,
timber_bridge_short_land.mason.yaml the short span over a dry gully; each with its
.mason twin built). They replaced the Python timber_bridge.py and bridge_kit.py; the
numbers here are those scripts' constants, which the files' comments name.

When they were switched, 99.9% of the long span's Python blocks were in place in the
Mason build (99.7% of the short span's, over water and over land); the rest of the
difference is Mason's banks running on to its site's edges.

    python -m pytest -q tests/test_mason_timber_bridge.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'bridges', 'timber')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

X0, Z0 = 5, 5             # the deck's corner: the Python's frame moved 5 along x and 5 across
DECK_W, DECK_Y = 5, 3     # walking at y 4
ABUT_LEN, PIER_W = 3, 3
LONG_CLEAR, SHORT_CLEAR = 39, 11
POST_EVERY = 4
WALL_H = 4                # the truss sides, the plate included
WATER_DEPTH = 3


def build(name):
    return compile_file(os.path.join(KIT, name))


class MasonTimberBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.long = build('timber_bridge.mason')
        cls.short = build('timber_bridge_short.mason')
        cls.land = build('timber_bridge_short_land.mason')

    def test_the_twins_build_the_same(self):
        for b, name in ((self.long, 'timber_bridge'), (self.short, 'timber_bridge_short'),
                        (self.land, 'timber_bridge_short_land')):
            y = build(name + '.mason.yaml')
            self.assertEqual({p: (k.name, k.props) for p, k in b.world.items()},
                             {p: (k.name, k.props) for p, k in y.world.items()}, name)

    def test_the_spans(self):
        x1 = X0 + LONG_CLEAR + 2 * ABUT_LEN - 1
        self.assertEqual((self.long.box.x0, self.long.box.x1), (X0, x1))
        self.assertEqual(self.long.piers.ends, [(X0, X0 + ABUT_LEN - 1), (x1 - ABUT_LEN + 1, x1)])
        self.assertEqual(self.long.piers.spans, [(19, 21), (33, 35)])          # three 11-block bays
        self.assertEqual(self.short.piers.spans, [])                            # shore abutments only
        self.assertEqual(self.short.box.x1, X0 + SHORT_CLEAR + 2 * ABUT_LEN - 1)

    def test_the_abutments_and_piers(self):
        w = self.long.world
        self.assertEqual(w.get(X0, DECK_Y, Z0 - 1).name, 'stone_brick_slab')     # the wing's cap, a block wider
        self.assertEqual(w.get(X0 - 1, DECK_Y, Z0 + 2).name, 'stone_brick_stairs')   # the step up off the bank
        self.assertEqual(w.get(20, 1, Z0 - 1).name, 'dark_oak_log')              # the pier's cap, a block wider
        nose = w.get(20, 0, Z0 - 2)                                              # the cutwater's nose
        self.assertEqual(nose.name, 'stone_brick_stairs')
        self.assertEqual(w.get(20, -WATER_DEPTH, Z0 - 2).name.removeprefix('mossy_'), 'cobblestone')   # on the bed

    def test_the_sills_and_stringer(self):
        w = self.long.world
        for z in (Z0, Z0 + DECK_W - 1):                                          # end to end on both edges
            self.assertEqual({w.get(x, DECK_Y - 1, z).name for x in range(X0, X0 + 45)}, {'stripped_spruce_log'})
        self.assertEqual(w.get(10, DECK_Y - 1, Z0 + 2).name, 'stripped_spruce_log')   # the middle, over the bays

    def test_the_cover(self):
        w, yp = self.long.world, DECK_Y + WALL_H
        for x in range(X0, X0 + 45, POST_EVERY):                                 # posts every 4
            self.assertEqual(w.get(x, DECK_Y + 2, Z0).name, 'stripped_spruce_log')
        self.assertEqual(w.get(X0 + 1, yp - 1, Z0).name, 'spruce_stairs')        # a brace under the plate
        self.assertEqual(w.get(X0 + 1, yp - 1, Z0).props.get('half'), 'top')
        self.assertEqual(w.get(X0 + POST_EVERY, yp + 1, Z0 + 2).name, 'dark_oak_log')   # a tie beam across
        self.assertEqual(w.get(X0 + POST_EVERY, yp, Z0 + 2).name, 'lantern')    # hanging under it
        self.assertEqual(w.get(X0 + 2, 9, Z0 + 2).name, 'dark_oak_planks')      # the ridge beam

    def test_the_lantern_posts_and_paths(self):
        w = self.long.world
        for x in (X0 - 1, X0 + 45):
            for z in (Z0 - 1, Z0 + DECK_W):
                self.assertEqual([w.get(x, y, z).name for y in (3, 4, 5)], ['oak_fence', 'oak_fence', 'lantern'])
        self.assertEqual(w.get(X0 - 3, 2, Z0 + 2).name, 'dirt_path')

    def test_over_land(self):
        bottom = -WATER_DEPTH - 1
        mid = X0 + ABUT_LEN + SHORT_CLEAR // 2
        self.assertEqual(self.land.world.get(mid, bottom + 1, 0).name, 'grass_block')   # a dry gully
        self.assertFalse(any(k.name == 'water' for _, k in self.land.world.items()))
        self.assertEqual(self.short.world.get(mid, -1, 0).name, 'water')


if __name__ == '__main__':
    unittest.main()
