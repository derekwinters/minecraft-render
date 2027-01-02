"""Generate the docs site's Styles and Cities pages from the manifests and the render index.

    python -m blockrender.tools site --out DIR [--root DIR] [--renders DIR]

`mkdocs build` runs docs/gen_pages.py (mkdocs-gen-files), which calls
`generate()` and writes its pages and file copies into the virtual docs folder.
The specification, with a requirement per behaviour, is docs/tools/site-pages.md.
Standard library only, but for the WebP conversion of the renders a page shows
(S14), which imports Pillow when it runs.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import tempfile
import tomllib
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field

from blockrender import style as B
from blockrender.tools import site_live

DOCS_DIR = 'styles'          # style pages (and the files they show) go under styles/
CITIES_DIR = 'cities'        # city pages (and the files they show) go under cities/
ROOT_ENV = 'BLOCKRENDER_SITE_ROOT'
RENDERS_ENV = 'BLOCKRENDER_RENDERS'
DEFAULT_RENDERS = 'site-renders'
RENDER_CMD = 'python -m blockrender.tools render --all'
HOWTO = '../tools/adding-a-style.md'
PROBLEM_STATUSES = ('failed', 'incomplete')

# (test on the file name, kind shown in the downloads table), first match wins
EXPORT_KINDS = [
    (lambda f: f.endswith('_viewer.html'), '3D viewer (opens in the browser)'),
    (lambda f: f.endswith('.litematic'), 'Litematica schematic'),
    (lambda f: f.endswith('.nbt'), 'Structure block (NBT)'),
    (lambda f: f.endswith('.mcstructure'), 'Bedrock structure (.mcstructure)'),
    (lambda f: f.endswith('.mcpack'), 'Bedrock behaviour pack (structures)'),
    (lambda f: f.endswith('.obj'), 'Wavefront OBJ model'),
    (lambda f: f.endswith('.mtl'), 'OBJ materials'),
    (lambda f: f.endswith('_placement.txt'), 'Placement notes'),
    (lambda f: f.endswith('_blocks.json'), 'Block list (JSON)'),
]
# The module page's sections, in their fixed order (docs/tools/module-page.md):
# (image kind, heading, the note shown when the module has no image of the kind)
KIND_SECTIONS = [
    ('view', 'Views', 'no exterior views or elevations of this module.'),
    ('plan', 'Plans', 'no floor plans of this module.'),
    ('section', 'Sections and cutaways', 'no sections or cutaways of this module.'),
    ('layer', 'Layer-by-layer build', 'no layer-by-layer build of this module.'),
]
# Every module page's H2 headings, in order (the sections after the image kinds);
# `python -m blockrender.tools site-check` holds every generated module page to it.
MODULE_HEADINGS = [h for _, h, _ in KIND_SECTIONS] + [
    'Variants', 'Downloads', '3D viewer', 'Mason source', 'Notes']
# A style or city page's H2 headings, each optional, in this order.
OVERVIEW_HEADINGS = ['Layouts', 'Whole-style render', 'Whole-style renders', 'Modules', 'Notes']
GAP = 'Not yet available'
# An empty Sections and cutaways section is a choice, not a gap: modules publish only
# their 3D views, front elevation and floor plans (docs/tools/module-page.md).
NOT_DRAWN = ('Not published: module pages show the 3D views, the front elevation and the '
             'floor plans; sections and cutaways are not drawn.')
IN_VARIANTS = 'See Variants'
LAYER_VIEWER = ('See 3D viewer: its layer slider builds the module one layer at a time; '
                'no layer-by-layer images yet.')
LAYER_VARIANTS = ('See Variants: each variant tab\'s 3D viewer builds it one layer at a '
                  'time; no layer-by-layer images yet.')
IN_TABS = {'view': 'the views are', 'plan': 'the plans are',
           'section': 'the sections and cutaways are', 'layer': 'the layer-by-layer build is'}
MASON_GAP = 'this module is not written in Mason yet.'
MASON_IN_VARIANTS = 'the Mason source is in the variant tabs.'
SOURCE_DIR = 'source'      # a module page's copies of its Mason files, under its folder
EDITOR_PAGE = 'mason/editor'   # the live Mason editor's page (docs/mason/editor.md), from the site root
EDITOR_TEXT = 'Open in the live editor'
# (file ending, the code block's language), first match wins
SOURCE_LANGS = [('.yaml', 'yaml'), ('.yml', 'yaml'), ('.toml', 'toml'), ('.mason', 'text')]
# S14: a render a page shows (hero, gallery, card) is published as lossless WebP,
# converted from the PNG in the renders folder while the site is built; the
# renders themselves stay PNG. Exports are copied as they are.
WEBP_FROM = ('.png',)
# lossless and exact: every pixel (and the colour under a transparent one) as in
# the PNG. method 1 at quality 80 measured about half the PNG's size at under a
# second for a typical render; a higher method or quality cost seconds for little.
WEBP_OPTIONS = {'lossless': True, 'exact': True, 'method': 1, 'quality': 80}
WEBP_MODES = {'RGB': 'RGB', 'RGBA': 'RGBA', 'L': 'RGB', 'LA': 'RGBA', '1': 'RGB',
              'P': None, 'PA': 'RGBA'}      # P: RGBA with transparency, else RGB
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
    """`path` (relative to the renders folder, i.e. to styles/) relative to the
    page folder `page_dir` (also relative to styles/)."""
    return os.path.relpath(path, page_dir or '.').replace(os.sep, '/')


def site_image(path):
    """The path the site shows the render `path` at: a PNG as .webp (S14), any
    other image as it is."""
    stem, ext = os.path.splitext(path)
    return stem + '.webp' if ext.lower() in WEBP_FROM else path


def to_webp(src, dest):
    """Write the image `src` as lossless WebP at `dest`, pixel for pixel; raises
    ValueError for an image WebP cannot hold exactly (16-bit, float, CMYK)."""
    from PIL import Image                   # only the conversion needs Pillow
    with Image.open(src) as im:
        mode = WEBP_MODES.get(im.mode, False)
        if mode is False:
            raise ValueError(f'{src}: a {im.mode} image has no lossless WebP form')
        if mode is None:
            mode = 'RGBA' if 'transparency' in im.info else 'RGB'
        im.load()
        out = im if im.mode == mode else im.convert(mode)
        tmp = f'{dest}.tmp{os.getpid()}'
        out.save(tmp, 'WEBP', **WEBP_OPTIONS)
    os.replace(tmp, dest)
    return dest


def _to_webp(pair):
    return to_webp(*pair)


def convert_images(pairs, jobs=None):
    """Convert each (source, destination) pair with to_webp, on `jobs` processes
    (default: every core). Returns the number converted."""
    pairs = list(pairs)
    for _, dest in pairs:
        os.makedirs(os.path.dirname(dest) or '.', exist_ok=True)
    jobs = max(1, min(jobs or os.cpu_count() or 1, len(pairs)))
    if jobs == 1:
        for p in pairs:
            _to_webp(p)
    else:
        with ProcessPoolExecutor(jobs) as ex:
            list(ex.map(_to_webp, pairs))
    return len(pairs)


def webp_cache_dir(renders):
    """A folder under the system temp folder that keeps the WebP copies of one
    renders folder between builds (mkdocs serve rebuilds the site on every
    edit), one subfolder per conversion setting and Pillow version."""
    import PIL
    key = hashlib.sha256(f'{os.path.abspath(renders)}\n{sorted(WEBP_OPTIONS.items())}'
                         f'\n{PIL.__version__}'.encode()).hexdigest()[:16]
    return os.path.join(tempfile.gettempdir(), 'blockrender-site-webp', key)


def image_kind(im):
    """An index image's kind: the one the render CLI recorded, else inferred from
    its file name (an index written before kinds existed)."""
    k = im.get('kind')
    if k in B.IMAGE_KINDS:
        return k
    return B.infer_kind(im.get('file') or im.get('path') or '')


def demote_headings(text, levels=1):
    """Every ATX heading `levels` deeper (outside fenced code), so prose placed under
    a page section keeps its outline below that section."""
    out, fence = [], None
    for line in text.splitlines():
        m = re.match(r'^\s{0,3}(`{3,}|~{3,})', line)
        if m:
            mark = m.group(1)[0]
            if fence is None:
                fence = mark
            elif fence == mark:
                fence = None
        elif fence is None and re.match(r'^#{1,5}\s', line):
            line = '#' * levels + line
        out.append(line)
    return '\n'.join(out)


def mason_sources(g):
    """(the module's own Mason files, {variant id: the variant's own}), paths relative
    to the root: a file a variant names in `mason` goes in its tab, not the module's."""
    claimed = {p for v in g.variants for p in v.mason}
    own = [p for p in g.mason_files if p not in claimed]
    return own, {v.id: list(v.mason) for v in g.variants}


