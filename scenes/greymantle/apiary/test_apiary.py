"""Apiary checks: every hive column is campfire, carpet, hive (USER) with the
hive within the campfire's reach; 12 hives in two back-to-back rows of 6
(USER: "2x8", then "Just reduce the hive count by a few"); the hive entrances face outward with a walkable cell under
the roof in front; the shelter roof is a symmetric double-sided gable (USER)
over every hive, smaller than before (USER: "I want the building smaller")
and narrower than at eight a row (USER: "Keep the building"; the same
structure): no overhang past the end posts and no post on the walk; the
cells freed by the two hives a row are flower beds; the whole building sits one
block east (USER: "Move x4z4 to x5z4"), hives x 6..11; flowers fill the
yard; tall flowers have both halves; the lean-to keeps its spot (x 2..6,
z 11..13) and fittings, with an open front and its roof higher at the front
than the back (USER); the spruce fence is back (USER: "I liked the fence")
with a gate on the front, runs into the lean-to's walls and does not go
round it (USER: "Have the fence hit the shed, not surround it"), and with
the lean-to closes the yard; a walk round the hive shelter inside the fence
(from the front walk the back walk is reachable by the west end and by the
east end) and a walk round the outside of the fence from the lane; the plot
keeps the ward's lane; the glow stays subtle; every block exports to a
vanilla block with the right state.

    python -m unittest scenes/greymantle/apiary/test_apiary.py
"""
import os
import sys
import unittest
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apiary as K                                   # noqa: E402
from blockrender.states import Mapper                # noqa: E402

W, INFO = K.build(with_bees=False)
OUT = {'-z': -1, '+z': 1}


def name(x, y, z):
    b = W.get(x, y, z)
    return b.name if b else None


BLOCKING = ('fence', 'gate', 'log', 'bricks', 'beehive', 'campfire', 'carpet', 'azalea',
            'lilac', 'peony', 'rose_bush', 'lantern', 'barrel', 'chest', 'cauldron', 'stairs')


def clear(x, z, rows=K.WALK_HEADROOM):
    """Air in the walking rows y 0 .. rows-1."""
    return all(W.get(x, y, z) is None for y in range(rows))


def path_cell(x, z):
    """A walk cell: a dirt path with free headroom."""
    return name(x, -1, z) == 'dirt_path' and clear(x, z)


def passable(x, z, gate=False):
    """A cell a player can walk through: ground underneath, nothing that blocks
    at y 0 or y 1 (short flowers have no collision and do not block; the gate
    only when gate is True, i.e. opened)."""
    if not (0 <= x < K.PLOT and 0 <= z < K.PLOT) or W.get(x, -1, z) is None:
        return False
    for y in range(K.WALK_HEADROOM):
        b = W.get(x, y, z)
        if b is None or (y == 0 and b.name in K.FLOWERS):
            continue
        if gate and y == 0 and b.name == 'spruce_fence_gate':
            continue
        return False
    return True


def reach(start, ok, banned=()):
    seen, todo = {start}, deque([start])
    while todo:
        x, z = todo.popleft()
        for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if n not in seen and n not in banned and ok(*n):
                seen.add(n)
                todo.append(n)
    return seen


