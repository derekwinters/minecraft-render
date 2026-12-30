"""The friction found writing buildings in YAML from scratch (the chapel,
the bakery), each fixed: a picture whose labels end up in one column
still fills its long side; a window the file asks for that can't go in is
said (an error for one placed at a block, a warning for a wall's spread
windows that go in on no storey); a compiler mistake names its building
and key; a section leaves out a tower's eaves that would float past the
cut.

    python -m pytest -q tests/test_mason_friction.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from PIL import Image                                                     # noqa: E402

from blockrender import World, iso, render                                # noqa: E402
from blockrender.mason import MasonError, compile_file, compile_text      # noqa: E402
from blockrender.mason.cli import warnings_of                             # noqa: E402
from blockrender.mason.load import load, settings                         # noqa: E402
from blockrender.mason.pictures import cut_strays, plan, section_z, select   # noqa: E402

CHAPEL = os.path.join(ROOT, 'scenes', 'greymantle', 'chapel', 'chapel.mason.yaml')
TOWER = ('box: 12 wide, 7 deep, 4 tall\nstoreys: 2\ndoor: front, 2 wide\n'
         'tower: the front corners, 3 wide, 3 storeys, standing out, 2 out at the front, flush at the sides\n')


class OneColumnFillsTheLongSide(unittest.TestCase):
    def test_small_sites_rear_pictures(self):
        """The rear views were about 1556 px wide: their labels moved to one
        column after the scale was chosen for two."""
        from blockrender.mason.pictures import draw
        for path in (CHAPEL, os.path.join(ROOT, 'scenes', 'examples', 'mason', 'step49_door_upstairs.mason.yaml')):
            with self.subTest(os.path.basename(path)), tempfile.TemporaryDirectory() as d:
                b = load(path)
                v = select(plan(b, settings(path)), ['rear'])[0]
                draw(b, v, os.path.join(d, 'x.png'))
                self.assertGreaterEqual(max(Image.open(os.path.join(d, 'x.png')).size), 1600)

    def test_a_given_scale_is_kept(self):
        w = World()
        w.fill(0, 0, 0, 3, 3, 3, 'stone_bricks')
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'x.png')
            render(w, iso('front-left'), out, scale=12)
            self.assertLess(max(Image.open(out).size), 1600)


class WindowsThatCantGoIn(unittest.TestCase):
    def test_a_placed_window_behind_a_tower_is_a_mistake(self):
        with self.assertRaises(MasonError) as e:
            compile_text(TOWER + 'windows: front at 1, 2 tall\n', 'h.mason')
        self.assertIn('the front window at 1 would open onto the tower beside it', str(e.exception))

    def test_spread_windows_on_no_storey_are_a_warning(self):
        b = compile_text(TOWER + 'windows: 2 at the front, 2 at the back, 2 tall\n', 'h.mason')
        self.assertEqual(warnings_of(b), ["h.mason:5: in the house, 'windows:': the front wall's windows can't go "
                                          "in: the tower beside it is in the way of each; move that, or leave them "
                                          "out, like 'windows: {front: none}'"])

    def test_windows_that_go_in_say_nothing(self):
        self.assertEqual(warnings_of(compile_text('box: 7 wide, 5 deep, 4 tall\nwindows: 2 per wall\n')), [])

    def test_the_chapel_asks_only_for_windows_it_gets(self):
        b = load(CHAPEL)
        self.assertEqual(warnings_of(b), [])
        self.assertEqual(sorted(z for x, y, z in b.windows.cells if x == b.box.x1 and y == b.box.base + 1),
                         [b.box.z0 + 7, b.box.z0 + 8])


class MistakesNameTheirKey(unittest.TestCase):
    def test_a_whole_build_mistake_names_the_building_and_key(self):
        text = ('buildings:\n  - box: {wide: 7, deep: 5, tall: 4}\n  - name: shed\n    at: back left\n'
                '    box: {wide: 3, deep: 3, tall: 3}\n    walls: stone bricks, buttresses every 4\n'
                '    wing: right, 2 wide, 2 deep\n')
        with self.assertRaises(MasonError) as e:
            compile_text(text, 'h.mason.yaml')
        self.assertIn("h.mason.yaml:6: in the shed, 'walls:': buttresses stand along", str(e.exception))

    def test_the_house_in_mason_lines(self):
        with self.assertRaises(MasonError) as e:
            compile_text('box: 7 wide, 5 deep, 4 tall\nfloor: spruce, birch upstairs\n', 'h.mason')
        self.assertIn("h.mason:2: in the house, 'floor:': there is no upstairs", str(e.exception))


class SectionsLeaveNoStrays(unittest.TestCase):
    def test_the_chapels_section_drops_the_towers_eaves(self):
        b = load(CHAPEL)
        z = section_z(b)
        strays = cut_strays(b, z)
        self.assertTrue(strays)
        self.assertTrue(all(z <= p[2] and p[1] > b.tower.box.top for p in strays))
        view = select(plan(b, settings(CHAPEL)), ['section'])[0]
        self.assertEqual(view.options['drop'], strays)

    def test_a_tower_the_cut_goes_through_keeps_its_roof(self):
        b = compile_text(TOWER.replace('front corners', 'back corners').replace('2 out at the front, ', ''))
        self.assertEqual(cut_strays(b, section_z(b)), set())


if __name__ == '__main__':
    unittest.main()
