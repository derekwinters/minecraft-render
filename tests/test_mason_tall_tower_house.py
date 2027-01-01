"""The tall tower house in Mason.

scenes/greymantle/tall-tower-house/tall_tower_house.mason.yaml, written
with the tower house words (`tower house:`, `corner turrets:`, `chimney
stack:`, `switchback stair:`) and furniture lines: the 8 x 10 stone tower
of 4 storeys and a garret under a crow-stepped roof, its switchback stair
along the back wall and the furnished rooms (store, hall, the main bedroom,
the workshop and personal storage, garret bunks). Ward 1 stamps the same
file onto plot (2, 2). In the plot's own frame, y 0 the walking level, the
door at the front. tower_workshop.mason.yaml is the floor 2 workshop drawn
alone (option D); tests/fixtures/mason/tall_tower_house_form.mason the
outer form in the general words.

    python -m pytest -q tests/test_mason_tall_tower_house.py
"""
import json
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
FILE = os.path.join(STYLE, 'tall-tower-house', 'tall_tower_house.mason.yaml')
WORKSHOP = os.path.join(STYLE, 'tall-tower-house', 'tower_workshop.mason.yaml')
sys.path.insert(0, ROOT)
sys.path.insert(0, STYLE)

from blockrender.mason import compile_file, compile_text   # noqa: E402
from blockrender.mason.reading import MasonError           # noqa: E402


class TallTowerHouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.w = cls.b.world
        cls.t = cls.b.tower_house
        cls.n = Counter(blk.name for blk in cls.w.blocks.values())

    def test_the_shell(self):
        t = self.t
        self.assertEqual(t['box'], (4, 11, 3, 12))                  # 8 x 10
        self.assertEqual((t['top'], t['ridge']), (23, 32))          # 4 storeys of 6 rows
        self.assertEqual(t['floors'], [0, 6, 12, 18, 24])           # ground .. garret walking y
        self.assertEqual(self.w.get(8, 0, 3).name, 'dark_oak_door')  # the door, front middle
        self.assertEqual(self.w.get(4, 1, 3).name, 'polished_diorite')   # a quoin
        for x in range(5, 11):                                       # the ground floor: stone under smooth stone
            self.assertEqual((self.w.get(x, -2, 6).name, self.w.get(x, -1, 6).name),
                             ('stone', 'smooth_stone'))

    def test_the_chimney_fire(self):
        x, y, z = self.t['fire']
        fire = self.w.get(x, y, z)
        self.assertEqual((fire.name, fire.props.get('lit')), ('campfire', True))
        self.assertEqual(self.w.get(x, y - 1, z).name, 'stone_bricks')   # no hay: a 1-thick stack cannot hide it
        self.assertEqual(self.n['pale_oak_trapdoor'], 4)            # round the campfire, open
        for p, blk in self.w.blocks.items():
            if blk.name == 'pale_oak_trapdoor':
                self.assertEqual(p[1], y)
                self.assertTrue(blk.props.get('open'))

    def test_the_switchback_stair(self):
        """Every rise 0 or 1, 2+ clear rows over every tread and landing, the
        direction changes only on flat landings (interiors.check_stair)."""
        import interiors as I
        t = self.t
        path = t['stair']
        x0, x1, z0, z1 = t['box']
        interior = {(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)}
        solid = {(x0 + 1, z0 + 1), (x1 - 1, z0 + 1), (x0 + 1, z1 - 1)}   # the turrets' inner corners
        lines = I.check_stair(self.w, path, t['floors'], t['floors'], interior, solid,
                              'tall tower house', flat_turns=True)
        self.assertEqual(lines[-1], 'RESULT: PASS', '\n'.join(lines))
        self.assertEqual(len(path), 42)                             # 4 laps of 10 + start + garret landing
        kinds = [k for _, _, k in path]
        self.assertEqual(kinds.count('step'), 24)                   # 6 treads per storey
        self.assertEqual(kinds.count('turn'), 8)                    # a 2-cell half-landing per storey
        self.assertEqual({b[1] - a[1] for a, b in zip(path, path[1:])}, {0, 1})
        self.assertEqual(self.n['polished_andesite_stairs'], 24)
        self.assertEqual(self.n['stone_brick_wall'], 3)             # the ground storey's rails
        self.assertEqual(self.n['spruce_fence'], 12)                # upstairs

    def test_the_rooms(self):
        self.assertEqual(self.n['red_bed'], 2)                      # the main bedroom
        self.assertEqual(self.n['blue_bed'], 6)                     # 3 garret bunks
        self.assertEqual(self.n['barrel'], 18)
        self.assertEqual(self.n['chest'], 14)
        self.assertEqual(self.n['purple_shulker_box'], 2)
        self.assertEqual(self.n['ender_chest'], 1)
        self.assertEqual(self.n['lectern'], 1)
        self.assertEqual(self.n['crafting_table'], 1)
        self.assertEqual(self.n['spruce_trapdoor'], 4)              # the wardrobe's doors

    def test_the_whole_build(self):
        self.assertEqual(len(self.w.blocks), 2121)                  # 1913 and the site's 208 grass
        self.assertEqual(self.n['grass_block'], 208)

    def test_the_ward_stamps_the_file(self):
        from castlekit import Ward
        w, own, _, _ = Ward('v10_ward').build(ids=['tall'])
        mine = own['tall']
        self.assertEqual(len(mine), 1913)
        built = {(x + 56, y + 9, z + 56) for (x, y, z), blk in self.w.blocks.items()
                 if blk.name != 'grass_block'}                     # plot (2, 2): the plot frame + (56, 9, 56)
        self.assertEqual(set(mine), built)
        names = Counter(w.blocks[p].name.replace('cracked_', '').replace('mossy_', '') for p in mine)
        self.assertEqual(names['red_bed'], 2)
        self.assertEqual(names['polished_andesite_stairs'], 24)


