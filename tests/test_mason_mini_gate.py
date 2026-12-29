"""The mini gate in Mason.

scenes/greymantle/mini-gate/: form A (mini_gate.mason.yaml, the east seam
tower opened into a gate), B (mini_gate_b.mason.yaml, a gate tower in the
curtain) and B2 (mini_gate_b2.mason.yaml, a passage through the curtain),
each on a stretch of ward 1's east curtain in the kit's local frame moved by
mini_gate_kit.FILE_SHIFT; the wall as built under each
(mini_gate_as_built, mini_gate_b_as_built.mason.yaml) for the change lists.
scenes/jarngard/ward2/ward1_curtain_gate.variant.toml, ward 1's ring with
gate B in its west curtain, which ward 2 stamps.
tests/fixtures/mason/mini_gate_form.mason, form A in the general wall run
words, kept for those words' tests.

    python -m pytest -q tests/test_mason_mini_gate.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GATE = os.path.join(ROOT, 'scenes', 'greymantle', 'mini-gate')
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)

import mini_gate_kit as K                               # noqa: E402
from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.load import load                 # noqa: E402

plain = lambda name: name.removeprefix('mossy_').removeprefix('cracked_')   # noqa: E731


def build(name):
    return compile_file(os.path.join(GATE, name))


def at(b, x, y, z):
    blk = b.world.get(x, y, z)
    return blk and plain(blk.name)


class FormA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b, cls.before = build('mini_gate.mason.yaml'), build('mini_gate_as_built.mason.yaml')

    def test_the_seam_tower_on_the_seam(self):
        (t, tw), = self.b.towers
        dx, _, dz = K.FILE_SHIFT
        self.assertEqual((t.x0 - dx, t.x1 - dx, t.z0 - dz), (-2, 1, -2))   # 4 wide, 2 out, local x -2..1
        self.assertEqual(sorted({c[0] - dx for c in self.b.passage.cells}), [-1, 0])   # the 2 inside columns

    def test_the_passage(self):
        b = self.b
        for y in range(3):
            self.assertIsNone(b.world.get(14, y + 1, 10))               # 4 high, through the tower
        self.assertEqual(at(b, 13, 4, 6), 'chiseled_stone_bricks')      # the keys on the old field face
        self.assertEqual(at(b, 13, 3, 7), 'iron_bars')                  # the portcullis a block in
        self.assertEqual(at(b, 13, 0, 8), 'spruce_fence_gate')          # on the old field-face line

    def test_the_ladder_starts_at_the_first_floor(self):
        self.assertEqual(at(self.before, 13, 0, 7), 'ladder')          # as built: from the ground up
        self.assertEqual(at(self.b, 13, 5, 7), 'stone_bricks')          # the floor hole closed
        self.assertEqual(at(self.b, 13, 7, 7), 'ladder')

    def test_only_the_tower_changes(self):
        a, b = self.before.world.blocks, self.b.world.blocks
        changed = {q for q in set(a) | set(b) if (a.get(q) and plain(a[q].name)) != (b.get(q) and plain(b[q].name))}
        self.assertTrue(changed)
        self.assertTrue(all(11 <= x <= 16 and 5 <= z <= 12 for x, _, z in changed))
        self.assertFalse([q for q in changed if q[1] >= 7])            # the walk and upper storey untouched


class FormB(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = build('mini_gate_b.mason.yaml')

    def test_the_gate_tower_in_the_curtain_band(self):
        (t, tw), = self.b.towers
        self.assertEqual((t.x0, t.x1, t.z0, t.z1), (10, 17, 8, 11))   # 8 long (B_LEN), flush, 4 deep
        self.assertEqual(t.x1 - t.x0 + 1, K.B_LEN)
        self.assertTrue(tw.solid_below)

    def test_the_passage_and_gate_room(self):
        b = self.b
        self.assertEqual(sorted({c[0] for c in b.passage.cells}), [12, 13, 14, 15])   # B_PASS_W on the seam
        self.assertEqual(at(b, 11, 2, 9), 'stone_bricks')                # a solid pier
        self.assertIsNone(b.world.get(12, 8, 10))                        # the gate room over it
        self.assertEqual(at(b, 11, 7, 9), 'ladder')                      # up to the deck
        self.assertEqual(at(b, 13, 11, 8), 'deepslate_bricks')           # the band under the deck

    def test_the_machicolation_and_banners_on_both_faces(self):
        b = self.b
        for z, f in ((7, '+z'), (12, '-z')):
            blk = b.world.get(13, 10, z)
            self.assertEqual((blk.name, blk.props['facing']), ('polished_diorite_stairs', f))
            self.assertEqual(at(b, 12, 12, z), 'stone_bricks')           # a merlon every 3
            self.assertEqual(b.world.get(13, 8, z).name, 'red_banner')

    def test_the_parapet_stops_at_the_tower(self):
        self.assertIsNone(self.b.world.get(13, 7, 7))
        self.assertEqual(at(self.b, 9, 7, 7), 'stone_bricks')


class FormB2(unittest.TestCase):
    def test_a_passage_through_the_curtain(self):
        b = build('mini_gate_b2.mason.yaml')
        self.assertFalse(b.towers)
        self.assertEqual(sorted({c[0] for c in b.passage.cells}), [12, 13, 14, 15])
        self.assertIsNone(b.world.get(13, 1, 10))
        self.assertEqual(at(b, 13, 5, 10), 'stone_bricks')              # the walk carried on the curtain
        for y in range(0, 5):                                            # the field face cleared below the corbels
            self.assertIsNone(b.world.get(14, y, 7))
        self.assertEqual(at(b, 14, -1, 7), 'gravel')                     # the lane where it stood


class ChangeList(unittest.TestCase):
    def test_the_work_from_the_wall_as_built(self):
        from blockrender.mason.cli import build as mason_build
        with tempfile.TemporaryDirectory() as out:
            mason_build([os.path.join(GATE, 'mini_gate.mason.yaml')], out=out, views=[], quiet=True)
            with open(os.path.join(out, 'mini_gate_3d', 'mini_gate_a_changes.txt')) as f:
                text = f.read()
        self.assertIn('TAKE OUT (15 blocks', text)                       # the door pair, its head, the ladder, the face
        self.assertIn('PLACE (47 blocks', text)


class Ward2Ring(unittest.TestCase):
    def test_ward_1s_ring_with_gate_b(self):
        ring = compile_file(os.path.join(ROOT, 'scenes', 'greymantle', 'curtain.mason.yaml'))
        gate = load(os.path.join(ROOT, 'scenes', 'jarngard', 'ward2', 'ward1_curtain_gate.variant.toml'))
        towers = [(t.x0, t.x1, t.z0, t.z1) for t, _ in gate.towers]
        self.assertEqual(len(towers), len(ring.towers) + 1)
        self.assertIn((22, 25, 36, 43), towers)                          # the west curtain's first seam
        self.assertEqual(gate.passage.side, 'left')
        west = lambda q: q[0] <= 28                                      # noqa: E731  its slits move round the gate
        a = {q: b.name for q, b in ring.world.blocks.items() if not west(q)}
        b = {q: b.name for q, b in gate.world.blocks.items() if not west(q)}
        self.assertEqual(a, b)                                           # the other sides as ward 1's


class GeneralWords(unittest.TestCase):
    """The fixture: form A in the general wall run words."""
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(HERE, 'fixtures', 'mason', 'mini_gate_form.mason'))

    def test_the_stretch(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0), (2, 29, 8))
        self.assertEqual((self.b.run.thick, self.b.run.height), (4, 6))

    def test_the_seam_tower_opened(self):
        (t, tw), = self.b.towers
        self.assertEqual((t.x0, t.x1, t.z0), (14, 17, 6))
        self.assertEqual(tw.out_by, 2)
        self.assertEqual(sorted({c[0] for c in self.b.passage.cells}), [15, 16])
        self.assertTrue(self.b.passage.portcullis)

    def test_the_wall_rail_and_lantern_posts(self):
        w, walk = self.b.world, self.b.walk
        self.assertEqual((walk.top_rail, walk.posts, walk.lanterns, walk.start), ('wall', 5, 10, 1))
        z = self.b.box.z0 - 1
        self.assertEqual(w.get(5, 7, z).name, 'stone_brick_wall')
        self.assertEqual(w.get(3, 10, z).name, 'lantern')


if __name__ == '__main__':
    unittest.main()
