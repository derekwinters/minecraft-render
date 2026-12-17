"""Apothecary (oast house) checks: it fits one 16 x 16 plot (everything above
grade on the usable 12 x 12 inside the 2-block lane border, the pad and lane
on the plot, some grass left showing on the usable area); exactly one bed, and exactly one brewing
stand touching the bed's head (the cleric's job block); a player can walk
from the lane in front of the shop door behind the counter, into the cleric's
alcove, into the kiln stillroom, up the curved stair to the drying floor and
out through the back door into the garden (stairs only, no jumping); the
curved stair rises one per tread round the drum wall with 3 clear rows over
every tread; the cone closes, open only at the cowl's vent; the range has a
hipped roof (no gable) well below the cone; nether wart grows on soul sand,
mushrooms on podzol under cover; the hanging things hang from something; the
glow stays subtle; no timber-frame or plaster look; every block exports to a
vanilla block (item frames are entities, placed by hand).

    python -m unittest scenes/greymantle/apothecary/test_apothecary.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apothecary_kit as K                           # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

W, INFO = K.build(context=False)   # the plot alone, as exported
LIGHTS = ('lantern', 'soul_lantern', 'candle', 'campfire', 'torch')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


class TestApothecary(unittest.TestCase):
    def test_everything_above_grade_in_the_usable_12_by_12(self):
        self.assertEqual(K.PLOT, 16)
        self.assertEqual(K.USABLE, (2, 13))
        above = [p for p in W.blocks if p[1] >= K.GROUND]
        self.assertTrue(above)
        for x, y, z in above:
            self.assertTrue(K.in_usable(x, z), (x, y, z, W.get(x, y, z).name))
        for x, y, z in W.blocks:                       # and nothing at all off the plot
            self.assertTrue(K.in_plot(x, z), (x, y, z))

    def test_pad_and_lane(self):
        for x in range(K.PLOT):
            for z in range(K.PLOT):
                b = W.get(x, K.GROUND - 1, z)
                self.assertIsNotNone(b, (x, z))
                if not K.in_usable(x, z):
                    self.assertEqual(b.name, 'gravel', (x, z))   # the lane border stays clear gravel
                    for y in range(K.GROUND, K.GROUND + 4):
                        self.assertIsNone(W.get(x, y, z), (x, y, z))

    def test_some_grass_remains(self):
        grass = K.grass_cells(W)
        usable = (K.USABLE[1] - K.USABLE[0] + 1) ** 2
        self.assertGreaterEqual(len(grass), 24)        # a little grass round the building and the garden
        self.assertLess(len(grass), usable // 2)       # ... not a lawn with a hut on it
        self.assertTrue(any(z == K.USABLE[0] for _, z in grass))       # along the front
        self.assertTrue(any(x == K.USABLE[1] for x, _ in grass))       # along the east side

    def test_one_bed_beside_the_one_brewing_stand(self):
        beds = [p for p, b in W.blocks.items() if b.name.endswith('_bed')]
        self.assertEqual(len(beds), 2)                 # one bed: foot and head
        stands = cells('brewing_stand')
        self.assertEqual(stands, [(K.BREW[0], K.GROUND, K.BREW[1])])   # one job block, unambiguous
        head = next(p for p in beds if W.get(*p).get('part') == 'head')
        sx, sy, sz = stands[0]
        self.assertEqual(abs(head[0] - sx) + abs(head[2] - sz), 1)     # touching the bed's head
        self.assertEqual(head[1], sy)

    def test_cleric_alcove_under_an_arch_with_a_candle(self):
        for x in range(K.ALCOVE_X[0], K.ALCOVE_X[1] + 1):
            self.assertTrue(W.get(x, K.ARCH_Y, K.ARCH_Z).name.endswith('_stairs'))
            self.assertEqual(W.get(x, K.ARCH_Y, K.ARCH_Z).get('half'), 'top')
            for y in (K.GROUND, K.GROUND + 1):
                self.assertIsNone(W.get(x, y, K.ARCH_Z))   # the opening under the arch
        self.assertEqual(W.get(*K.CANDLE).name, 'candle')

    def test_routes(self):
        routes = INFO['walk']
        for name in ('behind the counter', "cleric's corner", 'stillroom', 'drying floor', 'garden',
                     'nether wart'):
            self.assertIn(name, routes)
        self.assertEqual(routes['drying floor'][-1][1], K.F_DRY)
        for route in routes.values():
            self.assertEqual(route[0], K.START)
            for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
                self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
                self.assertLessEqual(abs(l1 - l0), 1)
                if l1 > l0:                           # up only onto a stair
                    self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))

    def test_drying_floor_up_the_curved_stair(self):
        route = INFO['walk']['drying floor']
        steps = {(x, z) for x, _, z in route}
        for x, y, z, _ in INFO['flight']:
            self.assertIn((x, z), steps)              # the route climbs every tread
        self.assertIn((K.KILN_DOOR[0], K.GROUND, K.KILN_DOOR[1]), route)   # through the range -> kiln doorway

    def test_curved_stair(self):
        self.assertEqual(K.check_flight(W), len(K.STAIR))
        facings = {f for _, _, _, f in INFO['flight']}
        self.assertGreaterEqual(len(facings), 2)      # it turns: a curved stair, not a straight flight

    def test_round_drum(self):
        self.assertEqual(len(K.DRUM), sum(K.DRUM_ROWS))
        mirror = {(2 * K.KX - x, z) for x, z in K.DRUM}
        turn = {(K.KX + (z - K.KZ), K.KZ + (x - K.KX)) for x, z in K.DRUM}
        self.assertEqual(mirror, K.DRUM)
        self.assertEqual(turn, K.DRUM)                # a true circle: symmetric both ways and under a turn
        for x, z in K.ring(K.DRUM):
            self.assertIsNotNone(W.get(x, K.DRUM_TOP, z))

    def test_cone_closes(self):
        leaks, vents = K.cone_openings(W)
        self.assertEqual(leaks, set())
        self.assertEqual(vents, set(K.VENT))          # open only at the cowl's vent
        self.assertGreater(K.CONE_TOP, K.RIDGE_TOP + 5)    # rises well above the range
        for (x, y, z) in K.VENT:
            self.assertEqual(W.get(x, K.COWL_CAP, z).name, 'calcite')   # capped over the vent

    def test_hipped_range_roof(self):
        for x, z, k in K.hip_cells():
            if (x, z) in K.DRUM:
                continue
            y, kind = K.hip_block(k)
            b = W.get(x, y, z)
            self.assertIsNotNone(b, (x, y, z))
            self.assertTrue(b.name.startswith('deepslate_tile'), b.name)
        for x in (K.X0, K.X1):                          # no gable: nothing over the end walls above the eave ring
            for z in range(K.Z0 + 1, K.Z1):
                if (x, z) in K.DRUM:                    # the kiln drum shares the range's back-east corner
                    continue
                for y in range(K.CEIL_Y + 1, K.CEIL_Y + 4):
                    b = W.get(x, y, z)
                    self.assertTrue(b is None or b.name.startswith('deepslate_tile'), (x, y, z, b))

    def test_no_timber_frame_or_plaster(self):
        names = {b.name for b in W.blocks.values()}
        for name in ('dark_oak_log', 'dark_oak_planks', 'dark_oak_stairs', 'dark_oak_slab'):
            self.assertNotIn(name, names)
        calcite = cells('calcite')
        self.assertTrue(calcite)
        self.assertTrue(all(y > K.CONE_TOP for _, y, _ in calcite))   # calcite only in the cowl

    def test_nether_wart_on_soul_sand(self):
        wart = cells('nether_wart')
        self.assertGreaterEqual(len(wart), 4)
        for x, y, z in wart:
            self.assertEqual(W.get(x, y - 1, z).name, 'soul_sand', (x, y, z))

    def test_mushrooms_covered_on_podzol(self):
        mush = cells('red_mushroom') + cells('brown_mushroom')
        self.assertGreaterEqual(len(mush), 4)
        for x, y, z in mush:
            self.assertEqual(W.get(x, y - 1, z).name, 'podzol')
            covered = any(W.get(x, yy, z) is not None for yy in range(y + 1, y + 4))
            self.assertTrue(covered, (x, y, z))        # under the cold frame's glass

    def test_garden_plants(self):
        self.assertGreaterEqual(len(cells('sweet_berry_bush')), 2)
        cauldrons = [W.get(*p) for p in cells('cauldron')]
        self.assertGreaterEqual(len(cauldrons), 6)     # four round the fire, the drip, the rain cauldron
        self.assertEqual(W.get(K.RAIN[0], K.GROUND, K.RAIN[1]).name, 'cauldron')

    def test_stillroom(self):
        self.assertEqual(W.get(K.KX, K.GROUND - 1, K.KZ).name, 'campfire')
        for dx, dz in K.CAULDRONS:
            self.assertEqual(W.get(K.KX + dx, K.GROUND, K.KZ + dz).name, 'cauldron')
        self.assertEqual(W.get(K.KX, K.F_DRY - 1, K.KZ).name, 'copper_grate')   # vents up through the floor
        sx, sz = K.KX + K.STILL[0], K.KZ + K.STILL[1]
        self.assertEqual(W.get(sx, K.GROUND, sz).name, 'copper_block')
        self.assertEqual(W.get(sx + 2, K.PIPE_Y, sz).name, 'weathered_cut_copper')   # the pipe outside
        self.assertEqual(W.get(*K.DRIP).name, 'cauldron')

    def test_things_hang_from_something(self):
        for (x, y, z), b in W.blocks.items():
            if b.name.endswith('_hanging_sign') or b.name == 'hanging_roots' or \
                    (b.name.endswith('lantern') and b.get('hanging')):
                self.assertIsNotNone(W.get(x, y + 1, z), (x, y, z, b.name))
        self.assertGreaterEqual(len(cells('hanging_roots')), 12)
        self.assertGreaterEqual(len(cells('cobweb')), 3)

    def test_subtle_glow(self):
        lights = [b for b in W.blocks.values() if b.name in LIGHTS]
        self.assertLessEqual(len(lights), K.LIGHTS_MAX)

    def test_exports_as_vanilla(self):
        m = Mapper(W)
        for pos, b in W.blocks.items():
            if b.name in ENTITIES:
                continue
            self.assertIsNotNone(m.state(pos), (pos, b))


if __name__ == '__main__':
    unittest.main()
