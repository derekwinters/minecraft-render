"""Lothras's covered bazaar: booths, room to walk, four gateways, the balcony and its light.

The user asked what could fill the bottom floor of the central building ("Feels like a large market or little shops
could be interesting"), and, standing feedback on every interior: "make sure to leave walking paths through the areas.
Sometimes you have put too many things close together with no room to walk", with good, themed lighting. This builds
the city (scenes/lothras/lothras.py, whose central hall is furnished by scenes/lothras/lothras_bazaar.py) and checks:

- 16 booths, each with its trade's villager job block, a vendor, item frames showing its wares and a lantern; no
  trade repeats a street stall's;
- nothing stands in front of a counter for 2 blocks, and every counter is reached on a walk 2 wide from every gateway;
- the loop aisle and the aisles to the gateways are 4 wide or more (a 4 x 4 window walks them), and the plaza round
  the stair house is clear;
- all four gateways (the old one and three new) are reached from the stair house, and lead out onto the city;
- the balcony is reached by at least two straight flights (no stair turns), with 2 blocks of headroom over it and
  under it, and holds the tea house;
- every cell a player stands on, both levels and the flights, has block light lothras_interiors.MIN_LIGHT or more;
- every block is a Bedrock block (villagers and item frames are entities, placed by hand).
"""
import importlib
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(os.path.dirname(HERE), 'scenes')


def _load(name):
    for d in ('lothras', 'highneedle'):
        p = os.path.join(SCENES, d)
        if p not in sys.path:
            sys.path.insert(0, p)
    return importlib.import_module(name)


class LothrasBazaarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from blockrender.walk import Walker
        cls.Walker = Walker
        cls.city = _load('lothras')
        cls.K = _load('citykit')
        cls.I = _load('lothras_interiors')
        cls.B = _load('lothras_bazaar')
        cls.S = _load('streetkit')
        M, t = cls.K.load_mountain()
        cls.w, cls.a, cls.towers = cls.city.build_city(M, t)
        cls.b = next(b for b in cls.a['buildings'] if b['kind'] == 'bazaar')
        cls.info = cls.b['bazaar']
        cls.it = cls.b['interior']
        cls.fy = cls.b['fy']
        cls.by = cls.info['by']
        cls.box = cls.it['box']
        cls.wk = Walker(cls.w, box=cls.box)

    def _reach(self, p, wide=False):
        return self.wk.reach(p, wide=wide)

    # ---- booths
    def test_sixteen_booths_each_with_job_block_vendor_frames_and_lantern(self):
        booths = self.info['booths']
        self.assertEqual(len(booths), 16)
        self.assertEqual(len({bo['trade'][0] for bo in booths}), 16)
        street = {s['trade'] for s in self.S.STALLS}
        for bo in booths:
            name, job = bo['trade'][0], bo['trade'][1]
            with self.subTest(booth=name):
                self.assertNotIn(name, street)
                self.assertEqual(self.w.get(*bo['job']).name, job)
                self.assertEqual(self.w.get(*bo['vendor']).name, 'villager')
                self.assertEqual(self.w.get(*bo['lantern']).name, 'lantern')
                self.assertTrue(bo['frames'])
                for p, icon in bo['frames']:
                    f = self.w.get(*p)
                    self.assertEqual((f.name, f.get('item')), ('item_frame', icon))

    def test_nothing_in_front_of_a_counter_for_two_blocks(self):
        for bo in self.info['booths']:
            cell = bo['cell']
            front = [cell(a, 0) for a in (-1, 0, 1)] + [cell(a, d) for a in (-1, 0, 1) for d in (-1, -2)]
            with self.subTest(booth=bo['trade'][0]):
                for x, z in front:
                    for y in (self.fy, self.fy + 1):
                        self.assertIsNone(self.w.get(x, y, z), (x, y, z))

    def test_every_counter_is_reached_two_wide_from_every_gateway(self):
        for side, g in self.info['gates'].items():
            reach = self._reach(g['inside'], wide=True)
            self.assertTrue(reach, f'{side} gateway: nowhere to stand 2 wide inside')
            for bo in self.info['booths']:
                x, z = bo['use']
                with self.subTest(gateway=side, booth=bo['trade'][0]):
                    self.assertTrue(any(q in reach for q in self.wk.positions((x, self.fy, z), True)))

    # ---- walking room
    def _free(self):
        """Hall floor cells with nothing standing on them, 2 high (the bazaar's open floor)."""
        fy = self.fy
        return {c for c in self.info['hall'] if self.w.get(c[0], fy - 1, c[1]) is not None
                and self.w.get(c[0], fy, c[1]) is None and self.w.get(c[0], fy + 1, c[1]) is None}

    @staticmethod
    def _window_reach(free, start, k):
        """Cells covered by a k x k window moving through free cells from any window that covers start."""
        from collections import deque

        def ok(x, z):
            return all((x + i, z + j) in free for i in range(k) for j in range(k))
        sx, sz = start
        q = deque((x, z) for x in range(sx - k + 1, sx + 1) for z in range(sz - k + 1, sz + 1) if ok(x, z))
        seen = set(q)
        while q:
            x, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, z + dz)
                if n not in seen and ok(*n):
                    seen.add(n)
                    q.append(n)
        return {(x + i, z + j) for x, z in seen for i in range(k) for j in range(k)}

    def test_aisles_and_the_loop_are_four_wide(self):
        free = self._free()
        sh = next(b for b in self.a['buildings'] if b['kind'] == 'stair house')
        o = sh['outside']
        reach = self._window_reach(free, (o[0], o[2] - 1), 4)
        for side, g in self.info['gates'].items():
            with self.subTest(gateway=side):
                self.assertIn((g['inside'][0], g['inside'][2]), reach, f'the aisle to the {side} gateway')
        cx, cz = self.a['cx'], self.a['cz']
        r = sum(self.B.LOOP) / 2
        for deg in range(0, 360, 5):
            c = (int(round(cx + r * math.cos(math.radians(deg)))), int(round(cz + r * math.sin(math.radians(deg)))))
            with self.subTest(loop_angle=deg):
                self.assertIn(c, reach)
        self.assertEqual(self.B.AISLE_HALF * 2 + 1, 5)
        self.assertGreaterEqual(self.B.LOOP[1] - self.B.LOOP[0], 4)

    def test_the_plaza_round_the_stair_house_is_clear(self):
        free = self._free()
        self.assertEqual(sorted(self.info['plaza'] - free), [])

    # ---- gateways
    def test_four_gateways_reached_from_the_stair_house(self):
        self.assertEqual(sorted(self.info['gates']), sorted(self.B.GATE_SIDES))
        self.assertEqual(self.info['skipped'], [])
        sh = next(b for b in self.a['buildings'] if b['kind'] == 'stair house')
        big = self.Walker(self.w, box=((self.box[0][0] - 10, self.fy - 2, self.box[0][2] - 10),
                                       (self.box[1][0] + 10, self.fy + 4, self.box[1][2] + 10)))
        reach = big.reach(sh['outside'], wide=True)
        for side, g in self.info['gates'].items():
            with self.subTest(gateway=side):
                for x, z in g['cells']:
                    self.assertTrue(self.w.get(x, self.fy, z).name.endswith('_door'))
                for p in (g['inside'], g['outside']):
                    self.assertTrue(any(q in reach for q in big.positions(p, True)), f'{side} gateway: {p}')

    # ---- balcony
    def test_the_balcony_is_reached_by_two_straight_flights(self):
        from blockrender.walk import stair_turns
        self.assertGreaterEqual(len(self.info['flights']), 2)
        reach = self._reach(self.it['start'], wide=True)
        for f in self.info['flights']:
            x, z = sorted(f['landing'])[0]
            with self.subTest(flight=f['side']):
                self.assertTrue(any(q in reach for q in self.wk.positions((x, self.by, z), True)))
        lo, hi = self.box
        self.assertEqual(stair_turns(self.w, box=(lo, hi), names={self.B.STEP}), [])
        self.assertIn('tea house', self.it['rooms'])

    def test_headroom_over_and_under_the_balcony(self):
        upper = self.it['levels'][self.by] - self.it['furniture'][self.by]
        for x, z in upper:
            for y in (self.by, self.by + 1):
                b = self.w.get(x, y, z)
                self.assertTrue(b is None or b.name in ('candle', 'item_frame'), (x, y, z, b and b.name))
        ground = self.it['levels'][self.fy]
        under = [c for c in self.info['balcony'] if c in ground]
        self.assertGreater(len(under), 500)
        for x, z in under:
            for y in range(self.fy, self.fy + 2):
                self.assertIsNone(self.w.get(x, y, z), (x, y, z))

    def test_the_tea_house(self):
        names = [self.w.get(x, self.by, z).name for x, z in self.info['kitchen']]
        self.assertIn('smoker', names)
        self.assertIn('campfire', names)
        self.assertGreaterEqual(len(self.info['tables']), 4)
        self.assertEqual([self.w.get(*p).name for p in self.info['cooks']], ['villager'] * 2)

    # ---- light
    def test_every_standing_cell_is_lit(self):
        from blockrender.light import block_light, feet_cell
        reach = self._reach(self.it['start'])
        hall = self.info['hall']
        cells = {c for c in (feet_cell(*p) for p in reach) if (c[0], c[2]) in hall and c[1] >= self.fy}
        self.assertTrue(any(c[1] == self.by for c in cells))
        self.assertTrue(any(self.fy < c[1] < self.by for c in cells))      # on the flights
        lit = block_light(self.w, box=self.box)
        dark = sorted((lit.get(c, 0), c) for c in cells if lit.get(c, 0) < self.I.MIN_LIGHT)
        self.assertEqual(dark[:5], [], f'{len(dark)} dark places to stand of {len(cells)}')

    # ---- Bedrock
    def test_every_block_is_a_bedrock_block(self):
        from blockrender import bedrock as BR
        from blockrender.states import Mapper, ENTITIES
        mapper = Mapper(self.w)
        (x0, y0, z0), (x1, y1, z1) = self.box
        seen, bad = set(), set()
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    bl = self.w.get(x, y, z)
                    if bl is None or bl.name in ENTITIES or bl.name in seen:
                        continue
                    seen.add(bl.name)
                    c = BR.convert(*mapper.state((x, y, z)))
                    if c.issue:
                        bad.add((bl.name, c.issue))
        self.assertEqual(sorted(bad), [])


if __name__ == '__main__':
    unittest.main()
