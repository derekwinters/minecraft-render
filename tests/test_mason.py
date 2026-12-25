"""Tests for Mason, the build language (blockrender/mason, docs/tools/mason.md).

    python -m unittest tests.test_mason

These use `style: plain` (roles only from the file), so they need no style
folder; the greymantle identity check is scenes/greymantle/test_mason_hut.py.
"""
import os
import subprocess
import sys
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from blockrender.mason import compile_text, MasonError       # noqa: E402
from blockrender.mason import expr as E                      # noqa: E402
from blockrender.mason.syntax import parse                   # noqa: E402

HEAD = '''\
mason: 1
title: Test hut
style: plain
plot: 12 by 10, border 1
dimensions:
  W: 6, estimate
  H: 4, user: stated
roles:
  wall: stone_bricks
  base: cobblestone
  roof: oak_planks
  roof_stairs: oak_stairs
  door: oak_door
  glass: glass_pane
  torch: torch
  lantern: lantern
  fence: oak_fence
  pad: grass_block
  lane: gravel
'''
HUT = HEAD + '''\
ground: pad, border lane
room hut: x 2..2 + W - 1, z 3..7
  walls: height H, base course base
  roof: gable, ridge along x
  door: front, centre, torches both sides
  window: left, at 5, y 2..3
'''


def build(body, head=HEAD):
    return compile_text(head + textwrap.dedent(body), path='test.mason')


class TestSyntax(unittest.TestCase):
    def err(self, text):
        with self.assertRaises(MasonError) as cm:
            compile_text(text, path='t.mason')
        return cm.exception

    def test_tabs_and_missing_colon(self):
        e = self.err('title: x\n\tstyle: plain\nplot 4 by 4\n')
        lines = [p[1] for p in e.problems]
        self.assertEqual(lines, [2, 3])
        self.assertIn('tabs', e.problems[0][2])
        self.assertIn('missing the colon', e.problems[1][2])

    def test_bad_character(self):
        e = self.err('title: x {y}\n')
        self.assertIn("'{'", e.text())
        self.assertIn('t.mason:1', e.text())

    def test_comments_and_legend_keys(self):
        nodes = parse('a: 1   # a comment\n# whole line\nlegend:\n  #: wall\n')
        self.assertEqual([(n.head, n.value) for n in nodes], [('a', '1'), ('legend', '')])
        self.assertEqual(nodes[1].children[0].head, '#')

    def test_grid_rows_are_verbatim(self):
        nodes = parse('grid:\n  #.# \n  {|}\nnext: 1\n')
        self.assertEqual([t for _, t in nodes[0].grid], ['#.#', '{|}'])
        self.assertEqual(nodes[1].head, 'next')

    def test_unknown_statement_did_you_mean(self):
        e = self.err(HEAD + 'grond: pad\n')
        self.assertIn('did you mean "ground"', e.text())
        self.assertIn(f't.mason:{HEAD.count(chr(10)) + 1}', e.text())

    def test_unknown_block_did_you_mean(self):
        e = self.err(HEAD + 'place: stone_brick, x 1, z 1\n')
        self.assertIn('did you mean "stone_bricks"', e.text())

    def test_unknown_key_lists_what_the_line_takes(self):
        e = self.err(HUT + '  roof: gable, ridge along x, overhung 1\n')
        self.assertIn('did you mean "overhang"', e.text())

    def test_dimension_needs_a_source(self):
        e = self.err('dimensions:\n  W: 6\n')
        self.assertIn('where the number comes from', e.text())
        e = self.err('dimensions:\n  W: 6, guess\n')
        self.assertIn('is not one of', e.text())

    def test_room_statement_outside_a_room(self):
        e = self.err(HEAD + 'walls: wall, height 3\n')
        self.assertIn('unknown statement "walls"', e.text())


class TestArithmetic(unittest.TestCase):
    D = {'A': 7, 'B_2': 3}

    def test_precedence_and_division_rounds_down(self):
        self.assertEqual(E.number('A + B_2 * 2', self.D), 13)
        self.assertEqual(E.number('A / 2 - 1', self.D), 2)
        self.assertEqual(E.number('-A / 2', self.D), -4)
        self.assertEqual(E.number('1 / 2', self.D), 0)
        self.assertEqual(E.number('A-B_2-1', self.D), 3)

    def test_ranges_and_lists(self):
        self.assertEqual(E.items('2..A and 9', self.D), [(2, 7), (9, 9)])
        self.assertEqual(E.values('A - 1..A + 1', self.D), [6, 7, 8])
        self.assertEqual(E.span('5..2', self.D), (2, 5))

    def test_unknown_dimension_did_you_mean(self):
        with self.assertRaises(MasonError) as cm:
            E.number('A + B2', self.D)
        self.assertIn('did you mean "B_2"', str(cm.exception))

    def test_leftovers_are_errors(self):
        with self.assertRaises(MasonError):
            E.number('1 2', self.D)

    def test_dimensions_in_a_file(self):
        r = build('''\
        place: wall, x W + 1, y H / 2, z 2
        ''')
        self.assertEqual(r.world.get(7, 2, 2).name, 'stone_bricks')
        self.assertIn('stated', r.sources['H'])


