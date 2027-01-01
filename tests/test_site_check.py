"""Tests for the docs site consistency check (blockrender/tools/site_check.py),
spec docs/tools/site-pages.md, "Consistency check".

    python -m unittest tests.test_site_check
"""
import io
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from blockrender.tools import site as S                              # noqa: E402
from blockrender.tools import site_check as C                        # noqa: E402

FIXTURE_ROOT = os.path.join(HERE, 'fixtures', 'styles')
MASON = 'site: 1x1 chunks\nbox: 3 wide, 3 deep, 2 tall\n'


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


class TestRepository(unittest.TestCase):

    def test_the_site_is_consistent(self):
        self.assertEqual(C.check(REPO), [])

    def test_cli(self):
        from blockrender.tools.__main__ import main
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(buf):
            self.assertEqual(main(['site-check']), 0)
        self.assertIn('skipped: dwarven', buf.getvalue())

    def test_python_only_is_the_ten_modules_and_only_shrinks(self):     # C6
        # The list may only shrink: a new entry here is a new module with no
        # live-editor link, which the rule forbids.
        self.assertLessEqual(C.PYTHON_ONLY, {
            'dwarven/dwarven-bridge', 'highneedle/chapel', 'highneedle/house',
            'highneedle/palette-study', 'highneedle/shop', 'highneedle/turret',
            'palespire/homes-street', 'palespire/mill', 'palespire/quarry',
            'palespire/workshop-street'})

    def test_dwarven_is_skipped_by_name(self):
        self.assertIn('dwarven', C.EXCLUDED_STYLES)
        self.assertEqual(len(C.EXCLUDED_STYLES), 1)


class TestProblems(unittest.TestCase):
    """Edits to a copy of the fixture root, with a docs folder of its own."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, 'root')
        shutil.copytree(FIXTURE_ROOT, self.root, ignore=shutil.ignore_patterns('out'))
        self.docs = os.path.join(self.root, 'docs')
        os.makedirs(self.docs)
        self.manifest = os.path.join(self.root, 'scenes', 'fixture-tiny', 'style.toml')

    def add(self, text, style='fixture-tiny'):
        path = os.path.join(self.root, 'scenes', style, 'style.toml')
        with open(path, 'a', encoding='utf-8') as f:
            f.write(text)

    def problems(self, python_only=frozenset({'fixture-tiny/stone-hut'})):
        return [msg for _, msg in C.check(self.root, self.docs, python_only)]

    def test_fixture_is_consistent(self):
        self.assertEqual(self.problems(), [])

    def test_module_without_mason(self):                                  # C6
        probs = self.problems(frozenset())                                # stone hut: Python only
        self.assertEqual(len(probs), 1, probs)
        self.assertIn('module stone-hut', C.check(self.root, self.docs, frozenset())[0][0])
        self.assertIn('has no Mason building the live editor can open', probs[0])
        self.assertIn('Do not add it to blockrender/tools/site_check.py PYTHON_ONLY', probs[0])
        self.add('\n[[module]]\nid = "shed"\ntitle = "Shed"\nsummary = "s"\nscene = "yard.py"\n'
                 'outputs = ["out/shed_*.png"]\n')                        # a new Python-only module
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn('has no Mason building the live editor can open', probs[0])

    def test_stale_python_only_entries(self):                              # C6
        probs = self.problems(frozenset({'fixture-tiny/stone-hut', 'fixture-tiny/wood-hut',
                                         'fixture-tiny/gone'}))
        self.assertEqual(sorted(probs), [
            'fixture-tiny/gone: no such module any more; remove it from the list',
            'fixture-tiny/wood-hut: has a Mason building the live editor opens now; '
            'remove it from the list'])

    def test_variant_mason_is_enough(self):                                # C6
        from blockrender import style as B
        g = B.Group('module', 'm', 'M', scenes=[B.Scene('scenes/x/m.py')],
                    variants=[B.Variant('a', 'A', mason=['scenes/x/a.mason.yaml'])])
        self.assertTrue(C.editable(g))
        g.variants[0].mason = ['scenes/x/a.variant.toml']                 # not openable
        self.assertFalse(C.editable(g))

    def test_mason_building_as_a_render_group(self):                  # C3
        write(os.path.join(self.root, 'scenes', 'fixture-tiny', 'shed.mason.yaml'), MASON)
        self.add('\n[[render]]\nid = "shed"\nscene = "shed.mason.yaml"\n'
                 'outputs = ["out/shed_*.png"]\n')
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn('make it a [[module]]', probs[0])

    def test_mason_file_not_shown(self):                               # C4
        write(os.path.join(self.root, 'scenes', 'fixture-tiny', 'shed.mason.yaml'), MASON)
        self.add('\n[[render]]\nid = "shed"\nscene = ["yard.py", "shed.mason.yaml"]\n'
                 'outputs = ["out/shed_*.png"]\n')
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn('scenes/fixture-tiny/shed.mason.yaml builds it but no module page', probs[0])

    def test_renders_on_hand_written_pages(self):                      # C5
        img = '../styles/fixture-tiny/wood-hut/fixture_wood_hut_oak_iso.webp'
        page = '../styles/fixture-tiny/wood-hut/index.md'
        write(os.path.join(self.docs, 'notes.md'), f'![Hut]({img})\n')
        write(os.path.join(self.docs, 'mason', 'index.md'),
              f'![Hut]({img}){{ loading=lazy }}\n\n'                  # not a link
              f'[![Hut]({img}){{ loading=lazy }}]({page})\n\n'          # fine
              f'[![Hut](../styles/fixture-tiny/wood-hut/nope.webp)]({page})\n\n'
              f'[![Hut]({img[:-5]}.png)]({page})\n\n'                 # the PNG: not on the site
              '`![in code](../styles/fixture-tiny/wood-hut/x.webp)`\n\n'
              f'```\n![in a block]({img})\n```\n')
        probs = self.problems()
        self.assertEqual(len(probs), 4, probs)
        text = '\n'.join(probs)
        self.assertIn('only the pages in RENDER_PAGES may', text)
        self.assertIn('must be a link to its page', text)
        self.assertIn('nope.webp: not an output of module', text)
        self.assertIn('fixture_wood_hut_oak_iso.png: the site shows this render as WebP; '
                      'link fixture_wood_hut_oak_iso.webp', text)

    def test_excluded_style_is_skipped(self):
        d = os.path.join(self.root, 'scenes', 'dwarven')
        write(os.path.join(d, 'hall.mason.yaml'), MASON)
        write(os.path.join(d, 'style.toml'),
              'title = "Dwarven"\nsummary = "s"\n[[render]]\nid = "hall"\n'
              'scene = "hall.mason.yaml"\noutputs = ["out/hall_*.png"]\n')
        self.assertEqual(self.problems(), [])

    def test_headings_skip_code(self):
        text = ('## Views\n\n=== "Tab"\n\n    ```` { .yaml }\n    ## not a heading\n'
                '    ```\n    ## still code\n    ````\n\n## Notes\n')
        self.assertEqual(C.headings(text), ['Views', 'Notes'])
        self.assertTrue(C.in_order(['Modules', 'Notes'], S.OVERVIEW_HEADINGS))
        self.assertFalse(C.in_order(['Notes', 'Modules'], S.OVERVIEW_HEADINGS))


if __name__ == '__main__':
    unittest.main()
