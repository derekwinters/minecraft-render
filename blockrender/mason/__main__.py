"""Mason's command line.

    python -m blockrender.mason to-yaml house.mason            # the YAML form, printed
    python -m blockrender.mason to-yaml house.mason -o house.mason.yaml
    python -m blockrender.mason render house.mason            # out/house_iso.png
    python -m blockrender.mason render house.mason --swap "white concrete=quartz" --swap "oak=spruce"

`to-yaml` writes a .mason file's YAML form (yaml_form.py), which builds
the same blocks. `render` builds a .mason (or .mason.yaml) file and
renders one view of it, with no labels, to out/<file>_<view>.png (or
-o); each `--swap` comes after the file's own swaps and wins for the same block (swap.py).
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


def _render(args):
    from blockrender import Style, iso, ortho, render
    from .compiler import compile_file
    b = compile_file(args.file, args.swap)
    name = os.path.basename(args.file).split('.')[0]
    out = args.out or os.path.join('out', f'{name}_{args.view}.png')
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    camera = iso('front-left') if args.view == 'iso' else ortho(args.view)
    swapped = ', '.join(args.swap)
    render(b.world, camera, out, style=Style(ao=0.3), title=f"{name}" + (f"  (swapped: {swapped})" if swapped else ''))
    print(out)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog='python -m blockrender.mason', description=__doc__.split('\n\n')[0])
    sub = p.add_subparsers(dest='command', required=True)
    t = sub.add_parser('to-yaml', help="write a .mason file's YAML form")
    t.add_argument('file', help='the .mason file')
    t.add_argument('-o', '--out', help='write to this file (a .mason.yaml), not to the screen')
    t.set_defaults(run=_to_yaml)
    r = sub.add_parser('render', help='build a .mason file and render one view of it')
    r.add_argument('file', help='the .mason (or .mason.yaml) file')
    r.add_argument('--swap', action='append', default=[], metavar='"OLD=NEW"',
                   help="swap a block, after the file's own swaps (it wins for the same block), like --swap 'white concrete=quartz' (repeatable)")
    r.add_argument('--view', default='iso', choices=('iso', 'front', 'back', 'left', 'right', 'top'))
    r.add_argument('-o', '--out', help='the PNG to write (default out/<file>_<view>.png)')
    r.set_defaults(run=_render)
    args = p.parse_args(argv)
    try:
        return args.run(args)
    except MasonError as e:
        print(e, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
