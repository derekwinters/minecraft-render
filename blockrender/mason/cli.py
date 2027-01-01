"""Build everything for Mason files: pictures, the 3D viewer and schematics.

    python -m blockrender.mason build <file-or-folder> [more ...]
        [--out out] [--views standard|all|iso,front,...] [--jobs N]
        [--no-exports] [--force] [--list] [--debug]
    python -m blockrender.mason to-yaml house.mason [-o house.mason.yaml] [--debug]
    python -m blockrender.mason to-yaml --check <file-or-folder> [more ...]
    python -m blockrender.mason to-mason house.mason.yaml [-o house.mason] [--debug]
    python -m blockrender.mason to-mason --check <file-or-folder> [more ...]
    python -m blockrender.mason keys [word ...]
    python -m blockrender.mason reference [word ...] [--json]
    python -m blockrender.mason render house.mason.yaml [--swap "OLD=NEW" ...] [--view iso|front|...] [-o out.png]

Every file is checked first (check.py): each mistake in every file is
said on a line of its own (file:line:column, the building, the key, what
is allowed), and nothing is built. `--debug` shows the Python traceback
of an error.

`render` builds one file and draws one view of it with no labels, to
out/<file>_<view>.png (or -o); each `--swap` comes after the file's own
swaps and wins for the same block (swap.py).

A building file is Mason's YAML form (`.mason.yaml`, `.mason.yml`), the
default, or Mason lines (`.mason`); `to-mason` writes the second from the
first, `to-yaml` the first from the second. A YAML file needs no `.mason`
beside it. `keys` lists each word's YAML mapping keys (`keys tower`: every key of
the tower's and how it is written). `reference` (reference.py) gives
the language reference as data: each word's meaning, example and keys,
from the docs' Words table and yaml_parts, and the ladder steps that add it.
`to-yaml --check` writes nothing: it names each `.mason.yaml` twin that
`to-yaml` wrote (of the files named, or under the folders) and that is
not what it writes now, and exits 1 if there is one.
`to-mason` (to_mason.py) writes the `.mason` twin of a building written
first in YAML, and `to-mason --check` names each twin it wrote that is
stale.
A folder means every building file in it, a YAML twin of a .mason file
left out. For each building file `build` writes, with no script of its own:

    <out>/<name>_<view>.png          the pictures pictures.py plans (iso,
                                     rear, front, section, compare, ...)
    <out>/<name>_3d/<name>.litematic Litematica schematic
    <out>/<name>_3d/<name>.nbt       structure-block file (or _tile_*.nbt)
    <out>/<name>_3d/<name>_viewer.html   the layer-by-layer 3D viewer
    <out>/<name>_3d/<name>_placement.txt the corner to paste at

`<name>` and the rest come from the file's sidecars (load.py). The same
files always give the same bytes. Two things keep it quick:

- a picture is drawn again only when something it depends on changed:
  each output's key (a hash of the building file, its sidecars, its theme,
  the file it builds on, the library's code and the view) is kept in
  <out>/_mason/<name>.json, and an output whose key matches and whose file
  is there is skipped, its time set to now as if written (`--force`
  draws everything);
- the pictures of every file are drawn in parallel, one process per core
  (`--jobs`).

Reference: docs/tools/mason.md, "Pictures from the command line".
"""
import argparse
import glob
import hashlib
import json
import multiprocessing
import os
import sys
import time

from ..export import Placement, export, export_formats, mcstructure_prefix
from .site import EARTH, GROUND
from .labels import parent_of, theme_file, REPO
from .load import load, settings, sources
from .pictures import draw, plan, select
from .check import MasonErrors, check_file
from .reading import MasonError
from .yaml_form import WRITTEN, to_yaml
from . import to_mason as mason_form

FORMATS = ('litematic', 'nbt', 'mcstructure', 'mcpack', 'html')
CACHE = '_mason'                 # <out>/_mason/<name>.json: the key of each output written
_PLANNED = {}                    # {path: (Build, Settings, [View])}, shared with forked workers
_LIB = None


