"""Tests for the layered tooling (castlekit + style / building / ward files).

    python -m unittest discover -s scenes/modular-castle -p 'test_*.py'
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from castlekit import Style, Ward, forms, specs         # noqa: E402


class TestLayers(unittest.TestCase):
    def test_gatehouse_identical_to_kit(self):
        import contextlib
        import io
        import check_gatehouse_identity as C
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = C.main()
        self.assertEqual(rc, 0, out.getvalue())
        self.assertIn('old 1136, new 1136, only old 0, only new 0', out.getvalue())

    def _identical(self, name, *counts):
        import contextlib
        import io
        import check_identity as C
        with contextlib.redirect_stdout(io.StringIO()) as out:
            diff = C.run(name)
        self.assertEqual(diff, 0, out.getvalue())
        for n in counts:
            self.assertIn(f'old {n}, new {n}, only old 0, only new 0', out.getvalue())

    def test_stable_identical_to_vision(self):
        self._identical('stable', 548)

    def test_ring_identical_to_vision(self):
        # pads 8132, curtain 5900, gatehouse in the ward 1112, seams 257, corners 610
        self._identical('ring', 8132, 5900, 1112, 257, 610, 18355)

    def test_tower_houses_identical_to_kit(self):
        self._identical('tower_house', 1703, 20058, 1144, 1145)

    def test_hall_identical_to_kit(self):
        self._identical('hall', 866)

    def test_plots_identical_to_vision(self):
        self._identical('plots', 280, 27, 30, 26)

    def test_ward_identical_to_vision(self):
        self._identical('ward', 1703, 789, 548, 280, 68, 21463)

    def test_module_export_unchanged(self):
        import contextlib
        import io
        import module_export as ME
        with contextlib.redirect_stdout(io.StringIO()) as out:
            fails = ME.check_vision()
        self.assertEqual(fails, 0, out.getvalue())
        from blockrender.export import Model
        counts = {}
        for name in ('stable', 'stonemason'):
            w, own, _, spec = ME.build(name)
            mine = ME.select(w, own, spec['key'])[0]
            counts[name] = len(Model(ME.sub(w, mine), ME.GE.placement()).states)
        self.assertEqual(counts, {'stable': 871, 'stonemason': 2241})

    def test_every_ring_tower_keeps_the_contract(self):
        wd = Ward('v10_ward')
        w, own, infos, blds = wd.build(ids=['corner_fl', 'seam_left'])
        self.assertEqual(infos['corner_fl']['footprint'], (20, 27, 20, 27))
        self.assertEqual(infos['seam_left']['footprint'], (20, 25, 54, 57))
        for i in ('corner_fl', 'seam_left'):
            self.assertEqual(infos[i]['walk_y'], 15)

    def test_kitchen_house_identical_to_vision(self):
        self._identical('kitchen_house', 789, 19072)

    def test_roles_and_colourways(self):
        st = Style('greymantle')
        light, dark = st.roles('light'), st.roles('dark')
        self.assertEqual(light('accent_a'), 'polished_diorite')
        self.assertEqual(dark('accent_a'), 'deepslate_bricks')
        self.assertEqual(light('accent_b_stairs'), 'deepslate_brick_stairs')
        self.assertEqual(st.roles('light', {'banner': 'blue_banner'})('banner'), 'blue_banner')
        self.assertEqual(st.p.storey, 6)
        with self.assertRaises(KeyError):
            light('no_such_role')

    def test_every_gate_form_keeps_the_contract(self):
        wd = Ward('v10_ward')
        for kind, name in forms.available('gate'):
            w, own, infos, blds = wd.build(ids=['gatehouse'], forms={'gatehouse': name})
            info = infos['gatehouse']
            self.assertEqual(info['opening'][0], 4, name)            # spec opening width
            self.assertEqual(info['passage'][:2], (62, 65), name)    # same centred passage
            self.assertGreater(len(own['gatehouse']), 0)

    def test_barbican_contract(self):
        wd = Ward('v10_ward')
        w, own, infos, blds = wd.build(ids=['gatehouse'], forms={'gatehouse': 'barbican'})
        info, p = infos['gatehouse'], wd.style.p
        m = blds['gatehouse'].m
        self.assertEqual(info['opening'], (4, p.clear))
        self.assertEqual(info['passage_depth'], m['project'] + p.wall_thick)
        self.assertEqual(info['passage'], (62, 65, wd.ring[2] - m['project'],
                                           wd.ring[2] + p.wall_thick - 1))
        self.assertEqual(info['walk_y'], wd.g + p.wall_walk)
        x0 = info['footprint'][0]
        for x in (x0, x0 + 11):                      # the walk is open on both side walls
            for dx in (1, 2) if x == x0 else (-1, -2):
                self.assertIsNone(w.get(x + dx, info['walk_y'], wd.ring[2]))
                self.assertIsNotNone(w.get(x + dx, info['walk_y'] - 1, wd.ring[2] - 3))
        for z in range(info['passage'][2], info['passage'][3] + 1):   # clear passage
            for x in range(62, 66):
                self.assertIsNone(w.get(x, wd.g, z), (x, z))
        with self.assertRaises(ValueError):
            from castlekit.forms import gate_barbican
            gate_barbican.footprint(dict(m, width=13), p)

    def test_other_walls_rotate(self):
        wd = Ward('v10_ward')
        n_front = len(wd.build(ids=['gatehouse'])[1]['gatehouse'])
        wd.placements['gatehouse'] = dict(wd.placements['gatehouse'], wall='right', plot=[3, 1])
        w, own, infos, _ = wd.build(ids=['gatehouse'])
        fp = infos['gatehouse']['footprint']
        self.assertEqual(len(own['gatehouse']), n_front)
        self.assertEqual((fp[1] - fp[0] + 1, fp[3] - fp[2] + 1), (9, 12))   # turned
        self.assertGreater(fp[1], wd.ring[1])               # towers project into the field (+x)

    def test_curtain_variants_contract(self):
        # every named curtain variant only adds texture on the field side:
        # the ward side of the field face, every tower and the gate stay as
        # built, nothing reaches more than 2 past a field face, and the ring's
        # outer extents (the paste corner) do not move
        from check_identity import RING_IDS
        wd = Ward('v10_ward')
        rx0, rx1, rz0, rz1 = wd.ring
        w0, o0, _, _ = wd.build(ids=RING_IDS, curtain=True)
        ext = lambda w: [f(p[i] for p in w.blocks) for i in range(3) for f in (min, max)]  # noqa
        names = wd.curtain_spec().variants()
        self.assertEqual(names, ['banded', 'buttressed', 'corbelled', 'full'])
        inner = lambda p: rx0 < p[0] < rx1 and rz0 < p[2] < rz1   # noqa: E731
        for v in names:
            w1, o1, infos, _ = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': v})
            self.assertEqual(ext(w1), ext(w0), v)
            for k in o0:
                if k != 'curtain':
                    self.assertTrue(all(w1.blocks.get(q) == w0.blocks[q] for q in o0[k]), (v, k))
            for q in set(w0.blocks) | set(w1.blocks):
                if inner(q):
                    self.assertEqual(w0.blocks.get(q), w1.blocks.get(q), (v, q))
                else:
                    self.assertTrue(rx0 - 2 <= q[0] <= rx1 + 2 and rz0 - 2 <= q[2] <= rz1 + 2 or
                                    q in w0.blocks, (v, q))
            self.assertGreater(len(o1['curtain']), len(o0['curtain']), v)
        # corbels: upside-down stairs under the overhang, facing the wall, on every side
        w1, _, infos, _ = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': 'corbelled'})
        y = wd.g + wd.style.p.wall_walk - 1
        x = infos['curtain']['front']['us'][0] + rx0
        z = infos['curtain']['left']['us'][0] + rz0
        for pos, facing in (((x, y, rz0 - 1), '+z'), ((x, y, rz1 + 1), '-z'),
                            ((rx0 - 1, y, z), '+x'), ((rx1 + 1, y, z), '-x')):
            b = w1.blocks[pos]
            self.assertEqual((b.name, b.props.get('facing'), b.props.get('half')),
                             ('stone_brick_stairs', facing, 'top'), pos)

    def test_curtain_default_and_bad_variant(self):
        from check_identity import RING_IDS
        wd = Ward('v10_ward')
        w0 = wd.build(ids=RING_IDS, curtain=True)[0]
        w1 = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': None})[0]
        self.assertEqual(w0.blocks, w1.blocks)
        with self.assertRaises(KeyError):
            wd.build(ids=[], curtain=True, variants={'curtain': 'no_such_variant'})
        from castlekit.forms import curtain_walk
        with self.assertRaises(KeyError):
            curtain_walk.features({'features': {'no_such_feature': {'on': True}}})
        self.assertEqual(curtain_walk.features({}), {})

    def test_comments_and_sources(self):
        raw = {'_c': 1, 'a': {'value': 4, 'source': 'USER', 'note': 'n'}, 'b': [{'_x': 0, 'y': 2}]}
        self.assertEqual(specs.clean(raw), {'a': 4, 'b': [{'y': 2}]})
        self.assertEqual(specs.sources(raw), {'a': 'USER: n'})


class TestChimneyFire(unittest.TestCase):
    """Chimney fires (styles/greymantle.json "chimney", parts.chimney_fire):
    each chimney gets exactly one lit campfire in its flue, open air above it
    to the top, a hay bale under it, and nothing else changes versus the
    fire switched off (which is what check_identity compares)."""

    WOODY = ('log', 'planks', 'wool', 'fence', 'wood', 'door', 'carpet', 'banner')

    def _pair(self, make):
        from castlekit.style import overrides
        with overrides(chimney={'fire': False}):
            off = make()
        return make(), off

    def _check(self, on, off, n, depth=1, hay=True):
        fires = sorted(p for p, b in on.blocks.items() if b.name == 'campfire' and
                       off.blocks.get(p) != b)               # hearths indoors are not new
        self.assertEqual(len(fires), n, fires)
        top = max(y for _, y, _ in on.blocks)
        expect = set()
        for x, y, z in fires:
            b = on.blocks[(x, y, z)]
            self.assertEqual((b.props.get('lit'), b.props.get('facing')), (True, '-z'))
            for yy in range(y + 1, top + 1):                   # open to the sky
                self.assertNotIn((x, yy, z), on.blocks, (x, yy, z))
            self.assertTrue(off.blocks[(x, y + depth, z)].name.endswith('_slab'))  # the cap
            for yy in range(y + 1, y + depth + 1):
                self.assertIn((x, yy, z), off.blocks)
                expect.add((x, yy, z))
            expect.add((x, y, z))
            under = on.blocks.get((x, y - 1, z))
            if hay:
                self.assertEqual(under.name, 'hay_block')
                expect.add((x, y - 1, z))
            else:
                self.assertEqual(under, off.blocks[(x, y - 1, z)])
            for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)):
                nb = on.blocks.get((x + d[0], y + d[1], z + d[2]))
                self.assertFalse(nb and any(k in nb.name for k in self.WOODY), nb)
        changed = {p for p in set(on.blocks) | set(off.blocks)
                   if on.blocks.get(p) != off.blocks.get(p)}
        self.assertEqual(changed, expect)
        return fires

    def test_style_option(self):
        st = Style('greymantle')
        self.assertEqual(st.p.chimney, {'fire': True, 'signal_hay': True, 'fire_depth': 1,
                                        'facing': '-z'})
        self.assertEqual(st.roles()('chimney_fire'), 'campfire')
        self.assertEqual(st.roles()('chimney_fire_base'), 'hay_block')

    def test_tall_tower_house_in_ward(self):
        on, off = self._pair(lambda: Ward('v10_ward').build(ids=['tall'])[0])
        (fire,) = self._check(on, off, 1)
        from blockrender.states import Mapper
        name, props = Mapper(on).state(fire)
        self.assertEqual((name, props['lit'], props['signal_fire']),
                         ('minecraft:campfire', 'true', 'true'))

    def test_whole_ward(self):
        on, off = self._pair(lambda: Ward('v10_ward').assemble()[0])
        self._check(on, off, 2)                       # the tall tower house's stack and the kitchen's

    def test_short_tower_house_and_hall(self):
        from check_identity import spec_alone
        for door in ('-z', '-x'):
            on, off = self._pair(lambda: spec_alone('short_tower_house', (0, 0, 0), door=door))
            self._check(on, off, 1)
        for cw in ('light', 'dark'):
            for door in ('+x', '-x'):
                on, off = self._pair(lambda: spec_alone('great_hall', (0, 0, 0), cw, door=door))
                self._check(on, off, 2)

    def test_building_options(self):
        from check_identity import spec_alone
        none = spec_alone('great_hall', (0, 0, 0), chimney={'fire': False})
        self.assertFalse([b for b in none.blocks.values() if b.name == 'campfire'])
        on, off = self._pair(lambda: spec_alone('tall_tower_house', (0, 0, 0),
                                                chimney={'fire_depth': 2}))
        self._check(on, off, 1, depth=2)
        on, off = self._pair(lambda: spec_alone('tall_tower_house', (0, 0, 0),
                                                chimney={'signal_hay': False}))
        self._check(on, off, 1, hay=False)


if __name__ == '__main__':
    unittest.main()
