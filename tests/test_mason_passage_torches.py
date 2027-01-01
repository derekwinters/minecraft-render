"""A passage's torches beside a buttress: `torches either side` on a wall run
whose buttress (under a lantern post) stands right beside the opening hangs
the torch on the buttress's front, never in the buttress's place (the dye
ward's wall gate, scenes/jarngard/ward_dye/ward_dye_curtain.mason.yaml: the
passage at design z 30..33, the lantern post's buttress at z 34).

    python -m pytest -q tests/test_mason_passage_torches.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file   # noqa: E402

RING = os.path.join(ROOT, 'scenes', 'jarngard', 'ward_dye', 'ward_dye_curtain.mason.yaml')
AT = 16                                       # the file's site corner is design x, z -16


class PassageTorches(unittest.TestCase):
    def test_torch_on_the_buttress_front(self):
        w = compile_file(RING).world
        torches = sorted((x - AT, y, z - AT) for (x, y, z), b in w.items() if b.name == 'torch')
        self.assertEqual(torches, [(50, 2, 29), (51, 2, 34)])   # the field face x 49; the buttress x 50
        col = [w.get(50 + AT, y, 34 + AT).name for y in range(1, 6)]   # the buttress whole under the post
        self.assertEqual(col, ['deepslate_bricks', 'polished_diorite'] + ['deepslate_bricks'] * 3)   # its quoin at row 2
        self.assertEqual(w.get(51 + AT, 2, 34 + AT).props.get('wall'), '-x')


if __name__ == '__main__':
    unittest.main()
