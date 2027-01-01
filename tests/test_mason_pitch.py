"""Tests for a roof's pitch (blockrender/mason/roof.py, theme.py, patio.py):
`pitch low`, `pitch normal` and `pitch steep`, their rises, the theme's
pitch under the house's, and the old words' messages.

    python -m pytest -q tests/test_mason_pitch.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

BOX = 'box: 7 wide, 5 deep, 4 tall\n'
WIDE = 'box: 9 wide, 7 deep, 4 tall\n'


def blocks(b):
    return {p: (blk.name, tuple(sorted(blk.props.items()))) for p, blk in b.world.items()}


def compile_with(theme_text, text):
    """Compile `text` beside a theme file mine.theme holding `theme_text`."""
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, 'mine.theme'), 'w') as f:
            f.write(theme_text)
        with open(os.path.join(d, 'house.mason'), 'w') as f:
            f.write(text)
        return compile_file(os.path.join(d, 'house.mason'))


class ThreePitches(unittest.TestCase):
    def roof(self, said, box=WIDE):
        return compile_text(box + f'roof: {said}\n')

    def test_normal_is_the_default_all_stairs_a_block_up_for_each(self):
        b = self.roof('gable, oak, pitch normal')
        self.assertEqual(b.roof.pitch, 'normal')
        self.assertEqual(blocks(b), blocks(self.roof('gable, oak')))
        self.assertEqual(b.roof.ridge_y, b.box.top + 4)               # 7 deep: 4 rows in, one up each
        self.assertNotIn('oak_slab', {n for p, (n, _) in blocks(b).items() if p[1] < b.roof.ridge_y})

    def test_steep_two_up_for_each_full_blocks_under_the_stairs(self):
        b = self.roof('gable, oak, pitch steep')
        x, mx = b.box, (b.box.x0 + b.box.x1) // 2
        self.assertEqual((b.roof.pitch, b.roof.ridge_y), ('steep', x.top + 8))   # 4 rows in, the eave level with the top
        self.assertEqual(b.world.get(mx, x.top + 4, x.z0 + 1).name, 'oak_stairs')   # the second row in, 2 up
        self.assertEqual(b.world.get(mx, x.top + 3, x.z0 + 1).name, 'oak_planks')   # a full block under it

    def test_low_half_as_fast_slabs_then_full_blocks(self):
        b = self.roof('hip, oak, pitch low')
        normal = self.roof('hip, oak')
        self.assertEqual(b.roof.pitch, 'low')
        self.assertLess(b.roof.ridge_y, normal.roof.ridge_y)
        names = {n for n, _ in blocks(b).values()}
        self.assertIn('oak_slab', names)
        self.assertNotIn('oak_stairs', names)                          # all slabs and full blocks

    def test_the_three_side_by_side(self):
        ys = [self.roof(f'gable, oak, pitch {p}').roof.ridge_y for p in ('low', 'normal', 'steep')]
        self.assertEqual(ys, sorted(ys))
        self.assertEqual(len(set(ys)), 3)

    def test_the_rise_names_each_pitch(self):
        for rise, name in (('1/2', 'low'), ('1', 'normal'), ('2', 'steep')):
            with self.subTest(rise):
                a, b = self.roof(f'gable, oak, pitch {rise}'), self.roof(f'gable, oak, pitch {name}')
                self.assertEqual(a.roof.pitch, name)
                self.assertEqual(blocks(a), blocks(b))

    def test_either_way_round(self):
        self.assertEqual(blocks(self.roof('gable, oak, steep pitch')), blocks(self.roof('gable, oak, pitch steep')))

    def test_the_yaml_form(self):
        for value, name in (('steep', 'steep'), ('low', 'low'), ('normal', 'normal'), ('2', 'steep'), ('1/2', 'low')):
            with self.subTest(value):
                b = compile_text(f'buildings:\n  - box: {{wide: 9, deep: 7, tall: 4}}\n'
                                 f'    roof: {{style: gable, block: oak, pitch: {value}}}\n', 'h.mason.yaml')
                self.assertEqual(b.roof.pitch, name)
                self.assertEqual(blocks(b), blocks(self.roof(f'gable, oak, pitch {name}')))

    def test_where_a_pitch_does_not_go(self):
        for said, msg in (('flat, oak, pitch steep', "a flat roof doesn't slope"),
                          ('shed, oak, pitch low', "'pitch low' is a hip or gable roof's"),
                          ('gable, oak, pitch steep, pitch low', "say the roof's pitch once"),
                          ('gable, oak, pitch stee', "Did you mean 'steep'?"),
                          ('gable, oak, pitch 45', 'not degrees'),
                          ('gable, oak, pitch 67.5 degrees', 'not degrees')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                self.roof(said)
            self.assertIn(msg, str(cm.exception))


class OldWords(unittest.TestCase):
    """The words a pitch once was stop with its new spelling, text and YAML,
    a house's line and a theme's."""

    def test_a_roof_line(self):
        for said, new in (('steep', 'pitch steep'), ('steeply pitched', 'pitch steep'), ('not steep', 'pitch normal'),
                          ('low pitched', 'pitch low'), ('low-pitched', 'pitch low'), ('half pitch', 'pitch low'),
                          ('half pitched', 'pitch low')):
            with self.subTest(said), self.assertRaises(MasonError) as cm:
                compile_text(BOX + f'roof: hip, oak, {said}\n', 'house.mason')
            self.assertIn(f"house.mason:2: '{said}' is now '{new}', like 'roof: gable, oak, {new}'",
                          str(cm.exception))

    def test_in_front_of_the_style(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'roof: steep gable, oak\n')
        self.assertIn("'steep' is now 'pitch steep'", str(cm.exception))

    def test_a_yaml_key(self):
        for key, new in (('steep: yes', 'pitch: steep'), ('steep: no', 'pitch: normal'),
                         ('low pitched: yes', 'pitch: low')):
            with self.subTest(key), self.assertRaises(MasonError) as cm:
                compile_text(f'buildings:\n  - box: {{wide: 7, deep: 5, tall: 4}}\n'
                             f'    roof: {{style: gable, {key}}}\n', 'h.mason.yaml')
            self.assertIn(f"h.mason.yaml:3: '{key}' is now '{new}', like 'roof: {{style: gable, {new}}}'",
                          str(cm.exception))

    def test_a_theme_line(self):
        with self.assertRaises(MasonError) as cm:
            compile_with('roof: spruce, steep\n', 'theme: mine\n' + BOX + 'roof: gable\n')
        self.assertIn("mine.theme:1: 'steep' is now 'pitch steep', like 'roof: deepslate tiles, pitch steep'",
                      str(cm.exception))


class ThemePitch(unittest.TestCase):
    """A theme's roof line may carry a pitch; the house's own line wins."""

    def test_the_theme_gives_it(self):
        b = compile_with('roof: spruce, pitch steep\n', 'theme: mine\n' + WIDE + 'roof: gable\n')
        self.assertEqual((b.roof.block, b.roof.pitch), ('spruce_stairs', 'steep'))
        self.assertEqual(b.themed['roof'], 'spruce, pitch steep')

    def test_the_house_wins(self):
        for said in ('low', 'normal'):
            with self.subTest(said):
                b = compile_with('roof: spruce, pitch steep\n', 'theme: mine\n' + WIDE + f'roof: gable, pitch {said}\n')
                self.assertEqual(b.roof.pitch, said)
                self.assertNotIn('pitch', b.themed.get('roof', ''))
        b = compile_with('roof: spruce, pitch low\n', 'theme: mine\n' + WIDE + 'roof: gable, pitch steep\n')
        self.assertEqual(b.roof.pitch, 'steep')

    def test_a_low_theme_leaves_a_shed_and_a_spire_normal(self):
        for style in ('shed', 'spire'):
            with self.subTest(style):
                b = compile_with('roof: spruce, pitch low\n', 'theme: mine\nbox: 7 wide, 7 deep, 4 tall\n'
                                 f'roof: {style}\n')
                self.assertEqual(b.roof.pitch, 'normal')
        b = compile_with('roof: spruce, pitch low\n', 'theme: mine\n' + WIDE + 'roof: hip\n')
        self.assertEqual(b.roof.pitch, 'low')

    def test_the_rise_in_a_theme(self):
        b = compile_with('roof: spruce, pitch 2\n', 'theme: mine\n' + WIDE + 'roof: gable\n')
        self.assertEqual(b.roof.pitch, 'steep')


if __name__ == '__main__':
    unittest.main()
