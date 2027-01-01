"""Tests for Mason's YAML form (blockrender/mason/yaml_form.py, the
YAML-subset reader yaml_subset.py, `python -m blockrender.mason to-yaml`
and `to-mason`): step 113, and every building in the repo both ways round.
The repo's buildings are written in YAML (the ladder, every greymantle
module); each is written as Mason lines by to-mason, and those lines (and
the line fixtures in tests/fixtures/mason) go back through to-yaml.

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
from blockrender.mason.check import check_text                         # noqa: E402
from blockrender.mason.__main__ import main as mason_main              # noqa: E402
from blockrender.mason.words import parse                              # noqa: E402
from blockrender.mason.yaml_form import WRITTEN, parse_yaml, to_yaml            # noqa: E402
from blockrender.mason.to_mason import WRITTEN as WRITTEN_MASON, to_mason          # noqa: E402
from blockrender.mason.load import sources                                         # noqa: E402
from blockrender.mason.yaml_subset import Mapping, Scalar, Sequence, YamlError, load   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
FIXTURES = os.path.join(HERE, 'fixtures', 'mason')
CHAPEL = os.path.join(ROOT, 'scenes', 'greymantle', 'chapel', 'chapel.mason.yaml')
EVERY_YAML = sorted(glob.glob(os.path.join(ROOT, 'scenes', '**', '*.mason.y*ml'), recursive=True))


def _line_sources():
    """{path: (Mason lines, src, folder)}: each .mason file's own lines
    (the fixtures, any in scenes/), and each building that was a .mason
    file before YAML became the default (the ladder, the bakery and the
    chapel) written as Mason lines by to-mason from its .mason.yaml, its src
    the .mason name it had. (Every other YAML file goes through to-mason in
    YamlOnly.)"""
    out = {}
    lines = glob.glob(os.path.join(ROOT, 'scenes', '**', '*.mason'), recursive=True) + \
        glob.glob(os.path.join(FIXTURES, '*.mason'))
    for path in lines:
        with open(path, encoding='utf-8') as f:
            out[path] = (f.read(), os.path.basename(path), os.path.dirname(path))
    for path in EVERY_YAML:
        if os.path.dirname(path) != STEPS and os.path.basename(path) not in ('bakery.mason.yaml', 'chapel.mason.yaml'):
            continue
        name = os.path.basename(path).split('.mason')[0] + '.mason'
        with open(path, encoding='utf-8') as f:
            out[path] = (to_mason(f.read(), os.path.basename(path)), name, os.path.dirname(path))
    return {p: v for p, v in sorted(out.items()) if os.sep + 'themes' + os.sep not in p}


EVERY = _line_sources()     # path -> (Mason lines, src, folder)
LADDER_LINES = {p: v for p, v in EVERY.items() if p.endswith('.yaml')}   # the ladder, the bakery, the chapel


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
                ('roof', '{style: gable, block: oak, ridge: front to back, pitch: normal}',
                 'gable, oak, ridge front to back, pitch normal'),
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
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    plan: {shape: round}\n', 3, "write 'plan:' as the text"),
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
    """Every building in the repo in Mason lines (EVERY), converted to YAML
    and read back: the same facts, and built, the same blocks."""

    def test_every_file_reads_the_same(self):
        self.assertGreater(len(EVERY), 200)
        self.assertGreaterEqual(len([p for p in EVERY if p.endswith('.mason')]), 10)   # the line fixtures
        for path, (text, src, _) in EVERY.items():
            with self.subTest(os.path.relpath(path, ROOT)):
                self.assertEqual(said(parse_yaml(to_yaml(text, src), src + '.yaml')), said(parse(text, src)))

    def test_every_file_builds_the_same_blocks(self):
        for path, (text, src, folder) in EVERY.items():
            with self.subTest(os.path.relpath(path, ROOT)):
                a = compile_text(text, src, folder)
                b = compile_text(to_yaml(text, src), src + '.yaml', folder)
                self.assertEqual(blocks(a), blocks(b))
                self.assertEqual((a.said, a.words), (b.said, b.words))
                for t in a.others:
                    self.assertEqual((a.others[t].said, a.others[t].words), (b.others[t].said, b.others[t].words))


def _twins(folder):
    """Write, in `folder`, the bakery and step 83 YAML and each one's Mason
    twin from to-mason, and a line fixture with its YAML twin from to-yaml
    -> [(.mason path, .mason.yaml path, the form written first)]."""
    out = []
    for path in (os.path.join(ROOT, 'scenes', 'greymantle', 'bakery', 'bakery.mason.yaml'),
                 os.path.join(STEPS, 'step83_open_to_the_house.mason.yaml')):
        yaml = os.path.join(folder, os.path.basename(path))
        with open(path, encoding='utf-8') as f, open(yaml, 'w', encoding='utf-8') as g:
            text = f.read()
            g.write(text)
        with open(yaml.removesuffix('.yaml'), 'w', encoding='utf-8') as g:
            g.write(to_mason(text, os.path.basename(yaml)))
        out.append((yaml.removesuffix('.yaml'), yaml, 'yaml'))
    lines = os.path.join(folder, 'addition_back_windows.mason')
    with open(os.path.join(FIXTURES, 'addition_back_windows.mason'), encoding='utf-8') as f, \
            open(lines, 'w', encoding='utf-8') as g:
        text = f.read()
        g.write(text)
    with open(lines + '.yaml', 'w', encoding='utf-8') as g:
        g.write(to_yaml(text, os.path.basename(lines)))
    out.append((lines, lines + '.yaml', 'lines'))
    return out


class Twins(unittest.TestCase):
    """A building in both forms side by side (a twin written by to-mason or
    to-yaml): the two build the same block at every cell, every building;
    the checks pass while the twin is what it writes now; a folder builds
    each building once, from the form written first."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.twins = _twins(cls.tmp.name)
        cls.theme_folder = os.path.join(ROOT, 'scenes', 'greymantle')   # the bakery's theme

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_twins_build_the_same_blocks(self):
        for lines, yaml, _ in self.twins:
            with self.subTest(os.path.basename(lines)):
                with open(lines, encoding='utf-8') as f, open(yaml, encoding='utf-8') as g:
                    a = compile_text(f.read(), os.path.basename(lines), self.theme_folder)
                    b = compile_text(g.read(), os.path.basename(yaml), self.theme_folder)
                self.assertEqual(blocks(a), blocks(b))
                self.assertEqual(a.said, b.said)
                self.assertEqual(set(a.others), set(b.others))
                for t in a.others:
                    self.assertEqual(a.others[t].said, b.others[t].said)

    def test_the_checks_pass_and_a_folder_builds_each_once(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(mason_main(['to-yaml', '--check', self.tmp.name]), 0)
            self.assertEqual(mason_main(['to-mason', '--check', self.tmp.name]), 0)
        got = sources(self.tmp.name)
        for lines, yaml, first in self.twins:
            with self.subTest(os.path.basename(lines)):
                self.assertEqual([p for p in got if p in (lines, yaml)], [yaml if first == 'yaml' else lines])


SWITCHED = [os.path.join(ROOT, 'scenes', 'greymantle', p) for p in (
    'watch-tower/watch_tower', 'apiary/apiary', 'bridges/timber/timber_bridge', 'bridges/timber/timber_bridge_short',
    'bridges/timber/timber_bridge_short_land', 'kitchen_house/kitchen_house', 'stable/stable', 'food_farm',
    'farmhouse_ranch/cottage', 'bakery/bakery', 'chapel/chapel')]


class SwitchedModules(unittest.TestCase):
    """A greymantle module switched to Mason is its YAML alone: no .mason
    twin beside it (to-mason prints its lines on demand), and both checks
    pass over a folder with YAML files and no twins."""

    def test_the_yaml_alone(self):
        for base in SWITCHED:
            with self.subTest(os.path.relpath(base, ROOT)):
                self.assertTrue(os.path.isfile(base + '.mason.yaml'))
                self.assertFalse(os.path.exists(base + '.mason'))
                self.assertNotIn('Written from', open(base + '.mason.yaml', encoding='utf-8').read())
                self.assertIn(WRITTEN_MASON, to_mason(open(base + '.mason.yaml', encoding='utf-8').read(),
                                                      os.path.basename(base) + '.mason.yaml'))

    def test_the_ladder_is_yaml(self):
        """The Mason ladder is written in YAML, its default form: no step in
        Mason lines (to-mason prints a step's lines on demand)."""
        self.assertEqual(glob.glob(os.path.join(STEPS, '*.mason')), [])
        self.assertGreaterEqual(len(glob.glob(os.path.join(STEPS, '*.mason.yaml'))), 200)

    def test_the_checks_pass_with_no_twins(self):
        folders = sorted({os.path.dirname(b) for b in SWITCHED} | {STEPS})
        with redirect_stdout(io.StringIO()):
            self.assertEqual(mason_main(['to-mason', '--check', *folders]), 0)
            self.assertEqual(mason_main(['to-yaml', '--check', *folders]), 0)


class ToMason(unittest.TestCase):
    """`to-mason` (to_mason.py): a building written in YAML gets its .mason
    lines, the same facts and blocks; `--check` names a twin it wrote that
    is no longer what it writes (Twins has a folder of twins)."""

    def test_every_yaml_file_reads_the_same_as_its_lines(self):
        """Every .mason.yaml in the repo, written as Mason lines and read
        back: the same facts (each value the text its mapping stands for)."""
        files = sorted(glob.glob(os.path.join(ROOT, 'scenes', '**', '*.mason.yaml'), recursive=True))
        self.assertGreater(len(files), 40)
        for path in files:
            with self.subTest(os.path.relpath(path, ROOT)):
                text = open(path, encoding='utf-8').read()
                src = os.path.basename(path)
                self.assertEqual(said(parse(to_mason(text, src), src.removesuffix('.yaml'))),
                                 said(parse_yaml(text, src)))

    def test_notes_are_carried(self):
        text = ('# A shed.\n'
                'site: 1x1 chunks   # one plot\n'
                'buildings:\n'
                '  - name: house\n'
                '    # the size\n'
                '    box: {wide: 5, deep: 4, tall: 3}\n'
                '    roof:\n'
                '      style: gable   # the ridge along x\n'
                '      block: oak\n'
                '  - name: shed\n'
                '    at: back left    # a corner\n'
                '    box: 3 wide, 2 deep, 3 tall\n')
        self.assertEqual(to_mason(text, 'h.mason.yaml'),
                         '# A shed.\n'
                         f'# Written from h.mason.yaml {WRITTEN_MASON}.\n'
                         'site: 1x1 chunks                     # one plot\n'
                         '\n'
                         '# the size\n'
                         'box: 5 wide, 4 deep, 3 tall\n'
                         'roof: gable, oak                     # the ridge along x\n'
                         '\n'
                         'shed at: back left                   # a corner\n'
                         'shed box: 3 wide, 2 deep, 3 tall\n')

    def test_a_folder_builds_the_yaml_of_a_yaml_first_twin(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, os.path.basename(CHAPEL))
            with open(CHAPEL, encoding='utf-8') as f, open(path, 'w', encoding='utf-8') as g:
                g.write(f.read())
            with redirect_stdout(io.StringIO()):
                self.assertEqual(mason_main(['to-mason', path, '-o', path.removesuffix('.yaml')]), 0)
            self.assertEqual(sources(d), [path])

    def test_check_names_stale_twins(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, 'h.mason.yaml')
            with open(src, 'w', encoding='utf-8') as f:
                f.write('buildings:\n  - box: {wide: 5, deep: 4, tall: 3}\n')
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(mason_main(['to-mason', src, '-o', src.removesuffix('.yaml')]), 0)
                self.assertEqual(mason_main(['to-mason', '--check', d]), 0)
            with open(src, 'a', encoding='utf-8') as f:
                f.write('    storeys: 2\n')
            with redirect_stdout(out):
                self.assertEqual(mason_main(['to-mason', '--check', d]), 1)
            self.assertIn('stale', out.getvalue())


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
        a = compile_file(os.path.join(STEPS, 'step83_open_to_the_house.mason.yaml'))
        self.assertEqual((a.box.x0, a.box.z0), (self.b.box.x0, self.b.box.z0))
        self.assertEqual(a.said | {'site': '2x1 chunks'}, self.b.said)


class ToYamlCommand(unittest.TestCase):
    def test_prints_and_writes(self):
        step = os.path.join(STEPS, 'step83_open_to_the_house.mason.yaml')
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'step83.mason')                  # the step in Mason lines
            with open(step, encoding='utf-8') as f, open(path, 'w', encoding='utf-8') as g:
                g.write(to_mason(f.read(), os.path.basename(step)))
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(mason_main(['to-yaml', path]), 0)
            self.assertIn('buildings:\n  - name: house\n', out.getvalue())
            self.assertIn('  - name: room\n    box: {wide: 5, deep: 3, tall: 3}\n', out.getvalue())
            target = os.path.join(d, 'house.mason.yaml')
            self.assertEqual(mason_main(['to-yaml', path, '-o', target]), 0)
            self.assertEqual(blocks(compile_file(target)), blocks(compile_file(path)))

    def test_quotes_what_needs_them(self):
        y = to_yaml('box: 7 wide, 5 deep, 4 tall\nroof: gable, oak\n')
        self.assertIn('    roof: {style: gable, block: oak}\n', y)
        self.assertNotIn('"', y)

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
                      '    roof: {style: gable, block: oak}\n', y)
        self.assertIn('\n  - name: shed\n    box: {wide: 3, deep: 2, tall: 3}   # SHED\n', y)
        self.assertIn('    # a long note', y)                         # too long to follow its key: over it
        self.assertIn('\n    windows: 2 per wall\n', y)
        self.assertTrue(all(len(r) <= 100 for r in y.splitlines()))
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


