"""The logging hut written in Mason (scenes/greymantle/logging-hut/
logging_hut.mason): it keeps the form of the Python logging hut
(castlekit's logging_hut form, its sizes in styles/greymantle.json),
which is not changed. The Mason file is the Python's plot turned round
(x is 15 - x, z is 15 - z), so its door faces the front.

Shared blocks from the walking level up: 346 of 526 cells (0.66) hold a
block in both, 325 the same block (315 before Greymantle 74 put its
windows at the Python's blocks, 2 up).

    python -m pytest -q tests/test_mason_logging_hut.py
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
    _style = json.load(f)
M = {k: v['value'] for k, v in _style['forms']['lumber_store']['options']['logging_hut'].items()
     if isinstance(v, dict) and 'value' in v}
YARD = {k: v['value'] for k, v in _style['forms']['lumber_store']['options']['logging_hut']['yard'].items()}
HEARTH = {k: v['value'] for k, v in _style['forms']['lumber_store']['options']['logging_hut']['hearth'].items()}
with open(os.path.join(STYLE, 'buildings', 'logging_hut.json')) as f:
    ROLES = json.load(f)['roles']
T = 15                      # turned round: x -> T - x, z -> T - z


class MasonLoggingHut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(STYLE, 'logging-hut', 'logging_hut.mason'))

    def test_the_footprint_turned_round(self):
        x = self.b.box
        (bx0, bx1), (bz0, bz1) = M['body_x'], M['body_z']
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (T - bx1, T - bx0, T - bz1, T - bz0))

    def test_the_walls(self):
        x = self.b.box
        self.assertEqual((x.base, x.top), (0, M['wall_top']))                # base course y 0, walls to y 5
        self.assertEqual((x.crown, x.crown_high), ('stripped_spruce_log', 1))   # the frame's wall plate, y 5
        self.assertEqual(self.b.world.get(x.x0 + 2, x.top, x.z0).name, 'stripped_spruce_log')
        self.assertEqual((x.walls, x.foot, x.corners), (ROLES['wall'], 'cobblestone', ROLES['frame_post']))
        self.assertFalse(x.weathered)

    def test_the_roof(self):
        r, x, w = self.b.roof, self.b.box, self.b.world
        self.assertEqual((r.style, r.ridge_along, r.steep), ('gable', 'x', False))
        self.assertEqual(r.ridge_y, M['wall_top'] + 1 + (M['body_z'][1] - M['body_z'][0]) // 2)   # yr = 10
        self.assertIsNone(w.get(x.x0 - 1, x.top + 1, x.z0 + 1))                       # flush: no verge
        self.assertEqual(r.block, ROLES['roof_stairs'])

    def test_the_log_yard(self):
        p, x, w = self.b.patio, self.b.box, self.b.world
        self.assertEqual((p.side, p.depth, p.block, p.steep), ('left', YARD['depth_x'], 'coarse_dirt', True))
        for k, y in enumerate(range(M['wall_top'] - 2, M['wall_top'] + 1)):   # roof stairs at y 3, 4, 5
            self.assertEqual(w.get(x.x0 - 3 + k, y, x.z0 + 4).name, ROLES['roof_stairs'])
        self.assertEqual(w.get(x.x0 - 3, M['wall_top'] - 3, x.z0).name, 'oak_fence')   # posts 3 high

    def test_the_doors_windows_and_hearth(self):
        b, x = self.b, self.b.box
        self.assertEqual(b.door.at['front'][0], T - M['front_door'])
        self.assertEqual(b.door.at['left'][0], x.x0)
        self.assertIn(T - M['front_windows'][1], [c[0] for c in b.windows.cells if c[2] == x.z0])
        self.assertEqual(b.chimney.fire[0], T - HEARTH['x'])
        self.assertEqual(b.chimney.fire[2], x.z1 - 1)

    def test_the_cellar_under_the_whole_plot(self):
        x, w = self.b.box, self.b.world
        self.assertTrue(x.cellar_whole)
        self.assertEqual(w.get(0, -3, 7).name, 'deepslate_bricks')


if __name__ == '__main__':
    unittest.main()
