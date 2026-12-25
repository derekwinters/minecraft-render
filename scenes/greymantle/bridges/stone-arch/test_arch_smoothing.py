"""Arch smoothing study checks (arch_smoothing.py).

The study's curves round to the bridge's whole-row profiles; its stairs-only arch
is the bridge's arch (ring, keystone, springers, soffit stairs) block for block;
the stairs-and-slabs and slabs-only builders change only the top open cell of a
bay column (never open masonry, never fill a lower open cell), place only top
slabs and upside-down stairs there, and every piece they add stays on or above
the ideal curve rounded down to the half block; building the study leaves the
bridge builds' pinned digests unchanged.

    python -m unittest scenes/greymantle/bridges/stone-arch/test_arch_smoothing.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arch_kit as K                                 # noqa: E402
import arch_smoothing as S                           # noqa: E402
import test_arch_grid as T                           # noqa: E402
from blockrender import World                        # noqa: E402

WEATHER = dict(K.WEATHER)
SMOOTH = ('mixed', 'slabs')


def piece(width, mode):
    w = World()
    return w, S.arch_piece(w, 0, width, mode)


def state(b):
    return None if b is None else (b.name, sorted(b.props.items()))


class Curves(unittest.TestCase):
    def test_curves_round_to_the_bridge_profiles(self):
        for width, (_, prof, f) in S.ARCHES.items():
            with self.subTest(width=width):
                if width == S.ARCH_17:
                    want = [max(1, min(K.ARCH_20_RISE if i in {(width - 1) // 2, width // 2}
                                       else K.ARCH_20_RISE - 1, K._r(f(i + 0.5)))) for i in range(width)]
                else:
                    want = [max(1, K._r(f(i + 0.5))) for i in range(width)]
                self.assertEqual(prof, want)

    def test_plans(self):
        self.assertEqual(S.plan(S.ARCHES[7][1], 'mixed'), [None, '-x', 'slab', None, 'slab', '+x', None])
        self.assertEqual(S.plan(S.ARCHES[17][1], 'mixed'),
                         [None, 'slab', None, 'slab', None, 'slab', None, None, 'slab',
                          None, None, 'slab', None, 'slab', None, 'slab', None])
        for width in S.ARCHES:
            self.assertNotIn('-x', S.plan(S.ARCHES[width][1], 'slabs'))
            self.assertNotIn('+x', S.plan(S.ARCHES[width][1], 'slabs'))


class StairsOnlyIsTheBridge(unittest.TestCase):
    """Every non-masonry block of the bridge's arch (and every open cell) is the study's."""

    CASES = {
        S.ARCH_17: dict(openings=K.short(body='wall', bay=20), body='wall', bay=20, parapet_out='flush'),
        S.ARCH_7: dict(openings=K.short(body='wall'), body='wall'),
    }

    def test_match(self):
        for width, kw in self.CASES.items():
            with self.subTest(width=width):
                kw = dict(kw)
                bw, info = K.build(kw.pop('openings'), grid=True, **kw)
                (b0, b1), spring = info['bays'][0], info['springs'][0]
                sw, si = piece(width, 'stairs')
                self.assertEqual(si['spring'], spring)
                for i in range(-1, width + 1):
                    for y in range(spring, spring + max(si['prof']) + 1):
                        for z in range(S.DEPTH):
                            a = bw.get(b0 + i + info['ox'], y, z)
                            b = sw.get(i, y, z)
                            if a is not None and b is not None and a.name in WEATHER and b.name in WEATHER:
                                continue
                            self.assertEqual(state(a), state(b), (i, y, z))


class SmoothingStaysInTheOutline(unittest.TestCase):
    def test_only_top_open_cells_change(self):
        for width in S.ARCHES:
            ref, ri = piece(width, 'stairs')
            for mode in SMOOTH:
                with self.subTest(width=width, mode=mode):
                    w, info = piece(width, mode)
                    self.assertEqual(info['top'], ri['top'])
                    cells = set(ref.blocks) | set(w.blocks)
                    for (x, y, z) in cells:
                        a, b = ref.get(x, y, z), w.get(x, y, z)
                        if state(a) == state(b):
                            continue
                        self.assertIn(x, info['top'], (x, y, z))           # only inside the opening
                        self.assertEqual(y, info['top'][x] - 1, (x, y, z))  # only the top open cell
                        if b is not None:
                            self.assertEqual(b.props.get('half'), 'top')
                            self.assertIn(b.name, (S.FACE_SLAB, S.FACE_STAIRS, S.SOFFIT_SLAB,
                                                   S.SOFFIT_STAIRS, S.SPRINGER, S.SPRINGER_SLAB))
                    for x, t in info['top'].items():                      # masonry never opened
                        for y in range(t, info['yhi'] + 1):
                            for z in range(S.DEPTH):
                                self.assertIsNotNone(w.get(x, y, z), (x, y, z))
                        for y in range(info['ylo'], t - 1):              # lower cells stay open
                            for z in range(S.DEPTH):
                                self.assertIsNone(w.get(x, y, z), (x, y, z))

    def test_never_below_the_half_block_curve(self):
        for width, (_, prof, f) in S.ARCHES.items():
            for mode in SMOOTH:
                with self.subTest(width=width, mode=mode):
                    _, info = piece(width, mode)
                    pieces = {i: s for i, s in enumerate(info['shapes']) if s is not None}
                    if mode == 'slabs':
                        pieces.update(info['jambs'])   # slabs only: the jamb slabs too
                    for i, s in pieces.items():
                        for hf, bot in enumerate(S.bottoms(s, prof[i])):
                            self.assertGreaterEqual(bot, S.curve_floor(f, i, hf) - S.EPS, (i, hf))
                            self.assertGreaterEqual(bot, prof[i] - 1)


class BridgeUnchanged(unittest.TestCase):
    def test_pinned_digests_after_the_study(self):
        for width in S.ARCHES:
            S.sheet(width)
            S.sheet(width, stacked=True)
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
