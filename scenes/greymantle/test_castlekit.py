"""Tests for the layered tooling (castlekit + style / building / ward files).

    python -m unittest discover -s scenes/greymantle -p 'test_*.py'
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from castlekit import Style, Ward, forms, specs         # noqa: E402


def armory_ward():
    """The armory is not placed in ward 1 (Dec 2026: the stonemason took plot (3, 0)): its
    tests run on armory_export.design_ward(), the ward with the armory on that last spot."""
    import armory_export as AE
    return AE.design_ward()


def blds_m(wd):
    return wd.building('armory').m


TALL_FURNITURE = ('barrel', 'chest', 'red_bed', 'blue_bed', 'red_carpet', 'lectern',
                  'ender_chest', 'purple_shulker_box', 'item_frame', 'candle', 'spruce_trapdoor')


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

    def test_stonemason_identical_to_vision(self):
        self._identical('stonemason', 2290, 2178)

    def test_ring_identical_to_vision(self):
        # pads 8132, curtain 5900, gatehouse in the ward 1112, seams 257, corners 610
        self._identical('ring', 8132, 5900, 1112, 257, 610, 18355)

    def test_tower_houses_identical_to_kit(self):
        # tall: kit.tower_house(TALL) plus the landing stair, the ground floor and the
        # furniture (check_identity.kit_tall): 1706 + 2 x 48 interior cells + 108
        self._identical('tower_house', 1910, 20169, 1144, 1145)

    def test_tall_tower_house_stair(self):
        """The tall tower house's switchback stair, as built in the ward (pads under it):
        every rise 0 or 1, 2+ clear rows over every tread and landing, every landing opens
        onto its floor, each slab 2 solid blocks outside the 6-cell opening, per storey 3
        treads up +x, a flat half-landing and 3 treads up -x (the top one set in the next
        floor, flush with it), and the stair changes direction only on flat landings, never
        on a tread (interiors.check_stair with flat_turns); and nothing outside the stair,
        its opening and rails differs from the shell without it. The ground floor (USER: the
        bottom level needs a floor) is 2 solid in every interior cell, stone under smooth
        stone, with no opening, and replaces the plot's pad inside the walls. The short tower
        house has neither."""
        import interiors as I
        from castlekit import parts as P
        from check_identity import spec_alone
        w, own, infos, _ = Ward('v10_ward').build(ids=['tall'], pads=True)
        st = infos['tall']['stair']
        path = st['path']
        lines = I.check_stair(w, path, st['floors'], st['floors'], st['interior'],
                              st['solid'], 'tall tower house in the ward', flat_turns=True)
        self.assertEqual(lines[-1], 'RESULT: PASS')
        g = st['floors'][0]                                         # the ground floor: no opening
        self.assertEqual(len(st['interior']), 48)
        for x, z in st['interior']:
            self.assertEqual((w.get(x, g - 2, z).name, w.get(x, g - 1, z).name),
                             ('stone', 'smooth_stone'), (x, z))
            self.assertIn((x, g - 1, z), own['tall'])
            self.assertIn((x, g - 2, z), own['tall'])
        # the check skips the 3 turret inner-corner columns (solid), all checked above
        self.assertIn(f'slab under walk g+0 (rows {g - 2},{g - 1}): 45 cells 2 solid; '
                      'stair opening 0 cells', '\n'.join(lines))
        self.assertIn('Turn check: 16 changes of direction, all on flat landings', lines[1])
        self.assertEqual(len(path), 42)                             # 4 laps of 10 + start + garret landing
        self.assertEqual(st['floors'], [9, 15, 21, 27, 33])         # ground .. garret walking y
        rises = {b[1] - a[1] for a, b in zip(path, path[1:])}
        self.assertEqual(rises, {0, 1})
        kinds = [k for _, _, k in path]
        self.assertEqual(kinds.count('step'), 24)                   # 6 treads per storey
        self.assertEqual(kinds.count('turn'), 8)                    # a 2-cell half-landing per storey
        for k, F in enumerate(st['floors'][:-1]):                   # 3 up +x, flat, 3 up -x
            steps = [(c, s, w.get(c[0], s - 1, c[1])) for c, s, kd in path
                     if kd == 'step' and F < s <= F + 6]
            self.assertEqual([b.props.get('facing') for _, _, b in steps],
                             ['+x'] * 3 + ['-x'] * 3, F)
            self.assertEqual([s for _, s, _ in steps], list(range(F + 1, F + 7)), F)
            top = steps[-1]                                         # the last tread: in the floor
            self.assertEqual(top[1], st['floors'][k + 1])
            self.assertTrue(I.solid_full(w, (top[0][0], top[1] - 2, top[0][1])), F)
            half = [c for c, s, kd in path if kd == 'turn' and s == F + 3]
            self.assertEqual(len(half), 2, F)
        self.assertEqual(path[-1][2], 'land4')                      # the garret landing, flat
        for n in range(1, len(path) - 1):                           # turns: flat, never on a tread
            d_in, d_out = (P.step_dir(path[n - 1][0], path[n][0]),
                           P.step_dir(path[n][0], path[n + 1][0]))
            if d_in != d_out:
                self.assertNotEqual(kinds[n], 'step', n)
                self.assertEqual(path[n][1], path[n - 1][1], n)
                self.assertTrue(I.solid_full(w, (path[n][0][0], path[n][1] - 1, path[n][0][1])), n)
        w2 = type(w)()                                              # a tread on a corner fails
        w2.blocks = dict(w.blocks)
        corner = path[6]                                            # the first half-landing cell
        w2.put(corner[0][0], corner[1] - 1, corner[0][1], 'polished_andesite_stairs', facing='+x')
        bent = path[:6] + [(corner[0], corner[1] + 1, 'step')] + path[7:]
        self.assertGreater(len(I.check_turns(w2, bent)[1]), 0)
        for F in st['floors'][1:]:                                  # 6-cell opening (with the top tread)
            opening = [q for q in st['interior'] if q not in st['solid'] and
                       not all(I.solid_full(w, (q[0], y, q[1])) for y in (F - 2, F - 1))]
            self.assertEqual(len(opening), 6, F)
        on, off = (spec_alone('tall_tower_house', (0, 0, 0), fit_out=None, **kw)
                   for kw in ({}, {'stair': None}))
        diff = {p for p in set(on.blocks) | set(off.blocks)
                if (on.blocks.get(p) and (on.blocks[p].name, on.blocks[p].props)) !=
                (off.blocks.get(p) and (off.blocks[p].name, off.blocks[p].props))}
        x0, z0 = 4, 3                                               # the form's offset (style default)
        cols = {(p[0] - x0 - 1, p[2] - z0 - 1) for p in diff}       # interior (ix, iz)
        self.assertTrue(cols <= {(ix, iz) for ix in range(1, 6) for iz in range(5, 8)}, cols)
        for k in (1, 2, 3):                                         # every window stays clear
            for ix, iz in ((1, 7), (4, 7), (1, 0), (4, 0), (0, 2), (0, 5), (5, 2), (5, 5)):
                for y in (6 * k + 1, 6 * k + 2):
                    self.assertIsNone(on.blocks.get((x0 + 1 + ix, y, z0 + 1 + iz)), (ix, y, iz))
        self.assertEqual({on.blocks[p].name for p in diff if p in on.blocks},
                         {'polished_andesite', 'polished_andesite_stairs', 'stone_brick_wall',
                          'spruce_fence'})
        short = spec_alone('short_tower_house', (0, 0, 0))
        self.assertFalse([b for b in short.blocks.values()
                          if b.name in ('polished_andesite_stairs', 'smooth_stone')])
        self.assertFalse([p for p in short.blocks if p[1] < 0])     # no ground floor
        bare = spec_alone('tall_tower_house', (0, 0, 0), ground_floor=False, fit_out=None)
        self.assertEqual({p for p in set(on.blocks) - set(bare.blocks)},
                         {(x0 + 1 + ix, y, z0 + 1 + iz) for ix in range(6) for iz in range(8)
                          for y in (-2, -1)})

    def test_tall_tower_house_fit_out(self):
        """The tall tower house's furniture (buildings/tall_tower_house.json 'fit_out',
        castlekit.fitouts TALL_SWITCHBACK), as built in the ward: fitouts.check_fit_out
        passes (nothing on a stair, landing or opening cell, the way off each landing and
        the door free, no window or slit covered, every working piece reachable on foot from
        its floor's landing) and the stair check still passes with it; furniture only (the
        shell, stair and rails are those of the build without it, the fit-out only adds
        blocks inside the walls); the moved pieces stand where the USER plan puts them; a
        piece on the stair or in front of a window fails the check; the short tower house
        stays bare."""
        import interiors as I
        from castlekit import fitouts as FO
        from check_identity import spec_alone
        w, own, infos, _ = Ward('v10_ward').build(ids=['tall'], pads=True)
        info = infos['tall']
        st, fit = info['stair'], info['fit_out']
        lines = FO.check_fit_out(w, fit, st)
        self.assertEqual(lines[-1], 'RESULT: PASS', '\n'.join(lines))
        self.assertEqual(I.check_stair(w, st['path'], st['floors'], st['floors'],
                                       st['interior'], st['solid'], 'tall', flat_turns=True)[-1],
                         'RESULT: PASS')
        self.assertEqual({pc['floor'] for pc in fit['pieces']}, {0, 1, 2, 3, 4})
        cyc = {c for c, _, _ in st['path']}
        for pc in fit['pieces']:                                    # inside, off the stair
            self.assertTrue(set(pc['cells']) <= st['interior'] - cyc, pc['name'])
            if pc['work']:
                self.assertTrue(pc['access'], pc['name'])
        on, off = (spec_alone('tall_tower_house', (0, 0, 0), **kw) for kw in ({}, {'fit_out': None}))
        self.assertTrue(set(off.blocks) <= set(on.blocks))         # only adds, never removes ...
        for p, b in off.blocks.items():                             # ... or changes
            self.assertEqual((on.blocks[p].name, on.blocks[p].props), (b.name, b.props), p)
        x0, z0 = 4, 3
        added = set(on.blocks) - set(off.blocks)
        self.assertEqual(len(added), 108)
        self.assertTrue(all(0 <= p[0] - x0 - 1 <= 5 and 0 <= p[2] - z0 - 1 <= 7
                            for p in added))
        by = {(pc['floor'], pc['name']): pc for pc in fit['pieces']}
        X0, Z0 = min(x for x, _ in st['interior']), min(z for _, z in st['interior'])

        def cells(k, name):
            return sorted((x - X0, z - Z0) for x, z in by[(k, name)]['cells'])
        self.assertEqual(cells(2, 'wardrobe'), [(5, 3), (5, 4)])    # moved to the east (+x) wall
        self.assertEqual(cells(3, 'chests_front'), [(2, 0), (3, 0)])   # moved to the north wall
        self.assertEqual(cells(2, 'bed'), [(0, 3), (1, 3)])
        self.assertEqual(cells(3, 'shulkers'), [(5, 1), (5, 2)])
        F3 = st['floors'][3]
        for x, z in by[(3, 'shulkers')]['cells']:                   # air above the lids
            self.assertIsNone(w.blocks.get((x, F3 + 1, z)))
        names = {w.blocks[p].name for p in fit['blocks']}
        self.assertIn('red_bed', names)
        self.assertEqual(sum(1 for p in fit['blocks'] if w.blocks[p].name == 'blue_bed'), 6)
        # a piece on the stair, or a block in front of a window, fails the check
        bad = dict(fit, pieces=fit['pieces'] + [dict(by[(1, 'runner')], name='on_stair',
                                                    cells=[st['path'][3][0]])])
        self.assertEqual(FO.check_fit_out(w, bad, st)[-1], 'RESULT: FAIL')
        w2 = type(w)()
        w2.blocks = dict(w.blocks)
        F1 = st['floors'][1]
        win = (X0, F1 + 1, Z0 + 2)                                  # in front of the west window
        w2.put(*win, 'barrel')
        bad = dict(fit, pieces=fit['pieces'] + [dict(by[(1, 'runner')], name='blocks_window',
                                                    cells=[(win[0], win[2])], ys=[win[1]])])
        self.assertIn('covers a window', '\n'.join(FO.check_fit_out(w2, bad, st)))
        short = spec_alone('short_tower_house', (0, 0, 0))
        self.assertFalse([b for b in short.blocks.values()
                          if b.name in TALL_FURNITURE])

    def test_hall_identical_to_kit(self):
        self._identical('hall', 866)

    def test_enchant_tower_identical_to_old_script(self):
        self._identical('enchant', 1995, 20156)

    def test_plots_identical_to_vision(self):
        self._identical('plots', 280, 27, 30, 26)

    def test_ward_identical_to_vision(self):
        self._identical('ward', 1910, 789, 1995, 548, 2178, 280, 68, 25137)   # less the open plots the armory and the lava house replace

    def test_module_export_unchanged(self):
        import contextlib
        import io
        import module_export as ME
        with contextlib.redirect_stdout(io.StringIO()) as out:
            fails = ME.check_vision()
        self.assertEqual(fails, 0, out.getvalue())
        from blockrender.export import Model
        counts = {}
        for name, old in (('stable', True), ('stable', False), ('stonemason', False)):
            w, own, _, spec = ME.build(name, old=old)
            mine = ME.select(w, own, spec['key'], spec['box'])[0]
            counts[name, old] = len(Model(ME.sub(w, mine), ME.GE.placement()).states)
        # the stable: vision's builder on vision's plots (old), and turned on the settled
        # plots (0, 0) + (1, 0) of wards/v10_ward.json: the same blocks, turned. The
        # stonemason on its settled corner plot (3, 0) (Dec 2026): the pad layer stops at
        # the curtain and the NE corner tower, so fewer blocks than on vision's plot (2,241)
        self.assertEqual(counts, {('stable', True): 871, ('stable', False): 871,
                                  ('stonemason', False): 2181})

    def test_stonemason_in_the_front_east_corner(self):
        # USER (Dec 2026): the stonemason moved to the front-east corner plot (3, 0), the
        # armory is not placed in the ward, and the stonemason's old plot (2, 1) is free
        wd = Ward('v10_ward')
        pl = wd.placements['stonemason']
        self.assertEqual([tuple(q) for q in pl['plots']], [(3, 0)])
        self.assertFalse(pl.get('turn') or pl.get('mirror'))          # as drawn, not turned
        self.assertNotIn('armory', wd.placements)
        free = [p for p in wd.data['buildings'] if p['spec'] == 'open_plot']
        self.assertEqual([[tuple(q) for q in p['plots']] for p in free], [[(2, 1)]])
        held = [tuple(q) for p in wd.data['buildings'] for q in p.get('plots', ())]
        self.assertEqual(len(held), len(set(held)))                 # one building per plot
        self.assertEqual(sorted(set(held)), [(i, j) for i in range(4) for j in range(4)])
        import module_export as ME
        import contextlib
        import io
        import tempfile
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res = ME.main('stonemason', d)
        self.assertEqual(res['alone']['model'].min, (2688, 84, -224))   # chunk 168,-14, vault floor Y 84
        w, own, infos, _ = wd.assemble()                            # the whole ward still builds
        self.assertIn('open_cr1', own)
        self.assertNotIn('armory', own)

    def test_every_ring_tower_keeps_the_contract(self):
        wd = Ward('v10_ward')
        w, own, infos, blds = wd.build(ids=['corner_fl', 'seam_left'])
        self.assertEqual(infos['corner_fl']['footprint'], (20, 27, 20, 27))
        self.assertEqual(infos['seam_left']['footprint'], (20, 25, 54, 57))
        for i in ('corner_fl', 'seam_left'):
            self.assertEqual(infos[i]['walk_y'], 16)     # the railed curtain's walk, g + 7 (COUNT)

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
        self.assertEqual(info['walk_y'], wd.g + wd.ring_p().wall_walk)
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
        # outer extents (the paste corner) do not move; against the spec as
        # written (the plain wall), not the ward file's own variant. Variants
        # that move the walk (railed: wall_walk) move the towers' walk doors
        # and the gate's walk entries with it and are tested on their own
        from check_identity import RING_IDS
        wd = Ward('v10_ward')
        rx0, rx1, rz0, rz1 = wd.ring
        w0, o0, _, _ = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': None})
        ext = lambda w: [f(p[i] for p in w.blocks) for i in range(3) for f in (min, max)]  # noqa
        names = wd.curtain_spec().variants()
        self.assertEqual(names, ['buttressed', 'buttressed_wallrail', 'corbelled', 'railed'])
        inner = lambda p: rx0 < p[0] < rx1 and rz0 < p[2] < rz1   # noqa: E731
        for v in names:
            if 'wall_walk' in wd.curtain_spec(v).m:
                continue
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

    def test_curtain_wall_rail(self):
        # buttressed_wallrail: no diorite slab and no merlon left on the outer
        # parapet, a stone-brick wall rail on it, a block post (one stone block
        # in the rail line, nothing on it) on every curtain column whose world
        # coordinate along the run ends in 5, a lantern post
        # (the same stone-brick body, two walls, a lantern) on every one ending
        # in 0, the buttresses on the lantern columns (not the first column of a
        # run, at a tower's skirt) instead of every 8, each joined to its post
        # by a full block for the corbel, and nothing else below the walk changed
        from check_identity import RING_IDS
        wd = Ward('v10_ward')
        w0, o0, _, _ = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': 'buttressed'})
        w1, o1, _, _ = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': 'buttressed_wallrail'})
        cur = o1['curtain']
        self.assertFalse([q for q in cur if w1.blocks[q].name == 'polished_diorite_slab'])
        pl = wd.placement()
        rx0, rx1, rz0, rz1 = wd.ring
        X0, _, Z0 = pl.pos(rx0, 0, rz0)
        X1, _, Z1 = pl.pos(rx1, 0, rz1)
        top = wd.g + wd.style.p.wall_walk
        # the corbelled parapet plane: one outside the ring, all round
        zs, xs = (min(Z0, Z1) - 1, max(Z0, Z1) + 1), (min(X0, X1) - 1, max(X0, X1) + 1)
        out = lambda P: P[2] in zs or P[0] in xs                             # noqa: E731
        along = lambda P: P[0] if P[2] in zs else P[2]                       # noqa: E731
        cols = {}
        for q in cur:
            P = pl.pos(*q)
            if out(P) and q[1] >= top:
                n = w1.blocks[q].name                # weathering mixes in mossy / cracked
                n = 'stone_bricks' if n.endswith('stone_bricks') else n
                cols.setdefault((P[0], P[2]), {})[q[1] - top] = n
        self.assertTrue(cols)
        lit = blk = 0
        for (X, Z), col in cols.items():
            a = along((X, 0, Z))
            if a % 10 == 0:
                lit += 1
                self.assertEqual(col, {0: 'stone_bricks', 1: 'stone_bricks', 2: 'stone_brick_wall',
                                       3: 'stone_brick_wall', 4: 'lantern'}, (X, Z))
            elif a % 5 == 0:
                blk += 1
                self.assertEqual(col, {0: 'stone_bricks', 1: 'stone_bricks'}, (X, Z))
            else:                                    # rail: no merlon, nothing above it
                self.assertEqual(col.get(1), 'stone_brick_wall', (X, Z))
                self.assertEqual(set(col), {0, 1}, (X, Z))
        self.assertEqual((lit, blk), (20, 22))

        # buttresses: the outer step's columns (2 out from the field face, below
        # the walk), each moved in onto the parapet plane
        def steps(own):
            got = set()
            for q in own:
                X, _, Z = pl.pos(*q)
                if wd.g <= q[1] < top:
                    if Z in (zs[0] - 1, zs[1] + 1):
                        got.add((X, Z + (1 if Z < zs[0] else -1)))
                    elif X in (xs[0] - 1, xs[1] + 1):
                        got.add((X + (1 if X < xs[0] else -1), Z))
            return got
        b0, b1 = steps(o0['curtain']), steps(cur)
        self.assertEqual(len(b0), 24)                # buttressed: every 8 (unchanged)
        self.assertTrue(any(along((X, 0, Z)) % 10 for X, Z in b0))
        self.assertEqual(len(b1), 16)
        lanterns = {k for k, col in cols.items() if col.get(4) == 'lantern'}
        self.assertLessEqual(b1, lanterns)           # each right under a lantern post
        self.assertEqual(sorted(X for X, Z in b1 if Z == zs[0]), [2650, 2660, 2670, 2690])

        # post_join: on the parapet plane over each buttress, a solid stone-brick
        # column from the step above the base up to the walk (the corbel at
        # walk - 1 a full block, not the upside-down stair it is elsewhere)
        def at(w):                                   # {(X, local y, Z): block}
            return {(pl.pos(*q)[0], q[1], pl.pos(*q)[2]): b for q, b in w.blocks.items()}
        at0, at1 = at(w0), at(w1)
        for X, Z in b1:
            for y in range(wd.g + 1, top):
                self.assertTrue(at1[(X, y, Z)].name.endswith('stone_bricks'), (X, y, Z))
        for X, Z in b0 - b1:                         # ward 1's corbels stay stairs
            self.assertEqual(at0[(X, top - 1, Z)].name, 'stone_brick_stairs', (X, Z))
        for X, Z in b1:                              # the corbel was a stair without the join
            self.assertEqual(at0[(X, top - 1, Z)].name, 'stone_brick_stairs', (X, Z))

        # everything else below the walk is as in ward 1: only the buttress
        # columns (2 deep, with their foundations) differ
        bcols = b0 | b1                              # a buttress is 2 deep in front of these
        near = lambda P: any((P[0] == X and abs(P[2] - Z) <= 1) if Z in zs else      # noqa: E731
                             (P[2] == Z and abs(P[0] - X) <= 1) for X, Z in bcols)
        for q in set(w0.blocks) | set(w1.blocks):
            if w0.blocks.get(q) != w1.blocks.get(q) and q[1] < top:
                self.assertTrue(near(pl.pos(*q)), (q, pl.pos(*q)))

    def test_curtain_railed(self):
        # ward 1's wall (USER, Dec 2026, wall round 7): walk at g + 7 (COUNT) for the curtain,
        # the ring towers and the gatehouse; deepslate rail, block posts at walk + 1 on the 5s
        # (the parapet row stone), lantern posts on the 0s over deepslate buttresses with a
        # diorite join at the corbel row (the pillar swap) and a long diorite quoin at row 2;
        # diorite corbels and base course; a 1 x 3 slit in each bay under a chiseled head
        from check_identity import RING_IDS
        wd = Ward('v10_ward')
        p = wd.ring_p()
        self.assertEqual((p.wall_walk, wd.style.p.wall_walk), (7, 6))
        w, own, infos, _ = wd.build(ids=RING_IDS, curtain=True)
        g, rz0 = wd.g, wd.ring[2]
        walk = g + 7
        X = lambda x: wd.xz(x, rz0)[0]                      # noqa: E731
        name = lambda x, y, z: (w.get(x, y, z).name if w.get(x, y, z) else None)   # noqa: E731
        d = rz0 - 1
        us = [u + wd.ring[0] for u in infos['curtain']['front']['us']]
        run = [x for x in us if 29 <= x <= 56]               # corner tower to gatehouse
        lit = [x for x in run if X(x) % 10 == 0]
        blk = [x for x in run if X(x) % 5 == 0 and x not in lit]
        self.assertEqual([X(x) for x in lit], [2650, 2660, 2670])
        for x in lit:
            self.assertEqual([name(x, y, d) for y in range(g + 1, walk + 5)],
                             ['deepslate_bricks', 'polished_diorite', 'deepslate_bricks',
                              'deepslate_bricks', 'deepslate_bricks', 'polished_diorite',
                              'deepslate_bricks', 'deepslate_bricks', 'deepslate_brick_wall',
                              'deepslate_brick_wall', 'lantern'], x)
            self.assertEqual(name(x - 1, g + 2, rz0), 'polished_diorite')   # the long quoin
            self.assertEqual(name(x, g + 1, d - 1), 'deepslate_brick_stairs')
            self.assertEqual(name(x, g, d), 'cobblestone')
        for x in blk:
            self.assertTrue(name(x, walk, d).endswith('stone_bricks'), x)
            self.assertEqual(name(x, walk + 1, d), 'deepslate_bricks')
            self.assertIsNone(name(x, walk + 2, d))
        for x in run:
            if x not in lit and x not in blk:
                self.assertEqual(name(x, walk + 1, d), 'deepslate_brick_wall', x)
                self.assertEqual(name(x, walk - 1, d), 'polished_diorite_stairs', x)
            self.assertEqual(name(x, g + 1, rz0) or 'slit', 'polished_diorite', x)
        for a, b in zip(lit, lit[1:]):                       # a slit in every bay
            m = (a + b) // 2
            self.assertEqual([name(m, y, rz0) for y in range(g + 2, g + 6)],
                             [None, None, None, 'chiseled_stone_bricks'])
            self.assertIsNone(name(m, g + 3, rz0 + 1))
        self.assertIsNone(name(29, g + 1, d))                # no stair on the plinth (COUNT)
        self.assertNotIn('cobblestone_stairs', {name(x, g + 1, d) for x in run})
        # the corner tower: body to g + 12, corbels, stone parapet, deepslate rail, lanterns
        x0, x1, z0, z1 = infos['corner_fl']['footprint']
        self.assertEqual(infos['corner_fl']['top'], 12)
        self.assertEqual(name(x0 - 1, g + 12, z0 + 3), 'polished_diorite_stairs')
        self.assertTrue(name(x0 - 1, g + 13, z0 + 3).endswith('stone_bricks'))
        self.assertEqual(name(x0 - 1, g + 14, z0 + 3), 'deepslate_brick_wall')
        self.assertEqual([name(x0 - 1, y, z0 - 1) for y in range(g + 13, g + 18)],
                         ['deepslate_bricks', 'deepslate_bricks', 'deepslate_brick_wall',
                          'deepslate_brick_wall', 'lantern'])
        self.assertEqual(name(x0, g, z0 - 1), 'smooth_stone')
        self.assertEqual(name(x0 + 2, g + 6, z0), 'polished_diorite')
        fr = infos['corner_fr']['footprint']                 # a dark-colourway tower: diorite too
        self.assertEqual(name(fr[0] + 2, g + 6, fr[2]), 'polished_diorite')
        # the gatehouse: no roof, a flat deck, the railed top, walk entries at g + 7
        gate = own['gatehouse']
        self.assertFalse({w.blocks[q].name for q in gate} & {'deepslate_tiles', 'deepslate_tile_stairs'})
        self.assertEqual(infos['gatehouse']['walk_y'], walk)
        self.assertEqual(infos['corner_fl']['walk_y'], walk)

    def test_curtain_default_and_bad_variant(self):
        # the ward file picks the railed curtain (USER, Dec 2026: wall rounds 1 to 7, approved
        # as the main design; before it the stone wall rail, before that the buttressed face);
        # a build without variants takes it, {'curtain': None} builds the spec as written,
        # and a ward without a curtain "variant" (v10_vision) builds the plain wall
        from check_identity import RING_IDS
        wd = Ward('v10_ward')
        self.assertEqual(wd.data['curtain']['variant'], 'railed')
        self.assertEqual(wd.curtain_spec().variant, 'railed')
        self.assertIsNone(wd.curtain_spec(None).variant)
        w0 = wd.build(ids=RING_IDS, curtain=True)[0]
        w1 = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': 'railed'})[0]
        w2 = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': None})[0]
        self.assertEqual(w0.blocks, w1.blocks)
        self.assertNotEqual(w0.blocks, w2.blocks)
        self.assertEqual(wd.assemble()[0].blocks, wd.build(pads=True, curtain=True)[0].blocks)
        wv = Ward('v10_vision')
        self.assertIsNone(wv.curtain_spec().variant)
        with self.assertRaises(KeyError):
            wd.build(ids=[], curtain=True, variants={'curtain': 'no_such_variant'})
        from castlekit.forms import curtain_walk
        with self.assertRaises(KeyError):
            curtain_walk.features({'features': {'no_such_feature': {'on': True}}})
        self.assertEqual(curtain_walk.features({}), {})

    def test_armory_contract_and_forge(self):
        # NEW DESIGN (no old builder): it fits the plot's usable area, the lava pots are the
        # lava house's source module (cauldron, one dripstone, root, source) sealed on all
        # sides, the flue is open to the sky, and the texture features stay inside the plot
        wd = armory_ward()
        w, own, infos, blds = wd.build(ids=['armory'])
        info = infos['armory']
        ux0, ux1, uz0, uz1 = wd.usable_box('armory')
        x0, x1, z0, z1 = info['footprint']
        self.assertTrue(ux0 <= x0 and x1 <= ux1 and uz0 <= z0 and z1 <= uz1, info['footprint'])
        self.assertTrue(all(ux0 <= x <= ux1 and uz0 <= z <= uz1 for x, _, z in own['armory']))
        self.assertEqual(info['trimmed'], 0)
        g = wd.g
        for x, z in info['lava_pots']:
            wx, wz = wd.module_box('armory')[0] + x, wd.module_box('armory')[2] + z
            names = [w.blocks[(wx, g + k, wz)].name for k in range(4)]
            self.assertEqual(names, ['lava_cauldron', 'pointed_dripstone', 'dripstone_block', 'lava'])
            for dx, dy, dz in ((1, 3, 0), (-1, 3, 0), (0, 3, 1), (0, 3, -1), (0, 4, 0)):
                self.assertNotIn(w.blocks[(wx + dx, g + dy, wz + dz)].name, ('air', 'lava'))
        for x, z in info['flue']:                      # open from the fire to above the stack
            wx, wz = wd.module_box('armory')[0] + x, wd.module_box('armory')[2] + z
            self.assertTrue(all((wx, y, wz) not in w.blocks for y in range(g + 1, g + info['stack_top'] + 3)))
        self.assertEqual(blds['armory'].kind, 'armory')

    def test_armory_mirrored_for_the_east_curtain(self):
        # plot (3, 0) has the curtain on its north and east: the ward mirrors the form
        # east-west, so the furnace wall backs onto the east curtain, the forge and chimney
        # stay on the north (curtain) wall and the double door still faces the +z lane
        wd = armory_ward()
        self.assertTrue(wd.placements['armory'].get('mirror'))
        w, own, infos, _ = wd.build(ids=['armory'])
        f, g = infos['armory']['local'], wd.g
        x0, x1, z0, z1 = wd.module_box('armory')
        ix0, ix1, iz0, iz1 = f['interior']
        east = max(x for x, _, _ in own['armory'])
        self.assertEqual(wd.module_pos('armory', 0, 0, 0)[0], x1)          # own x 0 -> east edge
        furn = [p for p in own['armory'] if w.blocks[p].name == 'furnace']
        self.assertTrue(furn)
        self.assertTrue(all(p[0] == wd.module_pos('armory', ix0, 0, 0)[0] for p in furn))
        self.assertTrue(all(p[0] > (x0 + x1) / 2 for p in furn))          # east half
        self.assertTrue(all(w.blocks[p].props['facing'] == '-x' for p in furn))   # facing into the hall
        smith = [p for p in own['armory'] if w.blocks[p].name == 'smithing_table']
        self.assertTrue(smith and all(p[0] < (x0 + x1) / 2 for p in smith))
        stack = [p for p in own['armory'] if p[1] > g + f['ridge']]           # the chimney stack top
        self.assertTrue(stack)
        self.assertTrue(all(p[2] < (z0 + z1) / 2 for p in stack))         # on the north (curtain) wall
        sx = sorted({p[0] for p in stack})
        self.assertGreater(min(sx), x0 + 2)                                # inside the body, not
        self.assertLess(max(sx), east)                                     # on the plot edge
        door = [p for p in own['armory'] if 'door' in w.blocks[p].name]
        self.assertTrue(door and all(p[2] == z0 + f['box'][3] for p in door))      # +z wall
        self.assertTrue(all(w.blocks[p].props['facing'] == '+z' for p in door))
        # mirroring is generic: the same form unmirrored is its exact mirror image
        import json
        data = json.loads(json.dumps(wd.data))
        wd2 = armory_ward()
        wd2.placements['armory'] = dict(wd2.placements['armory'], mirror=False)
        w2, own2, _, _ = wd2.build(ids=['armory'])
        self.assertEqual({(x0 + x1 - x, y, z) for x, y, z in own2['armory']}, set(own['armory']))
        self.assertEqual(data, wd.data)

    def test_stable_in_the_north_west_corner(self):
        # the stable (a 1 x 2 column module, variant "corner") is mirrored and set a quarter
        # turn clockwise in the 1 x 2 row (0, 0) + (1, 0): everything inside those plots,
        # the range at the west end by the NW corner tower (clear of its footprint), stall
        # fronts facing east, the paddock gate in the east fence onto the gate court's lane
        wd = Ward('v10_ward')
        pl = wd.placements['stable']
        self.assertEqual([tuple(q) for q in pl['plots']], [(0, 0), (1, 0)])
        self.assertEqual((pl.get('turn'), pl.get('mirror'), pl.get('variant')), (1, True, 'corner'))
        self.assertEqual(wd.module_frame('stable'), (16, 32))
        w, own, infos, _ = wd.build(ids=['stable', 'corner_fl'])
        info = infos['stable']
        self.assertEqual(info['trimmed'], 0)
        ux0, ux1, uz0, uz1 = wd.usable_box('stable')
        self.assertTrue(all(ux0 <= x <= ux1 and uz0 <= z <= uz1 for x, _, z in own['stable']))
        cx0, cx1, cz0, cz1 = infos['corner_fl']['footprint']
        self.assertFalse(any(cx0 <= x <= cx1 and cz0 <= z <= cz1 for x, _, z in own['stable']))
        bx0, bx1, bz0, bz1 = wd.module_canvas(None, 'stable').box(*info['local']['box'])
        self.assertEqual(bx0, cx1 + 1)                                    # west end, by the tower
        self.assertEqual((bz0, bz1), (uz0, uz1))                          # spanning the row's depth
        stall = [p for p in own['stable'] if w.blocks[p].name.endswith('fence_gate')
                 and p[1] == wd.g and p[0] <= bx1]
        self.assertTrue(stall and all(w.blocks[p].props['facing'] == '+x' for p in stall))  # face east
        gates = [p for p in own['stable'] if w.blocks[p].name.endswith('fence_gate')
                 and p[1] == wd.g and p[0] > bx1]                         # paddock gates (not the stalls')
        self.assertEqual(len(gates), 2)
        self.assertTrue(all(p[0] == ux1 for p in gates))                   # in the east fence
        self.assertTrue(all(w.blocks[p].props['facing'] in ('+x', '-x') for p in gates))
        gx, _, _ = info['accents'][-1][1]
        self.assertEqual(info['accents'][-1][0], 'Paddock gate onto the lane')
        self.assertEqual(gx, ux1 + 1)                                     # label point on the lane face
        # the paddock's +x side (the curtain side) is the north one: no fence along the south lane
        south = [p for p in own['stable'] if p[2] == uz1 and p[1] == wd.g and p[0] > bx1
                 and w.blocks[p].name.endswith('fence')]
        self.assertGreater(len(south), 15)
        north = [p for p in own['stable'] if p[2] == uz0 and p[1] == wd.g and p[0] > bx1
                 and w.blocks[p].name.endswith('fence')]
        self.assertEqual(north, [(ux1, wd.g, uz0)])                       # only the front fence's end post
        # the same as the corner variant drawn unturned, turned
        wd2 = Ward('v10_ward')
        wd2.placements['stable'] = dict(pl, turn=0, mirror=False, plots=[[3, 0], [3, 1]])
        w2, own2, _, _ = wd2.build(ids=['stable'])
        self.assertEqual(len(own2['stable']), len(own['stable']))
        keep = ('fence_gate', 'hay', 'cauldron', 'ladder', 'door', 'lantern', 'glass')  # not weathered
        names = lambda ww, ps: sorted(ww.blocks[p].name for p in ps          # noqa: E731
                                      if any(k in ww.blocks[p].name for k in keep))
        self.assertEqual(names(w2, own2['stable']), names(w, own['stable']))

    def test_module_transform_inverse(self):
        wd = Ward('v10_ward')
        for bid in ('stable', 'stonemason', 'lava_house', 'farmhouse'):
            wf, df = wd.module_frame(bid)
            for x, z in ((0, 0), (wf - 1, 0), (3, df - 2), (wf - 1, df - 1)):
                X, _, Z = wd.module_pos(bid, x, 0, z)
                self.assertEqual(wd.module_cell(bid, X, Z), (x, z))
                px, _, pz = wd.module_point(bid, x + 0.5, 0, z + 0.5)
                self.assertEqual((px, pz), (X + 0.5, Z + 0.5))

    def test_armory_features_switch(self):
        from castlekit.forms import armory_smithy
        wd = armory_ward()
        base = len(wd.build(ids=['armory'])[1]['armory'])
        counts = {v: len(wd.build(ids=['armory'], variants={'armory': v})[1]['armory'])
                  for v in ('plain', 'textured')}
        self.assertEqual(counts['plain'], base)
        self.assertGreater(counts['textured'], base)
        with self.assertRaises(KeyError):
            armory_smithy.features({'features': {'no_such_feature': {'on': True}}})
        with self.assertRaises(ValueError):            # a body wider than the usable area
            armory_smithy.footprint(dict(blds_m(wd), body_x=[1, 14]), wd.style.p)

    def test_armory_export_set(self):
        import contextlib
        import io
        import tempfile
        import armory_export as AE
        wd = armory_ward()
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, res2, info, b = AE.export_variant(wd, 'plain', d)
            names = set(os.listdir(d))
            self.assertTrue({'armory.litematic', 'armory.nbt', 'armory_viewer.html', 'armory.obj',
                             'armory_placement.txt', 'README.md'} <= names)
            self.assertEqual(res['model'].min, (2688, 92, -222))   # armory on its last proposed spot, plot (3, 0), chunk 168,-14, mirrored: the curtain is on its east side
            self.assertEqual(res['model'].unmapped.get('log_pile (no vanilla block)'), None)

    def test_lava_house_contract_and_columns(self):
        # the lava supply (lava_house.md rev. 4 in the ward tooling): fits the plot's usable
        # area (nothing trimmed), 20 columns of cauldron / one pointed dripstone / root / lava
        # sealed on five sides, the form's own access and fire-safety checks pass, and the
        # chimney is the ward's trapdoor ring round a campfire
        wd = Ward('v10_ward')
        w, own, infos, blds = wd.build(ids=['lava_house'])
        info = infos['lava_house']
        ux0, ux1, uz0, uz1 = wd.usable_box('lava_house')
        x0, x1, z0, z1 = info['footprint']
        self.assertTrue(ux0 <= x0 and x1 <= ux1 and uz0 <= z0 and z1 <= uz1, info['footprint'])
        self.assertEqual(info['trimmed'], 0)
        self.assertEqual(blds['lava_house'].kind, 'lava_house')
        g = wd.g
        gx, _, gz, _ = wd.module_box('lava_house')
        self.assertEqual(len(info['columns']), 20)
        for x, z in [(gx + a, gz + b_) for a, b_ in info['columns']]:
            names = [w.blocks[(x, g + k, z)].name for k in range(4)]
            self.assertEqual(names, [names[0], 'pointed_dripstone', 'dripstone_block', 'lava'])
            self.assertIn(names[0], ('cauldron', 'lava_cauldron'))
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                self.assertIn(w.blocks[(x + dx, g + 3, z + dz)].name, ('lava', 'polished_deepslate', 'stone_bricks',
                                                                       'cracked_stone_bricks', 'mossy_stone_bricks',
                                                                       'polished_diorite', 'deepslate_bricks'))
        self.assertEqual(sum(1 for b in w.blocks.values() if b.name == 'lava'), 20)
        self.assertEqual(sum(1 for b in w.blocks.values() if b.name in ('cauldron', 'lava_cauldron')), 20)
        fx, fy, fz = info['fire']
        self.assertEqual(w.blocks[(gx + fx, g + fy, gz + fz)].name, 'campfire')
        self.assertEqual(sum(1 for b in w.blocks.values() if b.name == 'pale_oak_trapdoor'), 3)
        self.assertTrue(all(b.get('open') for b in w.blocks.values() if b.name == 'pale_oak_trapdoor'))
        self.assertEqual(len(info['checks']), 9)
        self.assertTrue(any(c.startswith('smelting hall') for c in info['checks']))
        # smelting hall: 2 blast furnaces + 2 furnaces facing the aisle, hopper-fed, 9 chests
        names = [b.name for b in w.blocks.values()]
        self.assertEqual(names.count('blast_furnace'), 2)
        self.assertEqual(names.count('furnace'), 2)
        self.assertEqual(names.count('hopper'), info['hall']['hoppers'])
        self.assertEqual(names.count('chest'), info['hall']['chests'])
        for pos, b in w.blocks.items():
            if b.name in ('furnace', 'blast_furnace'):
                above, side = w.blocks[(pos[0], pos[1] + 1, pos[2])], None
                self.assertEqual(above.name, 'hopper')              # ore hopper on top
                self.assertEqual(above.get('facing'), 'down')
                self.assertEqual(w.blocks[(pos[0], pos[1] + 2, pos[2])].name, 'chest')   # ore chest over it
                self.assertEqual(w.blocks[(pos[0], pos[1] - 1, pos[2])].name, 'hopper')  # output hopper under

    def test_lava_house_turns(self):
        # the same house turned any way keeps its 20 columns inside the plot
        wd = Ward('v10_ward')
        for turn in range(4):
            b = wd.building('lava_house')
            b.m = dict(b.m, turn=turn)
            from castlekit import Canvas
            from blockrender import World
            c = Canvas(World(), (0, 0, 0), 0, b.roles)
            info = b.form.build(c, b.m, wd.style.p)
            self.assertEqual(len(info['columns']), 20, turn)
            self.assertTrue(all(0 <= x < 16 and 0 <= z < 16 for x, _, z in c.world.blocks), turn)
        with self.assertRaises(ValueError):             # a body wider than the usable area
            b = wd.building('lava_house')
            b.form.footprint(dict(b.m, body_x=[1, 14]), wd.style.p)

    def test_lava_house_portal_room_overlay(self):
        # the portal room is an option: the default house is unchanged, the variant only adds
        # or replaces blocks at y >= 5 (upper slab top row and above), nothing of the lava
        # supply, the smelting hall or the stair is touched, and its own checks pass
        wd = Ward('v10_ward')
        w0, _, i0, _ = wd.build(ids=['lava_house'])
        w1, _, i1, _ = wd.build(ids=['lava_house'], variants={'lava_house': 'portal_room'})
        self.assertIsNone(i0['lava_house']['portal'])
        pr = i1['lava_house']['portal']
        self.assertIsNotNone(pr)
        g = wd.g
        diff = [p for p in set(w0.blocks) | set(w1.blocks)
                if (w0.blocks.get(p) and (w0.blocks[p].name, w0.blocks[p].props)) !=
                (w1.blocks.get(p) and (w1.blocks[p].name, w1.blocks[p].props))]
        self.assertTrue(diff)
        self.assertGreaterEqual(min(p[1] for p in diff), g + 5)
        gone = {w0.blocks[p].name for p in diff if p in w0.blocks}
        self.assertFalse(gone & {'lava', 'lava_cauldron', 'cauldron', 'polished_deepslate', 'furnace',
                                 'blast_furnace', 'hopper', 'chest'})
        names = [b.name for b in w1.blocks.values()]
        self.assertEqual(names.count('obsidian'), 14)
        self.assertEqual(names.count('nether_portal'), 6)
        self.assertEqual(names.count('lava'), 20)
        self.assertEqual(sum(1 for n in names if n in ('furnace', 'blast_furnace')), 4)

    def test_lava_house_export_set(self):
        import contextlib
        import io
        import tempfile
        import lava_house_export as LE
        wd = Ward('v10_ward')
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, res2, info, b = LE.export_all(wd, d)
            names = set(os.listdir(d))
            self.assertTrue({'lava_house.litematic', 'lava_house.nbt', 'lava_house_viewer.html',
                             'lava_house.obj', 'lava_house_placement.txt', 'README.md'} <= names)
            self.assertEqual(res['model'].min, (2688, 92, -208))   # plot (3, 1), chunk 168,-13 (Dec 2026)
            self.assertFalse(res['model'].unmapped)

    def test_rearranged_plots(self):
        # USER (Dec 2026): fountain into the gate court, lava house to (3, 1), farmhouse to (3, 2)
        wd = Ward('v10_ward')
        held = {tuple(q): p['id'] for p in wd.data['buildings'] for q in p.get('plots', [])}
        self.assertEqual((held[(3, 1)], held[(3, 2)], held[(2, 0)]), ('lava_house', 'farmhouse', 'court'))
        self.assertNotIn('fountain', wd.placements)
        self.assertEqual(len(held), 16)                               # every plot taken, once

    def test_court_fountain_variant(self):
        from castlekit.forms import court_gate
        wd = Ward('v10_ward')
        w, own, infos, blds = wd.build(ids=['court'], pads=True)
        info = infos['court']['local']
        fx0, fx1, fz0, fz1 = info['fountain']
        x0, width, za, zb = blds['court'].m['route']
        self.assertTrue(fx0 > x0 + width - 1)                         # east of the route, off it
        ux0, ux1, uz0, uz1 = wd.usable_box('court')
        gx, _, gz, _ = wd.module_box('court')
        self.assertTrue(ux0 <= gx + fx0 and gx + fx1 <= ux1 and uz0 <= gz + fz0 and gz + fz1 <= uz1)
        water = [p for p in own['court'] if w.blocks[p].name == 'water']
        self.assertEqual(len(water), (fx1 - fx0 - 1) * (fz1 - fz0 - 1))
        for x in range(x0, x0 + width):                               # the route stays clear and painted
            for z in range(za, zb + 1):
                self.assertNotIn((gx + x, wd.g, gz + z), w.blocks)
        stores = {(p[0] - gx, p[2] - gz) for p in own['court'] if w.blocks[p].name in ('barrel', 'hay_block')}
        self.assertFalse(stores & {(x, z) for x in range(fx0, fx1 + 1) for z in range(fz0, fz1 + 1)})
        with self.assertRaises(ValueError):                           # a basin over the route
            court_gate.fountain(None, (5, 8, 6, 9), (6, 9))
        base = Ward('v10_vision').build(ids=['court'], pads=True)[2]['court']   # reference: no fountain
        self.assertNotIn('fountain', base)

    def test_farmhouse_in_ward(self):
        # the cottage on plot (3, 2): house, porch and yard in the usable area (nothing trimmed),
        # the same blocks as the cottage kit's own plot (lanes and the style's stone-brick
        # weathering aside), and the curtain keeps its pad row over the cellar
        from castlekit.forms import farmhouse_cottage
        CK = farmhouse_cottage._ck()
        wd = Ward('v10_ward')
        ring = [p['id'] for p in wd.data['buildings'] if wd.kind_of(p['id']) != 'plot']
        w, own, infos, _ = wd.build(ids=ring + ['farmhouse'], pads=True, curtain=True)
        self.assertEqual(infos['farmhouse']['trimmed'], 0)
        mx0, mx1, mz0, mz1 = wd.module_box('farmhouse')
        X, Z = wd.xz(mx0, mz0)
        self.assertEqual((X // 16, Z // 16), (168, -12))
        sw, swd, _, _, mine = CK.assemble('a')
        self.assertEqual(swd.xz(0, 0), (X, Z))                          # its own files: same place
        sx, _, sz, _ = swd.module_box('farmhouse')
        plain = lambda b: 'stone_bricks' if b.name.endswith('stone_bricks') else b.name   # noqa: E731
        kit = {(p[0] - sx, p[1] - swd.g, p[2] - sz): plain(sw.blocks[p]) for p in mine
               if sw.blocks[p].name != 'gravel'}
        ward = {(p[0] - mx0, p[1] - wd.g, p[2] - mz0): plain(w.blocks[p]) for p in own['farmhouse']}
        self.assertEqual(kit, ward)
        self.assertEqual(min(p[1] for p in own['farmhouse']) - wd.g + wd.world()['walk_y'], 84)
        curtain = own['curtain']
        under = [(x, z) for x in range(mx0, mx1 + 1) for z in range(mz0, mz1 + 1)
                 if (x, wd.g, z) in curtain]
        self.assertTrue(under)
        self.assertTrue(all((x, wd.g - 1, z) in w.blocks for x, z in under))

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

    def _check(self, on, off, n, depth=None, hay=True, housing=None):
        housing = housing or Style('greymantle').p.chimney['housing']
        if housing == 'trapdoor':
            return self._check_trapdoor(on, off, n)
        if depth is None:
            depth = Style('greymantle').p.chimney['fire_depth']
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
        housed = self._housing(on, fires, changed, depth, hay, housing)
        self.assertEqual(changed - housed, expect)
        return fires

    TRAPDOORS = {'stone_bricks': 'pale_oak_trapdoor', 'polished_diorite': 'pale_oak_trapdoor',
                 'deepslate_bricks': 'dark_oak_trapdoor'}
    H4 = {(1, 0): '-x', (-1, 0): '+x', (0, 1): '-z', (0, -1): '+z'}   # offset -> panel side

    def _housing(self, on, fires, changed, depth, hay, housing):
        """Checks the housing round each flue and returns its changed cells.
        Every flue cell from the hay (or campfire) row to the row under the
        top has all 4 sides covered: a solid block or an open trapdoor whose
        panel stands against the flue; 'wide' also has solid masonry on all 8
        cells round the hay and the campfire, cap slabs round the open top,
        and only upside-down stairs under it ('trapdoor': _check_trapdoor)."""
        from castlekit.parts import _solid
        housed = set()
        for x, y, z in fires:
            low, top = y - (1 if hay else 0), y + depth
            for yy in range(low, top):
                for (dx, dz), side in self.H4.items():
                    nb = on.blocks.get((x + dx, yy, z + dz))
                    if housing == 'none':
                        continue
                    self.assertIsNotNone(nb, (x + dx, yy, z + dz))
                    self.assertTrue(_solid(nb), (nb, (x + dx, yy, z + dz)))
            if housing == 'wide':
                for yy in (y, y - 1) if hay else (y,):
                    for dx in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            if dx or dz:
                                self.assertTrue(_solid(on.blocks.get((x + dx, yy, z + dz))))
            region = {(x + dx, yy, z + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)
                      if dx or dz for yy in range(low - 1, top + 1)}
            for p in changed & region:
                b = on.blocks.get(p)
                self.assertNotEqual(housing, 'none', p)
                self.assertIsNotNone(b, p)                     # the housing only adds
                if p[1] == top:
                    self.assertTrue(b.name.endswith('_slab'), (p, b))
                elif p[1] == low - 1:
                    self.assertTrue(b.name.endswith('_stairs') and b.props.get('half') == 'top',
                                    (p, b))
                else:
                    self.assertTrue(_solid(b), (p, b))
                housed.add(p)
        return housed

    def _check_trapdoor(self, on, off, n, hay=False):
        """The 'trapdoor' housing: each campfire sits where the stack's cap was,
        on the stack's top masonry, with open sky above; every horizontal
        side of it is a solid block or an open trapdoor (of the stack block's
        material) whose panel stands against it; EXACTLY ONE row of new
        trapdoors, all on the campfire's row; hay only where the stack hides it
        on all 4 sides; nothing else changes versus the fire off."""
        from castlekit.parts import _solid
        fires = sorted(p for p, b in on.blocks.items() if b.name == 'campfire' and
                       off.blocks.get(p) != b)
        self.assertEqual(len(fires), n, fires)
        top = max(y for _, y, _ in on.blocks)
        expect = set()
        for x, y, z in fires:
            b = on.blocks[(x, y, z)]
            self.assertEqual((b.props.get('lit'), b.props.get('facing')), (True, '-z'))
            self.assertTrue(off.blocks[(x, y, z)].name.endswith('_slab'))     # was the cap
            for yy in range(y + 1, top + 1):                   # open to the sky
                self.assertNotIn((x, yy, z), on.blocks, (x, yy, z))
            stack = off.blocks[(x, y - 1, z)]
            self.assertTrue(_solid(stack), stack)              # sits on the top masonry
            under = on.blocks[(x, y - 1, z)]
            if hay:
                self.assertEqual(under.name, 'hay_block')
                for dx, dz in self.H4:                         # hidden by the stack
                    self.assertTrue(_solid(on.blocks.get((x + dx, y - 1, z + dz))))
                expect.add((x, y - 1, z))
            else:
                self.assertEqual(under, stack)
            expect.add((x, y, z))
            door = self.TRAPDOORS.get(stack.name, 'pale_oak_trapdoor')
            for (dx, dz), side in self.H4.items():
                p = (x + dx, y, z + dz)
                nb = on.blocks.get(p)
                self.assertIsNotNone(nb, p)
                if nb.name.endswith('_trapdoor'):
                    self.assertEqual((nb.name, nb.props.get('open'), nb.props.get('facing'),
                                      nb.props.get('half')), (door, True, side, 'bottom'), p)
                    self.assertFalse(nb.props.get('powered') or nb.props.get('waterlogged'))
                    expect.add(p)
                else:
                    self.assertTrue(_solid(nb), (nb, p))
                    if off.blocks.get(p) != nb:                # was a roof stair
                        expect.add(p)
        changed = {p for p in set(on.blocks) | set(off.blocks)
                   if on.blocks.get(p) != off.blocks.get(p)}
        self.assertEqual(changed, expect)
        new_doors = {p[1] for p in changed if on.blocks.get(p) is not None and
                     on.blocks[p].name.endswith('_trapdoor')}
        self.assertEqual(new_doors, {y for _, y, _ in fires})   # one row per chimney
        return fires

    def test_trapdoor_material_and_hay(self):
        """The trapdoor follows the stack block under the campfire (a kitchen
        style accent stack: chimney_fire after the form's own cap), and the
        hay goes in only where the stack hides it on all 4 sides."""
        from blockrender import World
        from castlekit.canvas import Canvas
        from castlekit.parts import chimney_fire, chimney_opts, chimney_stack
        st = Style('greymantle')
        opts = chimney_opts(st.p)
        for cw, door in (('light', 'pale_oak_trapdoor'), ('dark', 'dark_oak_trapdoor')):
            c = Canvas(World(), roles=st.roles(cw))
            c.fill(0, 0, 0, 0, 5, 1, 'wall')
            for z in (0, 1):
                c.put(0, 6, z, 'accent_a')
                c.put(0, 7, z, 'accent_a_slab')
            self.assertEqual(chimney_fire(c, 0, 0, 7, opts), (0, 7, 0))
            doors = {p: b for p, b in c.world.blocks.items() if b.name.endswith('_trapdoor')}
            self.assertEqual(set(doors), {(1, 7, 0), (-1, 7, 0), (0, 7, -1), (0, 7, 1)})
            self.assertEqual({b.name for b in doors.values()}, {door}, cw)
            self.assertEqual(c.get(0, 6, 0).name, c.R('accent_a'))     # no hay: 1 thick
        c = Canvas(World(), roles=st.roles())                  # a 3 x 3 stack: hay hidden
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                chimney_stack(c, [(dx, dz)], 0, 4)             # no opts: no fire
        chimney_fire(c, 0, 0, 5, opts)
        self.assertEqual(c.get(0, 4, 0).name, 'hay_block')
        self.assertEqual(c.get(0, 5, 0).name, 'campfire')
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # the cap slabs round it
            self.assertEqual(c.get(dx, 5, dz).name, 'pale_oak_trapdoor')
        self.assertEqual(c.get(1, 5, 1).name, 'stone_brick_slab')

    def test_style_option(self):
        st = Style('greymantle')
        self.assertEqual(st.p.chimney, {'fire': True, 'signal_hay': True, 'fire_depth': 2,
                                        'facing': '-z', 'housing': 'trapdoor',
                                        'trapdoors': self.TRAPDOORS})
        self.assertEqual(st.roles()('chimney_trapdoor'), 'pale_oak_trapdoor')
        self.assertEqual(st.roles()('chimney_fire'), 'campfire')
        self.assertEqual(st.roles()('chimney_fire_base'), 'hay_block')

    def test_tall_tower_house_in_ward(self):
        on, off = self._pair(lambda: Ward('v10_ward').build(ids=['tall'])[0])
        (fire,) = self._check(on, off, 1)
        from blockrender.states import Mapper
        name, props = Mapper(on).state(fire)
        self.assertEqual((name, props['lit'], props['signal_fire']),
                         ('minecraft:campfire', 'true', 'false'))   # no hay: 1-thick stack

    def test_whole_ward(self):
        on, off = self._pair(lambda: Ward('v10_ward').assemble()[0])
        self._check(on, off, 3)                       # the tall tower house's stack, the kitchen's and the lava house's vent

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
        for h in ('wide', 'trapdoor'):
            on, off = self._pair(lambda: spec_alone('tall_tower_house', (0, 0, 0),
                                                    chimney={'fire_depth': 1, 'housing': h}))
            self._check(on, off, 1, depth=1, housing=h)
            on, off = self._pair(lambda: spec_alone('tall_tower_house', (0, 0, 0),
                                                    chimney={'signal_hay': False, 'housing': h}))
            self._check(on, off, 1, hay=False, housing=h)

    def test_housings(self):
        """Every housing on every chimney: campfire and hay covered on all 4
        sides, open above, nothing changed outside the housing."""
        from check_identity import spec_alone
        for h in ('wide', 'trapdoor', 'none'):
            for spec, n in (('tall_tower_house', 1), ('short_tower_house', 1),
                            ('great_hall', 2)):
                on, off = self._pair(lambda: spec_alone(spec, (0, 0, 0), chimney={'housing': h}))
                self._check(on, off, n, housing=h)
            for kw in ({'fire_depth': 1}, {'fire_depth': 3}, {'signal_hay': False}):
                on, off = self._pair(lambda: spec_alone('tall_tower_house', (0, 0, 0),
                                                        chimney=dict(kw, housing=h)))
                self._check(on, off, 1, depth=kw.get('fire_depth'),
                            hay=kw.get('signal_hay', True), housing=h)
        with self.assertRaises(ValueError):
            spec_alone('great_hall', (0, 0, 0), chimney={'housing': 'tall'})

    def test_trapdoor_states(self):
        """The trapdoor housing exports as open, unpowered, dry pale oak
        trapdoors, all 4 round the campfire on its row and none on any other
        row, Minecraft facing pointing away from the campfire (the panel on
        the far side of a trapdoor's facing)."""
        from blockrender.states import Mapper
        from check_identity import spec_alone
        w = spec_alone('tall_tower_house', (0, 0, 0), chimney={'housing': 'trapdoor'},
                       fit_out=None)                    # the wardrobe has trapdoors too
        (x, y, z), = [p for p, b in w.blocks.items() if b.name == 'campfire' and b.props['lit']
                      and p[1] > 20]
        mc = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
        for (dx, dz), f in mc.items():
            name, props = Mapper(w).state((x + dx, y, z + dz))
            self.assertEqual((name, props), ('minecraft:pale_oak_trapdoor', {
                'facing': f, 'half': 'bottom', 'open': 'true', 'powered': 'false',
                'waterlogged': 'false'}))
        doors = [p for p, b in w.blocks.items() if b.name.endswith('_trapdoor')]
        self.assertEqual(sorted(doors), sorted((x + dx, y, z + dz) for dx, dz in mc))

class TestAnimalPens(unittest.TestCase):
    """Option A animal pens (form animal_farm_pens) on the 1 x 3 west plot, checked in module-local cells."""

    @classmethod
    def setUpClass(cls):
        import animal_pen_common as C
        cls.C = C
        cls.wd = Ward('v10_ward')
        cls.w, cls.own, cls.infos, cls.blds = cls.wd.build(ids=['animal_farm'], pads=True)
        cls.info = cls.infos['animal_farm']
        cls.x0, _, cls.z0, _ = cls.wd.module_box('animal_farm')
        cls.g = cls.wd.g

    def at(self, x, y, z):
        b = self.w.blocks.get((self.x0 + x, self.g + y, self.z0 + z))
        return b.name if b else None

    def mine(self):
        return [(x - self.x0, y - self.g, z - self.z0) for x, y, z in self.own['animal_farm']]

    def pen(self, key):
        return [p for p in self.info['pens'] if p['key'] == key][0]

    def test_inside_plot_and_usable_box(self):
        ux0, ux1, uz0, uz1 = self.C.USABLE
        for x, y, z in self.mine():
            self.assertTrue(0 <= x <= 15 and 0 <= z <= 47, (x, y, z))
            self.assertTrue(ux0 <= x <= ux1 and uz0 <= z <= uz1, (x, y, z))
            self.assertTrue(-1 <= y <= 8, (x, y, z))

    def test_border_clear_and_notch_empty(self):
        for x in range(16):
            for z in range(48):
                if x in (0, 1, 14, 15) or z in (0, 1, 46, 47):
                    for y in range(0, 9):
                        self.assertIsNone(self.at(x, y, z), (x, y, z))
        for x in range(self.C.NOTCH[0], self.C.NOTCH[1] + 1):
            for z in range(self.C.NOTCH[2], self.C.NOTCH[3] + 1):
                for y in range(-1, 9):
                    self.assertNotIn((x, y, z), set(self.mine()))
        self.assertEqual(self.infos['animal_farm']['notch'], self.C.NOTCH)

    def test_airlocks(self):
        gates = {g['cell']: g['axis'] for g in self.info['gates']}
        self.assertEqual(len(self.info['vest']), 3)
        for v in self.info['vest']:
            (ox, oz), (ix, iz) = v['outer'], v['inner']
            self.assertIn((ox, oz), gates)
            self.assertIn((ix, iz), gates)
            self.assertTrue(ox != ix and oz != iz, 'outer and inner gate are in line')
            self.assertEqual(ox - 1, self.info['spur_x'])          # the outer gate opens onto the spur
            self.assertEqual(len(v['cells']), 2)
            self.assertIn((ox + 1, oz), [tuple(c) for c in v['cells']])
        # no pen opens straight onto the keeper spur: every gate on the spur's side is an airlock's outer gate
        outer = {tuple(v['outer']) for v in self.info['vest']}
        for (x, z) in gates:
            if x == self.info['spur_x'] + 1:
                self.assertIn((x, z), outer)
        for z in range(5, 44):                                   # and no pen floor touches the spur
            self.assertIn(self.at(self.info['spur_x'] + 1, 0, z), ('oak_fence', 'oak_fence_gate'))
        # the main gate has a second 2-wide gate behind it
        for z in self.C.ENTRY_Z:
            self.assertEqual(self.at(self.C.AIRLOCK_X, 0, z), 'oak_fence_gate')
        for x in self.C.GATE_X:
            self.assertEqual(self.at(x, 0, self.C.FENCE_N_Z), 'oak_fence_gate')

    def test_cow_pen_one_trough_no_inner_fence(self):
        x0, x1, z0, z1 = self.pen('cow')['box']
        self.assertEqual((x1 - x0 + 1, z1 - z0 + 1), (9, 19))
        cells = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
        troughs = [c for c in cells if self.at(c[0], 0, c[1]) == 'water_cauldron']
        self.assertEqual(len(troughs), 2)
        self.assertEqual(abs(troughs[0][0] - troughs[1][0]) + abs(troughs[0][1] - troughs[1][1]), 1)
        for x, z in cells:
            if x0 <= x <= x0 + 2 and z0 <= z <= z0 + 1:        # the airlock vestibule in the corner
                continue
            for y in (0, 1):
                self.assertNotIn(self.at(x, y, z), ('oak_fence', 'oak_fence_gate'), (x, y, z))
        self.assertEqual([t for t in self.info['troughs'] if t[0] == 'cow'].__len__(), 2)
        self.assertEqual(len({p['box'] for p in self.info['pens'] if p['key'] == 'cow'}), 1)

    def test_floor_vs_animal_minimums(self):
        counts = {'chicken': 12, 'sheep': 29, 'cow': 32}
        for p in self.info['pens']:
            x0, x1, z0, z1 = p['box']
            floor = sum(1 for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                        if self.at(x, -1, z) in ('grass_block', 'gravel', 'coarse_dirt')
                        and self.at(x, 0, z) not in ('oak_fence', 'oak_fence_gate'))
            self.assertEqual(p['n'], counts[p['key']])
            self.assertGreaterEqual(floor / p['n'], self.C.SPECIES[p['key']]['min'], p['key'])
            self.assertEqual(len(p['picks']), p['n'])
            placed = [c for c in p['picks'] if self.at(c[0], 0, c[1]) == p['key']]
            self.assertEqual(len(placed), p['n'])

    def test_fences_single_oak(self):
        gates = {g['cell'] for g in self.info['gates']}
        self.assertTrue(self.info['fences'])
        for x, z in set(self.info['fences']) - set(self.info['piers']):
            self.assertEqual(self.at(x, 0, z), 'oak_fence', (x, z))
            self.assertNotEqual(self.at(x, 1, z), 'oak_fence', (x, z))
            self.assertNotEqual(self.at(x, 0, z), 'cobblestone_wall', (x, z))
            self.assertNotEqual(self.at(x, -1, z), 'cobblestone_wall', (x, z))
        for x, z in gates:
            self.assertEqual(self.at(x, 0, z), 'oak_fence_gate')
        self.assertEqual(self.infos['animal_farm']['footprint'], self.wd.usable_box('animal_farm'))

    def test_coop_and_shade(self):
        coop = self.info['coop']
        x0, x1, z0, z1 = coop['box']
        self.assertEqual({self.at(x, 0, z) for x, z in coop['stilts']}, {'oak_log'})
        self.assertEqual([self.at(x, 0, z) for x, z in coop['nest']], ['hopper', 'chest', 'hopper'])
        self.assertEqual(self.at(x0, coop['roof_y'], z0), 'spruce_stairs')
        self.assertNotIn('deepslate', ''.join(b.name for b in self.w.blocks.values() if b.name.startswith('deepslate_tile')))
        self.assertEqual(len(self.info['pergolas']), 2)
        for pg in self.info['pergolas']:
            px0, px1, pz0, pz1 = pg['box']
            self.assertEqual([self.at(px0, y, pz0) for y in range(3)], ['oak_log'] * 3)
            self.assertEqual(self.at(px0 + 1, pg['roof_y'], pz0 + 1), 'oak_slab')

    def test_site_and_export_set(self):
        import contextlib
        import io
        import tempfile
        import animal_pen_export as AE
        AE.check_site(self.wd)
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, res2, info, b, w = AE.export_all(self.wd, d)
            names = set(os.listdir(d))
            self.assertTrue({'animal_pen.litematic', 'animal_pen.nbt', 'animal_pen_viewer.html', 'animal_pen.obj',
                             'animal_pen_placement.txt', 'README.md'} <= names)
            m = res['model']
            self.assertEqual(m.min, (2642, 92, -208))
            self.assertEqual(dict(m.unmapped), {})
            self.assertTrue(2640 <= m.min[0] and m.max[0] <= 2655 and -208 <= m.min[2] and m.max[2] <= -161)


class TestEnchantStairs(unittest.TestCase):
    """The short enchanting tower's stair options (variants short_switchback and
    short_spiral, enchant_tower_stairs.py): walkable (rise <= 1, 2 rows of
    headroom, turns on flat landings), the ladder gone, the enchanting ring
    (15 shelves, the air gap) block for block as built, and the ladder
    builds unchanged."""

    @classmethod
    def setUpClass(cls):
        import enchant_tower_stairs as ES
        cls.ES = ES
        cls.wd = Ward('v10_ward')
        cls.built = ES.Tower(cls.wd, 'short')

    def test_options_walkable_and_ring_intact(self):
        import contextlib
        import io
        for key, variant, name in self.ES.OPTIONS:
            with self.subTest(key):
                t = self.ES.Tower(self.wd, variant)
                with contextlib.redirect_stdout(io.StringIO()):
                    lines = self.ES.check(self.built, t, name)
                self.assertIn('RESULT: PASS', lines)
                self.assertFalse([p for p, b in t.w.blocks.items() if b.name == 'ladder'])
                self.assertEqual(len(t.steps(0)) + len(t.steps(1)), 12)

    def test_built_tower_keeps_its_ladder(self):
        self.assertIsNotNone(self.built.loc['ladder'])
        self.assertIsNone(self.built.stair)


if __name__ == '__main__':
    unittest.main()
