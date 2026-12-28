"""The farmhouse cottage written in Mason (scenes/greymantle/farmhouse_ranch/cottage.mason):
it keeps the form of the Python cottage (exterior_studies.design1), which is not changed.

Shared blocks from the walking level up: 385 of 492 cells (0.78) hold a
block in both, 352 the same block (350 before Greymantle 74 put its back
windows at the Python's blocks).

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
        cls.b = compile_file(os.path.join(KIT, 'cottage.mason'))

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
        self.assertEqual((r.style, r.ridge_along, r.steep), ('gable', 'x', False))
        self.assertEqual(r.ridge_y, S.D1_ROOF_BASE + 3)  # 45 degrees from the eaves, as the Python roof

    def test_the_parts(self):
        b = self.b
        self.assertEqual(set(b.door.at), {'front', 'back'})
        self.assertTrue(b.chimney.back and b.chimney.right and b.chimney.inside and b.chimney.hearth)
        self.assertEqual((b.chimney.x, b.chimney.z), S.D1_CHIMNEY)       # the Python stack, through the back slope
        self.assertEqual(b.world.get(*S.D1_CHIMNEY[:1], S.F, S.D1_CHIMNEY[1]).name, 'campfire')
        self.assertTrue(b.box.cellar and b.stairs.turning and not b.ladder)   # a straight flight would block the back door
        self.assertEqual(b.stairs.way, 'turning in the back left corner')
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

    def test_the_battens(self):
        b, w, (x0, x1, z0, z1) = self.b, self.b.world, S.D1_BODY
        self.assertEqual((b.box.posts, b.box.posts_every, b.box.posts_up), ('stripped_spruce_log', S.D1_BATTEN_EVERY, False))
        for y in (1, 4, 6):                                       # boards between, a batten on each even column
            for x in range(x0 + 1, x1):
                want = 'stripped_spruce_log' if x % S.D1_BATTEN_EVERY == 0 else 'spruce_planks'
                if w.get(x, y, z0).name not in ('glass_pane', 'dark_oak_door'):
                    self.assertEqual(w.get(x, y, z0).name, want, (x, y))
            for z in range(z0 + 1, z1):
                if w.get(x0, y, z).name != 'glass_pane':
                    self.assertEqual(w.get(x0, y, z).name,
                                     'stripped_spruce_log' if z % S.D1_BATTEN_EVERY == 0 else 'spruce_planks', (z, y))

    def test_the_dormers(self):
        b, w = self.b, self.b.world
        self.assertEqual([c[0] for c in b.dormers.cells], [d + 1 for d in S.D1_DORMERS])   # windows at x 5 and 10
        for x, y, z in b.dormers.cells:
            self.assertEqual(y, S.D1_DORMER_WIN_Y)                  # y 7..8, as the Python dormers
            self.assertEqual(w.get(x, S.D1_DORMER_WIN_Y + 1, z).name, 'glass_pane')
            self.assertEqual(z, S.D1_BODY[2])                       # in the wall's plane; the Python one is a block out

    def test_the_doors_and_windows(self):
        b, (x0, x1, z0, z1) = self.b, S.D1_BODY
        self.assertEqual((b.door.at['front'][0], b.door.at['back'][0]), (S.D1_DOOR_X, S.D1_BACK_DOOR_X))
        self.assertEqual(tuple(sorted(c[0] for c in b.windows.cells if c[2] == z0)), S.D1_WIN_FRONT)
        self.assertEqual(sorted(c[0] for c in b.windows.cells if c[2] == z1), list(S.D1_WIN_BACK[1:]))   # placed, step 120; x 5: the landing inside
        self.assertEqual(sorted(c[2] for c in b.windows.cells if c[0] == x0), [8, 9])   # z 10: the landing; 1 in the gable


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
        b = compile_file(os.path.join(KIT, 'cottage.mason'))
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
