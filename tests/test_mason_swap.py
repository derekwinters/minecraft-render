"""Tests for Mason's `swap:` (blockrender/mason/swap.py): in a house file,
in a theme file, a theme built on another, the YAML form, `to-yaml`, and
`python -m blockrender.mason render --swap`.

    python -m pytest -q tests/test_mason_swap.py
"""
import io
import os
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.__main__ import main as mason_main              # noqa: E402
from blockrender.mason.swap import family                              # noqa: E402
from blockrender.mason.yaml_form import to_yaml                        # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
HOUSE = 'box: 7 wide, 5 deep, 4 tall\ndoor: front\nroof: gable\n'
NO_DOOR = 'box: 7 wide, 5 deep, 4 tall\nroof: gable\n'   # the palette has no birch or cherry doors


def names(b):
    return Counter(blk.name for blk in b.world.blocks.values())


def blocks(b):
    return sorted((k, v.name, sorted(v.props.items())) for k, v in b.world.items())


def compile_with(themes, text, name='house.mason'):
    """Compile `text` beside theme files ({name: text})."""
    with tempfile.TemporaryDirectory() as d:
        for theme, body in themes.items():
            with open(os.path.join(d, f'{theme}.theme'), 'w') as f:
                f.write(body)
        with open(os.path.join(d, name), 'w') as f:
            f.write(text)
        return compile_file(os.path.join(d, name))


class Family(unittest.TestCase):
    def test_a_wood_takes_its_stairs_slabs_and_door(self):
        f = family('oak_planks')
        self.assertEqual((f['stairs'], f['slab'], f['door'], f['fence'], f['fence_gate'], f['trapdoor']),
                         ('oak_stairs', 'oak_slab', 'oak_door', 'oak_fence', 'oak_fence_gate', 'oak_trapdoor'))

    def test_bricks_and_a_block(self):
        f = family('stone_bricks')
        self.assertEqual((f['stairs'], f['slab'], f['wall'], f['cracked']),
                         ('stone_brick_stairs', 'stone_brick_slab', 'stone_brick_wall', 'cracked_stone_bricks'))
        self.assertEqual(family('calcite'), {})
        self.assertEqual(family('oak_stairs'), {})    # a kind of a block has no kinds


