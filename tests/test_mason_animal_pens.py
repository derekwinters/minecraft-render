"""The animal pens written in Mason (scenes/greymantle/animal_pens.mason):
option A of the Python animal pens (castlekit form animal_farm_pens.py,
as animal_pen_scene.py builds it), which is not changed.

Shared blocks in the module's local frame, the animals left out: above
the ground 130 of 268 cells (0.49) hold a block in both, 128 the same
block, every fence of Mason's but 2 among the Python's (the coop,
pergolas, airlocks, troughs, service spot and lanterns are not written);
in the ground layer 533 of 640 cells the same block.

    python -m pytest -q tests/test_mason_animal_pens.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

import animal_pen_scene as S                             # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

FENCES = ('oak_fence', 'oak_fence_gate')


class MasonAnimalPens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'animal_pens.mason'))
        _, w, _, cls.info, (ox, g, oz) = S.build()
        cls.py = {(x - ox, y - g, z - oz): b.name for (x, y, z), b in w.items()}

    def test_the_pens(self):
        python = [p['box'] for p in self.info['local']['pens']]
        self.assertEqual([(x0, x1, z0, z1) for x0, x1, z0, z1 in self.b.pens.boxes], python)

    def test_the_gates(self):
        mine = set(self.b.pens.gate_cells)
        python = {v['outer'] for v in self.info['local']['vest']}             # each pen's outer gate
        self.assertEqual(mine, python)

    def test_the_fences(self):
        mine = {k for k, b in self.b.world.items() if b.name in FENCES}
        python = {k for k, n in self.py.items() if n in FENCES}
        self.assertGreater(len(mine & python) / len(mine), 0.95)
        self.assertGreater(len(mine & python) / len(python), 0.9)


if __name__ == '__main__':
    unittest.main()
