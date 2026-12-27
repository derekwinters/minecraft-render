"""Tests for Mason's YAML form (blockrender/mason/yaml_form.py, the
YAML-subset reader yaml_subset.py, `python -m blockrender.mason to-yaml`):
step 113, and every .mason file's .mason.yaml twin (step 83's, written
by hand, and every greymantle module's, written by to-yaml).

    python -m pytest -q tests/test_mason_yaml.py
"""
import glob
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.__main__ import main as mason_main              # noqa: E402
from blockrender.mason.words import parse                              # noqa: E402
from blockrender.mason.yaml_form import WRITTEN, parse_yaml, to_yaml            # noqa: E402
from blockrender.mason.yaml_subset import Mapping, Scalar, Sequence, YamlError, load   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
COTTAGE = os.path.join(ROOT, 'scenes', 'greymantle', 'farmhouse_ranch', 'cottage')
GREYMANTLE_TWINS = [os.path.join(ROOT, 'scenes', 'greymantle', *p) for p in
                    (('tall-tower-house', 'tall_tower_house'), ('bank', 'bank_small'), ('watch-tower', 'watch_tower'))]
EVERY = sorted(f for f in glob.glob(os.path.join(ROOT, 'scenes', '**', '*.mason'), recursive=True)
               if os.sep + 'themes' + os.sep not in f)


def blocks(b):
    return sorted((k, v.name, sorted(v.props.items())) for k, v in b.world.items())


def yaml_build(text, name='house.mason.yaml'):
    return compile_text(text, name)


def said(facts):
    """{building: {word: (value as written, word as written)}}: the facts
    without their line numbers."""
    return {name: {w: (f[2], f[3]) for w, f in mine.items()} for name, mine in facts.items()}


class Subset(unittest.TestCase):
    def test_mappings_sequences_and_flow(self):
        root = load('a: 1   # note\nb:\n  - x, y\n  - c: {p: 2, q: "r, s"}\n    d: [e, f]\n')
        self.assertIsInstance(root, Mapping)
        (a, av), (b, bv) = root.items
        self.assertEqual((a.text, av.text, av.line), ('a', '1', 1))
        self.assertIsInstance(bv, Sequence)
        self.assertEqual(bv.items[0].text, 'x, y')     # a comma in a plain value is the value's
        m = bv.items[1]
        self.assertEqual([k.text for k, _ in m.items], ['c', 'd'])
        self.assertEqual([(k.text, v.text) for k, v in m.items[0][1].items], [('p', '2'), ('q', 'r, s')])
        self.assertEqual([v.text for v in m.items[1][1].items], ['e', 'f'])
        self.assertEqual(m.items[1][0].line, 5)

    def test_a_list_at_its_keys_indent_and_quotes(self):
        root = load("k:\n- 'it''s'\n- \"a \\\"b\\\"\"\nz: '#not a note'\n")
        self.assertEqual([v.text for v in root.items[0][1].items], ["it's", 'a "b"'])
        self.assertEqual(root.items[1][1].text, '#not a note')

    def test_a_list_in_a_flow_mapping(self):
        m = load('w: {front: [3, 8], tall: 2}\n').items[0][1]
        (f, fv), (t, tv) = m.items
        self.assertIsInstance(fv, Sequence)
        self.assertEqual(([v.text for v in fv.items], tv.text), (['3', '8'], '2'))
        for text in ('a: {b: [1, [2]]}\n', 'a: [[1]]\n', 'a: [{b: 1}]\n'):
            with self.subTest(text), self.assertRaises(YamlError):
                load(text)

    def test_empty(self):
        self.assertIsNone(load('# only a note\n\n'))

    def test_refused(self):
        for text, said in (('a: &x 1\n', 'anchors'), ('a: *x\n', 'anchors'), ('a: !t 1\n', 'tags'),
                           ('a: |\n  b\n', 'block text'), ('a:\n\tb: 1\n', 'tabs'),
                           ('a: b\n  c\n', 'kept on one line'), ('a: 1\na: 2\n', 'already set on line 1'),
                           ('a: {b: {c: 1}}\n', 'one deep'), ('a: {b: 1\n', "'}'"), ('a: "b\n', 'never closed'),
                           ('a: b: c\n', 'colon'), ('just text\n', 'key and a colon'), ('  a: 1\n', 'indented'),
                           ('a: 1\n---\nb: 2\n', 'one document'), ('a:\n  - 1\n  b: 2\n', 'indented differently'),
                           ('a: [b, c\n', "']'"), ('a: {b}\n', 'key and a colon')):
            with self.subTest(text), self.assertRaises(YamlError) as cm:
                load(text)
            self.assertIn(said, cm.exception.msg)

    def test_the_error_names_the_line(self):
        with self.assertRaises(YamlError) as cm:
            load('a: 1\n\n# note\nb: &x\n')
        self.assertEqual(cm.exception.line, 4)

    def test_scalars_keep_their_text(self):
        self.assertEqual(load('a: 007\n').items[0][1], Scalar('007', 1))


