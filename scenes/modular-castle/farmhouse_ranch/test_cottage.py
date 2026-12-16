"""The two approved kit cottages (cottage_kit.py): the spruce original and the white pale-oak
farmhouse, with their interiors and basement. Plot fit and the lanes, no ladders, both
stairs, three beds upstairs, kitchen and hearth on the main level, storage only in the
basement (one room behind one iron door under the whole plot, double chests 3 high in columns
along the walls and the inner chest spine), built like the stonemason vault (USER, Derek: "I
want the big stonemason basement everywhere"; castlekit parts.storage_cellar, in its castle stone),
no slate, deepslate or cobble in the house above, the approved exterior block for block (and the original's oak porch posts), and the
export. Mirrors test_ranch.py.

    python -m unittest scenes/modular-castle/farmhouse_ranch/test_cottage.py
"""
import contextlib
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cottage_kit as CK                         # noqa: E402
import cottage_export as CE                      # noqa: E402
import cottage_palettes as CP                    # noqa: E402
import exterior_kit as X                         # noqa: E402
import exterior_studies as S                     # noqa: E402
import ranch_kit as K                            # noqa: E402
from castlekit import parts as P                 # noqa: E402

KITCHEN = {'crafting_table', 'smoker', 'furnace', 'cauldron'}
# The castle's storage cellars (golem_house option B = the greymantle style's vault_* roles)
HOUSE_STYLE = dict(wall='deepslate_bricks', wall_base='deepslate_tiles', frame='polished_diorite',
                   trim='deepslate_tiles', floor='polished_deepslate', floor_line='polished_diorite',
                   slab='stone_bricks')
HEAVY = ('slate', 'deepslate', 'cobble')

# The approved exteriors (Derek, Dec 2026), as palettes: the original with its oak porch posts
# (the one change he asked for) and the white farmhouse in pale oak.
APPROVED = {
    'base': dict(S.D1_PALETTE),
    'a': dict(S.D1_PALETTE, walls='pale_oak_planks', battens='stripped_pale_oak_log',
              trim='stripped_pale_oak_log', plinth='bricks',
              roof=('dark_oak_stairs', 'dark_oak_planks', 'dark_oak_slab'),
              porch_roof='dark_oak_stairs', porch_deck='spruce_planks', posts='pale_oak_fence',
              railings='pale_oak_fence', steps='spruce_stairs',
              shutters='oxidized_copper_trapdoor', door='dark_oak_door',
              window_frame='pale_oak_slab', chimney='bricks'),
}
ORIGINAL = dict(walls='spruce_planks', battens='stripped_spruce_log', plinth='mud_bricks',
                trim='stripped_spruce_log',
                roof=('dark_oak_stairs', 'dark_oak_planks', 'dark_oak_slab'),
                porch_roof='dark_oak_stairs', porch_deck='birch_planks', posts='oak_fence',
                railings='oak_fence', steps='oak_stairs', shutters='oak_trapdoor',
                door='dark_oak_door', window_frame='oak_slab', chimney='bricks',
                chimney_cap='dark_oak_trapdoor', glass='glass_pane', floor='oak_planks')


def digest(blocks):
    """A stable digest of an exterior: positions, block ids and properties."""
    h = hashlib.sha256()
    for p in sorted(blocks):
        b = blocks[p]
        h.update(repr((p, b.name, sorted(b.props.items()))).encode())
    return h.hexdigest()[:16]


