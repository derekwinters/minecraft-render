"""Stills are world-true: a render shows a build as the game and the 3D viewer show its
export, never its mirror image.

Minecraft is right-handed (+X east, +Y up, +Z south): facing the front of a build at
z = 0, looking along +z (south), +x (east) is on your LEFT and -x (west) on your right.
The default export puts library x on world X and z on Z unchanged, so the low-x end
of a wall is its west end, and every still seen from the front draws it on the RIGHT.
"""
import unittest

import numpy as np

from blockrender import World, iso, mirrored, ortho
from blockrender.export import Model
from blockrender.render import Style, rasterize

GOLD = (0, 0, 0)                 # the low-x end of the wall: one gold block


def wall():
    w = World()
    w.fill(0, 0, 0, 8, 2, 0, 'stone_bricks')
    w.put(*GOLD, 'gold_block')
    return w


def centre_x(cam, world=None, p=(0.5, 0.5, 0.0)):
    """(screen x of the point p, the picture's width) in a render of the wall."""
    img, to_screen, _ = rasterize(world or wall(), cam, 20, Style(glow=0))
    return to_screen(p)[0], img.size[0]


class Handedness(unittest.TestCase):
    def test_the_export_puts_low_x_at_the_west(self):
        m = Model(wall())
        gold = [p for p, name in m.libname.items() if name == 'gold_block']
        self.assertEqual(len(gold), 1)
        self.assertEqual(gold[0][0], m.min[0])            # lowest world X: the west end

    def test_front_view_draws_the_west_end_on_the_right(self):
        x, w = centre_x(ortho('front'))
        self.assertGreater(x, 0.8 * w)                   # facing south, west is on your right

    def test_front_left_iso_draws_the_low_x_end_on_the_right(self):
        # iso('front-left') stands at -x, -z (north-west), looking south-east:
        # the front runs off to the left, its low-x (west) end nearest, on the right
        x, w = centre_x(iso('front-left'))
        self.assertGreater(x, 0.6 * w)
        x2, _ = centre_x(iso('front-left'), p=(8.5, 0.5, 0.0))
        self.assertLess(x2, x)

    def test_plan_keeps_the_front_at_the_bottom_and_west_on_the_right(self):
        w = wall()
        w.put(0, 0, 3, 'stone_bricks')                   # a block behind the wall's low-x end
        img, to_screen, _ = rasterize(w, ortho('top'), 20, Style(glow=0))
        fx, fy = to_screen((0.5, 3.0, 0.5))
        bx, by = to_screen((0.5, 3.0, 3.5))
        self.assertGreater(fy, by)                        # the front (z = 0) is lower on the plan
        self.assertGreater(fx, 0.8 * img.size[0])         # low x on the right, as seen from the north

    def test_left_and_right_views_keep_their_names(self):
        # 'left' looks from -x: the front (z = 0) on the viewer's left; 'right' from +x
        for view, front_on_left in (('left', True), ('right', False)):
            cam = ortho(view)
            self.assertEqual(tuple(cam.far), (1.0, 0.0, 0.0) if view == 'left' else (-1.0, 0.0, 0.0))
            front = cam.project(np.array([0.0, 0.0, 0.0]))[0]
            back = cam.project(np.array([0.0, 0.0, 5.0]))[0]
            self.assertEqual(front < back, front_on_left, view)

    def test_no_camera_is_mirrored_and_mirrored_turns_one_round(self):
        for cam in (ortho('front'), ortho('back'), ortho('left'), ortho('right'), ortho('top'),
                    iso('front-left'), iso('front-right'), iso('back-left'), iso('back-right')):
            self.assertFalse(cam.mirrored, cam.name)
            self.assertTrue(mirrored(cam).mirrored, cam.name)
        x, w = centre_x(mirrored(ortho('front')))        # a frame placed mirrored: low x is east
        self.assertLess(x, 0.2 * w)

    def test_textures_read_the_right_way_round(self):
        # a door's handle stands opposite its hinge: hinge 'left' swings onto -x, so seen
        # from the front (+x on the left) the handle is on the left half of the door
        for cam in (ortho('front'), mirrored(ortho('front'))):
            w = World()
            w.put(0, 0, 0, 'oak_door', facing='-z', half='lower', hinge='left')
            img, to_screen, _ = rasterize(w, cam, 64, Style(glow=0, outline=1.0, silhouette=1.0))
            a = np.asarray(img, np.float32).mean(axis=2)
            x0, _ = to_screen((0.0, 0.5, 0.0))
            x1, _ = to_screen((1.0, 0.5, 0.0))
            _, y0 = to_screen((0.5, 1.0, 0.0))
            _, y1 = to_screen((0.5, 0.0, 0.0))
            lo, hi = sorted((x0, x1))
            door = a[int(y0) + 2:int(y1) - 2, int(lo) + 2:int(hi) - 2]
            ys, xs = np.nonzero(door < door.min() + 8)   # the handle: the darkest pixels
            handle = xs.mean() + int(lo) + 2
            plus_x_left = x1 < x0                        # +x drawn to the left (not mirrored)
            on_plus_x = (handle < (lo + hi) / 2) == plus_x_left
            self.assertTrue(on_plus_x, cam.name)


if __name__ == '__main__':
    unittest.main()
