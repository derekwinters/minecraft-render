"""Tests for Mason's copings and parapets more than a row tall
(blockrender/mason/roof.py, tower.py, wallrun.py, bridge.py; `roof: flat,
oak, parapet, crenellated, polished diorite coping`, `tower: ...,
crenellated, stone brick coping`, `walk: crenellated, polished diorite
coping`, `parapet 2 tall`): steps 111 and 111b (#210).

    python -m pytest -q tests/test_mason_coping.py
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


class Step111Coping(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step111_coping.mason.yaml'))
        self.x, self.w = self.b.box, self.b.world

    def test_as_read(self):
        self.assertEqual((self.b.roof.coping, self.b.roof.parapet_rows), ('polished_diorite', 1))
        self.assertEqual(self.b.tower.coping, 'stone_bricks')

    def test_on_each_merlon_and_between(self):
        x, w = self.x, self.w
        y = x.top + 1                                    # the parapet's row
        for cx in range(x.x0 + 3, x.x1 - 2):             # along the front, clear of the towers
            d = min(cx - x.x0, x.x1 - cx)
            if d % 2 == 0:                               # a merlon, the coping on it
                self.assertEqual([PLAIN(w.get(cx, y + k, x.z0)) for k in range(3)],
                                 ['stone_bricks', 'stone_bricks', 'polished_diorite_slab'], cx)
            else:
                self.assertEqual([PLAIN(w.get(cx, y + k, x.z0)) for k in range(3)],
                                 ['stone_bricks', 'polished_diorite_slab', None], cx)

    def test_the_towers_merlons_alone(self):
        w, tb = self.w, self.b.tower.box
        y = tb.top + 1
        self.assertEqual(PLAIN(w.get(tb.x0, y + 1, tb.z0)), 'stone_brick_slab')   # on a corner merlon
        self.assertIsNone(w.get(tb.x0 + 1, y, tb.z0))                            # a gap between: nothing in it
        self.assertIsNone(w.get(tb.x0 + 1, y + 1, tb.z0))


class RefinementAfterStep111(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step111b_parapet_two_tall.mason.yaml'))
        self.x, self.w = self.b.box, self.b.world

    def test_two_rows_and_a_coping_round_the_terraces_and_the_top(self):
        x, w = self.x, self.w
        self.assertEqual(self.b.roof.parapet_rows, 2)
        y = x.storey_base(1)                             # the first terrace's parapet, over its floor
        self.assertEqual([PLAIN(w.get(x.x0 + 4, y + k, x.z0)) for k in range(4)],
                         ['stone_bricks', 'stone_bricks', 'polished_diorite_slab', None])
        top = x.storey_box(x.storeys - 1)
        self.assertEqual([PLAIN(w.get(top.x0 + 2, top.top + k, top.z0)) for k in range(1, 4)],
                         ['stone_bricks', 'stone_bricks', 'polished_diorite_slab'])


class CopingWording(unittest.TestCase):
    HOUSE = 'site: 1x1 chunks\nbox: 9 wide, 9 deep, 4 tall\nwalls: stone bricks\nroof: '
    RUN = 'site: 2x1 chunks\nwall run: 24 long, 4 thick, 6 tall\nwalk: '

    def test_spellings(self):
        for said, got in (('coping', 'yes'), ('coped', 'yes'), ('coped with polished diorite', 'polished_diorite'),
                          ('a coping of deepslate bricks', 'deepslate_bricks'), ('stone brick slab coping', 'stone_brick_slab')):
            self.assertEqual(compile_text(self.HOUSE + 'flat, oak, parapet, ' + said).roof.coping, got, said)
        b = compile_text(self.HOUSE + 'flat, oak, parapet, coping')
        x = b.box
        self.assertEqual(b.world.get(x.x0 + 2, x.top + 2, x.z0).name, 'stone_brick_slab')   # the walls' own slab
        self.assertEqual(compile_text(self.HOUSE + 'flat, oak, a 3 high parapet').roof.parapet_rows, 3)

    def test_a_walk_coped_and_taller(self):
        b = compile_text(self.RUN + 'parapet 2 tall, crenellated, polished diorite coping')
        x, w, h = b.box, b.world, b.box.height
        self.assertEqual((b.walk.rows, b.walk.coping), (2, 'polished_diorite'))
        self.assertEqual([PLAIN(w.get(x.x0, h + k, x.z0)) for k in range(4)],
                         ['stone_bricks', 'stone_bricks', 'stone_bricks', 'polished_diorite_slab'])
        self.assertEqual([PLAIN(w.get(x.x0 + 1, h + k, x.z0)) for k in range(4)],
                         ['stone_bricks', 'stone_bricks', 'polished_diorite_slab', None])

    def test_mistakes(self):
        for text, says in ((self.HOUSE + 'flat, oak, coping', 'caps a parapet'),
                           (self.HOUSE + 'flat, oak, parapet 2 tall, parapet 2 tall', 'twice'),
                           (self.HOUSE + 'gable, oak, parapet 2 tall', 'only a flat roof'),
                           (self.HOUSE + 'flat, oak, parapet 6 tall', '1 to 4 rows'),
                           (self.HOUSE + 'flat, oak, parapet, coping, coped', 'once'),
                           (self.HOUSE + 'flat, oak\ntower: front left, 3 wide, 2 storeys, coping', 'crenellated top'),
                           (self.RUN + 'railed, coping', 'caps the parapet'),
                           (self.RUN + 'parapet, rail on the parapet, coping', 'in place of a coping'),
                           (self.HOUSE + 'flat, oak, parapet\ncoping: polished diorite', 'goes on the line with')):
            with self.assertRaises(MasonError, msg=text) as e:
                compile_text(text)
            self.assertIn(says, str(e.exception))


if __name__ == '__main__':
    unittest.main()
