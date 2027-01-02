"""Greymantle standard chunk vault: the rule checks and the approved counts.

The vault is Mason now (standard_vault.mason.yaml and its variants, the
`chunk vault` words of blockrender/mason/chunk_vault.py). Every core option
builds with no rule problems (at most 36 double chests, the golem house
model's 4 bays of 9; 2 clear rows over every tread, solid under every tread,
every column reachable from the door, no vault cell touching the stair or
landing); the counts are the approved ones (corner 30, in 2 36, in 4 /
middle / deep 33); every chest column can be the copper column: its copper
chest takes the column's foot inside the iron door, with the chests and
the golem, its hopper column comes down the wall directly behind it (ring
or core wall) and feeds the chest's back, and its golem-sorted bay (its
nearest 10 double chests) is the one in the README; a vault line naming no
copper column gets none; the older wall slots still fit where a line lists
them; the example feed stays within the line limit; the farmhouse example
fits with its own stair and its one copper column, D1.

    python -m pytest scenes/greymantle/vault/test_vault.py -q
"""
import os
import sys
import unittest
from collections import Counter, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file                 # noqa: E402
from blockrender.mason import chunk_vault as CV            # noqa: E402
from blockrender.mason.variant import compile_variant      # noqa: E402

COUNTS = {   # USER (approved): double chests, golems_needed at 9 a golem (the layout check); the variant file
    'corner': (30, 4, 'corner'), 'out 1': (30, 4, 'out1'), 'in 2': (36, 4, 'in2'),
    'in 4': (33, 4, 'in4'), 'middle': (33, 4, 'mid'), 'deep straight': (33, 4, 'deep_straight'),
    'deep u': (33, 4, 'deep_u'),
}
MAX_PER_GOLEM = 9        # MODEL: at most 9 double chests per copper chest / golem
CHECK_LIMIT = 10         # RESEARCH: after 10 misses a golem wanders, then tries other chests
REACH_UP, REACH_DOWN = 1, 2   # RESEARCH: chests at most 1 above / 2 below its block
FEED_MAX = 20            # ESTIMATE: practical hoppers per feed line
BAYS = {                 # README: each copper column's golem bay, its 10 nearest double chests in the lower
    'A1': 'A1 1 + C2 2 + A2 2 + C1 2 + A3 2 + D1 1',   # two rows (hoppers behind its first cell; a vault
    'A2': 'A2 1 + A1 2 + A3 2 + C2 2 + B1 2 + D2 1',   # starts 2 high, the third row a later expansion)
    'A3': 'A3 1 + A2 2 + B1 2 + A1 2 + B2 2 + C2 1',
    'B1': 'B1 1 + A3 2 + B2 2 + A2 2 + B3 2 + A1 1',
    'B2': 'B2 1 + B1 2 + B3 2 + A3 2 + D2 2 + A2 1',
    'B3': 'B3 1 + B2 2 + B1 2 + D2 2 + A3 2 + D1 1',
    'C1': 'C1 1 + D1 2 + C2 2 + D2 2 + A1 2 + A2 1',
    'C2': 'C2 1 + C1 2 + A1 2 + D1 2 + A2 2 + D2 1',
    'D1': 'D1 1 + C1 2 + D2 2 + C2 2 + A1 2 + A2 1',
    'D2': 'D2 1 + D1 2 + C1 2 + A2 2 + B2 2 + B3 1',
}


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def flood(start, walk):
    seen, dq = {start}, deque([start])
    while dq:
        q = dq.popleft()
        for v in CV.INTO.values():
            n = add(q, v)
            if n in walk and n not in seen:
                seen.add(n)
                dq.append(n)
    return seen