class HouseSwap(unittest.TestCase):
    def test_roof_stairs_slabs_and_door_follow_the_block(self):
        plain = names(compile_text(HOUSE))
        b = compile_text(HOUSE + 'swap: oak with spruce\n')
        got = names(b)
        for kind in ('planks', 'stairs', 'slab', 'door'):
            self.assertEqual(got[f'spruce_{kind}'], plain[f'oak_{kind}'], kind)
            self.assertNotIn(f'oak_{kind}', got)
        self.assertEqual(b.roof.block, 'oak_stairs')   # the parts as read; only the blocks change

    def test_the_props_stay(self):
        a, b = compile_text(HOUSE), compile_text(HOUSE + 'swap: oak with spruce\n')
        self.assertEqual([(k, v.props) for k, v in blocks_of(a)], [(k, v.props) for k, v in blocks_of(b)])

    def test_several_swaps_are_not_chained(self):
        got = names(compile_text(HOUSE + 'swap: oak with spruce, stone bricks with oak\n'))
        self.assertIn('oak_planks', got)               # the walls, not swapped on to spruce
        self.assertIn('spruce_stairs', got)
        self.assertNotIn('stone_bricks', got)

    def test_plural_and_quartz(self):
        got = names(compile_text(HOUSE + 'swaps: stone bricks with quartz\n'))
        self.assertIn('quartz_block', got)
        self.assertNotIn('stone_bricks', got)

    def test_a_named_kind_wins_over_the_family(self):
        got = names(compile_text(NO_DOOR + 'swap: oak with cherry, oak slab with spruce slab\n'))
        self.assertIn('cherry_stairs', got)
        self.assertIn('spruce_slab', got)

    def test_weathering_weathers_the_new_block(self):
        text = 'box: 9 wide, 6 deep, 4 tall\nwalls: stone bricks, weathered\n'
        old = compile_text(text)
        new = compile_text(text + 'swap: stone bricks with deepslate bricks\n')
        kinds = {'stone_bricks': 'deepslate_bricks', 'cracked_stone_bricks': 'cracked_deepslate_bricks',
                 'mossy_stone_bricks': 'deepslate_bricks'}   # deepslate bricks have no mossy kind
        for pos, blk in old.world.items():
            self.assertEqual(new.world.get(*pos).name, kinds.get(blk.name, blk.name), pos)
        self.assertIn('cracked_deepslate_bricks', names(new))

    def test_weathering_a_block_with_kinds_where_the_old_had_none(self):
        text = 'box: 9 wide, 6 deep, 4 tall\nwalls: deepslate bricks, weathered\n'   # cracked, never mossy
        from blockrender.mason.walls import _weather
        old, new = compile_text(text), compile_text(text + 'swap: deepslate bricks with stone bricks\n')
        self.assertNotIn('mossy_deepslate_bricks', names(old))
        self.assertIn('mossy_stone_bricks', names(new))  # weathered as if built of stone bricks
        for pos, blk in old.world.items():
            if blk.name == 'cracked_deepslate_bricks':
                self.assertEqual(new.world.get(*pos).name, _weather('stone_bricks', *pos))

    def test_panes_follow_their_glass(self):
        got = names(compile_text(HOUSE + 'windows: 2 per wall, glass panes\nswap: glass with purple stained glass\n'))
        self.assertIn('purple_stained_glass_pane', got)
        self.assertNotIn('glass_pane', got)

    def test_weathered_walls_lose_their_cracks_on_a_block_without(self):
        text = 'box: 9 wide, 6 deep, 4 tall\nwalls: stone bricks, weathered\n'
        self.assertIn('cracked_stone_bricks', names(compile_text(text)))
        got = names(compile_text(text + 'swap: stone bricks with quartz\n'))
        self.assertFalse({'stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'} & set(got))

    def test_house_swap_changes_a_block_the_theme_gave(self):
        b = compile_text('theme: timber\n' + HOUSE + 'swap: calcite with white concrete\n')
        self.assertIn('white_concrete', names(b))
        self.assertNotIn('calcite', names(b))


def blocks_of(b):
    return sorted(b.world.items())


