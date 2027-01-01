"""The built city, shared: load_city() returns the mountain's Terrain and the whole city
(lothras.build_city: the needles, bridges, interiors, bazaar and street life) without
building it again in every scene and test class.

The build takes about a minute and a half, and four scenes (lothras.py, interiors_render.py,
bazaar_render.py, streets_render.py) and four test classes used to repeat it. Now the first
caller builds it and pickles the result to out/_lothras/city-<key>.pickle (intermediate files
go under out/_<name>/, and out/ is git-ignored); every later caller, in this process or
another, unpickles it in well under a second.

The key is a hash of every file in scenes/lothras/, scenes/highneedle/ and blockrender/ (the
city's code, the style's palette and the library), the Python and numpy versions and the build
options, so a cache is never stale: any change to any of them builds afresh. Scenes run as
separate processes, several at once (python -m blockrender.tools render --jobs N): a lock file
lets one of them build while the others wait for its result, and the pickle is written to a
temporary file and renamed into place, so no reader ever sees half a file.

Every call returns a fresh copy (its own World and dicts, unpickled), so a scene or test may
change what it gets. LOTHRAS_CITY_CACHE=0 skips the disk cache (the city is built in the
process, once, and still shared within it).
"""
import hashlib
import os
import pickle
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE_DIR = os.path.join(ROOT, 'out', '_lothras')
SOURCES = [HERE, os.path.join(ROOT, 'scenes', 'highneedle'), os.path.join(ROOT, 'blockrender')]
ENV = 'LOTHRAS_CITY_CACHE'
PROTOCOL = pickle.HIGHEST_PROTOCOL

_memo = {}                 # key -> the pickled bytes, for this process


def source_key(street=True):
    """A hash of everything the build depends on (see the module notes)."""
    import numpy
    h = hashlib.sha256()
    h.update(f'{sys.version}\0numpy {numpy.__version__}\0protocol {PROTOCOL}\0street {street}\0'.encode())
    for src in SOURCES:
        for base, dirs, files in os.walk(src):
            dirs[:] = sorted(d for d in dirs if d != '__pycache__')
            for f in sorted(files):
                if f.endswith('.pyc'):
                    continue
                p = os.path.join(base, f)
                h.update(os.path.relpath(p, ROOT).replace(os.sep, '/').encode() + b'\0')
                with open(p, 'rb') as fh:
                    h.update(fh.read())
                h.update(b'\0')
    return h.hexdigest()[:20]


def _paths():
    """The city's and the style's folders on sys.path: building, and unpickling, import their modules."""
    for p in (HERE, os.path.join(ROOT, 'scenes', 'highneedle')):
        if p not in sys.path:
            sys.path.insert(0, p)


def _build(street):
    import citykit as K
    import lothras as C        # the module, never __main__: the pickle names its functions by module
    M, t = K.load_mountain()
    w, a, towers = C.build_city(M, t, street=street)
    return pickle.dumps((t, w, a, towers), protocol=PROTOCOL)


def _read(path):
    """The cache file's bytes if it is there and loads, else None (a broken file is built again)."""
    try:
        with open(path, 'rb') as f:
            data = f.read()
        pickle.loads(data)
        return data
    except FileNotFoundError:
        return None
    except Exception:          # truncated, or pickled by code that has since moved: build afresh
        return None


class _Lock:
    """An exclusive lock on a file (fcntl; no lock where there is none, as on Windows: the
    atomic rename still keeps the cache whole, the processes just build side by side)."""

    def __init__(self, path):
        self.path = path
        self.f = None

    def __enter__(self):
        try:
            import fcntl
        except ImportError:
            return self
        self.f = open(self.path, 'a')
        fcntl.flock(self.f, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        if self.f is not None:
            import fcntl
            fcntl.flock(self.f, fcntl.LOCK_UN)
            self.f.close()


def _write(path, data):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix='.city-', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    name = os.path.basename(path)
    for f in os.listdir(os.path.dirname(path)):        # older caches, from other sources
        if f.startswith('city-') and f.endswith('.pickle') and f != name:
            try:
                os.remove(os.path.join(os.path.dirname(path), f))
            except OSError:
                pass


def _data(street):
    key = source_key(street)
    if key in _memo:
        return _memo[key]
    _paths()
    if os.environ.get(ENV, '1') == '0':
        data = _build(street)
    else:
        os.makedirs(CACHE_DIR, exist_ok=True)
        path = os.path.join(CACHE_DIR, f'city-{key}.pickle')
        data = _read(path)
        if data is None:
            with _Lock(os.path.join(CACHE_DIR, 'city.lock')):
                data = _read(path)   # built while this one waited
                if data is None:
                    data = _build(street)
                    _write(path, data)
    _memo[key] = data
    return data


def load_city(street=True):
    """(t, w, a, towers): the mountain's Terrain (citykit.load_mountain) and lothras.build_city(M, t, street)'s
    city World, central anchors and peak needles, a fresh copy on every call."""
    return pickle.loads(_data(street))
