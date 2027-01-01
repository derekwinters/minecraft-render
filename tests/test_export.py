"""Tests for the 3D exporters: NBT, Litematica bit packing, block states.

    python -m unittest discover -s tests
"""
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blockrender import World                                         # noqa: E402
from blockrender import nbt                                           # noqa: E402
from blockrender.export import (Model, Placement, export, pack_bits, unpack_bits,  # noqa: E402
                                litematic_bits, read_litematic, read_snapshot, read_structure,
                                structure_tiles, state_boxes, info, hand_boxes, _viewer_data,
                                mirror_x_props)
from blockrender.states import Mapper, item_count                    # noqa: E402


def state(w, pos):
    mid, props = Mapper(w).state(pos)
    return mid, props


class TestNBT(unittest.TestCase):
    def test_round_trip(self):
        root = {'b': nbt.Byte(-3), 's': nbt.Short(300), 'i': 7, 'l': nbt.Long(-2 ** 40),
                'f': nbt.Float(1.5), 'd': 2.25, 'str': 'héllo', 'ba': nbt.ByteArray(b'\x01\x02'),
                'ia': nbt.IntArray([1, -2]), 'la': nbt.LongArray([2 ** 62, -1]),
                'list': [1, 2, 3], 'empty': nbt.List(nbt.COMPOUND), 'c': {'x': 'y'},
                'lc': [{'a': 1}, {'a': 2}]}
        name, back = nbt.loads(nbt.dumps(root, 'root'))
        self.assertEqual(name, 'root')
        self.assertEqual(back['b'], -3)
        self.assertEqual(back['s'], 300)
        self.assertEqual(back['l'], -2 ** 40)
        self.assertEqual(back['f'], 1.5)
        self.assertEqual(back['str'], 'héllo')
        self.assertEqual(bytes(back['ba']), b'\x01\x02')
        self.assertEqual(list(back['la']), [2 ** 62, -1])
        self.assertEqual(back['empty'].tag_type, nbt.COMPOUND)
        self.assertEqual(back['lc'][1]['a'], 2)

    def test_gzip_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'a.nbt')
            nbt.write(p, {'DataVersion': 3953})
            with open(p, 'rb') as f:
                self.assertEqual(f.read(2), b'\x1f\x8b')
            self.assertEqual(nbt.read(p)['DataVersion'], 3953)

    def test_little_endian_uncompressed(self):
        root = {'i': 1, 'l': nbt.List(nbt.INT, [nbt.Int(-2)]), 'b': True, 's': 'ab'}
        data = nbt.dumps(root, little=True)
        # TAG_Compound, empty name, then TAG_Int "i" = 1, all little-endian
        self.assertEqual(data[:12], b'\x0a\x00\x00\x03\x01\x00i\x01\x00\x00\x00\x09')
        self.assertEqual(nbt.loads(data, little=True)[1], {'i': 1, 'l': [-2], 'b': 1, 's': 'ab'})
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'a.mcstructure')
            nbt.write(p, root, little=True)
            with open(p, 'rb') as f:
                self.assertEqual(f.read(), data)           # uncompressed by default
            self.assertEqual(nbt.read(p, little=True)['l'], [-2])


class TestBitPacking(unittest.TestCase):
    def test_known_values(self):
        # 2 bits per entry, little-endian within the long
        self.assertEqual(pack_bits([1, 2, 3], 2), [1 | 2 << 2 | 3 << 4])
        # 5 bits: entry 12 starts at bit 60 and spans into the second long
        vals = [0] * 12 + [0b11011]
        longs = pack_bits(vals, 5)
        self.assertEqual(len(longs), 2)
        self.assertEqual((longs[0] & 0xFFFFFFFFFFFFFFFF) >> 60, 0b1011)
        self.assertEqual(longs[1], 0b1)
        self.assertLess(longs[0], 0)            # stored as signed 64-bit

    def test_round_trip(self):
        r = random.Random(1)
        for bits in (2, 3, 5, 7, 13, 17):
            vals = [r.randrange(1 << bits) for _ in range(1000)]
            self.assertEqual(unpack_bits(pack_bits(vals, bits), bits, len(vals)), vals)

    def test_bits(self):
        self.assertEqual([litematic_bits(n) for n in (1, 2, 4, 5, 8, 9, 16, 17)],
                         [2, 2, 2, 3, 3, 4, 4, 5])


