"""Tests for a frontispiece (blockrender/mason/frontispiece.py;
`frontispiece: 12 wide, 14 tall, flush, ..., towers 3 wide by 20 tall,
passage 4 wide by 5 tall, ...`): steps 133 and 133b, and the ward keep's
gatehouse written with it.

    python -m pytest -q tests/test_mason_frontispiece.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEEP = os.path.join(ROOT, 'scenes', 'greymantle', 'ward-keep')
sys.path.insert(0, ROOT)
sys.path.insert(0, KEEP)
sys.path.insert(0, os.path.dirname(KEEP))

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.yaml_form import to_yaml                        # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = ('site: 1x1 chunks\nbox: 13 wide, 9 deep, 10 tall\nwalls: stone bricks, cobblestone at the foot, 2 thick, '
         'panels recessed 1 between pilasters 2 wide\n')
LINE = ('frontispiece: 7 wide, 6 tall, flush, deepslate brick band, parapet, crenellated, polished diorite coping, '
        'towers 2 wide by 8 tall, slits 2 tall in the towers at rows 2, passage 3 wide by 4 tall, arched, portcullis\n')
# The ward keep's gatehouse as a frontispiece line (keep_concept.py's gatehouse(); its constants in brackets):
# GATEHOUSE_W 12 flush in the panel's recess, GATE_WALL_H 14, GATE_TOWER_W 3 by GATE_TOWER_H 20, SLIT_H 3 at
# rows 6 and 12, GATE_W 4 by GATE_H + 1, P.arch's ring, PORTCULLIS_IN 1 lowered, DOORS_IN 3.
KEEP_LINE = ('frontispiece: 12 wide, 14 tall, flush, deepslate brick band, parapet, crenellated, polished diorite '
             'coping, towers 3 wide by 20 tall, polished diorite tower band, slits 3 tall in the towers at rows 6 '
             'and 12, passage 4 wide by 5 tall, polished diorite arch ring, chiseled stone brick keystones, '
             'deepslate brick springers, portcullis lowered, doors 3 in')


def name(w, x, y, z):
    b = w.get(x, y, z)
    return b.name if b else None


class Step133Frontispiece(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STEPS, 'step133_frontispiece.mason.yaml'))

    def test_flush_in_the_recess(self):
        w, x, f = self.b.world, self.b.box, self.b.frontispiece
        self.assertEqual(f.cells['x'], (10, 20))
        self.assertEqual(f.cells['z'], (x.z0, x.z0))           # in the face's own row
        self.assertIsNone(name(w, 9, x.base + 3, x.z0))         # the recess beside it stays open
        self.assertEqual(name(w, 13, x.base + 4, x.z0), 'stone_bricks')
        self.assertEqual(name(w, 13, x.base, x.z0), 'cobblestone')   # the walls' foot

    def test_band_parapet_merlons_coping(self):
        w, y = self.b.world, self.b.box.base
        z = self.b.box.z0
        self.assertEqual(name(w, 14, y + 6, z), 'deepslate_bricks')    # its top row
        self.assertEqual(name(w, 14, y + 7, z), 'stone_bricks')        # the parapet
        self.assertEqual(name(w, 13, y + 8, z), 'stone_bricks')        # a merlon at the corner
        self.assertEqual(name(w, 13, y + 9, z), 'polished_diorite_slab')
        self.assertEqual(name(w, 14, y + 8, z), 'polished_diorite_slab')   # a gap, coped

    def test_towers_and_slits(self):
        w, y, x = self.b.world, self.b.box.base, self.b.box
        z = x.z0
        self.assertEqual(name(w, 10, y + 9, z), 'polished_diorite')    # the tower band
        self.assertEqual(name(w, 10, y + 10, z), 'stone_bricks')       # merlons on its ends
        self.assertEqual(name(w, 11, y + 10, z), 'polished_diorite_slab')
        for r in (2, 3, 6, 7):                                          # through it and the wall behind
            for zz in range(z, z + x.wall_thick):
                self.assertIsNone(name(w, 11, y + r, zz))
        self.assertIsNotNone(name(w, 11, y + 4, z))

    def test_passage(self):
        w, y, z = self.b.world, self.b.box.base, self.b.box.z0
        for zz in (z, z + 1, z + 2):
            self.assertIsNone(name(w, 15, y, zz))
        self.assertEqual(name(w, 14, y + 3, z), 'stone_brick_stairs')  # the springers
        self.assertEqual(name(w, 15, y + 3, z + 1), 'iron_bars')       # raised: its top row, a block in
        self.assertIsNone(name(w, 15, y + 2, z + 1))
        self.assertIsNone(self.b.door)


class Step133bArchRingAndDoors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STEPS, 'step133b_arch_ring_and_doors.mason'))

    def test_ring_keystone_tip_springers_teeth(self):
        w, y, z = self.b.world, self.b.box.base, self.b.box.z0
        self.assertEqual(name(w, 13, y, z), 'cobblestone')             # the jambs from its second row
        self.assertEqual(name(w, 13, y + 1, z), 'polished_diorite')
        self.assertEqual(name(w, 17, y + 4, z), 'polished_diorite')
        self.assertEqual(name(w, 15, y + 4, z), 'chiseled_stone_bricks')
        self.assertEqual(name(w, 15, y + 5, z), 'polished_diorite')    # the tip
        self.assertEqual(name(w, 14, y + 3, z), 'deepslate_brick_stairs')
        self.assertEqual(name(w, 15, y + 3, z), 'iron_bars')           # the teeth

    def test_portcullis_lowered_and_doors(self):
        w, y, z = self.b.world, self.b.box.base, self.b.box.z0
        for yy in range(y, y + 4):
            self.assertEqual(name(w, 14, yy, z + 1), 'iron_bars')
        for x in (14, 15, 16):
            self.assertEqual(name(w, x, y, z + 3), 'oak_door')
            self.assertEqual(w.get(x, y, z + 3).props['facing'], '-z')
        self.assertIsNone(name(w, 15, y, z + 2))


class Wording(unittest.TestCase):
    def test_the_line_and_yaml_agree(self):
        line = compile_text(HOUSE + LINE)
        yaml = compile_text('site: 1x1 chunks\nbuildings:\n  - box: 13 wide, 9 deep, 10 tall\n'
                            '    walls: stone bricks, cobblestone at the foot, 2 thick, panels recessed 1 between '
                            'pilasters 2 wide\n'
                            '    frontispiece:\n      wide: 7\n      tall: 6\n      out: flush\n'
                            '      band: deepslate bricks\n      parapet: yes\n      crenellated: yes\n'
                            '      coping: polished diorite\n      towers: 2 wide by 8 tall\n      slits: [2]\n'
                            '      slits tall: 2\n      passage: 3 wide by 4 tall\n      arched: yes\n'
                            '      portcullis: yes\n', src='h.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(yaml.world.items()))
        back = compile_text(to_yaml(HOUSE + LINE), src='h.mason.yaml')
        self.assertEqual(dict(line.world.items()), dict(back.world.items()))

    def test_standing_out(self):
        b = compile_text('site: 1x1 chunks\nbox: 11 wide, 7 deep, 5 tall\n'
                         'frontispiece: 5 wide, 7 tall, 2 out, crenellated, passage 1 wide by 3 tall\n')
        w, x, (x0, x1) = b.world, b.box, b.frontispiece.cells['x']
        self.assertEqual(b.frontispiece.cells['z'], (x.z0 - 2, x.z0 - 1))
        self.assertEqual(name(w, x0, 2, x.z0 - 2), 'stone_bricks')
        self.assertIsNone(name(w, x0 + 2, 0, x.z0 - 2))               # the passage, through to the room
        self.assertIsNone(name(w, x0 + 2, 0, x.z0))
        self.assertEqual(name(w, x0, 7, x.z0 - 2), 'stone_bricks')    # merlons on its rim
        self.assertIsNone(name(w, x0 + 1, 7, x.z0 - 2))

    def test_windows_behind_it_are_walled_up(self):
        b = compile_text('site: 1x1 chunks\nbox: 11 wide, 7 deep, 5 tall\nwindows: front at 4, 1 wide\n'
                         'frontispiece: 5 wide, 6 tall, 1 out\n')
        self.assertFalse([c for c in b.windows.cells if c[2] == b.box.z0])
        self.assertEqual(name(b.world, b.box.x0 + 4, 1, b.box.z0), 'stone_bricks')

    def test_refused(self):
        box = 'site: 1x1 chunks\nbox: 11 wide, 7 deep, 5 tall\n'
        for text, words in ((box + 'frontispiece: 5 wide\n', 'how wide and how tall'),
                            (box + 'frontispiece: 15 wide, 4 tall\n', 'runs off'),
                            (box + 'door: front\nfrontispiece: 5 wide, 4 tall\n', 'front door'),
                            (box + 'frontispiece: 5 wide, 4 tall, towers 3 wide by 6 tall\n', 'leave nothing'),
                            (box + 'frontispiece: 5 wide, 4 tall, towers 1 wide by 3 tall\n', 'taller than 4'),
                            (box + 'frontispiece: 5 wide, 4 tall, portcullis\n', 'goes with a passage'),
                            (box + 'frontispiece: 5 wide, 4 tall, passage 3 wide by 4 tall\n', 'under the'),
                            (box + 'frontispiece: 5 wide, 4 tall, 1 out, flush\n', 'keep one'),
                            (box + 'frontispiece: 5 wide, 4 tall, spire\n', 'not part of a frontispiece')):
            with self.subTest(text), self.assertRaisesRegex(MasonError, words):
                compile_text(text)


class KeepGatehouse(unittest.TestCase):
    """keep.mason with its door line as the gatehouse's frontispiece: the
    Python gatehouse's cells cell for cell but the middle merlons (Mason's
    counted from both ends, the Python's from the left). Not yet in
    keep.mason: keep_mason.py labels its front door."""

    def test_as_gatehouse_builds_it(self):
        import keep_concept as K
        with open(os.path.join(KEEP, 'keep.mason')) as f:
            text = ''.join(KEEP_LINE + '\n' if line.startswith('door:') else line for line in f)
        b = compile_text(text, 'keep.mason', KEEP)
        pw, mw = K.build(context=False)[0], b.world
        z = K.X0
        gx0 = (K.PLOT - K.GATEHOUSE_W) // 2
        ax0 = (K.PLOT - K.GATE_W) // 2
        cells = [(x, y, z) for x in range(gx0, gx0 + K.GATEHOUSE_W) for y in range(0, K.GATE_TOWER_H + 2)]
        cells += [(x, y, zz) for x in range(ax0, ax0 + K.GATE_W) for y in range(0, K.GATE_H + 1)
                  for zz in range(z + 1, z + K.DOORS_IN + 1)]   # the passage, its portcullis and doors
        strip = lambda n: n and n.replace('cracked_', '').replace('mossy_', '')   # noqa: E731
        differ = [c for c in cells if strip(name(pw, *c)) != strip(name(mw, *c))]
        self.assertLessEqual(len(differ), 4, differ)


if __name__ == '__main__':
    unittest.main()
