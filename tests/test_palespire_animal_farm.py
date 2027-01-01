"""Palespire animal farm (scenes/palespire/animal_farm/animal_farm.mason.yaml): the pens and stalls hold
their animals, the byre is lit and reached, and every block is a Bedrock block.

- each pen's fence ring is closed: walking from inside it over open cells (air or an animal) never leaves
  the ring's inside, and its gate stands in the fence on the path side;
- each pen holds the animals it is named for;
- each stall in the byre is closed the same way (its fence and gate, the wall, the hay rack and trough);
- no ground-floor window of the byre is an open hole a cow could step out of (iron bars fill them);
- from the barn doors a player reaches the aisle and the ladder's foot; the ladder runs unbroken up the
  back wall to the hay loft, whose floor is walked from its top; every cell a player stands
  on in the byre is lit to MIN_LIGHT or more;
- every block is a Bedrock block (the user plays Bedrock).
Places are in the site's frame: the barn's plus 10 and 20 (the file's `at:`).
"""
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FARM = os.path.join(ROOT, 'scenes', 'palespire', 'animal_farm', 'animal_farm.mason.yaml')

MIN_LIGHT = 8
# pen: (ring x0, z0, x1, z1, the gate (x, z), the animal it holds, how many)
PENS = {
    'cows': (1, 1, 12, 9, (12, 5), 'cow', 4),
    'pigs': (18, 1, 29, 9, (18, 5), 'pig', 4),
    'sheep': (1, 9, 12, 17, (12, 13), 'sheep', 4),
    'chickens': (18, 9, 29, 17, (18, 13), 'chicken', 6),
}
# stall: (inside x0, z0, x1, z1, its gate (x, z))
STALLS = {
    'left front': (11, 21, 12, 23, (13, 22)),
    'left back': (11, 25, 12, 27, (13, 26)),
    'right front': (18, 21, 19, 23, (17, 22)),
    'right back': (18, 25, 19, 27, (17, 26)),
}
BARN = (10, 20, 20, 28)          # the barn's walls, x0, z0, x1, z1
DOOR_IN = (14, 0, 21)            # the aisle just inside the barn doors
LOFT_Y = 5                       # the loft's walking level (its floor y 4)
LADDER = (14, 27)                # the ladder up the back wall at the aisle's end


class PalespireAnimalFarmTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from blockrender.mason import compile_file
        from blockrender.states import ENTITIES
        cls.w = compile_file(FARM).world
        cls.entities = ENTITIES

    def name(self, x, y, z):
        b = self.w.get(x, y, z)
        return b.name if b else None

    def open_cell(self, x, z):
        n = self.name(x, 0, z)
        return n is None or n in self.entities

    def flood(self, start, x0, z0, x1, z1, margin=3):
        """Every open cell at y 0 reached from start, not looking further than margin outside the box."""
        seen, todo = {start}, [start]
        while todo:
            x, z = todo.pop()
            for nx, nz in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if (nx, nz) in seen or not (x0 - margin <= nx <= x1 + margin and z0 - margin <= nz <= z1 + margin):
                    continue
                if self.open_cell(nx, nz):
                    seen.add((nx, nz))
                    todo.append((nx, nz))
        return seen

    def test_pens_are_closed_with_a_gate_onto_the_path(self):
        for pen, (x0, z0, x1, z1, gate, _, _) in PENS.items():
            with self.subTest(pen=pen):
                self.assertEqual(self.name(gate[0], 0, gate[1]), 'spruce_fence_gate')
                start = next((x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1) if self.open_cell(x, z))
                out = sorted(c for c in self.flood(start, x0, z0, x1, z1)
                             if not (x0 < c[0] < x1 and z0 < c[1] < z1))
                self.assertEqual(out, [], f'{pen}: the pen leaks')

    def test_each_pen_holds_its_animals(self):
        for pen, (x0, z0, x1, z1, _, animal, count) in PENS.items():
            with self.subTest(pen=pen):
                got = [self.name(x, 0, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)]
                self.assertGreaterEqual(sum(n is not None and n.endswith(animal) for n in got), count)
                strays = {n for n in got if n in self.entities and not n.endswith(animal)}
                self.assertEqual(strays, set(), f'{pen}: other animals in it')

    def test_stalls_are_closed(self):
        for stall, (x0, z0, x1, z1, gate) in STALLS.items():
            with self.subTest(stall=stall):
                self.assertEqual(self.name(gate[0], 0, gate[1]), 'spruce_fence_gate')
                start = next((x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if self.open_cell(x, z))
                out = sorted(c for c in self.flood(start, x0, z0, x1, z1, margin=2)
                             if not (x0 <= c[0] <= x1 and z0 <= c[1] <= z1))
                self.assertEqual(out, [], f'{stall}: the stall leaks')

    def test_no_open_window_in_the_byre(self):
        x0, z0, x1, z1 = BARN
        walls = [(x0, z) for z in range(z0 + 1, z1)] + [(x1, z) for z in range(z0 + 1, z1)] + \
                [(x, z1) for x in range(x0 + 1, x1)]
        holes = sorted((x, y, z) for x, z in walls for y in range(0, 4) if self.name(x, y, z) is None)
        self.assertEqual(holes, [])

    def test_byre_and_loft_reached_and_lit(self):
        from blockrender.walk import Walker
        from blockrender.light import feet_cell, block_light
        x0, z0, x1, z1 = BARN
        box = ((x0 + 1, 0, z0 + 1), (x1 - 1, 8, z1 - 1))
        wk = Walker(self.w, box=box)
        self.assertTrue(wk.can_stand(DOOR_IN))
        cells = {feet_cell(*p) for p in wk.reach(DOOR_IN)}
        self.assertIn(0, {c[1] for c in cells})
        # the walker doesn't climb ladders: check the ladder itself, then walk the loft from its top
        lx, lz = LADDER
        self.assertIn((lx, 0, lz), cells, 'the ladder foot is not reached from the doors')
        for y in range(0, LOFT_Y + 1):
            self.assertEqual(self.name(lx, y, lz), 'ladder', f'no ladder at y {y}')
            self.assertIsNotNone(self.w.get(lx, y, lz + 1), f'nothing holds the ladder at y {y}')
        loft = {feet_cell(*p) for p in wk.reach((lx, LOFT_Y, lz - 1))}
        self.assertGreaterEqual(len({c for c in loft if c[1] == LOFT_Y}), 15, 'too little of the loft reached')
        lit = block_light(self.w, box=box)
        dark = sorted(c for c in cells | loft if c[2] > z0 and lit.get(c, 0) < MIN_LIGHT)   # not the doorways
        self.assertEqual(dark, [], f'byre and loft cells darker than {MIN_LIGHT}')

    def test_blocks_are_bedrock_blocks(self):
        from blockrender import bedrock as BR
        from blockrender.states import Mapper
        mapper = Mapper(self.w)
        seen, bad = set(), set()
        for pos, bl in self.w.items():
            if bl.name in self.entities or bl.name in seen:
                continue
            seen.add(bl.name)
            mid, props = mapper.state(pos)
            c = BR.convert(mid, props)
            if c.issue:
                bad.add((bl.name, c.issue))
        self.assertEqual(sorted(bad), [])


if __name__ == '__main__':
    unittest.main()