def check(w, info, solid=(), headroom=CV.HEADROOM, golems=4):
    """The standard's rule checks on a built vault -> its problems (none passes)."""
    probs = []
    c = info['core']
    if info['golems_needed'] > golems:
        probs.append(f"{info['double']} double chests need {info['golems_needed']} golems")
    for (x, y, z) in info['treads']:
        for yy in range(y + 1, y + headroom + 1):
            if (x, yy, z) in w.blocks:
                probs.append(f'tread {(x, y, z)} blocked at y {yy}')
        for yy in range(CV.B, y):
            if (x, yy, z) not in w.blocks:
                probs.append(f'hole under tread {(x, y, z)}')
    treads = {(x, z) for x, z, _, _ in c['treads']}
    for q in c['public'] | treads:                    # golems stay behind the door
        for v in CV.INTO.values():
            if add(q, v) in info['room']:
                probs.append(f'vault cell {add(q, v)} touches the stair / landing at {q}')
    for a in c['arches']:
        if not (CV._is_ring(*a) and any(add(a, v) in c['public'] for v in CV.INTO.values())):
            probs.append(f'arch {a} does not join the landing to a hall')
    walk = info['main'] | info['strip']
    seen = flood(c['door_landing'], walk)
    if c['door_landing'] not in walk:
        probs.append(f"door landing {c['door_landing']} not walkable")
    for cl in info['columns']:
        v = CV.INTO[cl['face']]
        if not any(add(q, v) in seen for q in cl['cells']):
            probs.append(f"column {cl['cells']} not reachable from the door")
    wall_cells = info['pillar_set'] | set(c['walls']) | set(solid)
    for n, s in info['coppers'].items():
        if s.get('column'):
            probs += column_problems(w, info, n, s, seen)
            continue
        if s['at'] not in wall_cells:
            probs.append(f"copper chest {n} {s['at']} not in a wall line")
        if s['golem'] not in seen:
            probs.append(f"copper chest {n}: golem cell {s['golem']} not reachable")
        if not (s['golem_y'] - REACH_DOWN <= s['y'] <= s['golem_y'] + REACH_UP):
            probs.append(f"copper chest {n} out of its golem's vertical reach")
        col = s['col']
        for a, b in zip(col, col[1:]):
            if sum(abs(i - j) for i, j in zip(a, b)) != 1:
                probs.append(f'copper chest {n}: hopper chain gap {a} -> {b}')
        if any(w.blocks.get(p) is None or w.blocks[p].name != 'hopper' for p in col):
            probs.append(f'copper chest {n}: hopper chain broken')
        last = col[-1]
        if (last[0], last[1] - 1, last[2]) != (s['at'][0], s['y'], s['at'][1]):
            probs.append(f'copper chest {n}: chain does not end on the chest')
        if len(col) > FEED_MAX:
            probs.append(f'copper chest {n}: {len(col)} hoppers > {FEED_MAX}')
    for p, b in w.blocks.items():
        if b.name in ('hopper', 'copper_chest') and p[1] < CV.CEIL[0] and (p[0], p[2]) in info['main']:
            probs.append(f'free-standing {b.name} at {p}')
    return probs


def column_problems(w, info, n, s, seen):
    """A copper column's checks: its double copper chest at the column's
    foot, reached by its golem from the iron door's vault side; its hopper
    column in the wall directly behind (the ring or a core wall), unbroken,
    the last hopper at the chest's row pointing into its back."""
    probs = []
    c = info['core']
    walls = set(c['walls']) | {q for q in ((x, z) for x in range(1, 15) for z in range(1, 15)) if CV._is_ring(*q)}
    if [w.blocks[(x, CV.LOW, z)].name for x, z in s['cells']] != ['copper_chest'] * 2:
        probs.append(f'copper column {n}: no double copper chest at its foot')
    v = CV.INTO[s['face']]
    if s['back'] != (s['at'][0] - v[0], s['at'][1] - v[1]) or s['back'] not in walls:
        probs.append(f"copper column {n}: its hoppers are not in the wall behind it at {s['back']}")
    if s['golem'] not in seen or s['golem'] not in info['room']:
        probs.append(f"copper column {n}: its golem {s['golem']} is not inside the iron door")
    col = s['col']
    for a, b in zip(col, col[1:]):
        if sum(abs(i - j) for i, j in zip(a, b)) != 1:
            probs.append(f'copper column {n}: hopper chain gap {a} -> {b}')
    if any(w.blocks.get(p) is None or w.blocks[p].name != 'hopper' for p in col):
        probs.append(f'copper column {n}: hopper chain broken')
    last = col[-1]
    if (last[0], last[2]) != s['back'] or last[1] != CV.LOW or w.blocks[last].props.get('facing') != s['face']:
        probs.append(f'copper column {n}: the last hopper does not feed the chest from behind')
    if len(col) > FEED_MAX:
        probs.append(f'copper column {n}: {len(col)} hoppers > {FEED_MAX}')
    return probs


