"""Tests for a spire in stages (blockrender/mason/roof.py; `roof: spire,
deepslate tiles, in stages of 1, 2 and 3 rows, the first 1 out, chamfers
4, 3 and 3`, and the YAML `stages:` list): steps 124 and 124b, the ward
keep's pyramid and the enchanting tower's spire.

    python -m pytest -q tests/test_mason_stages.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_file, compile_text   # noqa: E402
from blockrender.mason.to_mason import to_mason   # noqa: E402
from blockrender.mason.roof import deck_spire_square                   # noqa: E402

STEPS = os.path.join(ROOT, 'scenes', 'examples', 'mason')
GREY = os.path.join(ROOT, 'scenes', 'greymantle')
HOUSE = 'site: 1x1 chunks\nbox: 7 wide, 7 deep, 4 tall\nwalls: stone bricks\n'


def row(w, y):
    return {(x, z): b.name for (x, yy, z), b in w.items() if yy == y and b.name != 'air'}


class Step124SpireInStages(unittest.TestCase):
    def setUp(self):
        self.b = compile_file(os.path.join(STEPS, 'step124_spire_in_stages.mason.yaml'))

    def test_the_stages(self):
        self.assertEqual(self.b.roof.stages, ((1, -1, 4), (2, 0, 3), (3, 1, 3), (3, 2, 2), (3, 3, 2), (3, 4, 1),
                                              (3, 5, 0)))

    def test_the_first_stage_on_the_floors_top_row(self):
        x, w = self.b.box, self.b.world
        eave = row(w, x.top)                                # the floor under the roof's row
        self.assertEqual(min(c[0] for c in eave), x.x0 - 1)   # 1 out
        self.assertEqual(w.get(x.x0 + 5, x.top, x.z0 - 1).name, 'deepslate_tile_stairs')
        self.assertEqual(w.get(x.x0 + 5, x.top, x.z0 + 5).name, 'spruce_planks')   # the floor inside

    def test_each_stage_its_rows_and_widths(self):
        x, w = self.b.box, self.b.world
        y, widths = x.top, []
        for rows, _, _ in self.b.roof.stages:
            xs = [c[0] for c in row(w, y)]
            widths.append(max(xs) - min(xs) + 1)
            y += rows
        self.assertEqual(widths, [13, 11, 9, 7, 5, 3, 1])
        self.assertEqual(self.b.roof.ridge_y, x.top + 18 - 1)   # 18 rows, the point the last
        self.assertEqual(len(row(w, x.top + 9)), 12)       # the 5-wide stage cut 2 in: 13 cells, its middle hollow

    def test_same_as_the_line(self):
        path = os.path.join(STEPS, 'step88_round_plan.mason.yaml')
        text = to_mason(open(path).read(), path)                  # step 88 in Mason lines
        text = (text.replace('box: 9 wide, 9 deep', 'box: 11 wide, 11 deep').replace('plan: round', 'plan: octagon')
                .replace('floor: spruce', 'floor: spruce, under the roof')
                .replace('roof: spire, deepslate tiles', 'roof: spire, deepslate tiles, in stages of 1, 2, 3, 3, '
                         '3, 3 and 3 rows, the first 1 out, chamfers 4, 3, 3, 2, 2, 1 and 0'))
        a = compile_text(text)
        self.assertEqual(a.roof.stages, self.b.roof.stages)
        self.assertEqual(dict(a.world.items()).keys(), dict(self.b.world.items()).keys())


class Step124bDeckSpireInStages(unittest.TestCase):
    def test_three_stages_of_three_rows(self):
        b = compile_file(os.path.join(STEPS, 'step124b_deck_spire_in_stages.mason.yaml'))
        r, w = b.roof, b.world
        self.assertEqual(r.stages, ((3, 0, None), (3, 1, None), (3, 2, None)))
        x0, z0, d = deck_spire_square(b.box.storey_box(b.box.storeys - 1), r)
        y = r.ridge_y + r.drum + 1                          # the first stage on the drum, no eave
        self.assertEqual([w.get(x0, y + k, z0 + 3).name for k in range(3)],
                         ['deepslate_tiles', 'deepslate_tiles', 'deepslate_tile_stairs'])
        self.assertIsNone(w.get(x0 - 1, y, z0 + 3))
        self.assertEqual(r.spire_top, y + 8)
        self.assertEqual(len(row(w, r.spire_top)), 9)       # a flat 3 x 3 top


class GreymantleSpires(unittest.TestCase):
    def test_the_keeps_pyramid_to_the_pythons_row(self):
        b = compile_file(os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'keep_tiers.mason'))
        self.assertEqual(b.roof.spire_top, 97)              # IRON_Y 98 - 1
        self.assertEqual(len(row(b.world, 86)), 144)        # 12 x 12 from PYR_Y 86, no eave

    def test_the_enchanting_towers_point(self):
        b = compile_file(os.path.join(ROOT, 'tests', 'fixtures', 'mason', 'enchant_tower_form.mason'))
        self.assertEqual(b.roof.ridge_y, 41)
        self.assertEqual(len(row(b.world, 24)), 129)        # the eave on the floor's top row, 13 wide


class Refused(unittest.TestCase):
    def test_refused(self):
        for line, words in (('roof: gable, oak, in stages of 3 and 2 rows', 'only a spire'),
                            ('roof: spire, oak, in stages of 3 and 2 rows, 3 rows a ring', 'rows a ring'),
                            ('roof: spire, oak, flush, in stages of 3 and 2 rows', 'no eave'),
                            ('roof: spire, oak, in stages of 2, 2, 2, 2 and 2 rows', 'stage 5 would be'),
                            ('roof: spire, oak, in stages of 3 and 2 rows, chamfers 1 and 1', 'octagon'),
                            ('roof: spire, oak, in stages of 3 and 2 rows, stepping in 1 and 2', 'one for all'),
                            ('roof: spire, oak, the first 1 out', "spire's stages"),
                            ('roof: spire, oak, in stages of 0 rows', '1 to 12')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, words):
                compile_text(HOUSE + line + '\n')

    def test_yaml_stage_mistakes(self):
        head = 'buildings:\n  - box: {wide: 7, deep: 7, tall: 4}\n    roof:\n      style: spire\n      stages:\n'
        for items, words in (('        - {rows: 2}\n        - {rows: 1, out: 1}\n', 'only the first'),
                             ('        - {rows: 2, up: 1}\n', 'not a part of a stage'),
                             ('        - {in: 1}\n', 'says its rows'),
                             ('        - {rows: 2, chamfer: 2}\n        - {rows: 1}\n', 'every stage a chamfer')):
            with self.subTest(items), self.assertRaisesRegex(MasonError, words):
                compile_text(head + items, 'h.mason.yaml')


if __name__ == '__main__':
    unittest.main()
