"""Arch text checks (arch_text.py).

The .arch files in arches/ draw exactly the hand-coded arches: arch_17_final is
arch_runs.py's (Derek's final arch) block for block and matches the spec's table and
front elevation; runs_gentle and runs_steep are arch_runs.py's two earlier stair endings,
runs_reference the smoothing study's slabs-only 17-wide arch. Parsing, mirroring and the
error messages.

    python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_text.py
"""
import os
import sys
import unittest
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_runs as R                                # noqa: E402
import arch_smoothing as S                           # noqa: E402
import arch_text as T                                # noqa: E402
from blockrender import World                        # noqa: E402

DRAFT = """\
arch: 17 wide
ring: diorite
wall: stone bricks
keystone: chiseled, above 9
8-10: slab
6-7: block, down 1/2
4-5: slab, down 1/2
3: stair, down 1/2
2: stair, down 1
1: stair, down 1
"""


def blocks(w):
    return {k: (b.name, tuple(sorted(b.props.items()))) for k, b in w.blocks.items()}


def arch(name):
    return T.load(os.path.join(T.ARCHES, name + '.arch'))


# arch_runs.py's two earlier stair endings (columns 3, 2, 1, (outer, inner) underside),
# before Derek's "Move 2 and 16 up one block"; runs_gentle and runs_steep keep them.
EARLIER = {
    'runs_gentle': ((67, 67.5), (66, 66.5), (65, 65.5)),
    'runs_steep': ((67, 67.5), (65, 65.5), (63, 63.5)),
}

# Derek's final arch, from the spec (arch_17_final.txt): per column 1..17, the piece,
# its facing (None for none), the face block and the underside (left half, right half).
DIORITE, DEEPSLATE = 'polished_diorite', 'deepslate_brick'
FINAL = (
    ('stair', '-x', DEEPSLATE, (63, 63.5)),
    ('stair', '-x', DIORITE, (66, 66.5)),
    ('stair', '-x', DIORITE, (67, 67.5)),
    ('slab', None, DIORITE, (67.5, 67.5)),
    ('slab', None, DIORITE, (67.5, 67.5)),
    ('block', None, DIORITE, (68, 68)),
    ('block', None, DIORITE, (68, 68)),
    ('slab', None, DIORITE, (68.5, 68.5)),
    ('slab', None, DIORITE, (68.5, 68.5)),
    ('slab', None, DIORITE, (68.5, 68.5)),
    ('block', None, DIORITE, (68, 68)),
    ('block', None, DIORITE, (68, 68)),
    ('slab', None, DIORITE, (67.5, 67.5)),
    ('slab', None, DIORITE, (67.5, 67.5)),
    ('stair', '+x', DIORITE, (67.5, 67)),
    ('stair', '+x', DIORITE, (66.5, 66)),
    ('stair', '+x', DEEPSLATE, (63.5, 63)),
)

# The spec's front elevation: one character per half block across (the jamb column, then
# columns 1-17, then the jamb column), per half block up; row label = its bottom y.
ELEVATION = """\
70.0 ######################################
69.5 ######################################
69.0 ######################################
68.5 ######################################
68.0 ################......################
67.5 ############..............############
67.0 #######........................#######
66.5 ######..........................######
66.0 #####............................#####
65.5 ####..............................####
65.0 ####..............................####
64.5 ####..............................####
64.0 ####..............................####
63.5 ####..............................####
63.0 ###................................###
62.5 ##..................................##
"""


