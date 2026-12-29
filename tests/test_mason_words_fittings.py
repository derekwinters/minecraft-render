"""The words that keep every part of the cottage, kitchen house, food farm
and stable: a ladder on the side wall, a chimney breast down through the
foot, a hurdle's open corners, a slab counter's top half, a yard kept
clear along two sides and no wear behind a building, lantern posts 1 high,
an open front boarded above, windows of their own width on the sides and
on the knee wall's floor, the vault strip's frames holding items, the
sidecar's `ground`, `box` and `cut`, and a variant's `[[within]]`.

    python -m pytest -q tests/test_mason_words_fittings.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402
from blockrender.mason.cli import exported                             # noqa: E402
from blockrender.mason.variant import compile_variant                  # noqa: E402
from blockrender.mason.yaml_form import to_yaml                        # noqa: E402

TWO = 'box: 8 wide, 6 deep, 4 tall\nstoreys: 2\n'
STABLE = ('box: 12 wide, 5 deep, 3 tall, 1 tall upstairs\nstoreys: 2\n'
          'walls: open at the front, spruce log posts every 3 from the right in the open front{more}\n')


def names(b):
    return [blk.name for blk in b.world.blocks.values()]


class Walls(unittest.TestCase):
    def test_boarded_above(self):
        plain = compile_text(STABLE.format(more=''))
        b = compile_text(STABLE.format(more=', boarded above with spruce planks'))
        box, w = b.box, b.world
        row = box.storey_base(0) + box.height_of(0)               # the row over the ground storey's beam
        posts = {x for x in range(box.x0 + 1, box.x1) if w.get(x, 0, box.z0) and w.get(x, 0, box.z0).name == 'spruce_log'}
        self.assertTrue(posts)
        for x in range(box.x0 + 1, box.x1):
            got = w.get(x, row, box.z0).name
            self.assertEqual(got, 'spruce_log' if x in posts else 'spruce_planks')
        self.assertNotEqual(plain.world.get(min(set(range(box.x0 + 1, box.x1)) - posts), row, box.z0).name,
                            'spruce_planks')

    def test_boarded_needs_an_open_wall(self):
        with self.assertRaises(MasonError):
            compile_text('box: 7 wide, 5 deep, 4 tall\nwalls: stone bricks, boarded above with spruce planks\n')

    def test_chimney_breast_down_through_the_foot(self):
        base = 'box: 9 wide, 7 deep, 4 tall\nwalls: spruce, cobblestone at the foot\nroof: gable\n' \
               'chimney: inside, right, stone bricks{more}\n'
        plain, deep = compile_text(base.format(more='')), compile_text(base.format(more=', down through the foot'))
        x, z = deep.box.x1, (deep.box.z0 + deep.box.z1) // 2
        self.assertEqual(plain.world.get(x, deep.box.base, z).name, 'cobblestone')
        self.assertEqual(deep.world.get(x, deep.box.base, z).name, 'stone_bricks')
        with self.assertRaises(MasonError):
            compile_text(base.format(more='').replace('inside, ', '') .rstrip('\n') + ', down through the foot\n')

    def test_ladder_on_the_side_wall(self):
        b = compile_text(TWO + 'ladder: on the side wall\n')
        ladders = [(k, v) for k, v in b.world.blocks.items() if v.name == 'ladder']
        self.assertTrue(ladders)
        self.assertEqual({v.props.get('wall') for _, v in ladders}, {'-x'})     # hung on the left wall
        self.assertEqual({k[0] for k, _ in ladders}, {b.box.x0 + 1})


class Windows(unittest.TestCase):
    def test_wide_on_each_side_and_up_upstairs(self):
        b = compile_text(TWO + 'roof: gable\nwindows: 1 per wall, 2 wide on each side, 1 per wall upstairs, '
                         '0 up upstairs\n')
        w, box = b.world, b.box
        side = [z for z in range(box.z0, box.z1 + 1) if w.get(box.x0, box.base + 1, z).name == 'glass_pane']
        front = [x for x in range(box.x0, box.x1 + 1) if w.get(x, box.base + 1, box.z0).name == 'glass_pane']
        self.assertEqual((len(side), len(front)), (2, 1))
        up = box.storey_base(1)
        self.assertIn('glass_pane', {w.get(box.x0, up, z).name for z in range(box.z0, box.z1 + 1)})
        with self.assertRaises(MasonError):
            compile_text(TWO + 'windows: 1 per wall, 0 up\n')    # downstairs a window starts a row up

    def test_yaml_keys(self):
        y = to_yaml(TWO + 'windows: 1 per wall, 2 wide on each side, 0 up upstairs\n')
        self.assertIn('wide on each side: 2', y)
        self.assertIn('up upstairs: 0', y)
        self.assertEqual(dict(compile_text(y, 'x.mason.yaml').world.blocks),
                         dict(compile_text(TWO + 'windows: 1 per wall, 2 wide on each side, 0 up upstairs\n').world.blocks))


class Yard(unittest.TestCase):
    def test_clear_along_two_sides(self):
        b = compile_text('site: 1x1 chunks\nyard: grass, gravel lane 2 wide along the front and left, '
                         '2 clear at the right and back\n')
        w = b.world
        self.assertEqual(w.get(0, -1, 0).name, 'gravel')
        self.assertEqual(w.get(15, -1, 0).name, 'grass_block')     # the strip along the right kept clear
        self.assertEqual(w.get(13, -1, 1).name, 'gravel')

    def test_no_wear_behind_a_building(self):
        b = compile_text('site: 1x2 chunks\nyard: grass, worn with coarse dirt, 2 in from the edge\n'
                         'box: 6 wide, 4 deep, 3 tall\nat: 2 from left, 10 from front\n')
        w, box = b.world, b.box
        behind = [(x, z) for x in range(box.x0, box.x1 + 1) for z in range(box.z1 + 1, 30)
                  if w.get(x, -1, z) and w.get(x, -1, z).name == 'coarse_dirt']
        self.assertEqual(behind, [])
        self.assertIn('coarse_dirt', names(b))

    def test_lantern_posts_high(self):
        b = compile_text('site: 1x1 chunks\nyard: grass\nlantern posts: at 4 from left, at 4 from front, 1 high\n')
        self.assertEqual(b.world.get(4, 1, 4).name, 'lantern')
        self.assertEqual(b.world.get(4, 0, 4).name, 'oak_fence')

    def test_hurdle_corners_where_sides_meet(self):
        b = compile_text('site: 1x1 chunks\nyard: grass\ngarden: 4 wide, 2 deep, 3 from left, 6 from front, '
                         'carrots, oak hurdle along the left and front\n')
        w = b.world
        self.assertEqual(w.get(2, 0, 5).name, 'oak_fence')          # the corner where they meet
        self.assertIsNone(w.get(2, 0, 8))                           # the left side's open back end


class Vault(unittest.TestCase):
    def test_strip_frames_holding(self):
        b = compile_text('site: 1x1 chunks\nyard: grass\nvault: 6 deep\n'
                         'chest walls: back 4 to 11, frames holding potato, strip frames holding sugar, paper\n')
        items = sorted((k, v.props.get('item')) for k, v in b.world.blocks.items()
                       if v.name == 'item_frame' and k[1] == -7)
        self.assertEqual([i for _, i in items][:2], ['sugar', 'paper'])


class Furniture(unittest.TestCase):
    def test_slab_counter_top_half(self):
        b = compile_text('box: 7 wide, 5 deep, 4 tall\nfurniture: counter, dark oak slab, 1 from left, 1 from front\n')
        slabs = [v for v in b.world.blocks.values() if v.name == 'dark_oak_slab']
        self.assertEqual({v.props.get('half') for v in slabs}, {'top'})


class Sidecar(unittest.TestCase):
    def test_ground_box_and_cut(self):
        b = compile_text('site: 1x1 chunks\nyard: grass\nbox: 5 wide, 4 deep, 3 tall\nat: 4 from left, 4 from front\n')
        w = b.world
        self.assertIs(exported(w, {}), w)
        no_ground = exported(w, {'ground': False})
        self.assertFalse(any(y == -1 and v.name == 'grass_block' for (x, y, z), v in no_ground.blocks.items()))
        boxed = exported(w, {'box': {'x': [0, 9], 'z': [0, 9]}, 'cut': [{'x': [0, 1], 'y': [-1, -1], 'z': [0, 1]}]})
        self.assertTrue(all(0 <= x <= 9 and 0 <= z <= 9 for x, _, z in boxed.blocks))
        self.assertNotIn((0, -1, 0), boxed.blocks)
        self.assertIn((2, -1, 2), boxed.blocks)


class Variant(unittest.TestCase):
    def test_within_keeps_and_swaps_its_box(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, 'shed.mason'), 'w') as f:
                f.write('box: 5 wide, 4 deep, 3 tall\nwalls: spruce\n')
            with open(os.path.join(d, 'shed_birch.variant.toml'), 'w') as f:
                f.write('of = "shed.mason"\nswap = { "spruce planks" = "birch planks" }\n'
                        '[[within]]\nbox = { x = [6, 6], y = [1, 1], z = [6, 6] }\nswap = {}\n'
                        '[[within]]\nbox = { x = [7, 7], y = [1, 1], z = [6, 6] }\n'
                        'swap = { "spruce planks" = "oak planks" }\n')
            b = compile_variant(os.path.join(d, 'shed_birch.variant.toml'))
            plain = compile_text('box: 5 wide, 4 deep, 3 tall\nwalls: spruce\n')
        self.assertEqual((plain.box.x0, plain.box.z0), (5, 6))      # the front wall's run at x 6..8, z 6
        self.assertEqual(plain.world.get(6, 1, 6).name, 'spruce_planks')
        self.assertEqual(b.world.get(6, 1, 6).name, 'spruce_planks')   # kept as built
        self.assertEqual(b.world.get(7, 1, 6).name, 'oak_planks')      # its own swap
        self.assertEqual(b.world.get(8, 1, 6).name, 'birch_planks')    # the variant's
