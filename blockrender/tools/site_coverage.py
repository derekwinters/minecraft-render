"""Fail when a render is missing from the docs site.

    python -m blockrender.tools site-coverage [--renders DIR] [--github | --no-github]

Reads `<renders>/index.json` from a full render (`python -m blockrender.tools
render --all`) and lists every image the styles' scenes wrote under `out/`
that no manifest `outputs` glob lists (`render_check.unlisted`, render CLI R12).
Such an image is never copied into the renders folder, so no page shows it.

Exit status: 0 when every render is listed; 1 when any render is missing from the
site; 2 when the index cannot answer (missing, written by an older render CLI, or
from a partial render with --style or --module). With --github (the default
when GITHUB_ACTIONS is 'true') each missing render is also an `::error` annotation
on its style.toml and the list goes to the job summary ($GITHUB_STEP_SUMMARY).
Specification: docs/tools/render-cli.md, "Every render on the site".
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from blockrender import style as B

DEFAULT_RENDERS = 'site-renders'
TITLE = 'Render missing from the docs site'


def load_check(renders):
    """(render_check dict, None) or (None, error message)."""
    ipath = os.path.join(renders, 'index.json')
    try:
        with open(ipath) as f:
            index = json.load(f)
    except OSError:
        return None, (f'{ipath} not found: render every style first '
                      f'(python -m blockrender.tools render --all --out {renders})')
    except ValueError as e:
        return None, f'{ipath} is not valid JSON: {e}'
    check = index.get('render_check') if isinstance(index, dict) else None
    if not isinstance(check, dict) or not isinstance(check.get('unlisted'), list):
        return None, (f'{ipath} has no render_check: it was written by an older render CLI; '
                      're-render with python -m blockrender.tools render --all --clean')
    if check.get('selection') == 'shard':
        return None, (f'{ipath} comes from one shard (--shard I/N), so it cannot show every '
                      'render; merge the shards first (python -m blockrender.tools render-merge)')
    if check.get('selection') != 'all':
        return None, (f'{ipath} comes from a partial render (--style or --module), so it '
                      'cannot show every render; re-render with --all --clean')
    return check, None


def manifest_of(entry):
    """The style.toml to point at for one unlisted render (None when unknown)."""
    slugs = entry.get('styles') or []
    if slugs:
        return f'scenes/{slugs[0]}/{B.MANIFEST}'
    for label in entry.get('scenes') or []:
        parts = label.split()[0].split('/')
        if len(parts) > 2 and parts[0] == 'scenes':
            return f'scenes/{parts[1]}/{B.MANIFEST}'
    return None


def describe(entry):
    """Lines for one unlisted render: file, scene(s), style and the groups to add it to."""
    src = entry['source']
    scenes = entry.get('scenes') or []
    groups = entry.get('groups') or []
    manifest = manifest_of(entry)
    lines = [f'  {src}  ({os.path.basename(src)})',
             f'      written by: {", ".join(scenes) if scenes else "unknown (not saved through Pillow)"}',
             f'      style:      {", ".join(entry.get("styles") or []) or "unknown"}'
             + (f'  ({manifest})' if manifest else '')]
    if groups:
        lines.append(f'      add it to the outputs of one of: {", ".join(groups)}')
    return lines


def report(check):
    """(exit code, text) for a loaded render_check."""
    unlisted = check['unlisted']
    out = []
    if check.get('scenes_failed') or check.get('scenes_skipped'):
        out.append(f'note: {check.get("scenes_failed", 0)} scene(s) failed and '
                   f'{check.get("scenes_skipped", 0)} were skipped in this render, so their '
                   'images could not be checked; fix the render first.')
    if not unlisted:
        scratch = len(check.get('scratch') or [])
        out.append(f'ok: every render is on the docs site ({check.get("scenes_run", 0)} '
                   f'scene(s) checked; {scratch} scratch image(s) under out/_* ignored)')
        return 0, '\n'.join(out)
    n = len(unlisted)
    out += [f'error: {n} render{"s" if n != 1 else ""} missing from the docs site.',
            '',
            'Every image a style\'s scenes write under out/ must be listed by an `outputs`',
            'glob in that style\'s style.toml; an unlisted image never reaches a page.',
            '']
    for e in unlisted:
        out += describe(e)
    out += ['',
            'How to fix, for each file above:',
            '  - Add it to the `outputs` of the [[render]], [[module]] or [[module.variants]]',
            '    it belongs to in scenes/<style>/style.toml, for example',
            '      { glob = "out/<file>.png", caption = "What the picture shows" }',
            '    (docs/tools/style-manifest.md).',
            '  - Or, if it is only an intermediate image (a tile pasted into a sheet), write it',
            '    under an out/_<name>/ folder: scratch images are not renders.',
            '  - Or stop the scene from writing it.',
            'Check locally: python -m blockrender.tools render --all --clean, then',
            '               python -m blockrender.tools site-coverage']
    return 1, '\n'.join(out)


def _escape(text):
    """Escape a GitHub workflow-command message."""
    return text.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')


def _escape_prop(text):
    return _escape(text).replace(':', '%3A').replace(',', '%2C')


def github_output(check, code, text, summary_path):
    """Print ::error annotations and append a Markdown job summary."""
    for e in check['unlisted'] if check else []:
        by = ', '.join(e.get('scenes') or []) or 'an unknown scene'
        msg = (f'{e["source"]} is written by {by} but no outputs glob in the style.toml '
               'lists it, so it is not on the docs site. Add an outputs entry for it.')
        m = manifest_of(e)
        loc = f'file={_escape_prop(m)},' if m else ''
        print(f'::error {loc}title={_escape_prop(TITLE)}::{_escape(msg)}')
    if code == 2:
        print(f'::error title={_escape_prop("Docs site render check")}::{_escape(text)}')
    if not summary_path:
        return
    md = ['### Docs site includes every render', '']
    if code == 0:
        md.append(text.splitlines()[-1])
    elif code == 2:
        md += ['Could not check:', '', '```', text, '```']
    else:
        md += [f'**{len(check["unlisted"])} render(s) missing from the docs site.** '
               'Add each to an `outputs` glob in its `style.toml`.', '',
               '| File | Written by | Style | Add to |', '|---|---|---|---|']
        for e in check['unlisted']:
            md.append('| `{}` | {} | {} | {} |'.format(
                e['source'],
                ', '.join(f'`{s}`' for s in e.get('scenes') or []) or 'unknown',
                ', '.join(e.get('styles') or []) or 'unknown',
                ', '.join(f'`{g}`' for g in e.get('groups') or []) or '-'))
    with open(summary_path, 'a') as f:
        f.write('\n'.join(md) + '\n\n')


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog='python -m blockrender.tools site-coverage',
        description='Fail when an image a style scene writes is missing from the docs site '
                    '(listed by no outputs glob). Reads <renders>/index.json from a full render.')
    ap.add_argument('--renders', default=DEFAULT_RENDERS, metavar='DIR',
                    help=f'render CLI output folder with index.json (default: {DEFAULT_RENDERS})')
    gh = ap.add_mutually_exclusive_group()
    gh.add_argument('--github', dest='github', action='store_true', default=None,
                    help='emit ::error annotations and a job summary '
                         '(default when GITHUB_ACTIONS is true)')
    gh.add_argument('--no-github', dest='github', action='store_false')
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    github = a.github if a.github is not None else os.environ.get('GITHUB_ACTIONS') == 'true'
    check, err = load_check(a.renders)
    if err:
        code, text = 2, f'error: {err}'
    else:
        code, text = report(check)
    print(text)
    if github:
        github_output(check, code, text, os.environ.get('GITHUB_STEP_SUMMARY'))
    return code


if __name__ == '__main__':
    sys.exit(main())
