"""Path proposal checks: ten distinct proposals; every one is 5 wide with a 3-wide walk
(USER) on the same cells, flush (every path cell's top is one full block at the same
level, nothing stands on the walk), its posts and markers stand only on edge rows, its
only wall blocks are lone lantern-post shafts (no fence or rail runs), nothing it lays
below grade is above walking level, and every block exports.

    python -m unittest scenes/greymantle/path/test_proposals.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..')))

import proposals as S          # noqa: E402
import proposals_kit as PK     # noqa: E402

_CACHE = {}
FENCES = ('_wall', '_fence')


def built(prop):
    if prop.num not in _CACHE:
        _CACHE[prop.num] = S.build(prop)
    return _CACHE[prop.num]


class Proposals(unittest.TestCase):
    def test_ten_distinct(self):
        self.assertEqual([p.num for p in S.PROPOSALS], list(range(1, 11)))
        self.assertEqual(len({p.key for p in S.PROPOSALS}), 10)
        self.assertEqual(len({p.name for p in S.PROPOSALS}), 10)
        surfaces = set()
        for prop in S.PROPOSALS:
            p, _ = built(prop)
            sig = tuple(sorted((c, p.w.get(c[0], PK.WALK - 1, c[1]).name) for c in p.cells))
            sig += tuple(sorted(p.posts)) + tuple(sorted(p.markers)) + tuple(sorted(p.side.items()))
            surfaces.add(hash(sig))
        self.assertEqual(len(surfaces), 10, 'two proposals lay the same blocks')

    def test_widths(self):
        p = PK.Piece()
        for x in range(PK.RUN_X0, PK.CORNER[0] - PK.K.HALF):      # the straight run
            col = sorted(c for c in p.cells if c[0] == x)
            self.assertEqual(len(col), 5, x)
            self.assertEqual(len([c for c in col if c in p.walk]), 3, x)
            self.assertEqual([c in p.edge for c in col], [True, False, False, False, True], x)
        for z in range(PK.CORNER[1] + PK.K.HALF + 1, PK.BRANCH_Z1 + 1):   # after the bend
            row = sorted(c for c in p.cells if c[1] == z)
            self.assertEqual(len(row), 5, z)
            self.assertEqual(len([c for c in row if c in p.walk]), 3, z)

    def test_flush(self):
        for prop in S.PROPOSALS:
            p, _ = built(prop)
            for (x, z) in p.cells:
                b = p.w.get(x, PK.WALK - 1, z)
                self.assertIsNotNone(b, (prop.num, x, z))
                self.assertNotIn('slab', b.name, (prop.num, x, z))
                self.assertNotIn('stairs', b.name, (prop.num, x, z))
                if (x, z) in p.walk:      # the walk is open: nothing on it
                    for y in range(PK.WALK, PK.WALK + 5):
                        self.assertIsNone(p.w.get(x, y, z), (prop.num, x, y, z))

    def test_posts_on_edge_rows_only(self):
        for prop in S.PROPOSALS:
            p, _ = built(prop)
            self.assertTrue(p.posts, prop.num)
            self.assertLessEqual(p.posts | p.markers, p.edge, prop.num)
            for (x, y, z), b in p.w.items():
                if y >= PK.WALK:
                    self.assertIn((x, z), p.posts | p.markers, (prop.num, x, y, z, b.name))

    def test_lanterns_on_zero_lines(self):
        for prop in S.PROPOSALS:
            p, _ = built(prop)
            for c in p.posts:
                self.assertTrue(p.on_line(c, PK.POST_EVERY) or c == p.outer_corner(), (prop.num, c))
                self.assertEqual(p.w.get(c[0], PK.WALK + 3, c[1]).name, 'lantern', (prop.num, c))
            for c in p.markers:
                self.assertTrue(p.on_line(c, PK.MARK_EVERY), (prop.num, c))
                self.assertIsNone(p.w.get(c[0], PK.WALK + 1, c[1]), (prop.num, c))

    def test_no_fence_or_rail_runs(self):
        for prop in S.PROPOSALS:
            p, _ = built(prop)
            for (x, y, z), b in p.w.items():
                if b.name.endswith(FENCES):
                    self.assertIn((x, z), p.posts, (prop.num, x, y, z))
                    for dx, dz in PK.K.DIRS:   # a lone shaft: no wall beside it
                        n = p.w.get(x + dx, y, z + dz)
                        self.assertFalse(n and n.name.endswith(FENCES), (prop.num, x, y, z))

    def test_side_treatment_below_grade(self):
        for prop in S.PROPOSALS:
            p, _ = built(prop)
            for (x, y, z) in p.side:
                self.assertLess(y, PK.WALK - 1, (prop.num, x, y, z))

    def test_every_block_exports(self):
        from blockrender.states import Mapper
        for prop in S.PROPOSALS:
            w = built(prop)[0].w
            m = Mapper(w)
            for pos, b in w.items():
                self.assertIsNotNone(m.state(pos), (prop.num, pos, b.name))
            self.assertFalse(m.unmapped, prop.num)


if __name__ == '__main__':
    unittest.main()
