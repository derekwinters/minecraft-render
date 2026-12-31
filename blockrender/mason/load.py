"""Load a building file into a compiled Build, and read its picture settings.

The `build` command (cli.py) never reads a building file itself: it asks
`load(path)`, which picks the reader by the file's extension from
`LOADERS`: Mason lines (`.mason`) and Mason's YAML form (`.mason.yaml`,
`.mason.yml`) both go to `compile_file`, which picks the reader from the
name. Another format is one more entry mapping its ending to a function
that returns a Build. A folder holding both `x.mason` and its YAML twin
`x.mason.yaml` builds only one of them (the twin builds the same blocks):
`x.mason`, unless `to-mason` wrote it from the YAML (to_mason.py), when
the YAML is the source and is built.

`settings(path)` gives what the pictures need beyond the building: its
output name, title, views, extra labels and an optional comparison. They
come from TOML sidecars, nearest last:

- `mason.toml` in each folder from the style folder (the topmost one up
  the tree holding a `style.toml`) down to the file's folder: defaults for
  every file there and below, with `[match."<glob>"]` tables applying to
  the file names that match;
- `<stem>.mason.toml` beside the file: that file alone (for `x.mason`
  and `x.mason.yaml` alike, `x.mason.toml`).

A variant (`x_spruce.variant.toml`, variant.py) takes the folder's
`mason.toml`s, then its building's own sidecar but for that sidecar's
name, title and files, then its own keys.

Every key is optional; with no sidecar a file gets every default. The
keys are listed in KEYS, and docs/tools/mason.md ("Pictures from the
command line") describes them.
"""
import fnmatch
import glob
import os
import re
import tomllib
from dataclasses import dataclass, field

from . import variant as V
from .compiler import compile_file
from .reading import MasonError

LOADERS = {'.mason': compile_file,       # ending -> function(path) -> Build
           '.mason.yaml': compile_file,  # Mason's YAML form (yaml_form.py)
           '.mason.yml': compile_file,
           V.ENDING: V.compile_variant}  # a building file again with its blocks swapped (variant.py)
YAMLS = ('.mason.yaml', '.mason.yml')

KEYS = {'name', 'title', 'views', 'exports', 'bedrock', 'focus', 'builds_on', 'iso', 'scale', 'front_scale', 'top_scale', 'labels', 'compare',
        'placement', 'match', 'files', 'cuts', 'sheets', 'rulers'}
COMPARE_KEYS = {'python', 'mason', 'label', 'mine', 'title', 'camera', 'gap', 'underground'}
CUT_KEYS = {'camera', 'clip', 'title', 'labels', 'scale', 'away', 'walls_away', 'yaw', 'pitch', 'only',
            'keep', 'without', 'marks', 'tint',
            'note', 'guides', 'style', 'as_written'}   # note under the title; guides dashed lines; style
#                                                         render.Style's; as_written the sidecar's labels only
SHEET_KEYS = {'views', 'title', 'captions', 'down', 'columns', 'notes', 'subtitle', 'footer'}
SIDES = ('front', 'back', 'left', 'right')
CAMERAS = ('iso front-left', 'iso front-right', 'iso back-left', 'iso back-right', 'ortho front', 'ortho back',
           'ortho left', 'ortho right', 'ortho top')
LABEL_KEYS = {'text', 'at', 'side', 'views'}
NUMBERED = re.compile(r'^([a-z]+?)(\d+)([a-z]?)_(.+)$')   # 'step11b_shed_roof': kind, number, b, what


def ending(path):
    """The LOADERS ending `path` has ('.mason.yaml' for 'x.mason.yaml'),
    the longest that fits, or None."""
    name = os.path.basename(path).lower()
    return next((e for e in sorted(LOADERS, key=len, reverse=True) if name.endswith(e)), None)


def stem(path):
    """The file's name without its ending: 'cottage.mason.yaml' -> 'cottage'."""
    name = os.path.basename(path)
    e = ending(path)
    return name[:-len(e)] if e else os.path.splitext(name)[0]


