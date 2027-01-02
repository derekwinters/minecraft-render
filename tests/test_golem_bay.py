"""The copper golem's bay (blockrender/mason/copper_column.py): the chests it
walks to first and can use, and the words that label a vault's chests.

    python -m pytest -q tests/test_golem_bay.py
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from blockrender import World                                   # noqa: E402
from blockrender.mason import compile_file                      # noqa: E402
from blockrender.mason.copper_column import golem_bay, golem_chests, golem_walk, later_row   # noqa: E402


def strip_room():
    """A floor at y -1 with a sunk strip (x 1, floor y -2) in front of a column of
    double chests 3 high at x 0 (rows -1, 0, 1), z 0..1; a wall over it all."""
    w = World()
    for x in range(-1, 8):
        for z in range(-2, 6):
            w.put(x, -2 if x != 1 else -3, z, 'stone')
    for y in range(-1, 2):
        for z in (0, 1):
            w.put(0, y, z, 'chest', facing='+x')
    for z in (2, 3):                                            # a second column, 2 high, on the walk
        for y in (-1, 0):
            w.put(4, y, z, 'chest', facing='-x')
    return w


class GolemBay(unittest.TestCase):
    def test_the_top_row_over_the_strip_is_out_of_reach(self):
        w = strip_room()
        used, far = golem_chests(w, (1, -2, 0))                  # in the strip, feet at y -2
        self.assertEqual(far, [(0, 1, 0)])                       # the top chest, 3 rows over its feet
        self.assertIn((0, -1, 0), [p for _, p in used])
        self.assertIn((0, 0, 0), [p for _, p in used])

    def test_nearest_by_walking_then_straight_line(self):
        w = strip_room()
        bay = golem_bay(w, (1, -2, 0), n=3)
        self.assertEqual(bay, [(0, -1, 0), (0, 0, 0), (4, -1, 2)])   # the column, then the far one
        self.assertEqual(golem_walk(w, (1, -2, 0))[(1, -2, 0)], 0)

    def test_the_third_row_is_a_later_expansion(self):
        w = strip_room()
        self.assertTrue(later_row(w, (0, 1, 0)))                 # over two chests: the third row
        self.assertFalse(later_row(w, (0, 0, 0)))
        self.assertFalse(later_row(w, (4, 0, 2)))                # a 2-high column's top
        for y in (-2, -1):                                        # a raised step: the third row in reach
            for z in (0, 1):
                w.put(1, y, z, 'stone')
        self.assertNotIn((0, 1, 0), golem_bay(w, (1, 0, 0), n=10))   # the bay keeps to two rows
        self.assertIn((0, 1, 0), golem_bay(w, (1, 0, 0), n=10, rows=None))

    def test_a_busy_vault_has_two_golems_at_one_chest(self):
        from blockrender.mason.copper_column import column, fit
        w = strip_room()
        for y in (-1, 0, 1):                                      # the wall behind the column
            for z in (0, 1):
                w.put(-1, y, z, 'stone')
        w.remove(-1, 1, 0)
        cc = column(((0, 0), (0, 1)), '+x', fed=(0, 1), line=((-1, 2, 1), (-1, 1, 1)), golems=2)
        got = fit(w, cc, -1, golem_y=-2)
        self.assertEqual(got['golems'], [(1, -2, 1), (1, -2, 0)])   # both in the strip, one a cell
        self.assertEqual(got['golem'], (1, -2, 1))
        self.assertEqual(sum(b.name == 'copper_golem' for _, b in w.items()), 2)
        self.assertEqual(sum(b.name == 'copper_chest' for _, b in w.items()), 2)   # still one double

    def test_a_shut_iron_door_is_a_wall(self):
        w = World()
        for x in range(0, 5):
            w.put(x, -1, 0, 'stone')
        w.put(2, 0, 0, 'iron_door', half='lower', open=False)
        w.put(2, 1, 0, 'iron_door', half='upper', open=False)
        self.assertNotIn((3, 0, 0), golem_walk(w, (0, 0, 0)))


STORAGE = """theme: greymantle
site: 1x1 chunks
buildings:
  - name: house
    at: {left: 5, front: 5}
    hut: {wide: 9, deep: 9, walls: 5, door: 9}
    storage cellar:
      deep: 6
      chests: 3
      stair: {at: 12, from: 12, to: 7}
      vestibule: [13 to 14 by 6 to 14, 11 by 5 to 13]
      iron door: 11 13
      spine: {at: 5, from: 4, to: 11, high: 2}
      spine right holding: [spruce, spare, birch]
    chest run:
      - {from: 9 14 to 2 14, facing: front, holding: [oak]}
    copper chest: {at: 7 12, facing: back, golem at: 8 12}
"""


class Labels(unittest.TestCase):
    def test_a_storage_cellar_spine_holding_woods(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 't.mason.yaml')
            with open(p, 'w') as f:
                f.write(STORAGE)
            b = compile_file(p)
        spine = [q for q in b.hut['cellar']['columns'] if q['kind'] == 'spine' and q['cells'][0][0] == 6]
        got = [(q['cells'][0][1], q['y'], q['item']) for q in spine]
        self.assertIn((4, -6, 'spruce_log'), got)
        self.assertIn((4, -5, 'spruce_planks'), got)
        self.assertIn((6, -6, None), got)                        # spare (no spacers: columns 4..5, 6..7, ...)
        self.assertIn((8, -6, 'birch_log'), got)
        self.assertIn((10, -6, None), got)                       # past the list: empty
        left = [q for q in b.hut['cellar']['columns'] if q['kind'] == 'spine' and q['cells'][0][0] == 4]
        self.assertTrue(all(q['item'] is None for q in left))

    def test_a_chest_spine_frames_holding(self):
        from blockrender.mason.vault import read_spine
        sp = read_spine('t', 1, '5 from left, 5 to 12 from front, right frames holding potato, spare, wheat, '
                                'left frames holding pumpkin')
        self.assertEqual(sp.holding, {'+x': ('potato', None, 'wheat'), '-x': ('pumpkin',)})

    def test_a_golem_vault_run_holding(self):
        from blockrender.mason.vault_workshop import _column_items, read_vault
        v = read_vault('t', 1, 'chests 3 high, with spacers, left run 3 to 10 holding cobblestone '
                               'and stone and spare, spine across 7 from front 5 to 10 2 high, '
                               'spine back holding stone bricks and granite')
        self.assertEqual(v.holding, {'left': ['cobblestone', 'stone', None]})
        self.assertEqual(v.spine_holding, {'back': ['stone_bricks', 'granite']})
        got = _column_items(['a', 'b', 'c', 'd'], [((1, 3), (1, 4)), ((1, 6), (1, 7))], 3, -6, -7)
        self.assertEqual(got[(((1, 3), (1, 4)), -7)], 'a')      # bottom up: the sunk row first
        self.assertEqual(got[(((1, 3), (1, 4)), -5)], 'c')
        self.assertEqual(got[(((1, 6), (1, 7)), -7)], 'd')
        self.assertIsNone(got[(((1, 6), (1, 7)), -6)])


class BlockItemIcon(unittest.TestCase):
    def test_an_item_frame_shows_a_blocks_face(self):
        from blockrender.palette import material
        from blockrender.shapes import _item_icon
        frame = material('item_frame')
        self.assertIs(_item_icon(frame, 'cobblestone'), material('cobblestone').texture('side'))
        self.assertIsNotNone(_item_icon(frame, 'wheat'))          # an icon of its own
        self.assertIsNotNone(material('granite').texture('side'))


if __name__ == '__main__':
    unittest.main()
