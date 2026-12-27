"""The stone arch bridge written in Mason
(scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason): the
chosen Python design (arch_kit.build as arch_bridge_wallbody20_chosen.py
calls it), which is not changed.

Shared blocks, measured from the ground (the Python's waterline, y 63) up,
the river and its banks left out: 2307 of 2633 cells (0.88) hold a block
in both, every cell of Mason's among them; 1204 the same block, 1974 the
same leaving weathering aside. With the river (step 105) the body stands
on the riverbed: every built cell, under the water too, 2757 of 3267
(0.84, before 2307, 0.71), 1439 the same block, 2424 leaving weathering
aside. The river and banks, in the Python's terrain box: 7002 of 7722
cells (0.91, before 1178, 0.15), 6984 the same block. With smooth arches
(step 106), the chosen arch: from the waterline up 2427 of 2633 cells (0.92,
before 0.88), 1402 the same block (before 1204), 2193 leaving weathering
aside (before 1974); every built cell 2877 of 3267 (0.88), 1637 the same.
Each opening matches the Python's block for block, facing and half too,
but the jamb stairs (deepslate brick in the Python, the ring's diorite in
Mason) and the chiseled keystone.

    python -m pytest -q tests/test_mason_stone_arch_bridge.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'bridges', 'stone-arch')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import arch_kit as K                                     # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

SHIFT = (-80, -63, 5)     # the Python's world frame -> the Mason file's: x - 80, y - 63, z + 5
TERRAIN = {'grass_block', 'dirt', 'stone', 'water', 'gravel', 'dirt_path'}


def python_bridge():
    """The chosen design, as arch_bridge_wallbody20_chosen.py builds it."""
    w, info = K.build(K.long(body='wall', bay=K.WALL_BODY_BAY_20), arch20=K.ARCH_20_CHOSEN, grid=True,
                      west_x=K.WALL_BODY_WEST_X_20, body='wall', parapet_out=K.PARAPET_OUT_FLUSH,
                      bay=K.WALL_BODY_BAY_20)
    return w, info


def cells(w, shift=(0, 0, 0)):
    dx, dy, dz = shift
    return {(x + dx, y + dy, z + dz): b.name for (x, y, z), b in w.items()
            if b.name not in TERRAIN and y + dy >= 0}


def terrain(w, shift=(0, 0, 0)):
    dx, dy, dz = shift
    return {(x + dx, y + dy, z + dz): b.name for (x, y, z), b in w.items() if b.name in TERRAIN}


class MasonStoneArchBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'stone_arch_bridge.mason'))
        cls.py, cls.info = python_bridge()

    def test_the_deck(self):
        x, i, (dx, dy, dz) = self.b.box, self.info, SHIFT
        self.assertEqual((x.x0 - dx, x.x1 - dx), (i['xa'] + i['ox'], i['xb'] + i['ox']))   # 90..170
        self.assertEqual((x.z0 - dz, x.z1 - dz), i['faces'])
        self.assertEqual(x.height - dy, i['walk0'])                       # walking at y 71
        self.assertEqual(self.b.world.get(x.x0 + 2, x.height, x.z0).name, 'stone_brick_wall')

    def test_the_arches(self):
        a, i, dx = self.b.arches, self.info, SHIFT[0]
        self.assertEqual([(s0 - dx, s1 - dx) for s0, s1 in a.spans],
                         [(b0 + i['ox'], b1 + i['ox']) for b0, b1 in i['bays']])   # 102..118, 122..138, 142..158
        self.assertEqual((a.wide, a.thick), (i['opening'], i['pier_t']))
        w, x = self.b.world, self.b.box
        mid = (a.spans[0][0] + a.spans[0][1]) // 2
        self.assertIsNone(w.get(mid, x.height - 4, x.z0 + 2))             # open to its crown
        self.assertIsNotNone(w.get(mid, x.height - 2, x.z0 + 2))          # the keystone's row

    def test_most_of_the_python_bridge(self):
        a, b = cells(self.py, SHIFT), cells(self.b.world)
        self.assertGreater(len(a.keys() & b.keys()) / len(a.keys() | b.keys()), 0.9)
        self.assertLessEqual(len(b.keys() - a.keys()), 0.01 * len(b))     # nothing Mason has that the Python hasn't

    def test_the_chosen_arch_block_for_block(self):
        a, w, x, (dx, dy, dz) = self.b.arches, self.b.world, self.b.box, SHIFT
        base = {'cracked_stone_bricks': 'stone_bricks', 'mossy_stone_bricks': 'stone_bricks'}

        def look(b):
            return None if b is None else (base.get(b.name, b.name), b.props.get('facing'), b.props.get('half'))
        for x0, x1 in a.spans:
            odd = []
            for z in range(x.z0, x.z1 + 1):
                for cx in range(x0, x1 + 1):
                    for y in range(0, x.height - 1):
                        theirs, mine = look(self.py.get(cx - dx, y - dy, z - dz)), look(w.get(cx, y, z))
                        if theirs != mine:
                            odd.append((cx - x0, y, z - x.z0, theirs[0] if theirs else None))
            self.assertEqual(sorted(odd), sorted([(0, 0, 0, 'deepslate_brick_stairs'), (16, 0, 0, 'deepslate_brick_stairs'),
                                                  (0, 0, 4, 'deepslate_brick_stairs'), (16, 0, 4, 'deepslate_brick_stairs'),
                                                  (8, 6, 0, 'chiseled_stone_bricks'), (8, 6, 4, 'chiseled_stone_bricks')]))

    def test_the_river_and_its_sloping_banks(self):
        g, a = self.b.site.ground, self.b.arches
        self.assertEqual((g.left, g.right), (a.spans[0][0], a.spans[-1][1]))   # under the openings, 102..158
        self.assertEqual(g.banks, self.b.box.height)                      # up to the walking level
        py, mine = terrain(self.py, SHIFT), terrain(self.b.world)
        xs, zs = [k[0] for k in py], [k[2] for k in py]
        mine = {k: v for k, v in mine.items() if min(xs) <= k[0] <= max(xs) and min(zs) <= k[2] <= max(zs)}
        both = py.keys() & mine.keys()
        self.assertGreater(len(both) / len(py.keys() | mine.keys()), 0.88)
        self.assertGreater(sum(py[k] == mine[k] for k in both) / len(both), 0.99)

    def test_the_body_stands_on_the_riverbed(self):
        a, w, x = self.b.arches, self.b.world, self.b.box
        pier = a.spans[0][1] + 1
        self.assertEqual(w.get(pier, -4, x.z0 + 2).name, 'gravel')
        self.assertIn(w.get(pier, -3, x.z0 + 2).name, ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'))
        dx, dy, dz = SHIFT
        low = {(px + dx, py_ + dy, pz + dz) for (px, py_, pz), blk in self.py.items()
               if py_ + dy < 0 and blk.name not in TERRAIN}
        mine = {k for k, blk in w.items() if k[1] < 0 and blk.name not in TERRAIN}
        self.assertGreater(len(mine), 400)
        self.assertFalse(mine - low)                                      # under the water, nothing the Python hasn't


if __name__ == '__main__':
    unittest.main()
