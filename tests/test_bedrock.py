"""Tests for the Bedrock export: Java -> Bedrock block states (bedrock.py) and
the .mcstructure / .mcpack files (export.py).

    python -m unittest discover -s tests
"""
import json
import os
import sys
import tempfile
import unittest
import uuid
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blockrender import World                                         # noqa: E402
from blockrender import nbt                                           # noqa: E402
from blockrender import bedrock as BR                                 # noqa: E402
from blockrender.export import (Model, Placement, export, info, read_mcstructure,  # noqa: E402
                                structure_tiles, BEDROCK_MAX, export_formats, DEFAULT_FORMATS)
from blockrender.palette import PALETTE                               # noqa: E402
from blockrender.states import Mapper, ENTITIES, NOT_VANILLA          # noqa: E402

H4 = ('+x', '-x', '+z', '-z')


def conv(mid, **props):
    c = BR.convert('minecraft:' + mid, {k: str(v) for k, v in props.items()})
    return c.name, c.states


def lib(name, **props):
    """Bedrock (name, states) of one library block placed alone."""
    w = World()
    w.put(0, 0, 0, name, **props)
    mid, p = Mapper(w).state((0, 0, 0))
    c = BR.convert(mid, p)
    return c.name, c.states


def variants(name):
    """Library properties worth trying for a palette block of its shape."""
    s = PALETTE[name].shape
    out = [{}] + [{'facing': f} for f in H4]
    if s == 'stairs':
        out += [{'facing': f, 'half': 'top'} for f in H4]
    elif s == 'slab':
        out += [{'type': 'top'}, {'type': 'double'}]
    elif s == 'door':
        out += [{'facing': f, 'half': h, 'hinge': g, 'open': o} for f in H4 for h in ('lower', 'upper')
                for g in ('left', 'right') for o in (False, True)]
    elif s == 'trapdoor':
        out += [{'facing': f, 'half': h, 'open': o, 'waterlogged': True} for f in H4
                for h in ('bottom', 'top') for o in (False, True)]
    elif s in ('torch', 'banner', 'ladder'):
        out += [{'wall': f} for f in H4]
    elif s == 'lever':
        out += [{'wall': f, 'on': o} for f in H4 + ('+y', '-y') for o in (False, True)]
    elif s == 'lantern':
        out += [{'hanging': True}]
    elif s == 'bed':
        out += [{'facing': f, 'part': 'head'} for f in H4]
    elif s == 'candle':
        out += [{'count': n} for n in (2, 3, 4)] + [{'lit': False}]
    elif s == 'hopper':
        out += [{'facing': 'down'}]
    elif s == 'cauldron':
        out += [{'level': 3, 'fill': f} for f in ('water', 'lava', 'potion')]
    elif s == 'pot':
        out += [{'plant': p} for p in ('poppy', 'dandelion', 'fern', 'cactus', 'oak_sapling')]
    elif s in ('anvil', 'grindstone', 'stonecutter', 'bell', 'portal'):
        out += [{'axis': 'x'}, {'axis': 'z'}]
    elif s == 'cross':
        out += [{'half': 'upper'}]
    elif s == 'full':
        out += [{'axis': a} for a in ('x', 'y', 'z')]
    return out


