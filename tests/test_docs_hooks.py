"""docs/hooks.py: a render image on a hand-written page is kept when the build
has its file and replaced by a note when it does not (docs/tools/site-pages.md,
"Hand-written pages"). Skipped without the docs toolchain (docs/requirements.txt)."""
import importlib.util
import os
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

try:
    import mkdocs  # noqa: F401
    HAVE_MKDOCS = True
except ImportError:
    HAVE_MKDOCS = False


def load_hooks():
    spec = importlib.util.spec_from_file_location('docs_hooks', os.path.join(ROOT, 'docs', 'hooks.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Files:
    def __init__(self, paths):
        self.paths = set(paths)

    def get_file_from_path(self, path):
        return path if path in self.paths else None


def page(src_uri):
    return types.SimpleNamespace(file=types.SimpleNamespace(src_uri=src_uri))


@unittest.skipUnless(HAVE_MKDOCS, 'mkdocs is not installed')
class RenderImages(unittest.TestCase):
    MD = ('Intro\n\n![Step 113](../styles/examples/s113/s113_iso.webp){ loading=lazy }\n\n'
          '![](../styles/greymantle/gone/gone_iso.webp)\n\n![Logo](logo.png)\n')

    def setUp(self):
        self.hooks = load_hooks()

    def test_kept_when_the_build_has_the_file(self):
        out = self.hooks.on_page_markdown(self.MD, page('mason/index.md'), {},
                                          Files({'styles/examples/s113/s113_iso.webp'}))
        self.assertIn('![Step 113](../styles/examples/s113/s113_iso.webp){ loading=lazy }', out)

    def test_note_when_it_does_not(self):
        out = self.hooks.on_page_markdown(self.MD, page('mason/index.md'), {}, Files(()))
        self.assertIn('*Not rendered in this build: Step 113.*', out)
        self.assertIn('*Not rendered in this build: gone_iso.webp.*', out)
        self.assertNotIn('loading=lazy', out)

    def test_other_images_untouched(self):
        out = self.hooks.on_page_markdown(self.MD, page('mason/index.md'), {}, Files(()))
        self.assertIn('![Logo](logo.png)', out)


@unittest.skipUnless(HAVE_MKDOCS, 'mkdocs is not installed')
class StyleLinks(unittest.TestCase):
    MD = ('On the [Greymantle](../styles/greymantle/index.md) page and the '
          '[Examples style](../styles/examples/index.md#steps) page; '
          '[Tools](../tools/index.md).\n')

    def setUp(self):
        self.hooks = load_hooks()

    def test_kept_when_the_build_has_the_page(self):
        out = self.hooks.on_page_markdown(self.MD, page('mason/index.md'), {},
                                          Files({'styles/greymantle/index.md',
                                                 'styles/examples/index.md'}))
        self.assertEqual(out, self.MD)

    def test_text_when_it_does_not(self):
        out = self.hooks.on_page_markdown(self.MD, page('mason/index.md'), {}, Files(()))
        self.assertIn('On the Greymantle page and the Examples style page', out)
        self.assertIn('[Tools](../tools/index.md)', out)


if __name__ == '__main__':
    unittest.main()


@unittest.skipUnless(HAVE_MKDOCS, 'needs the docs toolchain (docs/requirements.txt)')
class TestLiveEditorBase(unittest.TestCase):
    """The live editor's page gets the relative path to its scripts' folder."""

    def test_with_and_without_directory_urls(self):
        hooks = load_hooks()
        self.assertEqual(hooks.live_base('mason/editor/'), '../live')
        self.assertEqual(hooks.live_base('mason/editor.html'), 'live')

    def test_page_markdown(self):
        hooks = load_hooks()
        p = types.SimpleNamespace(file=types.SimpleNamespace(src_uri='mason/editor.md'), url='mason/editor/')
        out = hooks.on_page_markdown('<script src="LIVE_BASE/boot.js"></script>', p, {}, Files([]))
        self.assertEqual(out, '<script src="../live/boot.js"></script>')


@unittest.skipUnless(HAVE_MKDOCS, 'needs the docs toolchain (docs/requirements.txt)')
class TestLiveEditorViewport(unittest.TestCase):
    """The live editor's page asks for an on-screen keyboard to resize the page."""
    HTML = '<head><meta name="viewport" content="width=device-width,initial-scale=1"></head>'

    def test_editor_page(self):
        out = load_hooks().on_post_page(self.HTML, page('mason/editor.md'), {})
        self.assertIn('content="width=device-width,initial-scale=1,interactive-widget=resizes-content"', out)

    def test_only_once(self):
        hooks = load_hooks()
        once = hooks.on_post_page(self.HTML, page('mason/editor.md'), {})
        self.assertEqual(hooks.on_post_page(once, page('mason/editor.md'), {}), once)

    def test_other_pages_untouched(self):
        self.assertEqual(load_hooks().on_post_page(self.HTML, page('mason/index.md'), {}), self.HTML)
