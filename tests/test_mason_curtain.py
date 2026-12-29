"""Ward 1's curtain wall in Mason (scenes/greymantle/curtain.mason.yaml):
the ring with its corner and seam towers, stamped by ward 1 in place of the
castlekit curtain and towers. It builds the castlekit railed ring block for
block (the forms stay: ward 2 and the dye ward build their curtains with
them), and every piece keeps its blocks (the ward's owners).

    python -m pytest -q tests/test_mason_curtain.py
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
from check_identity import RING_IDS                     # noqa: E402

TOWERS = ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl', 'seam_left', 'seam_right', 'seam_back')


def castlekit_ward():
    """Ward 1 with its ring and gatehouse built from the castlekit forms."""
    wd = Ward('v10_ward')
    wd.data['curtain'].pop('mason')
    for k in ('mason', 'mason_at', 'mason_forms'):
        wd.placements['gatehouse'].pop(k)
    return wd


def blocks(w, ps=None):
    return {p: (b.name, tuple(sorted(b.props.items()))) for p, b in w.blocks.items() if ps is None or p in ps}


class MasonRing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = Ward('v10_ward')
        cls.w, cls.own, cls.infos, _ = cls.wd.build(ids=RING_IDS, curtain=True)
        cls.kw, cls.kown, cls.kinfos, _ = castlekit_ward().build(ids=RING_IDS, curtain=True)
        cls.b = compile_file(os.path.join(KIT, 'curtain.mason.yaml'))

    def test_stamped_from_mason(self):
        self.assertTrue(self.wd.ring_mason().endswith('curtain.mason.yaml'))
        self.assertTrue(self.infos['curtain']['mason'].endswith('curtain.mason.yaml'))
        for t in TOWERS:
            self.assertTrue(self.infos[t]['mason'].endswith('curtain.mason.yaml'), t)

    def test_block_for_block_the_castlekit_ring(self):
        self.assertEqual(len(self.w.blocks), 13039)
        self.assertEqual(blocks(self.w), blocks(self.kw))

    def test_each_piece_keeps_its_blocks(self):
        for key in ('curtain',) + TOWERS + ('gatehouse',):
            self.assertEqual(self.own[key], self.kown[key], key)

    def test_the_whole_ward_on_its_pads(self):
        w, own, _, _ = Ward('v10_ward').build(pads=True, curtain=True)
        kw, kown, _, _ = castlekit_ward().build(pads=True, curtain=True)
        self.assertEqual(blocks(w), blocks(kw))                     # the pads keep their row under the wall
        self.assertEqual(own, kown)

    def test_a_ward_changed_builds_in_castlekit(self):
        wd = Ward('v10_ward')
        wd.data['curtain'] = dict(wd.data['curtain'], variant='buttressed_wallrail')
        self.assertIsNone(wd.ring_mason())
        wd = Ward('v10_ward')
        wd.placements['gatehouse'] = dict(wd.placements['gatehouse'], wall='right', plot=[3, 1])
        self.assertIsNone(wd.wall_mason('gatehouse'))

    def test_the_towers_where_the_castlekit_put_them(self):
        for t in TOWERS:
            self.assertEqual(self.infos[t]['footprint'], self.kinfos[t]['footprint'], t)
            self.assertEqual(self.infos[t]['top'], self.kinfos[t]['top'], t)

    def test_the_wall(self):
        b = self.b
        self.assertEqual((b.box.x0, b.box.x1, b.box.z0, b.box.z1, b.box.height), (22, 89, 22, 89, 7))
        names = [v.name for v in b.world.blocks.values()]
        self.assertEqual(names.count('deepslate_brick_stairs'), 16)   # a buttress under each lantern post
        self.assertEqual(names.count('lantern'), 18 + 7 * 4)          # the curtain's and the towers' corners
        self.assertEqual(len(b.tower_cells), 7)
        self.assertEqual(sorted({x for x, _ in b.gap.cells}), list(range(58, 70)))

    def test_a_section_through_a_lantern_post(self):
        w = self.b.world                                 # design x 44 (world X 2660), the front
        col = {y: w.get(44, y, 21).name for y in range(0, 12) if w.get(44, y, 21)}
        self.assertEqual(col[0], 'cobblestone')
        self.assertEqual([col[y] for y in (2, 6)], ['polished_diorite', 'polished_diorite'])   # quoin, join
        self.assertEqual([col[y] for y in (7, 8, 9, 10, 11)],
                         ['deepslate_bricks', 'deepslate_bricks', 'deepslate_brick_wall', 'deepslate_brick_wall',
                          'lantern'])
        self.assertEqual(w.get(44, 1, 20).name, 'deepslate_brick_stairs')
        self.assertEqual(w.get(44, 1, 22).name, 'polished_diorite')   # the band over the foot


if __name__ == '__main__':
    unittest.main()