class ThemeSwap(unittest.TestCase):
    def test_a_theme_swap_changes_the_themes_blocks_and_their_labels(self):
        b = compile_with({'sea': 'theme: timber\nswap: spruce with dark oak, calcite with white concrete\n'},
                         'theme: sea\n' + HOUSE)
        got = names(b)
        self.assertIn('dark_oak_stairs', got)
        self.assertIn('dark_oak_slab', got)
        self.assertIn('dark_oak_door', got)
        self.assertNotIn('spruce_stairs', got)
        self.assertEqual(b.box.walls, 'white_concrete')
        self.assertEqual(b.themed['walls'], 'white concrete, stone bricks at the foot')
        self.assertEqual(b.themed['roof'], 'dark oak')

    def test_a_theme_swap_leaves_the_houses_own_blocks(self):
        b = compile_with({'sea': 'theme: timber\nswap: spruce with dark oak\n'},
                         'theme: sea\nbox: 7 wide, 5 deep, 4 tall\nroof: gable, spruce\n')
        self.assertIn('spruce_stairs', names(b))
        self.assertNotIn('dark_oak_stairs', names(b))

    def test_the_house_swaps_after_the_theme(self):
        b = compile_with({'sea': 'theme: timber\nswap: spruce with dark oak\n'},
                         'theme: sea\n' + NO_DOOR + 'swap: dark oak with mangrove\n')
        self.assertIn('mangrove_slab', names(b))
        self.assertNotIn('dark_oak_slab', names(b))

    def test_a_later_swap_of_the_same_block_wins(self):
        b = compile_with({'sea': 'theme: timber\nswap: spruce with dark oak\n'},
                         'theme: sea\n' + NO_DOOR + 'swap: spruce with mangrove\n')
        self.assertIn('mangrove_stairs', names(b))
        self.assertNotIn('dark_oak_stairs', names(b))
        themes = {'sea': 'theme: timber\nswap: spruce with dark oak\n',
                  'cove': 'theme: sea\nswap: spruce with mangrove\n'}
        b = compile_with(themes, 'theme: cove\n' + NO_DOOR)
        self.assertIn('mangrove_stairs', names(b))      # the theme built on sea wins over sea
        self.assertNotIn('dark_oak_stairs', names(b))

    def test_a_theme_built_on_another(self):
        themes = {'sea': 'theme: timber\nwalls: white concrete\nswap: spruce with dark oak\n',
                  'cove': 'theme: sea\nroof: deepslate tiles\nswap: oak with pale oak\n'}
        b = compile_with(themes, 'theme: cove\n' + HOUSE + 'patio: front\n')
        got = names(b)
        self.assertEqual(b.box.walls, 'white_concrete')        # sea's line
        self.assertEqual(b.box.foot, 'stone_bricks')           # timber's, part by part
        self.assertIn('deepslate_tile_stairs', got)            # cove's own line
        self.assertIn('dark_oak_door', got)                    # sea's swap
        self.assertIn('pale_oak_planks', got)                  # cove's swap, on timber's patio
        self.assertNotIn('oak_planks', got)

    def test_the_example_theme_step(self):
        b = compile_file(os.path.join(STEPS, 'theme05b_theme_built_on_another.mason.yaml'))
        self.assertEqual(b.theme, 'harbour')
        self.assertIn('pale_oak_planks', names(b))
        self.assertIn('dark_oak_stairs', names(b))
        b = compile_file(os.path.join(STEPS, 'theme05_swap.mason.yaml'))
        self.assertIn('quartz_block', names(b))
        self.assertNotIn('calcite', names(b))


class Errors(unittest.TestCase):
    def fails(self, text, msg, themes=None):
        with self.assertRaises(MasonError) as e:
            compile_with(themes, text) if themes else compile_text(text, 'house.mason')
        self.assertIn(msg, str(e.exception))
        return str(e.exception)

    def test_unknown_block(self):
        self.fails(HOUSE + 'swap: oak with spruse\n', "house.mason:4: there is no block called 'spruse'")

    def test_with_itself(self):
        self.fails(HOUSE + 'swap: oak with oak planks\n', "swaps 'oak' with itself")

    def test_twice(self):
        self.fails(HOUSE + 'swap: oak with spruce, oak with birch\n', "'oak' is swapped twice")
        self.fails(HOUSE + 'swap: oak with spruce\nswap: oak with birch\n', "house.mason:5: 'swap' is already set")

    def test_how_to_write_it(self):
        self.fails(HOUSE + 'swap: oak, spruce\n', "like 'swap: white concrete with pale oak'")
        self.fails(HOUSE + 'swap: oak stairs with glass\n', "swap like for like")
        self.fails(HOUSE + 'shed swap: oak with spruce\n', "write 'swap:' once")

    def test_no_slabs_for_the_roof(self):
        self.fails(NO_DOOR + 'swap: oak with polished tuff\n', "house.mason:3: there are no slabs of 'polished tuff'")

    def test_no_doors(self):
        self.fails(HOUSE + 'swap: oak with quartz\n', "there are no doors of 'quartz block'")

    def test_a_theme_swap_is_wrong_only_if_the_house_needs_it(self):
        themes = {'ch': 'theme: timber\nswap: spruce with polished tuff\n'}
        compile_with(themes, 'theme: ch\nbox: 7 wide, 5 deep, 4 tall\n')          # no door, no roof: fine
        self.fails('theme: ch\nbox: 7 wide, 5 deep, 4 tall\nroof: gable\n', "ch.theme:2: there are no slabs of 'polished tuff'",
                   themes)
        self.fails('theme: ch\nbox: 7 wide, 5 deep, 4 tall\ndoor: front\n', "ch.theme:2: there are no doors of 'polished tuff'",
                   themes)

    def test_errors_in_a_theme_file(self):
        self.fails('theme: t\n' + HOUSE, "t.theme:1: there is no block called 'nope'", {'t': 'swap: nope with oak\n'})
        self.fails('theme: t\n' + HOUSE, "t.theme:2: 'swap' is already set", {'t': 'swap: oak with spruce\nswap: oak with birch\n'})

    def test_themes_in_a_ring(self):
        self.fails('theme: a\n' + HOUSE, "in a ring: a.theme -> b.theme -> a.theme", {'a': 'theme: b\n', 'b': 'theme: a\n'})
        self.fails('theme: a\n' + HOUSE, "in a ring: a.theme -> a.theme", {'a': 'theme: a\n'})


