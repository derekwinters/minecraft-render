"""Tests for the render CLI (blockrender/tools/render.py), spec docs/tools/render-cli.md.

    python -m unittest discover -s tests
"""
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender.tools import render as R                            # noqa: E402
from blockrender.tools.__main__ import main as tools_main            # noqa: E402

FIXTURE_ROOT = os.path.join(HERE, 'fixtures', 'styles')


def run(*argv):
    """Run the CLI quietly; return (exit code, stdout + stderr)."""
    buf = io.StringIO()
    with redirect_stdout(buf), redirect_stderr(buf):
        code = tools_main(list(argv))
    return code, buf.getvalue()


def comparable(index):
    """index.json without the parts that differ between two runs of the same
    scenes: the scene and run times (R14)."""
    index = json.loads(json.dumps(index))
    index['render_check'].pop('scene_seconds', None)
    index['render_check'].pop('wall_seconds', None)
    return index


def tree(d, no_index=False):
    """{relative path: sha256} of every file under d, logs excluded (index.json too
    with no_index, since its times differ between runs)."""
    out = {}
    for base, _, files in os.walk(d):
        for f in files:
            p = os.path.join(base, f)
            rel = os.path.relpath(p, d).replace(os.sep, '/')
            if rel.startswith('_logs/') or (no_index and rel == 'index.json'):
                continue
            with open(p, 'rb') as fh:
                out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


