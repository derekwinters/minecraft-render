"""Tests for the live Mason editor's files (blockrender/tools/site_live.py)
and its Python glue (docs/mason/live/live.py), run here from the bundle the
way the browser's worker runs it.

    python -m unittest tests.test_site_live
"""
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from blockrender.tools import site_live                               # noqa: E402

EXAMPLES = [{'file': 'scenes/examples/mason/step07_chimney.mason', 'label': 'Step 7'},
            'scenes/greymantle/bakery/bakery.mason=Bakery']
HOUSE = 'scenes/examples/mason/step07_chimney.mason'
DRESSED = 'scenes/examples/mason/theme01_greymantle.mason'     # names no blocks: the theme gives them


class TestBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = site_live.build(REPO, EXAMPLES)
        cls.manifest = json.loads(cls.files['manifest.json'])
        cls.zip = zipfile.ZipFile(io.BytesIO(cls.files[cls.manifest['bundle']]))

    def test_manifest_names_every_file(self):
        m = self.manifest
        for k in ('bundle', 'looks', 'atlas', 'viewer'):
            self.assertIn(m[k], self.files)
        self.assertEqual([e['label'] for e in m['examples']], ['Step 7', 'Bakery'])
        with open(os.path.join(REPO, HOUSE), encoding='utf-8') as f:
            self.assertEqual(m['examples'][0]['text'], f.read())
        self.assertIn('plain', m['themes'])
        self.assertIn('greymantle', m['themes'])        # a style's theme (scenes/greymantle/)
        self.assertTrue(self.files[m['atlas']].startswith(b'\x89PNG'))
        with open(os.path.join(REPO, 'scenes', 'greymantle', 'greymantle.theme'), encoding='utf-8') as f:
            self.assertEqual(m['theme_texts']['greymantle'], f.read())
        self.assertEqual(sorted(m['theme_texts']), m['themes'])
        self.assertIn('harbour', m['examples'][0]['themes'])     # the examples folder's own theme

    def test_bundle_holds_the_library_themes_and_glue(self):
        names = set(self.zip.namelist())
        self.assertIn('mason_live.py', names)
        self.assertIn('blockrender/mason/compiler.py', names)
        self.assertIn('blockrender/mason/themes/plain.theme', names)
        self.assertIn('scenes/greymantle/greymantle.theme', names)
        self.assertIn(HOUSE, names)
        self.assertIn('scenes/greymantle/bakery/bakery.mason', names)
        self.assertFalse([n for n in names if n.startswith('blockrender/tools/') or '__pycache__' in n
                          or not n.endswith(('.py', '.theme', '.mason', '.mason.yaml', '.mason.yml'))])

    def test_same_files_same_bytes(self):
        again = site_live.build(REPO, EXAMPLES)
        self.assertEqual(sorted(again), sorted(self.files))
        self.assertEqual(again[self.manifest['bundle']], self.files[self.manifest['bundle']])

    def test_viewer_waits_for_a_build(self):
        html = self.files['viewer.html'].decode()
        self.assertIn('const D = /*__DATA__*/null;', html)
        self.assertIn('window.viewer = { load,', html)

    def test_looks_have_no_png(self):
        looks = json.loads(self.files[self.manifest['looks']])
        self.assertNotIn('png', looks['atlas'])
        self.assertIn('stone_bricks', looks['blocks'])

    def test_bad_example_fails(self):
        with self.assertRaises(FileNotFoundError):
            site_live.build(REPO, ['scenes/examples/mason/no_such_step.mason'])


