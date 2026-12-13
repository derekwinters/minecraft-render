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
        self._identical('ward', 1703, 548, 280, 68, 20746)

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

    def test_comments_and_sources(self):
        raw = {'_c': 1, 'a': {'value': 4, 'source': 'USER', 'note': 'n'}, 'b': [{'_x': 0, 'y': 2}]}
        self.assertEqual(specs.clean(raw), {'a': 4, 'b': [{'y': 2}]})
        self.assertEqual(specs.sources(raw), {'a': 'USER: n'})


if __name__ == '__main__':
    unittest.main()