class TowerWorkshop(unittest.TestCase):
    def test_option_d(self):
        b = compile_file(WORKSHOP)
        n = Counter(blk.name for blk in b.world.blocks.values())
        self.assertEqual(len(b.world.blocks), 399)
        self.assertEqual(n['barrel'], 12)                           # the cask wall


with open(os.path.join(STYLE, 'styles', 'greymantle.json')) as f:
    _style = json.load(f)
M = {k: v['value'] for k, v in _style['forms']['tower_house']['options']['crow_stepped'].items()
     if isinstance(v, dict) and 'value' in v}
P = {k: v['value'] for k, v in _style['proportions'].items() if isinstance(v, dict)}
STOREY = P['floor_slab'] + P['storey_clear']           # 6
TOP = M['storeys'] * STOREY - 1                         # the Python's wall head, y 23
FEET = {'fl': 'front left', 'fr': 'front right', 'bl': 'back left', 'br': 'back right'}


class GeneralWordForm(unittest.TestCase):
    """tests/fixtures/mason/tall_tower_house_form.mason: the tower house's outer
    form in the general words, the style's crow_stepped form (styles/greymantle.json)."""
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(HERE, 'fixtures', 'mason', 'tall_tower_house_form.mason'))

    def test_the_footprint_and_storeys(self):
        x = self.b.box
        ox, oz = M['offset']
        self.assertEqual((x.x0, x.z0, x.width, x.depth), (ox, oz, M['width'], M['depth']))
        self.assertEqual(x.storeys, M['storeys'])
        self.assertEqual([x.storey_base(k) for k in range(x.storeys)], [k * STOREY for k in range(M['storeys'])])
        self.assertEqual(x.top, TOP)                    # the wall head, y 23, over the garret floor
        self.assertEqual((x.thick, x.lid), (P['floor_slab'], 'stone_bricks'))   # every slab 2 thick, the garret's too
        self.assertEqual(self.b.roof.ridge_y, 31)

    def test_the_crown_on_its_corbel_course(self):
        x, w = self.b.box, self.b.world
        self.assertEqual((x.crown, x.crown_high, x.corbels), ('polished_diorite', M['crown_rows'], 'deepslate_bricks'))
        for y in range(TOP - M['crown_rows'] + 1, TOP + 1):                   # the crown rows, y 22..23
            self.assertEqual(w.get(x.x0 + 4, y, x.z0).name, 'polished_diorite')
        c = w.get(x.x0 + 4, TOP - M['crown_rows'], x.z0 - 1)                 # the course, y 21, a block out
        self.assertEqual((c.name, c.props.get('half')), ('deepslate_brick_stairs', 'top'))
        fl = self.b.tower.boxes[0]                                            # the turret heads' top 2 rows
        self.assertEqual([w.get(fl.x0, y, fl.z0).name for y in (fl.top - 1, fl.top)], ['polished_diorite'] * 2)

    def test_the_crow_stepped_roof(self):
        r, x, w = self.b.roof, self.b.box, self.b.world
        self.assertEqual((r.style, r.ridge_along, r.pitch, r.crow), ('gable', M['axis'], 'steep', True))
        self.assertEqual(r.flush, ('front', 'back', 'left', 'right'))     # no eaves or verge
        for z in (x.z0, x.z1):                # each column's step over the slope, past the turrets' spires
            for i in range(M['turret'] - 1, M['width'] // 2):
                self.assertEqual(w.get(x.x0 + i, x.top + 2 * i + 3, z).name.endswith('stone_bricks'), True)

    def test_the_turrets(self):
        t, x = self.b.tower, self.b.box
        self.assertEqual(t.places, tuple(FEET[k] for k in M['turrets']))
        self.assertEqual((t.wide, t.tall, t.corbel_block), (M['turret'], M['turret_h'], 'deepslate_bricks'))
        fl = t.boxes[0]
        self.assertEqual((fl.x0, fl.z0), (x.x0 - 1, x.z0 - 1))          # the Python's feet (x0 - 1, z0 - 1)
        self.assertEqual(fl.base, TOP - 3)                                # from the wall head - 3

    def test_the_door_and_chimney(self):
        b, x = self.b, self.b.box
        xm = x.x0 + M['width'] // 2
        self.assertEqual([c[0] for c in b.door.cells], [xm - 1, xm])
        zc = x.z0 + M['depth'] // 2
        self.assertEqual(b.chimney.cells, [(x.x1 - 1, z) for z in range(zc - M['chimney_w'] + 1, zc + 1)])



class Words(unittest.TestCase):
    HEAD = 'theme: greymantle\nsite: 1x1 chunks\nat: 4 from left, 3 from front\n'

    def test_a_tower_house_needs_its_size(self):
        with self.assertRaises(MasonError):
            compile_text(self.HEAD + 'tower house: 4 storeys of 6 rows\n')

    def test_turrets_go_on_corners(self):
        with self.assertRaises(MasonError):
            compile_text(self.HEAD + 'tower house: 8 wide, 10 deep, 4 storeys of 6 rows\n'
                         'corner turrets: middle, 3 wide, 6 tall, 3 under the top\n')


if __name__ == '__main__':
    unittest.main()