class TestApiary(unittest.TestCase):
    def test_hive_stack(self):
        self.assertEqual(len(INFO['hives']), 12)
        for x, z, facing in INFO['hives']:
            self.assertEqual(name(x, K.CAMPFIRE_Y, z), 'campfire')
            self.assertEqual(name(x, K.CARPET_Y, z), 'yellow_carpet')
            self.assertEqual(name(x, K.HIVE_Y, z), 'beehive')
            self.assertEqual((K.CARPET_Y, K.HIVE_Y), (K.CAMPFIRE_Y + 1, K.CAMPFIRE_Y + 2))
            self.assertLessEqual(K.HIVE_Y - K.CAMPFIRE_Y, K.SMOKE_REACH)
            self.assertTrue(W.get(x, K.CAMPFIRE_Y, z).get('lit', True))

    def test_two_rows_of_six(self):
        rows = {}
        for x, z, facing in INFO['hives']:
            rows.setdefault((z, facing), []).append(x)
        self.assertEqual(len(rows), 2)
        for xs in rows.values():
            self.assertEqual(sorted(xs), list(range(xs[0], xs[0] + 6)))
            self.assertEqual(sorted(xs), list(range(6, 12)), 'hives x 6..11 (moved one east, USER)')
        (za, fa), (zb, fb) = sorted(rows)
        self.assertEqual((zb - za, fa, fb), (1, '-z', '+z'), 'back-to-back, facing outward')
        for p, b in W.items():
            if b.name == 'beehive':
                self.assertEqual(name(p[0], K.CAMPFIRE_Y, p[2]), 'campfire', 'every hive calmed')
        self.assertEqual(sum(b.name == 'beehive' for b in W.blocks.values()), 12)

    def test_hives_face_outward_onto_the_walk(self):
        mid = (K.HIVE_ROWS[0][1] + K.HIVE_ROWS[1][1]) / 2
        for x, z, facing in INFO['hives']:
            self.assertEqual(W.get(x, K.HIVE_Y, z).get('facing'), facing)
            dz = OUT[facing]
            self.assertGreater((z + dz - mid) * dz, 0, 'entrance must face away from the other row')
            for y in range(0, K.BEAM_Y):                 # the cell in front is open to walk in
                self.assertIsNone(name(x, y, z + dz), (x, y, z + dz))
            self.assertEqual(name(x, -1, z + dz), 'dirt_path')

    def test_gable_roof_is_symmetric(self):
        z0, z1 = K.ROOF_Z
        for x in range(K.ROOF_X[0], K.ROOF_X[1] + 1):
            for i in range((z1 - z0 + 1) // 2):
                y = K.EAVE_Y + i
                a, b = W.get(x, y, z0 + i), W.get(x, y, z1 - i)
                self.assertEqual((a.name, b.name), ('deepslate_tile_stairs',) * 2, (x, y))
                self.assertEqual((a.get('facing'), b.get('facing')), ('+z', '-z'), 'two sides')
        self.assertEqual(K.RIDGE_Y, K.EAVE_Y + 2)

    def test_building_moved_one_east(self):
        # USER: "Move x4z4 to x5z4 ... the whole behive moved one block over"
        self.assertEqual(K.HIVE_X0, 6)
        self.assertEqual((K.POST_X, K.LOOP_END_X, K.LANTERN_XS), ((5, 12), (5, 12), (6, 11)))
        self.assertEqual(name(5, 1, 4), 'spruce_log', 'the post from x4 z4 now at x5 z4')
        self.assertNotEqual(name(4, 1, 4), 'spruce_log')
        for z in range(K.POST_Z[0], K.POST_Z[1] + 1):   # the vacated column is flowers
            self.assertIn(name(4, 0, z), K.FLOWERS, (4, z))
        for x in K.LANTERN_XS:
            for _, z in K.HIVE_ROWS:
                self.assertEqual(name(x, K.RIDGE_Y - 1, z), 'lantern')

    def test_shelter_is_smaller(self):
        before = 12 * 6                                  # roof x 2..13, z 4..9 (6a49421)
        at_eight = 10 * 6                                # roof x 3..12, z 4..9 (85f2431)
        roof = {(x, z) for (x, y, z), b in W.items() if b.name == 'deepslate_tile_stairs'}
        self.assertEqual(roof, set(K.roof_cells()))
        self.assertLess(len(roof), before)
        self.assertLess(len(roof), at_eight)
        self.assertEqual(len(roof), 8 * 6)
        self.assertEqual((K.ROOF_X, K.ROOF_Z), ((5, 12), (4, 9)))
        self.assertEqual(K.POST_X, (K.HIVE_XS[0] - 1, K.HIVE_XS[-1] + 1), 'posts beside the end hives')
        self.assertEqual(K.LOOP_END_X, K.POST_X, 'end walks in line with the posts')
        self.assertEqual((K.EAVE_Y, K.RIDGE_Y, K.BEAM_Y), (5, 7, 4), 'same heights')
        for x in range(K.FENCE_X[0] + 1, K.ROOF_X[0]):  # west of the building, inside the
            for z in range(K.ROOF_Z[0], K.ROOF_Z[1] + 1):   # fence: flower beds (x 3..4)
                self.assertIn(name(x, 0, z), K.FLOWERS, (x, z))
        self.assertEqual(K.ROOF_X[1] + 1, K.FENCE_X[1], 'the east end runs beside the east fence')
        self.assertGreater(K.ROOF_X[0], K.U0)
        self.assertLess(K.ROOF_X[1], K.U1)
        self.assertEqual(K.ROOF_X, K.POST_X, 'no overhang past the end posts')
        ring = set(K.walk_loop())
        for x in K.POST_X:
            for z in K.POST_Z:
                self.assertEqual(name(x, 1, z), 'spruce_log')
                self.assertNotIn((x, z), ring, 'no post on the walk')

    def test_roof_covers_the_hives(self):
        for x, z, _ in INFO['hives']:
            above = [y for y in range(K.HIVE_Y + 1, K.RIDGE_Y + 1)
                     if name(x, y, z) and name(x, y, z).endswith('_stairs')]
            self.assertTrue(above, (x, z))

    def test_flowers_round_the_shelter(self):
        self.assertGreater(INFO['flowers'], 30)
        kinds = {name(x, 0, z) for x in range(K.U0, K.U1 + 1) for z in range(K.U0, K.U1 + 1)}
        for f in K.FLOWERS:
            self.assertIn(f, kinds, f)
        x0, x1, z0, z1 = K.YARD
        inside = {name(x, 0, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
        for f in K.FLOWERS:
            self.assertIn(f, inside, f'{f} inside the fence')

    def test_tall_flowers_have_two_halves(self):
        for (x, z), n in K.TALL_FLOWERS.items():
            self.assertEqual(name(x, 0, z), n)
            self.assertEqual(name(x, 1, z), n)
            self.assertEqual(W.get(x, 1, z).get('half'), 'upper')

    def test_leanto(self):
        x0, x1, z0, z1 = K.LEANTO
        self.assertEqual(K.LEANTO, (2, 6, 11, 13), 'the shed keeps its size and spot (USER)')
        front, back = K.leanto_roof_y(z0), K.leanto_roof_y(z1)
        self.assertGreater(front, back, 'the lean-to roof is tall at the front (USER)')
        self.assertEqual([K.leanto_roof_y(z) for z in range(z0, z1 + 1)], [4, 3, 2],
                         'USER: "4 high instead of 5 at the front"')
        self.assertEqual(K.LEANTO_FRONT_H, 4)
        for x in range(x0, x1 + 1):                      # nothing of the shed above its roof
            for z in range(z0, z1 + 1):
                for y in range(K.leanto_roof_y(z) + 1, 6):
                    self.assertIsNone(name(x, y, z), (x, y, z))
        for x in (x0, x1):                               # side walls stop under the roof
            for z in range(z0, z1 + 1):
                self.assertIn('stone_bricks', name(x, K.leanto_roof_y(z) - 1, z), (x, z))
        self.assertEqual(name(x0 + 2, K.LEANTO_BACK_H, z1 - 1), 'lantern', 'hanging lantern under the roof')
        self.assertEqual(name(x0 + 3, 1, z1 - 1), 'barrel', 'stacked barrel still fits')
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                b = W.get(x, K.leanto_roof_y(z), z)
                self.assertEqual(b.name, 'spruce_stairs', (x, z))
                self.assertEqual(b.get('facing'), '-z')
            self.assertIn('stone_bricks', name(x, back - 1, z1), 'back wall under the low edge')
        for x in range(x0 + 1, x1):
            for y in range(0, front):
                self.assertNotIn('stone_bricks', name(x, y, z0) or '', 'open front')
        inside = {name(x, y, z) for x in range(x0 + 1, x1) for y in (0, 1) for z in range(z0, z1)}
        for n in ('water_cauldron', 'chest', 'barrel', 'honey_block', 'spruce_stairs'):
            self.assertIn(n, inside, n)
        free = [x for x in range(x0 + 1, x1) if name(x, 0, z0) is None and name(x, 1, z0) is None]
        self.assertTrue(free, 'the lean-to needs an open way in at the front')

    def test_walk_loop_round_the_shelter(self):
        loop = K.walk_loop()
        for x, z in loop:
            self.assertTrue(path_cell(x, z), (x, z))
            for y in range(K.BEAM_Y):                    # headroom up to the beams
                self.assertIsNone(name(x, y, z), (x, y, z))
        front = (K.GATE_X, K.WALK_Z[0])
        back = (K.GATE_X, K.WALK_Z[1])
        mid = (K.HIVE_XS[0] + K.HIVE_XS[-1]) / 2
        on_loop = set(loop)
        inside = lambda x, z: (x, z) in on_loop and path_cell(x, z)
        # each end alone joins the front walk to the back walk: ban the other end
        for end, other in ((K.LOOP_END_X[0], K.LOOP_END_X[1]), (K.LOOP_END_X[1], K.LOOP_END_X[0])):
            banned = {(x, z) for x, z in K.loop_cells() if (x - mid) * (other - mid) > 0}
            got = reach(front, inside, banned)
            self.assertIn(back, got, f'back walk not reached by the x {end} end')
            self.assertTrue(all((end, z) in got for z in range(K.WALK_Z[0], K.WALK_Z[1] + 1)))
        self.assertEqual(reach(front, inside), on_loop, 'the loop is one ring')
        hives = {(x, z) for x, z, _ in INFO['hives']}   # the ring closes round all the hives
        xs = [x for x, _ in on_loop]
        zs = [z for _, z in on_loop]
        for x, z in hives:
            self.assertTrue(min(xs) < x < max(xs) and min(zs) < z < max(zs))
        yard = reach(front, passable)                    # the ring lies inside the fence
        x0, x1, z0, z1 = K.YARD
        self.assertTrue(all(x0 <= x <= x1 and z0 <= z <= z1 for x, z in on_loop))
        self.assertTrue(on_loop <= yard)
        lx0, lx1, lz0, lz1 = K.LEANTO
        lean = reach(back, path_cell)                    # back walk -> lean-to front
        self.assertTrue(any((x, lz0) in lean for x in range(lx0 + 1, lx1)))

    def test_fence_and_gate(self):
        self.assertEqual(name(K.GATE_X, 0, K.FENCE_Z[0]), 'spruce_fence_gate')
        self.assertEqual(W.get(K.GATE_X, 0, K.FENCE_Z[0]).get('facing'), '-z')
        for x in K.GATE_LANTERNS:
            self.assertEqual(name(x, K.LANTERN_POST_H, K.FENCE_Z[0]), 'lantern')
        fence = {(x, z) for (x, y, z), b in W.items() if y == 0 and b.name == 'spruce_fence'}
        self.assertEqual(fence | {(K.GATE_X, K.FENCE_Z[0])}, set(K.fence_cells()))
        self.assertGreater(len(fence), 30)
        self.assertLess(max(z for _, z in fence), K.U1, 'smaller than the 12 x 12 usable area')

    def test_fence_hits_the_shed(self):
        x0, x1, z0, z1 = K.LEANTO
        fence = set(K.fence_cells())
        walls = {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                 if name(x, 0, z) and ('stone' in name(x, 0, z) or 'cobble' in name(x, 0, z))}
        touch = {(a, b) for a, b in fence for c, d in walls if abs(a - c) + abs(b - d) == 1}
        self.assertIn((x0, z0 - 1), touch, 'the west fence runs into the west wall')
        self.assertIn((x1 + 1, z0), touch, 'the back fence runs into the east wall')
        for x, z in fence:                               # never behind or beside the shed
            self.assertFalse(z > z0, (x, z))
            self.assertFalse(x <= x1 and z >= z0, (x, z))
        for x in range(x0 + 1, x1):                      # the open front faces the yard
            self.assertTrue(passable(x, z0 - 1) or name(x, -1, z0 - 1) == 'dirt_path')
        yard = reach((K.GATE_X, K.FENCE_Z[0] + 1), passable)
        self.assertTrue(any((x, z0) in yard for x in range(x0 + 1, x1)), 'shed open to the yard')

    def test_walk_round_the_outside(self):
        outside = reach((0, 0), passable)                # the gate shut: the fence and the
        self.assertNotIn((K.GATE_X, K.FENCE_Z[0] + 1), outside)   # shed close the yard
        x0, x1, z0, z1 = K.YARD
        self.assertFalse({(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)} & outside)
        ring = [(x, z) for x in range(K.PLOT) for z in range(K.PLOT)
                if x in (0, K.PLOT - 1) or z in (0, K.PLOT - 1)]
        self.assertTrue(set(ring) <= outside, 'the lane goes all round')
        for x, z in K.fence_cells():                     # every fence cell has the outside walk
            self.assertTrue(any(n in outside for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))),
                            (x, z))
        lx0, lx1, lz0, lz1 = K.LEANTO                    # and the shed's outer walls
        self.assertIn((lx0 - 1, lz1), outside)
        self.assertIn((lx0, lz1 + 1), outside)
        self.assertIn((lx1 + 1, lz1), outside)
        inside = reach((0, 0), lambda x, z: passable(x, z, gate=True))   # gate opened
        self.assertIn((K.GATE_X, K.WALK_Z[0]), inside)
        self.assertEqual(name(K.GATE_X, -1, 0), 'dirt_path')

    def test_lane(self):
        for x in range(K.PLOT):
            for z in list(range(K.LANE)) + list(range(K.PLOT - K.LANE, K.PLOT)):
                if (x, z) != (K.GATE_X, 0) and (x, z) != (K.GATE_X, 1):
                    self.assertEqual(name(x, -1, z), 'gravel', (x, z))
                    self.assertEqual(name(z, -1, x), 'gravel', (z, x))
                self.assertIsNone(name(x, 0, z))

    def test_subtle_glow(self):
        lights = [p for p, b in W.items() if b.name in ('lantern', 'torch')]
        self.assertLessEqual(len(lights), 8)

    def test_vanilla_export(self):
        m = Mapper(W)
        for pos, b in W.items():
            self.assertIsNotNone(m.state(pos), (pos, b.name))
        self.assertFalse(m.unmapped)
        x, z, facing = INFO['hives'][0]
        mid, props = m.state((x, K.HIVE_Y, z))[:2]
        self.assertEqual(mid.split(':')[-1], 'beehive')
        self.assertEqual(props['facing'], {'-z': 'north', '+z': 'south'}[facing])
        mid, props = m.state((x, K.CAMPFIRE_Y, z))[:2]
        self.assertEqual(props['lit'], 'true')
        (tx, tz), tn = next(iter(K.TALL_FLOWERS.items()))
        self.assertEqual(m.state((tx, 0, tz))[1]['half'], 'lower')
        self.assertEqual(m.state((tx, 1, tz))[1]['half'], 'upper')


if __name__ == '__main__':
    unittest.main()
