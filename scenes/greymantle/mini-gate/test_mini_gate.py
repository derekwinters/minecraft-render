"""Mini gate checks, for all three forms (A seam-tower conversion, B gate tower, B2 wall
gate): the passage lines up with the 4-wide lane between two plots on both sides (gravel
straight through), a rider has 3 clear rows and the passage is 4 high under its keys, the
curtain walk stays continuous over it, no block in the passage is dark enough for mobs to
spawn (block light above 0), every block exports to a vanilla block; A keeps the seam
tower (only the expected few blocks change, nothing above the ground storey), B stays in
the curtain band except its machicolation over the lane, and the staked ward 2 shares ward
1's east curtain without touching it.

    python -m unittest scenes/greymantle/mini-gate/test_mini_gate.py
"""
import copy
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import mini_gate_kit as K                            # noqa: E402
from blockrender.states import Mapper                # noqa: E402

WD = K.ward()


def _a():
    w, own, _ = K.stretch(WD, K.TOWER_SEAM)
    before = copy.deepcopy(w)
    info = K.convert_seam_tower(w, WD)
    WD.style.weather(w)
    return before, w, info, own


def _b():
    w, _, _ = K.stretch(WD, K.GATE_SEAM, ids=(), skip=[K.gate_box(WD, K.GATE_SEAM)])
    info = K.gate_tower(w, WD, K.GATE_SEAM)
    WD.style.weather(w)
    return w, info


def _b2():
    w, _, _ = K.stretch(WD, K.GATE_SEAM, ids=())
    before = copy.deepcopy(w)
    info = K.wall_gate(w, WD, K.GATE_SEAM)
    WD.style.weather(w)
    return before, w, info


A = _a()
B = _b()
B2 = _b2()
FORMS = {'A': (A[1], A[2]), 'B': B, 'B2': (B2[1], B2[2])}


class TestMiniGate(unittest.TestCase):
    def test_lane_through(self):
        for n, (w, info) in FORMS.items():
            with self.subTest(form=n):
                self.assertTrue(K.lane_through(w, WD, info))

    def test_headroom(self):
        for n, (w, info) in FORMS.items():
            with self.subTest(form=n):
                self.assertEqual(K.clear_rows(w, WD, info), (K.PASS_H - 1, K.PASS_H))

    def test_walk_continuous(self):
        for n, (w, info) in FORMS.items():
            u0, u1 = info['box'][:2]
            with self.subTest(form=n):
                self.assertTrue(K.walk_continuous(w, WD, u0 - 4, u1 + 4))

    def test_no_dark_cells(self):
        for n, (w, info) in FORMS.items():
            with self.subTest(form=n):
                light = K.light_levels(w, K.passage_cells(WD, info))
                self.assertGreater(min(light.values()), 0)

    def test_exports(self):
        for n, (w, info) in FORMS.items():
            with self.subTest(form=n):
                m = Mapper(w)
                bad = {w.blocks[q].name for q in w.blocks if m.state(q) is None}
                self.assertFalse(bad)

    def test_a_small_change(self):
        """A: the tower is converted, not rebuilt: the expected handful of blocks, all in the
        tower's box (or the torches in front of its two faces), none above the floor slab."""
        before, after, info, own = A
        removed, added, changed = K.diff(before, after)
        self.assertEqual((len(removed), len(added), len(changed)), (15, 15, 32))   # with the walk at g + 7: the passage ceiling (7) under the raised slab
        u0, u1, d0, d1 = info['box']
        cols = {K.ward_xz(WD, u, d) for u in range(u0, u1 + 1) for d in range(d0 - 1, d1 + 2)}
        top = WD.g + WD.style.p.slab_rows(1)[-1] + 1             # under the upper storey
        for q in removed | added | changed:
            self.assertIn((q[0], q[2]), cols)
            self.assertLess(q[1], top + 1)
        self.assertEqual(len(own[K.TOWER_ID]), 346)              # the tower as built (railed)

    def test_a_ladder_out(self):
        _, after, info, _ = A
        u, d = info['ladder']
        x, z = K.ward_xz(WD, u, d)
        g, walk = WD.g, WD.ring_p().wall_walk
        for y in range(0, walk):
            b = after.get(x, g + y, z)
            self.assertTrue(b is None or b.name != 'ladder')
        self.assertEqual(after.get(x, g + walk, z).name, 'ladder')

    def test_b_in_band(self):
        """B: everything but the machicolation (over the lane, 10+ up) and the torches and
        banners on its faces stands in the curtain band d 0..3."""
        w, info = B
        u0, u1, d0, d1 = info['box']
        lanes = K.lane_us(WD)
        for u in range(u0, u1 + 1):
            for d in (d0 - 1, d1 + 1):
                x, z = K.ward_xz(WD, u, d)
                for y in range(0, 16):
                    b = w.get(x, WD.g + y, z)
                    if b is None or b.name in ('torch', 'red_banner'):
                        continue
                    self.assertIn(u, lanes)
                    self.assertGreaterEqual(y, info["top"] - 1)

    def test_b2_only_the_passage(self):
        before, after, info = B2
        removed, added, changed = K.diff(before, after)
        pu0, pu1, d0, d1 = info['passage']
        cols = {K.ward_xz(WD, u, d) for u in range(pu0 - 1, pu1 + 2)
                for d in range(d0 - K.FACE_OUT, d1 + 2)}        # + the field-face texture
        for q in removed | added | changed:
            self.assertIn((q[0], q[2]), cols)
            self.assertLess(q[1], WD.g + WD.style.p.wall_walk)  # the walk itself untouched

    def test_ward2_shares_the_east_curtain(self):
        w1, _, _, _ = WD.build(ids=['seam_right', 'corner_fr', 'corner_br'], curtain=True)
        w2 = K.ward2(WD)
        ww, _, _, _ = w2.build(curtain=True)
        self.assertEqual(w2.ring[0], WD.ring[1] - 3)            # its west side = ward 1's curtain
        rx = range(WD.ring[1] - 3, WD.ring[1] + 1)
        for q, b in ww.blocks.items():
            if q[0] in rx and WD.ring[2] + 6 <= q[2] <= WD.ring[3] - 6:
                self.fail(f'ward 2 builds on ward 1\'s east curtain at {q}')


if __name__ == '__main__':
    unittest.main()
