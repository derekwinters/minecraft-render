"""mkdocs-gen-files script: generate the Styles and Cities pages (docs/tools/site-pages.md).

All the logic is in blockrender.tools.site; this only hands its pages, file
copies and WebP images to MkDocs. The renders a page shows are converted from
PNG to lossless WebP here, on every core, into a cache under the system temp
folder that keeps them between builds (mkdocs serve), then copied in. Inputs: BLOCKRENDER_SITE_ROOT (folder that holds scenes/,
default the repo root) and BLOCKRENDER_RENDERS (render CLI output, default
<root>/site-renders).
"""
import os
import shutil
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

for path, made in pages.convert(site.webp_cache_dir(site.resolve_inputs()[1])).items():
    with open(made, 'rb') as fin, mkdocs_gen_files.open(path, 'wb') as fout:
        shutil.copyfileobj(fin, fout)
