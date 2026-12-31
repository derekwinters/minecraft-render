"""The ward keep in Mason (scenes/greymantle/ward-keep/keep.mason.yaml) and
its 75-block variant (keep75.variant.toml): the tiers set back, the storeys,
the keep gate, the beacon spire, the newel stairs, the glazing, the ways
out onto the set-back walks and the export's place in the world.

    python -m pytest -q tests/test_mason_keep.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason import variant as V              # noqa: E402

KEEP = os.path.join(ROOT, 'scenes', 'greymantle', 'ward-keep')
FILE = os.path.join(KEEP, 'keep.mason.yaml')
K75 = os.path.join(KEEP, 'keep75.variant.toml')


def name(w, x, y, z):
    blk = w.get(x, y, z)
    return blk.name if blk else None


def leaks(b, open_cells=()):
    """Air cells inside the keep's rooms or drum that the air outside reaches
    without passing a block: an opening with no glass. `open_cells` are
    openings left open on purpose, counted as shut."""
    from collections import deque
    W = set(b.world.blocks) | set(open_cells)
    rooms = [(x0 + 3, x1 - 3, z0 + 3, z1 - 3, y0, y1) for x0, x1, z0, z1, y0, y1 in b.keep['tiers']]
    x0, x1, z0, z1 = b.keep['spire']['drum']
    rooms.append((x0 + 2, x1 - 2, z0 + 2, z1 - 2, b.keep['spire']['base'], b.keep['spire']['pyramid'] - 1))

    def inside(x, y, z):
        return any(a <= x <= c and za <= z <= zc and y0 <= y <= y1 for a, c, za, zc, y0, y1 in rooms)
    lo = [min(p[i] for p in W) - 1 for i in range(3)]
    hi = [max(p[i] for p in W) + 1 for i in range(3)]
    start = tuple(lo)
    seen, q, hits = {start}, deque([start]), set()
    while q:
        x, y, z = q.popleft()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (x + d[0], y + d[1], z + d[2])
            if n in seen or n in W or not all(lo[i] <= n[i] <= hi[i] for i in range(3)):
                continue
            seen.add(n)
            if inside(*n):
                hits.add(n)
            else:
                q.append(n)
    return hits


STEP = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def walk_problems(w, st, head=3):
    """Every way the newel stairs' walk breaks the rules: a stair entered
    but from its low side, a turn but on a flat landing, a rise but by a
    stair (and of 1), fewer than `head` clear rows over a step, a step that
    isn't the block it says."""
    bad = []
    walk = st['walk']
    for i, (x, y, z, f) in enumerate(walk):
        blk = w.get(x, y, z)
        if f:
            if not blk or not blk.name.endswith('_stairs') or blk.props.get('facing') != f \
                    or blk.props.get('half') != 'bottom':
                bad.append(('not a stair facing its way', walk[i]))
        elif not blk or blk.name.endswith('_stairs'):
            bad.append(('not a flat landing', walk[i]))
        for h in range(1, head + 1):
            if w.get(x, y + h, z):
                bad.append(('headroom', walk[i], h))
        if i:
            px, py, pz, pf = walk[i - 1]
            d = (x - px, z - pz)
            if abs(d[0]) + abs(d[1]) != 1:
                bad.append(('not beside the last', walk[i - 1], walk[i]))
            if f and (y - py != 1 or STEP[f] != d):
                bad.append(('stair not entered from its low side', walk[i - 1], walk[i]))
            if not f and y != py:
                bad.append(('a rise with no stair', walk[i - 1], walk[i]))
            if i + 1 < len(walk):
                nx, _, nz, _ = walk[i + 1]
                if (nx - x, nz - z) != d and f:
                    bad.append(('a turn on a stair', walk[i]))
    return bad


