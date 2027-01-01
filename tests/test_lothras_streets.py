"""Lothras's street life keeps the walks clear and lit.

The user: "The city walkways need more on them. Flowers, benches, street lamps, etc. it needs to feel more loved in and
busy", and, standing feedback, leave walking paths and light everything well. This builds the city
(scenes/lothras/lothras.py, whose last pass is scenes/lothras/streetkit.py) and checks, on every street floor:

- the lanes: no prop narrows a walk. Every cell a 2 x 2 or a 3 x 3 window of open floor covered before the street life
  is still covered after it (outside the props themselves), and no such walk is split (streetkit.lanes_kept);
- no prop stands on the promenade inside the parapet, a flight, gateway or bridge corridor, a door's approach or a lawn;
- every open street cell has block light streetkit.STREET_MIN_LIGHT or more, and the street lamps keep their rhythm;
- there is street life to see: benches, planters, stalls in clusters, fountains, flowers, banners;
- every block it places exists in Bedrock (the user plays Bedrock).

The routes, doors and lit enclosed walks are walked with the street life in place by tests/test_lothras_walkable.py.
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


class LothrasStreetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.city = _load('lothras')
        cls.K = _load('citykit')
        cls.S = _load('streetkit')
        M, t = cls.K.load_mountain()
        cls.w, cls.a, cls.towers = cls.city.build_city(M, t)
        cls.st = cls.a['street']
        cls.floors = cls.st['floors']

    def test_no_prop_narrows_a_walk(self):
        for f in self.floors:
            before = self.st['open_before'][f.fy]
            after = self.S.open_cells(self.w, f)
            for k in self.S.LANES:
                with self.subTest(floor=f.fy, width=k):
                    self.assertEqual(self.S.lanes_kept(before, after, k), [])

    def test_props_keep_off_the_walks(self):
        by_y = {f.fy: f for f in self.floors}
        for p in self.st['props']:
            if not p['cells'] or p['kind'] == 'lantern on the grass' or p['kind'] == 'lamp post' \
                    and p['cells'] <= by_y[p['fy']].lawn:
                continue
            with self.subTest(prop=p['kind'], at=p['at']):
                self.assertEqual(p['cells'] & by_y[p['fy']].keepout, set())

    def test_the_streets_are_lit(self):
        for f in self.floors:
            with self.subTest(floor=f.fy):
                dark = self.S.dark_cells(type('W', (), {'w': self.w})(), f)
                self.assertEqual(sorted(dark)[:5], [],
                                 f'{len(dark)} street cells under light {self.S.STREET_MIN_LIGHT}')

    def test_street_lamps_keep_a_rhythm(self):
        lamps = [p for p in self.st['props'] if p['kind'] == 'street lamp']
        rim = sum(2 * math.pi * r for f in self.floors for _, _, _, r, _, _ in f.discs)
        self.assertGreater(len(lamps), rim / (2 * self.S.RIM_LAMP_EVERY))

    def test_there_is_street_life(self):
        c = self.st['counts']
        for kind, least in (('bench facing the view', 8), ('planter', 20), ('stall', 4), ('fountain', 1),
                            ('banner', 20), ('barrels and crates', 10), ('door lantern', 10)):
            with self.subTest(kind=kind):
                self.assertGreaterEqual(c.get(kind, 0), least)
        flowers = sum(1 for b in self.w.blocks.values() if b.name in self.S.FLOWERS)
        self.assertGreater(flowers, 100)

    def test_street_blocks_are_bedrock_blocks(self):
        from blockrender import bedrock as BR
        from blockrender.states import Mapper, ENTITIES
        mapper = Mapper(self.w)
        bad, seen = set(), set()
        for pos in self.st['log']:
            b = self.w.get(*pos)
            if b is None or b.name in ENTITIES or (b.name, tuple(sorted(b.props.items()))) in seen:
                continue
            seen.add((b.name, tuple(sorted(b.props.items()))))
            state = mapper.state(pos)
            if state is None:
                bad.add((b.name, 'not a Minecraft block'))
                continue
            mid, props = state
            if BR.convert(mid, props).issue:
                bad.add((b.name, BR.convert(mid, props).issue))
        self.assertEqual(sorted(bad), [])


if __name__ == '__main__':
    unittest.main()
