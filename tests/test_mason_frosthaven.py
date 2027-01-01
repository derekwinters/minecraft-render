"""The Frosthaven style's buildings in Mason (scenes/frosthaven/*/*.mason.yaml): the
Norse words (`norse hall:`, `long fire:`, `palisade:`, `palisade gate:`,
`watchtower:`, `open water:`, `plank jetty:`, `longship:` and the yard's
`woodpile:`, `lantern pole:`, `drying rack:`, `spruce tree:`;
blockrender/mason/norse.py) with each file's `blocks:` lines, block for block
the designs the Python builders made before the switch (their block maps'
digests below, every block's name and state), and the village that stamps them.

    python -m pytest -q tests/test_mason_frosthaven.py
"""
import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text        # noqa: E402
from blockrender.mason.reading import MasonError                # noqa: E402
from blockrender.states import NOT_VANILLA                      # noqa: E402

FROSTHAVEN = os.path.join(ROOT, 'scenes', 'frosthaven')

# The Python builders' block maps (viking_kit.py and each module's place(), removed in the
# switch), with the yard's grass, in the Mason frame: x and z from the hall's front-left corner
# (the palisade's gate centre, the jetty's shoreline centre, the ring's centre), y from the
# footing course. (blocks, sha256 of the sorted (x, y, z, name, state)). Since then the woodpiles,
# firewood and chopping blocks are vanilla logs (spruce on their sides, an oak log here and there; an
# upright stripped oak log) in place of the library-only log pile and chopping block: those five files'
# digests are of that, every other block unchanged. The longhouse's digest is since of its
# feasting tables (two tables in line with the fire off both ends of its kerb, stools, props,
# a keg; the old 2-long slab tables gone), and the longhouse's and the jetty's of the dragon
# tongues in red nether brick stairs (red terracotta has no stairs). The ring's digest is since of
# its drawing out 62 to the east (`extended 62 east, corners rounded 12`) round the farmstead.
DESIGN = {
    'longhouse/longhouse': (2431, 'cd0341a2a28a067a6e0505c06da40e4711f4c9b9c44e73ff9765d9e95111d304'),
    'dwelling/dwelling': (1066, '2475936ef9b30b3956053c4fa45fa1848f81cd47ce16a52b403e42bcd03be39a'),
    'dwelling/dwelling_porch': (1106, '793fc14f0586c84aec2281b5e18a0e5f3d88586f3658673ad71a8151c50cb124'),
    'dwelling/dwelling_annex': (1201, '0390fd0692fc0dbcea1615c101dcd3cda981de6982b33ec5fff96d72476ed8fc'),
    'smithy/smithy': (633, '7f6b99d5f1191c58a2982c493a87d9fd258836b87119d79467aff2f6b9dd09c1'),
    'palisade/palisade': (1118, '01bc75bd0949a12302c65bd3dab684d56fff2ea704e533d3939eeea9d77bc973'),
    'jetty/jetty': (4238, '0a7033596e11742f71ff713020e876d767984235f01483ffbdc0d837ff8b82d2'),
    'palisade/palisade_ring': (15403, '53c659631121861fe7ee1c0fda0b7c3994e964f32dcfd330687e25ec8d18f170'),
}


def digest(b):
    """The Build's blocks from its words' corner -> (count, sha256)."""
    x0, z0 = b.box.x0, b.box.z0
    items = sorted(((x - x0, y, z - z0), blk.name, tuple(sorted((k, str(v)) for k, v in blk.props.items())))
                   for (x, y, z), blk in b.world.items())
    return len(items), hashlib.sha256(repr(items).encode()).hexdigest()


def path(stem):
    return os.path.join(FROSTHAVEN, stem + '.mason.yaml')


class BlockForBlock(unittest.TestCase):
    def test_every_file_is_the_design(self):
        for stem, want in DESIGN.items():
            with self.subTest(stem):
                self.assertEqual(digest(compile_file(path(stem))), want)


SMALL = '''theme: frosthaven
site: 16x14 blocks
buildings:
  - name: house
    at: {left: 2, front: 3}
    norse hall:
      long: 9
      wide: 7
      walls: 3
      gable doors: left
      inner posts: no
'''