def library_key():
    """A hash of the library's code and data: a change to any of it draws everything again."""
    global _LIB
    if _LIB is None:
        h = hashlib.sha256()
        lib = os.path.join(REPO, 'blockrender')
        for d, dirs, files in sorted(os.walk(lib)):
            dirs[:] = sorted(x for x in dirs if x != '__pycache__' and x != 'tools')
            for f in sorted(files):
                if f.endswith(('.py', '.json', '.html')):
                    p = os.path.join(d, f)
                    h.update(os.path.relpath(p, lib).encode() + b'\0')
                    with open(p, 'rb') as fh:
                        h.update(fh.read())
        _LIB = h.hexdigest()
    return _LIB


def _hash_files(h, paths):
    for p in paths:
        h.update(os.path.basename(p).encode() + b'\0')
        with open(p, 'rb') as f:
            h.update(f.read())


def input_key(b, s):
    """A hash of everything a file's outputs depend on but the view: the file,
    its sidecars, its theme, the file it builds on, and the library."""
    h = hashlib.sha256(library_key().encode())
    parent = s.builds_on or parent_of(s.path)
    files = [s.path, *s.sidecars, os.path.join(REPO, theme_file(b))] + ([parent] if parent else []) + \
        ([s.of] if s.of else []) + ([changes_from(s)] if s.placement.get('changes') else []) + \
        list(b.__dict__.get('depends', ()))   # files the file names (twin towers' tower)
    _hash_files(h, [f for f in files if os.path.isfile(f)])
    h.update(repr(sorted((k, repr(v)) for k, v in vars(s).items() if k != 'sidecars')).encode())
    return h.hexdigest()


def picture_name(s, view):
    """A view's picture's name, without '.png': the sidecar's `files` name
    for it, else <name>_<view>."""
    return s.files.get(view, f'{s.name}_{view}')


def compare_key(s):
    """A hash of what the comparison builds: the other Mason file and its
    theme, or every .py file in its folder's tree."""
    h = hashlib.sha256()
    folder = s.compare['folder']
    if s.compare.get('mason'):
        other = os.path.normpath(os.path.join(folder, s.compare['mason']))
        _hash_files(h, [other] + sorted(glob.glob(os.path.join(os.path.dirname(other), '*.theme'))))
        return h.hexdigest()
    for d, dirs, files in sorted(os.walk(folder)):
        dirs[:] = sorted(x for x in dirs if x != '__pycache__')
        _hash_files(h, [os.path.join(d, f) for f in sorted(files) if f.endswith('.py')])
    return h.hexdigest()


def prepare(path, overrides):
    """Compile and plan one file (once per process)."""
    path = os.path.abspath(path)
    if path not in _PLANNED:
        b, s = load(path), settings(path, overrides)
        _PLANNED[path] = (b, s, plan(b, s))
    return _PLANNED[path]


def formats(s):
    """The formats a file's exports write: the sidecar's list (or the default), with the
    Bedrock pair beside any Java schematic unless the sidecar says bedrock = false."""
    if s.exports is False:
        return ()
    return export_formats(FORMATS if s.exports is True else tuple(s.exports), s.bedrock)


