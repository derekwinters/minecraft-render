"""Farmhouse (a NEW DESIGN, no old builder): contract, plot fit, the basement store (sorter
cells, seed and tool store, compost bay, feed), stairs and no ladders, chunk-aligned export,
and that the v10 ward is untouched."""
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
from castlekit import Canvas, Ward, specs        # noqa: E402
from castlekit import parts as P                 # noqa: E402


class TestFarmhouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = Ward('farmhouse_plot')
        cls.w, cls.own, cls.infos, cls.blds = cls.wd.build(ids=['farmhouse'], pads=True)
        cls.info = cls.infos['farmhouse']
        cls.m = cls.blds['farmhouse'].m
        cls.bm = cls.m['basement']
        cls.B = cls.info['local']['basement']
        mx0, _, mz0, _ = cls.wd.module_box('farmhouse')
        cls.c = Canvas(cls.w, (mx0, cls.wd.g, mz0), 0, cls.blds['farmhouse'].roles)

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

    def test_sorter_cells_in_the_basement(self):
        B, pi = self.B, self.bm['partition_iz']
        self.assertEqual(B, -6)
        for c in self.info['cells']:
            self.assertEqual(len(c['chests']), 7)
            self.assertEqual(self.cell(c['copper'], B, pi), 'copper_chest')
            self.assertEqual(self.cell(c['copper'], B + 1, pi), 'glass')
            self.assertEqual(self.cell(c['door'], B, pi), 'iron_door')
            self.assertEqual(self.cell(c['golem'][0], B, c['golem'][1]), 'copper_golem')
            for ix, iz, face, item in c['chests']:
                self.assertEqual(self.cell(ix, B, iz), 'chest')
                self.assertEqual(self.cell(ix, B + 1, iz), 'item_frame')   # label, nothing solid on the chest
                self.assertIsNone(self.cell(ix, B + 2, iz))
            # the hall-side access cells of the copper chest and the door stay free
            for ix in (c['copper'], c['door']):
                self.assertIsNone(self.cell(ix, B, pi + 1))
        # the cells are closed: the 2-thick wall, and the stair flight walls the east cell at row 3
        for ix in self.bm['cell_wall']:
            for iz in range(pi):
                for y in range(B, B + 4):
                    self.assertIsNotNone(self.cell(ix, y, iz))
        sx = self.m['stairs']['ix']
        for y in range(B, B + 4):
            self.assertIsNotNone(self.cell(sx, y, 3))

    def test_storage_only_in_the_basement(self):
        # every container is below the ground floor; above it only beds, furniture and decoration
        loc = self.info['local']
        mx0, _, mz0, _ = self.wd.module_box('farmhouse')
        store = {'chest', 'barrel', 'copper_chest', 'hopper', 'composter', 'hay_block', 'trapped_chest'}
        above = [(p, b.name) for p, b in self.w.blocks.items() if p in self.own['farmhouse']
                 and b.name in store and p[1] >= self.wd.g]
        self.assertEqual(above, [])
        below = [b.name for p, b in self.w.blocks.items() if p in self.own['farmhouse']
                 and b.name in store and p[1] < self.wd.g]
        self.assertEqual(below.count('chest'), 14 + 2 + 1 + 1)      # 2 cells x 7, seeds, tools, bone meal
        self.assertEqual(below.count('copper_chest'), 2)
        self.assertEqual(below.count('barrel'), 2 + 3 + 2)          # seed, feed, compost surplus
        st = self.bm['store']
        for ix, iz, face, item in st['chests'] + [st['tool_chest']]:
            self.assertEqual(self.cell(ix, self.B, iz), 'chest')
            self.assertEqual(self.cell(ix, self.B + 1, iz), 'item_frame')
        for ix, iz, wall, items in st['racks']:
            for y in (2, 3):
                self.assertEqual(self.cell(ix, self.B + y, iz), 'item_frame')
        self.assertEqual(len(self.info['store']), 5 + 3)
        self.assertLess(loc['basement'], 0)

    def test_no_ladders_and_the_stairs_connect(self):
        names = {b.name for p, b in self.w.blocks.items() if p in self.own['farmhouse']}
        self.assertNotIn('ladder', names)
        loc = self.info['local']
        # cellar flight: basement -> ground floor; upper flight: ground floor -> upper floor
        self.assertEqual(P.check_stair(self.c, loc['down'], '-z', headroom=3), 6)
        self.assertEqual(P.check_stair(self.c, loc['up'], '-z', headroom=3), 6)
        self.assertEqual(loc['down'][0][1], loc['basement'])
        self.assertEqual(loc['down'][-1][1] + 1, 0)                # top tread flush with the ground floor
        self.assertEqual(loc['up'][-1][1] + 1, loc['f1'])          # top tread flush with the upper floor
        for (x, y, z) in loc['down']:
            self.assertEqual(self.c.get(x, y, z).name, 'polished_diorite_stairs')   # the vault's stairs

    def test_ground_floor_is_living_space(self):
        g = self.m['ground']
        self.assertEqual(self.cell(0, 0, self.m['hearth_iz']), 'campfire')
        for ix, iz in g['table']['top']:
            self.assertEqual(self.cell(ix, 0, iz), 'spruce_slab')
        for ix, iz, f in g['table']['benches'] + g['chairs']:
            self.assertEqual(self.cell(ix, 0, iz), 'spruce_stairs')
        self.assertEqual(self.cell(*g['crafting'][:1], 0, g['crafting'][1]), 'crafting_table')
        self.assertIsNone(self.cell(self.m['door_ix'], 0, 0))
        self.assertIsNone(self.cell(self.m['stairs']['ix'], 0, self.m['farm_door_iz']))

    def test_three_beds_and_closed_loft(self):
        beds = self.m['upper']['beds']
        self.assertEqual(len(beds), 3)
        f1, loft = self.info['local']['f1'], self.info['local']['loft']
        for ix, iz, blk in beds:
            self.assertEqual(self.cell(ix, f1, iz), blk)
            self.assertEqual(self.cell(ix, f1, iz + 1), blk)
        chimney = {(0, iz) for iz in self.m['chimney_iz']}
        self.assertTrue(all(self.cell(ix, loft, iz) is None for ix in range(10) for iz in range(10)
                            if (ix, iz) not in chimney))

    def test_compost_bay(self):
        cp = self.bm['compost']
        bx, bz = cp['bone_chest']
        for cx in cp['columns']:
            self.assertEqual([self.cell(cx, self.B + y, bz) for y in (3, 2, 1, 0)],
                             ['barrel', 'hopper', 'composter', 'hopper'])
        self.assertEqual(self.cell(bx, self.B, bz), 'chest')

    def test_placement_is_module_frame(self):
        # standalone plot module, not in ward 1 (USER Dec 2026): no world site set, X/Z from the plot corner
        wd = FE.with_chunk(None)
        self.assertEqual(tuple(wd.world()['chunk']), (0, 0))
        self.assertEqual(wd.xz(0, 0), (0, 0))
        self.assertEqual(wd.xz(15, 15), (15, 15))
        self.assertEqual(wd.dy(), 84)

    def test_chunk_option_is_chunk_aligned(self):
        wd = FE.with_chunk((3, -2))                       # any chunk, for a world site
        self.assertEqual(wd.xz(0, 0), (3 * 16, -2 * 16))
        self.assertEqual(wd.xz(15, 15), (3 * 16 + 15, -2 * 16 + 15))

    def test_export_set_and_footprint(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, info, b, wd = FE.export_all(d)
            self.assertTrue({'farmhouse.litematic', 'farmhouse.nbt', 'farmhouse_viewer.html',
                             'farmhouse.obj', 'farmhouse_placement.txt', 'README.md'} <= set(os.listdir(d)))
            m = res['model']
            self.assertEqual(m.min, (0, 85, 0))                  # module frame; the basement slab is the lowest row
            self.assertLessEqual(m.max[0] - m.min[0], 15)
            self.assertLessEqual(m.max[2] - m.min[2], 15)
            self.assertEqual(set(k.split(' ')[0] for k in m.unmapped), {'copper_golem', 'item_frame', 'armor_stand'})
            self.assertEqual(m.unmapped['copper_golem (an entity, place it by hand)'], 2)
            self.assertEqual(m.unmapped['item_frame (an entity, place it by hand)'], 35)
            # playwright-free viewer check: one balanced script, valid embedded data, same block count
            import json
            import re
            with open(os.path.join(d, 'farmhouse_viewer.html')) as fh:
                h = fh.read()
            self.assertEqual((h.count('<script'), h.count('</script>')), (1, 1))
            data = json.loads(re.search(r'const D = (\{.*?\});\n', h, re.S).group(1))
            self.assertEqual(data['total'], len(m.states))
            self.assertEqual(len(data['blocks']), 4 * (len(m.states) + len(m.extras)))  # entities and decor drawn too
            self.assertTrue(all(0 <= data['blocks'][i + 3] < len(data['palette'])
                                for i in range(0, len(data['blocks']), 4)))
            with open(os.path.join(d, 'README.md')) as fh:
                rd = fh.read()
            self.assertIn('plot corner X, pad Y - 7', rd)
            self.assertNotIn('169, -11', rd)
            r2 = FE.export_all(os.path.join(d, 'b'), (3, -2))[0]['model']
            self.assertEqual(r2.min, (3 * 16, 85, -32))

    def test_deterministic(self):
        w2 = Ward('farmhouse_plot').build(ids=['farmhouse'], pads=True)[0]
        self.assertEqual({p: (b.name, b.props) for p, b in self.w.blocks.items()},
                         {p: (b.name, b.props) for p, b in w2.blocks.items()})

    def test_ward_untouched(self):
        v10 = specs.load(specs.WARD_DIR, 'v10_ward')[0]
        self.assertNotIn('farmhouse', [p['spec'] for p in v10['buildings']])


if __name__ == '__main__':
    unittest.main()
