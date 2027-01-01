"""The site's ground and the build: blocks put inside `world.site_ground()`
are the site's (the ground a build stands on, its lanes, earth paths, the
earth and water under it). A module's viewer draws them but its materials
list leaves them out; every file (.litematic, .nbt, .obj, ...) keeps them.

    python -m pytest -q tests/test_site_ground.py
"""
import json
import os
import re
import sys
import tempfile
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.export import Model, Placement, _viewer_data, export, read_litematic, viewer_looks  # noqa: E402
from blockrender.mason import compile_file, compile_text                                          # noqa: E402
from blockrender.world import Block, World, site_ground                                           # noqa: E402

LOOKS = viewer_looks()
# a house on a plot whose yard has a gravel lane 2 wide round it, a gravel block the build's own
LANE = ('site: 1x1 chunks\nyard: grass, gravel lane 2 wide\nbox: 5 wide, 5 deep, 4 tall\n'
        'blocks: gravel at 1 0 1\n')
ARMORY = os.path.join(ROOT, 'scenes', 'greymantle', 'armory', 'armory.mason.yaml')


def viewer(world, site=False):
    """The viewer's data for `world`, as a module's export writes it."""
    return _viewer_data(Model(world, site=site), 'test', '', looks=LOOKS)


def items(data, site=False):
    """{item: count} over the viewer data's blocks, as its materials list counts
    them (site=True: the site's ground it leaves out)."""
    c, pal, b = Counter(), data['palette'], data['blocks']
    for i in range(0, len(b), 4):
        e = pal[b[i + 3]]
        if not e.get('hand') and e['count'] and bool(e.get('site')) == site:
            c[e['item']] += e['count']
    return c


class SiteMark(unittest.TestCase):
    """World: the mark, set by site_ground(), kept by every copy."""

    def test_put_inside_is_the_sites(self):
        w = World()
        w.put(0, 0, 0, 'stone')
        with site_ground():
            w.fill(0, -1, 0, 2, -1, 2, 'grass_block')
            with site_ground():                                     # nested: still the site's
                w.put(3, -1, 0, 'gravel')
        w.put(4, -1, 0, 'gravel')
        self.assertFalse(w.get(0, 0, 0).site)
        self.assertTrue(all(w.get(x, -1, z).site for x in range(3) for z in range(3)))
        self.assertTrue(w.get(3, -1, 0).site)
        self.assertFalse(w.get(4, -1, 0).site)                       # after the block: the build's

    def test_the_build_over_the_ground_wins(self):
        w = World()
        with site_ground():
            w.put(1, -1, 1, 'grass_block')
        w.put(1, -1, 1, 'cobblestone')                               # a footing over the grass
        self.assertFalse(w.get(1, -1, 1).site)

    def test_copies_keep_the_mark(self):
        w = World()
        with site_ground():
            w.put(0, -1, 0, 'grass_block', snowy=False)
        w.replace('grass_block', 'dirt')
        self.assertTrue(w.get(0, -1, 0).site)
        w.mirror_x(2)
        self.assertTrue(w.get(3, -1, 0).site)
        moved = Placement(offset=(10, 0, 0), rotate=1, mirror_x=True).apply(w)
        self.assertTrue(all(b.site for b in moved.blocks.values()))
        other = World()
        other.put_block(5, 5, 5, w.get(0, -1, 0))
        self.assertTrue(other.get(5, 5, 5).site)

    def test_not_part_of_a_blocks_identity(self):
        self.assertEqual(Block('gravel', {}, True), Block('gravel'))


