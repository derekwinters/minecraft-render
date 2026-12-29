"""The lava house in Mason (scenes/greymantle/lava_house/lava_house.mason.yaml):
its 20 lava columns, the curb and viewing holes, the gallery, the stair, the
smelting hall and the heat vent, in the file's own frame (the door at the
front, y 0 the walking level); and ward 1 stamping it on plot (3, 1).

    python -m pytest -q tests/test_mason_lava_house.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'greymantle')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file, compile_text        # noqa: E402
from blockrender.mason.reading import MasonError                # noqa: E402

FILE = os.path.join(STYLE, 'lava_house', 'lava_house.mason.yaml')
FLAMMABLE = ('planks', 'log', 'wool', 'hay', 'fence', 'leaves', 'barrel', 'banner', 'oak', 'spruce')


def name(b, x, y, z):
    blk = b.world.get(x, y, z)
    return blk.name if blk else None


class LavaHouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(FILE)
        cls.c = cls.b.lava_house

    def test_the_columns(self):
        cols = self.c['columns']
        self.assertEqual(len(cols), 20)
        full = 0
        for x, z in cols:
            self.assertIn(name(self.b, x, 0, z), ('cauldron', 'lava_cauldron'))
            self.assertEqual([name(self.b, x, y, z) for y in (1, 2, 3)], ['pointed_dripstone', 'dripstone_block', 'lava'])
            self.assertEqual(self.b.world.get(x, 1, z).props['direction'], 'down')
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):    # each source closed on its sides
                self.assertIsNotNone(self.b.world.get(x + dx, 3, z + dz))
            for y in self.c['drow']:                            # the viewing hole over it
                self.assertIsNone(self.b.world.get(x, y, z))
            full += name(self.b, x, 0, z) == 'lava_cauldron'
        self.assertEqual(full, 10)                              # half of them full

    def test_the_gallery_is_railed(self):
        cols, up = set(self.c['columns']), self.c['upper']
        for x, z in cols:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, z + dz)
                if q not in cols:
                    self.assertIsNotNone(self.b.world.get(q[0], up, q[1]), q)   # a rail or a post at every edge

    def test_the_stair_climbs_to_the_gallery(self):
        stair = self.c['stair']
        self.assertEqual(len(stair), 6)
        for x, y, z in stair:
            self.assertEqual(name(self.b, x, y, z), 'stone_brick_stairs')
            for up in (1, 2):
                self.assertIsNone(self.b.world.get(x, y + up, z), (x, y, z))
        self.assertEqual(stair[-1][1] + 1, self.c['upper'])

    def test_the_smelting_hall(self):
        h = self.c['hall']
        for x, kind in h['units']:
            self.assertEqual(name(self.b, x, 0, h['row']), kind)
            self.assertEqual(self.b.world.get(x, 1, h['row']).props['facing'], 'down')
            self.assertEqual(name(self.b, x, 2, h['row']), 'chest')
            self.assertEqual(name(self.b, x + 1, 0, h['row']), 'hopper')
            self.assertEqual(name(self.b, x, -1, h['row']), 'hopper')
        self.assertTrue(all(name(self.b, x, -1, h['chain']) == 'hopper' for x in range(h['x0'], h['last'] + 1)))
        self.assertEqual(name(self.b, *h['out']), 'chest')

    def test_the_heat_vent_and_fire_safety(self):
        fx, fy, fz = self.c['fire']
        self.assertEqual(name(self.b, fx, fy, fz), 'campfire')
        self.assertEqual(sum(1 for blk in self.b.world.blocks.values() if blk.name == 'pale_oak_trapdoor'), 3)
        lava = [p for p, blk in self.b.world.items() if blk.name in ('lava', 'lava_cauldron')]
        near = [(p, blk.name) for p, blk in self.b.world.items() if any(f in blk.name for f in FLAMMABLE)
                and any(max(abs(p[i] - q[i]) for i in range(3)) <= 3 for q in lava)]
        self.assertEqual(near, [])

    def test_the_ward_stamps_it(self):
        sys.path.insert(0, STYLE)
        from castlekit import Ward
        wd = Ward('v10_ward')
        self.assertEqual(wd.placements['lava_house']['turn'], 3)
        w, own, infos, blds = wd.build(ids=['lava_house'])
        self.assertEqual(blds['lava_house'].kind, 'mason')
        names = [w.blocks[p].name for p in own['lava_house']]
        self.assertEqual(names.count('lava'), 20)
        door = [w.blocks[p] for p in own['lava_house'] if w.blocks[p].name == 'iron_door']
        self.assertTrue(door and all(d.props['facing'] == '-x' for d in door))   # onto the lane to the west

    def test_a_lava_house_needs_its_strips(self):
        with self.assertRaises(MasonError):
            compile_text('theme: greymantle\nsite: 1x1 chunks\nbuildings:\n  - name: house\n'
                         '    at: {left: 2, front: 2}\n    lava house: 12 wide, 12 deep, iron double door 3 tall at 5\n',
                         'h.mason.yaml')


if __name__ == '__main__':
    unittest.main()
