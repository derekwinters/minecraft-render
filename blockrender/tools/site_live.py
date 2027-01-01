"""Write the live Mason editor's files: what the browser needs to check,
compile and show a Mason building with no server.

    python -m blockrender.tools site-live --out DIR [--example PATH[=LABEL] ...] [--site DIR]

`mkdocs build` calls `write()` from docs/hooks.py (on_post_build) with the
examples mkdocs.yml lists under `extra: mason_live: examples`, into
<site>/mason/live/, next to the page's own script (docs/mason/live/). The
specification is docs/tools/site-pages.md, "The live Mason editor". It writes:

    manifest.json        what the page loads, with the file names below, the
                         examples (each in Mason's YAML form, with its
                         folder's own themes),
                         every shared theme's text, for the Theme tab, and
                         the themes of each folder below a style's
                         (folder_themes), for a building opened by link
                         or from the Style building picker, and that
                         picker's list (buildings: each Styles manifest's
                         module buildings, the name and file its module
                         page's link gives each; the text stays in the
                         bundle, where the worker reads it)
    blockrender-<h>.zip  the library's .py files and Mason's themes (the
                         library's and each style's), every Mason, theme and
                         variant file under scenes/ (so a building a module page
                         links to finds the files and themes its folder
                         has), the example files' folders' Mason files,
                         and the page's Python glue
                         (docs/mason/live/live.py) as mason_live.py; the
                         worker unpacks it into Pyodide's file system with
                         the repository's layout, so Mason finds its themes
    looks-<h>.json       export.viewer_looks() less the PNG: each block's
                         viewer colours and texture tiles, worked out here so
                         the browser needs neither numpy nor Pillow for the
                         3D view
    atlas-<h>.png        the tiles themselves
    viewer.html          blockrender/viewer.html with no build in it; the
                         page shows builds in it with window.viewer.load
                         (and hides its panel in the picture-in-picture)
    reference-<h>.json   Mason's reference as data (python -m
                         blockrender.mason reference --json), for the page's
                         Reference pane; each ladder step whose picture the
                         built site has (styles/.../mason_<stem>_iso.webp,
                         copied in by the Styles pages) gets 'image', its
                         path from this folder; a build with no renders
                         (pull request CI) has none, and the pane shows the
                         step's words alone

<h> is a hash of the file's bytes, so a browser never keeps an old copy.
Every file is made from the repository at build time; none is committed.

`share_code()` packs a building into the editor's share-link code (the part
after `#design=`, as designs.js's encodeShare writes it); the Styles pages
(blockrender/tools/site.py) link each Mason building to the editor with it.
"""
from __future__ import annotations

import argparse
import base64
import glob
import hashlib
import io
import json
import os
import re
import sys
import zipfile
import zlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLUE = os.path.join('docs', 'mason', 'live', 'live.py')    # the worker's Python, as mason_live.py
OUT_DIR = os.path.join('mason', 'live')                    # under the built site
SKIP_DIRS = ('__pycache__', 'tools')                       # the site tools never run in the browser
MASON_ENDINGS = ('.mason', '.mason.yaml', '.mason.yml', '.theme')
ZIP_DATE = (2020, 1, 1, 0, 0, 0)                           # the same files give the same bytes
SHARE_FORMAT = 1                                           # designs.js FORMAT: a share link's "v"
LINKABLE = MASON_ENDINGS[1:3]                              # what the editor opens: the YAML form
SCENE_FILES = MASON_ENDINGS + ('.variant.toml',)           # bundled from scenes/: a building may stamp a variant


def share_code(name, building, file='', theme=''):
    """The share-link code for a building (docs/mason/live/designs.js,
    encodeShare): '1z.' and the base64url (no padding) of the raw-deflated
    JSON {v, n (name), b (building text), f (its file, relative to the root:
    the folder Mason looks in first), t (the Theme picker, '' for "As the
    file says")}. The page's address with '#design=' and this opens it."""
    raw = json.dumps({'v': SHARE_FORMAT, 'n': name, 'b': building, 'f': file, 't': theme},
                     ensure_ascii=False, separators=(',', ':')).encode()
    z = zlib.compressobj(9, zlib.DEFLATED, -15)           # raw deflate: CompressionStream('deflate-raw')
    data = z.compress(raw) + z.flush()
    return '1z.' + base64.urlsafe_b64encode(data).decode('ascii').rstrip('=')


def bundle_files(root=REPO, examples=()):
    """{path in the zip: path on disk}: the library's .py and .theme files,
    every Mason, theme and .variant.toml file under scenes/ (each style's
    themes among them; a building may stamp another file or a variant), the Mason and theme files of each example's folder, and the glue
    module."""
    files = {}
    lib = os.path.join(root, 'blockrender')
    for d, dirs, names in os.walk(lib):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for n in names:
            if n.endswith(('.py', '.theme')):
                p = os.path.join(d, n)
                files[os.path.relpath(p, root).replace(os.sep, '/')] = p
    for d, dirs, names in os.walk(os.path.join(root, 'scenes')):
        dirs[:] = sorted(x for x in dirs if x != '__pycache__')
        for n in names:
            if n.endswith(SCENE_FILES):
                p = os.path.join(d, n)
                files[os.path.relpath(p, root).replace(os.sep, '/')] = p
    for ex in examples:
        folder = os.path.dirname(os.path.join(root, ex))
        for n in os.listdir(folder):
            if n.endswith(MASON_ENDINGS):
                p = os.path.join(folder, n)
                files[os.path.relpath(p, root).replace(os.sep, '/')] = p
    files['mason_live.py'] = os.path.join(root, GLUE)
    return dict(sorted(files.items()))


