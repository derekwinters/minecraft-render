"""The ward keep in Mason (scenes/greymantle/ward-keep/keep.mason.yaml) and
its 75-block variant (keep75.variant.toml): the tiers set back, the storeys,
the keep gate, the beacon spire, the newel stairs, the glazing and the
export's place in the world.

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


def leaks(b):
    """Air cells inside the keep's rooms or drum that the air outside reaches
    without passing a block: an opening with no glass."""
    from collections import deque
    W = b.world.blocks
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
        gate's passage, shut by its doors; the gate towers' slits and the belfry
        openings glazed 1 in from their faces."""
        self.assertEqual(leaks(self.b), set())
        for x in (11, 20):
            for y in (6, 7, 8, 12, 13, 14):
                self.assertEqual(name(self.w, x, y, 5), 'glass_pane', (x, y))
        for y in range(74, 82):
            self.assertIsNone(self.w.get(15, y, 10))
            self.assertEqual(name(self.w, 15, y, 11), 'glass_pane')

    def test_the_spire_and_beacons(self):
        s = self.k['spire']
        self.assertEqual((s['drum'], s['base'], s['pyramid'], s['iron'], s['beacon']),
                         ((10, 21, 10, 21), 72, 86, 98, 99))
        self.assertEqual(self.k['top'], 99)                     # 100 blocks to the top
        for x in (15, 16):
            self.assertEqual(name(self.w, x, 99, 15), 'beacon')
            self.assertEqual(name(self.w, x, 98, 15), 'iron_block')
        self.assertIsNone(self.w.get(15, 76, 10))               # a belfry opening at 5 along the front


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