class Yaml(unittest.TestCase):
    TEXT = 'theme: timber\n' + HOUSE + 'swap: calcite with white concrete, spruce with dark oak\n'

    def test_mapping_and_list(self):
        want = blocks(compile_text(self.TEXT))
        body = 'buildings:\n  - box: {wide: 7, deep: 5, tall: 4}\n    door: front\n    roof: gable\n'
        for swap in ('swap: {calcite: white concrete, spruce: dark oak}\n',
                     'swap: [calcite with white concrete, spruce with dark oak]\n',
                     'swaps:\n  - calcite with white concrete\n  - spruce with dark oak\n',
                     'swap: calcite with white concrete, spruce with dark oak\n'):
            with self.subTest(swap):
                self.assertEqual(blocks(compile_text('theme: timber\n' + swap + body, 'house.mason.yaml')), want)

    def test_to_yaml_writes_a_mapping_and_builds_the_same(self):
        y = to_yaml(self.TEXT, 'house.mason')
        self.assertIn('swap: {calcite: white concrete, spruce: dark oak}', y)
        self.assertEqual(blocks(compile_text(y, 'house.mason.yaml')), blocks(compile_text(self.TEXT)))

    def test_a_bad_mapping(self):
        with self.assertRaises(MasonError) as e:
            compile_text('swap: {oak: [a]}\nbuildings:\n  - box: {wide: 7, deep: 5, tall: 4}\n', 'h.mason.yaml')
        self.assertIn('the one block it becomes', str(e.exception))


class CommandLine(unittest.TestCase):
    def test_compile_swaps_after_the_files(self):
        b = compile_text(NO_DOOR + 'swap: oak with spruce\n', swaps=['oak=mangrove', 'stone bricks=quartz'])
        got = names(b)
        self.assertIn('mangrove_stairs', got)          # the later swap of the same block wins
        self.assertIn('quartz_block', got)
        self.assertNotIn('spruce_stairs', got)

    def test_the_files_and_the_command_lines_swaps_are_one_set(self):
        got = names(compile_text(NO_DOOR + 'swap: oak with spruce\n', swaps=['spruce=mangrove']))
        self.assertIn('spruce_stairs', got)            # not chained on to mangrove
        self.assertNotIn('mangrove_stairs', got)

    def test_render_with_swap(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, 'h.mason'), os.path.join(d, 'h.png')
            with open(src, 'w') as f:
                f.write(HOUSE)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(mason_main(['render', src, '--swap', 'stone bricks=quartz', '--swap', 'oak=spruce',
                                             '-o', out]), 0)
            self.assertTrue(os.path.getsize(out) > 0)

    def test_a_bad_flag(self):
        with self.assertRaises(MasonError) as e:
            compile_text(HOUSE, swaps=['oak'])
        self.assertIn("--swap 'oak'", str(e.exception))
        with self.assertRaises(MasonError) as e:
            compile_text(HOUSE, swaps=['oak=spruce', 'oak=birch'])
        self.assertIn('swapped twice', str(e.exception))


if __name__ == '__main__':
    unittest.main()
