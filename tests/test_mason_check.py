"""Tests for checking a building file before it is built
(blockrender/mason/check.py, and `python -m blockrender.mason build`
saying every mistake at once): one test per kind of mistake in the YAML
form, a few in the line form, and every building file in the repo passing
unchanged.

    python -m unittest tests.test_mason_check
"""
import glob
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason.check import check_file, check_lines, check_yaml   # noqa: E402
from blockrender.mason.cli import main as mason_main                     # noqa: E402

SRC = 'house.mason.yaml'
with open(os.path.join(ROOT, 'scenes', 'examples', 'mason', 'step113_yaml.mason.yaml'), encoding='utf-8') as fh:
    BASE = fh.read()       # the house, the shed (line 22), the room and the workshop
SHED_WALLS = '    walls: spruce'


def changed(old, new):
    assert old in BASE, old
    return BASE.replace(old, new, 1)


def said(text, src=SRC):
    return [str(p) for p in check_yaml(text, src)]


class YamlMistakes(unittest.TestCase):
    def one(self, text, *parts):
        got = said(text)
        self.assertEqual(len(got), 1, got)
        for part in parts:
            self.assertIn(part, got[0])
        return got[0]

    def test_the_step_113_file_passes(self):
        self.assertEqual(said(BASE), [])

    def test_misspelled_top_key(self):
        self.one(changed('yard: grass', 'yrad: grass'), f'{SRC}:9:1:', 'at the top of the file',
                 "unknown key 'yrad'", "Did you mean 'yard'?", 'Keys at the top: theme,')

    def test_misspelled_buildings_list(self):
        self.one(changed('buildings:', 'buildngs:'), f'{SRC}:11:1:', "Did you mean 'buildings'?")

    def test_misspelled_building_key(self):
        self.one(changed(SHED_WALLS, '    windwos: 2\n' + SHED_WALLS), f'{SRC}:25:5:', 'in the shed',
                 "'windwos:'", "Did you mean 'windows'?", "A building's keys: box")

    def test_misspelled_part_of_a_mapping(self):
        self.one(changed('box: {wide: 7, deep: 5, tall: 4}', 'box: {widht: 7, deep: 5, tall: 4}'),
                 f'{SRC}:14:11:', 'in the house', "'widht' is not a part of the box mapping",
                 "Did you mean 'wide'?", 'Its parts: wide, deep, tall')

    def test_a_word_where_a_number_goes(self):
        self.one(changed('box: {wide: 7, deep: 5, tall: 4}', 'box: {wide: wide, deep: 5, tall: 4}'),
                 f'{SRC}:14:', "'wide:' is a number of blocks", "not 'wide'")

    def test_a_negative_number(self):
        self.one(changed(SHED_WALLS, '    storeys: -1\n' + SHED_WALLS), f'{SRC}:25:5:', 'in the shed',
                 "'storeys:'", "not '-1'")

    def test_a_list_where_a_number_goes(self):
        self.one(changed('box: {wide: 7, deep: 5, tall: 4}', 'box: {wide: [7, 8], deep: 5, tall: 4}'),
                 f'{SRC}:14:', "'wide:' in the box mapping is one value, not a list", '{wide: 7, deep: 5, tall: 4}')

    def test_a_list_where_one_value_goes(self):
        self.one(changed(SHED_WALLS, '    walls: [spruce, oak]'), f'{SRC}:25:5:', 'in the shed',
                 "'walls:' takes one value")

    def test_unknown_roof_style(self):
        self.one(changed('roof: {style: shed, block: spruce}', 'roof: {style: pointy, block: spruce}'),
                 f'{SRC}:27:', 'in the shed', "'pointy' is not a roof style", 'Roof styles: gable, hip')

    def test_misspelled_roof_style(self):
        self.one(changed('roof: {style: shed, block: spruce}', 'roof: {style: gabel, block: spruce}'),
                 "Did you mean 'gable'?")

    def test_unknown_block(self):
        self.one(changed(SHED_WALLS, '    walls: chese'), f'{SRC}:25:5:', 'in the shed', "'walls:'",
                 "no block called 'chese'", "Did you mean 'chest'?")

    def test_against_a_building_not_in_the_file(self):
        self.one(changed('at: {against: house, wall: back right}', 'at: {against: barn, wall: back right}'),
                 f'{SRC}:31:', 'in the room', "no building called 'barn' to stand against",
                 'Buildings in this file: house, shed, room, workshop')

    def test_over_a_building_not_in_the_file(self):
        self.one(changed('at: {against: house, wall: back right}', 'at: {over: shde, wall: back right}'),
                 "no building called 'shde' to stand over", "Did you mean 'shed'?")

    def test_open_to_a_building_not_in_the_file(self):
        self.one(changed('open to: house', 'open to: hall'), f'{SRC}:37:14:', "'open to:'",
                 "no building called 'hall' to open into")

    def test_on_the_bridge_with_no_bridge(self):
        self.one(changed('at: {corner: front right}', 'at: on the bridge'), f'{SRC}:41:', 'in the workshop',
                 "the house has no 'bridge:' key")

    def test_two_buildings_with_one_name(self):
        self.one(changed('  - name: workshop', '  - name: shed'), f'{SRC}:39:11:',
                 "two buildings called 'shed': the other is on line 22")

    def test_a_key_said_twice(self):
        self.one(changed(SHED_WALLS, SHED_WALLS + '\n    walls: oak planks'), f'{SRC}:26:5:', 'in the shed',
                 "'walls' is already set on line 25")

    def test_a_key_said_twice_under_two_names(self):
        self.one(changed(SHED_WALLS, '    storeys: 1\n    stories: 1\n' + SHED_WALLS), f'{SRC}:26:5:',
                 'in the shed', 'says again what line 25 says')

    def test_a_tab(self):
        self.one(changed(SHED_WALLS, '\twalls: spruce'), f'{SRC}:25:1:', 'in the shed', 'not tabs')

    def test_a_bad_indent(self):
        self.one(changed(SHED_WALLS, '      walls: spruce'), f'{SRC}:25:', 'indented under line 24')

    def test_an_empty_file(self):
        self.one('', f'{SRC}:1:', 'the file is empty', "'buildings:'")
        self.one('# only a note\n', 'the file is empty')

    def test_a_site_word_in_a_building(self):
        self.one(changed(SHED_WALLS, '    site: 1x1 chunks\n' + SHED_WALLS), f'{SRC}:25:5:', 'in the shed',
                 'at the top of the file, not on the shed')

    def test_a_building_word_at_the_top(self):
        self.one(changed('site: 2x1 chunks', 'site: 2x1 chunks\nroof: gable, oak'), f'{SRC}:9:1:',
                 "'roof:' belongs to a building")

    def test_a_line_form_key(self):
        self.one(changed(SHED_WALLS, '    shed walls: spruce'), f'{SRC}:25:5:', 'in the shed',
                 "write 'walls:'")

    def test_a_line_form_key_for_another_building(self):
        self.one(changed(SHED_WALLS, '    room walls: spruce'), "write 'walls:'", "in the entry '- name: room'")

    def test_a_part_of_another_word(self):
        self.one(changed(SHED_WALLS, '    hearth: yes\n' + SHED_WALLS), f'{SRC}:25:5:',
                 'the hearth goes on the chimney line')

    def test_misspelled_newer_words_and_parts(self):
        self.one(changed('yard: grass', 'tress: oak, 6 from left, 17 from front, seed 3\nyard: grass'),
                 "Did you mean 'trees'?")
        self.one(changed('yard: grass', 'swp: oak with spruce\nyard: grass'), "Did you mean 'swap'?")
        self.one(changed(SHED_WALLS, '    walls: {block: spruce, pilastres: 3}'), "Did you mean 'pilasters'?")
        self.one(changed('roof: {style: shed, block: spruce}', 'roof: {style: flat, block: spruce, belfy: 2}'),
                 "Did you mean 'belfry'?")
        self.assertEqual(said(changed('yard: grass', 'trees: oak, 6 from left, 17 from front, seed 3\n'
                                                     'swap: oak with spruce\nyard: grass')), [])

    def test_frontispiece_and_wall_slits(self):
        self.one(changed(SHED_WALLS, '    frontspiece: 5 wide, 4 tall\n' + SHED_WALLS), "Did you mean 'frontispiece'?")
        room = 'windows: {per wall: 1, block: glass panes}\n    roof: shed'
        slits = ('windows:\n      per wall: 1\n      block: glass panes\n      slits:\n        all round: [1]\n'
                 '        rows: [1]\n        tall: 1\n        open: yes\n    roof: shed')
        self.assertEqual(said(changed(room, slits)), [])
        self.one(changed(room, slits.replace('      slits:', '      slitz:')), "Did you mean 'slits'?")
        self.one(changed(room, slits.replace('        rows:', '        rwos:')), 'in the room', "Did you mean 'rows'?")

    def test_several_mistakes_at_once(self):
        text = (changed('yard: grass', 'yrad: grass').replace(SHED_WALLS, '    windwos: 2\n    walls: chese')
                .replace('roof: {style: gable, block: spruce, ridge', 'roof: {style: pointy, block: spruce, ridge'))
        got = said(text)
        self.assertEqual([g.split(': ', 1)[0] for g in got],
                         [f'{SRC}:9:1', f'{SRC}:25:5', f'{SRC}:26:5', f'{SRC}:47:19'])


