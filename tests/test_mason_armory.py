"""The armory written in Mason (scenes/greymantle/armory/armory.mason): it keeps
the form of the Python armory (castlekit's armory_smithy form, its sizes in
styles/greymantle.json), which is not changed. The Mason file turns the
Python armory round on its 16 x 16 plot (x 15 - x, z 15 - z) so its door is
at the front; y 0 is the walking level in both.

Shared blocks from the walking level up: 372 of 538 cells (0.69) hold a
block in both, 255 the same block (248 before Greymantle 74 put its
windows at the Python's blocks, 2 up; 324 of 567, 0.57, and 211 the same with
the forge stack outside the back wall, before Greymantle 73).

    python -m pytest -q tests/test_mason_armory.py
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402

with open(os.path.join(STYLE, 'styles', 'greymantle.json')) as f:
    M = {k: v['value'] for k, v in json.load(f)['forms']['armory']['options']['armory_smithy'].items()
         if isinstance(v, dict) and 'value' in v}
TURN = 15                    # the plot's last block: x -> 15 - x, z -> 15 - z


class MasonArmory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'armory', 'armory.mason'))

    def test_the_footprint(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1), tuple(M['body_x']))                       # symmetric: unchanged by the turn
        self.assertEqual((x.z0, x.z1), (TURN - M['body_z'][1], TURN - M['body_z'][0]))

    def test_the_walls(self):
        b, x = self.b, self.b.box
        self.assertEqual((x.base, x.top), (0, M['wall_top']))                    # the base course y 0, walls to y 5
        self.assertEqual((x.walls, x.foot, x.corners), ('stone_bricks', 'cobblestone', 'stone_bricks'))
        self.assertTrue(x.weathered)
        self.assertEqual(x.floor, 'smooth_stone')                                # the paving role

    def test_the_roof(self):
        r, x = self.b.roof, self.b.box
        self.assertEqual((r.style, r.ridge_along, r.steep), ('gable', 'x', False))
        z0, z1 = M['body_z']
        self.assertEqual(r.ridge_y, M['wall_top'] + 1 + ((z0 + z1) // 2 - z0))   # the Python ridge row, y 10

    def test_the_roof_has_no_eaves(self):
        x, w = self.b.box, self.b.world                   # gable_profile over body_x and body_z only
        tiles = [p for p, blk in w.items() if blk.name.startswith('deepslate_tile')]
        self.assertTrue(self.b.roof.flush)
        self.assertEqual((min(p[0] for p in tiles), max(p[0] for p in tiles)), tuple(M['body_x']))
        self.assertEqual((min(p[2] for p in tiles), max(p[2] for p in tiles)), (x.z0, x.z1))
        self.assertEqual(min(p[1] for p in tiles), M['wall_top'] + 1)   # the lowest row on the wall, y 6

    def test_the_door(self):
        d = self.b.door
        self.assertEqual((d.at['front'][0], d.wide), (M['door_x'], 2))   # x 7..8: the turn maps the pair onto itself
        self.assertEqual(d.block, 'dark_oak_door')

    def test_the_windows(self):
        b, x = self.b, self.b.box
        self.assertEqual(b.windows.of(0, 'tall'), 2)
        sides = sorted({z for wx, _, z in b.windows.cells if wx in (x.x0, x.x1)})
        self.assertEqual(sides, sorted(TURN - z for z in M['side_windows']))
        front = sorted(wx for wx, _, z in b.windows.cells if z == x.z0)
        self.assertEqual(front[0], min(TURN - v for v in M['front_windows']))   # x 5; Mason's other is at 11, not 10
        self.assertFalse([c for c in b.windows.cells if c[2] == x.z1])          # none in the forge wall

    def test_the_chimney(self):
        c, x = self.b.chimney, self.b.box
        self.assertEqual(c.wall, 'back')
        fa, fb = M['flue_x']
        self.assertEqual([x for x, _ in c.cells], list(range(fa - 1, fb + 2)))  # the Python stack, x 6..9
        self.assertIn(c.x, M['flue_x'])                                         # the fire under the flue
        self.assertTrue(c.inside)                                               # against the forge wall, in the room
        self.assertEqual(c.fire, (c.x, 0, x.z1 - 1))                            # the fire in its foot
        z0, z1 = M['body_z']
        stack = M['wall_top'] + 1 + ((z0 + z1) // 2 - z0) + M['stack_over']
        self.assertEqual(c.top, stack)                                          # the Python stack's top, y 11
        self.assertEqual({self.b.world.get(cx, c.top + 1, cz).name for cx, cz in c.cells}, {'stone_brick_slab'})   # its cap row, y 12


if __name__ == '__main__':
    unittest.main()
