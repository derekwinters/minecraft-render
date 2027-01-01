"""Tests for Mason themes (blockrender/mason/theme.py): one class per step.

    python -m pytest -q tests/test_mason_themes.py
"""
import hashlib
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
BOX = 'box: 7 wide, 5 deep, 4 tall\n'
PINNED = os.path.join(HERE, 'mason_step_blocks.json')   # each step file's blocks, before themes


def fingerprint(world):
    """A short hash of every block, its place and its properties."""
    s = json.dumps(sorted((k, b.name, sorted(b.props.items())) for k, b in world.items()))
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def compile_with(theme_text, text, name='mine'):
    """Compile `text` beside a theme file called `name` holding `theme_text`."""
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, f'{name}.theme'), 'w') as f:
            f.write(theme_text)
        with open(os.path.join(d, 'house.mason'), 'w') as f:
            f.write(text)
        return compile_file(os.path.join(d, 'house.mason'))


class StepFilesUnchanged(unittest.TestCase):
    def test_every_step_file_builds_the_same_blocks(self):
        with open(PINNED) as f:
            pinned = json.load(f)
        for name, want in pinned.items():
            with self.subTest(name):
                self.assertEqual(fingerprint(compile_file(os.path.join(STEPS, name)).world), want)


class Theme1WallsCornersRoof(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'theme01_greymantle.mason.yaml'))

    def test_greymantle_gives_walls_foot_corners_and_roof(self):
        x = self.b.box
        self.assertEqual((x.walls, x.foot, x.corners), ('stone_bricks', 'cobblestone', 'dark_oak_log'))
        self.assertEqual(self.b.roof.block, 'deepslate_tile_stairs')
        self.assertEqual(self.b.theme, 'greymantle')
        self.assertEqual(self.b.themed['roof'], 'deepslate tiles, pitch steep')   # since theme step 4

    def test_a_block_in_the_file_wins(self):
        b = compile_file(os.path.join(STEPS, 'theme01b_override.mason.yaml'))
        self.assertEqual((b.roof.style, b.roof.block), ('hip', 'oak_stairs'))
        self.assertEqual(b.box.corners, 'stone_bricks')
        self.assertEqual(b.box.foot, 'cobblestone')          # still the theme's
        self.assertEqual(b.themed['roof'], 'pitch steep')     # the theme's pitch, since theme step 4
        self.assertEqual(b.roof.pitch, 'steep')

    def test_walls_part_by_part(self):
        b = compile_text('theme: greymantle\n' + BOX + 'walls: andesite\n')
        self.assertEqual((b.box.walls, b.box.foot), ('andesite', 'cobblestone'))
        self.assertEqual(b.themed['walls'], 'cobblestone at the foot, weathered')

    def test_a_theme_gives_blocks_not_parts(self):
        b = compile_text('theme: greymantle\n' + BOX)
        self.assertIsNone(b.roof)

    def test_no_theme_is_plain(self):
        a, b = compile_text(BOX + 'roof: gable\n'), compile_text('theme: plain\n' + BOX + 'roof: gable\n')
        self.assertEqual(fingerprint(a.world), fingerprint(b.world))
        self.assertEqual(a.roof.block, 'oak_stairs')

    def test_a_theme_beside_the_file(self):
        b = compile_with('walls: calcite\nroof: spruce\n', 'theme: mine\n' + BOX + 'roof: gable\n')
        self.assertEqual((b.box.walls, b.box.corners, b.roof.block), ('calcite', 'calcite', 'spruce_stairs'))

    def test_a_theme_that_leaves_out_the_walls_keeps_plains(self):
        b = compile_with('walls: cobblestone at the foot\n', 'theme: mine\n' + BOX)
        self.assertEqual((b.box.walls, b.box.foot), ('stone_bricks', 'cobblestone'))

    def test_weathered_in_the_file_with_the_themes_walls(self):
        b = compile_text('theme: greymantle\n' + BOX + 'walls: weathered\n')
        self.assertTrue(b.box.weathered)
        self.assertEqual(b.box.walls, 'stone_bricks')


