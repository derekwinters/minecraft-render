"""Lothras is walkable: every route through the city can be crossed without jumping, 2 blocks wide.

The user, walking the city in game: "All the bridges I've looked at weren't walkable." This builds the
city on its mountain (scenes/lothras/lothras.py) and walks each route of scenes/lothras/routes.py
with blockrender.walk: the bridges, the joined districts, the stairs between the tiers of every
needle and the needle stairwells from their foot doors on the hillside to the crown floors. Each
route must be walkable by a player (rises of half a block or a stair, 2 blocks of headroom, no gaps)
on a path at least 2 blocks wide, and every route's ends must be reachable from the central
stairwell's top, so the city is one network.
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


if __name__ == '__main__':
    unittest.main()