class TestAnchorsAndPrimitives(unittest.TestCase):
    def test_faces_inside_centre_default_front(self):
        r = build('''\
        room hut: x 2..7, z 3..7
        place: lantern, at hut.inside.back + up 2, x 3
        place: torch, at hut.centre
        ''')
        self.assertEqual(r.world.get(3, 2, 6).name, 'lantern')      # back = +z, inset 1
        self.assertEqual(r.world.get(4, 0, 5).name, 'torch')        # centre rounds down

    def test_lantern_post_post_and_light(self):
        r = build('''\
        place: lantern post, x 1, z 1
        place: lantern post, post spruce_fence, x 3, z 1
        place: lantern post, post spruce_fence, light soul_lantern, height 3, x 5, z 1
        room yard: x 7..7, z 1..1
        plan yard level 0:
          legend:
            +: lantern post, post spruce_fence
          grid:
            +
        ''').world
        self.assertEqual([r.get(1, y, 1).name for y in range(3)],
                         ['oak_fence', 'oak_fence', 'lantern'])   # defaults: fence, lantern
        self.assertEqual([r.get(3, y, 1).name for y in range(3)],
                         ['spruce_fence', 'spruce_fence', 'lantern'])
        self.assertEqual([r.get(5, y, 1).name for y in range(4)],
                         ['spruce_fence'] * 3 + ['soul_lantern'])
        self.assertEqual(r.get(7, 2, 1).name, 'lantern')             # plan legend
        self.assertEqual(r.get(7, 0, 1).name, 'spruce_fence')

    def test_lantern_post_rejects_stray_words(self):
        with self.assertRaises(MasonError):
            build('place: lantern post, lit true, x 1, z 1\n')
        with self.assertRaises(MasonError):
            build('place: torch, post spruce_fence, x 1, z 1\n')

    def test_front_plus_z_turns_left_and_right(self):
        r = build('''\
        room hut: x 2..7, z 3..7
        place: lantern, at hut.left.centre
        place: torch, at hut.front.centre
        ''', head=HEAD.replace('plot:', 'front: +z\nplot:'))
        self.assertIsNotNone(r.world.get(7, 0, 5))                  # left of a +z front is +x
        self.assertEqual(r.world.get(4, 0, 7).name, 'torch')

    def test_compass_follows_minecraft(self):
        r = build('''\
        room hut: x 2..7, z 3..7
        place: lantern, at hut.east.centre
        ''', head=HEAD.replace('plot:', 'compass: north -z\nplot:'))
        self.assertIsNotNone(r.world.get(7, 0, 5))                  # north -z: east is +x

    def test_room_walls_roof_door_window(self):
        r = compile_text(HUT, path='t.mason')
        w = r.world
        self.assertEqual(w.get(2, 0, 3).name, 'cobblestone')
        self.assertEqual(w.get(2, 4, 3).name, 'stone_bricks')
        door = w.get(4, 0, 3)                                       # centre of x 2..7, front -z
        self.assertEqual((door.name, door.props['facing'], door.props['half']),
                         ('oak_door', '-z', 'lower'))
        self.assertEqual(w.get(3, 2, 2).props['wall'], '+z')        # torches outside
        self.assertEqual(w.get(5, 2, 2).name, 'torch')
        self.assertEqual(w.get(2, 2, 5).props['axis'], 'z')         # window on the left wall
        self.assertEqual(w.get(3, 7, 5).name, 'oak_planks')         # ridge row z 5 at y 4+1+2
        self.assertEqual(w.get(3, 5, 3).props['facing'], '+z')
        self.assertEqual(w.get(2, 6, 5).name, 'stone_bricks')       # gable end

    def test_later_lines_paint_over_earlier(self):
        r = build('''\
        place: wall, x 1..3, z 1
        place: base, x 2, z 1
        clear: x 3, z 1
        ''')
        self.assertEqual([r.world.get(x, 0, 1) and r.world.get(x, 0, 1).name for x in (1, 2, 3)],
                         ['stone_bricks', 'cobblestone', None])
        st = r.steps
        self.assertEqual((st[0].placed, st[0].standing), (3, 1))
        self.assertEqual((st[1].overwrote, st[2].removed), (1, 1))

    def test_unknown_place(self):
        with self.assertRaises(MasonError) as cm:
            build('place: wall, at hutt.front\nroom hut: x 2..7, z 3..7\n')
        self.assertIn('unknown place "hutt"', str(cm.exception))


class TestPlans(unittest.TestCase):
    def plan(self, grid, legend='    #: wall\n'):
        return build('room hut: x 2..4, z 3..4\nplan hut level 1:\n  legend:\n' + legend +
                     '  grid:\n' + ''.join('    ' + r + '\n' for r in grid))

    def test_orientation_front_at_the_bottom(self):
        r = self.plan(['#..', '..#'])
        self.assertIsNotNone(r.world.get(2, 1, 4))                  # top-left = back-left
        self.assertIsNotNone(r.world.get(4, 1, 3))                  # bottom-right = front-right
        self.assertEqual(len(r.world.blocks), 2)

    def test_legend_props_and_height(self):
        r = self.plan(['s.#', '...'], '    #: wall, height 3\n'
                                      '    s: oak_stairs, facing back\n')
        self.assertEqual(r.world.get(2, 1, 4).props['facing'], '+z')
        self.assertEqual([r.world.get(4, y, 4).name for y in (1, 2, 3)], ['stone_bricks'] * 3)

    def test_character_not_in_legend(self):
        with self.assertRaises(MasonError) as cm:
            self.plan(['#x.', '...'])
        self.assertIn('"x" is not in the legend', str(cm.exception))

    def test_wrong_size(self):
        with self.assertRaises(MasonError) as cm:
            self.plan(['#..'])
        self.assertIn('2 expected', str(cm.exception))
        with self.assertRaises(MasonError) as cm:
            self.plan(['#...', '...'])
        self.assertIn('3 expected', str(cm.exception))

    def test_unused_legend_entry(self):
        with self.assertRaises(MasonError) as cm:
            self.plan(['...', '...'])                               # "#" unused; "." is default
        self.assertIn('legend "#" is never used', str(cm.exception))

    def test_unknown_legend_block(self):
        with self.assertRaises(MasonError) as cm:
            self.plan(['q..', '...'], '    q: oak_stair\n')
        self.assertIn('did you mean "oak_stairs"', str(cm.exception))


