"""Tests for sharded renders: render --shard I/N, render-merge and render-timings
(blockrender/tools/render.py, render_timings.py; docs/tools/render-cli.md, R13, R14).

    python -m unittest discover -s tests
"""
import json
import os
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from blockrender.style import Group, Scene                             # noqa: E402
from blockrender.tools import render as R                               # noqa: E402
from test_render_cli import FIXTURE_ROOT, FixtureCase, comparable, run, tree   # noqa: E402

NO_TIMINGS = {'seconds': {}, 'together': []}


def scenes(*paths):
    return [Scene(p) for p in paths]


def groups(*members):
    return [Group('module', f'g{i}', f'G{i}', scenes=list(m)) for i, m in enumerate(members)]


class TestAssignment(unittest.TestCase):
    def test_parse_shard(self):
        self.assertEqual(R.parse_shard('2/4'), (2, 4))
        self.assertEqual(R.parse_shard(' 1 / 1 '), (1, 1))
        for bad in ('0/4', '5/4', '1/0', '4', 'a/b', '', None):
            with self.assertRaises(ValueError, msg=bad):
                R.parse_shard(bad)

    def test_every_scene_once_and_deterministic(self):
        ss = scenes(*[f'scenes/s/{i}.py' for i in range(40)])
        t = {'seconds': {f'scenes/s/{i}.py': (i * 37) % 11 + 0.5 for i in range(40)},
             'together': []}
        a, la = R.assign_shards(ss, [], 4, t)
        b, lb = R.assign_shards(list(ss), [], 4, json.loads(json.dumps(t)))
        self.assertEqual(a, b)
        self.assertEqual(la, lb)
        flat = [s for p in a for s in p]
        self.assertEqual(sorted(flat, key=ss.index), ss)
        self.assertEqual(len(flat), len(set(flat)))
        for p in a:                                  # each shard in scene order
            self.assertEqual(p, sorted(p, key=ss.index))

    def test_longest_first_balances(self):
        secs = [300, 120, 110, 100, 90, 70, 60, 50] + [5] * 40
        ss = scenes(*[f'scenes/s/{i}.py' for i in range(len(secs))])
        t = {'seconds': {s.path: v for s, v in zip(ss, secs)}, 'together': []}
        parts, loads = R.assign_shards(ss, [], 4, t)
        self.assertAlmostEqual(sum(loads), sum(secs))
        # Greedy longest-first: no shard is more than the longest unit above the least.
        self.assertLessEqual(max(loads) - min(loads), max(secs))
        self.assertEqual(max(loads), 300)            # the 300 s scene alone sets the pace
        self.assertEqual([s.path for s in parts[0]][:1], ['scenes/s/0.py'])

    def test_missing_scenes_get_the_median(self):
        ss = scenes('a.py', 'b.py', 'c.py', 'new.py')
        t = {'seconds': {'a.py': 1.0, 'b.py': 10.0, 'c.py': 100.0}, 'together': []}
        self.assertEqual(R.scene_weights(ss, t)[Scene('new.py').key], 10.0)
        self.assertEqual(set(R.scene_weights(ss, NO_TIMINGS).values()), {R.DEFAULT_SECONDS})

    def test_groups_and_together_stay_on_one_shard(self):
        ss = scenes('a.py', 'b.py', 'c.py', 'd.py', 'x/e.py', 'x/f.py', 'g.py')
        t = {'seconds': {}, 'together': [['x/*.py']]}
        gs = groups([ss[0], ss[2]], [ss[2], ss[3]], [ss[1]])
        units = R.shard_units(ss, gs, t['together'])
        self.assertEqual([[s.path for s in u] for u in units],
                         [['a.py', 'c.py', 'd.py'], ['b.py'], ['x/e.py', 'x/f.py'], ['g.py']])
        parts, _ = R.assign_shards(ss, gs, 3, t)
        where = {s.path: i for i, p in enumerate(parts) for s in p}
        self.assertEqual(len({where['a.py'], where['c.py'], where['d.py']}), 1)
        self.assertEqual(where['x/e.py'], where['x/f.py'])

    def test_more_shards_than_scenes(self):
        parts, loads = R.assign_shards(scenes('a.py'), [], 3, NO_TIMINGS)
        self.assertEqual([len(p) for p in parts], [1, 0, 0])

    def test_run_order_longest_first(self):
        ss = scenes('a.py', 'b.py', 'c.py', 'd.py')
        w = R.scene_weights(ss, {'seconds': {'a.py': 1, 'b.py': 5, 'c.py': 5, 'd.py': 9},
                                 'together': []})
        self.assertEqual([s.path for s in R.run_order(ss, w)],
                         ['d.py', 'b.py', 'c.py', 'a.py'])
        w = R.scene_weights(ss, NO_TIMINGS)
        self.assertEqual(R.run_order(ss, w), ss)     # no timings: scene order, as before

    def test_load_timings(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 't.json')
            self.assertEqual(R.load_timings(p), NO_TIMINGS)
            for bad in ('[]', '{"seconds": {"a.py": -1}}', '{"seconds": {"a.py": "x"}}',
                        '{"together": ["a.py"]}', 'nope'):
                with open(p, 'w') as f:
                    f.write(bad)
                with self.assertRaises(ValueError, msg=bad):
                    R.load_timings(p)
            with open(p, 'w') as f:
                f.write('{"seconds": {"a.py": 2}, "together": [["x/*"]], "note": "n"}')
            self.assertEqual(R.load_timings(p),
                             {'seconds': {'a.py': 2.0}, 'together': [['x/*']]})


