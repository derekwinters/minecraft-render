"""Render blueprints from their manifests into a site layout with an index.json.

    python -m blockrender.tools render --all [--jobs N] [--out DIR] [--keep-going]
    python -m blockrender.tools render --blueprint SLUG [--module ID ...]

Each selected scene runs once, in its own process, with the blueprint root as
working directory (the `python -m blockrender` contract). After every scene has
finished, the files each group's `outputs` / `exports` globs matched are copied
to `<out>/<blueprint>/<group>/` (variants: `<out>/<blueprint>/<module>/<variant>/`)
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
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from blockrender import blueprint as B
from blockrender.tools.run_scene import WRITES_ENV

INDEX_SCHEMA = 1
LIB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # blockrender/
REPO_DIR = os.path.dirname(LIB_DIR)                                     # holds blockrender/
DEFAULT_OUT = 'site-renders'
SCENE_ENV_RESERVED = ('OUT', WRITES_ENV)   # dropped from the inherited environment (R2)
LOG_DIR = '_logs'
IMAGE_EXTS = ('.png', '.jpg', '.jpeg', '.gif', '.webp')   # files that count as renders (R12)
GLOB_RE = re.compile(r'[*?\[]')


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


def run_all(scenes, root, log_dir, jobs, keep_going, writes_dir=None):
    """Run scenes (at most `jobs` at once). Returns {scene key: exit code or None
    when skipped}. Without keep_going no new scene starts after a failure. With
    writes_dir, each scene records the images it saves in
    <writes_dir>/<log name>.writes (see read_writes)."""
    stop = threading.Event()
    results = {}

    def one(s):
        if stop.is_set():
            results[s.key] = None
            return
        wp = os.path.join(writes_dir, log_name(s) + '.writes') if writes_dir else None
        code = run_scene(s, root, os.path.join(log_dir, log_name(s)), wp)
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
    variant of any blueprint (all manifests, whatever was selected)."""
    listed = set()
    for b in found:
        for g in b.groups:
            for e in g.outputs + [o for v in g.variants for o in v.outputs]:
                listed.update(p.replace(os.sep, '/') for p in
                              globmod.glob(e.glob, root_dir=root, recursive=True))
    return listed


def render_check(found, scenes, results, fresh, writes, root, selection):
    """The `render_check` entry of index.json (R12): every fresh image that no
    `outputs` glob lists, with the scenes, blueprints and groups that wrote it."""
    listed = listed_outputs(found, root)
    images = sorted(p for p in fresh if is_render(p))
    scratch = [p for p in images if is_scratch(p)]
    owner = {}                     # scene key -> (blueprint slug, [group labels])
    for b in found:
        for g in b.groups:
            for s in g.scenes:
                owner.setdefault(s.key, (b.slug, []))[1].append(f'{b.slug}/{g.id}')
    unlisted = []
    for p in images:
        if p in listed or is_scratch(p):
            continue
        by = [s for s in scenes if p in writes.get(s.key, ())]
        slugs, groups = [], []
        for s in by:
            slug, gl = owner.get(s.key, (None, []))
            if slug and slug not in slugs:
                slugs.append(slug)
            groups += [x for x in gl if x not in groups]
        unlisted.append({'source': p, 'scenes': [scene_label(s) for s in by],
                         'blueprints': slugs, 'groups': groups})
    codes = list(results.values())
    return {'selection': selection,
            'scenes_run': sum(1 for c in codes if c is not None),
            'scenes_failed': sum(1 for c in codes if c not in (0, None)),
            'scenes_skipped': sum(1 for c in codes if c is None),
            'unlisted': unlisted, 'scratch': scratch}


# --------------------------------------------------------------------------- collecting

class Collector:
    """Matches globs against the files this run wrote and plans the copies."""

    def __init__(self, root, fresh):
        self.root = root
        self.fresh = fresh
        self.warnings = []
        self.claims = {}             # source -> [(label, frozenset(scene keys))]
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
                    self.warnings.append(f'stale: {p} matches {label} glob {e.glob!r} but was '
                                         'not written in this run (ignored)')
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
                self.claims.setdefault(src, []).append((label, scene_keys))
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

    def duplicate_warnings(self):
        for src in sorted(self.claims):
            c = self.claims[src]
            if len(c) < 2:
                continue
            labels = ', '.join(l for l, _ in c)
            msg = f'duplicate claim: {src} is matched by {labels}'
            if len({k for _, k in c}) > 1:
                msg += ('; they are rendered by different scenes, which can clobber the '
                        'file when they run at the same time')
            self.warnings.append(msg)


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


# --------------------------------------------------------------------------- main entry

