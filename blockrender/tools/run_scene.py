"""Run one scene with arguments: python -m blockrender.tools.run_scene <scene.py> [args...]

The same contract as `python -m blockrender <scene.py>` (run as __main__, `out/`
created in the working directory), plus `sys.argv = [scene, *args]` so a scene
can take options. The render CLI starts one of these per scene, with the
blueprint root as working directory.
"""
import os
import runpy
import sys


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    path = os.path.abspath(argv[0])
    os.makedirs('out', exist_ok=True)
    sys.argv = [path, *argv[1:]]
    runpy.run_path(path, run_name='__main__')
    return 0


if __name__ == '__main__':
    sys.exit(main())
