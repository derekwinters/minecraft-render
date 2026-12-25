"""MkDocs hooks (mkdocs.yml `hooks:`).

- The generated styles/SUMMARY.md and cities/SUMMARY.md are only the
  literate-nav navigation sources; exclude_docs cannot reach them because
  mkdocs-gen-files adds them after exclusion, so mark them excluded here
  (they are still read for the nav).
- After the build, write a redirect stub at every old page address in
  blockrender.tools.site.REDIRECTS (docs/tools/site-pages.md, S12). An old
  address that is a real page again fails the build, and so does a redirect
  whose new page is not in the built site when the site is built from this
  repository's scenes (a build from another root, such as the test fixture,
  skips the redirects whose page it does not have).
"""
import logging
import os
import sys

from mkdocs.exceptions import PluginError
from mkdocs.structure.files import InclusionLevel

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from blockrender.tools import site  # noqa: E402

NAV_FILES = ('styles/SUMMARY.md', 'cities/SUMMARY.md')
log = logging.getLogger('mkdocs.hooks.redirects')


def on_files(files, config):
    for path in NAV_FILES:
        f = files.get_file_from_path(path)
        if f is not None:
            f.inclusion = InclusionLevel.EXCLUDED
    return files


def on_post_build(config):
    out = config['site_dir']
    directory_urls = config.get('use_directory_urls', True)
    root, _ = site.resolve_inputs()
    this_repo = os.path.realpath(root) == os.path.realpath(REPO)
    problems, redirects = [], {}
    for old, new in site.REDIRECTS.items():
        if os.path.exists(os.path.join(out, old, 'index.html')):
            problems.append(f'redirect {old}/ -> {new}/: {old}/ is a real page')
        elif os.path.isfile(os.path.join(out, new, 'index.html')):
            redirects[old] = new
        elif this_repo:
            problems.append(f'redirect {old}/ -> {new}/: no page at {new}/')
        else:
            log.info('redirect %s/ skipped: this build has no page at %s/', old, new)
    if problems:
        raise PluginError('\n'.join(problems))
    stubs = site.redirect_files(config.get('site_url'), directory_urls, redirects)
    for rel, text in stubs.items():
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
