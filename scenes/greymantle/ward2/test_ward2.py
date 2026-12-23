"""Logging ward 2 (proposal): the checks.

Every plot's ground is lit (block light >= 1, so no mob spawns: Minecraft spawns only at
block light 0); every sapling gets light 9+ (farm_kit.check_growth with its headroom
check, plus the flood light at every planted sapling); every lane crossing has a light
post; all walking surfaces are dirt path (no gravel in ward 2); the mini gate passage
lines ward 1's lane up with ward 2's; ward 1's ward file is not changed.

    python -m pytest scenes/greymantle/ward2/test_ward2.py -q
    python scenes/greymantle/ward2/test_ward2.py      # also prints the light table
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward2_kit as K                                   # noqa: E402

_RES = {}


def res():
    if not _RES:
        r = K.build()
        _RES.update(r, report=K.light_report(r))
    return _RES


class Ward2(unittest.TestCase):
    def test_grid(self):
        w2 = res()['w2']
        self.assertEqual(w2.grid_box, (-24, 23, 24, 87))
        pl = res()['wd'].placement()
        self.assertEqual(pl.pos(-24, 9, 24), (2592, 93, -224))        # PLAN: X 2592.., Z -224..
        self.assertEqual(pl.pos(23, 9, 87), (2639, 93, -161))

    def test_every_plot_lit(self):
        for ij, r in res()['report'].items():
            self.assertGreater(r['cells'], 50, ij)
            self.assertGreaterEqual(r['min_ground'], K.MOB_MIN, f'{ij} {r["sp"]}: dark cells {r["dark"][:5]}')

    def test_saplings_lit(self):
        for ij, r in res()['report'].items():
            if 'min_sapling_kit' in r:
                self.assertGreaterEqual(r['min_sapling_kit'], K.FK.LIGHT_MIN, ij)
            if r.get('min_sapling') is not None:
                self.assertGreaterEqual(r['min_sapling'], K.FK.LIGHT_MIN, ij)

    def test_layout(self):
        g = res()['groves']
        self.assertEqual(set(g) | {(1, 1)}, set(K.LAYOUT))
        self.assertEqual(g[(1, 2)]['sp'], 'empty')
        self.assertNotIn('trees', g[(1, 2)])                          # USER: nothing planted

    def test_posts_at_every_crossing(self):
        self.assertEqual(len(res()['posts']), len(K.crossings(res()['w2'])))
        w = res()['world']
        for x, y, z in res()['posts']:
            self.assertEqual(w.get(x, y, z).name, 'lantern')

    def test_no_gravel_in_ward2(self):
        w, w2 = res()['world'], res()['w2']
        gx0, gx1, gz0, gz1 = w2.grid_box
        g = w2.g
        lanes = set(w2.border_cells())
        bad = [(x, z) for x in range(gx0, gx1 + 1) for z in range(gz0, gz1 + 1)
               if w.get(x, g - 1, z) is not None and w.get(x, g - 1, z).name == 'gravel']
        self.assertEqual(bad, [])
        open_lane = [(x, z) for x, z in lanes if w.get(x, g, z) is None and w.get(x, g - 1, z) is not None]
        names = {w.get(x, g - 1, z).name for x, z in open_lane}
        self.assertLessEqual(names, {K.PATH, K.EDGE, 'cobblestone'}, names)

    def test_gate_passage_on_both_lanes(self):
        wd, w2 = res()['wd'], res()['w2']
        x0, x1, z0, z1 = K.gate_passage(wd, res()['gate'])
        self.assertEqual((z0 - 248, z1 - 248), (-210, -207))          # PLAN: passage world Z
        w = res()['world']
        g = w2.g
        for z in range(z0, z1 + 1):
            for x in list(range(x0 - 4, x0)) + list(range(x1 + 1, x1 + 5)):
                self.assertIsNone(w.get(x, g, z), (x, z))
            self.assertEqual(w.get(x0 - 2, g - 1, z).name, K.PATH)    # ward 2 side: dirt path
            self.assertEqual(w.get(x1 + 3, g - 1, z).name, 'gravel')  # ward 1 side: its gravel lane
            for x in range(x0, x1 + 1):
                for y in (g, g + 1):
                    b = w.get(x, y, z)
                    self.assertTrue(b is None or b.name in ('spruce_fence_gate', 'torch', 'wall_torch'), (x, y, z, b))

    def test_ward1_file_untouched(self):
        path = os.path.join(K.CASTLE, 'wards', 'v10_ward.json')
        d = json.load(open(path))
        self.assertEqual(d['grid']['plots']['value'], [4, 4])


if __name__ == '__main__':
    for ij, r in sorted(res()['report'].items()):
        print(f'plot {ij} {r["sp"]:13s} min ground light {r["min_ground"]:2d} over {r["cells"]:3d} cells'
              + (f'; saplings: flood {r["min_sapling"]}, kit {r["min_sapling_kit"]}' if 'min_sapling_kit' in r else ''))
    unittest.main()