class _Cottage:
    KEY = None

    @classmethod
    def setUpClass(cls):
        cls.w, cls.wd, cls.c, cls.info, cls.mine = CK.assemble(cls.KEY)
        cls.g = cls.wd.g
        cls.shell = X.assemble(CK.shell_builder(cls.KEY))

    def local(self, pos):
        return pos[0], pos[1] - self.g, pos[2]

    def blocks(self):
        return [(self.local(p), self.w.blocks[p]) for p in self.mine if p in self.w.blocks]

    def names(self):
        return {b.name for _, b in self.blocks()}

    # ---------------------------------------------------------------- plot
    def test_fits_the_plot_and_the_lanes_stay_clear(self):
        u0, u1 = K.USABLE
        self.assertEqual(self.wd.module_box(K.BID), (0, 15, 0, 15))
        for (x, y, z), b in self.blocks():
            self.assertTrue(0 <= x <= 15 and 0 <= z <= 15, (x, y, z))
            if not (u0 <= x <= u1 and u0 <= z <= u1):          # lane: only the ground and eaves
                self.assertTrue(y <= -1 or y >= K.OVERHEAD, ((x, y, z), b.name))   # cellar below
        self.assertEqual(CK.CELLAR, (0, 15, 0, 15))             # USER: under the whole plot
        below = [(x, z) for (x, y, z), _ in self.blocks() if y <= -2]
        x0, x1, z0, z1 = CK.CELLAR
        self.assertTrue(all(x0 <= x <= x1 and z0 <= z <= z1 for x, z in below))

    def test_grass_ring_kept(self):
        """The yard's ground (y -1) is still grass (and the lanes gravel) over the cellar."""
        u0, u1 = K.USABLE
        bx0, bx1, bz0, bz1 = S.D1_BODY
        for x in range(16):
            for z in range(16):
                if bx0 <= x <= bx1 and bz0 <= z <= bz1:
                    continue                                      # under the house
                n = self.c.get(x, -1, z).name
                if u0 <= x <= u1 and u0 <= z <= u1:
                    self.assertIn(n, ('grass_block', 'dirt_path'), (x, z))
                else:
                    self.assertEqual(n, 'gravel', (x, z))

    # ---------------------------------------------------------------- stairs
    def test_no_ladders(self):
        self.assertFalse({n for n in self.names() if 'ladder' in n or 'scaffolding' in n})

    def test_main_stair(self):
        ut = self.info['up_treads']
        self.assertEqual(P.check_stair(self.c, ut, '+x', headroom=K.HEADROOM,
                                       landings=(None, CK.UP_FOOT)), 5)
        self.assertEqual(ut[0][1], CK.F)
        self.assertEqual(ut[-1][1] + 1, CK.UP)
        lx, lz = self.info['up_landing']
        self.assertIsNotNone(self.c.get(lx, CK.UP - 1, lz))

    def test_cellar_stair(self):
        ct = self.info['treads']
        self.assertEqual(P.check_stair(self.c, ct, '+z', headroom=K.HEADROOM,
                                       landings=(CK.CELLAR_TOP_LANDING, None)), 7)
        self.assertEqual(ct[0][1], CK.B)                         # foot on the basement floor
        self.assertEqual(ct[-1][1], 0)                           # top flush with the main floor
        for x, y, z in ct[1:]:                                   # solid under every step
            for yy in range(CK.B, y):
                self.assertIsNotNone(self.c.get(x, yy, z), (x, yy, z))
        # the open well in the main floor is guarded on its open (west) side
        for x, y, z in ct:
            if y < 0 and self.c.get(x, 0, z) is None:
                w = self.c.get(x - 1, CK.F, z)
                self.assertTrue(w is not None and (w.name.endswith('_fence') or
                                                   w.name in ('bricks', 'campfire')), (x, z, w))

    def test_walking_paths_two_clear_rows(self):
        F = CK.F
        paths = ([(CK.HALL_X, z) for z in range(CK.INNER[2], CK.INNER[3] + 1)]
                 + [CK.UP_FOOT, CK.CELLAR_TOP_LANDING])
        for x, z in paths:
            for y in (F, F + 1):
                b = self.c.get(x, y, z)
                self.assertTrue(b is None or b.name.endswith('_carpet'), ((x, y, z), b))
            self.assertIsNotNone(self.c.get(x, 0, z))
        for x, z in ((CK.FRONT_DOOR[0], CK.FRONT_DOOR[1] + 1), (CK.BACK_DOOR[0], CK.BACK_DOOR[1] - 1)):
            self.assertIn((x, z), paths)                         # both doors open onto the hall
        U = CK.UP
        for x in range(CK.INNER[0], CK.INNER[1] + 1):           # the loft walkway (z 8)
            for y in (U, U + 1):
                b = self.c.get(x, y, CK.INNER[2] + 1)
                self.assertTrue(b is None or b.name.endswith('_carpet'), (x, y))
        # basement: from the stair's foot through the iron door into the room, the floor
        # down the middle and the sunken strip in front of the runs (one row lower)
        B = CK.B
        dx, dz = CK.IRON_DOOR
        way = [(dx - 1, dz), (dx - 1, dz + 1), (dx - 1, dz + 2), (dx - 2, dz + 2)] + \
            [(3, z) for z in range(8, 12)] + [(8, z) for z in range(7, 12)] + \
            [(x, 12) for x in range(7, 13)] + [(12, z) for z in range(7, 12)]
        steps = {q for q, _ in CK.STEP_STAIRS}
        for floor, cells in ((B, way), (CK.LOW, [q for q in CK.STRIP if q not in steps])):
            for x, z in cells:
                for y in (floor, floor + 1):
                    b = self.c.get(x, y, z)
                    self.assertTrue(b is None or b.name in ('copper_golem', 'item_frame'),
                                    ((x, y, z), b))
                self.assertIsNotNone(self.c.get(x, floor - 1, z))

    # ---------------------------------------------------------------- program
    def test_three_beds_upstairs(self):
        beds = [(p, b) for p, b in self.blocks() if b.name.endswith('_bed')]
        self.assertEqual(sorted(b.props['part'] for _, b in beds), ['foot'] * 3 + ['head'] * 3)
        self.assertTrue(all(p[1] == CK.UP for p, _ in beds))
        for p, _ in beds:                                        # open over every bed (the
            self.assertIsNone(self.c.get(p[0], CK.UP + 1, p[2]))  # dormer cheeks are at y 8)

    def test_kitchen_hearth_dining_on_the_main_level(self):
        main = {b.name for p, b in self.blocks() if p[1] == CK.F}
        self.assertTrue(KITCHEN <= main, KITCHEN - main)
        hx, hz = self.info['hearth']
        self.assertEqual(self.c.get(hx, CK.F, hz).name, 'campfire')
        self.assertIsNone(self.c.get(hx, CK.F + 1, hz))
        self.assertEqual(self.c.get(hx, CK.F + 2, hz).name, self.info['palette']['chimney'])
        chairs = [p for p, b in self.blocks() if p[1] == CK.F and b.name == self.info['interior']['chair']]
        self.assertGreaterEqual(len(chairs), 3)
        self.assertIn(self.info['interior']['carpet'], main)

    def test_storage_only_in_the_basement(self):
        drop = {(x, y, z) for x, y, z in [c['barrel'] for c in self.info['cellar']['coppers'].values()
                                          if c['barrel']]}
        self.assertEqual(drop, {(7, 1, 10)})                     # the kitchen's deposit barrel
        dx, _, dz = next(iter(drop))
        column = {(dx, y, dz) for y in range(CK.B + 1, 1)}      # its hopper column
        above = [(p, b.name) for p, b in self.blocks() if b.name in CK.STORE_BLOCKS and p[1] >= 0]
        self.assertEqual(sorted(p for p, _ in above), sorted(drop | {q for q in column if q[1] >= 0}))
        rx0, rx1, rz0, rz1 = CK.ROOM
        store = [(p, b.name) for p, b in self.blocks() if b.name in CK.STORE_BLOCKS]
        for (x, y, z), n in store:                               # all in the one room
            if (x, y, z) in drop | column:
                continue
            self.assertTrue(rx0 <= x <= rx1 and rz0 <= z <= rz1 and CK.LOW <= y < -2, ((x, y, z), n))
        below = [n for _, n in store]
        self.assertEqual(below.count('chest'), 45 * 2 + 1)      # 45 double chests + bone meal
        self.assertEqual(below.count('copper_chest'), 6)
        self.assertEqual(below.count('barrel'), 2 + 1 + 1 + 1)  # compost surplus, tools, feed, drop
        self.assertEqual(below.count('composter'), 2)
        self.assertEqual(below.count('hopper'), 4 + 6)          # compost bay + the drop column
        self.assertEqual(below.count('hay_block'), 2)
        golems = [p for p, b in self.blocks() if b.name == 'copper_golem']
        self.assertEqual(len(golems), 6)
        self.assertTrue(all(p[1] == CK.B for p in golems))

    def test_chest_and_golem_counts(self):
        """Was 15 double chests and 2 golems in an 8 x 10 cellar; now the whole plot."""
        cols = self.info['cellar']['columns']
        self.assertEqual(len(cols), 45)
        self.assertEqual(len([q for q in cols if q['kind'] == 'spine']), 12)
        per = {}
        for q in cols:
            per[q['bay']] = per.get(q['bay'], 0) + 1
        self.assertEqual(len(per), 6)
        self.assertLessEqual(max(per.values()), 9)              # at most 9 per golem

    def test_one_room_one_iron_door(self):
        """House style: one storage room behind one iron door, a button each side."""
        doors = [p for p, b in self.blocks() if b.name == 'iron_door']
        self.assertEqual(sorted(doors), [(*CK.IRON_DOOR[:1], CK.B, CK.IRON_DOOR[1]),
                                         (*CK.IRON_DOOR[:1], CK.B + 1, CK.IRON_DOOR[1])])
        self.assertEqual(len([1 for _, b in self.blocks() if b.name == 'iron_door'
                              and b.props['half'] == 'lower']), 1)
        buttons = [p for p, b in self.blocks() if b.name == K.BUTTON]
        dx, dz = CK.IRON_DOOR
        self.assertEqual(sorted(x for x, _, _ in buttons), [dx - 1, dx + 1])   # both sides
        # flood the basement's walkable cells from the stair's foot: with the door shut the
        # room is sealed off; through the door, every chest's front cell is reached (one room)
        B = CK.B
        x0, x1, z0, z1 = CK.CELLAR

        def free(x, z):
            return all(self.c.get(x, y, z) is None or self.c.get(x, y, z).name in
                       ('copper_golem', 'iron_door') for y in (B, B + 1))

        def flood(through_door):
            seen, todo = set(), [self.info['foot']]
            while todo:
                q = todo.pop()
                if q in seen:
                    continue
                seen.add(q)
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (q[0] + d[0], q[1] + d[1])
                    if not (x0 < n[0] < x1 and z0 < n[1] < z1) or not free(*n):
                        continue
                    if n == CK.IRON_DOOR and not through_door:
                        continue
                    todo.append(n)
            return seen
        shut = flood(False)
        self.assertTrue(all(q[0] == CK.CELLAR_X for q in shut), shut)   # the vestibule only
        room = flood(True)
        for col in self.info['cellar']['columns']:
            for x, z in col['cells']:
                face = self.c.get(x, col['y'], z).props['facing']
                fx, fz = x + {'+x': 1, '-x': -1}.get(face, 0), z + {'+z': 1, '-z': -1}.get(face, 0)
                self.assertIn((fx, fz), room, col)

    def test_double_chests_along_the_walls(self):
        """Every plain chest but the compost's is half of a double chest (a pair along a wall,
        same facing), 3 high in its column (the bottom one over the sunken strip), with its
        item frame on the band over the column (the bottom one on its front)."""
        B, band, low = CK.B, CK.B + CK.BAND_UP, CK.LOW
        cols = self.info['cellar']['columns']
        self.assertEqual(len(cols), 45)
        seen = set()
        for col in cols:
            (ax, az), (bx, bz) = col['cells']
            self.assertEqual(abs(ax - bx) + abs(az - bz), 1)    # neighbours: they pair
            a, b = self.c.get(ax, col['y'], az), self.c.get(bx, col['y'], bz)
            self.assertEqual((a.name, b.name), ('chest', 'chest'))
            self.assertEqual(a.props['facing'], b.props['facing'])
            along = 'x' if ax != bx else 'z'                   # the pair runs along its wall,
            self.assertNotIn(along, a.props['facing'])         # the chests face the room
            self.assertIn(col['y'], (low, B, B + 1))
            fx, fy, fz = col['frame']
            self.assertEqual(fy, low if col['y'] == low else band)
            if col['kind'] == 'spine':
                self.assertIn(col['y'], (B, B + 1))             # the spine: 2 high
            fr = self.c.get(fx, fy, fz)
            self.assertEqual((fr.name, fr.props.get('item')), ('item_frame', col['item']))
            wall = fr.props['wall']
            wx, wz = fx + {'+x': 1, '-x': -1}.get(wall, 0), fz + {'+z': 1, '-z': -1}.get(wall, 0)
            self.assertIsNotNone(self.c.get(wx, fy, wz))        # hangs on the band
            seen |= {(ax, col['y'], az), (bx, col['y'], bz)}
        chests = {p for p, b in self.blocks() if b.name == 'chest'}
        cx, cz = CK.COMPOST['chest'], CK.COMPOST['z']
        self.assertEqual(chests - seen, {(cx, B, cz)})
        for x, y, z in chests:                                  # each chest opens: nothing
            above = self.c.get(x, y + 1, z)                     # solid on top
            self.assertTrue(above is None or above.name in ('chest', 'item_frame'), (x, y, z))
        # no chest in a corner: the corner cells are pillars
        rx0, rx1, rz0, rz1 = CK.ROOM
        trim = CK.VAULT['trim']
        for x, z in ((rx0, rz0), (rx0, rz1), (rx1, rz1)):
            self.assertEqual(self.c.get(x, B, z).name, trim)

    def test_columns_three_high_with_spacers(self):
        """House style (golem_house.u1_room, 3 high, spacer): each column is 3 double chests
        (y -7, -6, -5); neighbouring columns along a wall are split by one full-block pillar
        from the bottom chest row to the cornice; the strip in front is one row down."""
        low, B, corn = CK.LOW, CK.B, CK.B + CK.CORNICE_UP
        trim = CK.VAULT['trim']
        self.assertEqual(CK.CHEST_HIGH, 3)
        self.assertEqual(low, B - 1)
        by_cells = {}
        for col in self.info['cellar']['columns']:
            by_cells.setdefault(col['cells'], []).append(col['y'])
        spine = {q['cells'] for q in self.info['cellar']['columns'] if q['kind'] == 'spine'}
        self.assertEqual(len(by_cells), 11 + 6)                 # wall columns + spine columns
        for cells, ys in by_cells.items():
            self.assertEqual(sorted(ys), [B, B + 1] if cells in spine else [low, B, B + 1], cells)
        for bay in CK.RUNS:
            run = bay['run']
            cols = [cl for cl in by_cells if cl[0] in run]
            for a, b in zip(sorted(cols), sorted(cols)[1:]):
                gap = [q for q in run if sorted(a)[-1] < q < sorted(b)[0]]
                self.assertEqual(len(gap), 1, (a, b))            # one spacer between columns
                x, z = gap[0]
                for y in range(low, corn + 1):
                    self.assertEqual(self.c.get(x, y, z).name, trim, (x, y, z))
            for x, z in run:                                    # nothing in the run but
                self.assertIn(self.c.get(x, B, z).name, ('chest', trim))   # chests and pillars
        for x, z in CK.STRIP:                                   # the sunken strip
            b = self.c.get(x, B - 1, z)
            if (x, z) in dict(CK.STEP_STAIRS):
                self.assertEqual(b.name, CK.VAULT_STAIRS)
            else:
                self.assertTrue(b is None or b.name == 'item_frame', (x, z, b))
            self.assertEqual(self.c.get(x, low - 1, z).name, CK.VAULT['floor_line'])

    def test_house_style_materials(self):
        """The cellar is built of the castle cellars' materials, the same in both designs."""
        V = CK.VAULT
        self.assertEqual({k: V[k] for k in HOUSE_STYLE}, HOUSE_STYLE)
        x0, x1, z0, z1 = CK.CELLAR
        B, low = CK.B, CK.LOW
        for x in range(x0, x1 + 1):                             # the ring
            for z in (z0, z1):
                self.assertEqual(self.c.get(x, B, z).name, V['wall_base'])
                self.assertEqual(self.c.get(x, B + 1, z).name, V['wall'])
                self.assertEqual(self.c.get(x, low - 2, z).name, V['wall'])
        for z in range(z0 + 1, z1):                             # band and cornice on the walls
            for x in (x0, x1) + ((CK.VEST_WALL_X, CK.VEST_EAST_X) if z <= 11 else ()):
                self.assertEqual(self.c.get(x, B + CK.BAND_UP, z).name, V['frame'])
                self.assertEqual(self.c.get(x, B + CK.CORNICE_UP, z).name, V['trim'])
        self.assertEqual(self.c.get(6, B - 1, 8).name, V['floor'])
        self.assertEqual(self.c.get(6, -2, 8).name, V['slab'])
        self.assertEqual(self.c.get(6, B - 2, 8).name, V['slab'])
        below = {b.name for (x, y, z), b in self.blocks() if y <= -2}
        structural = below - CK.STORE_BLOCKS - {
            'item_frame', 'copper_golem', 'lantern', 'iron_door', CK.BUTTON, 'glass',
            CK.VAULT_STAIRS, 'hay_block'}
        self.assertEqual(structural, set(HOUSE_STYLE.values()))
        self.assertEqual(CK.VAULT_STAIRS, 'polished_diorite_stairs')
        self.assertEqual(CK.BUTTON, 'polished_blackstone_button')

    def test_sorter_bays(self):
        B = CK.B
        cel = self.info['cellar']
        for bay in CK.BAYS:
            cx, cz = bay['copper']
            self.assertEqual(self.c.get(cx, B, cz).name, 'copper_chest')
            above = self.c.get(cx, B + 1, cz)                   # it opens: air, or the drop
            self.assertTrue(above is None or above.name == 'hopper', (cx, cz, above))
            gx, gz = bay['golem']
            self.assertEqual(self.c.get(gx, B, gz).name, 'copper_golem')
            self.assertEqual(abs(gx - cx) + abs(gz - cz), 1)    # beside its copper chest
            mine = [col for col in cel['columns'] if col['bay'] == bay['id']]
            self.assertTrue(0 < len(mine) <= 9, bay['id'])
            if 'items' in bay and bay['id'] in [r['id'] for r in CK.RUNS]:
                self.assertEqual(sorted(map(str, [c['item'] for c in mine])),
                                 sorted(map(str, bay['items'])))
                for col in mine:                                # its chests are on its own wall
                    self.assertTrue(set(col['cells']) <= set(bay['run']))
        crops = [c['item'] for c in cel['columns'] if c['bay'] == 'back']
        self.assertEqual(sorted(crops), sorted(CK.CROPS))
        d = cel['coppers']['back']                              # the kitchen drop feeds the crops
        self.assertEqual(d['barrel'], (7, 1, 10))
        for y in range(B + 1, 1):
            self.assertEqual(self.c.get(7, y, 10).name, 'hopper', y)
        self.assertEqual(self.c.get(7, 1, 10).name, 'barrel')

    def test_headroom(self):
        """4 clear rows (floor to ceiling), the ceiling slab at y -2 over the whole room."""
        rx0, rx1, rz0, rz1 = CK.ROOM
        well = {(x, z) for x, _, z in self.info['treads']}      # the stair's own headroom
        for x in range(rx0, rx1 + 1):
            for z in range(rz0, rz1 + 1):
                if (x, z) not in well:
                    self.assertIsNotNone(self.c.get(x, -2, z), (x, z))
        self.assertEqual(-2 - CK.B, 4)

    def test_welcoming_materials(self):
        """The house (everything from the yard's ground up) has no slate, deepslate, cobble
        or stone bricks; the castle stone is only in the storage cellar underground."""
        house = {b.name for (x, y, z), b in self.blocks() if y >= -1}
        heavy = {n for n in house if any(s in n for s in HEAVY)}
        self.assertEqual(heavy, set())
        self.assertNotIn('stone_bricks', house)

    # ---------------------------------------------------------------- the approved exterior
    def test_palette_is_the_approved_one(self):
        pal = CP.OPTIONS[self.KEY][1]
        self.assertEqual(pal, APPROVED[self.KEY])
        self.assertEqual(self.info['palette'], pal)

    def test_exterior_unchanged(self):
        """Every block outside the interior zone matches the approved exterior shell."""
        sw = self.shell[0]
        zone = CK.interior_zone(self.info['tops'])
        g = self.g
        pos = {p for p in set(sw.blocks) | set(self.w.blocks) if p[1] - g >= -1}
        diff = []
        for p in pos:
            lp = self.local(p)
            if lp in zone:
                continue
            a, b = sw.blocks.get(p), self.w.blocks.get(p)
            if (a and (a.name, a.props)) != (b and (b.name, b.props)):
                diff.append((lp, a and a.name, b and b.name))
        self.assertEqual(diff, [])
        ext = {p: b for p, b in sw.blocks.items() if self.local(p) not in zone}
        self.assertEqual(digest(ext), self.EXTERIOR_DIGEST)

    def test_export(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            res, info, wd, mine, out = CE.export_design(self.KEY, d)
            stem = CE.stem_of(self.KEY)
            self.assertEqual({f'{stem}.litematic', f'{stem}.nbt', f'{stem}_viewer.html',
                              f'{stem}.obj', f'{stem}.mtl', f'{stem}_placement.txt',
                              'README.md'}, set(os.listdir(out)))
            m = res['model']
            self.assertEqual(m.min, (168 * 16, 93 + CK.LOW - 2, -12 * 16))   # ward 1 plot (3, 2)
            self.assertEqual((m.max[0] - m.min[0], m.max[2] - m.min[2]), (15, 15))
            self.assertEqual(len(m.states) + sum(m.unmapped.values()), len(mine))
            self.assertEqual({k.split(' ')[0] for k in m.unmapped}, {'copper_golem', 'item_frame'})
            with open(os.path.join(out, f'{stem}_viewer.html')) as fh:
                h = fh.read()
            data = json.loads(re.search(r'const D = (\{.*?\});\n', h, re.S).group(1))
            self.assertEqual(data['total'], len(m.states))
            with open(os.path.join(out, 'README.md')) as fh:
                r = fh.read()
            self.assertIn('copper_golem', r)
            self.assertIn('item_frame', r)
            self.assertNotIn('http', r)

    def test_deterministic(self):
        w2 = CK.assemble(self.KEY)[0]
        self.assertEqual({p: (b.name, b.props) for p, b in self.w.blocks.items()},
                         {p: (b.name, b.props) for p, b in w2.blocks.items()})


class TestSpruceCottage(_Cottage, unittest.TestCase):
    KEY = 'base'
    EXTERIOR_DIGEST = 'ec9477764c2a1a85'     # the approved exterior (with oak porch posts)

    def test_original_oak_posts(self):
        """USER: the original's porch posts match its oak railings (the only change)."""
        pal = CP.OPTIONS['base'][1]
        for k, v in ORIGINAL.items():
            self.assertEqual(pal[k], v, k)
        self.assertEqual((pal['posts'], pal['railings']), ('oak_fence', 'oak_fence'))
        pz = S.D1_PORCH[2]
        for x in S.D1_PORCH_POSTS:
            for y in range(1, S.D1_PORCH_EAVE):
                self.assertEqual(self.c.get(x, y, pz).name, 'oak_fence')
        # against the birch-post version, only the post blocks differ
        old = X.assemble(lambda c: S.design1(c, dict(pal, posts='birch_fence')))[0]
        new = self.shell[0]
        diff = {self.local(p) for p in set(old.blocks) | set(new.blocks)
                if (old.blocks.get(p) and old.blocks[p].name) != (new.blocks.get(p) and new.blocks[p].name)}
        posts = {(x, y, pz) for x in S.D1_PORCH_POSTS for y in range(1, S.D1_PORCH_EAVE)}
        self.assertEqual(diff, posts)


class TestWhiteCottage(_Cottage, unittest.TestCase):
    KEY = 'a'
    EXTERIOR_DIGEST = '8b322295c5af7b32'     # the approved white pale-oak exterior


class TestSamePlan(unittest.TestCase):
    def test_same_plan_other_materials(self):
        a = CK.assemble('base')
        b = CK.assemble('a')
        g = a[1].g
        shape = lambda w: {p for p in w.blocks}            # noqa: E731
        self.assertEqual(shape(a[0]), shape(b[0]))          # same block positions
        self.assertNotEqual(a[3]['interior']['floor'], b[3]['interior']['floor'])
        self.assertEqual(g, b[1].g)


if __name__ == '__main__':
    unittest.main()
