"""Determinism: the same scene gives byte-identical files in every run.

Spec: docs/tools/render-cli.md, "Determinism". A scene is rendered and exported twice,
each time in a fresh Python process with a different PYTHONHASHSEED (so set and
dict-of-str ordering and hash() differ), and every output file must match
byte for byte.

    python -m unittest tests.test_determinism
"""
import hashlib
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from blockrender import World                                         # noqa: E402
from blockrender.export import export, read_litematic                 # noqa: E402

# A small scene: the example blocks (textures, glow, labels, doors, panes)
# rendered at a low scale, plus every export format.
SCENE = textwrap.dedent('''
    import os, sys
    sys.path.insert(0, os.path.join({repo!r}, 'scenes', 'examples'))
    from blocks_demo import world
    from blockrender import render, iso, ortho, L, Style
    from blockrender.export import export

    render(world, iso('front-left'), 'out/det_iso.png', style=Style(ao=0.3), scale=20,
           title='Determinism', labels=[L('Lava', (6.5, 1, 0.5), side='right'),
                                        L('Torch', (0.5, 1.5, 0.5), side='left')])
    render(world, ortho('top'), 'out/det_top.png', scale=16, ruler=True, grid=True)
    export(world, 'out/det_3d/det', ('litematic', 'nbt', 'html', 'obj'), quiet=True)
''')


def run_scene(root, seed, env_extra=None):
    """Run the scene in a fresh process; return {relative path: sha256} of out/."""
    out = os.path.join(root, 'out')
    if os.path.isdir(out):
        for base, _, files in os.walk(out, topdown=False):
            for f in files:
                os.remove(os.path.join(base, f))
            os.rmdir(base)
    env = {k: v for k, v in os.environ.items() if k != 'SOURCE_DATE_EPOCH'}
    env.update(PYTHONHASHSEED=str(seed), PYTHONPATH=REPO, **(env_extra or {}))
    subprocess.run([sys.executable, '-m', 'blockrender.tools.run_scene', 'scene.py'],
                   cwd=root, env=env, check=True, capture_output=True)
    hashes = {}
    for base, _, files in os.walk(out):
        for f in files:
            p = os.path.join(base, f)
            with open(p, 'rb') as fh:
                hashes[os.path.relpath(p, out)] = hashlib.sha256(fh.read()).hexdigest()
    return hashes


class TestDeterminism(unittest.TestCase):
    def test_two_processes_with_different_hash_seeds_give_identical_bytes(self):
        with tempfile.TemporaryDirectory() as root:
            with open(os.path.join(root, 'scene.py'), 'w') as f:
                f.write(SCENE.format(repo=REPO))
            a = run_scene(root, 1)
            b = run_scene(root, 4242)
        exts = {os.path.splitext(p)[1] for p in a}
        self.assertTrue({'.png', '.litematic', '.nbt', '.html', '.obj', '.mtl'} <= exts, exts)
        self.assertEqual(set(a), set(b))
        for p in sorted(a):
            self.assertEqual(a[p], b[p], f'{p} differs between runs')


class TestLitematicTime(unittest.TestCase):
    """TimeCreated/TimeModified: SOURCE_DATE_EPOCH (seconds) when set, else 0."""

    def litematic_times(self, epoch):
        w = World()
        w.put(0, 0, 0, 'stone')
        old = os.environ.pop('SOURCE_DATE_EPOCH', None)
        try:
            if epoch is not None:
                os.environ['SOURCE_DATE_EPOCH'] = epoch
            with tempfile.TemporaryDirectory() as d:
                export(w, os.path.join(d, 'one'), ('litematic',), quiet=True)
                _, root = read_litematic(os.path.join(d, 'one.litematic'))
        finally:
            os.environ.pop('SOURCE_DATE_EPOCH', None)
            if old is not None:
                os.environ['SOURCE_DATE_EPOCH'] = old
        m = root['Metadata']
        return int(m['TimeCreated']), int(m['TimeModified'])

    def test_fixed_zero_without_source_date_epoch(self):
        self.assertEqual(self.litematic_times(None), (0, 0))

    def test_source_date_epoch_in_milliseconds(self):
        self.assertEqual(self.litematic_times('1700000000'), (1700000000000, 1700000000000))

    def test_invalid_source_date_epoch_falls_back_to_zero(self):
        self.assertEqual(self.litematic_times('yesterday'), (0, 0))


if __name__ == '__main__':
    unittest.main()
