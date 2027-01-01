"""Tests for the site page generator (blockrender/tools/site.py), spec docs/tools/site-pages.md.

    python -m unittest discover -s tests

The end-to-end case renders the fixture style and runs `mkdocs build --strict`
with and without renders; it is skipped when MkDocs is not installed.
"""
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from blockrender import style as B                               # noqa: E402
from blockrender.tools import site as S                              # noqa: E402
from blockrender.tools import render as R                            # noqa: E402

FIXTURE_ROOT = os.path.join(HERE, 'fixtures', 'styles')
REPO_URL = 'https://example.invalid/owner/repo'


def decode_share(code):
    """A live editor share-link code (after '#design=') -> (format, its JSON)."""
    import base64
    import zlib
    fmt, kind, data = re.fullmatch(r'(\d+)([zj])\.([A-Za-z0-9_-]+)', code).groups()
    raw = base64.urlsafe_b64decode(data + '=' * (-len(data) % 4))
    return int(fmt), json.loads(zlib.decompress(raw, -15) if kind == 'z' else raw)


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with redirect_stdout(buf), redirect_stderr(buf):
        return fn(*a, **kw)


def same_pixels(test, png, webp):
    """Assert `webp` is a WebP file with exactly the pixels of `png`."""
    from PIL import Image
    import numpy as np
    with Image.open(png) as a, Image.open(webp) as b:
        test.assertEqual(b.format, 'WEBP', webp)
        test.assertEqual(a.size, b.size, webp)
        mode = 'RGBA' if 'A' in a.mode or 'transparency' in a.info else 'RGB'
        test.assertTrue(np.array_equal(np.asarray(a.convert(mode)),
                                       np.asarray(b.convert(mode))), webp)