class FixtureCase(unittest.TestCase):
    """Each test gets its own copy of the fixture root, so out/ never collides."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.join(self.tmp.name, 'root')
        shutil.copytree(FIXTURE_ROOT, self.root,
                        ignore=shutil.ignore_patterns('out', '__pycache__'))
        self.out = os.path.join(self.tmp.name, 'renders')

    def tearDown(self):
        self.tmp.cleanup()

    def render(self, *extra, out=None):
        return run('render', '--root', self.root, '--out', out or self.out, *extra)

    def index(self, out=None):
        with open(os.path.join(out or self.out, 'index.json')) as f:
            return json.load(f)

    def add_style(self, name, manifest, scenes):
        d = os.path.join(self.root, 'scenes', name)
        os.makedirs(d, exist_ok=True)
        for fname, body in scenes.items():
            with open(os.path.join(d, fname), 'w') as f:
                f.write(textwrap.dedent(body))
        with open(os.path.join(d, 'style.toml'), 'w') as f:
            f.write(textwrap.dedent(manifest))


class TestFixtureRender(FixtureCase):
    @classmethod
    def setUpClass(cls):
        # One full render of the fixture shared by the read-only tests below.
        cls.case = FixtureCase()
        cls.case.setUp()
        cls.code, cls.log = cls.case.render('--all', '--jobs', '2')
        cls.idx = cls.case.index()
        cls.o = cls.case.out

    @classmethod
    def tearDownClass(cls):
        cls.case.tearDown()

    def setUp(self):
        pass

    def tearDown(self):
        pass

    def test_exit_ok(self):
        self.assertEqual(self.code, 0, self.log)

    def test_layout(self):
        files = set(tree(self.o))
        for p in ['index.json',
                  'fixture-tiny/yard/fixture_yard_iso.png',
                  'fixture-tiny/yard/fixture_yard_top.png',
                  'fixture-tiny/stone-hut/fixture_stone_hut_iso.png',
                  'fixture-tiny/wood-hut/fixture_wood_hut_oak_iso.png',
                  'fixture-tiny/wood-hut/wood_hut.litematic',
                  'fixture-tiny/wood-hut/spruce/fixture_wood_hut_spruce_iso.png']:
            self.assertIn(p, files)
        # the variant's image is not also in the module folder
        self.assertNotIn('fixture-tiny/wood-hut/fixture_wood_hut_spruce_iso.png', files)

    def test_logs_per_scene(self):
        logs = sorted(os.listdir(os.path.join(self.o, '_logs')))
        self.assertEqual(len(logs), 3, logs)          # yard.py runs once (shared), + the city's
        self.assertTrue(any(l.startswith('scenes__fixture-tiny__yard.py') for l in logs))
        with open(os.path.join(self.o, '_logs', [l for l in logs if 'wood' in l][0])) as f:
            text = f.read()
        self.assertIn('--all', text)
        self.assertIn('exit code 0', text)

    def test_index_top(self):
        self.assertEqual(self.idx['schema'], 1)
        self.assertIn('commit', self.idx)
        self.assertIn('dirty', self.idx)
        self.assertTrue(self.idx['blockrender_hash'].startswith('sha256:'))
        self.assertEqual(self.idx['blockrender_hash'], R.library_hash())
        self.assertEqual(self.idx['warnings'], [])
        bp, town = self.idx['styles']
        self.assertEqual(bp['slug'], 'fixture-tiny')
        self.assertEqual((bp['kind'], bp['style']), ('style', None))
        self.assertEqual((town['slug'], town['kind'], town['style']),
                         ('fixture-town', 'city', 'fixture-tiny'))
        self.assertEqual(town['hero'], 'fixture-town/street/fixture_town_iso.png')
        self.assertTrue(os.path.isfile(os.path.join(self.o, town['hero'])))
        self.assertEqual(bp['title'], 'Fixture: tiny yard')
        self.assertEqual(bp['order'], 900)
        self.assertEqual(bp['readme'], 'scenes/fixture-tiny/README.md')
        self.assertEqual(bp['hero'], 'fixture-tiny/yard/fixture_yard_iso.png')
        self.assertEqual([g['id'] for g in bp['renders']], ['yard'])
        self.assertEqual([g['id'] for g in bp['modules']], ['stone-hut', 'wood-hut'])

    def group(self, gid):
        bp = self.idx['styles'][0]
        return next(g for g in bp['renders'] + bp['modules'] if g['id'] == gid)

    def test_images_and_captions(self):
        yard = self.group('yard')
        self.assertEqual(yard['status'], 'ok')
        self.assertEqual(yard['problems'], [])
        iso, top = yard['images']                      # manifest order
        self.assertEqual(iso['caption'], 'Isometric, from the front left')
        self.assertEqual(iso['source'], 'out/fixture_yard_iso.png')
        self.assertEqual(iso['view'], 'iso')
        self.assertEqual(top['caption'], 'top')       # derived: group id prefix stripped
        self.assertEqual(iso['kind'], 'view')         # inferred from the file name
        self.assertEqual(top['kind'], 'plan')         # set in the manifest
        for im in yard['images']:
            self.assertGreater(im['width'], 0)
            self.assertGreater(im['height'], 0)
            self.assertTrue(os.path.isfile(os.path.join(self.o, im['path'])))
        self.assertEqual(yard['hero'], 'fixture-tiny/yard/fixture_yard_iso.png')
        self.assertEqual(yard['scenes'], ['scenes/fixture-tiny/yard.py'])
        self.assertEqual(len(yard['logs']), 1)

    def test_module_exports_variants(self):
        wood = self.group('wood-hut')
        self.assertEqual(wood['readme'], 'scenes/fixture-tiny/WOOD_HUT.md')
        self.assertEqual([i['caption'] for i in wood['images']], ['iso'])
        exp, nbt, viewer = wood['exports']
        self.assertEqual(nbt['file'], 'wood_hut.nbt')
        self.assertEqual(viewer['file'], 'wood_hut_viewer.html')
        self.assertEqual(exp['path'], 'fixture-tiny/wood-hut/wood_hut.litematic')
        self.assertEqual(exp['caption'], 'Litematica schematic')
        self.assertGreater(exp['bytes'], 0)
        self.assertEqual(wood['scenes'], ['scenes/fixture-tiny/wood_hut.py --all'])
        var, = wood['variants']
        self.assertEqual(var['id'], 'spruce')
        self.assertEqual(var['status'], 'ok')
        self.assertEqual(var['hero'],
                         'fixture-tiny/wood-hut/spruce/fixture_wood_hut_spruce_iso.png')
        self.assertEqual(var['images'][0]['caption'], 'iso')

    def test_group_hero(self):
        self.assertEqual(self.group('stone-hut')['hero'],
                         'fixture-tiny/stone-hut/fixture_stone_hut_iso.png')

    def test_summary_printed(self):
        self.assertIn('fixture-tiny', self.log)
        self.assertIn('3 scene(s)', self.log)
        self.assertIn('fixture-town/street', self.log)

    def test_render_check_every_image_listed(self):
        check = self.idx['render_check']
        self.assertEqual(check['selection'], 'all')
        self.assertEqual(check['scenes_run'], 3)
        self.assertEqual(check['scenes_failed'], 0)
        self.assertEqual(check['unlisted'], [])
        self.assertEqual(check['scratch'], [])


class TestSelectionAndErrors(FixtureCase):
    def test_requires_selection(self):
        code, log = self.render()
        self.assertEqual(code, 2)
        self.assertIn('--all', log)

    def test_unknown_style_or_module(self):
        self.assertEqual(self.render('--style', 'nope')[0], 2)
        self.assertEqual(self.render('--all', '--module', 'nope')[0], 2)

    def test_manifest_error_is_usage_error(self):
        self.add_style('broken', 'title = "x"\n', {})
        code, log = self.render('--all')
        self.assertEqual(code, 2)
        self.assertIn('scenes/broken/style.toml', log)

    def test_module_filter_runs_only_its_scenes(self):
        code, log = self.render('--all', '--module', 'wood-hut')
        self.assertEqual(code, 0, log)
        self.assertEqual(len(os.listdir(os.path.join(self.out, '_logs'))), 1)
        bp, = self.index()['styles']
        self.assertEqual(bp['renders'], [])
        self.assertEqual([g['id'] for g in bp['modules']], ['wood-hut'])
        self.assertFalse(os.path.exists(os.path.join(self.out, 'fixture-tiny', 'yard')))

    def test_failing_scene_and_missing_output_reported_per_module(self):
        self.add_style('demo', '''
            title = "Demo"
            summary = "Failure cases."
            [[render]]
            id = "full"
            scene = "good.py"
            outputs = ["out/demo_full_*.png", "out/demo_nothing_*.png"]
            [[module]]
            id = "bad"
            title = "Bad"
            summary = "Crashes."
            scene = "bad.py"
            outputs = ["out/demo_bad_*.png"]
            ''', {
            'good.py': '''
                from blockrender import World, render, iso
                w = World()
                w.put(0, 0, 0, 'stone')
                render(w, iso('front-left'), 'out/demo_full_iso.png', scale=8)
                ''',
            'bad.py': 'raise SystemExit("boom from bad.py")\n',
        })
        code, log = self.render('--style', 'demo', '--keep-going', '--jobs', '1')
        self.assertEqual(code, 1, log)
        bp, = self.index()['styles']
        full, = bp['renders']
        bad, = bp['modules']
        self.assertEqual(full['status'], 'incomplete')
        self.assertTrue(any('out/demo_nothing_*.png' in p for p in full['problems']))
        self.assertEqual(len(full['images']), 1)       # found files are still collected
        self.assertEqual(bad['status'], 'failed')
        self.assertTrue(any('bad.py' in p for p in bad['problems']))
        self.assertIn('demo/bad', log)
        with open(os.path.join(self.out, bad['logs'][0])) as f:
            self.assertIn('boom from bad.py', f.read())

    def test_stop_on_first_failure_skips_the_rest(self):
        self.add_style('demo', '''
            title = "Demo"
            summary = "Stops early."
            [[render]]
            id = "full"
            scene = "bad.py"
            outputs = ["out/demo_full_*.png"]
            [[module]]
            id = "later"
            title = "Later"
            summary = "Never runs."
            scene = "later.py"
            outputs = ["out/demo_later_*.png"]
            ''', {'bad.py': 'raise SystemExit(3)\n', 'later.py': 'open("out/demo_later_x.png", "w").close()\n'})
        code, log = self.render('--style', 'demo', '--jobs', '1')
        self.assertEqual(code, 1)
        bp, = self.index()['styles']
        self.assertEqual(bp['renders'][0]['status'], 'failed')
        self.assertEqual(bp['modules'][0]['status'], 'skipped')
        self.assertFalse(os.path.exists(os.path.join(self.root, 'out', 'demo_later_x.png')))

    def test_stale_files_are_not_outputs(self):
        os.makedirs(os.path.join(self.root, 'out'), exist_ok=True)
        self.add_style('demo', '''
            title = "Demo"
            summary = "Stale."
            [[render]]
            id = "full"
            scene = "noop.py"
            outputs = ["out/demo_old_*.png"]
            ''', {'noop.py': 'pass\n'})
        open(os.path.join(self.root, 'out', 'demo_old_iso.png'), 'w').close()
        code, log = self.render('--style', 'demo')
        self.assertEqual(code, 1)
        full = self.index()['styles'][0]['renders'][0]
        self.assertEqual(full['status'], 'incomplete')
        self.assertEqual(full['images'], [])
        self.assertTrue(any('stale' in w for w in self.index()['warnings']))

    def test_inherited_out_env_does_not_redirect_scenes(self):
        # Scenes may read OUT (default 'out'); a caller's OUT (the render action
        # used to export OUT=site-renders) must not move their files out of out/.
        self.add_style('demo', '''
            title = "Demo"
            summary = "OUT env."
            [[render]]
            id = "full"
            scene = "outenv.py"
            outputs = ["out/demo_env.png"]
            ''', {'outenv.py': '''
            import os
            d = os.environ.get('OUT', 'out')
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'demo_env.png'), 'w').close()
            '''})
        old = os.environ.get('OUT')
        os.environ['OUT'] = 'elsewhere'
        try:
            code, log = self.render('--style', 'demo')
        finally:
            if old is None:
                del os.environ['OUT']
            else:
                os.environ['OUT'] = old
        self.assertEqual(code, 0, log)
        self.assertFalse(os.path.exists(os.path.join(self.root, 'elsewhere')))
        full = self.index()['styles'][0]['renders'][0]
        self.assertEqual(full['status'], 'ok')

    def test_duplicate_claims_warn(self):
        self.add_style('demo', '''
            title = "Demo"
            summary = "Overlapping globs."
            [[render]]
            id = "full"
            scene = "a.py"
            outputs = ["out/demo_*.png"]
            [[module]]
            id = "hut"
            title = "Hut"
            summary = "Also claims it."
            scene = "b.py"
            outputs = ["out/demo_hut.png"]
            ''', {'a.py': 'open("out/demo_full.png", "w").close()\n',
                  'b.py': 'open("out/demo_hut.png", "w").close()\n'})
        code, log = self.render('--style', 'demo')
        self.assertEqual(code, 0, log)
        warns = self.index()['warnings']
        self.assertTrue(any('out/demo_hut.png' in w and 'different scenes' in w
                            for w in warns), warns)
        self.assertIn('warning', log.lower())

    def test_same_base_name_twice_in_a_group_is_a_problem(self):
        self.add_style('demo', '''
            title = "Demo"
            summary = "Name clash."
            [[render]]
            id = "full"
            scene = "a.py"
            outputs = ["out/demo_full.png"]
            exports = ["out/demo_3d/**/*.txt"]
            ''', {'a.py': '''
                import os
                open("out/demo_full.png", "w").close()
                for d in ("a", "b"):
                    os.makedirs(f"out/demo_3d/{d}", exist_ok=True)
                    open(f"out/demo_3d/{d}/notes.txt", "w").close()
                '''})
        code, log = self.render('--style', 'demo')
        self.assertEqual(code, 1, log)
        full = self.index()['styles'][0]['renders'][0]
        self.assertTrue(any('notes.txt' in p for p in full['problems']), full['problems'])


class TestRenderCheck(FixtureCase):
    """R12: images written under out/ that no outputs glob lists."""

    SCENE = '''
        import os
        from blockrender import World, render, iso
        w = World()
        w.put(0, 0, 0, 'stone')
        render(w, iso('front-left'), 'out/demo_full_iso.png', scale=8)
        render(w, iso('back-right'), 'out/demo_extra_iso.png', scale=8)
        render(w, iso('front-right'), 'out/demo_mod_iso.png', scale=8)
        os.makedirs('out/_demo_tiles', exist_ok=True)
        render(w, iso('front-left'), 'out/_demo_tiles/tile.png', scale=8)
        open('out/demo_notes.txt', 'w').close()
        '''
    MANIFEST = '''
        title = "Demo"
        summary = "Unlisted renders."
        [[render]]
        id = "full"
        scene = "scene.py"
        outputs = ["out/demo_full_*.png"]
        [[module]]
        id = "mod"
        title = "Mod"
        summary = "Listed by a module only."
        scene = "other.py"
        outputs = ["out/demo_mod_*.png"]
        '''

    def setUp(self):
        super().setUp()
        self.add_style('demo', self.MANIFEST,
                           {'scene.py': self.SCENE, 'other.py': 'pass\n'})

    def test_unlisted_image_is_recorded_with_its_scene(self):
        code, log = self.render('--all', '--jobs', '2')
        self.assertEqual(code, 0, log)        # unlisted renders do not change the exit status
        check = self.index()['render_check']
        self.assertEqual(check['selection'], 'all')
        # demo_mod_iso.png is listed (by another group's glob) and the tile is scratch;
        # demo_notes.txt is not an image. Only demo_extra_iso.png is missing.
        self.assertEqual(check['unlisted'], [{
            'source': 'out/demo_extra_iso.png',
            'scenes': ['scenes/demo/scene.py'],
            'styles': ['demo'],
            'groups': ['demo/full'],
        }])
        self.assertEqual(check['scratch'], ['out/_demo_tiles/tile.png'])
        self.assertTrue(any(w.startswith('unlisted: out/demo_extra_iso.png')
                            for w in self.index()['warnings']))
        self.assertIn('unlisted: out/demo_extra_iso.png', log)

    def test_unlisted_does_not_change_the_exit_status(self):
        # Only the site-coverage command fails on unlisted renders (R10 unchanged).
        code, log = self.render('--style', 'demo', '--module', 'full')
        self.assertEqual(code, 0, log)
        check = self.index()['render_check']
        self.assertEqual(check['selection'], 'partial')
        self.assertEqual([u['source'] for u in check['unlisted']], ['out/demo_extra_iso.png'])

    def test_inherited_writes_env_is_ignored(self):
        os.environ[R.WRITES_ENV] = os.path.join(self.tmp.name, 'leak.writes')
        try:
            self.render('--style', 'demo', '--module', 'full')
        finally:
            del os.environ[R.WRITES_ENV]
        self.assertFalse(os.path.exists(os.path.join(self.tmp.name, 'leak.writes')))
        self.assertEqual(self.index()['render_check']['unlisted'][0]['scenes'],
                         ['scenes/demo/scene.py'])

    def test_helpers(self):
        self.assertTrue(R.is_render('out/a.PNG'))
        self.assertTrue(R.is_render('out/a/b.webp'))
        self.assertFalse(R.is_render('out/a.litematic'))
        self.assertTrue(R.is_scratch('out/_tiles/a.png'))
        self.assertTrue(R.is_scratch('out/_a.png'))
        self.assertFalse(R.is_scratch('out/a_b/c_.png'))


class TestDeterminismAndIncremental(FixtureCase):
    def test_parallel_and_serial_give_the_same_files(self):
        a, b = os.path.join(self.tmp.name, 'a'), os.path.join(self.tmp.name, 'b')
        self.assertEqual(self.render('--all', '--jobs', '1', out=a)[0], 0)
        self.assertEqual(self.render('--all', '--jobs', '4', out=b)[0], 0)
        ta, tb = tree(a, True), tree(b, True)
        self.assertTrue(any(p.endswith('.png') for p in ta))
        self.assertTrue(any(p.endswith('.litematic') for p in ta))
        # Renders and exports are byte-identical (docs/tools/render-cli.md, Determinism).
        self.assertEqual(ta, tb)
        self.assertEqual(comparable(self.index(a)), comparable(self.index(b)))

    def test_partial_render_keeps_other_groups(self):
        self.assertEqual(self.render('--all')[0], 0)
        self.assertEqual(self.render('--all', '--module', 'stone-hut')[0], 0)
        bp, _ = self.index()['styles']
        self.assertEqual([g['id'] for g in bp['renders']], ['yard'])
        self.assertEqual([g['id'] for g in bp['modules']], ['stone-hut', 'wood-hut'])
        self.assertTrue(os.path.isfile(os.path.join(
            self.out, 'fixture-tiny', 'wood-hut', 'fixture_wood_hut_oak_iso.png')))

    def test_removed_group_is_dropped(self):
        self.assertEqual(self.render('--all')[0], 0)
        p = os.path.join(self.root, 'scenes', 'fixture-tiny', 'style.toml')
        with open(p) as f:
            text = f.read()
        head, _, _ = text.partition('[[module]]\nid = "wood-hut"')
        with open(p, 'w') as f:
            f.write(head)
        self.assertEqual(self.render('--all', '--module', 'yard')[0], 0)
        bp, _ = self.index()['styles']
        self.assertEqual([g['id'] for g in bp['modules']], ['stone-hut'])
        self.assertFalse(os.path.exists(os.path.join(self.out, 'fixture-tiny', 'wood-hut')))

    def test_clean(self):
        os.makedirs(self.out)
        open(os.path.join(self.out, 'junk.txt'), 'w').close()
        self.assertEqual(self.render('--all', '--clean')[0], 0)
        self.assertFalse(os.path.exists(os.path.join(self.out, 'junk.txt')))


class TestHelpers(unittest.TestCase):
    def test_view_name(self):
        self.assertEqual(R.view_name('logging_hut_plan_basement.png', 'out/logging_hut_*.png',
                                     'logging-hut'), 'plan basement')
        self.assertEqual(R.view_name('ward_plan.png', 'out/ward_plan.png', 'ward'), 'plan')
        self.assertEqual(R.view_name('fixture_yard_top.png', 'out/fixture_yard_top.png',
                                     'yard'), 'top')
        self.assertEqual(R.view_name('overview.png', 'out/overview.png', 'ward'),
                         'overview')

    def test_library_hash_is_stable(self):
        self.assertEqual(R.library_hash(), R.library_hash())


if __name__ == '__main__':
    unittest.main()
