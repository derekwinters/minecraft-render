"""Tidy Mason labels: the per-view cap, handing parts between views, and
sides by the screen (blockrender/mason/tidy.py)."""
import os
import unittest

from blockrender.render import L, iso
from blockrender.mason import tidy
from blockrender.mason.cli import settings
from blockrender.mason.load import load
from blockrender.mason.pictures import plan

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GREY = os.path.join(REPO, 'scenes', 'greymantle')


class MasonCap(unittest.TestCase):
    def views(self, name, folder):
        path = os.path.join(GREY, folder, name + '.mason')
        b = load(path)
        return b, {v.name: v for v in plan(b, settings(path))}

    def test_a_busy_building_keeps_each_view_under_the_cap(self):
        for name, folder in (('tavern', 'tavern'), ('butcher', 'butcher')):
            b, views = self.views(name, folder)
            for n in ('iso', 'front'):
                self.assertLessEqual(len(views[n].labels), 2 * tidy.CAP_SIDE, (name, n))

    def test_a_building_too_busy_for_the_cap_keeps_every_part(self):
        # the watch tower's yard, door and lookout lines, each split over rows, fill both
        # views past the cap: no part is left out to meet it, so a view runs a few rows over
        b, views = self.views('watch_tower', 'watch-tower')
        for n in ('iso', 'front'):
            self.assertLessEqual(len(views[n].labels), 2 * tidy.CAP_SIDE + 4, n)
        self.assertTrue({'site', 'box', 'door', 'yard', 'lookout roof'} <=
                        {tidy.part(b, lb) for lb in views['iso'].labels})

    def test_no_part_is_lost_and_the_iso_keeps_its_key_parts(self):
        from unittest import mock
        path = os.path.join(GREY, 'tavern', 'tavern.mason')
        with mock.patch('blockrender.mason.pictures.arrange', lambda b, views: views):
            b = load(path)
            raw = {v.name: v for v in plan(b, settings(path))}
        b, views = self.views('tavern', 'tavern')
        parts = lambda vs: {tidy.part(b, lb) for n in ('iso', 'front') for lb in vs[n].labels}
        self.assertEqual(parts(raw), parts(views))               # each part still in one view or both
        iso_parts = {tidy.part(b, lb) for lb in views['iso'].labels}
        self.assertTrue({'site', 'box', 'door'} <= iso_parts)
        self.assertNotIn('windows', iso_parts)                   # handed to the front, which shows it face on
        self.assertIn('windows', {tidy.part(b, lb) for lb in views['front'].labels})

    def test_cap_hands_parts_across_in_order(self):
        def g(word, n=1):
            return (word, [L(word, (0, 0, 0))] * n)
        views = {'iso': [g('site'), g('box'), g('door'), g('roof', 9), g('windows', 6), g('corners', 4), g('walls', 3)],
                 'front': [g('site'), g('box'), g('door'), g('windows', 6), g('corners', 4), g('walls', 3)]}
        out = tidy.cap(views)
        self.assertEqual([w for w, _ in out['iso']], ['site', 'box', 'door', 'roof', 'corners', 'walls'])
        self.assertEqual(tidy.rows(out['front']), 16)            # under the cap: nothing handed back

    def test_sides_follow_the_screen(self):
        b, views = self.views('butcher', 'butcher')
        v = views['iso']
        cam = iso(v.camera[1])
        xs = {lb.side: [] for lb in v.labels}
        for lb in v.labels:
            xs[lb.side].append(float(cam.project(lb.at)[0]))
        self.assertLess(sum(xs['left']) / len(xs['left']), sum(xs['right']) / len(xs['right']))


if __name__ == '__main__':
    unittest.main()