BOX = '    box: {wide: 9, deep: 7, tall: 5}\n    storeys: 2\n'
STRUCTURED = (   # (a word's Mason line, the same line as a YAML mapping of its parts)
    ('walls: stone bricks, cobblestone 2 high at the foot, 3 thick, polished diorite band at the upper floor, '
     'weathered',
     'walls:\n  block: stone bricks\n  foot: cobblestone 2 high\n  thick: 3\n'
     '  band: {block: polished diorite, at: the upper floor}\n  weathered: yes'),
    ('corners: stone bricks, oak logs upstairs', 'corners: {block: stone bricks, upstairs: oak logs}'),
    ('corners: polished diorite, quoins', 'corners: {block: polished diorite, quoins: yes}'),
    ('floor: spruce, 1 thick, stone bricks under the roof',
     'floor: {block: spruce, thick: 1, under the roof: stone bricks}'),
    ('door: front, oak, 2 wide, 1 left of the middle, arched',
     'door: {wall: front, block: oak, wide: 2, move: 1 left, arched: yes}'),
    ('windows: glass panes, 2 tall, front at 2 and 6, none at the back, 1 on the left, right at rows 1 and 3',
     'windows:\n  block: glass panes\n  tall: 2\n  front: [2, 6]\n  back: none\n  left: 1\n'
     '  right: {rows: [1, 3]}'),
    ('roof: gable, oak, ridge front to back, pitch normal, flush at the sides',
     'roof: {style: gable, block: oak, ridge: front to back, pitch: normal, flush: at the sides}'),
    ('cellar: 3 tall, deepslate bricks', 'cellar: {tall: 3, block: deepslate bricks}'),
    ('stairs: winding round a newel, stone bricks', 'stairs: {winding: round a newel, block: stone bricks}'),
    ('chimney: left, bricks, 3 wide, with a hearth, 2 above the ridge, capped with deepslate bricks',
     'chimney:\n  where: left\n  block: bricks\n  wide: 3\n  hearth: yes\n  above the ridge: 2\n'
     '  capped: deepslate bricks'),
    ('patio: front, 2 deep, birch, roofed with dark oak, 4 posts, railed',
     'patio: {wall: front, deep: 2, block: birch, roofed: with dark oak, posts: 4, railed: yes}'),
)
TOP = (   # the same for the words said once for the site, at the top of the file
    ('yard: grass, dirt path to the door, gravel lane 2 wide, oak fence along the front and left, gate',
     'yard:\n  block: grass\n  path: dirt path to the door\n  lane: {block: gravel, wide: 2}\n'
     '  fence: {block: oak, along: front and left}\n  gate: yes'),
    ('paths: 3 wide, polished andesite, starting at 2 from left and 4 from front, then 6 to the right, rising 2, '
     'then 3 to the back, across 12 from front',
     'paths:\n  wide: 3\n  block: polished andesite\n  routes:\n    - start: {left: 2, front: 4}\n'
     '      then: [6 to the right, rising 2, 3 to the back]\n    - across: 12'),
    ('plots: 2 wide, 6 deep, 3 from left, 4 from front, a path every 4 plots, wheat, carrots',
     'plots:\n  wide: 2\n  deep: 6\n  left: 3\n  front: 4\n  path every: 4\n  crops: [wheat, carrots]'),
    ('pens: 7 wide, 4, 5 and 6 deep, 4 from left, 5 from front, gates on the left',
     'pens: {wide: 7, deep: [4, 5, 6], left: 4, front: 5, gates: left}'),
    ('trees: oak, 6 from left, 17 from front, seed 3', 'trees: {kind: oak, left: 6, front: 17, seed: 3}'),
)


