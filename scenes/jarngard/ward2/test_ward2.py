"""Logging ward 2 (proposal): the checks.

Every plot's ground is lit (block light >= 1, so no mob spawns: Minecraft spawns only at
block light 0); every sapling gets light 9+ (farm_kit.check_growth with its headroom
check, the flood light at every planted sapling, and the flood at every tree spot as if a
sapling stood there); every plot has one fence ring with the middle 4 of each side open
and lanterns only on its posts (USER); the paths between plots are 2 wide (USER); no
free-standing light posts; all walking surfaces are dirt path (no gravel in ward 2); the
mini gate passage lines ward 1's lane up with ward 2's; ward 1's ward file is not changed.

    python -m pytest scenes/jarngard/ward2/test_ward2.py -q
    python scenes/jarngard/ward2/test_ward2.py      # also prints the light table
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

    def test_every_spot_lit_as_if_planted(self):
        """The flood light at every sapling and stump cell (2 x 2 counted cell by cell), as
        if a sapling stood there (a stump there now: one less than its brightest
        neighbour), is 9 or more. Grown trees are left to farm_kit.check_growth (a grown
        mangrove's prop roots box its foot in)."""
        r = res()
        w, w2 = r['world'], r['w2']
        g = w2.g
        gx0, gx1, gz0, gz1 = w2.grid_box
        lv = K.light_map(w, (gx0, gx1, g - 3, g + 30, gz0, gz1))
        for ij, gv in r['groves'].items():
            if 'cells' not in gv:
                continue
            x0, _, z0, _ = w2.plot_box(*ij)
            n = 2 if K.FK.SPECIES[gv['sp']]['big'] else 1
            cells = [(x + a, z + b) for x, z, st in gv['trees'] if st != 'grown'
                     for a in range(n) for b in range(n)]
            low = min(K._as_if_open(lv, (x0 + x, g, z0 + z)) for x, z in cells)
            self.assertGreaterEqual(low, K.FK.LIGHT_MIN, (ij, gv['sp']))

    def _plans(self):
        r = res()
        out = {ij: gv['plan'] for ij, gv in r['groves'].items()}
        out[(1, 1)] = r['hut']['plan']
        return out

    def test_fence_on_every_plot(self):
        """USER: one fence round every plot (local 1 / 14), the middle 4 of each side open
        (local 6..9, no gate), the posts at both ends of each opening carry a lantern."""
        r = res()
        w, w2 = r['world'], r['w2']
        g = w2.g
        plans = self._plans()
        self.assertEqual(set(plans), set(K.LAYOUT))
        self.assertEqual(K.OPENING[1] - K.OPENING[0] + 1, 4)
        lo, hi = K.FENCE_RING
        for ij, plan in plans.items():
            x0, _, z0, _ = w2.plot_box(*ij)
            self.assertTrue(plan['fence'], ij)
            for lx, lz in plan['fence']:
                self.assertTrue(lx in (lo, hi) or lz in (lo, hi), (ij, lx, lz))
                self.assertEqual(w.get(x0 + lx, g, z0 + lz).name, K.FENCE, (ij, lx, lz))
            for lx, lz in plan['lanterns']:
                self.assertEqual(w.get(x0 + lx, g + 1, z0 + lz).name, K.FENCE_LANTERN, (ij, lx, lz))
            sides = 0
            for k in (lo, hi):
                for cells in ([(a, k) for a in range(lo, hi + 1)], [(k, a) for a in range(lo, hi + 1)]):
                    open_ = [c for c in cells if K.is_opening(*c)]
                    self.assertEqual(len(open_), 4)
                    if not set(open_) <= set(plan['openings']):
                        continue                      # a curtain or tower takes this side
                    sides += 1
                    for lx, lz in open_:              # open: nothing standing, dirt path
                        self.assertIsNone(w.get(x0 + lx, g, z0 + lz), (ij, lx, lz))
                        self.assertIsNone(w.get(x0 + lx, g + 1, z0 + lz), (ij, lx, lz))
                        self.assertEqual(w.get(x0 + lx, g - 1, z0 + lz).name, K.PATH, (ij, lx, lz))
                    ends = [cells[K.OPENING[0] - lo - 1], cells[K.OPENING[1] - lo + 1]]
                    for e in ends:
                        if e in plan['fence']:
                            self.assertIn(e, plan['lanterns'], (ij, e))
            self.assertGreaterEqual(sides, 2, ij)

    def test_paths_two_wide(self):
        """USER: 2-wide paths between neighbouring plots: local 15 of one plot and local 0
        of the next are dirt path, open above, between the two plots' fences."""
        r = res()
        w, w2 = r['world'], r['w2']
        g = w2.g
        plans = self._plans()
        ni, nj = K.PLOTS
        checked = 0
        for i in range(ni):
            for j in range(nj):
                for di, dj in ((1, 0), (0, 1)):
                    a, b = (i, j), (i + di, j + dj)
                    if b not in plans:
                        continue
                    xa, _, za, _ = w2.plot_box(*a)
                    xb, _, zb, _ = w2.plot_box(*b)
                    for u in range(K.FENCE_RING[0], K.FENCE_RING[1] + 1):
                        fa = (K.FENCE_RING[1], u) if di else (u, K.FENCE_RING[1])
                        fb = (K.FENCE_RING[0], u) if di else (u, K.FENCE_RING[0])
                        if fa not in plans[a]['fence'] or fb not in plans[b]['fence']:
                            continue
                        line = [(xa + fa[0], za + fa[1])]
                        line += [(xa + K.PLOT - 1, za + u)] if di else [(xa + u, za + K.PLOT - 1)]
                        line += [(xb, zb + u)] if di else [(xb + u, zb)]
                        line += [(xb + fb[0], zb + fb[1])]
                        self.assertEqual(w.get(line[0][0], g, line[0][1]).name, K.FENCE)
                        self.assertEqual(w.get(line[3][0], g, line[3][1]).name, K.FENCE)
                        for x, z in line[1:3]:
                            self.assertIsNone(w.get(x, g, z), (a, b, x, z))
                            self.assertEqual(w.get(x, g - 1, z).name, K.PATH, (a, b, x, z))
                        checked += 1
        self.assertGreater(checked, 100)

    def test_no_scattered_posts(self):
        """USER: no free-standing light posts: every lantern in ward 2 stands on a plot
        fence post (or belongs to the hut module); every other light is a flush block.
        The curtains' own lantern posts (on the wall, over a buttress) are the wall design
        and are left to the curtain; they must stand on the wall, never in a plot."""
        r = res()
        w, w2 = r['world'], r['w2']
        g = w2.g
        hx0, hx1, hz0, hz1 = w2.plot_box(1, 1)
        hut = {(x, z) for x in range(hx0 + K.USABLE[0], hx0 + K.USABLE[1] + 1)
               for z in range(hz0 + K.USABLE[0], hz0 + K.USABLE[1] + 1)}
        gx0, gx1, gz0, gz1 = w2.grid_box
        ring = K.ring_cells(r)
        wall = K.wall_blocks(r)
        heads = set()                    # ring towers' own blocks: a railed tower's corbelled
        for own in (r.get('own1') or {}, r['own2']):   # head and lantern posts stand 1 out
            for bid in ('corner_fl', 'corner_bl', 'corner_fr', 'corner_br',
                        'seam_left', 'seam_right', 'seam_back'):
                heads |= set(own.get(bid, ()))
        for (x, y, z), b in w.blocks.items():
            if not (gx0 <= x <= gx1 and gz0 <= z <= gz1) or (x, z) in ring or (x, z) in hut \
                    or (x, y, z) in heads:
                continue
            if (x, y, z) in wall:
                if b.name in K.LIGHT:               # a curtain lantern post: on the wall top
                    self.assertGreaterEqual(y, g + 4, (x, y, z))
                    self.assertIn(w.get(x, y - 1, z).name, ('stone_brick_wall', 'deepslate_brick_wall'),
                                  (x, y, z))   # on the rail's wall blocks (the railed wall's are deepslate)
                continue
            if b.name in K.LIGHT and y >= g:
                self.assertEqual((b.name, y), (K.FENCE_LANTERN, g + 1), (x, y, z))
                self.assertEqual(w.get(x, g, z).name, K.FENCE, (x, y, z))
        n = sum(len(gv['flush']) for gv in r['groves'].values())
        self.assertLessEqual(n, 5 * 10)

    def test_no_gravel_in_ward2(self):
        w, w2 = res()['world'], res()['w2']
        gx0, gx1, gz0, gz1 = w2.grid_box
        g = w2.g
        lanes = {(x, z) for x in range(gx0, gx1 + 1) for z in range(gz0, gz1 + 1)
                 if K.lane_cell((x - gx0) % K.PLOT, (z - gz0) % K.PLOT)}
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
        with open(path) as f:
            d = json.load(f)
        self.assertEqual(d['grid']['plots']['value'], [4, 4])


if __name__ == '__main__':
    for ij, r in sorted(res()['report'].items()):
        print(f'plot {ij} {r["sp"]:13s} min ground light {r["min_ground"]:2d} over {r["cells"]:3d} cells'
              + (f'; saplings: flood {r["min_sapling"]}, kit {r["min_sapling_kit"]}' if 'min_sapling_kit' in r else ''))
    unittest.main()
