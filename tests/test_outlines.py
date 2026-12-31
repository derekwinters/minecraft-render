"""Outlines: creases and silhouettes are drawn, seams between coplanar blocks are not.

Spec: docs/tools/blockrender.md, "Outlines and block borders".

    python -m unittest tests.test_outlines
"""
import os
import sys
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import World, ortho, iso                          # noqa: E402
from blockrender.render import Style, collect_quads, rasterize, _plane_ids  # noqa: E402

SCALE = 32


def wall(name):
    w = World()
    w.fill(0, 0, 0, 2, 2, 0, name)
    return w


def column_mean(img, to_screen, x, y0=0.15, y1=0.85):
    """Mean brightness of the one-pixel column at world x on the wall front
    (z = 0), over world heights y0..y1 of the bottom row (no horizontal seam)."""
    a = np.asarray(img, np.float32).mean(axis=2)
    px, _ = to_screen((x, 0, 0))
    _, ya = to_screen((x, y1, 0))
    _, yb = to_screen((x, y0, 0))
    c = int(round(px))
    return float(a[int(ya):int(yb), c - 1:c + 1].mean())


class OutlineTest(unittest.TestCase):
    def render(self, w, cam):
        img, to_screen, _ = rasterize(w, cam, SCALE, Style(glow=0))
        return img, to_screen

    def test_no_seam_between_coplanar_blocks(self):
        img, ts = self.render(wall('stone'), ortho('front'))
        seam = column_mean(img, ts, 1.0)
        inner = column_mean(img, ts, 0.5)
        self.assertGreater(seam / inner, 0.95, 'a dark seam is drawn between two stone blocks')

    def test_no_seam_across_a_texture_change(self):
        w = wall('stone')
        w.put(1, 0, 0, 'andesite')
        img, ts = self.render(w, ortho('front'))
        seam = column_mean(img, ts, 1.0)
        inner = (column_mean(img, ts, 0.5) + column_mean(img, ts, 1.5)) / 2
        self.assertGreater(seam / inner, 0.9)

    def test_baked_border_still_shows(self):
        img, ts = self.render(wall('smooth_stone'), ortho('front'))
        seam = column_mean(img, ts, 1.0)
        inner = column_mean(img, ts, 0.5)
        self.assertLess(seam / inner, 0.9, 'smooth stone lost its edge band')

    def test_plane_ids(self):
        w = World()
        w.put(0, 0, 0, 'stone')
        w.put(1, 0, 0, 'stone')
        w.put(0, 0, 1, 'stone_brick_stairs', facing='+z')
        quads = collect_quads(w, iso('front-left'))
        ids = _plane_ids(quads)
        # the two fronts (normal -z, z = 0) share one plane; the top and the side differ
        fronts = {i for q, i in zip(quads, ids) if q.normal == '-z' and abs(q.p0[2]) < 1e-9}
        self.assertEqual(len(fronts), 1)
        tops = {i for q, i in zip(quads, ids) if q.normal == '+y' and abs(q.p0[1] - 1) < 1e-9}
        self.assertTrue(fronts.isdisjoint(tops))

    def test_crease_is_drawn(self):
        # the top-front edge of a block: a darker line where the top meets the front
        w = World()
        w.fill(0, 0, 0, 2, 0, 2, 'stone')
        img, ts = self.render(w, iso('front-right'))         # the front face on the lit (screen-right) side
        a = np.asarray(img, np.float32).mean(axis=2)
        x, y = ts((1.5, 1, 0))
        r, c = int(round(y)), int(round(x))
        edge = a[r - 2:r + 3, c - 1:c + 2].mean(axis=1).min()
        x2, y2 = ts((1.5, 0.5, 0))
        face = a[int(y2) - 2:int(y2) + 3, int(x2) - 1:int(x2) + 2].mean()
        x3, y3 = ts((1.5, 1, 0.5))
        top = a[int(y3) - 2:int(y3) + 3, int(x3) - 1:int(x3) + 2].mean()
        self.assertLess(edge, 0.92 * min(face, top), 'no line where the top meets the front')

if __name__ == '__main__':
    unittest.main()
