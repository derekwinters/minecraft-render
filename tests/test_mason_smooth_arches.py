"""Tests for Mason's smooth arches (blockrender/mason/bridge.py,
`arches: 3, 13 wide, smooth`): step 106.

    python -m pytest -q tests/test_mason_smooth_arches.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.bridge import smooth_soffits                     # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
CHOSEN = os.path.join(ROOT, 'scenes', 'greymantle', 'bridges', 'stone-arch')


class Step106SmoothArches(unittest.TestCase):
    """Openings stepped in half blocks: slabs and blocks in runs from the crown, stairs to the springing."""
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step106_smooth_arches.mason'))
        self.a, self.w, self.x = self.b.arches, self.b.world, self.b.box

    def test_the_profile_as_read(self):
        self.assertTrue(self.a.smooth)
        self.assertEqual(smooth_soffits(13, 4.5),
                         [(0, 0.5), (2.5, 3), (3.5, 4), (4, 4), (4, 4), (4.5, 4.5), (4.5, 4.5), (4.5, 4.5),
                          (4, 4), (4, 4), (4, 3.5), (3, 2.5), (0.5, 0)])

    def test_the_pieces_on_the_face_and_between(self):
        w, x0, z0 = self.w, self.a.spans[0][0], self.x.z0
        mid = x0 + 6
        self.assertEqual((w.get(mid, 4, z0).name, w.get(mid, 4, z0).props['half']), ('polished_diorite_slab', 'top'))
        self.assertEqual(w.get(mid, 4, z0 + 2).name, 'stone_brick_slab')
        self.assertEqual(w.get(mid, 5, z0).name, 'polished_diorite')       # the ring over the crown
        self.assertIsNone(w.get(mid, 3, z0 + 2))
        self.assertIsNone(w.get(x0 + 3, 3, z0 + 2))                         # a run of whole blocks, open under
        self.assertEqual(w.get(x0 + 3, 4, z0).name, 'polished_diorite')
        st = w.get(x0 + 1, 2, z0 + 2)                                       # a stair, low to the outside
        self.assertEqual((st.name, st.props['facing'], st.props['half']), ('stone_brick_stairs', '-x', 'top'))
        jamb = w.get(x0 + 12, 0, z0)                                        # the right jamb on the springing line
        self.assertEqual((jamb.name, jamb.props['facing']), ('polished_diorite_stairs', '+x'))
        self.assertEqual({w.get(x0 - 1, y, z0).name for y in (0, 1)}, {'polished_diorite'})   # up the side

    def test_the_chosen_arch_exactly(self):
        sys.path.insert(0, CHOSEN)
        import arch_kit as K
        self.assertEqual(smooth_soffits(17, 5.5), [bot for bot, _ in K.chosen_soffits(0)])

    def test_unsaid_arches_unchanged(self):
        plain = compile_text('site: 3x1 chunks\nbridge: 41 long, 5 wide, 7 high\narches: 3, 9 wide\n')
        self.assertFalse(plain.arches.smooth)
        self.assertFalse([b for b in plain.world.blocks.values() if b.name.endswith('_slab')])   # whole steps only

    def test_errors(self):
        with self.assertRaises(MasonError) as e:
            compile_text('bridge: 15 long, 5 wide, 6 high\narches: 1, 4 wide, smooth\n')
        self.assertIn('at least 5 wide', str(e.exception))


if __name__ == '__main__':
    unittest.main()
