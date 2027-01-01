"""Render styles from their manifests into a site layout with an index.json.

    python -m blockrender.tools render --all [--jobs N] [--out DIR] [--keep-going]
    python -m blockrender.tools render --style SLUG [--module ID ...]

Each selected scene runs once, in its own process, with the style root as
working directory (the `python -m blockrender` contract). After every scene has
finished, the files each group's `outputs` / `exports` globs matched are copied
to `<out>/<style>/<group>/` (variants: `<out>/<style>/<module>/<variant>/`)
and described in `<out>/index.json`. Images the scenes wrote that no manifest
`outputs` glob lists are recorded under `render_check` in index.json (R12); the
`site-coverage` command fails on them. The specification, with a requirement per
behaviour, is docs/tools/render-cli.md. Standard library plus Pillow only.
"""
from __future__ import annotations

import argparse
import fnmatch
import glob as globmod
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from blockrender import style as B
from blockrender.tools.run_scene import WRITES_ENV

INDEX_SCHEMA = 1
LIB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # blockrender/
REPO_DIR = os.path.dirname(LIB_DIR)                                     # holds blockrender/
DEFAULT_OUT = 'site-renders'
SCENE_ENV_RESERVED = ('OUT', WRITES_ENV)   # dropped from the inherited environment (R2)
LOG_DIR = '_logs'
IMAGE_EXTS = ('.png', '.jpg', '.jpeg', '.gif', '.webp')   # files that count as renders (R12)
GLOB_RE = re.compile(r'[*?\[]')
TIMINGS_FILE = 'scenes/render-timings.json'   # per-scene seconds for shards (R13)
TIMINGS_SCHEMA = 1
DEFAULT_SECONDS = 1.0


# --------------------------------------------------------------------------- helpers

def library_hash():
    """'sha256:<hex>' over the relative path and bytes of every file in blockrender/
    (__pycache__ and *.pyc excluded)."""
    h = hashlib.sha256()
    for base, dirs, files in os.walk(LIB_DIR):
        dirs[:] = sorted(d for d in dirs if d != '__pycache__')
        for f in sorted(files):
            if f.endswith('.pyc'):
                continue
            p = os.path.join(base, f)
            h.update(os.path.relpath(p, LIB_DIR).replace(os.sep, '/').encode() + b'\0')
            with open(p, 'rb') as fh:
                h.update(fh.read())
            h.update(b'\0')
    return 'sha256:' + h.hexdigest()


def git_state(root):
    """(commit or None, dirty) of the git work tree that holds `root`."""
    try:
        commit = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True,
                                text=True, check=True).stdout.strip() or None
        dirty = bool(subprocess.run(['git', '-C', root, 'status', '--porcelain'],
                                    capture_output=True, text=True, check=True).stdout.strip())
        return commit, dirty
    except (OSError, subprocess.CalledProcessError):
        return None, False


def view_name(file, glob, gid):
    """The view part of an output file name, as words: the base name without its
    extension, minus the glob's literal prefix (or, for a glob without wildcards,
    minus everything up to and including the group id)."""
    stem = os.path.splitext(file)[0]
    pat = glob.rsplit('/', 1)[-1]
    m = GLOB_RE.search(pat)
    view = stem
    if m:
        prefix = pat[:m.start()]
        if stem.startswith(prefix):
            view = stem[len(prefix):]
    else:
        token = gid.replace('-', '_') + '_'
        i = stem.find(token)
        if i >= 0 and stem[i + len(token):]:
            view = stem[i + len(token):]
    view = view.replace('_', ' ').strip()
    return view or stem.replace('_', ' ').strip()


def image_size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None, None


def scene_label(s):
    return ' '.join([s.path, *s.args])


def log_name(s):
    name = s.path.replace('/', '__')
    if s.args or s.env:
        name += '-' + hashlib.sha1(repr(s.key).encode()).hexdigest()[:8]
    return name + '.log'


def snapshot(root):
    """{'out/...': mtime_ns} of every file under <root>/out."""
    snap = {}
    base = os.path.join(root, 'out')
    for d, _, files in os.walk(base):
        for f in files:
            p = os.path.join(d, f)
            snap[os.path.relpath(p, root).replace(os.sep, '/')] = os.stat(p).st_mtime_ns
    return snap


def _rmtree(p):
    if os.path.isdir(p):
        shutil.rmtree(p)


# --------------------------------------------------------------------------- running

def run_scene(scene, root, log_path, writes_path=None):
    """Run one scene in its own process; return its exit code. With writes_path, the
    scene appends the path of every image it saves through Pillow to that file."""
    cmd = [sys.executable, '-m', 'blockrender.tools.run_scene', scene.path, *scene.args]
    env = dict(os.environ)
    # Scenes write to <root>/out/ (R2); several read OUT (default 'out') to
    # allow a different folder by hand. A caller's OUT must not leak in and
    # move their files elsewhere; only the manifest's env may set it.
    for k in SCENE_ENV_RESERVED:
        env.pop(k, None)
    env.update(dict(scene.env))
    if writes_path:
        env[WRITES_ENV] = writes_path
    env['PYTHONPATH'] = os.pathsep.join(p for p in (REPO_DIR, env.get('PYTHONPATH')) if p)
    shown = ' '.join(['python -m blockrender.tools.run_scene', scene.path, *scene.args])
    with open(log_path, 'w') as log:
        log.write(f'$ {shown}\n')
        for k, v in scene.env:
            log.write(f'# env {k}={v}\n')
        log.flush()
        try:
            code = subprocess.run(cmd, cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT,
                                  stdin=subprocess.DEVNULL).returncode
        except OSError as e:
            log.write(f'cannot start: {e}\n')
            code = 127
        log.write(f'\n# exit code {code}\n')
    return code