class Theme1Errors(unittest.TestCase):
    def check(self, make, *parts):
        with self.assertRaises(MasonError) as cm:
            make()
        for p in parts:
            self.assertIn(p, str(cm.exception))

    def test_unknown_theme(self):
        self.check(lambda: compile_text(BOX + 'theme: greymantel\n', 'house.mason'),
                   'house.mason:2:', "no theme called 'greymantel'", "Did you mean 'greymantle'?")

    def test_theme_is_one_name(self):
        self.check(lambda: compile_text('theme: grey mantle\n' + BOX, 'house.mason'), 'house.mason:1:', 'one name')

    def test_unknown_word_in_a_theme(self):
        self.check(lambda: compile_with('walls: calcite\ncolour: red\n', 'theme: mine\n' + BOX),
                   'mine.theme:2:', "unknown word 'colour'")

    def test_a_part_a_theme_cant_set(self):
        self.check(lambda: compile_with('box: 7 wide, 5 deep, 4 tall\n', 'theme: mine\n' + BOX),
                   'mine.theme:1:', "'box:' is not one of them", 'A theme can set: stairs, foundation, walls')

    def test_a_bad_block_in_a_theme(self):
        self.check(lambda: compile_with('roof: stone\n', 'theme: mine\n' + BOX), 'mine.theme:1:', 'no slabs')
        self.check(lambda: compile_with('walls: stone brickz\n', 'theme: mine\n' + BOX), 'mine.theme:1:',
                   'Did you mean')

    def test_a_theme_line_says_one_block(self):
        self.check(lambda: compile_with('roof: gable, deepslate tiles\n', 'theme: mine\n' + BOX),
                   'mine.theme:1:', "one block and may add 'pitch steep', like 'roof: deepslate tiles, pitch steep'",
                   "house's own 'roof:' line")
        self.check(lambda: compile_text('theme: greymantle, oak roof\n' + BOX, 'house.mason'),
                   'house.mason:1:', 'one name', "like 'roof: gable, oak'")

    def test_said_twice_in_a_theme(self):
        self.check(lambda: compile_with('roof: oak\nroof: spruce\n', 'theme: mine\n' + BOX),
                   'mine.theme:2:', 'already set on line 1')

    def test_upstairs_from_a_theme_needs_no_upstairs(self):
        b = compile_with('walls: stone bricks, spruce upstairs\n', 'theme: mine\n' + BOX)
        self.assertEqual(b.box.walls, 'stone_bricks')
        self.check(lambda: compile_text(BOX + 'walls: stone bricks, spruce upstairs\n', 'house.mason'),
                   'house.mason:2:', "add 'storeys: 2'")


