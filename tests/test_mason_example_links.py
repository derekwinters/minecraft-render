"""The Mason tab's links to module pages (docs/mason/examples.md, the greymantle
inventory): each resolves to a module page the site generates, with that module's
own picture.

    python -m unittest tests.test_mason_example_links
"""
import fnmatch
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from blockrender import style as B                                   # noqa: E402
from blockrender.tools import site as S                              # noqa: E402


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


class TestMasonExampleLinks(unittest.TestCase):
    """docs/mason/examples.md: each card links to its module's page, and its picture is
    one of that module's renders (the site's WebP of it); the inventory's module names
    link to module pages."""

    LINK = re.compile(r'\]\(\.\./styles/([a-z0-9-]+)/([a-z0-9-]+)/index\.md\)')
    IMAGE = re.compile(r'!\[[^\]]*\]\(\.\./styles/([a-z0-9-]+)/([a-z0-9-]+)/(?:([a-z0-9-]+)/)?'
                       r'([^)/]+\.webp)\)')

    @classmethod
    def setUpClass(cls):
        cls.modules = {(b.slug, g.id): g for b in B.discover() for g in b.modules}

    def cards(self):
        text = read(os.path.join(REPO, 'docs', 'mason', 'examples.md'))
        return re.split(r'(?m)^(?=-   \*\*)', text)[1:]

    def test_every_card_links_to_its_module_page(self):
        cards = self.cards()
        self.assertGreater(len(cards), 30)
        for card in cards:
            title = card.splitlines()[0]
            links = set(self.LINK.findall(card))
            self.assertEqual(len(links), 1, title)                   # title and picture: one page
            key = links.pop()
            self.assertIn(key, self.modules, title)                  # a real module page
            g = self.modules[key]
            m = self.IMAGE.search(card)
            self.assertIsNotNone(m, title)
            slug, gid, vid, name = m.groups()
            self.assertEqual((slug, gid), key, title)                # its own module's picture
            outs = g.outputs if vid is None else next(
                v.outputs for v in g.variants if v.id == vid)
            png = name[:-len('.webp')] + '.png'                  # the site shows out/<file>.png as .webp
            self.assertTrue(any(fnmatch.fnmatchcase(png, o.glob.rsplit('/', 1)[-1])
                                for o in outs), title)
            path = re.search(r'`(scenes/[^`]+\.mason\.yaml)`', card).group(1)
            self.assertTrue(os.path.isfile(os.path.join(REPO, path)), path)
            own, vmason = S.mason_sources(g)
            shown = own + [p for ps in vmason.values() for p in ps]
            # the file is on the module page, or the card says the module is still Python
            self.assertTrue(path in shown or 'still built in Python' in card, title)

    def test_inventory_links_resolve(self):
        text = read(os.path.join(REPO, 'docs', 'tools', 'mason-greymantle-inventory.md'))
        rows = re.findall(r'(?m)^\| \[[^\]]+\]\(\.\./styles/([a-z0-9-]+)/([a-z0-9-]+)/index\.md\) \|',
                          text)
        self.assertGreater(len(rows), 30)
        for key in rows:
            self.assertIn(key, self.modules)


if __name__ == "__main__":
    unittest.main()
