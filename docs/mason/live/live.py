"""The live Mason editor's Python (docs/mason/editor.md), run by its Web
Worker under Pyodide as `mason_live`, from the bundle the site build writes
(blockrender/tools/site_live.py). Every function takes and returns plain
values (text, numbers, JSON strings) so the worker can pass them on as they
are. Only render_png needs numpy and Pillow; the rest needs neither.

The page edits buildings in Mason's YAML form only: every building is read
as a '.mason.yaml' file (SRC), so its lines and messages are the YAML's.

An edited theme (the page's Theme tab) is written beside the building, in
its folder in the bundle, as <name>-live.theme, and the building is built
with `theme: <name>-live`: the house's folder is where Mason looks for a
theme first, so the bundled <name>.theme is left as it is, and a
`theme: seaside` line in the edited theme still finds the bundled seaside.
"""
import json
import os
import re
import time

from blockrender.export import Model, _viewer_data
from blockrender.mason import MasonError, compile_text
from blockrender.mason.check import check_text
from blockrender.mason.theme import load_theme

ROOT = os.path.dirname(os.path.abspath(__file__))     # the bundle: the repository's layout
LOOKS = {}                                            # export.viewer_looks() less the PNG (init)
SRC = 'building.mason.yaml'                           # the YAML form, the only one the page edits
THEME_LINE = re.compile(r'^theme[ \t]*:.*$', re.M)   # the YAML form's top-level `theme:` key (not indented)
AT_LINE = re.compile(r'^[^:\n]*?:(\d+)(?::\d+)?: ')
LIVE = '-live'                                        # an edited theme's name: <name>-live


def init(looks_json, atlas_url):
    """Read the viewer's colour and tile table; its atlas is the image at `atlas_url`."""
    LOOKS.clear()
    LOOKS.update(json.loads(looks_json))
    LOOKS['atlas'] = {**LOOKS['atlas'], 'url': atlas_url}


def folder_of(file):
    """The bundle folder an example lives in (where Mason looks for its themes first)."""
    return os.path.join(ROOT, os.path.dirname(file)) if file else ROOT


def with_theme(text, theme):
    """The YAML text with its top-level `theme:` key saying `theme` (added
    before the first line that is not a note, a blank or a '---' / '%'
    marker, when it has none; a `theme:` under a building entry is indented
    and left alone). The editor's text is never changed: only what is
    compiled."""
    if not theme:
        return text
    line = f'theme: {theme}'
    if THEME_LINE.search(text):
        return THEME_LINE.sub(line, text, count=1)
    rows = text.split('\n')
    i = next((k for k, r in enumerate(rows) if r.strip() and not r.lstrip().startswith(('#', '%'))
              and r.strip() != '---'), len(rows))
    return '\n'.join(rows[:i] + [line] + rows[i:])


def _problem(line, col, text, file='building'):
    """{'line', 'col', 'msg' (without the 'file:line:col: ' Mason starts it with), 'text' (whole),
    'file': 'building', 'theme' (the edited theme) or the name of another file (a bundled theme)}."""
    m = AT_LINE.match(text)
    return {'line': line, 'col': col, 'msg': text[m.end():] if m else text, 'text': text, 'file': file}


def _error(e, theme=''):
    """A MasonError (or any exception the compiler raised) -> a problem; its
    line comes from 'file:line: ' at the start of the message, when there,
    and so does its file: the building, the edited theme `theme`
    (<theme>-live.theme, said back as '<theme>.theme (edited)'), or a
    bundled theme (no line to underline in the page)."""
    text = str(e) if isinstance(e, MasonError) else f'{type(e).__name__}: {e}'
    if theme:                                         # the scratch file is never offered as a theme
        text = text.replace(f', {theme}{LIVE},', ',').replace(f', {theme}{LIVE}\n', '\n')
        text = re.sub(rf', {re.escape(theme)}{LIVE}$', '', text, flags=re.M)
        text = text.replace(f'{theme}{LIVE}.theme', f'{theme}.theme (edited)').replace(
            f"'{theme}{LIVE}'", f"'{theme}' (edited)")
    first = text.splitlines()[0] if text else type(e).__name__
    m = AT_LINE.match(first)
    src = first[:first.index(':')] if m else ''
    file = 'building' if not src or src.startswith('building.') else \
        'theme' if theme and src == f'{theme}.theme (edited)' else src
    return _problem(int(m[1]) if m else None, None, text, file)