class Theme2EveryPart(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'theme02_every_part.mason.yaml'))

    def test_every_block_from_greymantle(self):
        b, x = self.b, self.b.box
        self.assertEqual((x.floor, x.upper_floor), ('smooth_stone', 'spruce_planks'))
        self.assertEqual((b.stairs.block, b.plinth.block, b.door.block), ('spruce_stairs', 'cobblestone', 'dark_oak_door'))
        self.assertEqual((b.patio.block, b.balcony.block, b.balcony.fence), ('spruce_planks', 'spruce_planks', 'spruce_fence'))
        self.assertEqual((b.windows.block, b.roof.block, b.chimney.block), ('glass_pane', 'deepslate_tile_stairs', 'deepslate_bricks'))
        self.assertTrue(b.trim)
        self.assertTrue(all(b.world.get(*p).name == 'polished_diorite' for p in b.trim))

    def test_yes_takes_the_themes_block(self):
        self.assertEqual(self.b.said['trim'], 'yes')
        self.assertEqual(self.b.themed['stairs'], 'spruce')

    def test_yes_needs_a_block_somewhere(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'windows: 2 per wall\ntrim: yes\n', 'house.mason')
        self.assertIn("house.mason:3: in the house, 'trim:': with no theme, the trim needs a block", str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_with('walls: calcite\n', 'theme: mine\n' + BOX + 'windows: 2 per wall\ntrim: yes\n')
        self.assertIn("house.mason:4: in the house, 'trim:': the theme mine says no block for the trim", str(cm.exception))

    def test_refinement_after_theme_2(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'trim:\n', 'house.mason')
        self.assertIn("needs something after the colon, or 'yes' for the theme's block", str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_with('trim: yes\n', 'theme: mine\n' + BOX)
        self.assertIn("mine.theme:1: a theme names the block itself, like 'trim: polished diorite'", str(cm.exception))
        self.assertIn("'trim: polished diorite'", str(cm.exception))
        b = compile_text(BOX + 'windows: 2 per wall\ntrim: yes\n'.replace('yes', 'deepslate bricks'))
        self.assertTrue(b.trim)

    def test_yes_on_a_line_that_needs_more(self):
        with self.assertRaises(MasonError) as cm:
            compile_text('theme: greymantle\n' + BOX + 'roof: yes\n', 'house.mason')
        self.assertIn('which roof?', str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'foundation: yes\n', 'house.mason')
        self.assertIn('raised or sunk?', str(cm.exception))

    def test_the_floor_part_by_part(self):
        b = compile_text('theme: greymantle\n' + BOX + 'storeys: 2\nfloor: oak\n')
        self.assertEqual((b.box.floor, b.box.upper_floor), ('oak_planks', 'spruce_planks'))
        b = compile_text(BOX + 'storeys: 2\nfloor: smooth stone, birch upstairs\n')
        self.assertEqual((b.box.floor, b.box.upper_floor), ('smooth_stone', 'birch_planks'))
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'floor: smooth stone, birch upstairs\n', 'house.mason')
        self.assertIn("house.mason:2: in the house, 'floor:': there is no upstairs", str(cm.exception))

    def test_the_balcony_door_without_a_door_line(self):
        b = compile_text('theme: greymantle\n' + BOX + 'storeys: 2\npatio: front\nbalcony: front\n')
        self.assertEqual(b.world.get(*b.balcony.door).name, 'dark_oak_door')

    def test_a_block_in_the_file_still_wins(self):
        b = compile_text('theme: greymantle\n' + BOX + 'door: front, oak\nfoundation: raised, 1 high, stone\nchimney: left, bricks\n')
        self.assertEqual((b.door.block, b.plinth.block, b.chimney.block), ('oak_door', 'stone', 'bricks'))

    def test_bad_blocks_in_a_theme(self):
        for text, part in (('door: glass\n', 'no door'), ('stairs: glass\n', 'no stairs'),
                           ('foundation: stonez\n', 'Did you mean'), ('floor: stone, oak upstairs, birch upstairs\n', 'extra')):
            with self.subTest(text), self.assertRaises(MasonError) as cm:
                compile_with(text, 'theme: mine\n' + BOX)
            self.assertIn('mine.theme:1:', str(cm.exception))
            self.assertIn(part, str(cm.exception))


class RefinementAfterTheme3(unittest.TestCase):
    def test_two_shared_themes_of_one_name(self):
        from blockrender.mason import theme
        with tempfile.TemporaryDirectory() as d:
            for style in ('a', 'b'):
                os.makedirs(os.path.join(d, style))
                with open(os.path.join(d, style, 'stone.theme'), 'w') as f:
                    f.write('walls: andesite\n')
            old = theme.PLACES
            theme.PLACES = (os.path.join(d, '*'), old[1])
            try:
                with self.assertRaises(MasonError) as cm:
                    compile_text('theme: stone\n' + BOX, 'house.mason')
                self.assertIn("house.mason:1: two themes are called 'stone'", str(cm.exception))
                self.assertEqual(compile_text('theme: timber\n' + BOX).box.walls, 'calcite')
            finally:
                theme.PLACES = old

    def test_the_house_folder_wins(self):
        b = compile_with('walls: andesite\n', 'theme: greymantle\n' + BOX, name='greymantle')
        self.assertEqual((b.box.walls, b.box.foot), ('andesite', ''))


class Theme3Timber(unittest.TestCase):
    def setUp(self):
        self.grey = compile_file(os.path.join(STEPS, 'theme02_every_part.mason.yaml'))
        self.timber = compile_file(os.path.join(STEPS, 'theme03_timber.mason.yaml'))

    def test_the_same_lines_but_the_theme(self):
        self.assertEqual({k: v for k, v in self.grey.said.items() if k != 'theme'},
                         {k: v for k, v in self.timber.said.items() if k != 'theme'})

    def test_the_same_shape_other_blocks(self):
        g, t = self.grey.world, self.timber.world
        top = self.grey.box.top                          # greymantle's roof is steep (theme step 4)
        self.assertEqual(set(p for p, _ in g.items() if p[1] <= top), set(p for p, _ in t.items() if p[1] <= top))
        self.assertEqual((self.grey.roof.pitch, self.timber.roof.pitch), ('steep', 'normal'))
        self.assertEqual((self.timber.box.walls, self.timber.box.foot, self.timber.roof.block),
                         ('calcite', 'stone_bricks', 'spruce_stairs'))
        changed = sum(g.get(*p).name != blk.name for p, blk in t.items() if p[1] <= top)
        self.assertGreater(changed, 250)

    def test_timber_is_a_library_theme(self):
        from blockrender.mason.theme import find_theme
        self.assertTrue(find_theme('', 0, 'timber', None).endswith(os.path.join('mason', 'themes', 'timber.theme')))
        self.assertTrue(find_theme('', 0, 'greymantle', None).endswith(os.path.join('greymantle', 'greymantle.theme')))



class Theme4Marks(unittest.TestCase):
    """A theme line carries a mark (weathered) or a roof pitch (pitch steep); the file's own line wins."""

    def setUp(self):
        self.on = compile_file(os.path.join(STEPS, 'theme04_marks.mason.yaml'))
        self.off = compile_file(os.path.join(STEPS, 'theme04b_not_weathered.mason.yaml'))

    def test_greymantle_weathers_and_steepens(self):
        self.assertTrue(self.on.box.weathered)
        self.assertEqual(self.on.roof.pitch, 'steep')
        names = {blk.name for _, blk in self.on.world.items()}
        self.assertTrue({'cracked_stone_bricks', 'mossy_stone_bricks'} <= names)
        self.assertEqual(self.on.themed['walls'], 'stone bricks, cobblestone at the foot, weathered')
        self.assertEqual(self.on.themed['roof'], 'deepslate tiles, pitch steep')

    def test_not_turns_the_themes_marks_off(self):
        self.assertFalse(self.off.box.weathered)
        self.assertEqual(self.off.roof.pitch, 'normal')
        self.assertEqual(self.off.roof.block, 'deepslate_tile_stairs')   # still the theme's block
        names = {blk.name for _, blk in self.off.world.items()}
        self.assertFalse(any(n.startswith(('cracked_', 'mossy_')) for n in names))
        self.assertLess(self.off.roof.ridge_y, self.on.roof.ridge_y)

    def test_the_same_below_the_roof_but_the_weathering(self):
        top = self.on.box.top
        a = {p: blk.name for p, blk in self.on.world.items() if p[1] <= top}
        b = {p: blk.name for p, blk in self.off.world.items() if p[1] <= top}
        self.assertEqual(set(a), set(b))
        self.assertTrue(all(a[p] == b[p] or a[p].startswith(('cracked_', 'mossy_')) for p in a))

    def test_the_file_says_it_without_a_theme(self):
        self.assertFalse(compile_text(BOX + 'walls: not weathered\n').box.weathered)
        self.assertEqual(compile_text(BOX + 'roof: gable, pitch steep\n').roof.pitch, 'steep')
        self.assertEqual(compile_text(BOX + 'roof: gable, pitch normal\n').roof.pitch, 'normal')
        self.assertEqual(compile_text(BOX + 'roof: gable\n').roof.pitch, 'normal')

    def test_not_works_on_every_mark(self):
        b = compile_text(BOX + 'storeys: 2\nroof: flat, not parapet\npatio: front, not roofed\n'
                         'balcony: front, not on posts\nchimney: left, not with a hearth\n')
        self.assertEqual((b.roof.parapet, b.patio.roofed, b.balcony.on_posts, b.chimney.hearth),
                         (False, False, False, False))

    def test_the_theme_pitch_is_not_for_a_flat_roof(self):
        b = compile_text('theme: greymantle\n' + BOX + 'roof: flat\n')
        self.assertEqual(b.roof.pitch, 'normal')
        self.assertEqual(b.themed['roof'], 'deepslate tiles')

    def test_the_themes_weathering_takes_where_it_can(self):
        b = compile_text('theme: greymantle\n' + BOX + 'walls: oak, oak at the foot\n')   # no error
        self.assertTrue(b.box.weathered)
        self.assertNotIn('cracked', ' '.join(blk.name for _, blk in b.world.items()))
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + 'walls: oak, weathered\n', 'house.mason')
        self.assertIn("house.mason:2: in the house, 'walls:': oak planks can't weather", str(cm.exception))

    def test_the_tower_roof_takes_the_mark(self):
        b = compile_text('theme: greymantle\nbox: 9 wide, 7 deep, 4 tall\nstoreys: 2\nroof: hip\n'
                         'tower: front left, 3 wide, 4 storeys\n')
        self.assertEqual(b.roof.pitch, 'steep')
        self.assertGreater(b.tower.roof_y - b.tower.box.top, 2)   # a steep hip on a 3-wide tower

    def test_a_theme_line_with_a_mark_and_no_block(self):
        b = compile_with('walls: weathered\nroof: pitch steep\n', 'theme: mine\n' + BOX + 'roof: gable\n')
        self.assertEqual((b.box.walls, b.box.weathered), ('stone_bricks', True))
        self.assertEqual((b.roof.block, b.roof.pitch), ('oak_stairs', 'steep'))

    def test_pitch_normal_in_a_theme(self):
        b = compile_with('roof: spruce, pitch normal\n', 'theme: mine\n' + BOX + 'roof: gable\n')
        self.assertEqual(b.roof.pitch, 'normal')
        self.assertEqual(b.themed['roof'], 'spruce, pitch normal')

    def test_both_or_twice(self):
        for line, msg in (('walls: weathered, not weathered\n', "both 'weathered' and 'not weathered'"),
                          ('roof: gable, pitch steep, pitch steep\n', "say the roof's pitch once")):
            with self.subTest(line), self.assertRaises(MasonError) as cm:
                compile_text(BOX + line, 'house.mason')
            self.assertIn('house.mason:2:', str(cm.exception))
            self.assertIn(msg, str(cm.exception))

    def test_a_theme_carries_only_the_look_marks(self):
        with self.assertRaises(MasonError) as cm:
            compile_with('roof: oak, parapet\n', 'theme: mine\n' + BOX)
        self.assertIn('mine.theme:1:', str(cm.exception))