def _yaml_of(line, top=False):
    word, rest = line.split(':', 1)
    return rest if top else '    ' + rest.replace('\n', '\n    ')


class Structured(unittest.TestCase):
    """The structured YAML form: each word's value a mapping of its line's
    parts (yaml_parts.PARTS), read as the very Mason text it lists."""

    def test_each_word_reads_as_its_line(self):
        for line, mapping in STRUCTURED:
            with self.subTest(line):
                y = 'site: 1x1 chunks\nbuildings:\n  - name: house\n' + BOX + '    ' + mapping.replace('\n', '\n    ') + '\n'
                m = 'site: 1x1 chunks\nbox: 9 wide, 7 deep, 5 tall\nstoreys: 2\n' + line + '\n'
                self.assertEqual(said(parse_yaml(y, 'h.mason.yaml')), said(parse(m, 'h.mason')))
                self.assertEqual(blocks(compile_text(y, 'h.mason.yaml')), blocks(compile_text(m, 'h.mason')))

    def test_each_site_word_reads_as_its_line(self):
        for line, mapping in TOP:
            with self.subTest(line):
                y = 'site: 1x1 chunks\n' + mapping + '\nbuildings:\n  - name: house\n' + BOX
                m = 'site: 1x1 chunks\n' + line + '\nbox: 9 wide, 7 deep, 5 tall\nstoreys: 2\n'
                self.assertEqual(said(parse_yaml(y, 'h.mason.yaml')), said(parse(m, 'h.mason')))

    def test_goods_as_a_list(self):
        """The stores' goods as a list, each in turn: 'goods: [barrels, hay]'
        is 'barrels and hay'; the text still reads, and to-yaml keeps it."""
        m = 'site: 1x1 chunks\nstores: 2 wide, 2 deep, 2 from left, 2 from front, barrels and hay\nbox: 5 wide, 4 deep, 3 tall\n'
        for goods in ('[barrels, hay]', 'barrels and hay'):
            y = ('site: 1x1 chunks\nstores: {wide: 2, deep: 2, left: 2, front: 2, goods: ' + goods + '}\n'
                 'buildings:\n  - box: {wide: 5, deep: 4, tall: 3}\n')
            with self.subTest(goods):
                self.assertEqual(said(parse_yaml(y, 'h.mason.yaml')), said(parse(m, 'h.mason')))
                self.assertEqual(blocks(compile_text(y, 'h.mason.yaml')), blocks(compile_text(m, 'h.mason')))
        self.assertIn('goods: barrels and hay', to_yaml(m))

    def test_to_yaml_writes_these_mappings(self):
        """to-yaml splits each line into the parts above (on one line or a
        part a line, as fits)."""
        from blockrender.mason.yaml_form import _plain
        for line, mapping in STRUCTURED + TOP:
            word, value = line.split(': ', 1)
            if ', ' not in value or word == 'paths':
                continue
            with self.subTest(line):
                got = load(to_yaml(line + '\n'))
                got = got.items[0][1] if word in ('yard', 'plots', 'pens', 'trees') else \
                    got.items[0][1].items[0].items[1][1]
                self.assertEqual(_plain('', got, word), _plain('', load(mapping).items[0][1], word))

    def test_the_keep_roof_and_a_tower_list(self):
        from blockrender.mason.yaml_parts import split
        roof = ('flat, stone bricks, parapet, crenellated, polished diorite coping, spire, drum 14 tall, 2 thick, '
                'belfry openings 2 wide by 8 tall, polished diorite belfry sills, solid, in 4 stages of 3 rows, '
                'topped with iron blocks then beacons')
        self.assertEqual(dict(split('roof', roof)), {
            'style': 'flat', 'block': 'stone bricks', 'parapet': 'yes', 'crenellated': 'yes',
            'coping': 'polished diorite', 'spire': 'yes', 'drum': '14', 'thick': '2',
            'belfry': {'wide': '2', 'tall': '8'}, 'belfry sills': 'polished diorite', 'solid': 'yes',
            'stages': {'count': '4', 'rows': '3'}, 'topped with': ['iron blocks', 'beacons']})
        y = to_yaml('box: 9 wide, 9 deep, 5 tall\ntower: front left, 3 wide, 3 storeys, crenellated\n'
                    'tower: back right, 2 wide, 2 storeys\n')
        self.assertIn('    tower:\n      - {where: front left, wide: 3, storeys: 3, crenellated: yes}\n'
                      '      - {where: back right, wide: 2, storeys: 2}\n', y)

    def test_a_line_that_does_not_split_stays_text(self):
        from blockrender.mason.yaml_parts import split
        self.assertIsNone(split('roof', 'flat, oak, crenellated parapet, a deepslate tile spire'))
        self.assertIsNone(split('roof', 'gable, oak, oak'))            # a key said twice
        roof = 'flat, oak, crenellated parapet, a deepslate tile spire'
        self.assertIn(f'    roof: {roof}\n', to_yaml(f'box: 9 wide, 9 deep, 5 tall\nroof: {roof}\n'))

    def test_a_misspelled_part(self):
        for text, line, part, near in (
                ('buildings:\n  - box: {wide: 7, deep: 5, tall: 4}\n    windows: {per wal: 2}\n', 3, 'per wal',
                 'per wall'),
                ('buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    roof:\n      style: gable\n'
                 '      topped wiht: [beacons]\n', 5, 'topped wiht', 'topped with'),
                ('paths:\n  wide: 3\n  routes:\n    - strat: {left: 2, front: 2}\n', 4, 'strat', 'start')):
            with self.subTest(part):
                with self.assertRaises(MasonError) as cm:
                    parse_yaml(text, 'h.mason.yaml')
                self.assertTrue(str(cm.exception).startswith(f'h.mason.yaml:{line}: '), str(cm.exception))
                self.assertIn(f"'{part}' is not a part of", str(cm.exception))
                self.assertIn(f"Did you mean '{near}'?", str(cm.exception))
                problems = check_text(text, 'h.mason.yaml')
                self.assertEqual([(p.line, near in p.msg) for p in problems], [(line, True)], problems)

    def test_a_value_its_part_does_not_take(self):
        for value, msg in (('{above the ridge: lots}', "'above the ridge:' in the chimney mapping doesn't read: "
                                                         "write it like 'above the ridge: 2'"),
                           ('{wide: [2, 3]}', "'wide:' in the chimney mapping is one value, not a list")):
            with self.subTest(value), self.assertRaises(MasonError) as cm:
                parse_yaml(f'buildings:\n  - box: 7 wide, 5 deep, 4 tall\n    chimney: {value}\n', 'h.mason.yaml')
            self.assertIn(msg, str(cm.exception))

    def test_folded_values(self):
        from blockrender.mason.yaml_form import WIDE, _value_rows
        self.assertEqual(load('a: >\n  one two\n  three   # a note\nb: 2\n').items[0][1].text, 'one two three')
        with self.assertRaises(YamlError):
            load('a: >\nb: 2\n')
        text = ', '.join(['a deepslate tile spire'] * 8)             # parts no key takes: written as text
        rows = _value_rows('roof', 'roof', text, 4)
        self.assertEqual(rows[0], 'roof: >')
        self.assertTrue(all(4 + len(r) <= WIDE for r in rows))
        self.assertEqual(load('\n'.join(rows) + '\n').items[0][1].text, text)

    def test_every_line_splits_back_to_itself(self):
        """Every multi-part line in the repo that splits into parts gives
        back its very text; every greymantle one splits."""
        from blockrender.mason.yaml_parts import PARTS, split, text_of
        unsplit = []
        self.assertGreater(len(LADDER_LINES), 190)
        for path, (text, src, _) in LADDER_LINES.items():
            for name, mine in parse(text, src).items():
                for key, (_, _, value, *_) in mine.items():
                    word = key.rsplit(' ', 1)[0] if key.split(' ')[-1].isdigit() else key
                    if word not in PARTS or ', ' not in value:
                        continue
                    got = split(word, value)
                    if got is None:
                        unsplit.append((path, word, value))
                    else:
                        self.assertEqual(text_of(word, got), value)
        self.assertFalse([u for u in unsplit if f'{os.sep}greymantle{os.sep}' in u[0]])
        self.assertLess(len(unsplit), 5, unsplit)

    def test_twins_lines_are_short_and_unquoted(self):
        """What to-yaml writes from the greymantle bakery's and chapel's lines."""
        for path, (text, src, _) in LADDER_LINES.items():
            if f'{os.sep}greymantle{os.sep}' not in path:
                continue
            y = to_yaml(text, src)
            with self.subTest(os.path.relpath(path, ROOT)):
                self.assertTrue(all(len(r) <= 100 for r in y.splitlines()))
                self.assertFalse([r for r in y.splitlines() if '"' in r.split('#', 1)[0]])

    def test_the_docs_structured_example_reads(self):
        """docs/tools/mason.md's structured example: read as its Mason lines."""
        text = open(os.path.join(ROOT, 'docs', 'tools', 'mason.md'), encoding='utf-8').read()
        block = text.split('one key a part, in\n  the order the line says them', 1)[1].split('```yaml\n', 1)[1]
        example = '\n'.join(r[2:] for r in block.split('```', 1)[0].splitlines()) + '\n'
        facts = parse_yaml(example, 'docs.mason.yaml')
        self.assertEqual(facts['']['paths'][2], '5 wide, polished andesite, starting at 22 from left and 36 from '
                         'front, then 10 to the right, rising 3, then 6 to the back right, across 14 from front')
        self.assertEqual(facts['']['roof'][2], 'flat, stone bricks, parapet, crenellated, spire, drum 14 tall, '
                         'belfry openings 2 wide by 8 tall, polished diorite belfry sills, in 4 stages of 3 rows, '
                         'topped with iron blocks then beacons')
        self.assertEqual(facts['']['windows'][2], '2 tall, none at the front, left at 3, 1 at the front upstairs')


