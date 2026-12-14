"""The two approved kit cottages (cottage_kit.py): the spruce original and the white pale-oak
farmhouse, with their interiors and basement. Plot fit and the lanes, no ladders, both
stairs, three beds upstairs, kitchen and hearth on the main level, storage only in the
basement (the full program), no slate, deepslate or cobble, the approved exterior block for
block (and the original's oak porch posts), and the export. Mirrors test_ranch.py.

    python -m unittest scenes/modular-castle/farmhouse_ranch/test_cottage.py
"""
import contextlib
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cottage_kit as CK                         # noqa: E402
import cottage_export as CE                      # noqa: E402
import cottage_palettes as CP                    # noqa: E402
import exterior_kit as X                         # noqa: E402
import exterior_studies as S                     # noqa: E402
import ranch_kit as K                            # noqa: E402
from castlekit import parts as P                 # noqa: E402

KITCHEN = {'crafting_table', 'smoker', 'furnace', 'cauldron'}
HEAVY = ('slate', 'deepslate', 'cobble')

# The approved exteriors (Derek, Dec 2026), as palettes: the original with its oak porch posts
# (the one change he asked for) and the white farmhouse in pale oak.
APPROVED = {
    'base': dict(S.D1_PALETTE),
    'a': dict(S.D1_PALETTE, walls='pale_oak_planks', battens='stripped_pale_oak_log',
              trim='stripped_pale_oak_log', plinth='bricks',
              roof=('dark_oak_stairs', 'dark_oak_planks', 'dark_oak_slab'),
              porch_roof='dark_oak_stairs', porch_deck='spruce_planks', posts='pale_oak_fence',
              railings='pale_oak_fence', steps='spruce_stairs',
              shutters='oxidized_copper_trapdoor', door='dark_oak_door',
              window_frame='pale_oak_slab', chimney='bricks'),
}
ORIGINAL = dict(walls='spruce_planks', battens='stripped_spruce_log', plinth='mud_bricks',
                trim='stripped_spruce_log',
                roof=('dark_oak_stairs', 'dark_oak_planks', 'dark_oak_slab'),
                porch_roof='dark_oak_stairs', porch_deck='birch_planks', posts='oak_fence',
                railings='oak_fence', steps='oak_stairs', shutters='oak_trapdoor',
                door='dark_oak_door', window_frame='oak_slab', chimney='bricks',
                chimney_cap='dark_oak_trapdoor', glass='glass_pane', floor='oak_planks')


def digest(blocks):
    """A stable digest of an exterior: positions, block ids and properties."""
    h = hashlib.sha256()
    for p in sorted(blocks):
        b = blocks[p]
        h.update(repr((p, b.name, sorted(b.props.items()))).encode())
    return h.hexdigest()[:16]