class Reading(unittest.TestCase):
    YAML = ('site: 1x1 chunks\n'
            'buildings:\n'
            '  - box: {wide: 7, deep: 5, tall: 4}\n'
            '    roof: gable, oak\n'
            '  - name: shed\n'
            '    box: 3 wide, 2 deep, 3 tall\n'
            '    at: back left\n')
    MASON = 'site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nroof: gable, oak\nshed box: 3 wide, 2 deep, 3 tall\nshed at: back left\n'

    def test_same_facts_as_mason(self):
        self.assertEqual(said(parse_yaml(self.YAML)), said(parse(self.MASON)))
        self.assertEqual(blocks(yaml_build(self.YAML)), blocks(compile_text(self.MASON)))

    def test_line_numbers_are_the_keys(self):
        facts = parse_yaml(self.YAML)
        self.assertEqual(facts['']['site'][0], 1)
        self.assertEqual(facts['']['box'][0], 3)
        self.assertEqual(facts['shed']['at'][0], 7)

    def test_word_as_written_is_masons(self):
        facts = parse_yaml(self.YAML.replace('roof:', 'Roof:'))
        self.assertEqual(facts['shed']['box'][3], 'shed box')
        self.assertEqual(facts['']['roof'][3], 'roof')

    def test_name_house_is_the_house(self):
        text = self.YAML.replace('  - box: {wide', '  - name: house\n    box: {wide')
        self.assertEqual(said(parse_yaml(text)), said(parse(self.MASON)))

    def test_the_house_can_come_later(self):
        text = ('buildings:\n  - name: shed\n    box: 3 wide, 2 deep, 3 tall\n    at: back left\n'
                '  - box: 7 wide, 5 deep, 4 tall\n')
        self.assertEqual(blocks(yaml_build(text)),
                         blocks(compile_text('box: 7 wide, 5 deep, 4 tall\nshed box: 3 wide, 2 deep, 3 tall\n'
                                             'shed at: back left\n')))

    def test_mapping_forms(self):
        for word, mapping, line in (
                ('box', '{wide: 7, deep: 5, tall: 4}', '7 wide, 5 deep, 4 tall'),
                ('at', '{left: 2, front: 3}', '2 from left, 3 from front'),
                ('at', '{corner: back right}', 'back right'),
                ('door', '{wall: front, block: oak, wide: 2, move: 1 left, arched: yes}',
                 'front, oak, 2 wide, 1 left of the middle, arched'),
                ('windows', '{per_wall: 2, tall: 2, block: glass panes}', '2 per wall, 2 tall, glass panes'),
                ('roof', '{style: gable, block: oak, ridge: front to back, steep: no}',
                 'gable, oak, ridge front to back, not steep'),
                ('walls', '{block: stone bricks, foot: cobblestone, upstairs: spruce, weathered: yes}',
                 'stone bricks, cobblestone at the foot, spruce upstairs, weathered'),
                ('storeys', '{count: 2}', '2')):
            with self.subTest(word):
                head = 'buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    storeys: 2\n' if word not in ('box', 'storeys') \
                    else 'buildings:\n  - box: 7 wide, 5 deep, 4 tall\n' if word == 'storeys' else 'buildings:\n  -\n'
                got = parse_yaml(f'{head}    {word}: {mapping}\n')['']
                self.assertEqual(got[word][2], line)

    def test_against_mapping(self):
        text = ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n  - name: room\n    box: 4 wide, 3 deep, 3 tall\n'
                '    at: {against: house, wall: back right}\n')
        self.assertEqual(parse_yaml(text)['room']['at'][2], 'against the house, back right')
        over = text.replace('against: house', 'over: house')
        self.assertEqual(parse_yaml(over)['room']['at'][2], 'over the house, back right')

    def test_a_list_for_a_word_said_twice(self):
        text = ('buildings:\n  - box: 9 wide, 9 deep, 4 tall\n    storeys: 2\n    tower:\n'
                '      - front left, 3 wide, 3 storeys\n      - back right, 3 wide, 3 storeys\n')
        mason = ('box: 9 wide, 9 deep, 4 tall\nstoreys: 2\ntower: front left, 3 wide, 3 storeys\n'
                 'tower: back right, 3 wide, 3 storeys\n')
        self.assertEqual(said(parse_yaml(text)), said(parse(mason)))
        self.assertEqual(parse_yaml(text)['']['tower 2'][0], 6)

    def test_mistakes_name_their_line(self):
        for text, line, msg in (
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    colour: red\n', 3, "unknown word 'colour'"),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    roof: {style: gable, colour: red}\n', 3,
                 "'colour' is not a part of the roof mapping"),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    chimney: {place: left}\n', 3, "write 'chimney:' as the text"),
                ('box: 7 wide, 5 deep, 4 tall\n', 1, "belongs to a building"),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n  - name: shed\n    site: 1x1 chunks\n', 4,
                 'once, at the top'),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n  - box: 3 wide, 3 deep, 3 tall\n', 3, 'two houses'),
                ('buildings:\n  - name: a\n    box: 7 wide, 5 deep, 4 tall\n', 1, 'one building is the house'),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    roof: [gable, oak]\n', 3, 'takes one value'),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    roof:\n', 3, 'needs a value'),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    hearth: yes\n', 3, 'chimney line'),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    door: {wall: front, arched: maybe}\n', 3,
                 'yes or no'),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    roof: gable, 3 wide\n', 3, ''),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    roof: &r gable\n', 3, 'anchors')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                parse_yaml(text, 'h.mason.yaml')
            self.assertTrue(str(cm.exception).startswith(f'h.mason.yaml:{line}: '), str(cm.exception))
            self.assertIn(msg, str(cm.exception))


