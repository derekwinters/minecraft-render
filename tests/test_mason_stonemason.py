"""The stonemason in Mason.

scenes/greymantle/stonemason/stonemason.mason.yaml, the ward's stonemason
written with the vault workshop words: the workshop, its furnace bank and
fit-out, and the golem vault under the whole plot, which the ward stamps on
plot (3, 0). tests/fixtures/mason/stonemason_form.mason, the same outer form
written with the general words (a box over a cellar), kept for those words'
tests. Both in the plot's own frame, y 0 the walking level.

    python -m pytest -q tests/test_mason_stonemason.py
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
M = {k: v['value'] for k, v in _style['forms']['workshop']['options']['vault_workshop'].items()
     if isinstance(v, dict) and 'value' in v}
P = {k: v['value'] for k, v in _style['proportions'].items() if isinstance(v, dict)}
ROLES = _style['roles']


class StonemasonForm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(HERE, 'fixtures', 'mason', 'stonemason_form.mason'))

    def test_the_footprint(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (*M['building_x'], *M['building_z']))

    def test_the_walls(self):
        x = self.b.box
        self.assertEqual((x.base, x.top), (0, P['storey_clear'] - 1))         # walls y 0..3 (p.clear - 1)
        self.assertEqual((x.walls, x.foot), (ROLES['wall'], ROLES['base']))
        self.assertEqual(x.corners, 'polished_diorite')                       # accent A quoins, light colourway
        self.assertTrue(x.weathered)
        self.assertEqual(self.b.world.get(x.x0, 0, x.z0).name, ROLES['base'])   # the quoins start on the foot

    def test_the_vault_under_the_whole_plot(self):
        x, w = self.b.box, self.b.world
        r0, r1 = M['vault_ring']
        self.assertTrue(x.cellar_whole)
        self.assertEqual(x.cellar, P['storey_clear'])                          # 4 clear rows
        for y in range(x.cellar_floor + 1, -1):
            self.assertEqual(w.get(r0, y, 7).name, ROLES['vault_wall'])         # the ring on the plot's edge
            self.assertEqual(w.get(7, y, r1).name, ROLES['vault_wall'])
            self.assertIsNone(w.get(r0 + 1, y, 7))
        self.assertEqual(w.get(7, x.cellar_floor, 7).name, ROLES['vault_wall'])

    def test_the_door_and_windows(self):
        b = self.b
        self.assertEqual([c[0] for c in b.door.cells], M['door_x'])
        front = sorted(c[0] for c in b.windows.cells if c[2] == b.box.z0)
        right = sorted(c[2] for c in b.windows.cells if c[0] == b.box.x1)
        self.assertEqual(front, M['window_x'])
        self.assertEqual(right, M['window_side_z'])
        self.assertEqual({c[1] for c in b.windows.cells}, {P['window_up']})
        self.assertEqual(b.windows.tall, P['window_h'])

    def test_the_roof(self):
        r, x, w = self.b.roof, self.b.box, self.b.world
        self.assertEqual((r.style, r.ridge_along, r.pitch), ('gable', 'x', 'steep'))
        self.assertEqual(r.ridge_y, 15)                 # the Python steep_gable's top row (its "ridge" 16 is the row above)
        self.assertIsNotNone(w.get(7, x.top, x.z0 - M['roof_eaves']))              # eaves over the front
        self.assertIsNone(w.get(x.x0 - 1, x.top + 1, 7))                           # none at the gable ends


class Stonemason(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'stonemason', 'stonemason.mason.yaml'))
        cls.w = cls.b.world

    def names(self, name):
        return [p for p, blk in self.w.items() if blk.name == name]

    def test_the_workshop_on_its_square(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (*M['building_x'], *M['building_z']))
        self.assertEqual(self.w.get(x.x0, 0, x.z0).name, 'cobblestone')              # the foot course
        self.assertEqual(self.w.get(x.x0, 1, x.z0).name, 'polished_diorite')         # the quoins over it
        door = sorted({p[0] for p in self.names('dark_oak_door')})
        self.assertEqual(door, M['door_x'])

    def test_the_vault_under_the_whole_plot(self):
        ys = [p[1] for p in self.w.blocks]
        self.assertEqual(min(ys), -9)                   # the vault's floor slab, a storey of 6 under the walk
        ring = ('deepslate_bricks', 'deepslate_tiles', 'polished_diorite')   # the walls, the band, the cornice
        for y in range(-9, -1):
            self.assertIn(self.w.get(0, y, 7).name, ring)
            self.assertIn(self.w.get(15, y, 7).name, ring)
        self.assertEqual(self.w.get(0, -4, 7).name, 'polished_diorite')              # the cornice 3 up from the walk

    def test_one_copper_column(self):
        self.assertEqual(len(self.names('copper_chest')), 2)      # one double, at the foot of a chest column
        self.assertEqual(len(self.names('copper_golem')), 2)      # a busy vault: 2 golems, one copper chest
        self.assertEqual(len(self.names('chest')), 80)
        self.assertEqual(self.w.get(1, -7, 10).name, 'copper_chest')   # the left run's back column, its sunk row
        self.assertEqual(self.w.get(1, -6, 10).name, 'chest')           # its chests over it stay
        h = self.w.get(0, -7, 10)                                       # in the ring behind it
        self.assertEqual((h.name, h.props['facing']), ('hopper', '+x'))
        self.assertEqual(self.w.get(2, -1, 13).name, 'hopper')          # the furnace bank's hand-over feeds it
        self.assertEqual(self.w.get(2, -2, 11).name, 'hopper')          # along the vault's ceiling
        self.assertEqual(self.w.get(2, -7, 10).name, 'copper_golem')    # inside the iron door (1, 13)
        self.assertEqual(self.w.get(2, -7, 9).name, 'copper_golem')     # the second, before the chest's other cell

    def test_the_golem_bay_holds_the_stone_goods(self):
        # the 10 double chests the golem walks to first, in the two rows a vault starts with
        # (the third row is a later expansion), hold the stone
        # goods, the furnace bank's output first, each in a labelled item frame
        from blockrender.mason.copper_column import golem_bay, later_row
        frames = {p: b.props for p, b in self.w.items() if b.name == 'item_frame' and p[1] < -1}
        self.assertEqual(len(frames), 40)
        self.assertTrue(all('wall' in f and 'open' not in f for f in frames.values()))
        bay = golem_bay(self.w, (2, -7, 10))
        self.assertEqual(bay[0], (1, -6, 10))                       # over the copper chest: stone
        self.assertTrue(all(y < -5 or x in (5, 6, 8, 9) for x, y, z in bay))   # a wall run's third row never
        self.assertFalse(any(later_row(self.w, p) for p in bay))
        self.assertEqual(frames[(1, -4, 9)]['item'], 'stone')       # its frame on the band
        self.assertEqual(frames[(2, -7, 6)]['item'], 'cobblestone')  # a sunk row's frame, in the strip
        items = {frames[q]['item'] for q in frames}
        for good in ('stone', 'smooth_stone', 'cobblestone', 'stone_bricks', 'deepslate',
                     'cobbled_deepslate', 'andesite', 'diorite', 'granite', 'polished_deepslate'):
            self.assertIn(good, items)

    def test_the_furnace_bank(self):
        self.assertEqual(len(self.names('furnace')), 4)
        self.assertTrue(self.names('hopper'))

    def test_the_stair_opening_stays_open(self):
        for z in (12, 13):                              # the vestibule stair comes up under the back wall
            self.assertIsNone(self.w.get(7, -1, z))

    def _text(self):
        with open(os.path.join(STYLE, 'stonemason', 'stonemason.mason.yaml')) as f:
            return f.read()

    def test_every_run_needs_its_copper_chest(self):
        from blockrender.mason import compile_text
        from blockrender.mason.reading import MasonError
        text = self._text()
        a, b = text.index('    copper column:\n'), text.index("    # the stonemason's fit-out")
        cut = text[:a] + ('    copper chest:\n      - {at: 2 13, facing: front, golem at: 3 12}\n'
                          '      - {at: 6 3, facing: back, golem at: 6 4}\n') + text[b:]
        with self.assertRaisesRegex(MasonError, 'a copper chest for each chest run'):
            compile_text(cut, 'stonemason.mason.yaml', os.path.join(STYLE, 'stonemason'))

    def test_the_copper_column_takes_the_furnace_bank(self):
        from blockrender.mason import compile_text
        from blockrender.mason.reading import MasonError
        cut = self._text().replace('line: [2 -1 13, 2 -2 13,', 'line: [2 -2 13,')
        with self.assertRaisesRegex(MasonError, 'the furnace bank hands over to'):
            compile_text(cut, 'stonemason.mason.yaml', os.path.join(STYLE, 'stonemason'))

if __name__ == '__main__':
    unittest.main()
