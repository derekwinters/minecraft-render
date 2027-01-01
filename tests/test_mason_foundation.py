"""The word `foundation:` (foundation.py): raised on a plinth or sunk into
the ground, in its block-style and flow YAML forms and as a Mason line,
its error messages, and the old words `raised:` and `sunk:` it replaced."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.yaml_parts import split   # noqa: E402

HEAD = 'site: 1x1 chunks\nbuildings:\n  - name: house\n    box: {wide: 7, deep: 5, tall: 4}\n'


def yaml(foundation):
    return compile_text(HEAD + foundation, 'house.mason.yaml')


class Forms(unittest.TestCase):
    def test_block_style(self):
        b = yaml('    foundation:\n      type: raised   # a note\n      height: 2\n      block: stone bricks\n'
                 '      steps: cobblestone\n      set into ground: yes\n')
        p = b.plinth
        self.assertEqual((p.height, p.block, p.steps, p.into, b.sunk, b.box.base),
                         (2, 'stone_bricks', 'cobblestone', True, 0, 2))
        self.assertEqual(b.world.get(7, 0, b.box.z0 - 2).name, 'cobblestone_stairs')   # the lowest step

    def test_flow_is_the_same(self):
        flow = yaml('    foundation: {type: raised, height: 1, block: cobblestone}\n')
        block = yaml('    foundation:\n      type: raised\n      height: 1\n      block: cobblestone\n')
        line = compile_text('site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nfoundation: raised, 1 high, cobblestone\n')
        self.assertEqual(sorted(flow.world.items()), sorted(block.world.items()))
        self.assertEqual(sorted(flow.world.items()), sorted(line.world.items()))

    def test_the_block_from_the_theme(self):
        self.assertEqual(yaml('    foundation: {type: raised, height: 1}\n').plinth.block, 'cobblestone')
        b = compile_text('theme: greymantle\n' + HEAD + '    foundation: {type: raised, height: 1}\n', 'house.mason.yaml')
        self.assertEqual(b.plinth.block, 'cobblestone')

    def test_sunk(self):
        b = yaml('    foundation:\n      type: sunk\n      height: 2\n')
        self.assertEqual((b.plinth, b.sunk, b.box.base), (None, 2, -2))

    def test_a_sunk_one_is_said_by_its_depth(self):
        from blockrender.mason.labels import line
        b = yaml('    foundation: {type: sunk, height: 1}\n')
        self.assertEqual(b.said['foundation'], 'sunk, 1 deep')
        self.assertTrue(line(b, 'foundation').startswith('foundation: sunk, 1 deep'))
        self.assertEqual(yaml('    foundation: {type: raised, height: 1}\n').said['foundation'], 'raised, 1 high')
        for said in ('sunk, 1 deep', 'sunk, 1 high', 'sunk, 1 block', 'sunk, height 1'):
            self.assertEqual(compile_text(f'box: 7 wide, 5 deep, 4 tall\nfoundation: {said}\n').sunk, 1, said)

    def test_to_yaml_splits_the_line(self):
        self.assertEqual(split('foundation', 'raised, 1 high, cobblestone, stone brick steps, set into the ground'),
                         [('type', 'raised'), ('height', '1'), ('block', 'cobblestone'), ('steps', 'stone brick'),
                          ('set into ground', 'yes')])
        self.assertEqual(split('foundation', 'sunk, 1 deep'), [('type', 'sunk'), ('height', '1')])
        self.assertIsNone(split('foundation', 'sunk, 1 high'))   # written as it is: it doesn't read back the same


class Errors(unittest.TestCase):
    def check(self, foundation, *said):
        with self.assertRaises(MasonError) as cm:
            yaml(foundation)
        for s in said:
            self.assertIn(s, str(cm.exception))

    def test_unknown_type(self):
        self.check('    foundation: {type: floating, height: 1}\n', "type is raised or sunk, not 'floating'")

    def test_no_type(self):
        self.check('    foundation: {height: 1}\n', 'raised or sunk? Give it a type')

    def test_no_height(self):
        self.check('    foundation: {type: raised, block: cobblestone}\n', 'how high is the foundation?')
        self.check('    foundation: {type: sunk}\n', "how deep", "{type: sunk, height: 1}")

    def test_sunk_takes_no_block_steps_or_podium(self):
        for key, value in (('block', 'stone'), ('steps', 'oak'), ('set into ground', 'yes')):
            with self.subTest(key):
                self.check(f'    foundation: {{type: sunk, height: 1, {key}: {value}}}\n',
                           f"a sunk foundation has no {key}", f"leave out '{key}:'")

    def test_foundation_twice(self):
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nfoundation: raised, 1 high\nfoundation: sunk, 1 deep\n')
        self.assertIn('already set', str(cm.exception))

    def test_sunk_with_a_cellar(self):
        with self.assertRaises(MasonError) as cm:
            yaml('    foundation: {type: sunk, height: 1}\n    cellar: 3 tall\n')
        self.assertIn('sunk or have a cellar, not both (the foundation is on line 5)', str(cm.exception))

    def test_the_old_words(self):
        for old, said in (('raised: 1 block on cobblestone', "'raised:' is now 'foundation:'"),
                          ('sunk: 1 block', "'sunk:' is now 'foundation:'")):
            with self.subTest(old):
                self.check(f'    {old}\n', said, 'write it like')
                with self.assertRaises(MasonError) as cm:
                    compile_text(f'box: 7 wide, 5 deep, 4 tall\n{old}\n')
                self.assertIn(said, str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text('box: 7 wide, 5 deep, 4 tall\nshed box: 3 wide, 3 deep, 3 tall\nshed raised: 1\n')
        self.assertIn("'raised:' is now 'foundation:'", str(cm.exception))

    def test_the_old_theme_word(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, 'mine.theme'), 'w') as f:
                f.write('raised: on cobblestone\n')
            with open(os.path.join(d, 'house.mason'), 'w') as f:
                f.write('theme: mine\nbox: 7 wide, 5 deep, 4 tall\n')
            with self.assertRaises(MasonError) as cm:
                compile_file(os.path.join(d, 'house.mason'))
        self.assertIn("in a theme, the block alone: 'foundation: cobblestone'", str(cm.exception))


if __name__ == '__main__':
    unittest.main()