class EveryMasonFile(unittest.TestCase):
    """Every .mason file in the repo, converted to YAML and read back: the
    same facts, and built, the same blocks."""

    def test_every_file_reads_the_same(self):
        self.assertGreater(len(EVERY), 150)
        for path in EVERY:
            with self.subTest(os.path.relpath(path, ROOT)):
                text = open(path, encoding='utf-8').read()
                src = os.path.basename(path)
                self.assertEqual(said(parse_yaml(to_yaml(text, src), src + '.yaml')), said(parse(text, src)))

    def test_every_file_builds_the_same_blocks(self):
        for path in EVERY:
            with self.subTest(os.path.relpath(path, ROOT)):
                text = open(path, encoding='utf-8').read()
                src, folder = os.path.basename(path), os.path.dirname(path)
                a = compile_text(text, src, folder)
                b = compile_text(to_yaml(text, src), src + '.yaml', folder)
                self.assertEqual(blocks(a), blocks(b))
                self.assertEqual((a.said, a.words), (b.said, b.words))
                for t in a.others:
                    self.assertEqual((a.others[t].said, a.others[t].words), (b.others[t].said, b.others[t].words))


class Twins(unittest.TestCase):
    def test_hand_written_twins_build_the_same(self):
        for base in (os.path.join(STEPS, 'step83_open_to_the_house'), COTTAGE):
            with self.subTest(base):
                a, b = compile_file(base + '.mason'), compile_file(base + '.mason.yaml')
                self.assertEqual(blocks(a), blocks(b))
                self.assertEqual(a.said, b.said)

    def test_greymantle_twins_build_the_same(self):
        """The greymantle YAML twins (to-yaml's): the same blocks as their
        .mason files, every building."""
        for base in GREYMANTLE_TWINS:
            with self.subTest(base):
                a, b = compile_file(base + '.mason'), compile_file(base + '.mason.yaml')
                self.assertEqual(blocks(a), blocks(b))
                self.assertEqual(set(a.others), set(b.others))


