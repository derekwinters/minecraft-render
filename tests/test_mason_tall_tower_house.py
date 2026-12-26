"""The tall tower house written in Mason (scenes/greymantle/tall-tower-house/
tall_tower_house.mason): it keeps the form of the Python tower house
(castlekit's crow_stepped form, its sizes in styles/greymantle.json and
buildings/tall_tower_house.json), which is not changed. Both are in the
plot's own frame, y 0 the walking level.

Shared blocks from the walking level up: 1588 of 1918 cells (0.83) hold a
block in both, 1074 the same block (1043 before Greymantle 74 put its
windows at the Python's blocks; 968 before step 107's long and short
quoins, which match the Python's cell for cell).

    python -m pytest -q tests/test_mason_tall_tower_house.py
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

with open(os.path.join(STYLE, 'styles', 'greymantle.json')) as f:
    _style = json.load(f)
M = {k: v['value'] for k, v in _style['forms']['tower_house']['options']['crow_stepped'].items()
     if isinstance(v, dict) and 'value' in v}
P = {k: v['value'] for k, v in _style['proportions'].items() if isinstance(v, dict)}
STOREY = P['floor_slab'] + P['storey_clear']           # 6
TOP = M['storeys'] * STOREY - 1                         # the Python's wall head, y 23
FEET = {'fl': 'front left', 'fr': 'front right', 'bl': 'back left', 'br': 'back right'}


class MasonTallTowerHouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'tall-tower-house', 'tall_tower_house.mason'))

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
        self.assertEqual((r.style, r.ridge_along, r.steep, r.crow), ('gable', M['axis'], True, True))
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


if __name__ == '__main__':
    unittest.main()
