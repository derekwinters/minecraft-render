"""The Palespire mill and granary is walkable and lit.

The user's standing preferences for this build: every room lit, and doorways, stairs and ladders that really
connect every level with 2 blocks of headroom. This builds scenes/palespire/mill/mill.py and runs its own
checks (blockrender.walk and blockrender.light): a walk from the street to the hall, the cellar, the loft,
the tower and the back and tower doors; the tower's ladder whole from the ground to the cap floor with room
to step off at every floor; block light mill.LIGHT_MIN or more on every walkable cell inside; and the windmill
clear of the roofs (mill.roof_check and a direct check of the sails' sweep against the roofs and the ground).
"""
import importlib.util
import os
import unittest

from blockrender import World

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE = os.path.join(os.path.dirname(HERE), 'scenes', 'palespire', 'mill', 'mill.py')


def _mill():
    spec = importlib.util.spec_from_file_location('palespire_mill', SCENE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class MillWalkableAndLit(unittest.TestCase):
    def test_checks_pass(self):
        mill = _mill()
        w, _ = mill.build()
        report, problems = mill.checks(w)
        self.assertEqual(problems, [], '\n'.join(report))
        self.assertTrue(any(line.startswith('ladder to tower cap floor') and line.endswith('ok') for line in report))


class MillClearOfTheRoofs(unittest.TestCase):
    """The windmill must not go through a roof: the sails' whole sweep clears the hall's roof, the tower's cap
    and the ground, and no block that isn't roof sits in the roof volume."""

    def test_roof_check_passes(self):
        mill = _mill()
        w, _ = mill.build()
        report, problems = mill.roof_check(w)
        self.assertEqual(problems, [], '\n'.join(report))

    def test_sweep_clears_hall_roof_and_cap(self):
        import math
        mill = _mill()
        w, _ = mill.build()
        hub = (mill.SHAFT[0] + 0.5, mill.WINDSHAFT_Y + 0.5)
        tip = math.hypot(mill.SAIL_ARM + 0.5, mill.SAIL_WIDE + 0.5)   # hub centre to the far corner of a sail
        roofs = [c for c, b in w.blocks.items() if b.name.startswith('deepslate_brick')]
        self.assertTrue(roofs)
        for (x, y, z) in roofs:                      # each roof block is a plane away or out of the circle
            in_plane = abs(z - mill.SAIL_Z) <= mill.SAIL_CLEAR
            gap = math.hypot(min(max(hub[0], x), x + 1) - hub[0], min(max(hub[1], y), y + 1) - hub[1])
            self.assertFalse(in_plane and gap < tip + mill.SAIL_CLEAR, f'roof block {(x, y, z)} in the sails\' sweep')
        self.assertGreaterEqual(hub[1] - tip, mill.SAIL_CLEAR)
        cap_front = min(z for (x, y, z) in roofs if y >= mill.CAP_Y)
        self.assertGreaterEqual(cap_front - (mill.SAIL_Z + 1), mill.SAIL_CLEAR, 'no air between the sails and the cap')

    def test_no_sail_or_shaft_in_a_roof(self):
        mill = _mill()
        w, _ = mill.build()
        works = World()
        mill.mill_works(works)
        for c in works.blocks:
            b = w.get(*c)
            self.assertFalse(b.name.startswith('deepslate_brick'), c)
            self.assertEqual(b.name, works.get(*c).name, f'{c}: the mill works overwritten')


if __name__ == '__main__':
    unittest.main()
