"""Batch 2 tooling: partitions and a stair down to the cellar, per-storey
plans and cutaways, material variants (.variant.toml) and stamping a Mason
building onto another World (blockrender/mason/partition.py, cellar.py,
pictures.py, variant.py, stamp.py)."""
import os
import shutil
import tempfile
import unittest

from blockrender.mason.check import check_file
from blockrender.mason.compiler import compile_file, compile_text
from blockrender.mason.load import load, settings, sources
from blockrender.mason.pictures import plan, select
from blockrender.mason.reading import MasonError
from blockrender.mason.stamp import stamp, stamped
from blockrender.mason.yaml_form import to_yaml
from blockrender.world import World

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = os.path.join(REPO, 'scenes', 'examples', 'mason')
HOUSE = '''site: 1x1 chunks
box: 11 wide, 9 deep, 4 tall
storeys: 2
cellar: 3 tall, stairs down
door: front
roof: gable
partition: 2 from left, door 2 from front, spruce planks
partition: 3 from front, upstairs
furniture: chest, 0 from left, 0 from front
'''


def blocks(w):
    return {k: (b.name, tuple(sorted(b.props.items()))) for k, b in w.items()}


class Partitions(unittest.TestCase):
    def setUp(self):
        self.b = compile_text(HOUSE)

    def test_a_partition_stands_floor_to_ceiling_with_a_doorway(self):
        (_, p), (_, up) = self.b.partitions
        x = self.b.box
        col = x.x0 + 1 + 2                            # 2 from the inside of the left wall
        self.assertTrue(all(c[0] == col for c in p.cells))
        self.assertEqual({c[1] for c in p.cells}, set(range(x.base, x.base + x.height)))
        self.assertEqual(self.b.world.get(*p.cells[0]).name, 'spruce_planks')
        bottom, top = p.opening[-2:]
        self.assertEqual((bottom[0], bottom[2]), (col, x.z0 + 1 + 2))   # the doorway 2 from the front
        self.assertTrue(self.b.world.get(*bottom).name.endswith('_door'))
        self.assertEqual({c[1] for c in up.cells}, set(range(x.storey_base(1), x.storey_base(1) + x.height_of(1))))

    def test_a_partition_on_another_on_the_stairs_or_on_an_outside_wall_is_a_mistake(self):
        for line, said in (('partition: 0 from left', 'against an outside wall'),
                           ('partition: 4 from left, doorway 9 from front', 'past the end'),
                           ('partition: 7 from left', 'keeps clear'),
                           ('partition: 2 from left\npartition: 3 from front', 'already there|already')):
            with self.subTest(line), self.assertRaisesRegex(MasonError, said):
                compile_text(HOUSE.replace('partition: 2 from left, door 2 from front, spruce planks', line)
                             .replace('furniture: chest, 0 from left, 0 from front\n', ''))

    def test_the_yaml_form_builds_the_same_blocks(self):
        y = to_yaml(HOUSE, 'house.mason')
        self.assertIn('partition:', y)
        self.assertIn('stairs down: yes', y)
        self.assertEqual(blocks(compile_text(y, 'house.mason.yaml').world), blocks(self.b.world))


class StairsDown(unittest.TestCase):
    def test_a_flight_of_stairs_climbs_from_the_cellar_floor_to_the_ground_floor(self):
        b = compile_text(HOUSE)
        x = b.box
        steps = sorted(b.cellar_ladder, key=lambda c: c[1])
        self.assertEqual(len(steps), x.base - (x.cellar_floor + 1))
        for (ax, ay, az), (bx, by, bz) in zip(steps, steps[1:]):
            self.assertEqual((bx - ax, by - ay, bz - az), (1, 1, 0))      # one up for one along
        for c in steps:
            blk = b.world.get(*c)
            self.assertTrue(blk.name.endswith('_stairs'))
            self.assertEqual(blk.props.get('facing'), '+x')
            self.assertIsNone(b.world.get(c[0], c[1] + 1, c[2]))        # headroom over each step

    def test_no_ladder_down_with_stairs(self):
        b = compile_text(HOUSE)
        self.assertFalse(any(blk.name == 'ladder' and y < 0 for (_, y, _), blk in b.world.items()))