class Words(unittest.TestCase):
    def build(self, text):
        return compile_text(text, os.path.join(FROSTHAVEN, 'scratch.mason.yaml'), FROSTHAVEN)

    def test_a_hall_stands_on_its_footing_course(self):
        b = self.build(SMALL)
        h = b.norse['halls'][0]
        self.assertEqual((h['x0'], h['x1'], h['z0']), (0, 8, 0))
        self.assertIn(b.world.get(2, 0, 3).name, ('cobblestone', 'mossy_cobblestone'))   # the footing at the corner
        self.assertEqual(b.world.get(0, -1, 0).name, 'grass_block')

    def test_the_frosthaven_theme_gives_the_builders_roles(self):
        from blockrender.mason import norse_kit as K
        self.build(SMALL)                                  # the compiler hands the builders the theme's roles
        self.assertEqual(K.P, K.ROLES)

    def test_a_swap_reaches_the_norse_blocks(self):
        b = self.build(SMALL.replace('theme: frosthaven', 'theme: frosthaven\nswap: cobblestone with stone bricks'))
        names = {blk.name for _, blk in b.world.items()}
        self.assertIn('stone_bricks', names)
        self.assertNotIn('cobblestone', names)

    def test_a_word_off_the_site_says_so(self):
        with self.assertRaises(MasonError):
            self.build(SMALL.replace('long: 9', 'long: 19'))

    def test_a_ring_palisade_has_its_gate_on_the_front_row(self):
        b = compile_file(path('palisade/palisade_ring'))
        cells = b.norse['palisade']['cells']
        self.assertEqual(b.norse['gate']['z'], min(z for x, z in cells if x == 0))
        self.assertEqual(b.norse['gate']['z'], -40)

    RING = '''theme: frosthaven
site: 40x24 blocks
buildings:
  - name: house
    at: {left: 11, front: 11}
    palisade: {ring: 21, centred at: 0 0, extended: 15, corners rounded: 4, gate gap: 4}
'''

    def test_a_ring_extended_east_is_a_closed_d(self):
        from blockrender.world import disc
        b = self.build(self.RING)
        cells = set(b.norse['palisade']['cells'])
        rows = [z for x, z in disc(21, 0, 0) if x == 0]
        self.assertEqual(max(x for x, z in cells), 25)                    # 10.5 + 15 past the centre
        self.assertEqual({z for x, z in cells if x == 15}, {min(rows), max(rows)})   # straight runs on the ring's rows
        self.assertEqual({x for x, z in cells if x < 0}, {x for x, z in disc(21, 0, 0) if x < 0})   # the west half
        self.assertNotIn((25, min(rows)), cells)                          # the far corners rounded
        from collections import deque                                     # closed: nothing inside leads out
        seen, todo = {(12, 0)}, deque([(12, 0)])
        while todo:
            x, z = todo.popleft()
            for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if n not in seen and n not in cells and -14 <= n[0] <= 28 and abs(n[1]) <= 14:
                    seen.add(n)
                    todo.append(n)
        self.assertNotIn((27, 0), seen)
        self.assertNotIn((0, -13), seen)

    def test_only_a_ring_is_extended(self):
        with self.assertRaises(MasonError):
            self.build(self.RING.replace('    palisade: {ring: 21, centred at: 0 0, extended: 15, corners rounded: 4, gate gap: 4}',
                                         '    palisade:\n      run: {from: -5, to: 5}\n      extended: 15'))
        with self.assertRaises(MasonError):
            self.build(self.RING.replace('corners rounded: 4', 'corners rounded: 11'))


