"""Ship options at the cliff dock: each ship fits the crane berth, floats
clear of the (deepened) bed, keeps off the dock and leaves the dock build
itself unchanged."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(HERE))))

import dock as D                                     # noqa: E402
import ships as S                                    # noqa: E402

LOOSE = {'water', 'air'}


class TestShips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dock, _ = D.build()                 # as the ship scenes see it: extended, deepened
        S.extend_west(cls.dock, S.WEST_X)
        S.deepen(cls.dock, S.SHIP_SEABED)

    def test_dock_build_unchanged(self):
        """The ship scenes change only their own copy of the dock."""
        a, _ = D.build()
        S.berth_world('d')
        b, _ = D.build()
        self.assertEqual(a.blocks, b.blocks)

    def test_each_ship_fits_the_berth(self):
        for k in S.OPTIONS:
            with self.subTest(option=k):
                ship, info = S.ship_world(k)
                (x0, y0, z0), (x1, y1, z1) = ship.bounds()
                self.assertLessEqual(x1, S.BERTH_X1)          # clear of the first finger pier
                self.assertGreaterEqual(x0, S.WEST_X)         # water under the bowsprit
                self.assertGreater(y0, S.SHIP_SEABED)          # keel above the deepened bed
                self.assertGreaterEqual(z0, -D.WATER_REACH)   # inside the water
                hull_z1 = S.DOCK_SIDE_Z
                self.assertEqual(info['zc'] + S.HALF_BEAMS[k], hull_z1)

    def test_ships_keep_off_the_dock(self):
        """No ship block lands on a dock block other than water, except the
        gangway step in the gap between the hull and the walkway."""
        for k in S.OPTIONS:
            with self.subTest(option=k):
                ship, _ = S.ship_world(k)
                for (x, y, z), b in ship.blocks.items():
                    d = self.dock.get(x, y, z)
                    if d is not None and d.name not in LOOSE:
                        self.fail(f'{k}: {b.name} at {(x, y, z)} hits {d.name}')
                gang = [p for p, b in ship.blocks.items() if p[2] == S.DOCK_SIDE_Z + 1 and p[1] <= D.DECK_TOP
                        and not b.name.endswith('trapdoor')]   # shields hang in the gap
                self.assertTrue(gang and all(p[0] == S.GANGWAY_X for p in gang), gang)


    def test_e_and_f_sit_between_c_and_d(self):
        """The user's brief for E and F: between C and D in size, long and low, a few levels."""
        _, c = S.ship_world('c')
        _, d = S.ship_world('d')
        for k in ('e', 'f'):
            with self.subTest(option=k):
                _, i = S.ship_world(k)
                self.assertTrue(c['length'] < i['length'] < d['length'])
                self.assertTrue(c['beam'] < i['beam'] < d['beam'])
                self.assertLessEqual(i['mast_h'], 18)
                wk, q, p, fc = i['levels']
                self.assertTrue(wk < q < p and wk < fc)     # main deck, 2 castle tiers, forecastle


    def test_g_options_are_f_body_with_e_sails(self):
        """The user's pick, "F body, E sail": G1 and G2 keep F's body shape (everything
        up to the castle tops, masts aside) and carry square sails (G2 red and white, G1 the pirate flag);
        no lateen and no spruce. G2 keeps F's materials block for block; G1 swaps
        F's mangrove for dark oak (the user's hull pick) and carries the pirate flag."""
        f_ship, _ = S.ship_world('f')
        top = S.WS + max(S.ship_world('f')[1]['levels']) + 1     # castle rails
        g1_swap = {S.F_HULL: S.G1_HULL, S.F_CASTLE_MATS['post']: S.G1_POST}
        def body(w, swap=None):
            return {p: (swap or {}).get(b.name, b.name) for p, b in w.blocks.items() if p[1] <= top
                    and b.name not in ('white_wool', 'red_wool', 'black_wool', S.F_SPAR, 'oak_stairs')}
        for k, masts, swap in (('g1', 1, g1_swap), ('g2', 2, None)):
            with self.subTest(option=k):
                w, i = S.ship_world(k)
                self.assertEqual(body(w), body(f_ship, swap))
                self.assertEqual(i['masts'], masts)
                names = {b.name for b in w.blocks.values()}
                self.assertIn('white_wool', names)
                self.assertFalse([n for n in names if 'spruce' in n])
                stairs = [p for p, b in w.blocks.items() if b.name == 'oak_stairs']
                self.assertEqual(len(stairs), 1)                 # the gangway step only, no lateen yard
        g1, _ = S.ship_world('g1')
        names = {b.name for b in g1.blocks.values()}
        self.assertFalse([n for n in names if 'mangrove' in n])  # The user has no mangrove yet
        self.assertNotIn('red_wool', names)                       # the pirate flag: black and white only
        self.assertIn('black_banner', names)
        sail = [b.name for (x, y, z), b in g1.blocks.items() if x == S.F_X_STERN - S.G1_MAST_U - 1
                and b.name.endswith('_wool')]
        pattern = ''.join(S.G1_SAIL_PATTERN)
        self.assertEqual(sail.count('white_wool'), pattern.count('#'))
        self.assertEqual(sail.count('black_wool'), pattern.count('.'))

if __name__ == '__main__':
    unittest.main()
