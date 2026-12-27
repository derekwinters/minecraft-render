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
    MD = ('Intro\n\n![Step 113](../styles/examples/s113/s113_iso.png){ loading=lazy }\n\n'
          '![](../styles/greymantle/gone/gone_iso.png)\n\n![Logo](logo.png)\n')

    def setUp(self):
        self.hooks = load_hooks()

    def test_kept_when_the_build_has_the_file(self):
        out = self.hooks.on_page_markdown(self.MD, page('mason/index.md'), {},
                                          Files({'styles/examples/s113/s113_iso.png'}))
        self.assertIn('![Step 113](../styles/examples/s113/s113_iso.png){ loading=lazy }', out)

    def test_note_when_it_does_not(self):
        out = self.hooks.on_page_markdown(self.MD, page('mason/index.md'), {}, Files(()))
        self.assertIn('*Not rendered in this build: Step 113.*', out)
        self.assertIn('*Not rendered in this build: gone_iso.png.*', out)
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
