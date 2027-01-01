"""Tests for the live Mason editor's files (blockrender/tools/site_live.py)
and its Python glue (docs/mason/live/live.py), run here from the bundle the
way the browser's worker runs it.

    python -m unittest tests.test_site_live
"""
import importlib
import io
import re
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

EXAMPLES = [{'file': 'scenes/examples/mason/step07_chimney.mason.yaml', 'label': 'Step 7'},
            'scenes/greymantle/bakery/bakery.mason.yaml=Bakery']
HOUSE = 'scenes/examples/mason/step07_chimney.mason.yaml'       # in YAML: shown as it is
HOUSE_YAML = HOUSE                                              # where the page says it is
DRESSED = 'scenes/examples/mason/theme01_greymantle.mason.yaml'  # names no blocks: the theme gives them
LINES = 'tests/fixtures/mason/addition_back_windows.mason'      # Mason lines, no YAML twin: written as YAML


def listed_examples():
    """The examples mkdocs.yml lists under extra: mason_live: examples (file paths)."""
    with open(os.path.join(REPO, 'mkdocs.yml'), encoding='utf-8') as f:
        text = f.read()
    block = text[text.index('  mason_live:\n') + 14:]
    end = re.search(r'^ {0,2}\S', block, re.M)            # the next key at mason_live's depth or less
    return re.findall(r'^\s+- file: (\S+)', block[:end.start()] if end else block, re.M)


def yaml_of(file):
    return site_live.yaml_form(REPO, file)[1]


class TestBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = site_live.build(REPO, EXAMPLES)
        cls.manifest = json.loads(cls.files['manifest.json'])
        cls.zip = zipfile.ZipFile(io.BytesIO(cls.files[cls.manifest['bundle']]))

    def test_manifest_names_every_file(self):
        m = self.manifest
        for k in ('bundle', 'looks', 'atlas', 'viewer', 'reference'):
            self.assertIn(m[k], self.files)
        self.assertEqual([e['label'] for e in m['examples']], ['Step 7', 'Bakery'])
        first = m['examples'][0]
        self.assertEqual((first['file'], first['source']), (HOUSE_YAML, HOUSE))
        self.assertEqual(first['text'], yaml_of(HOUSE))
        self.assertIn('buildings:', first['text'])               # the YAML form
        self.assertEqual(m['examples'][1]['file'], 'scenes/greymantle/bakery/bakery.mason.yaml')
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
        self.assertIn('scenes/greymantle/bakery/bakery.mason.yaml', names)
        self.assertFalse([n for n in names if n.startswith('blockrender/tools/') or '__pycache__' in n
                          or not n.endswith(('.py', '.theme', '.mason', '.mason.yaml', '.mason.yml',
                                             '.variant.toml'))])
        # every building a module page links to, with its folder's themes and the files it stamps
        self.assertIn('scenes/colour-themes/azurhold/azurhold.theme', names)
        self.assertIn('scenes/palespire/castle/tower.mason.yaml', names)
        self.assertIn('scenes/greymantle/farmhouse_ranch/cottage_white_pale_oak.variant.toml', names)
        self.assertFalse([n for n in names if n.startswith('scenes/') and n.endswith('.py')])

    def test_folder_themes(self):
        ft = self.manifest['folder_themes']
        with open(os.path.join(REPO, 'scenes', 'colour-themes', 'azurhold', 'azurhold.theme'), encoding='utf-8') as f:
            self.assertEqual(ft['scenes/colour-themes/azurhold'], {'azurhold': f.read()})
        self.assertIn('harbour', ft['scenes/examples/mason'])
        self.assertNotIn('scenes/greymantle', ft)                 # a style's own: in theme_texts

    def test_style_buildings(self):
        """manifest.buildings, the Style building picker's list: each Styles
        manifest's buildings a module page links to, by the name and file
        that page's link gives (site.mason_titles), in the Styles order and
        alphabetical (step 2 before step 10) within each; no text (the worker
        reads it from the bundle), and every file in the bundle, at a path the
        worker's 'read' message takes."""
        from blockrender import style as B
        from blockrender.tools.site import mason_titles
        groups = self.manifest['buildings']
        self.assertEqual(groups, site_live.style_buildings(REPO))
        found = B.discover(REPO)
        linked = {p: n for b in found for g in b.modules for p, n in mason_titles(g) if p.endswith(site_live.LINKABLE)}
        got = {e['file']: e['label'] for g in groups for e in g['buildings']}
        self.assertEqual(got, linked)
        self.assertEqual(sum(len(g['buildings']) for g in groups), len(got))          # each once
        order = [b.slug for b in found]
        self.assertEqual([g['style'] for g in groups], [s for s in order if s in {g['style'] for g in groups}])
        self.assertEqual({g['style']: g['title'] for g in groups}, {b.slug: b.title for b in found if b.slug in
                                                                   {g['style'] for g in groups}})
        self.assertEqual(groups[0]['style'], 'greymantle')
        names = set(self.zip.namelist())
        with open(os.path.join(REPO, 'docs', 'mason', 'live', 'worker.js'), encoding='utf-8') as f:
            readable = re.search(r"if \(!/(.+?)/\.test\(f\)", f.read())[1].replace('\\/', '/').replace('\\.', r'\.')
        for g in groups:
            self.assertEqual(g['buildings'], sorted(g['buildings'], key=lambda e: site_live._natural(e['label'])))
            for e in g['buildings']:
                self.assertEqual(set(e), {'label', 'file'})
                self.assertIn(e['file'], names)
                self.assertRegex(e['file'], '^' + readable + '$')
        grey = next(g for g in groups if g['style'] == 'greymantle')['buildings']
        self.assertIn({'label': 'Bakery', 'file': 'scenes/greymantle/bakery/bakery.mason.yaml'}, grey)
        steps = [e['label'] for e in next(g for g in groups if g['style'] == 'examples')['buildings']
                 if e['label'].startswith('Mason step ')]
        self.assertLess(steps.index('Mason step 2: a gable roof'), steps.index('Mason step 10: stairs inside'))

    def test_style_buildings_of_a_city(self):
        """A city's own Mason module is listed under the city, named as a city
        of its style; a manifest with no Mason building is left out."""
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(os.path.join(REPO, 'tests', 'fixtures', 'styles'), tmp, dirs_exist_ok=True)
            town = os.path.join(tmp, 'scenes', 'fixture-town')
            shutil.copy(os.path.join(tmp, 'scenes', 'fixture-tiny', 'wood_hut.mason.yaml'), os.path.join(town, 'well.mason.yaml'))
            with open(os.path.join(town, 'style.toml'), 'a', encoding='utf-8') as f:
                f.write('\n[[module]]\nid = "well"\ntitle = "Town well"\nsummary = "A well."\n'
                        'scene = "well.mason.yaml"\noutputs = ["out/fixture_town_well_*.png"]\n')
            groups = site_live.style_buildings(tmp)
        self.assertEqual([(g['style'], g['title']) for g in groups],
                         [('fixture-tiny', 'Fixture: tiny yard'), ('fixture-town', 'Fixture: tiny town (Fixture: tiny yard city)')])
        self.assertEqual(groups[1]['buildings'], [{'label': 'Town well', 'file': 'scenes/fixture-town/well.mason.yaml'}])
        self.assertIn('scenes/fixture-tiny/wood_hut.mason.yaml', [e['file'] for e in groups[0]['buildings']])

    def test_same_files_same_bytes(self):
        again = site_live.build(REPO, EXAMPLES)
        self.assertEqual(sorted(again), sorted(self.files))
        self.assertEqual(again[self.manifest['bundle']], self.files[self.manifest['bundle']])

    def test_viewer_waits_for_a_build(self):
        html = self.files['viewer.html'].decode()
        self.assertIn('const D = /*__DATA__*/null;', html)
        self.assertIn('window.viewer = { load,', html)

    def test_viewer_hides_its_panel_in_the_picture_in_picture(self):
        html = self.files['viewer.html'].decode()
        self.assertIn(site_live.VIEWER_PIP + '</head>', html)

    def test_reference_is_masons_with_no_pictures_when_the_site_has_none(self):
        from blockrender.mason.reference import reference
        ref = json.loads(self.files[self.manifest['reference']])
        self.assertEqual(ref, json.loads(json.dumps(reference(REPO))))
        self.assertFalse([s for s in ref['steps'].values() if 'image' in s])     # no site given: no renders

    def test_reference_points_at_the_ladder_pictures_the_site_has(self):
        with tempfile.TemporaryDirectory() as site:
            pics = os.path.join(site, 'styles', 'examples', 'some-page')
            os.makedirs(pics)
            # the site shows renders as WebP (site-pages.md S14); a PNG there is not the picture
            for name in ('mason_step39_dormers_iso.webp', 'mason_step39_dormers_front.webp',
                         'mason_step40_iso.png', 'other_iso.webp'):
                open(os.path.join(pics, name), 'wb').close()
            ref = json.loads(site_live.reference_json(REPO, site))
        with_image = {n: s['image'] for n, s in ref['steps'].items() if 'image' in s}
        self.assertEqual(with_image, {'39': '../../styles/examples/some-page/mason_step39_dormers_iso.webp'})

    def test_looks_have_no_png(self):
        looks = json.loads(self.files[self.manifest['looks']])
        self.assertNotIn('png', looks['atlas'])
        self.assertIn('stone_bricks', looks['blocks'])

    def test_every_listed_example_in_yaml_builds_the_same_blocks(self):
        from blockrender.mason import compile_file, compile_text
        files = listed_examples()
        self.assertGreaterEqual(len(files), 5)
        for file in files:
            with self.subTest(file=file):
                shown, text = site_live.yaml_form(REPO, file)
                self.assertTrue(shown.endswith('.mason.yaml'))
                folder = os.path.dirname(os.path.join(REPO, file))
                got = compile_text(text, os.path.basename(shown), folder).world.blocks
                want = compile_file(os.path.join(REPO, file)).world.blocks
                self.assertEqual({p: (b.name, sorted(b.props.items(), key=str)) for p, b in got.items()},
                                 {p: (b.name, sorted(b.props.items(), key=str)) for p, b in want.items()})

    def test_an_example_in_mason_lines_is_shown_in_yaml(self):
        """A .mason example with no YAML twin is written as YAML at build
        time, and that YAML builds the same blocks as its lines."""
        from blockrender.mason import compile_file, compile_text
        files = site_live.build(REPO, [LINES])
        first = json.loads(files['manifest.json'])['examples'][0]
        self.assertEqual((first['file'], first['source']), (LINES + '.yaml', LINES))
        self.assertIn('buildings:', first['text'])
        got = compile_text(first['text'], os.path.basename(first['file']), os.path.dirname(os.path.join(REPO, LINES)))
        self.assertEqual(sorted(got.world.blocks), sorted(compile_file(os.path.join(REPO, LINES)).world.blocks))

    def test_bad_example_fails(self):
        with self.assertRaises(FileNotFoundError):
            site_live.build(REPO, ['scenes/examples/mason/no_such_step.mason'])


