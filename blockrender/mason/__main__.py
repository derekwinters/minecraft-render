"""python -m blockrender.mason <command> FILE.mason [options]

    check    FILE      read and compile; list every error (file:line, sorted by line,
                       then a count); exit 1 on any. Warnings (labels at bare numbers,
                       a missing "mason: 1" line) are listed but do not fail
    explain  FILE      every line and what it did: blocks placed, painted over,
                       removed, and how many are still standing at the end; a
                       look-around line (frame, shutters, ...) is marked "looks", with
                       the cells it left alone and why
    render   FILE      write out/<name>_<view>.png for each view on the views: line
    hash     FILE      sha256 of the sorted block list (the same on every run)
    blocks   FILE      the sorted block list itself (one 'x y z block props' per line)
    parts    FILE      the parts the file's style offers
    recipes  FILE      the wall recipes the file's style offers (walls: <recipe>, ...)

Options: --variant NAME (compile a named variant), --out DIR (render; default out).
"""
import argparse
import sys

from .compiler import Compiler
from .syntax import MasonError


def _compile(args):
    return Compiler(args.file, variant=args.variant).run()


def cmd_check(args):
    r = _compile(args)
    for node, msg in r.warnings:
        print(f'{node.file}:{node.line}: warning: {msg}')
    print(f'{args.file}: ok, {len(r.world.blocks)} blocks from {len(r.steps)} statements'
          + (f' (variant {args.variant})' if args.variant else '')
          + (f', {len(r.warnings)} warning(s)' if r.warnings else ''))
    return 0


def cmd_explain(args):
    r = _compile(args)
    print(f'{"line":>5}  {"placed":>6} {"over":>5} {"removed":>7} {"standing":>8}  '
          f'{"":5}  statement')
    for st in r.steps:
        text = st.text if len(st.text) <= 70 else st.text[:67] + '...'
        flag = '   <- nothing of it is left' if (st.placed or st.removed) and not st.standing \
            and st.placed else ''
        if not st.placed and not st.removed:
            flag = '   <- did nothing'
        look = 'looks' if st.looks else ''
        print(f'{st.node.line:>5}  {st.placed:>6} {st.overwrote:>5} {st.removed:>7} '
              f'{st.standing:>8}  {look:5}  {text}{flag}')
        if st.skipped:
            why = ', '.join(f'{k} ({v})' for k, v in sorted(st.skipped.items()))
            print(f'{"":>38}  skipped {sum(st.skipped.values())}: {why}')
    print(f'total: {len(r.world.blocks)} blocks; sha256 {r.hash()}')
    print('placed = blocks written (new or changed), over = of those, cells that already held '
          'another block,\nremoved = blocks cleared, standing = blocks this line was the last '
          'to touch that are still there at the end,\nlooks = a look-around line: it reads what '
          'is already there (a weathered block counts as its base block)\nand places only where '
          'it fits; skipped = the cells it left alone, and why.')
    return 0


def cmd_render(args):
    from .views import render_views
    r = _compile(args)
    for p in render_views(r, out=args.out):
        print(p)
    return 0


def cmd_hash(args):
    r = _compile(args)
    print(r.hash())
    return 0


def cmd_blocks(args):
    r = _compile(args)
    sys.stdout.write(r.canonical())
    return 0


def cmd_parts(args):
    r = _compile(args)
    for name, p in sorted(r.style.parts.items()):
        keys = ', '.join(p.keys)
        print(f'{name}: {p.doc}\n    options: {keys}' + ('\n    takes a plan:' if p.plan else ''))
    return 0


def cmd_recipes(args):
    r = _compile(args)
    for name, rec in sorted(r.style.recipes.items()):
        print(f'{name}: {rec.doc}\n    {rec.describe()}')
    if not r.style.recipes:
        print(f'style {r.style.name} has no wall recipes')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.mason',
                                 description='Compile Mason build files (docs/tools/mason.md).')
    ap.add_argument('command', choices=('check', 'explain', 'render', 'hash', 'blocks', 'parts',
                                            'recipes'))
    ap.add_argument('file')
    ap.add_argument('--variant')
    ap.add_argument('--out', default='out')
    args = ap.parse_args(argv)
    try:
        return globals()['cmd_' + args.command](args)
    except MasonError as e:
        print(e.text(), file=sys.stderr)
        n = len(e.problems)
        print(f'{args.file}: {n} error{"s" if n != 1 else ""}', file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f'{args.file}: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
