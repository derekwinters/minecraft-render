"""Mason lines from Mason's YAML form: the other direction of `to-yaml`.

    python -m blockrender.mason to-mason house.mason.yaml [-o house.mason]
    python -m blockrender.mason to-mason --check <file-or-folder> [more ...]

A building written first in YAML (`x.mason.yaml`) gets its `.mason` twin
from `to_mason`: the same words and values, one fact a line, the words
said once for the whole site first, then the house's lines, then each
other building's lines, each starting with its name (`bakehouse box: 5
wide, 6 deep, 4 tall`), a blank line between. Each value is the very Mason
text its YAML key stands for (yaml_form.py reads a mapping of parts as
that text), so the two files read into the same facts and build the same
blocks (tests/test_mason_yaml.py).

The notes come along: the note at the top of the file is kept, then a
line naming the file it was written from (WRITTEN); a note after a key,
and every note on the lines of its value (a mapping on the lines under
it), go after the key's Mason line, joined with '; '; a note on lines of
its own goes over the line of the key that follows it.

A `.mason` with that line is the YAML's twin: in a folder `build` builds
the YAML (load.sources), and `to-mason --check` names each twin that is
no longer what `to_mason` writes from its YAML.
"""
import os

from .reading import _err
from .words import REPEATS, _known
from .yaml_form import BUILDINGS, _key_text, _value
from .yaml_subset import Mapping, Scalar, Sequence, YamlError, _uncomment, load

WRITTEN = 'by `python -m blockrender.mason to-mason`'   # on the .mason twins it writes
NOTE_AT = 38              # the column a line's note starts at, as in the greymantle .mason files


def _notes(text):
    """Each line's note: {line number: (note, the line is a note alone)}."""
    out = {}
    for n, raw in enumerate(text.splitlines(), 1):
        body = raw.strip()
        if not body:
            continue
        content = _uncomment(body, n)
        if not content:
            out[n] = (body.lstrip('#').strip(), True)
        elif content != body:
            out[n] = (body[len(content):].strip().lstrip('#').strip(), False)
    return out


def _row(line, note):
    if not note:
        return line
    return f'{line:<{NOTE_AT - 1}}# {note}' if len(line) <= NOTE_AT - 3 else f'{line}   # {note}'


def _joined(notes):
    """Notes joined with '; ', each once, and one that only starts another
    left out ('design choice' beside 'design choice: the nave')."""
    notes = [x for x in notes if x]
    keep = [x for i, x in enumerate(notes) if x not in notes[:i] and not any(y != x and y.startswith(x) for y in notes)]
    return '; '.join(keep)