class RenderedFixture(unittest.TestCase):
    """Render the fixture once (into a copy of the fixture root) for the class."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = os.path.join(cls.tmp.name, 'root')
        shutil.copytree(FIXTURE_ROOT, cls.root,
                        ignore=shutil.ignore_patterns('out', '__pycache__'))
        cls.renders = os.path.join(cls.tmp.name, 'renders')
        code = quiet(R.render_styles, root=cls.root, out=cls.renders, jobs=2)
        assert code == 0, 'fixture render failed'

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def gen(self, **kw):
        kw.setdefault('repo_url', REPO_URL)
        return S.generate(self.root, self.renders, **kw)


class TestWithRenders(RenderedFixture):

    def setUp(self):
        self.pages = self.gen()
        self.f = self.pages.files

    def test_page_set(self):                                          # S1, S3
        self.assertEqual(sorted(self.f), [
            'cities/SUMMARY.md',
            'cities/fixture-town/index.md',
            'cities/index.md',
            'styles/SUMMARY.md',
            'styles/fixture-tiny/index.md',
            'styles/fixture-tiny/stone-hut/index.md',
            'styles/fixture-tiny/wood-hut/index.md',
            'styles/index.md',
        ])

    def test_nav(self):                                               # S4
        self.assertEqual(self.f['styles/SUMMARY.md'], '\n'.join([
            '* [Styles](index.md)',
            '* [Fixture: tiny yard](fixture-tiny/index.md)',
            '    * [Stone hut](fixture-tiny/stone-hut/index.md)',
            '    * [Wood hut](fixture-tiny/wood-hut/index.md)',
        ]) + '\n')

    def test_cities(self):                                            # S13
        self.assertEqual(self.f['cities/SUMMARY.md'], '\n'.join([
            '* [Cities](index.md)',
            '* [Fixture: tiny town](fixture-town/index.md)',
        ]) + '\n')
        idx = self.f['cities/index.md']
        self.assertTrue(idx.startswith('# Cities\n'))
        self.assertIn('<a class="mr-card" href="fixture-town/">', idx)
        self.assertIn('src="fixture-town/street/fixture_town_iso.webp"', idx)
        self.assertIn('built in Fixture: tiny yard', idx)
        city = self.f['cities/fixture-town/index.md']
        self.assertTrue(city.startswith('# Fixture: tiny town\n'))
        self.assertIn('A city built in the [Fixture: tiny yard]'
                      '(../../styles/fixture-tiny/index.md) style.', city)
        self.assertIn('Prose for the city overview page', city)
        self.assertIn('## Layouts', city)
        self.assertNotIn('Whole-style render', city)
        self.assertIn('<img src="street/fixture_town_iso.webp"', city)
        style = self.f['styles/fixture-tiny/index.md']
        self.assertIn('Built in this style: [Fixture: tiny town]'
                      '(../../cities/fixture-town/index.md)', style)
        self.assertNotIn('fixture-town', self.f['styles/SUMMARY.md'])   # not a style
        self.assertNotIn('Fixture: tiny town</span>', self.f['styles/index.md'])
        self.assertIn('<span class="mr-chip">1 city</span>', self.f['styles/index.md'])

    def test_copies_are_the_used_files(self):                         # S3, S14
        self.assertEqual(sorted(self.pages.copies), [
            'styles/fixture-tiny/wood-hut/source/wood_hut.mason.yaml',
            'styles/fixture-tiny/wood-hut/source/wood_hut_spruce.variant.toml',
            'styles/fixture-tiny/wood-hut/wood_hut.litematic',
            'styles/fixture-tiny/wood-hut/wood_hut.nbt',
            'styles/fixture-tiny/wood-hut/wood_hut_viewer.html',
        ])
        # every render a page shows becomes a WebP of its PNG in the renders folder
        self.assertEqual(sorted(self.pages.images), [
            'cities/fixture-town/street/fixture_town_iso.webp',
            'styles/fixture-tiny/stone-hut/fixture_stone_hut_iso.webp',
            'styles/fixture-tiny/wood-hut/fixture_wood_hut_oak_iso.webp',
            'styles/fixture-tiny/wood-hut/spruce/fixture_wood_hut_spruce_iso.webp',
            'styles/fixture-tiny/yard/fixture_yard_iso.webp',
            'styles/fixture-tiny/yard/fixture_yard_top.webp',
        ])
        for rel, src in self.pages.images.items():
            self.assertTrue(src.startswith(self.renders) and src.endswith('.png'), src)
            self.assertEqual(os.path.splitext(rel.split('/', 1)[1])[0],
                             os.path.splitext(os.path.relpath(src, self.renders))[0])
        for rel, src in self.pages.copies.items():
            self.assertTrue(os.path.isfile(src), src)
            # renders from the renders folder, Mason sources from the repository
            self.assertTrue(src.startswith(self.root if '/source/' in rel else self.renders),
                            src)

    def test_index_page(self):
        p = self.f['styles/index.md']
        self.assertIn('<a class="mr-card" href="fixture-tiny/">', p)
        self.assertIn('src="fixture-tiny/yard/fixture_yard_iso.webp"', p)   # style hero
        self.assertIn('Two one-block-high huts on a grass pad, for tests.', p)
        self.assertIn('2 modules', p)
        self.assertIn('../tools/adding-a-style.md', p)
        self.assertNotIn('Not rendered yet', p)

    def test_overview(self):                                          # S5, S7
        p = self.f['styles/fixture-tiny/index.md']
        self.assertTrue(p.startswith('# Fixture: tiny yard\n'))
        hero = p.index('class="mr-hero"')
        prose = p.index('Prose for the style overview page')
        full = p.index('## Whole-style render')
        mods = p.index('## Modules')
        notes = p.index('## Notes')                                   # the prose last, as Notes
        self.assertLess(hero, full)
        self.assertLess(full, mods)
        self.assertLess(mods, notes)
        self.assertLess(notes, prose)
        self.assertEqual(re.findall(r'^## (.*)$', p, re.M),
                         ['Whole-style render', 'Modules', 'Notes'])
        self.assertNotIn('# Fixture: tiny yard\n\nProse', p)          # README H1 dropped
        self.assertIn('<img src="yard/fixture_yard_iso.webp" alt="Isometric, from the front '
                      'left" loading="lazy">', p)
        self.assertIn('<figcaption>top</figcaption>', p)
        self.assertIn('mr-gallery--wide', p)
        self.assertIn('<a class="mr-card" href="stone-hut/">', p)
        self.assertIn('src="wood-hut/fixture_wood_hut_oak_iso.webp"', p)
        self.assertIn('1 variant', p)
        self.assertIn('3D viewer', p)

    def test_module_page(self):                                       # S6
        p = self.f['styles/fixture-tiny/wood-hut/index.md']
        self.assertTrue(p.startswith('# Wood hut\n\nA plank hut, in oak and spruce.'))
        self.assertIn('![Wood hut](fixture_wood_hut_oak_iso.webp)', p)
        self.assertIn('Prose for the wood hut module page', p)
        self.assertIn('<figcaption>iso</figcaption>', p)
        self.assertIn('=== "Spruce"', p)
        self.assertIn('    <figure><img src="spruce/fixture_wood_hut_spruce_iso.webp" alt="iso"', p)
        self.assertIn('[`wood_hut.litematic`](wood_hut.litematic){ download } | '
                      'Litematica schematic |', p)
        self.assertIn('[`wood_hut.nbt`](wood_hut.nbt){ download } | Structure block (NBT)', p)
        self.assertIn('<iframe src="wood_hut_viewer.html"', p)
        self.assertIn('[Open the 3D viewer full screen](wood_hut_viewer.html)', p)
        s = self.f['styles/fixture-tiny/stone-hut/index.md']
        self.assertNotIn('iframe', s)

    def test_module_layout(self):                          # S6, module-page.md M1-M3
        heads = ['## Views', '## Plans', '## Sections and cutaways',
                 '## Layer-by-layer build', '## Variants', '## Downloads', '## 3D viewer',
                 '## Mason source', '## Notes']
        for mod in ('wood-hut', 'stone-hut'):
            p = self.f[f'styles/fixture-tiny/{mod}/index.md']
            found = re.findall(r'^## .*$', p, re.M)
            self.assertEqual(found, heads, mod)                      # same sections, same order
            self.assertLess(p.index('class="mr-hero"'), p.index('## Views'))
            self.assertLess(p.index('## Notes'), p.index('Rendered from commit'))
        s = self.f['styles/fixture-tiny/stone-hut/index.md']
        for gap in ('no floor plans', 'no layer-by-layer build',
                    'no 3D viewer', 'no 3D files', 'no design notes'):
            self.assertIn(f'<p class="mr-gap">Not yet available: {gap}', s)
        self.assertIn(f'<p class="mr-gap">{S.NOT_DRAWN}</p>', s)      # not drawn, not a gap
        self.assertNotIn('no sections or cutaways', s)
        self.assertIn('<p class="mr-gap">None: this module has no variants.</p>', s)
        w = self.f['styles/fixture-tiny/wood-hut/index.md']
        self.assertNotIn('no 3D viewer', w)
        self.assertNotIn('no design notes', w)
        self.assertIn('<p class="mr-gap">See 3D viewer: its layer slider', w)   # has a viewer
        self.assertNotIn('See 3D viewer', s)
        self.assertLess(w.index('## Downloads'), w.index('## 3D viewer'))
        self.assertLess(w.index('## 3D viewer'), w.index('<iframe'))
        self.assertLess(w.index('## Notes'), w.index('Prose for the wood hut module page'))

    def test_mason_source(self):                                     # module-page.md 10
        w = self.f['styles/fixture-tiny/wood-hut/index.md']
        sec = w[w.index('## Mason source'):w.index('## Notes')]
        self.assertLess(w.index('## 3D viewer'), w.index('## Mason source'))
        # the real file, whole, in a fence longer than the run of 4 backticks it holds
        src = read(os.path.join(self.root, 'scenes', 'fixture-tiny', 'wood_hut.mason.yaml'))
        self.assertIn('````` { .yaml .mr-source title="scenes/fixture-tiny/wood_hut.mason.yaml" }\n'
                      + src.rstrip() + '\n`````\n', sec)
        self.assertIn('[Download `wood_hut.mason.yaml`](source/wood_hut.mason.yaml){ download }',
                      sec)
        self.assertIn(f'({REPO_URL}/blob/main/scenes/fixture-tiny/wood_hut.mason.yaml)', sec)
        self.assertNotIn('variant.toml', sec)                        # the variant's is in its tab
        tab = w[w.index('=== "Spruce"'):w.index('## Downloads')]
        self.assertIn('    **Mason source**', tab)
        self.assertIn('    A variant of `scenes/fixture-tiny/wood_hut.mason.yaml`', tab)
        self.assertIn('    ``` { .toml .mr-source title="scenes/fixture-tiny/'
                      'wood_hut_spruce.variant.toml" }', tab)
        self.assertIn('    swap = { "oak planks" = "spruce planks" }', tab)
        for line in tab.splitlines()[1:]:                             # all inside the tab
            self.assertTrue(line == '' or line.startswith('    '), line)
        s = self.f['styles/fixture-tiny/stone-hut/index.md']            # not on Mason
        sec = s[s.index('## Mason source'):s.index('## Notes')]
        self.assertIn('<p class="mr-gap">Not yet available: this module is not written in '
                      'Mason yet.</p>', sec)
        self.assertNotIn('mr-source', s)

    def test_live_editor_links(self):                                # module-page.md 1, 10
        w = self.f['styles/fixture-tiny/wood-hut/index.md']
        src = read(os.path.join(self.root, 'scenes', 'fixture-tiny', 'wood_hut.mason.yaml'))
        links = re.findall(r'<a class="([^"]+)" href="([^"]+)">Open in the live editor</a>', w)
        self.assertEqual([c for c, _ in links], ['md-button', 'mr-live-link'])   # the button, the source's
        self.assertEqual(links[0][1], links[1][1])
        self.assertLess(w.index('class="md-button"'), w.index('## Views'))    # under the summary
        sec = w[w.index('## Mason source'):w.index('## Notes')]
        self.assertIn('{ download } · <a class="mr-live-link"', sec)
        link = links[0][1]
        self.assertTrue(link.startswith('../../../mason/editor/#design=1z.'), link)
        self.assertEqual(decode_share(link.split('#design=')[1]),
                         (1, {'v': 1, 'n': 'Wood hut', 'b': src,
                              'f': 'scenes/fixture-tiny/wood_hut.mason.yaml', 't': ''}))
        tab = w[w.index('=== "Spruce"'):w.index('## Downloads')]
        self.assertNotIn('live editor', tab)                          # a .variant.toml: not openable
        self.assertNotIn('live editor', self.f['styles/fixture-tiny/stone-hut/index.md'])   # no Mason
        flat = self.gen(directory_urls=False).files['styles/fixture-tiny/wood-hut/index.md']
        self.assertIn('href="../../../mason/editor.html#design=1z.', flat)

    def test_live_editor_link_names(self):
        g = B.Group('module', 'm', 'Mill', scenes=[B.Scene('scenes/x/mill.mason.yaml'),
                                                   B.Scene('scenes/x/granary.mason.yaml')],
                    variants=[B.Variant('a', 'Dark', mason=['scenes/x/mill_dark.mason.yaml'])])
        self.assertEqual(S.mason_titles(g), [('scenes/x/mill.mason.yaml', 'Mill'),
                                             ('scenes/x/granary.mason.yaml', 'Mill (granary)'),
                                             ('scenes/x/mill_dark.mason.yaml', 'Mill, Dark')])

    def test_mason_source_only_in_variants(self):                    # module-page.md
        self.assertEqual(S.MASON_IN_VARIANTS, 'the Mason source is in the variant tabs.')
        g = B.Group('module', 'm', 'M', scenes=[B.Scene('scenes/x/a.mason.yaml'),
                                                B.Scene('scenes/x/b.variant.toml'),
                                                B.Scene('scenes/x/ward.py')],
                    variants=[B.Variant('a', 'A', mason=['scenes/x/a.mason.yaml']),
                              B.Variant('b', 'B', mason=['scenes/x/b.variant.toml'])])
        self.assertEqual(S.mason_sources(g), ([], {'a': ['scenes/x/a.mason.yaml'],
                                                   'b': ['scenes/x/b.variant.toml']}))
        g.variants[1].mason = []                                     # unclaimed: on the module
        self.assertEqual(S.mason_sources(g)[0], ['scenes/x/b.variant.toml'])
        g.mason = ['scenes/x/c.mason.yaml']                           # the key wins over scenes
        self.assertEqual(S.mason_sources(g)[0], ['scenes/x/c.mason.yaml'])

    def test_code_fence(self):
        self.assertEqual(S.code_fence('a: 1'), '```')
        self.assertEqual(S.code_fence('# ```yaml'), '````')
        self.assertEqual(S.code_fence('``````'), '```````')

    def test_gap_points_at_variants(self):                           # module-page.md
        idx = json.loads(read(os.path.join(self.renders, 'index.json')))
        wood = idx['styles'][0]['modules'][1]
        wood['variants'][0]['images'][0]['kind'] = 'plan'        # only the variant has a plan
        with tempfile.TemporaryDirectory() as d:
            for name in os.listdir(self.renders):
                s = os.path.join(self.renders, name)
                (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, os.path.join(d, name))
            write(os.path.join(d, 'index.json'), json.dumps(idx))
            p = S.generate(self.root, d).files['styles/fixture-tiny/wood-hut/index.md']
        self.assertIn('<p class="mr-gap">See Variants: the plans are in the variant tabs.</p>', p)
        self.assertIn(S.NOT_DRAWN, p)

    def test_images_grouped_by_kind(self):                           # module-page.md M4
        ge = S._Gen(self.root, self.renders, S.load_index(self.renders), None, True)
        entry = ge.group_entry('fixture-tiny', 'wood-hut')
        iso = entry['images'][0]
        imgs = [dict(iso, kind='plan', caption='as plan'),        # recorded kind wins
                dict(iso, caption='recorded view'),
                {k: v for k, v in iso.items() if k != 'kind'}]    # old index: inferred
        groups = ge.by_kind(imgs)
        self.assertEqual([i['caption'] for i in groups['plan']], ['as plan'])
        self.assertEqual(len(groups['view']), 2)
        self.assertEqual(S.image_kind({'file': 'x_cutaway_b.png'}), 'section')
        self.assertEqual(S.image_kind({'file': 'x_layer_03.png'}), 'layer')

    def test_footer(self):                                            # S9
        idx = json.loads(read(os.path.join(self.renders, 'index.json')))
        short = (idx['commit'] or 'unknown')[:7]
        h = idx['blockrender_hash'].split(':', 1)[1][:12]
        for path in ('styles/fixture-tiny/index.md',
                     'styles/fixture-tiny/wood-hut/index.md'):
            p = self.f[path]
            m = re.search(r'Rendered from commit `([^`]+)` · blockrender `([^`]+)`', p)
            self.assertIsNotNone(m, path)
            self.assertTrue(m.group(1).startswith(short))
            self.assertEqual(m.group(2), h)

    def test_deterministic(self):                                     # S10
        self.assertEqual(self.gen().files, self.f)

    def test_directory_urls_off(self):                                # S3
        p = self.gen(directory_urls=False).files['styles/index.md']
        self.assertIn('href="fixture-tiny/index.html"', p)

    def test_write(self):
        with tempfile.TemporaryDirectory() as d:
            self.pages.write(d)
            self.assertTrue(os.path.isfile(os.path.join(d, 'styles', 'SUMMARY.md')))
            self.assertTrue(os.path.isfile(os.path.join(
                d, 'styles', 'fixture-tiny', 'wood-hut', 'wood_hut_viewer.html')))
            for rel, src in self.pages.images.items():                  # S14
                same_pixels(self, src, os.path.join(d, rel))


class TestWebp(unittest.TestCase):                                     # S14
    """The renders a page shows are published as lossless WebP."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = self.tmp.name

    def image(self, name, mode, transparency=None):
        from PIL import Image
        import numpy as np
        rng = np.random.default_rng(len(name))
        if mode in ('RGB', 'RGBA'):
            a = rng.integers(0, 256, (37, 53, len(mode)), dtype=np.uint8)
            if mode == 'RGBA':
                a[:5, :, 3] = 0             # invisible pixels with colours under them
            im = Image.fromarray(a, mode)
        else:
            im = Image.fromarray(rng.integers(0, 256, (37, 53), dtype=np.uint8), 'L')
            if mode == 'P':
                im = im.convert('P')
        path = os.path.join(self.d, name)
        im.save(path, **({'transparency': transparency} if transparency is not None else {}))
        return path

    def test_site_image(self):
        self.assertEqual(S.site_image('a/b/x_iso.png'), 'a/b/x_iso.webp')
        self.assertEqual(S.site_image('a/X.PNG'), 'a/X.webp')
        for same in ('a/x.jpg', 'a/x.gif', 'a/x.webp', 'a/x_viewer.html', 'a/x.litematic'):
            self.assertEqual(S.site_image(same), same)

    def test_round_trip_is_pixel_identical(self):
        for name, mode, tr in (('rgb.png', 'RGB', None), ('rgba.png', 'RGBA', None),
                               ('grey.png', 'L', None), ('pal.png', 'P', None),
                               ('pal_t.png', 'P', 3)):
            src = self.image(name, mode, tr)
            dest = os.path.join(self.d, 'out', name[:-4] + '.webp')
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            S.to_webp(src, dest)
            same_pixels(self, src, dest)
            self.assertEqual(os.listdir(os.path.dirname(dest)).count(name[:-4] + '.webp'), 1)

    def test_no_lossless_form_raises(self):
        from PIL import Image
        src = os.path.join(self.d, 'deep.png')
        Image.new('I;16', (4, 4), 300).save(src)
        with self.assertRaises(ValueError):
            S.to_webp(src, os.path.join(self.d, 'deep.webp'))

    def test_parallel_conversion(self):
        pairs = [(self.image(f'p{i}.png', 'RGB'), os.path.join(self.d, 'w', f'sub{i}', f'p{i}.webp'))
                 for i in range(4)]
        self.assertEqual(S.convert_images(pairs, jobs=2), 4)
        for src, dest in pairs:
            same_pixels(self, src, dest)
        self.assertEqual(S.convert_images([]), 0)

    def test_cache_keeps_current_images(self):
        src = self.image('c.png', 'RGB')
        pages = S.Pages(images={'styles/s/m/c.webp': src})
        cache = os.path.join(self.d, 'cache')
        made = pages.convert(cache, jobs=1)
        self.assertEqual(made, {'styles/s/m/c.webp': os.path.join(cache, 'styles/s/m/c.webp')})
        same_pixels(self, src, made['styles/s/m/c.webp'])
        from unittest import mock
        with mock.patch.object(S, 'convert_images', wraps=S.convert_images) as conv:
            pages.convert(cache, jobs=1)                 # up to date: nothing converted
            self.assertEqual(conv.call_args[0][0], [])
            st = os.stat(src)
            os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns + 10**9))   # a new render
            pages.convert(cache, jobs=1)
            self.assertEqual(len(conv.call_args[0][0]), 1)

    def test_cache_dir(self):
        a, b = S.webp_cache_dir(os.path.join(self.d, 'a')), S.webp_cache_dir(self.d)
        self.assertNotEqual(a, b)
        self.assertTrue(a.startswith(tempfile.gettempdir()))


