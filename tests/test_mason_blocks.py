"""The word `blocks:` (blocks.py), the roof's `gable walls up` (roof.py), and
what stamp() keeps of a site's ground (stamp.py).

    python -m pytest -q tests/test_mason_blocks.py
"""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text                 # noqa: E402
from blockrender.mason.__main__ import main as mason_main              # noqa: E402
from blockrender.mason.blocks import read_blocks                       # noqa: E402
from blockrender.mason.stamp import stamped                            # noqa: E402
from blockrender.mason.to_mason import to_mason                        # noqa: E402
from blockrender.mason.yaml_form import to_yaml                        # noqa: E402

HOUSE = 'box: 7 wide, 5 deep, 4 tall\n'


class Read(unittest.TestCase):
    def test_a_block_and_its_properties(self):
        b = read_blocks('t.mason', 1, 'hopper at 4 0 4, facing down')
        self.assertEqual((b.what, b.lo, b.hi, b.props), ('hopper', (4, 0, 4), (4, 0, 4), {'facing': 'down'}))
        b = read_blocks('t.mason', 1, 'spruce slab at 3 0 7 to 1 0 4, half top')
        self.assertEqual((b.lo, b.hi, b.props), ((1, 0, 4), (3, 0, 7), {'half': 'top'}))   # corners either way
        b = read_blocks('t.mason', 1, 'smoker at 4 1 4, facing front, lit')
        self.assertEqual(b.props, {'facing': '-z', 'lit': True})
        b = read_blocks('t.mason', 1, 'cauldron at 1 0 1, level 3, fill water')
        self.assertEqual(b.props, {'level': 3, 'fill': 'water'})

    def test_air(self):
        b = read_blocks('t.mason', 1, 'air at 0 1 0 to 0 2 0')
        self.assertIsNone(b.what)
        with self.assertRaises(MasonError):
            read_blocks('t.mason', 1, 'air at 0 1 0, facing front')

    def test_mistakes(self):
        with self.assertRaises(MasonError) as cm:
            read_blocks('t.mason', 3, 'hopper 4 0 4')
        self.assertIn("t.mason:3: say the block and where it goes", str(cm.exception))
        with self.assertRaises(MasonError):
            read_blocks('t.mason', 3, 'no such block at 0 0 0')


class Build(unittest.TestCase):
    def test_from_the_house_corner_after_the_rest(self):
        b = compile_text(HOUSE + 'blocks: hopper at 1 0 1, facing down\nblocks: air at 0 1 0 to 0 2 0\n')
        x = b.box
        self.assertEqual(b.world.get(x.x0 + 1, 0, x.z0 + 1).name, 'hopper')
        self.assertIsNone(b.world.get(x.x0, 1, x.z0))             # the wall's corner taken out
        self.assertIsNotNone(b.world.get(x.x0, 0, x.z0))

    def test_a_yard_with_no_building_counts_from_the_site(self):
        b = compile_text('site: 1x1 chunks\nyard: {block: gravel}\nblocks: hay block at 0 0 0\n'.replace(
            'yard: {block: gravel}', 'yard: gravel'))
        self.assertEqual(b.world.get(0, 0, 0).name, 'hay_block')

    def test_the_swaps_follow(self):
        b = compile_text(HOUSE + 'blocks: oak planks at 1 0 1\n', swaps=('oak planks=spruce planks',))
        self.assertEqual(b.world.get(b.box.x0 + 1, 0, b.box.z0 + 1).name, 'spruce_planks')

    def test_many_lines(self):
        text = HOUSE + ''.join(f'blocks: hay block at {i % 5} 0 {i // 5}\n' for i in range(120))
        b = compile_text(text)
        self.assertEqual(b.world.get(b.box.x0 + 4, 0, b.box.z0 + 23).name, 'hay_block')   # past 99 lines

    def test_yaml_a_list(self):
        text = HOUSE + 'blocks: hopper at 1 0 1, facing down\nblocks: hay block at 2 0 1\n'
        y = to_yaml(text, 't.mason')
        self.assertIn('blocks:\n  - hopper at 1 0 1, facing down\n  - hay block at 2 0 1\n', y)
        self.assertIn('blocks: hopper at 1 0 1, facing down\nblocks: hay block at 2 0 1\n', to_mason(y, 't.mason.yaml'))
        self.assertEqual({p: k.name for p, k in compile_text(y, 't.mason.yaml').world.items()},
                         {p: k.name for p, k in compile_text(text).world.items()})


