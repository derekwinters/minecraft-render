"""Run one scene with arguments: python -m blockrender.tools.run_scene <scene.py> [args...]

The same contract as `python -m blockrender <scene.py>` (run as __main__, `out/`
created in the working directory), plus `sys.argv = [scene, *args]` so a scene
can take options. A `.mason` (or `.mason.yaml`) file or a folder of them is built with
`python -m blockrender.mason build <path> [args...]` instead. The render CLI starts one of these per scene, with the
style root as working directory.

When BLOCKRENDER_WRITES names a file, the absolute path of every image the scene
saves through Pillow is appended to it, one per line. The render CLI uses this
to name the scene behind each render that no manifest lists
(docs/tools/render-cli.md, R12).
"""
import os
import runpy
import sys

from blockrender.style import MASON_ENDINGS   # the building files mason build reads

WRITES_ENV = 'BLOCKRENDER_WRITES'


def record_writes(log_path):
    """Wrap PIL.Image.Image.save so each file path it writes to is appended to log_path."""
    from PIL import Image
    original = Image.Image.save

    def save(self, fp, *args, **kwargs):
        result = original(self, fp, *args, **kwargs)
        if isinstance(fp, (str, bytes, os.PathLike)):
            with open(log_path, 'a') as log:
                log.write(os.path.abspath(os.fsdecode(fp)) + '\n')
        return result

    Image.Image.save = save


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    path = os.path.abspath(argv[0])
    os.makedirs('out', exist_ok=True)
    if os.environ.get(WRITES_ENV):
        record_writes(os.environ[WRITES_ENV])
    if os.path.isdir(path) or path.endswith(MASON_ENDINGS):   # a building file: no script of its own
        from blockrender.mason.cli import main as mason
        return mason(['build', argv[0], *argv[1:]])
    sys.argv = [path, *argv[1:]]
    runpy.run_path(path, run_name='__main__')
    return 0


if __name__ == '__main__':
    sys.exit(main())
