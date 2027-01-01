"""python -m blockrender.tools <command> [options]

Commands:
    render   render styles from their manifests (docs/tools/render-cli.md)
    render-merge
             merge the folders of a sharded render (render --shard I/N) into one
             (docs/tools/render-cli.md)
    render-timings
             update the scene timings file that shards are balanced with from a
             render's index.json (docs/tools/render-cli.md)
    site     write the generated Styles pages (docs/tools/site-pages.md)
    site-live
             write the live Mason editor's bundle and viewer data (docs/tools/site-pages.md)
    site-coverage
             fail when a render is missing from the docs site (docs/tools/render-cli.md)
    site-check
             check that every build is shown the same way: module pages, Mason
             files, renders on hand-written pages (docs/tools/site-pages.md)
    label-report
             measure the labels of Mason pictures: count, crossings, pixels over
             the picture (docs/tools/mason.md)
"""
import sys

COMMANDS = {
    'render': 'blockrender.tools.render',
    'render-merge': 'blockrender.tools.render_merge',
    'render-timings': 'blockrender.tools.render_timings',
    'site': 'blockrender.tools.site',
    'site-live': 'blockrender.tools.site_live',
    'site-coverage': 'blockrender.tools.site_coverage',
    'site-check': 'blockrender.tools.site_check',
    'label-report': 'blockrender.tools.label_report',
}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]
    if cmd not in COMMANDS:
        print(f'unknown command {cmd!r}\n{__doc__}', file=sys.stderr)
        return 2
    import importlib
    return importlib.import_module(COMMANDS[cmd]).main(rest)


if __name__ == '__main__':
    sys.exit(main())
