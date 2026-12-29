"""The cliff dock written in Mason (scenes/greymantle/cliff-dock/
cliff_dock.mason) against its Python original (dock.py beside it), which
is not changed.

Shared blocks in the Python's frame, moved so the site starts at its
corner (x + 6, y - 70, z + 16), inside the Python's bounds: of its 12810
blocks, 12747 are where Mason has one too (0.992 of the two together;
12464, 0.970, before step 130's trees; 12366 of 12921, 0.957, before
step 117's eaves above the walls), 10353 the same block (10070 before
step 130, 9982 before step 117). The terrain is most of that: every one of
the Python's 11625 rock, earth, water and bed blocks is where Mason has
one (the Python's rock a mix of stone, andesite and cobblestone, Mason's
stone; Mason's face has none of its recessed cells). Of the built blocks
(the boathouse, the stair, the dock, the posts and the trees), 1114 of
1211 cells hold a block in both (0.92; 831, 0.69, and 728 the same
before step 130's five clifftop oaks, cell for cell; 733 of 1281, 0.57,
before step 117), 1011 the same (640 before step 117).
Cell for cell: the stair's 12 treads, its landings, its parapet but the
top stair's, the walkway, fingers and their 168 pile blocks, the rail,
the mooring posts and their lanterns, the trees. Not written: the hoist (post, jib,
chain and crate), the loading bay, the boats and crates, the
lanterns in the tunnel and on the landings, the foot's spruce deck (Mason
lays the path's stone bricks), the forecourt's paving; the windows in the stone rows (#215). The roof's
eaves sit a row over the walls' top, as the Python's (step 117).

    python -m pytest -q tests/test_mason_cliff_dock.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCK = os.path.join(ROOT, 'scenes', 'greymantle', 'cliff-dock')
sys.path.insert(0, ROOT)
sys.path.insert(0, DOCK)

import dock as D                                        # noqa: E402
from blockrender.mason import compile_file              # noqa: E402

DX, DY, DZ = 6, -70, 16                                  # the Python's frame to the site's
TERRAIN = {'stone', 'andesite', 'cobblestone', 'dirt', 'grass_block', 'water', 'gravel'}


class MasonCliffDock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(os.path.join(DOCK, 'cliff_dock.mason'))
        w, cls.info = D.build()
        cls.py = {(x + DX, y + DY, z + DZ): blk.name for (x, y, z), blk in w.blocks.items()}
        xs, zs = [p[0] for p in cls.py], [p[2] for p in cls.py]
        cls.ma = {p: blk.name for p, blk in cls.b.world.items()
                  if min(xs) <= p[0] <= max(xs) and min(zs) <= p[2] <= max(zs)}

    def at(self, x, y, z):
        """A Python cell in the site's frame."""
        return x + DX, y + DY, z + DZ

    def test_the_site_and_ground(self):
        g = self.b.site.ground
        self.assertEqual((self.b.site.width, self.b.site.depth), (64, 32))
        self.assertEqual((g.cliff, g.back, g.water, g.datum), (D.CLIFF_HEIGHT, D.WATER_REACH, D.WATER_DEPTH, 7))
        for x, z in ((-6, 5), (20, 12), (51, 0)):                 # the clifftop's grass and the soil under it
            for y in (D.TOP - 1, D.TOP - 2):
                p = self.at(x, y, z)
                self.assertEqual(self.ma[p], self.py[p], p)
        for z in (-16, -1):
            for y in range(D.SEABED, D.WATER_SURFACE):              # the water and its bed
                p = self.at(0, y, z)
                self.assertEqual(self.ma[p], self.py[p], p)

    def test_the_boathouse_footprint(self):
        x = self.b.box
        self.assertEqual((x.x0, x.x1, x.z0, x.z1), (D.BH_X0 + DX, D.BH_X1 + DX, D.BH_Z0 + DZ, D.BH_Z1 + DZ))
        self.assertEqual(x.base, D.TOP + DY)
        for r in range(D.STONE_ROWS + D.TIMBER_ROWS):            # every wall row is where the Python's is
            for (px, pz) in ((D.BH_X0, D.BH_Z0 + 1), (D.BH_X0 + 1, D.BH_Z1), (D.BH_X1, D.BH_Z1 - 1)):
                self.assertIn(self.at(px, D.TOP + r, pz), self.ma)
        self.assertEqual(self.ma[self.at(D.BH_X0 + 1, D.TOP, D.BH_Z0)], 'cobblestone')   # the base course
        self.assertEqual(self.ma[self.at(D.BH_X0 + 1, D.TOP + 3, D.BH_Z1)], 'spruce_planks')   # a timber row
        door = self.b.door.at['right']
        self.assertEqual((door[0], door[2]), (D.BH_X1 + DX, D.DOOR_Z + DZ))

    def test_the_stair_cell_for_cell(self):
        lay = self.info
        for x, y in lay['stairs']:
            for z in (1, 2):
                p = self.at(x, y, z)
                self.assertEqual(self.ma.get(p), self.py[p], p)
                self.assertFalse([q for q in self.ma if (q[0], q[2]) == (p[0], p[2]) and q[1] > p[1]], p)
        for x, y in lay['landings']:
            for z in (1, 2):
                self.assertIn(self.ma[self.at(x, y, z)], ('stone_bricks', 'cracked_stone_bricks'))
        for x, y in lay['parapets'][1:]:                           # not the top stair's: it is level with the top
            p = self.at(x, y, 0)
            self.assertEqual(self.ma.get(p), 'stone_brick_wall', p)

    def test_the_foot_tunnel(self):
        for x in range(D.FOOT_X, D.FOOT_X + D.FOOT_LEN):
            for z in range(0, 1 + D.STAIR_WIDTH):
                self.assertIn(self.at(x, D.WATER_SURFACE, z), self.ma)
                for y in range(D.WATER_SURFACE + 1, D.WATER_SURFACE + 1 + D.FOOT_CLEAR):
                    self.assertNotIn(self.at(x, y, z), self.ma)
                self.assertIn(self.at(x, D.WATER_SURFACE + 1 + D.FOOT_CLEAR, z), self.ma)   # the roof over it

    def test_the_dock_cell_for_cell(self):
        for name in ('spruce_planks', 'spruce_fence', 'spruce_log'):
            cells = [p for p, n in self.py.items() if n == name and p[1] <= D.DECK_TOP + 2 + DY and p[2] < DZ]
            same = [p for p in cells if self.ma.get(p) == name]
            self.assertEqual(len(same), len(cells), name)
        d = self.b.dock
        self.assertEqual(d.fingers, [(a + DX, b + DX) for a, b in self.info['fingers']])
        self.assertEqual(d.water, [(a + DX, b + DX) for a, b in self.info['slips']])
        self.assertEqual(d.y, D.WATER_SURFACE + DY)

    def test_the_lanterns_on_the_dock(self):
        lit = {p for p, n in self.py.items() if n == 'lantern' and p[2] < DZ and p[1] == D.DECK_TOP + 2 + DY}
        boats = {self.at((a + b) // 2, D.WATER_SURFACE + 3, -D.WALK_W - 2 - (D.BOAT_LEN - 1) // 2)
                 for i, (a, b) in enumerate(self.info['slips']) if i in D.BOAT_SLIPS}
        self.assertEqual(len(lit - boats), 8)                     # 5 finger tips, 3 rail posts; not the boats' masts
        for p in lit - boats:
            self.assertEqual(self.ma.get(p), 'lantern', p)

    def test_the_shared_share(self):
        both = set(self.py) & set(self.ma)
        self.assertGreaterEqual(len(both) / len(set(self.py) | set(self.ma)), 0.95)
        self.assertGreaterEqual(sum(self.py[p] == self.ma[p] for p in both), 10000)
        built = lambda d: {p for p, n in d.items() if n not in TERRAIN or p[1] >= 0}   # noqa: E731
        bp, bm = built(self.py), built(self.ma)
        self.assertGreaterEqual(len(bp & bm), 1100)                       # the trees cell for cell (step 130)
        terrain = set(self.py) - bp
        self.assertEqual(terrain - set(self.ma), set())


if __name__ == '__main__':
    unittest.main()