class TestMapping(unittest.TestCase):
    def test_every_palette_block_has_a_bedrock_block(self):
        """Every block state the library can export has a Bedrock block (only the
        named substitutes stand in), so a new palette block cannot silently miss."""
        missing = {}
        for name in sorted(PALETTE):
            if name in ENTITIES or name in NOT_VANILLA:
                continue
            for v in variants(name):
                w = World()
                w.put(0, 0, 0, name, **v)
                st = Mapper(w).state((0, 0, 0))
                if st is None:
                    continue
                c = BR.convert(*st)
                if c.issue and st[0] not in BR.SUBSTITUTES:
                    missing.setdefault(name, c.issue)
        self.assertEqual(missing, {}, 'add the block to the table or to bedrock.SUBSTITUTES')

    def test_poplar_is_its_own_block(self):
        """Poplar (Java 26.3, Bedrock 26.50): the log keeps its axis, each leaf colour
        is its own Bedrock block (persistent once pasted), the sapling is real; none
        is substituted."""
        for axis in ('x', 'y', 'z'):
            w = World()
            w.put(0, 0, 0, 'poplar_log', axis=axis)
            st = Mapper(w).state((0, 0, 0))
            self.assertEqual(st, ('minecraft:poplar_log', {'axis': axis}))
            c = BR.convert(*st)
            self.assertEqual((c.name, c.states, c.issue), ('minecraft:poplar_log', {'pillar_axis': axis}, None))
        for colour in ('red', 'orange', 'yellow'):
            w = World()
            w.put(0, 0, 0, f'poplar_leaves_{colour}')
            st = Mapper(w).state((0, 0, 0))
            self.assertEqual(st[0], f'minecraft:{colour}_poplar_leaves')
            c = BR.convert(*st)
            self.assertEqual(c.name, f'minecraft:{colour}_poplar_leaves')
            self.assertEqual(c.states['persistent_bit'], True)
            self.assertIsNone(c.issue)
        c = BR.convert('minecraft:poplar_sapling', {'stage': '0'})
        self.assertEqual((c.name, c.issue), ('minecraft:poplar_sapling', None))
        for name in ('stripped_poplar_log', 'poplar_wood', 'poplar_planks', 'poplar_stairs', 'poplar_door'):
            self.assertEqual(BR.convert('minecraft:' + name).name, 'minecraft:' + name)
        self.assertFalse([k for k in BR.SUBSTITUTES if 'poplar' in k])

    def test_substitutes_are_real_bedrock_blocks(self):
        blocks = BR.table()['blocks']
        for java, sub in BR.SUBSTITUTES.items():
            self.assertNotIn(java, blocks)
            self.assertIn(sub, blocks)
        for _, sub in BR.FAMILY_FALLBACKS:
            self.assertIn(sub, blocks)

    def test_table_source_is_pinned(self):
        t = BR.table()
        self.assertEqual(t['source'], 'PrismarineJS minecraft-data')
        self.assertEqual(len(t['commit']), 40)
        self.assertEqual(t['files']['blocksJ2B'], 'data/bedrock/1.26.30/blocksJ2B.json')
        self.assertEqual(t['files']['blockStates'], 'data/bedrock/1.26.70/blockStates.json')
        self.assertEqual(BR.block_version(), 18168865)          # 1.21.60.33

    def test_stairs(self):
        # weirdo_direction: east 0, west 1, south 2, north 3; corner kept (Bedrock 1.26.40+)
        for f, d in (('+x', 0), ('-x', 1), ('+z', 2), ('-z', 3)):
            self.assertEqual(lib('stone_brick_stairs', facing=f),
                             ('minecraft:stone_brick_stairs',
                              {'minecraft:corner': 'none', 'upside_down_bit': False,
                               'weirdo_direction': d}))
        self.assertTrue(lib('oak_stairs', facing='+x', half='top')[1]['upside_down_bit'])
        self.assertEqual(conv('oak_stairs', facing='north', half='bottom', shape='outer_left')[1]
                         ['minecraft:corner'], 'outer_left')

    def test_slabs(self):
        self.assertEqual(lib('stone_brick_slab'),
                         ('minecraft:stone_brick_slab', {'minecraft:vertical_half': 'bottom'}))
        self.assertEqual(lib('stone_brick_slab', type='top')[1], {'minecraft:vertical_half': 'top'})
        self.assertEqual(lib('stone_brick_slab', type='double')[0], 'minecraft:stone_brick_double_slab')

    def test_walls(self):
        name, st = conv('stone_brick_wall', north='none', east='low', south='tall', west='none', up='true')
        self.assertEqual(name, 'minecraft:stone_brick_wall')
        self.assertEqual(st, {'wall_connection_type_east': 'short', 'wall_connection_type_north': 'none',
                              'wall_connection_type_south': 'tall', 'wall_connection_type_west': 'none',
                              'wall_post_bit': True})

    def test_fences_and_panes_keep_connections(self):
        self.assertEqual(conv('spruce_fence', east='true', north='false', south='true', west='false'),
                         ('minecraft:spruce_fence', {
                             'minecraft:connection_east': True, 'minecraft:connection_north': False,
                             'minecraft:connection_south': True, 'minecraft:connection_west': False}))
        self.assertEqual(conv('glass_pane', north='true')[1]['minecraft:connection_north'], True)

    def test_doors(self):
        # Java oak_door facing=east -> Bedrock wooden_door cardinal_direction south
        name, st = conv('oak_door', facing='east', half='upper', hinge='right', open='true')
        self.assertEqual(name, 'minecraft:wooden_door')
        self.assertEqual(st, {'door_hinge_bit': True, 'minecraft:cardinal_direction': 'south',
                              'open_bit': True, 'upper_block_bit': True})
        self.assertEqual(conv('spruce_door', facing='north')[1]['minecraft:cardinal_direction'], 'east')
        self.assertEqual(conv('iron_door')[0], 'minecraft:iron_door')

    def test_trapdoors(self):
        # direction: east 0, west 1, south 2, north 3
        self.assertEqual(conv('spruce_trapdoor', facing='north', half='top', open='true'),
                         ('minecraft:spruce_trapdoor',
                          {'direction': 3, 'open_bit': True, 'upside_down_bit': True}))
        self.assertEqual(conv('oak_trapdoor', facing='east')[1]['direction'], 0)

    def test_torches_and_lanterns(self):
        self.assertEqual(conv('torch'), ('minecraft:torch', {'torch_facing_direction': 'top'}))
        # Java wall_torch facing = away from the wall; Bedrock names the other side
        self.assertEqual(conv('wall_torch', facing='east'),
                         ('minecraft:torch', {'torch_facing_direction': 'west'}))
        self.assertEqual(conv('soul_wall_torch', facing='north')[0], 'minecraft:soul_torch')
        self.assertEqual(lib('lantern', hanging=True), ('minecraft:lantern', {'hanging': True}))

    def test_logs(self):
        self.assertEqual(lib('spruce_log', axis='x'), ('minecraft:spruce_log', {'pillar_axis': 'x'}))
        self.assertEqual(conv('chain', axis='z'), ('minecraft:iron_chain', {'pillar_axis': 'z'}))

    def test_beds(self):
        self.assertEqual(conv('red_bed', facing='east', part='head'),
                         ('minecraft:bed', {'direction': 3, 'head_piece_bit': True, 'occupied_bit': False}))
        self.assertEqual(conv('white_bed', facing='south')[1]['direction'], 0)

    def test_containers_and_furnaces(self):
        self.assertEqual(conv('chest', facing='west'),
                         ('minecraft:chest', {'minecraft:cardinal_direction': 'west'}))
        self.assertEqual(conv('furnace', facing='south', lit='true'),
                         ('minecraft:lit_furnace', {'minecraft:cardinal_direction': 'south'}))
        # facing_direction: down 0, up 1, north 2, south 3, west 4, east 5
        self.assertEqual(conv('barrel', facing='east')[1]['facing_direction'], 5)
        self.assertEqual(conv('barrel', facing='up')[1]['facing_direction'], 1)
        self.assertEqual(conv('hopper', facing='down')[1]['facing_direction'], 0)
        self.assertEqual(conv('ladder', facing='south'), ('minecraft:ladder', {'facing_direction': 3}))

    def test_buttons_and_levers(self):
        # face + facing make one Bedrock state: stored state by state
        self.assertEqual(conv('stone_button', face='wall', facing='west'),
                         ('minecraft:stone_button', {'button_pressed_bit': False, 'facing_direction': 4}))
        self.assertEqual(conv('oak_button', face='floor', facing='north')[1]['facing_direction'], 1)
        self.assertEqual(conv('lever', face='wall', facing='north', powered='false'),
                         ('minecraft:lever', {'lever_direction': 'north', 'open_bit': False}))
        self.assertEqual(lib('lever', wall='-y')[1]['lever_direction'], 'up_north_south')

    def test_colours_and_plants(self):
        self.assertEqual(conv('white_wool'), ('minecraft:white_wool', {}))
        self.assertEqual(conv('red_concrete'), ('minecraft:red_concrete', {}))
        self.assertEqual(conv('cyan_terracotta'), ('minecraft:cyan_terracotta', {}))
        self.assertEqual(conv('yellow_carpet'), ('minecraft:yellow_carpet', {}))
        self.assertEqual(conv('short_grass'), ('minecraft:short_grass', {}))
        self.assertEqual(conv('grass_block', snowy='false'), ('minecraft:grass_block', {}))
        self.assertEqual(conv('oak_leaves', persistent='true')[1]['persistent_bit'], True)
        self.assertEqual(conv('white_candle', candles='3', lit='true'),
                         ('minecraft:white_candle', {'candles': 2, 'lit': True}))
        self.assertEqual(conv('campfire', facing='east', lit='true'),
                         ('minecraft:campfire', {'extinguished': False,
                                                 'minecraft:cardinal_direction': 'east'}))

    def test_leaves_never_decay(self):
        for name in sorted(PALETTE):
            if '_leaves' not in name:
                continue
            w = World()
            w.put(0, 0, 0, name)
            mid, p = Mapper(w).state((0, 0, 0))
            self.assertEqual(p.get('persistent'), 'true', name)          # Java files too
            c = BR.convert(mid, p)
            self.assertIs(c.states.get('persistent_bit'), True, name)    # Bedrock
        self.assertIs(conv('oak_leaves')[1]['persistent_bit'], True)    # given without a state
        self.assertIs(conv('azalea_leaves', persistent='false')[1]['persistent_bit'], True)

    def test_liquids(self):
        self.assertEqual(conv('water', level='0'), ('minecraft:water', {'liquid_depth': 0}))
        self.assertEqual(conv('lava', level='0'), ('minecraft:lava', {'liquid_depth': 0}))
        c = BR.convert('minecraft:oak_trapdoor', {'waterlogged': 'true'})
        self.assertTrue(c.waterlogged)
        self.assertFalse(BR.convert('minecraft:oak_trapdoor', {'waterlogged': 'false'}).waterlogged)

    def test_unknown_blocks_fall_back(self):
        c = BR.convert('minecraft:moonstone_stairs', {'facing': 'east', 'half': 'top'})
        self.assertEqual(c.name, 'minecraft:stone_brick_stairs')
        self.assertEqual(c.states['weirdo_direction'], 0)
        self.assertIn('no Bedrock block', c.issue)
        self.assertEqual(BR.convert('minecraft:not_a_block').name, 'minecraft:stone')
        c = BR.convert('minecraft:red_terracotta_stairs', {'facing': 'east'})
        self.assertEqual(c.name, 'minecraft:granite_stairs')
        self.assertIn('not in Bedrock', c.issue)

    def test_block_entities(self):
        be = BR.block_entity('minecraft:red_bed', (), (1, 2, 3))
        self.assertEqual((be['id'], be['color'].v, be['x'].v), ('Bed', 14, 1))
        be = BR.block_entity('minecraft:white_wall_banner', (), (0, 0, 0))
        self.assertEqual((be['id'], be['Base'].v), ('Banner', 15))      # banners: black 0 .. white 15
        be = BR.block_entity('minecraft:potted_poppy', (), (0, 0, 0))
        self.assertEqual(be['id'], 'FlowerPot')
        self.assertEqual(be['PlantBlock']['name'], 'minecraft:poppy')
        self.assertIsNone(BR.block_entity('minecraft:stone', (), (0, 0, 0)))


