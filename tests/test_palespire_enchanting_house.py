"""Palespire enchanting house (scenes/palespire/enchanting_house/enchanting_house.mason.yaml): the enchanting
table has all 15 bookshelves, and the house is walkable, lit and Bedrock-safe.

- exactly one enchanting table, with 15 bookshelves that count by the vanilla rule: 2 out from the table on
  the 5 x 5 ring, on the table's row or the one above, with air in the cell half-way back (the offset halved,
  rounded toward zero), so the table reaches level 30;
- from inside the front door a player reaches the work floor, the library, the chamber (the table's ring
  included) and the roof deck up the turret's newel stair;
- every cell a player stands on inside, and on the roof deck, has block light MIN_LIGHT or more;
- the work floor has an anvil and a grindstone, the library a lectern and a brewing stand;
- every block is a Bedrock block.
"""
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILE = os.path.join(ROOT, 'scenes', 'palespire', 'enchanting_house', 'enchanting_house.mason.yaml')

MIN_LIGHT = 8
INSIDE = (2, 3, 16, 11)           # x0, z0, x1, z1: the house and its turret
DOOR = (6, 0, 4)                  # a cell just inside the front door
FEET = {'work floor': 0, 'library': 5, 'chamber': 10, 'roof deck': 20}


class PalespireEnchantingHouseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from blockrender.mason import compile_file
        cls.w = compile_file(FILE).world

    def _reach(self):
        from blockrender.walk import Walker
        from blockrender.light import feet_cell
        x0, z0, x1, z1 = INSIDE
        (_, _, _), (_, top, _) = self.w.bounds()
        box = ((x0 - 1, 0, z0 - 1), (x1, top, z1))
        wk = Walker(self.w, box=box)
        self.assertTrue(wk.can_stand(DOOR), f'no room to stand inside the door at {DOOR}')
        cells = {feet_cell(*p) for p in wk.reach(DOOR)}
        return box, {c for c in cells if x0 <= c[0] <= x1 and z0 <= c[2] <= z1}

    def test_the_table_has_fifteen_working_bookshelves(self):
        tables = [p for p, b in self.w.items() if b.name == 'enchanting_table']
        self.assertEqual(len(tables), 1)
        tx, ty, tz = tables[0]
        good, blocked = 0, []
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) != 2:
                    continue
                for dy in (0, 1):
                    b = self.w.get(tx + dx, ty + dy, tz + dz)
                    if b is None or b.name != 'bookshelf':
                        continue
                    mid = self.w.get(tx + int(dx / 2), ty + dy, tz + int(dz / 2))
                    if mid is None:
                        good += 1
                    else:
                        blocked.append(((dx, dy, dz), mid.name))
        self.assertEqual(blocked, [])
        self.assertEqual(good, 15)

    def test_every_floor_and_the_ring_are_reached_from_the_door(self):
        _, cells = self._reach()
        levels = {c[1] for c in cells}
        for name, y in FEET.items():
            with self.subTest(floor=name):
                self.assertIn(y, levels, f'{name} (feet y {y}) not reached from the door')
        tx, ty, tz = next(p for p, b in self.w.items() if b.name == 'enchanting_table')
        beside = {(tx + dx, ty, tz + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - {(tx, ty, tz)}
        self.assertTrue(beside & cells, 'no cell beside the table is reached')

    def test_every_walking_cell_is_lit(self):
        from blockrender.light import block_light
        box, cells = self._reach()
        lit = block_light(self.w, box=box)
        dark = sorted(c for c in cells if lit.get(c, 0) < MIN_LIGHT)
        self.assertEqual(dark, [], f'cells darker than {MIN_LIGHT}')

    def test_the_work_floor_and_library_are_fitted(self):
        names = {b.name for _, b in self.w.items()}
        for need in ('anvil', 'grindstone', 'smithing_table', 'chest', 'lectern', 'brewing_stand', 'bookshelf'):
            self.assertIn(need, names)

    def test_blocks_are_bedrock_blocks(self):
        from blockrender import bedrock as BR
        from blockrender.states import Mapper, ENTITIES
        mapper = Mapper(self.w)
        seen, bad = set(), set()
        for pos, bl in self.w.items():
            if bl.name in ENTITIES or bl.name in seen:
                continue
            seen.add(bl.name)
            mid, props = mapper.state(pos)
            c = BR.convert(mid, props)
            if c.issue:
                bad.add((bl.name, c.issue))
        self.assertEqual(sorted(bad), [])


if __name__ == '__main__':
    unittest.main()
