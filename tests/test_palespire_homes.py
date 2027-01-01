"""Palespire homes: the cottage, the family house, the townhouse and the
apartments (scenes/palespire/homes/*.mason.yaml) are furnished, walkable and lit.

Each home is compiled and checked with blockrender.walk and blockrender.light:

- from inside the front door a player reaches every floor (the townhouse's turret stair up to its lookout, the
  apartments' shared turret stair up to its lookout);
- every cell a player stands on inside has block light MIN_LIGHT or more (mob-safe, no dark corners);
- every home has beds, a kitchen (a smoker), storage (chests) and a hearth;
- every block is a Bedrock block (the user plays Bedrock);
- the apartments have three self-contained flats: from the shared front door a player reaches every one, and
  each has a bed, a kitchen, storage, a table and a hearth of its own;
- the comparison row (homes_street.py) stamps all four beside the tower hall.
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
    'apartments': ((2, 1, 12, 13), (7, 0, 2), (0, 5, 10, 15)),
}
# the apartments' flats: each one's walking level, and the inside box (x0, z0, x1, z1) they share storey by storey
FLATS = {'flat 1': 0, 'flat 2': 5, 'flat 3': 10}
FLAT_BOX = (2, 8, 12, 13)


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

    def test_each_flat_is_a_home_reached_from_the_shared_door(self):
        from blockrender.walk import Walker
        from blockrender.light import feet_cell
        w = self.worlds['apartments']
        x0, z0, x1, z1 = FLAT_BOX
        (_, _, _), (_, top, _) = w.bounds()
        wk = Walker(w, box=((2, 0, 1), (12, top, 13)))
        cells = {feet_cell(*p) for p in wk.reach(HOMES_CHECKED['apartments'][1])}
        for flat, y in FLATS.items():
            with self.subTest(flat=flat):
                inside = {c for c in cells if c[1] == y and x0 <= c[0] <= x1 and z0 <= c[2] <= z1}
                self.assertGreaterEqual(len(inside), 30, f'{flat}: too little of its floor reached from the door')
                names = {w.get(x, yy, z).name for x in range(x0 - 1, x1 + 1) for z in range(z0, z1 + 1)
                         for yy in (y, y + 1) if w.get(x, yy, z) is not None}
                self.assertTrue(any(n.endswith('_bed') for n in names), f'{flat}: no bed')
                for need in ('smoker', 'chest', 'spruce_slab', 'campfire'):     # kitchen, storage, table, hearth
                    self.assertIn(need, names, f'{flat}: no {need}')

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

    def test_the_row_stamps_all_four_by_the_tower_hall(self):
        if HOMES not in sys.path:
            sys.path.insert(0, HOMES)
        import homes_street as HS
        w, placed = HS.street()
        self.assertEqual(set(placed), {'hall', 'cottage', 'family', 'apartments', 'townhouse'})
        tops = {k: v[2] for k, v in placed.items()}
        self.assertLess(tops['hall'], tops['cottage'])
        self.assertLess(tops['cottage'], tops['family'])
        self.assertLess(tops['family'], tops['apartments'])
        self.assertLess(tops['apartments'], tops['townhouse'])
        spans = sorted((v[0], v[1]) for v in placed.values())
        for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
            self.assertGreater(b0, a1, 'neighbours overlap')


if __name__ == '__main__':
    unittest.main()
