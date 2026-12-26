"""python -m blockrender.mason build <file-or-folder>: see cli.py."""
import sys

from .cli import main

if __name__ == '__main__':
    sys.exit(main())
