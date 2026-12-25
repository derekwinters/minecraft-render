"""The Mason logging hut against the Python form, block for block (the tavern:
test_mason_tavern.py; the pinned hashes here cover every greymantle .mason file).

    python -m unittest discover -s scenes/greymantle -p 'test_mason*.py'
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import check_mason_identity as C                 # noqa: E402
import logging_hut_site as S                     # noqa: E402
from blockrender.mason import compile_file, compile_text   # noqa: E402


class TestMasonLoggingHut(unittest.TestCase):
    def test_identical_to_the_python_form(self):
        w0, *_ = S.build()
        r = compile_file(C.MASON)
        only_py, only_mason = C.diff(w0, r.world)
        self.assertEqual((len(only_py), len(only_mason)), (0, 0),
                         f'python only {only_py[:5]}, mason only {only_mason[:5]}')

    def test_market_stall_compiles_with_its_variant(self):
        path = os.path.join(HERE, 'market_stall.mason')
        a, b = compile_file(path), compile_file(path, variant='timber')
        self.assertNotEqual(a.hash(), b.hash())
        self.assertEqual(set(a.world.blocks), set(b.world.blocks))   # materials only

    def test_hashes_are_pinned(self):
        """The pinned hashes (PINNED): pushes 2 and 3 of the review changed words,
        label targets, legends and checks, never blocks. To change one on purpose,
        see "Pinned hashes" in docs/tools/mason.md."""
        for (name, variant), want in PINNED.items():
            r = compile_file(os.path.join(HERE, name), variant=variant)
            self.assertEqual(r.hash(), want, f'{name} variant {variant}')

    def test_cellar_plan_symbols_point_at_the_cellar_floor(self):
        r = compile_file(C.MASON)
        pts = {t: pt for t, pt, *_ in r.labels}
        self.assertEqual(pts['Iron door from the stair foot'], (4.5, -5.5, 2.5))
        self.assertEqual(pts['Tool chest'], (2.5, -5.5, 10.5))
        self.assertEqual(pts['Inner chest spine'], (10.5, -5.5, 8.0))
        # one label is left on bare numbers on purpose (the warning's example)
        self.assertEqual(len(r.warnings), 1)
        self.assertIn('Deposit barrels', r.warnings[0][1])

    def test_greymantle_walls_default_to_a_base_course_and_footing(self):
        head = 'title: t\nstyle: greymantle\nplot: 8 by 8\nroom hut: x 1..5, z 1..5\n'
        path = os.path.join(HERE, 'defaults_test.mason')         # finds the style folder
        w = compile_text(head + '  walls: height 3\n', path=path).world
        self.assertEqual([w.get(1, y, 1).name for y in (-1, 0, 1)],
                         ['cobblestone', 'cobblestone', 'stone_bricks'])
        w = compile_text(head + '  walls: height 3, footing none, base course wall\n',
                         path=path).world
        self.assertIsNone(w.get(1, -1, 1))
        self.assertEqual(w.get(1, 0, 1).name, 'stone_bricks')


    # review A2: weathering may go anywhere relative to the look-around lines
    def test_weather_before_shutters_gives_the_same_blocks(self):
        path = os.path.join(HERE, 'market_stall.mason')
        with open(path) as f:
            text = f.read()
        self.assertIn('\nweather: all\n', text)
        moved = text.replace('\nweather: all\n', '\n').replace(
            '\non shop:\n  shutters:', '\nweather: all\non shop:\n  shutters:')
        self.assertNotEqual(moved, text)
        a = compile_file(path)
        b = compile_text(moved, path=path)
        self.assertLess(b.steps.index(next(st for st in b.steps if st.text.startswith('weather'))),
                        b.steps.index(next(st for st in b.steps if st.text.startswith('shutters'))))
        self.assertEqual(b.hash(), a.hash())
        self.assertEqual(b.canonical(), a.canonical())

    def test_weathered_bricks_count_as_plain_wall(self):
        head = ('mason: 1\ntitle: t\nstyle: greymantle\nplot: 8 by 8\n'
                'room hut: x 1..5, z 1..5\n  walls: height 3\n'
                'place: cracked_stone_bricks, x 1, y 2, z 1\n'
                'place: mossy_stone_bricks, x 3, y 2, z 1\n')
        path = os.path.join(HERE, 'weather_test.mason')
        w = compile_text(head + 'on hut:\n  frame: posts spruce_log, plate none\n'
                         'place: lantern, x 2..4, y 2, z 1, only on wall\n', path=path).world
        self.assertEqual([w.get(1, y, 1).name for y in (1, 2, 3)], ['spruce_log'] * 3)
        self.assertEqual([w.get(x, 2, 1).name for x in (2, 3, 4)], ['lantern'] * 3)

    # review B7: the parts are Python, so they must give the same blocks in a fresh
    # process with any hash seed; the hut and the tavern together use every
    # greymantle part (the tavern only the scissor stair)
    def test_pinned_hashes_in_fresh_processes(self):
        import subprocess
        from blockrender.mason.parts import load_style
        used = set()
        for path in (C.MASON, C.TAVERN_MASON):
            with open(path) as f:
                used |= {ln.split(':', 1)[1].split(',')[0].strip() for ln in f.read().splitlines()
                         if ln.startswith('part:')}
        self.assertEqual(used, set(load_style('greymantle', HERE).parts))
        script = ('import sys; sys.path.insert(0, {repo!r}); '
                  'from blockrender.mason import compile_file; '
                  'print(compile_file({path!r}, variant={variant!r}).hash())')
        repo = os.path.dirname(os.path.dirname(HERE))
        for (name, variant), want in PINNED.items():
            path = os.path.join(HERE, name)
            for seed in ('0', '7', '4242'):
                env = dict(os.environ, PYTHONHASHSEED=seed)
                p = subprocess.run([sys.executable, '-c', script.format(
                    repo=repo, path=path, variant=variant)], env=env, capture_output=True,
                    text=True, check=True)
                self.assertEqual(p.stdout.strip(), want, f'{name} {variant} seed {seed}')

    # review B3: the cellar legend names its bays with words, grouped per bay
    def test_cellar_bays_are_named_with_words(self):
        r = compile_file(C.MASON)
        legend = r.plans['storage cellar'][0].legend
        bays = {}
        for ch, e in legend.items():
            ph = e.phrases()
            if ph[-1][0] == 'bay':
                bays.setdefault(' '.join(ph[-1][1:]), []).append(ch)
        self.assertEqual(bays, {'back run': ['N', '1', 'n'], 'right run': ['V', '3', 'g'],
                                'left run': ['E', '7', 'e'], 'front run': ['S', '4', 's'],
                                'corner run': ['A', 'W', '5', 'w'],
                                'spine right': ['{', '2', 'p'], 'spine left': ['}', '6', 'q']})


PINNED = {
    ('logging_hut.mason', None):
        '4695968d10c91cded48d547d48db89278be9c496d6d8bb3ef255f84fe11620ec',
    ('market_stall.mason', None):
        '1daa82c43e643921d8d0b265d289b5ef0f549116c0b753d99e60b663194c6b13',
    ('market_stall.mason', 'timber'):
        '97833e29d84d1f65b1e6f82c6be21342f50c5ad58982f0920360ea49d98ece46',
    (os.path.join('tavern', 'tavern.mason'), None):
        '977be0254690e0ac5602a169f23382dd94e76f3c6eb348ebf038532a7a8e3bb8',
}


if __name__ == '__main__':
    unittest.main()
