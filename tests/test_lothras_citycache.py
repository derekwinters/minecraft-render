"""Lothras's shared city build (scenes/lothras/citycache.py): the disk cache and the in-process memo.

The real build is stood in for by a tiny one, so these tests take no time:
- the first call builds and writes out/_lothras/city-<key>.pickle, a later call (a new process: the memo cleared)
  reads it without building;
- every call returns a fresh copy, never the same objects;
- a broken cache file is built again, and a cache from other sources is removed when a new one is written;
- LOTHRAS_CITY_CACHE=0 builds in the process and writes nothing;
- the key changes with the build options.
"""
import importlib
import os
import pickle
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(os.path.dirname(HERE), 'scenes')


def _load(name):
    for d in ('lothras', 'highneedle'):
        p = os.path.join(SCENES, d)
        if p not in sys.path:
            sys.path.insert(0, p)
    return importlib.import_module(name)


class LothrasCityCacheTest(unittest.TestCase):
    def setUp(self):
        self.C = _load('citycache')
        self.tmp = tempfile.TemporaryDirectory()
        self.builds = []

        def build(street):
            self.builds.append(street)
            return pickle.dumps(({'terrain': 1}, {'blocks': [1, 2]}, {'street': street}, {}))
        patches = [mock.patch.object(self.C, 'CACHE_DIR', self.tmp.name),
                   mock.patch.object(self.C, '_build', build),
                   mock.patch.object(self.C, '_memo', {}),
                   mock.patch.dict(os.environ, {self.C.ENV: '1'})]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.tmp.cleanup)

    def pickles(self):
        return sorted(f for f in os.listdir(self.tmp.name) if f.endswith('.pickle'))

    def test_builds_once_then_reads_the_file(self):
        first = self.C.load_city()
        self.assertEqual(self.builds, [True])
        self.assertEqual(self.pickles(), [f'city-{self.C.source_key()}.pickle'])
        self.C._memo.clear()                           # as a new process would start
        again = self.C.load_city()
        self.assertEqual(self.builds, [True])
        self.assertEqual(first, again)

    def test_every_call_is_a_fresh_copy(self):
        a, b = self.C.load_city(), self.C.load_city()
        self.assertEqual(a, b)
        self.assertIsNot(a[1], b[1])
        a[1]['blocks'].append(3)
        self.assertEqual(self.C.load_city()[1]['blocks'], [1, 2])

    def test_a_broken_file_is_built_again(self):
        path = os.path.join(self.tmp.name, f'city-{self.C.source_key()}.pickle')
        with open(path, 'wb') as f:
            f.write(b'not a pickle')
        self.assertEqual(self.C.load_city()[2], {'street': True})
        self.assertEqual(self.builds, [True])
        with open(path, 'rb') as f:
            self.assertEqual(pickle.loads(f.read())[2], {'street': True})

    def test_an_old_cache_is_removed(self):
        old = os.path.join(self.tmp.name, 'city-0123456789abcdef0123.pickle')
        with open(old, 'wb') as f:
            f.write(b'old')
        self.C.load_city()
        self.assertEqual(self.pickles(), [f'city-{self.C.source_key()}.pickle'])

    def test_no_disk_cache_when_turned_off(self):
        with mock.patch.dict(os.environ, {self.C.ENV: '0'}):
            self.C.load_city()
        self.assertEqual(self.builds, [True])
        self.assertEqual(self.pickles(), [])

    def test_the_key_follows_the_options(self):
        self.assertNotEqual(self.C.source_key(True), self.C.source_key(False))
        self.assertEqual(self.C.load_city(street=False)[2], {'street': False})


if __name__ == '__main__':
    unittest.main()
