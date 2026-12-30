"""Run a scene file: python -m blockrender scenes/entrance.py [more scenes...]

A scene is a plain Python file that builds a World and calls render(...).
It runs with its working directory set to the repo root, so relative output
paths like 'out/foo.png' land in <repo>/out/. A Mason building file (a
.mason.yaml or a .mason file, or a folder of them) is built as
`python -m blockrender.mason build` builds it.
"""
import os
import runpy
import sys

from blockrender.style import MASON_ENDINGS   # the building files mason build reads


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    paths = [os.path.abspath(p) for p in argv]
    os.chdir(root)
    os.makedirs('out', exist_ok=True)
    for p in paths:
        print(f'== {os.path.relpath(p, root)}')
        if os.path.isdir(p) or p.endswith(MASON_ENDINGS):   # a building file: python -m blockrender.mason build
            from blockrender.mason.cli import main as mason
            if mason(['build', p]):
                return 1
            continue
        runpy.run_path(p, run_name='__main__')
    return 0


if __name__ == '__main__':
    sys.exit(main())