DEMO = '''
    title = "Demo"
    summary = "Shared scene, duplicate claim, unlisted and scratch images."
    [[render]]
    id = "full"
    scene = "a.py"
    outputs = ["out/demo_a_*.png"]
    [[module]]
    id = "part"
    title = "Part"
    summary = "Same scene, overlapping glob."
    scene = "a.py"
    outputs = ["out/demo_a_iso.png"]
    [[module]]
    id = "other"
    title = "Other"
    summary = "Its own scene."
    scene = "b.py"
    outputs = ["out/demo_b_*.png"]
    '''
SAVE = 'from PIL import Image\nImage.new("RGB", (4, 4)).save({!r})\n'
DEMO_SCENES = {
    'a.py': SAVE.format('out/demo_a_iso.png') + SAVE.format('out/demo_unlisted.png'),
    'b.py': ('import os\nos.makedirs("out/_tiles", exist_ok=True)\n'
             + SAVE.format('out/demo_b_x.png') + SAVE.format('out/_tiles/t.png')),
}


class TestShardMerge(FixtureCase):
    """Sharded and merged against unsharded, each shard in its own copy of the root
    (as on separate runners)."""

    def setUp(self):
        super().setUp()
        self.add_style('demo', DEMO, DEMO_SCENES)

    def root_copy(self, name):
        r = os.path.join(self.tmp.name, name)
        shutil.copytree(self.root, r, ignore=shutil.ignore_patterns('out', '__pycache__'))
        return r

    def shard(self, k, n, *extra, root=None):
        out = os.path.join(self.tmp.name, f'shard{k}')
        code, log = run('render', '--root', root or self.root_copy(f'root{k}of{n}'),
                        '--out', out,
                        '--all', '--shard', f'{k}/{n}', *extra)
        return code, log, out

    def merge(self, *folders, out=None, extra=()):
        out = out or os.path.join(self.tmp.name, 'merged')
        code, log = run('render-merge', '--root', self.root, '--out', out, *folders, *extra)
        return code, log, out

    def test_merged_equals_unsharded(self):
        for n in (2, 3):
            with self.subTest(shards=n):
                whole = os.path.join(self.tmp.name, f'whole{n}')
                code, log = run('render', '--root', self.root_copy(f'w{n}'), '--out', whole,
                                '--all')
                self.assertEqual(code, 0, log)
                folders = []
                for k in range(1, n + 1):
                    code, log, out = self.shard(k, n)
                    self.assertEqual(code, 0, log)
                    self.assertEqual(self.index(out)['render_check']['selection'], 'shard')
                    folders.append(out)
                    os.rename(out, out + f'-of-{n}')
                    folders[-1] = out + f'-of-{n}'
                code, log, merged = self.merge(*folders, out=os.path.join(
                    self.tmp.name, f'merged{n}'))
                self.assertEqual(code, 0, log)
                a, b = self.index(whole), self.index(merged)
                self.assertNotIn('shard', b)
                self.assertEqual(comparable(a), comparable(b))
                self.assertEqual(a['render_check']['selection'], 'all')
                self.assertEqual(len(a['render_check']['unlisted']), 1)
                self.assertEqual(a['render_check']['scratch'], ['out/_tiles/t.png'])
                self.assertTrue(any(w.startswith('duplicate claim') for w in a['warnings']))
                self.assertEqual(set(a['render_check']['scene_seconds']),
                                 set(b['render_check']['scene_seconds']))
                self.assertEqual(tree(whole, True), tree(merged, True))
                self.assertEqual(sorted(os.listdir(os.path.join(whole, '_logs'))),
                                 sorted(os.listdir(os.path.join(merged, '_logs'))))
                self.assertEqual(run('site-coverage', '--renders', merged)[0], 1)  # unlisted

    def test_shards_split_the_scenes(self):
        outs = [self.shard(k, 2)[2] for k in (1, 2)]
        for o in outs:
            os.rename(o, o + '-x')
        ran = [set(self.index(o + '-x')['render_check']['scene_seconds']) for o in outs]
        self.assertTrue(ran[0] and ran[1])
        self.assertFalse(ran[0] & ran[1])
        meta = self.index(outs[0] + '-x')['shard']
        self.assertEqual(len(ran[0] | ran[1]), len(meta['scenes']))
        self.assertEqual(run('site-coverage', '--renders', outs[0] + '-x')[0], 2)

    def test_failure_in_one_shard_fails_the_merge(self):
        with open(os.path.join(self.root, 'scenes', 'demo', 'b.py'), 'w') as f:
            f.write('raise SystemExit(3)\n')
        codes, folders = [], []
        for k in (1, 2):
            code, log, out = self.shard(k, 2, '--keep-going')
            codes.append(code)
            os.rename(out, out + '-f')
            folders.append(out + '-f')
        self.assertEqual(sorted(codes), [0, 1])
        code, log, merged = self.merge(*folders)
        self.assertEqual(code, 1, log)
        idx = self.index(merged)
        other = next(g for b in idx['styles'] if b['slug'] == 'demo' for g in b['modules']
                     if g['id'] == 'other')
        self.assertEqual(other['status'], 'failed')
        self.assertEqual(idx['render_check']['scenes_failed'], 1)
        self.assertIn('failed', log)

    def test_merge_refuses_missing_or_mismatched_shards(self):
        s1 = self.shard(1, 2)[2]
        os.rename(s1, s1 + '-a')
        s1 = s1 + '-a'
        self.assertEqual(self.merge(s1)[0], 2)                       # shard 2 missing
        empty = os.path.join(self.tmp.name, 'crashed')
        os.makedirs(empty)
        code, log, _ = self.merge(s1, empty)                         # no index.json
        self.assertEqual(code, 2)
        self.assertIn('did not finish', log)
        s3 = self.shard(2, 3)[2]
        self.assertEqual(self.merge(s1, s3)[0], 2)                   # 1/2 with 2/3
        plain = os.path.join(self.tmp.name, 'plain')
        run('render', '--root', self.root_copy('p'), '--out', plain, '--all')
        self.assertEqual(self.merge(s1, plain)[0], 2)                # not a shard

    def test_merge_needs_an_empty_out(self):
        folders = []
        for k in (1, 2):
            o = self.shard(k, 2)[2]
            os.rename(o, o + '-e')
            folders.append(o + '-e')
        out = os.path.join(self.tmp.name, 'm')
        os.makedirs(out)
        open(os.path.join(out, 'junk'), 'w').close()
        self.assertEqual(self.merge(*folders, out=out)[0], 2)
        self.assertEqual(self.merge(*folders, out=out, extra=('--clean',))[0], 0)
        self.assertFalse(os.path.exists(os.path.join(out, 'junk')))

    def test_bad_shard_option(self):
        self.assertEqual(self.render('--all', '--shard', '3/2')[0], 2)
        self.assertEqual(self.render('--all', '--shard', 'x')[0], 2)