class WardKeep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.k = cls.b.keep
        cls.w = cls.b.world

    def test_the_tiers_set_back(self):
        self.assertEqual(self.k['tiers'], [(4, 27, 4, 27, 0, 23), (6, 25, 6, 25, 24, 47), (8, 23, 8, 23, 48, 71)])
        for x0, x1, z0, z1, y0, y1 in self.k['tiers']:
            self.assertEqual(name(self.w, x0 + 1, y1 - 1, z0), 'polished_diorite')   # the string course
            self.assertEqual(name(self.w, x0 + 1, y1, z0), 'deepslate_bricks')       # the deck edge

    def test_the_storeys(self):
        for y in (12, 36, 60):                                  # the storey floors over slabs 2 thick
            self.assertEqual(name(self.w, 16, y - 1, 20), 'spruce_planks')
        self.assertIsNone(self.w.get(16, 5, 20))                # ten clear rows inside
        for d in range(3):                                      # the shell 3 thick at the back's pilaster
            self.assertIsNotNone(self.w.get(5, 5, 27 - d))
        self.assertIsNone(self.w.get(16, 5, 27))                # its panel recessed 1
        self.assertIsNotNone(self.w.get(16, 5, 26))
        self.assertIsNone(self.w.get(16, 5, 24))

    def test_the_gate(self):
        g = self.k['gate']
        self.assertEqual((g['gate'], g['passage']), ((10, 21), (14, 17)))
        self.assertEqual(name(self.w, 15, 2, 5), 'iron_bars')   # the portcullis 1 in from the face
        self.assertEqual(name(self.w, 15, 0, 7), 'dark_oak_door')   # the doors 3 in
        self.assertEqual(name(self.w, 15, -1, 1), 'dirt_path')  # the path across the ring

    def test_the_base_slits(self):
        for y in (6, 12, 18):                                   # through the right wall's panel at 4 from its left
            self.assertEqual(name(self.w, 26, y, 8), 'glass_pane')   # glazed in the panel's plane
            self.assertIsNone(self.w.get(25, y, 8))
        self.assertIsNotNone(self.w.get(26, 5, 8))

    def test_glass_in_every_opening(self):
        """glazed openings: no way for the air outside into a room but the
        gate's passage and the walk doors, shut by their doors, and the one
        belfry opening the stile goes through; the gate towers' slits and the
        other belfry openings glazed 1 in from their faces."""
        self.assertEqual(leaks(self.b, STILE_OPENING), set())
        self.assertTrue(leaks(self.b))                          # the stile's opening is open
        for x in (11, 20):
            for y in (6, 7, 8, 12, 13, 14):
                self.assertEqual(name(self.w, x, y, 5), 'glass_pane', (x, y))
        for y in range(74, 82):
            for x in (15, 16):
                self.assertIsNone(self.w.get(x, y, 10))
                self.assertIsNone(self.w.get(x, y, 11))         # the stile's opening: no glass
                self.assertEqual(name(self.w, x, y, 20), 'glass_pane')   # the back's
                self.assertEqual(name(self.w, 11, y, x), 'glass_pane')   # the left's
                self.assertEqual(name(self.w, 20, y, x), 'glass_pane')   # the right's

    def test_the_spire_and_beacons(self):
        s = self.k['spire']
        self.assertEqual((s['drum'], s['base'], s['pyramid'], s['iron'], s['beacon']),
                         ((10, 21, 10, 21), 72, 86, 98, 99))
        self.assertEqual(self.k['top'], 99)                     # 100 blocks to the top
        for x in (15, 16):
            self.assertEqual(name(self.w, x, 99, 15), 'beacon')
            self.assertEqual(name(self.w, x, 98, 15), 'iron_block')
        self.assertIsNone(self.w.get(15, 76, 10))               # a belfry opening at 5 along the front


STILE_OPENING = {(x, y, 11) for x in (15, 16) for y in range(74, 82)}
PASS = (None, 'spruce_door')


def flat_way(w, start, goal, F, head=2):
    """A way on the level from `start` to `goal`, cells (x, z) at floor F:
    each over a block, `head` rows of air or door above it, no jump."""
    from collections import deque
    seen, q = {start}, deque([start])

    def ok(x, z):
        return w.get(x, F - 1, z) is not None and all(name(w, x, F + h, z) in PASS for h in range(head))
    if not ok(*start):
        return False
    while q:
        c = q.popleft()
        if c == goal:
            return True
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dz)
            if n not in seen and abs(n[0] - start[0]) + abs(n[1] - start[1]) < 30 and ok(*n):
                seen.add(n)
                q.append(n)
    return False


def surface(w, x, z, y, toward):
    """The heights a foot stands on in column (x, z) with its floor at y or
    under: (near, far) halves as walked in direction `toward`."""
    for yy in (y + 1, y, y - 1):
        blk = w.get(x, yy, z)
        if blk is None:
            continue
        if blk.name.endswith('_stairs') and blk.props.get('half') == 'bottom':
            up = STEP[blk.props['facing']] == toward
            return (yy + 0.5, yy + 1) if up else (yy + 1, yy + 0.5)
        if blk.name.endswith('_slab') and blk.props.get('half') == 'bottom':
            return (yy + 0.5, yy + 0.5)
        return (yy + 1, yy + 1)