class TestStates(unittest.TestCase):
    def test_stairs_facing_half(self):
        w = World()
        w.put(0, 0, 0, 'stone_brick_stairs', facing='+z', half='top')
        self.assertEqual(state(w, (0, 0, 0)),
                         ('minecraft:stone_brick_stairs',
                          {'facing': 'south', 'half': 'top', 'shape': 'straight'}))

    def test_stairs_corners(self):
        # Minecraft: the block behind a north-facing stair faces east
        # (= north.getClockWise()) -> outer_right
        w = World()
        w.put(0, 0, 0, 'stone_brick_stairs', facing='-z')
        w.put(0, 0, -1, 'stone_brick_stairs', facing='+x')
        self.assertEqual(state(w, (0, 0, 0))[1]['shape'], 'outer_right')
        w = World()
        w.put(0, 0, 0, 'stone_brick_stairs', facing='-z')
        w.put(0, 0, -1, 'stone_brick_stairs', facing='-x')
        self.assertEqual(state(w, (0, 0, 0))[1]['shape'], 'outer_left')
        # in front (south) a stair facing west (= north.getCounterClockWise()) -> inner_left
        w = World()
        w.put(0, 0, 0, 'stone_brick_stairs', facing='-z')
        w.put(0, 0, 1, 'stone_brick_stairs', facing='-x')
        self.assertEqual(state(w, (0, 0, 0))[1]['shape'], 'inner_left')

    def test_slab(self):
        w = World()
        w.put(0, 0, 0, 'stone_brick_slab')
        w.put(1, 0, 0, 'stone_brick_slab', half='top')
        self.assertEqual(state(w, (0, 0, 0))[1], {'type': 'bottom'})
        self.assertEqual(state(w, (1, 0, 0))[1], {'type': 'top'})

    def test_campfire(self):
        w = World()
        w.put(0, 0, 0, 'campfire', lit=True, facing='+x')
        w.put(2, 0, 0, 'hay_block')
        w.put(2, 1, 0, 'campfire', lit=True)
        self.assertEqual(state(w, (0, 0, 0)),
                         ('minecraft:campfire', {'lit': 'true', 'facing': 'east',
                                                 'signal_fire': 'false'}))
        self.assertEqual(state(w, (2, 1, 0))[1]['signal_fire'], 'true')
        self.assertEqual(state(w, (2, 0, 0)), ('minecraft:hay_block', {'axis': 'y'}))

    def test_door(self):
        # library: panel flush with the north (-z) side; Minecraft: facing south.
        # hinge 'left' swings onto -x (west), which is the right hand of
        # someone looking south -> Minecraft hinge=right
        w = World()
        w.door(0, 0, 0, 'dark_oak_door', facing='-z', hinge='left')
        lo = state(w, (0, 0, 0))[1]
        self.assertEqual(lo, {'facing': 'south', 'half': 'lower', 'hinge': 'right', 'open': 'false'})
        self.assertEqual(state(w, (0, 1, 0))[1]['half'], 'upper')
        w = World()
        w.door(0, 0, 0, 'dark_oak_door', facing='+x', hinge='right')
        # panel on the east side -> facing west; swings onto +z (south) = left of west
        self.assertEqual(state(w, (0, 0, 0))[1]['facing'], 'west')
        self.assertEqual(state(w, (0, 0, 0))[1]['hinge'], 'left')

    def test_door_geometry_matches_library(self):
        # the viewer's box for the Minecraft state sits where the library draws the panel
        for f in ('-z', '+z', '-x', '+x'):
            for hinge in ('left', 'right'):
                for op in (False, True):
                    w = World()
                    w.door(0, 0, 0, 'iron_door', facing=f, hinge=hinge, open=op)
                    mid, props = state(w, (0, 0, 0))
                    (lo, hi), = state_boxes(mid, tuple(props.items()))
                    from blockrender.shapes import DOOR_T
                    side = f
                    if op:
                        side = {('-z', False): '-x', ('-z', True): '+x', ('+z', False): '+x',
                                ('+z', True): '-x', ('-x', False): '+z', ('-x', True): '-z',
                                ('+x', False): '-z', ('+x', True): '+z'}[(f, hinge == 'right')]
                    ax = 0 if side[1] == 'x' else 2
                    if side[0] == '-':
                        self.assertEqual((lo[ax], round(hi[ax], 4)), (0, round(DOOR_T, 4)), (f, hinge, op))
                    else:
                        self.assertEqual((round(lo[ax], 4), hi[ax]), (round(1 - DOOR_T, 4), 1), (f, hinge, op))

    def test_trapdoor(self):
        # library: an open trapdoor stands against its `facing` side; Minecraft's
        # facing is the opposite side, and the state is written in full
        mc = {'-z': 'south', '+z': 'north', '-x': 'east', '+x': 'west'}
        for f, mf in mc.items():
            w = World()
            w.put(0, 0, 0, 'spruce_trapdoor', facing=f, open=True)
            mid, props = state(w, (0, 0, 0))
            self.assertEqual((mid, props), ('minecraft:spruce_trapdoor', {
                'facing': mf, 'half': 'bottom', 'open': 'true', 'powered': 'false',
                'waterlogged': 'false'}))
            (lo, hi), = state_boxes(mid, tuple(props.items()))
            ax = 0 if f[1] == 'x' else 2
            self.assertEqual(lo[ax] == 0, f[0] == '-', f)     # panel on the library's side
            self.assertAlmostEqual(hi[ax] - lo[ax], 3 / 16)
        for name in ('pale_oak_trapdoor', 'waxed_weathered_copper_trapdoor',
                     'waxed_oxidized_copper_trapdoor'):
            w = World()
            w.put(0, 0, 0, name, facing='+x', open=True)
            self.assertEqual(state(w, (0, 0, 0)), (f'minecraft:{name}', {
                'facing': 'west', 'half': 'bottom', 'open': 'true', 'powered': 'false',
                'waterlogged': 'false'}))
        w = World()
        w.put(0, 0, 0, 'oak_trapdoor', half='top')
        self.assertEqual(state(w, (0, 0, 0))[1]['open'], 'false')

    def test_wall_mounted(self):
        w = World()
        w.put(0, 0, 0, 'torch', wall='+z')
        w.put(1, 0, 0, 'torch')
        w.put(2, 0, 0, 'red_banner', wall='-x')
        w.put(3, 0, 0, 'ladder', wall='+x')
        w.put(4, 0, 0, 'lantern', hanging=True)
        self.assertEqual(state(w, (0, 0, 0)), ('minecraft:wall_torch', {'facing': 'north'}))
        self.assertEqual(state(w, (1, 0, 0)), ('minecraft:torch', {}))
        self.assertEqual(state(w, (2, 0, 0)), ('minecraft:red_wall_banner', {'facing': 'east'}))
        self.assertEqual(state(w, (3, 0, 0)), ('minecraft:ladder', {'facing': 'west'}))
        self.assertEqual(state(w, (4, 0, 0)), ('minecraft:lantern', {'hanging': 'true'}))

    def test_connections(self):
        w = World()
        w.fill(0, 0, 0, 2, 0, 0, 'stone_brick_wall')
        w.put(3, 0, 0, 'stone_bricks')
        mid = state(w, (1, 0, 0))[1]
        self.assertEqual(mid, {'east': 'low', 'west': 'low', 'north': 'none', 'south': 'none',
                               'up': 'false'})
        self.assertEqual(state(w, (0, 0, 0))[1]['up'], 'true')        # end post
        w.put(1, 1, 0, 'stone_bricks')
        self.assertEqual(state(w, (1, 0, 0))[1]['east'], 'tall')       # block on top
        w = World()
        w.put(0, 0, 0, 'stone_bricks')
        w.put(1, 0, 0, 'iron_bars')
        w.put(1, 0, 1, 'glass_pane')
        p = state(w, (1, 0, 0))[1]
        self.assertEqual(p, {'west': 'true', 'south': 'true', 'east': 'false', 'north': 'false'})
        w = World()
        w.put(0, 0, 0, 'oak_fence')
        w.put(1, 0, 0, 'oak_fence')
        self.assertEqual(state(w, (0, 0, 0))[1]['east'], 'true')

    def test_unmapped(self):
        w = World()
        w.put(0, 0, 0, 'cow')
        w.put(1, 0, 0, 'stone')
        m = Model(w)
        self.assertEqual(len(m.states), 1)
        self.assertTrue(any(k.startswith('cow') for k in m.unmapped))
        m = Model(w, fallback='minecraft:sponge')
        self.assertEqual(m.states[(0, 0, 0)][0], 'minecraft:sponge')

    def test_items(self):
        self.assertEqual(item_count('minecraft:dark_oak_door', {'half': 'upper'}), ('dark_oak_door', 0))
        self.assertEqual(item_count('minecraft:wall_torch', {'facing': 'north'}), ('torch', 1))
        self.assertEqual(item_count('minecraft:red_wall_banner', {}), ('red_banner', 1))