class LineMistakes(unittest.TestCase):
    TEXT = ('box: 7 wide, 5 deep, 4 tall\nwalls: chese\nroof: pointy, oak\n'
            'shed box: 3 wide, 2 deep, 3 tall\nshed windwos: 1 per wall\n'
            'shed at: against the barn, back right\nshed open to: hall\n')

    def test_every_mistake_in_the_line_form(self):
        got = [str(p) for p in check_lines(self.TEXT, 'house.mason')]
        self.assertEqual(len(got), 5, got)
        self.assertIn("house.mason:2:1: 'walls:': there is no block called 'chese'", got[0])
        self.assertIn("'pointy' is not a roof style", got[1])
        self.assertIn("house.mason:5:6: in the shed, 'windwos:'", got[2])
        self.assertIn("Did you mean 'windows'?", got[2])
        self.assertIn("no building called 'barn' to stand against", got[3])
        self.assertIn("no building called 'hall' to open into", got[4])

    def test_an_empty_line_file(self):
        self.assertIn('the file is empty', str(check_lines('', 'house.mason')[0]))


class TheCommand(unittest.TestCase):
    def run_main(self, *args):
        err = io.StringIO()
        with redirect_stderr(err):
            code = mason_main(list(args))
        return code, err.getvalue()

    def test_build_says_each_mistake_on_a_line_and_stops(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, SRC)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(changed('yard: grass', 'yrad: grass').replace(SHED_WALLS, '    walls: chese'))
            code, err = self.run_main('build', path, '--list', '--out', d)
        self.assertEqual(code, 1)
        lines = err.strip().splitlines()
        self.assertEqual(len(lines), 3, err)
        self.assertTrue(lines[0].startswith('error: ') and ':9:1:' in lines[0])
        self.assertIn(':25:5: in the shed', lines[1])
        self.assertEqual(lines[2], '2 mistake(s) in 1 file(s); nothing was built')
        self.assertNotIn('Traceback', err)

    def test_a_missing_builds_on_is_one_line(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, SRC)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(BASE)
            with open(os.path.join(d, 'house.mason.toml'), 'w', encoding='utf-8') as f:
                f.write('builds_on = "step112_nope.mason.yaml"\n')
            self.assertIn('builds_on names', str(check_file(path)[0]))
            code, err = self.run_main('build', path, '--list', '--out', d)
        self.assertEqual(code, 1)
        self.assertIn("house.mason.toml:1: builds_on names 'step112_nope.mason.yaml'", err)
        self.assertNotIn('Traceback', err)

    def test_debug_shows_the_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'missing.mason')
            code, err = self.run_main('build', path, '--list')
            self.assertEqual(code, 1)
            self.assertIn('no such file or folder', err)
            with self.assertRaises(Exception):
                self.run_main('build', path, '--list', '--debug')

    def test_to_yaml_checks_first(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'house.mason')
            with open(path, 'w', encoding='utf-8') as f:
                f.write(LineMistakes.TEXT)
            code, err = self.run_main('to-yaml', path)
        self.assertEqual(code, 1)
        self.assertIn('5 mistake(s) in 1 file(s)', err)


class EveryFileInTheRepo(unittest.TestCase):
    def test_every_building_file_passes(self):
        files = sorted(glob.glob(os.path.join(ROOT, 'scenes', '**', '*.mason'), recursive=True) +
                       glob.glob(os.path.join(ROOT, 'scenes', '**', '*.mason.y*ml'), recursive=True))
        self.assertGreater(len(files), 100)
        for path in files:
            with self.subTest(path=os.path.relpath(path, ROOT)):
                self.assertEqual([str(p) for p in check_file(path)], [])


if __name__ == '__main__':
    unittest.main()
