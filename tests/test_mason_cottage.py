"""The farmhouse cottage (scenes/greymantle/farmhouse_ranch/cottage.mason.yaml,
the spruce finish, and cottage_white_pale_oak.variant.toml, the white pale
oak one), its sizes the exterior design's (exterior_studies D1_*), in the
plot's frame, y 0 the yard's walking level; ward 1 stamps the white finish
on plot (3, 2), its vault under the whole plot.

    python -m pytest -q tests/test_mason_cottage.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'scenes', 'greymantle', 'farmhouse_ranch')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'greymantle'))
sys.path.insert(0, KIT)

import exterior_studies as S                             # noqa: E402
from blockrender.mason import compile_file              # noqa: E402


class MasonCottage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(KIT, 'cottage.mason.yaml'))

    def test_the_yard(self):
        y = self.b.yard
        self.assertEqual((y.lane, y.lane_block, y.fence_block, y.sides), (2, 'gravel', S.D1_M['rail'], ('front',)))
        self.assertEqual(sorted(y.paths), [(x, 2) for x in S.D1_STEPS])             # design1's path at z 2
        pickets = [x for x, z in y.ring]
        self.assertEqual({z for _, z in y.ring}, {2})
        self.assertEqual(sorted(set(pickets) - {2, 13}), [3, 4, 5, 6, 9, 10, 11, 12])   # the Python pickets

    def test_the_footprint_and_porch(self):
        x, p = self.b.box, self.b.patio
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), S.D1_BODY)
        self.assertEqual((x.x0, x.x1, p.z0, x.z0 - 1), S.D1_PORCH)
        self.assertTrue(p.roofed and p.railed)
        self.assertEqual((p.roof_block, p.fence), (S.D1_M['porch_roof'], S.D1_M['porch_post']))
        self.assertEqual([x for x, _ in p.posts], [4, 7, 9, 11])     # the Python posts: 4, 6, 9, 11 (its steps are 2 wide)
        self.assertEqual(sorted({x for x, _, z in p.rails if z == p.z0}), [4, 5, 6, 7, 9, 10, 11])
        self.assertEqual(p.roof_y, (S.D1_PORCH_EAVE, S.D1_GIRT_Y))   # against the floor of the half storey

    def test_the_height_and_roof(self):
        x, r = self.b.box, self.b.roof
        self.assertEqual(x.top, S.D1_WALL_TOP)
        self.assertEqual(x.base, S.F)                    # the main floor one step above the yard
        self.assertEqual((r.style, r.ridge_along, r.pitch), ('gable', 'x', 'normal'))
        self.assertEqual(r.ridge_y, S.D1_ROOF_BASE + 3)  # 45 degrees from the eaves, as the Python roof

    def test_the_parts(self):
        b = self.b
        self.assertEqual(set(b.door.at), {'front', 'back'})
        self.assertTrue(b.chimney.back and b.chimney.right and b.chimney.inside and b.chimney.hearth)
        self.assertEqual((b.chimney.x, b.chimney.z), S.D1_CHIMNEY)       # the Python stack, through the back slope
        self.assertEqual(b.world.get(*S.D1_CHIMNEY[:1], S.F, S.D1_CHIMNEY[1]).name, 'campfire')
        self.assertEqual(b.vault.deep, 6)                                   # the vault under the whole plot
        self.assertEqual(b.world.get(6, -6, 9).name, 'copper_chest')          # the spine's copper column, fed from behind
        self.assertEqual(b.world.get(5, -6, 9).props['facing'], '+x')        # its last hopper, in the spine's core
        self.assertEqual(b.theme, 'greymantle')
        self.assertFalse(b.box.weathered)
        self.assertEqual((b.box.walls, b.door.block, b.windows.block), ('spruce_planks', 'dark_oak_door', 'glass_pane'))


    def test_the_half_storey(self):
        x = self.b.box
        self.assertEqual((x.storey_base(1) - 1, x.top), (S.D1_GIRT_Y, S.D1_WALL_TOP))   # floor at the girt, knee wall to 7
        self.assertEqual((x.height, x.upper), (S.STOREY_TOP - S.F + 1, S.D1_WALL_TOP - S.D1_GIRT_Y))

    def test_the_girt(self):
        b, w, (x0, x1, z0, z1) = self.b, self.b.world, S.D1_BODY
        self.assertEqual((b.box.band, b.box.band_at), ('stripped_spruce_log', 'at'))
        self.assertEqual(b.box.storey_base(1) - 1, S.D1_GIRT_Y)                       # the upper floor line, y 5
        self.assertEqual(w.get(x0 + 1, S.D1_GIRT_Y, z0).name, 'stripped_spruce_log')
        self.assertEqual(w.get(x0 + 1, S.D1_GIRT_Y, z0).props.get('axis'), 'x')       # along the front wall
        self.assertEqual(w.get(x0, S.D1_GIRT_Y, z0 + 2).props.get('axis'), 'z')       # along a side


    def test_the_doors(self):
        b = self.b
        self.assertEqual((b.door.at['front'][0], b.door.at['back'][0]), (S.D1_DOOR_X, S.D1_BACK_DOOR_X))

    def test_the_rooms_and_the_vault(self):
        names = lambda lo, hi: {blk.name for (x, y, z), blk in self.b.world.items() if lo <= y <= hi}   # noqa: E731
        self.assertTrue({'red_bed', 'blue_bed'} <= names(6, 7))                       # three beds upstairs
        self.assertIn('iron_door', names(-7, -5))                                     # the vault's one door
        vault = names(-9, -3)
        self.assertTrue({'chest', 'copper_chest', 'copper_golem', 'item_frame', 'deepslate_bricks'} <= vault)
        self.assertEqual(self.b.world.get(0, -9, 0).name, 'deepslate_bricks')         # its ring on the plot's edge
        self.assertEqual(self.b.world.get(0, -1, 0).name, 'gravel')                   # the lane over it

    def test_the_golem_bay_holds_the_crops(self):
        # a vault starts 2 high (the third row is a later expansion): the 10 double chests the
        # golem walks to first, in those two rows
        # (and any as near as the 10th) have their crops in the frames over them
        from blockrender.mason.copper_column import golem_bay, golem_chests, later_row
        w = self.b.world
        self.assertFalse(any(later_row(w, p) for p in golem_bay(w, (7, -6, 9))))
        used, far = golem_chests(w, (7, -6, 9))
        self.assertEqual({y for _, y, _ in far}, {-5})
        frames = {p: b.props.get('item') for p, b in w.items() if b.name == 'item_frame'}
        spine = [frames[(6, -4, z)] for z in (5, 6, 9, 11, 12)]     # the copper column's spine face
        self.assertEqual(spine, ['potato', 'beetroot', 'wheat', 'wheat_seeds', 'carrot'])
        tenth = used[9][0]
        near = [p for d, p in used if d <= tenth]
        self.assertEqual(len(near), 14)                              # the 10th's distance ties four more
        for x, y, z in near:                                         # a frame with an item over each
            mate = [q for q in ((x, z + 1), (x, z - 1), (x + 1, z), (x - 1, z))
                    if w.get(q[0], y, q[1]) is not None and w.get(q[0], y, q[1]).name == 'chest']
            cells = [(x, z)] + mate[:1]
            tops = [frames.get((a, -4, b)) for a, b in cells] + [frames.get((a + da, -7, b + db))
                    for a, b in cells for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            self.assertTrue(any(tops), (x, y, z))

    def test_the_white_pale_oak_finish(self):
        from blockrender.mason.load import load
        v = load(os.path.join(KIT, 'cottage_white_pale_oak.variant.toml'))
        names = {blk.name for _, blk in v.world.items()}
        self.assertTrue({'pale_oak_planks', 'stripped_pale_oak_log', 'bricks', 'white_bed'} <= names)
        self.assertFalse({'stripped_spruce_log', 'mud_bricks', 'red_bed'} & names)
        self.assertEqual(set(p for p, _ in v.world.items()), set(p for p, _ in self.b.world.items()))   # the same plan


class RefinementAfterGreymantle1(unittest.TestCase):
    def test_no_foot_over_the_themes(self):
        from blockrender.mason import compile_text
        box = 'box: 7 wide, 5 deep, 4 tall\n'
        b = compile_text('theme: greymantle\n' + box + 'walls: spruce, no foot\n')
        self.assertEqual((b.box.walls, b.box.foot), ('spruce_planks', ''))
        self.assertEqual(b.themed['walls'], 'weathered')    # the theme's foot is not given
        self.assertEqual(b.world.get(b.box.x0 + 1, 0, b.box.z0).name, 'spruce_planks')
        self.assertEqual(compile_text('theme: greymantle\n' + box + 'walls: spruce\n').box.foot, 'cobblestone')

    def test_the_cottage_says_no_foot(self):
        b = compile_file(os.path.join(KIT, 'cottage.mason.yaml'))
        self.assertIn('no foot', b.said['walls'])
        x = b.box
        self.assertEqual(b.world.get(x.x0, x.base, x.z0).name, 'stripped_spruce_log')   # posts down to the plinth

    def test_no_foot_and_a_foot(self):
        from blockrender.mason import MasonError, compile_text
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nwalls: spruce, no foot, oak at the foot\n', 'house.mason')
        self.assertIn("house.mason:2: 'oak at the foot' is extra", str(cm.exception))



if __name__ == '__main__':
    unittest.main()
