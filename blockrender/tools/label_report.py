"""python -m blockrender.tools label-report [paths ...] [options]

Draw the pictures of Mason building files and print, for each, how tidy
its labels are:

    labels    how many labels it draws
    cross     how many pairs of leader lines cross (render.leader_crossings)
    over      how many pixels of leader line lie over the picture (the
              building and its site), summed over its leaders

A path is a building file, or a folder: every building file in it and in
its subfolders. With no path: scenes/greymantle and scenes/examples/mason.

Options:
    --views standard|all|iso,front,...   the views to draw (default standard)
    --out DIR      keep the pictures in DIR (default: a folder that is removed)
    --jobs N       processes drawing at once (default: one per core)
    --json FILE    write every row to FILE as JSON
    --compare FILE a --json file from an earlier run: print each picture
                   whose numbers changed, before -> after, and both totals
    --quiet        print only the totals (and the changes with --compare)

The same files give the same numbers. Reference: docs/tools/mason.md,
"Measuring the labels".
"""
import argparse
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

from ..render import leader_crossings

DEFAULT = ('scenes/greymantle', 'scenes/examples/mason')


def files(targets):
    """Every building file the targets name, folders walked, in order."""
    from ..mason.load import sources
    out = []
    for t in targets:
        if os.path.isdir(t):
            for d, dirs, _ in sorted(os.walk(t)):
                dirs[:] = sorted(x for x in dirs if not x.startswith(('_', '.')))
                out += sources(d)
        else:
            out += sources(t)
    return [os.path.abspath(p) for p in out]


def measure(leaders):
    """(labels, crossings, pixels over the picture) of one drawn picture."""
    return len(leaders), leader_crossings(leaders), sum(lead.over for lead in leaders)


def _job(args):
    path, name, out = args
    from ..mason.cli import prepare
    b, s, vs = prepare(path, {'exports': False})
    v = next(v for v in vs if v.name == name)
    from ..mason.pictures import draw
    import contextlib
    import io
    lay = []
    with contextlib.redirect_stdout(io.StringIO()):
        draw(b, v, os.path.join(out, f'{s.name}_{name}.png'), layout=lay)
    n, c, o = measure(lay)
    return {'picture': f'{s.name}_{name}', 'file': os.path.relpath(path), 'view': name,
            'standard': v.standard, 'labels': n, 'cross': c, 'over': o}


def report(targets, views='standard', out=None, jobs=None):
    """[row] for every picture of every file the targets name, in order."""
    from ..mason.cli import prepare
    from ..mason.pictures import select
    wanted = views.split(',') if ',' in views else views
    todo = []
    for path in files(targets):
        _, _, vs = prepare(path, {'exports': False})
        todo += [(path, v.name) for v in select(vs, wanted)]
    tmp = None
    if out is None:
        out = tmp = tempfile.mkdtemp(prefix='label-report-')
    os.makedirs(out, exist_ok=True)
    try:
        args = [(p, n, out) for p, n in todo]
        n = max(1, min(jobs or os.cpu_count() or 1, len(args)))
        if n > 1 and 'fork' in multiprocessing.get_all_start_methods():
            with multiprocessing.get_context('fork').Pool(n) as pool:
                return pool.map(_job, args, chunksize=1)
        return [_job(a) for a in args]
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def totals(rows):
    return {k: sum(r[k] for r in rows) for k in ('labels', 'cross', 'over')} | {'pictures': len(rows)}


def say_totals(head, rows):
    t = totals(rows)
    std = totals([r for r in rows if r['standard']])
    print(f"{head}: {t['pictures']} pictures, {t['labels']} labels, {t['cross']} crossings, "
          f"{t['over']} px over; standard views: {std['pictures']} pictures, {std['cross']} crossings, "
          f"{std['over']} px over")


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.tools label-report',
                                 description='Measure the labels of Mason pictures.')
    ap.add_argument('paths', nargs='*', help='building files or folders (default: %s)' % ', '.join(DEFAULT))
    ap.add_argument('--views', default='standard')
    ap.add_argument('--out')
    ap.add_argument('--jobs', type=int)
    ap.add_argument('--json')
    ap.add_argument('--compare')
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args(argv)
    rows = report(a.paths or list(DEFAULT), a.views, a.out, a.jobs)
    if not a.quiet:
        w = max([len(r['picture']) for r in rows] + [7])
        print(f"{'picture':<{w}}  labels  cross   over")
        for r in rows:
            print(f"{r['picture']:<{w}}  {r['labels']:>6}  {r['cross']:>5}  {r['over']:>5}")
    if a.compare:
        with open(a.compare) as f:
            before = json.load(f)
        old = {r['picture']: r for r in before}
        for r in rows:
            o = old.get(r['picture'])
            if o and (o['cross'], o['over'], o['labels']) != (r['cross'], r['over'], r['labels']):
                print(f"{r['picture']}: labels {o['labels']} -> {r['labels']}, cross {o['cross']} -> "
                      f"{r['cross']}, over {o['over']} -> {r['over']}")
        say_totals('before', [old[r['picture']] for r in rows if r['picture'] in old])
    say_totals('after' if a.compare else 'total', rows)
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(rows, f, indent=1)
            f.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