class GableWallsUp(unittest.TestCase):
    def test_the_end_walls_rise_to_the_slope(self):
        text = 'box: 8 wide, 6 deep, 4 tall\nroof: gable, deepslate tiles, gable walls up\n'
        b = compile_text(text)
        x, w = b.box, b.world
        self.assertTrue(b.roof.gable_walls)
        tiles = [p for p, k in w.items() if k.name.startswith('deepslate_tile') and x.z0 <= p[2] <= x.z1]
        self.assertEqual((min(p[0] for p in tiles), max(p[0] for p in tiles)), (x.x0 + 1, x.x1 - 1))   # no verge
        self.assertEqual(w.get(x.x0, x.top + 2, x.z0 + 2).name, 'stone_bricks')       # the gable wall in the slope
        crow = compile_text('box: 8 wide, 6 deep, 4 tall\nroof: gable, deepslate tiles, crow-stepped\n')
        self.assertGreater(len(crow.world.blocks), len(w.blocks))                     # crow steps over it; none here

    def test_only_a_plain_gable(self):
        with self.assertRaises(MasonError):
            compile_text('box: 8 wide, 6 deep, 4 tall\nroof: hip, gable walls up\n')
        with self.assertRaises(MasonError):
            compile_text('box: 8 wide, 6 deep, 4 tall\nroof: gable, crow-stepped, gable walls up\n')


class StampGround(unittest.TestCase):
    def test_ground_over_a_cellar_and_set_ground_stay(self):
        text = ('site: 1x1 chunks\nbox: 6 wide, 5 deep, 3 tall\ncellar: 3 tall, under the whole site\n'
                'blocks: dirt at 0 -1 -3\n')
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'shed.mason')
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
            w, b = stamped(path)
            x = b.box
            self.assertEqual(w.get(0, -1, 0).name, 'grass_block')                   # the roof of the cellar under it
            self.assertEqual(w.get(x.x0, -1, x.z0 - 3).name, 'dirt')                 # a blocks: line's own
            with redirect_stdout(io.StringIO()):
                self.assertEqual(mason_main(['to-mason', '--check', d]), 0)

    def test_the_site_ground_left_out(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'shed.mason')
            with open(path, 'w', encoding='utf-8') as f:
                f.write('site: 1x1 chunks\nbox: 6 wide, 5 deep, 3 tall\n')
            w, _ = stamped(path)
            self.assertIsNone(w.get(0, -1, 0))


class StampPoint(unittest.TestCase):
    def test_a_point_lands_in_its_block_however_turned(self):
        from blockrender.mason.stamp import stamp
        from blockrender.world import World
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'shed.mason')
            with open(path, 'w', encoding='utf-8') as f:
                f.write('site: 1x1 chunks\nbox: 6 wide, 5 deep, 3 tall\nblocks: gold block at 1 3 -2\n')
            for turn in range(4):
                for mirror in (False, True):
                    w = World()
                    st = stamp(w, path, at=(100, 60, 200), turn=turn, mirror=mirror)
                    x, y, z = st.point(1.5, 3.5, -1.5)            # the gold block's middle
                    self.assertEqual(w.get(int(x // 1), int(y // 1), int(z // 1)).name, 'gold_block',
                                     (turn, mirror))


class Scales(unittest.TestCase):
    def test_top_scale_and_a_cuts_scale(self):
        from blockrender.mason.load import load, settings
        from blockrender.mason.pictures import plan
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'shed.mason')
            with open(path, 'w', encoding='utf-8') as f:
                f.write('site: 1x1 chunks\nbox: 6 wide, 5 deep, 3 tall\n')
            with open(os.path.join(d, 'shed.mason.toml'), 'w', encoding='utf-8') as f:
                f.write('top_scale = 40\n[cuts.half]\ncamera = "iso front-left"\nclip = {x = [0, 8]}\nscale = 30\n')
            views = {v.name: v for v in plan(load(path), settings(path))}
        self.assertEqual(views['top'].options['scale'], 40)
        self.assertEqual(views['half'].options['scale'], 30)


if __name__ == '__main__':
    unittest.main()
