"""Run a scene file: python -m blockrender scenes/entrance.py [more scenes...]

A scene is a plain Python file that builds a World and calls render(...).
It runs with its working directory set to the repo root, so relative output
paths like 'out/foo.png' land in <repo>/out/.
"""
import os
import runpy
import sys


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
        runpy.run_path(p, run_name='__main__')
    return 0


if __name__ == '__main__':
    sys.exit(main())