class ModuleExport(unittest.TestCase):
    """A Mason house with a gravel lane: the lane drawn in the viewer, off
    its materials, in every file."""

    @classmethod
    def setUpClass(cls):
        cls.b = compile_text(LANE)
        cls.w = cls.b.world

    def test_the_lane_and_the_grass_are_the_sites(self):
        site = Counter(b.name for b in self.w.blocks.values() if b.site)
        self.assertGreater(site['gravel'], 40)
        self.assertGreater(site['grass_block'], 40)
        own = [b.name for b in self.w.blocks.values() if not b.site]
        self.assertEqual(own.count('gravel'), 1)                     # the 'blocks:' line's gravel: the build's
        self.assertNotIn('grass_block', own)

    def test_materials_leave_the_site_out(self):
        d = viewer(self.w)
        mats = items(d)
        self.assertEqual(mats['gravel'], 1)
        self.assertNotIn('grass_block', mats)
        self.assertEqual(Model(self.w, site=False).materials()['gravel'], 1)
        self.assertGreater(items(d, site=True)['gravel'], 40)        # drawn, marked the site's
        gravel = [e for e in d['palette'] if e['id'] == 'minecraft:gravel']
        self.assertEqual(sorted(bool(e.get('site')) for e in gravel), [False, True])   # the build's and the site's

    def test_the_viewer_draws_the_ground_as_before(self):
        d, was = viewer(self.w), viewer(self.w, site=True)
        self.assertEqual((d['total'], d['size'], d['origin']), (was['total'], was['size'], was['origin']))
        self.assertEqual(len(d['blocks']), len(was['blocks']))
        pos = lambda data: sorted(tuple(data['blocks'][i:i + 3]) for i in range(0, len(data['blocks']), 4))   # noqa: E731
        self.assertEqual(pos(d), pos(was))
        self.assertNotIn('site', d)

    def test_a_scene_export_is_unchanged_unless_told(self):
        d = viewer(self.w, site=True)                                # a ward or a city: as before
        self.assertFalse(any(e.get('site') for e in d['palette']))
        self.assertGreater(items(d)['gravel'], 40)
        plain = World()
        plain.blocks = {p: Block(b.name, dict(b.props)) for p, b in self.w.blocks.items()}   # no marks at all
        self.assertEqual(d, viewer(plain, site=True))

    def test_the_files_keep_the_ground(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = export(self.w, os.path.join(tmp, 'house'), formats=('litematic', 'html', 'obj'), quiet=True,
                       bedrock=False, site=False)
            blocks, _ = read_litematic(os.path.join(tmp, 'house.litematic'))
            got = Counter(st[0] for st in blocks.values())
            self.assertGreater(got['minecraft:gravel'], 40)
            self.assertGreater(got['minecraft:grass_block'], 40)
            self.assertEqual(len(blocks), len(r['model'].states))
            with open(os.path.join(tmp, 'house.obj')) as f:
                obj = f.read()
            self.assertIn('usemtl minecraft_grass_block', obj)              # a 3D file: the ground drawn
            with open(os.path.join(tmp, 'house_viewer.html'), encoding='utf-8') as f:
                html = f.read()
            self.assertIn("isn\\'t counted", html)
            with open(os.path.join(tmp, 'house_placement.txt')) as f:
                self.assertIn("the site's ground", f.read())


class MasonParts(unittest.TestCase):
    """What Mason lays as the site's and what as the building's."""

    def test_paths_paving_and_posts_are_built(self):
        b = compile_file(os.path.join(ROOT, 'scenes', 'examples', 'mason', 'step97_paths.mason.yaml'))
        site = {blk.name for blk in b.world.blocks.values() if blk.site}
        own = {blk.name for blk in b.world.blocks.values() if not blk.site}
        self.assertTrue({'polished_andesite', 'stone_bricks', 'lantern', 'stone_brick_wall'} <= own)
        self.assertEqual(site, {'grass_block'})                              # the plot's lawn round them

    def test_a_path_of_earth_is_the_sites_a_paved_one_built(self):
        for block, site in (('gravel', True), ('dirt path', True), ('smooth stone', False)):
            for paths in (f'paths: 3 wide, across 8 from front, {block}\n',
                          f'paths: 3 wide, {block}, starting at 2 from left and 8 from front, then 10 to the right\n'):
                b = compile_text('site: 1x1 chunks\nyard: grass\n' + paths)
                laid = [blk for (x, y, z), blk in b.world.blocks.items() if blk.name == block.replace(' ', '_')]
                self.assertTrue(laid, paths)
                self.assertTrue(all(blk.site == site for blk in laid), paths)

    def test_a_door_path_of_earth_is_the_sites(self):
        for block, site in (('gravel', True), ('smooth stone', False)):
            b = compile_text(f'site: 1x1 chunks\nyard: grass, {block} path to the door\nbox: 5 wide, 5 deep, 4 tall\n'
                             'door: front\n')
            cells = [b.world.get(x, -1, z) for x, z in b.yard.paths]
            self.assertTrue(cells and all(c.name == block.replace(' ', '_') and c.site == site for c in cells), block)

    def test_a_paved_yard_is_built_a_lawn_the_sites(self):
        b = compile_file(os.path.join(ROOT, 'scenes', 'examples', 'mason', 'step60b_walled_yard.mason.yaml'))
        cobble = [blk for (x, y, z), blk in b.world.blocks.items() if y == -1 and blk.name == 'cobblestone']
        self.assertTrue(cobble and not any(blk.site for blk in cobble))
        lawn = compile_text(LANE).world
        self.assertTrue(all(blk.site for blk in lawn.blocks.values() if blk.name == 'grass_block'))

    def test_a_cellar_is_built_the_earth_round_it_the_sites(self):
        b = compile_file(os.path.join(ROOT, 'scenes', 'examples', 'mason', 'step23_cellar.mason.yaml'))
        under = [blk for (x, y, z), blk in b.world.blocks.items() if y < -1]
        self.assertTrue(all(blk.site for blk in under if blk.name == 'dirt'))
        self.assertTrue(any(not blk.site for blk in under))                  # the cellar's walls and floor

    def test_the_yard_wall_is_built_its_dirt_path_the_sites(self):
        b = compile_file(os.path.join(ROOT, 'scenes', 'examples', 'mason', 'step60b_walled_yard.mason.yaml'))
        yard = b.yard
        self.assertTrue(all(not b.world.get(x, 0, z).site for x, z in yard.ring))
        self.assertEqual(yard.path_block, 'dirt_path')                      # a path of earth: the site's
        self.assertTrue(all(b.world.get(x, -1, z).site for x, z in yard.paths))


class MasonBuildCommand(unittest.TestCase):
    """`python -m blockrender.mason build`: the armory's viewer materials
    without its plot's grass and gravel lane (its paved apron counted); its
    .litematic with them."""

    def test_armory(self):
        from blockrender.mason.cli import run_job
        with tempfile.TemporaryDirectory() as tmp:
            run_job(((ARMORY, '3d'), {}, tmp))                       # the 3D files alone
            folder = next(os.path.join(r, '') for r, _, fs in os.walk(tmp) if any(f.endswith('_viewer.html') for f in fs))
            html = next(f for f in os.listdir(folder) if f.endswith('_viewer.html'))
            with open(folder + html, encoding='utf-8') as f:
                m = re.search(r'const D = (\{.*?\});\n', f.read(), re.S)
            d = json.loads(m.group(1).replace('<\\/', '</'))
            mats = items(d)
            self.assertNotIn('gravel', mats)
            self.assertNotIn('grass_block', mats)
            self.assertIn('stone_bricks', mats)
            self.assertEqual(mats['smooth_stone'], 78)                      # the floor and the paved apron outside
            self.assertGreater(items(d, site=True)['gravel'], 0)
            lit = next(f for f in os.listdir(folder) if f.endswith('.litematic'))
            blocks, _ = read_litematic(folder + lit)
            got = Counter(st[0] for st in blocks.values())
            self.assertGreater(got['minecraft:gravel'], 0)
            self.assertGreater(got['minecraft:grass_block'], 0)
        b = compile_file(ARMORY)
        self.assertEqual(sum(1 for blk in b.world.blocks.values() if blk.name == 'gravel' and not blk.site), 0)


if __name__ == '__main__':
    unittest.main()