def run_all(scenes, root, log_dir, jobs, keep_going, writes_dir=None, seconds=None):
    """Run scenes (at most `jobs` at once), starting them in the order given. Returns
    {scene key: exit code or None when skipped}. Without keep_going no new scene
    starts after a failure. With writes_dir, each scene records the images it saves
    in <writes_dir>/<log name>.writes (see read_writes). With a `seconds` dict, each
    scene's wall time is stored in it under its key."""
    stop = threading.Event()
    results = {}

    def one(s):
        if stop.is_set():
            results[s.key] = None
            return
        wp = os.path.join(writes_dir, log_name(s) + '.writes') if writes_dir else None
        t = time.monotonic()
        code = run_scene(s, root, os.path.join(log_dir, log_name(s)), wp)
        if seconds is not None:
            seconds[s.key] = time.monotonic() - t
        results[s.key] = code
        if code != 0 and not keep_going:
            stop.set()

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        list(ex.map(one, scenes))
    return results


def read_writes(scenes, root, writes_dir):
    """{scene key: set of 'out/...' paths} of the images each scene saved (R12)."""
    writes = {}
    for s in scenes:
        paths = set()
        p = os.path.join(writes_dir, log_name(s) + '.writes')
        if os.path.isfile(p):
            with open(p) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        paths.add(os.path.relpath(line, root).replace(os.sep, '/'))
        writes[s.key] = paths
    return writes


def is_render(path):
    """True for an image file ('out/...') by its extension."""
    return path.lower().endswith(IMAGE_EXTS)


def is_scratch(path):
    """True when a folder or file name under out/ starts with '_' (out/_tiles/x.png):
    the convention for intermediate images, such as the tiles a scene pastes into a
    comparison sheet. Scratch images are not renders and need no manifest entry."""
    return any(part.startswith('_') for part in path.split('/')[1:])


def listed_outputs(found, root):
    """Every file under root matched by an `outputs` glob of any render, module or
    variant of any style (all manifests, whatever was selected)."""
    listed = set()
    for b in found:
        for g in b.groups:
            for e in g.outputs + [o for v in g.variants for o in v.outputs]:
                listed.update(p.replace(os.sep, '/') for p in
                              globmod.glob(e.glob, root_dir=root, recursive=True))
    return listed


def unlisted_writers(found, scenes, fresh, writes, root):
    """({source: [scenes that wrote it, in scene order]} of every fresh image that no
    `outputs` glob lists, sorted scratch images) (R12)."""
    listed = listed_outputs(found, root)
    images = sorted(p for p in fresh if is_render(p))
    scratch = [p for p in images if is_scratch(p)]
    by = {p: [s for s in scenes if p in writes.get(s.key, ())]
          for p in images if p not in listed and not is_scratch(p)}
    return by, scratch


def describe_unlisted(found, by):
    """The `render_check.unlisted` list: each unlisted image with the scenes, styles
    and groups that wrote it, sorted by path."""
    owner = {}                     # scene key -> (style slug, [group labels])
    for b in found:
        for g in b.groups:
            for s in g.scenes:
                owner.setdefault(s.key, (b.slug, []))[1].append(f'{b.slug}/{g.id}')
    unlisted = []
    for p in sorted(by):
        slugs, groups = [], []
        for s in by[p]:
            slug, gl = owner.get(s.key, (None, []))
            if slug and slug not in slugs:
                slugs.append(slug)
            groups += [x for x in gl if x not in groups]
        unlisted.append({'source': p, 'scenes': [scene_label(s) for s in by[p]],
                         'styles': slugs, 'groups': groups})
    return unlisted


def check_entry(found, by, scratch, counts, selection, scene_seconds=None, wall=None):
    """The `render_check` entry of index.json (R12). counts: (run, failed, skipped)."""
    check = {'selection': selection,
             'scenes_run': counts[0], 'scenes_failed': counts[1], 'scenes_skipped': counts[2],
             'unlisted': describe_unlisted(found, by), 'scratch': scratch}
    if scene_seconds is not None:
        check['scene_seconds'] = scene_seconds
        check['wall_seconds'] = round(wall or 0.0, 1)
    return check


def result_counts(results):
    """(run, failed, skipped) of {scene key: exit code or None}."""
    codes = list(results.values())
    return (sum(1 for c in codes if c is not None),
            sum(1 for c in codes if c not in (0, None)),
            sum(1 for c in codes if c is None))