def outputs(path, overrides, out, views=None):
    """[(job, the files it writes, its key)] for one file: one job per picture, and one for the exports."""
    b, s, vs = prepare(path, overrides)
    base = input_key(b, s)
    jobs = []
    for v in select(vs, views or s.views):
        key = base + v.name + (compare_key(s) if v.name == 'compare' else '')
        jobs.append(((path, v.name), [os.path.join(out, picture_name(s, v.name) + '.png')],
                     hashlib.sha256(key.encode()).hexdigest()))
    fm = formats(s)
    if fm:
        prefix = os.path.join(out, export_folder(s), s.name)
        bprefix = mcstructure_prefix(prefix)               # Bedrock names: lower case
        files = [{'litematic': prefix + '.litematic', 'nbt': prefix + '.nbt', 'html': prefix + '_viewer.html',
                  'obj': prefix + '.obj', 'json': prefix + '_blocks.json',
                  'mcstructure': bprefix + '.mcstructure', 'mcpack': bprefix + '_bedrock.mcpack'}[f]
                 for f in fm] + [prefix + '_placement.txt']
        if s.placement.get('changes'):                    # the work from the build as it stands
            files.append(prefix + '_changes.txt')
        if getattr(b, 'materials', None):                 # a ship's things, written with the 3D files
            files.append(prefix + '_decor_materials.txt')
        if 'obj' in fm:                                   # the .obj's materials, written with it
            files.insert(files.index(prefix + '.obj') + 1, prefix + '.mtl')
        for f, pre, ext in (('nbt', prefix, '.nbt'), ('mcstructure', bprefix, '.mcstructure')):
            if f in fm and not os.path.exists(pre + ext):      # a big build: in tiles,
                i = files.index(pre + ext)                      # kept current with the rest
                files[i:i + 1] = sorted(glob.glob(glob.escape(pre) + '_tile_*' + ext))
        jobs.append(((path, '3d'), files, hashlib.sha256((base + '3d' + repr(fm)).encode()).hexdigest()))
    return s, jobs


def export_folder(s):
    """The folder under <out> a file's 3D files go in: <name>_3d, or the
    sidecar's `[placement] folder = "windmill"`."""
    return s.placement.get('folder') or f'{s.name}_3d'


def changes_from(s):
    """The file the sidecar's `[placement] changes` names, absolute."""
    return os.path.normpath(os.path.join(os.path.dirname(s.path), s.placement['changes']))


def _state(blk):
    p = ','.join(f'{k}={v}' for k, v in sorted(blk.props.items()) if v not in (None, False))
    return blk.name + (f'[{p}]' if p else '')


def write_changes(b, s, place, path):
    """`<name>_changes.txt`: the work from the build the sidecar's
    `[placement] changes = "as_built.mason.yaml"` makes (the same site and
    frame) to this one, block by block in world coordinates: every block to
    take out, and every block to place (into air, or replacing the one shown
    after "was") -> (taken out, placed)."""
    other = changes_from(s)
    before, after = place.apply(load(other).world).blocks, place.apply(b.world).blocks
    removed = sorted((q, _state(before[q])) for q in before if q not in after)
    placed = sorted((q, _state(after[q]), _state(before[q]) if q in before else '') for q in after
                    if q not in before or before[q] != after[q])
    new = sum(1 for _, _, was in placed if not was)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'{s.title}: the work on the build as it stands, in world coordinates\n')
        f.write(f'(from {os.path.basename(other)} to {os.path.basename(s.path)})\n\n')
        f.write(f'TAKE OUT ({len(removed)} blocks; they are air afterwards)\n')
        for (x, y, z), st in removed:
            f.write(f'  {x:6d} {y:4d} {z:6d}  {st}\n')
        f.write(f'\nPLACE ({len(placed)} blocks: {new} into air, {len(placed) - new} replacing '
                'the block shown after "was")\n')
        for (x, y, z), st, was in placed:
            f.write(f'  {x:6d} {y:4d} {z:6d}  {st}' + (f'   (was {was})' if was else '') + '\n')
    return len(removed), len(placed)


def warnings_of(b):
    """Each warning the compiler gave a Build and its other buildings: a
    thing the file asks for that can't be built (a wall's windows with no
    room on any storey)."""
    return list(dict.fromkeys(b.warnings + [x for o in b.others.values() for x in getattr(o, 'warnings', [])]))