class TestManifestChanges(RenderedFixture):
    """Edits to a copy of the rendered fixture's manifest."""

    def edit(self, old, new):
        path = os.path.join(self.root, 'scenes', 'fixture-tiny', 'style.toml')
        text = read(path)
        self.addCleanup(write, path, text)
        write(path, text.replace(old, new) if old else text + new)

    def test_new_module_gets_a_page(self):                            # S1, S2
        self.edit(None, '\n[[module]]\nid = "well"\ntitle = "Well"\nsummary = "A well."\n'
                        'scene = "yard.py"\noutputs = ["out/fixture_well_*.png"]\n')
        f = self.gen().files
        self.assertIn('    * [Well](fixture-tiny/well/index.md)', f['styles/SUMMARY.md'])
        p = f['styles/fixture-tiny/well/index.md']
        self.assertTrue(p.startswith('# Well\n'))
        self.assertIn('Not rendered yet', p)                          # not in the index yet
        self.assertIn('href="well/"', f['styles/fixture-tiny/index.md'])
        self.assertIn('mr-card__placeholder', f['styles/fixture-tiny/index.md'])

    def test_invalid_manifest_raises(self):                           # S11
        self.edit('title = "Fixture: tiny yard"', 'titel = "typo"')
        with self.assertRaises(B.ManifestError):
            self.gen()

    def test_problems_are_shown(self):                                # S8
        src = os.path.join(self.renders, 'index.json')
        idx = json.loads(read(src))
        wood = idx['styles'][0]['modules'][1]
        wood['status'] = 'incomplete'
        wood['problems'] = ["outputs glob 'out/x_*.png' matched no file written by this run"]
        with tempfile.TemporaryDirectory() as d:
            for name in os.listdir(self.renders):
                s = os.path.join(self.renders, name)
                (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, os.path.join(d, name))
            write(os.path.join(d, 'index.json'), json.dumps(idx))
            p = S.generate(self.root, d).files['styles/fixture-tiny/wood-hut/index.md']
        self.assertIn('!!! warning "Wood hut: render incomplete"', p)
        self.assertIn("matched no file", p)

    def test_variant_viewer_in_its_tab(self):                         # S6
        idx = json.loads(read(os.path.join(self.renders, 'index.json')))
        wood = idx['styles'][0]['modules'][1]
        spruce = wood['variants'][0]
        rel = 'fixture-tiny/wood-hut/spruce/wood_hut_spruce_viewer.html'
        spruce['exports'] = [{'path': rel, 'file': 'wood_hut_spruce_viewer.html', 'bytes': 10}]
        with tempfile.TemporaryDirectory() as d:
            for name in os.listdir(self.renders):
                s = os.path.join(self.renders, name)
                (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, os.path.join(d, name))
            shutil.copy(os.path.join(d, 'fixture-tiny', 'wood-hut', 'wood_hut_viewer.html'),
                        os.path.join(d, rel))
            write(os.path.join(d, 'index.json'), json.dumps(idx))
            pages = S.generate(self.root, d)
        p = pages.files['styles/fixture-tiny/wood-hut/index.md']
        self.assertIn(f'styles/{rel}', pages.copies)
        tab = p[p.index('=== "Spruce"'):p.index('## Downloads')]
        self.assertIn('    **3D viewer (layer by layer)**', tab)
        self.assertIn('    <div class="mr-viewer">', tab)
        self.assertIn('    <iframe src="spruce/wood_hut_spruce_viewer.html" '
                      'title="Wood hut, Spruce 3D viewer" loading="lazy">', tab)
        self.assertIn('    [Open the 3D viewer full screen]'
                      '(spruce/wood_hut_spruce_viewer.html){ .md-button }', tab)
        for line in tab.splitlines()[1:]:                             # all inside the tab
            self.assertTrue(line == '' or line.startswith('    '), line)
        # the module's own viewer is unchanged, once, after the downloads
        self.assertEqual(p.count('## 3D viewer'), 1)
        self.assertIn('<iframe src="wood_hut_viewer.html"', p[p.index('## 3D viewer'):])


