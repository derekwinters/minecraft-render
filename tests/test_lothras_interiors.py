"""Lothras's interiors: every building is furnished with room to walk, and lit.

The user: "I want to add interiors to all the buildings [...] Make sure everything has good lighting [...] and make
sure to leave walking paths through the areas. Sometimes you have put too many things close together with no room
to walk." This builds the city (scenes/lothras/lothras.py, which furnishes every building with
scenes/lothras/lothras_interiors.py, lothras_arcanum.py, lothras_armory.py and lothras_chapel.py) and checks each interior with blockrender.walk and
blockrender.light:

- every building but the stair houses has an interior;
- every cell of its floors a player can stand on is reached from the door (no closed-off pockets), and so is
  every room;
- every use face (the cell in front of a bed, chest, furnace, enchanting table, brewing stand, weapon rack...) is
  reached on a walk 2 blocks wide with 2 blocks of headroom (1 wide only in the one-cell lookouts and wayshrines
  and the turret stores);
- every cell a player stands on inside has block light lothras_interiors.MIN_LIGHT or more;
- no floor is overfilled (at most lothras_interiors.MAX_FILL of it carries furniture);
- the enchanting table gets the most powerful enchantments (15 or more bookshelves at the 1-block gap, the gap
  clear); every weapon section of the armory has item frames showing it; the archery range is at least 16 long;
- every block of every interior is a Bedrock block (the user plays Bedrock), or an entity placed by hand.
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


class LothrasInteriorsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from blockrender.walk import Walker
        cls.Walker = Walker
        cls.city = _load('lothras')
        cls.K = _load('citykit')
        cls.I = _load('lothras_interiors')
        cls.armory = _load('lothras_armory')
        M, t = cls.K.load_mountain()
        cls.w, cls.a, cls.towers = cls.city.build_city(M, t)
        cls.idx = cls.I.Index(cls.w)
        cls.needles = [('central', cls.a)] + [(name, ta) for name, (p, spec, ta) in cls.towers.items()]
        cls.interiors = [(name, b) for name, n in cls.needles for b in n['buildings'] if 'interior' in b]
        cls._walk = {}

    @staticmethod
    def _tag(name, b):
        return f"{name} {b['kind']} {b['box'] or b['round']}"

    def _walked(self, b):
        """(Walker, narrow reach, wide reach, local world) for an interior, cached."""
        key = id(b)
        if key not in self._walk:
            it = b['interior']
            local = self.idx.world(it['box'], 15)
            wk = self.Walker(local, box=it['box'])
            reach = wk.reach(it['start'])
            wide = wk.reach(it['start'], wide=True) if it['wide'] else set()
            self._walk[key] = (wk, reach, wide, local)
        return self._walk[key]

    def test_every_building_has_an_interior(self):
        missing = [self._tag(name, b) for name, n in self.needles for b in n['buildings']
                   if b['kind'] != 'stair house' and 'interior' not in b]
        self.assertEqual(missing, [])
        kinds = {b['interior']['kind'] for _, b in self.interiors}
        self.assertTrue({'dwelling', 'shop', 'arcanum', 'armory', 'lounge', 'chapel', 'keep', 'guard room',
                         'turret', 'wayshrine'} <= kinds, kinds)

    def test_every_floor_cell_and_room_is_reached_from_the_door(self):
        for name, b in self.interiors:
            it = b['interior']
            with self.subTest(building=self._tag(name, b)):
                wk, reach, _, _ = self._walked(b)
                self.assertTrue(wk.can_stand(it['start']), f"nowhere to stand inside the door at {it['start']}")
                missed = []
                for fy, cells in it['levels'].items():
                    for x, z in cells:
                        p = (x, fy, z)
                        pos = wk.positions(p)
                        if pos and not any(q in reach for q in pos):
                            missed.append(p)
                self.assertEqual(missed[:5], [], f'{len(missed)} floor cells not reached from the door')
                for room, p in it['rooms'].items():
                    self.assertTrue(any(q in reach for q in wk.positions(p)), f'{room} at {p} not reached')

    def test_every_use_face_is_reached_two_wide(self):
        for name, b in self.interiors:
            it = b['interior']
            with self.subTest(building=self._tag(name, b)):
                wk, reach, wide, _ = self._walked(b)
                self.assertTrue(it['uses'] or it['kind'] in ('turret', 'wayshrine'), 'no furniture to use')
                bad = []
                for what, p in it['uses']:
                    if it['wide']:
                        ok = any(q in wide for q in wk.positions(p, True))
                    else:
                        ok = any(q in reach for q in wk.positions(p))
                    if not ok:
                        bad.append((what, p))
                self.assertEqual(bad, [], 'use faces not reached ' + ('2 wide' if it['wide'] else '1 wide'))

    def test_every_interior_is_lit(self):
        from blockrender.light import block_light, feet_cell
        for name, b in self.interiors:
            it = b['interior']
            with self.subTest(building=self._tag(name, b)):
                wk, reach, _, local = self._walked(b)
                cells = {feet_cell(*p) for p in reach}
                cells = {c for c in cells if c[1] in it['levels'] and (c[0], c[2]) in it['levels'][c[1]]}
                self.assertTrue(cells)
                lit = block_light(local, box=it['box'])
                dark = sorted((lit.get(c, 0), c) for c in cells if lit.get(c, 0) < self.I.MIN_LIGHT)
                self.assertEqual(dark[:5], [], f'{len(dark)} dark places to stand of {len(cells)}')

    def test_no_floor_is_overfilled(self):
        for name, b in self.interiors:
            it = b['interior']
            with self.subTest(building=self._tag(name, b)):
                for fy, cells in it['levels'].items():
                    used = len(it['furniture'].get(fy, set()) & cells)
                    self.assertLessEqual(used, self.I.MAX_FILL * len(cells) + 1,
                                         f'floor y {fy}: {used} of {len(cells)} cells carry furniture')

    def test_the_enchanting_table_gets_full_power(self):
        arc = next(b for _, b in self.interiors if b['kind'] == 'arcanum')
        x0, z0, x1, z1 = arc['box']
        fy = arc['fy']
        tables = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                  if (b := self.w.get(x, fy, z)) is not None and b.name == 'enchanting_table']
        self.assertEqual(len(tables), 1)
        tx, tz = tables[0]
        shelves = 0
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) == 1:            # the gap: air at the table's level and one up
                    for y in (fy, fy + 1):
                        self.assertIsNone(self.w.get(tx + dx, y, tz + dz), (tx + dx, y, tz + dz))
                if max(abs(dx), abs(dz)) == 2:
                    for y in (fy, fy + 1):
                        b = self.w.get(tx + dx, y, tz + dz)
                        shelves += b is not None and b.name == 'bookshelf'
        self.assertGreaterEqual(shelves, 15)

    def test_every_weapon_section_has_item_frames(self):
        arm = next(b for _, b in self.interiors if b['kind'] == 'armory')
        cx, cz, r = arm['round']
        frames = {b.get('item') for (x, y, z), b in self.w.blocks.items()
                  if b.name == 'item_frame' and abs(x - cx) <= r and abs(z - cz) <= r and arm['fy'] <= y < arm['fy'] + 4}
        for weapon in self.armory.SECTIONS + ('chestplate',):
            self.assertIn(weapon, frames)

    def test_the_archery_range_is_long_enough(self):
        arm = next(b for _, b in self.interiors if b['kind'] == 'armory')
        cx, cz, r = arm['round']
        fy = arm['fy']
        targets = [(x, z) for (x, y, z), b in self.w.blocks.items()
                   if b.name == 'target' and y == fy and abs(x - cx) <= r and abs(z - cz) <= r]
        self.assertGreaterEqual(len(targets), 3)
        line = [(x, z) for (x, y, z), b in self.w.blocks.items()
                if b.name == 'red_carpet' and y == fy and abs(x - cx) <= r and abs(z - cz) <= r]
        self.assertTrue(line)
        self.assertGreaterEqual(min(abs(tx - lx) for tx, tz in targets for lx, lz in line if lz == tz), 15)

    def test_interior_blocks_are_bedrock_blocks(self):
        from blockrender import bedrock as BR
        from blockrender.states import Mapper, ENTITIES
        bad = set()
        mapper = Mapper(self.w)
        seen = set()
        for _, b in self.interiors:
            (x0, y0, z0), (x1, y1, z1) = b['interior']['box']
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    for z in range(z0, z1 + 1):
                        bl = self.w.get(x, y, z)
                        if bl is None or bl.name in ENTITIES or bl.name in seen:
                            continue
                        seen.add(bl.name)
                        mid, props = mapper.state((x, y, z))
                        c = BR.convert(mid, props)
                        if c.issue:
                            bad.add((bl.name, c.issue))
        self.assertEqual(sorted(bad), [])


if __name__ == '__main__':
    unittest.main()
