"""Update the scene timings file from a render's index.json (docs/tools/render-cli.md, R13).

    python -m blockrender.tools render-timings [--renders DIR] [--timings FILE] [--root DIR]

`render --shard I/N` splits the scenes into N shards of about equal time using
the seconds in the timings file (default scenes/render-timings.json). This
command copies each scene's wall time from `render_check.scene_seconds` of an
index.json into that file: scenes in the index get their new time, scenes only
in the file keep theirs, and scenes no manifest lists any more are dropped. The
`together` entries are kept as they are. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from blockrender import style as B
from blockrender.tools import render as R

NOTE = ('Seconds each scene took to render, for render --shard I/N (docs/tools/render-cli.md). '
        'Regenerate with: python -m blockrender.tools render --all --clean, then '
        'python -m blockrender.tools render-timings. "together" lists scene path patterns '
        'that must render on one shard (they share an on-disk cache).')


def update(renders, timings, root):
    """Write the updated timings file; return (updated, kept, dropped) counts."""
    with open(os.path.join(renders, 'index.json')) as f:
        index = json.load(f)
    fresh = (index.get('render_check') or {}).get('scene_seconds')
    if not isinstance(fresh, dict):
        raise ValueError(f'{renders}/index.json has no render_check.scene_seconds: render '
                         'with this version of the render CLI first')
    old = R.load_timings(timings)
    names = set()
    for b in B.discover(root):
        names.update(R.timing_key(s) for s in b.scenes())
    seconds = {k: v for k, v in old['seconds'].items() if k in names}
    kept = sum(1 for k in seconds if k not in fresh)
    dropped = len(old['seconds']) - len(seconds)
    updated = 0
    for k, v in fresh.items():
        if k in names:
            seconds[k] = v
            updated += 1
    data = {'schema': R.TIMINGS_SCHEMA, 'note': NOTE, 'together': old['together'],
            'seconds': {k: round(seconds[k], 1) for k in sorted(seconds)}}
    os.makedirs(os.path.dirname(os.path.abspath(timings)), exist_ok=True)
    with open(timings, 'w') as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    return updated, kept, dropped


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='python -m blockrender.tools render-timings',
        description='Copy the scene times of a render into the timings file that '
                    'render --shard balances with (docs/tools/render-cli.md).')
    ap.add_argument('--root', default=B.REPO_ROOT, metavar='DIR',
                    help='folder that holds scenes/ (default: the repo root)')
    ap.add_argument('--renders', default=None, metavar='DIR',
                    help=f'render output folder with index.json (default: <root>/{R.DEFAULT_OUT})')
    ap.add_argument('--timings', default=None, metavar='FILE',
                    help=f'timings file to update (default: <root>/{R.TIMINGS_FILE})')
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    root = os.path.abspath(a.root)
    renders = a.renders or os.path.join(root, R.DEFAULT_OUT)
    timings = a.timings or os.path.join(root, R.TIMINGS_FILE)
    try:
        updated, kept, dropped = update(renders, timings, root)
    except (OSError, ValueError, B.ManifestError) as e:
        print(f'render-timings: {e}', file=sys.stderr)
        return 2
    print(f'{timings}: {updated} scene(s) updated, {kept} kept, {dropped} dropped')
    return 0


if __name__ == '__main__':
    sys.exit(main())
