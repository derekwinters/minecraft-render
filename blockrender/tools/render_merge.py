"""Merge the output folders of a sharded render (docs/tools/render-cli.md, R13).

    python -m blockrender.tools render-merge SHARD_DIR... --out DIR [--root DIR] [--clean]

The implementation lives in blockrender/tools/render.py (merge_renders), next to
the render it must match.
"""
import sys

from blockrender.tools.render import merge_main as main

if __name__ == '__main__':
    sys.exit(main())
