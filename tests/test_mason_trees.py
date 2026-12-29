"""Tests for trees in the yard (blockrender/mason/plots.py; `trees: oak,
6 from left, 17 from front, seed 3`): step 130, the stable's shade oaks
and the cliff dock's clifftop trees.

    python -m pytest -q tests/test_mason_trees.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, STYLE)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.plots import Tree, tree_cells, tree_height     # noqa: E402
from blockrender.world import World                                   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
YARD = 'site: 1x1 chunks\nyard: grass\n'


class Step130Trees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STEPS, 'step130_trees.mason.yaml'))

    def test_three_trees(self):
        trees = [t for t in self.b.yard_things if isinstance(t, Tree)]
        self.assertEqual([(t.kind, t.x, t.z, t.seed) for t in trees],
                         [('oak', 4, 4, 1), ('oak', 26, 4, 3), ('birch', 27, 11, 6)])
        w = self.b.world
        for t in trees:
            log = 'birch_log' if t.kind == 'birch' else 'oak_log'
            h = tree_height(t.seed, t.kind == 'birch')
            self.assertEqual([w.get(t.x, y, t.z).name for y in range(h)], [log] * h)
            self.assertTrue(w.get(t.x, h, t.z).name.endswith('_leaves'))     # leaves over the trunk

    def test_the_line_and_yaml_agree(self):
        line = compile_text(YARD + 'trees: oak, 5 from left, 6 from front, seed 2\n')
        yaml = compile_text('site: 1x1 chunks\nyard: grass\ntrees:\n  - {kind: oak, left: 5, front: 6, seed: 2}\n',
                            src='t.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(yaml.world.items()))

    def test_refused(self):
        for text, words in ((YARD + 'trees: oak, 5 from left\n', 'from the left and from the front'),
                            (YARD + 'trees: willow, 5 from left, 5 from front\n', 'oak or birch'),
                            (YARD + 'trees: oak, 15 from left, 5 from front\nstores: 1 wide, 1 deep, 15 from left, '
                                    '5 from front, barrels\n', 'run into'),
                            (YARD + 'trees: oak, 20 from left, 5 from front\n', 'off the site')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


class TheCastleKitsTree(unittest.TestCase):
    def test_cell_for_cell_with_parts_tree(self):
        from castlekit import parts
        from castlekit.canvas import Canvas
        for seed in range(1, 7):
            w = World()
            roles = {'tree_log': 'oak_log', 'tree_leaves': 'oak_leaves'}
            parts.tree(Canvas(w, (0, 0, 0), 0, lambda r: roles[r]),
                       8, 0, 8, seed=seed)
            mine = {(x, y, z): 'oak_log' if p == 'log' else 'oak_leaves' for x, y, z, p in tree_cells(Tree(8, 8, seed))}
            mine.update({(8, y, 8): 'oak_log' for y in range(tree_height(seed))})
            self.assertEqual({k: v.name for k, v in w.items()}, mine, seed)


class GreymantleTrees(unittest.TestCase):
    def test_the_stables_shade_oaks(self):
        b = compile_file(os.path.join(STYLE, 'stable', 'stable.mason.yaml'))
        self.assertEqual(sorted((t.x, t.z, t.seed) for t in b.yard_things if isinstance(t, Tree)), [(6, 17, 3), (10, 9, 5)])

    def test_the_docks_clifftop_trees(self):
        b = compile_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'mason', 'cliff_dock_form.mason'))
        trees = [t for t in b.yard_things if isinstance(t, Tree)]
        self.assertEqual(len(trees), 5)
        self.assertEqual(b.world.get(30, 0, 24).name, 'oak_log')          # dock.py's (24, 8) on the clifftop


if __name__ == '__main__':
    unittest.main()
