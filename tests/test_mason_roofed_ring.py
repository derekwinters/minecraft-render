"""The Mason words the dye ward's ring took (switch-over batch 20): a
field face's `stair on the plinth`, a storeyed tower's own battered foot
on a wall run, a tower's banner on a named face, and the gatehouse's
`machicolated` top with its `hip` roof. The ring is that earlier
stone-rail ring as a fixture (tests/fixtures/mason/stone_rail_ring.mason.yaml):
the dye ward now builds ward 1's railed ring, checked in
scenes/jarngard/ward_dye/test_ward_dye.py; the roofed gatehouse
(scenes/greymantle/gatehouse_roofed.mason.yaml) is here only, since the dye
ward now has a wall gate.

    python -m pytest -q tests/test_mason_roofed_ring.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text   # noqa: E402
from blockrender.mason.reading import MasonError           # noqa: E402

RING = os.path.join(HERE, 'fixtures', 'mason', 'stone_rail_ring.mason.yaml')
GATE = os.path.join(ROOT, 'scenes', 'greymantle', 'gatehouse_roofed.mason.yaml')


class RoofedRing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ring = compile_file(RING)
        cls.gate = compile_file(GATE)

    def test_stair_on_the_plinth(self):
        w = self.ring.world                              # design x 8 on the front, a block out of the face
        self.assertEqual(w.get(8 + 16, 0, -3 + 16).name, 'cobblestone')
        self.assertEqual(w.get(8 + 16, 1, -3 + 16).name, 'cobblestone_stairs')
        self.assertEqual(w.get(8 + 16, 1, -3 + 16).props.get('facing'), '+z')

    def test_the_towers_battered_foot_is_their_own(self):
        fl = next(c for tb, c in self.ring.tower_cells if (tb.x0, tb.z0) == (-4 + 16, -4 + 16))
        ring = {p for p in fl if p[1] == 0 and self.ring.world.get(*p).name == 'polished_diorite_stairs'}
        self.assertEqual(len(ring), 23)                  # round it, but in the yard and the wall
        self.assertFalse(any(p[0] >= 18 and p[2] >= 18 for p in ring))   # none in the yard

    def test_the_banner_on_the_named_face(self):
        w = self.ring.world
        banners = sorted((x - 16, y, z - 16) for (x, y, z), k in w.items() if k.name == 'red_banner')
        self.assertIn((52, 9, 63), banners)              # the back right tower's: its right face

    def test_machicolated_top_and_hip(self):
        w, g = self.gate.world, self.gate.gatehouse
        T, TT = g.tall - 1, g.tower_tall - 1
        x0, z0 = self.gate.box.x0, self.gate.box.z0
        self.assertEqual(w.get(x0 - 1, T, z0 + 3).name, 'polished_diorite_stairs')   # the corbels
        self.assertEqual(w.get(x0 - 1, TT + 2, z0 - 3).name, 'stone_bricks')         # a tower's corner merlon
        self.assertEqual(w.get(x0, T + 1, z0 + 2).name, 'deepslate_tile_stairs')   # the roof's first ring
        tops = [y for (x, y, z), k in w.items() if k.name == 'deepslate_tiles']
        self.assertEqual(max(tops), T + 3)

    def test_a_hip_needs_the_machicolations(self):
        text = open(GATE).read().replace('      machicolated: polished diorite', '')
        with self.assertRaises(MasonError) as e:
            compile_text(text, 'g.mason.yaml', os.path.dirname(GATE))
        self.assertIn('machicolated', str(e.exception))


if __name__ == '__main__':
    unittest.main()
