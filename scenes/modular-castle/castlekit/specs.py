"""Loading the data layers: style, building and ward files (JSON, stdlib only).

Folder layout (all beside this package, in the build folder):

    styles/<style>.json       layer 4: roles -> blocks, proportions, forms
    buildings/<name>.json     layer 2: one building: form, measurements, overrides
    wards/<ward>.json         layer 3: one ward / project: plots -> buildings, world origin

Conventions inside every file:
  * a key starting with "_" is a comment and is dropped on load;
  * a measurement may be written {"value": 4, "source": "USER", "note": "..."}
    to record where the number came from; loading keeps only the value
    (`sources()` returns the source text for reports).

A style's name is its file name (styles/greymantle.json is the style
"greymantle"); nothing inside the file repeats it.
"""
import json
import os

BUILD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE_DIR = os.path.join(BUILD_DIR, 'styles')
BUILDING_DIR = os.path.join(BUILD_DIR, 'buildings')
WARD_DIR = os.path.join(BUILD_DIR, 'wards')


def _is_measure(v):
    return isinstance(v, dict) and 'value' in v and set(v) <= {'value', 'source', 'note'}


def clean(v):
    """Drop "_" comment keys and unwrap {"value": ...} measurements."""
    if _is_measure(v):
        return clean(v['value'])
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items() if not k.startswith('_')}
    if isinstance(v, list):
        return [clean(x) for x in v]
    return v


def sources(v, prefix=''):
    """{dotted.key: 'SOURCE: note'} for every measurement that records one."""
    out = {}
    if _is_measure(v):
        out[prefix] = ': '.join(s for s in (v.get('source'), v.get('note')) if s)
    elif isinstance(v, dict):
        for k, x in v.items():
            if not k.startswith('_'):
                out.update(sources(x, f'{prefix}.{k}' if prefix else k))
    return out


def merge(base, over):
    """Deep merge: dicts merge key by key, anything else in `over` wins."""
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for k, v in over.items():
            out[k] = merge(base[k], v) if k in base else v
        return out
    return over


def _path(folder, name):
    if os.path.sep in name or name.endswith('.json'):
        return os.path.abspath(name)
    return os.path.join(folder, name + '.json')


def read(path):
    with open(path) as f:
        return json.load(f)


def load(folder, name):
    """(clean data, raw data, path) of a named file in `folder`."""
    p = _path(folder, name)
    if not os.path.exists(p):
        have = sorted(f[:-5] for f in os.listdir(folder) if f.endswith('.json'))
        raise FileNotFoundError(f'{p} not found; have: {", ".join(have) or "nothing"}')
    raw = read(p)
    return clean(raw), raw, p


def names(folder):
    return sorted(f[:-5] for f in os.listdir(folder) if f.endswith('.json'))