def render_check(found, scenes, results, fresh, writes, root, selection, seconds=None,
                 wall=None):
    """The `render_check` entry of index.json (R12): every fresh image that no
    `outputs` glob lists, with the scenes, styles and groups that wrote it, and
    (with `seconds`) each scene's wall time (R14)."""
    by, scratch = unlisted_writers(found, scenes, fresh, writes, root)
    timed = None
    if seconds is not None:
        timed = {timing_key(s): round(seconds[s.key], 2) for s in scenes if s.key in seconds}
    return check_entry(found, by, scratch, result_counts(results), selection, timed, wall)


# --------------------------------------------------------------------------- collecting

class Collector:
    """Matches globs against the files this run wrote and plans the copies."""

    def __init__(self, root, fresh):
        self.root = root
        self.fresh = fresh
        self.warnings = []
        self.stale = {}              # stale warning text -> its path
        self._stale_seen = set()

    def files(self, entries, kind, gid, dest_rel, label, scene_keys, problems, seen):
        """Collect the files of `entries` (outputs or exports) into dest_rel."""
        items = []
        for e in entries:
            matches = sorted(p.replace(os.sep, '/') for p in
                             globmod.glob(e.glob, root_dir=self.root, recursive=True)
                             if os.path.isfile(os.path.join(self.root, p)))
            got = [p for p in matches if p in self.fresh]
            for p in matches:
                if p not in self.fresh and p not in self._stale_seen:
                    self._stale_seen.add(p)
                    msg = (f'stale: {p} matches {label} glob {e.glob!r} but was '
                           'not written in this run (ignored)')
                    self.stale[msg] = p
                    self.warnings.append(msg)
            if not got:
                problems.append(f'{kind} glob {e.glob!r} matched no file written by this run')
            for src in got:
                if src in seen:
                    continue
                name = src.rsplit('/', 1)[-1]
                if name in seen.values():
                    problems.append(f'{name}: two matched files have this name in '
                                    f'{dest_rel}/ ({src} and another); copied the first')
                    continue
                seen[src] = name
                item = {'path': f'{dest_rel}/{name}', 'file': name, 'source': src}
                full = os.path.join(self.root, src)
                if kind == 'outputs':
                    view = view_name(name, e.glob, gid)
                    w, h = image_size(full)
                    item.update(view=view, caption=e.caption or view,
                                kind=e.kind or B.infer_kind(name), width=w, height=h)
                else:
                    item.update(caption=e.caption or view_name(name, e.glob, gid),
                                bytes=os.path.getsize(full))
                items.append(item)
        return items


def duplicate_warnings(selected, new):
    """R9 warnings from the group entries: every file collected by more than one
    group or variant, in path order, with its claimants in selection order."""
    claims = {}                    # source -> [(label, frozenset(scene keys))]
    for b, g in selected:
        e = new.get((b.slug, g.id))
        if not e:
            continue
        keys = frozenset(s.key for s in g.scenes)
        label = f'{b.slug}/{g.id}'
        parts = [(label, e['images'] + e['exports'])]
        parts += [(f'{label}/{v["id"]}', v['images'] + v['exports']) for v in e['variants']]
        for lab, items in parts:
            for it in items:
                claims.setdefault(it['source'], []).append((lab, keys))
    out = []
    for src in sorted(claims):
        c = claims[src]
        if len(c) < 2:
            continue
        labels = ', '.join(l for l, _ in c)
        msg = f'duplicate claim: {src} is matched by {labels}'
        if len({k for _, k in c}) > 1:
            msg += ('; they are rendered by different scenes, which can clobber the '
                    'file when they run at the same time')
        out.append(msg)
    return out


def pick_hero(images, pattern, label, warnings):
    if not images:
        return None
    if pattern:
        for im in images:
            if fnmatch.fnmatchcase(im['file'], pattern):
                return im['path']
        warnings.append(f'hero: {label} hero {pattern!r} matched no image; using the first')
    return images[0]['path']


def group_entry(bp, g, status, problems, commit, lib_hash, results_logs, images, exports,
                variants, hero):
    return {
        'kind': g.kind, 'id': g.id, 'title': g.title, 'summary': g.summary,
        'readme': g.readme, 'status': status, 'problems': problems,
        'commit': commit, 'blockrender_hash': lib_hash,
        'scenes': [scene_label(s) for s in g.scenes],
        'logs': results_logs, 'hero': hero, 'images': images, 'exports': exports,
        'variants': variants,
    }


# --------------------------------------------------------------------------- shards

def timing_key(s):
    """A scene's name in the timings file and in render_check.scene_seconds:
    `path args...`, plus `[NAME=value ...]` when the manifest sets env."""
    label = scene_label(s)
    if s.env:
        label += ' [' + ' '.join(f'{k}={v}' for k, v in s.env) + ']'
    return label


def parse_shard(text):
    """(index, count) of a 1-based 'I/N' shard; ValueError when malformed."""
    m = re.fullmatch(r'\s*(\d+)\s*/\s*(\d+)\s*', text or '')
    if not m:
        raise ValueError(f'--shard must be I/N with 1 <= I <= N, e.g. 2/4 (got {text!r})')
    i, n = int(m[1]), int(m[2])
    if n < 1 or not 1 <= i <= n:
        raise ValueError(f'--shard must be I/N with 1 <= I <= N, e.g. 2/4 (got {text!r})')
    return i, n


