"""The timber covered bridge written in Mason
(scenes/greymantle/bridges/timber/timber_bridge.mason): the long span of
the Python timber bridge (bridge_kit.build, timber_bridge.py's LONG_CLEAR
and LONG_PIERS), which is not changed.

Shared blocks, from the water's top row up, the river and its banks left
out: 956 of 1301 cells (0.73) hold a block in both; 836 the same block.

    python -m pytest -q tests/test_mason_timber_bridge.py
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'bridges', 'timber')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import bridge_kit as K                                   # noqa: E402
from blockrender import World                            # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

SHIFT = (5, 0, 5)         # the Python's frame -> the Mason file's
TERRAIN = {'grass_block', 'dirt', 'stone', 'water', 'gravel', 'dirt_path'}


def span():
    """timber_bridge.py's long span (LONG_CLEAR, LONG_PIERS), read from the file: importing it renders."""
    with open(os.path.join(KIT, 'timber_bridge.py')) as f:
        text = f.read()
    return tuple(int(re.search(rf'^{k} = (\d+)', text, re.M)[1]) for k in ('LONG_CLEAR', 'LONG_PIERS'))


def python_bridge():
    w = World()
    clear, piers = span()
    return w, K.build(w, 0, clear, piers=piers)


def cells(w, shift=(0, 0, 0)):
    dx, dy, dz = shift
    return {(x + dx, y + dy, z + dz): b.name for (x, y, z), b in w.items()
            if b.name not in TERRAIN and y + dy >= 0}


class MasonTimberBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'timber_bridge.mason'))
        cls.py, cls.info = python_bridge()

    def test_the_deck(self):
        x, i, (dx, _, dz) = self.b.box, self.info, SHIFT
        self.assertEqual((x.x0 - dx, x.x1 - dx, x.z0 - dz, x.z1 - dz), (i['x0'], i['x1'], 0, K.DECK_W - 1))
        self.assertEqual(x.height, i['walk'])                             # walking at y 4
        self.assertEqual(self.b.world.get(x.x0 + 1, K.DECK_Y, x.z0 + 2).name, K.DECK)

    def test_the_piers(self):
        p, dx = self.b.piers, SHIFT[0]
        self.assertEqual([s0 - dx for s0, _ in p.spans], self.info['piers'])   # x 14 and 28
        self.assertEqual(p.thick, K.PIER_W)
        self.assertEqual(p.ends[0][1] - p.ends[0][0] + 1, K.ABUT_LEN)

    def test_the_cover(self):
        w, x, py = self.b.world, self.b.box, self.py
        for k in range(0, x.width, K.POST_EVERY):                         # a post every 4 on each side
            for y in range(K.DECK_Y + 1, K.DECK_Y + K.WALL_H):
                self.assertEqual(w.get(x.x0 + k, y, x.z0).name, py.get(k, y, 0).name)
        plate = K.DECK_Y + K.WALL_H
        self.assertEqual(w.get(x.x0 + 2, plate, x.z0).name, K.PLATE)
        self.assertEqual(w.get(x.x0 + 2, K.DECK_Y + 1, x.z0).name, K.RAIL)

    def test_most_of_the_python_bridge(self):
        a, b = cells(self.py, SHIFT), cells(self.b.world)
        self.assertGreater(len(a.keys() & b.keys()) / len(a.keys() | b.keys()), 0.7)


if __name__ == '__main__':
    unittest.main()