class TestRevisionOneSyntax(unittest.TestCase):
    """Review round 1, syntax: keyword-first heads, quoted labels, role defaults,
    "." in legends, "/", ground and floor, title and plot, comments."""

    def err(self, body, head=HEAD):
        with self.assertRaises(MasonError) as cm:
            build(body, head)
        return cm.exception.text()

    # A4
    def test_keyword_first_heads(self):
        r = build('room path: x 2..7, z 3..7\n'
                  'area ground: x 8..9, z 3..4\n'
                  'on path:\n'
                  '  walls: height 2\n'
                  'fill: lane, at ground, y 0\n')
        self.assertEqual(r.spaces['path'].kind, 'room')
        self.assertEqual(r.spaces['ground'].kind, 'area')
        self.assertEqual(r.world.get(2, 2, 3).name, 'stone_bricks')
        self.assertEqual(r.world.get(9, 0, 4).name, 'gravel')

    def test_old_name_first_head_suggests_the_new_form(self):
        t = self.err('hut: room, x 2..7, z 3..7\n')
        self.assertIn('write the kind first, then the name: "room hut: x 2..7, z 3..7"', t)
        t = self.err('log yard: area, x 8..9, z 1..2\n')
        self.assertIn('"area log yard: x 8..9, z 1..2"', t)

    def test_title_and_plot_by(self):
        r = build('')
        self.assertEqual(r.title, 'Test hut')
        self.assertIn('"title:"', self.err('', HEAD.replace('title:', 'build:')))
        self.assertIn('"16 by 16"', self.err('', HEAD.replace('12 by 10', '12 x 10')))

    # A5
    def test_quoted_label_keeps_its_commas(self):
        r = build('label: "Goods: hay, barrels and water", x 3, z 2, side left\n'
                  'label: "Hash # and comma, too", x 3, z 2\n'
                  'label: Plain text, x 4, z 2\n')
        self.assertEqual([lb[0] for lb in r.labels],
                         ['Goods: hay, barrels and water', 'Hash # and comma, too', 'Plain text'])

    def test_unquoted_label_with_a_comma_suggests_quotes(self):
        t = self.err('label: Goods: hay, barrels, x 3, z 2\n')
        self.assertIn('put text with commas in quotes', t)
        self.assertIn('label: "Goods: hay, barrels"', t)

    def test_quotes_only_for_label_text(self):
        self.assertIn('quotes are only for label text', self.err('place: "wall", x 1, z 1\n'))
        self.assertIn('not closed', self.err('label: "Front door, x 1, z 1\n'))
        self.assertIn('whole text in the quotes', self.err('label: "Front" door, x 1, z 1\n'))

    # B1
    def test_walls_take_the_wall_role_by_default(self):
        r = build('room hut: x 2..7, z 3..7\n  walls: height 2\n')
        self.assertEqual([r.world.get(2, y, 3).name for y in (0, 1, 2)], ['stone_bricks'] * 3)
        self.assertIsNone(r.world.get(2, -1, 3))            # plain style: no footing default
        r = build('room hut: x 2..7, z 3..7\n  walls: base, height 2, base course wall\n')
        self.assertEqual([r.world.get(2, y, 3).name for y in (0, 1)],
                         ['stone_bricks', 'cobblestone'])

    def test_a_missing_default_role_says_what_to_write(self):
        t = self.err('room hut: x 2..7, z 3..7\n  walls: height 2\n  window: front, at 4, y 1\n'
                     '  shutters: default\n')
        self.assertIn('default role "shutter" is not defined; add it under roles:', t)

    # B2
    def test_dot_means_leave_unless_the_legend_says(self):
        body = ('room hut: x 2..4, z 3..4\nplan hut level 0:\n  legend:\n{}'
                '  grid:\n    #..\n    ..#\n')
        r = build(body.format('    #: wall\n'))
        self.assertEqual(len(r.world.blocks), 2)
        r = build(body.format('    #: wall\n    .: base\n'))
        self.assertEqual(len(r.world.blocks), 6)
        self.assertEqual(r.world.get(3, 0, 3).name, 'cobblestone')

    # B4
    def test_double_slash_suggests_slash(self):
        with self.assertRaises(MasonError) as cm:
            E.number('7 // 2', {})
        self.assertIn('write "/" to divide (it rounds down)', str(cm.exception))
        self.assertIn('write "/"', self.err('place: wall, x W // 2, z 1\n'))

    # B5
    def test_ground_and_floor(self):
        r = build('area yard: x 8..9, z 1..2\n'
                  'room hut: x 2..5, z 3..6\n'
                  '  floor: base, top 2\n'
                  '  place: lantern, x 3, z 4, floor\n'
                  'room shed: x 2..4, z 8..9\n'
                  'fill: lane, at yard, ground\n'
                  'place: torch, at shed, x 3, z 8, floor\n')
        self.assertEqual(r.world.get(8, -1, 1).name, 'gravel')
        self.assertEqual(r.world.get(3, 1, 4).name, 'lantern')    # floor layer of a floor top 2
        self.assertEqual(r.world.get(3, -1, 8).name, 'torch')     # a room's floor layer: y -1

    def test_floor_needs_a_room_and_one_level_word(self):
        self.assertIn('floor: which room?', self.err('place: wall, x 1, z 1, floor\n'))
        self.assertIn('not ground and y', self.err('place: wall, x 1, z 1, ground, y 0\n'))

    # comments
    def test_hash_starts_a_comment_anywhere_but_legend_keys_and_grids(self):
        nodes = parse('a: 1#tight comment\n#: not a key here\nb: 2 #\nlegend:\n'
                      '  # a comment line in the legend\n  #: wall # the walls\n'
                      '  .:leave#x\ngrid:\n  #.#\n')
        self.assertEqual([(n.head, n.value) for n in nodes],
                         [('a', '1'), ('b', '2'), ('legend', ''), ('grid', '')])
        self.assertEqual([(e.head, e.value) for e in nodes[2].children],
                         [('#', 'wall'), ('.', 'leave')])
        self.assertEqual(nodes[3].grid[0][1], '#.#')

    def test_plan_with_hash_key_and_comments(self):
        r = build('room hut: x 2..4, z 3..4\nplan hut level 0:   #the plan\n  legend:\n'
                  '    #: wall      #walls\n  grid:\n    #.#\n    ...\n')
        self.assertEqual(len(r.world.blocks), 2)