def load_timings(path):
    """{'seconds': {timing key: seconds}, 'together': [[path pattern, ...], ...]} from
    a timings file (R13); both empty when the file does not exist. ValueError when
    it is malformed."""
    empty = {'seconds': {}, 'together': []}
    if not path or not os.path.isfile(path):
        return empty
    try:
        with open(path) as f:
            data = json.load(f)
    except ValueError as e:
        raise ValueError(f'{path}: not valid JSON: {e}') from None
    if not isinstance(data, dict):
        raise ValueError(f'{path}: must be a JSON object')
    seconds = data.get('seconds', {})
    together = data.get('together', [])
    if not isinstance(seconds, dict) or not all(
            isinstance(k, str) and isinstance(v, (int, float)) and not isinstance(v, bool)
            and v >= 0 for k, v in seconds.items()):
        raise ValueError(f'{path}: "seconds" must map scene names to seconds (numbers >= 0)')
    if not isinstance(together, list) or not all(
            isinstance(t, list) and all(isinstance(x, str) for x in t) for t in together):
        raise ValueError(f'{path}: "together" must be a list of lists of scene path patterns')
    return {'seconds': {k: float(v) for k, v in seconds.items()}, 'together': together}


def scene_weights(scenes, timings):
    """{scene key: expected seconds}: the timings file's value, else the median of
    every value in the file (1.0 when it has none)."""
    known = timings['seconds']
    default = statistics.median(known.values()) if known else DEFAULT_SECONDS
    return {s.key: known.get(timing_key(s), default) for s in scenes}


