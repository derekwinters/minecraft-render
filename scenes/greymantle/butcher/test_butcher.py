"""Butcher checks: it fits one 16 x 16 plot (everything above grade on the
usable 12 x 12 inside the 2-block lane border, the pad and lane on the plot,
some grass left); exactly one smoker (the butcher's job block) and no other
villager job block but barrels, on a working hopper feed (input from the top,
fuel from the side, output from below into a chest); exactly one bed, in the
loft; a player can walk from the lane in front of the shop door behind the
shop window, to the smoker and the hearth, up the loft stair to the bed, down
the cellar stair to the cold store and out through the yard's back gate
(stairs only, no jumping), with 3 clear rows over every tread; the hearth
fire burns on hay at the foot of a flue open to the sky; the cold store has
packed ice, blue ice, barrels and chests; the meat hangs on chains from
something; the roofs are deepslate tiles and the smokehouse hip closes; the
glow stays subtle; every block exports to a vanilla block (item frames are
entities, placed by hand).

    python -m unittest scenes/greymantle/butcher/test_butcher.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import butcher_kit as K                              # noqa: E402
from blockrender.states import Mapper, ENTITIES      # noqa: E402

W, INFO = K.build(context=False)   # the plot alone, as exported
LIGHTS = ('lantern', 'soul_lantern', 'candle', 'campfire', 'torch')


def cells(name):
    return [p for p, b in W.blocks.items() if b.name == name]


class TestButcher(unittest.TestCase):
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
                if (x, K.GROUND - 1, z) in K.stair_clear():
                    continue                                   # the opening over the cellar stair
                self.assertIsNotNone(b, (x, z))
                if not K.in_usable(x, z):
                    self.assertEqual(b.name, 'gravel', (x, z))   # the lane border stays clear gravel
                    for y in range(K.GROUND, K.GROUND + 4):
                        self.assertIsNone(W.get(x, y, z), (x, y, z))

    def test_some_grass_remains(self):
        self.assertGreaterEqual(len(K.grass_cells(W)), 15)

    def test_one_smoker_the_only_job_block(self):
        self.assertEqual(cells('smoker'), [K.SMOKER])
        others = [(p, b.name) for p, b in W.blocks.items() if b.name in K.JOB_BLOCKS and b.name != 'smoker']
        self.assertEqual(others, [])
        self.assertTrue(W.get(*K.SMOKER).get('lit'))

    def test_smoker_hopper_feed(self):
        self.assertEqual(K.check_smoker(W), {'input': True, 'output': True, 'fuel': True})
        sx, sy, sz = K.SMOKER
        self.assertEqual(sy, K.GROUND + 1)                       # raised one, as the kitchen house's
        above = W.get(sx, sy + 3, sz)
        self.assertTrue(above is None or not above.name.endswith(('_planks', '_log', 'stone_bricks')))
        # nothing solid on the input chest, so it opens

    def test_one_bed_in_the_loft(self):
        beds = [p for p, b in W.blocks.items() if b.name.endswith('_bed')]
        self.assertEqual(len(beds), 2)                 # one bed: foot and head
        self.assertEqual({p[1] for p in beds}, {K.F_LOFT})
        self.assertEqual({(x, z) for x, _, z in beds}, set(K.BED))

    def test_routes(self):
        routes = INFO['walk']
        for name in ('behind the shop window', 'the smoker', 'the hearth', 'the bed', 'the cold store',
                     'the yard', 'out of the back gate'):
            self.assertIn(name, routes)
        self.assertEqual(routes['the bed'][-1][1], K.F_LOFT)
        self.assertEqual(routes['the cold store'][-1][1], K.F_CELLAR)
        for route in routes.values():
            self.assertEqual(route[0], K.START)
            for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
                self.assertEqual(abs(x1 - x0) + abs(z1 - z0), 1)
                self.assertLessEqual(abs(l1 - l0), 1)
                if l1 > l0:                           # up only onto a stair
                    self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))

    def test_stairs(self):
        for flight, top in ((INFO['up'], K.F_LOFT), (INFO['down'], K.GROUND)):
            for x, y, z, f in flight:
                b = W.get(x, y, z)
                self.assertTrue(b is not None and b.name.endswith('_stairs') and b.get('facing') == f, (x, y, z, b))
                for dy in range(1, K.HEADROOM + 1):
                    self.assertTrue(K._free(W, x, y + dy, z), f'headroom over {(x, y, z)}: {W.get(x, y + dy, z)}')
        self.assertEqual(INFO['up'][-1][1] + 1, K.F_LOFT)
        self.assertEqual(INFO['down'][-1][1], K.F_CELLAR)
        steps = {(x, z) for x, _, z in INFO['walk']['the bed']}
        for x, _, z, _ in INFO['up']:
            self.assertIn((x, z), steps)              # the route climbs every tread
        steps = {(x, z) for x, _, z in INFO['walk']['the cold store']}
        for x, _, z, _ in INFO['down']:
            self.assertIn((x, z), steps)

    def test_hearth_and_flue(self):
        fx, fy, fz = K.FIRE
        fire = W.get(fx, fy, fz)
        self.assertEqual(fire.name, 'campfire')
        self.assertEqual(W.get(fx, fy - 1, fz).name, 'hay_block')      # signal fire: the smoke climbs the flue
        top = max(y for _, y, _ in W.blocks)
        for y in range(fy + 1, top + 1):
            self.assertIsNone(W.get(fx, y, fz), (fx, y, fz))           # flue open to the sky
        self.assertEqual(K.CHIM_TOP, top)
        self.assertGreater(K.CHIM_TOP, K.RIDGE_Y)                      # above both roofs
        for x, z in ((fx, fz - 1), (fx, fz + 1), (fx + 1, fz), (fx - 1, fz)):   # flue walled round above the hood
            for y in range(K.HOOD_Y + 1, K.CHIM_TOP + 1):
                self.assertIsNotNone(W.get(x, y, z), (x, y, z))
        hood = W.get(fx - 1, K.HOOD_Y, fz)
        self.assertTrue(hood.name.endswith('_stairs') and hood.get('half') == 'top')
        self.assertEqual(len(cells('campfire')), 1)

    def test_cold_store(self):
        ice = [p for p in cells('packed_ice') + cells('blue_ice')]
        self.assertGreaterEqual(len(cells('packed_ice')), 8)
        self.assertGreaterEqual(len(cells('blue_ice')), 2)
        for x, y, z in ice:
            self.assertLess(y, K.GROUND - 1)                           # all of it in the cellar
        cellar = lambda p: K.F_CELLAR <= p[1] < K.GROUND - 1           # noqa: E731
        self.assertGreaterEqual(len([p for p in cells('barrel') if cellar(p)]), 3)
        self.assertGreaterEqual(len([p for p in cells('chest') if cellar(p)]), 2)

    def test_meat_hangs_on_chains(self):
        meat = cells('nether_wart_block')
        self.assertGreaterEqual(len(meat), 10)
        for x, y, z in meat:
            self.assertEqual(W.get(x, y + 1, z).name, 'chain', (x, y, z))
        for x, y, z in cells('chain'):
            self.assertIsNotNone(W.get(x, y + 1, z), (x, y, z))      # every chain hangs from something
        smoke = [(x, y, z) for x, y, z in meat if K.HX0 < x < K.HX1 and K.Z0 < z < K.Z1]
        self.assertGreaterEqual(len(smoke), 4)                         # on the smokehouse racks

    def test_things_hang_from_something(self):
        for (x, y, z), b in W.blocks.items():
            if b.name.endswith('_hanging_sign') or (b.name.endswith('lantern') and b.get('hanging')):
                self.assertIsNotNone(W.get(x, y + 1, z), (x, y, z, b.name))

    def test_roofs(self):
        for x in range(K.X0, K.X1 + 1):
            for z in range(K.ROOF_Z[0], K.ROOF_Z[1] + 1):
                b = W.get(x, K.roof_y(x), z)
                self.assertTrue(b is not None and b.name.startswith('deepslate_tile'), (x, z, b))
        for x, z, k in K.hip_cells():                  # the hip closes (the stack takes its corner)
            if x == K.HX0 or (x, z) == K.FLUE:
                continue                               # the shop's eave; the open flue
            b = W.get(x, K.PLATE_Y + k, z)
            self.assertIsNotNone(b, (x, z, k))
        for z in range(K.Z0 + 1, K.Z1):                # the valley between the roofs is closed
            self.assertIsNotNone(W.get(K.HX0 + 1, K.PLATE_Y, z))

    def test_yard(self):
        gates = cells('spruce_fence_gate')
        self.assertEqual(sorted((x, z) for x, _, z in gates), [(x, K.YARD_Z[1]) for x in K.GATE_X])
        self.assertGreaterEqual(len(cells('spruce_log')), 4)          # the woodpile
        self.assertEqual(len(cells('water')), 2)                       # the trough, contained
        for x, y, z in cells('water'):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                self.assertIsNotNone(W.get(x + dx, y, z + dz), (x + dx, y, z + dz))
            self.assertIsNotNone(W.get(x, y - 1, z))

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