TWINS = sorted(f for f in EVERY if os.path.isfile(f + '.yaml'))


class EveryTwin(unittest.TestCase):
    """Every .mason file with a .mason.yaml twin: the two build the same
    block at every cell, and a twin to-yaml wrote (its note says so) is
    exactly what to-yaml writes now, so the two can't drift apart."""

    def test_there_are_twins(self):
        names = {os.path.basename(f) for f in TWINS}
        self.assertGreaterEqual(len([f for f in TWINS if f'{os.sep}greymantle{os.sep}' in f]), 31)
        self.assertTrue({'watch_tower.mason', 'keep.mason', 'path.mason', 'step83_open_to_the_house.mason'} <= names)

    def test_twins_build_the_same_blocks(self):
        for path in TWINS:
            with self.subTest(os.path.relpath(path, ROOT)):
                a, b = compile_file(path), compile_file(path + '.yaml')
                self.assertEqual(blocks(a), blocks(b))
                self.assertEqual(set(a.others), set(b.others))
                for t in a.others:
                    self.assertEqual(blocks(a.others[t]) if hasattr(a.others[t], 'world') else None,
                                     blocks(b.others[t]) if hasattr(b.others[t], 'world') else None)

    def test_written_twins_are_to_yamls_text(self):
        written = [f for f in TWINS if WRITTEN in open(f + '.yaml', encoding='utf-8').read()]
        self.assertTrue({f for f in TWINS if f'{os.sep}greymantle{os.sep}' in f} <= set(written))
        for path in written:
            with self.subTest(os.path.relpath(path, ROOT)):
                text = open(path, encoding='utf-8').read()
                self.assertEqual(to_yaml(text, os.path.basename(path)), open(path + '.yaml', encoding='utf-8').read(),
                                 f'stale: python -m blockrender.mason to-yaml {os.path.relpath(path, ROOT)} '
                                 f'-o {os.path.relpath(path, ROOT)}.yaml')


class StartHere(unittest.TestCase):
    def test_the_docs_first_example_builds(self):
        """docs/tools/mason.md's 'Start here' file: three buildings, each where its at: says."""
        text = open(os.path.join(ROOT, 'docs', 'tools', 'mason.md'), encoding='utf-8').read()
        example = text.split('## Start here', 1)[1].split('```yaml\n', 1)[1].split('```', 1)[0]
        b = compile_text(example, 'house.mason.yaml', os.path.join(ROOT, 'scenes', 'greymantle'))
        self.assertEqual(set(b.others), {'shed', 'belfry'})
        self.assertEqual(b.others['belfry'].roof.stages, ((3, 0, None), (3, 1, None), (3, 2, None), (3, 3, None)))


