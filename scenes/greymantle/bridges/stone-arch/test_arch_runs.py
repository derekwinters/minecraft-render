"""Arch runs checks (arch_runs.py).

Derek's column runs, counting 1..17 across the opening: 8-10 slab, 6-7/11-12 block,
4-5/13-14 slab, continued 2-3/15-16 block and 1/17 the deepslate-brick jamb stair, each
run half a block lower, mirrored, the keystone above column 9; the alternative: the
same columns a whole block lower each (a stair at the head of each run, a slab after
it, a stair at the jamb). Both stay inside the study arch's masonry box, keep its
crown and springing line, and leave the bridge builds' pinned digests unchanged.

    python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_runs.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                 # noqa: E402
import arch_runs as R                                # noqa: E402
import arch_smoothing as S                           # noqa: E402
import test_arch_grid as T                           # noqa: E402
from blockrender import World                        # noqa: E402

# left half, jamb to centre (column 1 .. 9 of 17): the soffit underside (left, right half)
HALF_LEFT = [(66, 66.5), (67, 67), (67, 67), (67.5, 67.5), (67.5, 67.5), (68, 68), (68, 68),
             (68.5, 68.5), (68.5, 68.5)]
WHOLE_LEFT = [(65, 65.5), (65.5, 65.5), (66, 66.5), (66.5, 66.5), (67, 67.5), (67.5, 67.5),
              (68, 68.5), (68.5, 68.5), (68.5, 68.5)]
# column (1..17) -> piece, Derek's runs
HALF_KINDS = {1: 'stair', 2: 'block', 3: 'block', 4: 'slab', 5: 'slab', 6: 'block', 7: 'block',
              8: 'slab', 9: 'slab', 10: 'slab', 11: 'block', 12: 'block', 13: 'slab', 14: 'slab',
              15: 'block', 16: 'block', 17: 'stair'}


def build(step):
    w = World()
    return w, R.runs_piece(w, 0, step)


def kinds(info):
    return [p[0] for p in info['pieces']]


class Outline(unittest.TestCase):
    def test_levels(self):
        for step, left in ((R.HALF_STEP, HALF_LEFT), (R.WHOLE_STEP, WHOLE_LEFT)):
            with self.subTest(step=step):
                bots = [b for b, _ in R.soffits(step)]
                self.assertEqual(len(bots), 17)
                self.assertEqual(bots[:9], left)
                self.assertEqual(bots, left + [b[::-1] for b in left[:8][::-1]])   # mirrored

    def test_column_table(self):
        self.assertEqual(R.side_widths(), (2, 2, 2, 2, 1))
        self.assertEqual([c for c, _ in R.COLUMNS], [(8, 10), (6, 7), (4, 5), (2, 3), (1, 1)])
        self.assertEqual([R.cols_text(k) for k in range(5)],
                         ['8\u201310', '6\u20137 / 11\u201312', '4\u20135 / 13\u201314',
                          '2\u20133 / 15\u201316', '1 / 17'])

    def test_run_lengths(self):
        for step in (R.HALF_STEP, R.WHOLE_STEP):
            _, info = build(step)
            spans = R.run_spans(info)
            self.assertEqual([b - a + 1 for _, a, b in spans], [2, 2, 2, 2, 1])  # centre + 8 = 9
            runs = [k for _, k in info['cols']]
            self.assertEqual(runs, [4, 3, 3, 2, 2, 1, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4])

    def test_half_runs_follow_dereks_columns(self):
        _, info = build(R.HALF_STEP)
        self.assertEqual(dict(enumerate(kinds(info), 1)), HALF_KINDS)
        for (a, b), piece in R.COLUMNS:            # the table's pieces, both sides
            for c in range(a, b + 1):
                self.assertEqual(HALF_KINDS[c], piece)
                self.assertEqual(HALF_KINDS[R.mirror(c)], piece)
        # each run half a block lower than the one inside it (the jamb: its inner half)
        lv = {}
        for (a, b), k in info['cols'][info['n'] // 2:]:
            lv.setdefault(k, max(a, b))
        self.assertEqual([lv[k] - lv[k + 1] for k in range(4)], [0.5] * 4)
        self.assertEqual(lv[0], R.CROWN_SOFFIT)

    def test_whole_runs(self):
        _, info = build(R.WHOLE_STEP)
        self.assertEqual(kinds(info),
                         ['stair', 'slab', 'stair', 'slab', 'stair', 'slab', 'stair', 'slab', 'slab',
                          'slab', 'stair', 'slab', 'stair', 'slab', 'stair', 'slab', 'stair'])

    def test_jambs_keystone_and_faces(self):
        p = K.PALETTE
        for step in (R.HALF_STEP, R.WHOLE_STEP):
            w, info = build(step)
            n, top = info['n'], info['top']
            self.assertEqual(top[n // 2], S.CROWN_TOP + 1)                    # keystone row y=69
            for z in (0, S.DEPTH - 1):
                self.assertEqual(w.get(n // 2, top[n // 2], z).name, p['feature'])
                for x, facing in ((0, '-x'), (n - 1, '+x')):
                    b = w.get(x, top[x] - 1, z)
                    self.assertEqual((b.name, b.props.get('facing'), b.props.get('half')),
                                     (S.SPRINGER, facing, 'top'))
            for z in range(1, S.DEPTH - 1):
                self.assertEqual(w.get(0, top[0] - 1, z).name, S.SOFFIT_STAIRS)
            # the soffit is the same through the depth, cell for cell
            for x in range(n):
                for y in range(info['ylo'], info['yhi'] + 1):
                    solid = [w.get(x, y, z) is not None for z in range(S.DEPTH)]
                    self.assertEqual(len(set(solid)), 1, (x, y))


class InsideTheStudyBox(unittest.TestCase):
    def test_box(self):
        ref = World()
        ri = S.arch_piece(ref, 0, R.WIDTH, 'slabs')
        box = {(x, y, z) for x in range(ri['xa'], ri['xb'] + 1) for y in range(ri['ylo'], ri['yhi'] + 1)
               for z in range(S.DEPTH)}
        self.assertEqual(set(ref.blocks) - box, set())
        for step in (R.HALF_STEP, R.WHOLE_STEP):
            with self.subTest(step=step):
                w, info = build(step)
                self.assertEqual(set(w.blocks) - box, set())
                self.assertEqual(info['spring'], ri['spring'])
                self.assertEqual((info['xa'], info['xb'], info['ylo'], info['yhi']),
                                 (ri['xa'], ri['xb'], ri['ylo'], ri['yhi']))
                # nothing open outside the opening's columns
                for (x, y, z) in box:
                    if x not in info['top']:
                        self.assertIsNotNone(w.get(x, y, z), (x, y, z))


class BridgeUnchanged(unittest.TestCase):
    def test_pinned_digests_after_the_runs(self):
        R.sheet()
        R.sheet(stacked=True)
        for key in list(T.APPROVED)[::7]:
            arch, span, parapet, stepped, dry = key
            openings = K.short(arch) if span == 'short' else K.long(arch)
            w, _ = K.build(openings, arch=arch, parapet=parapet, stepped=stepped, dry=dry)
            self.assertEqual(T.digest(w), T.APPROVED[key], key)
        for (span, stepped, west), want in T.WALL_BODY_7.items():
            w, _ = K.build(T.WALL_SPANS[span], stepped=stepped, grid=True, west_x=west, body='wall')
            self.assertEqual(T.digest(w), want)


if __name__ == '__main__':
    unittest.main()