def load(path):
    """The compiled Build of the building file at `path`, read by the loader
    for its extension. The Build carries `path` and `folder` too, for labels
    that name its theme's file."""
    ext = ending(path)
    if ext is None:
        known = ', '.join(sorted(LOADERS))
        other = os.path.splitext(path)[1].lower()
        raise MasonError(f'{path}: no reader for {other or "a file with no extension"} files (known: {known})')
    b = LOADERS[ext](path)
    b.path = os.path.abspath(path)
    b.folder = os.path.dirname(V.read(path)['of'] if ext == V.ENDING else b.path)   # a variant: its building's
    return b


def sources(target):
    """The building files a path names: the file itself, or every file a
    loader reads in a folder (not its subfolders), sorted by name. In a
    folder, a YAML file beside a .mason file of the same stem is its twin
    and is left out, so each building is built once; but a .mason that
    `to-mason` wrote from its YAML is the twin, and the YAML is built."""
    if os.path.isdir(target):
        from .to_mason import written_by_to_mason
        found = sorted({p for pat in ('*.mason*', '*' + V.ENDING) for p in glob.glob(os.path.join(target, pat))
                        if ending(p)}, key=lambda p: os.path.basename(p))
        yamls = {stem(p) for p in found if ending(p) in YAMLS}
        twins = {p for p in found if ending(p) == '.mason' and stem(p) in yamls and written_by_to_mason(p)}
        lines = {stem(p) for p in found if ending(p) == '.mason' and p not in twins}
        return [p for p in found if p not in twins and (ending(p) != YAMLS[0] and ending(p) != YAMLS[1]
                                                    or stem(p) not in lines)]
    if not os.path.isfile(target):
        raise MasonError(f'{target}: no such file or folder')
    return [target]


@dataclass
class Settings:
    """What the pictures of one file need beyond the building itself."""
    path: str                   # the building file, absolute
    name: str                   # output name: out/<name>_<view>.png
    title: str                  # every picture's title starts with it
    views: object = 'standard'  # 'standard', 'all' or a list of view names
    exports: object = True      # True, False, or a list of formats (litematic, nbt, mcstructure, mcpack, html, obj, json)
    bedrock: bool | None = None # False: no Bedrock .mcstructure / .mcpack beside the Java schematics (default: with them)
    focus: str = ''             # 'theme': only the lines a theme gave, and the pair beside its parent
    builds_on: str | None = None   # the file it builds on: only its new lines are labelled
    iso: str = ''               # 'front-right' or 'front-left': the corner the iso view looks from; '' Mason picks
    scale: float | None = None  # px per block in the isometric views (default: fit the canvas)
    front_scale: float | None = None   # px per block in the front elevation (default: fit the canvas)
    top_scale: float | None = None     # px per block in the plan from above (default: fit the canvas)
    labels: list = field(default_factory=list)   # extra labels: {text, at, side, views}
    compare: dict | None = None # {python: 'file.py:function' or mason: 'other.mason', label, mine, title, camera, gap, underground}
    files: dict = field(default_factory=dict)   # {view: output stem}: out/<stem>.png in place of out/<name>_<view>.png
    cuts: dict = field(default_factory=dict)    # {view: {camera, clip, away, only, walls_away, keep, without, tint, marks, title, labels, yaw, pitch, note, guides, style, as_written}}: views of the file's own
    sheets: dict = field(default_factory=dict)  # {view: {views, title, captions, down}}: views side by side (or one under another) in one picture
    rulers: str = ''            # 'in game': the ortho views' rulers in in-game numbers (the placement's offset added)
    placement: dict = field(default_factory=dict)   # {offset: [x, y, z], rotate: 0..3, mirror_x, note, earth, ground, box, cut}
    sidecars: list = field(default_factory=list)    # the TOML files read, nearest last
    of: str | None = None       # a variant's building file, absolute (variant.py)


def style_root(folder):
    """The style folder above `folder`: the topmost folder in its chain holding
    a style.toml (a module's own leftover manifest does not stop it), or `folder`."""
    found, d = folder, folder
    while True:
        if os.path.isfile(os.path.join(d, 'style.toml')):
            found = d
        up = os.path.dirname(d)
        if up == d:
            return found
        d = up


