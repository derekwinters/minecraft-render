"""Farmhouse concepts A and B (ranches) and C (story-and-a-half), PROPOSALS beside the
current farmhouse: plot fit, the ranches' single main level and C's upper floor and
inside stair, all storage in the basement, the stairs (no ladders), three beds,
kitchen and hearth, the chunk-aligned export, and that the current farmhouse and the
ward are untouched. Mirrors scenes/modular-castle/test_farmhouse.py.

    python -m unittest scenes/modular-castle/farmhouse_ranch/test_ranch.py
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ranch_kit as K                            # noqa: E402
import concept_a                                 # noqa: E402
import concept_b                                 # noqa: E402
import concept_c                                 # noqa: E402
import ranch_export as RE                        # noqa: E402
from castlekit import parts as P, specs         # noqa: E402

KITCHEN = {'crafting_table', 'smoker', 'furnace', 'cauldron'}
BEDS = {'red_bed', 'blue_bed'}


class _Concept:
    MOD = None

    @classmethod
    def setUpClass(cls):
        cls.w, cls.wd, cls.c, cls.info, cls.mine = K.assemble(cls.MOD.build)
        cls.g = cls.wd.g
        cls.house = cls.info['house']

    def local(self, pos):
        return pos[0], pos[1] - self.g, pos[2]                 # plot frame (gx = gz = 0)

    def blocks(self):
        return [(self.local(p), self.w.blocks[p]) for p in self.house if p in self.w.blocks]

    def test_fits_the_plot(self):
        u0, u1 = K.USABLE
        self.assertEqual(self.wd.module_box(K.BID), (0, 15, 0, 15))
        for (x, y, z), b in self.blocks():
            self.assertTrue(0 <= x <= 15 and 0 <= z <= 15, (x, y, z))
            if not (u0 <= x <= u1 and u0 <= z <= u1):          # over the lane: eaves only
                self.assertGreaterEqual(y, K.OVERHEAD, ((x, y, z), b.name))

    def test_three_beds(self):
        heads = [p for p, b in self.blocks() if b.name in BEDS and b.props.get('part') == 'head']
        feet = [p for p, b in self.blocks() if b.name in BEDS and b.props.get('part') == 'foot']
        self.assertEqual((len(heads), len(feet)), (3, 3))
        self.assertEqual(len(self.info['beds']), 3)

    def test_kitchen_hearth_living(self):
        main = {b.name for p, b in self.blocks() if p[1] == K.FLOOR}
        self.assertTrue(KITCHEN <= main, KITCHEN - main)
        hx, hz = self.info['hearth']
        self.assertEqual(self.c.get(hx, K.FLOOR, hz).name, 'campfire')
        self.assertIsNone(self.c.get(hx, K.FLOOR + 1, hz))      # the fireplace opening
        seats = [p for p, b in self.blocks() if p[1] == K.FLOOR and b.name.endswith('_stairs')
                 and p not in [t for t in self.info['treads']]]
        self.assertGreaterEqual(len(seats), 3)                  # chairs and benches
        self.assertIn('red_carpet', main)

    def test_storage_only_in_the_basement(self):
        above = [(p, b.name) for p, b in self.blocks() if b.name in K.STORE_BLOCKS and p[1] >= 0]
        self.assertEqual(above, [])
        below = [b.name for p, b in self.blocks() if b.name in K.STORE_BLOCKS and p[1] < 0]
        self.assertEqual(below.count('chest'), 14 + 2 + 1 + 1)  # 2 cells x 7, seeds, tools, bone meal
        self.assertEqual(below.count('copper_chest'), 2)
        self.assertEqual(below.count('barrel'), 2 + 2 + 2)      # seed, feed, compost surplus
        self.assertEqual(below.count('composter'), 2)
        golems = [p for p, b in self.blocks() if b.name == 'copper_golem']
        self.assertEqual(len(golems), 2)
        self.assertTrue(all(p[1] == K.B for p in golems))

    def test_sorter_cells_closed(self):
        X, Z = self.info['cellar']['X'], self.info['cellar']['Z']
        pi = K.PARTITION_IZ
        for cell in K.CELLS:
            self.assertEqual(self.c.get(X(cell['copper']), K.B, Z(pi)).name, 'copper_chest')
            self.assertEqual(self.c.get(X(cell['copper']), K.B + 1, Z(pi)).name, 'glass')
            self.assertEqual(self.c.get(X(cell['door']), K.B, Z(pi)).name, 'iron_door')
            for ix in (cell['copper'], cell['door']):             # hall-side access free
                self.assertIsNone(self.c.get(X(ix), K.B, Z(pi - 1)))
            for ix, iz, face, item in cell['chests']:
                self.assertEqual(self.c.get(X(ix), K.B, Z(iz)).name, 'chest')
                self.assertEqual(self.c.get(X(ix), K.B + 1, Z(iz)).name, 'item_frame')
        # the animal cell is walled from the stair flight: solid at least 2 rows up beside it
        for iz in range(pi + 1, 8):
            for y in (K.B, K.B + 1, K.B + 2):
                self.assertIsNotNone(self.c.get(K.STAIR_X, y, Z(iz)))

    def test_no_ladders_and_the_stair_connects(self):
        names = {b.name for _, b in self.blocks()}
        self.assertNotIn('ladder', names)
        tr = self.info['treads']
        self.assertEqual(P.check_stair(self.c, tr, '+z', headroom=K.HEADROOM), 6)
        self.assertEqual(tr[0][1], K.B)                         # foot on the basement floor
        self.assertEqual(tr[-1][1] + 1, K.FLOOR)                # top tread flush with the main floor
        lx, lz = self.info['landing']
        self.assertIsNotNone(self.c.get(lx, 0, lz))             # landing has a floor
        # the open well is railed on its west side
        walk, holes = self.info['well']
        for x, z in set(walk) | set(holes):
            self.assertTrue(self.c.get(x - 1, K.FLOOR, z).name.endswith('_fence'))

    def test_doors_and_porch(self):
        dx, dz = self.info['front_door']
        self.assertTrue(self.c.get(dx, K.FLOOR, dz).name.endswith('_door'))
        self.assertEqual(self.c.get(dx, K.FLOOR, dz).props['facing'], '-z')

    def test_no_stone_heavy_palette(self):
        names = {b.name for _, b in self.blocks()}
        heavy = {n for n in names if any(s in n for s in ('deepslate', 'slate', 'stone_brick',
                                                          'cobble', 'blackstone'))}
        self.assertLessEqual(heavy, {K.BUTTON})                 # only the cell buttons

    def test_export(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, info, wd, mine, out = RE.export_concept(self.KEY, d)
            stem = f'farmhouse_ranch_{self.KEY}'
            self.assertTrue({f'{stem}.litematic', f'{stem}.nbt', f'{stem}_viewer.html',
                             f'{stem}.obj', f'{stem}.mtl', f'{stem}_placement.txt',
                             'README.md'} <= set(os.listdir(out)))
            m = res['model']
            self.assertEqual(m.min, (169 * 16, 93 + K.B - 2, -11 * 16))
            self.assertEqual((m.max[0] - m.min[0], m.max[2] - m.min[2]), (15, 15))
            ents = sum(m.unmapped.values())
            self.assertEqual(len(m.states) + ents, len(mine))
            self.assertEqual(set(k.split(' ')[0] for k in m.unmapped),
                             {'copper_golem', 'item_frame', 'armor_stand'})
            with open(os.path.join(out, f'{stem}_viewer.html')) as fh:
                h = fh.read()
            data = json.loads(re.search(r'const D = (\{.*?\});\n', h, re.S).group(1))
            self.assertEqual(data['total'], len(m.states))
            r2 = RE.export_concept(self.KEY, os.path.join(d, 'b'), (167, -10))[0]['model']
            self.assertEqual(r2.min, (167 * 16, 93 + K.B - 2, -160))

    def test_deterministic(self):
        w2 = K.assemble(self.MOD.build)[0]
        self.assertEqual({p: (b.name, b.props) for p, b in self.w.blocks.items()},
                         {p: (b.name, b.props) for p, b in w2.blocks.items()})


class _Ranch:
    def test_single_main_level(self):
        beds = [(p, b) for p, b in self.blocks() if b.name in BEDS]
        self.assertTrue(all(p[1] == K.FLOOR for p, _ in beds))
        self.assertLessEqual(self.info['ridge'] - 1, 8)          # ridge at most Y 101
        # no floor above the main level: nothing walkable stacked over the ceiling
        self.assertFalse([p for p, b in self.blocks() if b.name in BEDS | KITCHEN and p[1] > K.FLOOR])


class TestConceptA(_Concept, _Ranch, unittest.TestCase):
    MOD = concept_a
    KEY = 'a'

    def test_full_length_porch(self):
        qx0, qx1, qz0, qz1 = concept_a.PORCH
        self.assertEqual(qx1 - qx0 + 1, 12)
        for x in range(qx0, qx1 + 1):
            for z in range(qz0, qz1 + 1):
                self.assertEqual(self.c.get(x, 0, z).name, concept_a.M['deck'])
        for x, z in self.info['posts']:
            self.assertEqual(self.c.get(x, K.FLOOR, z).name, concept_a.M['porch_post'])
        sx0, sx1, sz = concept_a.STEPS
        self.assertTrue(all(self.c.get(x, 0, sz).name.endswith('_stairs') for x in range(sx0, sx1 + 1)))


class TestConceptB(_Concept, _Ranch, unittest.TestCase):
    MOD = concept_b
    KEY = 'b'

    def test_l_plan_round_a_courtyard(self):
        cx0, cx1, cz0, cz1 = concept_b.COURT
        for x in range(cx0, cx1 + 1):                          # open to the sky over the yard
            for z in range(cz0, cz1 + 1):
                self.assertTrue(all(self.c.get(x, y, z) is None for y in range(2, 12)))
        self.assertNotIn((10, 3), self.info['cells'])
        self.assertIn((3, 3), self.info['cells'])               # the wing reaches the front
        vx0, vx1, vz0, vz1 = concept_b.VERANDA
        self.assertEqual(self.c.get(vx0, K.FLOOR, vz0).name, concept_b.M['porch_post'])

    def test_brick_walls_not_a_brick_roof(self):
        """USER: brick structure and a different roof, not a brick roof."""
        M = concept_b.M
        self.assertEqual((M['wall'], M['gable'], M['partition']), ('bricks', 'bricks', 'bricks'))
        trim = {M['glass'], M['post'], M['door']}
        walls = [self.c.get(x, y, z).name for x, z in self.info['per'] for y in range(2, K.WALL_TOP)
                 if self.c.get(x, y, z) is not None and self.c.get(x, y, z).name not in trim]
        self.assertEqual(set(walls), {'bricks'})            # the solid wall is all brick
        for (x, z), top in self.info['tops'].items():
            if (x, z) == self.info['hearth']:                   # the chimney stack goes through
                continue
            b = self.c.get(x, top - 1, z)
            self.assertIn(b.name, {M['roof_stairs'], M['roof_block']}, ((x, top - 1, z), b.name))
        self.assertNotIn('brick', M['roof_stairs'] + M['roof_block'] + M['roof_slab'] + M['porch_roof'])
        names = {b.name for _, b in self.blocks()}
        self.assertNotIn('brick_stairs', names)
        self.assertFalse({n for n in names if 'slate' in n})


class TestConceptC(_Concept, unittest.TestCase):
    MOD = concept_c
    KEY = 'c'

    def test_story_and_a_half(self):
        U = concept_c.UP
        beds = [(p, b) for p, b in self.blocks() if b.name in BEDS]
        self.assertTrue(all(p[1] == U for p, _ in beds))           # all three beds upstairs
        self.assertGreaterEqual(U - K.FLOOR, 4 + 2)                 # 4 clear rows + a 2-thick floor
        x0, x1, z0, z1 = concept_c.MAIN
        for x in range(x0 + 1, x1):                                  # upper floor over the main block
            for z in range(z0 + 1, z1):
                if (x, z) not in [(t[0], t[2]) for t in self.info['up_treads']]:
                    self.assertIsNotNone(self.c.get(x, U - 1, z), (x, z))
        # the ell is one storey: nothing above its roof
        ex0, ex1, ez0, ez1 = concept_c.ELL
        self.assertLessEqual(max(t for (x, z), t in self.info['tops'].items() if x > ex0), 9)
        self.assertGreater(self.info['ridge'] - 1, 9)               # the main roof rises well above
        self.assertTrue(KITCHEN <= {b.name for p, b in self.blocks() if p[1] == K.FLOOR})

    def test_inside_stair(self):
        ut = self.info['up_treads']
        self.assertEqual(P.check_stair(self.c, ut, '+x', headroom=K.HEADROOM,
                                       landings=(None, (ut[0][0], ut[0][2] - 1))), 6)
        self.assertEqual(ut[0][1], K.FLOOR)
        self.assertEqual(ut[-1][1] + 1, concept_c.UP)
        lx, lz = self.info['up_landing']
        U = concept_c.UP
        self.assertIsNotNone(self.c.get(lx, U - 1, lz))
        for dz in (-1, 1):                                          # a door to each bedroom
            self.assertTrue(self.c.get(lx, U, lz + dz).name.endswith('_door'))
        for wz in concept_c.BEDROOM_WALLS:                          # the flight is boxed in
            for x, y, z in ut[1:]:
                self.assertIsNotNone(self.c.get(x, U, wz))

    def test_porch(self):
        qx0, qx1, qz0, qz1 = concept_c.PORCH
        s0, s1 = concept_c.STEPS
        for x in range(qx0, qx1 + 1):
            for z in range(qz0, qz1 + 1):
                b = self.c.get(x, 0, z).name
                self.assertEqual(b, concept_c.M['steps' if z == qz0 and s0 <= x <= s1 else 'deck'])
        for x, z in self.info['posts']:
            self.assertEqual(self.c.get(x, K.FLOOR, z).name, concept_c.M['porch_post'])
        for x in range(qx0, qx1 + 1):                               # roofed over
            self.assertTrue(any(self.c.get(x, y, qz0) for y in range(K.FLOOR + 3, 8)))

    def test_materials_distinct(self):
        names = {b.name for _, b in self.blocks()}
        for m in ('birch', 'spruce', 'brick', 'acacia', 'mud', 'slate', 'cobble'):
            self.assertFalse({n for n in names if m in n}, m)
        self.assertEqual(concept_c.M['wall'], 'calcite')
        self.assertTrue(concept_c.M['roof_stairs'].startswith('cherry'))


class TestUntouched(unittest.TestCase):
    def test_current_farmhouse_and_ward(self):
        v10 = specs.load(specs.WARD_DIR, 'v10_ward')[0]
        self.assertNotIn('farmhouse', [p['spec'] for p in v10['buildings']])
        self.assertEqual(specs.load(specs.BUILDING_DIR, 'farmhouse')[0]['form'], 'farmhouse_keeper')

    def test_concepts_differ(self):
        a = K.assemble(concept_a.build)[3]
        b = K.assemble(concept_b.build)[3]
        self.assertNotEqual(a['cells'], b['cells'])
        self.assertNotEqual(set(a['M'].values()) & {'birch_planks'}, set(b['M'].values()) & {'birch_planks'})
        c = K.assemble(concept_c.build)[3]
        self.assertNotEqual(c['cells'], a['cells'])
        self.assertNotEqual(c['cells'], b['cells'])
        roofs = {a['M']['roof_slab'], b['M']['roof_stairs'], c['M']['roof_stairs']}
        self.assertEqual(len(roofs), 3)


if __name__ == '__main__':
    unittest.main()
