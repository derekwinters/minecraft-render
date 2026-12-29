"""The enchanting bell tower's 3D files (scenes/greymantle/spec_export.py
enchant --variant short_spiral --stub 0) hold exactly the tower the docs site
renders (enchant_tower_short.py --current, the ward's `enchant` building as
variant short_spiral): the same blocks in the same places, the winding wall
stair in and no ladder, and the enchanting table's 15 bookshelves intact.

    python -m pytest -q tests/test_enchant_export.py
"""
import json
import os
import sys
import tempfile
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GM = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)
sys.path.insert(0, GM)

from castlekit import Ward                               # noqa: E402
import spec_export                                       # noqa: E402

VARIANT = 'short_spiral'


class EnchantExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        res, cls.wd, cls.info, _ = spec_export.run('enchant', variant=VARIANT, stub=0,
                                                   out=cls.tmp.name, formats=('json',), quiet=True)
        path = os.path.join(cls.tmp.name, f'enchant_{VARIANT}_blocks.json')
        with open(path) as f:
            cls.snap = json.load(f)
        wd = Ward('v10_ward')
        w, own, infos, _ = wd.build(ids=['enchant'], variants={'enchant': VARIANT})
        cls.rendered = {p: w.blocks[p] for p in own['enchant']}
        cls.local = infos['enchant']['local']

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def exported(self):
        """{(x, y, z) shifted to the rendered build's frame: block name}."""
        bl = self.snap['blocks']
        lo = [min(b[i] for b in bl) for i in range(3)]
        rlo = [min(p[i] for p in self.rendered) for i in range(3)]
        d = [r - e for r, e in zip(rlo, lo)]
        return {(b[0] + d[0], b[1] + d[1], b[2] + d[2]): b[3].split(':')[-1] for b in bl}

    def test_same_blocks_as_rendered(self):
        ex = self.exported()
        # blocks with no vanilla id (e.g. potion bottles) are left out of the files
        missing = {p for p in self.rendered if p not in ex}
        self.assertLessEqual(len(missing), 4, f'{len(missing)} rendered blocks not exported')
        self.assertFalse(set(ex) - set(self.rendered), 'exported blocks the render lacks')
        self.assertEqual(self.snap['count'], len(ex))

    def test_winding_stair_no_ladder(self):
        names = Counter(self.exported().values())
        self.assertEqual(names['ladder'], 0)
        self.assertGreater(sum(n for k, n in names.items() if k.endswith('_stairs')), 12)
        self.assertIsNone(self.local['ladder'])
        self.assertTrue(self.local['stair'])

    def test_enchanting_ring(self):
        ex = self.exported()
        ox, _, oz, _ = self.wd.module_box('enchant')
        g = self.wd.g
        tx, ty, tz = self.local['table']
        T = (ox + tx, g + ty, oz + tz)
        self.assertEqual(ex.get(T), 'enchanting_table')
        valid = 0
        for dy in (0, 1):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if max(abs(dx), abs(dz)) != 2:
                        continue
                    if ex.get((T[0] + dx, T[1] + dy, T[2] + dz)) != 'bookshelf':
                        continue
                    mid = (T[0] + (dx > 0) - (dx < 0), T[1] + dy, T[2] + (dz > 0) - (dz < 0))
                    valid += mid not in ex
        self.assertEqual(valid, 15)


if __name__ == '__main__':
    unittest.main()