class WalkDoors(unittest.TestCase):
    """walk doors, stile: a spruce door from floor 24 onto walk 1 and from
    floor 48 onto walk 2, and a stile over a belfry opening's sill onto
    walk 3, each reached from the stairs without a jump."""

    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.w = cls.b.world
        cls.exits = cls.b.keep['stairs']['exits']

    def check_door(self, F, door, walk, along):
        w = self.w
        self.assertEqual(name(w, *door), 'spruce_door')
        self.assertEqual(w.get(*door).props['half'], 'lower')
        self.assertEqual(name(w, door[0], F + 1, door[2]), 'spruce_door')
        self.assertTrue(flat_way(w, self.exits[F], walk, F))    # the stair's way off to the walk, level
        for x, z in [walk] + along:                             # the walk clear by the door
            self.assertIsNotNone(w.get(x, F - 1, z))
            for h in range(3):
                self.assertIsNone(w.get(x, F + h, z), (x, F + h, z))

    def test_floor_24_onto_walk_1(self):
        self.check_door(24, (7, 24, 16), (5, 16), [(5, 15), (5, 17)])

    def test_floor_48_onto_walk_2(self):
        self.check_door(48, (16, 48, 22), (16, 24), [(15, 24), (17, 24)])

    def test_the_stile_both_ways(self):
        for x in (15, 16):
            line = [(x, z) for z in range(9, 14)]               # walk 3 at z 9, through the opening, the drum's floor
            for d in ((0, 1), (0, -1)):
                cells = line if d == (0, 1) else line[::-1]
                feet = [72] if d == (0, 1) else []
                for cx, cz in cells:
                    feet += surface(self.w, cx, cz, 72, d)
                feet += [72] if d == (0, -1) else []
                steps = [b - a for a, b in zip(feet, feet[1:])]
                self.assertLessEqual(max(abs(s) for s in steps), 0.5, (x, d, feet))
                for (cx, cz), f in zip(cells, feet[1::2] if d == (0, 1) else feet[0::2]):
                    for h in range(2):                          # head room over every foot
                        self.assertIsNone(self.w.get(cx, int(f + 0.5) + h, cz), (cx, cz, f, h))
            self.assertIsNone(self.w.get(x, 72, 13))            # the drum's floor inside