class _Cottage:
    KEY = None

    @classmethod
    def setUpClass(cls):
        cls.w, cls.wd, cls.c, cls.info, cls.mine = CK.assemble(cls.KEY)
        cls.g = cls.wd.g
        cls.shell = X.assemble(CK.shell_builder(cls.KEY))

    def local(self, pos):
        return pos[0], pos[1] - self.g, pos[2]

    def blocks(self):
        return [(self.local(p), self.w.blocks[p]) for p in self.mine if p in self.w.blocks]

    def names(self):
        return {b.name for _, b in self.blocks()}

    # ---------------------------------------------------------------- plot
    def test_fits_the_plot_and_the_lanes_stay_clear(self):
        u0, u1 = K.USABLE
        self.assertEqual(self.wd.module_box(K.BID), (0, 15, 0, 15))
        for (x, y, z), b in self.blocks():
            self.assertTrue(0 <= x <= 15 and 0 <= z <= 15, (x, y, z))
            if not (u0 <= x <= u1 and u0 <= z <= u1):          # lane: only the ground and eaves
                self.assertTrue(y == -1 or y >= K.OVERHEAD, ((x, y, z), b.name))
        below = [(x, z) for (x, y, z), _ in self.blocks() if y <= -2]
        self.assertTrue(all(u0 <= x <= u1 and u0 <= z <= u1 for x, z in below))
        x0, x1, z0, z1 = CK.CELLAR
        self.assertTrue(all(x0 <= x <= x1 and z0 <= z <= z1 for x, z in below))

    def test_grass_ring_kept(self):
        """The yard's ground (y -1) round the house is still grass over the cellar."""
        x0, x1, z0, z1 = CK.CELLAR
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                self.assertIn(self.c.get(x, -1, z).name, ('grass_block', 'dirt_path'), (x, z))

    # ---------------------------------------------------------------- stairs
    def test_no_ladders(self):
        self.assertFalse({n for n in self.names() if 'ladder' in n or 'scaffolding' in n})

    def test_main_stair(self):
        ut = self.info['up_treads']
        self.assertEqual(P.check_stair(self.c, ut, '+x', headroom=K.HEADROOM,
                                       landings=(None, CK.UP_FOOT)), 5)
        self.assertEqual(ut[0][1], CK.F)
        self.assertEqual(ut[-1][1] + 1, CK.UP)
        lx, lz = self.info['up_landing']
        self.assertIsNotNone(self.c.get(lx, CK.UP - 1, lz))

    def test_cellar_stair(self):
        ct = self.info['treads']
        self.assertEqual(P.check_stair(self.c, ct, '+z', headroom=K.HEADROOM,
                                       landings=(CK.CELLAR_TOP_LANDING, None)), 7)
        self.assertEqual(ct[0][1], CK.B)                         # foot on the basement floor
        self.assertEqual(ct[-1][1], 0)                           # top flush with the main floor
        for x, y, z in ct[1:]:                                   # solid under every step
            for yy in range(CK.B, y):
                self.assertIsNotNone(self.c.get(x, yy, z), (x, yy, z))
        # the open well in the main floor is guarded on its open (west) side
        for x, y, z in ct:
            if y < 0 and self.c.get(x, 0, z) is None:
                w = self.c.get(x - 1, CK.F, z)
                self.assertTrue(w is not None and (w.name.endswith('_fence') or
                                                   w.name in ('bricks', 'campfire')), (x, z, w))

    def test_walking_paths_two_clear_rows(self):
        F = CK.F
        paths = ([(CK.HALL_X, z) for z in range(CK.INNER[2], CK.INNER[3] + 1)]
                 + [CK.UP_FOOT, CK.CELLAR_TOP_LANDING])
        for x, z in paths:
            for y in (F, F + 1):
                b = self.c.get(x, y, z)
                self.assertTrue(b is None or b.name.endswith('_carpet'), ((x, y, z), b))
            self.assertIsNotNone(self.c.get(x, 0, z))
        for x, z in ((CK.FRONT_DOOR[0], CK.FRONT_DOOR[1] + 1), (CK.BACK_DOOR[0], CK.BACK_DOOR[1] - 1)):
            self.assertIn((x, z), paths)                         # both doors open onto the hall
        U = CK.UP
        for x in range(CK.INNER[0], CK.INNER[1] + 1):           # the loft walkway (z 8)
            for y in (U, U + 1):
                b = self.c.get(x, y, CK.INNER[2] + 1)
                self.assertTrue(b is None or b.name.endswith('_carpet'), (x, y))
        # basement hall: front of the partition free for the doors and copper chests
        for x in range(CK.CELLAR[0] + 1, CK.CELLAR_X):
            for y in (CK.B, CK.B + 1, CK.B + 2):
                b = self.c.get(x, y, CK.PARTITION_Z - 1)
                self.assertTrue(b is None or b.name in (K.BUTTON, 'item_frame'), (x, y, b))

    # ---------------------------------------------------------------- program
    def test_three_beds_upstairs(self):
        beds = [(p, b) for p, b in self.blocks() if b.name.endswith('_bed')]
        self.assertEqual(sorted(b.props['part'] for _, b in beds), ['foot'] * 3 + ['head'] * 3)
        self.assertTrue(all(p[1] == CK.UP for p, _ in beds))
        for p, _ in beds:                                        # open over every bed (the
            self.assertIsNone(self.c.get(p[0], CK.UP + 1, p[2]))  # dormer cheeks are at y 8)

    def test_kitchen_hearth_dining_on_the_main_level(self):
        main = {b.name for p, b in self.blocks() if p[1] == CK.F}
        self.assertTrue(KITCHEN <= main, KITCHEN - main)
        hx, hz = self.info['hearth']
        self.assertEqual(self.c.get(hx, CK.F, hz).name, 'campfire')
        self.assertIsNone(self.c.get(hx, CK.F + 1, hz))
        self.assertEqual(self.c.get(hx, CK.F + 2, hz).name, self.info['palette']['chimney'])
        chairs = [p for p, b in self.blocks() if p[1] == CK.F and b.name == self.info['interior']['chair']]
        self.assertGreaterEqual(len(chairs), 3)
        self.assertIn(self.info['interior']['carpet'], main)

    def test_storage_only_in_the_basement(self):
        above = [(p, b.name) for p, b in self.blocks() if b.name in CK.STORE_BLOCKS and p[1] >= 0]
        self.assertEqual(above, [])
        below = [b.name for p, b in self.blocks() if b.name in CK.STORE_BLOCKS and p[1] < 0]
        self.assertEqual(below.count('chest'), 14 + 2 + 1 + 1)   # 2 cells x 7, seeds, tools, bone meal
        self.assertEqual(below.count('copper_chest'), 2)
        self.assertEqual(below.count('barrel'), 2 + 2 + 2)       # seed, feed, compost surplus
        self.assertEqual(below.count('composter'), 2)
        self.assertEqual(below.count('hopper'), 4)
        self.assertGreaterEqual(below.count('hay_block'), 1)
        golems = [p for p, b in self.blocks() if b.name == 'copper_golem']
        self.assertEqual(len(golems), 2)
        self.assertTrue(all(p[1] == CK.B for p in golems))

    def test_sorter_cells_closed(self):
        pz, B = CK.PARTITION_Z, CK.B
        for cell in CK.SORTER:
            self.assertEqual(self.c.get(cell['copper'], B, pz).name, 'copper_chest')
            self.assertEqual(self.c.get(cell['copper'], B + 1, pz).name, 'glass')
            self.assertEqual(self.c.get(cell['door'], B, pz).name, 'iron_door')
            self.assertEqual(abs(cell['door'] - cell['button']), 1)     # button beside the door
            self.assertEqual(self.c.get(cell['button'], B + 1, pz - 1).name, K.BUTTON)
            gx, gz = cell['golem']
            self.assertEqual(self.c.get(gx, B, gz).name, 'copper_golem')
            for x, z, f, item in cell['chests']:
                self.assertEqual(self.c.get(x, B, z).name, 'chest')
                self.assertEqual(self.c.get(x, B + 1, z).name, 'item_frame')
        # each cell closed: walls (or the flight's solid fill) all round, 4 rows up
        for x0, x1 in ((3, 5), (7, 9)):
            for y in range(B, B + 4):
                for z in range(pz + 1, CK.CELLAR[3]):
                    for xe in (x0 - 1, x1 + 1):
                        self.assertIsNotNone(self.c.get(xe, y, z), (xe, y, z))

    def test_welcoming_materials(self):
        heavy = {n for n in self.names() if any(s in n for s in HEAVY)}
        self.assertEqual(heavy, set())
        self.assertNotIn('stone_bricks', self.names())

    # ---------------------------------------------------------------- the approved exterior
    def test_palette_is_the_approved_one(self):
        pal = CP.OPTIONS[self.KEY][1]
        self.assertEqual(pal, APPROVED[self.KEY])
        self.assertEqual(self.info['palette'], pal)

    def test_exterior_unchanged(self):
        """Every block outside the interior zone matches the approved exterior shell."""
        sw = self.shell[0]
        zone = CK.interior_zone(self.info['tops'])
        g = self.g
        pos = {p for p in set(sw.blocks) | set(self.w.blocks) if p[1] - g >= -1}
        diff = []
        for p in pos:
            lp = self.local(p)
            if lp in zone:
                continue
            a, b = sw.blocks.get(p), self.w.blocks.get(p)
            if (a and (a.name, a.props)) != (b and (b.name, b.props)):
                diff.append((lp, a and a.name, b and b.name))
        self.assertEqual(diff, [])
        ext = {p: b for p, b in sw.blocks.items() if self.local(p) not in zone}
        self.assertEqual(digest(ext), self.EXTERIOR_DIGEST)

    def test_export(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, info, wd, mine, out = CE.export_design(self.KEY, d)
            stem = CE.stem_of(self.KEY)
            self.assertEqual({f'{stem}.litematic', f'{stem}.nbt', f'{stem}_viewer.html',
                              f'{stem}.obj', f'{stem}.mtl', f'{stem}_placement.txt',
                              'README.md'}, set(os.listdir(out)))
            m = res['model']
            self.assertEqual(m.min, (169 * 16, 93 + CK.B - 2, -11 * 16))
            self.assertEqual((m.max[0] - m.min[0], m.max[2] - m.min[2]), (15, 15))
            self.assertEqual(len(m.states) + sum(m.unmapped.values()), len(mine))
            self.assertEqual({k.split(' ')[0] for k in m.unmapped}, {'copper_golem', 'item_frame'})
            with open(os.path.join(out, f'{stem}_viewer.html')) as fh:
                h = fh.read()
            data = json.loads(re.search(r'const D = (\{.*?\});\n', h, re.S).group(1))
            self.assertEqual(data['total'], len(m.states))
            with open(os.path.join(out, 'README.md')) as fh:
                r = fh.read()
            self.assertIn('copper_golem', r)
            self.assertIn('item_frame', r)
            self.assertNotIn('http', r)

    def test_deterministic(self):
        w2 = CK.assemble(self.KEY)[0]
        self.assertEqual({p: (b.name, b.props) for p, b in self.w.blocks.items()},
                         {p: (b.name, b.props) for p, b in w2.blocks.items()})


class TestSpruceCottage(_Cottage, unittest.TestCase):
    KEY = 'base'
    EXTERIOR_DIGEST = 'ec9477764c2a1a85'     # the approved exterior (with oak porch posts)

    def test_original_oak_posts(self):
        """USER: the original's porch posts match its oak railings (the only change)."""
        pal = CP.OPTIONS['base'][1]
        for k, v in ORIGINAL.items():
            self.assertEqual(pal[k], v, k)
        self.assertEqual((pal['posts'], pal['railings']), ('oak_fence', 'oak_fence'))
        pz = S.D1_PORCH[2]
        for x in S.D1_PORCH_POSTS:
            for y in range(1, S.D1_PORCH_EAVE):
                self.assertEqual(self.c.get(x, y, pz).name, 'oak_fence')
        # against the birch-post version, only the post blocks differ
        old = X.assemble(lambda c: S.design1(c, dict(pal, posts='birch_fence')))[0]
        new = self.shell[0]
        diff = {self.local(p) for p in set(old.blocks) | set(new.blocks)
                if (old.blocks.get(p) and old.blocks[p].name) != (new.blocks.get(p) and new.blocks[p].name)}
        posts = {(x, y, pz) for x in S.D1_PORCH_POSTS for y in range(1, S.D1_PORCH_EAVE)}
        self.assertEqual(diff, posts)


class TestWhiteCottage(_Cottage, unittest.TestCase):
    KEY = 'a'
    EXTERIOR_DIGEST = '8b322295c5af7b32'     # the approved white pale-oak exterior


class TestSamePlan(unittest.TestCase):
    def test_same_plan_other_materials(self):
        a = CK.assemble('base')
        b = CK.assemble('a')
        g = a[1].g
        shape = lambda w: {p for p in w.blocks}            # noqa: E731
        self.assertEqual(shape(a[0]), shape(b[0]))          # same block positions
        self.assertNotEqual(a[3]['interior']['floor'], b[3]['interior']['floor'])
        self.assertEqual(g, b[1].g)


if __name__ == '__main__':
    unittest.main()