class TestWithoutRenders(unittest.TestCase):                          # S2

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pages = S.generate(FIXTURE_ROOT, os.path.join(self.tmp.name, 'none'))

    def test_pages_still_generated(self):
        self.assertEqual(len(self.pages.files), 8)
        # nothing from the renders; the Mason sources come from the repository
        self.assertEqual(sorted(self.pages.copies), [
            'styles/fixture-tiny/wood-hut/source/wood_hut.mason.yaml',
            'styles/fixture-tiny/wood-hut/source/wood_hut_spruce.variant.toml'])

    def test_placeholders(self):
        f = self.pages.files
        self.assertIn('Not rendered yet', f['styles/index.md'])
        self.assertIn('Not rendered yet', f['styles/fixture-tiny/index.md'])
        self.assertIn('Not rendered yet', f['styles/fixture-tiny/wood-hut/index.md'])
        self.assertNotIn('Rendered from commit', f['styles/fixture-tiny/index.md'])
        for page in f.values():
            self.assertNotIn('.png', page)                            # no image links
            self.assertNotIn('iframe', page)

    def test_no_styles(self):
        empty = os.path.join(self.tmp.name, 'empty')
        os.makedirs(empty)
        f = S.generate(empty, os.path.join(self.tmp.name, 'none')).files
        self.assertIn('No styles yet', f['styles/index.md'])
        self.assertEqual(f['styles/SUMMARY.md'], '* [Styles](index.md)\n')
        self.assertIn('No cities yet', f['cities/index.md'])
        self.assertEqual(f['cities/SUMMARY.md'], '* [Cities](index.md)\n')

    def test_style_without_whole_style_render(self):
        """A style with modules only: no whole-style render section on its page."""
        root = os.path.join(self.tmp.name, 'modules-only')
        d = os.path.join(root, 'scenes', 'huts')
        os.makedirs(d)
        write(os.path.join(d, 'hut.py'), '')
        write(os.path.join(d, 'style.toml'), '\n'.join([
            'title = "Huts"', 'summary = "Huts only."',
            '[[module]]', 'id = "hut"', 'title = "Hut"', 'summary = "A hut."',
            'scene = "hut.py"', 'outputs = ["out/hut_*.png"]', '']))
        f = S.generate(root, os.path.join(self.tmp.name, 'none')).files
        page = f['styles/huts/index.md']
        self.assertNotIn('Whole-style render', page)
        self.assertIn('## Modules', page)
        self.assertEqual(f['styles/SUMMARY.md'], '\n'.join([
            '* [Styles](index.md)', '* [Huts](huts/index.md)',
            '    * [Hut](huts/hut/index.md)']) + '\n')

    def test_modules_listed_alphabetically(self):                     # S4, S5
        """The nav and the style page's module cards sort by title, ignoring case
        and accents, whatever the manifest order; the manifest keeps its order."""
        root = os.path.join(self.tmp.name, 'unsorted')
        d = os.path.join(root, 'scenes', 'mixed')
        os.makedirs(d)
        write(os.path.join(d, 'm.py'), '')
        mods = [('well', 'well'), ('zeal', 'Zeal tower'), ('jarn', 'Järn hall'),
                ('apse', 'apse'), ('jade', 'Jade gate')]
        lines = ['title = "Mixed"', 'summary = "Unsorted."']
        for mid, title in mods:
            lines += ['[[module]]', f'id = "{mid}"', f'title = "{title}"',
                      'summary = "x."', 'scene = "m.py"', f'outputs = ["out/{mid}_*.png"]']
        write(os.path.join(d, 'style.toml'), '\n'.join(lines) + '\n')
        f = S.generate(root, os.path.join(self.tmp.name, 'none')).files
        want = ['apse', 'jade', 'jarn', 'well', 'zeal']
        titles = dict(mods)
        self.assertEqual(f['styles/SUMMARY.md'], '\n'.join(
            ['* [Styles](index.md)', '* [Mixed](mixed/index.md)']
            + [f'    * [{titles[m]}](mixed/{m}/index.md)' for m in want]) + '\n')
        page = f['styles/mixed/index.md']
        cards = [page.index(f'href="{m}/"') for m in want]
        self.assertEqual(cards, sorted(cards))                       # same order as the nav
        self.assertEqual([g.id for g in B.discover(root)[0].modules],
                         [m for m, _ in mods])                       # manifest order kept