class TestPlacement(unittest.TestCase):
    def test_offset_and_rotation(self):
        pl = Placement(offset=(100, 60, -20))
        self.assertEqual(pl.pos(1, 2, 3), (101, 62, -17))
        r = Placement(rotate=1)
        # east neighbour ends up south after a clockwise quarter turn
        a, b = r.pos(0, 0, 0), r.pos(1, 0, 0)
        self.assertEqual((b[0] - a[0], b[2] - a[2]), (0, 1))
        self.assertEqual(r.dir('-z'), '+x')
        w = World()
        w.put(0, 0, 0, 'stone_brick_stairs', facing='-z')
        w2 = r.apply(w)
        self.assertEqual(state(w2, r.pos(0, 0, 0))[1]['facing'], 'east')

    def test_mirror_flips_hinge(self):
        w = World()
        w.door(0, 0, 0, 'dark_oak_door', facing='-z', hinge='left')
        w2 = Placement(mirror_x=True).apply(w)
        self.assertEqual(state(w2, (-1, 0, 0))[1]['hinge'], 'left')

    def test_mirror_flips_facings_walls_and_stair_corners(self):
        w = World()
        w.put(0, 0, 0, 'stone_brick_stairs', facing='-z')     # an L of stairs: an inner corner at (0, 0, 0)
        w.put(1, 0, 0, 'stone_brick_stairs', facing='-z')
        w.put(0, 0, 1, 'stone_brick_stairs', facing='-x')
        w.put(5, 0, 0, 'hopper', facing='+x')
        w.put(6, 0, 0, 'white_banner', wall='+x')
        w.put(7, 0, 0, 'spruce_trapdoor', facing='-x', half='top')
        w.put(9, 0, 0, 'wall_torch', wall='-x')
        m0, m1 = Model(w), Model(w, Placement(mirror_x=True))
        p = Placement(mirror_x=True).pos
        flip = {'east': 'west', 'west': 'east', 'north': 'north', 'south': 'south', 'down': 'down'}
        for q, (mid, props) in m0.states.items():
            a, b = dict(props), dict(m1.states[p(*q)][1])
            self.assertEqual(m1.states[p(*q)][0], mid)
            self.assertEqual(b.get('facing'), flip.get(a.get('facing'), a.get('facing')), (mid, q))
            if 'shape' in a:
                self.assertEqual(b['shape'], a['shape'].replace('left', 'L').replace('right', 'left').replace('L', 'right'))
        self.assertEqual(dict(m0.states[(0, 0, 0)][1])['shape'], 'inner_left')