class TestRevisionOnePositions(unittest.TestCase):
    """Review round 1, positions: relative directions (compass as an alias), named
    label targets, room-relative wall placement, literal-label warnings, named views
    and the floor anchor."""

    def err(self, body, head=HEAD):
        with self.assertRaises(MasonError) as cm:
            build(body, head)
        return cm.exception.text()

    ROOM = ('room hut: x 2..7, z 3..7\n'
            '  floor: base\n'
            '  walls: height H\n'
            '  roof: hip\n'
            '  door: {front}, centre\n'
            '  door: {left}, at 5\n'
            '  window: {right}, at 5, y 2..3\n'
            '  window: {back}, at 3 and 6, y 2\n'
            'area yard: x 8..10, z 3..7\n'
            '  roof: lean-to, falls {left2}, top 3\n'
            'place: torch, x 4, y 2, z 7, wall {back}\n')

    # A1
    def test_relative_words_and_compass_alias_give_the_same_blocks(self):
        rel = build(self.ROOM.format(front='front', back='back', left='left', right='right',
                                     left2='right'))
        comp = build(self.ROOM.format(front='north', back='south', left='west', right='east',
                                      left2='east'),
                     HEAD.replace('plot:', 'compass: north -z\nplot:'))
        self.assertEqual(rel.hash(), comp.hash())
        # and with the front turned round, front/left follow it
        a = build('room hut: x 2..7, z 3..7\n  walls: height 2\n  door: left, at 5\n',
                  HEAD.replace('plot:', 'front: +z\nplot:'))
        self.assertEqual(a.world.get(7, 0, 5).name, 'oak_door')      # front +z: left is +x

    def test_front_arrow_caption(self):
        from blockrender.render import front_word, iso, ortho
        self.assertEqual(front_word(iso('front-left'), '-z'), 'front')
        self.assertEqual(front_word(ortho('front'), '-z'), 'front faces you')
        self.assertEqual(front_word(ortho('front'), '+z'), 'front faces away')

    # A3 (a): names as label targets
    def test_labels_point_at_places_doors_windows_and_roofs(self):
        r = build(self.ROOM.format(front='front', back='back', left='left', right='right',
                                   left2='right') +
                  'label: Yard, at yard, side left\n'
                  'label: Door, at front door\n'
                  'label: Side door, at left door\n'
                  'label: Windows, at back window\n'
                  'label: Roof, at hut.roof\n'
                  'label: Inside, at hut.inside.left\n')
        pts = {t: pt for t, pt, *_ in r.labels}
        self.assertEqual(pts['Yard'], (9.5, 0.5, 5.5))
        self.assertEqual(pts['Door'], (4.5, 1.0, 3.5))        # centre door x 4, y 0..1, z 3
        self.assertEqual(pts['Side door'], (2.5, 1.0, 5.5))
        self.assertEqual(pts['Windows'], (5.0, 2.5, 7.5))     # x 3 and 6 on the back wall
        self.assertEqual(pts['Roof'][1], 6.5)                 # hip rings y 5..7
        self.assertEqual(pts['Inside'][0], 3.5)

    def test_door_names_need_a_door(self):
        t = self.err('room hut: x 2..7, z 3..7\n  walls: height 2\nlabel: D, at back door\n')
        self.assertIn('hut has no door on its back wall', t)
        t = self.err('label: D, at front door\n')
        self.assertIn('no room has a door on its front wall', t)

    def test_roof_anchor_needs_a_roof(self):
        t = self.err('area yard: x 8..10, z 3..7\nlabel: R, at yard.roof\n')
        self.assertIn('yard has no roof yet', t)

    def test_plan_symbol_label_target(self):
        body = ('room shop: x 2..6, z 3..5\n'
                'plan shop level 0:\n  legend:\n    #: wall\n    s: lantern\n    |: fence\n'
                '  grid:\n    #####\n    #s.|#\n    #####\n')
        r = build(body + 'label: Stool, at plan shop: s\n'
                         'label: Post, at plan shop: |, side left\n'
                         'label: Up, at plan shop level 0: s + up 1\n')
        pts = {t: pt for t, pt, *_ in r.labels}
        self.assertEqual(pts['Stool'], (3.5, 0.5, 4.5))       # front -z: the grid's left is -x
        self.assertEqual(pts['Post'], (5.5, 0.5, 4.5))
        self.assertEqual(pts['Up'], (3.5, 1.5, 4.5))
        self.assertEqual(r.warnings, [])
        self.assertIn('"q" is not drawn in it; its grid uses: # . s |',
                      self.err(body + 'label: X, at plan shop: q\n'))
        self.assertIn('no plan of "shed"', self.err(body + 'label: X, at plan shed: s\n'))
        self.assertIn('no plan of shop at level 2',
                      self.err(body + 'label: X, at plan shop level 2: s\n'))

    # A3 (b): room-relative wall placement
    def test_room_relative_place_on_a_wall(self):
        r = build('room hut: x 2..7, z 3..7\n  walls: height H\n'
                  'place: lantern, on hut.inside.back, along 1..2, up 2\n'
                  'place: torch, on hut.left, along 1, up 2\n'
                  'place: lantern, on hut.inside.right, along 3, up 1..2, wall up\n')
        w = r.world
        # inside, facing the back wall (+z) the left end is -x: x 3, 4 at z 6
        self.assertEqual(w.get(3, 2, 6).name, 'lantern')
        self.assertEqual(w.get(3, 2, 6).props, {'wall': '+z'})
        self.assertEqual(w.get(4, 2, 6).name, 'lantern')
        self.assertIsNone(w.get(5, 2, 6))
        # outside the left wall (-x): side walls count from their front end (z 3 is
        # along 0), so along 1 is z 4
        self.assertEqual(w.get(1, 2, 4).name, 'torch')
        self.assertEqual(w.get(1, 2, 4).props, {'wall': '+x'})
        # inside the right wall (+x), also from its front end: along 3 is z 6
        self.assertEqual(w.get(6, 1, 6).props, {'wall': '+y'})   # a given wall is kept

    def test_room_relative_place_errors(self):
        room = 'room hut: x 2..7, z 3..7\n  walls: height H\n'
        self.assertIn('along 9: the inside of hut\'s back wall is along 1..4 (0 and 5 are its '
                      'corners)',
                      self.err(room + 'place: lantern, on hut.inside.back, along 9, up 1\n'))
        self.assertIn('"along" counts along a wall',
                      self.err(room + 'place: lantern, x 3, z 4, along 1\n'))
        self.assertIn('give along and up, not x',
                      self.err(room + 'place: lantern, on hut.back, along 1, up 1, x 3\n'))
        self.assertIn('give "along N"', self.err(room + 'place: lantern, on hut.back, up 1\n'))
        self.assertIn('is not a room', self.err('place: lantern, on plot.back, along 1, up 1\n'))

    # A3 (d)
    def test_literal_label_warns(self):
        r = build('label: Here, x 3, z 2\nlabel: There, x W, z H\nlabel: Plot, at plot\n')
        self.assertEqual(len(r.warnings), 1)
        node, msg = r.warnings[0]
        self.assertEqual(node.line, HEAD.count('\n') + 1)
        self.assertIn('label "Here" points at bare numbers (x 3, z 2)', msg)

    def test_check_prints_warnings_and_passes(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'w.mason')
            with open(path, 'w') as f:
                f.write(HEAD + 'label: Here, x 3, z 2\n')
            p = subprocess.run([sys.executable, '-m', 'blockrender.mason', 'check', path],
                               cwd=REPO, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn(': warning: label "Here"', p.stdout)
        self.assertIn('1 warning(s)', p.stdout)

    # B6
    def test_named_views(self):
        r = build('views: hero = iso front-left yaw 30, rear = iso back-right, plan level 0\n'
                  'label: A, x W, z H, on hero and plan level 0\n'
                  'label: B, x W, z H, on rear\n')
        self.assertEqual(r.view_names, {'hero': 'iso front-left yaw 30', 'rear': 'iso back-right'})
        self.assertEqual([lb[3] for lb in r.labels],
                         [['iso front-left yaw 30', 'plan level 0'], ['iso back-right']])
        from blockrender.mason.views import slug
        self.assertEqual([slug(w) for w, _ in r.views],
                         ['iso_front_left', 'iso_back_right', 'plan_0'])   # file names unchanged

    def test_named_view_errors(self):
        self.assertIn('no view "heor" (did you mean "hero"?)',
                      self.err('views: hero = iso front-left\nlabel: A, x W, z H, on heor\n'))
        self.assertIn('view name "hero" is given twice',
                      self.err('views: hero = iso front-left, hero = front\n'))
        self.assertIn('starts with a view word',
                      self.err('views: plan = iso front-left\n'))

    # follow-up: hut.floor is the floor layer, like the word "floor"
    def test_floor_anchor_is_the_floor_layer(self):
        r = build('room hut: x 2..7, z 3..7\n  floor: base, top 1\n  walls: height 3\n'
                  'fill: lane, at hut.floor\n'
                  'place: lantern, at hut.bottom, x 4, z 5\n')
        self.assertEqual(r.world.get(3, 0, 4).name, 'gravel')     # the floor layer (top 1)
        self.assertEqual(r.world.get(6, 0, 6).name, 'gravel')
        self.assertEqual(r.world.get(2, 0, 3).name, 'stone_bricks')  # the walls are not floor
        self.assertEqual(r.world.get(4, 0, 5).name, 'lantern')    # .bottom is the walking row
        self.assertIn('yard is not a room, so it has no floor',
                      self.err('area yard: x 8..10, z 3..7\nfill: lane, at yard.floor\n'))


class TestRevisionOneMeaning(unittest.TestCase):
    """Review round 1, push 3: look-around statements, every meaning error, the
    version line, legend headings."""

    def err(self, text):
        with self.assertRaises(MasonError) as cm:
            compile_text(text, path='t.mason')
        return cm.exception

    def msg(self, text):
        return str(self.err(text))

    # A2: look-around lines are marked, with the cells they left alone and why
    def test_look_around_lines_report_what_they_skipped(self):
        r = build('room hut: x 2..7, z 3..7\n  walls: height H\n'
                  '  window: front, at 4 and 5, y 2..3\n  shutters: oak_trapdoor\n'
                  'place: lantern, x 2..3, y 5, z 3, only on wall\n'
                  'place: torch, x 3, y 6, z 3\n')
        steps = {st.text.split(':')[0]: st for st in r.steps}
        sh = steps['shutters']
        self.assertTrue(sh.looks)
        self.assertEqual(sh.placed, 4)                        # outside x 3 and x 6, y 2..3
        self.assertEqual(sh.skipped, {'beside the glass is not wall': 4})
        self.assertIsNone(steps['walls'].looks)
        places = [st for st in r.steps if st.text.startswith('place')]
        self.assertTrue(places[0].looks)                      # "only on" makes it look
        self.assertIsNone(places[1].looks)

    def test_explain_marks_look_around_lines(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'x.mason')
            with open(path, 'w') as f:
                f.write(HUT + '  shutters: oak_trapdoor\n')
            p = subprocess.run([sys.executable, '-m', 'blockrender.mason', 'explain', path],
                               cwd=REPO, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        line = next(ln for ln in p.stdout.splitlines() if 'shutters' in ln)
        self.assertIn('looks', line)

    # A6: every meaning error, sorted by line, with a count; no cascades
    def test_check_reports_every_meaning_error(self):
        body = ('room hut: x 2..7, z 3..7\n'
                '  walls: height H, base course bsae\n'     # 1: unknown role
                '  roof: gable\n'                           # needs the walls: quiet
                'place: lantrn, x 3, z 4\n'                 # 2: unknown block
                'fill: lane, x 1..2, z 1, y WW\n')          # 3: unknown dimension
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'e.mason')
            with open(path, 'w') as f:
                f.write(HEAD + body)
            p = subprocess.run([sys.executable, '-m', 'blockrender.mason', 'check', path],
                               cwd=REPO, capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        lines = p.stderr.strip().splitlines()
        self.assertEqual(lines[-1], f'{path}: 3 errors')
        first = HEAD.count('\n')
        self.assertEqual([int(ln.split(':')[1]) for ln in lines[:-1]],
                         [first + 2, first + 4, first + 5])
        self.assertIn('"bsae"', lines[0])
        self.assertIn('"lantrn"', lines[1])
        self.assertIn('unknown dimension WW', lines[2])

    def test_errors_that_follow_from_a_failed_line_are_dropped(self):
        e = self.err(HEAD.replace('  H: 4, user: stated\n', '  H: 4\n  D: H + 1, derived\n')
                     + 'room shed: x 9..Q, z 1..3\non shed:\n  walls: height 3\n'
                       'label: Shed, at shed\nplace: lantern, at shed\nplace: lantrn, x 1, z 1\n')
        msgs = [m for _, _, m in e.problems]
        self.assertEqual(len(msgs), 3, msgs)
        self.assertIn('H: add where the number comes from', msgs[0])   # D, H uses: quiet
        self.assertIn('unknown dimension Q', msgs[1])                  # shed's lines: quiet
        self.assertIn('"lantrn"', msgs[2])

    # B7: the version line
    def test_version_line(self):
        r = compile_text(HEAD, path='t.mason')
        self.assertEqual((r.version, r.warnings), (1, []))
        r = compile_text(HEAD.replace('mason: 1\n', ''), path='t.mason')
        self.assertEqual(r.version, 1)
        self.assertEqual(len(r.warnings), 1)
        self.assertIn('no "mason: 1" line', r.warnings[0][1])
        self.assertIn('this compiler reads Mason 1', self.msg(HEAD.replace('mason: 1', 'mason: 2')))

    # B3: a legend heading groups entries; its words are added to each
    def test_legend_heading_groups_entries(self):
        body = ('room shop: x 2..6, z 3..5\n'
                'plan shop level 0:\n  legend:\n    #: wall\n'
                '    facing back:              # both stairs face the back\n'
                '      s: oak_stairs\n      #: leave\n      t: spruce_stairs, half top\n'
                '  grid:\n    #####\n    #s.t#\n    #####\n')
        with self.assertRaises(MasonError) as cm:            # "#" given twice: top and heading
            build(body)
        self.assertIn('legend key "#" is given twice', str(cm.exception))
        w = build(body.replace('      #: leave\n', '')).world
        self.assertEqual((w.get(3, 0, 4).name, w.get(3, 0, 4).props), ('oak_stairs',
                                                                      {'facing': '+z'}))
        self.assertEqual(w.get(5, 0, 4).props, {'facing': '+z', 'half': 'top'})
        self.assertIn('takes no value', self.msg(HEAD + body.replace('facing back:',
                                                                     'facing back: x')))


BACK = HEAD.replace('plot: 12 by 10, border 1\n', 'plot: 12 by 10, border 1\nfront: +z\n')
ROOM2 = 'room hut: x 2..7, z 3..7\n  walls: height H\n'


class TestReviewRoundTwo(unittest.TestCase):
    """Review round 2: one wall-counting rule (along), `default` for statements
    with nothing else to say, wall placement for clear and areas, `at A and B`,
    and where a multi-cell plan label points."""

    def err(self, body, head=HEAD):
        with self.assertRaises(MasonError) as cm:
            build(body, head)
        return cm.exception.text()

    def frames(self, r):
        return sorted((p, b.props.get('wall')) for p, b in r.world.blocks.items()
                      if b.name == 'lantern')

    # R1: along is the same wall block inside and out
    def test_along_is_the_same_inside_and_outside(self):
        for head, x, zin, zout in ((HEAD, 4, 4, 2), (BACK, 5, 6, 8)):
            r = build(ROOM2 + 'place: lantern, on hut.inside.front, along 2, up 2\n'
                              'place: lantern, on hut.front, along 2, up 2\n', head)
            # front -z: the front wall is z 3, its left end x 2 (along 0); front +z: the
            # front wall is z 7 and the house's left is +x, so along 0 is x 7
            self.assertEqual([p for p, _ in self.frames(r)], [(x, 2, zin), (x, 2, zout)]
                             if zin < zout else [(x, 2, zout), (x, 2, zin)])

    def test_side_walls_count_from_their_front_end(self):
        r = build(ROOM2 + 'place: lantern, on hut.inside.left, along 1, up 1\n'
                          'place: lantern, on hut.right, along 1, up 1\n')
        self.assertEqual(self.frames(r), [((3, 1, 4), '-x'), ((8, 1, 4), '-x')])
        r = build(ROOM2 + 'place: lantern, on hut.inside.left, along 1, up 1\n', BACK)
        self.assertEqual(self.frames(r), [((6, 1, 6), '+x')])   # left is +x, front end z 7
        self.assertIn('along 0: the inside of hut\'s left wall is along 1..3',
                      self.err(ROOM2 + 'place: lantern, on hut.inside.left, along 0, up 1\n'))
        r = build(ROOM2 + 'place: lantern, on hut.left, along 0, up 1\n')
        self.assertEqual(self.frames(r), [((1, 1, 3), '+x')])   # outside, by the corner

    def test_door_and_window_along_match_at(self):
        cases = [(HEAD, 'door: front, along 2', 'door: front, at 4'),
                 (HEAD, 'door: left, double, along 1', 'door: left, double, at 4'),
                 (BACK, 'door: front, along 2', 'door: front, at 5'),
                 (BACK, 'door: left, double, along 1', 'door: left, double, at 5'),
                 (HEAD, 'window: right, along 1 and 3, y 1', 'window: right, at 4 and 6, y 1'),
                 (BACK, 'window: back, along 1..2, y 1', 'window: back, at 6 and 5, y 1')]
        for head, a, b in cases:
            ra, rb = build(ROOM2 + '  ' + a + '\n', head), build(ROOM2 + '  ' + b + '\n', head)
            self.assertEqual(ra.hash(), rb.hash(), a)
        self.assertIn('along 5: hut\'s front wall is along 1..4',
                      self.err(ROOM2 + '  door: front, along 5\n'))
        self.assertIn('a double door takes along 4 and 5, but hut\'s front wall is along 1..4',
                      self.err(ROOM2 + '  door: front, double, along 4\n'))
        self.assertIn('one of "along N", "at N" or "centre"',
                      self.err(ROOM2 + '  door: front, along 2, at 4\n'))

    # R2: no empty heads
    def test_an_empty_frame_asks_for_default(self):
        head = HEAD.replace('  lane: gravel\n', '  lane: gravel\n  frame_post: oak_log\n'
                                                '  frame_plate: spruce_log\n')
        self.assertIn('"frame:" with nothing after the colon looks like a heading whose '
                      'indented lines are missing; write "frame: default"',
                      self.err(ROOM2 + '  frame:\n', head))
        a = build(ROOM2 + '  frame: default\n', head)
        b = build(ROOM2 + '  frame: posts oak_log, plate spruce_log\n', head)
        self.assertEqual(a.hash(), b.hash())
        self.assertEqual(a.world.get(2, 1, 3).name, 'oak_log')
        c = build(ROOM2 + '  frame: default, plate none\n', head)
        self.assertEqual(c.world.get(4, 4, 3).name, 'stone_bricks')   # no plate
        self.assertIn('write "shutters: default"', self.err(ROOM2 + '  shutters:\n'))

    # R3: clear / fill / areas by a wall, and at A and B
    def test_in_the_wall_and_at_two_places(self):
        r = build(ROOM2 + 'area hatch: in hut.front, along 1..4, up 1..2\n'
                          'clear: at hatch\n'
                          'place: oak_slab, half top, at hatch.bottom\n'
                          'place: lantern, in hut.front, along 1 and 4, up 2\n'
                          'area yard: x 2..7, z 0..2\n'
                          'place: fence, at yard.front-left and yard.front-right, height 2\n'
                          'label: Hatch, at hatch\n')
        w = r.world
        self.assertEqual([w.get(x, 1, 3).name for x in range(2, 8)],
                         ['stone_bricks'] + ['oak_slab'] * 4 + ['stone_bricks'])
        self.assertEqual([x for x in range(2, 8) if w.get(x, 2, 3) is None], [4, 5])
        self.assertEqual(w.get(3, 2, 3).props, {})                 # "in": no wall property
        self.assertEqual(sorted(p for p, b in w.blocks.items() if b.name == 'oak_fence'),
                         [(2, 0, 0), (2, 1, 0), (7, 0, 0), (7, 1, 0)])
        self.assertEqual(r.labels[0][1], (5.0, 2.0, 3.5))
        self.assertIn('"in" is the wall itself',
                      self.err(ROOM2 + 'clear: in hut.inside.front, along 1, up 1\n'))
        self.assertIn('"along" counts along a wall',
                      self.err(ROOM2 + 'clear: x 3, z 3, along 1\n'))

    # R4: a symbol on several cells points at the middle of the box round them
    def test_a_multi_cell_plan_label_points_at_the_middle(self):
        r = build('room shop: x 2..6, z 3..6\n'
                  'plan shop level 0:\n  legend:\n    #: wall\n    s: lantern\n'
                  '  grid:\n    #####\n    #s..#\n    #..s#\n    #####\n'
                  'label: Stools, at plan shop: s\n')
        # s at x 3, z 5 (back row) and x 5, z 4: the box x 3..5, z 4..5, level 0
        self.assertEqual(r.labels[0][1], (4.5, 0.5, 5.0))


SCRIPT = '''
import sys
sys.path.insert(0, {repo!r})
from blockrender.mason import compile_file
print(compile_file({path!r}).hash())
'''
FILES = [os.path.join(REPO, 'scenes', 'greymantle', f) for f in
         ('logging_hut.mason', 'market_stall.mason', os.path.join('tavern', 'tavern.mason'))]


class TestGameY(unittest.TestCase):
    """`game y: N`: the in-game Y of y 0. The blocks stay in Mason's frame; only
    the weathering is handed in-game positions, so a build weathers as it would
    at that height in the world."""

    def compile(self, extra=''):
        from unittest import mock
        from blockrender.mason import compiler
        from blockrender.mason.parts import Style
        seen = []

        def weatherer(world, seed):              # toy: crack the bricks on odd in-game rows
            for (x, y, z), b in list(world.blocks.items()):
                seen.append(y)
                if b.name == 'stone_bricks' and y % 2:
                    world.put(x, y, z, 'cracked_stone_bricks')

        def load(name, start, node=None):
            st = Style('toy')
            st.weatherer = weatherer
            return st
        body = 'room hut: x 1..4, z 1..4\n  walls: height 3\nweather: all\n'
        with mock.patch.object(compiler, 'load_style', load):
            r = compile_text(HEAD + extra + body, path='t.mason')
        return r, seen

    def test_default_is_zero_and_the_frame_does_not_move(self):
        r, seen = self.compile()
        self.assertEqual(r.game_y, 0)
        self.assertEqual(min(seen), 0)
        self.assertEqual({p[1] for p in r.world.blocks}, {0, 1, 2, 3})

    def test_weathering_sees_in_game_positions(self):
        r, seen = self.compile('game y: 93\n')
        self.assertEqual(r.game_y, 93)
        self.assertEqual(sorted(set(seen)), [93, 94, 95, 96])
        self.assertEqual({p[1] for p in r.world.blocks}, {0, 1, 2, 3})   # blocks stay put
        cracked = {p[1] for p, b in r.world.blocks.items() if b.name == 'cracked_stone_bricks'}
        self.assertEqual(cracked, {0, 2})        # in-game Y 93 and 95 are odd

    def test_takes_dimensions(self):
        r, _ = self.compile('game y: H + 89\n')   # H is 4
        self.assertEqual(r.game_y, 93)


def toy_style(weatherer=None):
    """A style with three wall recipes (blockrender/mason/walls.py), for the tests
    of recipes, stacked storeys, partitions and the weathering warning."""
    from blockrender.mason.parts import Style
    from blockrender.mason.walls import Recipe
    st = Style('toy')
    st.add_recipe(Recipe('stone', field='wall', footing='base', base='base',
                         top='polished_andesite', door_lintel='chiseled_stone_bricks'))
    st.add_recipe(Recipe('timber frame', field='calcite', footing='dark_oak_log',
                         top='dark_oak_log', posts='dark_oak_log', partition_posts=True,
                         laid_along=('footing', 'top'), corbels='dark_oak_stairs',
                         gable_post='dark_oak_log', window_lintel='spruce_planks',
                         window_sill='spruce_slab', jambs='stripped_spruce_log'))
    st.add_recipe(Recipe('plain', field='wall', bands={2: 'polished_andesite'},
                         weathers=False))
    if weatherer is not None:
        st.weatherer = weatherer
        st.weathers_by_position = True
    return st


def toy_build(body, style=None, head=HEAD):
    from unittest import mock
    from blockrender.mason import compiler
    st = style or toy_style()
    with mock.patch.object(compiler, 'load_style', lambda name, start, node=None: st):
        return compile_text(head + textwrap.dedent(body), path='t.mason')


def toy_err(body, style=None):
    with unittest.TestCase().assertRaises(MasonError) as cm:
        toy_build(body, style)
    return cm.exception.text()


class TestWallRecipes(unittest.TestCase):
    """`walls: <recipe>, height N`: each wall cell textured by its role."""

    def name(self, r, x, y, z):
        b = r.world.get(x, y, z)
        return b.name if b else None

    def test_rows_footing_base_field_top(self):
        r = toy_build('room hut: x 1..5, z 1..4\n  walls: stone, height 3\n')
        for x, z in ((1, 1), (3, 1), (5, 4), (1, 3)):
            self.assertEqual([self.name(r, x, y, z) for y in range(-1, 4)],
                             ['cobblestone', 'cobblestone', 'stone_bricks', 'stone_bricks',
                              'polished_andesite'])
        self.assertIsNone(r.world.get(3, 1, 2))                  # inside stays empty
        self.assertEqual(r.spaces['hut'].wall_top, 3)

    def test_old_form_is_unchanged(self):
        old = build('room hut: x 1..5, z 1..4\n  walls: height 3, base course base\n')
        new = toy_build('room hut: x 1..5, z 1..4\n  walls: height 3, base course base\n')
        self.assertEqual(old.hash(), new.hash())

    def test_line_overrides_the_recipe(self):
        r = toy_build('room hut: x 1..5, z 1..4\n'
                      '  walls: stone, height 3, base course none, footing none, top wall\n')
        self.assertIsNone(r.world.get(1, -1, 1))
        self.assertEqual({self.name(r, 1, y, 1) for y in range(4)}, {'stone_bricks'})

    def test_timber_corners_plate_and_sill_laid_along(self):
        r = toy_build('room hut: x 1..7, z 1..5\n  walls: timber frame, height 3\n')
        self.assertEqual(r.world.get(4, -1, 1).props, {'axis': 'x'})   # sill along the front
        self.assertEqual(r.world.get(1, -1, 3).props, {'axis': 'z'})   # and along the side
        self.assertEqual(r.world.get(1, 3, 1).props, {'axis': 'x'})    # plate: corners go with x
        self.assertEqual(r.world.get(1, 1, 1).name, 'dark_oak_log')    # corner post
        self.assertEqual(r.world.get(1, 1, 1).props, {})
        self.assertEqual(r.world.get(4, 1, 1).name, 'calcite')         # field

    def test_posts_at_and_every(self):
        r = toy_build('room hut: x 1..7, z 1..5\n  walls: timber frame, height 3, posts at x 4\n')
        self.assertEqual(self.name(r, 4, 1, 1), 'dark_oak_log')        # front and back walls
        self.assertEqual(self.name(r, 4, 1, 5), 'dark_oak_log')
        self.assertEqual(self.name(r, 1, 1, 3), 'calcite')
        r = toy_build('room hut: x 1..7, z 1..5\n  walls: timber frame, height 3, posts every 3\n')
        self.assertEqual([self.name(r, x, 1, 1) for x in range(1, 8)],
                         ['dark_oak_log', 'calcite', 'calcite', 'dark_oak_log', 'calcite',
                          'calcite', 'dark_oak_log'])

    def test_bands_and_no_posts_to_place(self):
        r = toy_build('room hut: x 1..5, z 1..4\n  walls: plain, height 3\n')
        self.assertEqual([self.name(r, 1, y, 1) for y in range(4)],
                         ['stone_bricks', 'stone_bricks', 'polished_andesite', 'stone_bricks'])
        self.assertIn('has no posts', toy_err('room hut: x 1..5, z 1..4\n'
                                              '  walls: plain, height 3, posts every 2\n'))

    def test_a_missing_role_says_so(self):
        from blockrender.mason.walls import Recipe
        st = toy_style()
        st.add_recipe(Recipe('daub', field='daub'))
        e = toy_err('room hut: x 1..5, z 1..4\n  walls: daub, height 3\n', st)
        self.assertIn('lays field "daub"', e)

    def test_recipe_lintels_jambs_and_sill(self):
        r = toy_build("""\
            room hut: x 1..7, z 1..5
              walls: stone, height 4
              door: front, at 3
              door: back, at 3, lintel none
            room loft: x 1..7, y 8, z 1..5
              walls: timber frame, height 4
              window: front, at 3, wide 2, up 1..2
            """)
        self.assertEqual(self.name(r, 3, 2, 1), 'chiseled_stone_bricks')
        self.assertEqual(self.name(r, 3, 2, 5), 'stone_bricks')
        self.assertEqual([self.name(r, x, 9, 1) for x in (2, 3, 4, 5)],
                         ['stripped_spruce_log', 'glass_pane', 'glass_pane',
                          'stripped_spruce_log'])
        self.assertEqual(self.name(r, 3, 11, 1), 'spruce_planks')     # lintel over y 9..10
        self.assertEqual(self.name(r, 4, 8, 1), 'spruce_slab')        # sill under

    def test_weathers_false_is_left_plain(self):
        def crack(world, seed):
            for p, b in list(world.blocks.items()):
                if b.name == 'stone_bricks':
                    world.put(*p, 'cracked_stone_bricks')
        st = toy_style(crack)
        r = toy_build('game y: none\nroom a: x 1..4, z 1..4\n  walls: plain, height 2\n'
                      'room b: x 6..9, z 1..4\n  walls: stone, height 2\nweather: all\n', st)
        self.assertEqual(self.name(r, 1, 0, 1), 'stone_bricks')
        self.assertEqual(self.name(r, 6, 1, 1), 'cracked_stone_bricks')


class TestStackedStoreys(unittest.TestCase):
    BODY = """\
        room ground: x 1..7, z 2..6
          walls: stone, height 3
        room upper: above ground, jetty front 1
          floor: oak_planks
          walls: timber frame, height 3, posts at x 4
          ceiling: spruce_planks
        """

    def test_above_takes_y_and_the_jetty_moves_the_wall(self):
        r = toy_build(self.BODY)
        up = r.spaces['upper']
        self.assertEqual((up.box.x0, up.box.x1, up.box.y0, up.box.z0, up.box.z1),
                         (1, 7, 5, 1, 6))
        self.assertEqual(r.world.get(4, 4, 3).name, 'oak_planks')     # floor layer = top + 1
        self.assertEqual(r.world.get(4, 4, 1).name, 'dark_oak_log')   # the sill over the jetty
        self.assertEqual(r.world.get(4, 8, 3).name, 'spruce_planks')  # ceiling at the plate row

    def test_corbels_under_the_jettied_posts(self):
        r = toy_build(self.BODY)
        corbels = sorted(p for p, b in r.world.blocks.items() if b.name == 'dark_oak_stairs')
        self.assertEqual(corbels, [(1, 3, 1), (4, 3, 1), (7, 3, 1)])
        self.assertEqual(r.world.get(4, 3, 1).props, {'facing': '+z', 'half': 'top'})

    def test_errors(self):
        self.assertIn('no room of that name', toy_err('room up: above cellar\n'))
        self.assertIn('no walls: line yet', toy_err('room a: x 1..4, z 1..4\n'
                                                    'room b: above a\n'))
        self.assertIn('juts out over the room below',
                      toy_err('room a: x 1..4, z 1..4, jetty front 1\n'))


class TestPartitions(unittest.TestCase):
    BODY = """\
        room loft: x 1..9, z 1..7
          walls: timber frame, height 4
          partition: z 5
            door: front, at 3 and 7
          partition: x 5, z 1..5
        """

    def test_cells_junctions_and_height(self):
        r = toy_build(self.BODY)
        sp = r.spaces['loft']
        along = {(x, z) for x, y, z in sp.partitions if z == 5}
        self.assertEqual(along, {(x, 5) for x in range(2, 9)})
        across = sorted({z for x, y, z in sp.partitions if x == 5})
        self.assertEqual(across, [2, 3, 4, 5])                     # z 5 is the first wall's
        self.assertEqual({y for _, y, _ in sp.partitions}, {0, 1, 2, 3})   # under the plate
        self.assertEqual(r.world.get(5, 1, 3).name, 'calcite')

    def test_doors_in_a_partition(self):
        r = toy_build(self.BODY)
        for x in (3, 7):
            b = r.world.get(x, 0, 5)
            self.assertEqual((b.name, b.props['facing'], b.props['half']), ('oak_door', '-z', 'lower'))
        self.assertEqual(len(r.spaces['loft'].partition_doors), 2)
        self.assertEqual(r.spaces['loft'].doors, [])
        e = toy_err('room loft: x 1..9, z 1..7\n  walls: timber frame, height 4\n'
                    '  partition: z 5\n    door: left, at 3\n')
        self.assertIn('faces across it', e)

    def test_posts_where_a_partition_meets_the_wall(self):
        r = toy_build(self.BODY)
        self.assertEqual(r.world.get(1, 2, 5).name, 'dark_oak_log')   # z 5 meets both sides
        self.assertEqual(r.world.get(9, 2, 5).name, 'dark_oak_log')
        self.assertEqual(r.world.get(5, 2, 1).name, 'dark_oak_log')   # x 5 meets the front
        self.assertEqual(r.world.get(5, 4, 1).props, {'axis': 'x'})   # the plate stays
        self.assertEqual(r.world.get(5, 2, 7).name, 'calcite')        # nothing meets the back

    def test_partition_block_defaults_and_errors(self):
        r = toy_build('room a: x 1..6, z 1..6\n  walls: stone, height 3\n  partition: x 3\n')
        self.assertEqual(r.world.get(3, 1, 3).name, 'stone_bricks')   # the walls' field
        r = toy_build('room a: x 1..6, z 1..6\n  walls: stone, height 3\n'
                      '  partition: oak_planks, x 3, height 1\n')
        self.assertEqual(r.world.get(3, 0, 3).name, 'oak_planks')
        self.assertIsNone(r.world.get(3, 1, 3))
        self.assertIn('say where', toy_err('room a: x 1..6, z 1..6\n  walls: stone, height 3\n'
                                           '  partition: oak_planks\n'))
        self.assertIn('not inside', toy_err('room a: x 1..6, z 1..6\n  walls: stone, height 3\n'
                                            '  partition: x 6\n'))


class TestRoofOverhangs(unittest.TestCase):
    def roof_box(self, line):
        r = toy_build(f'room a: x 2..8, z 2..6\n  walls: timber frame, height 3\n  roof: {line}\n')
        return r, r.spaces['a'].roof_box

    def test_eaves_and_verges(self):
        _, b = self.roof_box('gable, ridge along x, overhang 1')
        self.assertEqual((b.x0, b.x1, b.z0, b.z1), (1, 9, 1, 7))
        _, b = self.roof_box('gable, ridge along x, overhang eaves 2, verges 0')
        self.assertEqual((b.x0, b.x1, b.z0, b.z1), (2, 8, 0, 8))
        _, b = self.roof_box('gable, ridge along x, overhang 1, verges 3')
        self.assertEqual((b.x0, b.x1, b.z0, b.z1), (-1, 11, 1, 7))
        self.assertIn('only a gable has verges',
                      toy_err('room a: x 2..8, z 2..6\n  walls: stone, height 3\n'
                              '  roof: hip, verges 1\n'))

    def test_gable_ends_from_a_recipe_get_a_king_post(self):
        r, _ = self.roof_box('gable, ridge along x, gable ends timber frame')
        self.assertEqual(r.world.get(2, 5, 4).name, 'dark_oak_log')   # ridge row z 4
        self.assertEqual(r.world.get(2, 5, 4).props, {'axis': 'y'})
        self.assertEqual(r.world.get(2, 4, 3).name, 'calcite')


class TestWeatherWarning(unittest.TestCase):
    def warnings(self, extra):
        st = toy_style(lambda world, seed: None)
        r = toy_build(extra + 'room a: x 1..4, z 1..4\n  walls: stone, height 2\nweather: all\n', st)
        return [m for _, m in r.warnings if 'game y' in m]

    def test_warns_without_game_y(self):
        self.assertEqual(len(self.warnings('')), 1)
        self.assertEqual(self.warnings('game y: 93\n'), [])
        self.assertEqual(self.warnings('game y: none\n'), [])

    def test_game_y_none_is_zero(self):
        st = toy_style(lambda world, seed: None)
        r = toy_build('game y: none\nroom a: x 1..4, z 1..4\n  walls: stone, height 2\n', st)
        self.assertEqual(r.game_y, 0)


class TestRoomCutaway(unittest.TestCase):
    BODY = """\
        views: up = cutaway room loft
        room hall: x 1..7, z 1..5
          walls: stone, height 3
        room loft: above hall
          walls: timber frame, height 3
          partition: x 4
          place: red_bed, part foot, facing front, x 2, y 5, z 3
          place: candle, x 2, y 6, z 2
        """

    def test_cuts_walls_to_one_row_and_keeps_the_floor(self):
        from blockrender.mason.views import cutaway_room, cutaway_world
        r = toy_build(self.BODY)
        sp = cutaway_room(r, ['cutaway', 'room', 'loft'])
        w = cutaway_world(r.world, sp)
        self.assertEqual(max(y for _, y, _ in w.blocks), 6)
        self.assertIsNotNone(w.get(1, 5, 1))                  # walls one row high
        self.assertIsNone(w.get(1, 6, 1))
        self.assertIsNone(w.get(4, 6, 3))                     # the partition too
        self.assertIsNotNone(w.get(2, 6, 2))                  # the candle stays
        self.assertIsNotNone(w.get(2, 5, 3))                  # and the bed
        self.assertIsNotNone(w.get(4, 2, 1))                  # the hall below untouched

    def test_unknown_room_is_a_check_error(self):
        e = toy_err(self.BODY.replace('cutaway room loft', 'cutaway room attic'))
        self.assertIn('no room "attic"', e)


class TestDeterminism(unittest.TestCase):
    def test_compile_twice_same_hash(self):
        a = compile_text(HUT, path='t.mason')
        b = compile_text(HUT, path='t.mason')
        self.assertEqual(a.hash(), b.hash())
        self.assertEqual(a.canonical(), b.canonical())

    def test_hash_changes_with_the_build(self):
        a = compile_text(HUT, path='t.mason')
        b = compile_text(HUT.replace('height H', 'height H + 1'), path='t.mason')
        self.assertNotEqual(a.hash(), b.hash())

    def test_same_hash_in_fresh_processes(self):
        """Each file compiles to the same blocks in processes with different hash seeds:
        the test hut, and the greymantle examples where they exist."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            hut = os.path.join(d, 'hut.mason')
            with open(hut, 'w') as f:
                f.write(HUT)
            self._fresh([hut] + [p for p in FILES if os.path.exists(p)])

    def _fresh(self, paths):
        for path in paths:
            out = set()
            for seed in ('0', '1', '12345'):
                env = dict(os.environ, PYTHONHASHSEED=seed)
                p = subprocess.run([sys.executable, '-c', SCRIPT.format(repo=REPO, path=path)],
                                   env=env, capture_output=True, text=True, check=True)
                out.add(p.stdout.strip())
            self.assertEqual(len(out), 1, f'{path}: {out}')


if __name__ == '__main__':
    unittest.main()
