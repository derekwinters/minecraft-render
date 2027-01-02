"""The logging hut in Mason.

scenes/greymantle/logging-hut/logging_hut.mason.yaml, written with the hut
words (`hut:`, `log yard:`, `log stacks:`, `hand cart:`, `sawbuck:`) and the
storage cellar words (`storage cellar:`, `chest run:`, `copper column:`):
the 9 x 9 birch hut with its hearth and sawmill, the covered log yard at its
left side, the chopping yard at its front, and the golem-sorted storage
cellar under the whole plot. Ward 2 stamps the same file onto its centre
plot. In the plot's own frame, y 0 the walking level, the door at the front.

    python -m pytest -q tests/test_mason_logging_hut.py
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILE = os.path.join(ROOT, 'scenes', 'greymantle', 'logging-hut', 'logging_hut.mason.yaml')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text   # noqa: E402
from blockrender.mason.reading import MasonError           # noqa: E402


class LoggingHut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.w = cls.b.world
        cls.n = Counter(blk.name for blk in cls.w.blocks.values())

    def test_the_hut(self):
        h = self.b.hut
        self.assertEqual(h['box'], (5, 13, 5, 13))                  # 9 x 9
        self.assertEqual((h['wall_top'], h['ridge']), (5, 10))
        self.assertEqual(h['door'], (9, 0, 5))                      # at the front, its middle
        self.assertEqual(self.w.get(9, 0, 5).name, 'dark_oak_door')
        self.assertEqual(self.w.get(7, 2, 5).name, 'glass_pane')                  # a front window
        self.assertEqual(self.w.get(8, 2, 5).name, 'birch_planks')
        self.assertEqual(self.w.get(5, 2, 5).name, 'stripped_spruce_log')   # a corner post
        self.assertEqual(self.w.get(6, 0, 5).name, 'cobblestone')           # the foot

    def test_the_double_door_and_the_log_yard(self):
        for z in (9, 10):
            self.assertEqual(self.w.get(5, 0, z).name, 'dark_oak_door')
        self.assertEqual(self.w.get(3, 1, 5).name, 'cherry_log')            # the first log stack
        self.assertEqual(self.w.get(2, -1, 5).name, 'coarse_dirt')          # the lean-to's ground

    def test_the_storage_cellar(self):
        self.assertEqual(self.n['chest'], 107)                      # 53 double chests and the tool chest
        self.assertEqual(self.n['copper_chest'], 2)                 # one double, the copper column's
        self.assertEqual(self.n['copper_golem'], 1)
        self.assertEqual(self.n['hopper'], 7)                       # straight down the vestibule wall
        self.assertEqual(self.n['barrel'], 1)
        self.assertEqual(self.n['iron_door'], 2)                    # one door, 2 high
        self.assertEqual(self.n['ladder'], 0)                       # stairs, no ladders
        self.assertEqual(self.n['item_frame'], 64)

    def test_the_copper_column(self):
        c = self.b.hut['cellar']['copper']
        self.assertEqual(c['cells'], [(10, -7, 6), (10, -7, 5)])   # the vestibule run's front column, its sunk row
        self.assertEqual(self.w.get(10, -6, 6).name, 'chest')       # its chests over it stay
        self.assertEqual(c['back'], (11, 6))                        # in the vestibule wall, behind
        self.assertEqual(c['chain'], [(11, y, 6) for y in range(-1, -8, -1)])
        self.assertEqual(self.w.get(11, -7, 6).props['facing'], '-x')   # into the chest's back
        self.assertEqual(c['golem'], (9, -7, 6))                    # on the strip, inside the iron door (11, 13)
        self.assertEqual(self.w.get(11, 0, 6).name, 'barrel')       # just inside the front door
        self.assertEqual(len(c['bay']), 10)

    def test_the_golem_bay_holds_the_common_woods(self):
        # a vault starts 2 high (the third row, stripped logs, is a later expansion): the 10
        # double chests the golem walks to first, in those two rows, each hold a common wood,
        # labelled (no spare among them)
        c = self.b.hut['cellar']
        item = {(cell, q['y']): q['item'] for q in c['columns'] for cell in q['cells']}
        got = [item.get(((x, z), y)) for x, y, z in c['copper']['bay']]
        self.assertEqual(got, ['acacia_log', 'birch_planks', 'birch_log', 'oak_log', 'spruce_log',
                               'oak_planks', 'spruce_planks', 'dark_oak_planks', 'dark_oak_log',
                               'jungle_planks'])
        from blockrender.mason.copper_column import later_row
        self.assertFalse(any(later_row(self.w, p) for p in c['copper']['bay']))
        thirds = {q['item'] for q in c['columns'] if q['kind'] == 'run' and q['y'] == -5 and q['item']}
        self.assertTrue(all(i.startswith('stripped_') for i in thirds))   # the third row: stripped logs
        for x, y, z in c['copper']['bay']:                          # its frame shows it
            q = next(q for q in c['columns'] if (x, z) in q['cells'] and q['y'] == y)
            self.assertEqual(self.w.get(*q['frame']).props.get('item'), q['item'])

    def test_the_golem_cannot_use_a_top_row_over_the_strip(self):
        from blockrender.mason.copper_column import golem_chests
        used, far = golem_chests(self.w, self.b.hut['cellar']['copper']['golem'])
        self.assertTrue(far)
        self.assertEqual({p[1] for p in far}, {-5})                 # the top row only
        self.assertNotIn((10, -5, 8), [p for _, p in used])         # stripped birch: a later row

    def test_the_stair_has_headroom(self):
        for x, y, z in self.b.hut['treads']:
            self.assertIsNotNone(self.w.get(x, y, z))
            for up in (1, 2, 3):
                self.assertIsNone(self.w.get(x, y + up, z), (x, y + up, z))

    def test_the_cauldron_full_of_water(self):
        c = self.w.get(13, 0, 4)
        self.assertEqual((c.name, c.props.get('level'), c.props.get('fill')), ('cauldron', 3, 'water'))

    def test_the_whole_build(self):
        self.assertEqual(len(self.w.blocks), 2276)


class Words(unittest.TestCase):
    def test_a_copper_column_is_fed_from_behind(self):
        text = open(FILE).read().replace('fed at: 10 6, barrel at: 11 0 6',
                                         'fed at: 10 6, line: [11 -1 6, 12 -1 6]')
        with self.assertRaisesRegex(MasonError, 'not on the wall cell behind it'):
            compile_text(text, 'logging_hut.mason.yaml', os.path.dirname(FILE))

    def test_a_copper_column_or_copper_chests(self):
        text = open(FILE).read().replace('    copper column:', '    copper chest: {at: 7 12, facing: back, golem at: 8 12}\n'
                                         '    copper column:')
        with self.assertRaisesRegex(MasonError, 'not both'):
            compile_text(text, 'logging_hut.mason.yaml', os.path.dirname(FILE))

    def test_a_hut_needs_its_door(self):
        with self.assertRaises(MasonError):
            compile_text('theme: greymantle\nsite: 1x1 chunks\nat: 5 from left, 5 from front\n'
                         'hut: 9 wide, 9 deep, walls 5 tall\n')

    def test_full_of_water_is_for_a_cauldron(self):
        with self.assertRaises(MasonError):
            compile_text('site: 1x1 chunks\nthings: barrel, 3 from left, 2 from front, full of water\n')


if __name__ == '__main__':
    unittest.main()