def column(name, cell=1, **more):
    return CV.vault(coppers=(CV.Copper(column=(name[0], int(name[1:]), cell)),), **more)


def index(columns):
    """Each column's number along its bay, from 1."""
    seen = Counter()
    out = []
    for c in columns:
        seen[c['bay']] += 1
        out.append(seen[c['bay']])
    return out


def mason(name):
    path = os.path.join(HERE, name)
    return compile_variant(path) if name.endswith('.variant.toml') else compile_file(path)


class TestCores(unittest.TestCase):
    def test_counts_and_rules(self):
        self.assertEqual(set(COUNTS), set(CV.CORES))
        for k, (dc, golems, _) in COUNTS.items():
            with self.subTest(core=k):
                w, info = CV.vault(slots=(), core=k)
                self.assertEqual(check(w, info, CV.CORES[k]()[3]), [])
                self.assertEqual((info['double'], info['golems_needed']), (dc, golems))

    def test_each_core_variant_builds_its_core(self):
        for k, (dc, _, f) in COUNTS.items():
            with self.subTest(core=k):
                m = mason(f'standard_vault_core_{f}.variant.toml').vault_plot['vaults'][0]
                self.assertEqual(m['double'], dc)
                self.assertEqual(m['coppers'], {})

    def test_corner_has_two_arches_and_one_door(self):
        w, info = CV.vault()
        self.assertEqual(len(info['core']['arches']), 2)
        doors = [p for p, b in w.blocks.items() if b.name == 'iron_door']
        self.assertEqual(len({(x, z) for x, _, z in doors}), 1)

    def test_halls_join_on_the_chunk_line(self):
        w, _ = CV.vault()
        for x in range(CV.CHUNK):            # both edge rows are hall floor at walk g-6
            for z in CV.HALL_ROWS:
                self.assertEqual(w.blocks[(x, CV.HALL_FLOOR_Y, z)].name, CV.HALL_FLOOR)
                self.assertNotIn((x, CV.B, z), w.blocks)

    def test_the_network_is_six_identical_vaults(self):
        ms = mason('standard_vault_network.mason.yaml').vault_plot['vaults']
        self.assertEqual(len(ms), 6)
        self.assertEqual({m['double'] for m in ms}, {30})


