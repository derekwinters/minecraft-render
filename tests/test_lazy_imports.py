"""Compiling Mason and making the 3D viewer's data need neither numpy nor
Pillow (blockrender/lazy.py, export.viewer_looks): the docs site's live
Mason editor runs both in the browser before either is loaded.

    python -m unittest tests.test_lazy_imports
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from blockrender import World                                         # noqa: E402
from blockrender.export import Model, _viewer_data, viewer_looks       # noqa: E402
from blockrender.lazy import lazy_module                              # noqa: E402

HOUSE = os.path.join(REPO, 'scenes', 'examples', 'mason', 'step07_chimney.mason.yaml')


def hand_world():
    """Blocks plus every kind of hand-placed item hand_boxes draws in parts."""
    w = World()
    w.fill(0, 0, 0, 4, 0, 4, 'cobblestone')
    w.put(1, 1, 1, 'armor_stand', facing='-x')
    w.put(3, 1, 1, 'cow', facing='+z')
    w.put(1, 1, 3, 'log_pile', axis='x')
    w.put(3, 1, 3, 'chopping_block')
    w.put(2, 1, 2, 'potion_bottles', axis='z')
    w.put(0, 1, 4, 'item_frame', wall='-z')
    return w


def resolved(data, atlas_png):
    """The viewer data with every tile index replaced by its tile's pixels,
    so two atlases laid out differently compare equal."""
    from PIL import Image
    import base64
    import io
    img = Image.open(io.BytesIO(base64.b64decode(atlas_png))).convert('RGBA')
    cols = data['atlas']['cols']

    def tile(i):
        r, c = divmod(i, cols)
        return img.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16)).tobytes()

    def pixels(i):                     # a pair: the top tile and the side tile after it
        return None if i is None else (tile(i), tile(i + 1))
    out = []
    for e in data['palette']:
        e = dict(e)
        e['tile'] = pixels(e.get('tile'))
        e['boxes'] = [b[:6] + [pixels(b[6])] if len(b) > 6 else b for b in e['boxes']]
        e['top'], e['side'] = list(e['top']), list(e['side'])
        out.append(e)
    return out


class TestLazyModule(unittest.TestCase):
    def test_imports_on_first_use(self):
        m = lazy_module('json')
        self.assertNotIn('dumps', m.__dict__)
        self.assertEqual(m.dumps([1]), '[1]')
        self.assertIn('dumps', m.__dict__)          # copied over: later lookups are plain

    def test_missing_module_fails_on_use(self):
        m = lazy_module('no_such_module_here')
        with self.assertRaises(ImportError):
            m.anything


class TestLooksTable(unittest.TestCase):
    """_viewer_data with a viewer_looks() table says what it says from the textures."""

    @classmethod
    def setUpClass(cls):
        cls.looks = json.loads(json.dumps(viewer_looks()))     # as the site writes and the browser reads it

    def check_same(self, world):
        m = Model(world)
        direct = _viewer_data(m, 't', '')
        table = _viewer_data(m, 't', '', looks=self.looks)
        for k in direct:
            if k not in ('palette', 'atlas'):
                self.assertEqual(direct[k], table[k], k)
        self.assertEqual(resolved(direct, direct['atlas']['png']),
                         resolved(table, self.looks['atlas']['png']))

    def test_mason_house(self):
        from blockrender.mason import compile_file
        self.check_same(compile_file(HOUSE).world)

    def test_hand_placed_parts(self):
        self.check_same(hand_world())

    def test_every_block_listed(self):
        from blockrender.palette import PALETTE
        self.assertEqual(set(self.looks['blocks']), set(PALETTE))


class TestWithoutNumpyOrPillow(unittest.TestCase):
    """In a fresh interpreter where numpy and PIL can't be imported: check,
    compile and viewer data all work."""

    def test_compile_and_viewer_data(self):
        with tempfile.TemporaryDirectory() as d:
            looks = os.path.join(d, 'looks.json')
            table = viewer_looks()
            table['atlas'] = {k: v for k, v in table['atlas'].items() if k != 'png'}
            with open(looks, 'w') as f:
                json.dump(table, f)
            script = textwrap.dedent(f'''
                import json, sys
                sys.modules['numpy'] = None        # import numpy -> ImportError
                sys.modules['PIL'] = None
                sys.path.insert(0, {REPO!r})
                import blockrender
                from blockrender.mason import compile_text
                from blockrender.mason.check import check_text
                from blockrender.export import Model, _viewer_data
                sys.path.insert(0, {os.path.join(REPO, 'tests')!r})
                from test_lazy_imports import hand_world
                text = open({HOUSE!r}).read()
                assert check_text(text, 'house.mason.yaml') == []
                bad = check_text(text.replace('gable', 'gabel'), 'house.mason.yaml')
                assert bad and 'gable' in str(bad[0]), bad
                looks = json.load(open({looks!r}))
                b = compile_text(text, 'house.mason.yaml', {os.path.dirname(HOUSE)!r})
                d1 = _viewer_data(Model(b.world), 'house', '', looks=looks)
                d2 = _viewer_data(Model(hand_world()), 'yard', '', looks=looks)
                assert 'png' not in d1['atlas']
                print(json.dumps([d1['total'], d2['hand_total'],
                                  [m for m in ('numpy', 'PIL') if sys.modules.get(m)]]))
            ''')
            r = subprocess.run([sys.executable, '-c', script], capture_output=True, text=True, cwd=d)
            self.assertEqual(r.returncode, 0, r.stderr)
            total, hand, loaded = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertGreater(total, 100)
            self.assertEqual(hand, 6)
            self.assertEqual(loaded, [])


if __name__ == '__main__':
    unittest.main()
