"""The Mason tavern (tavern/tavern.mason) against the Python tavern
(tavern/tavern_kit.py), block for block, and the Python tavern's own checks
run on the Mason build.

    python -m unittest discover -s scenes/greymantle -p 'test_mason*.py'
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'tavern'))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import check_mason_identity as C                 # noqa: E402
import tavern_kit as K                           # noqa: E402
from blockrender import World                    # noqa: E402
from blockrender.mason import compile_file, compile_text, MasonError   # noqa: E402


def in_game(r):
    """The Mason build moved up to the Python tavern's in-game Y."""
    w = World()
    w.blocks = {(x, y + r.game_y, z): b for (x, y, z), b in r.world.blocks.items()}
    return w


class TestMasonTavern(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = compile_file(C.TAVERN_MASON)

    def test_identical_to_the_python_tavern(self):
        only_py, only_mason = C.diff(C.tavern_world(), self.r.world)
        self.assertEqual((len(only_py), len(only_mason)), (0, 0),
                         f'python only {only_py[:5]}, mason only {only_mason[:5]}')
        self.assertEqual(len(self.r.world.blocks), 1358)

    def test_game_y_is_the_python_ground(self):
        self.assertEqual(self.r.game_y, K.GROUND)
        self.assertEqual(self.r.dims['GROUND'], K.GROUND)

    def test_weathering_needs_the_game_y(self):
        """Without `game y:` the stone weathers by Mason-frame positions and the
        build is no longer the Python tavern: only weathered bricks differ."""
        with open(C.TAVERN_MASON) as f:
            text = f.read()
        moved = '\n'.join(ln for ln in text.splitlines() if not ln.startswith('game y:'))
        r = compile_text(moved, path=C.TAVERN_MASON)
        only_py, only_mason = C.diff(C.tavern_world(), r.world)
        self.assertTrue(only_py and only_mason)
        bricks = {'stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'}
        self.assertLessEqual({t[3] for t in only_py + only_mason}, bricks)

    def test_recipe_variant_differs_only_in_the_walls_line(self):
        """tavern_recipe.mason is tavern.mason but for its header comment, its
        title and name, and the upper walls line without "posts at": so the
        variant cannot drift from the main file unnoticed."""
        import difflib
        recipe = os.path.join(HERE, 'tavern', 'tavern_recipe.mason')
        with open(C.TAVERN_MASON) as f:
            main = [ln for ln in f.read().splitlines() if not ln.startswith('#')]
        with open(recipe) as f:
            var = [ln for ln in f.read().splitlines() if not ln.startswith('#')]
        changed = [ln for ln in difflib.unified_diff(main, var, lineterm='', n=0)
                   if ln[:1] in '+-' and not ln.startswith(('+++', '---'))]
        self.assertEqual(len(changed), 6, changed)
        self.assertEqual({ln.split(':')[0][1:].strip() for ln in changed},
                         {'title', 'name', 'walls'})
        r = compile_file(recipe)
        only_py, only_mason = C.diff(C.tavern_world(), r.world)
        self.assertEqual(sorted({(x, z) for x, y, z, *_ in only_py}), [(6, 12), (9, 12)])
        self.assertEqual({t[3] for t in only_mason}, {'calcite'})

    def test_upper_cutaway_shows_the_beds(self):
        from blockrender.mason.views import cutaway_room, cutaway_world
        sp = cutaway_room(self.r, ['cutaway', 'room', 'upper', 'storey'])
        w = cutaway_world(self.r.world, sp)
        beds = [p for p, b in w.blocks.items() if b.name.endswith('_bed')]
        self.assertEqual(len(beds), 6)
        self.assertEqual(max(y for _, y, _ in w.blocks), K.F_UPPER - K.GROUND + 1)

    def test_passes_the_python_tavern_checks(self):
        w = in_game(self.r)
        self.assertEqual(K.check_flights(w), (K.UP_TREADS, K.CELLAR_TREADS))
        routes, _ = K.walk_check(w)
        self.assertEqual(set(routes), {'A', 'B', 'C', 'cellar', 'behind the bar'})

    def test_dimensions_match_the_python_constants(self):
        d = self.r.dims
        for name, want in (('PLOT', K.PLOT), ('BORDER', K.BORDER), ('X0', K.X0), ('X1', K.X1),
                           ('Z0', K.Z0), ('Z1', K.Z1), ('JETTY', K.JETTY),
                           ('CELLAR_Y', K.F_CELLAR - K.GROUND), ('UPPER_Y', K.F_UPPER - K.GROUND),
                           ('PLATE_Y', K.PLATE_Y - K.GROUND), ('BAND_Y', K.BAND_Y - K.GROUND),
                           ('RIDGE_Z', K.RIDGE_Z), ('RIDGE_Y', K.RIDGE_Y - K.GROUND),
                           ('CHIMNEY_TOP', K.CHIMNEY_TOP - K.GROUND), ('HEARTH_Z', K.HEARTH_Z),
                           ('STAIR_Z', K.STAIR_Z[0]), ('UP_X', K.UP_X),
                           ('UP_TREADS', K.UP_TREADS), ('LANDING_X', K.LANDING_X),
                           ('CELLAR_TREADS', K.CELLAR_TREADS), ('HEADROOM', K.HEADROOM),
                           ('DOOR_X', K.DOOR_X), ('SIGN_X', K.SIGN_X),
                           ('SIGN_Y', K.SIGN_Y - K.GROUND)):
            self.assertEqual(d[name], want, name)

    def test_every_dimension_has_a_source_and_labels_point_at_names(self):
        self.assertEqual(set(self.r.sources), set(self.r.dims))
        self.assertEqual(self.r.warnings, [])

    def test_scissor_stair_checks_its_line(self):
        with open(C.TAVERN_MASON) as f:
            text = f.read()
        bad = text.replace('part: scissor stair, z STAIR_Z,', 'part: scissor stair, x STAIR_Z,')
        self.assertNotEqual(bad, text)
        with self.assertRaises(MasonError) as e:
            compile_text(bad, path=C.TAVERN_MASON)
        self.assertIn('scissor stair', str(e.exception))


if __name__ == '__main__':
    unittest.main()
