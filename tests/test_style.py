"""Tests for the style manifest loader (blockrender/style.py).

    python -m unittest discover -s tests
"""
import io
import json
import os
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import style as B                               # noqa: E402

FIXTURE_ROOT = os.path.join(HERE, 'fixtures', 'styles')

MINIMAL = '''
title = "Demo"
summary = "A demo."
[[render]]
id = "full"
scene = "full.py"
outputs = ["out/demo_*.png"]
'''


class TempRoot:
    """A throwaway root with scenes/<name>/style.toml plus any scene files."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def add(self, name, manifest, files=('full.py',)):
        d = os.path.join(self.root, 'scenes', name)
        os.makedirs(d, exist_ok=True)
        for f in files:
            with open(os.path.join(d, f), 'w') as fh:
                fh.write('')
        p = os.path.join(d, B.MANIFEST)
        with open(p, 'w') as fh:
            fh.write(textwrap.dedent(manifest))
        return p

    def close(self):
        self.tmp.cleanup()


class TestFixture(unittest.TestCase):
    def test_discover_fixture(self):
        bps = B.discover(FIXTURE_ROOT)
        self.assertEqual([b.slug for b in bps], ['fixture-tiny', 'fixture-town'])
        b = bps[0]
        self.assertEqual((b.kind, b.style, b.is_city), ('style', None, False))
        self.assertEqual(b.title, 'Fixture: tiny yard')
        self.assertEqual(b.order, 900)
        self.assertEqual(b.path, 'scenes/fixture-tiny/style.toml')
        self.assertEqual(b.dir, 'scenes/fixture-tiny')
        self.assertEqual(b.readme, 'scenes/fixture-tiny/README.md')
        self.assertEqual(b.hero_ref, ('yard', 'fixture_yard_iso.png'))
        self.assertEqual([g.id for g in b.groups], ['yard', 'stone-hut', 'wood-hut'])
        self.assertEqual([g.kind for g in b.groups], ['render', 'module', 'module'])

    def test_fixture_fields(self):
        b = B.discover(FIXTURE_ROOT)[0]
        yard = b.group('yard')
        self.assertEqual(yard.outputs[0], B.Output('out/fixture_yard_iso.png',
                                                   'Isometric, from the front left'))
        self.assertEqual(yard.outputs[1], B.Output('out/fixture_yard_top.png', None, 'plan'))
        self.assertEqual(yard.summary, '')
        wood = b.group('wood-hut')
        self.assertEqual(wood.scenes, [B.Scene('scenes/fixture-tiny/wood_hut.py', ('--all',),
                                               (('FIXTURE', '1'),))])
        self.assertEqual(wood.exports[0].caption, 'Litematica schematic')
        self.assertEqual(wood.readme, 'scenes/fixture-tiny/WOOD_HUT.md')
        self.assertEqual(len(wood.variants), 1)
        v = wood.variants[0]
        self.assertEqual((v.id, v.title, v.hero), ('spruce', 'Spruce',
                                                   'fixture_wood_hut_spruce_iso.png'))
        self.assertEqual(b.group('stone-hut').hero, 'fixture_stone_hut_iso.png')
        with self.assertRaises(KeyError):
            b.group('nope')

    def test_shared_scene_runs_once(self):
        b = B.discover(FIXTURE_ROOT)[0]
        self.assertEqual([s.path for s in b.scenes()],
                         ['scenes/fixture-tiny/yard.py', 'scenes/fixture-tiny/wood_hut.py'])

    def test_fixture_scenes_exist(self):
        for s in B.discover(FIXTURE_ROOT)[0].scenes():
            self.assertTrue(os.path.isfile(os.path.join(FIXTURE_ROOT, s.path)), s.path)

    def test_to_dict_is_json(self):
        d = B.discover(FIXTURE_ROOT)[0].to_dict()
        self.assertEqual(json.loads(json.dumps(d))['slug'], 'fixture-tiny')


class TestDiscovery(unittest.TestCase):
    def setUp(self):
        self.t = TempRoot()

    def tearDown(self):
        self.t.close()

    def test_no_scenes_folder(self):
        self.assertEqual(B.discover(self.t.root), [])

    def test_folders_without_manifest_are_ignored(self):
        os.makedirs(os.path.join(self.t.root, 'scenes', 'examples'))
        self.t.add('demo', MINIMAL)
        self.assertEqual([b.slug for b in B.discover(self.t.root)], ['demo'])

    def test_sorted_by_order_then_slug(self):
        self.t.add('zeta', MINIMAL)
        self.t.add('alpha', MINIMAL)
        self.t.add('mid', 'order = 5\n' + MINIMAL)
        self.assertEqual([b.slug for b in B.discover(self.t.root)], ['mid', 'alpha', 'zeta'])

    def test_defaults(self):
        self.t.add('my-demo', MINIMAL)
        b = B.discover(self.t.root)[0]
        self.assertEqual(b.slug, 'my-demo')
        self.assertEqual(b.order, B.DEFAULT_ORDER)
        self.assertIsNone(b.hero)
        self.assertIsNone(b.hero_ref)
        self.assertIsNone(b.readme)
        self.assertEqual(b.modules, [])
        g = b.renders[0]
        self.assertEqual(g.title, 'Full')
        self.assertEqual(g.summary, '')
        self.assertEqual(g.exports, [])
        self.assertEqual(g.scenes, [B.Scene('scenes/my-demo/full.py')])

    def test_readme_md_picked_up_by_default(self):
        p = self.t.add('demo', MINIMAL, files=('full.py', 'README.md'))
        self.assertEqual(B.load(p).readme, 'scenes/demo/README.md')

    def test_explicit_slug(self):
        self.t.add('folder', 'slug = "other"\n' + MINIMAL)
        self.assertEqual(B.discover(self.t.root)[0].slug, 'other')

    def test_duplicate_slug_across_styles(self):
        self.t.add('one', 'slug = "same"\n' + MINIMAL)
        self.t.add('two', 'slug = "same"\n' + MINIMAL)
        with self.assertRaises(B.ManifestError) as cm:
            B.discover(self.t.root)
        self.assertIn("duplicate slug 'same'", str(cm.exception))

    def test_discover_reports_every_bad_manifest(self):
        self.t.add('one', 'title = "x"\n')
        self.t.add('two', 'summary = "x"\n')
        with self.assertRaises(B.ManifestError) as cm:
            B.discover(self.t.root)
        files = {p[0] for p in cm.exception.problems}
        self.assertEqual(files, {'scenes/one/style.toml', 'scenes/two/style.toml'})

    def test_nested_manifest_is_a_problem(self):
        # A style.toml below scenes/<style>/ is read by no tool, so its renders
        # would silently miss the docs site; discover() and check must say so.
        self.t.add('one', MINIMAL)
        self.t.add('one/sub', MINIMAL)
        self.t.add('one/deep/er', MINIMAL)
        self.assertEqual(B.stray_manifests(self.t.root),
                         ['scenes/one/deep/er/style.toml', 'scenes/one/sub/style.toml'])
        with self.assertRaises(B.ManifestError) as cm:
            B.discover(self.t.root)
        files = {p[0] for p in cm.exception.problems}
        self.assertEqual(files, {'scenes/one/sub/style.toml', 'scenes/one/deep/er/style.toml'})
        self.assertIn('scenes/one/sub/style.toml: is not read', str(cm.exception))
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(B.main(['--root', self.t.root, 'check']), 1)
        self.assertIn('scenes/one/sub/style.toml', err.getvalue())

    def test_top_level_manifests_are_not_stray(self):
        self.t.add('one', MINIMAL)
        self.t.add('two', 'slug = "two"\n' + MINIMAL)
        self.assertEqual(B.stray_manifests(self.t.root), [])
        self.assertEqual(len(B.discover(self.t.root)), 2)


class TestValidation(unittest.TestCase):
    """Each validation error names the manifest file and the field."""

    def setUp(self):
        self.t = TempRoot()

    def tearDown(self):
        self.t.close()

    def problems(self, manifest, files=('full.py',), name='demo'):
        p = self.t.add(name, manifest, files)
        with self.assertRaises(B.ManifestError) as cm:
            B.load(p)
        for f, _, _ in cm.exception.problems:
            self.assertEqual(f, f'scenes/{name}/style.toml')
        return {fld: msg for _, fld, msg in cm.exception.problems}

    def assertProblem(self, manifest, fld, text, **kw):
        probs = self.problems(manifest, **kw)
        self.assertIn(fld, probs, probs)
        self.assertIn(text, probs[fld])

    def test_invalid_toml(self):
        self.assertProblem('title = \n', '', 'invalid TOML')

    def test_message_names_file_and_field(self):
        p = self.t.add('demo', MINIMAL.replace('title = "Demo"', ''))
        with self.assertRaises(B.ManifestError) as cm:
            B.load(p)
        self.assertEqual(str(cm.exception), 'scenes/demo/style.toml: title: is required')

    def test_missing_title_and_summary(self):
        probs = self.problems('[[render]]\nid = "f"\nscene = "full.py"\noutputs = ["out/a.png"]\n')
        self.assertEqual(probs['title'], 'is required')
        self.assertEqual(probs['summary'], 'is required')

    def test_unknown_top_key(self):
        self.assertProblem('titel = "x"\n' + MINIMAL, 'titel', 'unknown key')

    def test_unknown_group_key(self):
        self.assertProblem(MINIMAL + 'output = ["out/x.png"]\n', 'render[0].output', 'unknown key')

    def test_schema(self):
        self.assertProblem('schema = 2\n' + MINIMAL, 'schema', 'unsupported schema')

    def test_bad_slug(self):
        self.assertProblem('slug = "Bad_Slug"\n' + MINIMAL, 'slug', 'lowercase')

    def test_bad_folder_name_needs_slug(self):
        self.assertProblem(MINIMAL, 'slug', 'not a valid slug', name='Bad_Folder')

    def test_order_must_be_int(self):
        self.assertProblem('order = "1"\n' + MINIMAL, 'order', 'integer')

    def test_module_or_render_required(self):
        self.assertProblem('title = "x"\nsummary = "y"\n', 'module',
                           'at least one [[module]] or [[render]]')

    def test_render_optional(self):
        """A style may have modules only, with no whole-style render."""
        t = TempRoot()
        try:
            p = t.add('demo', '''
                title = "Demo"
                summary = "A demo."
                [[module]]
                id = "hut"
                title = "Hut"
                summary = "A hut."
                scene = "full.py"
                outputs = ["out/hut_*.png"]
                ''')
            b = B.load(p, t.root)
        finally:
            t.close()
        self.assertEqual(b.renders, [])
        self.assertEqual([g.id for g in b.modules], ['hut'])

    def test_render_not_array(self):
        self.assertProblem('title = "x"\nsummary = "y"\n[render]\nid = "a"\n', 'render',
                           'array of tables')

    def test_group_id_required_and_format(self):
        self.assertProblem(MINIMAL.replace('id = "full"', ''), 'render[0].id', 'is required')
        self.assertProblem(MINIMAL.replace('id = "full"', 'id = "Full Render"'),
                           'render[0].id', 'lowercase')

    def test_duplicate_ids_across_renders_and_modules(self):
        m = MINIMAL + ('[[module]]\nid = "full"\ntitle = "M"\nsummary = "s"\n'
                       'scene = "full.py"\noutputs = ["out/m.png"]\n')
        self.assertProblem(m, 'module[0].id', "duplicate id 'full'")

    def test_module_title_and_summary_required(self):
        probs = self.problems(MINIMAL + '[[module]]\nid = "m"\nscene = "full.py"\n'
                                        'outputs = ["out/m.png"]\n')
        self.assertEqual(probs['module[0].title'], 'is required')
        self.assertEqual(probs['module[0].summary'], 'is required')

    def test_scene_required(self):
        self.assertProblem(MINIMAL.replace('scene = "full.py"', ''), 'render[0].scene',
                           'is required')

    def test_scene_missing_file(self):
        self.assertProblem(MINIMAL.replace('full.py', 'gone.py'), 'render[0].scene',
                           'does not exist')

    def test_scene_outside_folder(self):
        self.assertProblem(MINIMAL.replace('"full.py"', '"../other/full.py"'),
                           'render[0].scene', 'inside the style folder')

    def test_scene_must_be_python(self):
        self.assertProblem(MINIMAL.replace('"full.py"', '"notes.md"'), 'render[0].scene',
                           '.py scene file', files=('full.py', 'notes.md'))

    def test_scene_list_and_table(self):
        p = self.t.add('demo', MINIMAL.replace(
            'scene = "full.py"',
            'scene = ["full.py", {path = "b.py", args = ["--x"], env = {K = "v"}}]'),
            files=('full.py', 'b.py'))
        g = B.load(p).renders[0]
        self.assertEqual(g.scenes, [B.Scene('scenes/demo/full.py'),
                                    B.Scene('scenes/demo/b.py', ('--x',), (('K', 'v'),))])

    def test_scene_table_errors(self):
        probs = self.problems(MINIMAL.replace(
            'scene = "full.py"', 'scene = [{path = "full.py", args = "x", env = {K = 1}, y = 1}]'))
        self.assertIn('list of strings', probs['render[0].scene[0].args'])
        self.assertIn('string values', probs['render[0].scene[0].env'])
        self.assertIn('unknown key', probs['render[0].scene[0].y'])

    def test_scene_empty_list(self):
        self.assertProblem(MINIMAL.replace('scene = "full.py"', 'scene = []'),
                           'render[0].scene', 'at least one')

    def test_outputs_required(self):
        self.assertProblem(MINIMAL.replace('outputs = ["out/demo_*.png"]', ''),
                           'render[0].outputs', 'is required')
        self.assertProblem(MINIMAL.replace('["out/demo_*.png"]', '[]'),
                           'render[0].outputs', 'at least one')

    def test_outputs_must_be_under_out(self):
        self.assertProblem(MINIMAL.replace('out/demo_*.png', 'scenes/*.py'),
                           'render[0].outputs[0]', 'must start with "out/"')
        self.assertProblem(MINIMAL.replace('out/demo_*.png', 'out/../x.png'),
                           'render[0].outputs[0]', 'must start with "out/"')

    def test_output_table_and_caption(self):
        self.assertProblem(MINIMAL.replace('["out/demo_*.png"]', '[{caption = "c"}]'),
                           'render[0].outputs[0].glob', 'is required')
        self.assertProblem(MINIMAL.replace('["out/demo_*.png"]', '[{glob = "out/a.png", cap = "c"}]'),
                           'render[0].outputs[0].cap', 'unknown key')
        self.assertProblem(MINIMAL.replace('["out/demo_*.png"]', '[3]'),
                           'render[0].outputs[0]', 'glob string or')

    def test_output_kind(self):
        bp = B.load(self.t.add('demo', MINIMAL.replace(
            '["out/demo_*.png"]', '[{glob = "out/demo_a.png", kind = "section"}]')))
        self.assertEqual(bp.renders[0].outputs[0].kind, 'section')
        self.assertProblem(MINIMAL.replace('["out/demo_*.png"]',
                                           '[{glob = "out/a.png", kind = "elevation"}]'),
                           'render[0].outputs[0].kind', 'must be one of view, plan, section')
        self.assertProblem(MINIMAL + 'exports = [{glob = "out/a.nbt", kind = "plan"}]\n',
                           'render[0].exports[0].kind', 'unknown key')

    def test_infer_kind(self):
        for name, kind in [('hut_iso_front.png', 'view'), ('hut_front_elevation.png', 'view'),
                           ('hut_plan_basement.png', 'plan'), ('pen_top.png', 'plan'),
                           ('hut_cutaway_b.png', 'section'), ('tower_spec_cut.png', 'section'),
                           ('lava_cross.png', 'section'), ('wall_profiles.png', 'section'),
                           ('hut_layer_03.png', 'layer'), ('hut_layers_plan.png', 'layer'),
                           ('cutting_room.png', 'view')]:
            self.assertEqual(B.infer_kind(name), kind, name)

    def test_exports_validated_like_outputs(self):
        self.assertProblem(MINIMAL + 'exports = ["x.litematic"]\n', 'render[0].exports[0]',
                           'must start with "out/"')

    def test_group_hero(self):
        self.assertProblem(MINIMAL + 'hero = "other.png"\n', 'render[0].hero', 'matches none')
        self.assertProblem(MINIMAL + 'hero = "out/demo_a.png"\n', 'render[0].hero',
                           'file name, not a path')
        p = self.t.add('ok', MINIMAL + 'hero = "demo_iso.png"\n')
        self.assertEqual(B.load(p).renders[0].hero, 'demo_iso.png')
        p = self.t.add('ok2', MINIMAL + 'hero = "demo_iso*"\n')      # patterns are not checked
        self.assertEqual(B.load(p).renders[0].hero, 'demo_iso*')

    def test_style_hero(self):
        self.assertProblem('hero = "full"\n' + MINIMAL, 'hero', '"<render or module id>/<file name>"')
        self.assertProblem('hero = "nope/demo_a.png"\n' + MINIMAL, 'hero', "no render or module 'nope'")
        self.assertProblem('hero = "full/zzz.png"\n' + MINIMAL, 'hero', 'matches none')

    def test_readme(self):
        self.assertProblem('readme = "GONE.md"\n' + MINIMAL, 'readme', 'does not exist')
        self.assertProblem(MINIMAL + 'readme = "../x.md"\n', 'render[0].readme', 'inside the style')

    def test_variants(self):
        base = MINIMAL + ('[[module]]\nid = "m"\ntitle = "M"\nsummary = "s"\n'
                          'scene = "full.py"\noutputs = ["out/m_*.png"]\n')
        probs = self.problems(base + '[[module.variants]]\nid = "a"\n'
                                     '[[module.variants]]\nid = "a"\ntitle = "A"\noutputs = ["out/v.png"]\n'
                                     'colour = "red"\n')
        self.assertEqual(probs['module[0].variants[0].title'], 'is required')
        self.assertEqual(probs['module[0].variants[0].outputs'], 'is required')
        self.assertIn("duplicate variant id 'a'", probs['module[0].variants[1].id'])
        self.assertIn('unknown key', probs['module[0].variants[1].colour'])

    def test_mason(self):
        base = MINIMAL + ('[[module]]\nid = "m"\ntitle = "M"\nsummary = "s"\n'
                          'scene = ["full.py", "a.mason.yaml"]\noutputs = ["out/m_*.png"]\n')
        files = ('full.py', 'a.mason.yaml', 'b.variant.toml', 'notes.md')
        p = self.t.add('demo', base + 'mason = "a.mason.yaml"\n[[module.variants]]\nid = "b"\n'
                                      'title = "B"\noutputs = ["out/b.png"]\n'
                                      'mason = ["b.variant.toml"]\n', files)
        g = B.load(p).modules[0]
        self.assertEqual(g.mason, ['scenes/demo/a.mason.yaml'])
        self.assertEqual(g.variants[0].mason, ['scenes/demo/b.variant.toml'])
        g.mason = []                                         # without the key: the scene's
        self.assertEqual(g.mason_files, ['scenes/demo/a.mason.yaml'])
        self.assertProblem(base + 'mason = "gone.mason.yaml"\n', 'module[0].mason',
                           'does not exist', files=files)
        self.assertProblem(base + 'mason = ["notes.md"]\n', 'module[0].mason[0]',
                           'must be a Mason building file', files=files)
        self.assertProblem(base + 'mason = "../x.mason.yaml"\n', 'module[0].mason',
                           'inside the style folder', files=files)
        self.assertProblem(base + 'mason = 3\n', 'module[0].mason', 'path string', files=files)
        self.assertProblem(MINIMAL + 'mason = "a.mason.yaml"\n', 'render[0].mason',
                           'unknown key', files=files)

    def test_variants_only_on_modules(self):
        self.assertProblem(MINIMAL + '[[render.variants]]\nid = "a"\n', 'render[0].variants',
                           'unknown key')

    def test_collects_every_problem(self):
        probs = self.problems('titel = "x"\n[[render]]\nid = "A"\n')
        self.assertTrue({'titel', 'title', 'summary', 'render[0].id', 'render[0].scene',
                         'render[0].outputs'} <= set(probs), probs)


class TestCities(unittest.TestCase):
    """kind = "city" and style = "<slug>": a city built in a style."""

    STYLE = MINIMAL

    def setUp(self):
        self.t = TempRoot()

    def tearDown(self):
        self.t.close()

    def city(self, extra='kind = "city"\nstyle = "demo"\n'):
        return extra + MINIMAL.replace('"Demo"', '"Town"')

    def test_fixture_city(self):
        town = B.discover(FIXTURE_ROOT)[1]
        self.assertEqual((town.slug, town.kind, town.style, town.is_city),
                         ('fixture-town', 'city', 'fixture-tiny', True))
        self.assertEqual([g.id for g in town.renders], ['street'])
        self.assertEqual(town.modules, [])

    def test_city_and_helpers(self):
        self.t.add('demo', self.STYLE)
        self.t.add('town', self.city())
        bps = B.discover(self.t.root)
        self.assertEqual([b.slug for b in B.styles_only(bps)], ['demo'])
        self.assertEqual([b.slug for b in B.cities(bps)], ['town'])
        self.assertEqual([b.slug for b in B.cities(bps, 'demo')], ['town'])
        self.assertEqual(B.cities(bps, 'other'), [])

    def test_style_default_kind(self):
        b = B.load(self.t.add('demo', self.STYLE), self.t.root)
        self.assertEqual((b.kind, b.style), ('style', None))

    def test_city_needs_style(self):
        p = self.t.add('town', self.city('kind = "city"\n'))
        with self.assertRaises(B.ManifestError) as cm:
            B.load(p, self.t.root)
        self.assertIn('scenes/town/style.toml: style: is required', str(cm.exception))

    def test_unknown_kind(self):
        p = self.t.add('town', self.city('kind = "village"\n'))
        with self.assertRaises(B.ManifestError) as cm:
            B.load(p, self.t.root)
        self.assertIn("kind: 'village' must be one of style, city", str(cm.exception))

    def test_style_key_only_on_cities(self):
        p = self.t.add('demo', 'style = "x"\n' + self.STYLE)
        with self.assertRaises(B.ManifestError) as cm:
            B.load(p, self.t.root)
        self.assertIn('style: only a city names the style', str(cm.exception))

    def test_style_must_exist(self):
        self.t.add('town', self.city())
        with self.assertRaises(B.ManifestError) as cm:
            B.discover(self.t.root)
        self.assertIn("scenes/town/style.toml: style: names no style 'demo'", str(cm.exception))

    def test_style_must_not_be_a_city(self):
        self.t.add('demo', self.STYLE)
        self.t.add('town', self.city())
        self.t.add('suburb', self.city('kind = "city"\nstyle = "town"\n'))
        with self.assertRaises(B.ManifestError) as cm:
            B.discover(self.t.root)
        self.assertIn("scenes/suburb/style.toml: style: 'town' is a city", str(cm.exception))

    def test_city_slug_shares_the_namespace(self):
        self.t.add('demo', self.STYLE)
        self.t.add('town', 'slug = "demo"\n' + self.city())
        with self.assertRaises(B.ManifestError) as cm:
            B.discover(self.t.root)
        self.assertIn("duplicate slug 'demo'", str(cm.exception))


class TestCLI(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = B.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_check_ok(self):
        code, out, _ = self.run_cli('--root', FIXTURE_ROOT, 'check')
        self.assertEqual(code, 0)
        self.assertIn('ok: 1 style(s), 1 city(ies), 4 render(s) and module(s)', out)

    def test_list(self):
        code, out, _ = self.run_cli('--root', FIXTURE_ROOT, 'list')
        self.assertEqual(code, 0)
        self.assertIn('fixture-tiny', out)
        self.assertIn('wood-hut', out)
        self.assertIn('Fixture: tiny town  city built in fixture-tiny', out)

    def test_list_json(self):
        code, out, _ = self.run_cli('--root', FIXTURE_ROOT, 'list', '--json')
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data[0]['modules'][1]['variants'][0]['id'], 'spruce')
        self.assertEqual((data[1]['kind'], data[1]['style']), ('city', 'fixture-tiny'))

    def test_check_fails_with_file_and_field(self):
        t = TempRoot()
        try:
            t.add('demo', 'title = "x"\n')
            code, _, err = self.run_cli('--root', t.root, 'check')
        finally:
            t.close()
        self.assertEqual(code, 1)
        self.assertIn('scenes/demo/style.toml: summary: is required', err)


if __name__ == '__main__':
    unittest.main()
