"""The Palespire workshops in Mason: the glassmaker, the brewery and the
stonemason (scenes/palespire/workshops/*.mason.yaml), built with the
workshop hall words (blockrender/mason/workshop_hall.py), and the street
that stamps them (workshop_street.py). Each building is checked in its
hall's own frame: the hall's front-left corner at x 0, z 0, the floor
course y 0.

    python -m pytest -q tests/test_mason_workshop_hall.py
"""
import os
import sys
import unittest
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORKSHOPS = os.path.join(ROOT, 'scenes', 'palespire', 'workshops')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scenes', 'palespire', 'castle'))

from blockrender import World                            # noqa: E402
from blockrender.mason import compile_file               # noqa: E402
from blockrender.mason.compiler import compile_text      # noqa: E402
from blockrender.mason.reading import MasonError         # noqa: E402
import castle as C                                       # noqa: E402

CASTLE_TOP = 53          # the castle tower's tallest tip (y 0-53, 54 tall)
FLOOR_Y = 0


def hall_frame(name):
    """(World in the hall's frame without the site's grass, info) of a workshop's Mason file."""
    b = compile_file(os.path.join(WORKSHOPS, f'{name}.mason.yaml'))
    x = b.box
    w = World()
    for (bx, y, bz), blk in b.world.items():
        if not (y == -1 and blk.name == 'grass_block'):
            w.blocks[(bx - x.x0, y, bz - x.z0)] = blk
    info = dict(b.workshop_hall, hall=SimpleNamespace(x0=0, z0=0, x1=x.width - 1, z1=x.depth - 1, w=x.width,
                                                      d=x.depth), wall_top=x.height)
    info['top'] = max(y for (_, y, _), _ in w.items())
    return w, info


class Workshops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = {name: hall_frame(name) for name in ('glassmaker', 'brewery', 'stonemason')}

    def names(self, name):
        return {blk.name for _, blk in self.b[name][0].items()}

    def test_compact_footprints(self):
        for name, (w, info) in self.b.items():
            h = info['hall']
            self.assertTrue(7 <= h.w <= 11 and 9 <= h.d <= 13, (name, h.w, h.d))   # USER: compact ("smaller box")

    def test_walls_five_rows_and_the_ceiling_on_row_five(self):
        # USER (tower hall): 4 rows of wall were too low; 4 rows of air and the ceiling on row 5
        for name, (w, info) in self.b.items():
            h, top = info['hall'], info['wall_top']
            self.assertEqual(top, 5, name)
            x, z = h.x0 + 3, h.z1 - 2                     # inside, clear of the trade blocks
            self.assertEqual(w.get(x, FLOOR_Y, z).name, 'spruce_planks', name)
            for y in range(FLOOR_Y + 1, top):
                self.assertIsNone(w.get(x, y, z), (name, y))
            self.assertEqual(w.get(x, top, z).name, 'spruce_planks', name)
            # a plain wall cell on the back wall runs stone from the foot to the wall top
            for y in range(FLOOR_Y + 1, top + 1):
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
        self.assertTrue({'furnace', 'blast_furnace', 'campfire', 'lectern'} <= self.names('glassmaker'))
        self.assertTrue({'brewing_stand', 'water_cauldron', 'barrel', 'campfire'} <= self.names('brewery'))
        self.assertTrue({'stonecutter', 'spruce_log', 'chain', 'gravel', 'cobblestone',
                         'cobbled_deepslate'} <= self.names('stonemason'))

    def test_brewery_round_tower_two_storeys_and_smoking_spire(self):
        w, info = self.b['brewery']
        self.assertEqual(info['tower_across'], 7)
        cx, cz = info['tower_c']
        r = info['tower_across'] // 2
        for dx, dz in ((r, 0), (-r, 0), (0, r), (0, -r)):           # round: the axis lines reach 3 out ...
            self.assertIsNotNone(w.get(cx + dx, 1, cz + dz))
        self.assertIsNone(w.get(cx - r, 1, cz - r))                   # ... the corners are cut
        self.assertEqual(w.get(cx, info['upper'], cz).name, 'spruce_planks')   # 2 storeys
        self.assertGreater(info['tower_top'], info['ridge_y'])
        fire = w.get(cx, info['fire_y'], cz)
        self.assertEqual(fire.name, 'campfire')
        self.assertEqual(info['fire_y'] + fire.get('smoke_lift'), info['flue_top'])

    def test_kilns_smoke_out_of_their_stacks(self):
        w, info = self.b['glassmaker']
        for kx, kz in info['kilns']:
            fire = w.get(kx, info['mouth'], kz)
            self.assertEqual(fire.name, 'campfire')
            self.assertEqual(info['mouth'] + fire.get('smoke_lift'), info['stack_top'])
            self.assertTrue(w.get(kx - 1, info['mouth'], kz).get('lit'))
            self.assert_open_flue(w, kx, info['mouth'], kz)

    def test_brewery_flue_is_open(self):
        w, info = self.b['brewery']
        cx, cz = info['tower_c']
        self.assert_open_flue(w, cx, info['fire_y'], cz)

    def assert_open_flue(self, w, x, y, z):
        """Open straight up from the fire to the sky (so the smoke rises in game),
        and the fire walled in on its four sides and below (out of reach)."""
        top = max(yy for (_, yy, _), _ in w.items())
        for yy in range(y + 1, top + 2):
            self.assertIsNone(w.get(x, yy, z), (x, yy, z))
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            self.assertIsNotNone(w.get(x + sx, y, z + sz), (x + sx, y, z + sz))
        self.assertIsNotNone(w.get(x, y - 1, z))

    def test_job_sites_reachable_on_foot(self):
        # villager workplaces (USER: "Maybe villagers"): each job block has a free standing block beside it
        # that a villager can walk to from outside, through a door or an open arch
        sites = [('glassmaker', 'lectern'), ('brewery', 'brewing_stand'), ('stonemason', 'stonecutter')]
        for name, job in sites:
            w, info = self.b[name]
            jobs = [p for p, b in w.items() if b.name == job]
            self.assertTrue(jobs, name)
            reach = self.walkable_from_outside(w, info['hall'])
            for x, y, z in jobs:
                stands = [(x + sx, y, z + sz) for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                self.assertTrue(any(s in reach for s in stands), (name, job, (x, y, z)))

    def walkable_from_outside(self, w, h):
        """Cells (x, 1, z) a 2-tall walker can stand in, flood-filled from the street in
        front of the hall. Doors count as passable; the ground outside is y 0."""
        def free(x, y, z):
            b = w.get(x, y, z)
            return b is None or b.name.endswith('_door')

        def stand(x, z):
            return free(x, 1, z) and free(x, 2, z) and w.get(x, 0, z) is not None and not free(x, 0, z)
        start = []
        seen = set()
        todo = []
        # outside the front: step onto the stair or the floor from the street (z = -1 row)
        for x in range(h.x0 - 1, h.x1 + 2):
            if stand(x, h.z0 - 1) or (w.get(x, 0, h.z0 - 1) is not None and free(x, 1, h.z0 - 1)):
                start.append((x, h.z0 - 1))
        for c in start:
            seen.add(c)
            todo.append(c)
        while todo:
            x, z = todo.pop()
            for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + sx, z + sz)
                if n in seen or not (h.x0 <= n[0] <= h.x1 and h.z0 <= n[1] <= h.z1):
                    continue
                if stand(*n):
                    seen.add(n)
                    todo.append(n)
        return {(x, 1, z) for x, z in seen}

    def test_gable_roofs_close(self):
        # no hole between the roof and the gable walls: every column under the ridge line is filled
        for name, axis in (('glassmaker', 'z'), ('brewery', 'x'), ('stonemason', 'x')):
            w, info = self.b[name]
            h = info['hall']
            plane = [(x, h.z0) for x in range(h.x0, h.x1 + 1)] if axis == 'z' else \
                [(h.x1, z) for z in range(h.z0, h.z1 + 1)]
            for x, z in plane:
                ys = [y for y in range(info['wall_top'] + 1, 30) if (x, y, z) in w]
                if ys:
                    self.assertEqual(ys, list(range(info['wall_top'] + 1, max(ys) + 1)), (name, x, z))

    def test_street_tower_is_the_castle_tower(self):
        self.assertEqual((C.TOWER_W, C.TOWER_D), (11, 11))

    def test_the_street_stamps_each_workshop_whole(self):
        sys.path.insert(0, WORKSHOPS)
        import workshop_street as WS
        w, placed, _ = WS.street()
        for name, (bw, _) in self.b.items():
            dx = placed[name]
            for (x, y, z), blk in bw.items():
                got = w.get(x + dx, y, z)
                self.assertEqual((got.name, got.props), (blk.name, blk.props), (name, x, y, z))