class NewelStairs(unittest.TestCase):
    """keep: newel stairs, stair railing: a stair round a newel in each
    tier's back-left corner, a flat landing at every corner, the way crossing
    to the next tier's ring 2 in along the diagonal, from the ground floor
    to the spire drum's floor, in stair towers lit by lanterns."""

    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.st = cls.b.keep['stairs']
        cls.w = cls.b.world

    def test_walkable_from_the_ground_to_the_spire_floor(self):
        walk = self.st['walk']
        self.assertEqual(walk[0][1], -1)                        # starts on the ground floor
        self.assertEqual(walk[-1][1] + 1, 72)                   # its last step's top level with the drum's floor
        self.assertEqual(walk_problems(self.w, self.st), [])
        self.assertEqual(sum(1 for c in walk if c[3]), 72)      # a stair for each of the 72 rows up
        lap = [c[3] is None for c in walk[1:9]]
        self.assertEqual(lap, [False, True] * 4)                # a stair and a landing by turns round a ring

    def test_every_turn_on_a_landing(self):
        walk = self.st['walk']
        for a, b_, c in zip(walk, walk[1:], walk[2:]):
            if (b_[0] - a[0], b_[2] - a[2]) != (c[0] - b_[0], c[2] - b_[2]):
                self.assertIsNone(b_[3], b_)

    def test_no_step_up_or_down_from_the_side(self):
        """Beside the walk, at its level, only the walk's own cells, walls,
        or a floor level with it (a way off); a window's reveal aside."""
        walk = self.st['walk']
        rooms = [(x0 + 3, x1 - 3, z0 + 3, z1 - 3) for x0, x1, z0, z1, _, _ in self.b.keep['tiers']]
        for i, (x, y, z, f) in enumerate(walk):
            t = y + 1
            mine = {(walk[j][0], walk[j][2]) for j in (i - 1, i + 1) if 0 <= j < len(walk)}
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, z + dz)
                a, c, za, zc = rooms[min(max(y, 0) // 24, 2)]
                if n in mine or self.w.get(n[0], t, n[1]) or self.w.get(n[0], t + 1, n[1]):
                    continue
                if not (a <= n[0] <= c and za <= n[1] <= zc):
                    continue                                    # a window's reveal in the shell
                g = next((yy for yy in range(t, t - 20, -1) if self.w.get(n[0], yy, n[1])), None)
                self.assertTrue(g is None or g + 1 == t or abs(g + 1 - t) >= 3, ((x, y, z), n, g))

    def test_a_way_off_at_every_floor(self):
        self.assertEqual(sorted(self.st['exits']), [12, 24, 36, 48, 60, 72])
        for F, (x, z) in self.st['exits'].items():
            self.assertIsNotNone(self.w.get(x, F - 1, z))       # a floor under it
            for h in range(3):                                  # a doorway 3 tall
                self.assertIsNone(self.w.get(x, F + h, z))
        self.assertEqual(self.st['exits'][72], (13, 14))        # in the spire drum
        self.assertEqual(self.st['entry'], (10, 24))

    def test_lanterns_light_every_step(self):
        lights = self.st['lights']
        for x, y, z in lights:
            self.assertEqual(name(self.w, x, y, z), 'lantern')
            self.assertIsNotNone(self.w.get(x, y - 1, z))       # standing in a niche
        for x, y, z, _ in self.st['walk']:
            p = (x + 0.5, y + 1.5, z + 0.5)
            d = min(((a + 0.5 - p[0]) ** 2 + (b_ + 0.5 - p[1]) ** 2 + (c + 0.5 - p[2]) ** 2) ** 0.5
                    for a, b_, c in lights)
            self.assertLessEqual(d, 4.0, (x, y, z))

    def test_the_newels_step_in_with_the_tiers(self):
        self.assertEqual([(x, z) for x, z, _, _ in self.st['newels']], [(8, 23), (10, 21), (12, 19)])

    def test_railing_round_the_drum_floors_stairwell(self):
        self.assertTrue(self.st['rails'])
        for x, y, z in self.st['rails']:
            self.assertEqual(y, 72)
            self.assertEqual(name(self.w, x, y, z), 'spruce_fence')

    def test_cut_inside_the_walls_only(self):
        for x, y, z in self.st['cut']:
            t = min(y // 24, 2)
            self.assertTrue(7 + 2 * t <= x <= 24 - 2 * t and 7 + 2 * t <= z <= 24 - 2 * t, (x, y, z))

    def test_another_corner(self):
        import tempfile
        text = open(FILE).read().replace('corner: back left', 'corner: front right')
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'keep.mason.yaml')
            open(p, 'w').write(text)
            b = compile_file(p)
        st = b.keep['stairs']
        self.assertEqual([(x, z) for x, z, _, _ in st['newels']], [(23, 8), (21, 10), (19, 12)])
        self.assertEqual(walk_problems(b.world, st), [])
        self.assertEqual(st['walk'][-1][1] + 1, 72)

    def test_a_railing_needs_the_stairs(self):
        import tempfile
        from blockrender.mason.reading import MasonError
        text = ''.join(ln for ln in open(FILE).read().splitlines(True) if 'newel stairs:' not in ln)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'keep.mason.yaml')
            open(p, 'w').write(text)
            with self.assertRaises(MasonError):
                compile_file(p)


class WardKeep75(unittest.TestCase):
    def test_two_tiers_under_a_bigger_spire(self):
        b = V.compile_variant(K75)
        self.assertEqual(len(b.keep['tiers']), 2)
        s = b.keep['spire']
        self.assertEqual((s['drum'], s['base'], s['pyramid'], s['rings'], s['beacon']),
                         ((8, 23, 8, 23), 48, 61, 6, 74))
        self.assertEqual(b.keep['top'], 74)                     # 75 blocks to the top
        self.assertIsNone(b.keep['stairs'])                     # its keep line says no stairs
        self.assertEqual(leaks(b), set())                       # glazed as the 100-block keep


class Export(unittest.TestCase):
    def test_the_plot_frame_at_world_y(self):
        from blockrender.mason.load import settings
        s = settings(FILE)
        self.assertEqual(tuple(s.placement['offset']), (0, 93, 0))
        self.assertFalse(s.placement['earth'])
        self.assertEqual(s.placement['folder'], 'ward_keep_3d')


if __name__ == '__main__':
    unittest.main()
