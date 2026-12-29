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
        path = os.path.join(GREY, folder, name + '.mason.yaml')
        b = load(path)
        return b, {v.name: v for v in plan(b, settings(path))}

    def test_every_view_keeps_under_the_cap(self):
        # one caption a part: even the watch tower, the busiest, stays in 2 x CAP_SIDE rows
        for name, folder in (('tavern', 'tavern'), ('butcher', 'butcher'), ('watch_tower', 'watch-tower'),
                             ('apiary', 'apiary')):
            b, views = self.views(name, folder)
            for n, v in views.items():
                if not v.make:
                    self.assertLessEqual(len(v.labels), 2 * tidy.CAP_SIDE, (name, n))

    def test_the_iso_keeps_its_key_parts(self):
        from unittest import mock
        path = os.path.join(GREY, 'tavern', 'tavern.mason.yaml')
        with mock.patch('blockrender.mason.pictures.arrange', lambda b, views, given=(): views):
            b = load(path)
            raw = {v.name: v for v in plan(b, settings(path))}
        b, views = self.views('tavern', 'tavern')
        part = {lb.text: w for n in ('iso', 'front') for w, g in tidy.groups(b, raw[n].labels) for lb in g}
        parts = lambda labs: {part.get(lb.text.split('; ')[0]) for lb in labs}   # noqa: E731
        drawn = parts(views['iso'].labels) | parts(views['front'].labels)
        self.assertLessEqual(drawn, set(part.values()))                # a caption of a part the views had
        self.assertTrue({'site', 'box', 'door'} <= parts(views['iso'].labels))

    def test_a_crowd_of_points_keeps_three_leaders(self):
        # the watch tower's gate: the door, the yard, the gate, the batter and the lantern posts all
        # point within a few blocks of each other; the site, the box and the door always stay
        cam = iso('front-left')
        pairs = [('door', L('Door', (10.5, 0.5, 7))), ('yard', L('Yard', (10.5, 0, 6))),
                 ('yard', L('Gate', (10.5, 0.5, 6.5))), ('walls', L('Battered', (10, 1, 6.5))),
                 ('lantern posts', L('Lantern posts', (10.5, 1.5, 6)))]
        rank = {'Door': 0, 'Yard': 1, 'Gate': 2, 'Battered': 2, 'Lantern posts': 1}
        kept = [lb.text for _, lb in tidy.uncrowd(pairs, cam, rank)]
        self.assertEqual(kept, ['Door', 'Yard', 'Lantern posts'])   # the labels worked out go first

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
