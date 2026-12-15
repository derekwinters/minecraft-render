"""MkDocs hooks (mkdocs.yml `hooks:`).

The generated blueprints/SUMMARY.md is only the literate-nav navigation
source; exclude_docs cannot reach it because mkdocs-gen-files adds it after
exclusion, so mark it excluded here (it is still read for the nav).
"""
from mkdocs.structure.files import InclusionLevel

NAV_FILES = ('blueprints/SUMMARY.md',)


def on_files(files, config):
    for path in NAV_FILES:
        f = files.get_file_from_path(path)
        if f is not None:
            f.inclusion = InclusionLevel.EXCLUDED
    return files
