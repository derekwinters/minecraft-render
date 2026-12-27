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
        """The brief for E and F: between C and D in size, long and low, a few levels."""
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
        """The chosen combination, F's body with E's sail: G1 and G2 keep F's body shape (everything
        up to the castle tops, masts aside) and carry square sails (G2 red and white, G1 the pirate flag);
        no lateen and no spruce. G2 keeps F's materials block for block; G1 swaps
        F's mangrove for dark oak (the chosen hull wood) and carries the pirate flag."""
        f_ship, _ = S.ship_world('f')
        top = S.WS + max(S.ship_world('f')[1]['levels']) + 1     # castle rails
        g1_swap = {S.F_HULL: S.G1_HULL, S.F_CASTLE_MATS['post']: S.G1_POST}
        def body(w, swap=None):
            return {p: (swap or {}).get(b.name, b.name) for p, b in w.blocks.items() if p[1] <= top
                    and b.name not in ('white_wool', 'red_wool', 'black_wool', S.F_SPAR, 'oak_stairs')}
        for k, masts, swap in (('g1', 1, g1_swap), ('g2', 2, None)):
            with self.subTest(option=k):
                w, i = S.ship_world(k, **({'decor': False} if k == 'g1' else {}))
                self.assertEqual(body(w), body(f_ship, swap))
                self.assertEqual(i['masts'], masts)
                names = {b.name for b in w.blocks.values()}
                self.assertIn('white_wool', names)
                self.assertFalse([n for n in names if 'spruce' in n])
                stairs = [p for p, b in w.blocks.items() if b.name == 'oak_stairs']
                self.assertEqual(len(stairs), 1)                 # the gangway step only, no lateen yard
        g1, _ = S.ship_world('g1')
        names = {b.name for b in g1.blocks.values()}
        self.assertFalse([n for n in names if 'mangrove' in n])  # no mangrove on hand yet
        self.assertNotIn('red_wool', names)                       # the pirate flag: black and white only
        self.assertIn('black_banner', names)
        sail = [b.name for (x, y, z), b in g1.blocks.items() if x == S.F_X_STERN - S.G1_MAST_U - 1
                and b.name.endswith('_wool')]
        pattern = ''.join(S.G1_SAIL_PATTERN)
        self.assertEqual(sail.count('white_wool'), pattern.count('#'))
        self.assertEqual(sail.count('black_wool'), pattern.count('.'))

    def _g1_cells(self, w, i):
        """{(u, h, v): block} of a G1 world in ship-local cells."""
        return {(i['x_stern'] - x, y - S.WS, z - i['zc']): b for (x, y, z), b in w.blocks.items()}

    def test_g1_rooms_match_the_stated_sizes(self):
        """The bare model's room interiors: the lower room 4 deep x 5 wide plus a 1 deep x 3 wide
        alcove at the stern end, the upper room 2 deep x 3 wide (its forward row also has one
        cell each side). 'Deep' runs along the ship, 'wide' across it."""
        w, i = S.ship_world('g1', decor=False)
        cells = self._g1_cells(w, i)
        top = i['hull'].top()
        def air(h, u0, u1):          # air cells inside the hull outline
            return {(u, v) for u in range(u0, u1 + 1) for v in range(-top[u], top[u] + 1)
                    if (u, h, v) not in cells}
        def box(r):
            (u0, u1), (v0, v1) = r
            return {(u, v) for u in range(u0, u1 + 1) for v in range(v0, v1 + 1)}
        for h in (S.G1_LOWER_H, S.G1_LOWER_H + 1):
            self.assertEqual(air(h, 0, S.F_CASTLE_U[1] - 1), box(S.G1_LOWER_ROOM) | box(S.G1_LOWER_ALCOVE))
        self.assertEqual(len(box(S.G1_LOWER_ROOM)), 4 * 5)
        self.assertEqual(len(box(S.G1_LOWER_ALCOVE)), 1 * 3)
        for h in (S.G1_UPPER_H, S.G1_UPPER_H + 1):
            self.assertEqual(air(h, 0, S.F_POOP_U[1] - 1), box(S.G1_UPPER_ROOM) | set(S.G1_UPPER_SIDE))

    def test_g1_decoration_only_adds(self):
        """Decoration changes no block of the bare G1 (it may already be built): it only fills air
        cells, inside the hull outline, never in a door, its landing, the gangway or the deck
        centreline (carpet aside), and the materials list counts exactly what is placed."""
        bare, i0 = S.ship_world('g1', decor=False)
        deco, i1 = S.ship_world('g1')
        for p, b in bare.blocks.items():
            self.assertEqual((deco.get(*p).name, deco.get(*p).props), (b.name, b.props), p)
        added = {p: b for p, b in deco.blocks.items() if p not in bare.blocks}
        self.assertTrue(added)
        top = i1['hull'].top()
        keep = set(S.G1_KEEP_CLEAR)
        for (u, h, v), b in self._g1_cells(deco, i1).items():
            if (i1['x_stern'] - u, S.WS + h, i1['zc'] + v) not in added:
                continue
            self.assertIn(u, top, (u, h, v, b.name))
            self.assertLessEqual(abs(v), top[u], (u, h, v, b.name))
            if b.name not in ('blue_carpet',):
                self.assertNotIn((u, h, v), keep, b.name)
        counts = {}
        for b in added.values():
            if b.name.endswith('_bed') and b.props.get('part') == 'head':
                continue
            counts[b.name] = counts.get(b.name, 0) + (b.props.get('count', 1) if b.name == 'candle' else 1)
        self.assertEqual(counts, S.g1_decor_materials())

if __name__ == '__main__':
    unittest.main()
