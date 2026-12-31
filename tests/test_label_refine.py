"""Labels moved to the column that keeps their leaders tidy (render.refine_sides),
the label-report tool, and where Mason's window, storey and walls labels point."""
import json
import os
import tempfile
import unittest

from blockrender.render import L, Label, leader_crossings, ortho, refine_sides, render
from blockrender.world import World

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def wall():
    w = World()
    w.fill(0, 0, 0, 20, 10, 0, 'stone_bricks')
    return w


def draw(labels, refine, world=None, path=None):
    lay = []
    with tempfile.TemporaryDirectory() as d:
        p = path or os.path.join(d, 'a.png')
        render(world or wall(), ortho('front'), p, labels=labels, layout=lay, min_long_side=900, refine=refine)
        data = open(p, 'rb').read()
    return lay, data


class Refine(unittest.TestCase):
    def test_a_free_label_leaves_the_column_across_the_building(self):
        labs = [Label('far right point', (1.5, 5.5, 0), 'left', True), L('a', (19.5, 2.5, 0), side='left')]   # +x drawn leftward
        fixed, _ = draw(labs, False)
        moved, _ = draw(labs, True)
        self.assertEqual(fixed[0].side, 'left')
        side = {lead.text: lead.side for lead in moved}
        self.assertEqual(side['far right point'], 'right')
        self.assertEqual(side['a'], 'left')
        self.assertLess(sum(lead.over for lead in moved), sum(lead.over for lead in fixed))

    def test_a_label_not_free_keeps_its_side(self):
        lay, _ = draw([L('pinned', (1.5, 5.5, 0), side='left')], True)
        self.assertEqual(lay[0].side, 'left')

    def test_crossings_mode_moves_only_to_untangle(self):
        labs = [Label('far right point', (1.5, 5.5, 0), 'left', True)]
        lay, _ = draw(labs, 'crossings')                 # nothing crosses: the side the scene chose stays
        self.assertEqual(lay[0].side, 'left')

    def test_crossing_leaders_from_both_columns_untangle(self):
        # left label to a point far right, right label to a point far left: the leaders cross
        # (seen from the front +x runs to the left, so the far right is low x)
        # (each a label in three pieces, so the leaders fan out and cross in the middle)
        labs = ([Label(f'to the right {i}', (2.5, 5.5, 0), 'left', True) for i in range(3)]
                + [Label(f'to the left {i}', (19.5, 5.5, 0), 'right', True) for i in range(3)])
        before, _ = draw(labs, False)
        after, _ = draw(labs, 'crossings')
        self.assertGreater(leader_crossings(before), 0)
        self.assertEqual(leader_crossings(after), 0)

    def test_columns_never_grow_past_rows_max(self):
        import numpy as np
        labs = [Label(f'l{i}', (0, 0, 0), 'left', True) for i in range(3)]
        labs = [Label(lb.text, (100 + i, 50 + 10 * i), lb.side, True) for i, lb in enumerate(labs)]
        targets = [lb.at for lb in labs]               # canvas points: all far right of the left column
        mask = np.zeros((200, 200), bool)
        sides = refine_sides(labs, ['left'] * 3, targets, mask, {'left': 0, 'right': 150}, 0, 200, 20, 5,
                             rows_max=3)
        self.assertEqual(sides, ['left'] * 3)          # nothing to gain: the right column is no nearer
        mask[:, 10:140] = True                           # the building between: every leader over it
        sides = refine_sides(labs, ['left'] * 3, targets, mask, {'left': 0, 'right': 150}, 0, 200, 20, 5,
                             rows_max=2)
        self.assertLessEqual(sides.count('right'), 2)
        self.assertGreater(sides.count('right'), 0)

    def test_the_same_labels_give_the_same_bytes(self):
        labs = [Label(f'label {i}', (x, y, 0), 'left' if x < 10 else 'right', True)
                for i, (x, y) in enumerate([(19.5, 9.5), (0.5, 1.5), (12.5, 4.5), (3.5, 8.5), (17.5, 0.5)])]
        _, a = draw(labs, True)
        _, b = draw(labs, True)
        self.assertEqual(a, b)


