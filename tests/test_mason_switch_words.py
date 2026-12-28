"""Mason words and picture settings added to switch the watch tower, the apiary and
the timber covered bridge to Mason: the yard's things (a well, a row of things N
times N apart, logs lying, a block on a base, tall flowers), flower beds, a ladder,
bands at the top of a floor, quoins every other few rows from the foot, a dressed
door, gate posts, lintel and lanterns, corner pinnacles, low pinnacles, a brazier, a
ridge beam, a hip roof's finial, piers wider with cutwaters and caps, no piers,
ends, stringers, a dry gully, braces and tie beams; and the sidecar's files, cuts,
front_scale, placement note and Mason compare, the plans and the cutaway.

    python -m pytest -q tests/test_mason_switch_words.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import MasonError, compile_text   # noqa: E402
from blockrender.mason.cli import outputs, settings     # noqa: E402
from blockrender.mason.furniture import read_furniture  # noqa: E402
from blockrender.mason.load import load                  # noqa: E402
from blockrender.mason.pictures import brief, plan       # noqa: E402
from blockrender.render import L                         # noqa: E402

SITE = 'site: 1x1 chunks\n'
HOUSE = 'at: 7 from left, 7 from front\nbox: 7 wide, 7 deep, 5 tall\n'


def names(b, n):
    return sorted(p for p, k in b.world.items() if k.name == n)


class Things(unittest.TestCase):
    def test_a_well(self):
        b = compile_text(SITE + 'yard: grass\nthings: well, 2 from left, 2 from front, water 3 deep\n' + HOUSE)
        self.assertEqual(names(b, 'water'), [(3, y, 3) for y in (-3, -2, -1)])
        self.assertIsNone(b.world.get(3, 0, 3))                             # its open mouth
        self.assertEqual(b.world.get(2, 0, 2).name.removeprefix('mossy_'), 'cobblestone')
        self.assertEqual(names(b, 'chain'), [(3, 2, 3)])

    def test_a_row_times_apart_and_its_mistakes(self):
        t = read_furniture('t', 1, 'lantern, 3 from left, 1 from front, 5 times, 8 apart')
        self.assertEqual((t.times, t.apart), (5, 8))
        b = compile_text(SITE + 'yard: grass\nthings: barrel, 1 from left, 1 from front, 3 times, 4 apart\n' + HOUSE)
        self.assertEqual(names(b, 'barrel'), [(1, 0, 1), (5, 0, 1), (9, 0, 1)])
        with self.assertRaises(MasonError) as e:
            compile_text(SITE + HOUSE + 'furniture: barrel, 0 from left, 0 from front, 3 times, 4 apart\n')
        self.assertIn('number 3 of the 3', str(e.exception))

    def test_logs_lying_a_block_on_a_base_and_tall_flowers(self):
        b = compile_text(SITE + 'yard: grass\n'
                         'things: spruce log, 1 from left, 1 from front, 2 deep, lying front to back\n'
                         'things: barrel, 12 from left, 1 from front, on stone bricks\n'
                         'things: lilac, 1 from left, 13 from front\n' + HOUSE)
        self.assertEqual(b.world.get(1, 0, 2).props.get('axis'), 'z')
        self.assertEqual(b.world.get(12, 0, 1).name, 'stone_bricks')
        self.assertEqual(b.world.get(12, 1, 1).name, 'barrel')
        self.assertEqual([b.world.get(1, y, 13).props.get('half') for y in (0, 1)], ['lower', 'upper'])

    def test_a_well_is_for_the_yard(self):
        with self.assertRaises(MasonError):
            compile_text(SITE + HOUSE + 'furniture: well, 0 from left, 0 from front\n')


class FlowersLadderBandsQuoins(unittest.TestCase):
    def test_flower_beds_take_each_kind_in_turn(self):
        b = compile_text(SITE + 'yard: grass\nflowers: 1 from left, 1 from front, 4 wide, 1 deep, dandelion, poppy, '
                         '2 each\n' + HOUSE)
        self.assertEqual([b.world.get(x, 0, 1).name for x in range(1, 5)], ['dandelion'] * 2 + ['poppy'] * 2)

    def test_a_ladder_to_the_roof(self):
        b = compile_text(SITE + HOUSE + 'storeys: 2\nfloor: stone bricks, stone bricks under the roof\nroof: flat, stone bricks, parapet\n'
                         'ladder: back right, to the roof\n')
        xs = {(x, z) for x, _, z in names(b, 'ladder')}
        self.assertEqual(xs, {(b.box.x1 - 1, b.box.z1 - 1)})
        self.assertGreaterEqual(max(y for _, y, _ in names(b, 'ladder')), b.box.top - 1)
        with self.assertRaises(MasonError):
            compile_text(SITE + HOUSE + 'ladder: back right\n')                  # one storey: nowhere to climb

    def test_bands_at_the_top_of_each_floor_between_storeys(self):
        b = compile_text(SITE + HOUSE + 'storeys: 3\nwalls: stone bricks, deepslate brick band 1 high at the top '
                         'of every floor between storeys\nroof: flat, stone bricks\n')
        x = b.box
        rows = sorted({y for (px, y, pz), k in b.world.items() if k.name == 'deepslate_bricks' and px == x.x0})
        self.assertEqual(rows, [x.storey_base(1) - 1, x.storey_base(2) - 1])

    def test_a_dressed_door(self):
        b = compile_text(SITE + HOUSE + 'door: front, polished diorite jambs, chiseled stone bricks head, '
                         'torches either side\n')
        d, x = b.door.at['front'][0], b.box
        self.assertEqual(b.world.get(d - 1, 0, x.z0).name, 'polished_diorite')
        self.assertEqual(b.world.get(d, 2, x.z0).name, 'chiseled_stone_bricks')
        self.assertTrue(any(k.name == 'wall_torch' or k.name == 'torch' for _, k in b.world.items()))


class YardAndRoof(unittest.TestCase):
    def test_gate_posts_lintel_lanterns_and_corner_pinnacles(self):
        b = compile_text(SITE + 'yard: walled, 3 tall, crenellated, gate, deepslate bricks 4 tall gate posts, gate lintel of '
                         'dark oak log, gate lanterns, corner pinnacles of polished diorite with lanterns\n' + HOUSE)
        gx = [x for x, _ in b.yard.gap]
        self.assertEqual(b.world.get(gx[0] - 1, 3, 0).name, 'deepslate_bricks')
        self.assertEqual(b.world.get(gx[len(gx) // 2], 4, 0).name, 'dark_oak_log')
        self.assertEqual(b.world.get(0, 4, 0).name, 'polished_diorite')   # on the corner merlon
        self.assertEqual(b.world.get(0, 5, 0).name, 'lantern')

    def test_low_pinnacles_a_brazier_and_a_ridge_beam(self):
        b = compile_text(SITE + HOUSE + 'roof: flat, stone bricks, parapet, crenellated, corner pinnacles of polished diorite '
                         'with lanterns, low pinnacles, a brazier at the front left\n')
        self.assertEqual(len(names(b, 'campfire')), 1)
        self.assertEqual(len(names(b, 'hay_block')), 1)
        g = compile_text(SITE + HOUSE + 'roof: gable, dark oak, ridge beam of dark oak planks\n')
        self.assertTrue(names(g, 'dark_oak_planks'))

    def test_a_hip_roof_topped(self):
        b = compile_text(SITE + HOUSE + 'roof: hip, deepslate tiles, flush, solid, topped with spruce fence\n')
        (fx, fy, fz), = names(b, 'spruce_fence')
        self.assertEqual(b.world.get(fx, fy - 1, fz).name, 'deepslate_tiles')   # on a full block at the point


class Bridges(unittest.TestCase):
    BRIDGE = ('site: 2x1 chunks\nground: river 11 wide, 3 deep, banks 3 high{dry}\n'
              'at: 5 from left, 5 from front\nbridge: 17 long, 5 wide, 4 high\n'
              'walls: stone bricks, cobblestone at the foot\nfloor: spruce\n')

    def test_no_piers_ends_and_stringers(self):
        b = compile_text(self.BRIDGE.format(dry='') + 'piers: 0, 3 thick, 1 wider\n'
                         'ends: 1 wider, stone brick slab caps, steps\nstringers: stripped spruce log\n')
        self.assertEqual(b.piers.spans, [])
        self.assertEqual(b.world.get(5, 3, 4).name, 'stone_brick_slab')       # the wider end's cap
        self.assertEqual(b.world.get(4, 3, 7).name, 'stone_brick_stairs')     # the step
        self.assertEqual(b.world.get(12, 2, 7).name, 'stripped_spruce_log')   # the stringer over the span

    def test_piers_wider_with_cutwaters_and_caps(self):
        b = compile_text(self.BRIDGE.format(dry='').replace('17 long', '31 long')
                         .replace('river 11', 'river 25').replace('2x1', '3x1') + 'piers: 1, 3 thick, 1 wider, cutwaters, dark oak log caps, set into the bed\n')
        (p0, p1), = b.piers.spans
        mid = (p0 + p1) // 2
        self.assertEqual(b.world.get(mid, 1, 4).name, 'dark_oak_log')       # the cap, a block wider
        self.assertEqual(b.world.get(mid, 0, 3).name, 'stone_brick_stairs')   # the cutwater's nose
        self.assertEqual(b.world.get(mid, -4, 7).name.removeprefix('mossy_'), 'cobblestone')   # set into the bed
        with self.assertRaises(MasonError):
            compile_text(self.BRIDGE.format(dry='') + 'piers: 1, 2 thick, cutwaters\n')   # no middle to point

    def test_a_dry_gully(self):
        b = compile_text(self.BRIDGE.format(dry=', dry') + 'piers: 0, 3 thick\n')
        self.assertFalse(names(b, 'water'))
        self.assertEqual(b.world.get(14, -3, 0).name, 'grass_block')

    def test_braces_and_tie_beams(self):
        b = compile_text(SITE + 'box: 9 wide, 5 deep, 4 tall\nwalls: open, dark oak log beam, stripped spruce '
                         'log posts every 4, braced with spruce, tie beams\nroof: gable, dark oak\n')
        x = b.box
        brace = b.world.get(x.x0 + 1, x.top - 1, x.z0)     # under the beam, at y = top
        self.assertEqual((brace.name, brace.props.get('half')), ('spruce_stairs', 'top'))
        self.assertEqual(b.world.get(x.x0 + 4, x.top + 1, x.z0 + 2).name, 'dark_oak_log')   # the tie, a row over
        with self.assertRaises(MasonError):
            compile_text(SITE + 'box: 9 wide, 5 deep, 4 tall\nwalls: open, no beam, braced with spruce\n')


class Pictures(unittest.TestCase):
    def sidecar(self, mason, toml):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, 'house.mason'), 'w') as f:
            f.write(mason)
        with open(os.path.join(d, 'house.mason.toml'), 'w') as f:
            f.write(toml)
        return os.path.join(d, 'house.mason')

    def test_files_cuts_and_front_scale(self):
        path = self.sidecar(SITE + 'yard: grass\n' + HOUSE + 'storeys: 2\nfurniture: chest, 1 from left, 1 from front\n',
                            'name = "house"\ntitle = "House"\nfront_scale = 30\nviews = ["iso", "front", "plans", '
                            '"cutaway", "back_cut"]\nfiles = {iso = "house_hero", plan_storey2 = "house_upstairs"}\n'
                            'exports = false\n[cuts.back_cut]\ncamera = "ortho back"\nclip = {z = [8, ""]}\n')
        s, jobs = outputs(path, {}, 'out')
        got = {os.path.basename(f) for _, files, _ in jobs for f in files}
        self.assertEqual(got, {'house_hero.png', 'house_front.png', 'house_plan_ground.png', 'house_upstairs.png',
                               'house_cutaway.png', 'house_back_cut.png'})
        views = {v.name: v for v in plan(load(path), settings(path))}
        self.assertEqual(views['front'].options.get('scale'), 30)
        self.assertEqual(views['back_cut'].camera, ('ortho', 'back'))
        self.assertEqual(views['plan_ground'].labels[0].text, 'furniture: chest')   # brief: the thing alone
        s, jobs = outputs(path, {}, 'out', views='all')                     # by name only, not with 'all'
        got = {os.path.basename(f) for _, files, _ in jobs for f in files}
        self.assertFalse({'house_plan_ground.png', 'house_cutaway.png', 'house_back_cut.png'} & got)

    def test_a_bad_cut_and_a_placement_note(self):
        path = self.sidecar(SITE + HOUSE, 'title = "House"\n[cuts.x]\ncamera = "sideways"\n')
        with self.assertRaises(MasonError):
            settings(path)
        path = self.sidecar(SITE + HOUSE, 'title = "House"\nviews = []\nexports = ["nbt"]\n'
                            '[placement]\noffset = [0, 64, 0]\nnote = "PLOT FRAME: paste at the plot corner."\n')
        from blockrender.mason.cli import run_job
        out = tempfile.mkdtemp()
        run_job(((path, '3d'), {}, out))
        with open(os.path.join(out, 'house_3d', 'house_placement.txt')) as f:
            self.assertEqual(f.read().split('\n')[2], 'PLOT FRAME: paste at the plot corner.')

    def test_brief_labels(self):
        labs = [L('things: campfire, lit, facing front, 6 from left, 6 from front, 6 long', (0, 0, 0)),
                L('6 from front, 6 long', (0, 0, 0)),
                L('things: campfire, lit, facing back, 6 from left, 7 from front', (0, 0, 1)),
                L('flowers: 3 from left, 3 from front', (1, 0, 1))]
        self.assertEqual([lb.text for lb in brief(labs)], ['things: campfire', 'flowers'])


if __name__ == '__main__':
    unittest.main()