class Step113Yaml(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step113_yaml.mason.yaml'))

    def test_four_buildings(self):
        self.assertEqual(list(self.b.others), ['shed', 'room', 'workshop'])
        w = self.b.others['workshop'].box
        self.assertEqual((w.width, w.depth, w.x1, w.z0), (6, 4, 28, 3))
        self.assertEqual(self.b.others['workshop'].said['roof'], 'gable, spruce, ridge front to back')

    def test_the_step_83_house_as_it_was(self):
        a = compile_file(os.path.join(STEPS, 'step83_open_to_the_house.mason'))
        self.assertEqual((a.box.x0, a.box.z0), (self.b.box.x0, self.b.box.z0))
        self.assertEqual(a.said | {'site': '2x1 chunks'}, self.b.said)


class ToYamlCommand(unittest.TestCase):
    def test_prints_and_writes(self):
        path = os.path.join(STEPS, 'step83_open_to_the_house.mason')
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(mason_main(['to-yaml', path]), 0)
        self.assertIn('buildings:\n  - name: house\n', out.getvalue())
        self.assertIn('  - name: room\n    box: {wide: 5, deep: 3, tall: 3}\n', out.getvalue())
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, 'house.mason.yaml')
            self.assertEqual(mason_main(['to-yaml', path, '-o', target]), 0)
            self.assertEqual(blocks(compile_file(target)), blocks(compile_file(path)))

    def test_quotes_what_needs_them(self):
        y = to_yaml('box: 7 wide, 5 deep, 4 tall\nroof: gable, oak\n')
        self.assertIn('    roof: gable, oak\n', y)

    def test_box_and_at_as_their_mappings(self):
        y = to_yaml('box: 7 wide, 5 deep, 4 tall\nat: 2 from left, 3 from front\nshed box: 3 wide, 2 deep, 3 tall\n'
                    'shed at: against the house, back right\nroom box: 4 wide, 3 deep, 3 tall\nroom at: back left\n', 'h.mason')
        for row in ('box: {wide: 7, deep: 5, tall: 4}', 'at: {left: 2, front: 3}', 'box: {wide: 3, deep: 2, tall: 3}',
                    'at: {against: house, wall: back right}', 'box: {wide: 4, deep: 3, tall: 3}', 'at: back left'):
            self.assertIn(f'    {row}\n', y)

    def test_notes_are_carried(self):
        text = ('# A house.\n\nsite: 1x1 chunks   # one plot\nbox: 7 wide, 5 deep, 4 tall   # BODY_W 7\n'
                '# the roof, from the Python\nroof: gable, oak\nshed box: 3 wide, 2 deep, 3 tall   # SHED\n'
                'windows: 2 per wall   # ' + 'a long note ' * 12 + '\n# the end\n')
        y = to_yaml(text, 'h.mason')
        self.assertTrue(y.startswith('# A house.\n# Written from h.mason by `python -m blockrender.mason to-yaml`.\n'
                                     'site: 1x1 chunks                     # one plot\n\nbuildings:\n'), y)
        self.assertIn('    box: {wide: 7, deep: 5, tall: 4}   # BODY_W 7\n    # the roof, from the Python\n'
                      '    roof: gable, oak\n', y)
        self.assertIn('\n  - name: shed\n    box: {wide: 3, deep: 2, tall: 3}   # SHED\n', y)
        self.assertIn('    # a long note', y)                         # too long to follow its key: over it
        self.assertIn('\n    windows: 2 per wall\n', y)
        self.assertTrue(all(len(r) <= 110 for r in y.splitlines()))
        self.assertTrue(y.endswith('\n\n# the end\n'))
        self.assertEqual(said(parse_yaml(y, 'h.mason.yaml')), said(parse(text, 'h.mason')))

    def test_check_names_stale_twins(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, 'house.mason')
            with open(src, 'w', encoding='utf-8') as f:
                f.write('box: 7 wide, 5 deep, 4 tall\nroof: gable\n')
            self.assertEqual(mason_main(['to-yaml', src, '-o', src + '.yaml']), 0)
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(mason_main(['to-yaml', '--check', d]), 0)
            with open(src, 'a', encoding='utf-8') as f:
                f.write('door: front\n')
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(mason_main(['to-yaml', '--check', d]), 1)
            self.assertIn('house.mason.yaml: stale', out.getvalue())
            with open(src + '.yaml', 'w', encoding='utf-8') as f:   # a twin written by hand: left to the tests
                f.write('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n')
            with redirect_stdout(io.StringIO()):
                self.assertEqual(mason_main(['to-yaml', '--check', src]), 0)

    def test_a_swap_is_written_as_a_mapping(self):
        text = 'theme: timber\nbox: 7 wide, 5 deep, 4 tall\nroof: gable\nswaps: calcite with quartz, spruce with dark oak\n'
        y = to_yaml(text, 'house.mason')
        self.assertIn('swaps: {calcite: quartz, spruce: dark oak}\n', y)
        self.assertTrue(y.index('swaps:') < y.index('buildings:'))   # said once, at the top
        self.assertEqual(said(parse_yaml(y, 'house.mason.yaml')), said(parse(text, 'house.mason')))
        self.assertEqual(blocks(compile_text(y, 'house.mason.yaml')), blocks(compile_text(text, 'house.mason')))
        self.assertEqual(blocks(compile_text(y.replace('{calcite: quartz, spruce: dark oak}',
                                                       '[calcite with quartz, spruce with dark oak]'),
                                             'house.mason.yaml')), blocks(compile_text(text, 'house.mason')))


if __name__ == '__main__':
    unittest.main()