class YamlOnly(unittest.TestCase):
    """A building written in YAML (the chapel, the bakery) is first-class:
    it builds, passes the check and to-yaml --check, and to-mason writes its
    lines; a YAML file with no .mason beside it builds too, and every YAML
    file in Mason lines builds the same blocks."""

    def test_the_chapel_is_written_in_yaml_and_builds(self):
        self.assertFalse(os.path.exists(CHAPEL.removesuffix('.yaml')))
        self.assertEqual(sources(os.path.dirname(CHAPEL)), [CHAPEL])
        b = compile_file(CHAPEL)
        self.assertEqual(b.wing.side, 'back')
        self.assertTrue(b.tower.outside and b.tower.spire)
        self.assertEqual(check_text(open(CHAPEL, encoding='utf-8').read(), CHAPEL), [])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(mason_main(['to-yaml', '--check', CHAPEL, os.path.dirname(CHAPEL)]), 0)

    def test_a_yaml_file_alone_builds(self):
        with tempfile.TemporaryDirectory() as d:
            lone = os.path.join(d, 'shed.mason.yaml')
            with open(lone, 'w', encoding='utf-8') as f:
                f.write('buildings:\n  - box: {wide: 5, deep: 4, tall: 3}\n    roof: {style: gable}\n')
            self.assertEqual(sources(d), [lone])
            self.assertTrue(blocks(compile_file(lone)))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(mason_main(['to-yaml', '--check', d]), 0)
                self.assertEqual(mason_main(['to-mason', '--check', d]), 0)

    def test_every_yaml_file_in_mason_lines_builds_the_same_blocks(self):
        self.assertGreaterEqual(len(EVERY_YAML), 40)
        for path in EVERY_YAML:
            with self.subTest(os.path.relpath(path, ROOT)):
                text = to_mason(open(path, encoding='utf-8').read(), os.path.basename(path))
                self.assertIn(WRITTEN_MASON, text)
                name = os.path.basename(path).split('.mason')[0] + '.mason'
                self.assertEqual(blocks(compile_file(path)), blocks(compile_text(text, name, os.path.dirname(path))))

    def test_to_mason_keeps_the_notes(self):
        text = to_mason(open(CHAPEL, encoding='utf-8').read(), os.path.basename(CHAPEL))
        self.assertTrue(text.startswith('# The wayside chapel'))
        self.assertIn('box: 8 wide, 11 deep, 6 tall         # design choice: the nave', text)
        self.assertIn('tower: front right, 5 wide, 16 tall, outside, spire   # design choice: rows from its foot\n',
                      text)                            # 'design choice' alone left out: it starts the other
        self.assertIn('trees: birch, 13 from left, 10 from front, seed 5   # design choice: behind the fountain\n',
                      text)                            # each list item its own note

    def test_the_command(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'chapel.mason')
            self.assertEqual(mason_main(['to-mason', CHAPEL, '-o', out]), 0)
            self.assertEqual(blocks(compile_file(out)), blocks(compile_file(CHAPEL)))