def mason_titles(g):
    """[(Mason file, the name the live editor opens it as)] in page order: the
    module's own files (the first named as the module, the others with their
    file's stem), then each variant's (the module and variant titles)."""
    own, vmason = mason_sources(g)
    out = [(p, g.title if i == 0 else f'{g.title} ({os.path.basename(p).split(".")[0]})')
           for i, p in enumerate(own)]
    vtitles = {v.id: v.title for v in g.variants}
    return out + [(p, f'{g.title}, {vtitles[vid]}') for vid, ps in vmason.items() for p in ps]


def code_fence(text):
    """A backtick fence longer than any run of backticks in `text`, so the text
    can never close its own code block."""
    runs = re.findall(r'`+', text)
    return '`' * max(3, 1 + max((len(r) for r in runs), default=0))


def variant_of(root, rel):
    """The building a `.variant.toml` builds on (its `of`), relative to the root,
    or None."""
    if not rel.endswith('.variant.toml'):
        return None
    try:
        with open(os.path.join(root, rel), 'rb') as f:
            of = tomllib.load(f).get('of')
    except (OSError, tomllib.TOMLDecodeError):
        return None
    if not isinstance(of, str) or not of:
        return None
    return os.path.normpath(os.path.join(os.path.dirname(rel), of)).replace(os.sep, '/')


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
    images: dict = field(default_factory=dict)    # docs path (.webp) -> absolute source PNG

    def convert(self, cache, jobs=None):
        """Make the WebP of every shown render in the folder `cache`, in parallel,
        keeping each one already there that is as new as its PNG. Returns
        {docs path: path of its .webp}."""
        made, todo = {}, []
        for rel, src in self.images.items():
            dest = os.path.join(cache, rel)
            made[rel] = dest
            try:
                if os.stat(dest).st_mtime_ns == os.stat(src).st_mtime_ns:
                    continue
            except OSError:
                pass
            todo.append((src, dest))
        convert_images(todo, jobs)
        for src, dest in todo:
            st = os.stat(src)
            os.utime(dest, ns=(st.st_atime_ns, st.st_mtime_ns))   # marks it current
        return made

    def write(self, out, jobs=None):
        """Write the pages, copies and WebP images into the folder `out` (as if it
        were docs/)."""
        for rel, text in self.files.items():
            p = os.path.join(out, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
        for rel, src in self.copies.items():
            p = os.path.join(out, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            shutil.copyfile(src, p)
        convert_images(((src, os.path.join(out, rel)) for rel, src in self.images.items()),
                       jobs)


class _Gen:
    def __init__(self, root, renders, index, repo_url, directory_urls):
        self.root = root
        self.renders = renders
        self.index = index
        self.repo_url = repo_url
        self.directory_urls = directory_urls
        self.pages = Pages()
        self.base = DOCS_DIR       # the docs folder of the pages being written
        self.entries = {}          # slug -> index style entry
        for b in (index or {}).get('styles', []) or []:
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
        self.pages.copies[f'{self.base}/{path}'] = src
        return True

    def show(self, path):
        """Mark a render from the renders folder to be shown: its WebP (S14), or a
        copy of an image that is not a PNG. Returns the path the page links to
        (relative to the docs folder, like `path`), or None when the file is not
        there."""
        if not path:
            return None
        src = os.path.join(self.renders, path)
        if not os.path.isfile(src):
            return None
        shown = site_image(path)
        if shown == path:
            self.pages.copies[f'{self.base}/{path}'] = src
        else:
            self.pages.images[f'{self.base}/{shown}'] = src
        return shown

    def href(self, page_dir_rel):
        """Link to another generated page folder, as raw-HTML href."""
        return page_dir_rel.rstrip('/') + ('/' if self.directory_urls else '/index.html')

    # ---- building blocks

    def hero(self, path, caption, page_dir):
        shown = self.show(path)
        if not shown:
            return []
        return ['<div class="mr-hero" markdown>', '',
                f'![{alt(caption)}]({rel_to(shown, page_dir)})', '', '</div>', '']

    def gallery(self, images, page_dir, wide=False):
        """A grid of figures in plain HTML (one block, no blank lines), so it lays out
        the same at the top level and inside a variant tab."""
        imgs = [(im, shown) for im in images or [] if (shown := self.show(im.get('path')))]
        if not imgs:
            return []
        cls = 'mr-gallery mr-gallery--wide' if wide else 'mr-gallery'
        out = [f'<div class="{cls}">']
        for im, shown in imgs:
            cap = im.get('caption') or im.get('view') or im.get('file')
            out.append(f'<figure><img src="{esc(rel_to(shown, page_dir))}" '
                       f'alt="{esc(alt(cap))}" loading="lazy">'
                       f'<figcaption>{esc(cap)}</figcaption></figure>')
        out += ['</div>', '']
        return out

    @staticmethod
    def gap(text, in_variants=None):
        """The one-line note under a module page section that has no content: a gap,
        or, when only the variants have it, a pointer to their tabs."""
        if in_variants:
            return [f'<p class="mr-gap">{IN_VARIANTS}: {esc(in_variants)}</p>', '']
        return [f'<p class="mr-gap">{GAP}: {esc(text)}</p>', '']

    def by_kind(self, images):
        """{kind: [image]} in manifest order, only images that are there to copy."""
        groups = {k: [] for k in B.IMAGE_KINDS}
        for im in images or []:
            if im.get('path') and os.path.isfile(os.path.join(self.renders, im['path'])):
                groups[image_kind(im)].append(im)
        return groups

    def card(self, href, img, title, summary, chips=(), page_dir=''):
        shown = self.show(img)
        if shown:
            pic = f'<img src="{esc(rel_to(shown, page_dir))}" alt="" loading="lazy" class="no-lightbox">'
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

    def editor_link(self, rel, name, page_dir):
        """The live editor's address, from the page in `page_dir`, that opens the
        Mason building `rel` (relative to the root) as an unsaved design called
        `name`: a share link (site_live.share_code) holding the file's text and
        its path, so Mason looks in its folder for themes and the files it names.
        None for a file the editor can't open (Mason lines, a `.variant.toml`)."""
        if not rel.endswith(site_live.LINKABLE):
            return None
        try:
            with open(os.path.join(self.root, rel), encoding='utf-8') as f:
                text = f.read()
        except (OSError, UnicodeDecodeError):
            return None
        up = '../' * (len(f'{self.base}/{page_dir}'.strip('/').split('/')))
        page = EDITOR_PAGE + ('/' if self.directory_urls else '.html')
        return f'{up}{page}#design={site_live.share_code(name, text, rel.replace(os.sep, "/"))}'

    def editor_button(self, g, page_dir):
        """The button under a module page's summary that opens the module's first
        Mason building the editor can open (its own, else a variant's)."""
        for rel, name in mason_titles(g):
            link = self.editor_link(rel, name, page_dir)
            if link:
                return [f'<p class="mr-live"><a class="md-button" href="{esc(link)}">{EDITOR_TEXT}</a></p>', '']
        return []

    def source_block(self, rel, page_dir, title_as=None):
        """One Mason building file shown whole: a code block titled with its path
        (scrolls when long), a link to download it, one to open it in the live
        editor (as a design called `title_as`, when the editor can open it) and, with
        a repository URL, one to it there. The file is copied next to the page
        (`source/<name>`)."""
        src = os.path.join(self.root, rel)
        try:
            with open(src, encoding='utf-8') as f:
                text = f.read()
        except (OSError, UnicodeDecodeError):
            return []
        name = os.path.basename(rel)
        self.pages.copies[f'{self.base}/{page_dir}/{SOURCE_DIR}/{name}'] = src
        # pymdownx.snippets reads `--8<--` lines even inside code blocks; `;` escapes them
        text = re.sub(r'^(\s*)(-{1,}8<-{1,})', r'\1;\2', text.rstrip(), flags=re.M)
        lang = next((lg for end, lg in SOURCE_LANGS if name.endswith(end)), 'text')
        fence = code_fence(text)
        out = []
        of = variant_of(self.root, rel)
        if of:
            out += [f'A variant of `{of}`: that building with the changes below.', '']
        title = rel.replace('"', "'")
        out += [f'{fence} {{ .{lang} .mr-source title="{title}" }}', *text.splitlines(),
                fence, '']
        links = [f'[Download `{name}`]({SOURCE_DIR}/{name}){{ download }}']
        live = self.editor_link(rel, title_as or name, page_dir)
        if live:
            links.append(f'<a class="mr-live-link" href="{esc(live)}">{EDITOR_TEXT}</a>')
        if self.repo_url:
            links.append(f'[See it in the repository]'
                         f'({self.repo_url.rstrip("/")}/blob/main/{rel})')
        return out + [' · '.join(links), '']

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

    def style_hero(self, b, entry):
        if entry and entry.get('hero'):
            return entry['hero']
        for g in b.renders + b.modules:
            ge = self.group_entry(b.slug, g.id)
            if ge and ge.get('hero'):
                return ge['hero']
        return None

    def index_page(self, bps, cities=()):
        self.base = DOCS_DIR
        out = ['# Styles', '',
               'A **style** is one look and palette, such as the greymantle stone '
               'castle. Each style page holds every **module** built in it (each '
               'building or structure, with its renders, variants and downloads) and '
               'any whole-style renders, such as a layout of several modules. Every '
               'page here is generated from the style\'s `style.toml` and redrawn on '
               'every change. A **city** is one specific build made in a style, with '
               'its own layouts; see [Cities](../cities/index.md).', '',
               f'[Add a style]({HOWTO}) · [Style manifest]'
               '(../tools/style-manifest.md) · [Render CLI](../tools/render-cli.md)', '']
        if not bps:
            out += ['!!! note "No styles yet"', '',
                    '    No `scenes/*/style.toml` manifests were found. '
                    f'See [Adding a style]({HOWTO}).', '']
        else:
            out += ['<div class="mr-cards">']
            for b in bps:
                e = self.entries.get(b.slug)
                n = len(b.modules)
                chips = [f'{n} module' + ('' if n == 1 else 's')] if n or not b.renders \
                    else [f'{len(b.renders)} whole-style render'
                          + ('' if len(b.renders) == 1 else 's')]
                nc = len([c for c in cities if c.style == b.slug])
                if nc:
                    chips.append(f'{nc} ' + ('city' if nc == 1 else 'cities'))
                out += self.card(self.href(b.slug), self.style_hero(b, e), b.title,
                                 b.summary, chips)
            out += ['</div>', '']
            if self.index is None:
                out += ['!!! note "Not rendered yet"', '',
                        f'    This build has no renders. Run `{RENDER_CMD}`, then build '
                        'the site again.', '']
        self.pages.files[f'{DOCS_DIR}/index.md'] = '\n'.join(out).rstrip() + '\n'

    def overview_page(self, b, by_slug=None, built=()):
        """A style's page (`built`: the cities built in it) or a city's page (it links
        to the style it is built in, from `by_slug`)."""
        self.base = CITIES_DIR if b.is_city else DOCS_DIR
        d = b.slug
        e = self.entries.get(b.slug)
        out = [f'# {b.title}', '', b.summary, '']
        if b.is_city:
            st = (by_slug or {}).get(b.style)
            name = st.title if st else b.style
            out += [f'<p class="mr-built-in" markdown>A city built in the '
                    f'[{name}](../../{DOCS_DIR}/{b.style}/index.md) style.</p>', '']
        elif built:
            links = ', '.join(f'[{c.title}](../../{CITIES_DIR}/{c.slug}/index.md)'
                              for c in built)
            out += [f'<p class="mr-built-in" markdown>Built in this style: {links}</p>', '']
        hero = self.style_hero(b, e)
        out += self.hero(hero, b.title, d)
        shown = []
        if b.renders and b.is_city:
            out += ['## Layouts', '']
        elif b.renders:
            out += ['## Whole-style renders' if len(b.renders) > 1
                    else '## Whole-style render', '']
        for g in b.renders:
            ge = self.group_entry(b.slug, g.id)
            if len(b.renders) > 1:
                out += [f'### {g.title}', '']
            if g.summary:
                out += [g.summary, '']
            out += self.problems(ge, g.title)
            gal = self.gallery(ge.get('images') if ge else None, d, wide=True)
            out += gal or self.not_rendered('city layout' if b.is_city
                                            else 'whole-style render')
            shown.append(ge)
        if b.modules:
            out += ['## Modules', '', '<div class="mr-cards">']
            for g in alphabetical(b.modules):      # in the same order as the nav (S4)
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
        prose = read_prose(self.root, b.readme, self.repo_url)
        if prose:
            # as on a module page: the hand-written prose last, its headings under Notes
            out += ['## Notes', '', demote_headings(prose), '']
        out += self.footer(shown)
        self.pages.files[f'{self.base}/{d}/index.md'] = '\n'.join(out).rstrip() + '\n'

    def module_page(self, b, g):
        """Every module page has the same sections in the same order; a section with
        nothing to show keeps its heading and says so (docs/tools/module-page.md)."""
        self.base = CITIES_DIR if b.is_city else DOCS_DIR
        d = f'{b.slug}/{g.id}'
        ge = self.group_entry(b.slug, g.id)
        out = [f'# {g.title}', '', g.summary, '']
        out += self.problems(ge, g.title)
        out += self.editor_button(g, d)
        if ge is None:
            out += self.not_rendered('module')
        else:
            out += self.hero(ge.get('hero'), g.title, d)
        kinds = self.by_kind(ge.get('images') if ge else None)
        variants = {v.get('id'): v for v in (ge or {}).get('variants') or []}
        ventries = [variants[v.id] for v in g.variants if v.id in variants]
        vkinds = {k for ve in ventries for k, ims in self.by_kind(ve.get('images')).items()
                  if ims}
        vexports = [e for ve in ventries for e in ve.get('exports') or []
                    if self.use(e.get('path'))]
        table, viewer = self.downloads(ge.get('exports') if ge else None, d)
        vviewer = any(e['path'].endswith('_viewer.html') for e in vexports)
        for kind, heading, missing in KIND_SECTIONS:
            out += [f'## {heading}', '']
            gal = self.gallery(kinds[kind], d)
            if gal:
                out += gal
            elif kind in vkinds:
                out += self.gap(missing, f'{IN_TABS[kind]} in the variant tabs.')
            elif kind == 'section':
                out += [f'<p class="mr-gap">{NOT_DRAWN}</p>', '']
            elif kind == 'layer' and (viewer or vviewer):
                # every 3D viewer has a layer slider: the layer-by-layer build
                out += [f'<p class="mr-gap">{LAYER_VIEWER if viewer else LAYER_VARIANTS}</p>',
                        '']
            else:
                out += self.gap(missing)
        out += ['## Variants', '']
        if not g.variants:
            out += ['<p class="mr-gap">None: this module has no variants.</p>', '']
        for v in g.variants:
            body = self.variant_body(g, v, variants.get(v.id), d,
                                     mason_sources(g)[1].get(v.id))
            out += [f'=== "{v.title.replace(chr(34), chr(39))}"', '']
            out += [('    ' + line) if line else '' for line in body]
        out += ['## Downloads', '']
        if table:
            out += ['Build it in game with Litematica or a structure block; see '
                    '[Exports](../../../tools/exports.md).', ''] + table
        else:
            out += self.gap('no 3D files (Litematica, structure block) for this module.',
                            vexports and 'the 3D files are in the variant tabs.')
        out += ['## 3D viewer', '']
        out += self.viewer_block(viewer, g.title) if viewer else self.gap(
            'no 3D viewer for this module.',
            vviewer and 'each variant tab has its own 3D viewer.')
        out += ['## Mason source', '']
        own, vmason = mason_sources(g)
        titles = dict(mason_titles(g))
        blocks = [line for p in own for line in self.source_block(p, d, titles[p])]
        out += blocks or self.gap(MASON_GAP, any(vmason.values()) and MASON_IN_VARIANTS)
        out += ['## Notes', '']
        prose = read_prose(self.root, g.readme, self.repo_url)
        out += [demote_headings(prose), ''] if prose else self.gap(
            'no design notes for this module.')
        out += self.footer([ge])
        self.pages.files[f'{self.base}/{d}/index.md'] = '\n'.join(out).rstrip() + '\n'

    def variant_body(self, g, v, ve, page_dir, mason=()):
        """A variant tab: summary, then the module page's image sections that the
        variant has (in the same order, as labels), then its downloads, its 3D
        viewer and its own Mason files."""
        body = [v.summary, ''] if v.summary else []
        body += self.problems(ve, v.title)
        kinds = self.by_kind(ve.get('images') if ve else None)
        shown = False
        for kind, heading, _ in KIND_SECTIONS:
            gal = self.gallery(kinds[kind], page_dir)
            if gal:
                body += [f'**{heading}**', ''] + gal
                shown = True
        if not shown:
            body += self.not_rendered('variant')
        table, vviewer = self.downloads(ve.get('exports') if ve else None, page_dir)
        if table:
            body += ['**Downloads**', ''] + table
        if vviewer:
            # Inside a content tab, so a bold label rather than a heading (a
            # heading would land in the page's table of contents once per tab).
            # The iframe is lazy: it loads when its tab is first shown.
            body += ['**3D viewer (layer by layer)**', '']
            body += self.viewer_block(vviewer, f'{g.title}, {v.title}')
        titles = dict(mason_titles(g))
        blocks = [line for p in mason or () for line in self.source_block(p, page_dir, titles.get(p))]
        if blocks:
            body += ['**Mason source**', ''] + blocks
        return body

    def cities_page(self, cities, by_slug):
        """cities/index.md: a card per city, each naming the style it is built in."""
        self.base = CITIES_DIR
        out = ['# Cities', '',
               'A **city** is one specific build made in a style, such as a walled '
               'town built from one style\'s modules. A city page holds the city\'s own '
               'layouts (its wards, site plans and proposals); the buildings it is made '
               'of are the modules of its style, on the style\'s page. Every page here '
               'is generated from the city\'s `style.toml` (`kind = "city"`).', '',
               '[Styles](../styles/index.md) · [Style manifest]'
               '(../tools/style-manifest.md)', '']
        if not cities:
            out += ['!!! note "No cities yet"', '',
                    '    No manifest declares `kind = "city"`. '
                    'See [Style manifest](../tools/style-manifest.md).', '']
        else:
            out += ['<div class="mr-cards">']
            for c in cities:
                st = by_slug.get(c.style)
                n = len(c.renders) + len(c.modules)
                chips = [f'built in {st.title if st else c.style}',
                         f'{n} layout' + ('' if n == 1 else 's')]
                out += self.card(self.href(c.slug), self.style_hero(c, self.entries.get(c.slug)),
                                 c.title, c.summary, chips)
            out += ['</div>', '']
        self.pages.files[f'{CITIES_DIR}/index.md'] = '\n'.join(out).rstrip() + '\n'

    def summary(self, bps, base=DOCS_DIR, title='Styles'):
        lines = [f'* [{title}](index.md)']
        for b in bps:
            # A section whose index page is the style (or city) page
            # (navigation.indexes): Styles > <style> > its modules.
            lines.append(f'* [{b.title}]({b.slug}/index.md)')
            for g in alphabetical(b.modules):
                lines.append(f'    * [{g.title}]({b.slug}/{g.id}/index.md)')
        self.pages.files[f'{base}/SUMMARY.md'] = '\n'.join(lines) + '\n'


def title_key(title):
    """Sort key for a display title: case- and accent-insensitive, so "Järngård"
    sorts as "jarngard" and "stone hut" beside "Stone hall"; numbers compare as
    numbers, so "Mason step 2" comes before "Mason step 10"."""
    plain = ''.join(c for c in unicodedata.normalize('NFKD', title)
                    if not unicodedata.combining(c)).casefold()
    # text and digit runs alternate, text first, so like compares with like
    return tuple(int(p) if i % 2 else p for i, p in enumerate(re.split(r'(\d+)', plain)))


def alphabetical(modules):
    """Modules sorted by title (title_key), ties by id: the order of the nav and of
    a style or city page's module cards (S4, S5). The manifest order is kept
    everywhere else (rendering, the render index, the fallback hero)."""
    return sorted(modules, key=lambda g: (title_key(g.title), g.id))


def generate(root=None, renders=None, repo_url=None, directory_urls=True):
    """Build every Styles and Cities page in memory. Returns a Pages. Raises
    style.ManifestError on any invalid manifest (S11)."""
    root, renders = resolve_inputs(root, renders)
    found = B.discover(root)
    bps, cities = B.styles_only(found), B.cities(found)
    by_slug = {b.slug: b for b in found}
    gen = _Gen(root, renders, load_index(renders), repo_url, directory_urls)
    gen.index_page(bps, cities)
    for b in bps:
        gen.overview_page(b, by_slug, B.cities(found, b.slug))
        for g in b.modules:
            gen.module_page(b, g)
    gen.summary(bps)
    gen.cities_page(cities, by_slug)
    for c in cities:
        gen.overview_page(c, by_slug)
        for g in c.modules:
            gen.module_page(c, g)
    gen.summary(cities, CITIES_DIR, 'Cities')
    return gen.pages


# --------------------------------------------------------------------------- redirects

# Pages that moved, so old links and bookmarks still land: old page folder ->
# new page folder, both relative to the site root. The top-level design unit
# was a "blueprint" (pages under blueprints/); it is a style now (styles/), and
# the standalone greymantle and dwarven blueprints became modules of those two
# styles (a blueprint's own modules, such as a bridge's short and long span,
# all land on the one module page that holds them now). A removed module's page
# lands on the module that replaced it: the ward stone bridge (and its old
# ward-bridge blueprint pages) on the stone arch bridge. docs/hooks.py writes a
# stub page at each old address after the build (S12).
REDIRECTS = {
    'blueprints': 'styles',
    'blueprints/examples': 'styles/examples',
    'blueprints/modular-castle': 'styles/greymantle',
    **{f'blueprints/modular-castle/{m}': f'styles/greymantle/{m}' for m in (
        'animal-pens', 'armory', 'cottage', 'curtain', 'enchanting-tower',
        'food-farm', 'gate-court', 'gatehouse', 'kitchen', 'lava-house',
        'logging-hut', 'stable', 'stonemason', 'tall-tower-house')},
    'blueprints/cliff-dock': 'styles/greymantle/cliff-dock',
    'blueprints/cliff-dock/dock-and-boathouse': 'styles/greymantle/cliff-dock',
    'blueprints/ward-keep': 'styles/greymantle/ward-keep',
    'blueprints/ward-keep/keep-tower': 'styles/greymantle/ward-keep',
    **{f'blueprints/{old}{span}': f'styles/{new}' for old, new in (
        ('ward-bridge', 'greymantle/stone-arch-bridge'),
        ('stone-arch-bridge', 'greymantle/stone-arch-bridge'),
        ('timber-bridge', 'greymantle/timber-bridge'),
        ('dwarven-bridge', 'dwarven/dwarven-bridge'))
       for span in ('', '/short-span', '/long-span')},
    'styles/greymantle/ward-stone-bridge': 'styles/greymantle/stone-arch-bridge',
    # the viking style, renamed Frosthaven
    'styles/viking': 'styles/frosthaven',
    **{f'styles/viking/{m}': f'styles/frosthaven/{m}'
       for m in ('dwelling', 'jetty', 'longhouse', 'palisade', 'smithy')},
    'tools/adding-a-blueprint': 'tools/adding-a-style',
    'tools/blueprint-manifest': 'tools/style-manifest',
}


def redirect_href(old, new, directory_urls=True):
    """The link from the stub page at `old` to the page at `new` (relative, so the
    site works under any base path)."""
    rel = os.path.relpath(new, old).replace(os.sep, '/')
    return rel + ('/' if directory_urls else '/index.html')


def redirect_html(old, new, site_url=None, directory_urls=True):
    """A stub page for the old folder `old`: a meta refresh, a script that keeps the
    #anchor, a canonical link to the new page and a plain link for the reader."""
    href = redirect_href(old, new, directory_urls)
    canon = (site_url.rstrip('/') + '/' + new + '/') if site_url else href
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<title>Moved</title>\n<link rel="canonical" href="{esc(canon)}">\n'
            '<meta name="robots" content="noindex">\n'
            f'<meta http-equiv="refresh" content="0; url={esc(href)}">\n'
            f'<script>location.replace({json.dumps(href)} + location.hash);</script>\n'
            '</head>\n<body>\n'
            f'<p>This page moved to <a href="{esc(href)}">{esc(new)}/</a>.</p>\n'
            '</body>\n</html>\n')


def redirect_files(site_url=None, directory_urls=True, redirects=None):
    """{site path of the old page's index.html: stub HTML} for every redirect."""
    return {f'{old}/index.html': redirect_html(old, new, site_url, directory_urls)
            for old, new in (REDIRECTS if redirects is None else redirects).items()}


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.tools site',
                                 description='Write the generated Styles and Cities pages '
                                             'into a folder (what mkdocs build generates).')
    ap.add_argument('--out', required=True, help='folder to write into (acts as docs/)')
    ap.add_argument('--root', help=f'folder that holds scenes/ (default: ${ROOT_ENV} or '
                                   'the repo root)')
    ap.add_argument('--renders', help=f'render CLI output folder (default: ${RENDERS_ENV} '
                                      f'or <root>/{DEFAULT_RENDERS})')
    ap.add_argument('--repo-url', help='repository URL for links in README prose')
    ap.add_argument('--jobs', type=int, help='processes converting renders to WebP '
                                             '(default: CPU count)')
    a = ap.parse_args(argv)
    try:
        pages = generate(a.root, a.renders, a.repo_url)
    except B.ManifestError as e:
        print(e, file=sys.stderr)
        return 2
    pages.write(a.out, a.jobs)
    print(f'wrote {len(pages.files)} page(s), {len(pages.copies)} file(s) and '
          f'{len(pages.images)} WebP image(s) to {a.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
