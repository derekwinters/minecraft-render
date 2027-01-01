"""Lothras's covered bazaar: the mall of walk-in shops, the huts, room to walk, four gateways, the gallery and light.

The user asked what could fill the bottom floor of the central building ("Feels like a large market or little shops
could be interesting"), then: "Can you make a bazaar with like inside buildings and shops inside it, around the outside
sections? Like a mall inside around the sides, if there is room. Then the little huts like you have, on the inside
section". Standing feedback on every interior: "make sure to leave walking paths through the areas. Sometimes you have
put too many things close together with no room to walk", with good, themed lighting. This builds the city
(scenes/lothras/lothras.py, whose central hall is built by scenes/lothras/lothras_bazaar.py) and checks:

- the mall: walk-in shops round the outer wall, each a room with a warped door in a shopfront of glass panes, an item
  frame over the door, the trade's villager job block and its vendor inside; every door's step is reached 2 wide from
  every gateway, and the way through the door leads inside; each shop is lit (its furniture is walked 2 wide and lit
  by tests/test_lothras_interiors.py with every other interior);
- the huts: one ring of 8 round the plaza, inside the loop, each with its job block, vendor, item frames and lantern,
  nothing in front of a counter for 2 blocks, every counter reached 2 wide from every gateway;
- no trade repeats, nor repeats a street stall's;
- the loop, the mall walk and the aisles to the gateways are 4 wide or more (a 4 x 4 window walks them), and the
  plaza round the stair house is clear;
- all four gateways (the old one and three new) are reached from the stair house, and lead out onto the city;
- the gallery on the shops' roofs is reached by two straight flights (no stair turns), with 2 blocks of headroom, and
  holds the upper shops and the tea house;
- every cell a player stands on, both levels, the flights and every shop, has block light
  lothras_interiors.MIN_LIGHT or more;
- every block is a Bedrock block (villagers and item frames are entities, placed by hand);
- the export loads straight into the built city: in its .mcstructure tiles every cell of the box outside the market
  tier's disc is structure void (the lowest ring round the hall is left as it is), every empty cell inside is air
  (the old hall is cleared), and the pack's functions load every tile, 95 lower for a Flat world.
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

    # ---- huts
    def test_one_ring_of_eight_huts_round_the_plaza(self):
        huts = self.info['huts']
        self.assertEqual(len(huts), self.B.PER_RING)
        self.assertEqual(len(self.B.RINGS), 1)
        cx, cz = self.a['cx'], self.a['cz']
        for bo in huts:
            name, job = bo['trade'][0], bo['trade'][1]
            with self.subTest(hut=name):
                self.assertTrue(all(self.B.PLAZA_R < math.hypot(x - cx, z - cz) <= self.B.LOOP[0]
                                    for x, z in bo['foot']), 'a hut out of the inner section')
                self.assertEqual(self.w.get(*bo['job']).name, job)
                self.assertEqual(self.w.get(*bo['vendor']).name, 'villager')
                self.assertEqual(self.w.get(*bo['lantern']).name, 'lantern')
                self.assertTrue(bo['frames'])
                for p, icon in bo['frames']:
                    f = self.w.get(*p)
                    self.assertEqual((f.name, f.get('item')), ('item_frame', icon))

    def test_no_trade_repeats_nor_repeats_a_street_stall(self):
        names = [bo['trade'][0] for bo in self.info['huts']] + \
                [s['trade'][0] for s in self.info['shops'] + self.info['uppers']]
        self.assertEqual(len(names), len(set(names)), names)
        street = {s['trade'] for s in self.S.STALLS}
        self.assertEqual(sorted(set(names) & street), [])

    def test_nothing_in_front_of_a_hut_counter_for_two_blocks(self):
        for bo in self.info['huts']:
            cell = bo['cell']
            front = [cell(a, 0) for a in (-1, 0, 1)] + [cell(a, d) for a in (-1, 0, 1) for d in (-1, -2)]
            with self.subTest(hut=bo['trade'][0]):
                for x, z in front:
                    for y in (self.fy, self.fy + 1):
                        self.assertIsNone(self.w.get(x, y, z), (x, y, z))

    def test_every_counter_and_shop_door_is_reached_two_wide_from_every_gateway(self):
        for side, g in self.info['gates'].items():
            reach = self._reach(g['inside'], wide=True)
            self.assertTrue(reach, f'{side} gateway: nowhere to stand 2 wide inside')
            for bo in self.info['huts']:
                x, z = bo['use']
                with self.subTest(gateway=side, hut=bo['trade'][0]):
                    self.assertTrue(any(q in reach for q in self.wk.positions((x, self.fy, z), True)))
            for s in self.info['shops'] + self.info['uppers']:
                with self.subTest(gateway=side, shop=s['trade'][0]):
                    self.assertTrue(any(q in reach for q in self.wk.positions(s['outside'], True)))

    # ---- the mall
    def test_a_ring_of_walk_in_shops_round_the_wall(self):
        shops = self.info['shops']
        self.assertGreaterEqual(len(shops), 12)
        cx, cz = self.a['cx'], self.a['cz']
        angles = sorted(s['angle'] for s in shops)
        gaps = [(angles[(i + 1) % len(angles)] - a) % 360 for i, a in enumerate(angles)]
        self.assertLess(max(gaps), 60, 'a long stretch of wall with no shop')
        panes = 0
        for s in shops + self.info['uppers']:
            name, job = s['trade'][0], s['trade'][1]
            fy = s['fy']
            with self.subTest(shop=name):
                self.assertTrue(self.w.get(*s['door']).name.endswith('_door'))
                self.assertEqual(self.w.get(*s['job']).name, job)
                self.assertEqual(self.w.get(*s['vendor']).name, 'villager')
                (fx, fy_, fz), icon = s['sign']
                f = self.w.get(fx, fy_, fz)
                self.assertEqual((f.name, f.get('item')), ('item_frame', icon))
                xs = [x for x, _ in s['cells']]
                zs = [z for _, z in s['cells']]
                self.assertTrue(any(all((x + i, z + j) in s['cells'] for i in range(4) for j in range(4))
                                    for x, z in s['cells']), 'no room 4 x 4 inside')
                self.assertGreaterEqual(min(max(xs) - min(xs), max(zs) - min(zs)) + 1, 5)
                if s['kind'] == 'mall shop':
                    self.assertTrue(all(math.hypot(x - cx, z - cz) >= self.B.MALL_FRONT for x, z in s['cells']))
                panes += sum(1 for x, z in s['front'] for y in range(fy, fy + 3)
                             if (b := self.w.get(x, y, z)) is not None and b.name == self.B.SHOP_GLASS)
                wk = self.Walker(self.w, box=s['plan_box'])
                self.assertTrue(wk.connected(s['outside'], s['inside']), 'cannot walk in through the door')
        self.assertGreater(panes, 4 * len(shops), 'shopfronts with no display windows')

    def test_every_shop_is_lit_and_closed_but_for_its_door(self):
        from blockrender.light import block_light, feet_cell
        for s in self.info['shops'] + self.info['uppers']:
            with self.subTest(shop=s['trade'][0]):
                box = s['plan_box']
                wk = self.Walker(self.w, box=box)
                reach = wk.reach(s['inside'])
                cells = {feet_cell(*p) for p in reach}
                cells = {c for c in cells if c[1] == s['fy'] and (c[0], c[2]) in s['cells']}
                self.assertGreater(len(cells), 20)
                lit = block_light(self.w, box=box)
                dark = sorted((lit.get(c, 0), c) for c in cells if lit.get(c, 0) < self.I.MIN_LIGHT)
                self.assertEqual(dark[:5], [], f'{len(dark)} dark places to stand')
                # closed: with the door cell blocked, nothing inside reaches the walk outside
                x, y, z = s['door']
                saved = [self.w.get(x, y + k, z) for k in (0, 1)]
                try:
                    for k in (0, 1):
                        self.w.put(x, y + k, z, 'stone')
                    blocked = self.Walker(self.w, box=box)
                    self.assertFalse(blocked.connected(s['inside'], s['outside']), 'a way in past the door')
                finally:
                    for k, bl in enumerate(saved):
                        self.w.remove(x, y + k, z)
                        if bl is not None:
                            self.w.blocks[(x, y + k, z)] = bl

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

    def test_aisles_the_loop_and_the_mall_walk_are_four_wide(self):
        free = self._free()
        sh = next(b for b in self.a['buildings'] if b['kind'] == 'stair house')
        o = sh['outside']
        reach = self._window_reach(free, (o[0], o[2] - 1), 4)
        for side, g in self.info['gates'].items():
            with self.subTest(gateway=side):
                self.assertIn((g['inside'][0], g['inside'][2]), reach, f'the aisle to the {side} gateway')
        cx, cz = self.a['cx'], self.a['cz']
        for what, r in (('loop', sum(self.B.LOOP) / 2), ('mall walk', sum(self.B.MALL_WALK) / 2)):
            for deg in range(0, 360, 5):
                c = (int(round(cx + r * math.cos(math.radians(deg)))),
                     int(round(cz + r * math.sin(math.radians(deg)))))
                with self.subTest(walk=what, angle=deg):
                    self.assertIn(c, reach)
        self.assertEqual(self.B.AISLE_HALF * 2 + 1, 5)
        self.assertGreaterEqual(self.B.LOOP[1] - self.B.LOOP[0], 4)
        self.assertGreaterEqual(self.B.MALL_WALK[1] - self.B.MALL_WALK[0], 4)
        self.assertEqual(self.B.MALL_WALK[1], self.B.MALL_FRONT)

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

    # ---- the gallery
    def test_the_gallery_is_reached_by_two_straight_flights(self):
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
        self.assertGreaterEqual(len(self.info['uppers']), 3)
        for s in self.info['uppers']:
            with self.subTest(upper_shop=s['trade'][0]):
                self.assertEqual(s['fy'], self.by)
                self.assertTrue(any(q in reach for q in self.wk.positions(s['outside'], True)))

    def test_headroom_on_the_gallery_and_under_the_deck(self):
        upper = self.it['levels'][self.by] - self.it['furniture'][self.by]
        for x, z in upper:
            for y in (self.by, self.by + 1):
                b = self.w.get(x, y, z)
                self.assertTrue(b is None or b.name in ('candle', 'item_frame'), (x, y, z, b and b.name))
        ground = self.it['levels'][self.fy]
        under = [c for c in self.info['balcony'] if c in ground]
        self.assertGreater(len(under), 100)                # the gateways' passages through the shop ring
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

    # ---- the export
    def test_the_pack_loads_into_the_city_without_clearing_the_ring(self):
        import tempfile
        import zipfile
        from blockrender import nbt
        R = _load('bazaar_render')
        cx, cz = self.a['cx'], self.a['cz']
        nr = self.a['tiers'][1][1]
        piece, void, disc, y0, y1 = R.bazaar_cells(self.w, self.a, self.b)
        with tempfile.TemporaryDirectory() as d:
            res = R.export_bazaar(self.w, self.a, self.b, prefix=os.path.join(d, 'lothras_bazaar'), quiet=True)
            tiles = res['bedrock_tiles']
            cells = {}
            for path, lo, size in tiles:
                root = nbt.read(path, little=True)
                sx, sy, sz = root['size']
                pal = [e['name'] for e in root['structure']['palette']['default']['block_palette']]
                for n, v in enumerate(root['structure']['block_indices'][0]):
                    p = (lo[0] + n // (sy * sz), lo[1] + (n // sz) % sy, lo[2] + n % sz)
                    cells[p] = 'void' if v < 0 else pal[v]
            with zipfile.ZipFile(os.path.join(d, 'lothras_bazaar_bedrock.mcpack')) as z:
                fn = {n: z.read(n).decode() for n in z.namelist() if n.endswith('.mcfunction')}
        xs, ys, zs = zip(*cells)
        self.assertEqual((min(ys), max(ys)), (y0, y1))
        for x in (min(xs), max(xs)):
            for z in (min(zs), max(zs)):
                for y in (y0, y1):
                    self.assertEqual(cells[(x, y, z)], 'void', (x, y, z))
        outside = [p for p in cells if (p[0], p[2]) not in disc]
        self.assertGreater(len(outside), 10000)
        self.assertEqual(sorted({cells[p] for p in outside}), ['void'])
        inside = [p for p in cells if (p[0], p[2]) in disc]
        self.assertEqual(len(inside), len(disc) * (y1 - y0 + 1))
        self.assertNotIn('void', {cells[p] for p in inside})
        empty = [p for p in inside if p not in piece.blocks]
        self.assertGreater(len(empty), 20000)
        self.assertEqual({cells[p] for p in empty}, {'minecraft:air'})
        self.assertNotEqual(cells[(cx + 20, y0, cz)], 'minecraft:air')             # the hall's floor
        loaded = res['loaded_tiles']
        self.assertEqual({t[0] for t in tiles} - {t[0] for t in loaded},
                         {t[0] for t in tiles if all(cells[p] == 'void' for p in cells
                                                     if all(t[1][i] <= p[i] < t[1][i] + t[2][i] for i in range(3)))})
        for kind, drop in (('normal', 0), ('flat', R.FLAT_DROP)):
            text = fn[f'functions/lothras_bazaar/{kind}/build.mcfunction']
            for path, (x, y, z), _ in loaded:
                sid = 'blockrender:' + os.path.splitext(os.path.basename(path))[0]
                self.assertIn(f'structure load {sid} {x} {y - drop} {z}', text)
            self.assertIn('block 0 -61 0 grass_block', text)
            self.assertIn(f'functions/lothras_bazaar/{kind}/prepare.mcfunction', fn)
        self.assertEqual(R.FLAT_DROP, 95)


if __name__ == '__main__':
    unittest.main()
