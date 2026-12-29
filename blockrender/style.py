"""Style manifests: find, validate and load every `scenes/<style>/style.toml`.

A *style* is a family of builds in one look and palette (for example the
greymantle stone style). It has a set of *modules*, one per building or
structure (`[[module]]`), and may have whole-style renders (`[[render]]`, for
example a layout of several modules together). A module may have *variants*
(material or colour alternatives).
A *city* is one specific build made in a style (for example Järngård, built in
the greymantle style): its folder holds the same manifest with `kind = "city"`
and `style = "<style slug>"`, and its `[[render]]` groups hold the city's own
layouts (and `[[module]]` any structure that belongs to that city alone). The
style it names must exist and be a style, not another city.
Tools, workflows and the docs site read styles only through this module, so
adding a style is "add a folder with a style.toml", nothing else.

    python -m blockrender.style list [--root DIR] [--json]
    python -m blockrender.style check [--root DIR]

The full specification, with a requirement per field, is docs/tools/style-manifest.md.
In short (paths: `scene` is relative to the style folder; output and export
globs are relative to the root, the folder that holds `scenes/`, because scenes
run with the root as working directory and write to `out/...`):

    schema = 1                         # optional, the only version is 1
    kind = "style"                     # optional: "style" (default) or "city"
    style = "greymantle"               # a city only, required: the style it is built in
    slug = "greymantle"                # optional, defaults to the folder name
    title = "Greymantle"               # required
    summary = "One line."              # required
    order = 10                         # optional nav order (default 100), ties by slug
    hero = "ward/ward_iso.png"         # optional "<render or module id>/<file name>"
    readme = "README.md"               # optional prose page (default README.md if present)

    [[render]]                         # optional whole-style render(s), e.g. a layout
    id = "ward"                        # required, lowercase-kebab, unique among renders+modules
    title = "The ward"                 # optional (default: id in title case)
    summary = "..."                    # optional
    scene = "ward_scene.py"            # required: a path, a {path, args, env} table, or a list
    outputs = ["out/ward_*.png",       # required: globs, or {glob, caption, kind} tables
               {glob = "out/ward_plan.png", caption = "Top plan", kind = "plan"}]
    hero = "ward_iso.png"              # optional: file name (or pattern) of one output
    exports = ["out/ward.litematic"]   # optional: 3D files, same forms as outputs

    [[module]]                         # one per building; same fields as [[render]], but
    id = "logging-hut"                 # title and summary are required
    title = "Logging hut"
    summary = "..."
    scene = ["logging_hut_scene.py", {path = "logging_hut_export.py", args = ["--all"]}]
    outputs = ["out/logging_hut_*.png"]
    readme = "LOGGING_HUT.md"          # optional prose for the module page
    mason = "logging_hut.mason.yaml"   # optional: the Mason file(s) a .py scene builds from

    [[module.variants]]                # optional, belongs to the [[module]] above it
    id = "pale-oak"
    title = "White pale oak"
    outputs = ["out/cottage_pale_*.png"]
    mason = "cottage_pale.variant.toml"  # optional: the variant's own Mason file

Every unknown key is an error, so a typo never passes silently. Errors name the
manifest file and the field, for example
`scenes/demo/style.toml: module[1].outputs[0]: glob must start with "out/"`.
Standard library only (tomllib, Python 3.11+).
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys
import tomllib
from dataclasses import dataclass, field, asdict

MANIFEST = 'style.toml'
MASON_ENDINGS = ('.mason', '.mason.yaml', '.mason.yml', '.variant.toml')   # building files python -m blockrender.mason build reads
SCHEMA = 1
DEFAULT_ORDER = 100
OUT_PREFIX = 'out/'
ID_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
GLOB_CHARS = set('*?[')
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TOP_KEYS = {'schema', 'kind', 'style', 'slug', 'title', 'summary', 'order', 'hero', 'readme',
            'render', 'module'}
# What a manifest describes: a style (a look and palette with its modules) or a city
# (one specific build made in a style; it names that style in `style`).
KINDS = ('style', 'city')
DEFAULT_KIND = 'style'
GROUP_KEYS = {'id', 'title', 'summary', 'scene', 'outputs', 'hero', 'exports', 'readme'}
MODULE_KEYS = GROUP_KEYS | {'variants', 'mason'}
VARIANT_KEYS = {'id', 'title', 'summary', 'outputs', 'hero', 'exports', 'mason'}
SCENE_KEYS = {'path', 'args', 'env'}
OUTPUT_KEYS = {'glob', 'caption', 'kind'}
EXPORT_KEYS = {'glob', 'caption'}
# What an image shows; a module page has one section per kind (docs/tools/module-page.md).
IMAGE_KINDS = ('view', 'plan', 'section', 'layer')
_KIND_WORDS = [            # (kind, words in the file name), first match wins
    ('layer', {'layer', 'layers'}),
    ('section', {'section', 'sections', 'cutaway', 'cutaways', 'cut', 'cross',
                 'profile', 'profiles'}),
    ('plan', {'plan', 'plans', 'top'}),
]


# --------------------------------------------------------------------------- data

@dataclass(frozen=True)
class Scene:
    """A scene to run: `path` is relative to the root (e.g. scenes/demo/demo.py)."""
    path: str
    args: tuple = ()
    env: tuple = ()          # sorted (name, value) pairs, so a Scene is hashable

    @property
    def key(self):
        """Identity for de-duplication: the same file with the same args and env runs once."""
        return (self.path, self.args, self.env)


@dataclass(frozen=True)
class Output:
    """A glob relative to the root, with an optional caption and image kind for every
    file it matches (`kind` is None when the manifest does not set it)."""
    glob: str
    caption: str | None = None
    kind: str | None = None


@dataclass
class Variant:
    id: str
    title: str
    summary: str = ''
    outputs: list = field(default_factory=list)      # [Output]
    exports: list = field(default_factory=list)      # [Output]
    hero: str | None = None
    mason: list = field(default_factory=list)        # Mason building files, paths relative to the root


@dataclass
class Group:
    """A whole-style render (`kind == 'render'`) or a module (`kind == 'module'`)."""
    kind: str
    id: str
    title: str
    summary: str = ''
    scenes: list = field(default_factory=list)       # [Scene]
    outputs: list = field(default_factory=list)      # [Output]
    exports: list = field(default_factory=list)      # [Output]
    hero: str | None = None
    readme: str | None = None                        # path relative to the root
    variants: list = field(default_factory=list)     # [Variant], modules only
    mason: list = field(default_factory=list)        # Mason building files named by `mason`, modules only

    @property
    def mason_files(self):
        """The Mason building files the module is built from (paths relative to the
        root): its `mason` key, else every Mason file among its scenes."""
        if self.mason:
            return list(self.mason)
        return [s.path for s in self.scenes if s.path.endswith(MASON_ENDINGS)]


@dataclass
class BuildStyle:
    """One manifest: a style (`kind == 'style'`) or a city built in a style
    (`kind == 'city'`, `style` is that style's slug)."""
    slug: str
    title: str
    summary: str
    order: int
    path: str                    # manifest path relative to the root
    dir: str                     # style folder relative to the root
    hero: str | None = None      # "<group id>/<file name or pattern>"
    readme: str | None = None    # path relative to the root
    renders: list = field(default_factory=list)      # [Group]
    modules: list = field(default_factory=list)      # [Group]
    kind: str = DEFAULT_KIND     # 'style' or 'city'
    style: str | None = None     # a city's style slug; None for a style

    @property
    def is_city(self):
        return self.kind == 'city'

    @property
    def groups(self):
        """Whole-style renders first, then modules, in manifest order."""
        return self.renders + self.modules

    def group(self, gid):
        for g in self.groups:
            if g.id == gid:
                return g
        raise KeyError(gid)

    def scenes(self):
        """Every scene of the style once, in first-use order (a scene shared by
        several modules runs once)."""
        seen, out = set(), []
        for g in self.groups:
            for s in g.scenes:
                if s.key not in seen:
                    seen.add(s.key)
                    out.append(s)
        return out

    @property
    def hero_ref(self):
        """(group id, file name or pattern), or None when `hero` is not set."""
        if not self.hero:
            return None
        gid, _, name = self.hero.partition('/')
        return gid, name

    def to_dict(self):
        return asdict(self)


def infer_kind(name):
    """The image kind of a render file name when the manifest gives none: a word
    (split on anything but letters and digits) of `layer`, then section words
    (`section`, `cutaway`, `cut`, `cross`, `profile`), then plan words (`plan`,
    `top`); otherwise `view`."""
    stem = os.path.splitext(os.path.basename(name))[0].lower()
    words = set(re.split(r'[^a-z0-9]+', stem))
    for kind, ws in _KIND_WORDS:
        if words & ws:
            return kind
    return 'view'


# --------------------------------------------------------------------------- errors

class ManifestError(Exception):
    """One or more problems in one manifest (or across manifests). `problems` is a
    list of (file, field, message); str() gives one line per problem."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__('\n'.join(f'{f}: {fld}: {msg}' if fld else f'{f}: {msg}'
                                   for f, fld, msg in self.problems))


class _Checker:
    def __init__(self, path):
        self.path = path
        self.problems = []

    def err(self, fld, msg):
        self.problems.append((self.path, fld, msg))

    def keys(self, table, allowed, where):
        for k in table:
            if k not in allowed:
                self.err(f'{where}{k}' if where else k,
                         f'unknown key (allowed: {", ".join(sorted(allowed))})')

    def string(self, table, key, where, required=False, default=None):
        fld = f'{where}{key}'
        if key not in table:
            if required:
                self.err(fld, 'is required')
            return default
        v = table[key]
        if not isinstance(v, str) or not v.strip():
            self.err(fld, 'must be a non-empty string')
            return default
        return v

    def ident(self, table, key, where):
        v = self.string(table, key, where, required=True)
        if v is not None and not ID_RE.match(v):
            self.err(f'{where}{key}', f'{v!r} must be lowercase letters, digits and single '
                                      'hyphens (e.g. "logging-hut")')
            return None
        return v


# --------------------------------------------------------------------------- loading

def _rel(path, root):
    return os.path.relpath(path, root).replace(os.sep, '/')


def _inside(path, base):
    path, base = os.path.realpath(path), os.path.realpath(base)
    return path == base or path.startswith(base + os.sep)


def _scenes(c, raw, where, bdir, root):
    fld = f'{where}scene'
    if raw is None:
        c.err(fld, 'is required')
        return []
    items = raw if isinstance(raw, list) else [raw]
    if not items:
        c.err(fld, 'must list at least one scene')
    out = []
    for i, item in enumerate(items):
        f = f'{fld}[{i}]' if isinstance(raw, list) else fld
        args, env = (), ()
        if isinstance(item, dict):
            c.keys(item, SCENE_KEYS, f + '.')
            p = c.string(item, 'path', f + '.', required=True)
            a = item.get('args', [])
            if not isinstance(a, list) or not all(isinstance(x, str) for x in a):
                c.err(f + '.args', 'must be a list of strings')
            else:
                args = tuple(a)
            e = item.get('env', {})
            if not isinstance(e, dict) or not all(isinstance(v, str) for v in e.values()):
                c.err(f + '.env', 'must be a table of string values')
            else:
                env = tuple(sorted(e.items()))
        elif isinstance(item, str) and item.strip():
            p = item
        else:
            c.err(f, 'must be a path string or a {path, args, env} table')
            continue
        if p is None:
            continue
        full = os.path.normpath(os.path.join(bdir, p))
        if os.path.isabs(p) or not _inside(full, bdir):
            c.err(f, f'{p!r} must be a path inside the style folder')
        elif os.path.isdir(full) or p.endswith(MASON_ENDINGS):   # built by python -m blockrender.mason build
            if not os.path.exists(full):
                c.err(f, f'{p!r} does not exist (looked for {_rel(full, root)})')
            else:
                out.append(Scene(_rel(full, root), args, env))
        elif not p.endswith('.py'):
            c.err(f, f'{p!r} must be a .py scene file, a .mason (or .mason.yaml) file or a folder of them')
        elif not os.path.isfile(full):
            c.err(f, f'{p!r} does not exist (looked for {_rel(full, root)})')
        else:
            out.append(Scene(_rel(full, root), args, env))
    return out


def _outputs(c, table, key, where, required):
    """`outputs` (images, may set `kind`) or `exports` (3D files, no `kind`)."""
    images = key == 'outputs'
    fld = f'{where}{key}'
    if key not in table:
        if required:
            c.err(fld, 'is required')
        return []
    raw = table[key]
    if not isinstance(raw, list):
        c.err(fld, 'must be a list of globs or {glob, caption%s} tables'
              % (', kind' if images else ''))
        return []
    if required and not raw:
        c.err(fld, 'must list at least one glob')
    out = []
    for i, item in enumerate(raw):
        f = f'{fld}[{i}]'
        cap = kind = None
        if isinstance(item, dict):
            c.keys(item, OUTPUT_KEYS if images else EXPORT_KEYS, f + '.')
            g = c.string(item, 'glob', f + '.', required=True)
            cap = c.string(item, 'caption', f + '.')
            if images:
                kind = c.string(item, 'kind', f + '.')
                if kind is not None and kind not in IMAGE_KINDS:
                    c.err(f + '.kind', f'{kind!r} must be one of {", ".join(IMAGE_KINDS)}')
                    kind = None
        elif isinstance(item, str) and item.strip():
            g = item
        else:
            c.err(f, 'must be a glob string or a {glob, caption%s} table'
                  % (', kind' if images else ''))
            continue
        if g is None:
            continue
        if not g.startswith(OUT_PREFIX) or '..' in g.split('/') or '\\' in g:
            c.err(f, f'glob {g!r} must start with "{OUT_PREFIX}" and stay inside it '
                     '(scenes write their renders and exports under out/)')
            continue
        out.append(Output(g, cap, kind))
    return out


def _hero(c, table, where, outputs):
    h = c.string(table, 'hero', where)
    if h is None:
        return None
    if '/' in h:
        c.err(f'{where}hero', f'{h!r} must be a file name, not a path')
        return None
    if not (GLOB_CHARS & set(h)) and outputs and not any(
            fnmatch.fnmatchcase(h, o.glob.rsplit('/', 1)[-1]) for o in outputs):
        c.err(f'{where}hero', f'{h!r} matches none of the output globs')
    return h


def _readme(c, table, where, bdir, root):
    p = c.string(table, 'readme', where)
    if p is None:
        return None
    full = os.path.normpath(os.path.join(bdir, p))
    if os.path.isabs(p) or not _inside(full, bdir):
        c.err(f'{where}readme', f'{p!r} must be a path inside the style folder')
    elif not os.path.isfile(full):
        c.err(f'{where}readme', f'{p!r} does not exist')
    else:
        return _rel(full, root)
    return None


def _mason(c, table, where, bdir, root):
    """`mason`: a Mason building file (or a list of them) inside the style folder."""
    fld = f'{where}mason'
    if 'mason' not in table:
        return []
    raw = table['mason']
    items = raw if isinstance(raw, list) else [raw]
    out = []
    for i, p in enumerate(items):
        f = f'{fld}[{i}]' if isinstance(raw, list) else fld
        if not isinstance(p, str) or not p.strip():
            c.err(f, 'must be a path string (or a list of them)')
            continue
        full = os.path.normpath(os.path.join(bdir, p))
        if os.path.isabs(p) or not _inside(full, bdir):
            c.err(f, f'{p!r} must be a path inside the style folder')
        elif not p.endswith(MASON_ENDINGS):
            c.err(f, f'{p!r} must be a Mason building file ({", ".join(MASON_ENDINGS)})')
        elif not os.path.isfile(full):
            c.err(f, f'{p!r} does not exist (looked for {_rel(full, root)})')
        else:
            out.append(_rel(full, root))
    return out


def _group(c, t, kind, idx, bdir, root):
    where = f'{kind}[{idx}].'
    if not isinstance(t, dict):
        c.err(f'{kind}[{idx}]', 'must be a table')
        return None
    c.keys(t, MODULE_KEYS if kind == 'module' else GROUP_KEYS, where)
    gid = c.ident(t, 'id', where)
    title = c.string(t, 'title', where, required=(kind == 'module'))
    if title is None and gid:
        title = gid.replace('-', ' ').title()
    summary = c.string(t, 'summary', where, required=(kind == 'module'), default='')
    scenes = _scenes(c, t.get('scene'), where, bdir, root)
    outputs = _outputs(c, t, 'outputs', where, required=True)
    exports = _outputs(c, t, 'exports', where, required=False)
    hero = _hero(c, t, where, outputs)
    readme = _readme(c, t, where, bdir, root)
    variants = []
    raw = t.get('variants', [])
    if not isinstance(raw, list):
        c.err(f'{where}variants', 'must be an array of tables ([[module.variants]])')
        raw = []
    vids = set()
    for j, v in enumerate(raw):
        vw = f'{where}variants[{j}].'
        if not isinstance(v, dict):
            c.err(vw[:-1], 'must be a table')
            continue
        c.keys(v, VARIANT_KEYS, vw)
        vid = c.ident(v, 'id', vw)
        if vid in vids:
            c.err(f'{vw}id', f'duplicate variant id {vid!r}')
        vids.add(vid)
        vt = c.string(v, 'title', vw, required=True)
        vs = c.string(v, 'summary', vw, default='')
        vo = _outputs(c, v, 'outputs', vw, required=True)
        ve = _outputs(c, v, 'exports', vw, required=False)
        vh = _hero(c, v, vw, vo)
        variants.append(Variant(vid, vt, vs, vo, ve, vh, _mason(c, v, vw, bdir, root)))
    mason = _mason(c, t, where, bdir, root) if kind == 'module' else []
    return Group(kind, gid, title, summary, scenes, outputs, exports, hero, readme, variants,
                 mason)


def load(path, root=None):
    """Load and validate one manifest. `root` is the folder that holds `scenes/`
    (default: the manifest's grandparent). Raises ManifestError listing every problem."""
    path = os.path.abspath(path)
    bdir = os.path.dirname(path)
    root = os.path.abspath(root or os.path.dirname(os.path.dirname(bdir)))
    rel = _rel(path, root)
    c = _Checker(rel)
    try:
        with open(path, 'rb') as f:
            data = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise ManifestError([(rel, '', f'invalid TOML: {e}')]) from None
    except OSError as e:
        raise ManifestError([(rel, '', f'cannot read: {e.strerror}')]) from None

    c.keys(data, TOP_KEYS, '')
    schema = data.get('schema', SCHEMA)
    if schema != SCHEMA:
        c.err('schema', f'unsupported schema {schema!r} (this loader reads schema {SCHEMA})')
    mkind = c.string(data, 'kind', '', default=DEFAULT_KIND)
    if mkind not in KINDS:
        c.err('kind', f'{mkind!r} must be one of {", ".join(KINDS)}')
        mkind = DEFAULT_KIND
    built_in = None
    if mkind == 'city':
        built_in = c.ident(data, 'style', '')
    elif 'style' in data:
        c.err('style', 'only a city names the style it is built in (set kind = "city")')
    folder = os.path.basename(bdir)
    slug = c.ident(data, 'slug', '') if 'slug' in data else folder
    if 'slug' not in data and not ID_RE.match(folder):
        c.err('slug', f'folder name {folder!r} is not a valid slug; set slug explicitly')
    title = c.string(data, 'title', '', required=True)
    summary = c.string(data, 'summary', '', required=True)
    order = data.get('order', DEFAULT_ORDER)
    if not isinstance(order, int) or isinstance(order, bool):
        c.err('order', 'must be an integer')
        order = DEFAULT_ORDER
    readme = _readme(c, data, '', bdir, root)
    if 'readme' not in data and os.path.isfile(os.path.join(bdir, 'README.md')):
        readme = _rel(os.path.join(bdir, 'README.md'), root)

    groups = {'render': [], 'module': []}
    for kind in groups:
        raw = data.get(kind, [])
        if not isinstance(raw, list):
            c.err(kind, f'must be an array of tables ([[{kind}]])')
            continue
        for i, t in enumerate(raw):
            g = _group(c, t, kind, i, bdir, root)
            if g is not None:
                groups[kind].append(g)
    if not groups['render'] and not groups['module'] and not [
            p for p in c.problems if p[1].startswith(('render', 'module'))]:
        c.err('module', 'at least one [[module]] or [[render]] is required')

    seen = {}
    for g in groups['render'] + groups['module']:
        if g.id is None:
            continue
        if g.id in seen:
            c.err(f'{g.kind}[{groups[g.kind].index(g)}].id',
                  f'duplicate id {g.id!r} (already used by a {seen[g.id]}; render and '
                  'module ids share one namespace)')
        seen.setdefault(g.id, g.kind)

    hero = c.string(data, 'hero', '')
    if hero is not None:
        gid, sep, name = hero.partition('/')
        if not sep or not name or '/' in name:
            c.err('hero', f'{hero!r} must be "<render or module id>/<file name>"')
        elif gid not in seen:
            c.err('hero', f'{hero!r} names no render or module {gid!r}')
        elif not (GLOB_CHARS & set(name)):
            outs = next(g for g in groups['render'] + groups['module'] if g.id == gid).outputs
            if outs and not any(fnmatch.fnmatchcase(name, o.glob.rsplit('/', 1)[-1])
                                for o in outs):
                c.err('hero', f'{name!r} matches none of the output globs of {gid!r}')

    if c.problems:
        raise ManifestError(c.problems)
    return BuildStyle(slug, title, summary, order, rel, _rel(bdir, root), hero, readme,
                      groups['render'], groups['module'], mkind, built_in)


def manifests(root=None):
    """Paths of every scenes/*/style.toml under `root` (default: the repo root), sorted."""
    root = os.path.abspath(root or REPO_ROOT)
    sdir = os.path.join(root, 'scenes')
    if not os.path.isdir(sdir):
        return []
    return sorted(os.path.join(sdir, d, MANIFEST) for d in os.listdir(sdir)
                  if os.path.isfile(os.path.join(sdir, d, MANIFEST)))


def stray_manifests(root=None):
    """Paths of every style.toml deeper in scenes/ than scenes/<style>/style.toml,
    relative to `root`, sorted. No tool reads them, so their renders never reach
    the docs site; discover() reports each one as a problem."""
    root = os.path.abspath(root or REPO_ROOT)
    sdir = os.path.join(root, 'scenes')
    found = []
    for d, dirs, files in os.walk(sdir):
        dirs[:] = sorted(x for x in dirs if not x.startswith(('.', '_')))
        if MANIFEST in files and os.path.dirname(d) != sdir:
            found.append(_rel(os.path.join(d, MANIFEST), root))
    return sorted(found)


def discover(root=None):
    """Load every style under `root`, sorted by (order, slug). Raises one
    ManifestError with the problems of every manifest, including duplicate slugs
    and manifests nested below scenes/<style>/ (which no tool would read)."""
    root = os.path.abspath(root or REPO_ROOT)
    found, problems = [], []
    for p in stray_manifests(root):
        problems.append((p, '', 'is not read: a manifest must be scenes/<style>/'
                         'style.toml; move its tables into that style\'s style.toml '
                         '(scene paths relative to the style folder) and delete it'))
    for p in manifests(root):
        try:
            found.append(load(p, root))
        except ManifestError as e:
            problems += e.problems
    slugs = {}
    for b in found:
        if b.slug in slugs:
            problems.append((b.path, 'slug', f'duplicate slug {b.slug!r} (also {slugs[b.slug]})'))
        slugs.setdefault(b.slug, b.path)
    kinds = {b.slug: b.kind for b in found}
    for b in found:
        if b.is_city and b.style not in kinds:
            problems.append((b.path, 'style', f'names no style {b.style!r} (known styles: '
                             f'{", ".join(s for s, k in kinds.items() if k == "style") or "none"})'))
        elif b.is_city and kinds[b.style] != 'style':
            problems.append((b.path, 'style', f'{b.style!r} is a city; a city is built in a '
                             'style'))
    if problems:
        raise ManifestError(problems)
    return sorted(found, key=lambda b: (b.order, b.slug))


def styles_only(bps):
    """The styles of a discover() result (cities left out), in order."""
    return [b for b in bps if not b.is_city]


def cities(bps, style=None):
    """The cities of a discover() result, in order; with `style`, only those built in it."""
    return [b for b in bps if b.is_city and (style is None or b.style == style)]


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.style',
                                 description='List or check style and city manifests '
                                             '(scenes/*/style.toml).')
    ap.add_argument('--root', default=REPO_ROOT,
                    help='folder that holds scenes/ (default: the repo root)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    ls = sub.add_parser('list', help='list styles, renders and modules')
    ls.add_argument('--json', action='store_true', help='print the loaded manifests as JSON')
    sub.add_parser('check', help='validate every manifest; exit 1 on any problem')
    a = ap.parse_args(argv)
    try:
        bps = discover(a.root)
    except ManifestError as e:
        print(e, file=sys.stderr)
        print(f'{len(e.problems)} problem(s) found', file=sys.stderr)
        return 1
    if a.cmd == 'check':
        n = sum(len(b.groups) for b in bps)
        nc = len(cities(bps))
        print(f'ok: {len(bps) - nc} style(s), {nc} city(ies), {n} render(s) and module(s)')
        return 0
    if a.json:
        print(json.dumps([b.to_dict() for b in bps], indent=2))
        return 0
    if not bps:
        print('no styles (no scenes/*/style.toml)')
    for b in bps:
        what = f'  city built in {b.style}' if b.is_city else ''
        print(f'{b.slug}  [{b.order}]  {b.title}{what}  ({b.path})')
        for g in b.groups:
            extra = f', {len(g.variants)} variant(s)' if g.variants else ''
            print(f'  {g.kind:<6} {g.id:<24} {g.title}  ({len(g.scenes)} scene(s){extra})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
