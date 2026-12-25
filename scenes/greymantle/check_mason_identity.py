"""Block-for-block check: each greymantle build written in Mason against its
Python form.

    python scenes/greymantle/check_mason_identity.py            # every build
    python scenes/greymantle/check_mason_identity.py tavern     # one build

  logging hut  logging_hut.mason against the castlekit form logging_hut
               (buildings/logging_hut.json) with the plot pad, the style's
               weathering and the warm trim, as logging_hut_site.build() draws it
  tavern       tavern/tavern.mason against tavern/tavern_kit.build(), moved
               down by tavern_kit.GROUND (in-game Y 93) so that its walking
               level is y 0, the Mason frame (the .mason file's `game y:` line
               weathers by the same in-game positions)

Both sides are in the module frame (x, z 0..15 from the plot's -x / -z
corner, y 0 the walking level). Every block is compared as (x, y, z, block,
properties). Prints the counts, every difference grouped by block and by
level band, and TOTAL DIFF per build; exits 1 if there is any difference.
"""
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World                    # noqa: E402
from blockrender.mason import compile_file      # noqa: E402

MASON = os.path.join(HERE, 'logging_hut.mason')
TAVERN_MASON = os.path.join(HERE, 'tavern', 'tavern.mason')
SHOW = 30                                        # differences printed in full


def hut_world():
    """The Python logging hut (module frame already)."""
    import logging_hut_site as S
    return S.build()[0]


def tavern_world():
    """The Python tavern, moved down by GROUND into the module frame."""
    sys.path.insert(0, os.path.join(HERE, 'tavern'))
    import tavern_kit as K
    w0, _ = K.build()
    w = World()
    w.blocks = {(x, y - K.GROUND, z): b for (x, y, z), b in w0.blocks.items()}
    return w


def hut_band(y):
    return 'cellar (y <= -2)' if y <= -2 else 'ground (y -1)' if y == -1 else \
        'walls (y 0..5)' if y <= 5 else 'roof (y >= 6)'


def tavern_band(y):
    return 'cellar (y <= -2)' if y <= -2 else 'ground (y -1)' if y == -1 else \
        'stone storey (y 0..4)' if y <= 4 else 'upper storey (y 5..10)' if y <= 10 else \
        'roof (y >= 11)'


# name: (mason file, python world, level band for the report)
BUILDS = {
    'logging hut': (MASON, hut_world, hut_band),
    'tavern': (TAVERN_MASON, tavern_world, tavern_band),
}
band = hut_band                                  # the hut's, as before


def as_set(w):
    return {(*p, b.name, tuple(sorted(b.props.items()))) for p, b in w.blocks.items()}


def diff(py_world, mason_world):
    a, b = as_set(py_world), as_set(mason_world)
    only_py, only_mason = sorted(a - b), sorted(b - a)
    return only_py, only_mason


def check(name):
    """Print the report for one build; returns its total difference."""
    path, python_world, bands = BUILDS[name]
    w0 = python_world()
    r = compile_file(path)
    only_py, only_mason = diff(w0, r.world)
    print(f'== {name}: {os.path.relpath(path, HERE)}')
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
        bp = Counter(bands(t[1]) for t in only_py)
        bm = Counter(bands(t[1]) for t in only_mason)
        for k in sorted(set(bp) | set(bm)):
            print(f'   {k:32s} {bp[k]:5d} {bm[k]:5d}')
    total = len(only_py) + len(only_mason)
    print(f'TOTAL DIFF: {total}')
    return total


def main(argv=()):
    names = [' '.join(argv)] if argv else list(BUILDS)
    for n in names:
        if n not in BUILDS:
            print(f'unknown build "{n}"; one of: {", ".join(BUILDS)}')
            return 2
    return 1 if sum(check(n) for n in names) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
