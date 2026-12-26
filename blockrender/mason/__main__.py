"""Mason's command line; see cli.py.

    python -m blockrender.mason build <file-or-folder> [more ...]
    python -m blockrender.mason to-yaml house.mason [-o house.mason.yaml]
"""
import sys

from .cli import main

if __name__ == '__main__':
    sys.exit(main())