class TestMcstructure(unittest.TestCase):
    def export(self, w, d, **kw):
        return export(w, os.path.join(d, 'hut'), ('mcstructure',), quiet=True, **kw)

    def test_header_and_round_trip(self):
        w = World()
        w.fill(0, 0, 0, 4, 0, 3, 'cobblestone')
        w.hollow(0, 1, 0, 4, 3, 3, 'stone_bricks')
        w.clear(2, 1, 0, 2, 2, 0)
        w.door(2, 1, 0, 'dark_oak_door', facing='-z')
        w.put(1, 2, -1, 'torch', wall='+z')
        w.put(2, 4, 1, 'stone_brick_stairs', facing='+z')
        off = (2600, 92, -230)
        with tempfile.TemporaryDirectory() as d:
            r = self.export(w, d, placement=Placement(offset=off))
            m = r['model']
            path = os.path.join(d, 'hut.mcstructure')
            self.assertEqual(r['bedrock_tiles'], [(path, m.min, m.size)])
            with open(path, 'rb') as f:
                raw = f.read()
            self.assertEqual(raw[:3], b'\x0a\x00\x00')       # uncompressed, unnamed compound root
            blocks, root = read_mcstructure(path)
            self.assertEqual(list(root), ['format_version', 'size', 'structure', 'structure_world_origin'])
            self.assertEqual(root['format_version'], 1)
            self.assertEqual(list(root['size']), [5, 5, 5])
            self.assertEqual(root['size'].tag_type, nbt.INT)
            self.assertEqual(list(root['structure_world_origin']), list(m.min))
            st = root['structure']
            self.assertEqual(st['entities'].tag_type, nbt.COMPOUND)
            self.assertEqual(len(st['block_indices']), 2)
            self.assertEqual([len(layer) for layer in st['block_indices']], [125, 125])
            pal = st['palette']['default']['block_palette']
            self.assertEqual(pal[0]['name'], 'minecraft:air')
            self.assertTrue(all(e['version'] == 18168865 for e in pal))
            want = {}
            for p, (mid, props) in m.states.items():
                c = BR.convert(mid, props)
                want[tuple(p[a] - m.min[a] for a in range(3))] = (
                    c.name, tuple(sorted((k, int(v) if isinstance(v, bool) else v)
                                         for k, v in c.states.items())))
            self.assertEqual(blocks, want)
            self.assertIn(f'{len(m.states)} blocks', info(path))

    def test_index_order(self):
        """index = (x * size_y + y) * size_z + z: x slowest, z fastest."""
        w = World()
        w.put(0, 0, 0, 'stone')
        w.put(2, 3, 4, 'stone')              # the far corner: size 3 x 4 x 5
        w.put(1, 2, 3, 'gold_block')
        with tempfile.TemporaryDirectory() as d:
            self.export(w, d)
            _, root = read_mcstructure(os.path.join(d, 'hut.mcstructure'))
        st = root['structure']
        names = [e['name'] for e in st['palette']['default']['block_palette']]
        layer = list(st['block_indices'][0])
        self.assertEqual(len(layer), 60)
        self.assertEqual(names[layer[(1 * 4 + 2) * 5 + 3]], 'minecraft:gold_block')
        self.assertEqual(names[layer[59]], 'minecraft:stone')
        self.assertEqual(sum(1 for v in layer if names[v] == 'minecraft:air'), 57)

    def test_waterlogged_second_layer(self):
        w = World()
        w.put(0, 0, 0, 'stone')
        w.put(1, 0, 0, 'spruce_trapdoor', facing='-z', waterlogged=True)
        with tempfile.TemporaryDirectory() as d:
            self.export(w, d)
            _, root = read_mcstructure(os.path.join(d, 'hut.mcstructure'))
        st = root['structure']
        pal = st['palette']['default']['block_palette']
        l0, l1 = (list(x) for x in st['block_indices'])
        self.assertEqual(pal[l0[1]]['name'], 'minecraft:spruce_trapdoor')
        self.assertEqual(l1[0], -1)
        self.assertEqual((pal[l1[1]]['name'], pal[l1[1]]['states']),
                         ('minecraft:water', {'liquid_depth': 0}))

    def test_no_air_leaves_void(self):
        w = World()
        w.put(0, 0, 0, 'stone')
        w.put(2, 0, 0, 'stone')
        with tempfile.TemporaryDirectory() as d:
            self.export(w, d, include_air=False)
            _, root = read_mcstructure(os.path.join(d, 'hut.mcstructure'))
        st = root['structure']
        self.assertEqual(list(st['block_indices'][0])[1], -1)
        # air stays palette entry 0 (Structura reads entry 0 as air when none is listed)
        self.assertEqual(st['palette']['default']['block_palette'][0]['name'], 'minecraft:air')

    def test_block_position_data(self):
        w = World()
        w.put(0, 0, 0, 'bed', facing='+z')
        w.put(0, 0, 1, 'bed', facing='+z', part='head')
        with tempfile.TemporaryDirectory() as d:
            self.export(w, d, placement=Placement(offset=(10, 64, 20)))
            _, root = read_mcstructure(os.path.join(d, 'hut.mcstructure'))
        bpd = root['structure']['palette']['default']['block_position_data']
        self.assertEqual(sorted(bpd), ['0', '1'])
        be = bpd['1']['block_entity_data']
        self.assertEqual((be['id'], be['color'], be['x'], be['y'], be['z']), ('Bed', 14, 10, 64, 21))

    def test_tiles(self):
        w = World()
        w.fill(0, 0, 0, 69, 0, 0, 'stone')
        w.put(0, 399, 0, 'stone')
        m = Model(w)
        tiles = structure_tiles(m, BEDROCK_MAX)
        self.assertEqual(sorted((t[1][0], t[1][1], t[2][0], t[2][1]) for t in tiles),
                         [(0, 0, 64, 384), (0, 384, 64, 16), (64, 0, 6, 384), (64, 384, 6, 16)])
        with tempfile.TemporaryDirectory() as d:
            r = self.export(w, d)
            self.assertEqual(sorted(os.path.basename(t[0]) for t in r['bedrock_tiles']),
                             ['hut_tile_0_0_0.mcstructure', 'hut_tile_0_1_0.mcstructure',
                              'hut_tile_1_0_0.mcstructure', 'hut_tile_1_1_0.mcstructure'])
            total = sum(len(read_mcstructure(t[0])[0]) for t in r['bedrock_tiles'])
            self.assertEqual(total, len(w))

    def test_lower_case_names_and_mcpack(self):
        w = World()
        w.put(0, 0, 0, 'stone')
        with tempfile.TemporaryDirectory() as d:
            r = export(w, os.path.join(d, 'Big-Hall'), ('mcpack',), quiet=True)
            names = sorted(os.path.basename(f) for f in r['files'])
            self.assertEqual(names, ['Big-Hall_placement.txt', 'big_hall.mcstructure',
                                     'big_hall_bedrock.mcpack'])
            pack = os.path.join(d, 'big_hall_bedrock.mcpack')
            with zipfile.ZipFile(pack) as z:
                self.assertEqual(z.namelist(), ['manifest.json', 'pack_icon.png', 'structures/',
                                                'structures/blockrender/',
                                                'structures/blockrender/big_hall.mcstructure'])
                self.assertTrue(z.getinfo('structures/').is_dir())
                self.assertEqual(z.read('pack_icon.png')[:8], b'\x89PNG\r\n\x1a\n')
                man = json.loads(z.read('manifest.json'))
            self.assertEqual(man['format_version'], 2)
            head, mod = man['header'], man['modules'][0]
            self.assertEqual(head['name'], 'Big Hall structure')
            self.assertEqual(head['min_engine_version'], [1, 20, 0])
            self.assertEqual(mod['type'], 'data')
            for u in (head['uuid'], mod['uuid']):
                self.assertEqual(uuid.UUID(u).version, 4)
                self.assertIn(u[19], '89ab')
            self.assertNotEqual(head['uuid'], mod['uuid'])
            self.assertEqual(head['version'][:2], [1, 0])
            self.assertTrue(1 <= head['version'][2] <= 999)
            self.assertEqual(mod['version'], head['version'])
            with open(pack, 'rb') as f:
                first = f.read()
            export(w, os.path.join(d, 'Big-Hall'), ('mcpack',), quiet=True)
            with open(pack, 'rb') as f:
                self.assertEqual(f.read(), first)                 # reproducible
            w.put(1, 0, 0, 'stone')                               # a changed build: same pack, new version
            export(w, os.path.join(d, 'Big-Hall'), ('mcpack',), quiet=True)
            with zipfile.ZipFile(pack) as z:
                man2 = json.loads(z.read('manifest.json'))
            self.assertEqual(man2['header']['uuid'], head['uuid'])
            self.assertNotEqual(man2['header']['version'], head['version'])
            with open(os.path.join(d, 'Big-Hall_placement.txt')) as f:
                note = f.read()
            self.assertIn('/structure load blockrender:big_hall 0 0 0', note)
            self.assertIn('Structura', note)

    def test_placement_note_lists_substitutes(self):
        w = World()
        w.put(0, 0, 0, 'red_terracotta', shape='stairs')     # Java's id, which Bedrock lacks
        with tempfile.TemporaryDirectory() as d:
            r = self.export(w, d)
            self.assertEqual(r['bedrock_issues'],
                             {'minecraft:red_terracotta_stairs: not in Bedrock, placed as minecraft:granite_stairs': 1})
            with open(os.path.join(d, 'hut_placement.txt')) as f:
                self.assertIn('placed as minecraft:granite_stairs (x1)', f.read())