class StoreyViews(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(STEPS, 'step135_rooms_and_cellar_stairs.mason.yaml')
        self.b = load(self.path)
        self.views = plan(self.b, settings(self.path))

    def test_each_storey_has_a_plan_and_a_cutaway_asked_for_by_name(self):
        names = {v.name for v in self.views}
        for n in ('plan_ground', 'plan_storey2', 'plan_cellar', 'cutaway',
                  'cutaway_ground', 'cutaway_storey2', 'cutaway_cellar'):
            self.assertIn(n, names)
        self.assertFalse({v.name for v in select(self.views, 'all')} & {'cutaway_ground', 'plan_ground'})
        self.assertEqual({v.name for v in select(self.views, ['cutaways'])},
                         {'cutaway_ground', 'cutaway_storey2', 'cutaway_cellar'})

    def test_a_plan_shows_a_partition_doorway(self):
        ground = next(v for v in self.views if v.name == 'plan_ground')
        _, p = self.b.partitions[0]
        x, y, z = p.opening[1]
        self.assertIn((x, y + 1, z), ground.options['drop'])           # the wall over the door left out
        self.assertTrue(any(lb.text.startswith('Partition') for lb in ground.labels))
        self.assertTrue(any(lb.text.startswith('Stairs down') for lb in ground.labels))

    def test_a_storey_cutaway_is_cut_over_its_doors(self):
        v = next(v for v in self.views if v.name == 'cutaway_storey2')
        self.assertEqual(v.options['clip'], {'y': (None, self.b.box.storey_base(1) + 1)})

    def test_the_sidecar_files_mapping_names_a_storey_view(self):
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(self.path, d)
            with open(os.path.join(d, 'step135_rooms_and_cellar_stairs.mason.toml'), 'w') as f:
                f.write("views = ['cutaway_ground']\nfiles = { cutaway_ground = 'old_house_inside' }\n")
            from blockrender.mason.cli import outputs
            _, jobs = outputs(os.path.join(d, 'step135_rooms_and_cellar_stairs.mason.yaml'), {'exports': False}, d)
            self.assertEqual([os.path.basename(f) for _, files, _ in jobs for f in files], ['old_house_inside.png'])


class Variants(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d)
        with open(os.path.join(self.d, 'cottage.mason.yaml'), 'w') as f:
            f.write(open(os.path.join(STEPS, 'step136_cottage.mason.yaml')).read())
        with open(os.path.join(self.d, 'cottage.mason.toml'), 'w') as f:
            f.write("title = 'Cottage'\nviews = ['iso', 'front']\nfiles = { iso = 'cottage_hero' }\n")
        self.variant = os.path.join(self.d, 'cottage_dark.variant.toml')
        with open(self.variant, 'w') as f:
            f.write('of = "cottage.mason.yaml"\nswap = { "oak planks" = "dark oak planks", "oak logs" = "spruce logs" }\n')

    def test_a_variant_builds_its_building_with_the_blocks_swapped(self):
        base, var = load(os.path.join(self.d, 'cottage.mason.yaml')), load(self.variant)
        names = {b.name for b in var.world.blocks.values()}
        self.assertIn('dark_oak_planks', names)
        self.assertNotIn('oak_planks', names)
        self.assertEqual(set(base.world.blocks), set(var.world.blocks))      # the same shape

    def test_a_variant_takes_the_buildings_sidecar_but_not_its_names(self):
        s = settings(self.variant)
        self.assertEqual(s.views, ['iso', 'front'])
        self.assertEqual(s.name, 'cottage_dark')
        self.assertEqual(s.files, {})
        self.assertNotEqual(s.title, 'Cottage')
        self.assertTrue(s.of.endswith('cottage.mason.yaml'))

    def test_a_folder_builds_its_variants(self):
        self.assertEqual([os.path.basename(p) for p in sources(self.d)],
                         ['cottage.mason.yaml', 'cottage_dark.variant.toml'])

    def test_labels_name_the_swapped_blocks(self):
        views = plan(load(self.variant), settings(self.variant))
        texts = [lb.text for v in views for lb in v.labels]
        self.assertIn('Corners: spruce logs', texts)
        self.assertFalse(any('oak log' in t.lower() and 'spruce' not in t.lower() for t in texts))

    def test_a_variant_of_no_file_is_a_mistake(self):
        with open(self.variant, 'w') as f:
            f.write('of = "nothing.mason.yaml"\n')
        problems = check_file(self.variant)
        self.assertEqual(len(problems), 1)
        self.assertIn('no such file', problems[0].msg)


class Stamp(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d)
        self.path = os.path.join(self.d, 'house.mason')
        with open(self.path, 'w') as f:
            f.write(HOUSE)

    def test_stamped_leaves_the_sites_ground_out(self):
        w, b = stamped(self.path)
        self.assertFalse(any(blk.name in ('grass_block', 'dirt') and y < 0 for (_, y, _), blk in w.items()))
        self.assertEqual(len(stamped(self.path, ground=True)[0]), len(b.world))

    def test_stamp_turns_the_site_about_its_corner(self):
        w = World()
        st = stamp(w, self.path, (100, 5, 200), turn=1)
        self.assertEqual(st.box, (100, 115, 200, 215))
        door = [(k, b) for k, b in st.world.items() if b.name.endswith('_door') and b.props.get('half') == 'lower']
        plain = [b for b in stamped(self.path)[0].blocks.values()
                 if b.name.endswith('_door') and b.props.get('half') == 'lower']
        self.assertNotEqual({b.props['facing'] for _, b in door}, {b.props['facing'] for b in plain})
        self.assertTrue(all(100 <= x <= 115 and 200 <= z <= 215 for (x, _, z) in st.world.blocks))

    def test_stamp_digs_a_cellar_out_of_the_ground_under_it(self):
        w = World()
        w.fill(0, -8, 0, 15, -1, 15, 'stone')
        st = stamp(w, self.path, (0, 0, 0))
        b = st.build
        x = b.box
        inside = (x.x0 + 2, x.cellar_floor + 1, x.z0 + 2)              # in the cellar's room
        self.assertIsNone(w.get(*inside))
        self.assertEqual(w.get(0, -1, 0).name, 'stone')                 # the ground round it stays

    def test_stamp_takes_swaps_and_variants(self):
        w = World()
        stamp(w, self.path, (0, 0, 0), swaps=('stone bricks=deepslate bricks',))
        self.assertIn('deepslate_bricks', {b.name for b in w.blocks.values()})
        self.assertNotIn('stone_bricks', {b.name for b in w.blocks.values()})


if __name__ == '__main__':
    unittest.main()
