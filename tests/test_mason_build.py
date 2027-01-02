"""The Mason build command: pictures, viewer and schematics from a .mason file alone.

Spec: docs/tools/mason.md, "Pictures from the command line".

    python -m unittest tests.test_mason_build
"""
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from blockrender.mason import MasonError, compile_text                    # noqa: E402
from blockrender.mason import labels as T                                 # noqa: E402
from blockrender.mason.cli import build                                   # noqa: E402
from blockrender.mason.load import LOADERS, load, settings, sources       # noqa: E402
from blockrender.mason.pictures import plan, select                       # noqa: E402
from blockrender.mason.to_mason import WRITTEN as WRITTEN_MASON, to_mason  # noqa: E402

STEPS = os.path.join(REPO, 'scenes', 'examples', 'mason')
GREY = os.path.join(REPO, 'scenes', 'greymantle')
BOX = os.path.join(STEPS, 'step01_box.mason.yaml')


def tree_hashes(root):
    out = {}
    for d, _, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            with open(p, 'rb') as fh:
                out[os.path.relpath(p, root)] = hashlib.sha256(fh.read()).hexdigest()
    return out


class Determinism(unittest.TestCase):
    def test_two_builds_give_the_same_bytes(self):
        """Fresh processes with different hash seeds and job counts write identical files."""
        got = []
        with tempfile.TemporaryDirectory() as tmp:
            for seed, jobs in ((1, '1'), (2, '2')):
                out = os.path.join(tmp, f'out{seed}')
                env = {k: v for k, v in os.environ.items() if k != 'SOURCE_DATE_EPOCH'}
                env.update(PYTHONHASHSEED=str(seed), PYTHONPATH=REPO)
                subprocess.run([sys.executable, '-m', 'blockrender.mason', 'build', BOX, '--out', out,
                                '--views', 'iso,front', '--jobs', jobs], env=env, check=True, capture_output=True)
                got.append(tree_hashes(out))
        self.assertIn('mason_step01_box_iso.png', got[0])
        self.assertIn(os.path.join('mason_step01_box_3d', 'mason_step01_box_viewer.html'), got[0])
        self.assertEqual(got[0], got[1])

    def test_unchanged_outputs_are_kept(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as out:
            build([BOX], out, views=['front'], jobs=1, quiet=True)
            with mock.patch('blockrender.mason.cli.run_job', side_effect=AssertionError('drawn again')):
                build([BOX], out, views=['front'], jobs=1, quiet=True)      # unchanged: nothing drawn
            with mock.patch('blockrender.mason.cli.run_job', side_effect=AssertionError('drawn')) as run:
                with self.assertRaises(AssertionError):
                    build([BOX], out, views=['front'], jobs=1, force=True, quiet=True)
                self.assertTrue(run.called)

    def test_an_obj_lists_its_mtl(self):
        """An unchanged .obj's .mtl counts as written too, so the render tool sees it current."""
        apiary = os.path.join(GREY, 'apiary', 'apiary.mason.yaml')
        with tempfile.TemporaryDirectory() as out:
            files = build([apiary], out, listing=True)[os.path.abspath(apiary)]
        names = [os.path.basename(f) for f in files]
        self.assertIn('apiary.obj', names)
        self.assertEqual(names[names.index('apiary.obj') + 1], 'apiary.mtl')


class Labels(unittest.TestCase):
    """Labels are chosen from what the building contains."""
    def words(self, b, view='iso'):
        return {T.label_word(b, lb) for lb in T.labels(b, view)} - {''}

    def test_a_plain_box_has_only_its_lines(self):
        b = compile_text('site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nwalls: stone bricks\n')
        self.assertEqual(self.words(b), {'site', 'box'})

    def test_each_part_brings_its_label(self):
        b = compile_text('site: 1x1 chunks\nbox: 7 wide, 5 deep, 4 tall\nwalls: stone bricks\ndoor: front, oak\n'
                         'windows: 1 per wall, glass panes\nroof: gable, oak\nchimney: right, bricks\ncellar: 3 tall\n')
        self.assertEqual(self.words(b), {'site', 'box', 'door', 'windows', 'roof', 'chimney', 'cellar'})
        door = next(lb for lb in T.labels(b, 'iso') if lb.text.startswith('door:'))
        x, y, z = door.at                             # at the door: its lower half, on the front wall
        self.assertEqual((int(x), y, z), (b.door.at['front'][0], b.box.base + 0.5, b.box.z0 + 0.1))

    def test_the_greymantle_butcher(self):
        b = load(os.path.join(GREY, 'butcher', 'butcher.mason.yaml'))
        s = settings(b.path)
        views = {v.name: v for v in select(plan(b, s), s.views)}
        self.assertEqual(list(views)[:3], ['iso', 'rear', 'front'])
        self.assertIn('section_smoker', {v.name for v in plan(b, s)})   # a cut of the sidecar's own,
        self.assertNotIn('section_smoker', views)                       # kept but not published
        self.assertNotIn('compare', views)                              # no side-by-side on the module page
        iso = {lb.text for lb in views['iso'].labels}
        self.assertIn('Door: dark oak, 2 left of the middle', iso)      # one caption a part (captions.py)
        self.assertTrue(any(t.startswith('Smokehouse chimney:') for t in iso))
        rear = {lb.text for lb in views['rear'].labels}
        self.assertIn('Smokehouse doors: back and left, left 1 back', rear)
        self.assertEqual(len(iso), len([lb.text for lb in views['iso'].labels]))   # no label twice

    def test_the_greymantle_bakery_from_its_yaml(self):
        """Written YAML first: built from the .mason.yaml with no script, the
        view from behind for the bakehouse's chimney at the back, and its
        furnished rooms cut away."""
        path = os.path.join(GREY, 'bakery', 'bakery.mason.yaml')
        self.assertEqual(sources(os.path.dirname(path)), [path])
        b = load(path)
        s = settings(b.path)
        self.assertEqual(s.name, 'bakery_mason')
        every = [v.name for v in select(plan(b, s), 'standard')]
        self.assertEqual(every, ['iso', 'rear', 'front', 'section', 'rooms', 'rooms_bakehouse', 'rooms_plan',
                                 'rooms_upstairs'])   # furnished: its rooms too (furniture.py)
        views = {v.name: v for v in select(plan(b, s), s.views)}
        self.assertEqual(list(views), ['iso', 'rear', 'front', 'rooms_plan'])   # published: 3D, front, plan
        rear = {lb.text for lb in views['rear'].labels}
        self.assertTrue(any(t.startswith('Bakehouse chimney:') for t in rear))

    def test_a_step_labels_its_new_lines(self):
        path = os.path.join(STEPS, 'step23_cellar.mason.yaml')
        b = load(path)
        iso = select(plan(b, settings(path)), ['iso'])[0]
        self.assertEqual({lb.text.split(':')[0] for lb in iso.labels}, {'Site', 'Building', 'Cellar'})


class Settings(unittest.TestCase):
    def test_names_and_titles(self):
        s = settings(os.path.join(STEPS, 'step11b_shed_roof.mason.yaml'))
        self.assertEqual((s.name, s.title, s.views), ('mason_step11b_shed_roof', 'Mason step 11b: shed roof', ['iso']))
        t = settings(os.path.join(STEPS, 'theme01_greymantle.mason.yaml'))
        self.assertEqual(t.focus, 'theme')
        g = settings(os.path.join(GREY, 'path', 'path.mason.yaml'))
        self.assertEqual((g.name, g.title, g.rulers), ('path_finished', 'Greymantle path, 5 wide', 'in game'))
        self.assertEqual(g.sheets['stages']['views'][0], 'path_dirt.variant.toml:stage_tile')

    def test_defaults_with_no_sidecar(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'little_shed.mason')
            with open(p, 'w') as f:
                f.write('box: 5 wide, 4 deep, 3 tall\nwalls: oak planks\nroof: gable, oak\n')
            s = settings(p)
            self.assertEqual((s.name, s.title, s.views, s.compare), ('little_shed', 'Little shed in Mason '
                                                                     '(little_shed.mason)', 'standard', None))
            self.assertEqual([v.name for v in select(plan(load(p), s), s.views)], ['iso', 'front'])
            self.assertEqual(sources(d), [p])

    def test_unknown_key_and_extension(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'a.mason')
            with open(p, 'w') as f:
                f.write('box: 5 wide, 4 deep, 3 tall\nwalls: oak planks\n')
            with open(os.path.join(d, 'a.mason.toml'), 'w') as f:
                f.write('titel = "x"\n')
            with self.assertRaises(MasonError):
                settings(p)
            with self.assertRaises(MasonError):
                load(os.path.join(d, 'a.yaml'))
        self.assertEqual(sorted(LOADERS), ['.mason', '.mason.yaml', '.mason.yml', '.variant.toml'])


class YamlFiles(unittest.TestCase):
    """The build command reads Mason's YAML form (.mason.yaml, .mason.yml) too."""

    def test_twins_build_the_same_blocks(self):
        """A .mason twin, written here from the YAML by to-mason, loads to the same blocks."""
        for base in (os.path.join(STEPS, 'step83_open_to_the_house'),
                     os.path.join(GREY, 'bakery', 'bakery')):
            with self.subTest(base), tempfile.TemporaryDirectory() as d:
                lines = os.path.join(d, os.path.basename(base) + '.mason')
                with open(base + '.mason.yaml', encoding='utf-8') as f, open(lines, 'w', encoding='utf-8') as g:
                    g.write(to_mason(f.read(), base + '.mason.yaml'))
                a, b = load(lines), load(base + '.mason.yaml')
                self.assertEqual(sorted((k, v.name) for k, v in a.world.items()),
                                 sorted((k, v.name) for k, v in b.world.items()))

    def test_a_folder_builds_a_twin_once(self):
        found = [os.path.basename(p) for p in sources(STEPS)]
        self.assertIn('step83_open_to_the_house.mason.yaml', found)
        self.assertIn('step113_yaml.mason.yaml', found)              # no .mason beside it: built
        self.assertNotIn('mason.toml', found)
        with open(os.path.join(STEPS, 'step83_open_to_the_house.mason.yaml'), encoding='utf-8') as f:
            yaml = f.read()
        written = to_mason(yaml, 'house.mason.yaml')
        by_hand = '\n'.join(r for r in written.splitlines() if WRITTEN_MASON not in r) + '\n'
        for mason, built in ((by_hand, 'house.mason'), (written, 'house.mason.yaml')):
            with self.subTest(built), tempfile.TemporaryDirectory() as d:
                for name, text in (('house.mason', mason), ('house.mason.yaml', yaml)):
                    with open(os.path.join(d, name), 'w', encoding='utf-8') as f:
                        f.write(text)
                self.assertEqual([os.path.basename(p) for p in sources(d)], [built])   # each building once

    def test_names_and_sidecar(self):
        s = settings(os.path.join(STEPS, 'step113_yaml.mason.yaml'))
        self.assertEqual((s.name, s.title), ('mason_step113_yaml', 'Mason step 113: the YAML form, a list of buildings'))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'little_shed.mason.yml')
            with open(p, 'w') as f:
                f.write('buildings:\n  - name: house\n    box: 5 wide, 4 deep, 3 tall\n    walls: oak planks\n')
            with open(os.path.join(d, 'little_shed.mason.toml'), 'w') as f:
                f.write('title = "A shed"\n')
            s = settings(p)
            self.assertEqual((s.name, s.title), ('little_shed', 'A shed'))
            self.assertEqual(sources(d), [p])
            self.assertEqual(load(p).box.width, 5)
            with tempfile.TemporaryDirectory() as out:
                made = build([p], out, 'standard', 1, False, True, False, quiet=True)
                self.assertTrue(os.path.isfile(os.path.join(out, 'little_shed_iso.png')), made)


if __name__ == '__main__':
    unittest.main()