class GuessedKeys(unittest.TestCase):
    """Keys a person writing YAML from scratch guesses: read as the key meant."""

    def build(self, door, box='{wide: 7, deep: 5, tall: 4}', more=''):
        return yaml_build(f'buildings:\n  - box: {box}\n    door: {door}\n{more}')

    def test_side_and_where_are_a_doors_wall(self):
        want = blocks(self.build('{wall: back, block: oak}'))
        self.assertEqual(blocks(self.build('{side: back, block: oak}')), want)
        self.assertEqual(blocks(self.build('{where: back, material: oak}')), want)

    def test_width_depth_height(self):
        self.assertEqual(blocks(self.build('front', '{width: 7, depth: 5, height: 4}')), blocks(self.build('front')))

    def test_a_towers_wall_is_its_where(self):
        more = '    tower: {wall: front left, wide: 3, storeys: 2}\n'
        self.assertEqual(blocks(self.build('front', more=more)),
                         blocks(self.build('front', more=more.replace('wall:', 'where:'))))

    def test_the_check_reads_them_too(self):
        self.assertEqual(check_text('buildings:\n  - box: {width: 7, depth: 5, tall: 4}\n    door: {side: front}\n',
                                    'x.mason.yaml'), [])

    def test_trim_takes_a_block_mapping(self):
        more = '    windows: 1 per wall\n    trim: {block: polished diorite}\n'
        self.assertEqual(blocks(self.build('front', more=more)),
                         blocks(self.build('front', more=more.replace('{block: polished diorite}', 'polished diorite'))))

    def test_keys_lists_a_words_keys(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(mason_main(['keys', 'tower']), 0)
        self.assertIn("  where: 'where: front'", out.getvalue())
        self.assertIn('wall (= where)', out.getvalue())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(mason_main(['keys']), 0)


class WhatStandsThere(unittest.TestCase):
    def test_a_yard_part_on_another_names_what_it_runs_into(self):
        text = ('trees:\n  - {kind: oak, left: 13, front: 4, seed: 2}\n'
                'lantern posts: {left: [12], front: [6]}\nbuildings:\n  - box: {wide: 5, deep: 5, tall: 4}\n'
                '    at: back left\n')
        with self.assertRaises(MasonError) as e:
            compile_text(text, 'x.mason.yaml')
        self.assertIn('the lantern posts run into oak leaves at x = 12, z = 6', str(e.exception))
