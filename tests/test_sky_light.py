"""Sky light: open cells are 15, light loses a level a step, full blocks stop it.

Spec: docs/tools/blockrender.md, "Sky light".

    python -m unittest tests.test_sky_light
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import World, ortho                      # noqa: E402
from blockrender.render import Style, rasterize, sky_light  # noqa: E402


def room():
    """A closed 5 x 5 x 5 stone box (inside 3 x 3 x 3) with one window in its front wall."""
    w = World()
    w.hollow(0, 0, 0, 4, 4, 4, 'stone')
    w.remove(2, 2, 0)
    return w


class SkyLightTest(unittest.TestCase):
    def test_levels(self):
        w = room()
        lv, org = sky_light(w)

        def at(x, y, z):
            return int(lv[x - org[0], y - org[1], z - org[2]])
        self.assertEqual(at(2, 2, -1), 15)          # outside, open to the sky
        self.assertEqual(at(2, 2, 0), 14)           # the window
        self.assertEqual(at(2, 2, 1), 13)           # just inside
        self.assertEqual(at(2, 2, 3), 11)           # the back of the room
        self.assertEqual(at(0, 0, 0), 0)            # a stone block

    def test_glass_and_stairs_pass_light(self):
        w = room()
        w.put(2, 2, 0, 'stone_stairs', facing='+z')
        lv, org = sky_light(w)
        self.assertEqual(int(lv[2 - org[0], 2 - org[1], 1 - org[2]]), 13)

    def test_off_by_default(self):
        w = room()
        a, _, _ = rasterize(w, ortho('front'), 10, Style())
        b, _, _ = rasterize(w, ortho('front'), 10, Style(sky=0.0))
        self.assertEqual(a.tobytes(), b.tobytes())

    def test_window_reads_darker(self):
        w = room()
        cam = ortho('front')
        lit, to_screen, _ = rasterize(w, cam, 20, Style(sky=0.7, sky_full=14, sky_span=4))
        flat, _, _ = rasterize(w, cam, 20, Style())
        x, y = (int(v) for v in to_screen((2.5, 2.5, 0)))
        self.assertLess(sum(lit.getpixel((x, y))), sum(flat.getpixel((x, y))) * 0.7)


if __name__ == '__main__':
    unittest.main()
