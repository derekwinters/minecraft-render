"""Tests for Mason's parapets and tower tops on corbels
(blockrender/mason/roof.py, tower.py, wallrun.py; `roof: flat, stone
bricks, parapet on polished diorite corbels, crenellated`, `tower: ...,
crenellated on polished diorite corbels`, `walk: parapet on deepslate
brick corbels`): steps 112 and 112b.

    python -m pytest -q tests/test_mason_corbelled_tops.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
PLAIN = lambda b: b.name.removeprefix('cracked_').removeprefix('mossy_') if b else None   # noqa: E731


class Step112CorbelledTops(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step112_corbelled_tops.mason.yaml'))
        self.x, self.w = self.b.box, self.b.world

    def test_as_read(self):
        r, t = self.b.roof, self.b.tower
        self.assertEqual((r.parapet, r.crenellated, r.parapet_corbels, r.corbel), (True, True, 'polished_diorite', 0))
        self.assertEqual((t.crenellated, t.top_corbels, t.corbelled), (True, 'polished_diorite', False))

    def test_the_parapet_a_block_out_on_corbels_in_the_top_row(self):
        x, w = self.x, self.w
        top = x.top
        c = w.get(x.x0 + 5, top, x.z1 + 1)               # behind the back wall
        self.assertEqual((c.name, c.props), ('polished_diorite_stairs', {'facing': '-z', 'half': 'top'}))
        self.assertEqual(PLAIN(w.get(x.x0 + 5, top + 1, x.z1 + 1)), 'stone_bricks')   # the parapet on it
        self.assertIsNone(w.get(x.x0 + 5, top + 1, x.z1))                            # the walk over the wall
        self.assertIsNone(w.get(x.x0 + 5, top - 1, x.z1 + 1))                        # no deck edge under it

    def test_it_runs_on_round_the_towers(self):
        x, w = self.x, self.w
        tb = self.b.tower.boxes[0]
        self.assertEqual(w.get(x.x0 - 1, x.top, tb.z1 - 1).name, 'polished_diorite_stairs')   # beside the tower
        self.assertEqual(w.get(tb.x1 + 1, x.top, x.z0 - 1).name, 'polished_diorite_stairs')   # between the towers
        self.assertIsNone(w.get(tb.x0 + 1, x.top + 1, tb.z0 + 1))                     # none inside the tower

    def test_the_towers_tops(self):
        w, tb = self.w, self.b.tower.boxes[0]
        self.assertEqual(w.get(tb.x0 - 1, tb.top, tb.z0 + 1).name, 'polished_diorite_stairs')
        self.assertEqual(PLAIN(w.get(tb.x0 - 1, tb.top + 1, tb.z0 + 1)), 'stone_bricks')        # the parapet
        self.assertEqual(PLAIN(w.get(tb.x0 - 1, tb.top + 2, tb.z0 - 1)), 'stone_bricks')        # a corner merlon
        self.assertIsNone(w.get(tb.x0, tb.top + 2, tb.z0 - 1))                                   # a gap
        self.assertEqual(self.b.tower.roof_y, tb.top + 2)


class RefinementAfterStep112(unittest.TestCase):
    def test_a_wall_runs_towers_and_walk(self):
        b = compile_file(os.path.join(STEPS, 'step112b_corbelled_towers_on_a_wall.mason.yaml'))
        self.assertEqual((b.walk.corbel, b.walk.corbel_block), (1, 'deepslate_bricks'))
        tb, tw = b.towers[0]
        self.assertEqual(tw.top_corbels, 'deepslate_bricks')
        self.assertEqual(b.world.get(tb.x0 - 1, tb.top, tb.z0 + 2).name, 'deepslate_brick_stairs')
        self.assertEqual(PLAIN(b.world.get(tb.x0 - 1, tb.top + 1, tb.z0 + 2)), 'stone_bricks')
        said = compile_text('site: 2x1 chunks\nwall run: 24 long, 4 thick, 6 tall\n'
                            'walk: crenellated, corbelled 1 out, on deepslate brick corbels, railed').world
        self.assertEqual(dict(said.items()), dict(compile_text(
            'site: 2x1 chunks\nwall run: 24 long, 4 thick, 6 tall\n'
            'walk: crenellated, parapet on deepslate brick corbels, railed').world.items()))


class Wording(unittest.TestCase):
    HOUSE = 'site: 1x1 chunks\nbox: 9 wide, 9 deep, 4 tall\nwalls: stone bricks\n'

    def test_spellings(self):
        r = compile_text(self.HOUSE + 'roof: flat, oak, parapet on corbels').roof
        self.assertEqual((r.parapet, r.parapet_corbels), (True, 'yes'))
        r = compile_text(self.HOUSE + 'roof: flat, oak, a parapet on a course of deepslate brick corbels').roof
        self.assertEqual(r.parapet_corbels, 'deepslate_bricks')
        t = compile_text(self.HOUSE + 'roof: flat, oak\ntower: front left, 3 wide, 2 storeys, '
                                      'battlemented on corbels').tower
        self.assertEqual((t.crenellated, t.top_corbels), (True, 'yes'))

    def test_mistakes(self):
        for rest, says in (('roof: flat, oak, parapet on corbels, corbelled 1 out', 'keep one'),
                           ('roof: gable, oak, parapet on corbels', 'only a flat roof'),
                           ('roof: flat, oak, parapet on corbels, parapet on corbels', 'once'),
                           ('roof: flat, oak\ntower: front left, 3 wide, 6 tall, corbelled, crenellated on corbels',
                            'keep one')):
            with self.assertRaises(MasonError, msg=rest) as e:
                compile_text(self.HOUSE + rest)
            self.assertIn(says, str(e.exception))


if __name__ == '__main__':
    unittest.main()
