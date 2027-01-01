"""MkDocs hooks (mkdocs.yml `hooks:`).

- The generated styles/SUMMARY.md and cities/SUMMARY.md are only the
  literate-nav navigation sources; exclude_docs cannot reach them because
  mkdocs-gen-files adds them after exclusion, so mark them excluded here
  (they are still read for the nav).
- Hand-written pages may show a render the Styles pages copy into the site
  (`![alt](../styles/<style>/<path>.webp)`, a path the generated pages use:
  the WebP they make of each render they show).
  A build with no renders (pull request CI) has no such file, so an image
  whose file is not in the build is replaced by a one-line note instead of
  failing `mkdocs build --strict` (docs/tools/site-pages.md, "Hand-written
  pages").
- After the build, write a redirect stub at every old page address in
  blockrender.tools.site.REDIRECTS (docs/tools/site-pages.md, S12). An old
  address that is a real page again fails the build, and so does a redirect
  whose new page is not in the built site when the site is built from this
  repository's scenes (a build from another root, such as the test fixture,
  skips the redirects whose page it does not have).
- The live Mason editor (docs/mason/editor.md): its page says LIVE_BASE
  where its scripts' folder goes, replaced here by the path from the page
  to mason/live/ (with or without `use_directory_urls`); after the build,
  blockrender.tools.site_live writes the editor's bundle, viewer data and
  manifest into <site>/mason/live/, with the examples mkdocs.yml lists
  under `extra: mason_live: examples`, and Mason's reference with the
  ladder pictures the built site has (docs/tools/site-pages.md, "The live
  Mason editor"). Its page's viewport tag also gets
  `interactive-widget=resizes-content`, so an on-screen keyboard shrinks
  the page rather than covering it, where the browser supports that.
"""
import logging
import os
import posixpath
import re
import sys

from mkdocs.exceptions import PluginError
from mkdocs.structure.files import InclusionLevel

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from blockrender.tools import site, site_live  # noqa: E402

NAV_FILES = ('styles/SUMMARY.md', 'cities/SUMMARY.md')
LIVE_PAGE = 'mason/editor.md'
log = logging.getLogger('mkdocs.hooks.redirects')
RENDER_IMAGE = re.compile(r'!\[([^\]]*)\]\(((?:\.\./)+styles/[^)\s]+)\)(\{[^}]*\})?')
# A link (not an image) to a generated style page: a build from fixture renders
# has only the fixture styles, so a link to another style's page is kept as text.
STYLE_LINK = re.compile(r'(?<!!)\[([^\]]+)\]\(((?:\.\./)+styles/[^)\s#]+\.md)(#[^)\s]*)?\)')


def on_files(files, config):
    for path in NAV_FILES:
        f = files.get_file_from_path(path)
        if f is not None:
            f.inclusion = InclusionLevel.EXCLUDED
    return files


def on_page_markdown(markdown, page, config, files):
    """Replace each render image whose file this build does not have with a note,
    and keep as plain text each link to a style page this build does not have."""
    page_dir = posixpath.dirname(page.file.src_uri)
    if page.file.src_uri == LIVE_PAGE:
        markdown = markdown.replace('LIVE_BASE', live_base(page.url))

    def keep_or_note(m):
        target = posixpath.normpath(posixpath.join(page_dir, m.group(2)))
        if files.get_file_from_path(target) is not None:
            return m.group(0)
        return f'*Not rendered in this build: {m.group(1) or posixpath.basename(target)}.*'

    def keep_or_text(m):
        target = posixpath.normpath(posixpath.join(page_dir, m.group(2)))
        if files.get_file_from_path(target) is not None:
            return m.group(0)
        return m.group(1)

    return STYLE_LINK.sub(keep_or_text, RENDER_IMAGE.sub(keep_or_note, markdown))


VIEWPORT = re.compile(r'(<meta\s+name="viewport"\s+content=")([^"]*)(")')


def on_post_page(output, page, config):
    """On the live editor's page, ask for the keyboard to resize the page."""
    if page.file.src_uri != LIVE_PAGE:
        return output
    return VIEWPORT.sub(lambda m: m.group(0) if 'interactive-widget' in m.group(2)
                        else f'{m.group(1)}{m.group(2)},interactive-widget=resizes-content{m.group(3)}', output, count=1)


def live_base(url):
    """The path from the page at `url` ('mason/editor/' or 'mason/editor.html')
    to the live editor's folder."""
    url_dir = url.rstrip('/') if url.endswith('/') else posixpath.dirname(url)
    return posixpath.relpath(site_live.OUT_DIR.replace(os.sep, '/'), url_dir or '.')


def on_post_build(config):
    out = config['site_dir']
    live = (config.get('extra') or {}).get('mason_live') or {}
    site_live.write(os.path.join(out, site_live.OUT_DIR), REPO, live.get('examples', ()), out)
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