def _read(path):
    if path.endswith(V.ENDING):                       # a variant: its sidecar keys
        data = V.sidecar_keys(path)
    else:
        with open(path, 'rb') as f:
            try:
                data = tomllib.load(f)
            except tomllib.TOMLDecodeError as e:
                raise MasonError(f'{path}: {e}') from None
    bad = sorted(set(data) - KEYS)
    if bad:
        raise MasonError(f'{path}: unknown key {bad[0]!r} (known: {", ".join(sorted(KEYS))})')
    if 'compare' in data:
        bad = sorted(set(data['compare']) - COMPARE_KEYS)
        if bad or ('python' in data['compare']) == ('mason' in data['compare']):
            raise MasonError(f"{path}: compare needs python = 'file.py:function' or mason = 'other.mason'"
                             + (f'; unknown key {bad[0]!r}' if bad else ''))
        data['compare'] = dict(data['compare'], folder=os.path.dirname(os.path.abspath(path)))
    for view, stem_ in data.get('files', {}).items():
        if not isinstance(stem_, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', stem_):
            raise MasonError(f"{path}: files maps a view to the name of its picture, like files = "
                             f"{{rear = 'house_iso_rear'}} (out/house_iso_rear.png): {view!r} = {stem_!r}")
    for view, cut in data.get('cuts', {}).items():
        bad = sorted(set(cut) - CUT_KEYS)
        if bad or cut.get('camera') not in CAMERAS or not re.fullmatch(r'[a-z0-9_]+', view):
            raise MasonError(f"{path}: a cut is [cuts.<name>] with camera = one of {', '.join(CAMERAS)}, "
                             f"clip = {{x = [lo, hi], ...}}, title and labels"
                             + (f'; unknown key {bad[0]!r}' if bad else ''))
        for key in ('clip', 'away'):
            boxes = cut.get(key, {})
            if key == 'away' and isinstance(boxes, list):   # several boxes taken away
                boxes = {f'{a}{i}': span for i, bx in enumerate(boxes) for a, span in bx.items()}
            for axis, span in boxes.items():
                axis = axis[0] if key == 'away' and isinstance(cut.get(key), list) else axis
                if axis not in ('x', 'y', 'z') or len(span) != 2:
                    raise MasonError(f"{path}: a cut's {key} is {{x = [lo, hi], y = [lo, hi], z = [lo, hi]}}, "
                                     f"each end a number or '' for none")
        for k, part in enumerate(cut.get('keep', [])):
            if not isinstance(part, dict) or not set(part) <= {'x', 'y', 'z', 'blocks'} or not part:
                raise MasonError(f"{path}: [cuts.{view}] keep is a list of boxes and blocks kept whatever the cut "
                                 f"takes away, like keep = [{{blocks = ['polished diorite stairs']}}, "
                                 f"{{y = ['', -3], blocks = ['hopper']}}]")
        for k, g in enumerate(cut.get('guides', [])):
            if isinstance(g, list) and len(g) == 3 and all(isinstance(p, list) and len(p) == 3 for p in g):
                continue                                   # a line as [[x, y, z], [x, y, z], [r, g, b]]
            if not isinstance(g, dict) or len({'box', 'from', 'points'} & set(g)) != 1 or \
                    ('box' in g and 'y' not in g):
                raise MasonError(f"{path}: [cuts.{view}] a guide is a dashed box on a level, {{box = {{x = [3, 3], "
                                 f"z = [9, 9]}}, y = -4.8, colour = [200, 60, 40]}}, a line {{from = [x, y, z], to = "
                                 f"[x, y, z]}}, a closed outline {{points = [[x, y, z], ...]}}, or a line as "
                                 f"[[x, y, z], [x, y, z], [r, g, b]]")
        for k, mk in enumerate(cut.get('marks', [])):
            if not isinstance(mk, dict) or not set(mk) <= {'text', 'at', 'colour', 'ringed'} or \
                    'text' not in mk or len(mk.get('at', ())) != 3:
                raise MasonError(f"{path}: [cuts.{view}] a mark is a numbered disc, {{text = '3', at = [x, y, z], "
                                 f"colour = [40, 110, 200], ringed = true}}")
        if 'walls_away' in cut and not re.fullmatch(r'(?:front|back)?(?: and )?(?:left|right)?', cut['walls_away']) \
                or cut.get('walls_away') == '':
            raise MasonError(f"{path}: a cut's walls_away names the sides whose walls are taken away, like "
                             f"walls_away = 'front and left' (front or back, and left or right)")
    for view, sheet in data.get('sheets', {}).items():
        bad = sorted(set(sheet) - SHEET_KEYS)
        views = sheet.get('views')
        if bad or not isinstance(views, list) or not views or not re.fullmatch(r'[a-z0-9_]+', view) or \
                len(sheet.get('captions', views)) != len(views) or len(sheet.get('notes', views)) != len(views):
            raise MasonError(f"{path}: a sheet is [sheets.<name>] with views = ['plan_1', 'plan_2'] (the views "
                             f"side by side, left to right, or one under another with down = true; another file's "
                             f"view as 'other.mason.yaml:cut'), a title and captions (one a view)"
                             + (f'; unknown key {bad[0]!r}' if bad else ''))
    for lb in data.get('labels', []):
        if set(lb) - LABEL_KEYS or 'text' not in lb or len(lb.get('at', ())) != 3:
            raise MasonError(f"{path}: a label is {{text = '...', at = [x, y, z], side = 'left', views = ['iso']}}")
    return data


def fields(path):
    """The placeholders a title or name may use, from the file name."""
    stem_ = stem(path)
    m = NUMBERED.match(stem_)
    words = stem_.replace('_', ' ')
    return {'stem': stem_, 'file': os.path.basename(path), 'words': words[:1].upper() + words[1:],
            'kind': m[1] if m else '', 'number': f'{int(m[2])}{m[3]}' if m else '',
            'what': m[4].replace('_', ' ') if m else words}


def settings(path, overrides=None):
    """The Settings of the building file at `path`: the defaults, then each
    sidecar from the style folder down, then `overrides` (from the command line)."""
    path = os.path.abspath(path)
    folder = os.path.dirname(path)
    top = style_root(folder)
    chain, d = [], folder
    while True:                                       # the folders from the file's up to the style's
        chain.append(d)
        if d == top or os.path.dirname(d) == d:
            break
        d = os.path.dirname(d)
    got, read = {}, []
    base = os.path.basename(path)
    for d in reversed(chain):
        p = os.path.join(d, 'mason.toml')
        if os.path.isfile(p):
            data = _read(p)
            read.append(p)
            for pattern, more in sorted(data.pop('match', {}).items()):
                if fnmatch.fnmatch(base, pattern):
                    data.update(more)
            got.update(data)
    of = None
    if path.endswith(V.ENDING):                       # a variant: its building's sidecar, then its own keys
        of = V.read(path)['of']
        theirs = os.path.join(os.path.dirname(of), stem(of) + '.mason.toml')
        if os.path.isfile(theirs):
            data = _read(theirs)
            data.pop('match', None)
            got.update({k: v for k, v in data.items() if k not in V.NOT_INHERITED})
            read.append(theirs)
        own = path
    else:
        own = os.path.join(folder, stem(path) + '.mason.toml')
    if os.path.isfile(own):
        data = _read(own)
        data.pop('match', None)
        got.update(data)
        read.append(own)
    got.update({k: v for k, v in (overrides or {}).items() if v is not None})
    f = fields(path)
    name = got.pop('name', '{stem}').format(**f)
    title = got.pop('title', '{words} in Mason ({file})').format(**f)
    builds_on = got.pop('builds_on', None)
    if builds_on:
        builds_on = os.path.normpath(os.path.join(folder, builds_on))
    if got.get('iso', '') not in ('', 'front-left', 'front-right'):
        raise MasonError(f"{read[-1] if read else path}: iso = 'front-left' or 'front-right', the corner the iso "
                         f"view looks from, not {got['iso']!r}")
    if got.get('rulers', '') not in ('', 'in game'):
        raise MasonError(f"{read[-1] if read else path}: rulers = 'in game' (the placement's offset added to the "
                         f"rulers' numbers), not {got['rulers']!r}")
    return Settings(path, name, title, builds_on=builds_on, sidecars=read, of=of, **got)
