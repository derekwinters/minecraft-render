"""Greymantle standard chunk vault: the rule checks and the approved counts.

The vault is Mason now (standard_vault.mason.yaml and its variants, the
`chunk vault` words of blockrender/mason/chunk_vault.py). Every core option
builds with no rule problems (at most 36 double chests, the golem house
model's 4 bays of 9; 2 clear rows over every tread, solid under every tread,
every column reachable from the door, no vault cell touching the stair or
landing); the counts are the approved ones (corner 30, in 2 36, in 4 /
middle / deep 33); every copper slot is in a wall line with an unbroken
hopper column; a vault has one copper chest, slot 13 by default, and each
slot's golem-sorted bay (its nearest 10 double chests) is the one in the
README; both feeds stay within the line limit; the farmhouse example fits
with its own stair (36) and its one copper chest, CD.

    python -m pytest scenes/greymantle/vault/test_vault.py -q
"""
import math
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
CHECK_LIMIT = 10         # RESEARCH: a golem gives up after 10 chests
REACH_UP, REACH_DOWN = 1, 2   # RESEARCH: chests at most 1 above / 2 below its block
FEED_MAX = 20            # ESTIMATE: practical hoppers per feed line
BAYS = {                 # README: each slot's golem-sorted bay, its nearest 10 double chests by bay
    1: {'A': 8, 'C': 2}, 2: {'A': 8, 'B': 2}, 3: {'B': 7, 'A': 3}, 4: {'B': 8, 'D': 2},
    5: {'C': 6, 'A': 2, 'D': 2}, 6: {'D': 6, 'C': 4}, 11: {'B': 7, 'D': 3}, 12: {'C': 5, 'D': 5},
    13: {'D': 6, 'B': 4},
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


def reach(info, picks):
    """Double chests covered by the nearest-10 sets of the copper chests in `picks`."""
    pts = []
    for i, cl in enumerate(info['columns']):
        (x0, z0), (x1, z1) = cl['cells']
        for y in (CV.LOW, CV.B, CV.B + 1):
            pts.append((i, y, ((x0 + x1) / 2 + .5, y + .5, (z0 + z1) / 2 + .5)))
    got = set()
    for n in picks:
        golem = CV.SLOTS[n][3]
        gy = CV.LOW if golem in info['strip'] else CV.B
        g = (golem[0] + .5, gy + .5, golem[1] + .5)
        got |= {(i, y) for _, i, y in sorted((math.dist(g, p), i, y) for i, y, p in pts)[:CHECK_LIMIT]}
    return got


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
    def test_every_slot_passes(self):
        w, info = CV.vault(slots=tuple(CV.SLOTS), golems=())
        self.assertEqual(check(w, info, CV.CORES['corner']()[3]), [])
        self.assertEqual(len(info['coppers']), 13)
        self.assertEqual(info['double'], 30)        # spacer and pillar slots cost no chest
        m = mason('standard_vault_slots.variant.toml').vault_plot['vaults'][0]
        self.assertEqual(len(m['coppers']), 13)

    def test_one_copper_chest_in_slot_13_by_default(self):
        w, info = CV.vault()
        self.assertEqual(CV.DEFAULT_SLOTS, (13,))
        self.assertEqual(list(info['coppers']), [13])
        self.assertEqual(sum(b.name == 'copper_chest' for b in w.blocks.values()), 1)
        self.assertEqual(sum(b.name == 'copper_golem' for b in w.blocks.values()), 1)
        self.assertEqual(len(info['coppers'][13]['col']), 5)    # straight down from the stair top
        self.assertEqual(check(w, info, CV.CORES['corner']()[3]), [])
        for name in ('standard_vault.mason.yaml', 'standard_vault_network.mason.yaml',
                     'standard_vault_section.mason.yaml'):
            with self.subTest(file=name):
                for m in mason(name).vault_plot['vaults']:
                    self.assertEqual(list(m['coppers']), [13])

    def test_each_slot_sorts_the_bay_in_the_readme(self):
        w, info = CV.vault(slots=())
        bays = {n: dict(Counter(info['columns'][i]['bay'] for i, _ in reach(info, (n,)))) for n in CV.SLOTS}
        self.assertTrue(all(sum(b.values()) == CHECK_LIMIT for b in bays.values()))
        for n, want in BAYS.items():
            self.assertEqual(bays[n], want, n)
        for n in (7, 8, 9, 10):                     # a corner slot splits its 10 over 2 walls, 5 + 5
            self.assertEqual(sorted(bays[n].values()), [5, 5])
        # no one slot sorts the whole vault: the rest is hand-filled storage
        self.assertTrue(all(len(reach(info, (n,))) < info['double'] for n in CV.SLOTS))

    def test_feeds(self):
        m = mason('standard_vault_feed.variant.toml').vault_plot['vaults'][0]
        cols = {n: c['column'] for n, c in m['coppers'].items()}
        self.assertEqual(sorted(cols), [1, 3])
        self.assertEqual(len(cols[3]), 6)           # straight down from the wall barrel: no line
        self.assertTrue(any(y == CV.CEIL[0] for _, y, _ in cols[1][2:]))   # the g-2 ceiling line
        self.assertLessEqual(len(cols[1]), FEED_MAX)


class TestFarmhouse(unittest.TestCase):
    def test_fits_with_its_own_stair(self):
        b = mason('standard_vault_farmhouse.mason.yaml')
        m = b.vault_plot['vaults'][0]
        self.assertEqual(m['double'], 36)
        self.assertEqual(list(m['coppers']), ['CD'])      # one copper chest, beside the stair
        self.assertEqual(len(m['coppers']['CD']['column']), 6)   # straight down from the floor barrel: no line
        for x, y, z in m['treads']:                 # 3 clear rows over every tread
            for yy in range(y + 1, y + 4):
                self.assertIsNone(b.world.get(x, yy, z), (x, y, z))
        for c in m['coppers'].values():             # each line ends on its copper chest
            self.assertEqual(b.world.get(*c['chest']).name, 'copper_chest')
            self.assertTrue(all(b.world.get(*p).name == 'hopper' for p in c['column']))


if __name__ == '__main__':
    unittest.main()