def decode_share(code):
    """A share-link code -> its JSON, as designs.js decodeShare reads it."""
    import base64
    import zlib
    fmt, kind, data = re.fullmatch(r'(\d+)([zj])\.([A-Za-z0-9_-]+)', code).groups()
    raw = base64.urlsafe_b64decode(data + '=' * (-len(data) % 4))
    return int(fmt), json.loads(zlib.decompress(raw, -15) if kind == 'z' else raw)


class TestShareCode(unittest.TestCase):
    """site_live.share_code: the links the Styles pages give each Mason
    building to open it in the live editor (docs/tools/site-pages.md)."""

    BAKERY = 'scenes/greymantle/bakery/bakery.mason.yaml'

    def test_round_trip(self):
        text = yaml_of(self.BAKERY)
        code = site_live.share_code('Bakery ✓', text, self.BAKERY)
        self.assertTrue(code.startswith('1z.'))
        self.assertNotIn('=', code)
        fmt, o = decode_share(code)
        self.assertEqual(fmt, site_live.SHARE_FORMAT)
        self.assertEqual(o, {'v': 1, 'n': 'Bakery ✓', 'b': text, 'f': self.BAKERY, 't': ''})
        self.assertEqual(code, site_live.share_code('Bakery ✓', text, self.BAKERY))   # deterministic

    def test_format_is_the_pages(self):
        with open(os.path.join(REPO, 'docs', 'mason', 'live', 'designs.js'), encoding='utf-8') as f:
            js = f.read()
        self.assertEqual(int(re.search(r'export const FORMAT = (\d+);', js)[1]), site_live.SHARE_FORMAT)

    def test_the_pages_decoder_opens_it(self):
        """designs.js decodeShare, run in Node, reads the code back."""
        import shutil
        node = shutil.which('node')
        if not node:
            self.skipTest('node is not installed')
        text = yaml_of(self.BAKERY)
        code = site_live.share_code('Bakery ✓', text, self.BAKERY)
        js = os.path.join(REPO, 'docs', 'mason', 'live', 'designs.js')
        script = ('const { decodeShare } = await import(process.argv[1]);'
                  'console.log(JSON.stringify(await decodeShare(process.argv[2])));')
        r = subprocess.run([node, '--input-type=module', '-e', script, 'file://' + js, code],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout)
        self.assertEqual(got['name'], 'Bakery ✓')
        self.assertEqual(got['content'], {'building': text, 'file': self.BAKERY, 'title': '', 'theme': '',
                                          'themeName': '', 'themeText': None})

    def test_every_linked_building_builds_from_the_bundle_as_here(self):
        """Each Mason building a module page links to, compiled from the
        editor's bundle the way the worker compiles it (its text as
        building.mason.yaml, in its file's folder), gives the same blocks as
        compiled in the repository: the bundle holds every theme and file it
        needs."""
        from blockrender import style as B
        from blockrender.tools.site import mason_titles
        linked = sorted({p for b in B.discover(REPO) for g in b.modules for p, _ in mason_titles(g)
                         if p.endswith(site_live.LINKABLE)})
        self.assertGreater(len(linked), 200)
        script = textwrap.dedent('''
            import hashlib, json, os, sys
            sys.path.insert(0, os.getcwd())
            from blockrender.mason import compile_text
            out = {}
            for f in json.loads(sys.argv[1]):
                with open(os.path.join(sys.argv[2], f), encoding='utf-8') as fh:
                    text = fh.read()
                try:
                    b = compile_text(text, 'building.mason.yaml', os.path.join(os.getcwd(), os.path.dirname(f)))
                except Exception as e:
                    out[f] = f'{type(e).__name__}: {e}'
                    continue
                blocks = sorted((p, b.name, sorted(map(str, b.props.items()))) for p, b in b.world.blocks.items())
                out[f] = hashlib.sha256(repr(blocks).encode()).hexdigest()
            print(json.dumps(out))
        ''')
        with tempfile.TemporaryDirectory() as tmp:
            zipfile.ZipFile(io.BytesIO(site_live.zip_bytes(site_live.bundle_files(REPO)))).extractall(tmp)
            got = {}
            for name, cwd in (('bundle', tmp), ('repo', REPO)):
                r = subprocess.run([sys.executable, '-c', script, json.dumps(linked), REPO],
                                   capture_output=True, text=True, cwd=cwd)
                self.assertEqual(r.returncode, 0, r.stderr)
                got[name] = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual({f: h for f, h in got['bundle'].items() if h != got['repo'][f]}, {})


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
        cls.house = yaml_of(HOUSE)
        cls.dressed = yaml_of(DRESSED)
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

    def test_as_mapping(self):
        out = self.run_glue('''
            print(json.dumps([L.as_mapping('roof', 'gable, oak'), L.as_mapping('porch', 'front, 3 deep'),
                              L.as_mapping('dormers', '2 at the front'), L.as_mapping('roof', 'pointy, glass')]))
        ''')
        self.assertEqual(out, ['{style: gable, block: oak}', '{wall: front, deep: 3}', '', ''])

    def test_build_check_and_theme(self):
        roof = next(i for i, r in enumerate(self.house.splitlines(), 1) if 'style: gable' in r)
        box = next(i for i, r in enumerate(self.house.splitlines(), 1) if 'wide: 7' in r)
        out = self.run_glue(f'''
            text = {self.house!r}
            ok = json.loads(L.build(text, {HOUSE_YAML!r}))
            bad = json.loads(L.build(text.replace('style: gable', 'style: gabel'), {HOUSE_YAML!r}))
            grey = json.loads(L.build(text, {HOUSE_YAML!r}, 'greymantle'))
            big = json.loads(L.build(text.replace('wide: 7', 'wide: 70'), {HOUSE_YAML!r}))
            print(json.dumps([ok['problems'], ok['blocks'], ok['theme'], ok['data']['atlas'],
                              bad['problems'], 'data' in bad, grey['theme'], big['problems']]))
        ''')
        problems, blocks, theme, atlas, bad, bad_data, grey, big = out
        self.assertEqual(problems, [])
        self.assertEqual(blocks, 452)
        self.assertEqual(theme, 'plain')
        self.assertEqual(atlas['url'], 'atlas.png')
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0]['line'], roof)              # the YAML's own line
        self.assertIn("Did you mean 'gable'?", bad[0]['msg'])
        self.assertTrue(bad[0]['text'].startswith(f'building.mason.yaml:{roof}:'))
        self.assertFalse(bad_data)
        self.assertEqual(grey, 'greymantle')
        self.assertEqual(big[0]['line'], box)               # the compiler's own error, at the YAML's line

    def test_edited_theme(self):
        out = self.run_glue(f'''
            import os
            text, grey = {self.dressed!r}, {self.grey!r}
            def ids(r):
                return sorted({{e['id'] for e in r['data']['palette']}}) if 'data' in r else None
            def build(theme, edited=None):
                return json.loads(L.build(text, {DRESSED!r}, theme, 'x', edited))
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


class TestWithTheme(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, os.path.join(REPO, 'docs', 'mason', 'live'))
        self.addCleanup(sys.path.pop, 0)
        self.live = importlib.import_module('live')

    def test_replaces_or_adds_the_top_level_key(self):
        w = self.live.with_theme
        house = 'site: 1x1 chunks\nbuildings:\n  - name: house\n    box: {wide: 7, deep: 5, tall: 4}\n'
        self.assertEqual(w('# note\n' + house, 'nether'), '# note\ntheme: nether\n' + house)
        self.assertEqual(w('# note\ntheme: timber\n' + house, 'nether'), '# note\ntheme: nether\n' + house)
        self.assertEqual(w('---\n' + house, 'mud'), '---\ntheme: mud\n' + house)
        self.assertEqual(w(house, ''), house)
        nested = 'buildings:\n  - name: house\n    theme: x\n'    # indented: a building's key, left alone
        self.assertEqual(w(nested, 'mud'), 'theme: mud\n' + nested)

    def test_theme_picker_on_yaml_compiles(self):
        from blockrender.mason import compile_text
        text = yaml_of(HOUSE)
        b = compile_text(self.live.with_theme(text, 'greymantle'), self.live.SRC,
                         os.path.join(REPO, 'scenes', 'examples', 'mason'))
        self.assertEqual(b.theme, 'greymantle')

    def test_render_png(self):
        png = self.live.render_png(yaml_of(HOUSE), HOUSE_YAML, '', 'step 7')
        self.assertTrue(png.startswith(b'\x89PNG'))
        from PIL import Image
        self.assertGreaterEqual(max(Image.open(io.BytesIO(png)).size), 1000)


if __name__ == '__main__':
    unittest.main()
