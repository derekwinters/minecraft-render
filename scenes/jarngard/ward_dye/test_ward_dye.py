"""Färgargården (dye ward) checks, read from the built World: the ring stamped from its Mason
file (ward_dye_curtain.mason.yaml) with the gate's passage in the right side at z 30..33 and the
front wall closed; the plain shared left side; the curtain's inner faces and the corner towers
where the ring file puts them; the clearance rule (every building keeps WALL_CLEARANCE open
blocks to the curtain, the gate and every tower above ground); the ward edge below ground (the
buildings' full-chunk vaults reach under the west and east curtains, whose foundations stop at
g-1: no block of a vault lands on a curtain or tower block, and the outer hall rows under them
are sealed with a 1-thick wall; the Dyehouse's two vaults joined by their hall under the lane);
the 16 pens as built (two rows the full width, fences on the side and back curtains, the back
corner pens cut round the towers), one per colour in the colour order, with a shared airlock
for every two pens; the 14 garden strips (one per plant dye, then 4 spare); the whole-ward export at its site west of ward 1
(mirrored east-west, ward 1's wall left out and kept as structure_void in the .nbt).

    python -m unittest scenes/jarngard/ward_dye/test_ward_dye.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                             # noqa: E402
from blockrender.shapes import _connects             # noqa: E402

RES = K.build()
CL = K.clearances(RES)


RING_COUNTS = {'corner_fl': 610, 'corner_fr': 610, 'corner_br': 610, 'corner_bl': 610}   # COUNT: the castle
#                                                     kit's square_corner towers, as stamped from the file


class TestWardDye(unittest.TestCase):
    def test_ring_from_mason(self):
        for k, n in RING_COUNTS.items():
            self.assertEqual(len(RES['own'][k]), n, k)
            self.assertTrue(RES['infos'][k]['mason'].endswith('ward_dye_curtain.mason.yaml'), k)
        self.assertNotIn('gatehouse', RES['own'])
        w = RES['world'].blocks
        accents = {k: {w[p].name for p in RES['own'][k] if w[p].name.endswith('_slab')}
                   for k in ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl')}
        self.assertEqual(accents, {'corner_fl': {'polished_diorite_slab'}, 'corner_fr': {'deepslate_brick_slab'},
                                   'corner_br': {'polished_diorite_slab'}, 'corner_bl': {'deepslate_brick_slab'}})

    def test_ring_geometry(self):
        wall = K.ring_cells(RES)
        self.assertIn((46, 20), wall)
        self.assertNotIn((45, 20), wall)                 # east curtain inner face x 46
        self.assertIn((1, 30), wall)
        self.assertNotIn((2, 30), wall)                  # west curtain inner face x 1
        self.assertIn((20, 62), wall)
        self.assertNotIn((20, 61), wall)                 # back curtain inner face z 62
        for x in range(-2, 50):                          # the front wall closed: no gap
            self.assertIn((x, 0), wall, x)
        towers = K.tower_cells(RES)
        self.assertIn((44, 60), towers)                  # back-east tower's inner corner
        self.assertIn((3, 60), towers)                   # back-west tower's inner corner

    def test_the_gate(self):
        w, g = RES['world'], RES['g']
        gate = RES['info']['gate']
        self.assertEqual(sorted({z for x, z in gate}), list(range(K.GATE_Z[0], K.GATE_Z[1] + 1)))
        self.assertEqual(sorted({x for x, z in gate}), [46, 47, 48, 49])   # through the 4-thick curtain
        for x, z in gate:                                # 4 rows clear but the gates, the portcullis
            for y in range(g, g + 3):
                b = w.blocks.get((x, y, z))
                self.assertTrue(b is None or b.name in ('spruce_fence_gate', 'iron_bars'), (x, y, z, b))
            self.assertIsNotNone(w.blocks.get((x, g + 5, z)))             # the walk carried over it
        for z in range(K.GATE_Z[0], K.GATE_Z[1] + 1):   # the lane runs in from it
            self.assertEqual(w.blocks[(45, g - 1, z)].name, 'gravel')

    def test_plain_shared_side(self):
        w, g = RES['world'], RES['g']
        pl = RES['info']['plain']
        self.assertEqual(pl['face'], -2)
        z0, z1 = pl['z']
        side = [p for p in w.blocks if p[0] < -2 and z0 <= p[2] <= z1]
        self.assertEqual(side, [])                       # no plinth, buttress, corbel, post or lantern
        self.assertFalse([p for p in w.blocks if p[0] <= 1 and z0 <= p[2] <= z1 and w.blocks[p].name == 'lantern'])
        east = [p for p in w.blocks if p[0] > 49 and z0 <= p[2] <= z1]
        self.assertTrue(east)                            # the right side keeps its dressing

    def test_clearance_rule(self):
        for name in ('Dyehouse', 'Kiln house'):
            self.assertGreaterEqual(CL[name]['gap'], K.WALL_CLEARANCE, name)
            self.assertGreaterEqual(CL[name]['gate_gap'], K.WALL_CLEARANCE, name)
        self.assertEqual(CL['Dyehouse']['box'], (33, 43, 17, 29))     # x 34..43, z 18..29, banners 1 out
        self.assertEqual(CL['Kiln house']['box'], (4, 13, 18, 25))
        pen = CL['Sheep pens']
        self.assertEqual(pen['overlap'], [])            # the pens touch the walls, never stand in them
        self.assertEqual((pen['gap'], pen['gap_tower']), (0, 0))      # as built: on the curtain, round the towers
        self.assertGreaterEqual(pen['gate_gap'], 2)

    def test_ward_edge(self):
        w, g = RES['world'], RES['g']
        for name in ('Dyehouse', 'Kiln house'):
            c = CL[name]
            self.assertEqual(c['clash'], [], name)                   # nothing lands on the ring
            self.assertEqual(c['foundation'], -1)                    # curtain and towers stop at g-1
            self.assertTrue(c['under_ring'], name)                   # the vaults do reach under it
            for x, z in c['sealed']:                                 # the sealed outer hall rows
                for y in range(g - 6, g - 2):
                    b = w.blocks.get((x, y, z))
                    self.assertTrue(b is not None and b.name.endswith('stone_bricks'), (name, x, y, z))
        self.assertEqual(CL['Dyehouse']['cellar'], (16, 47, 16, 31))  # plots (1, 1) + (2, 1)
        self.assertEqual(CL['Kiln house']['cellar'], (0, 15, 16, 31))  # plot (0, 1)
        self.assertEqual({x for x, z in CL['Kiln house']['sealed']}, {0})    # under the west curtain
        self.assertEqual({x for x, z in CL['Dyehouse']['sealed']}, {47})     # under the east curtain
        for x in (31, 32):                                           # the joined hall under the lane
            for z in range(18, 30):
                b = w.blocks.get((x, g - 6, z))
                self.assertTrue(b is None or b.name == 'lantern', (x, z))
        hatch = [(x, z) for (x, y, z), b in w.blocks.items() if y == g - 1 and b.name == 'spruce_trapdoor']
        self.assertTrue(hatch and all(K.YARD[0] <= x <= K.YARD[1] and K.YARD[2] <= z <= K.YARD[3] for x, z in hatch))

    def test_pens(self):
        pg = RES['info']['pens']
        pens = [p for r in pg['rows'] for p in r['pens']]
        self.assertEqual(tuple(p['colour'] for p in pens), K.COLOURS)
        for p in pens:
            a, b, c, d = p['inside']
            self.assertEqual((b - a + 1, d - c + 1), (K.PEN_PITCH - 1, 9))
            self.assertGreaterEqual(RES['info']['pen_grass'][p['colour']], 28)
        self.assertEqual([p['colour'] for p in pens if p['cut']], ['lime', 'pink'])   # the back corner pens
        fences = pg['fences'] | pg['gates']
        self.assertEqual((min(x for x, z in fences), max(x for x, z in fences)), K.PEN_X)
        self.assertEqual(max(z for x, z in fences), K.BACK_ROW[1])
        self.assertEqual(min(z for x, z in fences), K.FRONT_ROW[0])
        w, g = RES['world'], RES['g']
        for x in range(K.PEN_X[0], K.PEN_X[1] + 1):                  # the path between the rows, wall to wall
            for z in range(K.WALK_Z[0], K.WALK_Z[1] + 1):
                self.assertNotIn((x, g, z), w.blocks)
        for z in range(K.CROSS_Z[0], K.CROSS_Z[1] + 1):              # the cross path, lane to the back curtain
            for x in K.CROSS_X:
                self.assertNotIn((x, g, z), w.blocks, (x, z))

    def test_airlocks(self):
        """Every pen is entered through a shared lock: path -> outer gate -> vestibule -> inner
        gate -> pen, the vestibule closed on every other side."""
        pg = RES['info']['pens']
        w, g = RES['world'], RES['g']
        name = lambda c: w.blocks[(c[0], g, c[1])].name if (c[0], g, c[1]) in w.blocks else None
        pens = {p['colour']: p for r in pg['rows'] for p in r['pens']}
        self.assertEqual(len(pg['vestibules']), 8)
        for v in pg['vestibules']:
            self.assertEqual(len(v['cells']), K.VESTIBULE[0] * K.VESTIBULE[1])
            self.assertEqual(name(v['outer']), K.FENCE_GATE)
            self.assertIn(v['outer'][1], (K.WALK_Z[0] - 1, K.WALK_Z[1] + 1))   # on the 4-wide path
            for c in v['inner']:
                self.assertEqual(name(c), K.FENCE_GATE)
            cells = set(v['cells'])
            for (x, z) in cells:
                self.assertIsNone(name((x, z)))
                for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    if c not in cells:
                        self.assertIn(name(c), (K.FENCE, K.FENCE_GATE), c)
            for colour, c in zip(v['pens'], v['inner']):
                p = pens[colour]
                self.assertEqual(p['gate'], c)
                self.assertTrue(any((c[0] + dx, c[1]) in p['cells'] for dx in (-1, 1)), colour)
        for p in pens.values():
            self.assertIn('vestibule', p)

    def test_lock_fences_connect(self):
        """Every fence and gate of the pens joins at least one neighbour, and every fence or
        gate round a lock joins two, so each lock is a closed, linked ring."""
        pg = RES['info']['pens']
        w, g = RES['world'], RES['g']
        kinds = ('fence', 'fence_gate')
        dirs = ('-x', '+x', '-z', '+z')
        ring = set()
        for v in pg['vestibules']:
            for (x, z) in v['cells']:
                for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    if c not in v['cells']:
                        ring.add(c)
        for (x, z) in pg['fences'] | pg['gates']:
            links = [d for d in dirs if _connects(w, (x, g, z), d, kinds)]
            self.assertGreaterEqual(len(links), 2 if (x, z) in ring else 1, (x, z))

    def test_garden(self):
        strips = RES['info']['strips']
        self.assertEqual(len(strips), 14)
        # USER: one strip per plant dye, in this order, then 4 spare (farmland)
        self.assertEqual([s['colour'] for s in strips[:10]],
                         ['red', 'orange', 'yellow', 'pink', 'magenta', 'light blue', 'blue', 'white', 'green', 'brown'])
        self.assertEqual(len({s['colour'] for s in strips if s['colour']}), 10)
        self.assertTrue(all(s['colour'] is None for s in strips[10:]))
        for s in strips:
            self.assertEqual((s['x'][1] - s['x'][0] + 1, s['z'][1] - s['z'][0] + 1), (K.STRIP_W, K.STRIP_L))
            self.assertTrue(K.GARDEN[0] <= s['x'][0] and s['x'][1] <= K.GARDEN[1])
        w, g = RES['world'], RES['g']
        gx0, gx1, gz0, gz1 = K.GARDEN
        names = {b.name for (x, y, z), b in w.blocks.items() if gx0 <= x <= gx1 and gz0 <= z <= gz1}
        self.assertNotIn('rose_bush', names)        # USER: beetroot for red (food too), no rose bush
        self.assertEqual(K.DYE_PLANTS[0][2], 'beetroots')

        def cells_of(s):
            return [(x, z) for x in range(s['x'][0], s['x'][1] + 1) for z in range(s['z'][0], s['z'][1] + 1)]
        for s, (_, _, plant) in zip(strips, K.DYE_PLANTS):
            cells = cells_of(s)
            if plant in K.SMALL_FLOWERS:            # a checkerboard on grass: half the cells open grass
                flowers = [(x, z) for x, z in cells if w.get(x, g, z) is not None]
                self.assertTrue(all(w.get(x, g - 1, z).name == 'grass_block' for x, z in cells))
                self.assertTrue(all(w.get(x, g, z).name == plant for x, z in flowers))
                self.assertEqual(len(flowers), len(cells) // 2, plant)
                for x, z in flowers:                # every flower has open grass beside it
                    self.assertTrue(any((x + dx, z + dz) in cells and w.get(x + dx, g, z + dz) is None
                                        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))), (x, z))
            elif plant == 'beetroots':              # beetroot on hydrated farmland, as the old strip
                self.assertTrue(all(w.get(x, g - 1, z).name in ('farmland', 'water') for x, z in cells))
                self.assertEqual(sum(w.get(x, g - 1, z).name == 'water' for x, z in cells), 1)
                self.assertTrue(all(w.get(x, g, z).name == 'beetroots'
                                    for x, z in cells if w.get(x, g - 1, z).name == 'farmland'))
            else:
                self.assertTrue(any(w.get(x, y, z) is not None and w.get(x, y, z).name == plant
                                    for x, z in cells for y in (g, g + 1)), plant)
        # no grass touches another strip's grass (8 neighbours), so bone meal cannot spread a
        # flower into the next strip; every strip is ringed by dirt path
        owner = {c: k for k, s in enumerate(strips) for c in cells_of(s)}
        for (x, z), k in owner.items():
            if w.get(x, g - 1, z).name != 'grass_block':
                continue
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    n = (x + dx, z + dz)
                    b = w.get(n[0], g - 1, n[1])
                    if b is not None and b.name == 'grass_block':
                        self.assertEqual(owner.get(n), k, ((x, z), n))
        for z in K.GARDEN_WALK_Z:
            self.assertTrue(all(w.get(x, g - 1, z).name == 'dirt_path' for x in range(gx0, gx1 + 1)), z)
        for s in strips[10:]:                        # spare strips: farmland, watered, nothing planted
            self.assertTrue(all(w.get(x, g - 1, z).name in ('farmland', 'water')
                                for x in range(s['x'][0], s['x'][1] + 1) for z in range(s['z'][0], s['z'][1] + 1)))
        cx0, cx1, cz = K.COMPOSTERS                 # the composters stand behind the spares
        self.assertGreaterEqual(cx0, strips[10]['x'][0])
        self.assertTrue(all(w.get(x, g, cz).name == 'composter' for x in range(cx0, cx1 + 1)))

    def test_whole_ward_export(self):
        """The files at the site west of ward 1 (USER): mirrored east-west, X = 2639 - x,
        Z = -224 + z, Y = y + 84; ward 1's wall and its two towers left out."""
        import export_ward_dye as E
        from blockrender.export import Model
        w, left_out = E.files_world(RES)
        m = Model(w, E.placement(RES), name=E.NAME)
        g = RES['g']
        self.assertEqual(E.placement(RES).pos(0, g, 0), (2639, 93, -224))   # design (0, g, 0) -> world
        self.assertEqual(E.placement(RES).pos(47, g, 63), (2592, 93, -161))
        self.assertEqual(m.min, (2587, 84, -229))        # the west towers' battered foot, the vault floor
        self.assertEqual(m.max[0], 2639)                 # nothing east of design x 0: ward 1's wall stays
        self.assertGreater(left_out, 0)
        shared = E.shared_cells(RES)
        self.assertTrue(all(p[0] <= 3 or p in RES['own']['corner_bl'] or p in RES['own']['corner_fl']
                            for p in shared))
        gate = RES['info']['gate']                       # the gate opens on the west, at Z -194..-191
        xs = {E.wx(x) for x, z in gate}
        zs = {E.wz(z) for x, z in gate}
        self.assertEqual((min(xs), max(xs), min(zs), max(zs)), (2590, 2593, -194, -191))
        # a block's facing mirrors with it: a hopper pointing +x in the design points west in the world
        hop = [(p, b) for p, b in RES['world'].blocks.items() if b.name == 'hopper' and b.get('facing') == '+x']
        self.assertTrue(hop)
        p, _ = hop[0]
        self.assertEqual(dict(m.states[E.placement(RES).pos(*p)][1])['facing'], 'west')
        left = {k.split(' ')[0] for k in m.unmapped}
        self.assertTrue(left <= {'item_frame', 'copper_golem'} | {n for n in left if n.endswith('sheep')}, left)
        self.assertEqual(sum(n for k, n in m.unmapped.items() if 'sheep' in k), 2 * 16)
        banners = {st[0].split(':')[1].replace('_wall_banner', '').replace('_banner', '')
                   for st in m.states.values() if st[0].endswith('banner')}
        self.assertEqual(len(banners), 16)             # the banners are blocks: all 16 colours in the files

    def test_export_keeps_ward_1(self):
        """The export box reaches over ward 1's west curtain and NW and SW towers (world X
        2635..2639): in the .nbt tiles no cell over their footprint is air (each is a ward block or
        structure_void), and no ward 1 cell holds a ward block in any file; the .litematic, which can
        only hold air, has no block on ward 1's cells, and the note says to paste it with "None".
        Nothing at all is written in ward 1's wall and tower columns from Y 92 (its curtain
        foundation, g-1) up; the Kiln house vault's ceiling below them (Y 91, g-2) stays."""
        import tempfile
        import export_ward_dye as E
        from blockrender.export import read_structure, read_litematic
        g = RES['g']
        pl = E.placement(RES)
        shared = {pl.pos(*p) for p in E.shared_cells(RES)}
        cols = {(pl.pos(x, g, z)[0], pl.pos(x, g, z)[2]) for x, z in E.shared_columns(RES)}
        with tempfile.TemporaryDirectory() as d:
            r = E.main(d)
            m = r['model']
            self.assertEqual(m.max[0], 2639)
            seen, n = {}, 0
            for path, lo, size in r['tiles']:
                st, root = read_structure(path)
                self.assertEqual(len(root['blocks']), size[0] * size[1] * size[2])
                for b in root['blocks']:
                    q = tuple(b['pos'][a] + lo[a] for a in range(3))
                    s = root['palette'][b['state']]['Name']
                    seen[q] = s
            for q, s in seen.items():
                if (q[0], q[2]) in cols:
                    n += 1
                    self.assertNotEqual(s, 'minecraft:air', q)
                    if q in shared or q[1] >= 92:       # nothing from ward 1's foundation row up
                        self.assertEqual(s, 'minecraft:structure_void', q)
            self.assertFalse([q for q in m.states if (q[0], q[2]) in cols and q[1] >= 92])
            self.assertGreater(n, 1000)
            lit, _ = read_litematic(os.path.join(d, E.NAME + '.litematic'))
            got = {tuple(p[a] + m.min[a] for a in range(3)) for p in lit}
            self.assertFalse(got & shared)
            self.assertFalse([q for q in got if (q[0], q[2]) in cols and q[1] >= 92])
            ceiling = [q for q in got if (q[0], q[2]) in cols and q[1] == 91]   # the Kiln vault's, g-2
            self.assertEqual(len(ceiling), 32)
            with open(os.path.join(d, E.NAME + '_placement.txt'), encoding='utf-8') as f:
                note = f.read()
            self.assertIn('replace behaviour set to "None"', note)
            self.assertIn('structure_void', note)

    def test_apiary(self):
        """The apiary on plot (1, 1) (USER), mirrored on the plot so the yard vault's hatch lands
        on the keeper's walk: the hatch stays a closed trapdoor with headroom over it, nothing of
        the apiary goes below the ground row or replaces a vault block, the gate faces north, and
        in the world (the ward mirrored again) the apiary is its module as drawn."""
        w, g, ap = RES['world'], RES['g'], RES['apiary']
        hatch = sorted(p for p, b in w.blocks.items() if b.name == K.HATCH)
        self.assertEqual([(x, z) for x, y, z in hatch], [(19, 23), (19, 24)])
        self.assertEqual({p[1] for p in hatch}, {g - 1})
        for x, y, z in hatch:                          # open above: 4 rows to the shelter's beam
            self.assertTrue(all((x, g + k, z) not in w.blocks for k in range(4)), (x, z))
        self.assertEqual(ap['below'], [])
        self.assertEqual(sorted(ap['skipped']), hatch)   # only the hatch is left unstamped
        gate = [p for p, b in w.blocks.items() if b.name == 'spruce_fence_gate'
                and 16 <= p[0] <= 31 and 16 <= p[2] <= 31]
        self.assertEqual([(x, z) for x, y, z in gate], [(24, 18)])   # the front (north) fence
        self.assertEqual(sum(1 for b in w.blocks.values() if b.name == 'beehive'), 12)
        import export_ward_dye as E
        from blockrender.export import Model
        from blockrender.mason import compile_file
        fw, _ = E.files_world(RES)
        m = Model(fw, E.placement(RES))
        mod = Model(compile_file(K.APIARY_FILE).world)          # the module as drawn, unmirrored
        x0, z0 = E.wx(K.APIARY_AT[0] + K.PLOT - 1), E.wz(K.APIARY_AT[1])   # its plot's north-west corner
        hx = {(E.wx(x), E.wz(z)) for x, y, z in hatch}
        n = 0
        for (x, y, z), st in mod.states.items():
            q = (x + x0, y + 93, z + z0)
            if y < 0 or (q[0], q[2]) in hx:
                continue
            self.assertEqual(m.states.get(q), st, q)
            n += 1
        self.assertGreater(n, 250)

if __name__ == '__main__':
    unittest.main()