def solid(w, xh, yh, z):
    """Is the half-block cell (xh, yh) (in half blocks) of plane z masonry?"""
    b = w.blocks.get((xh // 2, yh // 2, z))
    if b is None:
        return False
    upper, right = yh % 2, xh % 2
    if b.name.endswith('_slab'):
        return bool(upper) if b.props.get('half') == 'top' else not upper
    if b.name.endswith('_stairs'):
        assert b.props.get('half') == 'top', b
        return bool(upper) or right == (b.props['facing'] == '+x')
    return True


class SameAsHandCoded(unittest.TestCase):
    def test_final_is_arch_runs(self):
        hand, text = World(), World()
        R.runs_piece(hand, 0)
        T.build(text, arch('arch_17_final'), x0=0)
        self.assertEqual(blocks(text), blocks(hand))
        self.assertEqual(arch('arch_17_final').bots, [b for b, _ in R.soffits()])

    def test_final_is_gentle_but_column_1(self):
        final, gentle = arch('arch_17_final'), arch('runs_gentle')
        self.assertEqual(final.bots[1:-1], gentle.bots[1:-1])
        self.assertEqual([(r.piece, r.down) for r in final.runs][:-1],
                         [(r.piece, r.down) for r in gentle.runs][:-1])
        self.assertEqual((final.runs[-1].cols, final.runs[-1].piece, final.runs[-1].down), ((1, 17), 'stair', 3))

    def test_earlier_endings(self):
        for name, ends in EARLIER.items():
            with self.subTest(name=name):
                bots = [b for b, _ in R.soffits()]
                for d, (o, i) in enumerate(ends):
                    bots[2 - d], bots[14 + d] = (o, i), (i, o)
                hand, text = World(), World()
                R.soffit_piece(hand, 0, bots)
                T.build(text, arch(name), x0=0)
                self.assertEqual(blocks(text), blocks(hand))
                self.assertEqual(arch(name).bots, bots)

    def test_reference(self):
        hand, text = World(), World()
        S.arch_piece(hand, 0, R.WIDTH, 'slabs')
        T.build(text, arch('runs_reference'), x0=0)
        self.assertEqual(blocks(text), blocks(hand))

    def test_sheet_rows(self):
        text, out = T.sheet()
        self.assertEqual([info['spec'].name for info in out], [n + '.arch' for n in T.SHEET])
        self.assertEqual(T.SHEET[0], 'arch_17_final')
        want = World()
        for info in out:
            T.build(want, info['spec'], x0=info['x0'], dy=info['dy'])
        self.assertEqual(blocks(text), blocks(want))

    def test_draft_is_gentle(self):
        self.assertEqual(T.parse(DRAFT).bots, arch('runs_gentle').bots)

    def test_readme_example_is_final(self):
        text = T.parse(DRAFT.replace('1: stair, down 1\n', '1: stair, down 3\n'))
        self.assertEqual(text.bots, arch('arch_17_final').bots)


class FinalArchSpec(unittest.TestCase):
    """arches/arch_17_final.arch against the spec's table and front elevation."""

    def setUp(self):
        self.w = World()
        self.info = T.build(self.w, arch('arch_17_final'), x0=0)

    def test_columns(self):
        for c, (kind, facing, face, bot) in enumerate(FINAL, 1):
            with self.subTest(column=c):
                x = c - 1
                p = self.info['pieces'][x]
                self.assertEqual((p[0], p[3]), (kind, facing))
                self.assertEqual(self.info['bots'][x], bot)
                for z in (0, S.DEPTH - 1):
                    cell = p[2] if kind != 'block' else p[1]
                    b = self.w.blocks[(x, cell, z)]
                    self.assertTrue(b.name.startswith(face), (z, b.name))
                    if kind != 'block':
                        self.assertEqual(b.props.get('half'), 'top')
                    if facing:
                        self.assertEqual(b.props.get('facing'), facing)

    def test_column_1_closed_above_its_stair(self):
        for x, top in ((0, 66), (16, 66)):                    # columns 1 and 17, up to 2 / 16's stair
            for y in range(64, top + 1):
                for z in range(S.DEPTH):
                    b = self.w.blocks.get((x, y, z))
                    self.assertIsNotNone(b, (x, y, z))
                    if z in (0, S.DEPTH - 1):
                        self.assertEqual(b.name, DIORITE, (x, y, z))

    def test_springing_and_keystone(self):
        self.assertEqual(self.info['spring'], 63)
        for z in (0, S.DEPTH - 1):
            self.assertEqual(self.w.blocks[(8, 69, z)].name, 'chiseled_stone_bricks')
            for x in (7, 9):
                self.assertEqual(self.w.blocks[(x, 69, z)].name, DIORITE)

    def test_front_elevation(self):
        for z in (0, S.DEPTH - 1):
            for line in ELEVATION.splitlines():
                lab, row = line.split()
                yh = int(float(lab) * 2)
                got = ''.join('#' if solid(self.w, xh, yh, z) else '.' for xh in range(-2, 36))
                self.assertEqual(got, row, (z, lab))


class Parsing(unittest.TestCase):
    def test_facts(self):
        s = T.parse(DRAFT, 'a.arch')
        self.assertEqual((s.width, s.ring, s.wall, s.jamb, s.keystone, s.key_cols),
                         (17, 'polished_diorite', 'stone_bricks', 'deepslate_bricks',
                          'chiseled_stone_bricks', (9,)))
        self.assertEqual([r.piece for r in s.runs], ['slab', 'block', 'slab', 'stair', 'stair', 'stair'])
        self.assertEqual([r.down for r in s.runs], [0, Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), 1, 1])

    def test_smallest_file_uses_defaults(self):
        s = T.parse('arch: 3\n2: slab\n1: block, down 1/2\n')
        self.assertEqual((s.ring, s.wall, s.keystone, s.key_cols), ('polished_diorite', 'stone_bricks',
                                                                     'chiseled_stone_bricks', (2,)))
        self.assertEqual(s.bots, [(68.0, 68.0), (68.5, 68.5), (68.0, 68.0)])

    def test_amounts(self):
        for text, want in (('1/2', 0.5), ('half', 0.5), ('1', 1), ('1 1/2', 1.5), ('1.5', 1.5),
                           ('1\u00bd', 1.5), ('2 blocks', 2), ('one', 1), ('0', 0)):
            self.assertEqual(T.parse_amount(text), want, text)
        self.assertIsNone(T.parse_amount('lots'))

    def test_comments_order_and_case(self):
        s = T.parse('# a comment\n8-10: Slab   # crown\nArch: 17 wide\n' + DRAFT.split('8-10: slab\n')[1]
                    .replace('arch: 17 wide\n', ''))
        self.assertEqual(s.bots, arch('runs_gentle').bots)

    def test_labels(self):
        s = arch('runs_gentle')
        self.assertEqual([T.run_label(s, k) for k in range(len(s.runs))],
                         ['8\u201310 slab, keystone above 9', '6\u20137 / 11\u201312 block, half a block lower',
                          '4\u20135 / 13\u201314 slab, half a block lower', '3 / 15 stair, half a block lower',
                          '2 / 16 stair, a block lower', '1 / 17 jamb stair, a block lower'])


class Mirroring(unittest.TestCase):
    def test_left_only_equals_both_sides(self):
        both = DRAFT.replace('6-7:', '6-7 / 11-12:').replace('4-5:', '4-5, 13-14:')
        self.assertEqual(T.parse(both).bots, T.parse(DRAFT).bots)

    def test_right_only_is_mirrored(self):
        right = DRAFT.replace('6-7:', '11-12:')
        self.assertEqual(T.parse(right).bots, T.parse(DRAFT).bots)

    def test_mirror_off(self):
        text = ('arch: 5\nmirror: off\n3: slab\n2: block, down 1/2\n4: block, down 1/2\n'
                '1: stair, down 1\n5: slab, down 1 1/2\n')
        s = T.parse(text)
        self.assertEqual(s.bots, [(67.0, 67.5), (68.0, 68.0), (68.5, 68.5), (68.0, 68.0), (66.5, 66.5)])
        w = World()
        info = T.build(w, s, x0=0)
        self.assertEqual(info['pieces'][0][3], '-x')          # the stair faces into the opening

    def test_stair_faces_into_the_opening(self):
        s = arch('runs_gentle')
        self.assertEqual(R.piece_of(s.bots[2])[3], '-x')
        self.assertEqual(R.piece_of(s.bots[14])[3], '+x')


class Errors(unittest.TestCase):
    def check(self, text, *words):
        with self.assertRaises(T.ArchTextError) as cm:
            T.parse(text, 'x.arch')
        msg = str(cm.exception)
        for wd in words:
            self.assertIn(wd, msg)
        return msg

    def test_unknown_word(self):
        self.check(DRAFT + 'colour: red\n', 'line 11', 'unknown word "colour"')

    def test_unknown_piece(self):
        self.check(DRAFT.replace('2: stair', '2: brick'), 'line 9', 'unknown piece "brick"')

    def test_bad_amount(self):
        self.check(DRAFT.replace('down 1\n', 'down lots\n', 1), 'line 9', '"lots" is not an amount')
        self.check(DRAFT.replace('2: stair, down 1', '2: stair, down 1/3'), 'line 9', 'whole or half')

    def test_overlap(self):
        self.check(DRAFT.replace('3: stair', '3-4: stair'), 'line 8', 'column 4 is already given on line 7')

    def test_missing(self):
        self.check(DRAFT.replace('2: stair, down 1\n', ''), 'no run line gives columns 2, 16')
        self.check('arch: 3\nmirror: off\n2: slab\n1: block, down 1/2\n', 'column 3', 'mirror is off')

    def test_not_mirrored(self):
        self.check(DRAFT.replace('6-7:', '6-7 / 11-13:'), 'line 6', 'not mirrored')

    def test_out_of_range(self):
        self.check(DRAFT.replace('1: stair', '0-1: stair'), 'line 10', 'outside the opening')

    def test_half_offsets(self):
        self.check(DRAFT.replace('2: stair, down 1', '2: stair, down 1/2'), 'line 9', 'whole row')
        self.check(DRAFT.replace('6-7: block', '6-7: slab'), 'line 6', 'half a block under')

    def test_crown_outward(self):
        lines = DRAFT.splitlines()
        lines[5], lines[6] = lines[6], lines[5]               # 4-5 before 6-7
        self.check('\n'.join(lines), 'line 6', 'crown outward')

    def test_no_arch_and_bad_material(self):
        self.check('8-10: slab\n', 'no "arch: N wide"')
        self.check(DRAFT.replace('ring: diorite', 'ring: cheese'), 'line 2', 'not a block')

    def test_below_springing(self):
        self.check(DRAFT.replace('1: stair, down 1', '1: stair, down 4'), 'line 10', 'springing line')


if __name__ == '__main__':
    unittest.main()
