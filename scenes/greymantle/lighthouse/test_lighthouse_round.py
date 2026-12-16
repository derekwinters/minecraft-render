"""Round-outline lighthouse checks: the outline is a true circle at every
stage with a 3-block flat on each cardinal face, the walls are solid (2
thick, no cells meeting only at a corner), the inside is exactly the base
design's (the same stair, rooms and lamp), every door, window and slit goes
right through the thicker wall, a player can still walk from the door up the
stair into the lantern room with headroom all the way, and the base design is
unchanged by the outline parameter.

    python -m unittest scenes/greymantle/lighthouse/test_lighthouse_round.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lighthouse_kit as K                           # noqa: E402

W, INFO = K.build('round')
O = K.ROUND_OUTLINE
WB, INFOB = K.build('base')


def footprints():
    return {'base': O.base, 'shaft': O.shaft, 'lantern': O.lantern, 'skirt': O.base | O.skirt}


def interior_at(w, y, cells):
    """The blocks at row y over a set of cells, as {(x, z): name or None}."""
    return {(x, z): (w.get(x, y, z).name if w.get(x, y, z) else None) for x, z in cells}


class TestRoundOutline(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(K.profile(O.base), K.ROUND_BASE_ROWS)
        self.assertEqual(K.profile(O.shaft), K.ROUND_SHAFT_ROWS)
        self.assertEqual(K.profile(O.lantern), K.ROUND_LANTERN_ROWS)
        self.assertEqual(K.profile(O.base | O.skirt), K.ROUND_SKIRT_ROWS)
        self.assertEqual((O.base_w, O.shaft_w, O.lantern_w), (9, 7, 7))

    def test_three_block_flat_on_each_face(self):
        """The outermost line on each of the four cardinal sides is exactly
        3 cells, centred on the tower axis."""
        for name, cells in footprints().items():
            h = max(x for x, _ in cells) - K.TX
            for dx, dz in K.N4:
                line = sorted((x - K.TX) * dz + (z - K.TZ) * dx for x, z in cells
                              if (x - K.TX) * dx + (z - K.TZ) * dz == h)
                self.assertEqual(line, [-1, 0, 1], (name, dx, dz))

    def test_circles_are_symmetric(self):
        for name, cells in footprints().items():
            rel = {(x - K.TX, z - K.TZ) for x, z in cells}
            for f in (lambda a, b: (b, a), lambda a, b: (-a, b), lambda a, b: (a, -b)):
                self.assertEqual({f(*c) for c in rel}, rel, name)

    def test_no_corner_only_joins(self):
        """In every wall (stage 1, stage 2, the lantern ring) two cells that
        touch diagonally also share a side neighbour in the wall: the ring is
        joined edge to edge, nothing to see or squeeze through."""
        for name, wall in (('stage 1', O.base_wall), ('stage 2', O.shaft_wall), ('lantern', O.lantern_ring)):
            for x, z in wall:
                for dx in (-1, 1):
                    for dz in (-1, 1):
                        if (x + dx, z + dz) in wall:
                            self.assertTrue((x + dx, z) in wall or (x, z + dz) in wall, (name, x, z, dx, dz))

    def test_walls_edge_connected_and_solid(self):
        """Each wall is one edge-connected ring, and the built stage rows
        have a block in every wall cell (outside the openings)."""
        for name, wall in (('stage 1', O.base_wall), ('stage 2', O.shaft_wall), ('lantern', O.lantern_ring)):
            seen, todo = set(), [next(iter(wall))]
            while todo:
                c = todo.pop()
                if c in seen:
                    continue
                seen.add(c)
                todo += [(c[0] + dx, c[1] + dz) for dx, dz in K.N4 if (c[0] + dx, c[1] + dz) in wall]
            self.assertEqual(seen, wall, name)
        for y, wall in ((K.BAND_1, O.base_wall), (K.BAND_3, O.shaft_wall), (K.SILL_Y, O.shaft_wall - O.lantern_in)):
            for x, z in wall:
                self.assertIsNotNone(W.get(x, y, z), (x, y, z))

    def test_wall_thickness(self):
        """2 thick on every face of both stages (the outer face to the inside)."""
        for y in (K.F_KEEPER + 2, 90):
            for side in K.FACE_DIR:
                self.assertEqual(len(K.through(side, y, o=O)), 2, (side, y))

    def test_interior_same_as_base(self):
        """Inside the walls every block is the base design's: the stair,
        floors, furniture and lamp, at every row of the tower."""
        inside = O.base_in
        for y in range(K.TOP - 1, K.ROOF_Y):
            cells = inside if y < K.SETBACK_Y else O.shaft_in
            self.assertEqual(interior_at(W, y, cells), interior_at(WB, y, cells), y)
        self.assertEqual(INFO['helix'], INFOB['helix'])

    def test_openings_go_through(self):
        """Every door, watch-room window and slit passes through the whole
        wall: glass or door in the outer cell, open (or door) in the rest,
        the inside cell beyond it free, the outside cell free."""
        kinds = {k for k, *_ in INFO['openings']}
        self.assertEqual(kinds, {'door', 'window', 'slit', 'cottage door'})
        self.assertEqual(len(INFO['slits']), len(INFOB['slits']))
        for kind, side, y0, h, cells in INFO['openings']:
            self.assertEqual(len(cells), 2, (kind, side, y0))
            dx, dz = K.FACE_DIR[side]
            ix, iz = cells[-1][0] - dx, cells[-1][1] - dz
            self.assertIn((ix, iz), O.base_in if y0 < K.SETBACK_Y else O.shaft_in)
            for y in range(y0, y0 + h):
                outer = W.get(cells[0][0], y, cells[0][1])
                if kind in ('door', 'cottage door'):
                    self.assertTrue(outer.name.endswith('_door'), (kind, y, outer))
                else:
                    self.assertEqual(outer.name, 'glass_pane', (kind, side, y))
                for x, z in cells[1:]:
                    self.assertIsNone(W.get(x, y, z), (kind, side, x, y, z))
                ox, oz = cells[0][0] + dx, cells[0][1] + dz
                if kind != 'cottage door':
                    b = W.get(ox, y, oz)
                    self.assertTrue(b is None or b.name.endswith('_fence') or b.name == 'lantern', (kind, side, ox, y, oz, b))

    def test_walk_door_to_lantern_room(self):
        route = INFO['walk']
        self.assertEqual(route[0][1], K.TOP)
        self.assertEqual(route[-1][1], K.F_LANTERN)
        self.assertIn(route[-1][::2], O.lantern_in)
        for (x0, l0, z0), (x1, l1, z1) in zip(route, route[1:]):
            self.assertLessEqual(abs(x1 - x0) + abs(z1 - z0), 1)
            self.assertLessEqual(abs(l1 - l0), 1)
            if l1 > l0:
                self.assertTrue(W.get(x1, l0, z1).name.endswith('_stairs'), (x1, l0, z1))
        self.assertEqual(K.check_helix(W), K.STAIR_TREADS)

    def test_headroom_on_route(self):
        for x, L, z in INFO['walk']:
            for dy in (0, 1):
                b = W.get(x, L + dy, z)
                self.assertTrue(b is None or b.name.endswith(K.PASSABLE), (x, L + dy, z, b))

    def test_every_room_reached(self):
        seen = INFO['seen']
        for F in (K.F_STORE, K.F_KEEPER, K.F_WATCH):
            self.assertTrue(any(L == F and (x, z) in K.ROOM for x, L, z in seen), F)

    def test_lantern(self):
        """The 7-wide lantern stands flush on the 7-wide shaft, closed (no
        door), and its floor gains a cell on each flat over the base's 2."""
        self.assertEqual(O.lantern, O.shaft)
        for x, z in O.lantern_ring:
            for y in range(K.F_LANTERN, K.ROOF_Y):
                b = W.get(x, y, z)
                self.assertIsNotNone(b, (x, y, z))
                self.assertFalse(b.name.endswith('_door'), (x, y, z))
        stand = [p for p in O.lantern_in - {K.NEWEL}
                 if W.get(p[0], K.SILL_Y, p[1]) is not None
                 and all(W.get(p[0], K.F_LANTERN + d, p[1]) is None for d in (0, 1))]
        self.assertGreaterEqual(len(stand), 6)

    def test_no_ring_past_the_shaft(self):
        for (x, y, z), b in W.blocks.items():
            if y <= K.LEDGE_Y or abs(x - K.TX) > 6 or abs(z - K.TZ) > 6:
                continue
            self.assertIn((x, z), O.shaft, (x, y, z, b))

    def test_proportions(self):
        self.assertEqual(K.FINIAL_Y + 1, 108)
        self.assertTrue(34 <= K.FINIAL_Y + 1 - K.TOP <= 40)

    def test_cottage_meets_the_tower(self):
        """The cottage's west wall line is the tower's east flat (no gap, no
        overlap with the round base)."""
        self.assertEqual(O.cot_x0, K.TX + O.base_w // 2)
        for z in range(K.COT_Z0, K.COT_Z1 + 1):
            self.assertIsNotNone(W.get(O.cot_x0, K.TOP + 1, z), z)

    def test_base_design_unchanged(self):
        self.assertEqual(INFOB['count'], 10800)
        self.assertIs(K.build.__defaults__[0], 'base')


if __name__ == '__main__':
    unittest.main()
