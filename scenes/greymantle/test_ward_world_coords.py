"""Checks for ward_world_coords.py: Derek's anchor blocks, the lanes and the 5-grid facts.

    python -m pytest scenes/greymantle/test_ward_world_coords.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ward_world_coords as WC  # noqa: E402


class WardWorldCoords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.D = WC.markdown()
        cls.items = {i['id']: i for i in cls.D['items']}

    def test_anchors(self):
        self.assertEqual(self.D['geo'].w['facing'], 'N')
        self.assertEqual(self.items['stable']['box'], (2640, 2671, -224, -209))
        self.assertEqual(self.items['stonemason']['box'], (2688, 2703, -224, -209))
        self.assertEqual(self.items['stable']['status'], 'built')
        self.assertEqual(self.items['stonemason']['status'], 'built')

    def test_lanes(self):
        boxes = sorted(s['box'] for s in self.D['lanes'])
        self.assertEqual(boxes, sorted([
            (2654, 2657, -210, -163), (2670, 2673, -222, -175), (2686, 2689, -222, -175),
            (2642, 2701, -210, -207), (2654, 2701, -194, -191), (2654, 2701, -178, -175)]))
        self.assertEqual(self.D['court_route'], (2678, 2681, -220, -212))

    def test_grid(self):
        flagged = sorted(s['box'] for s in self.D['lanes'] if not WC.grid_row(s)['in5'])
        self.assertEqual(flagged, [(2654, 2701, -194, -191), (2686, 2689, -222, -175)])
        posts = WC.all_posts(self.D['props'])
        for (x, z), lit in posts.items():
            near = [q for q in posts if q != (x, z) and abs(q[0] - x) <= 1 and abs(q[1] - z) <= 1]
            self.assertFalse(near, (x, z, near))

    def test_file_current(self):
        with open(WC.OUT_MD) as f:
            self.assertEqual(f.read(), self.text, 'run ward_world_coords.py to refresh the Markdown')


if __name__ == '__main__':
    unittest.main()