class TestHelpers(unittest.TestCase):

    def test_title_key(self):
        self.assertEqual(S.title_key('Järngård'), S.title_key('jarngard'))
        self.assertEqual(S.title_key('Éclair'), S.title_key('eclair'))
        steps = ['Step 10: x', 'Step 2b: y', 'Step 2: z', 'step 1: w']
        self.assertEqual(sorted(steps, key=S.title_key),
                         ['step 1: w', 'Step 2: z', 'Step 2b: y', 'Step 10: x'])
        self.assertLess(S.title_key('apse'), S.title_key('Bell tower'))
        self.assertLess(S.title_key('Järn hall'), S.title_key('Keep'))

    def test_resolve_inputs(self):
        root, renders = S.resolve_inputs(environ={})
        self.assertEqual(root, B.REPO_ROOT)
        self.assertEqual(renders, os.path.join(B.REPO_ROOT, 'site-renders'))
        root, renders = S.resolve_inputs(environ={S.ROOT_ENV: '/a', S.RENDERS_ENV: '/b'})
        self.assertEqual((root, renders), ('/a', '/b'))
        root, renders = S.resolve_inputs(environ={S.ROOT_ENV: '/a'})
        self.assertEqual(renders, '/a/site-renders')

    def test_prose_links(self):                                       # S7
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'scenes', 'x'))
            with open(os.path.join(d, 'scenes', 'x', 'README.md'), 'w') as f:
                f.write('# X\n\nSee [the plan](PLAN.md), [up](../y/A.md), '
                        '[web](https://e.invalid/) and [here](#top).\n')
            text = S.read_prose(d, 'scenes/x/README.md', REPO_URL)
            self.assertFalse(text.startswith('# X'))
            self.assertIn(f'[the plan]({REPO_URL}/blob/main/scenes/x/PLAN.md)', text)
            self.assertIn(f'[up]({REPO_URL}/blob/main/scenes/y/A.md)', text)
            self.assertIn('[web](https://e.invalid/)', text)
            self.assertIn('[here](#top)', text)
            self.assertIn('[the plan](PLAN.md)', S.read_prose(d, 'scenes/x/README.md', None))

    def test_demote_headings(self):
        text = '## A\n\n```\n# not a heading\n```\n### B\n#tag'
        self.assertEqual(S.demote_headings(text),
                         '### A\n\n```\n# not a heading\n```\n#### B\n#tag')

    def test_export_kind_and_size(self):
        self.assertEqual(S.export_kind('a_viewer.html'), '3D viewer (opens in the browser)')
        self.assertEqual(S.export_kind('a.zip', 'Bundle'), 'Bundle')
        self.assertEqual(S.export_kind('a.zip'), 'ZIP')
        self.assertEqual(S.size_text(512), '512 B')
        self.assertEqual(S.size_text(2048), '2.0 KB')

    def test_cli(self):
        from blockrender.tools.__main__ import main
        with tempfile.TemporaryDirectory() as d:
            code = quiet(main, ['site', '--root', FIXTURE_ROOT, '--renders',
                                os.path.join(d, 'none'), '--out', d])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.isfile(os.path.join(d, 'styles', 'index.md')))


