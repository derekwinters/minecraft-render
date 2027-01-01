"""Check that the docs site shows every build the same way.

    python -m blockrender.tools site-check [--root DIR] [--docs DIR]

Needs no renders: it reads the manifests, generates the Styles and Cities pages
in memory (as `mkdocs build` would, with no render index) and reads the
hand-written pages under docs/. Exit status 0 when everything is consistent, 1
with one line per problem otherwise. Specification: docs/tools/site-pages.md,
"Consistency check" (C1 to C6).

- C1. Every module page has the module page sections, in order
  (docs/tools/module-page.md).
- C2. Every style and city page has only its own sections, in order.
- C3. A building is a module: a `[[render]]` group whose scenes are all Mason
  building files presents one building, so it must be a `[[module]]` (and get
  the module page). No exceptions: the site shows each building once, as it is
  now, so a side-by-side "X in Mason" comparison group can't come back.
- C4. Every Mason building file a manifest uses (a `scene` or a `mason` key) is
  shown on a module page, under *Mason source*. A Mason file no manifest uses
  (a partial Mason form of a module still built in Python, kept for the Mason
  work) is not on the site, so it is not checked.
- C5. A hand-written page shows renders only when it is in RENDER_PAGES, and each
  render it shows is one its group declares, inside a link to that group's page
  (its module page; for a `[[render]]` group, its style or city page). It links
  the WebP the site shows (S14): `<file>.webp` for the render `out/<file>.png`.
- C6. Every module has a Mason building the live editor can open (a
  `.mason.yaml` among its own or its variants' Mason files), so its page has an
  "Open in the live editor" link. Checked in every style and city, the
  EXCLUDED_STYLES ones too. The only exceptions are the modules in PYTHON_ONLY,
  still built in Python alone; that list may only shrink, and an entry that now
  has a Mason building, or whose module is gone, is a problem too.
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import sys

from blockrender import style as B
from blockrender.tools import site as S
from blockrender.tools import site_live

# Styles the check skips, each with why. Nothing else is skipped.
EXCLUDED_STYLES = {
    # The dwarven style may be redone (stated by the user): no hand work on it or
    # its pages for now, so the check leaves it alone until it is.
    'dwarven': 'may be redone; left out of the consistency check for now',
}

# C6: the modules still built in Python alone, '<style or city slug>/<module id>',
# the only modules allowed no live-editor link. DO NOT ADD ENTRIES: every new
# module is written in Mason (a .mason.yaml). This list may only shrink: when one
# of these gets its Mason building, remove it here (the check fails until you do).
PYTHON_ONLY = frozenset({
    'dwarven/dwarven-bridge',
    'highneedle/chapel',
    'highneedle/house',
    'highneedle/palette-study',
    'highneedle/shop',
    'highneedle/turret',
    'palespire/homes-street',
    'palespire/mill',
    'palespire/quarry',
    'palespire/workshop-street',
})
PYTHON_ONLY_AT = 'blockrender/tools/site_check.py PYTHON_ONLY'

# Hand-written pages (relative to docs/) that may show renders; each render must
# link to its group's page (C5).
RENDER_PAGES = {
    'mason/examples.md',          # a card per greymantle Mason building
    'mason/getting-started.md',   # ladder steps that show a feature
    'mason/index.md',             # one ladder step as the first picture
}

GENERATED = (S.DOCS_DIR, S.CITIES_DIR)
FENCE_RE = re.compile(r'^\s*(`{3,}|~{3,})')
H2_RE = re.compile(r'^## (.+?)\s*$')
INLINE_CODE_RE = re.compile(r'(`+)(?:(?!\1).)+?\1')
# [![alt](../styles/<style>/<group>/[<variant>/]<file>.webp){...}](link)  or a bare image
# (any image file name: a .png is matched too, to say the site has it as .webp)
IMAGE_RE = re.compile(r'(\[)?!\[[^\]]*\]\(((?:\.\./)+)(styles|cities)/([a-z0-9-]+)/'
                      r'([a-z0-9-]+)/(?:([a-z0-9-]+)/)?([^)/\s]+\.(?:png|webp|jpe?g|gif))\)'
                      r'(\{[^}]*\})?'
                      r'(?:\]\(([^)\s]+)\))?')


def prose_lines(text):
    """The lines of Markdown text outside fenced code blocks (indented fences too)."""
    fence = None
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if fence is None:
            if m:
                fence = m.group(1)
                continue
            yield line
        elif m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                and not line.strip()[len(m.group(1)):].strip():
            fence = None


def headings(text):
    """The H2 headings of a page, outside code."""
    return [m.group(1) for line in prose_lines(text) if (m := H2_RE.match(line))]


def in_order(found, allowed):
    """True when `found` is a subsequence of `allowed`."""
    it = iter(allowed)
    return all(h in it for h in found)


def check(root=None, docs=None, python_only=None):
    """Every problem, as (where, message), sorted. `python_only` is C6's exception
    list (default: PYTHON_ONLY for this repository's root, none for another root)."""
    root = os.path.abspath(root or B.REPO_ROOT)
    if python_only is None:
        python_only = PYTHON_ONLY if root == os.path.abspath(B.REPO_ROOT) else frozenset()
    docs = os.path.abspath(docs or os.path.join(root, 'docs'))
    problems = []
    found = B.discover(root)
    kept = [b for b in found if b.slug not in EXCLUDED_STYLES]
    pages = S.generate(root, os.path.join(root, '.no-renders'))

    for b in kept:
        base = S.CITIES_DIR if b.is_city else S.DOCS_DIR
        over = f'{base}/{b.slug}/index.md'
        hs = headings(pages.files.get(over, ''))
        if not in_order(hs, S.OVERVIEW_HEADINGS):                          # C2
            problems.append((over, f'sections {hs} are not the {b.kind} page\'s, in order '
                                   f'(any of {S.OVERVIEW_HEADINGS})'))
        for g in b.modules:                                                  # C1
            page = f'{base}/{b.slug}/{g.id}/index.md'
            hs = headings(pages.files.get(page, ''))
            if hs != S.MODULE_HEADINGS:
                problems.append((page, f'sections {hs} are not the module page\'s '
                                       f'{S.MODULE_HEADINGS}'))
        shown = set()
        for g in b.modules:
            own, vm = S.mason_sources(g)
            shown.update(own, *vm.values())
        for g in b.groups:
            files = [s.path for s in g.scenes if s.path.endswith(B.MASON_ENDINGS)]
            files += list(g.mason) + [p for v in g.variants for p in v.mason]
            where = f'{b.path}: {g.kind} {g.id}'
            if g.kind == 'render' and g.scenes and len(files) == len(g.scenes):   # C3
                problems.append((where, 'shows one Mason building as a whole-style render: '
                                        'make it a [[module]] so it gets the module page'))
            for f in files:                                                  # C4
                if f not in shown and not (g.kind == 'render' and len(files) == len(g.scenes)):
                    problems.append((where, f'{f} builds it but no module page shows it '
                                            '(list it in the module\'s scene or mason)'))

    problems += editor_link_problems(found, python_only)

    by_slug = {b.slug: b for b in found}
    for d, dirs, files in os.walk(docs):                                    # C5
        rel_d = os.path.relpath(d, docs).replace(os.sep, '/')
        if rel_d == '.':
            dirs[:] = [x for x in dirs if x not in GENERATED]
        for name in sorted(files):
            if not name.endswith('.md'):
                continue
            rel = (name if rel_d == '.' else f'{rel_d}/{name}')
            with open(os.path.join(d, name), encoding='utf-8') as fh:
                text = fh.read()
            for line in prose_lines(text):
                for m in IMAGE_RE.finditer(INLINE_CODE_RE.sub('', line)):
                    problems += _image_problems(rel, m, by_slug)
    return sorted(set(problems))


def editable(g):
    """True when the module has a Mason building the live editor opens (C6)."""
    return any(p.endswith(site_live.LINKABLE) for p, _ in S.mason_titles(g))


def editor_link_problems(found, python_only):
    """C6 over every style and city in `found`: [(where, message)]."""
    problems, modules = [], {}
    for b in found:
        for g in b.modules:
            key = f'{b.slug}/{g.id}'
            modules[key] = g
            if not editable(g) and key not in python_only:
                problems.append((f'{b.path}: module {g.id}',
                                 'has no Mason building the live editor can open, so its page has no '
                                 '"Open in the live editor" link: write the module in Mason (a '
                                 '.mason.yaml in its scene or mason key; docs/tools/mason.md). '
                                 f'Do not add it to {PYTHON_ONLY_AT}: that list only shrinks'))
    for key in sorted(python_only):
        if key not in modules:
            problems.append((PYTHON_ONLY_AT, f'{key}: no such module any more; remove it from the list'))
        elif editable(modules[key]):
            problems.append((PYTHON_ONLY_AT, f'{key}: has a Mason building the live editor opens now; '
                                             'remove it from the list'))
    return problems


def _image_problems(rel, m, by_slug):
    linked, up, section, slug, gid, vid, name, _, link = m.groups()
    shown = f'{section}/{slug}/{gid}/' + (f'{vid}/' if vid else '') + name
    if rel not in RENDER_PAGES:
        return [(f'docs/{rel}', f'shows the render {shown}, but only the pages in '
                                'RENDER_PAGES may (blockrender/tools/site_check.py)')]
    if S.site_image(name) != name:
        return [(f'docs/{rel}', f'{shown}: the site shows this render as WebP; link '
                                f'{S.site_image(name)}')]
    if slug in EXCLUDED_STYLES:
        return []
    b = by_slug.get(slug)
    g = b.group(gid) if b else None
    if g is None:
        return [(f'docs/{rel}', f'{shown}: no render or module {gid!r} in style {slug!r}')]
    outs = g.outputs if vid is None else next((v.outputs for v in g.variants if v.id == vid), [])
    # the render a shown name comes from: <file>.webp is out/<file>.png (S14)
    names = [name] + ([name[:-len('.webp')] + ext for ext in S.WEBP_FROM]
                      if name.endswith('.webp') else [])
    if not any(fnmatch.fnmatchcase(n, o.glob.rsplit('/', 1)[-1]) for o in outs for n in names):
        return [(f'docs/{rel}', f'{shown}: not an output of {g.kind} {gid!r}')]
    page = (f'{up}{section}/{slug}/{gid}/index.md' if g.kind == 'module'
            else f'{up}{section}/{slug}/index.md')
    if not linked or link != page:
        return [(f'docs/{rel}', f'{shown}: must be a link to its page, '
                                f'[![...]({shown}){{ ... }}]({page})')]
    return []


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.tools site-check',
                                 description='Check that the docs site shows every build '
                                             'the same way (docs/tools/site-pages.md).')
    ap.add_argument('--root', help='folder that holds scenes/ (default: the repo root)')
    ap.add_argument('--docs', help='the hand-written pages (default: <root>/docs)')
    a = ap.parse_args(argv)
    try:
        problems = check(a.root, a.docs)
    except B.ManifestError as e:
        print(e, file=sys.stderr)
        return 1
    for where, msg in problems:
        print(f'{where}: {msg}')
    if problems:
        print(f'{len(problems)} problem(s); skipped: '
              + ', '.join(f'{k} ({v})' for k, v in EXCLUDED_STYLES.items()), file=sys.stderr)
        return 1
    print('ok: every module page has its sections in order, every building is a module, '
          'every Mason file is shown, hand-written renders link to their pages, every module '
          f'opens in the live editor ({len(PYTHON_ONLY)} Python-only exceptions) (skipped: '
          + ', '.join(EXCLUDED_STYLES) + ')')
    return 0


if __name__ == '__main__':
    sys.exit(main())
