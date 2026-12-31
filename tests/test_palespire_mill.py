"""The Palespire mill and granary is walkable and lit.

The user's standing preferences for this build: every room lit, and doorways, stairs and ladders that really
connect every level with 2 blocks of headroom. This builds scenes/palespire/mill/mill.py and runs its own
checks (blockrender.walk and blockrender.light): a walk from the street to the hall, the cellar, the loft,
the tower and the back and tower doors; the tower's ladder whole from the ground to the cap floor with room
to step off at every floor; and block light mill.LIGHT_MIN or more on every walkable cell inside.
"""
import importlib.util
import os
import unittest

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


if __name__ == '__main__':
    unittest.main()
