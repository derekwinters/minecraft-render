"""The Palespire workshops: glassmaker, brewery and stonemason
(scenes/palespire/workshops/).

    python -m unittest tests/test_palespire_workshops.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'palespire', 'workshops'))

import workshop_kit as K                                 # noqa: E402
import glassmaker as GM                                  # noqa: E402
import brewery as BR                                     # noqa: E402
import stonemason as SM                                  # noqa: E402
import castle as C                                       # noqa: E402

CASTLE_TOP = 53          # the castle tower's tallest tip (y 0-53, 54 tall)


class Workshops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = {name: f() for name, f in (('glassmaker', GM.build_glassmaker), ('brewery', BR.build_brewery),
                                            ('stonemason', SM.build_stonemason))}

    def names(self, name):
        return {blk.name for _, blk in self.b[name][0].items()}

    def test_compact_footprints(self):
        for name, (w, info) in self.b.items():
            h = info['hall']
            self.assertTrue(7 <= h.w <= 11 and 9 <= h.d <= 13, (name, h.w, h.d))   # USER: compact ("smaller box")

    def test_walls_five_rows_and_the_ceiling_on_row_five(self):
        # USER (tower hall): 4 rows of wall were too low; 4 rows of air and the ceiling on row 5
        self.assertGreaterEqual(K.WALL_TOP - K.FLOOR_Y, 5)
        for name, (w, info) in self.b.items():
            h = info['hall']
            x, z = h.x0 + 3, h.z1 - 2                     # inside, clear of the trade blocks
            self.assertEqual(w.get(x, K.FLOOR_Y, z).name, 'spruce_planks', name)
            for y in range(K.FLOOR_Y + 1, K.CEILING_Y):
                self.assertIsNone(w.get(x, y, z), (name, y))
            self.assertEqual(w.get(x, K.CEILING_Y, z).name, 'spruce_planks', name)
            # a plain wall cell on the back wall runs stone from the foot to the wall top
            for y in range(K.FLOOR_Y + 1, K.WALL_TOP + 1):
                self.assertIsNotNone(w.get(h.x0 + 1, y, h.z1), (name, y))

    def test_low_beside_the_castle(self):
        for name, (w, info) in self.b.items():
            top = max(y for (_, y, _), _ in w.items())
            self.assertLessEqual(top, CASTLE_TOP // 2, name)          # well under the castle's 54
        self.assertLess(self.b['stonemason'][1]['top'], self.b['glassmaker'][1]['top'])

    def test_palespire_materials(self):
        for name in self.b:
            n = self.names(name)
            self.assertTrue({'stone', 'stone_bricks', 'spruce_planks'} <= n, name)
            self.assertTrue(n & {'deepslate_brick_stairs', 'deepslate_brick_slab'}, name)

    def test_glassmaker_has_stained_glass_and_the_others_none(self):
        glass = {n for n in self.names('glassmaker') if n.endswith('_stained_glass')}
        self.assertGreaterEqual(len(glass), 5)                            # several colours
        for name in ('brewery', 'stonemason'):
            self.assertFalse({n for n in self.names(name) if 'glass' in n}, name)

    def test_job_blocks(self):
        self.assertTrue({'furnace', 'blast_furnace', 'campfire'} <= self.names('glassmaker'))
        self.assertTrue({'brewing_stand', 'water_cauldron', 'barrel', 'campfire'} <= self.names('brewery'))
        self.assertTrue({'stonecutter', 'spruce_log', 'chain', 'gravel', 'cobblestone',
                         'cobbled_deepslate'} <= self.names('stonemason'))

    def test_brewery_round_tower_two_storeys_and_smoking_spire(self):
        w, info = self.b['brewery']
        self.assertEqual(BR.TOWER_D, 7)
        cx, cz = info['tower_c']
        r = BR.TOWER_D // 2
        for dx, dz in ((r, 0), (-r, 0), (0, r), (0, -r)):           # round: the axis lines reach 3 out ...
            self.assertIsNotNone(w.get(cx + dx, 1, cz + dz))
        self.assertIsNone(w.get(cx - r, 1, cz - r))                   # ... the corners are cut
        self.assertEqual(w.get(cx, BR.TOWER_FLOOR2, cz).name, 'spruce_planks')   # 2 storeys
        self.assertGreater(info['tower_top'], info['ridge_y'])
        fire = w.get(cx, info['fire_y'], cz)
        self.assertEqual(fire.name, 'campfire')
        self.assertEqual(info['fire_y'] + fire.get('smoke_lift'), info['flue_top'])

    def test_kilns_smoke_out_of_their_stacks(self):
        w, info = self.b['glassmaker']
        for kx, kz in info['kilns']:
            fire = w.get(kx, GM.KILN_MOUTH_Y, kz)
            self.assertEqual(fire.name, 'campfire')
            self.assertEqual(GM.KILN_MOUTH_Y + fire.get('smoke_lift'), info['stack_top'])
            self.assertTrue(w.get(kx - 1, GM.KILN_MOUTH_Y, kz).get('lit'))

    def test_gable_roofs_close(self):
        # no hole between the roof and the gable walls: every column under the ridge line is filled
        for name, axis in (('glassmaker', 'z'), ('brewery', 'x'), ('stonemason', 'x')):
            w, info = self.b[name]
            h = info['hall']
            plane = [(x, h.z0) for x in range(h.x0, h.x1 + 1)] if axis == 'z' else \
                [(h.x1, z) for z in range(h.z0, h.z1 + 1)]
            for x, z in plane:
                ys = [y for y in range(K.WALL_TOP + 1, 30) if (x, y, z) in w]
                if ys:
                    self.assertEqual(ys, list(range(K.WALL_TOP + 1, max(ys) + 1)), (name, x, z))

    def test_street_tower_is_the_castle_tower(self):
        self.assertEqual((C.TOWER_W, C.TOWER_D), (11, 11))


if __name__ == '__main__':
    unittest.main()
