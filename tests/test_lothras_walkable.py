"""Lothras is walkable: every route through the city can be crossed without jumping, 2 blocks wide.

The user, walking the city in game: "All the bridges I've looked at weren't walkable." This builds the
city on its mountain (scenes/lothras/lothras.py) and walks each route of scenes/lothras/routes.py
with blockrender.walk: the bridges, the joined districts, the stairs between the tiers of every
needle and the needle stairwells from their foot doors on the hillside to the crown floors. Each
route must be walkable by a player (rises of half a block or a stair, 2 blocks of headroom, no gaps)
on a path at least 2 blocks wide, and every route's ends must be reachable from the central
stairwell's top, so the city is one network.

Doors (USER: "none of the buildings have doors yet"): every building has a door the network reaches, onto a
floor inside with 2 blocks of headroom. Light (USER: "the staircase towers need lighting"): every place a
player stands in a stairwell, a foot corridor, a stair house or the hall round it has block light
city.MIN_LIGHT or more (blockrender.light). Corners (USER: "corners like this aren't navigable"): no flight
of stairs turns without a landing, and every turn of every spiral ramp is passed 2 wide. Lawns (USER: "more space like
that but not everywhere"): each lawn has grass and cherry trees, keeps door steps, flights, gateways and bridge corridors
paved, and all of them together cover under a tenth of the city's floors.
"""
import importlib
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


class LothrasWalkableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from blockrender.walk import Walker
        cls.Walker = Walker
        cls.city = _load('lothras')
        cls.K = _load('citykit')
        cls.R = _load('routes')
        M, cls.t = cls.K.load_mountain()
        cls.w, cls.a, cls.towers = cls.city.build_city(M, cls.t)
        cls.full = cls.K.copy(cls.t.world)                  # the stairwells start on the hillside
        cls.full.blocks.update(cls.w.blocks)
        cls.K.carve(cls.full, cls.w)
        cls.routes = cls.R.routes(cls.city, cls.t, cls.a, cls.towers)
        cls.needles = [('central', cls.a)] + [(name, ta) for name, (p, spec, ta) in cls.towers.items()]

    def _ends(self, wk, route, wide):
        s = wk.nearest(route.start, self.R.SNAP, wide=wide)
        e = wk.nearest(route.end, self.R.SNAP, wide=wide)
        self.assertIsNotNone(s, f'{route.name}: nowhere to stand near its start {route.start}')
        self.assertIsNotNone(e, f'{route.name}: nowhere to stand near its end {route.end}')
        return s, e

    def test_the_routes_cover_the_city(self):
        kinds = {r.name.split(':')[0] for r in self.routes}
        self.assertEqual(kinds, {'bridge', 'district', 'tier stair', 'stairwell'})
        self.assertEqual(sum(r.name.startswith('bridge') for r in self.routes), len(self.city.BRIDGES))
        tiers = len(self.city.TIERS) - 1 + sum(len(s['tiers']) - 1 for s in self.city.PEAK_NEEDLES.values())
        self.assertEqual(sum(r.name.startswith('tier stair') for r in self.routes), tiers)
        self.assertEqual(sum(r.name.startswith('stairwell') for r in self.routes), 1 + len(self.towers))

    def test_every_route_is_walkable(self):
        for route in self.routes:
            with self.subTest(route=route.name):
                wk = self.Walker(self.full, box=self.R.box(route))
                s, e = self._ends(wk, route, False)
                self.assertTrue(wk.connected(s, e), f'{route.name}: cannot be walked from {s} to {e} '
                                                    'without jumping')

    def test_every_route_is_two_wide(self):
        for route in self.routes:
            with self.subTest(route=route.name):
                wk = self.Walker(self.full, box=self.R.box(route))
                s, e = self._ends(wk, route, route.wide)
                self.assertTrue(wk.connected(s, e, wide=route.wide),
                                f'{route.name}: no clear path 2 blocks wide from {s} to {e}')

    def test_the_city_is_one_network(self):
        wk = self.Walker(self.w, box=((0, self.K.CITY_LOW_Y - 4, 0), (230, self.K.WORLD_TOP_Y, 230)))
        hub = next(r for r in self.routes if r.name.startswith('stairwell: central')).end
        reach = wk.reach(wk.nearest(hub, self.R.SNAP, wide=True), wide=True)
        for route in self.routes:
            for p in (route.start, route.end):
                if p[1] < self.K.CITY_LOW_Y:                # a foot door on the hillside
                    continue
                with self.subTest(route=route.name, point=p):
                    q = wk.nearest(p, self.R.SNAP, wide=True)
                    self.assertTrue(q and any(s in reach for s in wk.positions(q, True)),
                                    f'{route.name}: {p} cannot be reached 2 wide from the central stairwell')


    # ---- doors
    def test_every_building_has_a_door(self):
        buildings = [b for _, n in self.needles for b in n['buildings']]
        kinds = {b['kind'] for b in buildings}
        self.assertTrue({'house', 'market house', 'chapel', 'turret', 'market turret', 'keep', 'keep turret',
                         'small house', 'stair house'} <= kinds, kinds)
        missing = [(b['needle'], b['kind'], b['box'] or b['round']) for b in buildings if b['door'] is None]
        self.assertEqual(missing, [], 'buildings with no door')

    def test_every_door_is_reached_and_opens_onto_a_floor(self):
        wk = self.Walker(self.w, box=((0, self.K.CITY_LOW_Y - 4, 0), (230, self.K.WORLD_TOP_Y, 230)))
        hub = next(r for r in self.routes if r.name.startswith('stairwell: central')).end
        reach = wk.reach(wk.nearest(hub, self.R.SNAP))
        for name, n in self.needles:
            for b in n['buildings']:
                if b['door'] is None:
                    continue
                with self.subTest(building=f"{name} {b['kind']} {b['box'] or b['round']}"):
                    door = self.w.get(*b['door'])
                    self.assertIsNotNone(door)
                    self.assertTrue(door.name.endswith('_door'), door.name)
                    self.assertTrue(wk.can_stand(b['inside']), f"no floor with headroom inside at {b['inside']}")
                    self.assertTrue(any(p in reach for p in wk.positions(b['outside'])),
                                    f"the door's outside {b['outside']} is not reached from the network")
                    self.assertTrue(wk.connected(b['outside'], b['inside']), 'cannot walk in through the door')

    # ---- light
    def test_enclosed_walks_are_lit(self):
        from blockrender.light import block_light, feet_cell
        stairwells = {r.name.split(': ')[1].split(' needle')[0]: r for r in self.routes
                      if r.name.startswith('stairwell')}
        for name, n in self.needles:
            with self.subTest(needle=name):
                enc = n['enclosed']
                lo = tuple(min(c[i] for c in enc) - 2 for i in range(3))
                hi = tuple(max(c[i] for c in enc) + 3 for i in range(3))
                wk = self.Walker(self.full, box=(lo, hi))
                reach = wk.reach(wk.nearest(stairwells[name].start, self.R.SNAP))
                cells = {feet_cell(*p) for p in reach} & enc
                self.assertGreater(len(cells), 500)
                lit = block_light(self.full, box=(lo, hi))
                dark = sorted((lit.get(c, 0), c) for c in cells if lit.get(c, 0) < self.city.MIN_LIGHT)
                self.assertEqual(dark[:5], [], f'{len(dark)} dark places to stand (light, cell)')

    # ---- lawns (USER: "more space like that [the cherry garden] but not everywhere")
    def test_lawns_are_a_chosen_few_and_keep_the_walks_paved(self):
        lawns = [g for _, n in self.needles for g in n.get('greens', [])]
        self.assertEqual(sorted(g['name'] for g in lawns), sorted(g['name'] for g in self.city.GREENS))
        doors = {(b['outside'][0], b['outside'][2]) for _, n in self.needles for b in n['buildings'] if b['door']}
        floors = 0
        for _, n in self.needles:
            for fy, r, _ in n['tiers']:
                floors += len(self.K.disc(n['cx'], n['cz'], r))
        grass = 0
        for g in lawns:
            with self.subTest(lawn=g['name']):
                self.assertGreaterEqual(len(g['cells']), 30, 'too small to read as a lawn')
                self.assertGreaterEqual(len(g['trees']), self.city.GREEN_MIN_TREES, 'no cherry grove on it')
                self.assertEqual(doors & g['cells'], set(), "grass on a door's step")
                self.assertEqual(g['cells'] & self.towers_blocked(g), set(), 'grass on a flight, gateway or bridge')
                for x, z in g['cells']:
                    self.assertEqual(self.w.get(x, g['fy'] - 1, z).name, 'grass_block')
                grass += len(g['cells'])
        self.assertLess(grass, 0.1 * floors, 'lawns everywhere: the user asked for a few')

    def towers_blocked(self, g):
        return next(n for name, n in self.needles if g in n.get('greens', []))['blocked']

    # ---- corners
    def test_flights_turn_only_on_landings(self):
        from blockrender.walk import stair_turns
        self.assertEqual(stair_turns(self.full, names={self.city.STEP}), [])

    def test_every_turn_of_the_spiral_ramps_is_two_wide(self):
        # the ramp is the only way up the well (the walker climbs no ladder): every slab of every turn must lie
        # under a window 2 blocks square that the player reaches from the foot door at the slab's height
        stairwells = {r.name.split(': ')[1].split(' needle')[0]: r for r in self.routes
                      if r.name.startswith('stairwell')}
        for name, n in self.needles:
            with self.subTest(needle=name):
                st, cx, cz = n['stairs'], n['cx'], n['cz']
                (sx, _, sz) = stairwells[name].start
                box = ((min(cx - 6, sx - 2), st['door_y'] - 2, min(cz - 6, sz - 2)),
                       (max(cx + 6, sx + 2), n['fy'] + 4, max(cz + 6, sz + 2)))
                wk = self.Walker(self.full, box=box)
                reach = wk.reach(wk.nearest(stairwells[name].start, self.R.SNAP, wide=True), wide=True)
                covered = {(qx + i, qz + j, h) for qx, qz, h in reach for i in range(4) for j in range(4)}
                ramp = [(x, y, z, b) for (x, y, z), b in self.full.blocks.items() if b.name == self.city.RAMP
                        and box[0][0] <= x <= box[1][0] and box[0][2] <= z <= box[1][2]
                        and box[0][1] <= y <= box[1][1]]
                self.assertGreater(len(ramp), 100)
                missed = []
                for x, y, z, b in ramp:
                    h = 2 * y + (1 if b.get('half', 'bottom') == 'bottom' else 2)    # the slab's top
                    if not any((2 * x + i, 2 * z + j, hh) in covered for i in (0, 1) for j in (0, 1)
                               for hh in (h, h + 1)):      # the window rests on the slab, or half a step up beside it
                        missed.append((x, y, z))
                self.assertEqual(missed[:5], [], f'{len(missed)} ramp cells not passed 2 wide')


if __name__ == '__main__':
    unittest.main()