def zip_bytes(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc, path in files.items():
            info = zipfile.ZipInfo(arc, ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(path, 'rb') as f:
                z.writestr(info, f.read())
    return buf.getvalue()


def _hashed(stem, ext, data):
    return f'{stem}-{hashlib.sha256(data).hexdigest()[:12]}{ext}'


def parse_example(spec):
    """'scenes/x/y.mason=Label' or {'file': ..., 'label': ...} -> (file, label)."""
    if isinstance(spec, dict):
        return spec['file'], spec.get('label') or _label(spec['file'])
    file, _, label = spec.partition('=')
    return file, label or _label(file)


def _label(file):
    return os.path.basename(file).split('.')[0].replace('_', ' ')


def yaml_form(root, file):
    """(the .mason.yaml path, its text) for an example: the file itself when it
    is YAML, else its .mason.yaml twin beside it when there is one, else the
    Mason lines written as YAML here (yaml_form.to_yaml), at site-build time."""
    if file.endswith(MASON_ENDINGS[1:3]):
        return file, _read(os.path.join(root, file))
    twin = file + '.yaml'
    if os.path.isfile(os.path.join(root, twin)):
        return twin, _read(os.path.join(root, twin))
    from blockrender.mason.yaml_form import to_yaml
    return twin, to_yaml(_read(os.path.join(root, file)), os.path.basename(file))


def examples_of(root, examples):
    """[{'file', 'source', 'label', 'text', 'themes'}] for each example: the
    editor shows Mason's YAML form only, so 'file' and 'text' are the YAML
    (yaml_form), 'source' the file mkdocs.yml names; 'themes' is the text of
    each .theme in its folder, which Mason looks in first. An example missing
    from `root` fails the build (a typo in mkdocs.yml)."""
    out = []
    for spec in examples:
        file, label = parse_example(spec)
        path = os.path.join(root, file)
        if not os.path.isfile(path):
            raise FileNotFoundError(f'live editor example {file}: no such file')
        if not file.endswith(MASON_ENDINGS[:3]):
            raise ValueError(f'live editor example {file}: not a .mason or .mason.yaml file')
        shown, text = yaml_form(root, file)
        own = {os.path.basename(p)[:-6]: _read(p) for p in sorted(glob.glob(os.path.join(os.path.dirname(path), '*.theme')))}
        out.append({'file': shown.replace(os.sep, '/'), 'source': file.replace(os.sep, '/'), 'label': label,
                    'text': text, 'themes': own})
    return out


def _natural(text):
    """A sort key that puts 'step 2' before 'step 10'."""
    return [int(t) if t.isdigit() else t.casefold() for t in re.split(r'(\d+)', text)]


def style_buildings(root=REPO):
    """[{'style', 'title', 'buildings': [{'label', 'file'}]}]: every Mason
    building the editor can open (the YAML form) that a module page links to,
    under the Styles manifest it belongs to, for the editor's Style building
    picker. Each gets the name and file its module page's "Open in the live
    editor" link gives it (site.mason_titles, share_code), so picking it opens
    the same design; its text is in the bundle, not here. Groups in the
    Styles order (a city's shown as a city of its style), each building
    alphabetical (step 2 before step 10) within its group; a manifest with
    no such building is left out."""
    from blockrender import style as B
    from blockrender.tools.site import mason_titles
    found = B.discover(root)
    titles = {b.slug: b.title for b in found}
    out, seen = [], set()
    for b in found:
        items = []
        for g in b.modules:
            for file, label in mason_titles(g):
                if file.endswith(LINKABLE) and file not in seen and os.path.isfile(os.path.join(root, file)):
                    seen.add(file)
                    items.append({'label': label, 'file': file.replace(os.sep, '/')})
        if items:
            title = f'{b.title} ({titles.get(b.style, b.style)} city)' if b.is_city else b.title
            out.append({'style': b.slug, 'title': title,
                        'buildings': sorted(items, key=lambda e: (_natural(e['label']), e['file']))})
    return out


def _read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def themes_of(files):
    """{name: text} of the themes a building may pick (each style's, then the
    library's: Mason's order, the first of a name kept), sorted by name."""
    shared = sorted(a for a in files if a.endswith('.theme') and a.startswith('scenes/') and a.count('/') == 2)
    shared += sorted(a for a in files if a.startswith('blockrender/mason/themes/') and a.endswith('.theme'))
    found = {}
    for a in shared:
        found.setdefault(os.path.basename(a)[:-6], _read(files[a]))
    return dict(sorted(found.items()))


def folder_themes(files):
    """{folder: {name: text}} of the themes in each folder below a style's
    (scenes/<style>/<folder>/...), where Mason looks first for a building
    in that folder, for the Theme tab of a building opened by link."""
    out = {}
    for a in sorted(files):
        if a.endswith('.theme') and a.startswith('scenes/') and a.count('/') > 2:
            folder, name = a.rsplit('/', 1)
            out.setdefault(folder, {})[name[:-6]] = _read(files[a])
    return out


# The editor's picture-in-picture (portrait tablets) shows the building alone: the
# page sets this class on the viewer's body (docs/mason/live/layout.js).
# The hover box in the compact layout stops short of the editor's fold button,
# which sits over the view's top right corner (docs/mason/live/editor.css).
VIEWER_PIP = ('<style>body.ml-pip #side, body.ml-pip #fold, body.ml-pip #tip, body.ml-pip #help { display: none; }\n'
              '@media (max-width: 760px), (max-height: 520px) and (orientation: landscape) { #tip { right: 46px; } }</style>\n')
STEP_IMAGE = 'mason_{stem}_iso.webp'                        # mason.toml: name = "mason_{stem}"


def step_images(site_dir, stems):
    """{stem: path of its iso picture in the built site, relative to the
    editor's folder}, for the steps whose picture the site has."""
    if not site_dir:
        return {}
    want = {STEP_IMAGE.format(stem=s): s for s in stems}
    found = {}
    for d, dirs, names in os.walk(os.path.join(site_dir, 'styles')):
        dirs.sort()
        for n in sorted(names):
            if n in want and want[n] not in found:
                rel = os.path.relpath(os.path.join(d, n), os.path.join(site_dir, OUT_DIR))
                found[want[n]] = rel.replace(os.sep, '/')
    return found


def reference_json(root=REPO, site_dir=None):
    """Mason's reference (blockrender.mason.reference) as compact JSON, each
    ladder step with the picture the built site has, if any."""
    from blockrender.mason.reference import reference
    ref = reference(root)
    images = step_images(site_dir, [s['stem'] for s in ref['steps'].values()])
    for s in ref['steps'].values():
        if s['stem'] in images:
            s['image'] = images[s['stem']]
    return json.dumps(ref, separators=(',', ':'), sort_keys=True, ensure_ascii=False).encode()


def build(root=REPO, examples=(), site_dir=None):
    """{file name: bytes} for every file the editor needs, manifest.json
    included; `site_dir` is the built site, for the ladder's pictures."""
    from blockrender.export import viewer_looks
    files = bundle_files(root, [parse_example(e)[0] for e in examples])
    out = {}
    zipped = zip_bytes(files)
    looks = viewer_looks()
    atlas = looks.pop('atlas')
    png = base64.b64decode(atlas.pop('png'))
    looks['atlas'] = atlas                                   # cols and rows; the page adds the image's URL
    looks_json = json.dumps(looks, separators=(',', ':'), sort_keys=True).encode()
    ref_json = reference_json(root, site_dir)
    names = {'bundle': _hashed('blockrender', '.zip', zipped), 'looks': _hashed('looks', '.json', looks_json),
             'atlas': _hashed('atlas', '.png', png), 'viewer': 'viewer.html',
             'reference': _hashed('reference', '.json', ref_json)}
    out[names['bundle']], out[names['looks']], out[names['atlas']] = zipped, looks_json, png
    out[names['reference']] = ref_json
    with open(os.path.join(root, 'blockrender', 'viewer.html'), encoding='utf-8') as f:
        out['viewer.html'] = f.read().replace('__TITLE__', 'Mason live view').replace(
            '</head>', VIEWER_PIP + '</head>', 1).encode()
    texts = themes_of(files)
    manifest = {**names, 'examples': examples_of(root, examples), 'themes': list(texts), 'theme_texts': texts,
                'folder_themes': folder_themes(files), 'buildings': style_buildings(root)}
    out['manifest.json'] = json.dumps(manifest, indent=1, sort_keys=True).encode()
    return out


def write(out_dir, root=REPO, examples=(), site_dir=None):
    """Write build()'s files into `out_dir` -> their paths."""
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for name, data in build(root, examples, site_dir).items():
        p = os.path.join(out_dir, name)
        with open(p, 'wb') as f:
            f.write(data)
        paths.append(p)
    return paths


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.tools site-live',
                                 description="Write the live Mason editor's bundle, viewer data and manifest.")
    ap.add_argument('--out', required=True, help='folder to write into (the site build uses <site>/mason/live)')
    ap.add_argument('--root', default=REPO, help='repository root (holds blockrender/ and scenes/)')
    ap.add_argument('--example', action='append', default=[], metavar='PATH[=LABEL]',
                    help='an example building, relative to the root (repeatable)')
    ap.add_argument('--site', help="the built site, whose ladder pictures the Reference pane shows "
                                   "(the site build passes its own)")
    a = ap.parse_args(argv)
    for p in write(a.out, a.root, a.example, a.site):
        print(p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