def write_theme(file, theme, theme_text):
    """Write the edited theme beside the building -> its path."""
    path = os.path.join(folder_of(file), f'{theme}{LIVE}.theme')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(theme_text)
    return path


def check_theme(file, theme, theme_text):
    """Read the edited theme on its own (load_theme, which stops at its first
    mistake) -> JSON [problem], empty when it reads."""
    try:
        load_theme(write_theme(file, theme, theme_text))
    except Exception as e:
        return json.dumps([_error(e, theme)])
    return '[]'


def check(text):
    """Mason's own check of the YAML form (check.py) -> JSON [problem]."""
    try:
        problems = check_text(text, SRC)
    except Exception as e:                            # a reader that fell over: say it, never hang
        return json.dumps([_error(e)])
    return json.dumps([_problem(p.line, p.col, str(p)) for p in problems])


def build(text, file='', theme='', title='building', theme_text=None):
    """Check, then compile and make the viewer's data -> JSON {'problems',
    'data' (when it built), 'blocks', 'theme', 'ms': {'check', 'compile',
    'viewer'}}. `theme` (when set) replaces the file's own `theme:` line;
    `theme_text` (with `theme`) is that theme edited, built in its place."""
    t0 = time.perf_counter()
    problems = json.loads(check(text))
    if theme and isinstance(theme_text, str):        # (None, or the page's null, when not edited)
        problems += json.loads(check_theme(file, theme, theme_text))
        built = f'{theme}{LIVE}'
    else:
        built = theme
    t1 = time.perf_counter()
    out = {'problems': problems, 'ms': {'check': round((t1 - t0) * 1000, 1)}}
    if problems:
        return json.dumps(out)
    try:
        b = compile_text(with_theme(text, built), SRC, folder_of(file))
    except Exception as e:
        out['problems'] = [_error(e, theme if built != theme else '')]
        return json.dumps(out)
    t2 = time.perf_counter()
    shown = b.theme.removesuffix(LIVE) + (' (edited)' if b.theme.endswith(LIVE) else '')
    data = _viewer_data(Model(b.world, site=False), title, f'theme: {shown}', looks=LOOKS)
    t3 = time.perf_counter()
    out.update(data=data, blocks=len(b.world.blocks), theme=shown,
               ms={**out['ms'], 'compile': round((t2 - t1) * 1000, 1), 'viewer': round((t3 - t2) * 1000, 1)})
    return json.dumps(out, separators=(',', ':'))


def as_mapping(word, text):
    """A word's value written as its Mason line ('gable, oak') -> the same
    as a YAML mapping on one line ('{style: gable, block: oak}'), for the
    Reference pane to set one key of it; '' when the line doesn't split
    into the word's keys (yaml_parts.split), or a key holds a list of
    mappings (no one line)."""
    from blockrender.mason.yaml_form import _flow
    from blockrender.mason.yaml_parts import split
    from blockrender.mason.words import _known
    try:
        pairs = split(_known(word), text.strip())
    except Exception:                                  # a reader that fell over: say no, never hang
        return ''
    if not pairs or any(isinstance(v, list) and v and isinstance(v[0], list) for _, v in pairs):
        return ''
    return _flow(dict(pairs))


def render_png(text, file='', theme='', title='building', theme_text=None):
    """The house-style picture `python -m blockrender.mason render` draws
    (iso from the front left, no labels) -> PNG bytes. Needs numpy and
    Pillow. `theme` and `theme_text` as for build."""
    from blockrender import Style, iso, render
    if theme and isinstance(theme_text, str):        # (None, or the page's null, when not edited)
        write_theme(file, theme, theme_text)
        theme = f'{theme}{LIVE}'
    b = compile_text(with_theme(text, theme), SRC, folder_of(file))
    path = '/tmp/mason_live_render.png'
    render(b.world, iso('front-left'), path, style=Style(ao=0.3), title=title)
    with open(path, 'rb') as f:
        return f.read()
