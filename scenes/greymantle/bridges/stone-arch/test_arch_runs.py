"""Arch runs checks (arch_runs.py).

Derek's column runs, counting 1..17 across the opening: 8-10 slab, 6-7/11-12 block,
4-5/13-14 slab, each run half a block lower, mirrored, the keystone above column 9;
then upside-down stairs at 2, 3, 15, 16 (Derek: "2,3 and 15,16 should be a stair"),
low half outward, and the jamb stairs at 1 and 17, in two drop sequences: gentle (half a
block per half column) and steep (2 blocks per column, the jamb stair on the springing
line). Both stay inside the study arch's masonry box, keep its crown and springing line, and
leave the bridge builds' pinned digests unchanged.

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

# left half, columns 4..9 of 17 (Derek's): the soffit underside (left, right half)
DEREK = [(67.5, 67.5), (67.5, 67.5), (68, 68), (68, 68), (68.5, 68.5), (68.5, 68.5)]
# columns 1..3, each shape
STEEP_LEFT = {'gentle': [(65, 65.5), (66, 66.5), (67, 67.5)],
              'steep': [(63, 63.5), (65, 65.5), (67, 67.5)]}
DEREK_KINDS = {4: 'slab', 5: 'slab', 6: 'block', 7: 'block', 8: 'slab', 9: 'slab'}
STEEP_KINDS = {v: {1: 'stair', 2: 'stair', 3: 'stair'} for v in ('gentle', 'steep')}


def build(version):
    w = World()
    return w, R.runs_piece(w, 0, version)


def kinds(info):
    return [p[0] for p in info['pieces']]


class Outline(unittest.TestCase):
    def test_levels(self):
        for v in R.VERSIONS:
            with self.subTest(version=v):
                left = STEEP_LEFT[v] + DEREK
                bots = [b for b, _ in R.soffits(v)]
                self.assertEqual(len(bots), 17)
                self.assertEqual(bots[:9], left)
                self.assertEqual(bots, left + [b[::-1] for b in left[:8][::-1]])   # mirrored

    def test_dereks_columns_unchanged(self):
        a, b = ([b for b, _ in R.soffits(v)] for v in R.VERSIONS)
        self.assertEqual(a[3:14], b[3:14])                       # columns 4..14 the same in both
        self.assertEqual(a[3:14], DEREK + [x[::-1] for x in DEREK[:5][::-1]])

    def test_column_table(self):
        self.assertEqual(R.side_widths(), (2, 2, 2, 1, 1, 1))
        self.assertEqual([c for c, _ in R.COLUMNS], [(8, 10), (6, 7), (4, 5)])
        self.assertEqual([R.cols_text(k) for k in range(6)],
                         ['8\u201310', '6\u20137 / 11\u201312', '4\u20135 / 13\u201314',
                          '3 / 15', '2 / 16', '1 / 17'])

    def test_run_lengths(self):
        for v in R.VERSIONS:
            _, info = build(v)
            spans = R.run_spans(info)
            self.assertEqual([b - a + 1 for _, a, b in spans], [2, 2, 2, 1, 1, 1])  # centre + 8 = 9
            runs = [k for _, k in info['cols']]
            self.assertEqual(runs, [5, 4, 3, 2, 2, 1, 1, 0, 0, 0, 1, 1, 2, 2, 3, 4, 5])

    def test_pieces(self):
        for v in R.VERSIONS:
            with self.subTest(version=v):
                _, info = build(v)
                got = dict(enumerate(kinds(info), 1))
                for c, piece in {**DEREK_KINDS, **STEEP_KINDS[v]}.items():
                    self.assertEqual(got[c], piece, c)
                    self.assertEqual(got[R.mirror(c)], piece, c)
                for (a, b), piece in R.COLUMNS:     # the table's pieces, both sides
                    for c in range(a, b + 1):
                        self.assertEqual(got[c], piece)
                # the labels name the piece
                for j, (_, text) in enumerate(R.STEEP[v]):
                    self.assertTrue(text.startswith(('jamb ' if j == 2 else '') + got[3 - j]), text)

    def test_dereks_runs_half_a_block(self):
        _, info = build('gentle')
        lv = {}
        for (a, b), k in info['cols'][info['n'] // 2:]:
            lv.setdefault(k, max(a, b))
        self.assertEqual([lv[k] - lv[k + 1] for k in range(2)], [0.5] * 2)
        self.assertEqual(lv[0], R.CROWN_SOFFIT)

    def test_steeper_after_the_pattern(self):
        """Columns 3 to 1 drop faster (by their mean underside) than Derek's half
        block per run: column 3's inner half is level with column 4, then gentle drops
        a block per column (half a block per half column), steep 2 blocks per column.
        Steep's jamb stair sits on the springing line."""
        want = {'gentle': [0.25, 1.0, 1.0], 'steep': [0.25, 2.0, 2.0]}
        for v in R.VERSIONS:
            mean = [sum(b) / 2 for b, _ in R.soffits(v)][:4][::-1]     # columns 4, 3, 2, 1
            drops = [mean[i] - mean[i + 1] for i in range(3)]
            self.assertEqual(drops, want[v])
            self.assertTrue(all(d > R.HALF_STEP for d in drops[1:]), (v, drops))
            self.assertGreater(sum(drops), 3 * R.HALF_STEP)            # than continuing the pattern
        self.assertEqual(min(R.soffits('steep')[0][0]), R.SPRING)
        self.assertEqual(min(R.soffits('gentle')[0][0]), R.SPRING + 2)
        self.assertLess(sum(R.soffits('steep')[0][0]), sum(R.soffits('gentle')[0][0]))
        # gentle: every half column half a block below the one inside it, 4 to 1
        halves = [h for b, _ in R.soffits('gentle')[:4] for h in b]         # 1L, 1R .. 4L, 4R
        self.assertEqual(halves, [65, 65.5, 66, 66.5, 67, 67.5, 67.5, 67.5])
        for v in R.VERSIONS:                                               # 3's inner half = 4
            self.assertEqual(R.soffits(v)[2][0][1], R.soffits(v)[3][0][0])

    def test_jambs_keystone_and_faces(self):
        p = K.PALETTE
        for v in R.VERSIONS:
            w, info = build(v)
            n, top = info['n'], info['top']
            self.assertEqual(top[n // 2], S.CROWN_TOP + 1)                    # keystone row y=69
            for z in (0, S.DEPTH - 1):
                self.assertEqual(w.get(n // 2, top[n // 2], z).name, p['feature'])
                for x, facing in ((0, '-x'), (n - 1, '+x')):
                    b = w.get(x, top[x] - 1, z)
                    self.assertEqual((b.name, b.props.get('facing'), b.props.get('half')),
                                     (S.SPRINGER, facing, 'top'))
                for x in (-1, n):                                             # the jamb ring
                    for y in range(info['spring'], top[0] + 1):
                        self.assertEqual(w.get(x, y, z).name, p['accent_a'], (v, x, y))
                for x, facing in ((1, '-x'), (2, '-x'), (n - 2, '+x'), (n - 3, '+x')):
                    b = w.get(x, top[x] - 1, z)                               # 2, 3, 15, 16: diorite
                    self.assertEqual((b.name, b.props.get('facing'), b.props.get('half')),
                                     (S.FACE_STAIRS, facing, 'top'), (v, x))
                    self.assertEqual(w.get(x, top[x], z).name, p['accent_a'])  # the ring above
            for z in range(1, S.DEPTH - 1):
                self.assertEqual(w.get(0, top[0] - 1, z).name, S.SOFFIT_STAIRS)
                for x, facing in ((1, '-x'), (2, '-x'), (n - 2, '+x'), (n - 3, '+x')):
                    b = w.get(x, top[x] - 1, z)                               # stone-brick stairs
                    self.assertEqual((b.name, b.props.get('facing'), b.props.get('half')),
                                     (S.SOFFIT_STAIRS, facing, 'top'), (v, x))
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
        for v in R.VERSIONS:
            with self.subTest(version=v):
                w, info = build(v)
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
