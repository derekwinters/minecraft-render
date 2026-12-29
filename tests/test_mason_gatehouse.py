"""Ward 1's gatehouse in Mason (scenes/greymantle/gatehouse.mason.yaml) and
its plain-arch form (gatehouse_plain_arch.mason.yaml): ward 1 stamps them
on the gate plot; each builds the castlekit form's blocks (twin_tower
railed, plain_arch) block for block, the plain arch's coping slabs saying
their half.

    python -m pytest -q tests/test_mason_gatehouse.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

from blockrender.mason import compile_file              # noqa: E402
from castlekit import Ward                              # noqa: E402
from test_mason_curtain import blocks, castlekit_ward   # noqa: E402


def plain(bs):
    return {p: (n, tuple(kv for kv in props if kv != ('half', 'bottom'))) for p, (n, props) in bs.items()}


class MasonGatehouse(unittest.TestCase):
    def test_block_for_block_with_its_curtain_stubs(self):
        w, own, info, _ = Ward('v10_ward').build(ids=['gatehouse'], stubs=6)
        kw, kown, kinfo, _ = castlekit_ward().build(ids=['gatehouse'], stubs=6)
        self.assertEqual(len(own['gatehouse']), 1132)
        self.assertEqual(own, kown)
        self.assertEqual(blocks(w), blocks(kw))
        for k in ('footprint', 'passage', 'opening', 'passage_depth', 'T', 'TT', 'walk', 'walk_y', 'at'):
            self.assertEqual(info['gatehouse'][k], kinfo['gatehouse'][k], k)

    def test_the_plain_arch(self):
        w, own, info, _ = Ward('v10_ward').build(ids=['gatehouse'], forms={'gatehouse': 'plain_arch'})
        kw, kown, _, _ = castlekit_ward().build(ids=['gatehouse'], forms={'gatehouse': 'plain_arch'})
        self.assertEqual(len(own['gatehouse']), 230)
        self.assertEqual(plain(blocks(w)), plain(blocks(kw)))
        self.assertTrue(info['gatehouse']['mason'].endswith('gatehouse_plain_arch.mason.yaml'))

    def test_the_curtain_stubs_are_the_mason_stub(self):
        # gatehouse_curtain_stub.mason.yaml either side (its walk at g + 6); beside the
        # plain arch, a wall 7 tall, its variant with the walk at g + 7
        wd = Ward('v10_ward')
        for form, n, top in ((None, 378, 17), ('plain_arch', 426, 18)):
            w, own, _, _ = wd.build(ids=['gatehouse'], forms={'gatehouse': form} if form else None, stubs=6)
            self.assertEqual(len(own['curtain']), n, form)
            self.assertEqual(max(y for _, y, _ in own['curtain']), top, form)

    def test_the_file(self):
        b = compile_file(os.path.join(KIT, 'gatehouse.mason.yaml'))
        g = b.gatehouse
        self.assertEqual((g.wide, g.deep, g.tall, g.tower_tall), (12, 7, 12, 18))
        self.assertEqual(g.cells['passage'], (6, 9))
        self.assertEqual(g.cells['towers'], [(2, 4, 3, 5), (11, 13, 3, 5)])
        names = [v.name for v in b.world.blocks.values()]
        self.assertEqual(names.count('lantern'), 10)    # the body's back corners and each tower's four
        self.assertEqual(names.count('iron_bars'), 8)   # the teeth on both faces and the portcullis


if __name__ == '__main__':
    unittest.main()
