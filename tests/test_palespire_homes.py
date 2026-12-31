"""Palespire homes: the cottage, the family house and the townhouse
(scenes/palespire/homes/*.mason.yaml) are furnished, walkable and lit.

Each home is compiled and checked with blockrender.walk and blockrender.light:

- from inside the front door a player reaches every floor (the townhouse's turret stair up to its lookout);
- every cell a player stands on inside has block light MIN_LIGHT or more (mob-safe, no dark corners);
- every home has beds, a kitchen (a smoker), storage (chests) and a hearth;
- every block is a Bedrock block (the user plays Bedrock);
- the comparison row (homes_street.py) stamps all three beside the tower hall.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HOMES = os.path.join(ROOT, 'scenes', 'palespire', 'homes')

MIN_LIGHT = 8
# name: (inside box x0, z0, x1, z1 (the house and any turret), a cell just inside the front door, feet levels)
HOMES_CHECKED = {
    'cottage': ((4, 4, 10, 10), (7, 0, 4), (0, 5)),
    'family_house': ((3, 4, 12, 10), (7, 0, 4), (0, 5)),
    'townhouse': ((2, 3, 14, 11), (5, 0, 3), (0, 5, 10, 15, 20)),
}


class PalespireHomesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from blockrender.mason import compile_file
        cls.worlds = {n: compile_file(os.path.join(HOMES, f'{n}.mason.yaml')).world for n in HOMES_CHECKED}

    def _walk(self, name):
        from blockrender.walk import Walker
        from blockrender.light import feet_cell
        w = self.worlds[name]
        (x0, z0, x1, z1), start, _ = HOMES_CHECKED[name]
        (_, _, _), (_, top, _) = w.bounds()
        box = ((x0, 0, z0), (x1, top, z1))
        wk = Walker(w, box=box)
        self.assertTrue(wk.can_stand(start), f'{name}: no room to stand inside the door at {start}')
        reach = wk.reach(start)
        cells = {c for c in (feet_cell(*p) for p in reach) if x0 <= c[0] <= x1 and z0 <= c[2] <= z1}
        return w, box, cells

    def test_every_floor_is_reached_from_the_door(self):
        for name, (_, _, levels) in HOMES_CHECKED.items():
            with self.subTest(home=name):
                _, _, cells = self._walk(name)
                reached = {c[1] for c in cells}
                for y in levels:
                    self.assertIn(y, reached, f'{name}: feet level {y} not reached from the door')

    def test_every_walking_cell_is_lit(self):
        from blockrender.light import block_light
        for name in HOMES_CHECKED:
            with self.subTest(home=name):
                w, box, cells = self._walk(name)
                lit = block_light(w, box=box)
                dark = sorted(c for c in cells if lit.get(c, 0) < MIN_LIGHT)
                self.assertEqual(dark, [], f'{name}: cells darker than {MIN_LIGHT}')

    def test_every_home_is_furnished(self):
        for name, w in self.worlds.items():
            with self.subTest(home=name):
                names = {b.name for _, b in w.items()}
                self.assertTrue(any(n.endswith('_bed') for n in names), f'{name}: no bed')
                self.assertIn('smoker', names, f'{name}: no kitchen')
                self.assertIn('chest', names, f'{name}: no storage')
                self.assertIn('campfire', names, f'{name}: no hearth')

    def test_blocks_are_bedrock_blocks(self):
        from blockrender import bedrock as BR
        from blockrender.states import Mapper, ENTITIES
        for name, w in self.worlds.items():
            with self.subTest(home=name):
                mapper = Mapper(w)
                seen, bad = set(), set()
                for pos, bl in w.items():
                    if bl.name in ENTITIES or bl.name in seen:
                        continue
                    seen.add(bl.name)
                    mid, props = mapper.state(pos)
                    c = BR.convert(mid, props)
                    if c.issue:
                        bad.add((bl.name, c.issue))
                self.assertEqual(sorted(bad), [])

    def test_the_row_stamps_all_three_by_the_tower_hall(self):
        if HOMES not in sys.path:
            sys.path.insert(0, HOMES)
        import homes_street as HS
        w, placed = HS.street()
        self.assertEqual(set(placed), {'hall', 'cottage', 'family', 'townhouse'})
        tops = {k: v[2] for k, v in placed.items()}
        self.assertLess(tops['hall'], tops['cottage'])
        self.assertLess(tops['cottage'], tops['family'])
        self.assertLess(tops['family'], tops['townhouse'])
        spans = sorted((v[0], v[1]) for v in placed.values())
        for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
            self.assertGreater(b0, a1, 'neighbours overlap')


if __name__ == '__main__':
    unittest.main()
