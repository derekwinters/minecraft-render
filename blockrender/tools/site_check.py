"""Check that the docs site shows every build the same way.

    python -m blockrender.tools site-check [--root DIR] [--docs DIR]

Needs no renders: it reads the manifests, generates the Styles and Cities pages
in memory (as `mkdocs build` would, with no render index) and reads the
hand-written pages under docs/. Exit status 0 when everything is consistent, 1
with one line per problem otherwise. Specification: docs/tools/site-pages.md,
"Consistency check" (C1 to C5).

- C1. Every module page has the module page sections, in order
  (docs/tools/module-page.md).
- C2. Every style and city page has only its own sections, in order.
- C3. A building is a module: a `[[render]]` group whose scenes are all Mason
  building files presents one building, so it must be a `[[module]]` (and get
  the module page), unless it is listed in COMPARISONS.
- C4. Every Mason building file a manifest uses (a `scene` or a `mason` key) is
  shown on a module page, under *Mason source*, unless it belongs to a group in
  COMPARISONS.
- C5. A hand-written page shows renders only when it is in RENDER_PAGES, and each
  render it shows is one its group declares, inside a link to that group's page
  (its module page; for a `[[render]]` group, its style or city page).
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import sys

from blockrender import style as B
from blockrender.tools import site as S

# Styles the check skips, each with why. Nothing else is skipped.
EXCLUDED_STYLES = {
    # The dwarven style may be redone (stated by the user): no hand work on it or
    # its pages for now, so the check leaves it alone until it is.
    'dwarven': 'may be redone; left out of the consistency check for now',
}

# Whole-style render groups allowed to show one Mason building outside a module
# page: the side-by-side comparisons of a module still built in Python with its
# partial Mason form so far. Kept until it is decided whether the site keeps
# them (it shows only current designs); remove an entry when its group goes or
# its module switches to Mason.
COMPARISONS = {
    ('greymantle', g) for g in (
        'stonemason-mason', 'logging-hut-mason', 'tall-tower-house-mason',
        'enchanting-tower-mason', 'keep-mason', 'mini-gate-mason',
        'stone-arch-bridge-mason', 'animal-pens-mason', 'path-mason',
        'gate-court-mason', 'cliff-dock-mason')
}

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
# [![alt](../styles/<style>/<group>/[<variant>/]<file>.png){...}](link)  or a bare image
IMAGE_RE = re.compile(r'(\[)?!\[[^\]]*\]\(((?:\.\./)+)(styles|cities)/([a-z0-9-]+)/'
                      r'([a-z0-9-]+)/(?:([a-z0-9-]+)/)?([^)/\s]+\.png)\)(\{[^}]*\})?'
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


def check(root=None, docs=None):
    """Every problem, as (where, message), sorted."""
    root = os.path.abspath(root or B.REPO_ROOT)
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
            compared = (b.slug, g.id) in COMPARISONS
            where = f'{b.path}: {g.kind} {g.id}'
            if (g.kind == 'render' and g.scenes and len(files) == len(g.scenes)
                    and not compared):                                       # C3
                problems.append((where, 'shows one Mason building as a whole-style render: '
                                        'make it a [[module]] so it gets the module page'))
            if compared:
                continue
            for f in files:                                                  # C4
                if f not in shown and not (g.kind == 'render' and len(files) == len(g.scenes)):
                    problems.append((where, f'{f} builds it but no module page shows it '
                                            '(list it in the module\'s scene or mason)'))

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


def _image_problems(rel, m, by_slug):
    linked, up, section, slug, gid, vid, name, _, link = m.groups()
    shown = f'{section}/{slug}/{gid}/' + (f'{vid}/' if vid else '') + name
    if rel not in RENDER_PAGES:
        return [(f'docs/{rel}', f'shows the render {shown}, but only the pages in '
                                'RENDER_PAGES may (blockrender/tools/site_check.py)')]
    if slug in EXCLUDED_STYLES:
        return []
    b = by_slug.get(slug)
    g = b.group(gid) if b else None
    if g is None:
        return [(f'docs/{rel}', f'{shown}: no render or module {gid!r} in style {slug!r}')]
    outs = g.outputs if vid is None else next((v.outputs for v in g.variants if v.id == vid), [])
    if not any(fnmatch.fnmatchcase(name, o.glob.rsplit('/', 1)[-1]) for o in outs):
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
          'every Mason file is shown, hand-written renders link to their pages (skipped: '
          + ', '.join(EXCLUDED_STYLES) + ')')
    return 0


if __name__ == '__main__':
    sys.exit(main())