def render_blueprints(root=None, out=None, blueprints=None, modules=None, jobs=None,
                      keep_going=False, clean=False):
    """Render the selected blueprints (None: all) and groups (None: all) into `out`.
    Returns the exit status: 0 ok, 1 failures or missing outputs, 2 usage errors."""
    root = os.path.abspath(root or B.REPO_ROOT)
    out = os.path.abspath(out or os.path.join(root, DEFAULT_OUT))
    jobs = jobs or os.cpu_count() or 1
    try:
        found = B.discover(root)
    except B.ManifestError as e:
        print(e, file=sys.stderr)
        print(f'{len(e.problems)} manifest problem(s); nothing rendered', file=sys.stderr)
        return 2
    by_slug = {b.slug: b for b in found}
    if blueprints:
        unknown = [s for s in blueprints if s not in by_slug]
        if unknown:
            print(f'unknown blueprint(s): {", ".join(unknown)} '
                  f'(known: {", ".join(by_slug) or "none"})', file=sys.stderr)
            return 2
        chosen = [b for b in found if b.slug in set(blueprints)]
    else:
        chosen = list(found)
    if modules:
        ids = {g.id for b in chosen for g in b.groups}
        unknown = [m for m in modules if m not in ids]
        if unknown:
            print(f'unknown render or module id(s): {", ".join(unknown)}', file=sys.stderr)
            return 2
    selected = [(b, g) for b in chosen for g in b.groups if not modules or g.id in modules]

    if clean:
        _rmtree(out)
    log_dir = os.path.join(out, LOG_DIR)
    os.makedirs(log_dir, exist_ok=True)

    scenes, seen = [], set()
    for _, g in selected:
        for s in g.scenes:
            if s.key not in seen:
                seen.add(s.key)
                scenes.append(s)

    before = snapshot(root)
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix='blockrender-writes-') as writes_dir:
        results = run_all(scenes, root, log_dir, jobs, keep_going, writes_dir)
        writes = read_writes(scenes, root, writes_dir)
    elapsed = time.time() - t0
    after = snapshot(root)
    fresh = {p for p, m in after.items() if before.get(p) != m}
    check = render_check(found, scenes, results, fresh, writes, root,
                         'partial' if (blueprints or modules) else 'all')

    commit, dirty = git_state(root)
    lib_hash = library_hash()
    col = Collector(root, fresh)
    new = {}                       # (slug, gid) -> entry
    copies = []                    # (group dest dir, [(src, dest path)])

    for b, g in selected:
        codes = [results.get(s.key) for s in g.scenes]
        dest_rel = f'{b.slug}/{g.id}'
        if any(c is None for c in codes):
            new[(b.slug, g.id)] = None           # skipped: resolved against the old index
            continue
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
    col.duplicate_warnings()

    for gdir, plan in copies:
        _rmtree(gdir)
        for src, dst in plan:
            d = os.path.join(out, dst)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(os.path.join(root, src), d)

    # ---- merge with the previous index (R11)
    old = {}
    ipath = os.path.join(out, 'index.json')
    if os.path.isfile(ipath):
        try:
            with open(ipath) as f:
                prev = json.load(f)
            for pb in prev.get('blueprints', []):
                for pg in pb.get('renders', []) + pb.get('modules', []):
                    old[(pb['slug'], pg['id'])] = pg
        except (OSError, ValueError, KeyError, TypeError):
            old = {}
    current = {(b.slug, g.id) for b in found for g in b.groups}
    for slug, gid in old:
        if (slug, gid) not in current and B.ID_RE.match(slug) and B.ID_RE.match(gid):
            _rmtree(os.path.join(out, slug, gid))
            if slug not in by_slug and os.path.isdir(os.path.join(out, slug)) \
                    and not os.listdir(os.path.join(out, slug)):
                os.rmdir(os.path.join(out, slug))

    index_bps = []
    skipped = []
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
                hero = pick_hero(gentry['images'], ref[1], b.slug, col.warnings)
        if hero is None:
            for e in groups['render'] + groups['module']:
                if e['images']:
                    hero = e['images'][0]['path']
                    break
        index_bps.append({'slug': b.slug, 'title': b.title, 'summary': b.summary,
                          'order': b.order, 'dir': b.dir, 'readme': b.readme, 'hero': hero,
                          'renders': groups['render'], 'modules': groups['module']})

    for u in check['unlisted']:
        by = ', '.join(u['scenes']) or 'an unknown scene'
        col.warnings.append(f'unlisted: {u["source"]} was written by {by} but no outputs '
                            'glob lists it, so it is not on the docs site')
    index = {'schema': INDEX_SCHEMA, 'commit': commit, 'dirty': dirty,
             'blockrender_hash': lib_hash, 'warnings': col.warnings,
             'render_check': check, 'blueprints': index_bps}
    with open(ipath, 'w') as f:
        json.dump(index, f, indent=2)
        f.write('\n')

    # ---- summary
    codes = list(results.values())
    n_ok = sum(1 for c in codes if c == 0)
    n_fail = sum(1 for c in codes if c not in (0, None))
    n_skip = sum(1 for c in codes if c is None)
    print(f'ran {len(scenes)} scene(s) in {elapsed:.1f}s with --jobs {jobs}: '
          f'{n_ok} ok, {n_fail} failed, {n_skip} skipped')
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
    if col.warnings:
        print('warnings:')
        for w in col.warnings:
            print(f'  warning: {w}')
    print(f'index: {ipath}')
    return 1 if (bad or skipped or n_fail) else 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='python -m blockrender.tools render',
        description='Render blueprints from their manifests into <out>/<blueprint>/<group>/ '
                    'with an index.json (docs/tools/render-cli.md).')
    ap.add_argument('--all', action='store_true', help='render every blueprint')
    ap.add_argument('--blueprint', action='append', metavar='SLUG',
                    help='render this blueprint (repeatable)')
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
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    if not a.all and not a.blueprint:
        print('choose --all or --blueprint SLUG', file=sys.stderr)
        return 2
    if a.all and a.blueprint:
        print('use either --all or --blueprint, not both', file=sys.stderr)
        return 2
    if a.jobs is not None and a.jobs < 1:
        print('--jobs must be at least 1', file=sys.stderr)
        return 2
    return render_blueprints(root=a.root, out=a.out, blueprints=a.blueprint,
                             modules=a.module, jobs=a.jobs, keep_going=a.keep_going,
                             clean=a.clean)


if __name__ == '__main__':
    sys.exit(main())
