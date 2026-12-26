"""The stone arch bridge written in Mason
(scenes/greymantle/bridges/stone-arch/stone_arch_bridge.mason): the
chosen Python design (arch_kit.build as arch_bridge_wallbody20_derek.py
calls it), which is not changed.

Shared blocks, measured from the ground (the Python's waterline, y 63) up,
the river and its banks left out: 2307 of 2633 cells (0.88) hold a block
in both, every cell of Mason's among them; 1204 the same block, 1974 the
same leaving weathering aside.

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
    """The chosen design, as arch_bridge_wallbody20_derek.py builds it."""
    w, info = K.build(K.long(body='wall', bay=K.WALL_BODY_BAY_20), arch20=K.ARCH_20_DEREK, grid=True,
                      west_x=K.WALL_BODY_WEST_X_20, body='wall', parapet_out=K.PARAPET_OUT_FLUSH,
                      bay=K.WALL_BODY_BAY_20)
    return w, info


def cells(w, shift=(0, 0, 0)):
    dx, dy, dz = shift
    return {(x + dx, y + dy, z + dz): b.name for (x, y, z), b in w.items()
            if b.name not in TERRAIN and y + dy >= 0}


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
        self.assertGreater(len(a.keys() & b.keys()) / len(a.keys() | b.keys()), 0.85)
        self.assertLessEqual(len(b.keys() - a.keys()), 0.01 * len(b))     # nothing Mason has that the Python hasn't


if __name__ == '__main__':
    unittest.main()