def shard_units(scenes, groups, together=()):
    """The scenes that must run on one shard, as lists in scene order (sorted by
    their first scene): the scenes of one group, whose files are collected
    together, and the scenes whose paths match one `together` entry of the
    timings file (scenes that share an on-disk cache)."""
    pos = {s.key: i for i, s in enumerate(scenes)}
    parent = list(range(len(scenes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(idx):
        idx = [find(i) for i in idx]
        for i in idx[1:]:
            a, b = sorted((idx[0], i))
            parent[b] = a
            idx[0] = a

    for g in groups:
        join([pos[s.key] for s in g.scenes if s.key in pos])
    for pats in together:
        join([i for i, s in enumerate(scenes)
              if any(fnmatch.fnmatchcase(s.path, p) for p in pats)])
    units = {}
    for i, s in enumerate(scenes):
        units.setdefault(find(i), []).append(s)
    return sorted(units.values(), key=lambda u: pos[u[0].key])


def assign_shards(scenes, groups, count, timings):
    """([scenes of shard 1, ..., shard count], [expected seconds of each]): the units
    of shard_units, longest first, each onto the shard with the least expected
    time so far (the lowest-numbered on a tie). A pure function of the scene
    list, the groups and the timings, so every shard computes the same split."""
    weights = scene_weights(scenes, timings)
    units = shard_units(scenes, groups, timings['together'])
    sizes = [sum(weights[s.key] for s in u) for u in units]
    parts, loads = [[] for _ in range(count)], [0.0] * count
    for u in sorted(range(len(units)), key=lambda u: (-sizes[u], u)):
        k = min(range(count), key=lambda j: (loads[j], j))
        parts[k] += units[u]
        loads[k] += sizes[u]
    pos = {s.key: i for i, s in enumerate(scenes)}
    return [sorted(p, key=lambda s: pos[s.key]) for p in parts], loads


def run_order(scenes, weights):
    """Scenes longest first (scene order on ties), so the slowest scenes start
    first and the run ends sooner (R3)."""
    pos = {s.key: i for i, s in enumerate(scenes)}
    return sorted(scenes, key=lambda s: (-weights[s.key], pos[s.key]))


# --------------------------------------------------------------------------- main entry

def select(found, styles, modules):
    """(selected [(style, group)], scenes in first-use order) or an error message."""
    by_slug = {b.slug: b for b in found}
    if styles:
        unknown = [s for s in styles if s not in by_slug]
        if unknown:
            return None, (f'unknown style(s): {", ".join(unknown)} '
                          f'(known: {", ".join(by_slug) or "none"})')
        chosen = [b for b in found if b.slug in set(styles)]
    else:
        chosen = list(found)
    if modules:
        ids = {g.id for b in chosen for g in b.groups}
        unknown = [m for m in modules if m not in ids]
        if unknown:
            return None, f'unknown render or module id(s): {", ".join(unknown)}'
    selected = [(b, g) for b in chosen for g in b.groups if not modules or g.id in modules]
    scenes, seen = [], set()
    for _, g in selected:
        for s in g.scenes:
            if s.key not in seen:
                seen.add(s.key)
                scenes.append(s)
    return (selected, scenes), None


def read_old_index(ipath):
    """{(slug, group id): entry} of an earlier index.json, empty when there is none."""
    old = {}
    if os.path.isfile(ipath):
        try:
            with open(ipath) as f:
                prev = json.load(f)
            for pb in prev.get('styles', []):
                for pg in pb.get('renders', []) + pb.get('modules', []):
                    old[(pb['slug'], pg['id'])] = pg
        except (OSError, ValueError, KeyError, TypeError):
            old = {}
    return old


def index_styles(found, new, old, out, warnings):
    """(the `styles` list of index.json, skipped group labels). `new` holds this
    run's entries (None: skipped); other groups keep their `old` entry while
    their folder exists (R11). Style hero warnings are appended to `warnings`."""
    index_bps, skipped = [], []
    for b in found:
        groups = {'render': [], 'module': []}
        for g in b.groups:
            k = (b.slug, g.id)
            entry = new.get(k, False)
            if entry is None:
                skipped.append(f'{b.slug}/{g.id}')
            if not entry:                          # skipped or not selected
                prev = old.get(k)
                if prev and os.path.isdir(os.path.join(out, b.slug, g.id)):
                    entry = dict(prev, kind=g.kind, title=g.title, summary=g.summary,
                                 readme=g.readme)
                elif k in new:
                    entry = group_entry(b, g, 'skipped', ['not rendered: an earlier scene '
                                                          'failed'], None, None, [], [], [],
                                        [], None)
            if entry:
                groups[g.kind].append(entry)
        if not groups['render'] and not groups['module']:
            continue
        hero = None
        ref = b.hero_ref
        if ref:
            gentry = next((e for e in groups['render'] + groups['module'] if e['id'] == ref[0]),
                          None)
            if gentry is not None:
                hero = pick_hero(gentry['images'], ref[1], b.slug, warnings)
        if hero is None:
            for e in groups['render'] + groups['module']:
                if e['images']:
                    hero = e['images'][0]['path']
                    break
        index_bps.append({'slug': b.slug, 'kind': b.kind, 'style': b.style,
                          'title': b.title, 'summary': b.summary,
                          'order': b.order, 'dir': b.dir, 'readme': b.readme, 'hero': hero,
                          'renders': groups['render'], 'modules': groups['module']})
    return index_bps, skipped


def unlisted_warnings(check):
    out = []
    for u in check['unlisted']:
        by = ', '.join(u['scenes']) or 'an unknown scene'
        out.append(f'unlisted: {u["source"]} was written by {by} but no outputs '
                   'glob lists it, so it is not on the docs site')
    return out


def write_index(ipath, index):
    with open(ipath, 'w') as f:
        json.dump(index, f, indent=2)
        f.write('\n')


def summarize(headline, new, counts, warnings, skipped, ipath):
    """Print the run summary; return the exit status (R10)."""
    print(headline)
    bad = []
    for (slug, gid), e in new.items():
        if e is None:
            print(f'  {slug}/{gid:<28} skipped')
            continue
        nimg = len(e['images']) + sum(len(v['images']) for v in e['variants'])
        nexp = len(e['exports']) + sum(len(v['exports']) for v in e['variants'])
        print(f'  {slug}/{gid:<28} {e["status"]:<10} {nimg} image(s), {nexp} export(s)')
        for p in e['problems']:
            bad.append(f'{slug}/{gid}: {p}')
        for v in e['variants']:
            for p in v['problems']:
                bad.append(f'{slug}/{gid}/{v["id"]}: {p}')
    if bad:
        print('problems:')
        for p in bad:
            print(f'  {p}')
    if warnings:
        print('warnings:')
        for w in warnings:
            print(f'  warning: {w}')
    print(f'index: {ipath}')
    return 1 if (bad or skipped or counts[1]) else 0


def render_styles(root=None, out=None, styles=None, modules=None, jobs=None,
                      keep_going=False, clean=False, shard=None, timings=None):
    """Render the selected styles (None: all) and groups (None: all) into `out`.
    shard=(index, count) renders only that 1-based shard of the scenes (R13),
    balanced with the timings file `timings` (None: <root>/scenes/render-timings.json).
    Returns the exit status: 0 ok, 1 failures or missing outputs, 2 usage errors."""
    root = os.path.abspath(root or B.REPO_ROOT)
    out = os.path.abspath(out or os.path.join(root, DEFAULT_OUT))
    jobs = jobs or os.cpu_count() or 1
    tpath = timings or os.path.join(root, TIMINGS_FILE)
    try:
        found = B.discover(root)
    except B.ManifestError as e:
        print(e, file=sys.stderr)
        print(f'{len(e.problems)} manifest problem(s); nothing rendered', file=sys.stderr)
        return 2
    try:
        tdata = load_timings(tpath)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    by_slug = {b.slug: b for b in found}
    picked, err = select(found, styles, modules)
    if err:
        print(err, file=sys.stderr)
        return 2
    selected, scenes = picked
    selection = 'partial' if (styles or modules) else 'all'
    weights = scene_weights(scenes, tdata)

    meta = None
    run = scenes
    if shard:
        si, sn = shard
        parts, loads = assign_shards(scenes, [g for _, g in selected], sn, tdata)
        run = parts[si - 1]
        mine = {s.key for s in run}
        selected = [(b, g) for b, g in selected if all(s.key in mine for s in g.scenes)]
        pos = {s.key: i for i, s in enumerate(scenes)}
        meta = {'index': si, 'count': sn, 'selection': selection,
                'styles': sorted(styles) if styles else None,
                'modules': sorted(modules) if modules else None,
                'scenes': [timing_key(s) for s in scenes],
                'assigned': [pos[s.key] for s in run],
                'estimated_seconds': [round(x, 1) for x in loads]}
        print(f'shard {si}/{sn}: {len(run)} of {len(scenes)} scene(s), about '
              f'{loads[si - 1]:.0f}s of {sum(loads):.0f}s expected')

    if clean:
        _rmtree(out)
    log_dir = os.path.join(out, LOG_DIR)
    os.makedirs(log_dir, exist_ok=True)

    before = snapshot(root)
    t0 = time.time()
    seconds = {}
    with tempfile.TemporaryDirectory(prefix='blockrender-writes-') as writes_dir:
        results = run_all(run_order(run, weights), root, log_dir, jobs, keep_going,
                          writes_dir, seconds)
        writes = read_writes(run, root, writes_dir)
    elapsed = time.time() - t0
    after = snapshot(root)
    fresh = {p for p, m in after.items() if before.get(p) != m}
    check = render_check(found, run, results, fresh, writes, root,
                         'shard' if shard else selection, seconds, elapsed)

    commit, dirty = git_state(root)
    lib_hash = library_hash()
    col = Collector(root, fresh)
    new = {}                       # (slug, gid) -> entry
    copies = []                    # (group dest dir, [(src, dest path)])
    group_warnings = {}            # 'slug/gid' -> [[stale path or None, warning]]

    for b, g in selected:
        codes = [results.get(s.key) for s in g.scenes]
        dest_rel = f'{b.slug}/{g.id}'
        if any(c is None for c in codes):
            new[(b.slug, g.id)] = None           # skipped: resolved against the old index
            continue
        nwarn = len(col.warnings)
        problems = [f'scene {scene_label(s)} failed (exit {c}); log {LOG_DIR}/{log_name(s)}'
                    for s, c in zip(g.scenes, codes) if c != 0]
        failed = bool(problems)
        keys = frozenset(s.key for s in g.scenes)
        label = f'{b.slug}/{g.id}'
        names = {}
        images = col.files(g.outputs, 'outputs', g.id, dest_rel, label, keys, problems, names)
        exports = col.files(g.exports, 'exports', g.id, dest_rel, label, keys, problems, names)
        plan = [(it['source'], it['path']) for it in images + exports]
        variants = []
        for v in g.variants:
            vrel, vlabel, vprob, vnames = f'{dest_rel}/{v.id}', f'{label}/{v.id}', [], {}
            vimg = col.files(v.outputs, 'outputs', v.id, vrel, vlabel, keys, vprob, vnames)
            vexp = col.files(v.exports, 'exports', v.id, vrel, vlabel, keys, vprob, vnames)
            plan += [(it['source'], it['path']) for it in vimg + vexp]
            vstatus = 'failed' if failed else ('incomplete' if vprob else 'ok')
            variants.append({'id': v.id, 'title': v.title, 'summary': v.summary,
                             'status': vstatus, 'problems': vprob,
                             'hero': pick_hero(vimg, v.hero, vlabel, col.warnings),
                             'images': vimg, 'exports': vexp})
        status = 'failed' if failed else (
            'incomplete' if problems or any(v['problems'] for v in variants) else 'ok')
        new[(b.slug, g.id)] = group_entry(
            b, g, status, problems, commit, lib_hash,
            [f'{LOG_DIR}/{log_name(s)}' for s in g.scenes], images, exports, variants,
            pick_hero(images, g.hero, label, col.warnings))
        copies.append((os.path.join(out, b.slug, g.id), plan))
        group_warnings[label] = [[col.stale.get(w), w] for w in col.warnings[nwarn:]]
    warnings = col.warnings + duplicate_warnings(selected, new)

    for gdir, plan in copies:
        _rmtree(gdir)
        for src, dst in plan:
            d = os.path.join(out, dst)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(os.path.join(root, src), d)

    # ---- merge with the previous index (R11)
    ipath = os.path.join(out, 'index.json')
    old = read_old_index(ipath)
    current = {(b.slug, g.id) for b in found for g in b.groups}
    for slug, gid in old:
        if (slug, gid) not in current and B.ID_RE.match(slug) and B.ID_RE.match(gid):
            _rmtree(os.path.join(out, slug, gid))
            if slug not in by_slug and os.path.isdir(os.path.join(out, slug)) \
                    and not os.listdir(os.path.join(out, slug)):
                os.rmdir(os.path.join(out, slug))

    index_bps, skipped = index_styles(found, new, old, out, warnings)
    warnings += unlisted_warnings(check)
    index = {'schema': INDEX_SCHEMA, 'commit': commit, 'dirty': dirty,
             'blockrender_hash': lib_hash, 'warnings': warnings,
             'render_check': check, 'styles': index_bps}
    if meta is not None:
        pos = {s.key: i for i, s in enumerate(scenes)}
        by, _ = unlisted_writers(found, run, fresh, writes, root)
        meta.update(
            groups={f'{slug}/{gid}': ('skipped' if e is None else 'rendered')
                    for (slug, gid), e in new.items()},
            group_warnings=group_warnings,
            unlisted_by={p: [pos[s.key] for s in ss] for p, ss in by.items()})
        index['shard'] = meta
    write_index(ipath, index)

    counts = result_counts(results)
    return summarize(f'ran {len(run)} scene(s) in {elapsed:.1f}s with --jobs {jobs}: '
                     f'{counts[0] - counts[1]} ok, {counts[1]} failed, {counts[2]} skipped',
                     new, counts, warnings, skipped, ipath)


# --------------------------------------------------------------------------- merging shards

class MergeError(Exception):
    pass


def _load_shard(folder):
    ipath = os.path.join(folder, 'index.json')
    try:
        with open(ipath) as f:
            index = json.load(f)
    except OSError:
        raise MergeError(f'{ipath} not found: that shard did not finish (see its job log '
                         'and _logs/)') from None
    except ValueError as e:
        raise MergeError(f'{ipath} is not valid JSON: {e}') from None
    meta = index.get('shard') if isinstance(index, dict) else None
    if not isinstance(meta, dict):
        raise MergeError(f'{ipath} is not from a sharded render (render --shard I/N)')
    return index, meta


def merge_renders(folders, out, root=None, clean=False):
    """Merge the output folders of `render --shard 1/N ... N/N` into `out`, with the
    index.json one unsharded render of the same selection would write (R13).
    Returns the exit status: 0 ok, 1 when any shard had a failure, missing output or
    skipped scene, 2 when the shards are missing, mismatched or unreadable."""
    root = os.path.abspath(root or B.REPO_ROOT)
    out = os.path.abspath(out)
    try:
        return _merge(folders, out, root, clean)
    except MergeError as e:
        print(f'render-merge: {e}', file=sys.stderr)
        return 2


def _merge(folders, out, root, clean):
    if not folders:
        raise MergeError('no shard folders given')
    shards = [(os.path.abspath(d),) + _load_shard(d) for d in folders]
    first = shards[0][2]
    n = first['count']
    got = sorted(m['index'] for _, _, m in shards)
    if got != list(range(1, n + 1)):
        raise MergeError(f'expected shards 1 to {n} once each, got {got}')
    for d, index, m in shards:
        for k in ('count', 'selection', 'styles', 'modules', 'scenes'):
            if m.get(k) != first.get(k):
                raise MergeError(f'{d}: shard {m["index"]} differs from shard '
                                 f'{first["index"]} in {k!r}; render every shard from one '
                                 'commit with the same options')
        for k in ('commit', 'blockrender_hash'):
            if index.get(k) != shards[0][1].get(k):
                raise MergeError(f'{d}: shard {m["index"]} has another {k} than shard '
                                 f'{first["index"]}; render every shard from one commit')
    try:
        found = B.discover(root)
    except B.ManifestError as e:
        raise MergeError(f'manifest problems:\n{e}') from None
    picked, err = select(found, first['styles'], first['modules'])
    if err:
        raise MergeError(err)
    selected, scenes = picked
    if [timing_key(s) for s in scenes] != first['scenes']:
        raise MergeError(f'the manifests under {root} select other scenes than the shards '
                         'ran; merge with the same commit the shards rendered')
    assigned = sorted(i for _, _, m in shards for i in m['assigned'])
    if assigned != list(range(len(scenes))):
        raise MergeError('the shards do not cover every scene exactly once')

    if os.path.isdir(out) and os.listdir(out):
        if not clean:
            raise MergeError(f'{out} is not empty (use --clean to replace it)')
        _rmtree(out)
    os.makedirs(os.path.join(out, LOG_DIR), exist_ok=True)

    shards.sort(key=lambda t: t[2]['index'])
    groups = {(b.slug, g.id): (b, g) for b, g in selected}
    new, group_warnings, by, scratch = {}, {}, {}, set()
    timed, walls = {}, []
    counts = [0, 0, 0]
    for d, index, m in shards:
        entries = {(pb['slug'], pg['id']): pg for pb in index.get('styles', [])
                   for pg in pb.get('renders', []) + pb.get('modules', [])}
        for label, state in m['groups'].items():
            slug, _, gid = label.partition('/')
            if (slug, gid) not in groups:
                raise MergeError(f'{d}: group {label} is not in the selection')
            if state == 'skipped':
                new[(slug, gid)] = None
                continue
            entry = entries.get((slug, gid))
            if entry is None:
                raise MergeError(f'{d}: index.json has no entry for {label}')
            new[(slug, gid)] = entry
            group_warnings[label] = m['group_warnings'].get(label, [])
            src = os.path.join(d, slug, gid)
            if os.path.isdir(src):
                shutil.copytree(src, os.path.join(out, slug, gid))
        for i in m['assigned']:
            name = log_name(scenes[i])
            p = os.path.join(d, LOG_DIR, name)
            if os.path.isfile(p):
                shutil.copy2(p, os.path.join(out, LOG_DIR, name))
        check = index['render_check']
        for j, k in enumerate(('scenes_run', 'scenes_failed', 'scenes_skipped')):
            counts[j] += check[k]
        for p, idx in m['unlisted_by'].items():
            by.setdefault(p, set()).update(idx)
        scratch.update(check['scratch'])
        timed.update(check.get('scene_seconds', {}))
        walls.append(check.get('wall_seconds', 0.0))

    new = {k: new[k] for k in groups if k in new}            # selection order
    if len(new) != len(groups):
        missing = [f'{s}/{g}' for s, g in groups if (s, g) not in new]
        raise MergeError(f'no shard rendered {", ".join(missing)}')
    warnings, stale_seen = [], set()
    for (slug, gid) in new:
        for path, w in group_warnings.get(f'{slug}/{gid}', []):
            if path is not None:
                if path in stale_seen:
                    continue
                stale_seen.add(path)
            warnings.append(w)
    warnings += duplicate_warnings(selected, new)
    check = check_entry(
        found, {p: [scenes[i] for i in sorted(idx)] for p, idx in by.items()},
        sorted(scratch), counts, first['selection'],
        {timing_key(s): timed[timing_key(s)] for s in scenes if timing_key(s) in timed},
        max(walls))
    index_bps, skipped = index_styles(found, new, {}, out, warnings)
    warnings += unlisted_warnings(check)
    head = shards[0][1]
    index = {'schema': INDEX_SCHEMA, 'commit': head.get('commit'),
             'dirty': any(i.get('dirty') for _, i, _ in shards),
             'blockrender_hash': head.get('blockrender_hash'), 'warnings': warnings,
             'render_check': check, 'styles': index_bps}
    ipath = os.path.join(out, 'index.json')
    write_index(ipath, index)
    walls_text = ', '.join(f'{w:.0f}s' for w in walls)
    return summarize(f'merged {n} shard(s) of {len(scenes)} scene(s) (render wall time per '
                     f'shard: {walls_text}): {counts[0] - counts[1]} ok, {counts[1]} failed, '
                     f'{counts[2]} skipped', new, counts, warnings, skipped, ipath)


def merge_main(argv=None):
    ap = argparse.ArgumentParser(
        prog='python -m blockrender.tools render-merge',
        description='Merge the output folders of render --shard 1/N ... N/N into one folder '
                    'with the index.json of an unsharded render (docs/tools/render-cli.md).')
    ap.add_argument('shards', nargs='+', metavar='SHARD_DIR',
                    help='output folder of each shard (all N of them)')
    ap.add_argument('--out', required=True, metavar='DIR', help='merged output folder')
    ap.add_argument('--root', default=B.REPO_ROOT, metavar='DIR',
                    help='folder that holds scenes/ (default: the repo root)')
    ap.add_argument('--clean', action='store_true',
                    help='replace the output folder when it is not empty')
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    return merge_renders(a.shards, a.out, root=a.root, clean=a.clean)


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='python -m blockrender.tools render',
        description='Render styles from their manifests into <out>/<style>/<group>/ '
                    'with an index.json (docs/tools/render-cli.md).')
    ap.add_argument('--all', action='store_true', help='render every style and city')
    ap.add_argument('--style', action='append', metavar='SLUG',
                    help='render this style or city (repeatable)')
    ap.add_argument('--module', action='append', metavar='ID',
                    help='only these render or module ids (repeatable)')
    ap.add_argument('--jobs', type=int, default=None, metavar='N',
                    help='scenes to run at once (default: CPU count)')
    ap.add_argument('--out', default=None, metavar='DIR',
                    help=f'output folder (default: <root>/{DEFAULT_OUT})')
    ap.add_argument('--root', default=B.REPO_ROOT, metavar='DIR',
                    help='folder that holds scenes/ (default: the repo root)')
    ap.add_argument('--keep-going', action='store_true',
                    help='run every scene even after one fails')
    ap.add_argument('--clean', action='store_true',
                    help='delete the output folder first')
    ap.add_argument('--shard', default=None, metavar='I/N',
                    help='render only shard I of N (1-based) of the selected scenes; '
                         'merge the N folders with render-merge')
    ap.add_argument('--timings', default=None, metavar='FILE',
                    help=f'scene timings for shards and run order (default: '
                         f'<root>/{TIMINGS_FILE})')
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    if not a.all and not a.style:
        print('choose --all or --style SLUG', file=sys.stderr)
        return 2
    if a.all and a.style:
        print('use either --all or --style, not both', file=sys.stderr)
        return 2
    if a.jobs is not None and a.jobs < 1:
        print('--jobs must be at least 1', file=sys.stderr)
        return 2
    shard = None
    if a.shard is not None:
        try:
            shard = parse_shard(a.shard)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
    return render_styles(root=a.root, out=a.out, styles=a.style,
                             modules=a.module, jobs=a.jobs, keep_going=a.keep_going,
                             clean=a.clean, shard=shard, timings=a.timings)


if __name__ == '__main__':
    sys.exit(main())
