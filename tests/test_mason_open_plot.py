"""The open plot in Mason (scenes/greymantle/open-plot/open_plot.mason.yaml,
the `stakes:` word) and ward 1 stamping it and the Mason enchanting tower
on their plots (wards/v10_ward.json, "mason"): the open plot builds the
castle kit's staked open plot block for block.

    python -m pytest -q tests/test_mason_open_plot.py
"""
import copy
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, KIT)

from blockrender.mason import compile_text              # noqa: E402
from blockrender.mason.reading import MasonError        # noqa: E402
from blockrender.mason.stamp import stamped             # noqa: E402
from castlekit import Ward                              # noqa: E402

FILE = os.path.join(KIT, 'open-plot', 'open_plot.mason.yaml')


def blocks(w, cells):
    return {p: (w.blocks[p].name, tuple(sorted(w.blocks[p].props.items()))) for p in cells}


class OpenPlot(unittest.TestCase):
    def test_marks_and_stakes(self):
        w, b = stamped(FILE)
        names = sorted(blk.name for blk in w.blocks.values())
        self.assertEqual(names.count('oak_fence'), 8)               # 4 stakes, 2 high
        self.assertEqual(names.count('dirt_path'), 22)              # every other block of the edge
        self.assertEqual(w.get(2, -1, 2).name, 'dirt_path')         # x + z even: a corner too
        self.assertIsNone(w.get(2, -1, 3))
        self.assertEqual(w.get(13, 1, 13).name, 'oak_fence')

    def test_the_word_needs_its_parts(self):
        with self.assertRaisesRegex(MasonError, 'stakes'):
            compile_text('site: 1x1 chunks\nstakes: 2 to 13, dirt path marks\n', 'x.mason')

    def test_block_for_block_with_the_castle_kits_open_plot_in_ward_1(self):
        wd = Ward('v10_ward')
        w, own, _, blds = wd.build(ids=['open_cr1'], pads=True)
        self.assertEqual(blds['open_cr1'].kind, 'mason')
        kd = Ward('v10_ward')
        pl = {k: v for k, v in kd.placements['open_cr1'].items() if k != 'mason'}
        kd.data = copy.deepcopy(kd.data)
        kd.data['buildings'] = [pl if p['id'] == 'open_cr1' else p for p in kd.data['buildings']]
        kd.placements['open_cr1'] = pl
        kw, kown, _, _ = kd.build(ids=['open_cr1'], pads=True)
        self.assertEqual(len(own['open_cr1']), 30)
        self.assertEqual(own['open_cr1'], kown['open_cr1'])
        self.assertEqual(blocks(w, own['open_cr1']), blocks(kw, kown['open_cr1']))


class EnchantingTowerInWard1(unittest.TestCase):
    def test_stamped_from_its_mason_file(self):
        wd = Ward('v10_ward')
        w, own, infos, blds = wd.build(ids=['enchant'], pads=True)
        self.assertEqual(blds['enchant'].kind, 'mason')
        self.assertTrue(infos['enchant']['mason'].endswith('enchant_tower.mason.yaml'))
        mine = own['enchant']
        self.assertEqual(max(y for _, y, _ in mine) - wd.g, 34)     # 35 rows to the finial: the short tower
        self.assertEqual(sum(w.blocks[p].name == 'enchanting_table' for p in mine), 1)


if __name__ == '__main__':
    unittest.main()