def exported(world, p):
    """The blocks a file's 3D files hold: all of them, or with the sidecar's
    `[placement] ground = false` without the site's plain ground (the grass
    at y -1), and with `box = {x = [0, 13], z = [0, 29]}` only those inside
    it (inclusive, in the file's own frame), and with `cut = [{x = [11, 13], y = [-1, -1],
    z = [27, 29]}]` none inside those."""
    box, cuts = p.get('box') or {}, p.get('cut') or []
    inside = lambda b, c: all(b[a][0] <= v <= b[a][1] for a, v in zip('xyz', c) if a in b)
    if p.get('ground', True) is not False and not box and not cuts:
        return world
    from ..world import World
    keep = World()
    for (x, y, z), blk in world.blocks.items():
        if p.get('ground', True) is False and y == -1 and blk.name == GROUND:
            continue
        if box and not inside(box, (x, y, z)) or any(inside(c, (x, y, z)) for c in cuts):
            continue
        keep.blocks[(x, y, z)] = blk
    return keep


def run_job(args):
    """Draw one picture, or write one file's exports -> (job, seconds)."""
    (path, what), overrides, out = args
    t = time.perf_counter()
    b, s, vs = prepare(path, overrides)
    if what == '3d':
        p = s.placement
        place = Placement(offset=tuple(p.get('offset', (0, 0, 0))), rotate=p.get('rotate', 0),
                          mirror_x=p.get('mirror_x', False))
        world = exported(b.world, p)
        if p.get('earth', True) is False:             # the 3D files leave out the site's earth under its ground row
            from ..world import World
            earthless = World()
            earthless.blocks = {k: v for k, v in world.blocks.items() if not (k[1] < -1 and v.name == EARTH)}
            world = earthless
        export(world, os.path.join(out, export_folder(s), s.name), formats=formats(s), placement=place,
               name=s.name, title=s.title, note=f'Built from {os.path.basename(path)} by blockrender.mason',
               quiet=True, bedrock=False,                # formats(s) has already added the Bedrock pair
               site=False)                               # the viewer's materials: the building, not its site's ground
        if p.get('note'):                             # the sidecar's words on where it goes, at the note's top
            txt = os.path.join(out, export_folder(s), f'{s.name}_placement.txt')
            with open(txt, encoding='utf-8') as f:
                lines = f.read().split('\n')
            lines[1:1] = [''] + p['note'].strip().split('\n')
            with open(txt, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))
        if getattr(b, 'materials', None):              # a ship's things: what to bring, as a list
            from .ship import materials_text
            with open(os.path.join(out, export_folder(s), f'{s.name}_decor_materials.txt'), 'w', encoding='utf-8') as f:
                f.write(materials_text(s.title, b.materials))
        if p.get('changes'):                          # the work from the build as it stands
            write_changes(b, s, place, os.path.join(out, export_folder(s), f'{s.name}_changes.txt'))
    else:
        v = next(v for v in vs if v.name == what)
        draw(b, v, os.path.join(out, picture_name(s, what) + '.png'))
    return (path, what), time.perf_counter() - t


def read_cache(out, name):
    try:
        with open(os.path.join(out, CACHE, name + '.json')) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def write_cache(out, name, keys):
    os.makedirs(os.path.join(out, CACHE), exist_ok=True)
    with open(os.path.join(out, CACHE, name + '.json'), 'w') as f:
        json.dump(keys, f, indent=1, sort_keys=True)
        f.write('\n')


