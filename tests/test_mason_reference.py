"""Tests for Mason's reference as data (blockrender/mason/reference.py,
`python -m blockrender.mason reference`), which the live editor's
Reference pane reads.

    python -m pytest -q tests/test_mason_reference.py
"""
import io
import json
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text   # noqa: E402
from blockrender.mason.cli import main as mason_main   # noqa: E402
from blockrender.mason.reference import ladder, reference, steps_adding, words_table   # noqa: E402
from blockrender.mason.roof import ROOF_STYLES   # noqa: E402
from blockrender.mason.words import SAME_AS, WORDS   # noqa: E402
from blockrender.mason.yaml_form import parse_yaml   # noqa: E402

# Words whose example in the Words table Mason does not read on its own line, so
# the reference gives none: a gap to close in the docs or the reader, not here.
NO_EXAMPLE = {'against', 'landing', 'path bridge', 'ship doors', 'hold ports', 'pattern sail'}


def in_scope(example):
    """An example's YAML as a whole file: a building's key goes in the house's entry."""
    if example['scope'] == 'site':
        return example['yaml'] + '\n'
    body = '\n'.join('    ' + r for r in example['yaml'].split('\n'))
    return 'buildings:\n  - name: house\n' + body + '\n'


class Reference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = reference()
        cls.words = cls.ref['words']

    def test_every_word_has_an_entry(self):
        self.assertEqual(list(self.words), list(WORDS))

    def test_every_word_but_one_line_of_another_has_a_summary(self):
        missing = {w for w, e in self.words.items() if not e.get('summary')}
        self.assertEqual(missing, {'against'})          # read onto `at:`; the reference says so
        self.assertEqual(self.words['against']['line_of'], 'at')

    def test_every_example_reads_as_the_yaml_form(self):
        """Each example, in its scope, is read by Mason's YAML reader and each
        word's own reader (parse_yaml runs them): it is what Mason accepts."""
        missing = {w for w, e in self.words.items() if 'example' not in e}
        self.assertEqual(missing, NO_EXAMPLE)
        for w, e in self.words.items():
            if 'example' in e:
                with self.subTest(word=w):
                    facts = parse_yaml(in_scope(e['example']), 'example.mason.yaml')
                    said = {k.split(' ')[0] if k[-1].isdigit() else k for b in facts.values() for k in b}
                    self.assertIn(e.get('line_of', w), said)

    def test_a_house_examples_build(self):
        """The examples of the words a house is made of build, in a house."""
        house = 'buildings:\n  - name: house\n    box: {wide: 7, deep: 5, tall: 4, tall upstairs: 2}\n    storeys: 2\n'
        for w in ('walls', 'corners', 'door', 'windows', 'roof', 'chimney', 'patio', 'cellar', 'dormers'):
            ex = self.words[w]['example']
            text = house + '\n'.join('    ' + r for r in ex['yaml'].split('\n')) + '\n'
            if w == 'dormers':
                text += '    roof: {style: gable, block: oak}\n'
            with self.subTest(word=w):
                try:
                    compile_text(text, 'example.mason.yaml')
                except MasonError as err:
                    self.fail(f'{w}: {err}')

    def test_roof(self):
        roof = self.words['roof']
        self.assertTrue(roof['summary'].startswith('Optional. A roof on the box: a style and a block.'))
        self.assertEqual(roof['example'], {'yaml': 'roof: {style: gable, block: oak}', 'mason': 'roof: gable, oak',
                                           'scope': 'building'})
        style = next(k for k in roof['keys'] if k['key'] == 'style')
        self.assertEqual(style['choices'], list(ROOF_STYLES))
        pitch = next(k for k in roof['keys'] if k['key'] == 'pitch')
        self.assertEqual(pitch['choices'], ['low', 'normal', 'steep'])   # and its rise, 1/2, 1 or 2
        self.assertNotIn('steep', [k['key'] for k in roof['keys']])
        self.assertIn({'title': 'How a spire in stages is built', 'anchor': 'how-a-spire-in-stages-is-built'},
                      roof['see'])
        self.assertIn('2', roof['steps'])                 # step 2: the gable

    def test_aliases_scope_and_steps(self):
        self.assertIn('porch', self.words['patio']['aliases'])
        self.assertEqual(sorted(self.words['patio']['aliases']), sorted(k for k, v in SAME_AS.items() if v == 'patio'))
        self.assertEqual(self.words['theme']['scope'], 'site')
        self.assertEqual(self.words['roof']['scope'], 'building')
        self.assertEqual(self.words['dormers']['steps'], ['39'])
        step = self.ref['steps']['39']
        self.assertEqual(step['stem'], 'step39_dormers')
        self.assertEqual(step['builds_on'], '38')
        self.assertTrue(step['what'].startswith('the step 38 house with two dormers'))

    def test_a_group_key_has_its_own_keys(self):
        groups = [k for e in self.words.values() for k in e['keys'] if k['kinds'] == ['group']]
        self.assertTrue(groups)
        self.assertTrue(all(k['keys'] for k in groups))

    def test_steps_adding_follows_what_each_builds_on(self):
        steps = [{'step': '1', 'builds_on': None, 'words': ['box', 'site']},
                 {'step': '2', 'builds_on': '1', 'words': ['box', 'roof', 'site']},
                 {'step': '3', 'builds_on': '1', 'words': ['box', 'site', 'walls']},
                 {'step': '4', 'builds_on': None, 'words': ['box', 'patio', 'site'], 'says': ['patio']}]
        self.assertEqual(steps_adding(steps), {'box': ['1'], 'site': ['1'], 'roof': ['2'], 'walls': ['3'],
                                               'patio': ['4']})
        steps = ladder()
        self.assertTrue(all(s['what'] for s in steps))
        by = {s['step']: s for s in steps}
        self.assertEqual(by['79b']['builds_on'], '79')          # 'Refinement after step 79: ...'
        self.assertEqual(by['74']['says'], ['patio'])

    def test_words_table_rows_name_words_as_mason_knows_them(self):
        rows = words_table('## Words\n\n| Word | Example | Means |\n|---|---|---|\n'
                           '| `chest walls` | `chest walls: left 4 to 11` | With `vault:`. |\n## Next\n'
                           '| `roof` | x | not in the table |\n')
        self.assertEqual(list(rows), ['chest wall'])

    def test_command(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(mason_main(['reference', '--json', 'roof', 'porch']), 0)
        got = json.loads(out.getvalue())
        self.assertEqual(list(got['words']), ['roof', 'patio'])
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(mason_main(['reference', 'dormers']), 0)
        self.assertIn('YAML:  dormers: 2 at the front', out.getvalue())
        with redirect_stderr(io.StringIO()):
            self.assertEqual(mason_main(['reference', 'nope']), 1)


if __name__ == '__main__':
    unittest.main()


class Groups(unittest.TestCase):
    """Every word is in exactly one group of the live editor's list."""

    @classmethod
    def setUpClass(cls):
        from blockrender.mason import reference as ref_mod
        cls.mod = ref_mod
        cls.ref = reference()

    def test_every_word_once(self):
        listed = [w for g in self.ref['groups'] for w in g['words']]
        self.assertEqual(len(listed), len(set(listed)))
        self.assertEqual(set(listed), set(WORDS))
        for g in self.ref['groups']:
            self.assertEqual(sorted(w for s in g['sets'] for w in s), sorted(g['words']))
            for w in g['words']:
                self.assertEqual(self.ref['words'][w]['group'], g['id'])

    def test_groups_known_and_other_last(self):
        ids = [g for g, _ in self.mod.GROUPS]
        self.assertEqual(ids[-1], 'other')
        self.assertTrue(set(self.mod.MODULE_GROUP.values()) <= set(ids))
        self.assertEqual([g['id'] for g in self.ref['groups']], [g for g in ids if any(x['id'] == g for x in self.ref['groups'])])

    def test_no_stale_module_names(self):
        modules = {getattr(r, '__module__', '').rsplit('.', 1)[-1] for r in WORDS.values()}
        self.assertEqual(set(self.mod.MODULE_GROUP) - modules, set())

    def test_unnamed_module_is_other(self):
        reader = type('R', (), {'__module__': 'blockrender.mason.not_a_module'})
        self.assertEqual(self.mod.group_of(reader), 'other')

    def test_some_groups(self):
        w = self.ref['words']
        self.assertEqual((w['roof']['group'], w['door']['group'], w['site']['group'], w['patio']['group'],
                          w['furniture']['group'], w['ship']['group']),
                         ('roof', 'openings', 'site', 'outside', 'inside', 'structures'))