class TestTimings(FixtureCase):
    def test_seconds_recorded_and_timings_file_updated(self):
        self.assertEqual(self.render('--all')[0], 0)
        secs = self.index()['render_check']['scene_seconds']
        self.assertEqual(set(secs), {'scenes/fixture-tiny/yard.py',
                                     'scenes/fixture-tiny/wood_hut.py --all [FIXTURE=1]',
                                     'scenes/fixture-town/street.py'})
        self.assertTrue(all(v >= 0 for v in secs.values()))
        tfile = os.path.join(self.root, R.TIMINGS_FILE)
        with open(tfile, 'w') as f:
            json.dump({'together': [['scenes/fixture-tiny/*']],
                       'seconds': {'scenes/gone.py': 5, 'scenes/fixture-town/street.py': 99}}, f)
        code, log = run('render-timings', '--root', self.root, '--renders', self.out)
        self.assertEqual(code, 0, log)
        t = R.load_timings(tfile)
        self.assertEqual(t['together'], [['scenes/fixture-tiny/*']])
        self.assertEqual(set(t['seconds']), set(secs))               # gone.py dropped
        self.assertNotEqual(t['seconds']['scenes/fixture-town/street.py'], 99)
        # The timings file now drives the split: together keeps both fixture-tiny scenes.
        self.assertEqual(self.render('--all', '--shard', '1/2', '--clean')[0], 0)
        self.assertEqual(len(self.index()['shard']['assigned']), 2)

    def test_timings_need_scene_seconds(self):
        os.makedirs(self.out)
        with open(os.path.join(self.out, 'index.json'), 'w') as f:
            json.dump({'render_check': {}}, f)
        self.assertEqual(run('render-timings', '--root', self.root, '--renders', self.out)[0], 2)


class TestRepoTimingsFile(unittest.TestCase):
    def test_repo_timings_file_is_valid(self):
        path = os.path.join(os.path.dirname(HERE), R.TIMINGS_FILE)
        t = R.load_timings(path)
        self.assertTrue(t['seconds'], f'{R.TIMINGS_FILE} is missing or empty')


if __name__ == '__main__':
    unittest.main()