class TestCopper(unittest.TestCase):
    def test_the_older_wall_slots_still_fit_where_listed(self):
        w, info = CV.vault(slots=tuple(CV.SLOTS), golems=())
        self.assertEqual(check(w, info, CV.CORES['corner']()[3]), [])
        self.assertEqual(len(info['coppers']), 13)
        self.assertEqual(info['double'], 30)        # spacer and pillar slots cost no chest

    def test_every_chest_column_can_be_the_copper_column(self):
        w0, info0 = CV.vault()
        names = [f"{c['bay']}{i}" for c, i in zip(info0['columns'], index(info0['columns']))]
        self.assertEqual(names, ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C1', 'C2', 'D1', 'D2'])
        for name in names:
            for cell in (1, 2):
                with self.subTest(column=name, cell=cell):
                    w, info = column(name, cell)
                    self.assertEqual(check(w, info, CV.CORES['corner']()[3]), [])
                    self.assertEqual(list(info['coppers']), [name])       # one copper chest a vault
                    self.assertEqual(sum(b.name == 'copper_chest' for b in w.blocks.values()), 2)   # a double
                    self.assertEqual(sum(b.name == 'copper_golem' for b in w.blocks.values()), 1)
                    self.assertEqual(info['double'], 29)                  # it costs the column's foot
                    s = info['coppers'][name]
                    self.assertEqual(len(s['col']), 7)                    # g-1 down to g-7 in the wall
                    ring = name[0] != 'D'
                    self.assertEqual(CV._is_ring(*s['back']), ring)       # ring behind A/B/C, core wall behind D
                    if not ring:
                        self.assertIn(s['back'], info['core']['walls'])

    def test_the_copper_chest_is_inside_the_iron_door(self):
        """The golems stay in: the copper chest faces a cell the vault's side
        of the iron door reaches, and the landing and stair side never does."""
        for name in ('A2', 'C1', 'D2'):
            with self.subTest(column=name):
                w, info = column(name)
                c, s = info['core'], info['coppers'][name]
                walk = info['main'] | info['strip']
                inside = flood(c['door_landing'], walk)
                self.assertIn(s['golem'], inside)
                outside = set(c['public']) | set(c['stair'])
                self.assertFalse(inside & outside)
                self.assertFalse(any(add(q, v) in outside for q in s['cells'] for v in CV.INTO.values()))

    def test_no_copper_column_named_builds_none(self):
        w, info = CV.vault()
        self.assertEqual(info['coppers'], {})
        self.assertFalse(any(b.name in ('copper_chest', 'hopper') for b in w.blocks.values()))
        for name in ('standard_vault_network.mason.yaml', 'standard_vault_section.mason.yaml',
                     'standard_vault_copper_columns.variant.toml'):
            with self.subTest(file=name):
                self.assertTrue(all(m['coppers'] == {} for m in mason(name).vault_plot['vaults']))
        with self.assertRaisesRegex(ValueError, 'bay D has columns 1 to 2'):
            column('D3')

    def test_each_column_sorts_the_bay_in_the_readme(self):
        for name, want in BAYS.items():
            with self.subTest(column=name):
                _, info = column(name)
                got = info['coppers'][name]['sorts']
                self.assertEqual(sum(k for _, _, k in got), CHECK_LIMIT)
                self.assertEqual(' + '.join(f'{b}{i} {k}' for b, i, k in got), want)
                self.assertLess(sum(k for _, _, k in got), info['double'])   # further chests: overflow

    def test_the_bay_is_only_the_lower_two_rows(self):
        """A vault starts 2 high (USER): the main goods sit in the bottom and
        middle rows; the third row is a later expansion, overflow last."""
        for name in BAYS:
            with self.subTest(column=name):
                w, info = column(name)
                bay = [h for h in info['holding'] if h['golem']]
                self.assertEqual(len(bay), CHECK_LIMIT)
                self.assertTrue(all(h['y'] in (CV.LOW, CV.B) for h in bay))
                self.assertTrue(all(h['good'].startswith('main goods') for h in bay))
                self.assertFalse(any(h['y'] == CV.LOW and f"{h['bay']}{h['k']}" == name for h in info['holding']))
                rest = [h for h in info['holding'] if not h['golem']]
                tops = [i for i, h in enumerate(rest) if h['y'] == CV.B + 1]
                self.assertEqual(tops, list(range(len(rest) - len(tops), len(rest))))   # the third row last
                self.assertTrue(all(rest[i]['good'] == 'third row, later expansion' for i in tops))

    def test_the_bay_names_one_good_a_chest(self):
        goods = tuple(f'g{i}' for i in range(CHECK_LIMIT))
        w, info = column('A2', holding=goods, overflow=('o1', 'o2'))
        self.assertEqual(tuple(h['good'] for h in info['holding'] if h['golem']), goods)
        rest = [h['good'] for h in info['holding'] if not h['golem']]
        self.assertEqual(rest[:2], ['o1', 'o2'])
        self.assertTrue(all(g in ('further chest', 'third row, later expansion') for g in rest[2:]))
        with self.assertRaisesRegex(ValueError, 'name 10 main goods'):
            column('A2', holding=goods[:9])

    def test_the_example_and_its_feed(self):
        for name in ('standard_vault.mason.yaml', 'standard_vault_feed.variant.toml'):
            with self.subTest(file=name):
                b = mason(name)
                m = b.vault_plot['vaults'][0]
                self.assertEqual(list(m['coppers']), ['A2'])
                cp = m['coppers']['A2']
                self.assertEqual(len(cp['column']), 12)                  # barrel in the room, line at g-2
                self.assertLessEqual(len(cp['column']), FEED_MAX)
                self.assertTrue(any(y == CV.CEIL[0] for _, y, _ in cp['column'][2:]))
                self.assertEqual(b.world.get(*cp['barrel']).name, 'barrel')
                self.assertEqual(b.world.get(*cp['chest']).name, 'copper_chest')
                self.assertEqual(m['double'], 29)


class TestFarmhouse(unittest.TestCase):
    def test_fits_with_its_own_stair_and_copper_column_d1(self):
        b = mason('standard_vault_farmhouse.mason.yaml')
        m = b.vault_plot['vaults'][0]
        self.assertEqual(m['double'], 35)                 # 36, less D1's foot
        self.assertEqual(list(m['coppers']), ['D1'])      # one copper chest, the core face by the stair
        cp = m['coppers']['D1']
        self.assertEqual(len(cp['column']), 9)            # barrel beside the stair top, down the core wall
        for x, y, z in m['treads']:                 # 3 clear rows over every tread
            for yy in range(y + 1, y + 4):
                self.assertIsNone(b.world.get(x, yy, z), (x, y, z))
        self.assertEqual(b.world.get(*cp['chest']).name, 'copper_chest')
        self.assertTrue(all(b.world.get(*p).name == 'hopper' for p in cp['column']))
        last = cp['column'][-1]
        self.assertEqual((last[1], b.world.get(*last).props['facing']), (cp['chest'][1], cp['face']))
        self.assertEqual(add((last[0], last[2]), CV.INTO[cp['face']]), (cp['chest'][0], cp['chest'][2]))

    def test_the_golem_bay_holds_the_crops(self):
        m = mason('standard_vault_farmhouse.mason.yaml').vault_plot['vaults'][0]
        bay = [h for h in m['holding'] if h['golem']]
        self.assertEqual([h['good'] for h in bay],
                         ['wheat', 'potato', 'carrot', 'beetroot', 'beetroot seeds', 'pumpkin', 'melon slice',
                          'wheat seeds', 'pumpkin seeds', 'sugar cane'])
        self.assertTrue(all(h['y'] in (CV.LOW, CV.B) for h in bay))          # no crop in the third row
        self.assertTrue(all('spare' not in h['good'] and 'overflow' not in h['good'] for h in bay))
        self.assertTrue(all(h['good'] in ('further chest', 'third row, later expansion')
                            for h in m['holding'] if not h['golem']))
        self.assertEqual(len(m['holding']), m['double'])


class TestExample(unittest.TestCase):
    def test_the_example_bay_is_main_goods_the_rest_overflow(self):
        m = mason('standard_vault.mason.yaml').vault_plot['vaults'][0]
        self.assertEqual([h['good'] for h in m['holding'] if h['golem']], [f'main goods {i}' for i in range(1, 11)])
        self.assertTrue(all(h['good'] in ('further chest', 'third row, later expansion')
                            for h in m['holding'] if not h['golem']))
        self.assertFalse(any(h['golem'] and h['y'] == CV.B + 1 for h in m['holding']))


if __name__ == '__main__':
    unittest.main()