def build(targets, out='out', views=None, jobs=None, exports=True, force=False, listing=False, quiet=False):
    """Build every file the targets name -> {path: [files written or kept]}."""
    t0 = time.perf_counter()
    overrides = {} if exports else {'exports': False}
    paths = [os.path.abspath(p) for t in targets for p in sources(t)]
    todo, kept, made, names = [], {}, {}, {}
    for path in paths:
        s, js = outputs(path, overrides, out, views)
        if not quiet and not listing:
            for said in warnings_of(_PLANNED[path][0]):
                print(f'warning: {said}', file=sys.stderr)
        if s.name in names:
            raise MasonError(f'{path}: writes the same files as {names[s.name]} ({s.name}_*): '
                             'give one a name in its sidecar')
        names[s.name] = path
        cache = {} if force else read_cache(out, s.name)
        made[path] = [f for _, files, _ in js for f in files]
        for job, files, key in js:
            if listing:
                continue
            if cache.get(job[1]) == key and all(os.path.exists(f) for f in files):
                kept.setdefault(path, []).append(job[1])
                for f in files:                       # current: as if written now (the render tool
                    os.utime(f)                       # lists the files a run touched)
            else:
                todo.append((job, key, s.name))
    if listing:
        for path in paths:
            print('\n'.join(made[path]))
        return made
    os.makedirs(out, exist_ok=True)
    args = [(job, overrides, out) for job, _, _ in todo]
    n = max(1, min(jobs or os.cpu_count() or 1, len(args)))
    if n > 1 and 'fork' in multiprocessing.get_all_start_methods():
        with multiprocessing.get_context('fork').Pool(n) as pool:   # the workers share the plans
            done = pool.map(run_job, args, chunksize=1)
    else:
        done = [run_job(a) for a in args]
    took = dict(done)
    for name in sorted(set(nm for _, _, nm in todo)):   # every output's key, once it is written
        keys = read_cache(out, name)
        keys.update({job[1]: key for job, key, nm in todo if nm == name})
        write_cache(out, name, keys)
    if not quiet:
        for path in paths:
            mine = [(job[1], took[job]) for job, _, _ in todo if job[0] == path]
            skip = kept.get(path, [])
            said = ', '.join(f'{w} {t:.1f}s' for w, t in mine) or 'nothing'
            print(f'{os.path.relpath(path)}: drew {said}' + (f'; unchanged: {", ".join(skip)}' if skip else ''))
        print(f'{len(paths)} file(s): {len(todo)} output(s) written, '
              f'{sum(len(v) for v in kept.values())} unchanged, {time.perf_counter() - t0:.1f} s with {n} job(s)')
    return made


def stale_twins(targets):
    """The `.mason.yaml` twins of the .mason files the targets name (a
    folder: every one under it) that `to-yaml` wrote (they say so on a line
    of their top note) and that are not what it writes from them now. A
    twin written by hand is left to the tests, which build both; a YAML
    file with no .mason beside it is its own source and is left out."""
    found = []
    for t in targets:
        if os.path.isdir(t):
            found += sorted(os.path.join(d, f) for d, _, fs in os.walk(t) for f in fs if f.endswith('.mason'))
        elif os.path.isfile(t):
            found.append(t.removesuffix('.yaml') if t.endswith('.mason.yaml') else t)
        else:
            raise MasonError(f'{t}: no such file or folder')
    stale = []
    for path in found:
        twin = path + '.yaml'
        if not path.endswith('.mason') or not os.path.isfile(twin) or not os.path.isfile(path):
            continue                                   # no twin, or a YAML file with no .mason: nothing to hold
        with open(path, encoding='utf-8') as f, open(twin, encoding='utf-8') as g:
            mine = g.read()
            if WRITTEN in mine and to_yaml(f.read(), os.path.basename(path)) != mine:
                stale.append(twin)
    return stale


def _to_yaml(a):
    """`to-yaml`: a .mason file's YAML form (yaml_form.py), which builds
    the same blocks; with --check, the twins that are not that form."""
    if a.check:
        stale = stale_twins(a.file)
        for twin in stale:
            print(f'{os.path.relpath(twin)}: stale; write it again with: python -m blockrender.mason to-yaml '
                  f'{os.path.relpath(twin.removesuffix(".yaml"))} -o {os.path.relpath(twin)}')
        return 1 if stale else 0
    if len(a.file) != 1:
        raise MasonError('to-yaml writes one file at a time (or give --check to check several)')
    path = a.file[0]
    checked(path)
    with open(path, encoding='utf-8') as f:
        text = to_yaml(f.read(), os.path.basename(path))
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


