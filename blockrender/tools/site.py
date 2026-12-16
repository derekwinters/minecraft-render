"""Generate the docs site's Blueprints pages from the manifests and the render index.

    python -m blockrender.tools site --out DIR [--root DIR] [--renders DIR]

`mkdocs build` runs docs/gen_pages.py (mkdocs-gen-files), which calls
`generate()` and writes its pages and file copies into the virtual docs folder.
The specification, with a requirement per behaviour, is docs/tools/site-pages.md.
Standard library only.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass, field

from blockrender import blueprint as B

DOCS_DIR = 'blueprints'
ROOT_ENV = 'BLOCKRENDER_SITE_ROOT'
RENDERS_ENV = 'BLOCKRENDER_RENDERS'
DEFAULT_RENDERS = 'site-renders'
RENDER_CMD = 'python -m blockrender.tools render --all'
HOWTO = '../tools/adding-a-blueprint.md'
PROBLEM_STATUSES = ('failed', 'incomplete')

# (test on the file name, kind shown in the downloads table), first match wins
EXPORT_KINDS = [
    (lambda f: f.endswith('_viewer.html'), '3D viewer (opens in the browser)'),
    (lambda f: f.endswith('.litematic'), 'Litematica schematic'),
    (lambda f: f.endswith('.nbt'), 'Structure block (NBT)'),
    (lambda f: f.endswith('.obj'), 'Wavefront OBJ model'),
    (lambda f: f.endswith('.mtl'), 'OBJ materials'),
    (lambda f: f.endswith('_placement.txt'), 'Placement notes'),
    (lambda f: f.endswith('_blocks.json'), 'Block list (JSON)'),
]
LINK_RE = re.compile(r'(!?\[[^\]]*\]\()([^)\s]+)((?:\s+"[^"]*")?\))')
SCHEME_RE = re.compile(r'^[a-zA-Z][a-zA-Z0-9+.-]*:')


# --------------------------------------------------------------------------- inputs

def resolve_inputs(root=None, renders=None, environ=None):
    """(root, renders) as absolute paths: arguments, then the environment variables,
    then the defaults (repo root, <root>/site-renders)."""
    env = os.environ if environ is None else environ
    root = os.path.abspath(root or env.get(ROOT_ENV) or B.REPO_ROOT)
    renders = os.path.abspath(renders or env.get(RENDERS_ENV)
                              or os.path.join(root, DEFAULT_RENDERS))
    return root, renders


def load_index(renders):
    """The render index as a dict, or None when there is none (or it is unreadable)."""
    path = os.path.join(renders, 'index.json')
    try:
        with open(path) as f:
            idx = json.load(f)
    except (OSError, ValueError):
        return None
    return idx if isinstance(idx, dict) else None


# --------------------------------------------------------------------------- helpers

def esc(text):
    return html.escape(str(text or ''), quote=True)


def alt(text):
    """Text safe inside Markdown image alt text."""
    return re.sub(r'[\[\]\n]', ' ', str(text or '')).strip()


def size_text(n):
    if n is None:
        return ''
    for unit in ('B', 'KB', 'MB'):
        if n < 1024 or unit == 'MB':
            return f'{n} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1024
    return ''


def export_kind(name, caption=None):
    """What an export is, from its file name; the caption (or the extension) for a
    file type the table does not know."""
    for test, kind in EXPORT_KINDS:
        if test(name):
            return kind
    return caption or os.path.splitext(name)[1].lstrip('.').upper() or 'File'


def short_hash(h):
    if not h:
        return None
    return h.split(':', 1)[-1][:12]


def rel_to(path, page_dir):
    """`path` (relative to the renders folder, i.e. to blueprints/) relative to the
    page folder `page_dir` (also relative to blueprints/)."""
    return os.path.relpath(path, page_dir or '.').replace(os.sep, '/')


def read_prose(root, rel, repo_url):
    """README text without its first H1, relative links pointed at the repository."""
    if not rel:
        return ''
    try:
        with open(os.path.join(root, rel), encoding='utf-8') as f:
            text = f.read()
    except OSError:
        return ''
    lines = text.splitlines()
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i < len(lines) and re.match(r'^#\s', lines[i]):
        lines = lines[i + 1:]
    text = '\n'.join(lines).strip()

    def fix(m):
        target = m.group(2)
        if (SCHEME_RE.match(target) or target.startswith(('#', '/', 'mailto:'))
                or not repo_url):
            return m.group(0)
        src_dir = os.path.dirname(rel)
        full = os.path.normpath(os.path.join(src_dir, target)).replace(os.sep, '/')
        return f'{m.group(1)}{repo_url.rstrip("/")}/blob/main/{full}{m.group(3)}'

    return LINK_RE.sub(fix, text)


# --------------------------------------------------------------------------- pages

@dataclass
class Pages:
    files: dict = field(default_factory=dict)     # docs path -> text
    copies: dict = field(default_factory=dict)    # docs path -> absolute source path

    def write(self, out):
        """Write the pages and copies into the folder `out` (as if it were docs/)."""
        for rel, text in self.files.items():
            p = os.path.join(out, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
        for rel, src in self.copies.items():
            p = os.path.join(out, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            shutil.copyfile(src, p)


class _Gen:
    def __init__(self, root, renders, index, repo_url, directory_urls):
        self.root = root
        self.renders = renders
        self.index = index
        self.repo_url = repo_url
        self.directory_urls = directory_urls
        self.pages = Pages()
        self.entries = {}          # slug -> index blueprint entry
        for b in (index or {}).get('blueprints', []) or []:
            if isinstance(b, dict) and b.get('slug'):
                self.entries[b['slug']] = b

    # ---- index lookups

    def group_entry(self, slug, gid):
        b = self.entries.get(slug)
        if not b:
            return None
        for g in (b.get('renders') or []) + (b.get('modules') or []):
            if g.get('id') == gid and g.get('status') != 'skipped':
                return g
        return None

    def use(self, path):
        """Mark a file from the renders folder for copying; returns False when it is
        not there (so the page leaves it out rather than linking a missing file)."""
        if not path:
            return False
        src = os.path.join(self.renders, path)
        if not os.path.isfile(src):
            return False
        self.pages.copies[f'{DOCS_DIR}/{path}'] = src
        return True

    def href(self, page_dir_rel):
        """Link to another generated page folder, as raw-HTML href."""
        return page_dir_rel.rstrip('/') + ('/' if self.directory_urls else '/index.html')

    # ---- building blocks

    def hero(self, path, caption, page_dir):
        if not self.use(path):
            return []
        return ['<div class="mr-hero" markdown>', '',
                f'![{alt(caption)}]({rel_to(path, page_dir)})', '', '</div>', '']

    def gallery(self, images, page_dir, wide=False):
        imgs = [im for im in images or [] if self.use(im.get('path'))]
        if not imgs:
            return []
        cls = 'mr-gallery mr-gallery--wide' if wide else 'mr-gallery'
        out = [f'<div class="{cls}" markdown>', '']
        for im in imgs:
            cap = im.get('caption') or im.get('view') or im.get('file')
            out += ['<figure markdown>', '',
                    f'![{alt(cap)}]({rel_to(im["path"], page_dir)}){{ loading=lazy }}', '',
                    f'<figcaption>{esc(cap)}</figcaption>', '</figure>', '']
        out += ['</div>', '']
        return out

    def card(self, href, img, title, summary, chips=(), page_dir=''):
        if img and self.use(img):
            pic = f'<img src="{esc(rel_to(img, page_dir))}" alt="" loading="lazy" class="no-lightbox">'
        else:
            pic = '<span class="mr-card__placeholder">Not rendered yet</span>'
        chip = ''.join(f'<span class="mr-chip">{esc(c)}</span>' for c in chips)
        return [f'<a class="mr-card" href="{esc(href)}">', f'  {pic}',
                f'  <span class="mr-card__title">{esc(title)}</span>',
                f'  <span class="mr-card__summary">{esc(summary)}</span>',
                *([f'  <span class="mr-card__chips">{chip}</span>'] if chip else []),
                '</a>']

    def problems(self, entry, what):
        if not entry or entry.get('status') not in PROBLEM_STATUSES:
            return []
        out = [f'!!! warning "{esc(what)}: render {entry["status"]}"', '']
        for p in entry.get('problems') or ['(no details)']:
            out.append(f'    - `{p}`' if '`' not in p else f'    - {p}')
        return out + ['']

    def downloads(self, exports, page_dir):
        exps = [e for e in exports or [] if self.use(e.get('path'))]
        if not exps:
            return [], None
        out = ['| File | Kind | Size |', '|---|---|---|']
        viewer = None
        for e in exps:
            name = e.get('file') or e['path'].rsplit('/', 1)[-1]
            kind = export_kind(name, e.get('caption'))
            link = rel_to(e['path'], page_dir)
            dl = '' if name.endswith('.html') else '{ download }'
            out.append(f'| [`{name}`]({link}){dl} | {esc(kind)} | '
                       f'{size_text(e.get("bytes"))} |')
            if viewer is None and name.endswith('_viewer.html'):
                viewer = link
        return out + [''], viewer

    def viewer_block(self, link, title):
        return ['<div class="mr-viewer">',
                f'<iframe src="{esc(link)}" title="{esc(title)} 3D viewer" loading="lazy">'
                '</iframe>', '</div>', '',
                f'[Open the 3D viewer full screen]({link}){{ .md-button }}', '']

    def footer(self, entries):
        entries = [e for e in entries if e]
        if not entries:
            return []
        idx = self.index or {}
        commits, hashes = [], []
        for e in entries:
            c = (e.get('commit') or '')[:7] or 'unknown'
            if e.get('commit') and e.get('commit') == idx.get('commit') and idx.get('dirty'):
                c += ' + local changes'
            if c not in commits:
                commits.append(c)
            h = short_hash(e.get('blockrender_hash')) or 'unknown'
            if h not in hashes:
                hashes.append(h)
        cs = ', '.join(f'`{c}`' for c in commits)
        hs = ', '.join(f'`{h}`' for h in hashes)
        return ['---', '',
                f'<p class="mr-provenance" markdown>Rendered from commit {cs} · '
                f'blockrender {hs}</p>', '']

    def not_rendered(self, what):
        return [f'!!! note "Not rendered yet"', '',
                f'    This build of the site has no pictures of this {what}. '
                f'Run `{RENDER_CMD}`, then build the site again.', '']

    # ---- pages

    def blueprint_hero(self, b, entry):
        if entry and entry.get('hero'):
            return entry['hero']
        for g in b.renders + b.modules:
            ge = self.group_entry(b.slug, g.id)
            if ge and ge.get('hero'):
                return ge['hero']
        return None

    def index_page(self, bps):
        out = ['# Blueprints', '',
               'A **blueprint** is a complete design: full renders of the whole layout '
               'and one page per **module** (building), with its renders, variants and '
               'downloads. Every page here is generated from the blueprint\'s '
               '`blueprint.toml` and redrawn on every change.', '',
               f'[Add a blueprint]({HOWTO}) · [Blueprint manifest]'
               '(../tools/blueprint-manifest.md) · [Render CLI](../tools/render-cli.md)', '']
        if not bps:
            out += ['!!! note "No blueprints yet"', '',
                    '    No `scenes/*/blueprint.toml` manifests were found. '
                    f'See [Adding a blueprint]({HOWTO}).', '']
        else:
            out += ['<div class="mr-cards">']
            for b in bps:
                e = self.entries.get(b.slug)
                n = len(b.modules)
                chips = [f'{n} module' + ('' if n == 1 else 's')]
                out += self.card(self.href(b.slug), self.blueprint_hero(b, e), b.title,
                                 b.summary, chips)
            out += ['</div>', '']
            if self.index is None:
                out += ['!!! note "Not rendered yet"', '',
                        f'    This build has no renders. Run `{RENDER_CMD}`, then build '
                        'the site again.', '']
        self.pages.files[f'{DOCS_DIR}/index.md'] = '\n'.join(out).rstrip() + '\n'

    def overview_page(self, b):
        d = b.slug
        e = self.entries.get(b.slug)
        out = [f'# {b.title}', '', b.summary, '']
        hero = self.blueprint_hero(b, e)
        out += self.hero(hero, b.title, d)
        prose = read_prose(self.root, b.readme, self.repo_url)
        if prose:
            out += [prose, '']
        shown = []
        out += ['## Full renders' if len(b.renders) > 1 else '## Full render', '']
        for g in b.renders:
            ge = self.group_entry(b.slug, g.id)
            if len(b.renders) > 1:
                out += [f'### {g.title}', '']
            if g.summary:
                out += [g.summary, '']
            out += self.problems(ge, g.title)
            gal = self.gallery(ge.get('images') if ge else None, d, wide=True)
            out += gal or self.not_rendered('full render')
            shown.append(ge)
        if b.modules:
            out += ['## Modules', '', '<div class="mr-cards">']
            for g in b.modules:
                ge = self.group_entry(b.slug, g.id)
                chips = []
                if g.variants:
                    nv = len(g.variants)
                    chips.append(f'{nv} variant' + ('' if nv == 1 else 's'))
                if ge and any(x.get('file', '').endswith('_viewer.html')
                              for x in ge.get('exports') or []):
                    chips.append('3D viewer')
                out += self.card(self.href(g.id), ge.get('hero') if ge else None, g.title,
                                 g.summary, chips, page_dir=d)
                shown.append(ge)
            out += ['</div>', '']
        out += self.footer(shown)
        self.pages.files[f'{DOCS_DIR}/{d}/index.md'] = '\n'.join(out).rstrip() + '\n'

    def module_page(self, b, g):
        d = f'{b.slug}/{g.id}'
        ge = self.group_entry(b.slug, g.id)
        out = [f'# {g.title}', '', g.summary, '']
        out += self.problems(ge, g.title)
        if ge is None:
            out += self.not_rendered('module')
        else:
            out += self.hero(ge.get('hero'), g.title, d)
        prose = read_prose(self.root, g.readme, self.repo_url)
        if prose:
            out += [prose, '']
        if ge:
            gal = self.gallery(ge.get('images'), d)
            if gal:
                out += ['## Renders', ''] + gal
        variants = {v.get('id'): v for v in (ge or {}).get('variants') or []}
        if g.variants:
            out += ['## Variants', '']
            for v in g.variants:
                ve = variants.get(v.id)
                body = [v.summary, ''] if v.summary else []
                body += self.problems(ve, v.title)
                gal = self.gallery(ve.get('images') if ve else None, d)
                body += gal or self.not_rendered('variant')
                table, vviewer = self.downloads(ve.get('exports') if ve else None, d)
                if table:
                    body += ['**Downloads**', ''] + table
                if vviewer:
                    # Inside a content tab, so a bold label rather than a heading (a
                    # heading would land in the page's table of contents once per tab).
                    # The iframe is lazy: it loads when its tab is first shown.
                    body += ['**3D viewer (layer by layer)**', '']
                    body += self.viewer_block(vviewer, f'{g.title}, {v.title}')
                out += [f'=== "{v.title.replace(chr(34), chr(39))}"', '']
                out += [('    ' + line) if line else '' for line in body]
        viewer = None
        if ge:
            table, viewer = self.downloads(ge.get('exports'), d)
            if table:
                out += ['## Downloads', '',
                        'Build it in game with Litematica or a structure block; see '
                        '[Exports](../../../tools/exports.md).', ''] + table
        if viewer:
            out += ['## 3D viewer', ''] + self.viewer_block(viewer, g.title)
        out += self.footer([ge])
        self.pages.files[f'{DOCS_DIR}/{d}/index.md'] = '\n'.join(out).rstrip() + '\n'

    def summary(self, bps):
        lines = ['* [Blueprints](index.md)']
        for b in bps:
            lines.append(f'* {b.title}')
            lines.append(f'    * [Overview]({b.slug}/index.md)')
            for g in b.modules:
                lines.append(f'    * [{g.title}]({b.slug}/{g.id}/index.md)')
        self.pages.files[f'{DOCS_DIR}/SUMMARY.md'] = '\n'.join(lines) + '\n'


def generate(root=None, renders=None, repo_url=None, directory_urls=True):
    """Build every Blueprints page in memory. Returns a Pages. Raises
    blueprint.ManifestError on any invalid manifest (S11)."""
    root, renders = resolve_inputs(root, renders)
    bps = B.discover(root)
    gen = _Gen(root, renders, load_index(renders), repo_url, directory_urls)
    gen.index_page(bps)
    for b in bps:
        gen.overview_page(b)
        for g in b.modules:
            gen.module_page(b, g)
    gen.summary(bps)
    return gen.pages


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.tools site',
                                 description='Write the generated Blueprints pages into a '
                                             'folder (what mkdocs build generates).')
    ap.add_argument('--out', required=True, help='folder to write into (acts as docs/)')
    ap.add_argument('--root', help=f'folder that holds scenes/ (default: ${ROOT_ENV} or '
                                   'the repo root)')
    ap.add_argument('--renders', help=f'render CLI output folder (default: ${RENDERS_ENV} '
                                      f'or <root>/{DEFAULT_RENDERS})')
    ap.add_argument('--repo-url', help='repository URL for links in README prose')
    a = ap.parse_args(argv)
    try:
        pages = generate(a.root, a.renders, a.repo_url)
    except B.ManifestError as e:
        print(e, file=sys.stderr)
        return 2
    pages.write(a.out)
    print(f'wrote {len(pages.files)} page(s) and {len(pages.copies)} file(s) to {a.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