class TestFiles(unittest.TestCase):
    def world(self):
        w = World()
        w.fill(0, 0, 0, 4, 0, 3, 'cobblestone')
        w.hollow(0, 1, 0, 4, 3, 3, 'stone_bricks')
        w.clear(2, 1, 0, 2, 2, 0)
        w.door(2, 1, 0, 'dark_oak_door', facing='-z')
        w.put(1, 2, -1, 'torch', wall='+z')
        w.put(2, 4, 1, 'stone_brick_stairs', facing='+z')
        return w

    def test_litematic_and_structure_round_trip(self):
        w = self.world()
        off = (2600, 92, -230)
        with tempfile.TemporaryDirectory() as d:
            r = export(w, os.path.join(d, 'hut'), ('litematic', 'nbt', 'html', 'obj'),
                       placement=Placement(offset=off), quiet=True)
            m = r['model']
            self.assertEqual(m.min, (2600, 92, -231))      # torch sticks out at z -1
            lit, root = read_litematic(os.path.join(d, 'hut.litematic'))
            want = {tuple(p[a] - m.min[a] for a in range(3)): st for p, st in m.states.items()}
            self.assertEqual(lit, want)
            reg = root['Regions']['hut']
            self.assertEqual(reg['BlockStatePalette'][0]['Name'], 'minecraft:air')
            meta = root['Metadata']
            self.assertEqual(meta['TotalBlocks'], len(w))
            self.assertEqual(meta['EnclosingSize'], {'x': 5, 'y': 5, 'z': 5})
            for k in ('TileEntities', 'Entities', 'PendingBlockTicks', 'PendingFluidTicks'):
                self.assertEqual(list(reg[k]), [])
            st, sroot = read_structure(os.path.join(d, 'hut.nbt'))
            self.assertEqual(st, want)
            self.assertEqual(list(sroot['size']), [5, 5, 5])
            self.assertEqual(len(sroot['blocks']), 125)        # air included
            with open(os.path.join(d, 'hut_viewer.html')) as f:
                html = f.read()
            self.assertNotIn('http', html.split('<script>')[1].split('</script>')[0].replace(
                'http-equiv', ''))
            self.assertIn('2600', html)

    def test_void_cells_kept_in_structure(self):
        """`void` cells the build leaves empty are structure_void in the .nbt and -1 in the
        .mcstructure (a
        structure block keeps what stands there), stay air in the .litematic,
        are dropped outside the box or under a block, and the note says so."""
        w = self.world()
        off = (2600, 92, -230)
        void = [(0, 0, 0),                 # holds a block: stays that block
                (1, 2, 1), (4, 4, 3),      # empty, inside the box: void
                (40, 0, 0)]                # outside the box: dropped
        with tempfile.TemporaryDirectory() as d:
            r = export(w, os.path.join(d, 'hut'), ('litematic', 'nbt', 'mcstructure'), quiet=True,
                       placement=Placement(offset=off, mirror_x=True), void=void)
            m = r['model']
            pl = m.placement
            self.assertTrue(w.get(0, 0, 0) is not None)
            want_void = {pl.pos(*p) for p in void[1:3]}
            self.assertEqual(m.void, want_void)
            self.assertEqual(len(want_void), 2)
            st, sroot = read_structure(os.path.join(d, 'hut.nbt'))
            voids = {tuple(p[a] + m.min[a] for a in range(3)) for p, s in st.items()
                     if s[0] == 'minecraft:structure_void'}
            self.assertEqual(voids, m.void)
            self.assertEqual(st[tuple(pl.pos(0, 0, 0)[a] - m.min[a] for a in range(3))],
                             m.states[pl.pos(0, 0, 0)])
            lit, _ = read_litematic(os.path.join(d, 'hut.litematic'))
            self.assertNotIn('minecraft:structure_void', {s[0] for s in lit.values()})
            with open(os.path.join(d, 'hut_placement.txt')) as f:
                note = f.read()
            self.assertIn(f'Kept cells: {len(m.void)}', note)
            # Bedrock: void cells are -1 in the first layer, other empty cells air (0)
            (path, lo, size), = r['bedrock_tiles']
            root = nbt.read(path, little=True)
            layer0 = list(root['structure']['block_indices'][0])
            sx, sy, sz = size
            for x in range(sx):
                for y in range(sy):
                    for z in range(sz):
                        q = (x + lo[0], y + lo[1], z + lo[2])
                        v = layer0[(x * sy + y) * sz + z]
                        if q in m.void:
                            self.assertEqual(v, -1, q)
                        elif q in m.states:
                            self.assertGreaterEqual(v, 0, q)
                        else:
                            self.assertEqual(v, 0, q)
            self.assertIn('structure_void', note)

    def test_viewer_grid_lines_toggle(self):
        """Grid lines on the blocks: off by default, a checkbox, a compact-layout
        button and the G key, drawn by the block shader, never in the pick pass."""
        with tempfile.TemporaryDirectory() as d:
            export(self.world(), os.path.join(d, 'hut'), ('html',), quiet=True)
            with open(os.path.join(d, 'hut_viewer.html')) as f:
                html = f.read()
        self.assertIn('<input type="checkbox" id="lines"> Grid lines on blocks (G)', html)
        self.assertIn('<button id="gbtn" aria-pressed="false"', html)
        self.assertIn("lines = false;", html)
        self.assertIn("e.key === 'g' || e.key === 'G'", html)
        self.assertIn('G: grid lines', html)
        self.assertIn("'uGrid'), lines && !pick ? 1 : 0", html)
        self.assertIn('uPick < 0.5 && uGrid > 0.5 && vF < 5.5', html)

    def test_viewer_panel_folds(self):
        """The panel folds away: to a strip in the wide layout (#fold), behind a tab
        in the compact one (#hide in its bar), both buttons with aria-expanded, the
        choice kept in localStorage behind a guard."""
        with tempfile.TemporaryDirectory() as d:
            export(self.world(), os.path.join(d, 'hut'), ('html',), quiet=True)
            with open(os.path.join(d, 'hut_viewer.html')) as f:
                html = f.read()
        self.assertIn('<button id="fold" aria-controls="side" aria-expanded="true">', html)
        self.assertIn('<button id="hide" aria-controls="side" aria-expanded="true"', html)
        self.assertIn("document.body.classList.toggle('folded', folded);", html)
        self.assertIn("try { folded = window.localStorage.getItem(FOLD_KEY) === '1'; } catch (_) {}", html)
        self.assertIn('body.folded #view { left: 28px; }', html)
        self.assertIn('fold: setFolded,', html)

    def test_snapshot_round_trip(self):
        w = self.world()
        with tempfile.TemporaryDirectory() as d:
            r = export(w, os.path.join(d, 'hut'), ('json',),
                       placement=Placement(offset=(2600, 92, -230)), quiet=True)
            m = r['model']
            path = os.path.join(d, 'hut_blocks.json')
            self.assertIn(path, r['files'])
            blocks, head = read_snapshot(path)
            self.assertEqual(blocks, m.states)
            self.assertEqual(head['count'], len(m.states))
            self.assertEqual(tuple(head['min']), m.min)
            with open(path) as f:
                self.assertEqual(sum(1 for line in f), len(m.states) + 2)   # one block per line
            self.assertIn(f'{len(m.states)} blocks', info(path))

    def test_tiles(self):
        w = World()
        w.fill(0, 0, 0, 99, 0, 0, 'stone')
        m = Model(w)
        tiles = structure_tiles(m)
        self.assertEqual([t[1][0] for t in tiles], [0, 48, 96])
        self.assertEqual([t[2][0] for t in tiles], [48, 48, 4])