def _to_mason(a):
    """`to-mason`: a .mason.yaml file's Mason lines (to_mason.py), which
    build the same blocks; with --check, the twins that are not those lines."""
    if a.check:
        stale = mason_form.stale_twins(a.file)
        for twin in stale:
            print(f'{os.path.relpath(twin)}: stale; write it again with: python -m blockrender.mason to-mason '
                  f'{os.path.relpath(twin)}.yaml -o {os.path.relpath(twin)}')
        return 1 if stale else 0
    if len(a.file) != 1:
        raise MasonError('to-mason writes one file at a time (or give --check to check several)')
    path = a.file[0]
    checked(path)
    with open(path, encoding='utf-8') as f:
        text = mason_form.to_mason(f.read(), os.path.basename(path))
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


def _keys(a):
    """`keys`: the keys of each word's YAML mapping and how each is written
    (yaml_parts.PARTS), so a file can be written without reading the code."""
    from .reading import _hint
    from .yaml_parts import PARTS, alias, example
    from .words import WORDS, _known
    words = [_known(w.replace('_', ' ').lower()) for w in a.words] or list(PARTS)
    for word in words:
        if word not in PARTS:
            raise MasonError(f"'{word}' takes no mapping: write its line's text" if word in WORDS else
                             f"unknown word '{word}'.{_hint(word, list(PARTS))}")
        print(f'{word}:  like {word}: {example(word)}')
        if a.words:
            for p in PARTS[word]:
                print(f'  {p.key}: ' + (f'a list of mappings, each {example(word, p.key)}' if p.group else
                                         example(word, p.key)))
            guessed = sorted(k for k in ('width', 'depth', 'height', 'side', 'place', 'corner', 'where', 'wall',
                                         'material') if alias(word, k))
            if guessed:
                print('  also read: ' + ', '.join(f'{k} (= {alias(word, k)})' for k in guessed))
    return 0


def _reference(a):
    """`reference`: reference.py's data, as JSON or a few lines a word."""
    from .reference import describe, reference
    from .words import _known
    ref = reference()
    unknown = [w for w in a.words if _known(w) not in ref['words']]
    if unknown:
        raise MasonError(f"not a Mason word: {', '.join(unknown)}")
    if a.json:
        if a.words:
            ref = {**ref, 'words': {_known(w): ref['words'][_known(w)] for w in a.words}}
        print(json.dumps(ref, indent=1, ensure_ascii=False))
        return 0
    for w in a.words or ref['words']:
        print(describe(ref['words'][_known(w)]))
    return 0


def _render(a):
    """`render`: one view of one file, no labels, with any `--swap`s after the file's own."""
    from .. import Style, iso, ortho, render
    from .compiler import compile_file
    checked(a.file)
    b = compile_file(a.file, a.swap)
    name = os.path.basename(a.file).split('.')[0]
    out = a.out or os.path.join('out', f'{name}_{a.view}.png')
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    camera = iso('front-left') if a.view == 'iso' else ortho(a.view)
    swapped = ', '.join(a.swap)
    render(b.world, camera, out, style=Style(ao=0.3), title=name + (f'  (swapped: {swapped})' if swapped else ''))
    print(out)
    return 0


def checked(*targets):
    """Check every building file the targets name (check.py) before any is
    built: every mistake in every file, at once."""
    problems = [p for t in targets for path in sources(t) for p in check_file(path)]
    if problems:
        raise MasonErrors(problems)


