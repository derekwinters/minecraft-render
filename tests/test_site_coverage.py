"""Tests for the docs-site render check (blockrender/tools/site_coverage.py),
spec docs/tools/render-cli.md ("Every render on the site").

    python -m unittest discover -s tests
"""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from blockrender.tools import site_coverage as C                     # noqa: E402
from blockrender.tools.__main__ import main as tools_main            # noqa: E402
import test_render_cli as T                                          # noqa: E402
from test_render_cli import FixtureCase                              # noqa: E402


def check(*argv, env=None):
    """Run `site-coverage` quietly; return (exit code, output)."""
    buf = io.StringIO()
    old = {k: os.environ.get(k) for k in (env or {})}
    os.environ.update(env or {})
    try:
        with redirect_stdout(buf), redirect_stderr(buf):
            code = tools_main(['site-coverage', *argv])
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return code, buf.getvalue()


class TestFixturePasses(FixtureCase):
    def test_fixture_has_every_render_on_the_site(self):
        code, log = self.render('--all')
        self.assertEqual(code, 0, log)
        code, out = check('--renders', self.out, '--no-github')
        self.assertEqual(code, 0, out)
        self.assertIn('ok: every render is on the docs site', out)
        self.assertNotIn('::error', out)


class TestUnlistedRenderFails(FixtureCase):
    """The fixture plus a blueprint whose scene writes one image no glob lists."""

    def setUp(self):
        super().setUp()
        self.add_blueprint('demo', T.TestRenderCheck.MANIFEST,
                           {'scene.py': T.TestRenderCheck.SCENE, 'other.py': 'pass\n'})
        code, log = self.render('--all', '--jobs', '2')
        self.assertEqual(code, 0, log)

    def test_fails_and_names_file_scene_and_blueprint(self):
        code, out = check('--renders', self.out, '--no-github')
        self.assertEqual(code, 1, out)
        self.assertIn('1 render missing from the docs site', out)
        self.assertIn('out/demo_extra_iso.png', out)
        self.assertIn('written by: scenes/demo/scene.py', out)
        self.assertIn('blueprint:  demo  (scenes/demo/blueprint.toml)', out)
        self.assertIn('demo/full', out)
        self.assertIn('outputs', out)                     # how to fix
        self.assertNotIn('_demo_tiles', out)               # scratch is not a render
        self.assertNotIn('demo_mod_iso', out)              # listed by another group
        self.assertNotIn('::error', out)

    def test_github_annotations_and_summary(self):
        with tempfile.NamedTemporaryFile('r', suffix='.md', delete=False) as f:
            summary = f.name
        try:
            code, out = check('--renders', self.out,
                              env={'GITHUB_ACTIONS': 'true', 'GITHUB_STEP_SUMMARY': summary})
            self.assertEqual(code, 1, out)
            errors = [l for l in out.splitlines() if l.startswith('::error ')]
            self.assertEqual(len(errors), 1, out)
            self.assertTrue(errors[0].startswith(
                '::error file=scenes/demo/blueprint.toml,title=Render missing from the docs site::'
                'out/demo_extra_iso.png is written by scenes/demo/scene.py'), errors[0])
            with open(summary) as f:
                md = f.read()
            self.assertIn('### Docs site includes every render', md)
            self.assertIn('| `out/demo_extra_iso.png` | `scenes/demo/scene.py` | demo | '
                          '`demo/full` |', md)
        finally:
            os.unlink(summary)


class TestCannotCheck(FixtureCase):
    def test_missing_index(self):
        code, out = check('--renders', os.path.join(self.tmp.name, 'none'), '--no-github')
        self.assertEqual(code, 2)
        self.assertIn('not found', out)

    def test_old_index_without_render_check(self):
        os.makedirs(self.out)
        with open(os.path.join(self.out, 'index.json'), 'w') as f:
            json.dump({'schema': 1, 'blueprints': []}, f)
        code, out = check('--renders', self.out, '--no-github')
        self.assertEqual(code, 2)
        self.assertIn('older render CLI', out)

    def test_partial_render(self):
        self.assertEqual(self.render('--all', '--module', 'yard')[0], 0)
        code, out = check('--renders', self.out, '--github',
                          env={'GITHUB_STEP_SUMMARY': ''})
        self.assertEqual(code, 2)
        self.assertIn('partial render', out)
        self.assertIn('::error title=Docs site render check::', out)


class TestFormatting(unittest.TestCase):
    def test_manifest_of(self):
        self.assertEqual(C.manifest_of({'blueprints': ['a-b']}), 'scenes/a-b/blueprint.toml')
        self.assertEqual(C.manifest_of({'scenes': ['scenes/x/y.py --all']}),
                         'scenes/x/blueprint.toml')
        self.assertIsNone(C.manifest_of({'source': 'out/a.png'}))

    def test_unknown_writer(self):
        code, text = C.report({'selection': 'all', 'scenes_run': 1, 'unlisted': [
            {'source': 'out/a.png', 'scenes': [], 'blueprints': [], 'groups': []}]})
        self.assertEqual(code, 1)
        self.assertIn('written by: unknown', text)

    def test_failed_scenes_are_noted(self):
        code, text = C.report({'selection': 'all', 'scenes_run': 2, 'scenes_failed': 1,
                               'unlisted': []})
        self.assertEqual(code, 0)
        self.assertIn('1 scene(s) failed', text)

    def test_annotation_escaping(self):
        self.assertEqual(C._escape_prop('a:b,c%'), 'a%3Ab%2Cc%25')
        self.assertEqual(C._escape('a\nb'), 'a%0Ab')


if __name__ == '__main__':
    unittest.main()