class TestRedirects(unittest.TestCase):                           # S12
    """Every page address of the site before the blueprint -> style rename (built
    from main at that time), and the page of each removed module, lands on the
    page that holds it now; and the viking style's pages, renamed Frosthaven."""

    OLD_PAGES = (
        ['blueprints', 'blueprints/examples', 'blueprints/modular-castle',
         'blueprints/cliff-dock', 'blueprints/cliff-dock/dock-and-boathouse',
         'blueprints/ward-keep', 'blueprints/ward-keep/keep-tower',
         'tools/adding-a-blueprint', 'tools/blueprint-manifest']
        + [f'blueprints/modular-castle/{m}' for m in (
            'animal-pens', 'armory', 'cottage', 'curtain', 'enchanting-tower', 'food-farm',
            'gate-court', 'gatehouse', 'kitchen', 'lava-house', 'logging-hut', 'stable',
            'stonemason', 'tall-tower-house')]
        + [f'blueprints/{b}{s}' for b in ('ward-bridge', 'stone-arch-bridge',
                                          'timber-bridge', 'dwarven-bridge')
           for s in ('', '/short-span', '/long-span')]
        + ['styles/greymantle/ward-stone-bridge']
        + ['styles/viking'] + [f'styles/viking/{m}' for m in (
            'dwelling', 'jetty', 'longhouse', 'palisade', 'smithy')])

    def test_every_old_page_redirects(self):
        self.assertEqual(sorted(S.REDIRECTS), sorted(self.OLD_PAGES))
        self.assertEqual(len(S.REDIRECTS), 42)

    def test_mapping(self):
        self.assertEqual(S.REDIRECTS['blueprints/modular-castle/gatehouse'],
                         'styles/greymantle/gatehouse')
        self.assertEqual(S.REDIRECTS['blueprints/ward-bridge/long-span'],
                         'styles/greymantle/stone-arch-bridge')
        self.assertEqual(S.REDIRECTS['styles/greymantle/ward-stone-bridge'],
                         'styles/greymantle/stone-arch-bridge')
        self.assertEqual(S.REDIRECTS['blueprints/dwarven-bridge/short-span'],
                         'styles/dwarven/dwarven-bridge')
        self.assertEqual(S.REDIRECTS['blueprints/cliff-dock/dock-and-boathouse'],
                         'styles/greymantle/cliff-dock')

    def test_targets_are_pages_now(self):
        """Each new address is a page of this repository's site, and no old address
        is one."""
        with tempfile.TemporaryDirectory() as d:
            pages = S.generate(REPO, os.path.join(d, 'none'))
        now = {os.path.dirname(f) for f in pages.files if f.endswith('/index.md')}
        now |= {'styles'}
        now |= {'tools/' + f[:-3] for f in os.listdir(os.path.join(REPO, 'docs', 'tools'))
                if f.endswith('.md') and f != 'index.md'}
        for old, new in S.REDIRECTS.items():
            self.assertIn(new, now, old)
            self.assertNotIn(old, now)

    def test_stub_page(self):
        files = S.redirect_files('https://e.invalid/site/')
        html = files['blueprints/modular-castle/gatehouse/index.html']
        href = '../../../styles/greymantle/gatehouse/'
        self.assertIn(f'<meta http-equiv="refresh" content="0; url={href}">', html)
        self.assertIn('<link rel="canonical" '
                      'href="https://e.invalid/site/styles/greymantle/gatehouse/">', html)
        self.assertIn(f'<a href="{href}">', html)
        self.assertIn('location.hash', html)
        self.assertEqual(S.redirect_href('blueprints', 'styles'), '../styles/')
        self.assertEqual(S.redirect_href('tools/adding-a-blueprint', 'tools/adding-a-style',
                                         directory_urls=False),
                         '../adding-a-style/index.html')


