"""The Palespire tower hall written in Mason's YAML form (scenes/palespire/tower_hall/tower_hall.mason.yaml)
in the palespire theme (scenes/palespire/palespire.theme), and its sidecar (tower_hall.mason.toml).

    python -m unittest tests/test_palespire_tower_hall.py
"""
import hashlib
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STYLE = os.path.join(ROOT, 'scenes', 'palespire')
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason.load import settings             # noqa: E402

HALL = os.path.join(STYLE, 'tower_hall', 'tower_hall.mason.yaml')
# The build the old Mason line file (tower_hall.mason) gave, before the YAML became the only source:
# every block and its state, as a hash, and the count of each block.
DIGEST = 'ecb58e6920ea6abf130ac5839abbc8b82b09e42dad5f0be4380dddc4a909f195'
BLOCKS = {'deepslate_brick_slab': 12, 'deepslate_brick_stairs': 100, 'glass_pane': 33, 'grass_block': 193,
          'spruce_door': 4, 'spruce_planks': 64, 'stone': 90, 'stone_bricks': 76}
VIEWS = ['iso', 'iso_back', 'front', 'side', 'section']   # the sidecar's cuts: out/palespire_tower_hall_<view>.png
PUBLISHED = ['iso', 'iso_back', 'front']                   # the ones it draws: 3D views and the front elevation


class PalespireTowerHall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_file(HALL)
        cls.blocks = {blk.name for _, blk in cls.b.world.items()}

    def test_block_for_block_as_the_line_file_built(self):
        got = Counter(blk.name for _, blk in self.b.world.items())
        self.assertEqual(dict(got), BLOCKS)
        text = '\n'.join(f"{x} {y} {z} {blk.name} {sorted(blk.props.items())}"
                         for (x, y, z), blk in sorted(self.b.world.items()))
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), DIGEST)

    def test_the_pictures_and_downloads_keep_their_names(self):
        s = settings(HALL)
        self.assertEqual(s.name, 'palespire_tower_hall')
        self.assertEqual(list(s.views), PUBLISHED)
        self.assertEqual(s.placement['offset'], [-4, 64, -3])   # the hall's front-left corner at X 0, Z 0, Y 64
        self.assertFalse(s.placement['ground'])                 # the plot's grass left out of the 3D files

    def test_each_view_has_the_sidecars_labels_word_for_word(self):
        from blockrender.mason.pictures import plan            # a cut with `as_written = true`
        s = settings(HALL)
        views = {v.name: v for v in plan(self.b, s)}
        for name in VIEWS:
            mine = [lb['text'] for lb in s.labels if name in lb['views']]
            self.assertEqual([lb.text for lb in views[name].labels], mine)
        self.assertIn('hall (the one storey; first planned as a store, it can serve other uses)',
                      [lb.text for lb in views['section'].labels])

    def test_the_hall(self):
        x = self.b.box
        self.assertEqual((x.width, x.depth, x.storeys), (7, 9, 1))    # USER: one storey and a tower; 7 x 9 after "Try a smaller box"
        self.assertEqual(x.height, 5)                    # USER: 4 rows of air and a ceiling on row 5; no ceiling in Mason yet (#204)
        self.assertEqual(x.top - x.base + 1, 5)          # 5 rows of wall over the floor, all air inside
        cx, cz = (x.x0 + x.x1) // 2, (x.z0 + x.z1) // 2
        self.assertEqual(self.b.world.get(cx, x.base - 1, cz).name, 'spruce_planks')
        for y in range(x.base, x.top + 1):
            self.assertIsNone(self.b.world.get(cx, y, cz))
        self.assertEqual(sorted(self.b.door.at), ['back', 'front'])
        self.assertFalse(self.b.stairs.cells if self.b.stairs else None)   # one storey: no stairs
        self.assertEqual(self.b.roof.ridge_y, 8)          # the shallow ridge, one row up with the walls

    def test_the_palespire_blocks(self):
        x, r = self.b.box, self.b.roof
        self.assertEqual((x.walls, x.foot, x.floor), ('stone', 'stone_bricks', 'spruce_planks'))
        self.assertEqual(r.pitch, 'normal')             # USER: "more shallow roof pitch": the tower hall's over the theme's steep
        self.assertIn('deepslate_brick_stairs', self.blocks)
        self.assertFalse(x.weathered)                    # palespire weathers low down only, Mason up the whole wall

    def test_the_tower_is_two_storeys_and_above_the_ridge(self):
        t, r = self.b.tower, self.b.roof
        self.assertEqual(t.place, 'front left')
        self.assertEqual((t.wide, t.storeys), (3, 2))          # USER: "Try 2 storey tower not 3"
        self.assertGreater(t.box.top, r.ridge_y)               # its walls still rise above the ridge
        top = max(y for (_, y, _), _ in self.b.world.items())
        self.assertEqual(t.roof_y, top)                        # the tower roof is the hall's highest point

    def test_no_greymantle(self):
        for path in ('palespire.theme', os.path.join('tower_hall', 'tower_hall.mason.yaml')):
            with open(os.path.join(STYLE, path)) as f:
                self.assertNotIn('theme: greymantle', f.read())


if __name__ == '__main__':
    unittest.main()
