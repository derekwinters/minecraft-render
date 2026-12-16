"""Logging hut and lumber store: the storage is in the basement, the main
level is living and work space, and stairs (no ladders) lead down. The
basement is the ward's storage cellar built like the stonemason vault, under the
whole plot (USER, Derek: "I want the big stonemason basement everywhere"; the
shared builder parts.storage_cellar): the stair in a vestibule behind ONE iron
door with a button each side, double chests 3 high over a sunken strip, the inner
chest spine, a frame per chest, a copper chest and golem per group of at most 9
double chests that can reach every chest, each fed by a hopper column from a
deposit barrel on the floor above."""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import logging_hut_site as S                     # noqa: E402
from castlekit import Canvas                     # noqa: E402
from castlekit import parts as P                 # noqa: E402

STORAGE = ('chest', 'trapped_chest', 'copper_chest', 'barrel', 'shulker_box')
# blocks a mob walks through (no collision) in this build
PASSABLE = ('item_frame', 'lantern', 'torch', 'wall_torch', 'copper_golem', 'red_carpet')
SIDE = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def is_storage(name):
    return name in STORAGE or name.endswith('_shulker_box') or name.endswith('copper_chest')


class TestLoggingHut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.info, cls.b, cls.own = S.build()
        cls.c = Canvas(cls.w, (0, 0, 0), 0, cls.b.roles)
        cls.hut = {p: cls.w.blocks[p] for p in cls.own['hut']}
        cls.cel = cls.info['cellar']
        cls.B = cls.info['basement']

    def name(self, x, y, z):
        b = self.w.get(x, y, z)
        return None if b is None else b.name

    def solid(self, x, y, z):
        n = self.name(x, y, z)
        return n is not None and n not in PASSABLE and not n.endswith('_button')

    def test_placement_is_module_frame(self):
        # standalone plot module, not in ward 1 (USER Dec 2026): no world site set
        from blockrender.export import Model
        m = Model(self.w, S.placement())
        self.assertEqual(m.min, (0, 84, 0))          # plot corner X, pad Y - 8, plot corner Z

    def test_basement_depth(self):
        self.assertEqual(self.B, -6)
        self.assertEqual(self.cel['low'], -7)        # bottom chest row over the sunken strip

    def test_cellar_under_the_whole_plot(self):
        # USER (Derek): "the big stonemason basement everywhere": the ring on the plot edge
        below = [p for p in self.w.blocks if p[1] <= -2]
        self.assertTrue(below)
        self.assertFalse([p for p in below if not (0 <= p[0] <= 15 and 0 <= p[2] <= 15)])
        self.assertEqual(self.cel['box'], (0, 15, 0, 15))
        for x in range(16):
            for z in (0, 15):
                self.assertEqual(self.name(x, self.B, z), 'deepslate_tiles', (x, z))
                self.assertEqual(self.name(z, self.B, x), 'deepslate_tiles', (z, x))
        self.assertEqual(self.name(0, -1, 0), 'gravel')          # the lane's own ground stays

    def test_cellar_is_plain_stone(self):
        weathered = [p for p, b in self.w.blocks.items()
                     if p[1] <= -2 and ('cracked' in b.name or 'mossy' in b.name)]
        self.assertEqual(weathered, [])

    def test_no_ladders(self):
        self.assertFalse([p for p, b in self.w.blocks.items() if 'ladder' in b.name])

    def test_storage_only_in_the_basement(self):
        # above grade only the deposit barrels of the drops (each over a hopper column)
        store = [(p, b.name) for p, b in self.hut.items() if is_storage(b.name)]
        up = sorted(p for p, nm in store if p[1] >= 0)
        drops = sorted(g['barrel'] for g in self.cel['golems'].values() if g['barrel'])
        self.assertEqual(up, drops)
        self.assertEqual({nm for p, nm in store if p[1] >= 0}, {'barrel'})
        n = Counter(nm for _, nm in store)
        self.assertEqual(n['chest'], 54 * 2 + 1)     # 54 double chests + the tool chest
        self.assertEqual(n['copper_chest'], 7)
        self.assertEqual(n['barrel'], 7)

    def test_chest_and_golem_counts(self):
        cols = self.cel['columns']
        self.assertEqual(len(cols), 54)              # was 21 (one room on the usable 12 x 12)
        self.assertEqual(len([q for q in cols if q['kind'] == 'spine']), 12)
        per = Counter(q['bay'] for q in cols)
        self.assertEqual(len(per), 7)
        self.assertLessEqual(max(per.values()), 9)   # at most 9 double chests per golem
        self.assertEqual(sorted(per), sorted(self.cel['golems']))

    def test_every_copper_chest_has_a_drop(self):
        for bay, g in self.cel['golems'].items():
            cx, cy, cz = g['copper']
            self.assertEqual(g['barrel'], (cx, 0, cz), bay)
            self.assertEqual(self.name(cx, 0, cz), 'barrel')
            f = self.w.get(cx, 1, cz)
            self.assertEqual((f.name, f.props.get('wall')), ('item_frame', '-y'))
            for y in range(cy + 1, 0):
                b = self.w.get(cx, y, cz)
                self.assertEqual((b.name, b.props.get('facing')), ('hopper', '-y'), (bay, y))

    def test_a_column_per_wood_with_a_frame_per_chest(self):
        cols = self.cel['columns']
        for wood in self.b.m['woods']:
            mine = [q for q in cols if q['wood'] == wood]
            self.assertEqual(len(mine), 3, wood)
            self.assertEqual(len({q['cells'] for q in mine}), 1, wood)   # one column
            self.assertEqual(sorted(q['y'] for q in mine), [self.B - 1, self.B, self.B + 1])
            items = {q['item'] for q in mine}
            self.assertEqual(len(items), 3, wood)
            for q in mine:
                f = self.w.get(*q['frame'])
                self.assertEqual(f.name, 'item_frame', q)
                self.assertEqual(f.props.get('item'), q['item'])
        for q in cols:                               # a frame per chest, spare ones empty
            self.assertEqual(self.name(*q['frame']), 'item_frame', q)
        band = [q for q in cols if q['frame'][1] == self.cel['band']]
        self.assertEqual(len(band), 14 * 2 + 12)     # two per wall column, one per spine chest
        for q in band:
            dx, dz = SIDE[self.w.get(*q['frame']).props['wall']]
            self.assertEqual(self.name(q['frame'][0] + dx, q['frame'][1], q['frame'][2] + dz),
                             'polished_diorite', q)

    def test_double_chests_pair_up(self):
        # game rule: a chest joins ONE neighbour of the same kind and facing beside it
        # (across its facing); every column chest has exactly one, the tool chest none
        chests = {p: b for p, b in self.w.blocks.items() if b.name == 'chest'}
        tool = self.cel['tool_chest']
        for (x, y, z), b in chests.items():
            f = b.props['facing']
            side = [(1, 0), (-1, 0)] if f in ('+z', '-z') else [(0, 1), (0, -1)]
            mates = [(x + dx, y, z + dz) for dx, dz in side
                     if (x + dx, y, z + dz) in chests and chests[(x + dx, y, z + dz)].props['facing'] == f]
            self.assertEqual(len(mates), 0 if (x, y, z) == tool else 1, ((x, y, z), mates))

    def test_band_cornice_and_pillars(self):
        r0, r1 = self.cel['box'][:2]
        band, corn = self.cel['band'], self.cel['cornice']
        self.assertEqual(band, self.B + 2)
        self.assertEqual(corn, self.B + 3)
        for x in range(r0 + 1, r1):
            self.assertEqual(self.name(x, band, r0), 'polished_diorite')
            self.assertEqual(self.name(x, corn, r1), 'deepslate_tiles')
        for x, z in self.cel['pillars']:
            for y in range(self.cel['low'], corn + 1):
                self.assertEqual(self.name(x, y, z), 'deepslate_tiles', (x, y, z))
        spacers = [q for r in self.cel['runs'] for q in r['spacers']]
        self.assertGreaterEqual(len(spacers), 4)

    def test_sunken_strip(self):
        for x, z in self.cel['strip']:
            self.assertEqual(self.name(x, self.B - 2, z), 'polished_diorite')
            self.assertTrue(self.name(x, self.B - 1, z) in (None, 'polished_diorite_stairs')
                            or self.name(x, self.B - 1, z) == 'item_frame')

    def test_step_stairs_out_of_the_strip(self):
        for (x, z), f in self.b.m['basement']['step_stairs']:
            b = self.w.get(x, self.B - 1, z)
            self.assertEqual(b.name, 'polished_diorite_stairs', (x, z))
            self.assertEqual(b.props.get('facing'), f)
            dx, dz = SIDE[f]                         # it climbs onto the room's floor
            self.assertEqual(self.name(x + dx, self.B - 1, z + dz), 'polished_deepslate')
            self.assertIsNone(self.w.get(x + dx, self.B, z + dz))

    def test_stair_connects_main_level_and_basement(self):
        treads = self.info['treads']
        self.assertEqual(len(treads), 6)
        n = P.check_stair(self.c, treads, '+z', headroom=3, landings=self.info['landings'])
        self.assertEqual(n, len(treads))
        self.assertEqual(treads[0][1], self.B)       # bottom tread on the basement floor row
        self.assertEqual(treads[-1][1] + 1, 0)       # top landing is the main walking level
        self.assertEqual(treads[-1][::2], (3, 8))    # the stair's top did not move

    def test_solid_under_every_step(self):
        for x, y, z in self.info['treads']:
            for yy in range(self.B - 1, y):
                self.assertTrue(self.solid(x, yy, z), (x, yy, z))

    def test_iron_door_with_a_button_each_side(self):
        dx, dy, dz = self.cel['door']
        self.assertEqual(self.name(dx, dy, dz), 'iron_door')
        self.assertEqual(self.name(dx, dy + 1, dz), 'iron_door')
        doors = [p for p, b in self.w.blocks.items() if b.name == 'iron_door']
        self.assertEqual(len(doors), 2)              # ONE iron door (2 blocks)
        btn = [p for p, b in self.w.blocks.items() if b.name == 'polished_blackstone_button']
        self.assertEqual(len(btn), 2)
        room = [p for p in btn if p[0] > dx]
        vest = [p for p in btn if p[0] < dx]
        self.assertEqual(len(room), 1)
        self.assertEqual(len(vest), 1)
        for p in btn:                                # within reach of the door
            self.assertLessEqual(abs(p[0] - dx) + abs(p[2] - dz), 2)
            self.assertLessEqual(p[1] - dy, 2)
        fx, fz = self.cel['foot']                    # the foot of the stair, clear, by the door
        self.assertIsNone(self.w.get(fx, self.B, fz))
        self.assertIsNone(self.w.get(fx, self.B + 1, fz))
        self.assertEqual(abs(fx - dx) + abs(fz - dz), 1)
        lan = self.w.get(fx, self.cel['cornice'], fz)
        self.assertEqual(lan.name, 'lantern')        # a lantern over the foot

    def test_the_stair_is_behind_the_vestibule_wall(self):
        # the flight and its foot are closed on every side but the iron door
        treads = self.info['treads']
        vest = {(x, z) for x, _, z in treads} | {self.cel['foot']}
        dx, dy, dz = self.cel['door']
        for x, z in vest:
            for sx, sz in SIDE.values():
                q = (x + sx, z + sz)
                if q in vest or q == (dx, dz):
                    continue
                for y in (self.B, self.B + 1):
                    if any(t[::2] == q for t in treads):
                        continue
                    self.assertTrue(self.solid(q[0], y, q[1]), (q, y))

    def _walk(self, start):
        """Cells (x, y_feet, z) a 1-high mob reaches from `start` (feet cell): 4-way
        steps up or down at most 1, feet and head clear, solid under the feet."""
        def ok(x, y, z):
            return (not self.solid(x, y, z) and self.solid(x, y - 1, z)
                    and self.name(x, y, z) != 'iron_door')
        seen, todo = {start}, [start]
        while todo:
            x, y, z = todo.pop()
            for dx, dz in SIDE.values():
                for dy in (0, 1, -1):
                    q = (x + dx, y + dy, z + dz)
                    if q in seen or not ok(*q):
                        continue
                    if dy == 1 and self.solid(x, y + 1, z):
                        continue
                    seen.add(q)
                    todo.append(q)
        return seen

    def test_golems_reach_every_chest(self):
        g = self.cel['golems']
        self.assertEqual(len(g), 7)
        golems = [p for p, b in self.w.blocks.items() if b.name == 'copper_golem']
        self.assertEqual(len(golems), 7)
        for bay, rec in g.items():
            self.assertEqual(self.name(*rec['copper']), 'copper_chest')
            self.assertEqual(self.name(*rec['golem']), 'copper_golem')
            walk = self._walk(rec['golem'])
            cx, cy, cz = rec['copper']
            self.assertTrue(any((cx + dx, cy, cz + dz) in walk for dx, dz in SIDE.values()), bay)
            for q in self.cel['columns']:
                if q['bay'] != bay:
                    continue
                y = q['y']
                for x, z in q['cells'][:1]:
                    near = [(x + dx, yy, z + dz) for dx, dz in SIDE.values()
                            for yy in range(y - 2, y + 1)]
                    self.assertTrue(any(p in walk for p in near), (bay, q['cells'], q['y']))
            vest = {(x, z) for x, _, z in self.info['treads']} | {self.cel['foot']}
            self.assertFalse(any((p[0], p[2]) in vest for p in walk), 'golem left the room')

    def test_main_level_is_living_and_work_space(self):
        names = {b.name for p, b in self.hut.items() if 0 <= p[1] <= 3}
        for want in ('campfire', 'stonecutter', 'crafting_table', 'grindstone', 'lectern'):
            self.assertIn(want, names)

    def test_grass_yard_with_a_path_and_border(self):
        m = self.b.m
        x0, x1, z0, z1 = self.info['box']
        u0, u1 = m['usable']
        fx = self.info['front_door']
        for z in range(z1 + 1, u1 + 1):
            self.assertEqual(self.name(fx, -1, z), 'dirt_path')
        yard = Counter(self.name(x, -1, z) for x in range(u0, x1 + 1) for z in range(z1 + 1, u1 + 1))
        self.assertNotIn('mud_bricks', yard)
        self.assertGreaterEqual(yard['grass_block'], 20)
        self.assertEqual(self.name(0, -1, 0), 'gravel')          # border lane kept
        self.assertEqual(self.name(u1, -1, u1), 'coarse_dirt')   # cart bay ground kept


if __name__ == '__main__':
    unittest.main()
