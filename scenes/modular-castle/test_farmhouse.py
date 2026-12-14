"""Farmhouse (a NEW DESIGN, no old builder): contract, plot fit, sorter cells, compost bay,
chunk-aligned export, and that the v10 ward is untouched."""
import contextlib
import io
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import farmhouse_export as FE                    # noqa: E402
from castlekit import Ward, specs                # noqa: E402


class TestFarmhouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = Ward('farmhouse_plot')
        cls.w, cls.own, cls.infos, cls.blds = cls.wd.build(ids=['farmhouse'], pads=True)
        cls.info = cls.infos['farmhouse']
        cls.m = cls.blds['farmhouse'].m

    def name(self, x, y, z):
        b = self.w.blocks.get((x, self.wd.g + y, z))
        return b.name if b else None

    def cell(self, ix, y, iz):
        x0, _, z0, _ = self.info['local']['box']
        return self.name(x0 + 1 + ix, y, z0 + 1 + iz)

    def test_fits_plot_and_is_front_minus_z(self):
        ux0, ux1, uz0, uz1 = self.wd.usable_box('farmhouse')
        self.assertEqual((ux0, ux1), (2, 13))
        self.assertTrue(all(ux0 <= x <= ux1 and uz0 <= z <= uz1 for x, _, z in self.own['farmhouse']))
        self.assertEqual(self.info['trimmed'], 0)
        x0, x1, z0, z1 = self.info['local']['box']
        self.assertEqual((x1 - x0 + 1, z1 - z0 + 1), (12, 12))
        d = self.w.blocks[(x0 + 1 + self.m['door_ix'], self.wd.g, z0)]
        self.assertTrue(d.name.endswith('_door') and d.props['facing'] == '-z')
        self.assertEqual(self.info['local']['top'] + 1, 12)          # two storeys

    def test_sorter_cells(self):
        for c in self.info['cells']:
            self.assertEqual(len(c['chests']), 7)
            self.assertEqual(self.m['partition_iz'], 4)
            self.assertEqual(self.cell(c['copper'], 0, self.m['partition_iz']), 'copper_chest')
            self.assertEqual(self.cell(c['copper'], 1, self.m['partition_iz']), 'glass')
            self.assertEqual(self.cell(c['door'], 0, self.m['partition_iz']), 'iron_door')
            self.assertEqual(self.cell(*(c['golem'][0], 0, c['golem'][1])), 'copper_golem')
            for ix, iz, face, item in c['chests']:
                self.assertEqual(self.cell(ix, 0, iz), 'chest')
                self.assertIn(self.cell(ix, 1, iz), ('item_frame',))      # label, nothing solid on the chest
                self.assertIsNone(self.cell(ix, 2, iz))
        # the partition and the 2-thick wall close the cells: no air column through them
        for ix in self.m['cell_wall']:
            for iz in range(self.m['partition_iz'], 10):   # cells are 4 x 5 inside
                self.assertIsNotNone(self.cell(ix, 0, iz))
                self.assertIsNotNone(self.cell(ix, 3, iz))
        # no opening in the back wall behind the cells
        x0, x1, z0, z1 = self.info['local']['box']
        self.assertTrue(all(self.name(x, y, z1) not in (None, 'glass_pane') for x in range(x0, x1 + 1)
                            for y in range(0, 4)))

    def test_seed_and_tool_store(self):
        st = self.m['store']
        for ix, iz, face, item in st['chests'] + [st['tool_chest']]:
            self.assertEqual(self.cell(ix, 0, iz), 'chest')
            self.assertEqual(self.cell(ix, 1, iz), 'item_frame')
        for ix, iz, item in st['barrels']:
            self.assertEqual(self.cell(ix, 0, iz), 'barrel')
            self.assertEqual(self.cell(ix, 1, iz), 'item_frame')
        racks = 0
        for ix, iz, wall, items in st['racks']:
            for y in (2, 3):
                self.assertEqual(self.cell(ix, y, iz), 'item_frame')
                racks += 1
        self.assertEqual(racks, 8)
        # the walk paths stay free: access cells of the copper chests and the iron doors
        for c in self.info['cells']:
            for ix in (c['copper'], c['door']):
                self.assertIsNone(self.cell(ix, 0, self.m['partition_iz'] - 1))
        self.assertIsNone(self.cell(self.m['door_ix'], 0, 0))
        self.assertEqual(len(self.info['store']), 5)

    def test_three_beds_and_feed_loft(self):
        beds = self.m['upper']['beds']
        self.assertEqual(len(beds), 3)
        for ix, iz, blk in beds:
            self.assertEqual(self.cell(ix, self.info['local']['f1'], iz), blk)
            self.assertEqual(self.cell(ix, self.info['local']['f1'], iz + 1), blk)
        self.assertEqual(self.cell(*self.m['upper']['guest_chest'][:1], self.info['local']['f1'], self.m['upper']['guest_chest'][1]), 'chest')
        # the feed store moved to the loft: no hay on the upper floor, labelled barrels in the loft
        f1, loft = self.info['local']['f1'], self.info['local']['loft']
        self.assertTrue(all(self.cell(ix, f1, iz) != 'hay_block' for ix in range(10) for iz in range(10)))
        for ix, iz, item in self.m['loft']['barrels']:
            self.assertEqual(self.cell(ix, loft, iz), 'barrel')
            self.assertEqual(self.cell(ix, loft + 1, iz), 'item_frame')

    def test_compost_bay(self):
        cp = self.m['compost']
        for cx in cp['columns']:
            self.assertEqual([self.cell(cx, y, 0) for y in (3, 2, 1, 0)],
                             ['barrel', 'hopper', 'composter', 'hopper'])
        self.assertEqual(self.cell(cp['bone_chest'], 0, 0), 'chest')

    def test_world_placement_chunk_aligned(self):
        wd = FE.with_chunk((169, -11))
        self.assertEqual(wd.xz(0, 0), (169 * 16, -11 * 16))
        self.assertEqual(wd.xz(15, 15), (169 * 16 + 15, -11 * 16 + 15))
        self.assertEqual(wd.dy(), 84)

    def test_export_set_and_footprint(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, info, b, wd = FE.export_all(d)
            self.assertTrue({'farmhouse.litematic', 'farmhouse.nbt', 'farmhouse_viewer.html',
                             'farmhouse.obj', 'farmhouse_placement.txt', 'README.md'} <= set(os.listdir(d)))
            m = res['model']
            self.assertEqual(m.min, (2704, 92, -176))
            self.assertLessEqual(m.max[0] - m.min[0], 15)
            self.assertLessEqual(m.max[2] - m.min[2], 15)
            self.assertEqual(set(k.split(' ')[0] for k in m.unmapped), {'copper_golem', 'item_frame'})
            self.assertEqual(m.unmapped['copper_golem (an entity, place it by hand)'], 2)
            self.assertEqual(m.unmapped['item_frame (an entity, place it by hand)'], 34)
            # playwright-free viewer check: one balanced script, valid embedded data, same block count
            import json
            import re
            with open(os.path.join(d, 'farmhouse_viewer.html')) as fh:
                h = fh.read()
            self.assertEqual((h.count('<script'), h.count('</script>')), (1, 1))
            data = json.loads(re.search(r'const D = (\{.*?\});\n', h, re.S).group(1))
            self.assertEqual(data['total'], len(m.states))
            self.assertEqual(len(data['blocks']), 4 * len(m.states))
            self.assertTrue(all(0 <= data['blocks'][i + 3] < len(data['palette'])
                                for i in range(0, len(data['blocks']), 4)))
            r2 = FE.export_all(os.path.join(d, 'b'), (167, -10))[0]['model']
            self.assertEqual(r2.min, (167 * 16, 92, -160))

    def test_deterministic(self):
        w2 = Ward('farmhouse_plot').build(ids=['farmhouse'], pads=True)[0]
        self.assertEqual({p: (b.name, b.props) for p, b in self.w.blocks.items()},
                         {p: (b.name, b.props) for p, b in w2.blocks.items()})

    def test_ward_untouched(self):
        v10 = specs.load(specs.WARD_DIR, 'v10_ward')[0]
        self.assertNotIn('farmhouse', [p['spec'] for p in v10['buildings']])


if __name__ == '__main__':
    unittest.main()
