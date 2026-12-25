"""Arch runs checks (arch_runs.py).

Derek's runs: 3 top slabs in the middle, then 3 blocks, 2 slabs, 2 blocks each side,
each run half a block lower, mirrored, a deepslate-brick stair under the outer block
at each jamb, the keystone over the centre; the alternative: the same runs a whole
block lower each (a stair at the head of each run, top slabs after it, a stair at the
jamb). Both stay inside the study arch's masonry box, keep its crown and springing
line, and leave the bridge builds' pinned digests unchanged.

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
HALF_LEFT = [(66, 66.5), (67, 67), (67.5, 67.5), (67.5, 67.5), (68, 68), (68, 68), (68, 68),
             (68.5, 68.5), (68.5, 68.5)]
WHOLE_LEFT = [(65, 65.5), (66, 66.5), (66.5, 66.5), (67, 67.5), (67.5, 67.5), (67.5, 67.5),
              (68, 68.5), (68.5, 68.5), (68.5, 68.5)]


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

    def test_run_lengths(self):
        for step in (R.HALF_STEP, R.WHOLE_STEP):
            _, info = build(step)
            spans = R.run_spans(info)
            self.assertEqual([b - a + 1 for _, a, b in spans], [2, 3, 2, 2])    # centre + 8 = 9
            self.assertEqual([k for k, _, _ in spans], [0, 1, 2, 3])
            runs = [k for _, k in info['cols']]
            self.assertEqual(runs[6:11], [1, 0, 0, 0, 1])                       # the 3-wide middle

    def test_half_runs_are_slab_block_alternating(self):
        _, info = build(R.HALF_STEP)
        self.assertEqual(kinds(info),
                         ['stair', 'block', 'slab', 'slab', 'block', 'block', 'block', 'slab', 'slab',
                          'slab', 'block', 'block', 'block', 'slab', 'slab', 'block', 'stair'])
        # each run half a block lower than the one before
        lv = {}
        for (a, b), k in info['cols'][info['n'] // 2:]:       # centre outward: each run's inner column
            lv.setdefault(k, max(a, b))
        self.assertEqual([lv[k] - lv[k + 1] for k in range(3)], [0.5, 0.5, 0.5])

    def test_whole_runs(self):
        _, info = build(R.WHOLE_STEP)
        self.assertEqual(kinds(info),
                         ['stair', 'stair', 'slab', 'stair', 'slab', 'slab', 'stair', 'slab', 'slab',
                          'slab', 'stair', 'slab', 'slab', 'stair', 'slab', 'stair', 'stair'])
        self.assertEqual([R.CROWN_SOFFIT - k for k in range(4)], [68.5, 67.5, 66.5, 65.5])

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