HALL = ('theme: palespire\nsite: 1x1 chunks\nat: 3 from left, 3 from front\n'
        'workshop hall: 7 wide, 7 deep, walls 4 tall, pilasters 2 wide at every corner, '
        'corbels every 2 along the front and back, ridge along the front, 45-degree roof, eaves 1\n')


class Words(unittest.TestCase):
    def test_a_bare_hall(self):
        b = compile_text(HALL, 'h.mason', WORKSHOPS)
        w = b.world
        self.assertEqual(w.get(3, 0, 3).name, 'stone_bricks')            # the foot, the theme's
        self.assertEqual(w.get(6, 1, 3).name, 'stone')                   # the walls
        self.assertEqual(w.get(2, 4, 2).name, 'stone_bricks')            # a pilaster standing out of the corner
        self.assertEqual(b.workshop_hall['ridge_y'], 8)                  # 9 across the slopes: 4 rows up from y 5

    def test_an_opening_with_a_door_and_glass(self):
        b = compile_text(HALL + 'hall opening: front, at 2 to 4, rows 1 to 3, ring frame, sidelights red then red then red, '
                                'head glass blue, door\n', 'h.mason', WORKSHOPS)
        w = b.world
        self.assertEqual(w.get(3 + 3, 1, 3).name, 'spruce_door')
        self.assertEqual(w.get(3 + 2, 1, 3).name, 'red_stained_glass')
        self.assertEqual(w.get(3 + 3, 3, 3).name, 'blue_stained_glass')
        self.assertEqual(w.get(3 + 3, 0, 2).get('facing'), '+z')         # the step up to the door

    def test_an_even_span_is_refused(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(HALL.replace('7 deep', '8 deep'), 'h.mason', WORKSHOPS)
        self.assertIn('odd span', str(cm.exception))

    def test_off_the_site_is_refused(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(HALL + 'wall kilns: against the left wall, at 3, 9 wide\n', 'h.mason', WORKSHOPS)
        self.assertIn('run off the site', str(cm.exception))

    def test_a_word_it_does_not_take(self):
        with self.assertRaises(MasonError) as cm:
            compile_text(HALL + 'chimney: left, stone bricks\n', 'h.mason', WORKSHOPS)
        self.assertIn('a workshop hall has no chimney', str(cm.exception))


if __name__ == '__main__':
    unittest.main()