class TestBedrockByDefault(unittest.TestCase):
    def test_export_formats(self):
        self.assertEqual(export_formats(('litematic', 'html')),
                         ('litematic', 'html', 'mcstructure', 'mcpack'))
        self.assertEqual(export_formats(('nbt',)), ('nbt', 'mcstructure', 'mcpack'))
        self.assertEqual(export_formats(('html', 'obj')), ('html', 'obj'))       # no Java schematic
        self.assertEqual(export_formats(('litematic',), bedrock=False), ('litematic',))
        self.assertEqual(export_formats(('html',), bedrock=True), ('html', 'mcstructure', 'mcpack'))
        self.assertEqual(export_formats(('mcstructure', 'nbt')), ('mcstructure', 'nbt', 'mcpack'))
        self.assertIn('mcpack', DEFAULT_FORMATS)

    def test_java_exports_bring_the_bedrock_pair(self):
        w = World()
        w.put(0, 0, 0, 'stone')
        with tempfile.TemporaryDirectory() as d:
            names = lambda r: sorted(os.path.basename(f) for f in r['files'])
            self.assertEqual(names(export(w, os.path.join(d, 'a'), quiet=True)),
                             ['a.litematic', 'a.mcstructure', 'a.nbt', 'a_bedrock.mcpack',
                              'a_placement.txt', 'a_viewer.html'])
            self.assertEqual(names(export(w, os.path.join(d, 'b'), ('litematic',), quiet=True)),
                             ['b.litematic', 'b.mcstructure', 'b_bedrock.mcpack', 'b_placement.txt'])
            self.assertEqual(names(export(w, os.path.join(d, 'c'), ('litematic',), quiet=True,
                                          bedrock=False)),
                             ['c.litematic', 'c_placement.txt'])

    def test_mason_sidecar_opt_out(self):
        from blockrender.mason import cli
        from blockrender.mason.load import Settings
        s = Settings('x.mason', 'x', 'X')
        self.assertEqual(cli.formats(s), ('litematic', 'nbt', 'mcstructure', 'mcpack', 'html'))
        s = Settings('x.mason', 'x', 'X', exports=['litematic', 'html'])
        self.assertEqual(cli.formats(s), ('litematic', 'html', 'mcstructure', 'mcpack'))
        s = Settings('x.mason', 'x', 'X', exports=['litematic', 'html'], bedrock=False)
        self.assertEqual(cli.formats(s), ('litematic', 'html'))
        self.assertEqual(cli.formats(Settings('x.mason', 'x', 'X', exports=False)), ())


if __name__ == '__main__':
    unittest.main()