class TestGlue(unittest.TestCase):
    """mason_live from the bundle, unpacked into a folder of its own: the
    repository's layout, so Mason finds its themes there."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = cls.tmp.name
        files = site_live.build(REPO, EXAMPLES)
        m = json.loads(files['manifest.json'])
        zipfile.ZipFile(io.BytesIO(files[m['bundle']])).extractall(cls.root)
        cls.looks = files[m['looks']].decode()
        with open(os.path.join(REPO, HOUSE), encoding='utf-8') as f:
            cls.house = f.read()
        with open(os.path.join(REPO, DRESSED), encoding='utf-8') as f:
            cls.dressed = f.read()
        with open(os.path.join(REPO, 'scenes', 'greymantle', 'greymantle.theme'), encoding='utf-8') as f:
            cls.grey = f.read()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_glue(self, body):
        """Run `body` with mason_live imported from the unpacked bundle, in a
        fresh interpreter where numpy and PIL can't be imported (as in the
        browser before the picture is asked for) -> its printed JSON."""
        script = textwrap.dedent('''
            import json, sys
            sys.modules['numpy'] = None
            sys.modules['PIL'] = None
            sys.path.insert(0, ROOT)
            import mason_live as L
            assert L.__file__.startswith(ROOT), L.__file__
            L.init(LOOKS, 'atlas.png')
        ''').replace('ROOT', repr(self.root)).replace('LOOKS', repr(self.looks)) + textwrap.dedent(body)
        r = subprocess.run([sys.executable, '-c', script], capture_output=True, text=True, cwd=self.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def test_build_check_and_theme(self):
        out = self.run_glue(f'''
            text = {self.house!r}
            ok = json.loads(L.build(text, 'lines', {HOUSE!r}))
            bad = json.loads(L.build(text.replace('gable', 'gabel'), 'lines', {HOUSE!r}))
            grey = json.loads(L.build(text, 'lines', {HOUSE!r}, 'greymantle'))
            big = json.loads(L.build(text.replace('7 wide', '70 wide'), 'lines', {HOUSE!r}))
            print(json.dumps([ok['problems'], ok['blocks'], ok['theme'], ok['data']['atlas'],
                              bad['problems'], 'data' in bad, grey['theme'], big['problems']]))
        ''')
        problems, blocks, theme, atlas, bad, bad_data, grey, big = out
        self.assertEqual(problems, [])
        self.assertEqual(blocks, 452)
        self.assertEqual(theme, 'plain')
        self.assertEqual(atlas['url'], 'atlas.png')
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0]['line'], 10)
        self.assertIn("Did you mean 'gable'?", bad[0]['msg'])
        self.assertFalse(bad[0]['msg'].startswith('building.mason'))
        self.assertFalse(bad_data)
        self.assertEqual(grey, 'greymantle')
        self.assertEqual(big[0]['line'], 4)               # the compiler's own error, with its line

    def test_edited_theme(self):
        out = self.run_glue(f'''
            import os
            text, grey = {self.dressed!r}, {self.grey!r}
            def ids(r):
                return sorted({{e['id'] for e in r['data']['palette']}}) if 'data' in r else None
            def build(theme, edited=None):
                return json.loads(L.build(text, 'lines', {DRESSED!r}, theme, 'x', edited))
            as_is = build('greymantle')
            same = build('greymantle', grey)
            mud = build('greymantle', grey.replace('walls: stone bricks', 'walls: mud bricks'))
            typo = build('greymantle', grey.replace('walls: stone bricks', 'walls: mud brikcs'))
            based = build('greymantle', 'theme: seaside\\nwalls: oak planks\\n')
            ring = build('greymantle', 'theme: nosuch\\n')
            bundled = open(os.path.join({self.root!r}, 'scenes', 'greymantle', 'greymantle.theme')).read()
            print(json.dumps([ids(as_is), ids(same), same['theme'], ids(mud), typo['problems'],
                              ids(based), ring['problems'][0]['msg'], bundled == grey]))
        ''')
        as_is, same, theme, mud, typo, based, missing, untouched = out
        self.assertEqual(as_is, same)                           # the theme unedited builds the same blocks
        self.assertEqual(theme, 'greymantle (edited)')
        self.assertIn('minecraft:mud_bricks', mud)
        self.assertNotIn('minecraft:stone_bricks', mud)
        self.assertEqual(len(typo), 1)
        self.assertEqual(typo[0]['file'], 'theme')
        self.assertEqual(typo[0]['line'], 11)
        self.assertIn("Did you mean 'mud bricks'?", typo[0]['msg'])
        self.assertIn('greymantle.theme (edited):11:', typo[0]['text'])
        self.assertIn('minecraft:oak_planks', based)            # its own line
        self.assertIn('minecraft:white_concrete', based)        # seaside's corners: the bundled base was found
        self.assertIn("there is no theme called 'nosuch'", missing)
        self.assertNotIn('-live', missing)                      # the scratch file is never offered
        self.assertTrue(untouched)                              # the bundled theme is left as it was

    def test_convert_both_ways(self):
        out = self.run_glue(f'''
            y = json.loads(L.convert({self.house!r}, 'lines'))
            back = json.loads(L.convert(y['text'], 'yaml'))
            a = json.loads(L.build(y['text'], 'yaml', {HOUSE!r}))
            print(json.dumps([y['form'], back['form'], a['blocks']]))
        ''')
        self.assertEqual(out, ['yaml', 'lines', 452])


class TestWithTheme(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, os.path.join(REPO, 'docs', 'mason', 'live'))
        self.addCleanup(sys.path.pop, 0)
        self.live = importlib.import_module('live')

    def test_replaces_or_adds(self):
        w = self.live.with_theme
        self.assertEqual(w('# note\nbox: 7 wide\n', 'nether'), '# note\ntheme: nether\nbox: 7 wide\n')
        self.assertEqual(w('theme: timber\nbox: 7 wide', 'nether'), 'theme: nether\nbox: 7 wide')
        self.assertEqual(w('box: 7 wide', ''), 'box: 7 wide')
        self.assertEqual(w('site: 1x1 chunks\nbuildings:\n  - name: house\n    theme: x\n', 'mud'),
                         'theme: mud\nsite: 1x1 chunks\nbuildings:\n  - name: house\n    theme: x\n')

    def test_render_png(self):
        png = self.live.render_png(open(os.path.join(REPO, HOUSE), encoding='utf-8').read(), 'lines',
                                   '', '', 'step 7')
        self.assertTrue(png.startswith(b'\x89PNG'))
        from PIL import Image
        self.assertGreaterEqual(max(Image.open(io.BytesIO(png)).size), 1000)


if __name__ == '__main__':
    unittest.main()