def _build(a):
    checked(*a.targets)
    views = a.views.split(',') if a.views and ',' in a.views else a.views
    build(a.targets, a.out, views, a.jobs, not a.no_exports, a.force, a.list)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.mason',
                                 description='Build the pictures, the 3D viewer and the schematics of Mason '
                                             'files, write a .mason file in its YAML form or a YAML file as '
                                             'Mason lines, or render one view.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    bp = sub.add_parser('build', help='build every output of a building file or a folder of them')
    bp.add_argument('targets', nargs='+', help='a building file (.mason, .mason.yaml) or a folder of them')
    bp.add_argument('--out', default='out', help='output folder (default: out)')
    bp.add_argument('--views', help="'standard' (default), 'all', or names: iso,rear,front,section,compare,...")
    bp.add_argument('--jobs', type=int, help='processes drawing at once (default: one per core)')
    bp.add_argument('--no-exports', action='store_true', help='pictures only: no viewer or schematics')
    bp.add_argument('--force', action='store_true', help='draw every output, changed or not')
    bp.add_argument('--list', action='store_true', help='print the files it would write, and stop')
    bp.set_defaults(run=_build)
    tp = sub.add_parser('to-yaml', help="write a .mason file's YAML form")
    tp.add_argument('file', nargs='+', help='the .mason file (with --check: files or folders)')
    tp.add_argument('-o', '--out', help='write to this file (a .mason.yaml), not to the screen')
    tp.add_argument('--check', action='store_true',
                    help='write nothing; list each .mason.yaml twin that is not what to-yaml writes, exit 1 if any')
    tp.set_defaults(run=_to_yaml)
    mp = sub.add_parser('to-mason', help="write a .mason.yaml file's Mason lines (its .mason twin)")
    mp.add_argument('file', nargs='+', help='the .mason.yaml file (with --check: files or folders)')
    mp.add_argument('-o', '--out', help='write to this file (a .mason), not to the screen')
    mp.add_argument('--check', action='store_true',
                    help='write nothing; list each .mason twin to-mason wrote that is stale, exit 1 if any')
    mp.set_defaults(run=_to_mason)
    kp = sub.add_parser('keys', help="list the keys of each word's YAML mapping and how each is written")
    kp.add_argument('words', nargs='*', help='words to show every key of (default: every word, one line each)')
    kp.set_defaults(run=_keys)
    fp = sub.add_parser('reference', help="the language reference as data: each word's meaning, example, keys "
                                         'and ladder steps')
    fp.add_argument('words', nargs='*', help='words to show (default: every word)')
    fp.add_argument('--json', action='store_true', help='print it all as JSON, as the live editor reads it')
    fp.set_defaults(run=_reference)
    rp = sub.add_parser('render', help='build a building file and draw one view of it, with no labels')
    rp.add_argument('file', help='the .mason (or .mason.yaml) file')
    rp.add_argument('--swap', action='append', default=[], metavar='"OLD=NEW"',
                    help="swap a block, after the file's own swaps (it wins for the same block), like "
                         "--swap 'white concrete=quartz' (repeatable)")
    rp.add_argument('--view', default='iso', choices=('iso', 'front', 'back', 'left', 'right', 'top'))
    rp.add_argument('-o', '--out', help='the PNG to write (default out/<file>_<view>.png)')
    rp.set_defaults(run=_render)
    for p in (bp, tp, mp, kp, fp, rp):
        p.add_argument('--debug', action='store_true', help='show the Python traceback of an error')
    a = ap.parse_args(argv)
    try:
        return a.run(a)
    except MasonErrors as e:
        for p in e.problems:
            print(f'error: {p}', file=sys.stderr)
        files = len({p.src for p in e.problems})
        print(f'{len(e.problems)} mistake(s) in {files} file(s); nothing was built', file=sys.stderr)
        return 1
    except MasonError as e:
        if a.debug:
            raise
        print(f'error: {e}', file=sys.stderr)
        return 1
    except Exception as e:   # a bug, or a file the system can't read: one line, the traceback on --debug
        if a.debug:
            raise
        print(f'error: {type(e).__name__}: {e} (run again with --debug for the traceback)', file=sys.stderr)
        return 1
