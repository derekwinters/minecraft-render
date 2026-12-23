"""Block-for-block check: the Mason logging hut (logging_hut.mason) against
the Python one (castlekit form logging_hut + buildings/logging_hut.json, with
the plot pad, the style's weathering and the warm trim, as
logging_hut_site.build() draws it for the renders and the export).

    python scenes/greymantle/check_mason_identity.py

Both are built in the module frame (x, z 0..15 from the plot's -x / -z corner,
y 0 the walking level). Every block is compared as (x, y, z, block,
properties). Prints the counts, every difference grouped by block and by
level band, and TOTAL DIFF; exits 1 if there is any difference.
"""
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender.mason import compile_file      # noqa: E402
import logging_hut_site as S                     # noqa: E402

MASON = os.path.join(HERE, 'logging_hut.mason')
SHOW = 30                                        # differences printed in full


def as_set(w):
    return {(*p, b.name, tuple(sorted(b.props.items()))) for p, b in w.blocks.items()}


def band(y):
    return 'cellar (y <= -2)' if y <= -2 else 'ground (y -1)' if y == -1 else \
        'walls (y 0..5)' if y <= 5 else 'roof (y >= 6)'


def diff(py_world, mason_world):
    a, b = as_set(py_world), as_set(mason_world)
    only_py, only_mason = sorted(a - b), sorted(b - a)
    return only_py, only_mason


def main():
    w0, info, b, own = S.build()
    r = compile_file(MASON)
    only_py, only_mason = diff(w0, r.world)
    print(f'python form : {len(w0.blocks)} blocks')
    print(f'mason file  : {len(r.world.blocks)} blocks, sha256 {r.hash()}')
    print(f'only python : {len(only_py)}')
    print(f'only mason  : {len(only_mason)}')
    for tag, rows in (('- python', only_py), ('+ mason ', only_mason)):
        for t in rows[:SHOW]:
            print('  ', tag, t)
    if only_py or only_mason:
        print('by block (python / mason):')
        cp = Counter(t[3] for t in only_py)
        cm = Counter(t[3] for t in only_mason)
        for k in sorted(set(cp) | set(cm)):
            print(f'   {k:32s} {cp[k]:5d} {cm[k]:5d}')
        print('by level band (python / mason):')
        bp = Counter(band(t[1]) for t in only_py)
        bm = Counter(band(t[1]) for t in only_mason)
        for k in sorted(set(bp) | set(bm)):
            print(f'   {k:32s} {bp[k]:5d} {bm[k]:5d}')
    total = len(only_py) + len(only_mason)
    print(f'TOTAL DIFF: {total}')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