def build(rel):
    from blockrender.mason.cli import prepare
    return prepare(os.path.join(REPO, rel), {'exports': False})


class MasonPoints(unittest.TestCase):
    def test_window_row_labels_aim_at_the_window_middle(self):
        b, _, vs = build('tests/fixtures/mason/keep_tiers.mason')
        from blockrender.mason import labels as T                  # the labels as said, before their captions
        rows = [lb for lb in T.labels(b, 'front') if lb.text.startswith('Front window at row')]
        self.assertTrue(rows)
        for lb in rows:
            y = int(lb.text.split('(y = ')[1].rstrip(')'))
            self.assertEqual(lb.at[1], y + 4)            # 8 tall: the middle, not the sill below it

    def test_storeys_point_on_a_block_of_a_round_tower(self):
        import math
        b, _, vs = build('scenes/examples/mason/step90b_stairs_up_to_the_roof.mason.yaml')
        from blockrender.mason import labels as T
        lb = next(lb for lb in T.labels(b, 'iso') if lb.text.startswith('storeys'))
        x, y, z = lb.at
        self.assertIn((math.floor(x), math.floor(y), math.floor(z)), b.world)

    def test_upstairs_windows_on_their_own_storeys_face(self):
        b, _, vs = build('scenes/examples/mason/step33_windows_upstairs.mason.yaml')
        iso = next(v for v in vs if v.name == 'iso')
        lb = next(lb for lb in iso.labels if lb.text.startswith('Upstairs'))
        self.assertEqual(lb.at[2], b.box.storey_box(1).z0)   # the jettied storey's front, not a side wall

    def test_walls_close_up_cuts_through_the_ground_storeys_windows(self):
        from blockrender.mason.pictures import walls_cut
        b, _, vs = build('tests/fixtures/mason/keep_tiers.mason')
        self.assertEqual(walls_cut(b), (6, 'windows'))   # the base tier's lowest slits, not y = 1
        walls = next(v for v in vs if v.name == 'walls')
        self.assertEqual(walls.options['clip'], {'y': (6, 6)})
        b, _, _ = build('scenes/examples/mason/step109_thick_walls.mason.yaml')
        self.assertEqual(walls_cut(b)[1], 'door and windows')

    def test_standard_views_are_free_to_move(self):
        _, _, vs = build('scenes/examples/mason/step126_hip_roof_on_the_deck.mason.yaml')
        iso = next(v for v in vs if v.name == 'iso')
        self.assertTrue(all(lb.free for lb in iso.labels))
        top = next(v for v in vs if v.name == 'top')
        self.assertFalse(any(lb.free for lb in top.labels))


class Report(unittest.TestCase):
    def test_rows_totals_and_compare(self):
        from blockrender.tools import label_report
        f = os.path.join(REPO, 'scenes/examples/mason/step01_box.mason.yaml')
        if not os.path.exists(f):
            f = label_report.files([os.path.join(REPO, 'scenes/examples/mason')])[0]
        rows = label_report.report([f], 'iso', jobs=1)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual(r['view'], 'iso')
        self.assertGreater(r['labels'], 0)
        self.assertEqual(label_report.totals(rows)['labels'], r['labels'])
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, 'r.json')
            import contextlib
            import io
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                label_report.main([f, '--views', 'iso', '--jobs', '1', '--json', j])
                label_report.main([f, '--views', 'iso', '--jobs', '1', '--compare', j, '--quiet'])
            self.assertEqual(json.load(open(j)), rows)       # the same file, the same numbers
            self.assertIn('before: 1 pictures', out.getvalue())


if __name__ == '__main__':
    unittest.main()
