"""Ward rings built against ward 1's wall, stamped from Mason: Järngård's
logging ward 2 (scenes/jarngard/ward2/ward2_curtain.mason.yaml) and the
mini gate's staked ward 2 (scenes/greymantle/mini-gate/
mini_gate_ward2_curtain.mason.yaml). Each file draws its ring whole, ward
1's shared side and towers too; the ward leaves out everything on ward 1's
footprint (castlekit Ward: ring_at, ring_shared) and builds the castle
kit's three-sided curtain and its towers block for block, owners too.

    python -m pytest -q tests/test_mason_ward2_rings.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, 'mini-gate'))
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'jarngard', 'ward2'))

import mini_gate_kit as MG                              # noqa: E402
import ward2_kit as W2                                  # noqa: E402


def blocks(w):
    return {p: (b.name, tuple(sorted(b.props.items()))) for p, b in w.blocks.items()}


def castlekit(w2):
    """The same ward with its ring from the castle kit (the Mason keys taken off)."""
    for k in ('ring_mason', 'ring_at', 'ring_shared', '_ring_stamp'):
        w2.__dict__.pop(k, None)
    return w2


class Rings(unittest.TestCase):
    def check(self, make, towers, n):
        w, own, infos, _ = make().build(curtain=True)
        kw, kown, kinfos, _ = castlekit(make()).build(curtain=True)
        self.assertTrue(infos['curtain']['mason'].endswith('_curtain.mason.yaml'))
        self.assertEqual(len(w.blocks), n)
        self.assertEqual(blocks(w), blocks(kw))
        self.assertEqual({k: set(v) for k, v in own.items()}, {k: set(v) for k, v in kown.items()})
        for t in towers:
            self.assertEqual(infos[t]['footprint'], kinfos[t]['footprint'])
        return w

    def test_logging_ward_2(self):
        w = self.check(lambda: W2.ward2(W2.ward1_obj()), ('corner_fl', 'corner_bl', 'seam_left'), 7025)
        self.assertLess(max(x for x, _, _ in w.blocks), 20)      # nothing on ward 1's footprint

    def test_mini_gate_ward_2(self):
        w = self.check(lambda: MG.ward2(MG.ward()), ('corner_fr', 'corner_br', 'seam_right'), 5777)
        self.assertGreater(min(x for x, _, _ in w.blocks), 91)


if __name__ == '__main__':
    unittest.main()