@unittest.skipUnless(importlib.util.find_spec('mkdocs') and
                     importlib.util.find_spec('mkdocs_gen_files') and
                     importlib.util.find_spec('material'),
                     'mkdocs and the docs toolchain (docs/requirements.txt) are not installed')
class TestMkdocsBuild(RenderedFixture):
    """Render fixture -> mkdocs build --strict, with and without renders."""

    def build(self, renders):
        site = os.path.join(self.tmp.name, 'site-' + os.path.basename(renders))
        env = dict(os.environ, BLOCKRENDER_SITE_ROOT=self.root, BLOCKRENDER_RENDERS=renders,
                   NO_MKDOCS_2_WARNING='1', DISABLE_MKDOCS_2_WARNING='true')
        r = subprocess.run([sys.executable, '-m', 'mkdocs', 'build', '--strict', '-q',
                            '-f', os.path.join(REPO, 'mkdocs.yml'), '-d', site],
                           cwd=REPO, env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return site

    def test_with_renders(self):
        site = self.build(self.renders)
        b = os.path.join(site, 'styles')
        for rel in ('index.html', 'fixture-tiny/index.html', 'fixture-tiny/wood-hut/index.html',
                    'fixture-tiny/wood-hut/wood_hut.litematic',
                    'fixture-tiny/wood-hut/wood_hut_viewer.html',
                    'fixture-tiny/yard/fixture_yard_iso.webp'):
            self.assertTrue(os.path.isfile(os.path.join(b, rel)), rel)
        self.assertFalse(os.path.exists(os.path.join(b, 'SUMMARY')))
        self.assertFalse(os.path.islink(os.path.join(b, 'fixture-tiny', 'yard',
                                                     'fixture_yard_iso.webp')))
        # S14: the site has the WebP of each shown render, pixel for pixel, and no PNG
        shown = [os.path.join(d, n) for top in ('styles', 'cities')
                 for d, _, ns in os.walk(os.path.join(site, top)) for n in ns]
        self.assertEqual([p for p in shown if p.endswith('.png')], [])
        webps = [p for p in shown if p.endswith('.webp')]
        self.assertEqual(len(webps), 6)
        for p in webps:
            rel = os.path.relpath(p, site).split(os.sep, 1)[1]
            same_pixels(self, os.path.join(self.renders, rel[:-len('.webp')] + '.png'), p)
        html = read(os.path.join(b, 'fixture-tiny', 'index.html'))
        self.assertIn('src="yard/fixture_yard_iso.webp"', html)
        self.assertNotRegex(html, r'<img [^>]*src="[^"]*\.png"')
        self.assertIn('href="wood-hut/"', html)                       # nav + card
        self.assertIn('Stone hut', html)
        self.assertIn('href="../../cities/fixture-town/"', html)      # built in this style
        c = os.path.join(site, 'cities')
        for rel in ('index.html', 'fixture-town/index.html',
                    'fixture-town/street/fixture_town_iso.webp'):
            self.assertTrue(os.path.isfile(os.path.join(c, rel)), rel)
        self.assertFalse(os.path.exists(os.path.join(c, 'SUMMARY')))
        city = read(os.path.join(c, 'fixture-town', 'index.html'))
        self.assertIn('href="../../styles/fixture-tiny/"', city)       # built in the style
        # S12: the tools pages are in every build, so their redirects are too;
        # the fixture has no greymantle pages, so those redirects are skipped
        stub = read(os.path.join(site, 'tools', 'blueprint-manifest', 'index.html'))
        self.assertIn('url=../style-manifest/', stub)
        self.assertTrue(os.path.isfile(os.path.join(site, 'blueprints', 'index.html')))
        self.assertFalse(os.path.exists(os.path.join(site, 'blueprints', 'modular-castle')))

    def test_without_renders(self):
        site = self.build(os.path.join(self.tmp.name, 'none'))
        html = read(os.path.join(site, 'styles', 'fixture-tiny', 'wood-hut', 'index.html'))
        self.assertIn('Not rendered yet', html)


if __name__ == '__main__':
    unittest.main()