if __name__ == '__main__':
    unittest.main()


def _viewer_json(path):
    """The data object embedded in an exported _viewer.html."""
    import json
    with open(path, encoding='utf-8') as f:
        html = f.read()
    start = html.index('const D = ') + 10
    return json.loads(html[start:html.index(';\n', start)])


def _hand_items(data):
    """{(X, Y, Z): library name} of the viewer's place-by-hand items, world coords."""
    pal, b, o = data['palette'], data['blocks'], data['origin']
    return {(b[i] + o[0], b[i + 1] + o[1], b[i + 2] + o[2]): pal[b[i + 3]]['id']
            for i in range(0, len(b), 4) if pal[b[i + 3]].get('hand')}


class TestViewerHandPlaced(unittest.TestCase):
    """Entities and library-only decor: shown in the viewer, never in the files."""

    def world(self):
        w = World()
        w.fill(0, 0, 0, 4, 0, 4, 'cobblestone')
        w.put(1, 1, 1, 'armor_stand', facing='-x')
        w.put(3, 1, 1, 'cow', facing='+z')
        w.put(1, 1, 3, 'log_pile', axis='x')
        w.put(3, 1, 3, 'chopping_block')
        w.put(2, 1, 2, 'potion_bottles', axis='z')
        w.put(0, 1, 4, 'item_frame', wall='-z')
        return w

    def test_model_keeps_states_pure(self):
        m = Model(self.world())
        self.assertEqual(len(m.states), 25)
        self.assertEqual(set(m.extras.values()), {'armor_stand', 'cow', 'log_pile',
                                                  'chopping_block', 'potion_bottles', 'item_frame'})
        self.assertFalse(set(m.extras) & set(m.states))

    def test_viewer_lists_them_apart(self):
        off = (100, 60, -20)
        with tempfile.TemporaryDirectory() as d:
            r = export(self.world(), os.path.join(d, 'yard'), ('litematic', 'nbt', 'html'),
                       placement=Placement(offset=off), quiet=True)
            data = _viewer_json(os.path.join(d, 'yard_viewer.html'))
            with open(os.path.join(d, 'yard_viewer.html')) as f:
                html = f.read()
            # a show / hide toggle for them, shown only when the build has some
            self.assertIn('Show hand-placed items (entities, decor)', html)
            self.assertIn('id="showhand" checked', html)
            self.assertIn("if (B.hand_total) $('handrow').hidden = false;", html)
            hand = _hand_items(data)
            self.assertEqual(hand[(101, 61, -19)], 'armor_stand')
            self.assertEqual(len(hand), 6)
            self.assertEqual(data['total'], 25)                 # blocks only
            self.assertEqual(data['hand_total'], 6)
            kinds = {e['id']: e['hand'] for e in data['palette'] if e.get('hand')}
            self.assertEqual(kinds['cow'], 'entity')
            self.assertEqual(kinds['log_pile'], 'decor')
            for e in data['palette']:
                if e.get('hand'):
                    self.assertEqual(e['count'], 0)            # never on the materials list
                    self.assertFalse(e['full'])
            lit, _ = read_litematic(os.path.join(d, 'yard.litematic'))
            st, _ = read_structure(os.path.join(d, 'yard.nbt'))
            for blocks in (lit, st):
                self.assertEqual(len(blocks), 25)
                self.assertEqual({v[0] for v in blocks.values()}, {'minecraft:cobblestone'})
            # the files' box is the cobblestone pad; the stand etc. stand on top of it:
            # the paste corner stays, the layer slider reaches them
            self.assertEqual(r['model'].min, (100, 60, -20))
            self.assertEqual(data['max'][1], 60)
            self.assertEqual((data['ylo'], data['yhi']), (60, 61))

    def test_hand_boxes(self):
        w = self.world()
        stand = hand_boxes(w.get(1, 1, 1))
        self.assertEqual(len(stand), 7)                         # plate, 2 legs, chest, 2 arms, helmet
        self.assertAlmostEqual(max(hi[1] for lo, hi, k in stand), 1.82)
        self.assertEqual({k for lo, hi, k in stand}, {'stand', 'all'})
        # facing -x: the arms stick out along z
        arms = [b for b in stand if b[1][1] == 1.36]
        self.assertTrue(all(hi[0] - lo[0] < hi[2] - lo[2] for lo, hi, k in arms))
        self.assertEqual(hand_boxes(w.get(1, 1, 3)), [((0, 0, 0), (1, 1, 1), None)])
        frame = hand_boxes(w.get(0, 1, 4))
        self.assertEqual(len(frame), 1)
        self.assertLessEqual(frame[0][1][2], 1 / 16)          # flat on the -z side
        self.assertEqual(len(hand_boxes(w.get(2, 1, 2))), 6)    # three bottles and necks
        self.assertEqual(len(hand_boxes(w.get(3, 1, 3))), 3)

    def test_nether_portal_hall_armor_stand(self):
        from blockrender.mason import compile_file
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        w = compile_file(os.path.join(here, 'scenes', 'greymantle', 'nether-portal', 'nether_portal.mason.yaml')).world
        with tempfile.TemporaryDirectory() as d:
            r = export(w, os.path.join(d, 'np'), ('litematic', 'nbt', 'html'), quiet=True)
            m = r['model']
            stands = [p for p, n in m.extras.items() if n == 'armor_stand']
            self.assertEqual(len(stands), 1)
            data = _viewer_json(os.path.join(d, 'np_viewer.html'))
            self.assertEqual(_hand_items(data), {stands[0]: 'armor_stand'})
            self.assertEqual(data['total'], len(m.states))
            self.assertEqual(len(data['blocks']) // 4, len(w))  # every world block is drawn
            lit, _ = read_litematic(os.path.join(d, 'np.litematic'))
            st, _ = read_structure(os.path.join(d, 'np.nbt'))
            rel = tuple(stands[0][a] - m.min[a] for a in range(3))
            for blocks in (lit, st):
                self.assertNotIn(rel, blocks)
                self.assertFalse(any('armor_stand' in v[0] for v in blocks.values()))
                self.assertEqual(len(blocks), len(m.states))


class TestRailsAndCarts(unittest.TestCase):
    """Rails export as rail states along their axis; a minecart is an entity
    on a rail: the rail goes in the files, the cart is drawn by hand."""

    def world(self):
        w = World()
        w.put(0, 0, 0, 'stone')
        w.put(0, 1, 0, 'rail', axis='x')
        w.put(1, 1, 0, 'minecart', axis='x')
        w.put(2, 1, 0, 'chest_minecart')
        w.put(3, 1, 0, 'minecart', rail=False)
        w.put(4, 0, 0, 'iron_ore')
        return w

    def test_rail_states(self):
        w = self.world()
        self.assertEqual(state(w, (0, 1, 0)), ('minecraft:rail', {'shape': 'east_west', 'waterlogged': 'false'}))
        self.assertEqual(state(w, (2, 1, 0))[1]['shape'], 'north_south')
        self.assertEqual(state(w, (4, 0, 0)), ('minecraft:iron_ore', {}))
        self.assertIsNone(Mapper(w).state((3, 1, 0)))           # a cart off the rails: the entity alone

    def test_carts_by_hand_rails_in_the_files(self):
        m = Model(self.world())
        self.assertEqual(sorted(m.extras.values()), ['chest_minecart', 'minecart', 'minecart'])
        self.assertEqual(m.libname[(1, 1, 0)], 'rail')
        self.assertEqual(sum(1 for mid, _ in m.states.values() if mid == 'minecraft:rail'), 3)
        self.assertEqual(len(hand_boxes(self.world().get(1, 1, 0))), 9)       # floor, 4 plates, 4 wheels
        self.assertEqual(len(hand_boxes(self.world().get(2, 1, 0))), 10)      # and the chest


def _mirror_boxes(boxes):
    """Boxes mirrored across the cell's east-west middle, as the viewer's Flip draws them."""
    return sorted((round(1 - hi[0], 4), round(lo[1], 4), round(lo[2], 4),
                   round(1 - lo[0], 4), round(hi[1], 4), round(hi[2], 4)) for lo, hi in boxes)


def _boxes(boxes):
    return sorted(tuple(round(v, 4) for v in (*lo, *hi)) for lo, hi in boxes)


class TestViewerFlip(unittest.TestCase):
    """The viewer's Flip toggle: block states mirrored east <-> west (export.mirror_x_props)."""

    def test_props(self):
        m = lambda **p: dict(mirror_x_props(list(p.items())))         # noqa: E731
        self.assertEqual(m(facing='east', half='top', shape='inner_left'),
                         {'facing': 'west', 'half': 'top', 'shape': 'inner_right'})
        self.assertEqual(m(facing='north', shape='outer_right'), {'facing': 'north', 'shape': 'outer_left'})
        self.assertEqual(m(facing='south', hinge='left', open='true')['hinge'], 'right')
        self.assertEqual(m(facing='west', type='left'), {'facing': 'east', 'type': 'right'})
        self.assertEqual(m(north='true', east='true', south='false', west='false'),
                         {'north': 'true', 'east': 'false', 'south': 'false', 'west': 'true'})
        self.assertEqual(m(east='low', west='tall', up='true'), {'east': 'tall', 'west': 'low', 'up': 'true'})
        self.assertEqual(m(shape='ascending_east'), {'shape': 'ascending_west'})
        self.assertEqual(m(shape='north_west'), {'shape': 'north_east'})
        self.assertEqual(m(shape='east_west'), {'shape': 'east_west'})        # a straight rail
        self.assertEqual(m(axis='x'), {'axis': 'x'})
        self.assertEqual(m(facing='up'), {'facing': 'up'})
        self.assertEqual([m(rotation=str(r))['rotation'] for r in (0, 4, 8, 12, 1, 15)],
                         ['0', '12', '8', '4', '15', '1'])
        self.assertEqual(m(facing='+x', wall='-x'), {'facing': '-x', 'wall': '+x'})   # library props (by hand)
        self.assertEqual(list(mirror_x_props([('west', 'true'), ('north', 'x')])),   # a lone side moves
                         [('east', 'true'), ('north', 'x')])

    def test_states_mirror_their_shapes(self):
        # the mirrored state is drawn exactly as the mirror image of the original
        hz = ('north', 'east', 'south', 'west')
        states = []
        for f in hz:
            for half in ('bottom', 'top'):
                for sh in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
                    states.append(('minecraft:oak_stairs', {'facing': f, 'half': half, 'shape': sh}))
            for hinge in ('left', 'right'):
                for op in ('false', 'true'):
                    states.append(('minecraft:oak_door', {'facing': f, 'half': 'lower', 'hinge': hinge, 'open': op}))
            for op in ('false', 'true'):
                states.append(('minecraft:oak_trapdoor', {'facing': f, 'half': 'bottom', 'open': op}))
            for mid in ('minecraft:wall_torch', 'minecraft:white_wall_banner', 'minecraft:ladder',
                        'minecraft:stone_button', 'minecraft:oak_fence_gate', 'minecraft:cocoa'):
                states.append((mid, {'facing': f}))
        for e in ('true', 'false'):
            for wv in ('true', 'false'):
                for mid in ('minecraft:oak_fence', 'minecraft:glass_pane'):
                    states.append((mid, {'north': 'true', 'east': e, 'south': 'false', 'west': wv}))
        states.append(('minecraft:stone_brick_wall', {'up': 'true', 'north': 'none', 'east': 'low',
                                                      'south': 'tall', 'west': 'none'}))
        for mid, p in states:
            props = tuple(p.items())
            self.assertEqual(_boxes(state_boxes(mid, tuple(mirror_x_props(props)))),
                             _mirror_boxes(state_boxes(mid, props)), (mid, p))

    def test_matches_a_mirrored_world(self):
        # the same states as the build mirrored in the library and mapped afresh
        w = World()
        w.put(0, 0, 0, 'stone_brick_stairs', facing='-z')      # inner and outer stair corners
        w.put(1, 0, 0, 'stone_brick_stairs', facing='-z')
        w.put(0, 0, 1, 'stone_brick_stairs', facing='-x')
        w.put(4, 0, 0, 'stone_brick_stairs', facing='+z')
        w.put(4, 0, 1, 'stone_brick_stairs', facing='+x')
        w.door(7, 0, 0, 'dark_oak_door', facing='-z', hinge='left')
        w.door(9, 0, 0, 'dark_oak_door', facing='+x', hinge='right', open=True)
        w.put(11, 0, 0, 'oak_fence')
        w.put(12, 0, 0, 'oak_fence')
        w.put(11, 0, 1, 'oak_fence')
        w.put(14, 0, 0, 'glass_pane')
        w.put(15, 0, 0, 'glass_pane')
        w.put(14, 0, 2, 'stone_brick_wall')
        w.put(15, 0, 2, 'stone_brick_wall')
        w.put(17, 0, 0, 'chest', facing='+x')
        w.put(18, 0, 0, 'spruce_trapdoor', facing='-x', half='top')
        w.put(19, 0, 0, 'wall_torch', wall='-x')
        w.put(20, 0, 0, 'white_banner', wall='+x')
        m0, m1 = Model(w), Model(w, Placement(mirror_x=True))
        p = Placement(mirror_x=True).pos
        for q, (mid, props) in m0.states.items():
            self.assertEqual(dict(mirror_x_props(props)), dict(m1.states[p(*q)][1]), (q, mid, props))

    def test_viewer_has_the_toggle(self):
        w = World()
        w.put(0, 0, 0, 'oak_stairs', facing='+x')
        w.put(1, 0, 0, 'armor_stand', facing='+x')
        data = _viewer_data(Model(w), 't', '')
        stair = next(e for e in data['palette'] if e['id'] == 'minecraft:oak_stairs')
        self.assertIn('facing=east', stair['props'])
        self.assertIn('facing=west', stair['mprops'])
        stand = next(e for e in data['palette'] if e.get('hand'))
        self.assertEqual(stand['mprops'], 'facing=-x')
        tpl = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'blockrender', 'viewer.html')
        with open(tpl, encoding='utf-8') as f:
            html = f.read()
        self.assertIn('<button id="flip" aria-pressed="false"', html)
        self.assertIn('function mirrorData(d)', html)
        self.assertIn('window.viewer.flip = setFlip;', html)