class Village(unittest.TestCase):
    def test_the_village_stamps_the_modules(self):
        sys.path.insert(0, os.path.join(FROSTHAVEN, 'village'))
        import importlib
        v = importlib.import_module('village')
        self.assertEqual(len(v.world.blocks), 47883)   # 27659 before the longhouse's feasting tables, 27684 before the
        #                                                enchanting house, 28623 before the farmstead and the drawn-out palisade
        lh = v.info['lh']
        self.assertEqual((lh['x0'], lh['z0'], lh['x1']), (-14, -5, 14))
        # the western dwellings are mirrored: the door in the east gable
        self.assertEqual([d['door_gable_x'] == d['x1'] for d in v.info['dw']], [True, False, True, False])
        self.assertEqual(v.world.get(0, 0, v.info['zg']).name, 'dirt_path')

    # what a player walks through at feet and head height (an open trapdoor is a door's hood, an
    # item frame flat on a wall), and what the yard row can't be
    THROUGH = ('ladder', 'torch', 'wall_torch', 'candle', 'item_frame', 'poppy', 'dandelion', 'cornflower')

    def village(self):
        sys.path.insert(0, os.path.join(FROSTHAVEN, 'village'))
        import importlib
        return importlib.import_module('village')

    def through(self, b):
        return (b is None or b.name in self.THROUGH
                or b.name.endswith(('_door', '_fence_gate', '_carpet', '_pressure_plate'))   # a gate a player opens
                or b.name.endswith('_trapdoor') and str(b.props.get('open')).lower() == 'true')

    def reach(self, w, start, on=None):
        """The yard cells walkable from `start` (feet and head clear, ground under them; only
        ground blocks named in `on`, given)."""
        from collections import deque

        def ok(x, z):
            g = w.get(x, 0, z)
            if g is None or g.name == 'water' or on is not None and g.name not in on:
                return False
            return self.through(w.get(x, 1, z)) and self.through(w.get(x, 2, z))
        seen, todo = {start}, deque([start])
        while todo:
            x, z = todo.popleft()
            for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if n not in seen and -80 <= n[0] <= 120 and abs(n[1]) <= 80 and ok(*n):
                    seen.add(n)
                    todo.append(n)
        return seen

    def test_the_enchanting_house_stands_inside_the_palisade_in_nobodys_way(self):
        v = self.village()
        stamps = dict(v.STAMPS)                                 # the house and the ring are stamped once each
        house = stamps['enchanting_house.mason.yaml']
        cells = {(x, y, z) for (x, y, z), _ in house.world.items() if y >= 1}
        self.assertGreater(len(cells), 900)
        # every block is the house's as the village shows it: nothing laid over it afterwards
        for (x, y, z), blk in house.world.items():
            self.assertEqual(v.world.get(x, y, z).name, blk.name, (x, y, z))
        # nothing of any other module above the yard row in the house's own blocks or under its roof
        eh = v.info['eh']
        roof = (eh['xa'], eh['xb'], eh['z0'] + eh['porch']['zp'], 2 * eh['zc'] - eh['z0'] + eh['eave'])
        for name, st in v.STAMPS:
            if st is house:
                continue
            with self.subTest(name):
                above = {(x, y, z) for (x, y, z), _ in st.world.items() if y >= 1}
                self.assertFalse(above & cells)
                self.assertFalse([c for c in above if roof[0] <= c[0] <= roof[1] and roof[2] <= c[2] <= roof[3]])
        # inside the ring: the ring's logs (or its gate) further out every way from each of its columns
        logs = {(x, z) for (x, y, z), b in stamps['palisade_ring.mason.yaml'].world.items() if y >= 1}
        for x, z in {(x, z) for x, _, z in cells}:
            self.assertTrue(any(lx > x and lz == z for lx, lz in logs), (x, z))
            self.assertTrue(any(lx < x and lz == z for lx, lz in logs), (x, z))
            self.assertTrue(any(lz > z and lx == x for lx, lz in logs), (x, z))
            self.assertTrue(any(lz < z and lx == x for lx, lz in logs), (x, z))
        self.assertLess(max(x * x + z * z for x, _, z in cells), 37 ** 2)   # well clear of the fighting walk

    def test_every_door_is_reachable_from_the_gate(self):
        v = self.village()
        w, zg = v.world, v.info['zg']
        seen = self.reach(w, (0, zg - 3))                        # on the beach path outside the gate
        doors = {(x, z) for (x, y, z), b in w.items() if y == 1 and b.name.endswith('_door')}
        self.assertGreaterEqual(len(doors), 10)
        self.assertEqual(sorted(doors - seen), [])
        # on the paths alone: from the gate to the longhouse door, each dwelling's door, the smithy,
        # and on up the axis to the enchanting house's porch, edged in gravel behind the hall
        paths = self.reach(w, (0, zg), on=('dirt_path',))
        lh, eh = v.info['lh'], v.info['eh']
        self.assertTrue((v.info['door'][0], lh['z0'] - lh['eave'] - 3) in paths)   # at the foot of the hall's porch
        for d in v.info['dw']:
            east = d['door_gable_x'] == d['x1']
            out = 1 if east else -1                              # the path comes to the door, or its porch's step
            self.assertTrue(any((d['door_gable_x'] + k * out, d['zc']) in paths for k in range(1, 5)), d['x0'])
        sm = v.info['sm']                                        # to the smithy's gravel apron
        self.assertTrue(any((sm['x0'] - k, sm['zc']) in paths for k in range(1, 6)))
        porch = (eh['door_x'], eh['z0'] + eh['porch']['zp'] - 1)
        self.assertTrue(porch in paths, porch)
        self.assertEqual(w.get(eh['door_x'], 1, eh['z0']).name, 'spruce_door')
        for z in range(lh['zc'] + 12, porch[1] + 1):
            self.assertEqual((w.get(eh['door_x'] - 2, 0, z).name, w.get(eh['door_x'] + 2, 0, z).name),
                             ('gravel', 'gravel'), z)

    def closed(self):
        """(the village, the cells inside its palisade with the gate shut), checking the
        palisade is closed but for its gate."""
        v = self.village()
        ring = dict(v.STAMPS)['palisade_ring.mason.yaml']
        logs = {(x, z) for (x, y, z), b in ring.world.items() if y == 2 and b.name.endswith('_log')}
        zg = v.info['zg']

        def flood(start, shut):
            from collections import deque
            seen, todo = {start}, deque([start])
            while todo:
                x, z = todo.popleft()
                for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    if n not in seen and -46 <= n[0] <= 106 and abs(n[1]) <= 46 and n not in logs | shut:
                        seen.add(n)
                        todo.append(n)
            return seen
        gate = {(x, zg) for x in range(-4, 5)}
        inside = flood((0, 0), gate)                             # the gate shut: nothing leads out
        self.assertNotIn((-44, 0), inside)
        self.assertIn((-44, 0), flood((0, 0), set()))            # open, it does
        self.assertTrue({(80, 0), (101, 20), (101, -20), (80, 38), (80, -39)} <= inside)
        self.assertEqual(max(x for x, z in logs), 102)           # the east wall
        return v, inside

    def test_the_drawn_out_palisade_is_closed_but_for_its_gate(self):
        self.closed()

    def test_the_farm_granary_and_pens_stand_inside_the_palisade_in_nobodys_way(self):
        v, inside = self.closed()
        stamps = dict(v.STAMPS)
        walk = dict(v.STAMPS)['palisade_ring.mason.yaml'].build.norse['palisade']['walk']
        for name in ('farm.mason.yaml', 'granary.mason.yaml', 'animal_pens.mason.yaml'):
            st = stamps[name]
            with self.subTest(name):
                cells = {(x, y, z) for (x, y, z), _ in st.world.items() if y >= 1}
                self.assertGreater(len(cells), 500)
                cols = {(x, z) for x, _, z in cells}
                self.assertEqual(sorted(cols - inside), [])       # inside the wall
                self.assertFalse(cols & set(walk))                # and off its fighting walk
                for (x, y, z), blk in st.world.items():           # nothing laid over it afterwards
                    self.assertEqual(v.world.get(x, y, z).name, blk.name, (x, y, z))
                for other, st2 in v.STAMPS:                       # nor over anything else
                    if st2 is not st:
                        self.assertFalse({c for c, _ in st2.world.items() if c[1] >= 1} & cells, other)

    def test_the_farmstead_doors_and_gates_are_on_the_paths(self):
        v = self.village()
        w, zg = v.world, v.info['zg']
        paths = self.reach(w, (0, zg), on=('dirt_path', 'spruce_planks'))   # the paths and the porches' floors
        near = lambda x, z: any((x + dx, z + dz) in paths for dx in range(-3, 4) for dz in range(-3, 4)
                                if abs(dx) + abs(dz) <= 3)      # noqa: E731
        stamps = dict(v.STAMPS)
        for name in ('farm.mason.yaml', 'granary.mason.yaml', 'animal_pens.mason.yaml'):
            st = stamps[name]
            ways = [(x, z) for (x, y, z), b in st.world.items()     # its doors, and the farm's field gate
                    if y == 1 and (b.name.endswith('_door') or name == 'farm.mason.yaml' and b.name.endswith('_gate'))]
            self.assertTrue(ways, name)
            for x, z in ways:
                self.assertTrue(near(x, z), (name, x, z))
        pens = stamps['animal_pens.mason.yaml']                   # the pens' entrance path, off the lane
        self.assertTrue(tuple(int(c // 1) for c in pens.point(4.5, 0, -19.5))[::2] in paths)
        g = stamps['granary.mason.yaml']                          # the raised granary's door, up its steps
        door = tuple(int(c // 1) for c in g.point(0.5, 3.5, 3.5))
        self.assertEqual(w.get(*door).name, 'spruce_door')
        foot = tuple(int(c // 1) for c in g.point(-2.5, 0.5, 3.5))
        self.assertEqual(w.get(*foot).name, 'spruce_stairs')
        self.assertTrue(near(foot[0], foot[2]), foot)

    def test_every_frosthaven_block_is_vanilla(self):
        sys.path.insert(0, os.path.join(FROSTHAVEN, 'village'))
        import importlib
        v = importlib.import_module('village')
        names = {blk.name for _, blk in v.world.items()}
        for stem in DESIGN:
            names |= {blk.name for _, blk in compile_file(path(stem)).world.items()}
        self.assertFalse(names & {'log_pile', 'chopping_block', 'red_terracotta_stairs'})
        self.assertFalse(names & NOT_VANILLA)


if __name__ == '__main__':
    unittest.main()


class MiningOutpost(unittest.TestCase):
    """The mining outpost (mining_outpost/mining_outpost.mason.yaml): a ladder
    runs the shaft's full depth from the house floor to the gallery, which
    opens off the shaft's foot; rails run from the shaft head out of the open
    gable."""

    def setUp(self):
        self.b = compile_file(path('mining_outpost/mining_outpost'))
        self.at = (self.b.box.x0, self.b.box.z0)

    def get(self, x, y, z):
        return self.b.world.get(x + self.at[0], y, z + self.at[1])

    def test_a_ladder_runs_down_the_shaft_to_the_gallery(self):
        for y in range(-12, 1):
            with self.subTest(y=y):
                self.assertEqual(self.get(10, y, 5).name, 'ladder')
                self.assertIsNone(self.get(11, y, 5))                 # the shaft open beside it
                self.assertIsNotNone(self.get(10, y, 6))           # the wall behind it
        self.assertIn(self.get(10, -13, 5).name, ('stone', 'andesite'))   # the gallery floor
        for x in range(4, 10):
            self.assertIsNone(self.get(x, -11, 4))                 # the gallery's open length

    def test_rails_run_from_the_shaft_head_out_of_the_open_gable(self):
        for x in range(0, 9):
            with self.subTest(x=x):
                self.assertIn(self.get(x, 1, 4).name, ('rail', 'minecart', 'chest_minecart'))
        self.assertEqual(self.get(9, 1, 4).name, 'spruce_fence')    # the rail round the opening

    def test_a_compact_hall_not_a_longhouse(self):
        h = self.b.norse['halls'][0]
        self.assertEqual(h['x1'] - h['x0'] + 1, 14)


class EnchantingHouse(unittest.TestCase):
    """The enchanting house (enchanting_house/enchanting_house.mason.yaml): the
    table's bookshelves count by the game's rule to the full 15 (level 30),
    and the lantern over it is open from the hall floor to its roof."""

    TABLE = (6, 0, 4)

    def setUp(self):
        self.b = compile_file(path('enchanting_house/enchanting_house'))
        self.at = (self.b.box.x0, self.b.box.z0)

    def get(self, x, y, z):
        return self.b.world.get(x + self.at[0], y, z + self.at[1])

    def test_fifteen_bookshelves_count_by_the_vanilla_rule(self):
        # Minecraft (EnchantingTableBlock.BOOKSHELF_OFFSETS): every cell 2 out on the 5 x 5 ring,
        # at the table's row and the one over it; a bookshelf there counts when the block half-way
        # back to the table (the offset halved toward zero) lets power through (air here).
        tx, ty, tz = self.TABLE
        self.assertEqual(self.get(tx, ty, tz).name, 'enchanting_table')
        counted = 0
        for dy in (0, 1):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if max(abs(dx), abs(dz)) != 2:
                        continue
                    s = self.get(tx + dx, ty + dy, tz + dz)
                    if s is not None and s.name == 'bookshelf' \
                            and self.get(tx + int(dx / 2), ty + dy, tz + int(dz / 2)) is None:
                        counted += 1
        self.assertEqual(counted, 15)
        self.assertIsNone(self.get(tx, ty, tz - 2))                    # the ring's open cell, toward the door
        self.assertEqual(self.get(tx, 1, tz - 4).name, 'spruce_door')  # the door in line with it

    def test_the_lantern_is_open_over_the_table(self):
        tx, _, tz = self.TABLE
        for y in range(1, 14):
            with self.subTest(y=y):
                self.assertIsNone(self.get(tx - 1, y, tz))             # beside the chain, clear to the lantern roof
        self.assertEqual(self.get(tx, 15, tz).name, 'spruce_planks')   # the lantern's ridge

    def test_every_block_is_vanilla(self):
        self.assertFalse({blk.name for _, blk in self.b.world.items()} & NOT_VANILLA)


class RaisedHall(unittest.TestCase):
    """`raised N on stilts` (norse_kit.on_stilts): the whole hall lifted N rows, a stilt on a
    pad under every corner and wall post, the props carried down to the yard."""

    def build(self, text):
        return compile_text(text, os.path.join(FROSTHAVEN, 'scratch.mason.yaml'), FROSTHAVEN)

    def test_the_hall_stands_on_stilts(self):
        flat = self.build(SMALL)
        b = self.build(SMALL.replace('      inner posts: no', '      inner posts: no\n      raised: 3'))
        self.assertEqual(b.norse['halls'][0]['raised'], 3)
        # every block of the hall on the ground is there 3 rows up (but the props' pads, carried down)
        for (x, y, z), blk in flat.world.items():
            if y >= 0 or y == -1 and blk.name == 'spruce_planks':
                self.assertEqual(b.world.get(x, y + 3, z).name, blk.name, (x, y, z))
        # a stilt under each corner: dark oak up to the floor (row 2) on a cobble pad in the grass row
        for x, z in ((2, 3), (10, 3), (2, 9), (10, 9)):
            self.assertIn((x - 2, z - 3), b.norse['halls'][0]['stilts'])
            self.assertEqual(b.world.get(x, -1, z).name, 'cobblestone')
            for y in (0, 1):
                self.assertEqual(b.world.get(x, y, z).name, 'dark_oak_log', (x, y, z))
        self.assertIsNone(b.world.get(6, 0, 6))                   # open under the floor

    def test_a_raised_hall_has_no_porch(self):
        with self.assertRaises(MasonError):
            self.build(SMALL.replace('      gable doors: left', '      side door: 4\n      porch: yes\n      raised: 3'))


class Granary(unittest.TestCase):
    """The granary (granary/granary.mason.yaml): raised 3 on stilts, its door reached by steps,
    a clear aisle 3 wide from the door to the far gable, lit under the floor."""

    def setUp(self):
        self.b = compile_file(path('granary/granary'))
        self.at = (self.b.box.x0, self.b.box.z0)

    def get(self, x, y, z):
        return self.b.world.get(x + self.at[0], y, z + self.at[1])

    def test_the_granary_is_raised_with_steps_to_its_door(self):
        self.assertEqual(self.b.norse['halls'][0]['raised'], 3)
        self.assertEqual(self.get(0, 3, 3).name, 'spruce_door')       # the left gable door on the floor's row
        self.assertEqual(self.get(-1, 2, 3).name, 'spruce_planks')    # the landing, level with the floor
        self.assertEqual(self.get(-2, 1, 3).name, 'spruce_stairs')
        self.assertEqual(self.get(-3, 0, 3).name, 'spruce_stairs')

    def test_the_aisle_is_clear_from_the_door_to_the_far_gable(self):
        for x in range(1, 10):
            for z in ((2, 3, 4) if x < 9 else (3,)):              # the seed chests either side at the far end
                for y in (3, 4):
                    self.assertIsNone(self.get(x, y, z), (x, y, z))

    def test_the_store_house_has_its_hearth_under_the_louvre(self):
        self.assertEqual(self.get(24, 0, 4).name, 'campfire')
        self.assertIsNone(self.get(24, 1, 4))

    def test_every_block_is_vanilla(self):
        self.assertFalse({blk.name for _, blk in self.b.world.items()} & NOT_VANILLA)


class Farm(unittest.TestCase):
    """The farm (farm/farm.mason.yaml): every bed's farmland within 4 of water, every crop within
    6 blocks (light 9 or more, so it grows at night) of a lantern, the paths clear."""

    def setUp(self):
        self.b = compile_file(path('farm/farm'))

    def cells(self, name, y):
        return [(x, z) for (x, yy, z), blk in self.b.world.items() if yy == y and blk.name == name]

    def test_every_farmland_is_watered(self):
        water = self.cells('water', -1)
        farmland = self.cells('farmland', -1)
        self.assertEqual(len(farmland), 4 * 72 - 4 - 1)   # four 9 x 9 beds less their channels, the lantern posts, the scarecrow
        for x, z in farmland:
            self.assertTrue(any(abs(x - wx) <= 4 and abs(z - wz) <= 4 for wx, wz in water), (x, z))

    def test_every_crop_is_lit_at_night(self):
        lights = [(x, y, z) for (x, y, z), blk in self.b.world.items() if blk.name == 'lantern']
        crops = [(x, y, z) for (x, y, z), blk in self.b.world.items()
                 if blk.name in ('wheat', 'carrots', 'potatoes', 'beetroots')]
        self.assertEqual(len(crops), 4 * 72 - 4 - 1)
        for x, y, z in crops:                 # light falls 1 a block, counted along x, y and z: 15 - 6 = 9
            self.assertTrue(any(abs(x - lx) + abs(y - ly) + abs(z - lz) <= 6 for lx, ly, lz in lights), (x, y, z))

    def test_a_farmer_can_live_in_the_barn(self):
        # one bed with headroom, the composter (the job site) inside the barn, the floor between them clear
        x0, z0 = self.b.box.x0, self.b.box.z0
        get = lambda x, y, z: self.b.world.get(x + x0, y, z + z0)      # noqa: E731
        self.assertEqual([get(7, 0, z).props.get('part') for z in (4, 5)], ['foot', 'head'])
        self.assertTrue(all(get(7, 0, z).name.endswith('_bed') for z in (4, 5)))
        for z in (4, 5):
            for y in (1, 2):
                self.assertIsNone(get(7, y, z), (7, y, z))
        self.assertEqual(get(2, 0, 1).name, 'composter')
        for x in range(3, 8):                                           # the floor's middle row, door to bed
            for y in (0, 1):
                self.assertIsNone(get(x, y, 3), (x, y, 3))

    def test_every_block_is_vanilla(self):
        self.assertFalse({blk.name for _, blk in self.b.world.items()} & NOT_VANILLA)


class AnimalPens(unittest.TestCase):
    """The animal pens (animal_pens/animal_pens.mason.yaml): each pen's ring is
    closed (fences, gates, the lean-to's wall), nothing an animal could jump on
    stands by a fence inside it, each gate onto the path opens into a 3 x 3
    airlock before the pen's own gate, the path runs clear from the entrance to
    the byre door, and every cell an animal or a player walks on is lit."""

    PENS = {'sheep': ((-11, -3), (-15, -5)), 'pigs': ((11, 17), (-13, -5))}      # inside x, z (inclusive)
    AIRLOCKS = {'sheep': ((-1, 1), (-10, -8), (2, -2)), 'pigs': ((7, 9), (-10, -8), (6, 10))}  # cells, gates' x
    PATH = ((3, 5), (-20, -1))
    PASSABLE = {'pig', 'sheep', 'white_carpet'}

    def setUp(self):
        self.b = compile_file(path('animal_pens/animal_pens'))
        self.at = (self.b.box.x0, self.b.box.z0)

    def get(self, x, y, z):
        return self.b.world.get(x + self.at[0], y, z + self.at[1])

    def open_(self, x, z):
        s = self.get(x, 0, z)
        return s is None or s.name in self.PASSABLE

    @staticmethod
    def cells(xs, zs):
        return {(x, z) for x in range(xs[0], xs[1] + 1) for z in range(zs[0], zs[1] + 1)}

    def reach(self, start):
        seen, todo = {start}, [start]
        while todo:
            x, z = todo.pop()
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q not in seen and self.open_(*q) and len(seen) < 5000:
                    seen.add(q)
                    todo.append(q)
        return seen

    def test_each_pen_is_closed_by_its_ring(self):
        for name, (xs, zs) in self.PENS.items():
            with self.subTest(pen=name):
                inside = self.cells(xs, zs)
                got = self.reach((xs[0] + 3, zs[0] + 3))
                self.assertLessEqual(got, inside)
                self.assertGreater(len(got), 40)                  # room for a handful of animals

    def test_nothing_to_jump_on_by_a_fence_inside_a_pen(self):
        for name, (xs, zs) in self.PENS.items():
            for x, z in self.cells(xs, zs) | self.cells(*self.AIRLOCKS[name][:2]):
                s = self.get(x, 0, z)
                if s is None or s.name in self.PASSABLE:
                    continue
                for qx, qz in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    n = self.get(qx, 0, qz)
                    with self.subTest(pen=name, at=(x, z), by=(qx, qz)):
                        self.assertFalse(n is not None and 'fence' in n.name and self.get(qx, 1, qz) is None
                                         and self.get(x, 1, z) is None, f'{s.name} by a fence')

    def test_every_gate_onto_the_path_opens_into_an_airlock(self):
        for name, (xs, zs, gates) in self.AIRLOCKS.items():
            with self.subTest(pen=name):
                for gx in gates:
                    self.assertEqual(self.get(gx, 0, -9).name, 'spruce_fence_gate')
                cells = self.cells(xs, zs)
                self.assertTrue(all(self.open_(*c) for c in cells))
                self.assertEqual(self.reach((xs[0] + 1, zs[0] + 1)), cells)   # closed: only its gates lead out

    def test_the_path_runs_clear_from_the_entrance_to_the_byre_door(self):
        for x, z in self.cells(*self.PATH):
            with self.subTest(at=(x, z)):
                self.assertTrue(self.open_(x, z))
                head = self.get(x, 1, z)                          # under the byre's eave: its door hood, frames
                self.assertTrue(head is None or z == -1 and head.name in ('item_frame', 'dark_oak_trapdoor'))
                self.assertEqual(self.get(x, -1, z).name, 'dirt_path')
        self.assertEqual(self.get(4, 0, 0).name, 'spruce_door')

    def test_every_walked_cell_is_lit(self):
        # block light: 15 at each lantern, one less a step through anything not opaque
        from blockrender.palette import material
        world = self.b.world
        light, todo = {}, []
        for (x, y, z), s in world.items():
            if s.name == 'lantern':
                light[(x, y, z)] = 15
                todo.append((x, y, z))
        while todo:
            nxt = []
            for p in todo:
                v = light[p] - 1
                if v <= 0:
                    continue
                x, y, z = p
                for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                    s = world.get(*q)
                    if (s is None or not material(s.name).opaque) and light.get(q, 0) < v:
                        light[q] = v
                        nxt.append(q)
            todo = nxt
        walked = set(self.cells(*self.PATH))
        for name, (xs, zs) in self.PENS.items():
            walked |= self.cells(xs, zs) | self.cells(*self.AIRLOCKS[name][:2])
        low = min(light.get((x + self.at[0], 0, z + self.at[1]), 0) for x, z in walked if self.open_(x, z))
        self.assertGreaterEqual(low, 7)          # Bedrock and Java spawn hostiles only at block light 0

    def test_every_block_is_vanilla(self):
        self.assertFalse({blk.name for _, blk in self.b.world.items()} & NOT_VANILLA)


class RaisedHall(unittest.TestCase):
    """`raised N on stilts` (norse_kit.on_stilts): the whole hall lifted N rows, a stilt on a
    pad under every corner and wall post, the props carried down to the yard."""

    def build(self, text):
        return compile_text(text, os.path.join(FROSTHAVEN, 'scratch.mason.yaml'), FROSTHAVEN)

    def test_the_hall_stands_on_stilts(self):
        flat = self.build(SMALL)
        b = self.build(SMALL.replace('      inner posts: no', '      inner posts: no\n      raised: 3'))
        self.assertEqual(b.norse['halls'][0]['raised'], 3)
        # every block of the hall on the ground is there 3 rows up (but the props' pads, carried down)
        for (x, y, z), blk in flat.world.items():
            if y >= 0 or y == -1 and blk.name == 'spruce_planks':
                self.assertEqual(b.world.get(x, y + 3, z).name, blk.name, (x, y, z))
        # a stilt under each corner: dark oak up to the floor (row 2) on a cobble pad in the grass row
        for x, z in ((2, 3), (10, 3), (2, 9), (10, 9)):
            self.assertIn((x - 2, z - 3), b.norse['halls'][0]['stilts'])
            self.assertEqual(b.world.get(x, -1, z).name, 'cobblestone')
            for y in (0, 1):
                self.assertEqual(b.world.get(x, y, z).name, 'dark_oak_log', (x, y, z))
        self.assertIsNone(b.world.get(6, 0, 6))                   # open under the floor

    def test_a_raised_hall_has_no_porch(self):
        with self.assertRaises(MasonError):
            self.build(SMALL.replace('      gable doors: left', '      side door: 4\n      porch: yes\n      raised: 3'))


class Granary(unittest.TestCase):
    """The granary (granary/granary.mason.yaml): raised 3 on stilts, its door reached by steps,
    a clear aisle 3 wide from the door to the far gable, lit under the floor."""

    def setUp(self):
        self.b = compile_file(path('granary/granary'))
        self.at = (self.b.box.x0, self.b.box.z0)

    def get(self, x, y, z):
        return self.b.world.get(x + self.at[0], y, z + self.at[1])

    def test_the_granary_is_raised_with_steps_to_its_door(self):
        self.assertEqual(self.b.norse['halls'][0]['raised'], 3)
        self.assertEqual(self.get(0, 3, 3).name, 'spruce_door')       # the left gable door on the floor's row
        self.assertEqual(self.get(-1, 2, 3).name, 'spruce_planks')    # the landing, level with the floor
        self.assertEqual(self.get(-2, 1, 3).name, 'spruce_stairs')
        self.assertEqual(self.get(-3, 0, 3).name, 'spruce_stairs')

    def test_the_aisle_is_clear_from_the_door_to_the_far_gable(self):
        for x in range(1, 10):
            for z in ((2, 3, 4) if x < 9 else (3,)):              # the seed chests either side at the far end
                for y in (3, 4):
                    self.assertIsNone(self.get(x, y, z), (x, y, z))

    def test_the_store_house_has_its_hearth_under_the_louvre(self):
        self.assertEqual(self.get(24, 0, 4).name, 'campfire')
        self.assertIsNone(self.get(24, 1, 4))

    def test_every_block_is_vanilla(self):
        self.assertFalse({blk.name for _, blk in self.b.world.items()} & NOT_VANILLA)


class Farm(unittest.TestCase):
    """The farm (farm/farm.mason.yaml): every bed's farmland within 4 of water, every crop within
    6 blocks (light 9 or more, so it grows at night) of a lantern, the paths clear."""

    def setUp(self):
        self.b = compile_file(path('farm/farm'))

    def cells(self, name, y):
        return [(x, z) for (x, yy, z), blk in self.b.world.items() if yy == y and blk.name == name]

    def test_every_farmland_is_watered(self):
        water = self.cells('water', -1)
        farmland = self.cells('farmland', -1)
        self.assertEqual(len(farmland), 4 * 72 - 4 - 1)   # four 9 x 9 beds less their channels, the lantern posts, the scarecrow
        for x, z in farmland:
            self.assertTrue(any(abs(x - wx) <= 4 and abs(z - wz) <= 4 for wx, wz in water), (x, z))

    def test_every_crop_is_lit_at_night(self):
        lights = [(x, y, z) for (x, y, z), blk in self.b.world.items() if blk.name == 'lantern']
        crops = [(x, y, z) for (x, y, z), blk in self.b.world.items()
                 if blk.name in ('wheat', 'carrots', 'potatoes', 'beetroots')]
        self.assertEqual(len(crops), 4 * 72 - 4 - 1)
        for x, y, z in crops:                 # light falls 1 a block, counted along x, y and z: 15 - 6 = 9
            self.assertTrue(any(abs(x - lx) + abs(y - ly) + abs(z - lz) <= 6 for lx, ly, lz in lights), (x, y, z))

    def test_a_farmer_can_live_in_the_barn(self):
        # one bed with headroom, the composter (the job site) inside the barn, the floor between them clear
        x0, z0 = self.b.box.x0, self.b.box.z0
        get = lambda x, y, z: self.b.world.get(x + x0, y, z + z0)      # noqa: E731
        self.assertEqual([get(7, 0, z).props.get('part') for z in (4, 5)], ['foot', 'head'])
        self.assertTrue(all(get(7, 0, z).name.endswith('_bed') for z in (4, 5)))
        for z in (4, 5):
            for y in (1, 2):
                self.assertIsNone(get(7, y, z), (7, y, z))
        self.assertEqual(get(2, 0, 1).name, 'composter')
        for x in range(3, 8):                                           # the floor's middle row, door to bed
            for y in (0, 1):
                self.assertIsNone(get(x, y, 3), (x, y, 3))

    def test_every_block_is_vanilla(self):
        self.assertFalse({blk.name for _, blk in self.b.world.items()} & NOT_VANILLA)
