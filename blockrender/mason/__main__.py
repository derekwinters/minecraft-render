"""Mason's command line.

    python -m blockrender.mason to-yaml house.mason            # the YAML form, printed
    python -m blockrender.mason to-yaml house.mason -o house.mason.yaml

`to-yaml` writes a .mason file's YAML form (yaml_form.py), which builds
the same blocks.
"""
import argparse
import os
import sys

from .reading import MasonError
from .yaml_form import to_yaml


def _to_yaml(args):
    with open(args.file, encoding='utf-8') as f:
        text = to_yaml(f.read(), os.path.basename(args.file))
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog='python -m blockrender.mason', description=__doc__.split('\n\n')[0])
    sub = p.add_subparsers(dest='command', required=True)
    t = sub.add_parser('to-yaml', help="write a .mason file's YAML form")
    t.add_argument('file', help='the .mason file')
    t.add_argument('-o', '--out', help='write to this file (a .mason.yaml), not to the screen')
    t.set_defaults(run=_to_yaml)
    args = p.parse_args(argv)
    try:
        return args.run(args)
    except MasonError as e:
        print(e, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
