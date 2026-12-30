"""Tests for Mason's column bases and capitals and a cornice on a patio's
flat roof (blockrender/mason/patio.py, `patio: ..., polished diorite
columns, chiseled stone brick bases and capitals, cornice`), and the walls'
band carried along its beam: steps 108 and 108b.

    python -m pytest -q tests/test_mason_columns.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')


class Step108BasesCapitalsCornice(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step108_bases_capitals_and_cornice.mason.yaml'))
        self.p, self.w = self.b.patio, self.b.world

    def test_as_read(self):
        p = self.p
        self.assertEqual((p.base_block, p.capital_block, p.cornice),
                         ('chiseled_stone_bricks', 'chiseled_stone_bricks', 'yes'))

    def test_each_column(self):
        low, _ = self.p.roof_y
        for x, z in self.p.posts:
            col = [self.w.get(x, y, z).name for y in range(0, low)]
            self.assertEqual(col[0], 'chiseled_stone_bricks')
            self.assertEqual(col[-1], 'chiseled_stone_bricks')
            self.assertEqual(set(col[1:-1]), {'polished_diorite'})

    def test_the_cornice_on_the_front_edge(self):
        _, high = self.p.roof_y
        for x in range(self.p.x0, self.p.x1 + 1):
            c = self.w.get(x, high, self.p.z0)
            self.assertEqual((c.name, c.props.get('facing'), c.props.get('half')),
                             ('stone_brick_stairs', '+z', 'bottom'))

    def test_only_the_portico_changes_from_step_87b(self):
        a = compile_file(os.path.join(STEPS, 'step87b_portico.mason.yaml')).world
        changed = {k for k, v in self.w.items() if a.get(*k) is None or a.get(*k).name != v.name}
        self.assertEqual({self.w.get(*k).name for k in changed}, {'chiseled_stone_bricks', 'stone_brick_stairs'})


class Step108bBandAlongTheEntablature(unittest.TestCase):
    def test_the_band_on_the_beam(self):
        b = compile_file(os.path.join(STEPS, 'step108b_band_along_the_entablature.mason.yaml'))
        low, high = b.patio.roof_y
        for x in range(b.patio.x0, b.patio.x1 + 1):
            for z in range(b.patio.z0, b.box.z0):
                self.assertEqual(b.world.get(x, low, z).name, 'deepslate_bricks')
                self.assertEqual(b.world.get(x, high - 1, z).name, 'stone_bricks')
        self.assertEqual(b.world.get(b.patio.x0, high, b.patio.z0 + 1).name, 'stone_brick_slab')   # the cornice's row alone


class ColumnWording(unittest.TestCase):
    HEAD = 'box: 7 wide, 5 deep, 4 tall\nstoreys: 2\ndoor: front\npatio: front, 1 deep, 5 wide, roofed flat with stone bricks, '

    def patio(self, rest):
        return compile_text(self.HEAD + rest).patio

    def test_spellings(self):
        p = self.patio('polished diorite columns, chiseled stone brick bases, capitals of stone bricks')
        self.assertEqual((p.base_block, p.capital_block), ('chiseled_stone_bricks', 'stone_bricks'))
        p = self.patio('polished diorite columns, on chiseled stone brick bases')
        self.assertEqual((p.base_block, p.capital_block), ('chiseled_stone_bricks', ''))
        self.assertEqual(self.patio('polished diorite columns, deepslate brick cornice').cornice, 'deepslate_bricks')
        self.assertEqual(self.patio('polished diorite columns, with a cornice').cornice, 'yes')
        self.assertEqual(self.patio('polished diorite columns').cornice, '')

    def test_mistakes(self):
        for rest, says in (('chiseled stone brick bases', "a column's"),
                           ('polished diorite columns, bases and capitals', 'which block'),
                           ('polished diorite columns, stone brick bases, stone brick bases', 'once')):
            with self.assertRaises(MasonError, msg=rest) as e:
                self.patio(rest)
            self.assertIn(says, str(e.exception))
        with self.assertRaises(MasonError) as e:
            compile_text('box: 7 wide, 5 deep, 4 tall\npatio: front, 2 deep, roofed, cornice')
        self.assertIn('flat roof', str(e.exception))


if __name__ == '__main__':
    unittest.main()
