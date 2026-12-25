"""mkdocs-gen-files script: generate the Styles and Cities pages (docs/tools/site-pages.md).

All the logic is in blockrender.tools.site; this only hands its pages and file
copies to MkDocs. Inputs: BLOCKRENDER_SITE_ROOT (folder that holds scenes/,
default the repo root) and BLOCKRENDER_RENDERS (render CLI output, default
<root>/site-renders).
"""
import os
import sys

import mkdocs_gen_files

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from blockrender.tools import site  # noqa: E402

config = mkdocs_gen_files.config
pages = site.generate(repo_url=config.get('repo_url'),
                      directory_urls=config.get('use_directory_urls', True))

for path, text in pages.files.items():
    with mkdocs_gen_files.open(path, 'w') as f:
        f.write(text)

for path, src in pages.copies.items():
    with open(src, 'rb') as fin, mkdocs_gen_files.open(path, 'wb') as fout:
        fout.write(fin.read())