class RefinementAfterTheme4(unittest.TestCase):
    def check(self, text, *parts):
        with self.assertRaises(MasonError) as cm:
            compile_text(BOX + text, 'house.mason')
        for p in ('house.mason:2:',) + parts:
            self.assertIn(p, str(cm.exception))

    def test_not_before_something_that_is_not_a_mark(self):
        self.check('roof: gable, not parapett\n', "'not parapett': 'not' goes in front of a mark this line can have: "
                   "parapet, crenellated, flush, shed on the wing", "Did you mean 'parapet'?")
        self.check('walls: stone bricks, not weatherd\n', "'not weatherd'", 'weathered')
        self.check('walls: not\n', "a mark this line can have: weathered")
        self.check('floor: not oak\n', "'not oak': 'not' goes only in front of a mark")   # corners have a mark since step 48

    def test_a_theme_line_with_a_part_names_the_mark_it_may_carry(self):
        with self.assertRaises(MasonError) as cm:
            compile_with('roof: deepslate tiles, parapet\n', 'theme: mine\n' + BOX)
        self.assertIn("may add 'pitch steep'", str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            compile_with('door: oak, weathered\n', 'theme: mine\n' + BOX)
        self.assertIn("a theme line says one block, like 'door: dark oak'", str(cm.exception))


class OpenWindowsInATheme(unittest.TestCase):
    """Step 45: 'open' stands in a window's block, so the file wins over the theme."""
    def test_a_theme_gives_open_windows(self):
        b = compile_with('windows: open\n', 'theme: mine\n' + BOX + 'windows: 2 per wall\n')
        self.assertEqual(b.windows.block, 'open')
        self.assertEqual(b.themed['windows'], 'open')
        self.assertFalse([p for p, blk in b.world.items() if 'glass' in blk.name])

    def test_the_file_wins_both_ways(self):
        b = compile_with('windows: open\n', 'theme: mine\n' + BOX + 'windows: 2 per wall, glass panes\n')
        self.assertEqual(b.windows.block, 'glass_pane')
        b = compile_with('windows: glass panes\n', 'theme: mine\n' + BOX + 'windows: 2 per wall, open\n')
        self.assertEqual(b.windows.block, 'open')


class SpireInASteepTheme(unittest.TestCase):
    """Step 47: a theme's steep pitch leaves a spire as it is."""
    def test_spire_not_steepened(self):
        b = compile_with('roof: deepslate tiles, pitch steep\n', 'theme: mine\nbox: 7 wide, 7 deep, 4 tall\nroof: spire\n')
        self.assertEqual(b.roof.pitch, 'normal')
        self.assertNotIn('steep', b.themed['roof'])


class ThemeBand(unittest.TestCase):
    def test_a_theme_gives_no_band(self):
        with self.assertRaises(MasonError) as cm:
            compile_with('walls: stone bricks, polished diorite band at the upper floor\n',
                         'theme: mine\n' + BOX + 'storeys: 2\n')
        self.assertIn("the band goes in the house's own 'walls:' line", str(cm.exception))
        b = compile_with('walls: andesite\n', 'theme: mine\n' + BOX + 'storeys: 2\n'
                         'walls: polished diorite band at the upper floor\n')
        self.assertEqual((b.box.walls, b.box.band), ('andesite', 'polished_diorite'))   # part by part

    def test_a_theme_gives_no_posts(self):
        with self.assertRaises(MasonError) as cm:
            compile_with('walls: stone bricks, oak log posts every 3\n', 'theme: mine\n' + BOX)
        self.assertIn("the posts go in the house's own 'walls:' line", str(cm.exception))


class LibraryThemes(unittest.TestCase):
    """Every theme in blockrender/mason/themes loads and builds a house with every part
    (the twelve material palettes among them)."""
    HOUSE = ('box: 7 wide, 5 deep, 4 tall per storey\nstoreys: 2\nstairs: yes\nfoundation: raised, 1 high\n'
             'roof: gable\ndoor: front\npatio: front, 3 deep\nbalcony: front\n'
             'windows: 2 per wall\ntrim: yes\nchimney: back right\n')
    LOOKS = ('sandstone', 'brick', 'cherry', 'copper', 'blackstone', 'mud', 'nether',
             'endstone', 'purpur', 'birch', 'seaside', 'lapis')

    def themes(self):
        from blockrender.mason import theme
        folder = os.path.join(theme.HERE, 'themes')
        return sorted(f[:-6] for f in os.listdir(folder) if f.endswith('.theme'))

    def test_the_palettes_are_library_themes(self):
        self.assertTrue(set(self.LOOKS) <= set(self.themes()))

    def test_every_library_theme_builds_a_house(self):
        for name in self.themes():
            if name == 'plain':                   # names no trim block: a house names its own
                continue
            with self.subTest(name):
                b = compile_text(f'theme: {name}\n' + self.HOUSE, 'house.mason')
                self.assertEqual(b.theme, name)
                self.assertTrue(len(b.world))

    def test_the_palettes_have_steep_roofs(self):
        for name in self.LOOKS:
            with self.subTest(name):
                b = compile_text(f'theme: {name}\n' + self.HOUSE, 'house.mason')
                self.assertEqual(b.themed['roof'].split(', ')[-1], 'pitch steep')


class ColourThemeIdeas(unittest.TestCase):
    """The colour theme ideas (scenes/colour-themes): twelve themes, each starting from
    one of the library palettes, and every placeholder building of each builds in it."""
    FOLDER = os.path.join(ROOT, 'scenes', 'colour-themes')

    def slugs(self):
        return sorted(d for d in os.listdir(self.FOLDER)
                      if os.path.isfile(os.path.join(self.FOLDER, d, f'{d}.theme')))

    def test_twelve_themes_one_per_library_palette(self):
        bases = set()
        for slug in self.slugs():
            with open(os.path.join(self.FOLDER, slug, f'{slug}.theme')) as f:
                bases |= {l.split(':', 1)[1].strip() for l in f if l.startswith('theme:')}
        self.assertEqual(len(self.slugs()), 12)
        self.assertEqual(bases, set(LibraryThemes.LOOKS))

    def test_every_building_builds_in_its_theme(self):
        for slug in self.slugs():
            for kind in ('house', 'tower', 'hall', 'gate'):
                with self.subTest(f'{slug}/{kind}'):
                    b = compile_file(os.path.join(self.FOLDER, slug, f'{kind}.mason.yaml'))
                    self.assertEqual(b.theme, slug)
                    self.assertTrue(len(b.world))


if __name__ == '__main__':
    unittest.main()