def to_mason(text, src='<text>'):
    """A YAML-form file's Mason lines (see the module's note)."""
    try:
        root = load(text)
    except YamlError as e:
        _err(src, e.line, e.msg)
    source = text.splitlines()
    notes = _notes(text)
    first = next((n for n, raw in enumerate(source, 1) if raw.strip() and n not in notes or
                  n in notes and not notes[n][1]), len(source) + 1)
    top_note = [source[n - 1].rstrip() for n in range(1, first) if n in notes]
    if not isinstance(root, Mapping):
        return '\n'.join(top_note) + '\n' if top_note else ''

    keys = []                                         # (key Scalar, value, building name or None for a site key)
    for k, v in root.items:
        if _key_text(k) == BUILDINGS and isinstance(v, Sequence):
            for entry in v.items:
                if not isinstance(entry, Mapping):
                    continue
                named = next((x for kk, x in entry.items if _key_text(kk) == 'name'), None)
                name = ' '.join(named.text.lower().split()).removeprefix('the ') if isinstance(named, Scalar) else ''
                name = '' if name == 'house' else name
                keys += [(kk, x, name) for kk, x in entry.items]
        else:
            keys.append((k, v, None))
    starts = sorted({k.line for k, _, _ in keys} | {k.line for k, _ in root.items})

    def span(n):                                      # the lines of a key's value: to the next key's
        later = [s for s in starts if s > n]
        return range(n + 1, later[0] if later else len(source) + 1)

    content = [n for n in range(1, len(source) + 1) if source[n - 1].strip() and not notes.get(n, ('', False))[1]]

    def over(n):                                      # the notes alone on the lines just over line n
        out, m = [], n - 1
        while m >= first and (m in notes and notes[m][1] or not source[m - 1].strip()):
            if m in notes:
                out.insert(0, notes[m][0])
            m -= 1
        return out

    def after(n, lines=None):                         # the key's own note and every note in its value
        out = [notes[n][0]] if n in notes and not notes[n][1] else []
        lines = span(n) if lines is None else lines
        for m in lines:
            if m not in notes:
                continue
            note, alone = notes[m]
            nxt = next((c for c in content if c > m), None)
            if not alone or nxt is not None and nxt in lines:
                out.append(note)
        return _joined(out)

    site, buildings = [], {}
    for k, v, name in keys:
        written = _key_text(k)
        if name is None and written == BUILDINGS or name is not None and written == 'name':
            if name is not None and (over(k.line) or after(k.line)):   # a note on the entry's name line
                buildings.setdefault(name, []).extend(['# ' + x for x in over(k.line)] +
                                                      (['# ' + after(k.line)] if after(k.line) else []))
            continue
        word = _known(written)
        items = v.items if isinstance(v, Sequence) and word in REPEATS else [v]
        lead = f'{name} {written}' if name else written
        rows = ['# ' + x for x in over(k.line)]
        whole = span(k.line)
        marks = [getattr(item, 'line', k.line) for item in items] + [whole.stop]
        for i, item in enumerate(items):
            _, said = _value(src, word, item, written)
            if len(items) == 1:
                note = after(k.line)
            else:                                     # each item of a list its own notes
                mine = range(max(marks[i], k.line + 1), marks[i + 1])
                note = _joined([after(k.line, range(0)) if i == 0 else '',
                                notes[marks[i]][0] if marks[i] in notes and not notes[marks[i]][1] else '',
                                after(marks[i], range(marks[i] + 1, marks[i + 1]))
                                if marks[i] != k.line else ''])
            rows.append(_row(f'{lead}: {said}', note))
        (site if name is None else buildings.setdefault(name, [])).extend(rows)
    tail = [notes[n][0] for n in range(max(content, default=0) + 1, len(source) + 1)
            if n in notes and n >= first]

    if src.lower().endswith(('.mason.yaml', '.mason.yml')):
        top_note.append(f'# Written from {os.path.basename(src)} {WRITTEN}.')
    out = top_note + site
    for i, (name, rows) in enumerate(sorted(buildings.items(), key=lambda kv: kv[0] != '')):
        out += ([''] if out and rows else []) + rows
    out += ([''] if tail else []) + ['# ' + x for x in tail]
    return '\n'.join(out) + '\n'


def written_by_to_mason(path):
    """Whether the .mason file at `path` is a twin `to-mason` wrote."""
    try:
        with open(path, encoding='utf-8') as f:
            return WRITTEN in f.read()
    except OSError:
        return False


def stale_twins(targets):
    """The .mason twins to-mason wrote, of the YAML files the targets name
    (a folder: every one under it), that are not what it writes now."""
    found = []
    for t in targets:
        if os.path.isdir(t):
            found += sorted(os.path.join(d, f) for d, _, fs in os.walk(t) for f in fs
                            if f.endswith(('.mason.yaml', '.mason.yml')))
        elif os.path.isfile(t):
            found.append(t if t.endswith(('.yaml', '.yml')) else t + '.yaml')
        else:
            from .reading import MasonError
            raise MasonError(f'{t}: no such file or folder')
    stale = []
    for path in found:
        twin = path.rsplit('.', 1)[0]
        if not os.path.isfile(path) or not written_by_to_mason(twin):
            continue
        with open(path, encoding='utf-8') as f, open(twin, encoding='utf-8') as g:
            if to_mason(f.read(), os.path.basename(path)) != g.read():
                stale.append(twin)
    return stale
