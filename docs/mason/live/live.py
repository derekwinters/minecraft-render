"""The live Mason editor's Python (docs/mason/editor.md), run by its Web
Worker under Pyodide as `mason_live`, from the bundle the site build writes
(blockrender/tools/site_live.py). Every function takes and returns plain
values (text, numbers, JSON strings) so the worker can pass them on as they
are. Only render_png needs numpy and Pillow; the rest needs neither.
"""
import json
import os
import re
import time

from blockrender.export import Model, _viewer_data
from blockrender.mason import MasonError, compile_text
from blockrender.mason.check import check_text

ROOT = os.path.dirname(os.path.abspath(__file__))     # the bundle: the repository's layout
LOOKS = {}                                            # export.viewer_looks() less the PNG (init)
NAMES = {'lines': 'building.mason', 'yaml': 'building.mason.yaml'}
THEME_LINE = re.compile(r'^theme[ \t]*:.*$', re.M)   # a top-level theme line, in either form
AT_LINE = re.compile(r'^[^:\n]*?:(\d+)(?::\d+)?: ')


def init(looks_json, atlas_url):
    """Read the viewer's colour and tile table; its atlas is the image at `atlas_url`."""
    LOOKS.clear()
    LOOKS.update(json.loads(looks_json))
    LOOKS['atlas'] = {**LOOKS['atlas'], 'url': atlas_url}


def folder_of(file):
    """The bundle folder an example lives in (where Mason looks for its themes first)."""
    return os.path.join(ROOT, os.path.dirname(file)) if file else ROOT


def with_theme(text, theme):
    """The text with its top-level `theme:` line saying `theme` (added
    before the first line that is not a note or blank, when it has none).
    The editor's text is never changed: only what is compiled."""
    if not theme:
        return text
    line = f'theme: {theme}'
    if THEME_LINE.search(text):
        return THEME_LINE.sub(line, text, count=1)
    rows = text.split('\n')
    i = next((k for k, r in enumerate(rows) if r.strip() and not r.lstrip().startswith('#')), len(rows))
    return '\n'.join(rows[:i] + [line] + rows[i:])


def _problem(line, col, text):
    """{'line', 'col', 'msg' (without the 'file:line:col: ' Mason starts it with), 'text' (whole)}."""
    m = AT_LINE.match(text)
    return {'line': line, 'col': col, 'msg': text[m.end():] if m else text, 'text': text}


def _error(e):
    """A MasonError (or any exception the compiler raised) -> a problem; its
    line comes from 'file:line: ' at the start of the message, when there."""
    text = str(e) if isinstance(e, MasonError) else f'{type(e).__name__}: {e}'
    first = text.splitlines()[0] if text else type(e).__name__
    m = AT_LINE.match(first)
    return _problem(int(m[1]) if m else None, None, text)


def check(text, form):
    """Mason's own check (check.py) -> JSON [{'line', 'col', 'msg'}]."""
    try:
        problems = check_text(text, NAMES[form])
    except Exception as e:                            # a reader that fell over: say it, never hang
        return json.dumps([_error(e)])
    return json.dumps([_problem(p.line, p.col, str(p)) for p in problems])


def build(text, form, file='', theme='', title='building'):
    """Check, then compile and make the viewer's data -> JSON {'problems',
    'data' (when it built), 'blocks', 'ms': {'check', 'compile', 'viewer'}}.
    `theme` (when set) replaces the file's own `theme:` line."""
    t0 = time.perf_counter()
    problems = json.loads(check(text, form))
    t1 = time.perf_counter()
    out = {'problems': problems, 'ms': {'check': round((t1 - t0) * 1000, 1)}}
    if problems:
        return json.dumps(out)
    try:
        b = compile_text(with_theme(text, theme), NAMES[form], folder_of(file))
    except Exception as e:
        out['problems'] = [_error(e)]
        return json.dumps(out)
    t2 = time.perf_counter()
    data = _viewer_data(Model(b.world), title, f'theme: {b.theme}', looks=LOOKS)
    t3 = time.perf_counter()
    out.update(data=data, blocks=len(b.world.blocks), theme=b.theme,
               ms={**out['ms'], 'compile': round((t2 - t1) * 1000, 1), 'viewer': round((t3 - t2) * 1000, 1)})
    return json.dumps(out, separators=(',', ':'))


def convert(text, form):
    """The text in the other form -> JSON {'text', 'form'} or {'problems'}:
    Mason lines to YAML (yaml_form.to_yaml), YAML to lines (to_mason)."""
    from blockrender.mason.to_mason import to_mason
    from blockrender.mason.yaml_form import to_yaml
    try:
        if form == 'lines':
            return json.dumps({'text': to_yaml(text, NAMES['lines']), 'form': 'yaml'})
        return json.dumps({'text': to_mason(text, NAMES['yaml']), 'form': 'lines'})
    except Exception as e:
        return json.dumps({'problems': [_error(e)]})


def render_png(text, form, file='', theme='', title='building'):
    """The house-style picture `python -m blockrender.mason render` draws
    (iso from the front left, no labels) -> PNG bytes. Needs numpy and
    Pillow."""
    from blockrender import Style, iso, render
    b = compile_text(with_theme(text, theme), NAMES[form], folder_of(file))
    path = '/tmp/mason_live_render.png'
    render(b.world, iso('front-left'), path, style=Style(ao=0.3), title=title)
    with open(path, 'rb') as f:
        return f.read()
